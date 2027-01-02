#!/usr/bin/env python3
"""Toy 13 (Ch.12): 64-Mic Vogel Spiral Array, CSM Diagonal Removal (DR) & CLEAN-SC."""
from __future__ import annotations

import argparse
import sys
import numpy as np

C_M_S, F_HZ, N_MICS, RADIUS_M, Z_FOCUS = 343.0, 6000.0, 64, 0.25, 1.0
SRC_STRONG, SRC_WEAK = (-0.20, 0.00), (0.25, 0.15)
Q_STRONG, Q_WEAK, SIGMA_N2 = 1.0, 0.08, 6.0


# === CORE ALGORITHM (student fill-in target: 38 lines) ===
def vogel_spiral(n_mics: int = N_MICS, radius: float = RADIUS_M, bad_angle: bool = False) -> np.ndarray:
    """64-mic Vogel golden-angle spiral: theta_m = pi * m * (3 - sqrt(5))."""
    m = np.arange(1, n_mics + 1, dtype=float)
    theta = (2.0 * np.pi * m / 4.0) if bad_angle else (np.pi * m * (3.0 - np.sqrt(5.0)))
    r = radius * np.sqrt(m / n_mics)
    return np.column_stack([r * np.cos(theta), r * np.sin(theta), np.zeros(n_mics)])


def steering_matrix(mics: np.ndarray, grid: np.ndarray, f_hz: float = F_HZ) -> np.ndarray:
    """Spherical focusing steering matrix A (M x G); matches +j*k*(r_m . u) in far field."""
    d_mg = np.linalg.norm(grid[None, :, :] - mics[:, None, :], axis=2)
    r_ref = np.linalg.norm(grid, axis=1)[None, :]
    return (r_ref / d_mg) * np.exp(-1j * 2.0 * np.pi * f_hz * (d_mg - r_ref) / C_M_S)


def das_map(csm: np.ndarray, A: np.ndarray, remove_diag: bool = True) -> np.ndarray:
    """Conventional beamforming map with optional CSM diagonal removal (DR)."""
    C = csm - np.diag(np.diag(csm)) if remove_diag else csm
    num = np.real(np.einsum("mg,mn,ng->g", A.conj(), C, A))
    a2 = np.abs(A) ** 2
    den = (np.sum(a2, axis=0) ** 2 - np.sum(a2 ** 2, axis=0)) if remove_diag else (np.sum(a2, axis=0) ** 2)
    return np.maximum(num / den, 0.0)


def clean_sc(csm: np.ndarray, A: np.ndarray, n_iter: int = 6, damp: float = 0.95, remove_diag: bool = True) -> np.ndarray:
    """CLEAN-SC iterative coherent sidelobe deconvolution."""
    D, clean, a_norm2 = csm.copy(), np.zeros(A.shape[1]), np.sum(np.abs(A) ** 2, axis=0)
    for _ in range(n_iter):
        b = das_map(D, A, remove_diag=remove_diag)
        j, p_max = int(np.argmax(b)), float(np.max(b))
        if p_max <= 1e-6:
            break
        w, h = A[:, j] / a_norm2[j], A[:, j] / np.sqrt(a_norm2[j])
        D_eff = D - np.diag(np.diag(D)) if remove_diag else D
        for _ in range(5):
            H_diag = np.diag(np.abs(h) ** 2) if remove_diag else np.zeros_like(D)
            h = ((D_eff @ w) / p_max + H_diag @ w) / float(np.sqrt(max(np.real(1.0 + w.conj() @ H_diag @ w), 1e-12)))
        clean[j] += damp * p_max
        D = D - damp * p_max * np.outer(h, h.conj())
    return clean


def ula_steering_pos(m_idx: np.ndarray, f_hz: float, d_m: float, theta_deg: float) -> np.ndarray:
    """Positive-exponent ULA reference: exp(+j 2*pi*f*d*(m-1)*sin(theta)/c)."""
    return np.exp(+1j * 2.0 * np.pi * f_hz * d_m * m_idx * np.sin(np.deg2rad(theta_deg)) / C_M_S)


def run_scene(remove_diag: bool = True, bad_angle: bool = False, noise_scale: float = 1.0) -> dict[str, float]:
    mics = vogel_spiral(bad_angle=bad_angle)
    xs = ys = np.linspace(-0.40, 0.40, 17)
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    grid = np.column_stack([gx.ravel(), gy.ravel(), np.full(gx.size, Z_FOCUS)])
    A = steering_matrix(mics, grid)
    idx1 = int(np.argmin(np.hypot(grid[:, 0] - SRC_STRONG[0], grid[:, 1] - SRC_STRONG[1])))
    idx2 = int(np.argmin(np.hypot(grid[:, 0] - SRC_WEAK[0], grid[:, 1] - SRC_WEAK[1])))
    csm = (Q_STRONG * np.outer(A[:, idx1], A[:, idx1].conj()) + Q_WEAK * np.outer(A[:, idx2], A[:, idx2].conj())
           + (SIGMA_N2 * noise_scale) * np.eye(N_MICS, dtype=complex))
    psf = das_map(np.outer(A[:, idx1], A[:, idx1].conj()), A, remove_diag=True)
    dist1 = np.hypot(grid[:, 0] - grid[idx1, 0], grid[:, 1] - grid[idx1, 1])
    dist2 = np.hypot(grid[:, 0] - grid[idx2, 0], grid[:, 1] - grid[idx2, 1])
    raw, cln = das_map(csm, A, remove_diag=remove_diag), clean_sc(csm, A, remove_diag=remove_diag)
    bg_mask = (dist1 > 0.16) & (dist2 > 0.16)
    bg_med = float(np.median(raw[bg_mask]))
    return {
        "pslr_db": float(10.0 * np.log10(psf[idx1] / max(float(np.max(psf[dist1 > 0.16])), 1e-12))),
        "bg_floor": bg_med,
        "weak_das_db": float(10.0 * np.log10(max(raw[idx2], 1e-12) / max(bg_med, 1e-12))),
        "weak_clean_q": float(cln[idx2]),
        "clean_dr_db": float(10.0 * np.log10(max(cln[idx1], 1e-12) / max(float(np.max(cln[bg_mask])), 1e-9))),
    }


def run_verify(en: bool) -> int:
    assert np.allclose(ula_steering_pos(np.arange(2), 1000.0, C_M_S / 2000.0, 30.0), [1.0, 1j], atol=1e-9)
    base, no_dr, bad_a = run_scene(True, False), run_scene(False, False), run_scene(True, True)
    assert base["weak_das_db"] > 15.0 and no_dr["weak_das_db"] < 4.0
    assert base["clean_dr_db"] > 30.0 and base["weak_clean_q"] > 0.05
    assert base["pslr_db"] - bad_a["pslr_db"] > 4.0
    print(f"[PASS] Toy 13 verified: DR contrast {base['weak_das_db']:+.1f} vs {no_dr['weak_das_db']:+.1f} dB, "
          f"Vogel PSLR {base['pslr_db']:.1f} vs {bad_a['pslr_db']:.1f} dB." if en else
          f"[通过] Toy 13 验收通过：去对角弱源峰底比 {base['weak_das_db']:+.1f} vs {no_dr['weak_das_db']:+.1f} dB，"
          f"黄金角 PSLR {base['pslr_db']:.1f} vs {bad_a['pslr_db']:.1f} dB。")
    return 0


def print_student(en: bool) -> int:
    print(
        "=== Toy 13 Student Exercise (Ch.12) ===\n"
        "Target functions: vogel_spiral, das_map & clean_sc [lines 15-53]\n"
        "Task: Implement 64-mic Vogel golden-angle spiral, CSM diagonal removal, and CLEAN-SC peeling.\n"
        "Hints:\n"
        "  1. Golden angle: `theta = np.pi * m * (3.0 - np.sqrt(5.0))`, `r = radius * np.sqrt(m / n_mics)`.\n"
        "  2. Diagonal removal zeroes diag(CSM) with unbiased denominator `(sum |a|^2)^2 - sum |a|^4`.\n"
        "Verify: python micro_toys/toy13_acoustic_imaging_clean_sc.py --verify --en"
        if en else
        "=== Toy 13 动手挖空练习（第 12 章）===\n"
        "目标函数：vogel_spiral、das_map 与 clean_sc（第 15-53 行）\n"
        "任务：清空函数体，补全 64 麦 Vogel 黄金角布阵、CSM 去对角无偏归一化与 CLEAN-SC 迭代剥离。\n"
        "提示：\n"
        "  1. 黄金角：`theta = np.pi * m * (3.0 - np.sqrt(5.0))`，半径 `r = radius * np.sqrt(m / n_mics)`。\n"
        "  2. 去对角将 CSM 主对角线置零，分母采用无偏归一化 `(sum |a|^2)^2 - sum |a|^4`。\n"
        "验收命令：python micro_toys/toy13_acoustic_imaging_clean_sc.py --verify"
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Toy 13: 64-Mic Vogel Spiral, CSM DR & CLEAN-SC.")
    ap.add_argument("--mode", default="baseline", choices=["baseline"])
    ap.add_argument("--break", dest="fault", choices=["no_dr", "wrong_golden_angle"], default=None)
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

    prov, noise_scale = None, 1.0
    from _real_audio import maybe_load_real_wav  # type: ignore
    loaded = maybe_load_real_wav(args.real_wav, target_len=1600, channel=0)
    if loaded is not None:
        _, wav, prov = loaded
        noise_scale = float(np.clip(np.sqrt(np.mean(wav ** 2)) * 10.0, 0.5, 2.0))

    m = run_scene(remove_diag=(args.fault != "no_dr"), bad_angle=(args.fault == "wrong_golden_angle"), noise_scale=noise_scale)
    tag = args.fault or args.mode
    if args.en:
        print(f"=== Toy 13: 64-Mic Vogel Spiral & CLEAN-SC [{tag}] ===")
        if prov:
            print(f"Real WAV source: {prov} (noise_scale={noise_scale:.2f})")
        print(f"{'Metric':<26} | {'Value':>14}\n" + "-" * 44
              + f"\n{'Array PSF PSLR (dB)':<26} | {m['pslr_db']:>+14.2f}"
              + f"\n{'DAS Background Floor':<26} | {m['bg_floor']:>14.4f}"
              + f"\n{'Weak Source Contrast (dB)':<26} | {m['weak_das_db']:>+14.2f}"
              + f"\n{'CLEAN-SC Weak Power':<26} | {m['weak_clean_q']:>14.4f}"
              + f"\n{'CLEAN-SC Dynamic Range(dB)':<26} | {m['clean_dr_db']:>+14.2f}")
        print("Diagnosis: Keeping CSM diagonal raises self-noise carpet above weak source (-11 dB)."
              if args.fault == "no_dr" else
              "Diagnosis: 4-spoke periodic angle creates strong grating sidelobes, dropping PSLR sharply."
              if args.fault == "wrong_golden_angle" else
              "Takeaway: Golden angle cuts sidelobes, DR erases self-noise floor, CLEAN-SC peels the weak source.")
    else:
        print(f"=== Toy 13：64 麦 Vogel 黄金角螺旋阵与 CLEAN-SC [{tag}] ===")
        if prov:
            print(f"真实音频来源：{prov}（噪声缩放={noise_scale:.2f}）")
        print(f"{'指标':<22} | {'数值':>14}\n" + "-" * 40
              + f"\n{'阵列 PSF 峰旁瓣比 (dB)':<20} | {m['pslr_db']:>+14.2f}"
              + f"\n{'DAS 背景地毯功率':<20} | {m['bg_floor']:>14.4f}"
              + f"\n{'弱源峰底对比度 (dB)':<20} | {m['weak_das_db']:>+14.2f}"
              + f"\n{'CLEAN-SC 弱源估值':<20} | {m['weak_clean_q']:>14.4f}"
              + f"\n{'CLEAN-SC 动态范围 (dB)':<20} | {m['clean_dr_db']:>+14.2f}")
        print("故障诊断：保留 CSM 对角线使强自噪声垫高整张声图地毯，弱源被底噪淹没。"
              if args.fault == "no_dr" else
              "故障诊断：等步 4 辐条规则布阵产生严重周期旁瓣，PSLR 暴跌。"
              if args.fault == "wrong_golden_angle" else
              "物理结论：Vogel 黄金角压低旁瓣，CSM 去对角消除自噪声地毯，CLEAN-SC 剥离主瓣显影弱源。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
