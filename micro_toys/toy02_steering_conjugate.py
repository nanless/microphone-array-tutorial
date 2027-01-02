#!/usr/bin/env python3
"""Toy 02 (Ch.02): Steering vector conjugate (w^H a = 1 vs w^T a = 0) and broadband phase warp."""
from __future__ import annotations

import argparse, sys, wave
from pathlib import Path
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


def load_real_wav(wav_path: str | None = None, target_fs: int = FS, max_sec: float = 1.0) -> tuple[np.ndarray, int, str]:
    root = Path(__file__).resolve().parents[1]
    cands = ([Path(wav_path)] if wav_path else sorted((Path(__file__).resolve().parent / "real_samples").glob("*.wav"))
             + [root / p for p in ("assets/readme/cases/locata/before.wav", "codes/chapters/ch02/real_audio/demand_nriver_ch01_10s.wav",
                                   "codes/chapters/ch02/real_audio/demand_nriver_ch01.wav", "assets/real_audio_clinic/audio/g01_single_mic.wav")])
    path = next((p.resolve() for p in cands if p.is_file()), None)
    if path is None: raise FileNotFoundError(f"No real WAV found ({wav_path or 'real_samples & repo audio'}).")
    with wave.open(str(path), "rb") as w: fs, ch, sw, raw = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.readframes(w.getnframes())
    if sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        u = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        x = np.where(u >= 0x800000, u - 0x1000000, u) / 8388608.0
    else: x = (np.frombuffer(raw, dtype={1: np.uint8, 2: np.int16, 4: np.int32}[sw]).astype(float) - (128.0 if sw == 1 else 0.0)) / float(1 << (8 * sw - 1))
    x = x.reshape(-1, ch)[:, 0]; win = min(len(x), int(round(max_sec * fs)))
    best = max(range(0, max(1, len(x) - win + 1), max(1, win // 4)), key=lambda i: float(np.mean(x[i:i + win] ** 2)))
    seg = x[best:best + win] - float(np.mean(x[best:best + win]))
    if fs != target_fs:
        n_out = max(64, int(round(len(seg) * target_fs / fs))); X = np.fft.rfft(seg)
        seg = np.fft.irfft(X[:n_out // 2 + 1] if n_out < len(seg) else np.pad(X, (0, n_out // 2 + 1 - len(X))), n=n_out) * (n_out / len(seg))
    return seg / (np.sqrt(np.mean(seg ** 2)) + 1e-12), fs, (path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path))


def evaluate(drop_conj: bool = False, phase_warp: bool = False, real_sig: np.ndarray | None = None) -> dict[str, float]:
    a_nb = np.array([1.0, np.exp(-1j * 2.0 * np.pi * F_HALF_WAVE * TAU_21)], dtype=complex)
    g_nb = abs(narrowband_gain(a_nb, 0.5 * a_nb, drop_conj=drop_conj))
    if real_sig is None:
        t = np.arange(N_SAMPLES) / FS
        s = sum((1.0 / k) * np.cos(2.0 * np.pi * (500.0 * k) * t) for k in (1, 2, 3, 5))
        s /= np.sqrt(np.mean(s**2))
    else: s = real_sig
    freqs = np.fft.rfftfreq(len(s), 1.0 / FS)
    x2 = np.fft.irfft(np.fft.rfft(s) * np.exp(-1j * 2.0 * np.pi * freqs * TAU_21), n=len(s))
    y = broadband_dsb(s, x2, TAU_21, drop_conj=drop_conj, phase_warp=phase_warp)
    nmse_db = 10.0 * np.log10(max(float(np.mean((y - s) ** 2)), 1e-12))
    corr = float(np.dot(y, s) / (np.linalg.norm(y) * np.linalg.norm(s) + 1e-12))
    return {"nb_amp": float(g_nb), "nb_db": float(20.0 * np.log10(max(g_nb, 1e-12))), "corr": corr, "nmse_db": float(nmse_db)}


def run_verify(en: bool) -> int:
    a_nb = np.array([1.0, np.exp(-1j * 2.0 * np.pi * F_HALF_WAVE * TAU_21)], dtype=complex)
    assert np.allclose(a_nb, [1.0, 1j], atol=1e-9), f"Expected positive-exp a_nb=[1, +1j], got {a_nb}"
    base, no_conj, warped = evaluate(), evaluate(drop_conj=True), evaluate(phase_warp=True)
    assert abs(base["nb_amp"] - 1.0) < 1e-9 and base["corr"] > 0.9999 and base["nmse_db"] < -60.0
    assert no_conj["nb_amp"] < 1e-9 and warped["nmse_db"] > -12.0
    print("[PASS] Toy 02 verified: a=[1, +j], w^H a = 1.000, drop_conj -> 0.000, phase_warp destroys waveform."
          if en else "[通过] Toy 02 验收通过：a=[1, +j]，w^H a = 1.000，漏共轭精准归零，恒定相位扭曲宽带波形。")
    return 0


def print_student(en: bool) -> None:
    print(("=== Toy 02 Student Exercise (Ch.02) ===\nTarget functions: narrowband_gain & broadband_dsb [lines 19-32]\n"
           "Task: Implement Hermitian inner product w^H a and positive-exponent broadband alignment.\n"
           "Hints:\n  1. Under theta > 0 (tau_21 = -d*sin(theta)/c < 0), a_2(f) = exp(-j*2*pi*f*tau_21) = exp(+j*2*pi*f*d*sin(theta)/c).\n"
           "  2. Conjugate cancels propagation phase: `np.dot(w.conj(), a)` gives 1, `np.dot(w, a)` gives 0 at a=[1, +j].\n"
           "Verify: python micro_toys/toy02_steering_conjugate.py --verify --en") if en else
          ("=== Toy 02 动手挖空练习（第 2 章）===\n目标函数：narrowband_gain 与 broadband_dsb（第 19-32 行）\n"
           "任务：补全共轭内积 w^H a 与正指数约定下的逐频点宽带相位对齐代码。\n"
           "提示：\n  1. 正角 theta > 0 时麦 2 更近先到（tau_21 = -d*sin(theta)/c < 0），故 a_2(f) = exp(-j*2*pi*f*tau_21) = exp(+j*2*pi*f*d*sin(theta)/c)。\n"
           "  2. 复共轭抵消传播相移：`np.dot(w.conj(), a)` 得 1，在 a=[1, +j] 处漏共轭 `np.dot(w, a)` 得 0。\n"
           "验收命令：python micro_toys/toy02_steering_conjugate.py --verify"))


def main() -> int:
    p = argparse.ArgumentParser(description="Toy 02: Steering vector conjugate and broadband phase.")
    p.add_argument("--mode", default="baseline", choices=["baseline", "real"])
    p.add_argument("--real-wav", default=None, help="Path to a real WAV clip (implies --mode real).")
    p.add_argument("--break", dest="fault", choices=["drop_conj", "phase_warp"], default=None)
    p.add_argument("--student", action="store_true"); p.add_argument("--verify", action="store_true"); p.add_argument("--en", action="store_true")
    args = p.parse_args()
    if args.student: print_student(args.en); return 0
    if args.verify: return run_verify(args.en)

    if args.mode == "real" or args.real_wav is not None:
        sig, orig_fs, label = load_real_wav(args.real_wav)
        rows = [("Conjugate linear-phase" if args.en else "正确共轭逐频对齐", evaluate(real_sig=sig)),
                ("Missing conj (w^T a)" if args.en else "漏写复共轭 (w^T a)", evaluate(drop_conj=True, real_sig=sig)),
                ("Constant 4287.5Hz phase" if args.en else "恒定 4287.5 Hz 相位", evaluate(phase_warp=True, real_sig=sig))]
        if args.en:
            print(f"=== Toy 02: Steering Vector Conjugate & Broadband Phase [real] ===\nSource WAV: {label} (orig {orig_fs} Hz -> {FS} Hz, {len(sig)/FS:.2f} s, theta={THETA_DEG:+.1f} deg)")
            print(f"{'Mode':<24} | {'|w^H a|@4.3k':>12} | {'Wave Corr':>10} | {'NMSE (dB)':>10}\n" + "-" * 66)
            for name, m in rows: print(f"{name:<24} | {m['nb_amp']:>12.4f} | {m['corr']:>10.4f} | {m['nmse_db']:>+10.2f}")
            print("Takeaway: On real WAV audio, Hermitian per-bin weights preserve exact waveform while missing conj or phase warp distorts speech.")
        else:
            print(f"=== Toy 02：导向矢量共轭与宽带相位对齐 [real] ===\n真实录音溯源：{label}（原始 {orig_fs} Hz -> {FS} Hz，截取 {len(sig)/FS:.2f} s，入射角 {THETA_DEG:+.1f}°）")
            print(f"{'加权方式':<20} | {'4.3kHz 幅度':>11} | {'波形相关':>10} | {'NMSE (dB)':>10}\n" + "-" * 62)
            for name, m in rows: print(f"{name:<18} | {m['nb_amp']:>11.4f} | {m['corr']:>10.4f} | {m['nmse_db']:>+10.2f}")
            print("物理结论：真实 WAV 上逐频点共轭加权可实现近无损宽带重建，漏共轭或固定相位会明显畸变真实波形。")
        return 0

    m, tag = evaluate(drop_conj=(args.fault == "drop_conj"), phase_warp=(args.fault == "phase_warp")), (args.fault or args.mode)
    if args.en:
        print(f"=== Toy 02: Steering Vector Conjugate & Broadband Phase [{tag}] ===\n{'Metric':<30} | {'Value':>14}\n" + "-" * 48)
        print(f"{'Narrowband |resp| (4287.5 Hz)':<30} | {m['nb_amp']:>14.4f}\n{'Narrowband Gain (dB)':<30} | {m['nb_db']:>+14.2f}")
        print(f"{'Broadband Waveform Corr':<30} | {m['corr']:>14.4f}\n{'Broadband Error NMSE (dB)':<30} | {m['nmse_db']:>+14.2f}")
        if args.fault == "drop_conj": print("Diagnosis: Missing conjugation turned w^H a = 0.5*(1+1) = 1 into w^T a = 0.5*(1-1) = 0 (total self-cancel).")
        elif args.fault == "phase_warp": print("Diagnosis: Reusing one 4287.5 Hz phase across all bins broke linear group delay and warped the waveform.")
        else: print("Takeaway: Hermitian conjugation gives exact 0 dB gain; per-bin linear phase keeps broadband NMSE < -100 dB.\nTip: Re-run on a real WAV recording with `--mode real` (or `--real-wav <path>`).")
    else:
        print(f"=== Toy 02：导向矢量共轭与宽带相位对齐 [{tag}] ===\n{'指标':<28} | {'数值':>14}\n" + "-" * 46)
        print(f"{'4287.5 Hz 窄带响应幅度':<24} | {m['nb_amp']:>14.4f}\n{'4287.5 Hz 窄带增益 (dB)':<25} | {m['nb_db']:>+14.2f}")
        print(f"{'宽带波形相关系数':<24} | {m['corr']:>14.4f}\n{'宽带重建误差 NMSE (dB)':<24} | {m['nmse_db']:>+14.2f}")
        if args.fault == "drop_conj": print("故障诊断：漏写共轭把 w^H a = 0.5*(1+1) = 1 变成 w^T a = 0.5*(1-1) = 0，目标在半波长 30 度处彻底自消。")
        elif args.fault == "phase_warp": print("故障诊断：把 4287.5 Hz 固定相位硬搬到所有频点，破坏了线性群延迟，导致宽带合成波形严重畸变。")
        else: print("物理结论：共轭内积实现精确 0.00 dB 无失真响应，逐频点线性相位让宽带波形误差低于 -100 dB。\n提示：可使用 `--mode real`（或 `--real-wav <path>`）在真实下载录音上直接复跑体验。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
