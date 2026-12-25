# -*- coding: utf-8 -*-
"""Unit tests for scripts/plot_style.py."""
from __future__ import annotations

from pathlib import Path
import struct
import tempfile
import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from scripts import plot_style as ps


def _read_png_text_chunks(png_bytes: bytes) -> dict[str, str]:
    """Parse raw PNG tEXt chunks directly from file bytes."""
    assert png_bytes[:8] == b"\x89PNG\r\n\x1a\n"
    offset = 8
    chunks: dict[str, str] = {}
    while offset < len(png_bytes):
        length = struct.unpack(">I", png_bytes[offset : offset + 4])[0]
        ctype = png_bytes[offset + 4 : offset + 8]
        data = png_bytes[offset + 8 : offset + 8 + length]
        offset += 12 + length
        if ctype == b"tEXt":
            key_b, val_b = data.split(b"\x00", 1)
            chunks[key_b.decode("latin-1")] = val_b.decode("latin-1")
        elif ctype == b"IEND":
            break
    return chunks


class PlotStyleTokensAndRcTests(unittest.TestCase):
    def setUp(self) -> None:
        self._saved_rc = plt.rcParams.copy()

    def tearDown(self) -> None:
        plt.rcParams.update(self._saved_rc)
        plt.close("all")

    def test_palette_and_tokens_exact_values(self) -> None:
        self.assertEqual(ps.PAPER_BG, "#FAF9F6")
        self.assertEqual(ps.AXES_BG, "#FFFFFF")
        self.assertEqual(ps.BORDER, "#CFC9BE")
        self.assertEqual(ps.GRID, "#DFDCD4")
        self.assertEqual(ps.INK, "#1E242B")
        self.assertEqual(ps.MUTED, "#5E6670")

        self.assertEqual(
            ps.PALETTE,
            ("#1F5A92", "#B84A2E", "#237263", "#C67B1E", "#764B84", "#2A2F35"),
        )
        self.assertEqual(len(ps.LINESTYLES), len(ps.PALETTE))
        self.assertEqual(len(ps.MARKERS), len(ps.PALETTE))
        self.assertEqual(len(set(ps.MARKERS)), len(ps.PALETTE))

        self.assertEqual(ps.TINT_BLUE, "#EDF3F8")
        self.assertEqual(ps.TINT_RED, "#FAF0EC")
        self.assertEqual(ps.TINT_GREEN, "#EBF4F1")
        self.assertEqual(ps.TINT_AMBER, "#FBF4E8")
        self.assertEqual(ps.TINT_PURPLE, "#F4EFF6")
        self.assertEqual(ps.TINT_NEUTRAL, "#F2EFE8")

    def test_apply_book_style_zh_and_en(self) -> None:
        rc_zh = ps.apply_book_style("zh")
        self.assertEqual(plt.rcParams["figure.facecolor"], ps.PAPER_BG)
        self.assertEqual(plt.rcParams["axes.facecolor"], ps.AXES_BG)
        self.assertEqual(plt.rcParams["axes.edgecolor"], ps.BORDER)
        self.assertEqual(plt.rcParams["grid.color"], ps.GRID)
        self.assertEqual(plt.rcParams["text.color"], ps.INK)
        self.assertFalse(plt.rcParams["axes.spines.top"])
        self.assertFalse(plt.rcParams["axes.spines.right"])
        self.assertFalse(plt.rcParams["axes.unicode_minus"])
        self.assertEqual(plt.rcParams["figure.dpi"], 150)
        self.assertEqual(plt.rcParams["savefig.dpi"], 150)
        self.assertEqual(plt.rcParams["font.sans-serif"][0], "PingFang SC")
        self.assertEqual(rc_zh["figure.facecolor"], ps.PAPER_BG)

        ps.apply_book_style("en")
        self.assertEqual(plt.rcParams["font.sans-serif"][0], "Helvetica Neue")
        self.assertFalse(plt.rcParams["axes.unicode_minus"])

        with self.assertRaises(ValueError):
            ps.apply_book_style("jp")


class TitleAndAnnotationHelpersTests(unittest.TestCase):
    def setUp(self) -> None:
        self._saved_rc = plt.rcParams.copy()
        ps.apply_book_style("zh")

    def tearDown(self) -> None:
        plt.rcParams.update(self._saved_rc)
        plt.close("all")

    def test_strip_figure_prefix(self) -> None:
        cases = [
            ("图12：MVDR 波束方向图对比", "MVDR 波束方向图对比"),
            ("图 88: 球坐标系与刚体旋转", "球坐标系与刚体旋转"),
            ("图102 盲源分离方法谱系", "盲源分离方法谱系"),
            ("图 5 — 延迟求和主瓣宽度", "延迟求和主瓣宽度"),
            ("图(14) 声学回声路径", "声学回声路径"),
            ("Fig. 12: MVDR Beampattern Comparison", "MVDR Beampattern Comparison"),
            ("Fig 88 - Spherical Coordinates", "Spherical Coordinates"),
            ("Figure 126. Near-field Geometry", "Near-field Geometry"),
            ("FIG. 3a: Subband Convergence", "Subband Convergence"),
            ("图12：Fig. 12: 重复前缀清理", "重复前缀清理"),
            # Semantic titles that must NOT be stripped
            ("图像与频谱特征对比", "图像与频谱特征对比"),
            ("Figure-ground segregation in cocktail party", "Figure-ground segregation in cocktail party"),
            ("MVDR 波束方向图对比", "MVDR 波束方向图对比"),
        ]
        for raw, expected in cases:
            with self.subTest(raw=raw):
                self.assertEqual(ps.strip_figure_prefix(raw), expected)

    def test_set_clean_suptitle_and_badges_and_callout(self) -> None:
        fig, ax = plt.subplots(figsize=(6.4, 3.8))
        sup = ps.set_clean_suptitle(fig, "图99：在线 WPE 方差估计收敛曲线")
        self.assertEqual(sup.get_text(), "在线 WPE 方差估计收敛曲线")

        badge_num = ps.add_step_badge(ax, 0.2, 0.8, 1, color=ps.BLUE)
        self.assertEqual(badge_num.get_text(), "01")

        badge_lbl = ps.add_step_badge(ax, 0.6, 0.8, "2", color=ps.GREEN, label="对齐输出")
        self.assertEqual(badge_lbl.get_text(), "02 · 对齐输出")

        panel = ps.add_panel_label(ax, "a")
        self.assertEqual(panel.get_text(), "(a)")

        panel_b = ps.add_panel_label(ax, "(b) 频域响应", inside=True)
        self.assertEqual(panel_b.get_text(), "(b) 频域响应")

        callout = ps.add_callout_box(
            ax, "旁瓣抬升 > 6 dB", xy=(0.4, 0.5), xytext=(0.65, 0.62), color=ps.RED
        )
        self.assertEqual(callout.get_text(), "旁瓣抬升 > 6 dB")
        self.assertIsNotNone(callout.get_bbox_patch())
        self.assertEqual(callout.arrow_patch is not None or callout.arrowprops is not None, True)


class SaveBookFigureTests(unittest.TestCase):
    def setUp(self) -> None:
        self._saved_rc = plt.rcParams.copy()
        ps.apply_book_style("zh")

    def tearDown(self) -> None:
        plt.rcParams.update(self._saved_rc)
        plt.close("all")

    def _make_sample_line_figure(self) -> plt.Figure:
        fig, ax = plt.subplots(figsize=(7.2, 4.0), constrained_layout=True)
        x = np.linspace(0.0, 2.0 * np.pi, 400)
        for idx in range(4):
            ax.plot(
                x,
                np.sin(x + idx * 0.5) * (1.0 - 0.12 * idx),
                color=ps.PALETTE[idx],
                linestyle=ps.LINESTYLES[idx],
                label=f"通道 {idx + 1}",
            )
        ax.grid(True)
        ax.set_xlabel("相位 (rad)")
        ax.set_ylabel("归一化幅度")
        ax.legend(loc="upper right")
        ps.set_clean_suptitle(fig, "图10：四通道相位响应示例")
        return fig

    def test_quantized_png_mode_size_paper_bg_and_metadata(self) -> None:
        metadata = {
            "SourceScript": "scripts/make_example_figures.py",
            "SourceScriptDigest": "a" * 64,
            "FigureFilename": "fig_test_quantized.png",
            "NumericalReportDigest": "b" * 64,
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_root = Path(tmpdir)
            quant_path = tmp_root / "fig_test_quantized.png"
            raw_path = tmp_root / "fig_test_rgb.png"

            fig = self._make_sample_line_figure()
            ps.save_book_figure(fig, quant_path, dpi=150, quantize=True, metadata=metadata)
            ps.save_book_figure(fig, raw_path, dpi=150, quantize=False, metadata=metadata)

            # No leftover temp files in directory
            leftovers = [p for p in tmp_root.iterdir() if p.suffix == ".tmp"]
            self.assertEqual(leftovers, [])

            # Quantized image is 8-bit palette 'P' and noticeably smaller than RGB
            with Image.open(quant_path) as q_img:
                self.assertEqual(q_img.mode, "P")
                # Quantized corner pixel remains close to PAPER_BG (#FAF9F6) and is not pure white
                corner_rgb = q_img.convert("RGB").getpixel((0, 0))
                self.assertNotEqual(corner_rgb, (255, 255, 255))
                for ch_actual, ch_expected in zip(corner_rgb, (250, 249, 246)):
                    self.assertLessEqual(abs(ch_actual - ch_expected), 6)
                for key, expected in metadata.items():
                    self.assertEqual(q_img.info.get(key), expected)

            # Raw PNG tEXt chunk round-trip must be 100% identical
            raw_text_chunks = _read_png_text_chunks(quant_path.read_bytes())
            self.assertEqual(raw_text_chunks, metadata)

            # Non-quantized mode keeps exact PAPER_BG RGB and full metadata
            with Image.open(raw_path) as r_img:
                self.assertEqual(r_img.mode, "RGB")
                self.assertEqual(r_img.getpixel((0, 0)), (250, 249, 246))
                for key, expected in metadata.items():
                    self.assertEqual(r_img.info.get(key), expected)
            self.assertEqual(_read_png_text_chunks(raw_path.read_bytes()), metadata)

            # Indexed 256-color diagram should be significantly smaller than 24-bit RGB
            self.assertLess(quant_path.stat().st_size, raw_path.stat().st_size * 0.75)

    def test_build_figure_metadata_and_monkeypatched_savefig_compat(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_root = Path(tmpdir)
            fake_script = tmp_root / "gen.py"
            fake_report = tmp_root / "report.json"
            fake_script.write_text("# generator\n", encoding="utf-8")
            fake_report.write_text('{"ok": true}\n', encoding="utf-8")

            meta = ps.build_figure_metadata(
                "scripts/gen.py",
                "fig999_demo.png",
                source_script_path=fake_script,
                numerical_report_path=fake_report,
                extra={"CustomKey": "v1"},
            )
            self.assertEqual(meta["SourceScript"], "scripts/gen.py")
            self.assertEqual(meta["FigureFilename"], "fig999_demo.png")
            self.assertEqual(len(meta["SourceScriptDigest"]), 64)
            self.assertEqual(len(meta["NumericalReportDigest"]), 64)
            self.assertEqual(meta["CustomKey"], "v1")

            # Verify compatibility hook when make_figures_en monkeypatches Figure.savefig
            captured: dict[str, object] = {}
            orig_savefig = matplotlib.figure.Figure.savefig

            def fake_patched_savefig(self_fig, fname, *args, **kwargs):
                captured["fname"] = Path(fname)
                captured["facecolor"] = kwargs.get("facecolor")
                captured["metadata"] = kwargs.get("metadata")
                return orig_savefig(self_fig, fname, *args, **kwargs)

            matplotlib.figure.Figure.savefig = fake_patched_savefig
            try:
                fig = self._make_sample_line_figure()
                dest = tmp_root / "fig999_demo.png"
                ps.save_book_figure(fig, dest, dpi=150, quantize=True, metadata=meta)
            finally:
                matplotlib.figure.Figure.savefig = orig_savefig

            self.assertEqual(captured["fname"], dest)
            self.assertEqual(captured["facecolor"], ps.PAPER_BG)
            self.assertEqual(captured["metadata"], meta)

    def test_atomic_overwrite_and_invalid_dpi(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            dest = Path(tmpdir) / "overwrite.png"
            dest.write_bytes(b"stale-bytes")

            fig = self._make_sample_line_figure()
            ps.save_book_figure(fig, dest, dpi=150, quantize=True, metadata={"FigureFilename": "overwrite.png"})
            with Image.open(dest) as img:
                self.assertEqual(img.mode, "P")
                self.assertEqual(img.info.get("FigureFilename"), "overwrite.png")

            with self.assertRaises(ValueError):
                ps.save_book_figure(fig, dest, dpi=0)


class TextCollisionCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self._saved_rc = plt.rcParams.copy()
        ps.apply_book_style("zh")

    def tearDown(self) -> None:
        plt.rcParams.update(self._saved_rc)
        plt.close("all")

    def test_clean_figure_returns_empty_list(self) -> None:
        fig, axes = plt.subplots(1, 2, figsize=(8.8, 4.0), constrained_layout=True)
        x = np.linspace(0.0, 10.0, 200)

        axes[0].plot(x, np.sin(x), color=ps.BLUE, label="直达声")
        axes[0].set_title("时域波形")
        axes[0].set_xlabel("时间 (ms)")
        axes[0].set_ylabel("幅度")
        axes[0].set_ylim(-1.4, 1.8)
        axes[0].legend(loc="upper right")
        ps.add_panel_label(axes[0], "a")
        ps.add_step_badge(axes[0], 1.2, 1.45, 1, color=ps.BLUE)

        axes[1].plot(x, np.cos(x), color=ps.GREEN, linestyle="--", label="输出")
        axes[1].set_title("波束输出")
        axes[1].set_xlabel("时间 (ms)")
        axes[1].set_ylabel("幅度")
        axes[1].set_ylim(-1.6, 1.8)
        ps.add_panel_label(axes[1], "b")
        ps.add_callout_box(
            axes[1],
            "峰值对齐",
            xy=(0.0, 1.0),
            xytext=(3.2, 1.32),
            color=ps.GREEN,
        )

        ps.set_clean_suptitle(fig, "图20：双子图无重叠自检示例")
        issues = ps.check_figure_text_collisions(fig)
        self.assertEqual(issues, [], msg=f"Unexpected collisions on clean figure: {issues}")

    def test_clean_axis_off_diagram_returns_empty_list(self) -> None:
        fig, ax = plt.subplots(figsize=(7.6, 3.4), constrained_layout=True)
        ax.axis("off")
        ax.set_xlim(0.0, 10.0)
        ax.set_ylim(0.0, 4.0)
        ps.set_clean_suptitle(fig, "Fig. 42: Beamforming Signal Flow")
        ps.add_step_badge(ax, 1.5, 3.0, 1, color=ps.BLUE, label="阵元采集")
        ps.add_step_badge(ax, 5.2, 3.0, 2, color=ps.GREEN, label="时延对齐")
        ps.add_step_badge(ax, 8.6, 3.0, 3, color=ps.AMBER, label="空间滤波")
        ps.add_callout_box(
            ax, "主链无混叠区间", xy=(5.2, 2.4), xytext=(5.6, 1.0), color=ps.BLUE
        )
        issues = ps.check_figure_text_collisions(fig)
        self.assertEqual(issues, [], msg=f"Unexpected collisions on diagram: {issues}")

    def test_detects_overlapping_texts(self) -> None:
        fig, ax = plt.subplots(figsize=(6.0, 3.6), constrained_layout=True)
        ax.set_xlim(0.0, 10.0)
        ax.set_ylim(0.0, 10.0)
        ax.text(5.0, 5.0, "主瓣方向响应", ha="center", va="center", fontsize=12)
        ax.text(5.1, 5.05, "旁瓣抑制上限", ha="center", va="center", fontsize=12)
        # Invisible duplicate must be ignored
        ax.text(5.0, 5.0, "隐藏文字", ha="center", va="center", visible=False)

        issues = ps.check_figure_text_collisions(fig)
        overlaps = [item for item in issues if item["kind"] == "overlap"]
        self.assertGreaterEqual(len(overlaps), 1)
        pair_texts = {(item["text_a"], item["text_b"]) for item in overlaps}
        self.assertTrue(
            ("主瓣方向响应", "旁瓣抑制上限") in pair_texts
            or ("旁瓣抑制上限", "主瓣方向响应") in pair_texts
        )
        # Ensure hidden text never appears in reported issues
        for item in issues:
            self.assertNotIn("隐藏文字", str(item))

    def test_detects_out_of_bounds_text(self) -> None:
        fig, ax = plt.subplots(figsize=(5.5, 3.2))
        ax.set_xlim(0.0, 1.0)
        ax.set_ylim(0.0, 1.0)
        # Intentionally place a long label outside the right canvas edge
        fig.text(0.99, 0.5, "故意越出画布右边界的较长标注文字", ha="left", va="center")

        issues = ps.check_figure_text_collisions(fig)
        oob = [item for item in issues if item["kind"] == "out_of_bounds"]
        self.assertGreaterEqual(len(oob), 1)
        self.assertTrue(any("right" in item["edges"] for item in oob))


if __name__ == "__main__":
    unittest.main()
