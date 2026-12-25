# -*- coding: utf-8 -*-
"""Unified warm-paper academic visual style and figure-saving foundation.

Shared by all tutorial figure builders (Phase 2 redraws and Phase 3 new figures).
Provides:
1. Warm academic paper palette, semantic color tokens, grayscale-safe line styles
   and markers, soft card tints, and ``apply_book_style(lang="zh"|"en")``.
2. Clean title normalization (``strip_figure_prefix``, ``set_clean_suptitle``)
   and diagram annotation helpers (``add_step_badge``, ``add_panel_label``,
   ``add_callout_box``).
3. Deterministic 256-color indexed PNG saving (or lossless RGB/RGBA for continuous
   colormaps) with full ``PngInfo`` provenance metadata and atomic ``os.replace``
   write (``save_book_figure``).
4. Automated rendered-text collision and canvas-bounds self-check
   (``check_figure_text_collisions``).
"""
from __future__ import annotations

import hashlib
import io
import math
import os
from pathlib import Path
import re
import tempfile
from typing import Any, Mapping

import matplotlib
import matplotlib.figure
import matplotlib.pyplot as plt
import matplotlib.text as mtext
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
) -> Path:
    """Render ``fig`` and save to ``path`` with optional 256-color quantization.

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

    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    clean_meta = (
        {str(k): str(v) for k, v in metadata.items() if v is not None}
        if metadata
        else {}
    )

    # Preserve compatibility with scripts/make_figures_en.py's monkeypatched savefig.
    if not matplotlib.figure.Figure.savefig.__module__.startswith("matplotlib"):
        fig.savefig(
            dest,
            dpi=dpi,
            facecolor=facecolor,
            edgecolor="none",
            bbox_inches=bbox_inches,
            pad_inches=pad_inches,
            metadata=clean_meta or None,
        )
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


def check_figure_text_collisions(
    fig: matplotlib.figure.Figure,
    min_margin_px: float = 2.0,
    min_overlap_ratio: float = 0.12,
) -> list[dict[str, Any]]:
    """Inspect all visible non-empty Text artists for bounds clipping and overlaps.

    Calls ``fig.canvas.draw()`` first so layout and lazy tick labels are realized.
    Returns a list of issue dicts (empty list when clean):
    - ``kind == "out_of_bounds"``: text bbox breaches the canvas margin
      ``[min_margin_px, fig_w - min_margin_px] x [min_margin_px, fig_h - min_margin_px]``.
    - ``kind == "overlap"``: two visible text bboxes intersect with
      ``inter_area / min(area_a, area_b) >= min_overlap_ratio``.
    """
    if min_overlap_ratio <= 0.0 or min_overlap_ratio > 1.0:
        raise ValueError(
            f"min_overlap_ratio must be in (0, 1], got {min_overlap_ratio!r}"
        )

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    fig_w, fig_h = map(float, fig.canvas.get_width_height())
    hidden_tick_ids = _collect_hidden_tick_label_ids(fig)

    seen_ids: set[int] = set()
    entries: list[tuple[mtext.Text, str, tuple[float, float, float, float]]] = []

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

        coords = (float(bbox.x0), float(bbox.y0), float(bbox.x1), float(bbox.y1))
        if not all(math.isfinite(c) for c in coords):
            continue
        if bbox.width <= 0.0 or bbox.height <= 0.0:
            continue

        # Ignore text that is explicitly clipped and completely outside its clip box.
        if artist.get_clip_on():
            clip_box = artist.get_clip_box()
            if clip_box is not None:
                if (
                    bbox.x1 <= clip_box.x0
                    or bbox.x0 >= clip_box.x1
                    or bbox.y1 <= clip_box.y0
                    or bbox.y0 >= clip_box.y1
                ):
                    continue

        entries.append((artist, _artist_label(artist), coords))

    issues: list[dict[str, Any]] = []

    # 1. Canvas boundary checks
    for _, label, (x0, y0, x1, y1) in entries:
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

    # 2. Pairwise text overlap checks
    n = len(entries)
    for i in range(n):
        _, label_a, (ax0, ay0, ax1, ay1) = entries[i]
        area_a = (ax1 - ax0) * (ay1 - ay0)
        for j in range(i + 1, n):
            _, label_b, (bx0, by0, bx1, by1) = entries[j]
            ix0 = max(ax0, bx0)
            iy0 = max(ay0, by0)
            ix1 = min(ax1, bx1)
            iy1 = min(ay1, by1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            inter_area = (ix1 - ix0) * (iy1 - iy0)
            area_b = (bx1 - bx0) * (by1 - by0)
            min_area = min(area_a, area_b)
            if min_area <= 0.0:
                continue
            ratio = inter_area / min_area
            if ratio >= min_overlap_ratio:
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
                            f"(ratio={ratio:.2f} >= {min_overlap_ratio:.2f})"
                        ),
                    }
                )

    return issues


__all__ = [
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
    "GREEN",
    "GRID",
    "INK",
    "LINESTYLES",
    "MARKERS",
    "MAX_FIGURE_WIDTH",
    "MUTED",
    "PALETTE",
    "PAPER_BG",
    "PURPLE",
    "RED",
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
    "get_book_rcparams",
    "save_book_figure",
    "set_clean_suptitle",
    "strip_figure_prefix",
]
