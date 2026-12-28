#!/usr/bin/env python3
"""Toy 03 (Ch.03): 4-mic ULA spatial aliasing (grating lobes) and 3-frequency broadband debunking."""
from __future__ import annotations

import argparse
import sys
import numpy as np

M = 4
C_M_S = 343.0
TRUE_DEG = 30.0
F_SINGLE = 4000.0
F_BROADBAND = (2600.0, 3300.0, 4000.0)
GRID_DEG = np.linspace(-90.0, 90.0, 361)


# === CORE ALGORITHM (student fill-in target: 11 lines) ===
def scan_beampattern_db(d_m: float, freqs_hz: tuple[float, ...], true_deg: float = TRUE_DEG) -> np.ndarray:
    """Average narrowband 4-mic DSB power responses across freqs_hz (in dB)."""
    m_idx = np.arange(M)
    sin_grid = np.sin(np.deg2rad(GRID_DEG))
    power = np.zeros_like(GRID_DEG)
    for f in freqs_hz:
        a_true = np.exp(+1j * 2.0 * np.pi * f * d_m / C_M_S * m_idx * np.sin(np.deg2rad(true_deg)))
        A_scan = np.exp(+1j * 2.0 * np.pi * f * d_m / C_M_S * m_idx[:, None] * sin_grid[None, :])
        power += np.abs((a_true.conj() @ A_scan) / M) ** 2
    return 10.0 * np.log10(np.maximum(power / len(freqs_hz), 1e-12))


def summarize_spectrum(spec_db: np.ndarray) -> dict[str, float]:
    true_idx = int(np.argmin(np.abs(GRID_DEG - TRUE_DEG)))
    peaks = [i for i in range(1, len(spec_db) - 1) if spec_db[i] > spec_db[i - 1] and spec_db[i] > spec_db[i + 1]]
    false_peaks = [i for i in peaks if abs(GRID_DEG[i] - TRUE_DEG) > 12.0]
    best_false = max(false_peaks, key=lambda i: spec_db[i])
    return {
        "true_db": float(spec_db[true_idx]),
        "false_deg": float(GRID_DEG[best_false]),
        "false_db": float(spec_db[best_false]),
        "margin_db": float(spec_db[true_idx] - spec_db[best_false]),
    }


def run_verify(en: bool) -> int:
    safe = summarize_spectrum(scan_beampattern_db(0.04, (F_SINGLE,)))
    wide_nb = summarize_spectrum(scan_beampattern_db(0.12, (F_SINGLE,)))
    wide_bb = summarize_spectrum(scan_beampattern_db(0.12, F_BROADBAND))

    assert safe["margin_db"] > 10.0, f"Safe spacing should suppress sidelobes >10 dB: {safe}"
    assert abs(wide_nb["false_db"]) < 0.05, f"Wide spacing @4kHz must produce 0 dB grating lobe: {wide_nb}"
    assert wide_bb["margin_db"] > 3.5, f"3-freq average should knock down grating lobes: {wide_bb}"
    print("[PASS] Toy 03 verified: d=4 cm has zero grating lobes, d=12 cm spawns 0 dB ghost, 3-freq average exposes it."
          if en else "[通过] Toy 03 验收通过：4 cm 间距无栅瓣，12 cm 单频冒出 0 dB 假峰，三频平均成功打假。")
    return 0


def print_student(en: bool) -> None:
    if en:
        print("=== Toy 03 Student Exercise (Ch.03) ===\n"
              "Target function: scan_beampattern_db(d_m, freqs_hz, true_deg) [lines 18-27]\n"
              "Task: Implement the 4-mic ULA steering manifold and average power across frequencies.\n"
              "Hints:\n"
              "  1. Positive-exponent phase per element: `+2*pi*f*d_m/C_M_S * m_idx * sin(theta)`.\n"
              "  2. Narrowband power: `abs((a_true.conj() @ A_scan) / M) ** 2`; average across `freqs_hz`.\n"
              "Verify: python micro_toys/toy03_spatial_aliasing.py --verify --en")
    else:
        print("=== Toy 03 动手挖空练习（第 3 章）===\n"
              "目标函数：scan_beampattern_db(d_m, freqs_hz, true_deg)（第 18-27 行）\n"
              "任务：补全 4 麦均匀线阵正指数导向矢量扫描与多频功率平均代码。\n"
              "提示：\n"
              "  1. 各阵元正指数相位：`+2*pi*f*d_m/C_M_S * m_idx * sin(theta)`（正角时麦 2 更近先到）。\n"
              "  2. 单频响应功率为 `abs((a_true.conj() @ A_scan) / M) ** 2`，再对多个频率求平均转分贝。\n"
              "验收命令：python micro_toys/toy03_spatial_aliasing.py --verify")


def main() -> int:
    parser = argparse.ArgumentParser(description="Toy 03: Spatial aliasing and 3-frequency debunking.")
    parser.add_argument("--mode", default="baseline", choices=["baseline"])
    parser.add_argument("--break", dest="fault", choices=["wide_spacing"], default=None)
    parser.add_argument("--student", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--en", action="store_true")
    args = parser.parse_args()

    if args.student:
        print_student(args.en)
        return 0
    if args.verify:
        return run_verify(args.en)

    if args.fault == "wide_spacing":
        nb = summarize_spectrum(scan_beampattern_db(0.12, (F_SINGLE,)))
        bb = summarize_spectrum(scan_beampattern_db(0.12, F_BROADBAND))
        rows = [
            ("Wide d=12cm @4kHz" if args.en else "大间距 12cm 单频 4kHz", nb),
            ("Wide d=12cm 3-Freq" if args.en else "大间距 12cm 三频打假", bb),
        ]
    else:
        safe = summarize_spectrum(scan_beampattern_db(0.04, (F_SINGLE,)))
        safe_bb = summarize_spectrum(scan_beampattern_db(0.04, F_BROADBAND))
        rows = [
            ("Safe d=4cm @4kHz" if args.en else "安全 4cm 单频 4kHz", safe),
            ("Safe d=4cm 3-Freq" if args.en else "安全 4cm 三频平均", safe_bb),
        ]

    tag = args.fault or args.mode
    if args.en:
        print(f"=== Toy 03: 4-Mic ULA Spatial Aliasing [{tag}] (true={TRUE_DEG:+.1f} deg, lambda/2=4.29 cm) ===")
        print(f"{'Configuration':<22} | {'True (+30d)':>11} | {'Top False Peak':>18} | {'Margin':>9}")
        print("-" * 70)
        for name, r in rows:
            fp = f"{r['false_deg']:+6.1f}d ({r['false_db']:+5.1f}dB)"
            print(f"{name:<22} | {r['true_db']:>+9.2f}dB | {fp:>18} | {r['margin_db']:>+7.2f}dB")
        if args.fault == "wide_spacing":
            print("Diagnosis: At d=12 cm (> lambda/2), 4 kHz spawns a 0.00 dB ghost lobe; 3-freq averaging breaks it because ghosts shift with frequency.")
        else:
            print("Takeaway: Keeping d=4 cm < lambda/2 (4.29 cm) leaves a single 0.00 dB main lobe with >11 dB margin.")
    else:
        print(f"=== Toy 03：4 麦线阵空间混叠与三频打假 [{tag}]（真值 {TRUE_DEG:+.1f}°，4 kHz 半波长 4.29 cm）===")
        print(f"{'实验配置':<20} | {'真峰 +30°':>10} | {'最强假峰位置与高度':>20} | {'真假峰差':>9}")
        print("-" * 72)
        for name, r in rows:
            fp = f"{r['false_deg']:+6.1f}° ({r['false_db']:+5.1f} dB)"
            print(f"{name:<18} | {r['true_db']:>+7.2f} dB | {fp:>20} | {r['margin_db']:>+6.2f} dB")
        if args.fault == "wide_spacing":
            print("故障诊断：间距拉大到 12 cm 后，4 kHz 单频出现 0.00 dB 等高栅瓣假峰；2.6/3.3/4.0 kHz 三频平均因假峰随频率漂移而成功压低假峰。")
        else:
            print("物理结论：保持 d = 4 cm < 半波长 4.29 cm 时全视场无栅瓣，真峰高出最强旁瓣超过 11 dB。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
