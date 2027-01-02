#!/usr/bin/env python3
"""Ch.09 Micro-Toy 10: KF Trust Seesaw, Systematic Particle Resampling, and Circular Mean at +-179 deg."""
from __future__ import annotations

import argparse
from pathlib import Path
import wave
import numpy as np


# === CORE ALGORITHM (student fill-in target: 16 lines) ===
def kf_seesaw_demo() -> dict[str, tuple[float, float]]:
    """Kalman gain K = P/(P+R) balances prediction (10 deg) and measurement (14 deg)."""
    x_pred, P, z = 10.0, 1.0, 14.0
    return {name: (P / (P + R), x_pred + (P / (P + R)) * (z - x_pred)) for name, R in [("trust_sensor", 0.25), ("balanced", 1.0), ("trust_pred", 9.0)]}


def pf_tracking_demo(do_resample: bool = True) -> dict[str, float]:
    """1D moving-source particle filter: systematic comb resampling prevents weight collapse."""
    rng, N, steps = np.random.default_rng(909), 120, 30
    particles, weights = rng.normal(0.0, 3.0, size=N), np.full(N, 1.0 / N)
    true_x, errs, neffs = 0.0, [], []
    for _ in range(steps):
        true_x += 2.2
        z = true_x + rng.normal(0.0, 1.5)
        particles = particles + rng.normal(0.0, 2.5, size=N)
        log_w = np.log(weights + 1e-300) - 0.5 * ((z - particles) / 1.5) ** 2
        weights = np.exp(log_w - np.max(log_w))
        weights /= np.sum(weights)
        neff = 1.0 / float(np.sum(weights**2))
        neffs.append(neff)
        errs.append(float(np.sum(weights * particles) - true_x))
        if do_resample and neff < N * 0.5:
            particles = particles[np.clip(np.searchsorted(np.cumsum(weights), (rng.random() + np.arange(N)) / N), 0, N - 1)]
            weights.fill(1.0 / N)
    return {"rmse": float(np.sqrt(np.mean(np.square(errs)))), "final_neff": float(neffs[-1])}


def circular_mean_179(use_linear_mean: bool = False) -> dict[str, float]:
    """Mean of [+179, -179] deg: linear average gives 0 deg (180 deg error), atan2 gives 180 deg."""
    angles_deg = np.array([179.0, -179.0, 178.5, -178.5])
    rad = np.radians(angles_deg)
    est = float(np.mean(angles_deg)) if use_linear_mean else float(np.degrees(np.arctan2(np.mean(np.sin(rad)), np.mean(np.cos(rad)))) % 360.0)
    return {"est_deg": est, "err_deg": float(abs(((est - 180.0 + 180.0) % 360.0) - 180.0))}


def load_real_wav(real_wav: str | None, max_s: float = 2.4) -> tuple[np.ndarray, int, str]:
    root = Path(__file__).resolve().parents[1]
    if real_wav:
        p = Path(real_wav).expanduser()
        p = p if p.is_file() else root / real_wav
    else:
        rs = root / "micro_toys" / "real_samples"
        cands = ["assets/real_audio_clinic/audio/g08_single_mic_moving.wav", "assets/readme/cases/locata/before.wav"]
        p = next((c for c in [*(sorted(rs.glob("*.wav")) if rs.is_dir() else []), *(root / c for c in cands)] if c.is_file()), Path())
    if not p.is_file():
        raise FileNotFoundError(f"Real WAV not found: {real_wav or 'micro_toys/real_samples or repo assets'}")
    with wave.open(str(p), "rb") as wf:
        fs, ch, sw, nf = wf.getframerate(), wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
        raw = wf.readframes(min(nf, int(fs * max_s)))
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0 if sw == 2 else (np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2147483648.0 if sw == 4 else (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0)
    rel = str(p.resolve().relative_to(root)) if p.resolve().is_relative_to(root) else str(p)
    return (x.reshape(-1, ch)[:, 0] if ch > 1 else x), fs, rel


def run_real_tracking(real_wav: str | None, fault: str | None) -> dict[str, float | str]:
    s, fs, src = load_real_wav(real_wav)
    rng, steps, N = np.random.default_rng(910), 30, 120
    fl = max(len(s) // steps, 256)
    mic_xy = 0.05 * np.array([[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]])
    freqs = np.fft.rfftfreq(fl, 1.0 / fs)
    band = (freqs >= 300.0) & (freqs <= min(3500.0, fs * 0.45))
    grid = np.linspace(-180.0, 179.0, 180)
    tau_g = -(np.stack([np.cos(np.radians(grid)), np.sin(np.radians(grid))], axis=1) @ mic_xy.T) / 343.0
    wrap = lambda a: ((a + 180.0) % 360.0) - 180.0
    true_deg = wrap(np.linspace(152.0, 208.0, steps))
    parts, w = wrap(true_deg[0] + rng.normal(0.0, 5.0, size=N)), np.full(N, 1.0 / N)
    raw_errs, pf_errs, neff = [], [], float(N)
    for t in range(steps):
        S = np.fft.rfft(s[t * fl : (t + 1) * fl] * np.hanning(fl))
        tau_t = -(mic_xy @ np.array([np.cos(np.radians(true_deg[t])), np.sin(np.radians(true_deg[t]))])) / 343.0
        X = S[None, :] * np.exp(-1j * 2 * np.pi * tau_t[:, None] * freqs[None, :])
        X += (rng.normal(0, 1, X.shape) + 1j * rng.normal(0, 1, X.shape)) * (0.18 * np.sqrt(np.mean(np.abs(S[band]) ** 2) + 1e-12))
        Xb = X[:, band] / (np.abs(X[:, band]) + 1e-9)
        z = float(grid[int(np.argmax(np.abs(np.einsum("mf,gmf->gf", Xb, np.exp(1j * 2 * np.pi * tau_g[:, :, None] * freqs[band][None, None, :]))).sum(axis=1)))])
        raw_errs.append(float(wrap(z - true_deg[t])))
        parts = wrap(parts + rng.normal(1.8, 3.5, size=N))
        lw = np.log(w + 1e-300) - 0.5 * (wrap(z - parts) / 6.0) ** 2
        w = np.exp(lw - np.max(lw))
        w /= np.sum(w)
        neff = 1.0 / float(np.sum(w**2))
        est = float(np.sum(w * parts)) if fault == "linear_mean_179" else float(np.degrees(np.arctan2(np.sum(w * np.sin(np.radians(parts))), np.sum(w * np.cos(np.radians(parts))))))
        pf_errs.append(float(wrap(est - true_deg[t])))
        if fault != "no_resample" and neff < N * 0.5:
            parts = parts[np.clip(np.searchsorted(np.cumsum(w), (rng.random() + np.arange(N)) / N), 0, N - 1)]
            w.fill(1.0 / N)
    return {"src": src, "fs": float(fs), "dur": steps * fl / fs, "raw_rmse": float(np.sqrt(np.mean(np.square(raw_errs)))), "pf_rmse": float(np.sqrt(np.mean(np.square(pf_errs)))), "wrap_err": float(np.mean(np.abs(pf_errs[12:18]))), "neff": neff}


def run_verify(en: bool) -> int:
    kf = kf_seesaw_demo()
    ok_pf, bad_pf = pf_tracking_demo(True), pf_tracking_demo(False)
    ok_c, bad_c = circular_mean_179(False), circular_mean_179(True)
    assert abs(kf["trust_sensor"][0] - 0.8) < 1e-12 and abs(kf["trust_pred"][0] - 0.1) < 1e-12
    assert ok_pf["rmse"] < 2.5 and bad_pf["rmse"] > 10.0 and bad_pf["final_neff"] < 1.5
    assert ok_c["err_deg"] < 1e-9 and abs(bad_c["est_deg"]) < 1e-9 and abs(bad_c["err_deg"] - 180.0) < 1e-9
    print("[PASS] toy10 tracking checks: KF K=0.80/0.10, PF comb resample, and atan2=180 vs linear=0" if en else "[通过] toy10 追踪全部物理断言通过：KF 跷跷板 K=0.80/0.10、梳子重采样防退化、圆周平均 180° vs 算术平均 0°")
    return 0


def print_student(en: bool) -> int:
    print(("=== Toy 10 Student Exercise (Ch.09) ===\nTarget functions: kf_seesaw_demo, pf_tracking_demo & circular_mean_179 [lines 12-44]\nTask: Implement Kalman gain K=P/(P+R), systematic comb resampling, and atan2 circular mean.\nHints:\n  1. Update state via `K = P / (P + R)` and `x_post = x_pred + K * (z - x_pred)`.\n  2. Resample when `neff = 1 / sum(weights**2) < N*0.5` using `np.searchsorted(np.cumsum(weights), (u0 + arange(N))/N)`.\n  3. Average angles on S^1 via `np.degrees(np.arctan2(np.mean(np.sin(rad)), np.mean(np.cos(rad))))`.\nVerify: python micro_toys/toy10_kf_pf_circular.py --verify --en") if en else ("=== Toy 10 动手挖空练习（第 9 章）===\n目标函数：kf_seesaw_demo、pf_tracking_demo 与 circular_mean_179（第 12-44 行）\n任务：清空核心语句，亲手补全卡尔曼增益、粒子系统重采样与单位圆均值计算。\n提示：\n  1. 卡尔曼增益与更新：`K = P / (P + R)`、`x_post = x_pred + K * (z - x_pred)`。\n  2. 当有效粒子数 `neff < N*0.5` 时，用等距梳子 `np.searchsorted(np.cumsum(weights), (u0 + arange(N))/N)` 重采样。\n  3. 用 `np.degrees(np.arctan2(np.mean(np.sin(rad)), np.mean(np.cos(rad))))` 计算 +-179° 的圆周均值（180°）。\n验收命令：python micro_toys/toy10_kf_pf_circular.py --verify"))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch.09 Micro-Toy 10: KF Seesaw, PF Resampling & Circular Mean")
    ap.add_argument("--mode", choices=["baseline", "real"], default="baseline")
    ap.add_argument("--real-wav", default=None, help="Path to a real PCM WAV clip")
    ap.add_argument("--break", dest="fault", choices=["linear_mean_179", "no_resample"], default=None)
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()
    if args.verify:
        return run_verify(args.en)
    if args.student:
        return print_student(args.en)
    if args.mode == "real" or args.real_wav:
        r = run_real_tracking(args.real_wav, args.fault)
        tag = f"REAL:{args.fault}" if args.fault else "REAL"
        print((f"=== toy10 Real Moving-Speech Circular Tracking [{tag}] ===\nSource: {r['src']} ({int(r['fs'])} Hz, {r['dur']:.2f} s, 152 -> +-180 -> -152 deg)\nRaw SRP-PHAT RMSE: {r['raw_rmse']:.2f} deg | PF RMSE: {r['pf_rmse']:.2f} deg | +-179 wrap err: {r['wrap_err']:.2f} deg | final N_eff: {r['neff']:.1f}") if args.en else (f"=== toy10 真实移动人声圆周轨迹追踪 [{tag}] ===\n音频溯源：{r['src']}（{int(r['fs'])} Hz，{r['dur']:.2f} s，轨迹 152 -> +-180 -> -152 度）\n原始 SRP-PHAT RMSE：{r['raw_rmse']:.2f} 度 | PF 追踪 RMSE：{r['pf_rmse']:.2f} 度 | +-179度跨界误差：{r['wrap_err']:.2f} 度 | 末步 N_eff：{r['neff']:.1f}"))
        return 0
    kf, pf, cm = kf_seesaw_demo(), pf_tracking_demo(args.fault != "no_resample"), circular_mean_179(args.fault == "linear_mean_179")
    if args.en:
        tag = f"BREAK:{args.fault}" if args.fault else "BASELINE"
        print(f"=== toy10 KF / PF / Circular Mean [{tag}] ===\n{'Module':<24} | {'Key Numbers':<28} | {'Metric'}\n" + "-" * 72)
        print(f"{'KF seesaw (10 -> 14)':<24} | K=0.80->{kf['trust_sensor'][1]:.1f}, K=0.10->{kf['trust_pred'][1]:.1f}   | P/(P+R)\n{'PF 30-step track':<24} | final N_eff={pf['final_neff']:<6.1f} (N=120)    | RMSE={pf['rmse']:.2f} deg\n{'Mean of +-179 deg':<24} | est={cm['est_deg']:>6.1f} deg (true 180)   | err={cm['err_deg']:.1f} deg")
        print({"linear_mean_179": "Diagnosis: Arithmetic mean of +179 and -179 deg outputs 0.0 deg -- pointing 180 deg backwards!", "no_resample": "Diagnosis: Without comb resampling, weights collapse onto ~1 stale particle (N_eff~1), blowing up RMSE."}.get(args.fault, "Takeaway: KF weights trust by variance, comb resampling prevents PF collapse, and atan2 fixes +-179 deg."))
    else:
        tag = f"故障注入:{args.fault}" if args.fault else "基线正常"
        print(f"=== toy10 声源追踪三大直觉 [{tag}] ===\n{'模块':<20} | {'关键数值':<28} | {'物理指标'}\n" + "-" * 70)
        print(f"{'KF信任跷跷板':<20} | K=0.80->{kf['trust_sensor'][1]:.1f}度 K=0.10->{kf['trust_pred'][1]:.1f}度 | K=P/(P+R)\n{'粒子滤波30步追踪':<20} | 末步 N_eff={pf['final_neff']:<5.1f} (总N=120)  | RMSE={pf['rmse']:.2f} 度\n{'+-179度均值估计':<20} | 估计={cm['est_deg']:>5.1f}度 (真值180度)   | 误差={cm['err_deg']:.1f} 度")
        print({"linear_mean_179": "故障诊断：算术平均把 +179° 与 -179° 算成 0.0°，正后方声源被硬生生指到正前方（误差 180°）！", "no_resample": "故障诊断：关闭等距梳子重采样后权重坍缩到 1 个过期粒子（N_eff~1），追踪误差暴涨。"}.get(args.fault, "核心结论：KF 按方差分配信任，梳子重采样保住粒子多样性，atan2 圆周平均一秒修正 +-179°。"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
