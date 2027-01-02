#!/usr/bin/env python3
"""Toy 18 (Ch.07/08 Frontier): Conditional Flow Matching (Rectified Flow) & Euler ODE Sampling."""
from __future__ import annotations

import argparse
import sys
import numpy as np


# === CORE ALGORITHM (student fill-in target: 36 lines) ===
def make_cfm_dataset(
    n_samples: int = 800, curved: bool = False, anchor: np.ndarray | None = None, seed: int = 2026
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Build (x0, x1, y_cond, t, [xt, u_target]) pairs for straight OT-CFM vs curved arc path."""
    rng = np.random.default_rng(seed)
    center = np.array([2.0, -1.5]) if anchor is None else anchor
    y_cond = center + 0.4 * rng.standard_normal((n_samples, 2))
    x0 = rng.standard_normal((n_samples, 2))
    # OT-CFM Gaussian-to-conditioned-Gaussian coupling: x1 = mu(y_cond) + 0.4 * x0 (smooth non-crossing lines).
    x1 = 0.85 * y_cond + np.array([0.4, -0.3]) + 0.40 * x0
    t = rng.uniform(0.0, 1.0, size=(n_samples, 1))
    if curved:
        diff = x1 - x0
        perp = np.column_stack([-diff[:, 1], diff[:, 0]])
        gamma = 1.4
        xt = (1.0 - t) * x0 + t * x1 + gamma * np.sin(np.pi * t) * perp
        u_target = diff + gamma * np.pi * np.cos(np.pi * t) * perp
    else:
        xt = (1.0 - t) * x0 + t * x1
        u_target = x1 - x0
    return x0, x1, y_cond, t, np.hstack([xt, u_target])


def _phi(x: np.ndarray, t: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Smooth time-conditioned basis for fitting v_theta(x, t, y)."""
    st, ct, t2 = np.sin(np.pi * t), np.cos(np.pi * t), t ** 2
    return np.hstack([np.ones_like(t), x, y, t, t * x, t * y, t2 * x, t2 * y, st * x, ct * x, ct * y, st * y])


def fit_velocity_field(xt: np.ndarray, t: np.ndarray, y: np.ndarray, u_target: np.ndarray) -> np.ndarray:
    """Closed-form ridge regression for conditional velocity field v_theta(x, t, y)."""
    Phi = _phi(xt, t, y)
    return np.linalg.solve(Phi.T @ Phi + 1e-4 * np.eye(Phi.shape[1]), Phi.T @ u_target)


def euler_ode_sample(
    x0: np.ndarray, y: np.ndarray, theta: np.ndarray, n_steps: int, reverse_sign: bool = False
) -> np.ndarray:
    """Integrate dx/dt = v_theta(x, t, y) from t=0 to t=1 using explicit Euler steps."""
    x, dt, sign = x0.copy(), 1.0 / float(n_steps), (-1.0 if reverse_sign else +1.0)
    for k in range(n_steps):
        tk = np.full((len(x), 1), k * dt)
        x = x + sign * dt * (_phi(x, tk, y) @ theta)
    return x


def run_benchmark(fault: str | None = None, anchor: np.ndarray | None = None) -> dict[str, float]:
    curved, rev = (fault == "high_curvature_1step"), (fault == "reverse_sign")
    _, _, y_tr, t_tr, xu = make_cfm_dataset(n_samples=1200, curved=curved, anchor=anchor, seed=2026)
    theta = fit_velocity_field(xu[:, :2], t_tr, y_tr, xu[:, 2:])
    x0_te, x1_te, y_te, _, _ = make_cfm_dataset(n_samples=300, curved=curved, anchor=anchor, seed=99)
    res = {f"mse_{nfe}": float(np.mean(np.sum((euler_ode_sample(x0_te, y_te, theta, nfe, rev) - x1_te) ** 2, axis=1)))
           for nfe in (1, 5, 20)}
    res["ratio_1_to_20"] = res["mse_1"] / max(res["mse_20"], 1e-12)
    return res


def run_verify(en: bool) -> int:
    base, rev, curv = run_benchmark(None), run_benchmark("reverse_sign"), run_benchmark("high_curvature_1step")
    assert base["mse_1"] < 0.02 and base["mse_5"] < 0.005 and base["mse_20"] < 0.005
    assert rev["mse_20"] > 20.0
    assert curv["mse_20"] < 0.30 and curv["mse_1"] > 50.0 and curv["ratio_1_to_20"] > 100.0
    print(f"[PASS] Toy 18 verified: Rectified 1-NFE MSE={base['mse_1']:.4f}, 20-NFE={base['mse_20']:.4f}; "
          f"reverse_sign={rev['mse_20']:.1f}, curved 1-NFE={curv['mse_1']:.1f}." if en else
          f"[通过] Toy 18 验收通过：直线流 1-NFE 误差 {base['mse_1']:.4f}、20-NFE {base['mse_20']:.4f}；"
          f"反号发散 {rev['mse_20']:.1f}，弯曲路径单步漂移 {curv['mse_1']:.1f}。")
    return 0


def print_student(en: bool) -> int:
    print(
        "=== Toy 18 Student Exercise (Ch.07 / Ch.08 Frontier) ===\n"
        "Target functions: make_cfm_dataset, fit_velocity_field & euler_ode_sample [lines 11-54]\n"
        "Task: Build straight OT-CFM pairs, fit v_theta(x, t, y), and integrate Euler ODE for 1/5/20 NFE.\n"
        "Hints:\n"
        "  1. Straight-line OT path: `xt = (1 - t)*x0 + t*x1` with constant velocity `u = x1 - x0`.\n"
        "  2. Euler ODE marches forward `x = x + dt * v` from t=0 to t=1 (flipping sign diverges).\n"
        "Verify: python micro_toys/toy18_flow_matching_ode.py --verify --en"
        if en else
        "=== Toy 18 动手挖空练习（第 7 / 8 章生成前沿）===\n"
        "目标函数：make_cfm_dataset、fit_velocity_field 与 euler_ode_sample（第 11-54 行）\n"
        "任务：清空核心代码，补全直线条件流匹配（OT-CFM）速度场拟合与 Euler ODE 少步采样。\n"
        "提示：\n"
        "  1. 直线流路径 `xt = (1 - t)*x0 + t*x1`，目标速度恒为 `u = x1 - x0`。\n"
        "  2. Euler 积分按正号推进 `x = x + dt * v`（反号会沿反方向发散）。\n"
        "验收命令：python micro_toys/toy18_flow_matching_ode.py --verify"
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Toy 18: Conditional Flow Matching & Euler ODE Sampling.")
    ap.add_argument("--mode", default="baseline", choices=["baseline"])
    ap.add_argument("--break", dest="fault", choices=["reverse_sign", "high_curvature_1step"], default=None)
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

    prov, anchor = None, None
    from _real_audio import maybe_load_real_wav  # type: ignore
    loaded = maybe_load_real_wav(args.real_wav, target_len=1600, channel=0)
    if loaded is not None:
        _, wav, prov = loaded
        sp = np.abs(np.fft.rfft(wav[:512]))
        anchor = np.array([1.5 + float(np.log1p(np.mean(sp[1:40]) * 5.0)),
                           -1.0 - float(np.log1p(np.mean(sp[40:160]) * 5.0))])

    m, tag = run_benchmark(args.fault, anchor=anchor), (args.fault or args.mode)
    if args.en:
        print(f"=== Toy 18: Conditional Flow Matching (Rectified Flow) [{tag}] ===")
        if prov:
            print(f"Real WAV source: {prov}")
        print(f"{'Sampler NFE':<24} | {'Target MSE':>14}\n" + "-" * 42)
        print(f"{'1-NFE Euler':<24} | {m['mse_1']:>14.4f}")
        print(f"{'5-NFE Euler':<24} | {m['mse_5']:>14.4f}")
        print(f"{'20-NFE Euler':<24} | {m['mse_20']:>14.4f}")
        print(f"{'1-NFE / 20-NFE Ratio':<24} | {m['ratio_1_to_20']:>14.2f}x")
        msg = ("Diagnosis: Negated ODE step integrates backward away from target manifold, blowing up MSE."
               if args.fault == "reverse_sign" else
               "Diagnosis: High-curvature path works at 20-NFE, but 1-NFE shoots along initial tangent and misses badly."
               if args.fault == "high_curvature_1step" else
               "Takeaway: Straight OT-CFM velocity keeps curvature near zero so 1-NFE already matches 20-NFE.")
        print(msg)
    else:
        print(f"=== Toy 18：条件流匹配（Rectified Flow）与 Euler ODE 采样 [{tag}] ===")
        if prov:
            print(f"真实音频来源：{prov}")
        print(f"{'采样步数 (NFE)':<20} | {'重建均方误差 MSE':>16}\n" + "-" * 42)
        print(f"{'1-NFE Euler':<20} | {m['mse_1']:>16.4f}")
        print(f"{'5-NFE Euler':<20} | {m['mse_5']:>16.4f}")
        print(f"{'20-NFE Euler':<20} | {m['mse_20']:>16.4f}")
        print(f"{'1-NFE / 20-NFE 比值':<18} | {m['ratio_1_to_20']:>15.2f}x")
        msg = ("故障诊断：ODE 积分符号写反导致采样沿速度反方向发散，所有步数均严重偏离目标分布。"
               if args.fault == "reverse_sign" else
               "故障诊断：弯曲轨道 20-NFE 尚可转弯抵达，但 1-NFE 沿初始切线直线冲出轨道产生巨大偏移。"
               if args.fault == "high_curvature_1step" else
               "物理结论：直线 OT-CFM 速度场曲率趋零，单步 1-NFE 即可逼近 20-NFE 精度，支撑低延迟生成式增强。")
        print(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
