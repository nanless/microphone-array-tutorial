#!/usr/bin/env python3
"""Toy 14 (Ch.13): 3-Node Distributed DANSE (Q=1) & Online DWACD SRO Compensation."""
from __future__ import annotations

import argparse
import sys
import numpy as np

FS, C_M_S, F0_HZ, D_MIC, SRO_TRUE_PPM = 16000.0, 343.0, 1500.0, 0.04, 100.0


def steer_pos(n_mics: int, theta_deg: float, f_hz: float = F0_HZ, d_m: float = D_MIC) -> np.ndarray:
    """Positive-exponent ULA steering vector exp(+j 2*pi*f*d*(m-1)*sin(theta)/c)."""
    return np.exp(+1j * 2.0 * np.pi * f_hz * d_m * np.arange(n_mics, dtype=float) * np.sin(np.deg2rad(theta_deg)) / C_M_S)


# === CORE ALGORITHM (student fill-in target: 36 lines) ===
def run_danse_q1(Rs: np.ndarray, Rn: np.ndarray, n_rounds: int = 8) -> tuple[np.ndarray, np.ndarray]:
    """3-node (2 mics each) DANSE with Q=1 scalar broadcast converging to centralized MWF."""
    Ry = Rs + Rn
    e1 = np.array([1.0, 0.0, 0.0, 0.0, 0.0, 0.0], dtype=complex)
    w_cent = np.linalg.solve(Ry, Rs @ e1)
    slices = [slice(0, 2), slice(2, 4), slice(4, 6)]
    w_loc = [np.array([1.0, 0.0], dtype=complex) for _ in range(3)]
    w_glob = np.zeros(6, dtype=complex)
    for _ in range(n_rounds):
        for k in range(3):
            C = np.zeros((6, 4), dtype=complex)
            C[slices[k], 0:2] = np.eye(2, dtype=complex)
            for idx, q in enumerate(q for q in range(3) if q != k):
                C[slices[q], 2 + idx] = w_loc[q]
            w_t = np.linalg.solve(C.conj().T @ Ry @ C + 1e-12 * np.eye(4), (C.conj().T @ Rs @ C)[:, 0])
            w_loc[k] = w_t[:2]
            if k == 0:
                w_glob = C @ w_t
    return w_cent, w_glob


def dwacd_estimate_sro(
    sro_ppm: float, wrong_conj: bool = False, n_frames: int = 96, hop: int = 256, lag_l: int = 16
) -> tuple[float, float]:
    """Online DWACD phase-slope SRO estimator & cross-node coherence."""
    rng = np.random.default_rng(2026)
    freqs = np.linspace(500.0, 3500.0, 24)
    phi = 2.0 * np.pi * np.outer(np.arange(n_frames, dtype=float), freqs) * (sro_ppm * 1e-6) * (hop / FS)
    gamma = np.exp(1j * phi) + 0.03 * (rng.standard_normal(phi.shape) + 1j * rng.standard_normal(phi.shape))
    prod = np.mean(gamma[lag_l:] * (gamma[:-lag_l] if wrong_conj else gamma[:-lag_l].conj()), axis=0)
    ang = np.unwrap(np.angle(prod))
    slope = float(np.dot(freqs, ang) / np.dot(freqs, freqs))
    return float(slope / (2.0 * np.pi * lag_l * (hop / FS)) * 1e6), float(np.mean(np.abs(prod)))


def sinr_db(w: np.ndarray, Rs: np.ndarray, Rn: np.ndarray) -> float:
    return float(10.0 * np.log10(max(float(np.real(w.conj() @ Rs @ w)), 1e-12) / max(float(np.real(w.conj() @ Rn @ w)), 1e-12)))


def evaluate_scenario(fault: str | None = None, sig_power: float = 1.0) -> dict[str, float]:
    a_s, a_i1, a_i2 = steer_pos(6, 15.0), steer_pos(6, -35.0), steer_pos(6, 50.0)
    Rs = sig_power * np.outer(a_s, a_s.conj())
    Rn = 4.0 * np.outer(a_i1, a_i1.conj()) + 3.0 * np.outer(a_i2, a_i2.conj()) + 0.05 * np.eye(6)
    sro_hat, _ = dwacd_estimate_sro(SRO_TRUE_PPM, wrong_conj=(fault == "wrong_cross_conj"))
    res_ppm = SRO_TRUE_PPM if fault == "sro_uncompensated" else (SRO_TRUE_PPM - sro_hat)

    # 4.5 s covariance window: residual SRO drift attenuates cross-node coherence by sinc(df*T).
    coh = float(abs(np.sinc(F0_HZ * (res_ppm * 1e-6) * 4.5)))
    M_coh = np.ones((6, 6), dtype=float)
    M_coh[0:2, 2:6] = M_coh[2:6, 0:2] = coh
    w_cent, _ = run_danse_q1(Rs, Rn)
    _, w_danse = run_danse_q1(Rs * M_coh, Rn * M_coh + 1e-3 * np.eye(6))
    s_cent, s_danse = sinr_db(w_cent, Rs, Rn), sinr_db(w_danse, Rs, Rn)
    return {"sro_hat_ppm": sro_hat, "res_ppm": abs(res_ppm), "coherence": coh,
            "sinr_cent_db": s_cent, "sinr_danse_db": s_danse, "sinr_gap_db": s_cent - s_danse}


def run_verify(en: bool) -> int:
    assert np.allclose(steer_pos(2, 30.0, f_hz=1000.0, d_m=C_M_S / 2000.0), [1.0, 1j], atol=1e-9)
    base, uncomp, bad_c = evaluate_scenario(None), evaluate_scenario("sro_uncompensated"), evaluate_scenario("wrong_cross_conj")
    assert abs(base["sro_hat_ppm"] - SRO_TRUE_PPM) < 2.0 and base["coherence"] > 0.99 and base["sinr_gap_db"] < 0.25
    assert uncomp["coherence"] < 0.50 and uncomp["sinr_gap_db"] > 8.0
    assert abs(bad_c["sro_hat_ppm"] - SRO_TRUE_PPM) > 50.0 and bad_c["sinr_gap_db"] > 10.0
    print(f"[PASS] Toy 14 verified: DWACD={base['sro_hat_ppm']:+.1f} ppm, DANSE gap={base['sinr_gap_db']:.3f} dB, "
          f"uncomp drop={uncomp['sinr_gap_db']:.1f} dB." if en else
          f"[通过] Toy 14 验收通过：DWACD 估值 {base['sro_hat_ppm']:+.1f} ppm，DANSE 与集中式差距 "
          f"{base['sinr_gap_db']:.3f} dB，未补偿与错共轭均坍塌。")
    return 0


def print_student(en: bool) -> int:
    print(
        "=== Toy 14 Student Exercise (Ch.13) ===\n"
        "Target functions: run_danse_q1 & dwacd_estimate_sro [lines 18-50]\n"
        "Task: Implement 3-node Q=1 DANSE compression rounds and DWACD conjugate cross-PSD SRO slope.\n"
        "Hints:\n"
        "  1. Compression matrix C keeps local 2 mics and compresses remote nodes via scalar weights w_loc[q].\n"
        "  2. DWACD multiplies `gamma[lag_l:] * gamma[:-lag_l].conj()` so constant delays cancel cleanly.\n"
        "Verify: python micro_toys/toy14_distributed_danse_sro.py --verify --en"
        if en else
        "=== Toy 14 动手挖空练习（第 13 章）===\n"
        "目标函数：run_danse_q1 与 dwacd_estimate_sro（第 18-50 行）\n"
        "任务：清空核心语句，补全 3 节点 Q=1 DANSE 压缩广播交替求解与 DWACD 共轭互谱 SRO 斜率估计。\n"
        "提示：\n"
        "  1. 压缩矩阵 C 将本节点 2 麦直通，其余节点各用局部权 w_loc[q] 压缩为 1 路标量广播。\n"
        "  2. DWACD 须写 `gamma[lag_l:] * gamma[:-lag_l].conj()` 消去固定时延，仅留漂移斜率。\n"
        "验收命令：python micro_toys/toy14_distributed_danse_sro.py --verify"
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Toy 14: Distributed DANSE (Q=1) & DWACD SRO Compensation.")
    ap.add_argument("--mode", default="baseline", choices=["baseline"])
    ap.add_argument("--break", dest="fault", choices=["sro_uncompensated", "wrong_cross_conj"], default=None)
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

    prov, sig_p = None, 1.0
    from _real_audio import maybe_load_real_wav  # type: ignore
    loaded = maybe_load_real_wav(args.real_wav, target_len=1600, channel=0)
    if loaded is not None:
        _, wav, prov = loaded
        sig_p = float(np.clip(np.mean(wav ** 2) * 50.0, 0.4, 2.5))

    m, tag = evaluate_scenario(args.fault, sig_power=sig_p), (args.fault or args.mode)
    if args.en:
        print(f"=== Toy 14: 3-Node DANSE (Q=1) & DWACD SRO [{tag}] (True SRO=+100 ppm) ===")
        if prov:
            print(f"Real WAV source: {prov} (sig_power={sig_p:.2f})")
        print(f"{'Metric':<26} | {'Value':>14}\n" + "-" * 44)
        print(f"{'DWACD SRO Est (ppm)':<26} | {m['sro_hat_ppm']:>+14.2f}")
        print(f"{'Residual SRO (ppm)':<26} | {m['res_ppm']:>14.2f}")
        print(f"{'Cross-Node Coherence':<26} | {m['coherence']:>14.4f}")
        print(f"{'Centralized MWF SINR (dB)':<26} | {m['sinr_cent_db']:>+14.2f}")
        print(f"{'Distributed DANSE SINR(dB)':<26} | {m['sinr_danse_db']:>+14.2f}")
        print(f"{'SINR Gap vs Cent (dB)':<26} | {m['sinr_gap_db']:>+14.2f}")
        msg = ("Diagnosis: Uncompensated +100 ppm clock drift collapses cross-node coherence and DANSE SINR."
               if args.fault == "sro_uncompensated" else
               "Diagnosis: Missing conjugate in DWACD breaks phase cancellation and diverges SRO compensation."
               if args.fault == "wrong_cross_conj" else
               "Takeaway: DWACD tracks +100 ppm SRO accurately and 1-channel DANSE matches centralized MWF.")
        print(msg)
    else:
        print(f"=== Toy 14：3 节点分布式 DANSE 与 DWACD 采样率偏移补偿 [{tag}]（真实 SRO=+100 ppm）===")
        if prov:
            print(f"真实音频来源：{prov}（目标功率={sig_p:.2f}）")
        print(f"{'指标':<22} | {'数值':>14}\n" + "-" * 40)
        print(f"{'DWACD SRO 估计 (ppm)':<20} | {m['sro_hat_ppm']:>+14.2f}")
        print(f"{'残余 SRO 误差 (ppm)':<20} | {m['res_ppm']:>14.2f}")
        print(f"{'跨节点相干度':<20} | {m['coherence']:>14.4f}")
        print(f"{'集中式 MWF SINR (dB)':<20} | {m['sinr_cent_db']:>+14.2f}")
        print(f"{'分布式 DANSE SINR (dB)':<20} | {m['sinr_danse_db']:>+14.2f}")
        print(f"{'与集中式差距 (dB)':<20} | {m['sinr_gap_db']:>+14.2f}")
        msg = ("故障诊断：未补偿 +100 ppm 频偏致跨节点失相干，分布式协作增益坍塌。"
               if args.fault == "sro_uncompensated" else
               "故障诊断：DWACD 互谱漏写共轭致相位斜率估计发散，闭环补偿崩溃。"
               if args.fault == "wrong_cross_conj" else
               "物理结论：DWACD 补偿 +100 ppm 频偏后，每节点仅广播 1 路标量的 DANSE 即可逼近集中式 MWF。")
        print(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
