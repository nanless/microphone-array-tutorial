#!/usr/bin/env python3
"""Toy 02 (Ch.02): Steering vector conjugate (w^H a = 1 vs w^T a = 0) and broadband phase warp."""
from __future__ import annotations

import argparse
import sys
import numpy as np

FS = 16000
N_SAMPLES = 4096
D_M = 0.04
C_M_S = 343.0
THETA_DEG = 30.0
TAU_21 = -D_M * np.sin(np.deg2rad(THETA_DEG)) / C_M_S  # theta > 0: Mic 2 arrives earlier (tau_21 < 0).
F_HALF_WAVE = C_M_S / (2.0 * D_M)  # 4287.5 Hz => d = lambda/2, phase lead = +pi/2 at +30 deg.


# === CORE ALGORITHM (student fill-in target: 10 lines) ===
def narrowband_gain(a: np.ndarray, w: np.ndarray, drop_conj: bool = False) -> complex:
    """Compute beamformer response w^H a (or broken w^T a if drop_conj=True)."""
    return complex(np.dot(w, a)) if drop_conj else complex(np.dot(w.conj(), a))


def broadband_dsb(x1: np.ndarray, x2: np.ndarray, tau_21: float, drop_conj: bool = False, phase_warp: bool = False) -> np.ndarray:
    """Frequency-domain 2-mic DSB with steering vector a(f) = [1, exp(-j 2 pi f tau_21)]."""
    freqs = np.fft.rfftfreq(len(x1), 1.0 / FS)
    f_eval = np.full_like(freqs, F_HALF_WAVE) if phase_warp else freqs
    a2 = np.exp(-1j * 2.0 * np.pi * f_eval * tau_21)
    w2 = 0.5 * a2
    w2_eff = w2 if drop_conj else w2.conj()
    Y = 0.5 * np.fft.rfft(x1) + w2_eff * np.fft.rfft(x2)
    return np.fft.irfft(Y, n=len(x1))


def evaluate(drop_conj: bool = False, phase_warp: bool = False) -> dict[str, float]:
    # 1. Narrowband exact check: d = lambda/2, theta = +30 deg => a = [1, +j], w = 0.5 * a.
    a_nb = np.array([1.0, np.exp(-1j * 2.0 * np.pi * F_HALF_WAVE * TAU_21)], dtype=complex)
    w_nb = 0.5 * a_nb
    g_nb = abs(narrowband_gain(a_nb, w_nb, drop_conj=drop_conj))

    # 2. Broadband waveform check: sharp 4-harmonic speech-like pulse train.
    t = np.arange(N_SAMPLES) / FS
    s = sum((1.0 / k) * np.cos(2.0 * np.pi * (500.0 * k) * t) for k in (1, 2, 3, 5))
    s /= np.sqrt(np.mean(s**2))
    freqs = np.fft.rfftfreq(N_SAMPLES, 1.0 / FS)
    x1 = s
    x2 = np.fft.irfft(np.fft.rfft(s) * np.exp(-1j * 2.0 * np.pi * freqs * TAU_21), n=N_SAMPLES)

    y = broadband_dsb(x1, x2, TAU_21, drop_conj=drop_conj, phase_warp=phase_warp)
    nmse_db = 10.0 * np.log10(max(float(np.mean((y - s) ** 2)), 1e-12))
    corr = float(np.dot(y, s) / (np.linalg.norm(y) * np.linalg.norm(s) + 1e-12))
    return {"nb_amp": float(g_nb), "nb_db": float(20.0 * np.log10(max(g_nb, 1e-12))), "corr": corr, "nmse_db": float(nmse_db)}


def run_verify(en: bool) -> int:
    a_nb = np.array([1.0, np.exp(-1j * 2.0 * np.pi * F_HALF_WAVE * TAU_21)], dtype=complex)
    assert np.allclose(a_nb, [1.0, 1j], atol=1e-9), f"Expected positive-exp a_nb=[1, +1j], got {a_nb}"
    base = evaluate(drop_conj=False, phase_warp=False)
    no_conj = evaluate(drop_conj=True, phase_warp=False)
    warped = evaluate(drop_conj=False, phase_warp=True)

    assert abs(base["nb_amp"] - 1.0) < 1e-9, f"Baseline narrowband gain != 1: {base['nb_amp']}"
    assert base["corr"] > 0.9999 and base["nmse_db"] < -60.0, f"Baseline waveform mismatch: {base}"
    assert no_conj["nb_amp"] < 1e-9, f"drop_conj should zero out response: {no_conj['nb_amp']}"
    assert warped["nmse_db"] > -12.0, f"phase_warp should distort waveform: {warped['nmse_db']:.2f} dB"
    print("[PASS] Toy 02 verified: a=[1, +j], w^H a = 1.000, drop_conj -> 0.000, phase_warp destroys waveform."
          if en else "[通过] Toy 02 验收通过：a=[1, +j]，w^H a = 1.000，漏共轭精准归零，恒定相位扭曲宽带波形。")
    return 0


def print_student(en: bool) -> None:
    if en:
        print("=== Toy 02 Student Exercise (Ch.02) ===\n"
              "Target functions: narrowband_gain & broadband_dsb [lines 19-32]\n"
              "Task: Implement Hermitian inner product w^H a and positive-exponent broadband alignment.\n"
              "Hints:\n"
              "  1. Under theta > 0 (tau_21 = -d*sin(theta)/c < 0), a_2(f) = exp(-j*2*pi*f*tau_21) = exp(+j*2*pi*f*d*sin(theta)/c).\n"
              "  2. Conjugate cancels propagation phase: `np.dot(w.conj(), a)` gives 1, `np.dot(w, a)` gives 0 at a=[1, +j].\n"
              "Verify: python micro_toys/toy02_steering_conjugate.py --verify --en")
    else:
        print("=== Toy 02 动手挖空练习（第 2 章）===\n"
              "目标函数：narrowband_gain 与 broadband_dsb（第 19-32 行）\n"
              "任务：补全共轭内积 w^H a 与正指数约定下的逐频点宽带相位对齐代码。\n"
              "提示：\n"
              "  1. 正角 theta > 0 时麦 2 更近先到（tau_21 = -d*sin(theta)/c < 0），故 a_2(f) = exp(-j*2*pi*f*tau_21) = exp(+j*2*pi*f*d*sin(theta)/c)。\n"
              "  2. 复共轭抵消传播相移：`np.dot(w.conj(), a)` 得 1，在 a=[1, +j] 处漏共轭 `np.dot(w, a)` 得 0。\n"
              "验收命令：python micro_toys/toy02_steering_conjugate.py --verify")


def main() -> int:
    parser = argparse.ArgumentParser(description="Toy 02: Steering vector conjugate and broadband phase.")
    parser.add_argument("--mode", default="baseline", choices=["baseline"])
    parser.add_argument("--break", dest="fault", choices=["drop_conj", "phase_warp"], default=None)
    parser.add_argument("--student", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--en", action="store_true")
    args = parser.parse_args()

    if args.student:
        print_student(args.en)
        return 0
    if args.verify:
        return run_verify(args.en)

    m = evaluate(drop_conj=(args.fault == "drop_conj"), phase_warp=(args.fault == "phase_warp"))
    tag = args.fault or args.mode

    if args.en:
        print(f"=== Toy 02: Steering Vector Conjugate & Broadband Phase [{tag}] ===")
        print(f"{'Metric':<30} | {'Value':>14}")
        print("-" * 48)
        print(f"{'Narrowband |resp| (4287.5 Hz)':<30} | {m['nb_amp']:>14.4f}")
        print(f"{'Narrowband Gain (dB)':<30} | {m['nb_db']:>+14.2f}")
        print(f"{'Broadband Waveform Corr':<30} | {m['corr']:>14.4f}")
        print(f"{'Broadband Error NMSE (dB)':<30} | {m['nmse_db']:>+14.2f}")
        if args.fault == "drop_conj":
            print("Diagnosis: Missing conjugation turned w^H a = 0.5*(1+1) = 1 into w^T a = 0.5*(1-1) = 0 (total self-cancel).")
        elif args.fault == "phase_warp":
            print("Diagnosis: Reusing one 4287.5 Hz phase across all bins broke linear group delay and warped the waveform.")
        else:
            print("Takeaway: Hermitian conjugation gives exact 0 dB gain; per-bin linear phase keeps broadband NMSE < -100 dB.")
    else:
        print(f"=== Toy 02：导向矢量共轭与宽带相位对齐 [{tag}] ===")
        print(f"{'指标':<28} | {'数值':>14}")
        print("-" * 46)
        print(f"{'4287.5 Hz 窄带响应幅度':<24} | {m['nb_amp']:>14.4f}")
        print(f"{'4287.5 Hz 窄带增益 (dB)':<25} | {m['nb_db']:>+14.2f}")
        print(f"{'宽带波形相关系数':<24} | {m['corr']:>14.4f}")
        print(f"{'宽带重建误差 NMSE (dB)':<24} | {m['nmse_db']:>+14.2f}")
        if args.fault == "drop_conj":
            print("故障诊断：漏写共轭把 w^H a = 0.5*(1+1) = 1 变成 w^T a = 0.5*(1-1) = 0，目标在半波长 30 度处彻底自消。")
        elif args.fault == "phase_warp":
            print("故障诊断：把 4287.5 Hz 固定相位硬搬到所有频点，破坏了线性群延迟，导致宽带合成波形严重畸变。")
        else:
            print("物理结论：共轭内积实现精确 0.00 dB 无失真响应，逐频点线性相位让宽带波形误差低于 -100 dB。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
