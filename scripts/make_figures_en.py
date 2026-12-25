# -*- coding: utf-8 -*-
"""Generate all 126 English scientific figures into ``figures_en/`` non-destructively.

Usage (from repository root):
    .venv/bin/python scripts/make_figures_en.py

Design guarantees:
1. Never modifies any of the 13 Chinese figure scripts, ``figures/*.png``, or
   ``codes/chapters/*/reports/*.json`` (all report writes during execution are
   redirected to an isolated temporary directory).
2. Configures clean academic sans-serif English typography (``Helvetica Neue``,
   ``Arial``, ``DejaVu Sans``), with automatic per-artist fallback to
   ``DejaVu Sans`` whenever a string contains mathematical/arrow symbols outside
   ``Helvetica Neue``'s glyph table.
3. Translates every ``matplotlib.text.Text`` artist, axis ``Formatter``
   (including ``FuncFormatter``, ``StrCategoryFormatter``, ``FixedFormatter``),
   and ``Table`` cell via ``scripts/figure_en_translations.json`` (exact lookup
   + regex rules), applies geometry-aware font-size fitting so translated
   strings never overflow flowchart boxes, table cells, subplot titles, or
   figure bounds, and asserts ZERO remaining CJK/fullwidth characters
   (``[\\u4e00-\\u9fff\\u3000-\\u303f\\uff00-\\uffef]``) before and after ``savefig``.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import runpy
import sys
import tempfile

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
from matplotlib.ft2font import FT2Font
from matplotlib.patches import FancyBboxPatch, Rectangle
import matplotlib.pyplot as plt
import matplotlib.text as mtext
import matplotlib.ticker as mticker

import codes.chapters.ch00.io_contracts as io_contracts
from scripts import plot_style

ENGLISH_SANS_FONTS = ["Helvetica Neue", "Arial", "DejaVu Sans"]
CJK_RE = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")
MATH_SPAN_RE = re.compile(r"(?<!\\)\$(?:\\.|[^\\$])*\$")

FIGURE_SCRIPTS = (
    "make_figures.py",
    "make_aec_figures.py",
    "make_beamforming_figures.py",
    "make_channel_figures.py",
    "make_concept_figures.py",
    "make_css_figures.py",
    "make_delay_figures.py",
    "make_math_figures.py",
    "make_reference_figures.py",
    "make_selection_figures.py",
    "make_tracking_figures.py",
    "make_tse_figures.py",
    "make_wearable_figures.py",
)

TRANSLATIONS_PATH = Path(__file__).resolve().parent / "figure_en_translations.json"
FIGURES_ZH_DIR = (REPOSITORY_ROOT / "figures").resolve()
FIGURES_EN_DIR = (REPOSITORY_ROOT / "figures_en").resolve()
CODES_DIR = (REPOSITORY_ROOT / "codes").resolve()


def translation_metadata(filename: str) -> dict[str, str]:
    return {
        "FigureFilename": filename,
        "TranslationScript": "scripts/make_figures_en.py",
        "TranslationScriptSHA256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "TranslationTableSHA256": hashlib.sha256(TRANSLATIONS_PATH.read_bytes()).hexdigest(),
        "TranslationStyleSHA256": hashlib.sha256((REPOSITORY_ROOT / "scripts/make_figures.py").read_bytes()).hexdigest(),
    }


def _load_primary_charmap() -> set[int] | None:
    try:
        font_path = fm.findfont(
            fm.FontProperties(family=ENGLISH_SANS_FONTS[0]),
            fallback_to_default=False,
        )
        return set(FT2Font(font_path).get_charmap().keys())
    except Exception:
        return None


PRIMARY_CHARMAP = _load_primary_charmap()


def _needs_unicode_fallback_font(text: str) -> bool:
    if PRIMARY_CHARMAP is None or not text:
        return False
    outside_math = MATH_SPAN_RE.sub("", text)
    for ch in outside_math:
        if ch in ("\n", "\r", "\t"):
            continue
        if ord(ch) > 127 and ord(ch) not in PRIMARY_CHARMAP:
            return True
    return False


class FigureTranslator:
    """Exact + regex translator backed by ``figure_en_translations.json``."""

    def __init__(self, json_path: Path) -> None:
        payload = json.loads(json_path.read_text(encoding="utf-8"))
        self.exact: dict[str, str] = dict(payload["exact"])
        self.figure_overrides: dict[str, dict[str, str]] = payload.get("figure_overrides", {})
        self.regex_rules: list[tuple[re.Pattern[str], str]] = [
            (re.compile(rule["pattern"]), rule["replacement"])
            for rule in payload.get("regex_rules", [])
        ]

    def translate_one(self, text: str) -> str:
        if not text or not CJK_RE.search(text):
            return text
        if text in self.exact:
            return self.exact[text]
        stripped = text.strip()
        if stripped in self.exact:
            lead = text[: len(text) - len(text.lstrip())]
            tail = text[len(text.rstrip()) :]
            return f"{lead}{self.exact[stripped]}{tail}"
        if "\n" in text:
            # Honor exact labels within a multi-line artist, including when
            # another line still needs a translation and must fail the CJK gate.
            joined = "\n".join(self.translate_one(line) for line in text.split("\n"))
            if joined != text:
                return joined
        out = text
        for pattern, repl in self.regex_rules:
            out = pattern.sub(repl, out)
        return out


class _TranslatedFormatter(mticker.Formatter):
    """Wraps any Matplotlib Formatter so regenerated tick labels stay English."""

    def __init__(self, inner: mticker.Formatter, translator: FigureTranslator) -> None:
        self._inner = inner
        self._translator = translator
        self.axis = inner.axis

    def set_axis(self, axis) -> None:
        super().set_axis(axis)
        self._inner.set_axis(axis)

    def set_locs(self, locs) -> None:
        self.locs = locs
        self._inner.set_locs(locs)

    def __call__(self, x, pos=None) -> str:
        s = self._inner(x, pos)
        return self._translator.translate_one(s) if isinstance(s, str) else s

    def format_ticks(self, values):
        return [
            self._translator.translate_one(s) if isinstance(s, str) else s
            for s in self._inner.format_ticks(values)
        ]

    def format_data(self, value) -> str:
        s = self._inner.format_data(value)
        return self._translator.translate_one(s) if isinstance(s, str) else s

    def format_data_short(self, value) -> str:
        s = self._inner.format_data_short(value)
        return self._translator.translate_one(s) if isinstance(s, str) else s

    def get_offset(self) -> str:
        s = self._inner.get_offset()
        return self._translator.translate_one(s) if isinstance(s, str) else s


def _set_artist_font(obj: mtext.Text, text: str) -> None:
    families = obj.get_fontfamily()
    if families and any("mono" in f.lower() for f in families):
        return
    if _needs_unicode_fallback_font(text):
        obj.set_fontfamily(["DejaVu Sans"])
    else:
        obj.set_fontfamily(list(ENGLISH_SANS_FONTS))


def _assert_zero_cjk(fig: matplotlib.figure.Figure, fig_name: str, stage: str) -> None:
    offenders: list[str] = []
    for obj in fig.findobj(mtext.Text, include_self=True):
        s = obj.get_text()
        if s and CJK_RE.search(s):
            offenders.append(s)
    for ax in fig.axes:
        for table in ax.tables:
            for cell in table.get_celld().values():
                s = cell.get_text().get_text()
                if s and CJK_RE.search(s):
                    offenders.append(s)
    if offenders:
        unique = list(dict.fromkeys(offenders))
        raise AssertionError(
            f"[{stage}] {fig_name} still contains CJK/fullwidth characters: {unique!r}"
        )


def _autofit_translated_layout(
    fig: matplotlib.figure.Figure,
    was_translated: set[int],
    protected_fonts: dict[int, float] | None = None,
) -> None:
    """Adjust font sizes gently where English strings would overflow containers."""
    protected_fonts = protected_fonts or {}
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    fig_bbox = fig.bbox

    for ax in fig.axes:
        ax_bbox = ax.get_window_extent(renderer)
        candidate_patches = []
        for patch in ax.patches:
            if isinstance(patch, (Rectangle, FancyBboxPatch)) and patch.get_visible():
                pb = patch.get_window_extent(renderer)
                if pb.width < 18 or pb.height < 12:
                    continue
                if ax.axison and pb.width > 0.90 * ax_bbox.width and pb.height > 0.90 * ax_bbox.height:
                    continue
                if not ax.axison and pb.width > 0.96 * ax_bbox.width and pb.height > 0.94 * ax_bbox.height:
                    continue
                candidate_patches.append(pb)

        for txt in ax.texts:
            s = txt.get_text().strip()
            if not s or not txt.get_visible() or id(txt) in protected_fonts:
                continue
            tb = txt.get_window_extent(renderer)
            if tb.width <= 0 or tb.height <= 0:
                continue
            tcx = 0.5 * (tb.x0 + tb.x1)
            tcy = 0.5 * (tb.y0 + tb.y1)

            matched_box = None
            best_area = float("inf")
            for pb in candidate_patches:
                if pb.x0 <= tcx <= pb.x1 and pb.y0 <= tcy <= pb.y1:
                    pcx = 0.5 * (pb.x0 + pb.x1)
                    pcy = 0.5 * (pb.y0 + pb.y1)
                    if (
                        abs(tcx - pcx) <= 0.26 * pb.width
                        and abs(tcy - pcy) <= 0.32 * pb.height
                        and (pb.width * pb.height) < best_area
                    ):
                        matched_box = pb
                        best_area = pb.width * pb.height

            if matched_box is not None:
                max_w = 0.90 * matched_box.width
                max_h = 0.86 * matched_box.height
                if tb.width > max_w or tb.height > max_h:
                    scale = min(max_w / tb.width, max_h / tb.height)
                    txt.set_fontsize(max(7.2, txt.get_fontsize() * scale))
            elif not ax.axison and id(txt) in was_translated:
                for pb in candidate_patches:
                    if pb.x0 + 4 <= tb.x0 <= pb.x1 - 24 and pb.y0 <= tcy <= pb.y1 and tb.x1 > pb.x1 - 10:
                        avail_w = max(40.0, pb.x1 - 12.0 - tb.x0)
                        scale = min(1.0, avail_w / tb.width)
                        txt.set_fontsize(max(7.8, txt.get_fontsize() * scale))
                        break
            elif ax.axison and id(txt) in was_translated and ax_bbox.width > 40:
                if tb.x0 >= ax_bbox.x0 - 4 and tb.x1 > ax_bbox.x1 + 6:
                    avail = max(40.0, ax_bbox.x1 - tb.x0 - 4.0)
                    scale = max(0.76, avail / tb.width)
                    txt.set_fontsize(max(8.0, txt.get_fontsize() * scale))
                elif tb.x1 <= ax_bbox.x1 + 4 and tb.x0 < ax_bbox.x0 - 6:
                    avail = max(40.0, tb.x1 - ax_bbox.x0 - 4.0)
                    scale = max(0.76, avail / tb.width)
                    txt.set_fontsize(max(8.0, txt.get_fontsize() * scale))

        for table in ax.tables:
            for cell in table.get_celld().values():
                cb = cell.get_window_extent(renderer)
                ct = cell.get_text()
                if not ct.get_text().strip() or cb.width < 12:
                    continue
                tb = ct.get_window_extent(renderer)
                if tb.width > 0.90 * cb.width:
                    scale = (0.90 * cb.width) / tb.width
                    ct.set_fontsize(max(7.0, ct.get_fontsize() * scale))

        if ax_bbox.width > 35:
            max_title_w = (1.06 if len(fig.axes) > 1 else 1.22) * ax_bbox.width
            for title_obj in (ax.title, ax._left_title, ax._right_title):
                if title_obj.get_text().strip() and id(title_obj) not in protected_fonts:
                    tb = title_obj.get_window_extent(renderer)
                    if tb.width > max_title_w:
                        scale = max_title_w / tb.width
                        title_obj.set_fontsize(max(8.5, title_obj.get_fontsize() * scale))

        leg = ax.get_legend()
        if leg is not None and ax_bbox.width > 45:
            lb = leg.get_window_extent(renderer)
            if lb.width > 0.80 * ax_bbox.width:
                scale = max(0.76, (0.78 * ax_bbox.width) / lb.width)
                for lt in leg.get_texts():
                    if id(lt) not in protected_fonts:
                        lt.set_fontsize(max(8.0, lt.get_fontsize() * scale))

        if ax.axison:
            xt_items = []
            for t in ax.get_xticklabels():
                if t.get_visible() and t.get_text().strip():
                    tb = t.get_window_extent(renderer)
                    if tb.width > 0:
                        xt_items.append((0.5 * (tb.x0 + tb.x1), 0.5 * (tb.y0 + tb.y1), tb, t))
            xt_items.sort(key=lambda item: item[0])
            worst_ratio = 1.0
            for idx in range(len(xt_items) - 1):
                cx0, cy0, tb0, _ = xt_items[idx]
                cx1, cy1, tb1, _ = xt_items[idx + 1]
                if abs(cy0 - cy1) < 14.0 and tb0.x1 + 5.0 > tb1.x0 and cx1 > cx0 + 4.0:
                    needed = 0.5 * (tb0.width + tb1.width) + 6.0
                    avail = cx1 - cx0
                    worst_ratio = min(worst_ratio, avail / needed)
            if worst_ratio < 1.0:
                cur_fs = xt_items[0][3].get_fontsize()
                new_fs = max(7.2, cur_fs * worst_ratio)
                ax.tick_params(axis="x", labelsize=new_fs)
                for _, _, _, t in xt_items:
                    t.set_fontsize(new_fs)

    if fig_bbox.width > 60:
        max_fig_text_w = 0.95 * fig_bbox.width
        for ftxt in fig.texts:
            if ftxt.get_text().strip():
                tb = ftxt.get_window_extent(renderer)
                if tb.width > max_fig_text_w:
                    scale = max_fig_text_w / tb.width
                    ftxt.set_fontsize(max(8.5, ftxt.get_fontsize() * scale))


def _apply_figure_text_overrides(fig, filename, overrides):
    """Apply reviewed short labels only within their named figure."""
    replacements = overrides.get(filename, {})
    found = set()
    for artist in fig.findobj(mtext.Text, include_self=True):
        old = artist.get_text()
        if old in replacements:
            text = replacements[old]
            artist.set_text(text)
            _set_artist_font(artist, text)
            found.add(old)
    if found != set(replacements):
        raise ValueError(f"{filename}: reviewed label missing from figure")


def _publication_font_artists(fig, filename):
    """Keep reviewed titles/legends readable; their translations must fit at full size."""
    title_axes = {
        "fig12_gcc_phat.png": (2,),
        "fig85_subspace_projection_svd.png": (2,),
        "fig83_av_asynchrony_occlusion.png": (2,),
        "fig38_css_overlap.png": (0,),
        "fig61_equal_drr_response.png": (0, 1, 2),
    }
    legend_axes = {
        "fig83_av_asynchrony_occlusion.png": (2,),
        "fig77_bsm_ls_vs_magls.png": (0, 1),
        "fig61_equal_drr_response.png": (2,),
        "fig68_phase_reference.png": (0,),
        "fig78_own_voice_fusion.png": (2,),
        "fig79_hear_through_comb.png": (0,),
        "fig81_nearfield_distance_bubble.png": (0,),
        "fig82_diarization_tsvad_gss.png": (2,),
        "fig87_wirtinger_probability_bayesian.png": (1,),
    }
    protected = {}
    if filename == "fig18_aec.png":
        annotations = {
            0: {"Playback\n$x[n]$", "NLMS\n$\\hat{\\vec{w}}[n+1]$"},
            3: {"Synthetic\nnear-end burst"},
        }
        for index, labels in annotations.items():
            matches = [artist for artist in fig.axes[index].texts
                       if artist.get_text() in labels]
            if len(matches) != len(labels):
                raise ValueError(f"{filename}: reviewed annotation missing from figure")
            for artist in matches:
                artist.set_fontsize(11)
                protected[id(artist)] = 11.0
    for index in title_axes.get(filename, ()):
        artist = fig.axes[index].title
        artist.set_fontsize(12)
        protected[id(artist)] = 12.0
    for index in legend_axes.get(filename, ()):
        legend = fig.axes[index].get_legend()
        if legend is not None:
            for artist in legend.get_texts():
                artist.set_fontsize(11)
                protected[id(artist)] = 11.0
    return protected


def _validate_publication_fonts(fig, filename, protected):
    """Reject a bad fit instead of silently reducing selected text sizes."""
    if not protected:
        return
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax in fig.axes:
        width = ax.get_window_extent(renderer).width
        for artist in ax.texts:
            if id(artist) not in protected:
                continue
            bounds = artist.get_window_extent(renderer)
            if (artist.get_fontsize() != protected[id(artist)]
                    or bounds.x0 < fig.bbox.x0 or bounds.x1 > fig.bbox.x1
                    or bounds.y0 < fig.bbox.y0 or bounds.y1 > fig.bbox.y1):
                raise ValueError(f"{filename}: shorten or move the full-size annotation")
            # These two flowchart labels belong to actual centered boxes.
            # The independent near-end annotation does not belong to its axvspan.
            if filename == "fig18_aec.png" and ax is fig.axes[0]:
                center = artist.get_transform().transform(artist.get_position())
                boxes = [p.get_window_extent(renderer) for p in ax.patches
                         if isinstance(p, Rectangle)]
                boxes = [box for box in boxes
                         if abs((box.x0 + box.x1) / 2 - center[0]) < 1
                         and abs((box.y0 + box.y1) / 2 - center[1]) < 1]
                if (len(boxes) != 1 or bounds.width > .90 * boxes[0].width
                        or bounds.height > .86 * boxes[0].height):
                    raise ValueError(f"{filename}: shorten the full-size flowchart label")
        if id(ax.title) in protected:
            if (ax.title.get_fontsize() != protected[id(ax.title)]
                    or ax.title.get_window_extent(renderer).width > 1.06 * width):
                raise ValueError(f"{filename}: shorten or wrap the full-size subplot title")
        legend = ax.get_legend()
        if legend is not None and any(id(t) in protected for t in legend.get_texts()):
            if (any(t.get_fontsize() != protected.get(id(t), t.get_fontsize())
                    for t in legend.get_texts())
                    or legend.get_window_extent(renderer).width > 1.02 * width):
                raise ValueError(f"{filename}: shorten the full-size legend")


def _staged_report_bytes(canonical, staged, read_bytes):
    """Bind regenerated geometry to its report, requiring a current Chinese report."""
    actual = read_bytes(staged)
    if not canonical.is_file() or read_bytes(canonical) != actual:
        raise ValueError(
            f"{canonical.name}: regenerated report differs; rebuild Chinese figures first")
    return actual


def _figure_rc_baseline():
    """Read the shared style without modifying an already imported module."""
    style_path = REPOSITORY_ROOT / "scripts/make_figures.py"
    with matplotlib.rc_context():
        matplotlib.rcdefaults()
        spec = importlib.util.spec_from_file_location("_masp_english_figure_style", style_path)
        if spec is None or spec.loader is None:
            raise ValueError("cannot load the shared figure style")
        private_style = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(private_style)
        return plt.rcParams.copy()


def generate_all_english_figures(only_scripts: tuple[str, ...] = FIGURE_SCRIPTS) -> list[Path]:
    baseline = _figure_rc_baseline()
    from scripts.figure_report_contracts import FIGURE_REPORTS
    translator = FigureTranslator(TRANSLATIONS_PATH)
    FIGURES_EN_DIR.mkdir(parents=True, exist_ok=True)
    saved_files: list[Path] = []
    collision_warnings: dict[str, list[dict]] = {}
    canonical_reports = {REPOSITORY_ROOT / item.report_relative for item in FIGURE_REPORTS}

    with tempfile.TemporaryDirectory(prefix="masp_fig_en_reports_") as tmp_str:
        tmpdir = Path(tmp_str).resolve()

        orig_write_text = Path.write_text
        orig_write_bytes = Path.write_bytes
        orig_read_bytes = Path.read_bytes
        orig_chmod = os.chmod
        orig_write_json_report = io_contracts.write_json_report
        orig_savefig = matplotlib.figure.Figure.savefig

        def _is_protected_repo_write(path: Path) -> Path | None:
            rp = path.resolve()
            for protected_root in (CODES_DIR, FIGURES_ZH_DIR):
                try:
                    rel = rp.relative_to(protected_root.parent)
                    redirected = tmpdir / rel
                    redirected.parent.mkdir(parents=True, exist_ok=True)
                    return redirected
                except ValueError:
                    continue
            return None

        def patched_write_text(self: Path, data: str, *args, **kwargs):
            redir = _is_protected_repo_write(self)
            target = redir if redir is not None else self
            return orig_write_text(target, data, *args, **kwargs)

        def patched_write_bytes(self: Path, data: bytes, *args, **kwargs):
            redir = _is_protected_repo_write(self)
            target = redir if redir is not None else self
            return orig_write_bytes(target, data, *args, **kwargs)

        def patched_read_bytes(self: Path) -> bytes:
            redir = _is_protected_repo_write(self)
            if redir is not None and redir.exists():
                if self.resolve() in canonical_reports:
                    return _staged_report_bytes(self, redir, orig_read_bytes)
                return orig_read_bytes(redir)
            return orig_read_bytes(self)

        def patched_write_json_report(destination, payload, *, forbidden_roots=()):
            dest_path = Path(destination)
            redir = _is_protected_repo_write(dest_path)
            target = redir if redir is not None else dest_path
            target.parent.mkdir(parents=True, exist_ok=True)
            encoded = json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
            orig_write_text(target, encoded, encoding="utf-8")
            return target

        def patched_chmod(path, mode, *args, **kwargs):
            rp = Path(path).resolve()
            if rp.parent == FIGURES_ZH_DIR:
                en_path = FIGURES_EN_DIR / rp.name
                if en_path.exists():
                    return orig_chmod(en_path, mode, *args, **kwargs)
                return None
            try:
                rp.relative_to(CODES_DIR)
                return None
            except ValueError:
                return orig_chmod(path, mode, *args, **kwargs)

        def patched_savefig(self: matplotlib.figure.Figure, fname, *args, **kwargs):
            in_path = Path(fname).resolve()
            if in_path.parent == FIGURES_ZH_DIR:
                out_path = FIGURES_EN_DIR / in_path.name
            elif in_path.parent == FIGURES_EN_DIR:
                out_path = in_path
            else:
                out_path = FIGURES_EN_DIR / in_path.name

            # 1. Materialize lazy ticks while original fonts are active
            self.canvas.draw()

            # 2. Wrap all axis formatters & translate table cells
            for ax in self.axes:
                axes_list = [ax.xaxis, ax.yaxis]
                if hasattr(ax, "zaxis"):
                    axes_list.append(ax.zaxis)
                for axis in axes_list:
                    maj = axis.get_major_formatter()
                    if not isinstance(maj, _TranslatedFormatter):
                        axis.set_major_formatter(_TranslatedFormatter(maj, translator))
                    minf = axis.get_minor_formatter()
                    if not isinstance(minf, _TranslatedFormatter):
                        axis.set_minor_formatter(_TranslatedFormatter(minf, translator))
                for table in ax.tables:
                    for cell in table.get_celld().values():
                        ct = cell.get_text()
                        orig_s = ct.get_text()
                        new_s = translator.translate_one(orig_s)
                        if new_s != orig_s:
                            ct.set_text(new_s)
                        _set_artist_font(ct, new_s)

            # 3. Switch to clean English sans-serif stack & translate every Text artist
            prev_family = list(plt.rcParams["font.family"])
            prev_sans = list(plt.rcParams["font.sans-serif"])
            prev_minus = plt.rcParams["axes.unicode_minus"]
            try:
                plt.rcParams["font.family"] = "sans-serif"
                plt.rcParams["font.sans-serif"] = list(ENGLISH_SANS_FONTS)
                plt.rcParams["axes.unicode_minus"] = True

                self.canvas.draw()

                was_translated: set[int] = set()
                for obj in self.findobj(mtext.Text, include_self=True):
                    orig_s = obj.get_text()
                    new_s = translator.translate_one(orig_s)
                    if new_s != orig_s:
                        obj.set_text(new_s)
                        was_translated.add(id(obj))
                    if obj.get_fontweight() in ("semibold", "demibold", "demi"):
                        obj.set_fontweight("normal")
                    _set_artist_font(obj, new_s)

                _apply_figure_text_overrides(self, out_path.name, translator.figure_overrides)
                _assert_zero_cjk(self, out_path.name, "pre-save")
                protected_fonts = _publication_font_artists(self, out_path.name)
                _autofit_translated_layout(self, was_translated, protected_fonts)
                _validate_publication_fonts(self, out_path.name, protected_fonts)

                # Re-sync tick label fonts after draw regenerated any tick labels
                for obj in self.findobj(mtext.Text, include_self=True):
                    _set_artist_font(obj, obj.get_text())

                # Diagnostic text-collision / canvas-bounds inspection
                issues = plot_style.check_figure_text_collisions(self)
                if issues:
                    collision_warnings[out_path.name] = issues
                    summary = "; ".join(item["detail"] for item in issues[:3])
                    extra = f" (+{len(issues) - 3} more)" if len(issues) > 3 else ""
                    print(
                        f"[make_figures_en] collision warning in {out_path.name} "
                        f"({len(issues)}): {summary}{extra}",
                        flush=True,
                    )

                out_path.parent.mkdir(parents=True, exist_ok=True)
                kwargs["metadata"] = {
                    **(kwargs.get("metadata") or {}),
                    **translation_metadata(out_path.name),
                }
                result = orig_savefig(self, out_path, *args, **kwargs)
                has_continuous_raster = any(
                    len(ax.images) > 0
                    or any(c.__class__.__name__ == "QuadMesh" for c in ax.collections)
                    for ax in self.axes
                )
                if out_path.exists():
                    from PIL import Image, PngImagePlugin

                    zh_is_paletted = False
                    zh_peer = FIGURES_ZH_DIR / out_path.name
                    if has_continuous_raster and zh_peer.is_file():
                        with Image.open(zh_peer) as zh_img:
                            zh_is_paletted = zh_img.mode == "P"

                    with Image.open(out_path) as img:
                        if (not has_continuous_raster) or zh_is_paletted:
                            out_img = img.convert("RGB").quantize(
                                colors=256,
                                method=Image.Quantize.FASTOCTREE,
                                dither=Image.Dither.NONE,
                            )
                        elif img.mode == "RGBA":
                            alpha_min, _ = img.getchannel("A").getextrema()
                            out_img = img.copy() if alpha_min < 255 else img.convert("RGB")
                        else:
                            out_img = img.convert("RGB")
                    pnginfo = PngImagePlugin.PngInfo()
                    for m_key, m_val in kwargs["metadata"].items():
                        try:
                            str(m_key).encode("latin-1")
                            str(m_val).encode("latin-1")
                            pnginfo.add_text(str(m_key), str(m_val))
                        except UnicodeEncodeError:
                            pnginfo.add_itxt(str(m_key), str(m_val))
                    dpi_val = int(kwargs.get("dpi", 150))
                    out_img.save(
                        out_path,
                        format="PNG",
                        pnginfo=pnginfo,
                        dpi=(dpi_val, dpi_val),
                        optimize=True,
                        compress_level=9,
                    )
                _assert_zero_cjk(self, out_path.name, "post-save")
                saved_files.append(out_path)
                return result
            finally:
                plt.rcParams["font.family"] = prev_family
                plt.rcParams["font.sans-serif"] = prev_sans
                plt.rcParams["axes.unicode_minus"] = prev_minus

        Path.write_text = patched_write_text
        Path.write_bytes = patched_write_bytes
        Path.read_bytes = patched_read_bytes
        os.chmod = patched_chmod
        io_contracts.write_json_report = patched_write_json_report
        matplotlib.figure.Figure.savefig = patched_savefig

        orig_argv = sys.argv[:]
        try:
            for script_name in only_scripts:
                script_path = REPOSITORY_ROOT / "scripts" / script_name
                sys.argv = [str(script_path)]
                print(f"[make_figures_en] Executing {script_name} ...", flush=True)
                with matplotlib.rc_context(rc=baseline):
                    try:
                        runpy.run_path(str(script_path), run_name="__main__")
                    except SystemExit as exc:
                        if exc.code not in (0, None):
                            raise
        finally:
            sys.argv = orig_argv
            Path.write_text = orig_write_text
            Path.write_bytes = orig_write_bytes
            Path.read_bytes = orig_read_bytes
            os.chmod = orig_chmod
            io_contracts.write_json_report = orig_write_json_report
            matplotlib.figure.Figure.savefig = orig_savefig

    total_unique = len({p.name for p in saved_files})
    clean_count = total_unique - len(collision_warnings)
    print(
        f"[make_figures_en] Collision diagnostics: {clean_count}/{total_unique} clean, "
        f"{len(collision_warnings)} with warnings",
        flush=True,
    )
    return saved_files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scripts",
        nargs="*",
        default=list(FIGURE_SCRIPTS),
        help="Subset of figure scripts to run (defaults to all 13 scripts = 126 figures).",
    )
    args = parser.parse_args()
    saved = generate_all_english_figures(tuple(args.scripts))
    unique_names = sorted({p.name for p in saved})
    print(f"[make_figures_en] Completed: {len(unique_names)} unique figures written to {FIGURES_EN_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
