#!/usr/bin/env python3
"""Toy 06 (Ch.05): Noise-only MVDR vs 30 dB MPDR 3-deg self-cancellation (-23.25 dB) & diagonal loading."""
from __future__ import annotations

import argparse, sys, wave
from pathlib import Path
import numpy as np

FS, MISMATCH_DEG, SNR_DB = 16000, 3.0, 30.0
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


def metrics(R: np.ndarray, a_nom: np.ndarray, a_true: np.ndarray, loading: float = 0.0) -> dict[str, float]:
    w = mvdr_weights(R, a_nom, loading=loading)
    resp, w_norm2 = abs(complex(w.conj() @ a_true)), float(np.real(w.conj() @ w))
    return {"resp_amp": float(resp), "resp_db": float(20.0 * np.log10(max(resp, 1e-12))),
            "wng_db": float(10.0 * np.log10(1.0 / max(w_norm2, 1e-12))), "cond": float(np.linalg.cond(R + loading * np.eye(len(a_nom))))}


def build_cases(real_sig: np.ndarray | None = None) -> dict[str, dict[str, float]]:
    a_nom, a_true = steer_2mic(0.0), steer_2mic(MISMATCH_DEG)
    if real_sig is None:
        Rnn = np.eye(2, dtype=complex); Rxx = PHI_S * np.outer(a_true, a_true.conj()) + Rnn
    else:
        rng = np.random.default_rng(2026)
        frames = np.lib.stride_tricks.sliding_window_view(real_sig, 256)[::64] * np.hanning(256)
        S_bin = np.fft.rfft(frames, axis=1)[:, 32]  # 2000 Hz half-wavelength bin (d = 8.575 cm)
        S_bin /= np.sqrt(np.mean(np.abs(S_bin) ** 2)) + 1e-12
        n2 = (rng.standard_normal((2, len(S_bin))) + 1j * rng.standard_normal((2, len(S_bin)))) / np.sqrt(2.0)
        X_sig = a_true[:, None] * (np.sqrt(PHI_S) * S_bin)[None, :]
        Rnn, Rxx = (n2 @ n2.conj().T) / len(S_bin), ((X_sig + n2) @ (X_sig + n2).conj().T) / len(S_bin)
    a_close = steer_2mic(2.0)
    R_ill = 100.0 * np.outer(a_close, a_close.conj()) + 1e-8 * np.eye(2, dtype=complex)
    return {"mvdr": metrics(Rnn, a_nom, a_true, 0.0), "mpdr": metrics(Rxx, a_nom, a_true, 0.0),
            "mpdr_loaded": metrics(Rxx, a_nom, a_true, 100.0), "ill_zero": metrics(R_ill, a_nom, a_nom, 0.0), "ill_loaded": metrics(R_ill, a_nom, a_nom, 10.0)}


def run_verify(en: bool) -> int:
    c = build_cases()
    assert abs(c["mvdr"]["resp_db"] - (-0.03)) < 0.02 and abs(c["mpdr"]["resp_db"] - (-23.25)) < 0.05
    assert c["mpdr_loaded"]["resp_db"] > -2.0 and c["ill_zero"]["wng_db"] < -20.0 and c["ill_loaded"]["wng_db"] > -3.0
    print("[PASS] Toy 06 verified: MVDR -0.03 dB, 30 dB MPDR 3-deg collapse -23.25 dB, loading rescues both."
          if en else "[通过] Toy 06 验收通过：纯噪 MVDR -0.03 dB，30 dB MPDR 偏 3° 暴跌 -23.25 dB，对角加载成功救场。")
    return 0


def print_student(en: bool) -> None:
    print(("=== Toy 06 Student Exercise (Ch.05) ===\nTarget function: mvdr_weights(R, a_nom, loading=0.0) [lines 19-23]\n"
           "Task: Solve `(R + loading * I) u = a_nom` and normalize `w = u / (a_nom^H u)`.\n"
           "Hints:\n  1. Use `np.linalg.solve(R_loaded, a_nom)` instead of explicit matrix inversion.\n"
           "  2. Check distortionless constraint `a_nom.conj() @ w == 1`.\n"
           "Verify: python micro_toys/toy06_mvdr_self_cancel.py --verify --en") if en else
          ("=== Toy 06 动手挖空练习（第 5 章）===\n目标函数：mvdr_weights(R, a_nom, loading=0.0)（第 19-23 行）\n"
           "任务：补全带对角加载的 MVDR/MPDR 闭式求解权重公式。\n"
           "提示：\n  1. 先加对角加载 `R_loaded = R + loading * np.eye(len(a_nom))`，再用 `np.linalg.solve` 解线性方程。\n"
           "  2. 归一化 `u / (a_nom.conj() @ u)` 保证名义指向满足无失真约束 w^H a_nom = 1。\n"
           "验收命令：python micro_toys/toy06_mvdr_self_cancel.py --verify"))


def main() -> int:
    p = argparse.ArgumentParser(description="Toy 06: MVDR vs MPDR self-cancellation and diagonal loading.")
    p.add_argument("--mode", default="baseline", choices=["baseline", "real"])
    p.add_argument("--real-wav", default=None, help="Path to a real WAV clip (implies --mode real).")
    p.add_argument("--break", dest="fault", choices=["mpdr_3deg", "zero_loading"], default=None)
    p.add_argument("--student", action="store_true"); p.add_argument("--verify", action="store_true"); p.add_argument("--en", action="store_true")
    args = p.parse_args()
    if args.student: print_student(args.en); return 0
    if args.verify: return run_verify(args.en)

    use_real = args.mode == "real" or args.real_wav is not None
    real_info = load_real_wav(args.real_wav) if use_real else None
    c = build_cases(real_sig=real_info[0] if real_info else None)
    if use_real and args.fault is None:
        rows = [("Noise-only MVDR" if args.en else "纯噪 MVDR（实测协方差）", c["mvdr"]),
                ("MPDR 30dB (load=0)" if args.en else "含目标 MPDR（无加载）", c["mpdr"]),
                ("MPDR + Loading(100)" if args.en else "MPDR + 对角加载 100", c["mpdr_loaded"])]
    elif args.fault == "mpdr_3deg":
        rows = [("MPDR 30dB (load=0)" if args.en else "含目标 MPDR（无加载）", c["mpdr"]), ("MPDR + Loading(100)" if args.en else "MPDR + 对角加载 100", c["mpdr_loaded"])]
    elif args.fault == "zero_loading":
        rows = [("Close 2-deg (load=0)" if args.en else "近干扰 2°（零加载）", c["ill_zero"]), ("Close 2-deg (load=10)" if args.en else "近干扰 2°（加载 10）", c["ill_loaded"])]
    else:
        rows = [("Noise-only MVDR" if args.en else "纯噪 MVDR（理想基线）", c["mvdr"]), ("MPDR + Loading(100)" if args.en else "MPDR + 对角加载救场", c["mpdr_loaded"])]

    tag = "real" if use_real else (args.fault or args.mode)
    if args.en:
        print(f"=== Toy 06: MVDR vs MPDR Self-Cancellation [{tag}] (d=lambda/2, mismatch=3 deg) ===")
        if real_info: print(f"Source WAV (2kHz STFT): {real_info[2]} (orig {real_info[1]} Hz -> {FS} Hz, {len(real_info[0])/FS:.2f} s)")
        print(f"{'Case':<22} | {'|w^H a_true|':>12} | {'Target (dB)':>11} | {'WNG (dB)':>9} | {'Cond(R)':>10}\n" + "-" * 76)
        for name, m in rows: print(f"{name:<22} | {m['resp_amp']:>12.4f} | {m['resp_db']:>+11.2f} | {m['wng_db']:>+9.2f} | {m['cond']:>10.2e}")
        if use_real: print("Takeaway: On real WAV 2 kHz STFT covariance, 3 deg mismatch causes unloaded MPDR self-cancellation (>20 dB drop), rescued by loading=100.")
        elif args.fault == "mpdr_3deg": print("Diagnosis: At 30 dB SNR, a tiny 3 deg steering error tricks MPDR into canceling target by -23.25 dB; loading restores it to -1.12 dB.")
        elif args.fault == "zero_loading": print("Diagnosis: Zero loading on an ill-conditioned matrix explodes weights (WNG = -22.22 dB); loading=10 stabilizes WNG.")
        else: print("Takeaway: Clean noise-only R_nn keeps 3 deg mismatch harmless (-0.03 dB); diagonal loading protects MPDR.\nTip: Re-run on a real WAV recording with `--mode real` (or `--real-wav <path>`).")
    else:
        print(f"=== Toy 06：MVDR vs MPDR 偏 3° 自消与对角加载 [{tag}]（半波长双麦，30 dB 信噪比）===")
        if real_info: print(f"真实录音溯源（2 kHz STFT）：{real_info[2]}（原始 {real_info[1]} Hz -> {FS} Hz，截取 {len(real_info[0])/FS:.2f} s）")
        print(f"{'工况':<22} | {'目标响应幅度':>10} | {'目标增益(dB)':>11} | {'WNG (dB)':>9} | {'条件数':>10}\n" + "-" * 76)
        for name, m in rows: print(f"{name:<20} | {m['resp_amp']:>12.4f} | {m['resp_db']:>+11.2f} | {m['wng_db']:>+9.2f} | {m['cond']:>10.2e}")
        if use_real: print("物理结论：真实 WAV 2 kHz STFT 样本协方差下，无加载 MPDR 偏 3° 同样发生超 20 dB 目标自消，对角加载 100 立即拉回。")
        elif args.fault == "mpdr_3deg": print("故障诊断：30 dB 高信噪比下仅偏 3°，含目标 MPDR 将真目标当干扰压制暴跌 -23.25 dB；加对角加载 100 即拉回 -1.12 dB。")
        elif args.fault == "zero_loading": print("故障诊断：病态近干扰矩阵零加载（条件数 2e10）导致权重暴涨、WNG 跌至 -22.22 dB；加入对角加载 10 立即稳住 WNG。")
        else: print("物理结论：纯噪声协方差 MVDR 对 3° 误差仅损 -0.03 dB；实际含目标协方差配合对角加载可有效防止目标自消。\n提示：可使用 `--mode real`（或 `--real-wav <path>`）在真实下载录音上直接复跑体验。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
