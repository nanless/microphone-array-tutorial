#!/usr/bin/env python3
"""Toy 15 (Ch.05 2026 Frontier): O(M) Eigendomain Bisection WNG-Constrained Robust MVDR."""
from __future__ import annotations

import argparse
import sys
import numpy as np

C_M_S, F_LOW_HZ, D_MIC, N_MICS, WNG_MIN_DB = 343.0, 400.0, 0.02, 8, 0.0


def steer_pos(theta_deg: float, n_mics: int = N_MICS, f_hz: float = F_LOW_HZ, d_m: float = D_MIC) -> np.ndarray:
    """Positive-exponent ULA steering vector exp(+j 2*pi*f*d*(m-1)*sin(theta)/c)."""
    return np.exp(+1j * 2.0 * np.pi * f_hz * d_m * np.arange(n_mics, dtype=float) * np.sin(np.deg2rad(theta_deg)) / C_M_S)


# === CORE ALGORITHM (student fill-in target: 28 lines) ===
def wng_eigendomain(eigvals: np.ndarray, proj_pow: np.ndarray, delta: float) -> float:
    """O(M) eigendomain White Noise Gain WNG(delta) = (sum c_i/(lam_i+d))^2 / sum c_i/(lam_i+d)^2."""
    denom = np.maximum(eigvals + delta, 1e-18)
    s1 = float(np.sum(proj_pow / denom))
    s2 = float(np.sum(proj_pow / (denom ** 2)))
    return (s1 * s1) / max(s2, 1e-30)


def bisect_diagonal_loading(R: np.ndarray, a: np.ndarray, wng_min_db: float = WNG_MIN_DB) -> tuple[float, np.ndarray]:
    """Find minimal loading delta* via O(M) eigendomain bisection so WNG(delta*) >= wng_min_db."""
    wng_target = 10.0 ** (wng_min_db / 10.0)
    lam, U = np.linalg.eigh(0.5 * (R + R.conj().T))
    lam, p = np.maximum(lam, 0.0), U.conj().T @ a
    c = np.abs(p) ** 2
    if wng_eigendomain(lam, c, 0.0) >= wng_target:
        delta = 0.0
    else:
        lo, hi = 0.0, max(float(np.max(lam)), 1.0)
        while wng_eigendomain(lam, c, hi) < wng_target:
            hi *= 2.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if wng_eigendomain(lam, c, mid) < wng_target else (lo, mid)
        delta = hi
    u = U @ (p / np.maximum(lam + delta, 1e-18))
    return float(delta), u / (a.conj() @ u)


def build_lowfreq_cov(snr_db: float = 25.0) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    idx = np.arange(N_MICS)
    gamma_diff = np.sinc(2.0 * F_LOW_HZ * np.abs(idx[:, None] - idx[None, :]) * D_MIC / C_M_S).astype(complex)
    a_int = steer_pos(55.0)
    Rnn = gamma_diff + 10.0 * np.outer(a_int, a_int.conj()) + 1e-7 * np.eye(N_MICS)
    a_nom, a_true = steer_pos(0.0), steer_pos(3.0)
    Rxx = (10.0 ** (snr_db / 10.0)) * np.outer(a_true, a_true.conj()) + Rnn
    return Rnn, Rxx, a_nom, a_true


def evaluate_case(fault: str | None = None, snr_db: float = 25.0) -> dict[str, float]:
    Rnn, Rxx, a_nom, a_true = build_lowfreq_cov(snr_db=snr_db)
    if fault == "no_wng_cap":
        delta, u = 0.0, np.linalg.solve(Rnn, a_nom)
        w = u / (a_nom.conj() @ u)
    elif fault == "mpdr_mismatch":
        delta, u = 1e-5, np.linalg.solve(Rxx + 1e-5 * np.eye(N_MICS), a_nom)
        w = u / (a_nom.conj() @ u)
    else:
        delta, w = bisect_diagonal_loading(Rnn, a_nom, wng_min_db=WNG_MIN_DB)

    u_ref = np.linalg.solve(Rnn + delta * np.eye(N_MICS), a_nom)
    parity_err = float(np.linalg.norm(w - u_ref / (a_nom.conj() @ u_ref))) if fault != "mpdr_mismatch" else 0.0
    wng_db = float(10.0 * np.log10(1.0 / max(float(np.real(w.conj() @ w)), 1e-18)))
    resp_db = float(20.0 * np.log10(max(abs(complex(w.conj() @ a_true)), 1e-12)))
    p_s = float(abs(complex(w.conj() @ a_true)) ** 2) * (10.0 ** (snr_db / 10.0))
    p_n = float(np.real(w.conj() @ (Rnn + 1e-2 * np.eye(N_MICS)) @ w))
    return {"delta": delta, "wng_db": wng_db, "resp_db": resp_db,
            "sinr_out_db": float(10.0 * np.log10(max(p_s, 1e-12) / max(p_n, 1e-12))), "parity_err": parity_err}


def run_verify(en: bool) -> int:
    assert np.allclose(steer_pos(30.0, n_mics=2, f_hz=1000.0, d_m=C_M_S / 2000.0), [1.0, 1j], atol=1e-9)
    base, nocap, mpdr = evaluate_case(None), evaluate_case("no_wng_cap"), evaluate_case("mpdr_mismatch")
    assert abs(base["wng_db"] - WNG_MIN_DB) < 1e-4 and base["parity_err"] < 1e-10
    assert base["resp_db"] > -1.0 and base["sinr_out_db"] > 20.0
    assert nocap["wng_db"] < -35.0 and nocap["sinr_out_db"] < base["sinr_out_db"] - 20.0
    assert mpdr["resp_db"] < -15.0
    print(f"[PASS] Toy 15 verified: O(M) delta*={base['delta']:.4f} hits WNG={base['wng_db']:+.2f} dB, "
          f"no_wng_cap WNG={nocap['wng_db']:+.1f} dB, MPDR target={mpdr['resp_db']:+.1f} dB." if en else
          f"[通过] Toy 15 验收通过：O(M) 二分加载 delta*={base['delta']:.4f} 精确锁定 WNG={base['wng_db']:+.2f} dB，"
          f"无约束 WNG 跌至 {nocap['wng_db']:+.1f} dB，MPDR 失配自消 {mpdr['resp_db']:+.1f} dB。")
    return 0


def print_student(en: bool) -> int:
    print(
        "=== Toy 15 Student Exercise (Ch.05) ===\n"
        "Target functions: wng_eigendomain & bisect_diagonal_loading [lines 18-43]\n"
        "Task: Compute WNG(delta) in O(M) via eigenvalues and bisect minimal loading delta*.\n"
        "Hints:\n"
        "  1. Project `p = U^H a`, `c = |p|^2`; then WNG(d) = (sum c/(lam+d))^2 / sum c/(lam+d)^2.\n"
        "  2. WNG(delta) increases strictly with delta; bisect 60 steps without repeated matrix inversion.\n"
        "Verify: python micro_toys/toy15_diff_mvdr_wng.py --verify --en"
        if en else
        "=== Toy 15 动手挖空练习（第 5 章）===\n"
        "目标函数：wng_eigendomain 与 bisect_diagonal_loading（第 18-43 行）\n"
        "任务：清空函数体，补全 O(M) 特征域 WNG 计算式与 60 步二分搜索最小对角加载量 delta*。\n"
        "提示：\n"
        "  1. 一次特征分解得 `p = U^H a`、`c = |p|^2`，则 WNG(d) = (sum c/(lam+d))^2 / sum c/(lam+d)^2。\n"
        "  2. WNG(delta) 随加载量严格单调递增，在特征域二分 60 步零重复求逆锁定 delta*。\n"
        "验收命令：python micro_toys/toy15_diff_mvdr_wng.py --verify"
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Toy 15: O(M) Eigendomain Bisection WNG-Constrained MVDR.")
    ap.add_argument("--mode", default="baseline", choices=["baseline"])
    ap.add_argument("--break", dest="fault", choices=["no_wng_cap", "mpdr_mismatch"], default=None)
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

    prov, snr_db = None, 25.0
    from _real_audio import maybe_load_real_wav  # type: ignore
    loaded = maybe_load_real_wav(args.real_wav, target_len=1600, channel=0)
    if loaded is not None:
        _, wav, prov = loaded
        rms_db = float(10.0 * np.log10(max(float(np.mean(wav ** 2)), 1e-8)))
        snr_db = float(np.clip(35.0 + 0.3 * rms_db, 18.0, 30.0))

    m, tag = evaluate_case(args.fault, snr_db=snr_db), (args.fault or args.mode)
    if args.en:
        print(f"=== Toy 15: O(M) WNG-Constrained Robust MVDR [{tag}] (8-mic, d=2cm, f=400Hz) ===")
        if prov:
            print(f"Real WAV source: {prov} (effective SNR={snr_db:.1f} dB)")
        print(f"{'Metric':<26} | {'Value':>14}\n" + "-" * 44)
        print(f"{'Diagonal Loading delta*':<26} | {m['delta']:>14.5f}")
        print(f"{'White Noise Gain (dB)':<26} | {m['wng_db']:>+14.2f}")
        print(f"{'3-deg Target Gain (dB)':<26} | {m['resp_db']:>+14.2f}")
        print(f"{'Perturbed Output SINR(dB)':<26} | {m['sinr_out_db']:>+14.2f}")
        msg = ("Diagnosis: Uncapped low-freq superdirectivity explodes weights (WNG < -35 dB), amplifying self-noise."
               if args.fault == "no_wng_cap" else
               "Diagnosis: High-SNR MPDR treats 3 deg mismatched target as interference, triggering self-cancellation."
               if args.fault == "mpdr_mismatch" else
               "Takeaway: O(M) eigendomain bisection pins WNG at 0.00 dB and keeps 3 deg mismatch robust.")
        print(msg)
    else:
        print(f"=== Toy 15：特征域 O(M) 二分搜索 WNG 约束稳健 MVDR [{tag}]（8 麦 d=2cm, f=400Hz）===")
        if prov:
            print(f"真实音频来源：{prov}（等效 SNR={snr_db:.1f} dB）")
        print(f"{'指标':<22} | {'数值':>14}\n" + "-" * 40)
        print(f"{'最优对角加载 delta*':<20} | {m['delta']:>14.5f}")
        print(f"{'白噪声增益 WNG (dB)':<20} | {m['wng_db']:>+14.2f}")
        print(f"{'3 度失配目标增益 (dB)':<20} | {m['resp_db']:>+14.2f}")
        print(f"{'含扰动输出 SINR (dB)':<20} | {m['sinr_out_db']:>+14.2f}")
        msg = ("故障诊断：低频紧间距阵不做 WNG 约束触发超指向权重爆炸（WNG < -35 dB），自噪被剧烈放大。"
               if args.fault == "no_wng_cap" else
               "故障诊断：含目标 MPDR 在 3 度指向偏差下把目标当干扰对消，目标增益深跌。"
               if args.fault == "mpdr_mismatch" else
               "物理结论：特征域 O(M) 二分搜索免重复求逆精确锁定 WNG=0.00 dB，稳健防白噪放大与失配自消。")
        print(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
