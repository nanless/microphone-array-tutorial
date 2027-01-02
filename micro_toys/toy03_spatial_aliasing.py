#!/usr/bin/env python3
"""Toy 03 (Ch.03): 4-mic ULA spatial aliasing (grating lobes) and 3-frequency broadband debunking."""
from __future__ import annotations

import argparse, sys, wave
from pathlib import Path
import numpy as np

M, FS, C_M_S, TRUE_DEG, F_SINGLE = 4, 16000, 343.0, 30.0, 4000.0
F_BROADBAND = (2600.0, 3300.0, 4000.0)
GRID_DEG = np.linspace(-90.0, 90.0, 361)


# === CORE ALGORITHM (student fill-in target: 11 lines) ===
def scan_beampattern_db(d_m: float, freqs_hz: tuple[float, ...], true_deg: float = TRUE_DEG) -> np.ndarray:
    """Average narrowband 4-mic DSB power responses across freqs_hz (in dB)."""
    m_idx = np.arange(M)
    sin_grid = np.sin(np.deg2rad(GRID_DEG))
    power = np.zeros_like(GRID_DEG)
    for f in freqs_hz:
        a_true = np.exp(+1j * 2.0 * np.pi * f * d_m / C_M_S * m_idx * np.sin(np.deg2rad(true_deg)))
        A_scan = np.exp(+1j * 2.0 * np.pi * f * d_m / C_M_S * m_idx[:, None] * sin_grid[None, :])
        power += np.abs((a_true.conj() @ A_scan) / M) ** 2
    return 10.0 * np.log10(np.maximum(power / len(freqs_hz), 1e-12))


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


def scan_real_wav_db(sig: np.ndarray, d_m: float, broadband: bool) -> np.ndarray:
    freqs, psd = np.fft.rfftfreq(len(sig), 1.0 / FS), np.abs(np.fft.rfft(sig)) ** 2
    bins = np.where((freqs >= 2000.0) & (freqs <= 5500.0))[0][::8] if broadband else np.array([int(np.argmin(np.abs(freqs - F_SINGLE)))])
    m_idx, sin_grid, power, wt = np.arange(M), np.sin(np.deg2rad(GRID_DEG)), np.zeros_like(GRID_DEG), 0.0
    for k in bins:
        f, w = float(freqs[k]), float(psd[k]) + 1e-12
        a_true = np.exp(+1j * 2.0 * np.pi * f * d_m / C_M_S * m_idx * np.sin(np.deg2rad(TRUE_DEG)))
        A_scan = np.exp(+1j * 2.0 * np.pi * f * d_m / C_M_S * m_idx[:, None] * sin_grid[None, :])
        power += w * (np.abs((a_true.conj() @ A_scan) / M) ** 2); wt += w
    return 10.0 * np.log10(np.maximum(power / max(wt, 1e-12), 1e-12))


def summarize_spectrum(spec_db: np.ndarray) -> dict[str, float]:
    true_idx = int(np.argmin(np.abs(GRID_DEG - TRUE_DEG)))
    peaks = [i for i in range(1, len(spec_db) - 1) if spec_db[i] > spec_db[i - 1] and spec_db[i] > spec_db[i + 1]]
    false_peaks = [i for i in peaks if abs(GRID_DEG[i] - TRUE_DEG) > 12.0]
    far = [i for i in range(len(spec_db)) if abs(GRID_DEG[i] - TRUE_DEG) > 12.0]
    best_false = max(false_peaks or far, key=lambda i: spec_db[i])
    return {"true_db": float(spec_db[true_idx]), "false_deg": float(GRID_DEG[best_false]),
            "false_db": float(spec_db[best_false]), "margin_db": float(spec_db[true_idx] - spec_db[best_false])}


def run_verify(en: bool) -> int:
    safe = summarize_spectrum(scan_beampattern_db(0.04, (F_SINGLE,)))
    wide_nb = summarize_spectrum(scan_beampattern_db(0.12, (F_SINGLE,)))
    wide_bb = summarize_spectrum(scan_beampattern_db(0.12, F_BROADBAND))
    assert safe["margin_db"] > 10.0 and abs(wide_nb["false_db"]) < 0.05 and wide_bb["margin_db"] > 3.5
    print("[PASS] Toy 03 verified: d=4 cm has zero grating lobes, d=12 cm spawns 0 dB ghost, 3-freq average exposes it."
          if en else "[通过] Toy 03 验收通过：4 cm 间距无栅瓣，12 cm 单频冒出 0 dB 假峰，三频平均成功打假。")
    return 0


def print_student(en: bool) -> None:
    print(("=== Toy 03 Student Exercise (Ch.03) ===\nTarget function: scan_beampattern_db(d_m, freqs_hz, true_deg) [lines 15-24]\n"
           "Task: Implement the 4-mic ULA steering manifold and average power across frequencies.\n"
           "Hints:\n  1. Positive-exponent phase per element: `+2*pi*f*d_m/C_M_S * m_idx * sin(theta)`.\n"
           "  2. Narrowband power: `abs((a_true.conj() @ A_scan) / M) ** 2`; average across `freqs_hz`.\n"
           "Verify: python micro_toys/toy03_spatial_aliasing.py --verify --en") if en else
          ("=== Toy 03 动手挖空练习（第 3 章）===\n目标函数：scan_beampattern_db(d_m, freqs_hz, true_deg)（第 15-24 行）\n"
           "任务：补全 4 麦均匀线阵正指数导向矢量扫描与多频功率平均代码。\n"
           "提示：\n  1. 各阵元正指数相位：`+2*pi*f*d_m/C_M_S * m_idx * sin(theta)`（正角时麦 2 更近先到）。\n"
           "  2. 单频响应功率为 `abs((a_true.conj() @ A_scan) / M) ** 2`，再对多个频率求平均转分贝。\n"
           "验收命令：python micro_toys/toy03_spatial_aliasing.py --verify"))


def main() -> int:
    p = argparse.ArgumentParser(description="Toy 03: Spatial aliasing and 3-frequency debunking.")
    p.add_argument("--mode", default="baseline", choices=["baseline", "real"])
    p.add_argument("--real-wav", default=None, help="Path to a real WAV clip (implies --mode real).")
    p.add_argument("--break", dest="fault", choices=["wide_spacing"], default=None)
    p.add_argument("--student", action="store_true"); p.add_argument("--verify", action="store_true"); p.add_argument("--en", action="store_true")
    args = p.parse_args()
    if args.student: print_student(args.en); return 0
    if args.verify: return run_verify(args.en)

    use_real = args.mode == "real" or args.real_wav is not None
    real_info = load_real_wav(args.real_wav) if use_real else None
    if real_info:
        sig, orig_fs, label = real_info
        rows = [("Safe 4cm @4kHz bin" if args.en else "安全 4cm 单频 4kHz", summarize_spectrum(scan_real_wav_db(sig, 0.04, False))),
                ("Safe 4cm 2-5.5kHz" if args.en else "安全 4cm 真实宽带", summarize_spectrum(scan_real_wav_db(sig, 0.04, True))),
                ("Wide 12cm @4kHz bin" if args.en else "大距 12cm 单频 4kHz", summarize_spectrum(scan_real_wav_db(sig, 0.12, False))),
                ("Wide 12cm 2-5.5kHz" if args.en else "大距 12cm 真实宽带", summarize_spectrum(scan_real_wav_db(sig, 0.12, True)))]
    elif args.fault == "wide_spacing":
        rows = [("Wide d=12cm @4kHz" if args.en else "大间距 12cm 单频 4kHz", summarize_spectrum(scan_beampattern_db(0.12, (F_SINGLE,)))),
                ("Wide d=12cm 3-Freq" if args.en else "大间距 12cm 三频打假", summarize_spectrum(scan_beampattern_db(0.12, F_BROADBAND)))]
    else:
        rows = [("Safe d=4cm @4kHz" if args.en else "安全 4cm 单频 4kHz", summarize_spectrum(scan_beampattern_db(0.04, (F_SINGLE,)))),
                ("Safe d=4cm 3-Freq" if args.en else "安全 4cm 三频平均", summarize_spectrum(scan_beampattern_db(0.04, F_BROADBAND)))]

    tag = "real" if use_real else (args.fault or args.mode)
    if args.en:
        print(f"=== Toy 03: 4-Mic ULA Spatial Aliasing [{tag}] (true={TRUE_DEG:+.1f} deg, lambda/2=4.29 cm) ===")
        if real_info: print(f"Source WAV: {real_info[2]} (orig {real_info[1]} Hz -> {FS} Hz, {len(real_info[0])/FS:.2f} s)")
        print(f"{'Configuration':<22} | {'True (+30d)':>11} | {'Top False Peak':>18} | {'Margin':>9}\n" + "-" * 70)
        for name, r in rows:
            fp = f"{r['false_deg']:+6.1f}d ({r['false_db']:+5.1f}dB)"
            print(f"{name:<22} | {r['true_db']:>+9.2f}dB | {fp:>18} | {r['margin_db']:>+7.2f}dB")
        if use_real: print("Takeaway: On real WAV spectrum (2-5.5 kHz), d=12 cm single-bin 0 dB grating lobe smears down under broadband averaging.")
        elif args.fault == "wide_spacing": print("Diagnosis: At d=12 cm (> lambda/2), 4 kHz spawns a 0.00 dB ghost lobe; 3-freq averaging breaks it because ghosts shift with frequency.")
        else: print("Takeaway: Keeping d=4 cm < lambda/2 (4.29 cm) leaves a single 0.00 dB main lobe with >11 dB margin.\nTip: Re-run on a real WAV recording with `--mode real` (or `--real-wav <path>`).")
    else:
        print(f"=== Toy 03：4 麦线阵空间混叠与三频打假 [{tag}]（真值 {TRUE_DEG:+.1f}°，4 kHz 半波长 4.29 cm）===")
        if real_info: print(f"真实录音溯源：{real_info[2]}（原始 {real_info[1]} Hz -> {FS} Hz，截取 {len(real_info[0])/FS:.2f} s）")
        print(f"{'实验配置':<20} | {'真峰 +30°':>10} | {'最强假峰位置与高度':>20} | {'真假峰差':>9}\n" + "-" * 72)
        for name, r in rows:
            fp = f"{r['false_deg']:+6.1f}° ({r['false_db']:+5.1f} dB)"
            print(f"{name:<18} | {r['true_db']:>+7.2f} dB | {fp:>20} | {r['margin_db']:>+6.2f} dB")
        if use_real: print("物理结论：真实 WAV 宽带能量（2～5.5 kHz）平均能显著压低 12 cm 间距在 4 kHz 单频产生的 0 dB 栅瓣假峰。")
        elif args.fault == "wide_spacing": print("故障诊断：间距拉大到 12 cm 后，4 kHz 单频出现 0.00 dB 等高栅瓣假峰；2.6/3.3/4.0 kHz 三频平均因假峰随频率漂移而成功压低假峰。")
        else: print("物理结论：保持 d = 4 cm < 半波长 4.29 cm 时全视场无栅瓣，真峰高出最强旁瓣超过 11 dB。\n提示：可使用 `--mode real`（或 `--real-wav <path>`）在真实下载录音上直接复跑体验。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
