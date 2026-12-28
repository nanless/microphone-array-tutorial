# -*- coding: utf-8 -*-
"""Unit tests for scripts/plot_style.py."""
from __future__ import annotations

from pathlib import Path
import struct
import tempfile
import unittest

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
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


class AdaptiveLayoutPrimitivesTests(unittest.TestCase):
    def setUp(self) -> None:
        self._saved_rc = plt.rcParams.copy()
        ps.apply_book_style("zh")

    def tearDown(self) -> None:
        plt.rcParams.update(self._saved_rc)
        plt.close("all")

    def test_draw_auto_box_wraps_and_strictly_encloses_zh_and_en_text(self) -> None:
        fig, ax = plt.subplots(figsize=(7.6, 4.0), constrained_layout=True)
        ax.axis("off")
        ax.set_xlim(0.0, 10.0)
        ax.set_ylim(0.0, 6.0)

        p_zh, t_zh = ps.draw_auto_box(
            ax,
            2.6,
            3.2,
            "多通道自适应波束形成器在强混响条件下须抑制目标信号自消除",
            max_w=3.2,
            pad_px=(8.0, 6.0),
            fontsize=10.0,
            facecolor=ps.TINT_BLUE,
            edgecolor=ps.BLUE,
        )
        self.assertIsInstance(p_zh, mpatches.FancyBboxPatch)
        self.assertIn("\n", t_zh.get_text())

        p_en, t_en = ps.draw_auto_box(
            ax,
            7.4,
            3.2,
            "Minimum Variance Distortionless Response beamformer $w^H R_{nn} w$",
            max_w=3.4,
            pad_px=(8.0, 6.0),
            fontsize=10.0,
            facecolor=ps.TINT_GREEN,
            edgecolor=ps.GREEN,
        )
        self.assertIn("\n", t_en.get_text())
        self.assertIn("$w^H R_{nn} w$", t_en.get_text())

        # Short text respects min_w and min_h floor
        p_min, _ = ps.draw_auto_box(
            ax,
            5.0,
            1.0,
            "STFT",
            min_w=2.4,
            min_h=0.9,
            fontsize=10.0,
            facecolor=ps.TINT_AMBER,
            edgecolor=ps.AMBER,
        )
        self.assertGreaterEqual(p_min.get_width(), 2.4 - 1e-6)
        self.assertGreaterEqual(p_min.get_height(), 0.9 - 1e-6)

        ps.set_clean_suptitle(fig, "自适应圆角框包裹验证")
        issues = ps.check_figure_text_collisions(fig, strict_gates=True)
        self.assertEqual(issues, [], msg=f"Unexpected strict issues on draw_auto_box: {issues}")

        # Verify actual rendered pixel containment for both wrapped boxes
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        for patch, txt in ((p_zh, t_zh), (p_en, t_en)):
            p_bb = patch.get_window_extent(renderer)
            t_bb = txt.get_window_extent(renderer)
            self.assertGreaterEqual(t_bb.x0, p_bb.x0)
            self.assertLessEqual(t_bb.x1, p_bb.x1)
            self.assertGreaterEqual(t_bb.y0, p_bb.y0)
            self.assertLessEqual(t_bb.y1, p_bb.y1)

    def test_draw_auto_box_handles_skewed_aspect_and_axes_transform(self) -> None:
        fig, ax = plt.subplots(figsize=(6.4, 3.6), constrained_layout=True)
        ax.axis("off")
        ax.set_xlim(0.0, 100.0)
        ax.set_ylim(0.0, 1.0)

        patch_data, txt_data = ps.draw_auto_box(
            ax, 30.0, 0.5, "非等比坐标框", fontsize=10.0, fc=ps.TINT_BLUE, ec=ps.BLUE
        )
        patch_axes, txt_axes = ps.draw_auto_box(
            ax,
            0.78,
            0.5,
            "Axes 坐标系框",
            fontsize=10.0,
            transform=ax.transAxes,
            fc=ps.TINT_PURPLE,
            ec=ps.PURPLE,
        )
        self.assertIsNotNone(patch_data)
        self.assertIsNotNone(patch_axes)
        issues = ps.check_figure_text_collisions(fig, strict_gates=True)
        self.assertEqual(issues, [], msg=f"Unexpected issues: {issues}")

    def test_connect_nodes_exact_circle_and_ellipse_intersections(self) -> None:
        fig, ax = plt.subplots(figsize=(6.8, 3.8), constrained_layout=True)
        ax.axis("off")
        ax.set_aspect("equal")
        ax.set_xlim(0.0, 10.0)
        ax.set_ylim(0.0, 5.0)

        c_a, r_a = (2.2, 2.5), 0.75
        c_b, r_b = (7.4, 3.3), 0.90
        ax.add_patch(mpatches.Circle(c_a, r_a, facecolor=ps.TINT_BLUE, edgecolor=ps.BLUE, lw=1.4))
        ax.add_patch(mpatches.Circle(c_b, r_b, facecolor=ps.TINT_GREEN, edgecolor=ps.GREEN, lw=1.4))
        ax.text(c_a[0], c_a[1], "源 A", ha="center", va="center", fontsize=10.5)
        ax.text(c_b[0], c_b[1], "汇 B", ha="center", va="center", fontsize=10.5)

        arrow = ps.connect_nodes(ax, c_a, r_a, c_b, r_b, color=ps.BLUE, linewidth=1.6)
        self.assertIsInstance(arrow, mpatches.FancyArrowPatch)
        start, end = arrow._posA_posB
        self.assertAlmostEqual(
            np.hypot(start[0] - c_a[0], start[1] - c_a[1]), r_a, places=6
        )
        self.assertAlmostEqual(
            np.hypot(end[0] - c_b[0], end[1] - c_b[1]), r_b, places=6
        )

        # Ellipse nodes support
        e_a, er_a = (2.2, 0.9), (0.8, 0.4)
        e_b, er_b = (7.4, 1.3), (0.9, 0.45)
        arrow_e = ps.connect_nodes(ax, e_a, er_a, e_b, er_b, gap=0.0, color=ps.GREEN)
        es, ee = arrow_e._posA_posB
        self.assertAlmostEqual(
            ((es[0] - e_a[0]) / er_a[0]) ** 2 + ((es[1] - e_a[1]) / er_a[1]) ** 2,
            1.0,
            places=6,
        )
        self.assertAlmostEqual(
            ((ee[0] - e_b[0]) / er_b[0]) ** 2 + ((ee[1] - e_b[1]) / er_b[1]) ** 2,
            1.0,
            places=6,
        )

        # Overlapping or coincident nodes raise ValueError
        with self.assertRaises(ValueError):
            ps.connect_nodes(ax, (1.0, 1.0), 0.6, (2.0, 1.0), 0.6)
        with self.assertRaises(ValueError):
            ps.connect_nodes(ax, (1.0, 1.0), 0.2, (1.0, 1.0), 0.2)

        ps.set_clean_suptitle(fig, "节点圆边界精确连线验证")
        issues = ps.check_figure_text_collisions(fig, strict_gates=True)
        self.assertEqual(issues, [], msg=f"Unexpected issues on connect_nodes diagram: {issues}")

    def test_place_top_legend_clears_curves_and_title(self) -> None:
        fig, ax = plt.subplots(figsize=(6.8, 4.2), constrained_layout=True)
        x = np.linspace(0.0, 2.0 * np.pi, 300)
        for idx, name in enumerate(("延迟求和", "MVDR 固定", "LCMV 零陷", "超指向性")):
            ax.plot(
                x,
                np.sin(x + idx * 0.45),
                color=ps.PALETTE[idx],
                linestyle=ps.LINESTYLES[idx],
                label=name,
            )
        ax.set_title("四类波束形成器频响对比")
        ax.set_xlabel("频率 (kHz)")
        ax.set_ylabel("增益 (dB)")
        ps.set_clean_suptitle(fig, "图例顶置与标题避让验证")

        leg = ps.place_top_legend(ax)
        self.assertIsNotNone(leg)

        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        ax_bb = ax.get_window_extent(renderer)
        leg_bb = leg.get_window_extent(renderer)
        title_bb = ax.title.get_window_extent(renderer)

        # Legend sits cleanly above axes and strictly below title
        self.assertGreater(leg_bb.y0, ax_bb.y1)
        self.assertGreater(title_bb.y0, leg_bb.y1 + 2.0)

        issues = ps.check_figure_text_collisions(fig, strict_gates=True)
        self.assertEqual(issues, [], msg=f"Unexpected issues with place_top_legend: {issues}")

        # Auto-wrap long multi-series labels when ncol=None
        fig2, ax2 = plt.subplots(figsize=(5.6, 4.2), constrained_layout=True)
        for idx, name in enumerate(
            (
                "延迟求和波束形成器基线",
                "对角加载 MVDR 自适应",
                "多约束 LCMV 干扰零陷",
                "超指向性白噪声约束",
            )
        ):
            ax2.plot(x, np.cos(x + idx * 0.4), color=ps.PALETTE[idx], label=name)
        ax2.set_title("多行自动折行图例避让测试")
        leg2 = ps.place_top_legend(ax2)
        self.assertLess(leg2._ncols, 4)
        issues2 = ps.check_figure_text_collisions(fig2, strict_gates=True)
        self.assertEqual(issues2, [], msg=f"Unexpected issues on wrapped top legend: {issues2}")


class VisualGatesAToETests(unittest.TestCase):
    def setUp(self) -> None:
        self._saved_rc = plt.rcParams.copy()
        ps.apply_book_style("zh")

    def tearDown(self) -> None:
        plt.rcParams.update(self._saved_rc)
        plt.close("all")

    def test_bbox_patch_overlap_and_strict_pad_px(self) -> None:
        fig, ax = plt.subplots(figsize=(6.4, 3.6), constrained_layout=True)
        ax.axis("off")
        ax.set_xlim(0.0, 10.0)
        ax.set_ylim(0.0, 10.0)
        # Bare glyph boxes do not touch, but large padded bbox_patch frames overlap
        t_a = ax.text(
            4.3,
            5.0,
            "甲",
            ha="center",
            va="center",
            fontsize=11,
            bbox=dict(boxstyle="round,pad=1.2", facecolor=ps.TINT_BLUE, edgecolor=ps.BLUE),
        )
        t_b = ax.text(
            4.9,
            5.0,
            "乙",
            ha="center",
            va="center",
            fontsize=11,
            bbox=dict(boxstyle="round,pad=1.2", facecolor=ps.TINT_RED, edgecolor=ps.RED),
        )
        fig.canvas.draw()
        r0 = fig.canvas.get_renderer()
        self.assertLess(t_a.get_window_extent(r0).x1, t_b.get_window_extent(r0).x0)

        issues = ps.check_figure_text_collisions(fig)
        overlaps = [it for it in issues if it["kind"] == "overlap"]
        self.assertGreaterEqual(len(overlaps), 1)

        # Strict mode tightens overlap ratio to 0.03 and enforces pad_px clearance
        fig2, ax2 = plt.subplots(figsize=(6.4, 3.6), constrained_layout=True)
        ax2.axis("off")
        ax2.set_xlim(0.0, 10.0)
        ax2.set_ylim(0.0, 10.0)
        t1 = ax2.text(5.0, 5.0, "上行标签文字", ha="center", va="bottom", fontsize=11)
        fig2.canvas.draw()
        r2 = fig2.canvas.get_renderer()
        bb1 = t1.get_window_extent(r2)
        # Place t2 only 0.4 px below t1 (no raw overlap, breaches strict pad_px=1.5)
        y_below = ax2.transData.inverted().transform((bb1.x0, bb1.y0 - 0.4))[1]
        ax2.text(5.0, y_below, "下行标签文字", ha="center", va="top", fontsize=11)

        loose_issues = ps.check_figure_text_collisions(fig2, strict_gates=False)
        strict_issues = ps.check_figure_text_collisions(fig2, strict_gates=True)
        self.assertEqual([it for it in loose_issues if it["kind"] == "overlap"], [])
        self.assertGreaterEqual(
            len([it for it in strict_issues if it["kind"] == "overlap"]), 1
        )

    def test_gate_a_detects_text_overflowing_patch(self) -> None:
        fig, ax = plt.subplots(figsize=(6.4, 3.6), constrained_layout=True)
        ax.axis("off")
        ax.set_xlim(0.0, 10.0)
        ax.set_ylim(0.0, 6.0)
        # Narrow Rectangle and FancyBboxPatch whose widths cannot hold centered labels
        ax.add_patch(
            mpatches.Rectangle((4.5, 4.0), 1.0, 1.2, facecolor=ps.TINT_BLUE, edgecolor=ps.BLUE)
        )
        ax.text(5.0, 4.6, "超长标签文本必然冲出窄矩形框左右边界", ha="center", va="center", fontsize=11)
        ax.add_patch(
            mpatches.FancyBboxPatch(
                (4.5, 1.4),
                1.0,
                1.0,
                boxstyle="round,pad=0.0,rounding_size=0.1",
                facecolor=ps.TINT_GREEN,
                edgecolor=ps.GREEN,
            )
        )
        ax.text(5.0, 1.9, "超长圆角框测试文本冲出左右边缘", ha="center", va="center", fontsize=11)

        issues = ps.check_figure_text_collisions(fig, gates=("A",))
        gate_a = [it for it in issues if it["kind"] == "text_overflow_patch"]
        self.assertEqual(len(gate_a), 2)
        for item in gate_a:
            self.assertEqual(item["gate"], "A")
            self.assertIn("left", item["edges"])
            self.assertIn("right", item["edges"])
            self.assertGreater(item["overflow_px"], 1.5)

    def test_gate_b_detects_line_arrow_bar_spine_and_legend_collisions(self) -> None:
        # 1. Bare annotation text vs Line2D curve + opaque white bbox exemption
        fig, ax = plt.subplots(figsize=(6.4, 3.8), constrained_layout=True)
        x = np.linspace(0.0, 10.0, 200)
        ax.plot(x, np.full_like(x, 5.0), color=ps.BLUE, label="水平基准线")
        ax.set_xlim(0.0, 10.0)
        ax.set_ylim(0.0, 10.0)
        ax.text(5.0, 5.0, "裸文字压在线上", ha="center", va="center", fontsize=11)
        ax.text(
            2.0,
            5.0,
            "白底标注免检",
            ha="center",
            va="center",
            fontsize=10,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFFFFF", edgecolor=ps.BLUE),
        )
        # Bare text crossing left spine
        ax.text(0.0, 8.0, "压在左坐标轴线", ha="center", va="center", fontsize=10)
        # Arrow slicing across another bare text
        ax.text(8.0, 2.0, "箭头穿字", ha="center", va="center", fontsize=11)
        ax.add_patch(
            mpatches.FancyArrowPatch(
                (6.5, 2.0), (9.5, 2.0), arrowstyle="-|>", mutation_scale=12, color=ps.RED
            )
        )
        # Legend placed right over the y=5.0 curve
        ax.legend(loc="center")

        issues = ps.check_figure_text_collisions(fig, gates=("B",))
        gate_b = [it for it in issues if it["kind"] == "artist_collision"]

        self.assertTrue(
            any(
                it["subject_kind"] == "text"
                and it["obstacle_kind"] == "line"
                and it["text"] == "裸文字压在线上"
                for it in gate_b
            ),
            msg=f"Expected text-vs-line collision, got {gate_b}",
        )
        self.assertFalse(
            any(it["text"] == "白底标注免检" for it in gate_b),
            msg=f"White-backed text should be exempted, got {gate_b}",
        )
        self.assertTrue(
            any(
                it["subject_kind"] == "legend" and it["obstacle_kind"] == "line"
                for it in gate_b
            ),
            msg=f"Expected legend-vs-line collision, got {gate_b}",
        )
        self.assertTrue(
            any(
                it["subject_kind"] == "text"
                and it["obstacle_kind"] == "arrow"
                and it["text"] == "箭头穿字"
                for it in gate_b
            ),
            msg=f"Expected text-vs-arrow collision, got {gate_b}",
        )
        self.assertTrue(
            any(
                it["subject_kind"] == "text"
                and it["obstacle_kind"] == "spine"
                and it["text"] == "压在左坐标轴线"
                for it in gate_b
            ),
            msg=f"Expected text-vs-spine collision, got {gate_b}",
        )

        # 2. BarContainer collision
        fig_bar, ax_bar = plt.subplots(figsize=(6.0, 3.6), constrained_layout=True)
        ax_bar.bar([1, 2, 3], [6.0, 8.0, 5.0], width=0.6, color=ps.BLUE, label="柱状增益")
        ax_bar.set_ylim(0.0, 10.0)
        ax_bar.text(2.0, 4.0, "柱体遮字", ha="center", va="center", fontsize=11)
        bar_issues = ps.check_figure_text_collisions(fig_bar, gates=("B",))
        self.assertTrue(
            any(
                it["kind"] == "artist_collision" and it["obstacle_kind"] == "bar"
                for it in bar_issues
            ),
            msg=f"Expected text-vs-bar collision, got {bar_issues}",
        )

    def test_gate_c_detects_clip_on_half_clipping_and_legend_title_collision(self) -> None:
        fig, ax = plt.subplots(figsize=(6.4, 3.8), constrained_layout=True)
        x = np.linspace(0.0, 10.0, 100)
        ax.plot(x, np.sin(x), color=ps.BLUE, label="直达声信号")
        ax.set_xlim(0.0, 10.0)
        ax.set_ylim(-1.5, 1.5)
        # Partially clipped at right border of axes
        ax.text(9.85, 0.0, "右边界被裁切一半的标注", ha="left", va="center", clip_on=True, fontsize=10)
        # Raw top legend colliding directly with subplot title
        ax.set_title("被图例撞上的子图标题")
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0))

        issues = ps.check_figure_text_collisions(fig, gates=("C",))
        clipped = [it for it in issues if it["kind"] == "clipped_by_axes"]
        leg_title = [it for it in issues if it["kind"] == "legend_title_collision"]
        self.assertEqual(len(clipped), 1)
        self.assertEqual(clipped[0]["gate"], "C")
        self.assertIn("right", clipped[0]["edges"])
        self.assertGreaterEqual(len(leg_title), 1)
        self.assertEqual(leg_title[0]["gate"], "C")

    def test_gate_d_detects_font_hierarchy_and_a4_floor(self) -> None:
        # 1. Suptitle smaller than axes title + raw font < 8.5 pt
        fig, ax = plt.subplots(figsize=(6.2, 3.6), constrained_layout=True)
        ax.plot([0, 1], [0, 1], color=ps.BLUE)
        ax.set_title("子图标题偏大", fontsize=13.0)
        fig.suptitle("总标题反而更小", fontsize=12.0)
        ax.text(0.5, 0.2, "超小字号", ha="center", va="center", fontsize=7.2)

        issues = ps.check_figure_text_collisions(fig, gates=("D",))
        hier = [it for it in issues if it["kind"] == "font_hierarchy"]
        small = [it for it in issues if it["kind"] == "font_too_small"]
        self.assertEqual(len(hier), 1)
        self.assertEqual(hier[0]["gate"], "D")
        self.assertTrue(any(it["text"] == "超小字号" for it in small))

        # 2. Raw font >= 8.5 pt (9.5 pt) but wide 9.5 in canvas -> A4 effective 6.5 pt < 7.0 pt
        fig_wide, ax_wide = plt.subplots(figsize=(9.5, 3.6), constrained_layout=True)
        ax_wide.axis("off")
        ax_wide.text(0.5, 0.5, "宽图折算字号不足", ha="center", va="center", fontsize=9.5)
        wide_issues = ps.check_figure_text_collisions(fig_wide, gates=("D",))
        small_wide = [it for it in wide_issues if it["kind"] == "font_too_small"]
        self.assertEqual(len(small_wide), 1)
        self.assertLess(small_wide[0]["effective_a4_pt"], 7.0)

    def test_gate_e_detects_ascii_arrow_and_double_space(self) -> None:
        fig, ax = plt.subplots(figsize=(6.4, 3.6), constrained_layout=True)
        ax.axis("off")
        ax.text(0.25, 0.6, "STFT -> MVDR", ha="center", va="center", fontsize=11)
        ax.text(0.75, 0.6, "声源  定位", ha="center", va="center", fontsize=11)
        ax.text(0.5, 0.25, "STFT → MVDR 正常单空格", ha="center", va="center", fontsize=11)

        issues = ps.check_figure_text_collisions(fig, gates=("E",))
        gate_e = [it for it in issues if it["kind"] == "typography_hygiene"]
        self.assertEqual(len(gate_e), 2)
        by_text = {it["text"]: it["violations"] for it in gate_e}
        self.assertIn("ascii_arrow", by_text["STFT -> MVDR"])
        self.assertIn("double_space", by_text["声源 定位"])

    def test_save_book_figure_strict_layout_blocks_gate_and_width_violations(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_root = Path(tmpdir)

            # 1. Clean figure passes strict_layout=True
            fig_ok, ax_ok = plt.subplots(figsize=(6.8, 4.0), constrained_layout=True)
            x = np.linspace(0.0, 6.0, 120)
            ax_ok.plot(x, np.sin(x), color=ps.BLUE, label="直达声")
            ax_ok.plot(x, np.cos(x), color=ps.GREEN, linestyle="--", label="参考通道")
            ax_ok.set_title("双通道波形对比")
            ax_ok.set_xlabel("时间 (ms)")
            ax_ok.set_ylabel("幅度")
            ps.set_clean_suptitle(fig_ok, "严格门禁通过示例")
            ps.place_top_legend(ax_ok)

            ok_path = tmp_root / "clean_strict.png"
            ps.save_book_figure(fig_ok, ok_path, dpi=150, strict_layout=True, close=True)
            self.assertTrue(ok_path.exists())

            # 2. Gate E violation rejected before saving
            fig_bad, ax_bad = plt.subplots(figsize=(6.4, 3.6), constrained_layout=True)
            ax_bad.axis("off")
            ax_bad.text(0.5, 0.5, "Input -> Output", ha="center", va="center", fontsize=11)
            bad_path = tmp_root / "bad_gate.png"
            with self.assertRaises(ps.FigureLayoutError):
                ps.save_book_figure(fig_bad, bad_path, dpi=150, strict_layout=True, close=True)
            self.assertFalse(bad_path.exists())

            # 3. Saved PNG width > 9.5 in rejected even when Gate A-E fonts are large enough
            fig_wide, ax_wide = plt.subplots(figsize=(10.2, 3.6), constrained_layout=True)
            ax_wide.axis("off")
            ax_wide.text(0.5, 0.5, "超宽画布验证", ha="center", va="center", fontsize=14)
            wide_path = tmp_root / "too_wide.png"
            with self.assertRaises(ps.FigureLayoutError) as ctx:
                ps.save_book_figure(
                    fig_wide,
                    wide_path,
                    dpi=150,
                    bbox_inches=None,
                    strict_layout=True,
                    close=True,
                )
            self.assertIn("MAX_FIGURE_WIDTH", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
