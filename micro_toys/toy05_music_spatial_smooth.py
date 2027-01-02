#!/usr/bin/env python3
"""Toy 05 (Ch.04): 4-mic coherent MUSIC collapse, eigh slice bug, and 2-line spatial smoothing."""
from __future__ import annotations

import argparse, sys, wave
from pathlib import Path
import numpy as np

M, K, FS = 4, 2, 16000
TRUE_DOAS = (-20.0, 25.0)
GRID_DEG = np.linspace(-90.0, 90.0, 361)


def steer(m_cnt: int, deg: float | np.ndarray) -> np.ndarray:
    """Half-wavelength ULA steering vector under the book-wide +1j convention."""
    idx = np.arange(m_cnt)[:, None] if np.ndim(deg) else np.arange(m_cnt)
    return np.exp(+1j * np.pi * idx * np.sin(np.deg2rad(deg)))


# === CORE ALGORITHM (student fill-in target: 11 lines) ===
def music_spectrum_db(R: np.ndarray, smooth: bool = True, wrong_order: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """2-line forward spatial smoothing (P=3, L=2) + MUSIC pseudospectrum (dB)."""
    Rm = 0.5 * (R[:3, :3] + R[1:4, 1:4]) if smooth else R
    evals, evecs = np.linalg.eigh(Rm)  # Ascending order: noise first, signal last!
    En = evecs[:, K:] if wrong_order else evecs[:, : Rm.shape[0] - K]
    A_grid = steer(Rm.shape[0], GRID_DEG)
    denom = np.real(np.sum(A_grid.conj() * ((En @ En.conj().T) @ A_grid), axis=0))
    spec = 1.0 / np.maximum(denom, 1e-12)
    return evals, 10.0 * np.log10(spec / spec.max())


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


def make_coherent_cov(seed: int = 7, real_sig: np.ndarray | None = None) -> np.ndarray:
    rng = np.random.default_rng(seed)
    if real_sig is None:
        n_snap = 500
        s1 = (rng.standard_normal(n_snap) + 1j * rng.standard_normal(n_snap)) / np.sqrt(2.0)
    else:
        frames = np.lib.stride_tricks.sliding_window_view(real_sig, 256)[::64] * np.hanning(256)
        s1 = np.fft.rfft(frames, axis=1)[:, 32]  # 2000 Hz half-wavelength bin (d = 8.575 cm)
        s1 /= np.sqrt(np.mean(np.abs(s1) ** 2)) + 1e-12; n_snap = len(s1)
    s2, A = np.exp(-1j * 0.3) * s1, np.column_stack([steer(M, t) for t in TRUE_DOAS])
    noise = 0.03 * (rng.standard_normal((M, n_snap)) + 1j * rng.standard_normal((M, n_snap))) / np.sqrt(2.0)
    X = A @ np.vstack([s1, s2]) + noise
    return (X @ X.conj().T) / n_snap


def top_peaks(spec_db: np.ndarray) -> tuple[list[tuple[float, float]], float, float]:
    idx = [i for i in range(1, len(spec_db) - 1) if spec_db[i] > spec_db[i - 1] and spec_db[i] > spec_db[i + 1]]
    top = sorted(idx, key=lambda i: spec_db[i], reverse=True)[:2]
    v1 = float(spec_db[np.argmin(np.abs(GRID_DEG - TRUE_DOAS[0]))])
    v2 = float(spec_db[np.argmin(np.abs(GRID_DEG - TRUE_DOAS[1]))])
    return [(float(GRID_DEG[i]), float(spec_db[i])) for i in top], v1, v2


def run_verify(en: bool) -> int:
    assert np.allclose(steer(2, 30.0), [1.0, 1j], atol=1e-9), "steer() must follow +1j convention"
    R = make_coherent_cov()
    ev_fss, sp_fss = music_spectrum_db(R, smooth=True, wrong_order=False)
    ev_raw, sp_raw = music_spectrum_db(R, smooth=False, wrong_order=False)
    _, sp_bad = music_spectrum_db(R, smooth=True, wrong_order=True)
    p_fss, _, _ = top_peaks(sp_fss); _, v1_raw, v2_raw = top_peaks(sp_raw); _, v1_bad, v2_bad = top_peaks(sp_bad)
    found = sorted(deg for deg, _ in p_fss)
    assert abs(found[0] - TRUE_DOAS[0]) <= 1.0 and abs(found[1] - TRUE_DOAS[1]) <= 1.0
    assert ev_raw[-2] < 0.05 and ev_fss[-2] > 0.5 and max(v1_raw, v2_raw) < -5.0 and max(v1_bad, v2_bad) < -25.0
    print("[PASS] Toy 05 verified: FSS revives (-20, +25) deg, raw coherent collapses, wrong eigh slice carves deep nulls."
          if en else "[通过] Toy 05 验收通过：2 行前向空间平滑复活 (-20°, +25°) 双峰，相干未平滑坍缩，eigh 切错反向挖坑。")
    return 0


def print_student(en: bool) -> None:
    print(("=== Toy 05 Student Exercise (Ch.04) ===\nTarget function: music_spectrum_db(R, smooth=True, wrong_order=False) [lines 21-29]\n"
           "Task: Write 2-line forward spatial smoothing (P=3, L=2) and noise-subspace projection.\n"
           "Hints:\n  1. Forward smoothing averages two 3x3 subarrays: `0.5 * (R[:3, :3] + R[1:4, 1:4])`.\n"
           "  2. `np.linalg.eigh` returns ascending eigenvalues, so noise vectors are `evecs[:, :P - K]`.\n"
           "Verify: python micro_toys/toy05_music_spatial_smooth.py --verify --en") if en else
          ("=== Toy 05 动手挖空练习（第 4 章）===\n目标函数：music_spectrum_db(R, smooth=True, wrong_order=False)（第 21-29 行）\n"
           "任务：补全 2 行前向空间平滑（P=3, L=2）与噪声子空间 MUSIC 谱代码。\n"
           "提示：\n  1. 4 麦切两个 3 麦重叠子阵平均：`0.5 * (R[:3, :3] + R[1:4, 1:4])`，将信号秩从 1 恢复到 2。\n"
           "  2. `np.linalg.eigh` 特征值按升序排列，噪声子空间必须切前段 `evecs[:, :P - K]`。\n"
           "验收命令：python micro_toys/toy05_music_spatial_smooth.py --verify"))


def main() -> int:
    p = argparse.ArgumentParser(description="Toy 05: Coherent MUSIC, eigh order bug, and spatial smoothing.")
    p.add_argument("--mode", default="baseline", choices=["baseline", "real"])
    p.add_argument("--real-wav", default=None, help="Path to a real WAV clip (implies --mode real).")
    p.add_argument("--break", dest="fault", choices=["coherent_sources", "wrong_order"], default=None)
    p.add_argument("--student", action="store_true"); p.add_argument("--verify", action="store_true"); p.add_argument("--en", action="store_true")
    args = p.parse_args()
    if args.student: print_student(args.en); return 0
    if args.verify: return run_verify(args.en)

    use_real = args.mode == "real" or args.real_wav is not None
    real_info = load_real_wav(args.real_wav) if use_real else None
    R = make_coherent_cov(real_sig=real_info[0] if real_info else None)
    evals, spec_db = music_spectrum_db(R, smooth=(args.fault != "coherent_sources"), wrong_order=(args.fault == "wrong_order"))
    peaks, v1, v2 = top_peaks(spec_db)
    ev_str = ", ".join(f"{e:.3f}" for e in evals)
    tag = f"real:{args.fault}" if (use_real and args.fault) else ("real" if use_real else (args.fault or args.mode))

    if args.en:
        pk_str = ", ".join(f"{d:+.1f} deg ({v:+.1f} dB)" for d, v in peaks)
        print(f"=== Toy 05: 4-Mic Coherent MUSIC & Spatial Smoothing [{tag}] ===")
        if real_info: print(f"Source WAV (2kHz STFT): {real_info[2]} (orig {real_info[1]} Hz -> {FS} Hz, {len(real_info[0])/FS:.2f} s)")
        print(f"True Coherent DOAs : {TRUE_DOAS[0]:+.1f} deg, {TRUE_DOAS[1]:+.1f} deg\nEigenvalues (asc)  : [{ev_str}]\nTop-2 Found Peaks  : {pk_str}\nSpectrum @ True DOA: {v1:+.2f} dB (-20 deg), {v2:+.2f} dB (+25 deg)")
        if use_real and args.fault is None:
            ev_r, sp_r = music_spectrum_db(R, smooth=False); pr, _, _ = top_peaks(sp_r)
            print(f"Un-smoothed raw    : ev[-2]={ev_r[-2]:.3f} (rank-1 collapse), peaks=" + ", ".join(f"{d:+.1f} deg" for d, _ in pr))
        if args.fault == "coherent_sources": print("Diagnosis: Without spatial smoothing, coherent sources collapse signal rank to 1 and spawn a phantom peak.")
        elif args.fault == "wrong_order": print("Diagnosis: Slicing evecs[:, K:] treated signal eigenvectors as noise, carving -39 dB nulls at the true angles.")
        elif use_real: print("Takeaway: On real WAV 2 kHz STFT snapshots, 2-line FSS restores rank 2 and locks onto -20.0 deg & +25.0 deg.")
        else: print("Takeaway: 2-line forward smoothing restores signal rank to 2 and locks onto both -20.0 deg and +25.0 deg.\nTip: Re-run on a real WAV recording with `--mode real` (or `--real-wav <path>`).")
    else:
        pk_str_zh = ", ".join(f"{d:+.1f}° ({v:+.1f} dB)" for d, v in peaks)
        print(f"=== Toy 05：4 麦相干 MUSIC 与前向空间平滑 [{tag}] ===")
        if real_info: print(f"真实录音溯源（2 kHz STFT）：{real_info[2]}（原始 {real_info[1]} Hz -> {FS} Hz，截取 {len(real_info[0])/FS:.2f} s）")
        print(f"真实相干双源方向   : {TRUE_DOAS[0]:+.1f}°, {TRUE_DOAS[1]:+.1f}°\n协方差特征值（升序）: [{ev_str}]\n检出前两峰         : {pk_str_zh}\n真方向谱高         : {v1:+.2f} dB (-20°), {v2:+.2f} dB (+25°)")
        if use_real and args.fault is None:
            ev_r, sp_r = music_spectrum_db(R, smooth=False); pr, _, _ = top_peaks(sp_r)
            print(f"未平滑对照         : 次大特征值 {ev_r[-2]:.3f}（秩塌缩），未平滑峰位 " + ", ".join(f"{d:+.1f}°" for d, _ in pr))
        if args.fault == "coherent_sources": print("故障诊断：跳过空间平滑时，两个 100% 相干源让信号秩塌缩为 1，谱峰偏移成假峰、真方向跌破 -5 dB。")
        elif args.fault == "wrong_order": print("故障诊断：误按降序切片 evecs[:, K:]，把最大信号特征向量当噪声子空间，在真实方向砸出 -39 dB 深坑。")
        elif use_real: print("物理结论：真实 WAV 2 kHz STFT 快拍下，2 行前向空间平滑同样将信号秩复活至 2 并锁定 -20.0° 与 +25.0°。")
        else: print("物理结论：2 行前向空间平滑将信号秩从 1 复活至 2，精准恢复 -20.0° 与 +25.0° 双峰。\n提示：可使用 `--mode real`（或 `--real-wav <path>`）在真实下载录音上直接复跑体验。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
