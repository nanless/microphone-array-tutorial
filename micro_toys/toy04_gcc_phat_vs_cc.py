#!/usr/bin/env python3
"""Toy 04 (Ch.04): GCC-PHAT sharp needle vs plain CC wide loaf and noisy deadband failure."""
from __future__ import annotations

import argparse, sys, wave
from pathlib import Path
import numpy as np

FS, N_SAMPLES, TRUE_LAG, MAX_LAG = 16000, 4096, 3, 25  # +3 samples (+0.1875 ms)


# === CORE ALGORITHM (student fill-in target: 11 lines) ===
def gcc_tdoa(x1: np.ndarray, x2: np.ndarray, use_phat: bool = True, band_hz: tuple[float, float] | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Compute cross-correlation (plain CC or GCC-PHAT) over lags [-MAX_LAG, +MAX_LAG]."""
    nfft = 2 * len(x1)
    G = np.fft.rfft(x1, n=nfft) * np.fft.rfft(x2, n=nfft).conj()
    if use_phat:
        G = G / np.maximum(np.abs(G), 1e-12)
    if band_hz is not None:
        freqs = np.fft.rfftfreq(nfft, 1.0 / FS)
        G = G * ((freqs >= band_hz[0]) & (freqs <= band_hz[1]))
    cc = np.fft.irfft(G, n=nfft)
    lags = np.arange(-MAX_LAG, MAX_LAG + 1)
    vals = np.array([cc[k % nfft] for k in lags])
    return lags, vals / (np.max(np.abs(vals)) + 1e-12)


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


def make_scene(deadband: bool = False, seed: int = 2026) -> tuple[np.ndarray, np.ndarray]:
    rng, freqs = np.random.default_rng(seed), np.fft.rfftfreq(N_SAMPLES, 1.0 / FS)
    white = rng.standard_normal(N_SAMPLES)
    if deadband:
        s = np.fft.irfft(np.fft.rfft(white) * ((freqs >= 300.0) & (freqs <= 800.0)), n=N_SAMPLES); s /= np.std(s)
        return np.roll(s, TRUE_LAG) + 2.5 * rng.standard_normal(N_SAMPLES), s + 2.5 * rng.standard_normal(N_SAMPLES)
    H = 1.0 / (1.0 + (freqs / 200.0) ** 2); H[0] = 0.0
    s = np.fft.irfft(np.fft.rfft(white) * H, n=N_SAMPLES); s /= np.std(s)
    return np.roll(s, TRUE_LAG) + 0.55 * np.roll(s, TRUE_LAG + 5) + 0.01 * rng.standard_normal(N_SAMPLES), s + 0.01 * rng.standard_normal(N_SAMPLES)


def analyze(lags: np.ndarray, vals: np.ndarray) -> dict[str, float]:
    idx = left = right = int(np.argmax(vals))
    while left > 0 and vals[left - 1] >= 0.5: left -= 1
    while right < len(vals) - 1 and vals[right + 1] >= 0.5: right += 1
    return {"est_lag": int(lags[idx]), "err": abs(int(lags[idx]) - TRUE_LAG), "fwhm": int(right - left + 1), "psr": float(vals[idx] / (np.median(np.abs(vals)) + 1e-12))}


def run_verify(en: bool) -> int:
    x1, x2 = make_scene(deadband=False)
    phat, cc = analyze(*gcc_tdoa(x1, x2, use_phat=True)), analyze(*gcc_tdoa(x1, x2, use_phat=False))
    x1d, x2d = make_scene(deadband=True)
    db_full, db_band = analyze(*gcc_tdoa(x1d, x2d, use_phat=True)), analyze(*gcc_tdoa(x1d, x2d, use_phat=True, band_hz=(300.0, 800.0)))
    assert phat["est_lag"] == TRUE_LAG and phat["fwhm"] <= 2 and cc["fwhm"] >= 15 and cc["err"] >= 1
    assert db_full["err"] >= 2 and db_band["est_lag"] == TRUE_LAG
    print("[PASS] Toy 04 verified: PHAT needle (FWHM=1), plain CC wide loaf, deadband blowup rescued by band mask."
          if en else "[通过] Toy 04 验收通过：PHAT 细针（FWHM=1）、普通 CC 宽馒头拖偏、死频段放大反例及带通救场均成立。")
    return 0


def print_student(en: bool) -> None:
    print(("=== Toy 04 Student Exercise (Ch.04) ===\nTarget function: gcc_tdoa(x1, x2, use_phat=True, band_hz=None) [lines 13-25]\n"
           "Task: Compute cross-spectrum X1 * conj(X2), apply PHAT whitening G / max(|G|, 1e-12), and irfft.\n"
           "Hints:\n  1. Zero-pad to `nfft = 2 * len(x1)` to prevent circular wrap-around.\n"
           "  2. Negative lags sit at the tail of `irfft`, accessed via `cc[k % nfft]`.\n"
           "Verify: python micro_toys/toy04_gcc_phat_vs_cc.py --verify --en") if en else
          ("=== Toy 04 动手挖空练习（第 4 章）===\n目标函数：gcc_tdoa(x1, x2, use_phat=True, band_hz=None)（第 13-25 行）\n"
           "任务：补全互谱 X1 * conj(X2)、PHAT 幅度白化 G / max(|G|, 1e-12) 与逆变换取滞后代码。\n"
           "提示：\n  1. 补零长度取 `nfft = 2 * len(x1)` 防止循环卷绕。\n"
           "  2. 负滞后位于 `irfft` 尾部，可用 `cc[k % nfft]` 取出 [-MAX_LAG, +MAX_LAG]。\n"
           "验收命令：python micro_toys/toy04_gcc_phat_vs_cc.py --verify"))


def main() -> int:
    p = argparse.ArgumentParser(description="Toy 04: GCC-PHAT vs plain CC and noisy deadband.")
    p.add_argument("--mode", default="baseline", choices=["baseline", "real"])
    p.add_argument("--real-wav", default=None, help="Path to a real WAV clip (implies --mode real).")
    p.add_argument("--break", dest="fault", choices=["no_phat", "noisy_deadband"], default=None)
    p.add_argument("--student", action="store_true"); p.add_argument("--verify", action="store_true"); p.add_argument("--en", action="store_true")
    args = p.parse_args()
    if args.student: print_student(args.en); return 0
    if args.verify: return run_verify(args.en)

    use_real = args.mode == "real" or args.real_wav is not None
    real_info = load_real_wav(args.real_wav) if use_real else None
    if real_info:
        s, _, _ = real_info; rng = np.random.default_rng(2026)
        x1 = np.roll(s, TRUE_LAG) + 0.55 * np.roll(s, TRUE_LAG + 5) + 0.05 * rng.standard_normal(len(s))
        x2 = s + 0.05 * rng.standard_normal(len(s))
        rows = [("GCC-PHAT (full-band)" if args.en else "全带 GCC-PHAT", analyze(*gcc_tdoa(x1, x2, use_phat=True))),
                ("GCC-PHAT (300-3400Hz)" if args.en else "语音频带 PHAT", analyze(*gcc_tdoa(x1, x2, use_phat=True, band_hz=(300.0, 3400.0)))),
                ("Plain CC (no PHAT)" if args.en else "普通互相关 CC", analyze(*gcc_tdoa(x1, x2, use_phat=False)))]
    else:
        x1, x2 = make_scene(deadband=(args.fault == "noisy_deadband"))
        if args.fault == "noisy_deadband":
            rows = [("Full-band PHAT" if args.en else "全带 PHAT（含 94% 死频段）", analyze(*gcc_tdoa(x1, x2, use_phat=True))),
                    ("Band-masked PHAT" if args.en else "带通掩码 PHAT (300-800 Hz)", analyze(*gcc_tdoa(x1, x2, use_phat=True, band_hz=(300.0, 800.0))))]
        elif args.fault == "no_phat":
            rows = [("Plain CC (no PHAT)" if args.en else "普通互相关 CC（无白化）", analyze(*gcc_tdoa(x1, x2, use_phat=False))),
                    ("GCC-PHAT (ref)" if args.en else "GCC-PHAT（对照）", analyze(*gcc_tdoa(x1, x2, use_phat=True)))]
        else:
            rows = [("GCC-PHAT (baseline)" if args.en else "GCC-PHAT（基线）", analyze(*gcc_tdoa(x1, x2, use_phat=True))),
                    ("Plain CC (contrast)" if args.en else "普通互相关 CC（对比）", analyze(*gcc_tdoa(x1, x2, use_phat=False)))]

    tag = "real" if use_real else (args.fault or args.mode)
    if args.en:
        print(f"=== Toy 04: GCC-PHAT vs Plain CC [{tag}] (True Lag = {TRUE_LAG:+d} samples) ===")
        if real_info: print(f"Source WAV: {real_info[2]} (orig {real_info[1]} Hz -> {FS} Hz, {len(real_info[0])/FS:.2f} s)")
        print(f"{'Method':<22} | {'Est Lag':>8} | {'Error':>6} | {'FWHM':>6} | {'Peak/Med':>9}\n" + "-" * 62)
        for name, r in rows: print(f"{name:<22} | {r['est_lag']:>+8d} | {r['err']:>6d} | {r['fwhm']:>6d} | {r['psr']:>9.1f}")
        if use_real: print("Takeaway: On real WAV audio with an early reflection (+5), PHAT whitening yields a far higher peak-to-median ratio than plain CC.")
        elif args.fault == "no_phat": print("Diagnosis: Low-frequency speech energy bloats plain CC into a wide loaf (FWHM>30) dragged off-peak by reflection.")
        elif args.fault == "noisy_deadband": print("Diagnosis: Full-band PHAT boosts 94% pure-noise deadband to unit magnitude, burying speech; band-masking restores +3.")
        else: print("Takeaway: PHAT whitening turns a wide low-frequency loaf into a 1-sample sharp needle locking onto +3.\nTip: Re-run on a real WAV recording with `--mode real` (or `--real-wav <path>`).")
    else:
        print(f"=== Toy 04：GCC-PHAT 细针与普通 CC 宽馒头 [{tag}]（真实时延 = {TRUE_LAG:+d} 点）===")
        if real_info: print(f"真实录音溯源：{real_info[2]}（原始 {real_info[1]} Hz -> {FS} Hz，截取 {len(real_info[0])/FS:.2f} s）")
        print(f"{'方法':<26} | {'估计滞后':>8} | {'误差':>6} | {'半高宽':>6} | {'峰噪比':>8}\n" + "-" * 68)
        for name, r in rows: print(f"{name:<24} | {r['est_lag']:>+8d} | {r['err']:>6d} | {r['fwhm']:>6d} | {r['psr']:>8.1f}")
        if use_real: print("物理结论：真实 WAV 叠加早期反射（+5 点）时，GCC-PHAT 峰噪比远高于普通互相关 CC，稳健锁定 +3 点。")
        elif args.fault == "no_phat": print("故障诊断：去掉 PHAT 白化后，低频能量把相关峰撑成宽馒头（半高宽超 30 点），被早期反射拖偏真峰。")
        elif args.fault == "noisy_deadband": print("故障诊断：全带 PHAT 把占带宽 94% 的纯噪死频段强行拉成单位幅值，淹没语音；加带通掩码后立即锁回 +3 点。")
        else: print("物理结论：PHAT 白化将低频宽馒头压成 1 点宽细针，峰噪比超 40 倍，精准命中 +3 点。\n提示：可使用 `--mode real`（或 `--real-wav <path>`）在真实下载录音上直接复跑体验。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
