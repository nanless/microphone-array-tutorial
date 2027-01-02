#!/usr/bin/env python3
"""Toy 16 (Ch.08/15): 3-Speaker uPIT Permutation Matching & Silence-Aware Target-Absent Loss."""
from __future__ import annotations

import argparse
from itertools import permutations
import sys
import numpy as np

EPS, TAU_SILENT = 1e-8, 1e-3


# === CORE ALGORITHM (student fill-in target: 35 lines) ===
def sisdr_db(est: np.ndarray, ref: np.ndarray, eps: float = EPS) -> float:
    """Scale-invariant SDR in dB (unstable gradient when target ||ref||^2 == 0)."""
    alpha = float(np.dot(est, ref)) / (float(np.dot(ref, ref)) + eps)
    proj = alpha * ref
    noise = est - proj
    return float(10.0 * np.log10((float(np.dot(proj, proj)) + eps) / (float(np.dot(noise, noise)) + eps)))


def upit_best_sisdr(ests: np.ndarray, refs: np.ndarray, use_pit: bool = True) -> tuple[float, tuple[int, ...]]:
    """Find best permutation over K! assignments (or fixed identity order when use_pit=False)."""
    k = refs.shape[0]
    perms = list(permutations(range(k))) if use_pit else [tuple(range(k))]
    best_val, best_p = -1e9, perms[0]
    for p in perms:
        val = float(np.mean([sisdr_db(ests[i], refs[p[i]]) for i in range(k)]))
        if val > best_val:
            best_val, best_p = val, p
    return best_val, best_p


def silent_loss_and_grad(
    est: np.ndarray, ref: np.ndarray, mix: np.ndarray, naive: bool = False
) -> tuple[float, np.ndarray]:
    """Dual-mode silence-aware loss vs naive SI-SDR when target is absent (ref == 0)."""
    if not naive and float(np.dot(ref, ref)) <= 1e-10:
        mix_e, est_e = max(float(np.dot(mix, mix)), EPS), float(np.dot(est, est))
        loss = float(10.0 * np.log10((est_e + TAU_SILENT * mix_e) / mix_e))
        grad = (20.0 / np.log(10.0)) * est / (est_e + TAU_SILENT * mix_e)
        return loss, grad
    est_e = float(np.dot(est, est))
    return -sisdr_db(est, ref, eps=EPS), (20.0 / np.log(10.0)) * est / (est_e + EPS)


def run_demo(fault: str | None = None, real_mix: np.ndarray | None = None) -> dict[str, float | str]:
    rng, n = np.random.default_rng(2026), 1600
    t = np.arange(n) / 16000.0
    s0 = np.sin(2.0 * np.pi * 220.0 * t) * (1.0 + 0.4 * np.sin(2.0 * np.pi * 5.0 * t))
    s1 = np.sin(2.0 * np.pi * 370.0 * t + 0.7) * (1.0 + 0.4 * np.cos(2.0 * np.pi * 7.0 * t))
    s2 = np.sin(2.0 * np.pi * 580.0 * t + 1.3) * (1.0 + 0.3 * np.sin(2.0 * np.pi * 11.0 * t))
    refs = np.vstack([s0, s1, s2])
    refs /= np.linalg.norm(refs, axis=1, keepdims=True)

    ests = refs[[2, 0, 1]] + 0.08 * (rng.standard_normal(refs.shape) / np.sqrt(n))
    pit_db, chosen_p = upit_best_sisdr(ests, refs, use_pit=(fault != "fixed_order"))

    mix = real_mix[:n].copy() if (real_mix is not None and len(real_mix) >= n) else (s1 + s2)
    mix /= max(float(np.linalg.norm(mix)), 1e-6)
    s_absent = np.zeros(n, dtype=float)
    naive = fault == "naive_sisdr_silent"

    # Evaluate gradient spike at near-silent residual leak (1e-3 of mix amplitude = -60 dB).
    loss0, grad0 = silent_loss_and_grad(1e-3 * mix, s_absent, mix, naive=naive)
    x = 0.08 * mix.copy()
    for _ in range(40):
        _, g = silent_loss_and_grad(x, s_absent, mix, naive=naive)
        x = x - 1e-4 * g
    leak_out_db = float(10.0 * np.log10(max(float(np.dot(x, x)), 1e-12)))
    return {"pit_db": pit_db, "perm": str(chosen_p), "silent_loss": loss0,
            "grad_norm": float(np.linalg.norm(grad0)), "leak_out_db": leak_out_db}


def run_verify(en: bool) -> int:
    base, fixed, naive = run_demo(None), run_demo("fixed_order"), run_demo("naive_sisdr_silent")
    assert float(base["pit_db"]) > 20.0 and base["perm"] == "(2, 0, 1)" and float(fixed["pit_db"]) < -15.0
    assert float(base["grad_norm"]) < 15.0 and float(naive["grad_norm"]) > 5000.0
    assert float(base["leak_out_db"]) < -40.0 and float(naive["leak_out_db"]) > -20.0
    print(f"[PASS] Toy 16 verified: uPIT={base['pit_db']:+.1f} vs fixed={fixed['pit_db']:+.1f} dB; "
          f"silent grad={base['grad_norm']:.2f} vs naive={naive['grad_norm']:.0f}." if en else
          f"[通过] Toy 16 验收通过：uPIT {base['pit_db']:+.1f} vs 固定顺序 {fixed['pit_db']:+.1f} dB；"
          f"静音梯度 {base['grad_norm']:.2f} vs 传统 SI-SDR 尖峰 {naive['grad_norm']:.0f}。")
    return 0


def print_student(en: bool) -> int:
    print(
        "=== Toy 16 Student Exercise (Ch.08 / Ch.15) ===\n"
        "Target functions: sisdr_db, upit_best_sisdr & silent_loss_and_grad [lines 14-44]\n"
        "Task: Implement K! uPIT minimum-loss matching and dual-mode silence-aware loss.\n"
        "Hints:\n"
        "  1. Loop over `itertools.permutations(range(K))` to pick the highest average SI-SDR.\n"
        "  2. When `||ref||^2 == 0`, switch to `10*log10((||est||^2 + tau*||mix||^2)/||mix||^2)`.\n"
        "Verify: python micro_toys/toy16_upit_graph_pit.py --verify --en"
        if en else
        "=== Toy 16 动手挖空练习（第 8 / 15 章）===\n"
        "目标函数：sisdr_db、upit_best_sisdr 与 silent_loss_and_grad（第 14-44 行）\n"
        "任务：清空函数体，补全 3 说话人 K! 排列匹配 uPIT 与目标缺席双态静音感知损失。\n"
        "提示：\n"
        "  1. 遍历 `itertools.permutations(range(K))` 寻找平均 SI-SDR 最高的排列映射。\n"
        "  2. 目标静音 `||ref||^2 == 0` 时切换至 `10*log10((||est||^2 + tau*||mix||^2)/||mix||^2)` 防止梯度尖峰。\n"
        "验收命令：python micro_toys/toy16_upit_graph_pit.py --verify"
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Toy 16: 3-Speaker uPIT & Silence-Aware Loss.")
    ap.add_argument("--mode", default="baseline", choices=["baseline"])
    ap.add_argument("--break", dest="fault", choices=["naive_sisdr_silent", "fixed_order"], default=None)
    ap.add_argument("--real-wav", default=None)
    ap.add_argument("--math-check", action="store_true")
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()
    if args.student:
        return print_student(args.en)
    if args.verify or args.math_check:
        return run_verify(args.en)

    prov, real_mix = None, None
    from _real_audio import maybe_load_real_wav  # type: ignore
    loaded = maybe_load_real_wav(args.real_wav, target_len=1600, channel=0)
    if loaded is not None:
        _, real_mix, prov = loaded

    m, tag = run_demo(args.fault, real_mix=real_mix), (args.fault or args.mode)
    if args.en:
        print(f"=== Toy 16: 3-Speaker uPIT & Silence-Aware Loss [{tag}] ===")
        if prov:
            print(f"Real WAV source: {prov}")
        print(f"{'Metric':<28} | {'Value':>14}\n" + "-" * 46)
        print(f"{'Matched Permutation':<28} | {str(m['perm']):>14}")
        print(f"{'3-Spk Avg SI-SDR (dB)':<28} | {float(m['pit_db']):>+14.2f}")
        print(f"{'Target-Absent Grad Norm':<28} | {float(m['grad_norm']):>14.2f}")
        print(f"{'Post-GD Leak Ratio (dB)':<28} | {float(m['leak_out_db']):>+14.2f}")
        msg = ("Diagnosis: Naive SI-SDR on zero target triggers massive gradient spike (>5000) and oscillatory leak."
               if args.fault == "naive_sisdr_silent" else
               "Diagnosis: Fixed speaker ordering hits permutation conflict, crashing SI-SDR below -15 dB."
               if args.fault == "fixed_order" else
               "Takeaway: uPIT resolves 3! permutations and silence-aware loss suppresses absent targets smoothly.")
        print(msg)
    else:
        print(f"=== Toy 16：3 说话人 uPIT 排列匹配与双态静音感知损失 [{tag}] ===")
        if prov:
            print(f"真实音频来源：{prov}")
        print(f"{'指标':<22} | {'数值':>14}\n" + "-" * 40)
        print(f"{'匹配排列':<20} | {str(m['perm']):>14}")
        print(f"{'3 说话人平均 SI-SDR(dB)':<20} | {float(m['pit_db']):>+14.2f}")
        print(f"{'目标缺席梯度范数':<20} | {float(m['grad_norm']):>14.2f}")
        print(f"{'优化后残留泄漏 (dB)':<20} | {float(m['leak_out_db']):>+14.2f}")
        msg = ("故障诊断：目标缺席时传统 SI-SDR 分子趋零引发巨大梯度尖峰（>5000），优化过冲振荡无法压零。"
               if args.fault == "naive_sisdr_silent" else
               "故障诊断：取消 PIT 强制固定顺序触发排列冲突，SI-SDR 暴跌至 -15 dB 以下。"
               if args.fault == "fixed_order" else
               "物理结论：uPIT 自动对齐 3! 排列映射，双态静音感知损失平滑压制目标缺席段且零梯度尖峰。")
        print(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
