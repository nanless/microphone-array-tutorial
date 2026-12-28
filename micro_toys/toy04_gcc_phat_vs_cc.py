#!/usr/bin/env python3
"""Toy 04 (Ch.04): GCC-PHAT sharp needle vs plain CC wide loaf and noisy deadband failure."""
from __future__ import annotations

import argparse
import sys
import numpy as np

FS = 16000
N_SAMPLES = 4096
TRUE_LAG = 3  # +3 samples (+0.1875 ms)
MAX_LAG = 25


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


def make_scene(deadband: bool = False, seed: int = 2026) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    freqs = np.fft.rfftfreq(N_SAMPLES, 1.0 / FS)
    white = rng.standard_normal(N_SAMPLES)
    if deadband:
        # Speech energy lives only in 300-800 Hz (6.25% of Nyquist); rest is pure noise deadband.
        H = ((freqs >= 300.0) & (freqs <= 800.0)).astype(float)
        s = np.fft.irfft(np.fft.rfft(white) * H, n=N_SAMPLES)
        s /= np.std(s)
        x1 = np.roll(s, TRUE_LAG) + 2.5 * rng.standard_normal(N_SAMPLES)
        x2 = s + 2.5 * rng.standard_normal(N_SAMPLES)
    else:
        # Low-frequency dominated speech spectrum + weak early reflection at lag + 5.
        H = 1.0 / (1.0 + (freqs / 200.0) ** 2)
        H[0] = 0.0
        s = np.fft.irfft(np.fft.rfft(white) * H, n=N_SAMPLES)
        s /= np.std(s)
        x1 = np.roll(s, TRUE_LAG) + 0.55 * np.roll(s, TRUE_LAG + 5) + 0.01 * rng.standard_normal(N_SAMPLES)
        x2 = s + 0.01 * rng.standard_normal(N_SAMPLES)
    return x1, x2


def analyze(lags: np.ndarray, vals: np.ndarray) -> dict[str, float]:
    idx = int(np.argmax(vals))
    left = right = idx
    while left > 0 and vals[left - 1] >= 0.5: left -= 1
    while right < len(vals) - 1 and vals[right + 1] >= 0.5: right += 1
    psr = float(vals[idx] / (np.median(np.abs(vals)) + 1e-12))
    return {"est_lag": int(lags[idx]), "err": abs(int(lags[idx]) - TRUE_LAG), "fwhm": int(right - left + 1), "psr": psr}


def run_verify(en: bool) -> int:
    x1, x2 = make_scene(deadband=False)
    phat = analyze(*gcc_tdoa(x1, x2, use_phat=True))
    cc = analyze(*gcc_tdoa(x1, x2, use_phat=False))
    x1d, x2d = make_scene(deadband=True)
    db_full = analyze(*gcc_tdoa(x1d, x2d, use_phat=True))
    db_band = analyze(*gcc_tdoa(x1d, x2d, use_phat=True, band_hz=(300.0, 800.0)))

    assert phat["est_lag"] == TRUE_LAG and phat["fwhm"] <= 2, f"Baseline PHAT failed: {phat}"
    assert cc["fwhm"] >= 15 and cc["err"] >= 1, f"Plain CC should form wide biased loaf: {cc}"
    assert db_full["err"] >= 2 and db_band["est_lag"] == TRUE_LAG, f"Deadband contrast failed: {db_full} vs {db_band}"
    print("[PASS] Toy 04 verified: PHAT needle (FWHM=1), plain CC wide loaf, deadband blowup rescued by band mask."
          if en else "[通过] Toy 04 验收通过：PHAT 细针（FWHM=1）、普通 CC 宽馒头拖偏、死频段放大反例及带通救场均成立。")
    return 0


def print_student(en: bool) -> None:
    if en:
        print("=== Toy 04 Student Exercise (Ch.04) ===\n"
              "Target function: gcc_tdoa(x1, x2, use_phat=True, band_hz=None) [lines 16-28]\n"
              "Task: Compute cross-spectrum X1 * conj(X2), apply PHAT whitening G / max(|G|, 1e-12), and irfft.\n"
              "Hints:\n"
              "  1. Zero-pad to `nfft = 2 * len(x1)` to prevent circular wrap-around.\n"
              "  2. Negative lags sit at the tail of `irfft`, accessed via `cc[k % nfft]`.\n"
              "Verify: python micro_toys/toy04_gcc_phat_vs_cc.py --verify --en")
    else:
        print("=== Toy 04 动手挖空练习（第 4 章）===\n"
              "目标函数：gcc_tdoa(x1, x2, use_phat=True, band_hz=None)（第 16-28 行）\n"
              "任务：补全互谱 X1 * conj(X2)、PHAT 幅度白化 G / max(|G|, 1e-12) 与逆变换取滞后代码。\n"
              "提示：\n"
              "  1. 补零长度取 `nfft = 2 * len(x1)` 防止循环卷绕。\n"
              "  2. 负滞后位于 `irfft` 尾部，可用 `cc[k % nfft]` 取出 [-MAX_LAG, +MAX_LAG]。\n"
              "验收命令：python micro_toys/toy04_gcc_phat_vs_cc.py --verify")


def main() -> int:
    parser = argparse.ArgumentParser(description="Toy 04: GCC-PHAT vs plain CC and noisy deadband.")
    parser.add_argument("--mode", default="baseline", choices=["baseline"])
    parser.add_argument("--break", dest="fault", choices=["no_phat", "noisy_deadband"], default=None)
    parser.add_argument("--student", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--en", action="store_true")
    args = parser.parse_args()

    if args.student:
        print_student(args.en); return 0
    if args.verify:
        return run_verify(args.en)

    x1, x2 = make_scene(deadband=(args.fault == "noisy_deadband"))
    if args.fault == "noisy_deadband":
        rows = [
            ("Full-band PHAT" if args.en else "全带 PHAT（含 94% 死频段）", analyze(*gcc_tdoa(x1, x2, use_phat=True))),
            ("Band-masked PHAT" if args.en else "带通掩码 PHAT (300-800 Hz)", analyze(*gcc_tdoa(x1, x2, use_phat=True, band_hz=(300.0, 800.0)))),
        ]
    elif args.fault == "no_phat":
        rows = [
            ("Plain CC (no PHAT)" if args.en else "普通互相关 CC（无白化）", analyze(*gcc_tdoa(x1, x2, use_phat=False))),
            ("GCC-PHAT (ref)" if args.en else "GCC-PHAT（对照）", analyze(*gcc_tdoa(x1, x2, use_phat=True))),
        ]
    else:
        rows = [
            ("GCC-PHAT (baseline)" if args.en else "GCC-PHAT（基线）", analyze(*gcc_tdoa(x1, x2, use_phat=True))),
            ("Plain CC (contrast)" if args.en else "普通互相关 CC（对比）", analyze(*gcc_tdoa(x1, x2, use_phat=False))),
        ]

    tag = args.fault or args.mode
    if args.en:
        print(f"=== Toy 04: GCC-PHAT vs Plain CC [{tag}] (True Lag = {TRUE_LAG:+d} samples) ===")
        print(f"{'Method':<22} | {'Est Lag':>8} | {'Error':>6} | {'FWHM':>6} | {'Peak/Med':>9}")
        print("-" * 62)
        for name, r in rows:
            print(f"{name:<22} | {r['est_lag']:>+8d} | {r['err']:>6d} | {r['fwhm']:>6d} | {r['psr']:>9.1f}")
        if args.fault == "no_phat":
            print("Diagnosis: Low-frequency speech energy bloats plain CC into a wide loaf (FWHM>30) dragged off-peak by reflection.")
        elif args.fault == "noisy_deadband":
            print("Diagnosis: Full-band PHAT boosts 94% pure-noise deadband to unit magnitude, burying speech; band-masking restores +3.")
        else:
            print("Takeaway: PHAT whitening turns a wide low-frequency loaf into a 1-sample sharp needle locking onto +3.")
    else:
        print(f"=== Toy 04：GCC-PHAT 细针与普通 CC 宽馒头 [{tag}]（真实时延 = {TRUE_LAG:+d} 点）===")
        print(f"{'方法':<26} | {'估计滞后':>8} | {'误差':>6} | {'半高宽':>6} | {'峰噪比':>8}")
        print("-" * 68)
        for name, r in rows:
            print(f"{name:<24} | {r['est_lag']:>+8d} | {r['err']:>6d} | {r['fwhm']:>6d} | {r['psr']:>8.1f}")
        if args.fault == "no_phat":
            print("故障诊断：去掉 PHAT 白化后，低频能量把相关峰撑成宽馒头（半高宽超 30 点），被早期反射拖偏真峰。")
        elif args.fault == "noisy_deadband":
            print("故障诊断：全带 PHAT 把占带宽 94% 的纯噪死频段强行拉成单位幅值，淹没语音；加带通掩码后立即锁回 +3 点。")
        else:
            print("物理结论：PHAT 白化将低频宽馒头压成 1 点宽细针，峰噪比超 40 倍，精准命中 +3 点。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
