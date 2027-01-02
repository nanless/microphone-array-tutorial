#!/usr/bin/env python3
"""Toy 01 (Quickstart / Ch.01): Two-mic delay-and-sum alignment (+3.01 dB gain)."""
from __future__ import annotations

import argparse, sys, wave
from pathlib import Path
import numpy as np

FS = 16000
N_SAMPLES = 16000
TRUE_DELAY = 4  # Mic 2 arrives 4 samples (0.25 ms) later than Mic 1.


# === CORE ALGORITHM (student fill-in target: 4 lines) ===
def align_and_average(x1: np.ndarray, x2: np.ndarray, delay: int, sign: int = -1) -> np.ndarray:
    """Shift mic-2 by sign * delay samples and average both channels."""
    x2_aligned = np.roll(x2, sign * delay)
    return 0.5 * (x1 + x2_aligned)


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


def make_signals(correlated_noise: bool = False, seed: int = 2026, target: np.ndarray | None = None) -> tuple[np.ndarray, ...]:
    rng, n = np.random.default_rng(seed), (N_SAMPLES if target is None else len(target))
    t = np.arange(n) / FS
    if target is None:
        target = np.sin(2.0 * np.pi * 1000.0 * t) + 0.6 * np.sin(2.0 * np.pi * 3000.0 * t)
        target /= np.sqrt(np.mean(target**2))
    s1, s2 = target, np.roll(target, TRUE_DELAY)
    if correlated_noise:
        hum = np.sin(2.0 * np.pi * 150.0 * t + 0.3) + 0.3 * np.sin(2.0 * np.pi * 210.0 * t)
        hum /= np.sqrt(np.mean(hum**2)); v1, v2 = hum, hum.copy()
    else:
        v1, v2 = rng.standard_normal(n), rng.standard_normal(n)
        v1 /= np.sqrt(np.mean(v1**2)); v2 /= np.sqrt(np.mean(v2**2))
    return s1, s2, v1, v2


def measure_snr(s1: np.ndarray, s2: np.ndarray, v1: np.ndarray, v2: np.ndarray, sign: int) -> dict[str, float]:
    y_sig, y_noi = align_and_average(s1, s2, TRUE_DELAY, sign=sign), align_and_average(v1, v2, TRUE_DELAY, sign=sign)
    sl = slice(16, len(s1) - 16)
    p_s_in, p_v_in = float(np.mean(s1[sl] ** 2)), float(np.mean(v1[sl] ** 2))
    p_s_out, p_v_out = float(np.mean(y_sig[sl] ** 2)), float(np.mean(y_noi[sl] ** 2))
    snr_in = float(10.0 * np.log10(p_s_in / p_v_in))
    snr_in = 0.0 if abs(snr_in) < 5e-3 else snr_in
    snr_out = float(10.0 * np.log10(max(p_s_out, 1e-12) / max(p_v_out, 1e-12)))
    return {"p_s_out": p_s_out, "p_v_out": p_v_out, "snr_in_db": snr_in, "snr_out_db": snr_out, "gain_db": snr_out - snr_in}


def run_verify(en: bool) -> int:
    s1, s2, v1, v2 = make_signals(correlated_noise=False)
    base, bad_sign = measure_snr(s1, s2, v1, v2, sign=-1), measure_snr(s1, s2, v1, v2, sign=+1)
    corr = measure_snr(*make_signals(correlated_noise=True), sign=-1)
    assert abs(base["p_s_out"] - 1.0) < 1e-6 and abs(base["p_v_out"] - 0.5) < 0.03
    assert abs(base["gain_db"] - 3.01) < 0.25 and bad_sign["snr_out_db"] < -20.0 and corr["gain_db"] < 0.25
    print("[PASS] Toy 01 verified: +3.01 dB baseline gain, wrong_sign cancellation, correlated_noise collapse."
          if en else "[通过] Toy 01 验收通过：基线增益约 +3.01 dB，反向符号触发目标自消，相关噪声使降噪失效。")
    return 0


def print_student(en: bool) -> None:
    print(("=== Toy 01 Student Exercise (Quickstart / Ch.01) ===\n"
           "Target function: align_and_average(x1, x2, delay, sign=-1) [lines 15-18]\n"
           "Task: Remove its body and rewrite the 2-line time-alignment and averaging rule.\n"
           "Hints:\n  1. Mic 2 lags Mic 1 by `delay` samples, so advancing it uses `np.roll(x2, sign * delay)`.\n"
           "  2. Equal-weight average is `0.5 * (x1 + x2_aligned)` so target stays 1x while variance halves.\n"
           "Verify: python micro_toys/toy01_two_mic_align.py --verify --en") if en else
          ("=== Toy 01 动手挖空练习（前哨 / 第 1 章）===\n"
           "目标函数：align_and_average(x1, x2, delay, sign=-1)（第 15-18 行）\n"
           "任务：清空函数体，亲手补全 2 行两麦时延对齐与等权平均代码。\n"
           "提示：\n  1. 麦 2 比麦 1 晚到 delay 个采样点，往前拉齐应写 `np.roll(x2, sign * delay)`（默认 sign=-1）。\n"
           "  2. 两路等权平均 `0.5 * (x1 + x2_aligned)` 使目标幅度保持 1，独立噪声功率减半。\n"
           "验收命令：python micro_toys/toy01_two_mic_align.py --verify"))


def main() -> int:
    p = argparse.ArgumentParser(description="Toy 01: Two-mic delay-and-sum alignment.")
    p.add_argument("--mode", default="baseline", choices=["baseline", "real"])
    p.add_argument("--real-wav", default=None, help="Path to a real WAV clip (implies --mode real).")
    p.add_argument("--break", dest="fault", choices=["wrong_sign", "correlated_noise"], default=None)
    p.add_argument("--student", action="store_true"); p.add_argument("--verify", action="store_true"); p.add_argument("--en", action="store_true")
    args = p.parse_args()
    if args.student: print_student(args.en); return 0
    if args.verify: return run_verify(args.en)

    use_real = args.mode == "real" or args.real_wav is not None
    real_info = load_real_wav(args.real_wav) if use_real else None
    s1, s2, v1, v2 = make_signals(correlated_noise=(args.fault == "correlated_noise"), target=real_info[0] if real_info else None)
    m = measure_snr(s1, s2, v1, v2, sign=(+1 if args.fault == "wrong_sign" else -1))
    m_bad = measure_snr(s1, s2, v1, v2, sign=+1) if (use_real and args.fault is None) else None
    tag = f"real:{args.fault}" if (use_real and args.fault) else ("real" if use_real else (args.fault or args.mode))

    if args.en:
        print(f"=== Toy 01: Two-Mic Delay-and-Sum [{tag}] ===")
        if real_info: print(f"Source WAV: {real_info[2]} (orig {real_info[1]} Hz -> {FS} Hz, {len(real_info[0])/FS:.2f} s)")
        print(f"{'Metric':<24} | {'Input (Mic 1)':>14} | {'Output (2-Mic)':>14}\n" + "-" * 58)
        print(f"{'Target Power':<24} | {1.000:>14.4f} | {m['p_s_out']:>14.4f}\n{'Noise Power':<24} | {1.000:>14.4f} | {m['p_v_out']:>14.4f}")
        print(f"{'SNR (dB)':<24} | {m['snr_in_db']:>+14.2f} | {m['snr_out_db']:>+14.2f}\n{'SNR Gain (dB)':<24} | {'0.00':>14} | {m['gain_db']:>+14.2f}")
        if m_bad: print(f"Wrong-sign contrast: target power drops to {m_bad['p_s_out']:.4f}, SNR gain {m_bad['gain_db']:+.2f} dB.")
        if args.fault == "wrong_sign": print("Diagnosis: Flipped delay sign doubled the lag to 8 samples, attenuating/canceling the target.")
        elif args.fault == "correlated_noise": print("Diagnosis: Low-frequency hum is nearly identical across mics, so averaging fails to halve noise power.")
        elif use_real: print("Takeaway: On real WAV audio, delay-and-sum preserves target energy (~1.00) and gains ~+3.0 dB over white noise.")
        else: print("Takeaway: Aligning Mic 2 keeps target power at 1.00 while halving independent noise to 0.50 (+3.01 dB).\nTip: Re-run on a real WAV recording with `--mode real` (or `--real-wav <path>`).")
    else:
        print(f"=== Toy 01：两麦延迟对齐平均 [{tag}] ===")
        if real_info: print(f"真实录音溯源：{real_info[2]}（原始 {real_info[1]} Hz -> {FS} Hz，截取 {len(real_info[0])/FS:.2f} s）")
        print(f"{'指标':<18} | {'输入（麦 1）':>12} | {'输出（两麦平均）':>14}\n" + "-" * 56)
        print(f"{'目标功率':<18} | {1.000:>14.4f} | {m['p_s_out']:>16.4f}\n{'噪声功率':<18} | {1.000:>14.4f} | {m['p_v_out']:>16.4f}")
        print(f"{'信噪比 SNR (dB)':<18} | {m['snr_in_db']:>+14.2f} | {m['snr_out_db']:>+16.2f}\n{'SNR 净增益 (dB)':<18} | {'0.00':>14} | {m['gain_db']:>+16.2f}")
        if m_bad: print(f"反向符号对照（sign=+1）：目标功率跌至 {m_bad['p_s_out']:.4f}，SNR 增益降至 {m_bad['gain_db']:+.2f} dB。")
        if args.fault == "wrong_sign": print("故障诊断：对齐符号写反，延迟从 4 点拉大到 8 点，两路目标波形发生严重梳状对消。")
        elif args.fault == "correlated_noise": print("故障诊断：低频嗡声在两麦间近乎同相，对齐平均无法消除相关交叉项，+3.01 dB 降噪收益基本归零。")
        elif use_real: print("物理结论：真实 WAV 录音对齐后目标功率保持约 1.00、独立白噪减半，实得约 +3.0 dB 增益。")
        else: print("物理结论：正确对齐后目标功率保持 1.00，独立白噪功率减半至 0.50，实得增益约 +3.01 dB。\n提示：可使用 `--mode real`（或 `--real-wav <path>`）在真实下载录音上直接复跑体验。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
