#!/usr/bin/env python3
"""Toy 01 (Quickstart / Ch.01): Two-mic delay-and-sum alignment (+3.01 dB gain)."""
from __future__ import annotations

import argparse
import sys
import numpy as np

FS = 16000
N_SAMPLES = 16000
TRUE_DELAY = 4  # Mic 2 arrives 4 samples (0.25 ms) later than Mic 1.


# === CORE ALGORITHM (student fill-in target: 4 lines) ===
def align_and_average(x1: np.ndarray, x2: np.ndarray, delay: int, sign: int = -1) -> np.ndarray:
    """Shift mic-2 by sign * delay samples and average both channels."""
    x2_aligned = np.roll(x2, sign * delay)
    return 0.5 * (x1 + x2_aligned)


def make_signals(correlated_noise: bool = False, seed: int = 2026) -> tuple[np.ndarray, ...]:
    rng = np.random.default_rng(seed)
    t = np.arange(N_SAMPLES) / FS
    # Odd harmonics (1 kHz + 3 kHz): 2*delay = 8 samples is exactly half a cycle (180 deg).
    target = np.sin(2.0 * np.pi * 1000.0 * t) + 0.6 * np.sin(2.0 * np.pi * 3000.0 * t)
    target /= np.sqrt(np.mean(target**2))
    s1 = target
    s2 = np.roll(target, TRUE_DELAY)

    if correlated_noise:
        # Low-frequency 150 Hz hum arrives nearly in-phase across closely spaced mics.
        hum = np.sin(2.0 * np.pi * 150.0 * t + 0.3) + 0.3 * np.sin(2.0 * np.pi * 210.0 * t)
        hum /= np.sqrt(np.mean(hum**2))
        v1, v2 = hum, hum.copy()
    else:
        v1 = rng.standard_normal(N_SAMPLES)
        v2 = rng.standard_normal(N_SAMPLES)
        v1 /= np.sqrt(np.mean(v1**2))
        v2 /= np.sqrt(np.mean(v2**2))
    return s1, s2, v1, v2


def measure_snr(s1: np.ndarray, s2: np.ndarray, v1: np.ndarray, v2: np.ndarray, sign: int) -> dict[str, float]:
    y_sig = align_and_average(s1, s2, TRUE_DELAY, sign=sign)
    y_noi = align_and_average(v1, v2, TRUE_DELAY, sign=sign)
    sl = slice(16, N_SAMPLES - 16)
    p_s_in, p_v_in = float(np.mean(s1[sl] ** 2)), float(np.mean(v1[sl] ** 2))
    p_s_out, p_v_out = float(np.mean(y_sig[sl] ** 2)), float(np.mean(y_noi[sl] ** 2))
    snr_in = float(10.0 * np.log10(p_s_in / p_v_in))
    snr_in = 0.0 if abs(snr_in) < 5e-3 else snr_in
    snr_out = float(10.0 * np.log10(max(p_s_out, 1e-12) / max(p_v_out, 1e-12)))
    return {
        "p_s_out": p_s_out,
        "p_v_out": p_v_out,
        "snr_in_db": float(snr_in),
        "snr_out_db": float(snr_out),
        "gain_db": float(snr_out - snr_in),
    }


def run_verify(en: bool) -> int:
    s1, s2, v1, v2 = make_signals(correlated_noise=False)
    base = measure_snr(s1, s2, v1, v2, sign=-1)
    bad_sign = measure_snr(s1, s2, v1, v2, sign=+1)
    s1c, s2c, v1c, v2c = make_signals(correlated_noise=True)
    corr = measure_snr(s1c, s2c, v1c, v2c, sign=-1)

    assert abs(base["p_s_out"] - 1.0) < 1e-6, f"Target power drift: {base['p_s_out']}"
    assert abs(base["p_v_out"] - 0.5) < 0.03, f"Noise power not halved: {base['p_v_out']}"
    assert abs(base["gain_db"] - 3.01) < 0.25, f"Expected ~+3.01 dB gain, got {base['gain_db']:.2f}"
    assert bad_sign["snr_out_db"] < -20.0, f"Wrong sign did not cancel target: {bad_sign['snr_out_db']:.2f}"
    assert corr["gain_db"] < 0.25, f"Correlated noise should collapse gain, got {corr['gain_db']:.2f}"
    print("[PASS] Toy 01 verified: +3.01 dB baseline gain, wrong_sign cancellation, correlated_noise collapse."
          if en else "[通过] Toy 01 验收通过：基线增益约 +3.01 dB，反向符号触发目标自消，相关噪声使降噪失效。")
    return 0


def print_student(en: bool) -> None:
    if en:
        print("=== Toy 01 Student Exercise (Quickstart / Ch.01) ===\n"
              "Target function: align_and_average(x1, x2, delay, sign=-1) [lines 15-18]\n"
              "Task: Remove its body and rewrite the 2-line time-alignment and averaging rule.\n"
              "Hints:\n"
              "  1. Mic 2 lags Mic 1 by `delay` samples, so advancing it uses `np.roll(x2, sign * delay)`.\n"
              "  2. Equal-weight average is `0.5 * (x1 + x2_aligned)` so target stays 1x while variance halves.\n"
              "Verify: python micro_toys/toy01_two_mic_align.py --verify --en")
    else:
        print("=== Toy 01 动手挖空练习（前哨 / 第 1 章）===\n"
              "目标函数：align_and_average(x1, x2, delay, sign=-1)（第 15-18 行）\n"
              "任务：清空函数体，亲手补全 2 行两麦时延对齐与等权平均代码。\n"
              "提示：\n"
              "  1. 麦 2 比麦 1 晚到 delay 个采样点，往前拉齐应写 `np.roll(x2, sign * delay)`（默认 sign=-1）。\n"
              "  2. 两路等权平均 `0.5 * (x1 + x2_aligned)` 使目标幅度保持 1，独立噪声功率减半。\n"
              "验收命令：python micro_toys/toy01_two_mic_align.py --verify")


def main() -> int:
    parser = argparse.ArgumentParser(description="Toy 01: Two-mic delay-and-sum alignment.")
    parser.add_argument("--mode", default="baseline", choices=["baseline"])
    parser.add_argument("--break", dest="fault", choices=["wrong_sign", "correlated_noise"], default=None)
    parser.add_argument("--student", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--en", action="store_true")
    args = parser.parse_args()

    if args.student:
        print_student(args.en)
        return 0
    if args.verify:
        return run_verify(args.en)

    s1, s2, v1, v2 = make_signals(correlated_noise=(args.fault == "correlated_noise"))
    sign = +1 if args.fault == "wrong_sign" else -1
    m = measure_snr(s1, s2, v1, v2, sign=sign)
    tag = args.fault or args.mode

    if args.en:
        print(f"=== Toy 01: Two-Mic Delay-and-Sum [{tag}] ===")
        print(f"{'Metric':<24} | {'Input (Mic 1)':>14} | {'Output (2-Mic)':>14}")
        print("-" * 58)
        print(f"{'Target Power':<24} | {1.000:>14.4f} | {m['p_s_out']:>14.4f}")
        print(f"{'Noise Power':<24} | {1.000:>14.4f} | {m['p_v_out']:>14.4f}")
        print(f"{'SNR (dB)':<24} | {m['snr_in_db']:>+14.2f} | {m['snr_out_db']:>+14.2f}")
        print(f"{'SNR Gain (dB)':<24} | {'0.00':>14} | {m['gain_db']:>+14.2f}")
        if args.fault == "wrong_sign":
            print("Diagnosis: Flipped delay sign doubled the lag to 8 samples (180 deg out of phase), canceling the target.")
        elif args.fault == "correlated_noise":
            print("Diagnosis: Low-frequency hum is nearly identical across mics, so averaging fails to halve noise power.")
        else:
            print("Takeaway: Aligning Mic 2 keeps target power at 1.00 while halving independent noise to 0.50 (+3.01 dB).")
    else:
        print(f"=== Toy 01：两麦延迟对齐平均 [{tag}] ===")
        print(f"{'指标':<18} | {'输入（麦 1）':>12} | {'输出（两麦平均）':>14}")
        print("-" * 56)
        print(f"{'目标功率':<18} | {1.000:>14.4f} | {m['p_s_out']:>16.4f}")
        print(f"{'噪声功率':<18} | {1.000:>14.4f} | {m['p_v_out']:>16.4f}")
        print(f"{'信噪比 SNR (dB)':<18} | {m['snr_in_db']:>+14.2f} | {m['snr_out_db']:>+16.2f}")
        print(f"{'SNR 净增益 (dB)':<18} | {'0.00':>14} | {m['gain_db']:>+16.2f}")
        if args.fault == "wrong_sign":
            print("故障诊断：对齐符号写反，延迟从 4 点拉大到 8 点（恰好半周期 180 度反相），两路目标波形直接对消。")
        elif args.fault == "correlated_noise":
            print("故障诊断：低频嗡声在两麦间近乎同相，对齐平均无法消除相关交叉项，+3.01 dB 降噪收益基本归零。")
        else:
            print("物理结论：正确对齐后目标功率保持 1.00，独立白噪功率减半至 0.50，实得增益约 +3.01 dB。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
