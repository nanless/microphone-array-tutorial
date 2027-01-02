#!/usr/bin/env python3
"""Ch.07 Micro-Toy 08: WPE IRLS Variance Weighting (5.25 -> 0.50) and Guard Delay Delta."""
from __future__ import annotations

import argparse
from pathlib import Path
import wave
import numpy as np


# === CORE ALGORITHM (student fill-in target: 16 lines) ===
def wpe_irls_toy(use_weighting: bool = True, n_iter: int = 5) -> dict[str, float]:
    """Two-frame toy (vowel s=9.5 vs tail s=0.0, true g=0.5): OLS=5.25 vs IRLS=0.50."""
    u, s_true, g_true = np.array([1.0, 1.0]), np.array([9.5, 0.0]), 0.5
    y = s_true + g_true * u
    if not use_weighting:
        g_hat = float(np.dot(u, y) / np.dot(u, u))
    else:
        lam, g_hat = y**2, 0.0
        for _ in range(n_iter):
            w = 1.0 / np.maximum(lam, 1e-6)
            g_hat = float(np.sum(w * u * y) / np.sum(w * u * u))
            lam = (y - g_hat * u) ** 2
    s_hat = y - g_hat * u
    return {"g_hat": g_hat, "vowel_est": float(s_hat[0]), "vowel_err": float(abs(s_hat[0] - s_true[0])), "tail_est": float(s_hat[1])}


def guard_delay_vowel_test(delta: int = 4) -> dict[str, float]:
    """Steady vowel + late reverb at lag 4: delta=1 eats the vowel; delta=4 preserves it."""
    s = np.concatenate([np.ones(12), np.zeros(12)])
    y = np.zeros_like(s)
    for n in range(len(s)):
        y[n] = s[n] + (0.5 * y[n - 4] if n >= 4 else 0.0)
    idx = np.arange(delta, len(y))
    u, target = y[idx - delta], y[idx]
    lam, g_hat = np.maximum(target**2, 1e-6), 0.0
    for _ in range(5):
        w = 1.0 / np.maximum(lam, 1e-6)
        g_hat = float(np.sum(w * u * target) / np.sum(w * u * u))
        lam = (target - g_hat * u) ** 2
    out = y.copy()
    out[idx] = target - g_hat * u
    vowel_retain_db = 10 * np.log10(np.mean(out[4:12] ** 2) / np.mean(s[4:12] ** 2) + 1e-12)
    tail_supp_db = 10 * np.log10((np.mean(y[12:] ** 2) + 1e-12) / (np.mean(out[12:] ** 2) + 1e-12))
    return {"delta": float(delta), "g_hat": g_hat, "vowel_retain_db": float(vowel_retain_db), "tail_supp_db": float(tail_supp_db)}


def load_real_wav(real_wav: str | None, max_s: float = 3.0) -> tuple[np.ndarray, int, str]:
    root = Path(__file__).resolve().parents[1]
    if real_wav:
        p = Path(real_wav).expanduser()
        p = p if p.is_file() else root / real_wav
        if not p.is_file():
            raise FileNotFoundError(f"WAV not found: {real_wav}")
    else:
        rs = root / "micro_toys" / "real_samples"
        cands = ["assets/real_audio_clinic/audio/g06_reverb_1mic.wav", "assets/real_audio_clinic/audio/g06_dry_ref.wav", "assets/readme/cases/locata/before.wav"]
        p = next((c for c in [*(sorted(rs.glob("*.wav")) if rs.is_dir() else []), *(root / c for c in cands)] if c.is_file()), None)
        if p is None:
            raise FileNotFoundError("No real WAV found in micro_toys/real_samples/ or repo assets.")
    with wave.open(str(p), "rb") as wf:
        fs, ch, sw, nf = wf.getframerate(), wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
        raw = wf.readframes(min(nf, int(fs * max_s)))
    if sw == 2:
        x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    elif sw == 4:
        x = np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2147483648.0
    else:
        x = (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
    x = x.reshape(-1, ch)[:, 0] if ch > 1 else x
    rel = str(p.resolve().relative_to(root)) if p.resolve().is_relative_to(root) else str(p)
    return x, fs, rel


def run_real_wpe(real_wav: str | None, fault: str | None) -> dict[str, float | str]:
    y, fs, src = load_real_wav(real_wav)
    N, H, K = 256, 64, 6
    delta = 1 if fault == "delta1" else 3
    use_w = fault != "no_weighting"
    win = np.hanning(N)
    n_f = (len(y) - N) // H + 1
    frames = np.lib.stride_tricks.as_strided(y, shape=(n_f, N), strides=(y.strides[0] * H, y.strides[0]))
    Y = np.fft.rfft(frames * win, axis=1).T
    off = delta + K - 1
    Y_t = Y[:, off:]
    U = np.stack([Y[:, off - delta - k : Y.shape[1] - delta - k] for k in range(K)], axis=-1)
    lam = np.maximum(np.abs(Y_t) ** 2, 1e-6)
    eye = 1e-4 * np.eye(K)[None, :, :]
    E = Y_t
    for _ in range(4 if use_w else 1):
        inv_l = (1.0 / np.maximum(lam, 1e-6)) if use_w else np.ones_like(lam)
        R = np.einsum("ft,ftk,ftj->fkj", inv_l, U.conj(), U) + eye
        p = np.einsum("ft,ftk,ft->fk", inv_l, U.conj(), Y_t)
        G = np.linalg.solve(R, p[..., None])[..., 0]
        E = Y_t - np.einsum("ftk,fk->ft", U, G)
        lam = np.abs(E) ** 2
    p_in, p_out = np.mean(np.abs(Y_t) ** 2, axis=0), np.mean(np.abs(E) ** 2, axis=0)
    hi = p_in >= np.quantile(p_in, 0.70)
    lo = (p_in >= np.quantile(p_in, 0.20)) & (p_in <= np.quantile(p_in, 0.55))
    vowel_db = float(10 * np.log10((np.sum(p_out[hi]) + 1e-12) / (np.sum(p_in[hi]) + 1e-12)))
    tail_supp_db = float(10 * np.log10((np.sum(p_in[lo]) + 1e-12) / (np.sum(p_out[lo]) + 1e-12)))
    k_in = float(np.mean((p_in / (np.mean(p_in) + 1e-12)) ** 2))
    k_out = float(np.mean((p_out / (np.mean(p_out) + 1e-12)) ** 2))
    return {"src": src, "fs": float(fs), "dur": len(y) / fs, "delta": float(delta), "vowel_db": vowel_db, "tail_supp_db": tail_supp_db, "sharp_ratio": k_out / max(k_in, 1e-9)}


def run_verify(en: bool) -> int:
    ok_w, bad_w = wpe_irls_toy(True), wpe_irls_toy(False)
    ok_d, bad_d = guard_delay_vowel_test(4), guard_delay_vowel_test(1)
    assert abs(bad_w["g_hat"] - 5.25) < 1e-9 and abs(ok_w["g_hat"] - 0.5) < 1e-3
    assert ok_w["vowel_err"] < 1e-2 and bad_w["vowel_err"] > 4.5
    assert ok_d["vowel_retain_db"] > -1.0 and ok_d["tail_supp_db"] > 40.0 and bad_d["vowel_retain_db"] < -10.0
    print("[PASS] toy08 WPE checks: OLS=5.25 vs IRLS=0.50, delta=4 preserves vowel vs delta=1 eats vowel" if en else "[通过] toy08 WPE 全部物理断言通过：无权重 OLS=5.25 vs IRLS=0.50，delta=4 保留元音 vs delta=1 吞噬元音")
    return 0


def print_student(en: bool) -> int:
    print(("=== Toy 08 Student Exercise (Ch.07) ===\nTarget functions: wpe_irls_toy & guard_delay_vowel_test [lines 12-45]\nTask: Clear the IRLS loop and guard-delay slice, then rewrite variance-weighted WPE estimation.\nHints:\n  1. Iterate `w = 1.0 / np.maximum(lam, 1e-6)`, `g_hat = sum(w*u*y) / sum(w*u*u)`, `lam = (y - g_hat*u)**2`.\n  2. Predict from `u = y[idx - delta]` with guard delay `delta = 4` so adjacent vowel frames stay untouched.\nVerify: python micro_toys/toy08_wpe_irls_guard.py --verify --en") if en else ("=== Toy 08 动手挖空练习（第 7 章）===\n目标函数：wpe_irls_toy 与 guard_delay_vowel_test（第 12-45 行）\n任务：清空核心迭代与延迟切片，亲手补全 WPE 方差加权 IRLS 与保护延迟预测代码。\n提示：\n  1. IRLS 交替更新 `w = 1.0 / np.maximum(lam, 1e-6)`、`g_hat = sum(w*u*y) / sum(w*u*u)` 与 `lam = (y - g_hat*u)**2`。\n  2. 历史参考帧取 `u = y[idx - delta]`，保护延迟 `delta = 4` 跳过相邻强相关元音帧防吞噬直达声。\n验收命令：python micro_toys/toy08_wpe_irls_guard.py --verify"))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch.07 Micro-Toy 08: WPE IRLS and Guard Delay")
    ap.add_argument("--mode", choices=["baseline", "real"], default="baseline")
    ap.add_argument("--real-wav", default=None, help="Path to a real PCM WAV clip")
    ap.add_argument("--break", dest="fault", choices=["delta1", "no_weighting"], default=None)
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()
    if args.verify:
        return run_verify(args.en)
    if args.student:
        return print_student(args.en)
    if args.mode == "real" or args.real_wav:
        r = run_real_wpe(args.real_wav, args.fault)
        tag = f"REAL:{args.fault}" if args.fault else "REAL"
        if args.en:
            print(f"=== toy08 Real-Reverb Speech WPE IRLS [{tag}] ===\nSource: {r['src']} ({int(r['fs'])} Hz, {r['dur']:.2f} s, Delta={int(r['delta'])})\nTail suppression: {r['tail_supp_db']:+.2f} dB | Active vowel gain: {r['vowel_db']:+.2f} dB | Envelope sharpness: {r['sharp_ratio']:.2f}x")
        else:
            print(f"=== toy08 真实混响语音 WPE IRLS 去混响 [{tag}] ===\n音频溯源：{r['src']}（{int(r['fs'])} Hz，{r['dur']:.2f} s，保护延迟 Delta={int(r['delta'])}）\n混响尾音压制：{r['tail_supp_db']:+.2f} dB | 活跃元音保留：{r['vowel_db']:+.2f} dB | 包络锐度倍率：{r['sharp_ratio']:.2f}x")
        return 0
    irls, gd = wpe_irls_toy(args.fault != "no_weighting"), guard_delay_vowel_test(1 if args.fault == "delta1" else 4)
    if args.en:
        tag = f"BREAK:{args.fault}" if args.fault else "BASELINE"
        print(f"=== toy08 WPE IRLS & Guard Delay [{tag}] ===\n{'Experiment':<24} | {'Estimate':<24} | {'Outcome'}\n" + "-" * 72)
        print(f"{'2-frame g_true=0.50':<24} | g_hat={irls['g_hat']:<6.2f} vowel={irls['vowel_est']:<5.2f} | vowel_err={irls['vowel_err']:.2f}\n{'Vowel guard (Delta=' + str(int(gd['delta'])) + ')':<24} | g_hat={gd['g_hat']:<6.2f} tail={gd['tail_supp_db']:>5.1f}dB | vowel_gain={gd['vowel_retain_db']:+.1f} dB")
        print({"no_weighting": "Diagnosis: Unweighted OLS fits the loud vowel frame, inflating g_hat to 5.25 and destroying the vowel.", "delta1": "Diagnosis: Delta=1 lets the predictor match adjacent vowel frames (g_hat~1.0), eating direct speech."}.get(args.fault, "Takeaway: IRLS variance weighting nails g=0.50 while guard delay Delta=4 wipes reverb tail without eating vowels."))
    else:
        tag = f"故障注入:{args.fault}" if args.fault else "基线正常"
        print(f"=== toy08 WPE 加权预测与保护延迟 [{tag}] ===\n{'实验项':<20} | {'核心估计值':<26} | {'物理后果'}\n" + "-" * 70)
        print(f"{'双帧真值g=0.50':<20} | 估g={irls['g_hat']:<5.2f} 元音={irls['vowel_est']:<5.2f}    | 元音误差={irls['vowel_err']:.2f}\n{'元音保护(Delta=' + str(int(gd['delta'])) + ')':<20} | 估g={gd['g_hat']:<5.2f} 尾音压={gd['tail_supp_db']:>4.1f}dB | 元音保留={gd['vowel_retain_db']:+.1f} dB")
        print({"no_weighting": "故障诊断：无权重 OLS 被强元音帧绑架，把真实衰减 0.50 爆估成 5.25，直接毁掉元音直达声。", "delta1": "故障诊断：保护延迟 Delta=1 过小，预测器把相邻强相关元音帧当混响一并减去，元音能量塌陷。"}.get(args.fault, "核心结论：WPE 用 5 轮 IRLS 方差加权精准还原 g=0.50，并用保护延迟 Delta=4 保住元音、净除尾音。"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
