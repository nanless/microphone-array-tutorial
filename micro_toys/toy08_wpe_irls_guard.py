#!/usr/bin/env python3
"""Ch.07 Micro-Toy 08: WPE IRLS Variance Weighting (5.25 -> 0.50) and Guard Delay Delta."""
from __future__ import annotations

import argparse
import numpy as np


# === CORE ALGORITHM (student fill-in target: 16 lines) ===
def wpe_irls_toy(use_weighting: bool = True, n_iter: int = 5) -> dict[str, float]:
    """Two-frame toy (vowel s=9.5 vs tail s=0.0, true g=0.5): OLS=5.25 vs IRLS=0.50."""
    u = np.array([1.0, 1.0])
    s_true = np.array([9.5, 0.0])
    g_true = 0.5
    y = s_true + g_true * u
    if not use_weighting:
        g_hat = float(np.dot(u, y) / np.dot(u, u))
    else:
        lam = y**2
        g_hat = 0.0
        for _ in range(n_iter):
            w = 1.0 / np.maximum(lam, 1e-6)
            g_hat = float(np.sum(w * u * y) / np.sum(w * u * u))
            lam = (y - g_hat * u) ** 2
    s_hat = y - g_hat * u
    return {
        "g_hat": g_hat,
        "vowel_est": float(s_hat[0]),
        "vowel_err": float(abs(s_hat[0] - s_true[0])),
        "tail_est": float(s_hat[1]),
    }


def guard_delay_vowel_test(delta: int = 4) -> dict[str, float]:
    """Steady vowel + late reverb at lag 4: delta=1 eats the vowel; delta=4 preserves it."""
    s = np.concatenate([np.ones(12), np.zeros(12)])
    y = np.zeros_like(s)
    for n in range(len(s)):
        y[n] = s[n] + (0.5 * y[n - 4] if n >= 4 else 0.0)
    idx = np.arange(delta, len(y))
    u, target = y[idx - delta], y[idx]
    lam = np.maximum(target**2, 1e-6)
    g_hat = 0.0
    for _ in range(5):
        w = 1.0 / np.maximum(lam, 1e-6)
        g_hat = float(np.sum(w * u * target) / np.sum(w * u * u))
        lam = (target - g_hat * u) ** 2
    out = y.copy()
    out[idx] = target - g_hat * u
    vowel_retain_db = 10 * np.log10(np.mean(out[4:12] ** 2) / np.mean(s[4:12] ** 2) + 1e-12)
    tail_supp_db = 10 * np.log10((np.mean(y[12:] ** 2) + 1e-12) / (np.mean(out[12:] ** 2) + 1e-12))
    return {"delta": float(delta), "g_hat": g_hat, "vowel_retain_db": float(vowel_retain_db), "tail_supp_db": float(tail_supp_db)}


def run_verify(en: bool) -> int:
    ok_w = wpe_irls_toy(use_weighting=True)
    bad_w = wpe_irls_toy(use_weighting=False)
    ok_d = guard_delay_vowel_test(delta=4)
    bad_d = guard_delay_vowel_test(delta=1)
    assert abs(bad_w["g_hat"] - 5.25) < 1e-9 and abs(ok_w["g_hat"] - 0.5) < 1e-3
    assert ok_w["vowel_err"] < 1e-2 and bad_w["vowel_err"] > 4.5
    assert ok_d["vowel_retain_db"] > -1.0 and ok_d["tail_supp_db"] > 40.0
    assert bad_d["vowel_retain_db"] < -10.0
    msg = "[PASS] toy08 WPE checks: OLS=5.25 vs IRLS=0.50, delta=4 preserves vowel vs delta=1 eats vowel"
    if not en:
        msg = "[通过] toy08 WPE 全部物理断言通过：无权重 OLS=5.25 vs IRLS=0.50，delta=4 保留元音 vs delta=1 吞噬元音"
    print(msg)
    return 0


def print_student(en: bool) -> int:
    if en:
        print("=== Toy 08 Student Exercise (Ch.07) ===\n"
              "Target functions: wpe_irls_toy & guard_delay_vowel_test [lines 10-52]\n"
              "Task: Clear the IRLS loop and guard-delay slice, then rewrite variance-weighted WPE estimation.\n"
              "Hints:\n"
              "  1. Iterate `w = 1.0 / np.maximum(lam, 1e-6)`, `g_hat = sum(w*u*y) / sum(w*u*u)`, `lam = (y - g_hat*u)**2`.\n"
              "  2. Predict from `u = y[idx - delta]` with guard delay `delta = 4` so adjacent vowel frames stay untouched.\n"
              "Verify: python micro_toys/toy08_wpe_irls_guard.py --verify --en")
    else:
        print("=== Toy 08 动手挖空练习（第 7 章）===\n"
              "目标函数：wpe_irls_toy 与 guard_delay_vowel_test（第 10-52 行）\n"
              "任务：清空核心迭代与延迟切片，亲手补全 WPE 方差加权 IRLS 与保护延迟预测代码。\n"
              "提示：\n"
              "  1. IRLS 交替更新 `w = 1.0 / np.maximum(lam, 1e-6)`、`g_hat = sum(w*u*y) / sum(w*u*u)` 与 `lam = (y - g_hat*u)**2`。\n"
              "  2. 历史参考帧取 `u = y[idx - delta]`，保护延迟 `delta = 4` 跳过相邻强相关元音帧防吞噬直达声。\n"
              "验收命令：python micro_toys/toy08_wpe_irls_guard.py --verify")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch.07 Micro-Toy 08: WPE IRLS and Guard Delay")
    ap.add_argument("--mode", choices=["baseline"], default="baseline")
    ap.add_argument("--break", dest="fault", choices=["delta1", "no_weighting"], default=None)
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()

    if args.verify:
        return run_verify(args.en)
    if args.student:
        return print_student(args.en)

    irls = wpe_irls_toy(use_weighting=(args.fault != "no_weighting"))
    gd = guard_delay_vowel_test(delta=(1 if args.fault == "delta1" else 4))

    if args.en:
        tag = f"BREAK:{args.fault}" if args.fault else "BASELINE"
        print(f"=== toy08 WPE IRLS & Guard Delay [{tag}] ===")
        print(f"{'Experiment':<24} | {'Estimate':<24} | {'Outcome'}")
        print("-" * 72)
        print(f"{'2-frame g_true=0.50':<24} | g_hat={irls['g_hat']:<6.2f} vowel={irls['vowel_est']:<5.2f} | vowel_err={irls['vowel_err']:.2f}")
        print(f"{'Vowel guard (Delta=' + str(int(gd['delta'])) + ')':<24} | g_hat={gd['g_hat']:<6.2f} tail={gd['tail_supp_db']:>5.1f}dB | vowel_gain={gd['vowel_retain_db']:+.1f} dB")
        if args.fault == "no_weighting":
            print("Diagnosis: Unweighted OLS fits the loud vowel frame, inflating g_hat to 5.25 and destroying the vowel.")
        elif args.fault == "delta1":
            print("Diagnosis: Delta=1 lets the predictor match adjacent vowel frames (g_hat~1.0), eating direct speech.")
        else:
            print("Takeaway: IRLS variance weighting nails g=0.50 while guard delay Delta=4 wipes reverb tail without eating vowels.")
    else:
        tag = f"故障注入:{args.fault}" if args.fault else "基线正常"
        print(f"=== toy08 WPE 加权预测与保护延迟 [{tag}] ===")
        print(f"{'实验项':<20} | {'核心估计值':<26} | {'物理后果'}")
        print("-" * 70)
        print(f"{'双帧真值g=0.50':<20} | 估g={irls['g_hat']:<5.2f} 元音={irls['vowel_est']:<5.2f}    | 元音误差={irls['vowel_err']:.2f}")
        print(f"{'元音保护(Delta=' + str(int(gd['delta'])) + ')':<20} | 估g={gd['g_hat']:<5.2f} 尾音压={gd['tail_supp_db']:>4.1f}dB | 元音保留={gd['vowel_retain_db']:+.1f} dB")
        if args.fault == "no_weighting":
            print("故障诊断：无权重 OLS 被强元音帧绑架，把真实衰减 0.50 爆估成 5.25，直接毁掉元音直达声。")
        elif args.fault == "delta1":
            print("故障诊断：保护延迟 Delta=1 过小，预测器把相邻强相关元音帧当混响一并减去，元音能量塌陷。")
        else:
            print("核心结论：WPE 用 5 轮 IRLS 方差加权精准还原 g=0.50，并用保护延迟 Delta=4 保住元音、净除尾音。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
