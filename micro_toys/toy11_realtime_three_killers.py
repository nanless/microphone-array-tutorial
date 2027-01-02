#!/usr/bin/env python3
"""Ch.10/06/13 Micro-Toy 11: Real-Time Three Killers -- WOLA Delay=N, SRO 100ppm Null, BF->AEC Spike."""
from __future__ import annotations

import argparse
from pathlib import Path
import wave
import numpy as np


# === CORE ALGORITHM (student fill-in target: 15 lines) ===
def wola_hann_stack(N: int = 512, H: int = 128) -> dict[str, float]:
    """4 overlapping sqrt(Hann/2) frames sum to 1.0000 exactly once latency reaches N samples."""
    w_sq = 0.25 * (1.0 - np.cos(2 * np.pi * np.arange(N) / N))
    probe, cum, acc = N - H, [], 0.0
    for f in range(4):
        acc += float(w_sq[probe - f * H])
        cum.append(acc)
    return {"delay_samples": float(N), "delay_ms_16k": 1000.0 * N / 16000.0, "after_1f": cum[0], "after_4f": cum[3]}


def sro_phase_null_demo(sro_ppm: float = 0.0) -> dict[str, float]:
    """At f=4 kHz, 100 ppm crystal drift accumulates 180 deg phase flip in exactly 1.25 s."""
    f_hz, t_null, eps = 4000.0, 1.25, sro_ppm * 1e-6
    t = np.linspace(t_null - 0.005, t_null + 0.005, 400)
    x1, x2 = np.cos(2 * np.pi * f_hz * t), np.cos(2 * np.pi * f_hz * (1.0 + eps) * t)
    sum_amp = float(np.sqrt(2.0 * np.mean((x1 + x2) ** 2)))
    return {"t_null_s": t_null, "phase_deg": float((360.0 * f_hz * eps * t_null) % 360.0), "sum_amp": sum_amp, "gain_vs_sync_db": float(20 * np.log10(max(sum_amp, 1e-6) / 2.0))}


def cascade_switch_demo(bf_before_aec: bool = False) -> dict[str, np.ndarray | float]:
    """When beam switches [1,0] -> [0,1], AEC->BF stays [0,0], while BF->AEC spikes [-2.0, 1.5]."""
    h1, h2 = np.array([1.0, 0.5]), np.array([-1.0, 2.0])
    res_impulse = (h2 - h1) if bf_before_aec else (0.0 * (h1 - h1) + 1.0 * (h2 - h2))
    return {"res": res_impulse, "peak": float(np.max(np.abs(res_impulse)))}


def load_real_wav(real_wav: str | None, max_s: float = 3.0) -> tuple[np.ndarray, int, str]:
    root = Path(__file__).resolve().parents[1]
    if real_wav:
        p = Path(real_wav).expanduser()
        p = p if p.is_file() else root / real_wav
        if not p.is_file():
            raise FileNotFoundError(f"WAV not found: {real_wav}")
    else:
        rs = root / "micro_toys" / "real_samples"
        cands = ["assets/real_audio_clinic/audio/g09_clean_ref.wav", "assets/real_audio_clinic/audio/g09_sro_100ppm_drift.wav", "assets/readme/cases/locata/before.wav"]
        p = next((c for c in [*(sorted(rs.glob("*.wav")) if rs.is_dir() else []), *(root / c for c in cands)] if c.is_file()), None)
        if p is None:
            raise FileNotFoundError("No real WAV found in micro_toys/real_samples/ or repo assets.")
    with wave.open(str(p), "rb") as wf:
        fs, ch, sw, nf = wf.getframerate(), wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
        raw = wf.readframes(min(nf, int(fs * max_s)))
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0 if sw == 2 else (np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2147483648.0 if sw == 4 else (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0)
    x = x.reshape(-1, ch)[:, 0] if ch > 1 else x
    rel = str(p.resolve().relative_to(root)) if p.resolve().is_relative_to(root) else str(p)
    return x, fs, rel


def run_real_killers(real_wav: str | None, fault: str | None) -> dict[str, float | str]:
    x, fs, src = load_real_wav(real_wav, max_s=2.8)
    N, H = 512, 128
    win = np.sqrt(0.25 * (1.0 - np.cos(2 * np.pi * np.arange(N) / N)))
    y = np.zeros_like(x)
    for pos in range(0, len(x) - N + 1, H):
        y[pos : pos + N] += np.fft.irfft(np.fft.rfft(x[pos : pos + N] * win), n=N) * win
    wola_nmse_db = float(10 * np.log10((np.sum((y[N:-N] - x[N:-N]) ** 2) + 1e-18) / (np.sum(x[N:-N] ** 2) + 1e-18)))
    idx = np.arange(len(x), dtype=np.float64)
    x_sro = np.interp(idx * (1.0 + 100e-6), idx, x)
    i0, i1 = min(int(1.0 * fs), len(x) // 2), min(int(1.8 * fs), len(x))
    freqs = np.fft.rfftfreq(i1 - i0, 1.0 / fs)
    hb = (freqs >= 2500.0) & (freqs <= min(6000.0, fs * 0.45))
    e_sync = float(np.sum(np.abs(np.fft.rfft(x[i0:i1]))[hb] ** 2))
    e_drift = float(np.sum(np.abs(np.fft.rfft(0.5 * (x[i0:i1] + x_sro[i0:i1])))[hb] ** 2))
    sro_loss_db = float(10 * np.log10((e_drift + 1e-12) / (e_sync + 1e-12)))
    h1, h2 = np.zeros(16), np.zeros(16)
    h1[[2, 7, 13]], h2[[3, 9, 14]] = [0.7, -0.35, 0.2], [-0.6, 0.45, -0.25]
    sw = len(x) // 2
    d1, d2 = np.convolve(x, h1)[: len(x)], np.convolve(x, h2)[: len(x)]
    res_good = np.concatenate([d1[:sw] - d1[:sw], d2[sw:] - d2[sw:]])
    res_bad = np.concatenate([d1[:sw] - d1[:sw], d2[sw:] - d1[sw:]])
    leak_db = float(10 * np.log10((np.sum(res_bad[sw:] ** 2) + 1e-12) / (np.sum(d2[sw:] ** 2) + 1e-12)))
    ok_db = float(10 * np.log10((np.sum(res_good[sw:] ** 2) + 1e-12) / (np.sum(d2[sw:] ** 2) + 1e-12)))
    return {"src": src, "fs": float(fs), "dur": len(x) / fs, "delay_ms": 1000.0 * N / fs, "wola_nmse": wola_nmse_db, "sro_loss": sro_loss_db, "ok_db": ok_db, "leak_db": leak_db, "fault": fault or "compare"}


def run_verify(en: bool) -> int:
    wola, sync, sro = wola_hann_stack(), sro_phase_null_demo(0.0), sro_phase_null_demo(100.0)
    ok_cas, bad_cas = cascade_switch_demo(False), cascade_switch_demo(True)
    assert abs(wola["after_4f"] - 1.0) < 1e-12 and wola["after_1f"] < 0.3
    assert abs(sync["sum_amp"] - 2.0) < 1e-2 and sro["sum_amp"] < 0.1 and abs(sro["phase_deg"] - 180.0) < 1e-6
    assert ok_cas["peak"] < 1e-12 and np.allclose(bad_cas["res"], [-2.0, 1.5], atol=1e-12)
    print("[PASS] toy11 real-time checks: WOLA=1.0@N, SRO 100ppm null@1.25s, BF->AEC spike=[-2.0,1.5]" if en else "[通过] toy11 实时三杀手断言全部通过：WOLA 4帧满1.0、SRO 100ppm 1.25s 反相归零、BF->AEC 爆残差[-2.0, 1.5]")
    return 0


def print_student(en: bool) -> int:
    print(("=== Toy 11 Student Exercise (Ch.10 / 06 / 13) ===\nTarget functions: wola_hann_stack, sro_phase_null_demo & cascade_switch_demo [lines 12-35]\nTask: Implement 4-frame Hann^2 COLA accumulation, SRO phase drift, and AEC->BF cascade residual.\nHints:\n  1. Sum `w_sq[probe - f * H]` over 4 overlapping frames (`f=0..3`) to reach exact 1.0000 at delay N=512.\n  2. Accumulated drift phase is `(360 * f_hz * (sro_ppm * 1e-6) * t_null) % 360` (180 deg at 1.25 s).\n  3. Run per-mic AEC (`h1-h1`, `h2-h2`) before switching BF so cascade residual stays `[0.0, 0.0]`.\nVerify: python micro_toys/toy11_realtime_three_killers.py --verify --en") if en else ("=== Toy 11 动手挖空练习（第 10 / 6 / 13 章）===\n目标函数：wola_hann_stack、sro_phase_null_demo 与 cascade_switch_demo（第 12-35 行）\n任务：清空核心语句，亲手补全 4 帧 Hann 平方叠加、SRO 相位漂移与 AEC->BF 级联残差。\n提示：\n  1. 累加 4 帧重叠窗 `w_sq[probe - f * H]`（f=0..3），凑满整窗延迟 N=512 后总和恒为 1.0000。\n  2. 晶振频偏累积相移为 `(360 * f_hz * (sro_ppm * 1e-6) * t_null) % 360`，在 1.25 s 处达 180° 反相。\n  3. 先做逐麦 AEC（`h1-h1`、`h2-h2`）再切波束，切换瞬间残差恒为 `[0.0, 0.0]`。\n验收命令：python micro_toys/toy11_realtime_three_killers.py --verify"))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch.10/06/13 Micro-Toy 11: Real-Time Three Killers")
    ap.add_argument("--mode", choices=["baseline", "real"], default="baseline")
    ap.add_argument("--real-wav", default=None, help="Path to a real PCM WAV clip")
    ap.add_argument("--break", dest="fault", choices=["sro_100ppm", "bf_before_aec"], default=None)
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()
    if args.verify:
        return run_verify(args.en)
    if args.student:
        return print_student(args.en)
    if args.mode == "real" or args.real_wav:
        r = run_real_killers(args.real_wav, args.fault)
        tag = f"REAL:{args.fault}" if args.fault else "REAL"
        if args.en:
            print(f"=== toy11 Real-Speech WOLA, SRO 100ppm & Cascade [{tag}] ===\nSource: {r['src']} ({int(r['fs'])} Hz, {r['dur']:.2f} s)\nWOLA (N=512, {r['delay_ms']:.1f} ms) NMSE: {r['wola_nmse']:.1f} dB | 100ppm SRO >2.5kHz gain: {r['sro_loss']:+.2f} dB | AEC->BF vs BF->AEC res: {r['ok_db']:.1f} vs {r['leak_db']:+.2f} dB")
        else:
            print(f"=== toy11 真实人声 WOLA、100 ppm SRO 漂移与错序级联 [{tag}] ===\n音频溯源：{r['src']}（{int(r['fs'])} Hz，{r['dur']:.2f} s）\nWOLA（N=512，{r['delay_ms']:.1f} ms）重构误差：{r['wola_nmse']:.1f} dB | 100 ppm 高频(>2.5kHz)衰减：{r['sro_loss']:+.2f} dB | AEC->BF 对 BF->AEC 残差：{r['ok_db']:.1f} 对 {r['leak_db']:+.2f} dB")
        return 0
    wola, sro, cas = wola_hann_stack(), sro_phase_null_demo(100.0 if args.fault == "sro_100ppm" else 0.0), cascade_switch_demo(args.fault == "bf_before_aec")
    res_list = [round(float(v), 2) for v in cas["res"]]
    if args.en:
        tag = f"BREAK:{args.fault}" if args.fault else "BASELINE"
        print(f"=== toy11 Real-Time Three Killers [{tag}] ===\n{'Killer':<24} | {'Measured State':<28} | {'Impact'}\n" + "-" * 72)
        print(f"{'WOLA 4-frame Hann^2':<24} | 1f={wola['after_1f']:.2f} -> 4f={wola['after_4f']:.4f}          | delay=N ({wola['delay_ms_16k']:.0f} ms)\n{'SRO @4kHz, t=1.25s':<24} | dphi={sro['phase_deg']:>5.1f} deg amp={sro['sum_amp']:.3f}   | {sro['gain_vs_sync_db']:+.1f} dB\n{'Beam switch cascade':<24} | residual={str(res_list):<19} | peak={cas['peak']:.2f}")
        print({"sro_100ppm": "Diagnosis: 100 ppm clock drift flips phase by 180 deg in 1.25 s at 4 kHz, causing destructive nulling.", "bf_before_aec": "Diagnosis: Switching BF before AEC mutates the effective echo path, spiking residual to [-2.0, 1.5]."}.get(args.fault, "Takeaway: Budget full N-sample WOLA delay, lock/compensate SRO, and always run AEC before switching BF."))
    else:
        tag = f"故障注入:{args.fault}" if args.fault else "基线正常"
        print(f"=== toy11 实时系统三大杀手 [{tag}] ===\n{'杀手项':<20} | {'关键测量值':<28} | {'实时后果'}\n" + "-" * 70)
        print(f"{'WOLA 4帧Hann平方':<20} | 1帧={wola['after_1f']:.2f} -> 4帧={wola['after_4f']:.4f}      | 延迟=N({wola['delay_ms_16k']:.0f}ms)\n{'4kHz SRO t=1.25s':<20} | 相偏={sro['phase_deg']:>5.1f}度 幅值={sro['sum_amp']:.3f}     | {sro['gain_vs_sync_db']:+.1f} dB\n{'切波束级联顺序':<20} | 瞬间残差={str(res_list):<19} | 峰值={cas['peak']:.2f}")
        print({"sro_100ppm": "故障诊断：100 ppm 晶振频偏在 4 kHz 下仅 1.25 s 就漂满 180°，两路同相相加直接反相静音！", "bf_before_aec": "故障诊断：把 BF 放在 AEC 前面，切波束瞬间等效路径突变，AEC 来不及重学直接爆出 [-2.0, 1.5] 残差！"}.get(args.fault, "核心结论：WOLA 必须预留整窗延迟 N，多节点须补偿 SRO，且始终按 AEC -> BF 顺序级联。"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
