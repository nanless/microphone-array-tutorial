#!/usr/bin/env python3
"""Toy 05 (Ch.04): 4-mic coherent MUSIC collapse, eigh slice bug, and 2-line spatial smoothing."""
from __future__ import annotations

import argparse
import sys
import numpy as np

M = 4
K = 2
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


def make_coherent_cov(seed: int = 7) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n_snap = 500
    s1 = (rng.standard_normal(n_snap) + 1j * rng.standard_normal(n_snap)) / np.sqrt(2.0)
    s2 = np.exp(-1j * 0.3) * s1  # 100% coherent delayed multipath copy of s1!
    A = np.column_stack([steer(M, t) for t in TRUE_DOAS])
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

    p_fss, v1_fss, v2_fss = top_peaks(sp_fss)
    _, v1_raw, v2_raw = top_peaks(sp_raw)
    _, v1_bad, v2_bad = top_peaks(sp_bad)
    found = sorted(deg for deg, _ in p_fss)

    assert abs(found[0] - TRUE_DOAS[0]) <= 1.0 and abs(found[1] - TRUE_DOAS[1]) <= 1.0, f"FSS peaks missed: {found}"
    assert ev_raw[-2] < 0.05 and ev_fss[-2] > 0.5, f"Spatial smoothing did not restore rank-2: {ev_raw} -> {ev_fss}"
    assert max(v1_raw, v2_raw) < -5.0, f"Un-smoothed coherent MUSIC should collapse: {(v1_raw, v2_raw)}"
    assert max(v1_bad, v2_bad) < -25.0, f"Wrong eigh slice should carve deep nulls at true DOAs: {(v1_bad, v2_bad)}"
    print("[PASS] Toy 05 verified: FSS revives (-20, +25) deg, raw coherent collapses, wrong eigh slice carves deep nulls."
          if en else "[通过] Toy 05 验收通过：2 行前向空间平滑复活 (-20°, +25°) 双峰，相干未平滑坍缩，eigh 切错反向挖坑。")
    return 0


def print_student(en: bool) -> None:
    if en:
        print("=== Toy 05 Student Exercise (Ch.04) ===\n"
              "Target function: music_spectrum_db(R, smooth=True, wrong_order=False) [lines 22-30]\n"
              "Task: Write 2-line forward spatial smoothing (P=3, L=2) and noise-subspace projection.\n"
              "Hints:\n"
              "  1. Forward smoothing averages two 3x3 subarrays: `0.5 * (R[:3, :3] + R[1:4, 1:4])`.\n"
              "  2. `np.linalg.eigh` returns ascending eigenvalues, so noise vectors are `evecs[:, :P - K]`.\n"
              "Verify: python micro_toys/toy05_music_spatial_smooth.py --verify --en")
    else:
        print("=== Toy 05 动手挖空练习（第 4 章）===\n"
              "目标函数：music_spectrum_db(R, smooth=True, wrong_order=False)（第 22-30 行）\n"
              "任务：补全 2 行前向空间平滑（P=3, L=2）与噪声子空间 MUSIC 谱代码。\n"
              "提示：\n"
              "  1. 4 麦切两个 3 麦重叠子阵平均：`0.5 * (R[:3, :3] + R[1:4, 1:4])`，将信号秩从 1 恢复到 2。\n"
              "  2. `np.linalg.eigh` 特征值按升序排列，噪声子空间必须切前段 `evecs[:, :P - K]`。\n"
              "验收命令：python micro_toys/toy05_music_spatial_smooth.py --verify")


def main() -> int:
    parser = argparse.ArgumentParser(description="Toy 05: Coherent MUSIC, eigh order bug, and spatial smoothing.")
    parser.add_argument("--mode", default="baseline", choices=["baseline"])
    parser.add_argument("--break", dest="fault", choices=["coherent_sources", "wrong_order"], default=None)
    parser.add_argument("--student", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--en", action="store_true")
    args = parser.parse_args()

    if args.student:
        print_student(args.en)
        return 0
    if args.verify:
        return run_verify(args.en)

    R = make_coherent_cov()
    smooth = args.fault != "coherent_sources"
    wrong_order = args.fault == "wrong_order"
    evals, spec_db = music_spectrum_db(R, smooth=smooth, wrong_order=wrong_order)
    peaks, v1, v2 = top_peaks(spec_db)
    ev_str = ", ".join(f"{e:.3f}" for e in evals)
    pk_str = ", ".join(f"{d:+.1f} deg ({v:+.1f} dB)" for d, v in peaks)
    pk_str_zh = ", ".join(f"{d:+.1f}° ({v:+.1f} dB)" for d, v in peaks)
    tag = args.fault or args.mode

    if args.en:
        print(f"=== Toy 05: 4-Mic Coherent MUSIC & Spatial Smoothing [{tag}] ===")
        print(f"True Coherent DOAs : {TRUE_DOAS[0]:+.1f} deg, {TRUE_DOAS[1]:+.1f} deg")
        print(f"Eigenvalues (asc)  : [{ev_str}]")
        print(f"Top-2 Found Peaks  : {pk_str}")
        print(f"Spectrum @ True DOA: {v1:+.2f} dB (-20 deg), {v2:+.2f} dB (+25 deg)")
        if args.fault == "coherent_sources":
            print("Diagnosis: Without spatial smoothing, coherent sources collapse signal rank to 1 and spawn a phantom peak.")
        elif args.fault == "wrong_order":
            print("Diagnosis: Slicing evecs[:, K:] treated signal eigenvectors as noise, carving -39 dB nulls at the true angles.")
        else:
            print("Takeaway: 2-line forward smoothing restores signal rank to 2 and locks onto both -20.0 deg and +25.0 deg.")
    else:
        print(f"=== Toy 05：4 麦相干 MUSIC 与前向空间平滑 [{tag}] ===")
        print(f"真实相干双源方向   : {TRUE_DOAS[0]:+.1f}°, {TRUE_DOAS[1]:+.1f}°")
        print(f"协方差特征值（升序）: [{ev_str}]")
        print(f"检出前两峰         : {pk_str_zh}")
        print(f"真方向谱高         : {v1:+.2f} dB (-20°), {v2:+.2f} dB (+25°)")
        if args.fault == "coherent_sources":
            print("故障诊断：跳过空间平滑时，两个 100% 相干源让信号秩塌缩为 1，谱峰偏移成假峰、真方向跌破 -5 dB。")
        elif args.fault == "wrong_order":
            print("故障诊断：误按降序切片 evecs[:, K:]，把最大信号特征向量当噪声子空间，在真实方向砸出 -39 dB 深坑。")
        else:
            print("物理结论：2 行前向空间平滑将信号秩从 1 复活至 2，精准恢复 -20.0° 与 +25.0° 双峰。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
