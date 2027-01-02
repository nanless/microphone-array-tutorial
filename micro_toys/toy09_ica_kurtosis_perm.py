#!/usr/bin/env python3
"""Ch.08 Micro-Toy 09: ICA Max-Kurtosis Rotation (36.9 deg) and Cross-Band Permutation Alignment."""
from __future__ import annotations

import argparse
from pathlib import Path
import wave
import numpy as np


# === CORE ALGORITHM (student fill-in target: 15 lines) ===
def excess_kurtosis(z: np.ndarray) -> float:
    zc = (z - np.mean(z)) / (np.std(z) + 1e-12)
    return float(np.mean(zc**4) - 3.0)


def ica_kurtosis_scan(gaussian_source: bool = False) -> dict[str, float]:
    """Mix two sources by 36.87 deg (3-4-5 triangle); recover angle by maximizing kurtosis."""
    rng, n = np.random.default_rng(808), 4000
    s = rng.standard_normal((2, n)) if gaussian_source else rng.standard_normal((2, n)) * (rng.random((2, n)) < 0.12)
    s = (s - s.mean(axis=1, keepdims=True)) / s.std(axis=1, keepdims=True)
    theta_true, mix, angles = np.degrees(np.arctan2(3.0, 4.0)), np.array([[0.8, -0.6], [0.6, 0.8]]) @ s, np.linspace(0.0, 89.9, 900)
    scores = [abs(excess_kurtosis(u[0])) + abs(excess_kurtosis(u[1])) for u in (np.array([[np.cos(r), np.sin(r)], [-np.sin(r), np.cos(r)]]) @ mix for r in np.radians(angles))]
    best_deg = float(angles[int(np.argmax(scores))])
    return {"k_src": excess_kurtosis(s[0]), "k_mix": excess_kurtosis(mix[0]), "best_deg": best_deg, "ang_err": float(min(abs(best_deg - theta_true), abs((90.0 - best_deg) - theta_true)))}


def cross_band_perm_align(perm_swap: bool = False) -> dict[str, float]:
    """Align high-band speaker slots to low-band envelopes via correlation."""
    t = np.linspace(0, 4.0, 400)
    low_band = np.vstack([(np.sin(2 * np.pi * 1.1 * t) > 0.2).astype(float), (np.cos(2 * np.pi * 1.7 * t) > 0.3).astype(float)])
    high_raw = low_band[::-1].copy()
    corr_keep = np.corrcoef(low_band[0], high_raw[0])[0, 1] + np.corrcoef(low_band[1], high_raw[1])[0, 1]
    corr_flip = np.corrcoef(low_band[0], high_raw[1])[0, 1] + np.corrcoef(low_band[1], high_raw[0])[0, 1]
    aligned = high_raw if perm_swap else (high_raw[::-1] if corr_flip > corr_keep else high_raw)
    match_score = 0.5 * (np.corrcoef(low_band[0], aligned[0])[0, 1] + np.corrcoef(low_band[1], aligned[1])[0, 1])
    return {"aligned_corr": float(match_score), "swapped_correct": float(match_score > 0.9)}


def _read_wav(p: Path, max_s: float = 3.0) -> tuple[np.ndarray, int]:
    with wave.open(str(p), "rb") as wf:
        fs, ch, sw, nf = wf.getframerate(), wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
        raw = wf.readframes(min(nf, int(fs * max_s)))
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0 if sw == 2 else (np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2147483648.0 if sw == 4 else (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0)
    return (x.reshape(-1, ch)[:, 0] if ch > 1 else x), fs


def load_real_pair(real_wav: str | None) -> tuple[np.ndarray, int, str]:
    root = Path(__file__).resolve().parents[1]
    rel = lambda p: str(p.resolve().relative_to(root)) if p.resolve().is_relative_to(root) else str(p)
    if real_wav:
        p = Path(real_wav).expanduser()
        p = p if p.is_file() else root / real_wav
        if not p.is_file():
            raise FileNotFoundError(f"WAV not found: {real_wav}")
        x, fs = _read_wav(p, 5.0)
        return np.vstack([x[: len(x) // 2], x[len(x) // 2 : 2 * (len(x) // 2)]]), fs, f"{rel(p)} (split-2)"
    rs = root / "micro_toys" / "real_samples"
    wavs = sorted(rs.glob("*.wav")) if rs.is_dir() else []
    pair = [root / "assets/real_audio_clinic/audio/g07_sep_male_a.wav", root / "assets/real_audio_clinic/audio/g07_sep_female_b.wav"]
    if len(wavs) >= 2 or all(p.is_file() for p in pair):
        p1, p2 = (wavs[0], wavs[1]) if len(wavs) >= 2 else (pair[0], pair[1])
        x1, fs1 = _read_wav(p1, 2.5)
        x2, _ = _read_wav(p2, 2.5)
        n = min(len(x1), len(x2))
        return np.vstack([x1[:n], x2[:n]]), fs1, f"{rel(p1)} + {rel(p2)}"
    p1 = next((c for c in [*wavs, root / "assets/readme/cases/locata/before.wav"] if c.is_file()), Path())
    if not p1.is_file():
        raise FileNotFoundError("No real WAV found.")
    x, fs = _read_wav(p1, 5.0)
    return np.vstack([x[: len(x) // 2], x[len(x) // 2 : 2 * (len(x) // 2)]]), fs, f"{rel(p1)} (split-2)"


def run_real_ica(real_wav: str | None, fault: str | None) -> dict[str, float | str]:
    s, fs, src = load_real_pair(real_wav)
    if fault == "gaussian_source":
        S = np.fft.rfft(s, axis=1)
        s = np.fft.irfft(np.abs(S) * np.exp(1j * np.random.default_rng(809).uniform(0, 2 * np.pi, S.shape)), n=s.shape[1], axis=1)
    s = (s - s.mean(axis=1, keepdims=True)) / (s.std(axis=1, keepdims=True) + 1e-12)
    theta_true, mix, angles = np.degrees(np.arctan2(3.0, 4.0)), np.array([[0.8, -0.6], [0.6, 0.8]]) @ s, np.linspace(0.0, 89.9, 180)
    scores = [abs(excess_kurtosis(u[0])) + abs(excess_kurtosis(u[1])) for u in (np.array([[np.cos(r), np.sin(r)], [-np.sin(r), np.cos(r)]]) @ mix for r in np.radians(angles))]
    best_deg = float(angles[int(np.argmax(scores))])
    ang_err = float(min(abs(best_deg - theta_true), abs((90.0 - best_deg) - theta_true)))
    rad = np.radians(best_deg)
    u = np.array([[np.cos(rad), np.sin(rad)], [-np.sin(rad), np.cos(rad)]]) @ mix
    freqs, U = np.fft.rfftfreq(u.shape[1], 1.0 / fs), np.fft.rfft(u, axis=1)
    lo = np.fft.irfft(U * ((freqs >= 200) & (freqs <= 1200)), n=u.shape[1], axis=1)
    hi = np.fft.irfft(U * ((freqs >= 1500) & (freqs <= min(4000, fs * 0.45))), n=u.shape[1], axis=1)
    hop = max(int(0.04 * fs), 64)
    nb = u.shape[1] // hop
    env_lo = np.sqrt(np.mean(lo[:, : nb * hop].reshape(2, nb, hop) ** 2, axis=2))
    env_hi = np.sqrt(np.mean(hi[:, : nb * hop].reshape(2, nb, hop) ** 2, axis=2))[::-1]
    ck = np.corrcoef(env_lo[0], env_hi[0])[0, 1] + np.corrcoef(env_lo[1], env_hi[1])[0, 1]
    cf = np.corrcoef(env_lo[0], env_hi[1])[0, 1] + np.corrcoef(env_lo[1], env_hi[0])[0, 1]
    al = env_hi if fault == "perm_swap" else (env_hi[::-1] if cf > ck else env_hi)
    corr = float(0.5 * (np.corrcoef(env_lo[0], al[0])[0, 1] + np.corrcoef(env_lo[1], al[1])[0, 1]))
    sir_db = min(float(20 * np.log10(max(np.cos(np.radians(ang_err)), 1e-6) / max(np.sin(np.radians(ang_err)), 1e-6))), 40.0)
    return {"src": src, "fs": float(fs), "dur": s.shape[1] / fs, "k_src": excess_kurtosis(s[0]), "k_mix": excess_kurtosis(mix[0]), "best_deg": best_deg, "ang_err": ang_err, "sir_db": sir_db, "corr": corr}


def run_verify(en: bool) -> int:
    ok_ica, bad_ica = ica_kurtosis_scan(False), ica_kurtosis_scan(True)
    ok_p, bad_p = cross_band_perm_align(False), cross_band_perm_align(True)
    assert ok_ica["k_src"] > 10.0 and ok_ica["k_mix"] < 0.7 * ok_ica["k_src"]
    assert abs(ok_ica["best_deg"] - 36.87) < 1.0 and ok_ica["ang_err"] < 1.0
    assert abs(bad_ica["k_src"]) < 0.3 and abs(bad_ica["k_mix"]) < 0.3 and ok_p["aligned_corr"] > 0.99 and bad_p["aligned_corr"] < 0.2
    print("[PASS] toy09 ICA checks: kurtosis drop, 36.9 deg recovery, and cross-band envelope lock" if en else "[通过] toy09 ICA 全部物理断言通过：混合峰度暴跌、36.9° 精准还原、跨频包络锁定排列")
    return 0


def print_student(en: bool) -> int:
    print(("=== Toy 09 Student Exercise (Ch.08) ===\nTarget functions: excess_kurtosis, ica_kurtosis_scan & cross_band_perm_align [lines 12-37]\nTask: Rewrite excess kurtosis, 2x2 rotation angle search, and envelope-correlation permutation alignment.\nHints:\n  1. Standardized kurtosis is `np.mean(zc**4) - 3.0`; rotate `mix` by `[[cos, sin], [-sin, cos]]` to maximize `|k0|+|k1|`.\n  2. Compare `corr_keep` vs `corr_flip` between low/high envelopes and flip `high_raw[::-1]` when `corr_flip > corr_keep`.\nVerify: python micro_toys/toy09_ica_kurtosis_perm.py --verify --en") if en else ("=== Toy 09 动手挖空练习（第 8 章）===\n目标函数：excess_kurtosis、ica_kurtosis_scan 与 cross_band_perm_align（第 12-37 行）\n任务：清空核心计算块，亲手补全超额峰度、2x2 旋转最大峰度扫描与跨频包络排列对齐。\n提示：\n  1. 标准化超额峰度为 `np.mean(zc**4) - 3.0`；用旋转矩阵 `[[cos, sin], [-sin, cos]] @ mix` 最大化 `|k0|+|k1|` 还原 36.9°。\n  2. 比较高低频包络相关 `corr_keep` 与 `corr_flip`，当 `corr_flip > corr_keep` 时翻转高频通道 `high_raw[::-1]`。\n验收命令：python micro_toys/toy09_ica_kurtosis_perm.py --verify"))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch.08 Micro-Toy 09: ICA Kurtosis & Permutation Alignment")
    ap.add_argument("--mode", choices=["baseline", "real"], default="baseline")
    ap.add_argument("--real-wav", default=None, help="Path to a real PCM WAV clip")
    ap.add_argument("--break", dest="fault", choices=["perm_swap", "gaussian_source"], default=None)
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()
    if args.verify:
        return run_verify(args.en)
    if args.student:
        return print_student(args.en)
    if args.mode == "real" or args.real_wav:
        r = run_real_ica(args.real_wav, args.fault)
        tag = f"REAL:{args.fault}" if args.fault else "REAL"
        print((f"=== toy09 Real 2-Speaker ICA & Cross-Band Alignment [{tag}] ===\nSource: {r['src']} ({int(r['fs'])} Hz, {r['dur']:.2f} s)\nKurtosis: {r['k_src']:.2f} -> {r['k_mix']:.2f} | Angle: {r['best_deg']:.1f} deg (err={r['ang_err']:.2f}, SIR={r['sir_db']:.1f} dB) | Cross-band corr={r['corr']:+.3f}") if args.en else (f"=== toy09 真实双人混合语音 ICA 峰度与跨频对齐 [{tag}] ===\n音频溯源：{r['src']}（{int(r['fs'])} Hz，{r['dur']:.2f} s）\n峰度变化：{r['k_src']:.2f} -> {r['k_mix']:.2f} | 还原角：{r['best_deg']:.1f} 度（误差={r['ang_err']:.2f} 度，SIR={r['sir_db']:.1f} dB）| 跨频包络相关={r['corr']:+.3f}"))
        return 0
    ica, perm = ica_kurtosis_scan(args.fault == "gaussian_source"), cross_band_perm_align(args.fault == "perm_swap")
    if args.en:
        tag = f"BREAK:{args.fault}" if args.fault else "BASELINE"
        print(f"=== toy09 ICA Kurtosis & Permutation [{tag}] ===\n{'Stage':<24} | {'Measurements':<28} | {'Status'}\n" + "-" * 72)
        print(f"{'Kurtosis (src -> mix)':<24} | {ica['k_src']:>6.2f} -> {ica['k_mix']:<6.2f}             | drop={ica['k_src']-ica['k_mix']:+.2f}\n{'Angle scan (true 36.9)':<24} | best={ica['best_deg']:>5.1f} deg               | err={ica['ang_err']:.2f} deg\n{'Cross-band env lock':<24} | corr={perm['aligned_corr']:>+.3f}                  | lock={'OK' if perm['swapped_correct'] else 'BROKEN'}")
        print({"gaussian_source": "Diagnosis: Gaussian sources are rotation-invariant (kurtosis~0), making blind unmixing unidentifiable.", "perm_swap": "Diagnosis: Skipping envelope correlation stitches male lows with female highs (corr collapses)."}.get(args.fault, "Takeaway: Maximizing kurtosis recovers 36.9 deg unmixing, and envelope sync fixes cross-band permutation."))
    else:
        tag = f"故障注入:{args.fault}" if args.fault else "基线正常"
        print(f"=== toy09 ICA 峰度与跨频排列对齐 [{tag}] ===\n{'环节':<20} | {'关键数值':<28} | {'判定指标'}\n" + "-" * 70)
        print(f"{'峰度(原声->混合)':<20} | {ica['k_src']:>6.2f} -> {ica['k_mix']:<6.2f}             | 暴跌={ica['k_src']-ica['k_mix']:+.2f}\n{'旋转扫描(真值36.9度)':<20} | 还原={ica['best_deg']:>5.1f} 度                 | 误差={ica['ang_err']:.2f} 度\n{'跨频包络排列对齐':<20} | 相关={perm['aligned_corr']:>+.3f}                  | 状态={'对齐' if perm['swapped_correct'] else '错拼'}")
        print({"gaussian_source": "故障诊断：高斯分布旋转不变，源与混合峰度都贴近 0，ICA 失去可辨识性、无法锁定 36.9°。", "perm_swap": "故障诊断：未按跨频包络相关重排，男声低频与女声高频错拼，跨频一致性彻底崩塌。"}.get(args.fault, "核心结论：混合压低峰度，旋转找最大峰度精准还原 36.9°，跨频包络相关锁定男女声排列。"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
