#!/usr/bin/env python3
"""Ch.08 Micro-Toy 09: ICA Max-Kurtosis Rotation (36.9 deg) and Cross-Band Permutation Alignment."""
from __future__ import annotations

import argparse
import numpy as np


# === CORE ALGORITHM (student fill-in target: 15 lines) ===
def excess_kurtosis(z: np.ndarray) -> float:
    zc = (z - np.mean(z)) / (np.std(z) + 1e-12)
    return float(np.mean(zc**4) - 3.0)


def ica_kurtosis_scan(gaussian_source: bool = False) -> dict[str, float]:
    """Mix two sources by 36.87 deg (3-4-5 triangle); recover angle by maximizing kurtosis."""
    rng = np.random.default_rng(808)
    n = 4000
    if gaussian_source:
        s = rng.standard_normal((2, n))
    else:
        mask = rng.random((2, n)) < 0.12
        s = rng.standard_normal((2, n)) * mask
    s = (s - s.mean(axis=1, keepdims=True)) / s.std(axis=1, keepdims=True)
    theta_true = np.degrees(np.arctan2(3.0, 4.0))
    c, sn = 0.8, 0.6
    mix = np.array([[c, -sn], [sn, c]]) @ s
    angles = np.linspace(0.0, 89.9, 900)
    scores = []
    for deg in angles:
        rad = np.radians(deg)
        u = np.array([[np.cos(rad), np.sin(rad)], [-np.sin(rad), np.cos(rad)]]) @ mix
        scores.append(abs(excess_kurtosis(u[0])) + abs(excess_kurtosis(u[1])))
    best_deg = float(angles[int(np.argmax(scores))])
    ang_err = min(abs(best_deg - theta_true), abs((90.0 - best_deg) - theta_true))
    return {
        "k_src": excess_kurtosis(s[0]),
        "k_mix": excess_kurtosis(mix[0]),
        "best_deg": best_deg,
        "ang_err": float(ang_err),
    }


def cross_band_perm_align(perm_swap: bool = False) -> dict[str, float]:
    """Align high-band speaker slots to low-band envelopes via correlation."""
    t = np.linspace(0, 4.0, 400)
    env_m = (np.sin(2 * np.pi * 1.1 * t) > 0.2).astype(float)
    env_f = (np.cos(2 * np.pi * 1.7 * t) > 0.3).astype(float)
    low_band = np.vstack([env_m, env_f])
    high_raw = np.vstack([env_f, env_m])  # inverted order in high band
    corr_keep = np.corrcoef(low_band[0], high_raw[0])[0, 1] + np.corrcoef(low_band[1], high_raw[1])[0, 1]
    corr_flip = np.corrcoef(low_band[0], high_raw[1])[0, 1] + np.corrcoef(low_band[1], high_raw[0])[0, 1]
    aligned = high_raw if perm_swap else (high_raw[::-1] if corr_flip > corr_keep else high_raw)
    match_score = 0.5 * (
        np.corrcoef(low_band[0], aligned[0])[0, 1] + np.corrcoef(low_band[1], aligned[1])[0, 1]
    )
    return {"aligned_corr": float(match_score), "swapped_correct": float(match_score > 0.9)}


def run_verify(en: bool) -> int:
    ok_ica = ica_kurtosis_scan(gaussian_source=False)
    bad_ica = ica_kurtosis_scan(gaussian_source=True)
    ok_p = cross_band_perm_align(perm_swap=False)
    bad_p = cross_band_perm_align(perm_swap=True)
    assert ok_ica["k_src"] > 10.0 and ok_ica["k_mix"] < 0.7 * ok_ica["k_src"]
    assert abs(ok_ica["best_deg"] - 36.87) < 1.0 and ok_ica["ang_err"] < 1.0
    assert abs(bad_ica["k_src"]) < 0.3 and abs(bad_ica["k_mix"]) < 0.3
    assert ok_p["aligned_corr"] > 0.99 and bad_p["aligned_corr"] < 0.2
    msg = "[PASS] toy09 ICA checks: kurtosis drop, 36.9 deg recovery, and cross-band envelope lock"
    if not en:
        msg = "[通过] toy09 ICA 全部物理断言通过：混合峰度暴跌、36.9° 精准还原、跨频包络锁定排列"
    print(msg)
    return 0


def print_student(en: bool) -> int:
    if en:
        print("=== Toy 09 Student Exercise (Ch.08) ===\n"
              "Target functions: excess_kurtosis, ica_kurtosis_scan & cross_band_perm_align [lines 10-57]\n"
              "Task: Rewrite excess kurtosis, 2x2 rotation angle search, and envelope-correlation permutation alignment.\n"
              "Hints:\n"
              "  1. Standardized kurtosis is `np.mean(zc**4) - 3.0`; rotate `mix` by `[[cos, sin], [-sin, cos]]` to maximize `|k0|+|k1|`.\n"
              "  2. Compare `corr_keep` vs `corr_flip` between low/high envelopes and flip `high_raw[::-1]` when `corr_flip > corr_keep`.\n"
              "Verify: python micro_toys/toy09_ica_kurtosis_perm.py --verify --en")
    else:
        print("=== Toy 09 动手挖空练习（第 8 章）===\n"
              "目标函数：excess_kurtosis、ica_kurtosis_scan 与 cross_band_perm_align（第 10-57 行）\n"
              "任务：清空核心计算块，亲手补全超额峰度、2x2 旋转最大峰度扫描与跨频包络排列对齐。\n"
              "提示：\n"
              "  1. 标准化超额峰度为 `np.mean(zc**4) - 3.0`；用旋转矩阵 `[[cos, sin], [-sin, cos]] @ mix` 最大化 `|k0|+|k1|` 还原 36.9°。\n"
              "  2. 比较高低频包络相关 `corr_keep` 与 `corr_flip`，当 `corr_flip > corr_keep` 时翻转高频通道 `high_raw[::-1]`。\n"
              "验收命令：python micro_toys/toy09_ica_kurtosis_perm.py --verify")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch.08 Micro-Toy 09: ICA Kurtosis & Permutation Alignment")
    ap.add_argument("--mode", choices=["baseline"], default="baseline")
    ap.add_argument("--break", dest="fault", choices=["perm_swap", "gaussian_source"], default=None)
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()

    if args.verify:
        return run_verify(args.en)
    if args.student:
        return print_student(args.en)

    ica = ica_kurtosis_scan(gaussian_source=(args.fault == "gaussian_source"))
    perm = cross_band_perm_align(perm_swap=(args.fault == "perm_swap"))

    if args.en:
        tag = f"BREAK:{args.fault}" if args.fault else "BASELINE"
        print(f"=== toy09 ICA Kurtosis & Permutation [{tag}] ===")
        print(f"{'Stage':<24} | {'Measurements':<28} | {'Status'}")
        print("-" * 72)
        print(f"{'Kurtosis (src -> mix)':<24} | {ica['k_src']:>6.2f} -> {ica['k_mix']:<6.2f}             | drop={ica['k_src']-ica['k_mix']:+.2f}")
        print(f"{'Angle scan (true 36.9)':<24} | best={ica['best_deg']:>5.1f} deg               | err={ica['ang_err']:.2f} deg")
        print(f"{'Cross-band env lock':<24} | corr={perm['aligned_corr']:>+.3f}                  | lock={'OK' if perm['swapped_correct'] else 'BROKEN'}")
        if args.fault == "gaussian_source":
            print("Diagnosis: Gaussian sources are rotation-invariant (kurtosis~0), making blind unmixing unidentifiable.")
        elif args.fault == "perm_swap":
            print("Diagnosis: Skipping envelope correlation stitches male lows with female highs (corr collapses).")
        else:
            print("Takeaway: Maximizing kurtosis recovers 36.9 deg unmixing, and envelope sync fixes cross-band permutation.")
    else:
        tag = f"故障注入:{args.fault}" if args.fault else "基线正常"
        print(f"=== toy09 ICA 峰度与跨频排列对齐 [{tag}] ===")
        print(f"{'环节':<20} | {'关键数值':<28} | {'判定指标'}")
        print("-" * 70)
        print(f"{'峰度(原声->混合)':<20} | {ica['k_src']:>6.2f} -> {ica['k_mix']:<6.2f}             | 暴跌={ica['k_src']-ica['k_mix']:+.2f}")
        print(f"{'旋转扫描(真值36.9度)':<20} | 还原={ica['best_deg']:>5.1f} 度                 | 误差={ica['ang_err']:.2f} 度")
        print(f"{'跨频包络排列对齐':<20} | 相关={perm['aligned_corr']:>+.3f}                  | 状态={'对齐' if perm['swapped_correct'] else '错拼'}")
        if args.fault == "gaussian_source":
            print("故障诊断：高斯分布旋转不变，源与混合峰度都贴近 0，ICA 失去可辨识性、无法锁定 36.9°。")
        elif args.fault == "perm_swap":
            print("故障诊断：未按跨频包络相关重排，男声低频与女声高频错拼，跨频一致性彻底崩塌。")
        else:
            print("核心结论：混合压低峰度，旋转找最大峰度精准还原 36.9°，跨频包络相关锁定男女声排列。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
