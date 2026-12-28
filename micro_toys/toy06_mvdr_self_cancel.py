#!/usr/bin/env python3
"""Toy 06 (Ch.05): Noise-only MVDR vs 30 dB MPDR 3-deg self-cancellation (-23.25 dB) & diagonal loading."""
from __future__ import annotations

import argparse
import sys
import numpy as np

MISMATCH_DEG = 3.0
SNR_DB = 30.0
PHI_S = 10.0 ** (SNR_DB / 10.0)  # 1000.0


def steer_2mic(deg: float) -> np.ndarray:
    """2-mic half-wavelength ULA steering vector matching Ch.05 §5.3.2."""
    return np.array([1.0, np.exp(1j * np.pi * np.sin(np.deg2rad(deg)))], dtype=complex)


# === CORE ALGORITHM (student fill-in target: 6 lines) ===
def mvdr_weights(R: np.ndarray, a_nom: np.ndarray, loading: float = 0.0) -> np.ndarray:
    """Closed-form MVDR/MPDR weights with optional diagonal loading."""
    R_loaded = R + loading * np.eye(len(a_nom), dtype=complex)
    u = np.linalg.solve(R_loaded, a_nom)
    return u / (a_nom.conj() @ u)


def metrics(R: np.ndarray, a_nom: np.ndarray, a_true: np.ndarray, loading: float = 0.0) -> dict[str, float]:
    w = mvdr_weights(R, a_nom, loading=loading)
    resp = abs(complex(w.conj() @ a_true))
    w_norm2 = float(np.real(w.conj() @ w))
    cond = float(np.linalg.cond(R + loading * np.eye(len(a_nom))))
    return {
        "resp_amp": float(resp),
        "resp_db": float(20.0 * np.log10(max(resp, 1e-12))),
        "wng_db": float(10.0 * np.log10(1.0 / max(w_norm2, 1e-12))),
        "cond": cond,
    }


def build_cases() -> dict[str, dict[str, float]]:
    a_nom = steer_2mic(0.0)
    a_true = steer_2mic(MISMATCH_DEG)
    Rnn = np.eye(2, dtype=complex)
    Rxx = PHI_S * np.outer(a_true, a_true.conj()) + Rnn
    a_close = steer_2mic(2.0)
    R_ill = 100.0 * np.outer(a_close, a_close.conj()) + 1e-8 * np.eye(2, dtype=complex)
    return {
        "mvdr": metrics(Rnn, a_nom, a_true, loading=0.0),
        "mpdr": metrics(Rxx, a_nom, a_true, loading=0.0),
        "mpdr_loaded": metrics(Rxx, a_nom, a_true, loading=100.0),
        "ill_zero": metrics(R_ill, a_nom, a_nom, loading=0.0),
        "ill_loaded": metrics(R_ill, a_nom, a_nom, loading=10.0),
    }


def run_verify(en: bool) -> int:
    c = build_cases()
    assert abs(c["mvdr"]["resp_db"] - (-0.03)) < 0.02, f"MVDR mismatch: {c['mvdr']}"
    assert abs(c["mpdr"]["resp_db"] - (-23.25)) < 0.05, f"MPDR 3-deg must hit -23.25 dB: {c['mpdr']}"
    assert c["mpdr_loaded"]["resp_db"] > -2.0, f"Diagonal loading must rescue MPDR: {c['mpdr_loaded']}"
    assert c["ill_zero"]["wng_db"] < -20.0 and c["ill_loaded"]["wng_db"] > -3.0, f"Zero loading contrast failed: {c}"
    print("[PASS] Toy 06 verified: MVDR -0.03 dB, 30 dB MPDR 3-deg collapse -23.25 dB, loading rescues both."
          if en else "[通过] Toy 06 验收通过：纯噪 MVDR -0.03 dB，30 dB MPDR 偏 3° 暴跌 -23.25 dB，对角加载成功救场。")
    return 0


def print_student(en: bool) -> None:
    if en:
        print("=== Toy 06 Student Exercise (Ch.05) ===\n"
              "Target function: mvdr_weights(R, a_nom, loading=0.0) [lines 20-24]\n"
              "Task: Solve `(R + loading * I) u = a_nom` and normalize `w = u / (a_nom^H u)`.\n"
              "Hints:\n"
              "  1. Use `np.linalg.solve(R_loaded, a_nom)` instead of explicit matrix inversion.\n"
              "  2. Check distortionless constraint `a_nom.conj() @ w == 1`.\n"
              "Verify: python micro_toys/toy06_mvdr_self_cancel.py --verify --en")
    else:
        print("=== Toy 06 动手挖空练习（第 5 章）===\n"
              "目标函数：mvdr_weights(R, a_nom, loading=0.0)（第 20-24 行）\n"
              "任务：补全带对角加载的 MVDR/MPDR 闭式求解权重公式。\n"
              "提示：\n"
              "  1. 先加对角加载 `R_loaded = R + loading * np.eye(len(a_nom))`，再用 `np.linalg.solve` 解线性方程。\n"
              "  2. 归一化 `u / (a_nom.conj() @ u)` 保证名义指向满足无失真约束 w^H a_nom = 1。\n"
              "验收命令：python micro_toys/toy06_mvdr_self_cancel.py --verify")


def main() -> int:
    parser = argparse.ArgumentParser(description="Toy 06: MVDR vs MPDR self-cancellation and diagonal loading.")
    parser.add_argument("--mode", default="baseline", choices=["baseline"])
    parser.add_argument("--break", dest="fault", choices=["mpdr_3deg", "zero_loading"], default=None)
    parser.add_argument("--student", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--en", action="store_true")
    args = parser.parse_args()

    if args.student:
        print_student(args.en)
        return 0
    if args.verify:
        return run_verify(args.en)

    c = build_cases()
    if args.fault == "mpdr_3deg":
        rows = [
            ("MPDR 30dB (load=0)" if args.en else "含目标 MPDR（无加载）", c["mpdr"]),
            ("MPDR + Loading(100)" if args.en else "MPDR + 对角加载 100", c["mpdr_loaded"]),
        ]
    elif args.fault == "zero_loading":
        rows = [
            ("Close 2-deg (load=0)" if args.en else "近干扰 2°（零加载）", c["ill_zero"]),
            ("Close 2-deg (load=10)" if args.en else "近干扰 2°（加载 10）", c["ill_loaded"]),
        ]
    else:
        rows = [
            ("Noise-only MVDR" if args.en else "纯噪 MVDR（理想基线）", c["mvdr"]),
            ("MPDR + Loading(100)" if args.en else "MPDR + 对角加载救场", c["mpdr_loaded"]),
        ]

    tag = args.fault or args.mode
    if args.en:
        print(f"=== Toy 06: MVDR vs MPDR Self-Cancellation [{tag}] (d=lambda/2, mismatch=3 deg) ===")
        print(f"{'Case':<22} | {'|w^H a_true|':>12} | {'Target (dB)':>11} | {'WNG (dB)':>9} | {'Cond(R)':>10}")
        print("-" * 76)
        for name, m in rows:
            print(f"{name:<22} | {m['resp_amp']:>12.4f} | {m['resp_db']:>+11.2f} | {m['wng_db']:>+9.2f} | {m['cond']:>10.2e}")
        if args.fault == "mpdr_3deg":
            print("Diagnosis: At 30 dB SNR, a tiny 3 deg steering error tricks MPDR into canceling target by -23.25 dB; loading restores it to -1.12 dB.")
        elif args.fault == "zero_loading":
            print("Diagnosis: Zero loading on an ill-conditioned matrix explodes weights (WNG = -22.22 dB); loading=10 stabilizes WNG.")
        else:
            print("Takeaway: Clean noise-only R_nn keeps 3 deg mismatch harmless (-0.03 dB); diagonal loading protects MPDR.")
    else:
        print(f"=== Toy 06：MVDR vs MPDR 偏 3° 自消与对角加载 [{tag}]（半波长双麦，30 dB 信噪比）===")
        print(f"{'工况':<22} | {'目标响应幅度':>10} | {'目标增益(dB)':>11} | {'WNG (dB)':>9} | {'条件数':>10}")
        print("-" * 76)
        for name, m in rows:
            print(f"{name:<20} | {m['resp_amp']:>12.4f} | {m['resp_db']:>+11.2f} | {m['wng_db']:>+9.2f} | {m['cond']:>10.2e}")
        if args.fault == "mpdr_3deg":
            print("故障诊断：30 dB 高信噪比下仅偏 3°，含目标 MPDR 将真目标当干扰压制暴跌 -23.25 dB；加对角加载 100 即拉回 -1.12 dB。")
        elif args.fault == "zero_loading":
            print("故障诊断：病态近干扰矩阵零加载（条件数 2e10）导致权重暴涨、WNG 跌至 -22.22 dB；加入对角加载 10 立即稳住 WNG。")
        else:
            print("物理结论：纯噪声协方差 MVDR 对 3° 误差仅损 -0.03 dB；实际含目标协方差配合对角加载可有效防止目标自消。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
