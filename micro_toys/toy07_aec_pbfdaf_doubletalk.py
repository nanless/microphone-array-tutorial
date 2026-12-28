#!/usr/bin/env python3
"""Ch.06 Micro-Toy 07: AEC Phase Mismatch (+3 dB), 4-pt FFT Overlap-Save, and NLMS Double-Talk."""
from __future__ import annotations

import argparse
import numpy as np


def direct_sub_90deg() -> tuple[float, float]:
    """Echo delayed by 90 deg: raw subtraction doubles power (+3.01 dB)."""
    n = np.arange(64)
    x = np.cos(2 * np.pi * n / 16)
    d = np.sin(2 * np.pi * n / 16)
    e_raw = d - x
    gain_db = 10 * np.log10(np.mean(e_raw**2) / np.mean(d**2))
    w_opt = np.array([0.0, 1.0])
    e_opt = d - (w_opt[0] * x + w_opt[1] * d)
    return float(gain_db), float(np.mean(e_opt**2))


# === CORE ALGORITHM (student fill-in target: 16 lines) ===
def pbfdaf_block_demo(keep_first_half: bool = False) -> dict[str, np.ndarray | float]:
    """4-pt FFT circular conv of [1,2,3,4] * [1,2,0,0]: tail [7.0,10.0] matches Ex. 6-2 & Fig. 202."""
    x_buf = np.array([1.0, 2.0, 3.0, 4.0])
    h_pad = np.array([1.0, 2.0, 0.0, 0.0])
    y_true = np.array([1.0 * 3 + 2.0 * 2, 1.0 * 4 + 2.0 * 3])
    y_circ = np.fft.irfft(np.fft.rfft(x_buf) * np.fft.rfft(h_pad), n=4)
    y_out = y_circ[:2] if keep_first_half else y_circ[2:]
    rmse = float(np.sqrt(np.mean((y_out - y_true) ** 2)))
    return {"y_true": y_true, "y_circ": y_circ, "y_out": y_out, "rmse": rmse}


def nlms_doubletalk_step(use_dtd: bool = True) -> dict[str, float]:
    """Single double-talk step: without DTD, NLMS kicks weight from 0.5 to 5.5."""
    w_true, w = 0.5, 0.5
    x_dt, s_near, mu = 1.0, 5.0, 1.0
    mic = w_true * x_dt + s_near
    err = mic - w * x_dt
    dtd_hit = abs(mic) > 2.0 * abs(w * x_dt)
    if not (use_dtd and dtd_hit):
        w = w + mu * err * x_dt / (x_dt**2)
    next_echo_err = abs((w_true - w) * 1.0)
    erle_db = 20 * np.log10(abs(w_true) / max(next_echo_err, 1e-6))
    return {"w_before": 0.5, "w_after": float(w), "next_err": float(next_echo_err), "erle_db": float(erle_db)}


def run_verify(en: bool) -> int:
    gain_db, opt_pow = direct_sub_90deg()
    ok_blk = pbfdaf_block_demo(keep_first_half=False)
    bad_blk = pbfdaf_block_demo(keep_first_half=True)
    ok_dtd = nlms_doubletalk_step(use_dtd=True)
    bad_dtd = nlms_doubletalk_step(use_dtd=False)
    assert abs(gain_db - 3.0103) < 1e-3 and opt_pow < 1e-12
    assert np.allclose(ok_blk["y_circ"], [9.0, 4.0, 7.0, 10.0], atol=1e-12)
    assert np.allclose(ok_blk["y_out"], [7.0, 10.0], atol=1e-12)
    assert np.allclose(bad_blk["y_out"], [9.0, 4.0], atol=1e-12)
    assert ok_blk["rmse"] < 1e-12 and bad_blk["rmse"] > 4.0
    assert abs(ok_dtd["w_after"] - 0.5) < 1e-12 and abs(bad_dtd["w_after"] - 5.5) < 1e-12
    assert ok_dtd["erle_db"] > 60.0 and bad_dtd["erle_db"] < -15.0
    msg = "[PASS] toy07 AEC checks: +3.01 dB, circ=[9,4,7,10], tail=[7.0,10.0], DTD=0.5 vs no_dtd=5.5"
    if not en:
        msg = "[通过] toy07 AEC 全部物理断言通过：90°直减 +3.01 dB，圆周=[9,4,7,10]、留后半块=[7.0,10.0]，双讲冻结 0.5 vs 踢飞 5.5"
    print(msg)
    return 0


def print_student(en: bool) -> int:
    if en:
        print("=== Toy 07 Student Exercise (Ch.06) ===\n"
              "Target functions: pbfdaf_block_demo & nlms_doubletalk_step [lines 22-44]\n"
              "Task: Clear the core lines and implement 4-pt Overlap-Save tail slicing plus DTD-frozen NLMS.\n"
              "Hints:\n"
              "  1. Compute `y_circ = np.fft.irfft(np.fft.rfft(x_buf) * np.fft.rfft(h_pad), n=4)` and keep `y_circ[2:]` ([7.0, 10.0]).\n"
              "  2. Freeze `w = w + mu * err * x_dt / (x_dt**2)` whenever `abs(mic) > 2.0 * abs(w * x_dt)` triggers.\n"
              "Verify: python micro_toys/toy07_aec_pbfdaf_doubletalk.py --verify --en")
    else:
        print("=== Toy 07 动手挖空练习（第 6 章）===\n"
              "目标函数：pbfdaf_block_demo 与 nlms_doubletalk_step（第 22-44 行）\n"
              "任务：清空核心实现，亲手补全 4 点 FFT 重叠保留裁切与双讲冻结 NLMS 更新。\n"
              "提示：\n"
              "  1. 先算 `y_circ = np.fft.irfft(np.fft.rfft(x_buf) * np.fft.rfft(h_pad), n=4)` 得 `[9, 4, 7, 10]`，只留后半块 `y_circ[2:]`（`[7.0, 10.0]`）。\n"
              "  2. 当 `dtd_hit = abs(mic) > 2.0 * abs(w * x_dt)` 触发时，冻结 NLMS 权重更新 `w + mu * err * x_dt / (x_dt**2)`。\n"
              "验收命令：python micro_toys/toy07_aec_pbfdaf_doubletalk.py --verify")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch.06 Micro-Toy 07: AEC, PBFDAF, and NLMS Double-Talk")
    ap.add_argument("--mode", choices=["baseline"], default="baseline")
    ap.add_argument("--break", dest="fault", choices=["keep_first_half", "no_dtd"], default=None)
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()

    if args.verify:
        return run_verify(args.en)
    if args.student:
        return print_student(args.en)

    gain_db, _ = direct_sub_90deg()
    blk = pbfdaf_block_demo(keep_first_half=(args.fault == "keep_first_half"))
    dtd = nlms_doubletalk_step(use_dtd=(args.fault != "no_dtd"))
    yt = [round(float(v), 2) for v in blk["y_true"]]
    yo = [round(float(v), 2) for v in blk["y_out"]]

    if args.en:
        tag = f"BREAK:{args.fault}" if args.fault else "BASELINE"
        print(f"=== toy07 AEC / PBFDAF / DTD [{tag}] ===")
        print(f"{'Check':<26} | {'Result':<24} | {'Metric'}")
        print("-" * 70)
        print(f"{'90-deg raw subtraction':<26} | {'power doubled':<24} | {gain_db:+.2f} dB")
        print(f"{'4-pt FFT block conv':<26} | out={yo} true={yt} | RMSE={blk['rmse']:.3f}")
        print(f"{'NLMS 1-step double-talk':<26} | w: {dtd['w_before']:.2f} -> {dtd['w_after']:.2f}         | ERLE={dtd['erle_db']:+.1f} dB")
        if args.fault == "keep_first_half":
            print("Diagnosis: Keeping y_circ[:2] leaks circular wrap-around ([9.0, 4.0] != [7.0, 10.0]), ruining echo modeling.")
        elif args.fault == "no_dtd":
            print("Diagnosis: Without DTD freeze, near-end speech s=5.0 kicks w from 0.50 to 5.50, causing -20.0 dB echo blow-up.")
        else:
            print("Takeaway: AEC needs phase/path modeling, Overlap-Save tail retention, and DTD freeze during double-talk.")
    else:
        tag = f"故障注入:{args.fault}" if args.fault else "基线正常"
        print(f"=== toy07 回声消除三大机制 [{tag}] ===")
        print(f"{'检查项':<20} | {'关键数值':<26} | {'物理指标'}")
        print("-" * 68)
        print(f"{'90度直接相减':<20} | {'回声功率翻倍':<26} | {gain_db:+.2f} dB")
        print(f"{'4点FFT块卷积':<20} | 输出={yo} 真值={yt} | RMSE={blk['rmse']:.3f}")
        print(f"{'NLMS双讲1拍更新':<20} | 权重 {dtd['w_before']:.2f} -> {dtd['w_after']:.2f}           | ERLE={dtd['erle_db']:+.1f} dB")
        if args.fault == "keep_first_half":
            print("故障诊断：误留前半块 y_circ[:2]=[9.0, 4.0]，混入块尾环绕混叠，彻底偏离真值 [7.0, 10.0]。")
        elif args.fault == "no_dtd":
            print("故障诊断：缺少双讲冻结，近端人声 s=5.0 一拍就把路径权重从 0.50 踢飞到 5.50，次拍 ERLE 跌至 -20.0 dB。")
        else:
            print("核心结论：回声消除必须同时满足路径建模、留后半块防循环混叠、双讲瞬间冻结权重。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
