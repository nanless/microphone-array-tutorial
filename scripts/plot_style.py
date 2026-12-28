# -*- coding: utf-8 -*-
"""Unified warm-paper academic visual style and figure-saving foundation.

Shared by all tutorial figure builders (Phase 2 redraws and Phase 3 new figures).
Provides:
1. Warm academic paper palette, semantic color tokens, grayscale-safe line styles
   and markers, soft card tints, and ``apply_book_style(lang="zh"|"en")``.
2. Clean title normalization (``strip_figure_prefix``, ``set_clean_suptitle``),
   diagram annotation helpers (``add_step_badge``, ``add_panel_label``,
   ``add_callout_box``), and geometric adaptive layout primitives
   (``draw_auto_box``, ``connect_nodes``, ``place_top_legend``).
3. Deterministic 256-color indexed PNG saving (or lossless RGB/RGBA for continuous
   colormaps) with full ``PngInfo`` provenance metadata, optional strict Gate A–E
   pre-save/post-save width validation, and atomic ``os.replace`` write
   (``save_book_figure``).
4. Automated rendered-text collision, canvas-bounds, and full Gate A–E visual
   layout self-check (``check_figure_text_collisions``).
"""
from __future__ import annotations

import hashlib
import io
import math
import os
from pathlib import Path
import re
import tempfile
from typing import Any, Mapping, Sequence

import matplotlib
import matplotlib.colors as mcolors
import matplotlib.container as mcontainer
import matplotlib.figure
import matplotlib.lines as mlines
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import matplotlib.text as mtext
import matplotlib.transforms as mtransforms
import numpy as np
from PIL import Image, PngImagePlugin

# ---------------------------------------------------------------------------
# 1. Warm academic paper palette & semantic visual tokens
# ---------------------------------------------------------------------------
PAPER_BG = "#FAF9F6"
AXES_BG = "#FFFFFF"
BORDER = "#CFC9BE"
GRID = "#DFDCD4"
INK = "#1E242B"
MUTED = "#5E6670"

# Six-color semantic primary palette
BLUE = "#1F5A92"      # Target / main signal chain
RED = "#B84A2E"       # Interference / echo / failure boundary
GREEN = "#237263"     # Aligned output / optimal solution
AMBER = "#C67B1E"     # Early reflections / trade-off
PURPLE = "#764B84"    # Late reverberation / multimodal cue
CHARCOAL = "#2A2F35"  # Auxiliary reference / neutral structural line

PALETTE: tuple[str, ...] = (BLUE, RED, GREEN, AMBER, PURPLE, CHARCOAL)

# Grayscale-distinguishable line styles & markers aligned with PALETTE
LINESTYLES: tuple[str | tuple[int, tuple[float, ...]], ...] = (
    "-",
    "--",
    "-.",
    ":",
    (0, (5.0, 1.6, 1.2, 1.6)),
    (0, (3.2, 1.4)),
)
MARKERS: tuple[str, ...] = ("o", "s", "^", "D", "v", "P")

# Six soft card / callout background tints
TINT_BLUE = "#EDF3F8"
TINT_RED = "#FAF0EC"
TINT_GREEN = "#EBF4F1"
TINT_AMBER = "#FBF4E8"
TINT_PURPLE = "#F4EFF6"
TINT_NEUTRAL = "#F2EFE8"

COLOR_TO_TINT: dict[str, str] = {
    BLUE: TINT_BLUE,
    RED: TINT_RED,
    GREEN: TINT_GREEN,
    AMBER: TINT_AMBER,
    PURPLE: TINT_PURPLE,
    CHARCOAL: TINT_NEUTRAL,
    INK: TINT_NEUTRAL,
    MUTED: TINT_NEUTRAL,
}

COLORS: dict[str, str] = {
    "paper_bg": PAPER_BG,
    "axes_bg": AXES_BG,
    "border": BORDER,
    "grid": GRID,
    "ink": INK,
    "muted": MUTED,
    "blue": BLUE,
    "red": RED,
    "green": GREEN,
    "amber": AMBER,
    "purple": PURPLE,
    "charcoal": CHARCOAL,
    "tint_blue": TINT_BLUE,
    "tint_red": TINT_RED,
    "tint_green": TINT_GREEN,
    "tint_amber": TINT_AMBER,
    "tint_purple": TINT_PURPLE,
    "tint_neutral": TINT_NEUTRAL,
}

# Typography stacks & hierarchy
FONT_SANS_ZH: list[str] = [
    "PingFang SC",
    "Hiragino Sans GB",
    "Noto Sans CJK SC",
    "Microsoft YaHei",
    "Arial Unicode MS",
    "DejaVu Sans",
]
FONT_SANS_EN: list[str] = [
    "Helvetica Neue",
    "Arial",
    "DejaVu Sans",
]

DEFAULT_DPI = 150
MAX_FIGURE_WIDTH = 9.5
A4_TEXT_WIDTH_IN = 6.5
MIN_A4_FONT_PT = 7.0
MIN_RAW_FONT_PT = 8.5
STRICT_OVERLAP_RATIO = 0.03
STRICT_PAD_PX = 1.5
ALL_VISUAL_GATES: tuple[str, ...] = ("A", "B", "C", "D", "E")


class FigureLayoutError(ValueError):
    """Raised when a figure fails strict visual layout or width gates."""

FS_SUP = 13.5
FS_TITLE = 11.8
FS_LABEL = 10.8
FS_LEGEND = 10.0
FS_TICK = 9.8
FS_CALLOUT = 9.8
FS_PANEL = 11.2
FS_BADGE = 9.2


def get_book_rcparams(lang: str = "zh") -> dict[str, Any]:
    """Return the canonical Matplotlib rcParams dict for ``lang`` ('zh' or 'en')."""
    normalized = lang.strip().lower()
    if normalized == "zh":
        sans_stack = list(FONT_SANS_ZH)
    elif normalized == "en":
        sans_stack = list(FONT_SANS_EN)
    else:
        raise ValueError(f"Unsupported lang={lang!r}; expected 'zh' or 'en'.")

    return {
        "font.family": "sans-serif",
        "font.sans-serif": sans_stack,
        "axes.unicode_minus": False,
        "font.size": FS_LABEL,
        "figure.dpi": DEFAULT_DPI,
        "savefig.dpi": DEFAULT_DPI,
        "figure.facecolor": PAPER_BG,
        "figure.edgecolor": PAPER_BG,
        "savefig.facecolor": PAPER_BG,
        "savefig.edgecolor": "none",
        "figure.titlesize": FS_SUP,
        "figure.titleweight": "semibold",
        "axes.facecolor": AXES_BG,
        "axes.edgecolor": BORDER,
        "axes.linewidth": 0.95,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.axisbelow": True,
        "axes.titlesize": FS_TITLE,
        "axes.titleweight": "semibold",
        "axes.titlepad": 8.0,
        "axes.labelsize": FS_LABEL,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelsize": FS_TICK,
        "ytick.labelsize": FS_TICK,
        "grid.color": GRID,
        "grid.linestyle": "--",
        "grid.linewidth": 0.7,
        "grid.alpha": 0.85,
        "legend.facecolor": PAPER_BG,
        "legend.edgecolor": BORDER,
        "legend.framealpha": 0.95,
        "legend.fontsize": FS_LEGEND,
        "lines.linewidth": 1.8,
        "axes.prop_cycle": matplotlib.cycler(color=list(PALETTE)),
    }


def apply_book_style(lang: str = "zh") -> dict[str, Any]:
    """Apply the unified warm academic rcParams to Matplotlib and return a copy."""
    rc = get_book_rcparams(lang=lang)
    plt.rcParams.update(rc)
    return dict(rc)


# ---------------------------------------------------------------------------
# 2. Title cleanup & pedagogical annotation helpers
# ---------------------------------------------------------------------------
_ZH_FIG_PREFIX_RE = re.compile(
    r"^\s*图\s*(?:[\(（]\s*)?\d+(?:[.\-]\d+)*[a-zA-Z]?(?:\s*[\)）])?"
    r"(?:\s*[:：\-—–·.、]\s*|\s+)"
)
_EN_FIG_PREFIX_RE = re.compile(
    r"^\s*(?:Fig\.?|Figure)\s*\d+(?:[.\-]\d+)*[a-zA-Z]?"
    r"(?:\s*[:：\-—–·.]\s*|\s+)",
    re.IGNORECASE,
)


def strip_figure_prefix(title: str) -> str:
    """Remove redundant leading figure numbering such as '图12：' or 'Fig. 12:'.

    Preserves normal semantic titles that happen to start with '图' or 'Figure'
    without a numeric index (e.g., '图像特征对比' or 'Figure-ground segregation').
    """
    if not isinstance(title, str):
        raise TypeError(f"title must be a str, got {type(title).__name__}")
    cleaned = title.strip()
    while cleaned:
        updated = _ZH_FIG_PREFIX_RE.sub("", cleaned, count=1)
        if updated == cleaned:
            updated = _EN_FIG_PREFIX_RE.sub("", cleaned, count=1)
        updated = updated.strip()
        if updated == cleaned:
            break
        cleaned = updated
    return cleaned


def set_clean_suptitle(
    fig: matplotlib.figure.Figure,
    title: str,
    **kwargs: Any,
) -> mtext.Text:
    """Set a clean figure-level semantic title with any '图XX:'/'Fig. XX:' stripped."""
    cleaned = strip_figure_prefix(title)
    params: dict[str, Any] = {
        "fontsize": FS_SUP,
        "fontweight": "semibold",
        "color": INK,
    }
    if "y" not in kwargs and not fig.get_constrained_layout():
        params["y"] = 0.98
    params.update(kwargs)
    return fig.suptitle(cleaned, **params)


def add_step_badge(
    ax: plt.Axes,
    x: float,
    y: float,
    step_num: int | str,
    color: str = BLUE,
    *,
    label: str | None = None,
    transform: Any | None = None,
    fontsize: float = FS_BADGE,
    ha: str = "center",
    va: str = "center",
    zorder: int = 8,
    **kwargs: Any,
) -> mtext.Text:
    """Place a numbered pill badge ('01'/'02'/...) inspired by the course cover SVG.

    When ``label`` is omitted, draws a high-contrast solid pill badge containing
    the zero-padded step number. When ``label`` is provided, draws a tinted pill
    ``'01 · <label>'`` framed in ``color``.
    """
    if isinstance(step_num, bool):
        raise TypeError("step_num must be an int or str, not bool")
    if isinstance(step_num, int):
        if step_num < 0:
            raise ValueError("step_num must be non-negative")
        badge_code = f"{step_num:02d}"
    else:
        raw = str(step_num).strip()
        badge_code = f"{int(raw):02d}" if raw.isdigit() else raw

    if label:
        text_str = f"{badge_code} · {label}"
        fc = COLOR_TO_TINT.get(color, TINT_NEUTRAL)
        ec = color
        tc = color
        lw = 1.05
        pad = 0.34
    else:
        text_str = badge_code
        fc = color
        ec = "none"
        tc = "#FFFFFF"
        lw = 0.0
        pad = 0.28

    bbox_spec: dict[str, Any] = {
        "boxstyle": f"round,pad={pad},rounding_size=0.45",
        "facecolor": fc,
        "edgecolor": ec,
        "linewidth": lw,
    }
    if "bbox" in kwargs and isinstance(kwargs["bbox"], Mapping):
        merged_bbox = dict(bbox_spec)
        merged_bbox.update(kwargs.pop("bbox"))
        bbox_spec = merged_bbox

    text_kwargs: dict[str, Any] = {
        "color": tc,
        "fontsize": fontsize,
        "fontweight": "semibold",
        "ha": ha,
        "va": va,
        "zorder": zorder,
        "bbox": bbox_spec,
    }
    if transform is not None:
        text_kwargs["transform"] = transform
    text_kwargs.update(kwargs)
    return ax.text(x, y, text_str, **text_kwargs)


def add_panel_label(
    ax: plt.Axes,
    label: str,
    *,
    x: float | None = None,
    y: float | None = None,
    inside: bool = False,
    fontsize: float = FS_PANEL,
    color: str = INK,
    fontweight: str = "semibold",
    zorder: int = 8,
    **kwargs: Any,
) -> mtext.Text:
    """Attach a standardized panel corner label such as '(a)', '(b)', '(c)'.

    Single ASCII letters (e.g., ``'a'``) are normalized to ``'(a)'``. By default,
    the label sits just above the top-left corner of ``ax`` in axes coordinates
    so it never clips data curves or crosses the left figure edge.
    """
    raw = str(label).strip()
    if len(raw) == 1 and raw.isalnum():
        formatted = f"({raw})"
    else:
        formatted = raw

    if inside:
        default_x = 0.025
        default_y = 0.96
        default_va = "top"
        default_bbox: dict[str, Any] | None = {
            "boxstyle": "round,pad=0.22,rounding_size=0.2",
            "facecolor": PAPER_BG,
            "edgecolor": "none",
            "alpha": 0.88,
        }
    else:
        default_x = 0.0
        default_y = 1.03
        default_va = "bottom"
        default_bbox = None

    px = default_x if x is None else x
    py = default_y if y is None else y

    text_kwargs: dict[str, Any] = {
        "transform": ax.transAxes,
        "ha": "left",
        "va": default_va,
        "fontsize": fontsize,
        "fontweight": fontweight,
        "color": color,
        "zorder": zorder,
    }
    if default_bbox is not None and "bbox" not in kwargs:
        text_kwargs["bbox"] = default_bbox
    text_kwargs.update(kwargs)
    return ax.text(px, py, formatted, **text_kwargs)


def add_callout_box(
    ax: plt.Axes,
    text: str,
    xy: tuple[float, float],
    xytext: tuple[float, float],
    color: str = RED,
    *,
    facecolor: str | None = None,
    fontsize: float = FS_CALLOUT,
    rad: float = 0.14,
    ha: str = "left",
    va: str = "center",
    zorder: int = 7,
    **kwargs: Any,
) -> mtext.Annotation:
    """Add a soft padded takeaway callout box with a clean curved pointer arrow."""
    fill = facecolor if facecolor is not None else COLOR_TO_TINT.get(color, TINT_NEUTRAL)

    bbox_spec: dict[str, Any] = {
        "boxstyle": "round,pad=0.42,rounding_size=0.18",
        "facecolor": fill,
        "edgecolor": color,
        "linewidth": 1.1,
        "alpha": 0.96,
    }
    if "bbox" in kwargs and isinstance(kwargs["bbox"], Mapping):
        bbox_spec.update(kwargs.pop("bbox"))

    arrow_spec: dict[str, Any] = {
        "arrowstyle": "-|>",
        "color": color,
        "linewidth": 1.35,
        "connectionstyle": f"arc3,rad={rad}",
        "shrinkA": 4,
        "shrinkB": 4,
        "mutation_scale": 11,
    }
    if "arrowprops" in kwargs and isinstance(kwargs["arrowprops"], Mapping):
        arrow_spec.update(kwargs.pop("arrowprops"))

    ann_kwargs: dict[str, Any] = {
        "fontsize": fontsize,
        "color": INK,
        "ha": ha,
        "va": va,
        "linespacing": 1.28,
        "bbox": bbox_spec,
        "arrowprops": arrow_spec,
        "zorder": zorder,
    }
    ann_kwargs.update(kwargs)
    return ax.annotate(text, xy=xy, xytext=xytext, **ann_kwargs)


# ---------------------------------------------------------------------------
# 2.5 Geometric adaptive layout primitives
# ---------------------------------------------------------------------------
_MATH_OR_TOKEN_RE = re.compile(
    r"\$[^$]+\$"
    r"|[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff][\u3001\u3002\uff0c\uff1b\uff1a\uff01\uff1f\uff09\u300b\u3011\u300d\u300f\u201d\u2019]*"
    r"|\s+"
    r"|[^\s$\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+"
)


def _measure_text_px(
    ax: plt.Axes,
    text: str,
    renderer: Any,
    *,
    fontsize: float,
    fontweight: str | int | None = None,
    linespacing: float = 1.25,
    fontfamily: str | Sequence[str] | None = None,
) -> tuple[float, float]:
    """Measure rendered pixel (width, height) of ``text`` via a probe Text artist."""
    if not text:
        return (0.0, 0.0)
    probe_kwargs: dict[str, Any] = {
        "fontsize": fontsize,
        "linespacing": linespacing,
        "ha": "center",
        "va": "center",
    }
    if fontweight is not None:
        probe_kwargs["fontweight"] = fontweight
    if fontfamily is not None:
        probe_kwargs["fontfamily"] = fontfamily
    probe = mtext.Text(0.0, 0.0, text, **probe_kwargs)
    probe.set_figure(ax.figure)
    bb = probe.get_window_extent(renderer=renderer)
    return (float(bb.width), float(bb.height))


def _wrap_paragraph_to_px(
    ax: plt.Axes,
    paragraph: str,
    max_w_px: float,
    renderer: Any,
    *,
    fontsize: float,
    fontweight: str | int | None = None,
    linespacing: float = 1.25,
    fontfamily: str | Sequence[str] | None = None,
) -> list[str]:
    """Greedily wrap a single paragraph (no newlines) to fit within ``max_w_px``."""
    stripped = paragraph.strip()
    if not stripped:
        return [""]

    w_px, _ = _measure_text_px(
        ax,
        stripped,
        renderer,
        fontsize=fontsize,
        fontweight=fontweight,
        linespacing=linespacing,
        fontfamily=fontfamily,
    )
    if w_px <= max_w_px:
        return [stripped]

    raw_tokens = _MATH_OR_TOKEN_RE.findall(stripped)
    tokens: list[str] = []
    for tok in raw_tokens:
        if tok.isspace():
            tokens.append(" ")
        else:
            tokens.append(tok)

    def _split_oversized_token(tok: str) -> list[str]:
        if tok.startswith("$") and tok.endswith("$"):
            return [tok]
        pieces: list[str] = []
        buf = ""
        for ch in tok:
            cand = buf + ch
            cw, _ = _measure_text_px(
                ax,
                cand,
                renderer,
                fontsize=fontsize,
                fontweight=fontweight,
                linespacing=linespacing,
                fontfamily=fontfamily,
            )
            if buf and cw > max_w_px:
                pieces.append(buf)
                buf = ch
            else:
                buf = cand
        if buf:
            pieces.append(buf)
        return pieces or [tok]

    lines: list[str] = []
    cur = ""
    pending_space = False

    for tok in tokens:
        if tok == " ":
            if cur:
                pending_space = True
            continue

        sep = " " if (pending_space and cur) else ""
        candidate = f"{cur}{sep}{tok}"
        cw, _ = _measure_text_px(
            ax,
            candidate,
            renderer,
            fontsize=fontsize,
            fontweight=fontweight,
            linespacing=linespacing,
            fontfamily=fontfamily,
        )
        if cw <= max_w_px:
            cur = candidate
            pending_space = False
            continue

        if cur:
            lines.append(cur)
            cur = ""
            pending_space = False

        tw, _ = _measure_text_px(
            ax,
            tok,
            renderer,
            fontsize=fontsize,
            fontweight=fontweight,
            linespacing=linespacing,
            fontfamily=fontfamily,
        )
        if tw <= max_w_px:
            cur = tok
        else:
            sub_parts = _split_oversized_token(tok)
            lines.extend(sub_parts[:-1])
            cur = sub_parts[-1]

    if cur:
        lines.append(cur)
    return lines or [stripped]


def _wrap_text_to_px(
    ax: plt.Axes,
    text: str,
    max_w_px: float,
    renderer: Any,
    *,
    fontsize: float,
    fontweight: str | int | None = None,
    linespacing: float = 1.25,
    fontfamily: str | Sequence[str] | None = None,
) -> str:
    """Wrap multiline text so each rendered line fits within ``max_w_px``."""
    out_lines: list[str] = []
    for para in text.split("\n"):
        out_lines.extend(
            _wrap_paragraph_to_px(
                ax,
                para,
                max_w_px,
                renderer,
                fontsize=fontsize,
                fontweight=fontweight,
                linespacing=linespacing,
                fontfamily=fontfamily,
            )
        )
    return "\n".join(out_lines)


def draw_auto_box(
    ax: plt.Axes,
    cx: float,
    cy: float,
    text: str,
    min_w: float = 0.0,
    min_h: float = 0.0,
    max_w: float | None = None,
    pad_px: tuple[float, float] | float = (6.0, 4.0),
    fontsize: float | None = None,
    **patch_kwargs: Any,
) -> tuple[mpatches.FancyBboxPatch, mtext.Text]:
    """Draw a ``FancyBboxPatch`` sized from actual rendered text extents.

    Measures the text pixel envelope on the figure renderer (wrapping by word or
    CJK character when ``max_w`` is supplied), inversely transforms the padded
    pixel box back into ``transform`` coordinates (default ``ax.transData``),
    draws the rounded rectangle centered at ``(cx, cy)``, and places centered
    text guaranteed to stay inside the patch.

    Optional keyword arguments extracted for the text/geometry:
    ``transform``, ``text_color``, ``fontweight``, ``linespacing``,
    ``fontfamily``, ``text_kwargs``, ``rounding_size``, ``zorder``.
    Remaining keyword arguments are forwarded to ``FancyBboxPatch``.
    """
    if isinstance(pad_px, (int, float)):
        pad_x_px = float(pad_px)
        pad_y_px = float(pad_px)
    else:
        pad_x_px = float(pad_px[0])
        pad_y_px = float(pad_px[1])
    if pad_x_px < 0.0 or pad_y_px < 0.0:
        raise ValueError(f"pad_px must be non-negative, got {pad_px!r}")
    if min_w < 0.0 or min_h < 0.0:
        raise ValueError(f"min_w/min_h must be non-negative, got {(min_w, min_h)!r}")
    if max_w is not None and max_w <= 0.0:
        raise ValueError(f"max_w must be positive when provided, got {max_w!r}")

    p_kwargs = dict(patch_kwargs)
    transform = p_kwargs.pop("transform", ax.transData)
    text_color = p_kwargs.pop("text_color", INK)
    fontweight = p_kwargs.pop("fontweight", None)
    linespacing = float(p_kwargs.pop("linespacing", 1.25))
    fontfamily = p_kwargs.pop("fontfamily", None)
    extra_text_kwargs = dict(p_kwargs.pop("text_kwargs", None) or {})
    rounding_size = p_kwargs.pop("rounding_size", None)
    base_zorder = float(p_kwargs.pop("zorder", 5.0))

    fs = float(FS_CALLOUT if fontsize is None else fontsize)
    if "fontsize" in extra_text_kwargs:
        fs = float(extra_text_kwargs["fontsize"])
    if "fontweight" in extra_text_kwargs and fontweight is None:
        fontweight = extra_text_kwargs["fontweight"]
    if "linespacing" in extra_text_kwargs:
        linespacing = float(extra_text_kwargs["linespacing"])
    if "fontfamily" in extra_text_kwargs and fontfamily is None:
        fontfamily = extra_text_kwargs["fontfamily"]

    fig = ax.figure
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()

    inv = transform.inverted()
    cx_px, cy_px = map(float, transform.transform((cx, cy)))

    wrapped_text = str(text)
    if max_w is not None and wrapped_text.strip():
        p_left = transform.transform((cx - max_w / 2.0, cy))
        p_right = transform.transform((cx + max_w / 2.0, cy))
        max_box_w_px = abs(float(p_right[0]) - float(p_left[0]))
        max_text_w_px = max(1.0, max_box_w_px - 2.0 * pad_x_px)
        wrapped_text = _wrap_text_to_px(
            ax,
            wrapped_text,
            max_text_w_px,
            renderer,
            fontsize=fs,
            fontweight=fontweight,
            linespacing=linespacing,
            fontfamily=fontfamily,
        )

    text_w_px, text_h_px = _measure_text_px(
        ax,
        wrapped_text,
        renderer,
        fontsize=fs,
        fontweight=fontweight,
        linespacing=linespacing,
        fontfamily=fontfamily,
    )

    req_w_px = text_w_px + 2.0 * pad_x_px
    req_h_px = text_h_px + 2.0 * pad_y_px
    c0 = inv.transform((cx_px - req_w_px / 2.0, cy_px - req_h_px / 2.0))
    c1 = inv.transform((cx_px + req_w_px / 2.0, cy_px + req_h_px / 2.0))
    req_w_c = abs(float(c1[0]) - float(c0[0]))
    req_h_c = abs(float(c1[1]) - float(c0[1]))

    box_w = max(float(min_w), req_w_c)
    box_h = max(float(min_h), req_h_c)

    if "facecolor" not in p_kwargs and "fc" not in p_kwargs:
        p_kwargs["facecolor"] = TINT_NEUTRAL
    if "edgecolor" not in p_kwargs and "ec" not in p_kwargs:
        p_kwargs["edgecolor"] = BORDER
    if "linewidth" not in p_kwargs and "lw" not in p_kwargs:
        p_kwargs["linewidth"] = 1.1

    if "boxstyle" not in p_kwargs:
        # Match rounded corner radius cleanly in display pixels regardless of aspect ratio.
        dx_c = max(1e-9, abs(float(inv.transform((cx_px + 1.0, cy_px))[0]) - cx))
        dy_c = max(1e-9, abs(float(inv.transform((cx_px, cy_px + 1.0))[1]) - cy))
        mut_aspect = dy_c / dx_c
        if rounding_size is None:
            r_x = min(6.0 * dx_c, 0.22 * box_w, 0.22 * box_h / max(mut_aspect, 1e-9))
        else:
            r_x = float(rounding_size)
        p_kwargs["boxstyle"] = f"round,pad=0.0,rounding_size={max(0.0, r_x):.6g}"
        p_kwargs.setdefault("mutation_aspect", mut_aspect)

    patch = mpatches.FancyBboxPatch(
        (cx - box_w / 2.0, cy - box_h / 2.0),
        box_w,
        box_h,
        transform=transform,
        zorder=base_zorder,
        **p_kwargs,
    )
    ax.add_patch(patch)

    txt_opts: dict[str, Any] = {
        "ha": "center",
        "va": "center",
        "fontsize": fs,
        "color": text_color,
        "linespacing": linespacing,
        "transform": transform,
        "zorder": base_zorder + 0.5,
    }
    if fontweight is not None:
        txt_opts["fontweight"] = fontweight
    if fontfamily is not None:
        txt_opts["fontfamily"] = fontfamily
    txt_opts.update(extra_text_kwargs)
    txt = ax.text(cx, cy, wrapped_text, **txt_opts)

    # One-pass verification & subtle expansion if glyph ascent/descent shifts bbox.
    if wrapped_text.strip():
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        txt_bb = txt.get_window_extent(renderer=renderer)
        pat_bb = patch.get_window_extent(renderer=renderer)
        need_left = max(0.0, (pat_bb.x0 + pad_x_px * 0.75) - txt_bb.x0)
        need_right = max(0.0, txt_bb.x1 - (pat_bb.x1 - pad_x_px * 0.75))
        need_bottom = max(0.0, (pat_bb.y0 + pad_y_px * 0.75) - txt_bb.y0)
        need_top = max(0.0, txt_bb.y1 - (pat_bb.y1 - pad_y_px * 0.75))
        if max(need_left, need_right, need_bottom, need_top) > 0.25:
            new_px_x0 = pat_bb.x0 - need_left
            new_px_x1 = pat_bb.x1 + need_right
            new_px_y0 = pat_bb.y0 - need_bottom
            new_px_y1 = pat_bb.y1 + need_top
            inv_now = transform.inverted()
            nc0 = inv_now.transform((new_px_x0, new_px_y0))
            nc1 = inv_now.transform((new_px_x1, new_px_y1))
            nx0 = min(float(nc0[0]), float(nc1[0]))
            ny0 = min(float(nc0[1]), float(nc1[1]))
            nw = abs(float(nc1[0]) - float(nc0[0]))
            nh = abs(float(nc1[1]) - float(nc0[1]))
            patch.set_bounds(nx0, ny0, max(box_w, nw), max(box_h, nh))

    return (patch, txt)


def _ray_boundary_fraction(
    dx: float,
    dy: float,
    radius: float | tuple[float, float],
    gap: float = 0.0,
) -> float:
    """Return fraction t in [0, 1) along (dx, dy) from center to circle/ellipse edge."""
    if isinstance(radius, (tuple, list)):
        if len(radius) != 2:
            raise ValueError(f"radius tuple must have length 2, got {radius!r}")
        rx = float(radius[0]) + gap
        ry = float(radius[1]) + gap
    else:
        rx = float(radius) + gap
        ry = float(radius) + gap

    if rx < 0.0 or ry < 0.0:
        raise ValueError(f"radius must be non-negative, got {radius!r}")
    if rx == 0.0 and ry == 0.0:
        return 0.0
    if rx == 0.0 or ry == 0.0:
        raise ValueError(f"degenerate ellipse semi-axis in radius={radius!r}")

    denom = math.hypot(dx / rx, dy / ry)
    if denom <= 0.0:
        return 0.0
    return 1.0 / denom


def connect_nodes(
    ax: plt.Axes,
    center_a: tuple[float, float],
    r_a: float | tuple[float, float],
    center_b: tuple[float, float],
    r_b: float | tuple[float, float],
    style: str = "-|>",
    **arrow_kwargs: Any,
) -> mpatches.FancyArrowPatch:
    """Connect two circular/elliptical nodes using exact boundary intersections.

    Computes the start point on node A's boundary and the end point on node B's
    boundary along the center-to-center line, eliminating brittle point-based
    ``shrinkA``/``shrinkB`` magic numbers that let circles swallow arrowheads.
    Supports scalar radii (circles) or ``(rx, ry)`` tuples (ellipses) and an
    optional ``gap`` keyword (in coordinate units) outside each node boundary.
    """
    xa, ya = float(center_a[0]), float(center_a[1])
    xb, yb = float(center_b[0]), float(center_b[1])
    dx = xb - xa
    dy = yb - ya
    dist = math.hypot(dx, dy)
    if dist <= 1e-12:
        raise ValueError(
            f"center_a={center_a!r} and center_b={center_b!r} are coincident."
        )

    opts = dict(arrow_kwargs)
    gap = float(opts.pop("gap", 0.0))
    if gap < 0.0:
        raise ValueError(f"gap must be non-negative, got {gap!r}")

    t_a = _ray_boundary_fraction(dx, dy, r_a, gap=gap)
    t_b = _ray_boundary_fraction(-dx, -dy, r_b, gap=gap)
    if t_a + t_b >= 1.0 - 1e-9:
        raise ValueError(
            f"Nodes at {center_a!r} (r={r_a!r}) and {center_b!r} (r={r_b!r}) "
            f"touch or overlap (dist={dist:.4g}); no room for a connecting arrow."
        )

    start = (xa + t_a * dx, ya + t_a * dy)
    end = (xb - t_b * dx, yb - t_b * dy)

    opts.setdefault("arrowstyle", style)
    opts.setdefault("mutation_scale", 12.0)
    opts.setdefault("shrinkA", 0.0)
    opts.setdefault("shrinkB", 0.0)
    opts.setdefault("zorder", 6.0)
    if "linewidth" not in opts and "lw" not in opts:
        opts["linewidth"] = 1.4
    if not any(k in opts for k in ("color", "edgecolor", "ec", "facecolor", "fc")):
        opts["color"] = CHARCOAL

    arrow = mpatches.FancyArrowPatch(start, end, **opts)
    ax.add_patch(arrow)
    return arrow


def place_top_legend(
    ax: plt.Axes,
    handles: Sequence[Any] | None = None,
    labels: Sequence[str] | None = None,
    ncol: int | None = None,
    pad_title: float = 1.08,
    **legend_kwargs: Any,
) -> matplotlib.legend.Legend:
    """Place a multi-series legend in the safe band above ``ax`` and lift ``ax.title``.

    Prevents legends from occluding plotted curves or colliding with the subplot
    title. When ``ncol`` is omitted, picks a balanced column count and wraps to
    multiple rows if a single row would exceed the axes width. Automatically
    adjusts ``ax``'s title offset so the title clears the rendered legend box.
    """
    if handles is None and labels is None:
        h_list, l_list = ax.get_legend_handles_labels()
    elif handles is None:
        h_list, _ = ax.get_legend_handles_labels()
        l_list = list(labels or [])
    elif labels is None:
        h_list = list(handles)
        l_list = [str(getattr(h, "get_label", lambda: "")()) for h in h_list]
    else:
        h_list = list(handles)
        l_list = list(labels)

    n_items = max(len(h_list), len(l_list))
    if n_items == 0:
        raise ValueError("place_top_legend requires at least one labeled artist or handle.")

    opts = dict(legend_kwargs)
    explicit_ncol = ncol
    if explicit_ncol is None:
        if "ncols" in opts:
            explicit_ncol = int(opts.pop("ncols"))
        elif "ncol" in opts:
            explicit_ncol = int(opts.pop("ncol"))
    else:
        opts.pop("ncols", None)
        opts.pop("ncol", None)

    if explicit_ncol is not None:
        chosen_ncol = max(1, int(explicit_ncol))
    elif n_items <= 4:
        chosen_ncol = n_items
    elif n_items <= 6:
        chosen_ncol = math.ceil(n_items / 2)
    else:
        chosen_ncol = min(4, math.ceil(n_items / 2))

    opts.setdefault("loc", "lower center")
    opts.setdefault("bbox_to_anchor", (0.5, 1.02))
    opts.setdefault("frameon", True)
    opts.setdefault("fancybox", True)
    opts.setdefault("facecolor", PAPER_BG)
    opts.setdefault("edgecolor", BORDER)
    opts.setdefault("framealpha", 0.95)
    opts.setdefault("fontsize", FS_LEGEND)
    opts.setdefault("columnspacing", 1.2)
    opts.setdefault("handlelength", 2.0)
    opts.setdefault("borderaxespad", 0.0)

    def _build_legend(c: int) -> matplotlib.legend.Legend:
        if h_list and l_list:
            return ax.legend(h_list, l_list, ncols=c, **opts)
        if l_list:
            return ax.legend(l_list, ncols=c, **opts)
        return ax.legend(handles=h_list, ncols=c, **opts)

    fig = ax.figure
    leg = _build_legend(chosen_ncol)

    # If ncol was auto-selected and the legend overflows axes width, wrap cleanly
    # without triggering transient constrained_layout collapse warnings while probing.
    if explicit_ncol is None and chosen_ncol > 1:
        leg.set_in_layout(False)
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        ax_bb = ax.get_window_extent(renderer=renderer)
        leg_bb = leg.get_window_extent(renderer=renderer)
        while chosen_ncol > 1 and leg_bb.width > ax_bb.width * 1.06:
            chosen_ncol = max(1, math.ceil(chosen_ncol / 2))
            leg = _build_legend(chosen_ncol)
            leg.set_in_layout(False)
            fig.canvas.draw()
            renderer = fig.canvas.get_renderer()
            ax_bb = ax.get_window_extent(renderer=renderer)
            leg_bb = leg.get_window_extent(renderer=renderer)
        leg.set_in_layout(True)

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()

    ax_bb = ax.get_window_extent(renderer=renderer)
    leg_bb = leg.get_window_extent(renderer=renderer)
    dpi = float(fig.dpi)

    if pad_title > 1.0:
        min_pad_px = (pad_title - 1.0) * float(ax_bb.height)
    else:
        min_pad_px = max(0.0, pad_title) * float(ax_bb.height)

    leg_above_px = max(0.0, float(leg_bb.y1) - float(ax_bb.y1))
    gap_px = 6.0 * dpi / 72.0
    target_pad_px = max(min_pad_px, leg_above_px + gap_px)
    base_pad_pt = float(plt.rcParams.get("axes.titlepad", 8.0))
    target_pad_pt = max(base_pad_pt, target_pad_px * 72.0 / dpi)

    ax._set_title_offset_trans(target_pad_pt)

    # Confirm actual rendered clearance between legend and any visible axes title.
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    leg_bb = leg.get_window_extent(renderer=renderer)
    visible_titles = [
        t
        for t in (ax.title, ax._left_title, ax._right_title)
        if t.get_visible() and t.get_text().strip()
    ]
    if visible_titles:
        min_title_y0 = min(
            float(t.get_window_extent(renderer=renderer).y0) for t in visible_titles
        )
        min_gap_px = 4.5
        if min_title_y0 < float(leg_bb.y1) + min_gap_px:
            extra_px = (float(leg_bb.y1) + min_gap_px + 1.0) - min_title_y0
            target_pad_pt += extra_px * 72.0 / dpi
            ax._set_title_offset_trans(target_pad_pt)
            fig.canvas.draw()

    return leg


# ---------------------------------------------------------------------------
# 3. 256-color indexed PNG saving & deterministic metadata preservation
# ---------------------------------------------------------------------------
def build_figure_metadata(
    source_script: str,
    figure_filename: str,
    *,
    source_script_path: str | os.PathLike[str] | None = None,
    numerical_report_path: str | os.PathLike[str] | None = None,
    extra: Mapping[str, Any] | None = None,
) -> dict[str, str]:
    """Build standard provenance metadata matching repository quality gates."""
    meta: dict[str, str] = {
        "SourceScript": str(source_script),
        "FigureFilename": Path(figure_filename).name,
    }
    if source_script_path is not None:
        meta["SourceScriptDigest"] = hashlib.sha256(
            Path(source_script_path).read_bytes()
        ).hexdigest()
    if numerical_report_path is not None:
        meta["NumericalReportDigest"] = hashlib.sha256(
            Path(numerical_report_path).read_bytes()
        ).hexdigest()
    if extra:
        for k, v in extra.items():
            if v is not None:
                meta[str(k)] = str(v)
    return meta


def _build_pnginfo(metadata: Mapping[str, Any] | None) -> PngImagePlugin.PngInfo:
    """Convert a metadata dict into a Pillow PngInfo object (tEXt for Latin-1)."""
    pnginfo = PngImagePlugin.PngInfo()
    if not metadata:
        return pnginfo
    for raw_key, raw_val in metadata.items():
        if raw_val is None:
            continue
        key = str(raw_key)
        val = str(raw_val)
        try:
            key.encode("latin-1")
            val.encode("latin-1")
            pnginfo.add_text(key, val)
        except UnicodeEncodeError:
            pnginfo.add_itxt(key, val)
    return pnginfo


def save_book_figure(
    fig: matplotlib.figure.Figure,
    path: str | os.PathLike[str],
    *,
    dpi: int = DEFAULT_DPI,
    quantize: bool = True,
    metadata: Mapping[str, Any] | None = None,
    bbox_inches: str | None = "tight",
    pad_inches: float = 0.12,
    facecolor: str = PAPER_BG,
    close: bool = False,
    strict_layout: bool = False,
) -> Path:
    """Render ``fig`` and save to ``path`` with optional 256-color quantization.

    - When ``strict_layout=True``, runs full Gate A–E visual validation before
      saving and verifies the saved PNG width ``<= MAX_FIGURE_WIDTH`` (9.5 in)
      after writing, raising ``FigureLayoutError`` on any violation.
    - Renders via ``fig.savefig(..., dpi=dpi, facecolor=facecolor)`` to an
      in-memory PNG buffer.
    - When ``quantize=True``, converts to RGB and quantizes to an 8-bit
      paletted ``'P'`` PNG using ``FASTOCTREE`` without dithering.
    - When ``quantize=False`` (e.g. continuous heatmaps/spectrograms), preserves
      full color depth with ``optimize=True, compress_level=9``.
    - Embeds every ``metadata`` key-value pair via Pillow ``PngInfo`` and writes
      atomically via same-directory temp file + ``os.replace``.
    - Remains compatible when ``matplotlib.figure.Figure.savefig`` is
      monkeypatched by ``scripts/make_figures_en.py``.
    """
    if isinstance(dpi, bool) or not isinstance(dpi, int) or dpi <= 0:
        raise ValueError(f"dpi must be a positive int, got {dpi!r}")

    if strict_layout:
        layout_issues = check_figure_text_collisions(fig, strict_gates=True)
        if layout_issues:
            if close:
                plt.close(fig)
            summary = "; ".join(
                f"[{item.get('gate', 'BASE')}/{item['kind']}] {item['detail']}"
                for item in layout_issues[:8]
            )
            extra = (
                f" (+{len(layout_issues) - 8} more)"
                if len(layout_issues) > 8
                else ""
            )
            raise FigureLayoutError(
                f"Figure failed strict_layout Gate A–E check "
                f"({len(layout_issues)} issue(s)): {summary}{extra}"
            )

    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    clean_meta = (
        {str(k): str(v) for k, v in metadata.items() if v is not None}
        if metadata
        else {}
    )

    def _validate_saved_width(target_path: Path) -> None:
        with Image.open(target_path) as saved_img:
            actual_w_in = saved_img.width / float(dpi)
            if actual_w_in > MAX_FIGURE_WIDTH + 1e-6:
                raise FigureLayoutError(
                    f"Saved PNG {target_path.name!r} width {actual_w_in:.2f} in "
                    f"({saved_img.width} px at {dpi} dpi) exceeds "
                    f"MAX_FIGURE_WIDTH={MAX_FIGURE_WIDTH:.2f} in."
                )

    # Preserve compatibility with scripts/make_figures_en.py's monkeypatched savefig.
    if not matplotlib.figure.Figure.savefig.__module__.startswith("matplotlib"):
        try:
            fig.savefig(
                dest,
                dpi=dpi,
                facecolor=facecolor,
                edgecolor="none",
                bbox_inches=bbox_inches,
                pad_inches=pad_inches,
                metadata=clean_meta or None,
            )
            if strict_layout:
                _validate_saved_width(dest)
        finally:
            if close:
                plt.close(fig)
        return dest

    buf = io.BytesIO()
    fig.savefig(
        buf,
        format="png",
        dpi=dpi,
        facecolor=facecolor,
        edgecolor="none",
        bbox_inches=bbox_inches,
        pad_inches=pad_inches,
    )
    buf.seek(0)

    with Image.open(buf) as raw_img:
        if quantize:
            out_img = raw_img.convert("RGB").quantize(
                colors=256,
                method=Image.Quantize.FASTOCTREE,
                dither=Image.Dither.NONE,
            )
        else:
            if raw_img.mode == "RGBA":
                alpha_min, _ = raw_img.getchannel("A").getextrema()
                out_img = raw_img.copy() if alpha_min < 255 else raw_img.convert("RGB")
            else:
                out_img = raw_img.convert("RGB")

    pnginfo = _build_pnginfo(clean_meta)

    tmp_fd, tmp_name = tempfile.mkstemp(
        prefix=f".{dest.name}.",
        suffix=".tmp",
        dir=str(dest.parent),
    )
    os.close(tmp_fd)
    try:
        out_img.save(
            tmp_name,
            format="PNG",
            pnginfo=pnginfo,
            dpi=(dpi, dpi),
            optimize=True,
            compress_level=9,
        )
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, dest)
        if strict_layout:
            _validate_saved_width(dest)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise
    finally:
        if close:
            plt.close(fig)

    return dest


# ---------------------------------------------------------------------------
# 4. Automated text collision & canvas-bounds inspection
# ---------------------------------------------------------------------------
def _collect_hidden_tick_label_ids(fig: matplotlib.figure.Figure) -> set[int]:
    """Identify Matplotlib buffered/inactive tick label artists not rendered on screen.

    Matplotlib maintains extra Tick objects outside the visible view interval whose
    ``tick.get_visible()`` is False (or ``label1On``/``label2On`` is False) even
    though the nested ``tick.label1.get_visible()`` remains True.
    """
    hidden: set[int] = set()
    for ax in fig.axes:
        axes_hidden = (not ax.get_visible()) or (not ax.axison)
        for axis in (ax.xaxis, ax.yaxis):
            axis_hidden = axes_hidden or (not axis.get_visible())
            lo, hi = axis.get_view_interval()
            if lo > hi:
                lo, hi = hi, lo
            span = abs(hi - lo)
            eps = max(1e-9, span * 1e-6)
            for tick in list(axis.get_major_ticks()) + list(axis.get_minor_ticks()):
                loc = tick.get_loc()
                in_view = (
                    isinstance(loc, (int, float))
                    and math.isfinite(loc)
                    and (lo - eps <= loc <= hi + eps)
                )
                tick_active = (not axis_hidden) and tick.get_visible() and in_view
                if not tick_active:
                    hidden.add(id(tick.label1))
                    hidden.add(id(tick.label2))
    return hidden


def _is_effectively_visible_text(
    artist: mtext.Text,
    hidden_tick_ids: set[int],
) -> bool:
    """Return True if ``artist`` is a visible, non-empty rendered Text item."""
    if id(artist) in hidden_tick_ids:
        return False
    if not artist.get_visible():
        return False
    text_val = artist.get_text()
    if not text_val or not text_val.strip():
        return False
    alpha = artist.get_alpha()
    if alpha is not None and alpha <= 0.0:
        return False

    ax = artist.axes
    if ax is not None:
        if not ax.get_visible():
            return False
        if not ax.axison:
            for axis in (ax.xaxis, ax.yaxis):
                if artist is axis.get_offset_text() or artist is axis.label:
                    return False
        else:
            for axis in (ax.xaxis, ax.yaxis):
                if not axis.get_visible() and (
                    artist is axis.get_offset_text() or artist is axis.label
                ):
                    return False
        legend = ax.get_legend()
        if legend is not None and not legend.get_visible():
            if artist in legend.get_texts() or artist is legend.get_title():
                return False

    return True


def _artist_label(artist: mtext.Text) -> str:
    """Compact single-line representation of a Text artist for diagnostics."""
    return " ".join(artist.get_text().split())


_DOUBLE_SPACE_RE = re.compile(r" {2,}")


def _bbox_tuple(bbox: Any) -> tuple[float, float, float, float] | None:
    """Extract finite positive-area ``(x0, y0, x1, y1)`` from a Matplotlib Bbox."""
    try:
        coords = (float(bbox.x0), float(bbox.y0), float(bbox.x1), float(bbox.y1))
    except Exception:
        return None
    if not all(math.isfinite(c) for c in coords):
        return None
    if coords[2] <= coords[0] or coords[3] <= coords[1]:
        return None
    return coords


def _effective_text_bbox(
    artist: mtext.Text,
    renderer: Any,
    raw_coords: tuple[float, float, float, float],
) -> tuple[float, float, float, float]:
    """Prefer visible ``bbox_patch`` window extent (unioned with text glyphs)."""
    patch = artist.get_bbox_patch()
    if patch is not None and patch.get_visible():
        alpha = patch.get_alpha()
        if alpha is None or alpha > 0.0:
            try:
                p_coords = _bbox_tuple(patch.get_window_extent(renderer=renderer))
            except Exception:
                p_coords = None
            if p_coords is not None:
                return (
                    min(raw_coords[0], p_coords[0]),
                    min(raw_coords[1], p_coords[1]),
                    max(raw_coords[2], p_coords[2]),
                    max(raw_coords[3], p_coords[3]),
                )
    return raw_coords


def _inset_box(
    box: tuple[float, float, float, float],
    inset_px: float,
) -> tuple[float, float, float, float]:
    """Shrink ``box`` inward by up to ``inset_px`` while keeping positive area."""
    x0, y0, x1, y1 = box
    dx = min(inset_px, max(0.0, (x1 - x0) * 0.25))
    dy = min(inset_px, max(0.0, (y1 - y0) * 0.25))
    return (x0 + dx, y0 + dy, x1 - dx, y1 - dy)


def _clip_segment_to_box(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    box: tuple[float, float, float, float],
) -> tuple[float, float, float, float] | None:
    """Liang-Barsky clip of segment (x0,y0)-(x1,y1) to ``box``=(bx0,by0,bx1,by1)."""
    bx0, by0, bx1, by1 = box
    dx = x1 - x0
    dy = y1 - y0
    t0 = 0.0
    t1 = 1.0
    for p, q in (
        (-dx, x0 - bx0),
        (dx, bx1 - x0),
        (-dy, y0 - by0),
        (dy, by1 - y0),
    ):
        if p == 0.0:
            if q < 0.0:
                return None
        else:
            r = q / p
            if p < 0.0:
                if r > t1:
                    return None
                if r > t0:
                    t0 = r
            else:
                if r < t0:
                    return None
                if r < t1:
                    t1 = r
    if t1 < t0:
        return None
    return (x0 + t0 * dx, y0 + t0 * dy, x0 + t1 * dx, y0 + t1 * dy)


def _polyline_box_intersection_px(
    pts: np.ndarray,
    box: tuple[float, float, float, float],
    *,
    clip_box: tuple[float, float, float, float] | None = None,
) -> float:
    """Return total display-pixel length of polyline ``pts`` inside ``box``."""
    if pts.ndim != 2 or pts.shape[0] < 2 or pts.shape[1] < 2:
        return 0.0
    xs = pts[:, 0]
    ys = pts[:, 1]
    finite = np.isfinite(xs) & np.isfinite(ys)
    valid_seg = finite[:-1] & finite[1:]
    if not np.any(valid_seg):
        return 0.0

    x0s = xs[:-1][valid_seg]
    y0s = ys[:-1][valid_seg]
    x1s = xs[1:][valid_seg]
    y1s = ys[1:][valid_seg]

    bx0, by0, bx1, by1 = box
    cand = (
        (np.maximum(x0s, x1s) >= bx0)
        & (np.minimum(x0s, x1s) <= bx1)
        & (np.maximum(y0s, y1s) >= by0)
        & (np.minimum(y0s, y1s) <= by1)
    )
    if not np.any(cand):
        return 0.0

    total = 0.0
    for sx0, sy0, sx1, sy1 in zip(x0s[cand], y0s[cand], x1s[cand], y1s[cand]):
        if clip_box is not None:
            clipped = _clip_segment_to_box(
                float(sx0), float(sy0), float(sx1), float(sy1), clip_box
            )
            if clipped is None:
                continue
            sx0, sy0, sx1, sy1 = clipped
        inside = _clip_segment_to_box(
            float(sx0), float(sy0), float(sx1), float(sy1), box
        )
        if inside is not None:
            total += math.hypot(inside[2] - inside[0], inside[3] - inside[1])
    return total


def _has_opaque_light_bbox(artist: mtext.Text) -> bool:
    """Return True if ``artist`` has an opaque light/white backing bbox_patch."""
    patch = artist.get_bbox_patch()
    if patch is None or not patch.get_visible():
        return False
    p_alpha = patch.get_alpha()
    if p_alpha is not None and p_alpha < 0.85:
        return False
    try:
        fc_rgba = mcolors.to_rgba(patch.get_facecolor())
    except Exception:
        return False
    eff_alpha = fc_rgba[3] if p_alpha is None else min(fc_rgba[3], float(p_alpha))
    if eff_alpha < 0.85:
        return False
    luminance = 0.2126 * fc_rgba[0] + 0.7152 * fc_rgba[1] + 0.0722 * fc_rgba[2]
    return luminance >= 0.82


def _collect_structural_text_ids(
    fig: matplotlib.figure.Figure,
) -> tuple[set[int], set[int]]:
    """Return ``(title_or_axis_chrome_ids, legend_text_ids)`` for role filtering."""
    chrome_ids: set[int] = set()
    legend_text_ids: set[int] = set()

    suptitle = getattr(fig, "_suptitle", None)
    if suptitle is not None:
        chrome_ids.add(id(suptitle))
    for sup_attr in ("_supxlabel", "_supylabel"):
        sup_obj = getattr(fig, sup_attr, None)
        if sup_obj is not None:
            chrome_ids.add(id(sup_obj))

    for leg in list(fig.legends):
        for t in leg.get_texts():
            legend_text_ids.add(id(t))
        if leg.get_title() is not None:
            legend_text_ids.add(id(leg.get_title()))

    for ax in fig.axes:
        for title_art in (ax.title, ax._left_title, ax._right_title):
            chrome_ids.add(id(title_art))
        for axis in (ax.xaxis, ax.yaxis):
            chrome_ids.add(id(axis.label))
            chrome_ids.add(id(axis.get_offset_text()))
            for tick in list(axis.get_major_ticks()) + list(axis.get_minor_ticks()):
                chrome_ids.add(id(tick.label1))
                chrome_ids.add(id(tick.label2))
        leg = ax.get_legend()
        if leg is not None:
            for t in leg.get_texts():
                legend_text_ids.add(id(t))
            if leg.get_title() is not None:
                legend_text_ids.add(id(leg.get_title()))

    return chrome_ids, legend_text_ids


def _arrow_display_polylines(arrow: mpatches.FancyArrowPatch) -> list[np.ndarray]:
    """Extract display-coordinate open/closed polylines for a ``FancyArrowPatch``."""
    polylines: list[np.ndarray] = []
    try:
        if hasattr(arrow, "_get_path_in_displaycoord"):
            paths, _ = arrow._get_path_in_displaycoord()
            path_list = paths if isinstance(paths, list) else [paths]
            for sub in path_list:
                for poly in sub.to_polygons(closed_only=False):
                    if len(poly) >= 2:
                        polylines.append(np.asarray(poly, dtype=float))
            if polylines:
                return polylines
    except Exception:
        pass
    try:
        disp_path = arrow.get_path().transformed(arrow.get_transform())
        for poly in disp_path.to_polygons(closed_only=False):
            if len(poly) >= 2:
                polylines.append(np.asarray(poly, dtype=float))
    except Exception:
        pass
    return polylines


def _is_background_span_patch(
    patch: mpatches.Patch,
    ax: plt.Axes,
    patch_coords: tuple[float, float, float, float],
    ax_coords: tuple[float, float, float, float] | None,
) -> bool:
    """Detect translucent full-axis ``axvspan``/``axhspan`` highlight strips."""
    if ax_coords is None:
        return False
    tr = patch.get_transform()
    is_blended = isinstance(tr, mtransforms.BlendedGenericTransform)
    if not is_blended:
        return False
    p_alpha = patch.get_alpha()
    try:
        fc_alpha = mcolors.to_rgba(patch.get_facecolor())[3]
        ec_alpha = mcolors.to_rgba(patch.get_edgecolor())[3]
    except Exception:
        return False
    eff_fc_alpha = fc_alpha if p_alpha is None else min(fc_alpha, float(p_alpha))
    eff_ec_alpha = ec_alpha if p_alpha is None else min(ec_alpha, float(p_alpha))
    ax_w = ax_coords[2] - ax_coords[0]
    ax_h = ax_coords[3] - ax_coords[1]
    pw = patch_coords[2] - patch_coords[0]
    ph = patch_coords[3] - patch_coords[1]
    full_span = (ph >= 0.95 * ax_h) or (pw >= 0.95 * ax_w)
    return full_span and eff_fc_alpha <= 0.35 and (eff_ec_alpha <= 0.05 or patch.get_linewidth() <= 0.0)


def check_figure_text_collisions(
    fig: matplotlib.figure.Figure,
    min_margin_px: float = 2.0,
    min_overlap_ratio: float | None = None,
    *,
    strict_gates: bool = False,
    pad_px: float | None = None,
    gates: Sequence[str] | set[str] | None = None,
    a4_width_in: float = A4_TEXT_WIDTH_IN,
    min_a4_pt: float = MIN_A4_FONT_PT,
    min_font_pt: float = MIN_RAW_FONT_PT,
) -> list[dict[str, Any]]:
    """Inspect all visible Text/Legend artists for collisions and Gate A–E rules.

    Calls ``fig.canvas.draw()`` first so layout and lazy tick labels are realized.
    Backward-compatible defaults run base ``out_of_bounds`` and pairwise
    ``overlap`` checks (using ``bbox_patch`` outer extents when present).

    When ``strict_gates=True`` (or explicit ``gates`` are specified):
    - Tightens default ``min_overlap_ratio`` to ``0.03`` and ``pad_px`` to ``1.5``.
    - **Gate A** (``text_overflow_patch``): any Text whose center falls inside a
      ``Rectangle``/``FancyBboxPatch`` must stay within that patch (<= 1.5 px).
    - **Gate B** (``artist_collision``): non-white-backed annotation Text and
      ``Legend`` outer frames must not significantly intersect ``Line2D`` curves,
      ``FancyArrowPatch`` arrows, ``BarContainer`` bars, or visible ``Spine``s.
    - **Gate C** (``clipped_by_axes``, ``legend_title_collision``): detects
      visible ``clip_on=True`` text partially clipped > 2 px by its clip box,
      and ``Legend`` colliding with ``ax.title`` or ``fig.suptitle``.
    - **Gate D** (``font_hierarchy``, ``font_too_small``): checks
      ``suptitle.fontsize > max(ax.title.fontsize)`` when both exist, and enforces
      A4-scaled equivalent font size >= 7.0 pt (at 6.5 in width) and raw >= 8.5 pt.
    - **Gate E** (``typography_hygiene``): flags raw ASCII arrows ``->`` and
      redundant consecutive double spaces in visible figure text.
    """
    eff_overlap_ratio = (
        STRICT_OVERLAP_RATIO if strict_gates else 0.12
    ) if min_overlap_ratio is None else float(min_overlap_ratio)
    if eff_overlap_ratio <= 0.0 or eff_overlap_ratio > 1.0:
        raise ValueError(
            f"min_overlap_ratio must be in (0, 1], got {eff_overlap_ratio!r}"
        )

    eff_pad_px = (
        STRICT_PAD_PX if strict_gates else 0.0
    ) if pad_px is None else float(pad_px)
    if eff_pad_px < 0.0:
        raise ValueError(f"pad_px must be non-negative, got {eff_pad_px!r}")

    if gates is None:
        active_gates = set(ALL_VISUAL_GATES) if strict_gates else set()
    else:
        active_gates = {str(g).strip().upper() for g in gates}
        unknown = active_gates - set(ALL_VISUAL_GATES)
        if unknown:
            raise ValueError(
                f"Unknown gate(s): {sorted(unknown)}; expected subset of {ALL_VISUAL_GATES}"
            )

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    fig_w, fig_h = map(float, fig.canvas.get_width_height())
    hidden_tick_ids = _collect_hidden_tick_label_ids(fig)
    chrome_ids, legend_text_ids = _collect_structural_text_ids(fig)

    seen_ids: set[int] = set()
    # (artist, label, raw_bbox, eff_bbox)
    entries: list[
        tuple[
            mtext.Text,
            str,
            tuple[float, float, float, float],
            tuple[float, float, float, float],
        ]
    ] = []
    own_bbox_patch_ids: set[int] = set()

    for artist in fig.findobj(mtext.Text, include_self=True):
        art_id = id(artist)
        if art_id in seen_ids:
            continue
        seen_ids.add(art_id)

        if not _is_effectively_visible_text(artist, hidden_tick_ids):
            continue

        try:
            bbox = artist.get_window_extent(renderer=renderer)
        except Exception:
            continue

        raw_coords = _bbox_tuple(bbox)
        if raw_coords is None:
            continue

        # Ignore text that is explicitly clipped and completely outside its clip box.
        if artist.get_clip_on():
            clip_box = artist.get_clip_box()
            if clip_box is not None:
                if (
                    raw_coords[2] <= clip_box.x0
                    or raw_coords[0] >= clip_box.x1
                    or raw_coords[3] <= clip_box.y0
                    or raw_coords[1] >= clip_box.y1
                ):
                    continue

        eff_coords = _effective_text_bbox(artist, renderer, raw_coords)
        bpatch = artist.get_bbox_patch()
        if bpatch is not None:
            own_bbox_patch_ids.add(id(bpatch))

        entries.append((artist, _artist_label(artist), raw_coords, eff_coords))

    issues: list[dict[str, Any]] = []

    # 1. Canvas boundary checks (using upgraded bbox_patch outer extent)
    for _, label, _, (x0, y0, x1, y1) in entries:
        edges: list[str] = []
        if x0 < min_margin_px:
            edges.append("left")
        if x1 > fig_w - min_margin_px:
            edges.append("right")
        if y0 < min_margin_px:
            edges.append("bottom")
        if y1 > fig_h - min_margin_px:
            edges.append("top")
        if edges:
            issues.append(
                {
                    "kind": "out_of_bounds",
                    "text": label,
                    "edges": edges,
                    "bbox": (round(x0, 2), round(y0, 2), round(x1, 2), round(y1, 2)),
                    "figure_size": (round(fig_w, 2), round(fig_h, 2)),
                    "detail": (
                        f"Text {label!r} breaches canvas {', '.join(edges)} margin "
                        f"(bbox=({x0:.1f}, {y0:.1f}, {x1:.1f}, {y1:.1f}), "
                        f"canvas={fig_w:.0f}x{fig_h:.0f}, min_margin_px={min_margin_px})"
                    ),
                }
            )

    # 2. Pairwise text overlap checks (with bbox_patch + pad_px clearance protection)
    half_pad = eff_pad_px * 0.5
    n = len(entries)
    for i in range(n):
        _, label_a, _, (ax0, ay0, ax1, ay1) = entries[i]
        pax0, pay0, pax1, pay1 = ax0 - half_pad, ay0 - half_pad, ax1 + half_pad, ay1 + half_pad
        area_a = (pax1 - pax0) * (pay1 - pay0)
        for j in range(i + 1, n):
            _, label_b, _, (bx0, by0, bx1, by1) = entries[j]
            pbx0, pby0, pbx1, pby1 = bx0 - half_pad, by0 - half_pad, bx1 + half_pad, by1 + half_pad
            ix0 = max(pax0, pbx0)
            iy0 = max(pay0, pby0)
            ix1 = min(pax1, pbx1)
            iy1 = min(pay1, pby1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            inter_area = (ix1 - ix0) * (iy1 - iy0)
            area_b = (pbx1 - pbx0) * (pby1 - pby0)
            min_area = min(area_a, area_b)
            if min_area <= 0.0:
                continue
            ratio = inter_area / min_area
            if ratio >= eff_overlap_ratio:
                issues.append(
                    {
                        "kind": "overlap",
                        "text_a": label_a,
                        "text_b": label_b,
                        "overlap_ratio": round(ratio, 4),
                        "bbox_a": (round(ax0, 2), round(ay0, 2), round(ax1, 2), round(ay1, 2)),
                        "bbox_b": (round(bx0, 2), round(by0, 2), round(bx1, 2), round(by1, 2)),
                        "detail": (
                            f"Text {label_a!r} overlaps {label_b!r} "
                            f"(ratio={ratio:.2f} >= {eff_overlap_ratio:.2f}, pad_px={eff_pad_px:.1f})"
                        ),
                    }
                )

    # 3. Gate A: Text-in-Patch containment check (> 1.5 px overflow)
    if "A" in active_gates:
        gate_a_tol_px = 1.5
        candidate_patches: list[
            tuple[plt.Axes | None, mpatches.Patch, tuple[float, float, float, float]]
        ] = []
        for ax in fig.axes:
            if not ax.get_visible():
                continue
            ax_coords = _bbox_tuple(ax.get_window_extent(renderer=renderer))
            for patch in ax.patches:
                if not isinstance(patch, (mpatches.Rectangle, mpatches.FancyBboxPatch)):
                    continue
                if patch is ax.patch or id(patch) in own_bbox_patch_ids:
                    continue
                if not patch.get_visible():
                    continue
                p_alpha = patch.get_alpha()
                if p_alpha is not None and p_alpha <= 0.0:
                    continue
                p_coords = _bbox_tuple(patch.get_window_extent(renderer=renderer))
                if p_coords is None:
                    continue
                if _is_background_span_patch(patch, ax, p_coords, ax_coords):
                    continue
                candidate_patches.append((ax, patch, p_coords))

        for patch in fig.patches:
            if not isinstance(patch, (mpatches.Rectangle, mpatches.FancyBboxPatch)):
                continue
            if patch is fig.patch or id(patch) in own_bbox_patch_ids:
                continue
            if not patch.get_visible():
                continue
            p_alpha = patch.get_alpha()
            if p_alpha is not None and p_alpha <= 0.0:
                continue
            p_coords = _bbox_tuple(patch.get_window_extent(renderer=renderer))
            if p_coords is not None:
                candidate_patches.append((None, patch, p_coords))

        for artist, label, raw_coords, _ in entries:
            if id(artist) in chrome_ids or id(artist) in legend_text_ids:
                continue
            tx0, ty0, tx1, ty1 = raw_coords
            tcx = 0.5 * (tx0 + tx1)
            tcy = 0.5 * (ty0 + ty1)
            for p_ax, patch, (px0, py0, px1, py1) in candidate_patches:
                if p_ax is not None and artist.axes is not None and p_ax is not artist.axes:
                    continue
                if not (px0 <= tcx <= px1 and py0 <= tcy <= py1):
                    continue
                over_left = px0 - tx0
                over_right = tx1 - px1
                over_bottom = py0 - ty0
                over_top = ty1 - py1
                overflow_edges: list[str] = []
                if over_left > gate_a_tol_px:
                    overflow_edges.append("left")
                if over_right > gate_a_tol_px:
                    overflow_edges.append("right")
                if over_bottom > gate_a_tol_px:
                    overflow_edges.append("bottom")
                if over_top > gate_a_tol_px:
                    overflow_edges.append("top")
                if overflow_edges:
                    max_over = max(over_left, over_right, over_bottom, over_top)
                    issues.append(
                        {
                            "kind": "text_overflow_patch",
                            "gate": "A",
                            "text": label,
                            "edges": overflow_edges,
                            "overflow_px": round(max_over, 2),
                            "text_bbox": tuple(round(v, 2) for v in raw_coords),
                            "patch_bbox": (round(px0, 2), round(py0, 2), round(px1, 2), round(py1, 2)),
                            "detail": (
                                f"Text {label!r} overflows enclosing {type(patch).__name__} "
                                f"on {', '.join(overflow_edges)} by {max_over:.1f} px (> {gate_a_tol_px} px)"
                            ),
                        }
                    )

    # 4. Gate B: Text / Legend vs Line2D / FancyArrowPatch / BarContainer / Spine
    if "B" in active_gates:
        for ax in fig.axes:
            if not ax.get_visible():
                continue
            ax_coords = _bbox_tuple(ax.get_window_extent(renderer=renderer))

            # Gather subjects in this axes: non-white-backed annotation texts & legend
            # (subject_kind, subject_artist, label, bbox_coords)
            subjects: list[
                tuple[str, Any, str, tuple[float, float, float, float]]
            ] = []
            for artist, label, raw_coords, eff_coords in entries:
                if artist.axes is not ax:
                    continue
                if id(artist) in chrome_ids or id(artist) in legend_text_ids:
                    continue
                if _has_opaque_light_bbox(artist):
                    continue
                subjects.append(("text", artist, label, raw_coords))

            leg = ax.get_legend()
            if leg is not None and leg.get_visible():
                leg_coords = _bbox_tuple(leg.get_window_extent(renderer=renderer))
                if leg_coords is not None:
                    leg_labels = ", ".join(
                        _artist_label(t) for t in leg.get_texts() if t.get_text().strip()
                    )
                    subjects.append(("legend", leg, f"Legend({leg_labels})", leg_coords))

            for fleg in fig.legends:
                if not fleg.get_visible():
                    continue
                fleg_coords = _bbox_tuple(fleg.get_window_extent(renderer=renderer))
                if fleg_coords is None:
                    continue
                if ax_coords is not None and (
                    fleg_coords[2] <= ax_coords[0]
                    or fleg_coords[0] >= ax_coords[2]
                    or fleg_coords[3] <= ax_coords[1]
                    or fleg_coords[1] >= ax_coords[3]
                ):
                    continue
                leg_labels = ", ".join(
                    _artist_label(t) for t in fleg.get_texts() if t.get_text().strip()
                )
                subjects.append(("legend", fleg, f"Legend({leg_labels})", fleg_coords))

            if not subjects:
                continue

            # Pre-extract obstacles for this axes
            # (a) Visible Line2D curves
            line_obstacles: list[
                tuple[mlines.Line2D, np.ndarray, tuple[float, float, float, float] | None, bool]
            ] = []
            for line in ax.lines:
                if not line.get_visible():
                    continue
                alpha = line.get_alpha()
                if alpha is not None and alpha <= 0.0:
                    continue
                try:
                    xy = np.asarray(line.get_xydata(), dtype=float)
                    if xy.ndim != 2 or xy.shape[0] == 0:
                        continue
                    disp_pts = np.asarray(line.get_transform().transform(xy), dtype=float)
                except Exception:
                    continue
                clip_coords = None
                if line.get_clip_on():
                    cb = line.get_clip_box()
                    clip_coords = _bbox_tuple(cb) if cb is not None else ax_coords
                has_line = str(line.get_linestyle()).strip().lower() not in ("none", "")
                line_obstacles.append((line, disp_pts, clip_coords, has_line))

            # (b) Visible FancyArrowPatches (standalone + annotation arrows)
            arrow_obstacles: list[
                tuple[mpatches.FancyArrowPatch, Any | None, list[np.ndarray]]
            ] = []
            seen_arrows: set[int] = set()
            for patch in ax.patches:
                if isinstance(patch, mpatches.FancyArrowPatch) and patch.get_visible():
                    if id(patch) not in seen_arrows:
                        seen_arrows.add(id(patch))
                        polys = _arrow_display_polylines(patch)
                        if polys:
                            arrow_obstacles.append((patch, None, polys))
            for txt_art in ax.texts:
                if isinstance(txt_art, mtext.Annotation) and txt_art.get_visible():
                    ap = txt_art.arrow_patch
                    if (
                        isinstance(ap, mpatches.FancyArrowPatch)
                        and ap.get_visible()
                        and id(ap) not in seen_arrows
                    ):
                        seen_arrows.add(id(ap))
                        polys = _arrow_display_polylines(ap)
                        if polys:
                            arrow_obstacles.append((ap, txt_art, polys))

            # (c) Visible BarContainer bars
            bar_obstacles: list[tuple[mpatches.Rectangle, tuple[float, float, float, float]]] = []
            for container in ax.containers:
                if not isinstance(container, mcontainer.BarContainer):
                    continue
                for bar in container.patches:
                    if not isinstance(bar, mpatches.Rectangle) or not bar.get_visible():
                        continue
                    b_coords = _bbox_tuple(bar.get_window_extent(renderer=renderer))
                    if b_coords is not None:
                        bar_obstacles.append((bar, b_coords))

            # (d) Visible Spines
            spine_obstacles: list[tuple[str, list[np.ndarray]]] = []
            if ax.axison:
                for spine_name, spine in ax.spines.items():
                    if not spine.get_visible():
                        continue
                    try:
                        sp_path = spine.get_path().transformed(spine.get_transform())
                        sp_polys = [
                            np.asarray(p, dtype=float)
                            for p in sp_path.to_polygons(closed_only=False)
                            if len(p) >= 2
                        ]
                    except Exception:
                        continue
                    if sp_polys:
                        spine_obstacles.append((spine_name, sp_polys))

            # Check each subject against all 4 obstacle families
            for subj_kind, subj_art, subj_label, subj_box in subjects:
                inner_box = _inset_box(subj_box, 1.5)
                bw = subj_box[2] - subj_box[0]
                bh = subj_box[3] - subj_box[1]
                min_line_px = 8.0 if subj_kind == "legend" else min(6.0, 0.25 * min(bw, bh))
                min_arrow_px = 6.0 if subj_kind == "legend" else min(5.0, 0.25 * min(bw, bh))

                # vs Line2D
                for line, disp_pts, clip_coords, has_line in line_obstacles:
                    if has_line:
                        inter_len = _polyline_box_intersection_px(
                            disp_pts, inner_box, clip_box=clip_coords
                        )
                        if inter_len >= min_line_px:
                            issues.append(
                                {
                                    "kind": "artist_collision",
                                    "gate": "B",
                                    "subject_kind": subj_kind,
                                    "obstacle_kind": "line",
                                    "text": subj_label,
                                    "intersection_px": round(inter_len, 2),
                                    "bbox": tuple(round(v, 2) for v in subj_box),
                                    "detail": (
                                        f"{subj_kind.capitalize()} {subj_label!r} intersects "
                                        f"Line2D ({line.get_label()!r}) for {inter_len:.1f} px"
                                    ),
                                }
                            )
                            break
                    else:
                        # Marker-only Line2D: check if markers sit inside inner_box
                        xs, ys = disp_pts[:, 0], disp_pts[:, 1]
                        in_box = (
                            np.isfinite(xs)
                            & np.isfinite(ys)
                            & (xs >= inner_box[0])
                            & (xs <= inner_box[2])
                            & (ys >= inner_box[1])
                            & (ys <= inner_box[3])
                        )
                        if clip_coords is not None:
                            in_box &= (
                                (xs >= clip_coords[0])
                                & (xs <= clip_coords[2])
                                & (ys >= clip_coords[1])
                                & (ys <= clip_coords[3])
                            )
                        n_hits = int(np.sum(in_box))
                        if n_hits > 0:
                            issues.append(
                                {
                                    "kind": "artist_collision",
                                    "gate": "B",
                                    "subject_kind": subj_kind,
                                    "obstacle_kind": "line",
                                    "text": subj_label,
                                    "marker_hits": n_hits,
                                    "bbox": tuple(round(v, 2) for v in subj_box),
                                    "detail": (
                                        f"{subj_kind.capitalize()} {subj_label!r} covers "
                                        f"{n_hits} marker(s) of Line2D ({line.get_label()!r})"
                                    ),
                                }
                            )
                            break

                # vs FancyArrowPatch
                for arrow, owner_ann, polys in arrow_obstacles:
                    if owner_ann is not None and owner_ann is subj_art:
                        continue
                    inter_len = sum(
                        _polyline_box_intersection_px(poly, inner_box) for poly in polys
                    )
                    if inter_len >= min_arrow_px:
                        issues.append(
                            {
                                "kind": "artist_collision",
                                "gate": "B",
                                "subject_kind": subj_kind,
                                "obstacle_kind": "arrow",
                                "text": subj_label,
                                "intersection_px": round(inter_len, 2),
                                "bbox": tuple(round(v, 2) for v in subj_box),
                                "detail": (
                                    f"{subj_kind.capitalize()} {subj_label!r} intersects "
                                    f"FancyArrowPatch for {inter_len:.1f} px"
                                ),
                            }
                        )
                        break

                # vs BarContainer bars
                subj_area = bw * bh
                for _, (bx0, by0, bx1, by1) in bar_obstacles:
                    ix0 = max(subj_box[0], bx0)
                    iy0 = max(subj_box[1], by0)
                    ix1 = min(subj_box[2], bx1)
                    iy1 = min(subj_box[3], by1)
                    if ix1 <= ix0 or iy1 <= iy0:
                        continue
                    inter_area = (ix1 - ix0) * (iy1 - iy0)
                    bar_area = (bx1 - bx0) * (by1 - by0)
                    ratio = inter_area / max(1e-9, min(subj_area, bar_area))
                    if ratio >= 0.05:
                        issues.append(
                            {
                                "kind": "artist_collision",
                                "gate": "B",
                                "subject_kind": subj_kind,
                                "obstacle_kind": "bar",
                                "text": subj_label,
                                "overlap_ratio": round(ratio, 4),
                                "bbox": tuple(round(v, 2) for v in subj_box),
                                "detail": (
                                    f"{subj_kind.capitalize()} {subj_label!r} overlaps "
                                    f"bar Rectangle (ratio={ratio:.2f})"
                                ),
                            }
                        )
                        break

                # vs visible Spines
                for spine_name, sp_polys in spine_obstacles:
                    inter_len = sum(
                        _polyline_box_intersection_px(poly, inner_box) for poly in sp_polys
                    )
                    if inter_len >= 4.0:
                        issues.append(
                            {
                                "kind": "artist_collision",
                                "gate": "B",
                                "subject_kind": subj_kind,
                                "obstacle_kind": "spine",
                                "spine": spine_name,
                                "text": subj_label,
                                "intersection_px": round(inter_len, 2),
                                "bbox": tuple(round(v, 2) for v in subj_box),
                                "detail": (
                                    f"{subj_kind.capitalize()} {subj_label!r} crosses "
                                    f"{spine_name!r} spine for {inter_len:.1f} px"
                                ),
                            }
                        )
                        break

    # 5. Gate C: clip_on=True axes partial clipping (> 2 px) + Legend vs Title collision
    if "C" in active_gates:
        clip_tol_px = 2.0
        for artist, label, raw_coords, _ in entries:
            if not artist.get_clip_on():
                continue
            clip_box = artist.get_clip_box()
            if clip_box is None:
                continue
            cb = _bbox_tuple(clip_box)
            if cb is None:
                continue
            x0, y0, x1, y1 = raw_coords
            cx0, cy0, cx1, cy1 = cb
            clip_edges: list[str] = []
            over_l = cx0 - x0
            over_r = x1 - cx1
            over_b = cy0 - y0
            over_t = y1 - cy1
            if over_l > clip_tol_px:
                clip_edges.append("left")
            if over_r > clip_tol_px:
                clip_edges.append("right")
            if over_b > clip_tol_px:
                clip_edges.append("bottom")
            if over_t > clip_tol_px:
                clip_edges.append("top")
            if clip_edges:
                max_over = max(over_l, over_r, over_b, over_t)
                issues.append(
                    {
                        "kind": "clipped_by_axes",
                        "gate": "C",
                        "text": label,
                        "edges": clip_edges,
                        "overflow_px": round(max_over, 2),
                        "bbox": tuple(round(v, 2) for v in raw_coords),
                        "clip_bbox": tuple(round(v, 2) for v in cb),
                        "detail": (
                            f"clip_on=True text {label!r} is partially clipped on "
                            f"{', '.join(clip_edges)} by {max_over:.1f} px (> {clip_tol_px} px)"
                        ),
                    }
                )

        # Collect visible legends and check against visible titles & suptitle
        all_titles: list[tuple[plt.Axes | None, mtext.Text, str, tuple[float, float, float, float]]] = []
        suptitle = getattr(fig, "_suptitle", None)
        if suptitle is not None and _is_effectively_visible_text(suptitle, hidden_tick_ids):
            sb = _bbox_tuple(suptitle.get_window_extent(renderer=renderer))
            if sb is not None:
                all_titles.append((None, suptitle, _artist_label(suptitle), sb))
        for ax in fig.axes:
            if not ax.get_visible():
                continue
            for t_art in (ax.title, ax._left_title, ax._right_title):
                if _is_effectively_visible_text(t_art, hidden_tick_ids):
                    tb = _bbox_tuple(t_art.get_window_extent(renderer=renderer))
                    if tb is not None:
                        all_titles.append((ax, t_art, _artist_label(t_art), tb))

        legends_to_check: list[tuple[plt.Axes | None, Any, tuple[float, float, float, float]]] = []
        for ax in fig.axes:
            if not ax.get_visible():
                continue
            leg = ax.get_legend()
            if leg is not None and leg.get_visible():
                lb = _bbox_tuple(leg.get_window_extent(renderer=renderer))
                if lb is not None:
                    legends_to_check.append((ax, leg, lb))
        for leg in fig.legends:
            if leg.get_visible():
                lb = _bbox_tuple(leg.get_window_extent(renderer=renderer))
                if lb is not None:
                    legends_to_check.append((None, leg, lb))

        for _, _, (lx0, ly0, lx1, ly1) in legends_to_check:
            for _, _, t_label, (tx0, ty0, tx1, ty1) in all_titles:
                ix0 = max(lx0, tx0)
                iy0 = max(ly0, ty0)
                ix1 = min(lx1, tx1)
                iy1 = min(ly1, ty1)
                if ix1 > ix0 and iy1 > iy0 and (ix1 - ix0) * (iy1 - iy0) > 1.0:
                    issues.append(
                        {
                            "kind": "legend_title_collision",
                            "gate": "C",
                            "title": t_label,
                            "legend_bbox": (round(lx0, 2), round(ly0, 2), round(lx1, 2), round(ly1, 2)),
                            "title_bbox": (round(tx0, 2), round(ty0, 2), round(tx1, 2), round(ty1, 2)),
                            "detail": (
                                f"Legend collides with title {t_label!r} "
                                f"(legend=({lx0:.1f}, {ly0:.1f}, {lx1:.1f}, {ly1:.1f}), "
                                f"title=({tx0:.1f}, {ty0:.1f}, {tx1:.1f}, {ty1:.1f}))"
                            ),
                        }
                    )

    # 6. Gate D: Font hierarchy & A4 text-width floor (>= 7.0 pt at 6.5 in, raw >= 8.5 pt)
    if "D" in active_gates:
        suptitle = getattr(fig, "_suptitle", None)
        has_sup = suptitle is not None and _is_effectively_visible_text(
            suptitle, hidden_tick_ids
        )
        visible_ax_titles: list[mtext.Text] = []
        for ax in fig.axes:
            if not ax.get_visible():
                continue
            for t_art in (ax.title, ax._left_title, ax._right_title):
                if _is_effectively_visible_text(t_art, hidden_tick_ids):
                    visible_ax_titles.append(t_art)

        if has_sup and visible_ax_titles:
            sup_fs = float(suptitle.get_fontsize())
            max_ax_fs = max(float(t.get_fontsize()) for t in visible_ax_titles)
            if sup_fs <= max_ax_fs + 1e-6:
                issues.append(
                    {
                        "kind": "font_hierarchy",
                        "gate": "D",
                        "suptitle_fontsize": round(sup_fs, 2),
                        "max_axes_title_fontsize": round(max_ax_fs, 2),
                        "detail": (
                            f"Figure suptitle fontsize ({sup_fs:.1f} pt) must be strictly "
                            f"greater than max axes title fontsize ({max_ax_fs:.1f} pt)"
                        ),
                    }
                )

        fig_w_in = float(fig.get_size_inches()[0])
        scale_to_a4 = min(1.0, float(a4_width_in) / max(fig_w_in, 1e-6))
        for artist, label, _, _ in entries:
            raw_fs = float(artist.get_fontsize())
            eff_a4_pt = raw_fs * scale_to_a4
            if raw_fs < min_font_pt - 1e-6 or eff_a4_pt < min_a4_pt - 1e-6:
                issues.append(
                    {
                        "kind": "font_too_small",
                        "gate": "D",
                        "text": label,
                        "fontsize_pt": round(raw_fs, 2),
                        "effective_a4_pt": round(eff_a4_pt, 2),
                        "fig_width_in": round(fig_w_in, 2),
                        "detail": (
                            f"Text {label!r} fontsize {raw_fs:.1f} pt "
                            f"(A4-scaled {eff_a4_pt:.2f} pt at width {fig_w_in:.2f} in) "
                            f"violates floor (raw >= {min_font_pt:.1f} pt, A4 >= {min_a4_pt:.1f} pt)"
                        ),
                    }
                )

    # 7. Gate E: Bilingual typography hygiene (bare ASCII '->' and double spaces)
    if "E" in active_gates:
        for artist, label, _, _ in entries:
            raw_text = artist.get_text()
            violations: list[str] = []
            if "->" in raw_text:
                violations.append("ascii_arrow")
            if any(_DOUBLE_SPACE_RE.search(line) for line in raw_text.splitlines()):
                violations.append("double_space")
            if violations:
                issues.append(
                    {
                        "kind": "typography_hygiene",
                        "gate": "E",
                        "text": label,
                        "violations": violations,
                        "detail": (
                            f"Text {label!r} fails bilingual typography hygiene: "
                            f"{', '.join(violations)}"
                        ),
                    }
                )

    return issues


__all__ = [
    "A4_TEXT_WIDTH_IN",
    "ALL_VISUAL_GATES",
    "AMBER",
    "AXES_BG",
    "BLUE",
    "BORDER",
    "CHARCOAL",
    "COLORS",
    "COLOR_TO_TINT",
    "DEFAULT_DPI",
    "FONT_SANS_EN",
    "FONT_SANS_ZH",
    "FS_BADGE",
    "FS_CALLOUT",
    "FS_LABEL",
    "FS_LEGEND",
    "FS_PANEL",
    "FS_SUP",
    "FS_TICK",
    "FS_TITLE",
    "FigureLayoutError",
    "GREEN",
    "GRID",
    "INK",
    "LINESTYLES",
    "MARKERS",
    "MAX_FIGURE_WIDTH",
    "MIN_A4_FONT_PT",
    "MIN_RAW_FONT_PT",
    "MUTED",
    "PALETTE",
    "PAPER_BG",
    "PURPLE",
    "RED",
    "STRICT_OVERLAP_RATIO",
    "STRICT_PAD_PX",
    "TINT_AMBER",
    "TINT_BLUE",
    "TINT_GREEN",
    "TINT_NEUTRAL",
    "TINT_PURPLE",
    "TINT_RED",
    "add_callout_box",
    "add_panel_label",
    "add_step_badge",
    "apply_book_style",
    "build_figure_metadata",
    "check_figure_text_collisions",
    "connect_nodes",
    "draw_auto_box",
    "get_book_rcparams",
    "place_top_legend",
    "save_book_figure",
    "set_clean_suptitle",
    "strip_figure_prefix",
]
