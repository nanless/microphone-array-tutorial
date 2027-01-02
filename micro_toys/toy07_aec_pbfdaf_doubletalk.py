#!/usr/bin/env python3
"""Ch.06 Micro-Toy 07: AEC Phase Mismatch (+3 dB), 4-pt FFT Overlap-Save, and NLMS Double-Talk."""
from __future__ import annotations

import argparse
from pathlib import Path
import wave
import numpy as np


def direct_sub_90deg() -> tuple[float, float]:
    """Echo delayed by 90 deg: raw subtraction doubles power (+3.01 dB)."""
    n = np.arange(64)
    x, d = np.cos(2 * np.pi * n / 16), np.sin(2 * np.pi * n / 16)
    return float(10 * np.log10(np.mean((d - x) ** 2) / np.mean(d**2))), float(np.mean((d - d) ** 2))


# === CORE ALGORITHM (student fill-in target: 16 lines) ===
def pbfdaf_block_demo(keep_first_half: bool = False) -> dict[str, np.ndarray | float]:
    """4-pt FFT circular conv of [1,2,3,4] * [1,2,0,0]: tail [7.0,10.0] matches Ex. 6-2 & Fig. 202."""
    x_buf, h_pad = np.array([1.0, 2.0, 3.0, 4.0]), np.array([1.0, 2.0, 0.0, 0.0])
    y_true = np.array([1.0 * 3 + 2.0 * 2, 1.0 * 4 + 2.0 * 3])
    y_circ = np.fft.irfft(np.fft.rfft(x_buf) * np.fft.rfft(h_pad), n=4)
    y_out = y_circ[:2] if keep_first_half else y_circ[2:]
    return {"y_true": y_true, "y_circ": y_circ, "y_out": y_out, "rmse": float(np.sqrt(np.mean((y_out - y_true) ** 2)))}


def nlms_doubletalk_step(use_dtd: bool = True) -> dict[str, float]:
    """Single double-talk step: without DTD, NLMS kicks weight from 0.5 to 5.5."""
    w_true, w, x_dt, s_near, mu = 0.5, 0.5, 1.0, 5.0, 1.0
    mic = w_true * x_dt + s_near
    err = mic - w * x_dt
    dtd_hit = abs(mic) > 2.0 * abs(w * x_dt)
    if not (use_dtd and dtd_hit):
        w = w + mu * err * x_dt / (x_dt**2)
    next_echo_err = abs((w_true - w) * 1.0)
    return {"w_before": 0.5, "w_after": float(w), "next_err": float(next_echo_err), "erle_db": float(20 * np.log10(abs(w_true) / max(next_echo_err, 1e-6)))}


def load_real_wav(real_wav: str | None, max_s: float = 3.0) -> tuple[np.ndarray, int, str]:
    root = Path(__file__).resolve().parents[1]
    if real_wav:
        p = Path(real_wav).expanduser()
        p = p if p.is_file() else root / real_wav
    else:
        rs = root / "micro_toys" / "real_samples"
        cands = ["assets/real_audio_clinic/audio/g06_dry_ref.wav", "assets/real_audio_clinic/audio/g05_mic_mixed.wav", "assets/readme/cases/locata/before.wav"]
        p = next((c for c in [*(sorted(rs.glob("*.wav")) if rs.is_dir() else []), *(root / c for c in cands)] if c.is_file()), Path())
    if not p.is_file():
        raise FileNotFoundError(f"Real WAV not found: {real_wav or 'micro_toys/real_samples or repo assets'}")
    with wave.open(str(p), "rb") as wf:
        fs, ch, sw, nf = wf.getframerate(), wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
        raw = wf.readframes(min(nf, int(fs * max_s)))
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0 if sw == 2 else (np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2147483648.0 if sw == 4 else (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0)
    x = x.reshape(-1, ch)[:, 0] if ch > 1 else x
    rel = str(p.resolve().relative_to(root)) if p.resolve().is_relative_to(root) else str(p)
    return x, fs, rel


def run_real_aec(real_wav: str | None, fault: str | None) -> dict[str, float | str]:
    x, fs, src = load_real_wav(real_wav)
    B = 64
    n_blk = len(x) // B
    x = x[: n_blk * B] / (np.max(np.abs(x)) + 1e-12) * 0.8
    h_true = np.zeros(B)
    h_true[[4, 14, 29, 47]] = [0.65, -0.35, 0.22, -0.12]
    d_echo, dt_blk = np.convolve(x, h_true)[: len(x)], int(0.70 * n_blk)
    s_near = np.zeros_like(x)
    s_near[dt_blk * B :] = 1.4 * x[::-1][dt_blk * B :]
    mic, err = d_echo + s_near, np.zeros_like(x)
    W, P, x_prev, dtd_hits = np.zeros(B + 1, dtype=complex), np.full(B + 1, 1e-2), np.zeros(B), 0
    keep_first, use_dtd = (fault == "keep_first_half"), (fault != "no_dtd")
    for k in range(n_blk):
        xb = x[k * B : (k + 1) * B]
        X = np.fft.rfft(np.concatenate([x_prev, xb]))
        x_prev = xb
        yc = np.fft.irfft(X * W, n=2 * B)
        yh = yc[:B] if keep_first else yc[B:]
        mb = mic[k * B : (k + 1) * B]
        eb = mb - yh
        err[k * B : (k + 1) * B] = eb
        dtd_hit = (k >= 25) and (np.mean(mb**2) > 2.0 * (np.mean(yh**2) + 1e-5))
        dtd_hits += int(dtd_hit and k >= dt_blk)
        if not (use_dtd and dtd_hit):
            P = 0.85 * P + 0.15 * (np.abs(X) ** 2)
            E = np.fft.rfft(np.concatenate([np.zeros(B), eb]))
            grad = np.fft.irfft(X.conj() * E / (P + 1e-3), n=2 * B)[:B]
            W += 0.25 * np.fft.rfft(np.concatenate([grad, np.zeros(B)]))
    s0, s1 = int(0.30 * n_blk) * B, dt_blk * B
    erle_fe = float(10 * np.log10((np.sum(d_echo[s0:s1] ** 2) + 1e-12) / (np.sum(err[s0:s1] ** 2) + 1e-12)))
    h_est = np.fft.irfft(W, n=2 * B)[:B]
    mis_db = float(10 * np.log10((np.sum((h_est - h_true) ** 2) + 1e-12) / np.sum(h_true**2)))
    return {"src": src, "fs": float(fs), "dur": len(x) / fs, "erle_fe": erle_fe, "mis_db": mis_db, "dtd_pct": 100.0 * dtd_hits / max(n_blk - dt_blk, 1)}


def run_verify(en: bool) -> int:
    gain_db, opt_pow = direct_sub_90deg()
    ok_blk, bad_blk = pbfdaf_block_demo(False), pbfdaf_block_demo(True)
    ok_dtd, bad_dtd = nlms_doubletalk_step(True), nlms_doubletalk_step(False)
    assert abs(gain_db - 3.0103) < 1e-3 and opt_pow < 1e-12
    assert np.allclose(ok_blk["y_circ"], [9.0, 4.0, 7.0, 10.0], atol=1e-12) and np.allclose(ok_blk["y_out"], [7.0, 10.0], atol=1e-12)
    assert np.allclose(bad_blk["y_out"], [9.0, 4.0], atol=1e-12) and ok_blk["rmse"] < 1e-12 and bad_blk["rmse"] > 4.0
    assert abs(ok_dtd["w_after"] - 0.5) < 1e-12 and abs(bad_dtd["w_after"] - 5.5) < 1e-12 and ok_dtd["erle_db"] > 60.0 and bad_dtd["erle_db"] < -15.0
    print("[PASS] toy07 AEC checks: +3.01 dB, circ=[9,4,7,10], tail=[7.0,10.0], DTD=0.5 vs no_dtd=5.5" if en else "[通过] toy07 AEC 全部物理断言通过：90°直减 +3.01 dB，圆周=[9,4,7,10]、留后半块=[7.0,10.0]，双讲冻结 0.5 vs 踢飞 5.5")
    return 0


def print_student(en: bool) -> int:
    print(("=== Toy 07 Student Exercise (Ch.06) ===\nTarget functions: pbfdaf_block_demo & nlms_doubletalk_step [lines 19-38]\nTask: Clear the core lines and implement 4-pt Overlap-Save tail slicing plus DTD-frozen NLMS.\nHints:\n  1. Compute `y_circ = np.fft.irfft(np.fft.rfft(x_buf) * np.fft.rfft(h_pad), n=4)` and keep `y_circ[2:]` ([7.0, 10.0]).\n  2. Freeze `w = w + mu * err * x_dt / (x_dt**2)` whenever `abs(mic) > 2.0 * abs(w * x_dt)` triggers.\nVerify: python micro_toys/toy07_aec_pbfdaf_doubletalk.py --verify --en") if en else ("=== Toy 07 动手挖空练习（第 6 章）===\n目标函数：pbfdaf_block_demo 与 nlms_doubletalk_step（第 19-38 行）\n任务：清空核心实现，亲手补全 4 点 FFT 重叠保留裁切与双讲冻结 NLMS 更新。\n提示：\n  1. 先算 `y_circ = np.fft.irfft(np.fft.rfft(x_buf) * np.fft.rfft(h_pad), n=4)` 得 `[9, 4, 7, 10]`，只留后半块 `y_circ[2:]`（`[7.0, 10.0]`）。\n  2. 当 `dtd_hit = abs(mic) > 2.0 * abs(w * x_dt)` 触发时，冻结 NLMS 权重更新 `w + mu * err * x_dt / (x_dt**2)`。\n验收命令：python micro_toys/toy07_aec_pbfdaf_doubletalk.py --verify"))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch.06 Micro-Toy 07: AEC, PBFDAF, and NLMS Double-Talk")
    ap.add_argument("--mode", choices=["baseline", "real"], default="baseline")
    ap.add_argument("--real-wav", default=None, help="Path to a real PCM WAV clip")
    ap.add_argument("--break", dest="fault", choices=["keep_first_half", "no_dtd"], default=None)
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()
    if args.verify:
        return run_verify(args.en)
    if args.student:
        return print_student(args.en)
    if args.mode == "real" or args.real_wav:
        r = run_real_aec(args.real_wav, args.fault)
        tag = f"REAL:{args.fault}" if args.fault else "REAL"
        if args.en:
            print(f"=== toy07 Real-Speech PBFDAF AEC & DTD [{tag}] ===\nSource: {r['src']} ({int(r['fs'])} Hz, {r['dur']:.2f} s)\nFar-end PBFDAF ERLE: {r['erle_fe']:+.2f} dB | Post-DT misalignment: {r['mis_db']:+.2f} dB | DTD trigger: {r['dtd_pct']:.1f}%")
        else:
            print(f"=== toy07 真实语音 PBFDAF 回声抵消与双讲检测 [{tag}] ===\n音频溯源：{r['src']}（{int(r['fs'])} Hz，{r['dur']:.2f} s）\n单讲段 PBFDAF ERLE：{r['erle_fe']:+.2f} dB | 双讲后路径失配：{r['mis_db']:+.2f} dB | 双讲冻结触发率：{r['dtd_pct']:.1f}%")
        return 0
    gain_db, _ = direct_sub_90deg()
    blk, dtd = pbfdaf_block_demo(args.fault == "keep_first_half"), nlms_doubletalk_step(args.fault != "no_dtd")
    yt, yo = [round(float(v), 2) for v in blk["y_true"]], [round(float(v), 2) for v in blk["y_out"]]
    if args.en:
        tag = f"BREAK:{args.fault}" if args.fault else "BASELINE"
        print(f"=== toy07 AEC / PBFDAF / DTD [{tag}] ===\n{'Check':<26} | {'Result':<24} | {'Metric'}\n" + "-" * 70)
        print(f"{'90-deg raw subtraction':<26} | {'power doubled':<24} | {gain_db:+.2f} dB\n{'4-pt FFT block conv':<26} | out={yo} true={yt} | RMSE={blk['rmse']:.3f}\n{'NLMS 1-step double-talk':<26} | w: {dtd['w_before']:.2f} -> {dtd['w_after']:.2f}         | ERLE={dtd['erle_db']:+.1f} dB")
        print({"keep_first_half": "Diagnosis: Keeping y_circ[:2] leaks circular wrap-around ([9.0, 4.0] != [7.0, 10.0]), ruining echo modeling.", "no_dtd": "Diagnosis: Without DTD freeze, near-end speech s=5.0 kicks w from 0.50 to 5.50, causing -20.0 dB echo blow-up."}.get(args.fault, "Takeaway: AEC needs phase/path modeling, Overlap-Save tail retention, and DTD freeze during double-talk."))
    else:
        tag = f"故障注入:{args.fault}" if args.fault else "基线正常"
        print(f"=== toy07 回声消除三大机制 [{tag}] ===\n{'检查项':<20} | {'关键数值':<26} | {'物理指标'}\n" + "-" * 68)
        print(f"{'90度直接相减':<20} | {'回声功率翻倍':<26} | {gain_db:+.2f} dB\n{'4点FFT块卷积':<20} | 输出={yo} 真值={yt} | RMSE={blk['rmse']:.3f}\n{'NLMS双讲1拍更新':<20} | 权重 {dtd['w_before']:.2f} -> {dtd['w_after']:.2f}           | ERLE={dtd['erle_db']:+.1f} dB")
        print({"keep_first_half": "故障诊断：误留前半块 y_circ[:2]=[9.0, 4.0]，混入块尾环绕混叠，彻底偏离真值 [7.0, 10.0]。", "no_dtd": "故障诊断：缺少双讲冻结，近端人声 s=5.0 一拍就把路径权重从 0.50 踢飞到 5.50，次拍 ERLE 跌至 -20.0 dB。"}.get(args.fault, "核心结论：回声消除必须同时满足路径建模、留后半块防循环混叠、双讲瞬间冻结权重。"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
