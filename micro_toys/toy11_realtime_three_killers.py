#!/usr/bin/env python3
"""Ch.10/06/13 Micro-Toy 11: Real-Time Three Killers -- WOLA Delay=N, SRO 100ppm Null, BF->AEC Spike."""
from __future__ import annotations

import argparse
import numpy as np


# === CORE ALGORITHM (student fill-in target: 15 lines) ===
def wola_hann_stack(N: int = 512, H: int = 128) -> dict[str, float]:
    """4 overlapping sqrt(Hann/2) frames sum to 1.0000 exactly once latency reaches N samples."""
    n = np.arange(N)
    w_sq = 0.25 * (1.0 - np.cos(2 * np.pi * n / N))  # sqrt(Hann/2)^2
    probe = N - H  # first sample inside frame 0's tail that receives 4 layers
    cum = []
    acc = 0.0
    for f in range(4):
        acc += float(w_sq[probe - f * H])
        cum.append(acc)
    return {"delay_samples": float(N), "delay_ms_16k": 1000.0 * N / 16000.0, "after_1f": cum[0], "after_4f": cum[3]}


def sro_phase_null_demo(sro_ppm: float = 0.0) -> dict[str, float]:
    """At f=4 kHz, 100 ppm crystal drift accumulates 180 deg phase flip in exactly 1.25 s."""
    f_hz, t_null = 4000.0, 1.25
    eps = sro_ppm * 1e-6
    t = np.linspace(t_null - 0.005, t_null + 0.005, 400)
    x1 = np.cos(2 * np.pi * f_hz * t)
    x2 = np.cos(2 * np.pi * f_hz * (1.0 + eps) * t)
    sum_amp = float(np.sqrt(2.0 * np.mean((x1 + x2) ** 2)))
    phase_deg = float((360.0 * f_hz * eps * t_null) % 360.0)
    gain_db = float(20 * np.log10(max(sum_amp, 1e-6) / 2.0))
    return {"t_null_s": t_null, "phase_deg": phase_deg, "sum_amp": sum_amp, "gain_vs_sync_db": gain_db}


def cascade_switch_demo(bf_before_aec: bool = False) -> dict[str, np.ndarray | float]:
    """When beam switches [1,0] -> [0,1], AEC->BF stays [0,0], while BF->AEC spikes [-2.0, 1.5]."""
    h1 = np.array([1.0, 0.5])
    h2 = np.array([-1.0, 2.0])
    if bf_before_aec:
        h_est_before = h1.copy()
        res_impulse = h2 - h_est_before
    else:
        res_m1 = h1 - h1
        res_m2 = h2 - h2
        res_impulse = 0.0 * res_m1 + 1.0 * res_m2
    peak = float(np.max(np.abs(res_impulse)))
    return {"res": res_impulse, "peak": peak}


def run_verify(en: bool) -> int:
    wola = wola_hann_stack()
    sync = sro_phase_null_demo(sro_ppm=0.0)
    sro = sro_phase_null_demo(sro_ppm=100.0)
    ok_cas = cascade_switch_demo(bf_before_aec=False)
    bad_cas = cascade_switch_demo(bf_before_aec=True)
    assert abs(wola["after_4f"] - 1.0) < 1e-12 and wola["after_1f"] < 0.3
    assert abs(sync["sum_amp"] - 2.0) < 1e-2 and sro["sum_amp"] < 0.1 and abs(sro["phase_deg"] - 180.0) < 1e-6
    assert ok_cas["peak"] < 1e-12 and np.allclose(bad_cas["res"], [-2.0, 1.5], atol=1e-12)
    msg = "[PASS] toy11 real-time checks: WOLA=1.0@N, SRO 100ppm null@1.25s, BF->AEC spike=[-2.0,1.5]"
    if not en:
        msg = "[通过] toy11 实时三杀手断言全部通过：WOLA 4帧满1.0、SRO 100ppm 1.25s 反相归零、BF->AEC 爆残差[-2.0, 1.5]"
    print(msg)
    return 0


def print_student(en: bool) -> int:
    if en:
        print("=== Toy 11 Student Exercise (Ch.10 / 06 / 13) ===\n"
              "Target functions: wola_hann_stack, sro_phase_null_demo & cascade_switch_demo [lines 10-48]\n"
              "Task: Implement 4-frame Hann^2 COLA accumulation, SRO phase drift, and AEC->BF cascade residual.\n"
              "Hints:\n"
              "  1. Sum `w_sq[probe - f * H]` over 4 overlapping frames (`f=0..3`) to reach exact 1.0000 at delay N=512.\n"
              "  2. Accumulated drift phase is `(360 * f_hz * (sro_ppm * 1e-6) * t_null) % 360` (180 deg at 1.25 s).\n"
              "  3. Run per-mic AEC (`h1-h1`, `h2-h2`) before switching BF so cascade residual stays `[0.0, 0.0]`.\n"
              "Verify: python micro_toys/toy11_realtime_three_killers.py --verify --en")
    else:
        print("=== Toy 11 动手挖空练习（第 10 / 6 / 13 章）===\n"
              "目标函数：wola_hann_stack、sro_phase_null_demo 与 cascade_switch_demo（第 10-48 行）\n"
              "任务：清空核心语句，亲手补全 4 帧 Hann 平方叠加、SRO 相位漂移与 AEC->BF 级联残差。\n"
              "提示：\n"
              "  1. 累加 4 帧重叠窗 `w_sq[probe - f * H]`（f=0..3），凑满整窗延迟 N=512 后总和恒为 1.0000。\n"
              "  2. 晶振频偏累积相移为 `(360 * f_hz * (sro_ppm * 1e-6) * t_null) % 360`，在 1.25 s 处达 180° 反相。\n"
              "  3. 先做逐麦 AEC（`h1-h1`、`h2-h2`）再切波束，切换瞬间残差恒为 `[0.0, 0.0]`。\n"
              "验收命令：python micro_toys/toy11_realtime_three_killers.py --verify")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch.10/06/13 Micro-Toy 11: Real-Time Three Killers")
    ap.add_argument("--mode", choices=["baseline"], default="baseline")
    ap.add_argument("--break", dest="fault", choices=["sro_100ppm", "bf_before_aec"], default=None)
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()

    if args.verify:
        return run_verify(args.en)
    if args.student:
        return print_student(args.en)

    wola = wola_hann_stack()
    sro = sro_phase_null_demo(sro_ppm=(100.0 if args.fault == "sro_100ppm" else 0.0))
    cas = cascade_switch_demo(bf_before_aec=(args.fault == "bf_before_aec"))
    res_list = [round(float(v), 2) for v in cas["res"]]

    if args.en:
        tag = f"BREAK:{args.fault}" if args.fault else "BASELINE"
        print(f"=== toy11 Real-Time Three Killers [{tag}] ===")
        print(f"{'Killer':<24} | {'Measured State':<28} | {'Impact'}")
        print("-" * 72)
        print(f"{'WOLA 4-frame Hann^2':<24} | 1f={wola['after_1f']:.2f} -> 4f={wola['after_4f']:.4f}          | delay=N ({wola['delay_ms_16k']:.0f} ms)")
        print(f"{'SRO @4kHz, t=1.25s':<24} | dphi={sro['phase_deg']:>5.1f} deg amp={sro['sum_amp']:.3f}   | {sro['gain_vs_sync_db']:+.1f} dB")
        print(f"{'Beam switch cascade':<24} | residual={str(res_list):<19} | peak={cas['peak']:.2f}")
        if args.fault == "sro_100ppm":
            print("Diagnosis: 100 ppm clock drift flips phase by 180 deg in 1.25 s at 4 kHz, causing destructive nulling.")
        elif args.fault == "bf_before_aec":
            print("Diagnosis: Switching BF before AEC mutates the effective echo path, spiking residual to [-2.0, 1.5].")
        else:
            print("Takeaway: Budget full N-sample WOLA delay, lock/compensate SRO, and always run AEC before switching BF.")
    else:
        tag = f"故障注入:{args.fault}" if args.fault else "基线正常"
        print(f"=== toy11 实时系统三大杀手 [{tag}] ===")
        print(f"{'杀手项':<20} | {'关键测量值':<28} | {'实时后果'}")
        print("-" * 70)
        print(f"{'WOLA 4帧Hann平方':<20} | 1帧={wola['after_1f']:.2f} -> 4帧={wola['after_4f']:.4f}      | 延迟=N({wola['delay_ms_16k']:.0f}ms)")
        print(f"{'4kHz SRO t=1.25s':<20} | 相偏={sro['phase_deg']:>5.1f}度 幅值={sro['sum_amp']:.3f}     | {sro['gain_vs_sync_db']:+.1f} dB")
        print(f"{'切波束级联顺序':<20} | 瞬间残差={str(res_list):<19} | 峰值={cas['peak']:.2f}")
        if args.fault == "sro_100ppm":
            print("故障诊断：100 ppm 晶振频偏在 4 kHz 下仅 1.25 s 就漂满 180°，两路同相相加直接反相静音！")
        elif args.fault == "bf_before_aec":
            print("故障诊断：把 BF 放在 AEC 前面，切波束瞬间等效路径突变，AEC 来不及重学直接爆出 [-2.0, 1.5] 残差！")
        else:
            print("核心结论：WOLA 必须预留整窗延迟 N，多节点须补偿 SRO，且始终按 AEC -> BF 顺序级联。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
