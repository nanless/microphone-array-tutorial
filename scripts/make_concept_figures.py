# -*- coding: utf-8 -*-
"""Generate the 39 conceptual & geometric figures (fig88..fig126) into ``figures/``.

Usage (from repository root):
    .venv/bin/python scripts/make_concept_figures.py              # all 39 figures
    .venv/bin/python scripts/make_concept_figures.py --part 1     # fig88..fig101
    .venv/bin/python scripts/make_concept_figures.py --part 2     # fig102..fig115
    .venv/bin/python scripts/make_concept_figures.py --part 3     # fig116..fig126
    .venv/bin/python scripts/make_concept_figures.py --only fig88 fig95
    .venv/bin/python scripts/make_concept_figures.py --list

Architecture & Provenance Contract:
- Zero imports from ``scripts/make_figures.py`` (prevents SHA-256 cascade coupling).
- Delegates figure construction to three clean sibling modules:
    * ``scripts/concept_figures_part1.py``  (fig88..fig101, 14 figures)
    * ``scripts/concept_figures_part2.py``  (fig102..fig115, 14 figures)
    * ``scripts/concept_figures_part3.py``  (fig116..fig126, 11 figures)
- Canonical part-module contract:
    Each part module exposes::

        FIGURE_FUNCS: list[tuple[str, Callable[[], matplotlib.figure.Figure]]]

    where each builder takes no arguments and returns a Matplotlib ``Figure``
    (without calling ``savefig`` or ``close``). For convenience, fallback hooks
    ``build_all(save_fn)`` and ``generate_all(out_dir, metadata)`` are also
    accepted if ``FIGURE_FUNCS`` is absent.
- Provenance metadata embedded in every PNG:
    * ``FigureFilename``: canonical PNG basename (e.g. ``fig88_spherical_coords_so3.png``)
    * ``SourceScript``: ``"scripts/make_concept_figures.py"``
    * ``SourceScriptDigest``: full SHA-256 of ``scripts/make_concept_figures.py``
      (matching ``quality_check.py`` and ``quality_check_en.py``)
    * ``GeneratorInputs``: sorted JSON mapping all 4 source scripts
      (``make_concept_figures.py``, ``concept_figures_part1.py``,
      ``concept_figures_part2.py``, ``concept_figures_part3.py``) to their
      full SHA-256 digests (verified by both ``quality_check.py`` and
      ``quality_check_en.py``).
- Compatible with ``scripts/make_figures_en.py`` (executed via ``runpy.run_path``
  with monkeypatched ``matplotlib.figure.Figure.savefig`` and ``os.chmod``).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import sys
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

# ---------------------------------------------------------------------------
# Paths, canonical filenames, and multi-file provenance manifest
# ---------------------------------------------------------------------------
OUT_DIR = ROOT / "figures"

CONCEPT_SOURCE_FILES: tuple[str, ...] = (
    "scripts/make_concept_figures.py",
    "scripts/concept_figures_part1.py",
    "scripts/concept_figures_part2.py",
    "scripts/concept_figures_part3.py",
)

PART1_FILENAMES: tuple[str, ...] = (
    "fig88_spherical_coords_so3.png",
    "fig89_spherical_harmonics_bessel.png",
    "fig90_cocktail_party_tasks.png",
    "fig91_cone_of_confusion_pinna.png",
    "fig92_ism_rir_anatomy.png",
    "fig93_spatial_aliasing_grating.png",
    "fig94_tdoa_hyperbolas_gdop.png",
    "fig95_music_subspace_smoothing.png",
    "fig96_mvdr_whitening_loading.png",
    "fig97_mask_guided_beamforming.png",
    "fig98_aec_delay_tail_tap.png",
    "fig99_wpe_irls_variance.png",
    "fig100_online_causal_wpe.png",
    "fig101_permutation_pit.png",
)

PART2_FILENAMES: tuple[str, ...] = (
    "fig102_bss_hierarchy.png",
    "fig103_css_window_stitching.png",
    "fig104_bayesian_kf_vs_pf.png",
    "fig105_multitarget_gating_jpda.png",
    "fig106_realtime_lockfree_dma.png",
    "fig107_clock_sync_fixedpoint.png",
    "fig108_architecture_decision_tree.png",
    "fig109_acoustic_camera_pipeline.png",
    "fig110_damas_vs_cleansc.png",
    "fig111_wasn_danse_topology.png",
    "fig112_distributed_three_clocks.png",
    "fig113_wearable_own_voice_anatomy.png",
    "fig114_hear_through_leakage_path.png",
    "fig115_tse_multitalker_architectures.png",
)

PART3_FILENAMES: tuple[str, ...] = (
    "fig116_euler_rotating_phasor.png",
    "fig117_zplane_polyphase_geometry.png",
    "fig118_svd_geometry_conditioning.png",
    "fig119_so3_quaternion_slerp_gimbal.png",
    "fig120_wirtinger_mvdr_frost_geometry.png",
    "fig121_convex_kkt_magls_shrinkage.png",
    "fig122_mm_em_duality_geometry.png",
    "fig123_fisher_curvature_schur_crlb.png",
    "fig124_aec_mse_cascade_stereo.png",
    "fig125_ekf_ukf_imm_tracking.png",
    "fig126_nearfield_distance_bubble_geometry.png",
)

CONCEPT_FIGURE_FILENAMES: tuple[str, ...] = PART1_FILENAMES + PART2_FILENAMES + PART3_FILENAMES

# ---------------------------------------------------------------------------
# Plot Charter warm academic palette & typography (independent of make_figures.py)
# ---------------------------------------------------------------------------
C_MAIN = "#1E242B"
C_BLUE = "#1F5A92"
C_RED = "#B84A2E"
C_GREEN = "#237263"
C_ORANGE = "#C67B1E"
C_PURPLE = "#764B84"
C_BG = "#FAF9F6"
C_BORDER = "#DDD8CE"
C_GRID = "#DFDCD4"
C_MUTED = "#5C646E"

# Soft pastel fills for schematic cards and shaded regions
C_LIGHT_BLUE = "#EAF1F8"
C_LIGHT_RED = "#FBECE8"
C_LIGHT_GREEN = "#E7F4F1"
C_LIGHT_ORANGE = "#FBF2E4"
C_LIGHT_PURPLE = "#F3ECF6"

MAX_FIGURE_WIDTH = 9.5
TARGET_MAX_KIB = 150.0
DPI = 150

FS_SUP = 13.5
FS_TITLE = 12.0
FS_LABEL = 11.0
FS_SMALL = 10.0
FS_MIN_TEXT = 9.5


def apply_concept_style() -> None:
    """Configure deterministic warm academic Matplotlib defaults."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": [
                "PingFang SC",
                "Hiragino Sans GB",
                "Noto Sans CJK SC",
                "Microsoft YaHei",
                "Arial Unicode MS",
                "DejaVu Sans",
            ],
            "axes.unicode_minus": False,
            "font.size": 11,
            "axes.titlesize": 12,
            "axes.labelsize": 11,
            "legend.fontsize": 10.5,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "text.color": C_MAIN,
            "axes.labelcolor": C_MAIN,
            "axes.edgecolor": "#4A5058",
            "axes.linewidth": 0.9,
            "axes.axisbelow": True,
            "xtick.color": "#3A3F45",
            "ytick.color": "#3A3F45",
            "grid.color": C_GRID,
            "grid.linestyle": "--",
            "grid.linewidth": 0.65,
            "grid.alpha": 0.65,
            "legend.facecolor": C_BG,
            "legend.edgecolor": C_BORDER,
            "legend.framealpha": 0.94,
            "axes.prop_cycle": matplotlib.cycler(
                color=[C_BLUE, C_ORANGE, C_GREEN, C_RED, C_PURPLE, C_MAIN]
            ),
        }
    )


apply_concept_style()


# ---------------------------------------------------------------------------
# Lightweight schematic drawing primitives shared by part1 & part2
# ---------------------------------------------------------------------------
def draw_box(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    *,
    fc: str = C_BG,
    ec: str = C_BLUE,
    lw: float = 1.4,
    fontsize: float = 10.5,
    text_color: str = C_MAIN,
    fontweight: str = "normal",
    radius: float = 0.03,
    ha: str = "center",
    va: str = "center",
    zorder: int = 3,
):
    """Draw a rounded schematic card and centered label in data coordinates."""
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={radius}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        zorder=zorder,
    )
    ax.add_patch(patch)
    tx = x + 0.5 * w if ha == "center" else (x + 0.05 * w if ha == "left" else x + 0.95 * w)
    ty = y + 0.5 * h if va == "center" else (y + 0.88 * h if va == "top" else y + 0.12 * h)
    label = ax.text(
        tx,
        ty,
        text,
        ha=ha,
        va=va,
        fontsize=fontsize,
        color=text_color,
        fontweight=fontweight,
        linespacing=1.25,
        zorder=zorder + 1,
    )
    return patch, label


def draw_arrow(
    ax,
    start: tuple[float, float],
    end: tuple[float, float],
    *,
    color: str = C_MAIN,
    lw: float = 1.4,
    ls: str = "-",
    rad: float = 0.0,
    arrowstyle: str = "-|>",
    mutation_scale: float = 13.0,
    zorder: int = 4,
):
    """Draw a clean straight or curved connector arrow."""
    arrow = FancyArrowPatch(
        start,
        end,
        arrowstyle=arrowstyle,
        mutation_scale=mutation_scale,
        linewidth=lw,
        linestyle=ls,
        color=color,
        connectionstyle=f"arc3,rad={rad}" if rad else "arc3,rad=0.0",
        shrinkA=2.0,
        shrinkB=2.0,
        zorder=zorder,
    )
    ax.add_patch(arrow)
    return arrow


def draw_badge(
    ax,
    x: float,
    y: float,
    text: str,
    *,
    fc: str = C_BLUE,
    tc: str = "white",
    fontsize: float = 9.5,
    zorder: int = 5,
):
    """Draw a compact pill badge (e.g. step index or stage tag)."""
    return ax.text(
        x,
        y,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        color=tc,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.25", facecolor=fc, edgecolor="none"),
        zorder=zorder,
    )


# ---------------------------------------------------------------------------
# Provenance & finalization helpers
# ---------------------------------------------------------------------------
def source_script_digest() -> str:
    """Return full SHA-256 of this orchestrator script."""
    return hashlib.sha256(Path(__file__).resolve().read_bytes()).hexdigest()


def generator_input_digests(*, allow_partial: bool = False) -> dict[str, str]:
    """Return full SHA-256 digests of all concept-figure source files."""
    digests: dict[str, str] = {}
    for rel in CONCEPT_SOURCE_FILES:
        path = ROOT / rel
        if not path.is_file():
            if allow_partial:
                continue
            raise FileNotFoundError(f"Missing concept figure source: {rel}")
        digests[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return digests


def concept_png_metadata(filename: str, *, allow_partial: bool = False) -> dict[str, str]:
    """Build deterministic PNG provenance metadata (no timestamps)."""
    name = Path(filename).name
    inputs = generator_input_digests(allow_partial=allow_partial)
    return {
        "FigureFilename": name,
        "SourceScript": "scripts/make_concept_figures.py",
        "SourceScriptDigest": source_script_digest(),
        "GeneratorInputs": json.dumps(inputs, sort_keys=True),
    }


def finalize_figure(fig: matplotlib.figure.Figure) -> matplotlib.figure.Figure:
    """Apply consistent canvas width cap, spine styling, and readable font floors."""
    width, height = fig.get_size_inches()
    if width > MAX_FIGURE_WIDTH:
        fig.set_size_inches(MAX_FIGURE_WIDTH, height * MAX_FIGURE_WIDTH / width)

    for ax in fig.axes:
        if ax.title.get_text():
            ax.title.set_fontsize(max(ax.title.get_fontsize(), FS_TITLE))
        if ax.xaxis.label.get_text():
            ax.xaxis.label.set_fontsize(max(ax.xaxis.label.get_fontsize(), FS_LABEL))
        if ax.yaxis.label.get_text():
            ax.yaxis.label.set_fontsize(max(ax.yaxis.label.get_fontsize(), FS_LABEL))

        is_rect = getattr(ax, "name", "rectilinear") == "rectilinear"
        has_quadmesh = any(c.__class__.__name__ == "QuadMesh" for c in ax.collections)
        has_ticks = (len(ax.get_xticks()) > 0) or (len(ax.get_yticks()) > 0)
        if (
            is_rect
            and ax.axison
            and "top" in ax.spines
            and "right" in ax.spines
            and len(ax.images) == 0
            and not has_quadmesh
            and has_ticks
        ):
            ax.spines["top"].set_visible(False)
            if (
                ax.yaxis.get_label_position() != "right"
                and ax.yaxis.get_ticks_position() not in ("right", "both")
            ):
                ax.spines["right"].set_visible(False)

        if not ax.axison:
            for patch in ax.patches:
                ec = patch.get_edgecolor()
                if (
                    isinstance(ec, tuple)
                    and len(ec) == 4
                    and ec[:3] == (0.0, 0.0, 0.0)
                    and ec[3] > 0.8
                ):
                    patch.set_edgecolor("#3D454F")

        for txt in ax.texts:
            if txt.get_text():
                txt.set_fontsize(max(txt.get_fontsize(), FS_MIN_TEXT))

        leg = ax.get_legend()
        if leg is not None:
            for txt in leg.get_texts():
                txt.set_fontsize(max(txt.get_fontsize(), FS_SMALL))

    if getattr(fig, "_suptitle", None) is not None and fig._suptitle.get_text():
        fig._suptitle.set_fontsize(max(fig._suptitle.get_fontsize(), FS_SUP))

    if fig.get_constrained_layout():
        fig.get_layout_engine().set(w_pad=0.05, h_pad=0.08, wspace=0.04, hspace=0.05)

    return fig


def _optimize_png_palette(path: Path, metadata: dict[str, str], dpi: int = DPI) -> None:
    """Losslessly quantize flat academic diagrams to 256-color PNG with full metadata."""
    from PIL import Image, PngImagePlugin

    with Image.open(path) as img:
        rgb = img.convert("RGB")
        quantized = rgb.quantize(
            colors=256,
            method=Image.Quantize.FASTOCTREE,
            dither=Image.Dither.NONE,
        )
    pnginfo = PngImagePlugin.PngInfo()
    for key, val in metadata.items():
        pnginfo.add_text(str(key), str(val))
    quantized.save(
        path,
        format="PNG",
        pnginfo=pnginfo,
        dpi=(dpi, dpi),
        optimize=True,
        compress_level=9,
    )


def save_concept_figure(
    fig: matplotlib.figure.Figure,
    filename: str,
    *,
    out_dir: Path = OUT_DIR,
    metadata: dict[str, str] | None = None,
    allow_partial: bool = False,
) -> Path:
    """Finalize, attach provenance metadata, save at 150 DPI, and close ``fig``."""
    name = Path(filename).name
    if name not in CONCEPT_FIGURE_FILENAMES:
        raise ValueError(f"Unexpected concept figure filename: {name}")

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / name

    png_meta = (
        dict(metadata)
        if metadata is not None
        else concept_png_metadata(name, allow_partial=allow_partial)
    )
    png_meta["FigureFilename"] = name

    finalize_figure(fig)
    fig.savefig(
        dest,
        dpi=DPI,
        bbox_inches="tight",
        facecolor="white",
        metadata=png_meta,
        pil_kwargs={"optimize": True, "compress_level": 9},
    )
    if matplotlib.figure.Figure.savefig.__module__.startswith("matplotlib") and dest.exists():
        _optimize_png_palette(dest, png_meta, dpi=DPI)
    os.chmod(dest, 0o644)
    plt.close(fig)

    # Note: when executed under make_figures_en.py, patched_savefig redirects
    # output from figures/ to figures_en/, so dest itself might not be written.
    if dest.exists():
        size_kib = dest.stat().st_size / 1024.0
        flag = "  [WARN >150 KiB]" if size_kib > TARGET_MAX_KIB else ""
        try:
            rel_label = dest.relative_to(ROOT).as_posix()
        except ValueError:
            rel_label = str(dest)
        print(f"{rel_label} ({size_kib:.1f} KiB){flag}")
    else:
        print(f"{name} (redirected)")
    return dest


# ---------------------------------------------------------------------------
# Dynamic part loading & orchestration
# ---------------------------------------------------------------------------
def _import_part(module_stem: str):
    """Import ``scripts.<module_stem>`` cleanly in both module and script modes."""
    try:
        return importlib.import_module(f"scripts.{module_stem}")
    except ModuleNotFoundError as exc:
        if exc.name not in ("scripts", f"scripts.{module_stem}"):
            raise
        return importlib.import_module(module_stem)


def _matches_filter(filename: str, only_filters: list[str] | None) -> bool:
    if not only_filters:
        return True
    stem = Path(filename).stem
    for token in only_filters:
        tok = token.strip()
        if not tok:
            continue
        if filename == tok or stem == tok or filename.startswith(tok + "_") or filename.startswith(tok):
            return True
    return False


def _run_part_module(
    module,
    expected_filenames: tuple[str, ...],
    *,
    out_dir: Path,
    only_filters: list[str] | None,
    allow_partial: bool,
) -> list[str]:
    """Execute one part module using its supported contract and return saved names."""
    saved: list[str] = []
    base_inputs = json.dumps(
        generator_input_digests(allow_partial=allow_partial), sort_keys=True
    )
    script_sha = source_script_digest()

    def _make_meta(fname: str) -> dict[str, str]:
        return {
            "FigureFilename": Path(fname).name,
            "SourceScript": "scripts/make_concept_figures.py",
            "SourceScriptDigest": script_sha,
            "GeneratorInputs": base_inputs,
        }

    def _save_fn(fig: matplotlib.figure.Figure, fname: str) -> Path:
        name = Path(fname).name
        if name not in expected_filenames:
            raise ValueError(
                f"{module.__name__} emitted unexpected figure {name!r} "
                f"(expected one of {expected_filenames[0]}..{expected_filenames[-1]})"
            )
        saved.append(name)
        return save_concept_figure(
            fig,
            name,
            out_dir=out_dir,
            metadata=_make_meta(name),
            allow_partial=allow_partial,
        )

    if hasattr(module, "FIGURE_FUNCS"):
        registry: list[tuple[str, Callable[[], matplotlib.figure.Figure]]] = list(
            module.FIGURE_FUNCS
        )
        registered_names = [Path(fn).name for fn, _ in registry]
        if set(registered_names) != set(expected_filenames) or len(registered_names) != len(expected_filenames):
            missing = sorted(set(expected_filenames) - set(registered_names))
            extra = sorted(set(registered_names) - set(expected_filenames))
            raise ValueError(
                f"{module.__name__}.FIGURE_FUNCS mismatch: missing={missing}, extra={extra}"
            )
        for fname, builder in registry:
            name = Path(fname).name
            if not _matches_filter(name, only_filters):
                continue
            fig = builder()
            if fig is None:
                raise ValueError(f"{module.__name__}: builder for {name} returned None")
            _save_fn(fig, name)
        return saved

    if hasattr(module, "build_all"):
        if only_filters:
            def _filtered_save(fig: matplotlib.figure.Figure, fname: str):
                name = Path(fname).name
                if not _matches_filter(name, only_filters):
                    plt.close(fig)
                    return out_dir / name
                return _save_fn(fig, name)

            module.build_all(_filtered_save)
        else:
            module.build_all(_save_fn)
        return saved

    if hasattr(module, "generate_all"):
        base_meta = {
            "SourceScript": "scripts/make_concept_figures.py",
            "SourceScriptDigest": script_sha,
            "GeneratorInputs": base_inputs,
        }
        result = module.generate_all(out_dir, base_meta)
        if result is not None:
            saved.extend(Path(item).name for item in result)
        else:
            saved.extend(
                fn for fn in expected_filenames if _matches_filter(fn, only_filters)
            )
        return saved

    raise AttributeError(
        f"{module.__name__} must expose FIGURE_FUNCS, build_all(save_fn), "
        "or generate_all(out_dir, metadata)"
    )


def generate_all(
    *,
    out_dir: Path = OUT_DIR,
    parts: tuple[int, ...] = (1, 2, 3),
    only_filters: list[str] | None = None,
    allow_partial: bool = False,
) -> list[str]:
    """Generate concept figures from the selected part modules."""
    apply_concept_style()
    part_specs = {
        1: ("concept_figures_part1", PART1_FILENAMES),
        2: ("concept_figures_part2", PART2_FILENAMES),
        3: ("concept_figures_part3", PART3_FILENAMES),
    }

    saved: list[str] = []
    for part_no in parts:
        mod_stem, expected = part_specs[part_no]
        module = _import_part(mod_stem)
        saved.extend(
            _run_part_module(
                module,
                expected,
                out_dir=out_dir,
                only_filters=only_filters,
                allow_partial=allow_partial,
            )
        )

    if parts == (1, 2, 3) and not only_filters:
        if set(saved) != set(CONCEPT_FIGURE_FILENAMES) or len(saved) != len(CONCEPT_FIGURE_FILENAMES):
            missing = sorted(set(CONCEPT_FIGURE_FILENAMES) - set(saved))
            extra = sorted(set(saved) - set(CONCEPT_FIGURE_FILENAMES))
            raise RuntimeError(
                f"Incomplete concept figure set: missing={missing}, extra={extra}"
            )
    return saved


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate the 39 conceptual & geometric tutorial figures (fig88..fig126)."
    )
    parser.add_argument(
        "--part",
        type=int,
        choices=(1, 2, 3),
        default=None,
        help="Run only part 1 (fig88..fig101), part 2 (fig102..fig115), or part 3 (fig116..fig126).",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        default=None,
        help="Filter by figure prefix or filename (e.g. --only fig88 fig95).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=OUT_DIR,
        help="Output directory for generated PNGs (default: figures/).",
    )
    parser.add_argument(
        "--allow-partial",
        action="store_true",
        help="Allow missing sibling part module when developing a single part.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="Print all 39 canonical concept figure filenames and exit.",
    )
    args = parser.parse_args(argv)

    if args.list:
        for idx, name in enumerate(CONCEPT_FIGURE_FILENAMES, 88):
            part_tag = (
                "part1"
                if name in PART1_FILENAMES
                else ("part2" if name in PART2_FILENAMES else "part3")
            )
            print(f"{idx:3d}  [{part_tag}]  {name}")
        return 0

    selected_parts = (args.part,) if args.part is not None else (1, 2, 3)
    saved = generate_all(
        out_dir=args.out_dir,
        parts=selected_parts,
        only_filters=args.only,
        allow_partial=args.allow_partial,
    )
    print(f"[make_concept_figures] Generated {len(saved)} figure(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
