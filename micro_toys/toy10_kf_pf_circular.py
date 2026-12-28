#!/usr/bin/env python3
"""Ch.09 Micro-Toy 10: KF Trust Seesaw, Systematic Particle Resampling, and Circular Mean at +-179 deg."""
from __future__ import annotations

import argparse
import numpy as np


# === CORE ALGORITHM (student fill-in target: 16 lines) ===
def kf_seesaw_demo() -> dict[str, tuple[float, float]]:
    """Kalman gain K = P/(P+R) balances prediction (10 deg) and measurement (14 deg)."""
    x_pred, P, z = 10.0, 1.0, 14.0
    out = {}
    for name, R in [("trust_sensor", 0.25), ("balanced", 1.0), ("trust_pred", 9.0)]:
        K = P / (P + R)
        x_post = x_pred + K * (z - x_pred)
        out[name] = (K, x_post)
    return out


def pf_tracking_demo(do_resample: bool = True) -> dict[str, float]:
    """1D moving-source particle filter: systematic comb resampling prevents weight collapse."""
    rng = np.random.default_rng(909)
    N, steps = 120, 30
    particles = rng.normal(0.0, 3.0, size=N)
    weights = np.full(N, 1.0 / N)
    true_x, errs, neffs = 0.0, [], []
    for _ in range(steps):
        true_x += 2.2
        z = true_x + rng.normal(0.0, 1.5)
        particles = particles + rng.normal(0.0, 2.5, size=N)
        log_w = np.log(weights + 1e-300) - 0.5 * ((z - particles) / 1.5) ** 2
        weights = np.exp(log_w - np.max(log_w))
        weights /= np.sum(weights)
        neff = 1.0 / float(np.sum(weights**2))
        neffs.append(neff)
        errs.append(float(np.sum(weights * particles) - true_x))
        if do_resample and neff < N * 0.5:
            comb = (rng.random() + np.arange(N)) / N
            idx = np.searchsorted(np.cumsum(weights), comb)
            particles = particles[np.clip(idx, 0, N - 1)]
            weights.fill(1.0 / N)
    return {"rmse": float(np.sqrt(np.mean(np.square(errs)))), "final_neff": float(neffs[-1])}


def circular_mean_179(use_linear_mean: bool = False) -> dict[str, float]:
    """Mean of [+179, -179] deg: linear average gives 0 deg (180 deg error), atan2 gives 180 deg."""
    angles_deg = np.array([179.0, -179.0, 178.5, -178.5])
    if use_linear_mean:
        est = float(np.mean(angles_deg))
    else:
        rad = np.radians(angles_deg)
        est = float(np.degrees(np.arctan2(np.mean(np.sin(rad)), np.mean(np.cos(rad)))))
        if est < 0:
            est += 360.0
    ang_err = abs(((est - 180.0 + 180.0) % 360.0) - 180.0)
    return {"est_deg": est, "err_deg": float(ang_err)}


def run_verify(en: bool) -> int:
    kf = kf_seesaw_demo()
    ok_pf = pf_tracking_demo(do_resample=True)
    bad_pf = pf_tracking_demo(do_resample=False)
    ok_c = circular_mean_179(use_linear_mean=False)
    bad_c = circular_mean_179(use_linear_mean=True)
    assert abs(kf["trust_sensor"][0] - 0.8) < 1e-12 and abs(kf["trust_pred"][0] - 0.1) < 1e-12
    assert ok_pf["rmse"] < 2.5 and bad_pf["rmse"] > 10.0 and bad_pf["final_neff"] < 1.5
    assert ok_c["err_deg"] < 1e-9 and abs(bad_c["est_deg"]) < 1e-9 and abs(bad_c["err_deg"] - 180.0) < 1e-9
    msg = "[PASS] toy10 tracking checks: KF K=0.80/0.10, PF comb resample, and atan2=180 vs linear=0"
    if not en:
        msg = "[通过] toy10 追踪全部物理断言通过：KF 跷跷板 K=0.80/0.10、梳子重采样防退化、圆周平均 180° vs 算术平均 0°"
    print(msg)
    return 0


def print_student(en: bool) -> int:
    if en:
        print("=== Toy 10 Student Exercise (Ch.09) ===\n"
              "Target functions: kf_seesaw_demo, pf_tracking_demo & circular_mean_179 [lines 10-57]\n"
              "Task: Implement Kalman gain K=P/(P+R), systematic comb resampling, and atan2 circular mean.\n"
              "Hints:\n"
              "  1. Update state via `K = P / (P + R)` and `x_post = x_pred + K * (z - x_pred)`.\n"
              "  2. Resample when `neff = 1 / sum(weights**2) < N*0.5` using `np.searchsorted(np.cumsum(weights), (u0 + arange(N))/N)`.\n"
              "  3. Average angles on S^1 via `np.degrees(np.arctan2(np.mean(np.sin(rad)), np.mean(np.cos(rad))))`.\n"
              "Verify: python micro_toys/toy10_kf_pf_circular.py --verify --en")
    else:
        print("=== Toy 10 动手挖空练习（第 9 章）===\n"
              "目标函数：kf_seesaw_demo、pf_tracking_demo 与 circular_mean_179（第 10-57 行）\n"
              "任务：清空核心语句，亲手补全卡尔曼增益、粒子系统重采样与单位圆均值计算。\n"
              "提示：\n"
              "  1. 卡尔曼增益与更新：`K = P / (P + R)`、`x_post = x_pred + K * (z - x_pred)`。\n"
              "  2. 当有效粒子数 `neff < N*0.5` 时，用等距梳子 `np.searchsorted(np.cumsum(weights), (u0 + arange(N))/N)` 重采样。\n"
              "  3. 用 `np.degrees(np.arctan2(np.mean(np.sin(rad)), np.mean(np.cos(rad))))` 计算 +-179° 的圆周均值（180°）。\n"
              "验收命令：python micro_toys/toy10_kf_pf_circular.py --verify")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch.09 Micro-Toy 10: KF Seesaw, PF Resampling & Circular Mean")
    ap.add_argument("--mode", choices=["baseline"], default="baseline")
    ap.add_argument("--break", dest="fault", choices=["linear_mean_179", "no_resample"], default=None)
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()

    if args.verify:
        return run_verify(args.en)
    if args.student:
        return print_student(args.en)

    kf = kf_seesaw_demo()
    pf = pf_tracking_demo(do_resample=(args.fault != "no_resample"))
    cm = circular_mean_179(use_linear_mean=(args.fault == "linear_mean_179"))

    if args.en:
        tag = f"BREAK:{args.fault}" if args.fault else "BASELINE"
        print(f"=== toy10 KF / PF / Circular Mean [{tag}] ===")
        print(f"{'Module':<24} | {'Key Numbers':<28} | {'Metric'}")
        print("-" * 72)
        print(f"{'KF seesaw (10 -> 14)':<24} | K=0.80->{kf['trust_sensor'][1]:.1f}, K=0.10->{kf['trust_pred'][1]:.1f}   | P/(P+R)")
        print(f"{'PF 30-step track':<24} | final N_eff={pf['final_neff']:<6.1f} (N=120)    | RMSE={pf['rmse']:.2f} deg")
        print(f"{'Mean of +-179 deg':<24} | est={cm['est_deg']:>6.1f} deg (true 180)   | err={cm['err_deg']:.1f} deg")
        if args.fault == "linear_mean_179":
            print("Diagnosis: Arithmetic mean of +179 and -179 deg outputs 0.0 deg -- pointing 180 deg backwards!")
        elif args.fault == "no_resample":
            print("Diagnosis: Without comb resampling, weights collapse onto ~1 stale particle (N_eff~1), blowing up RMSE.")
        else:
            print("Takeaway: KF weights trust by variance, comb resampling prevents PF collapse, and atan2 fixes +-179 deg.")
    else:
        tag = f"故障注入:{args.fault}" if args.fault else "基线正常"
        print(f"=== toy10 声源追踪三大直觉 [{tag}] ===")
        print(f"{'模块':<20} | {'关键数值':<28} | {'物理指标'}")
        print("-" * 70)
        print(f"{'KF信任跷跷板':<20} | K=0.80->{kf['trust_sensor'][1]:.1f}度 K=0.10->{kf['trust_pred'][1]:.1f}度 | K=P/(P+R)")
        print(f"{'粒子滤波30步追踪':<20} | 末步 N_eff={pf['final_neff']:<5.1f} (总N=120)  | RMSE={pf['rmse']:.2f} 度")
        print(f"{'+-179度均值估计':<20} | 估计={cm['est_deg']:>5.1f}度 (真值180度)   | 误差={cm['err_deg']:.1f} 度")
        if args.fault == "linear_mean_179":
            print("故障诊断：算术平均把 +179° 与 -179° 算成 0.0°，正后方声源被硬生生指到正前方（误差 180°）！")
        elif args.fault == "no_resample":
            print("故障诊断：关闭等距梳子重采样后权重坍缩到 1 个过期粒子（N_eff~1），追踪误差暴涨。")
        else:
            print("核心结论：KF 按方差分配信任，梳子重采样保住粒子多样性，atan2 圆周平均一秒修正 +-179°。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
