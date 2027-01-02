#!/usr/bin/env python3
"""Ch.13/14/15 Micro-Toy 12: Near-Field Distance Bubble vs Far-Field Failure & 3D Speaker Cosine Gate."""
from __future__ import annotations

import argparse
from pathlib import Path
import wave
import numpy as np


# === CORE ALGORITHM (student fill-in target: 16 lines) ===
def nearfield_sv(r_m: float, mic_x: np.ndarray, f_hz: float = 2000.0, c: float = 343.0) -> np.ndarray:
    """Spherical-wave steering vector along broadside (theta = 0 deg) at distance r_m."""
    dist = np.sqrt(r_m**2 + mic_x**2)
    a = (r_m / dist) * np.exp(-1j * 2 * np.pi * f_hz * (dist - r_m) / c)
    return a / np.linalg.norm(a)


def distance_bubble_demo(use_farfield: bool = False) -> dict[str, float]:
    """Same direction (0 deg), near=0.35 m vs far=5.0 m: spherical curvature separates them."""
    mic_x = np.array([-0.16, -0.08, 0.0, 0.08, 0.16])
    a_near, a_far = nearfield_sv(0.35, mic_x), nearfield_sv(5.00, mic_x)
    w = (np.ones(len(mic_x), dtype=complex) / np.sqrt(len(mic_x))) if use_farfield else (lambda v: v / (a_near.conj() @ v))(np.linalg.solve(np.outer(a_far, a_far.conj()) + 1e-3 * np.eye(len(mic_x)), a_near))
    g_near, g_far = abs(w.conj() @ a_near), abs(w.conj() @ a_far)
    return {"g_near": float(g_near), "g_far": float(g_far), "sir_out_db": float(20 * np.log10(g_near / max(g_far, 1e-9))), "far_supp_db": float(20 * np.log10(max(g_far, 1e-9) / max(g_near, 1e-9)))}


def speaker_cosine_gate(wrong_embedding: bool = False) -> dict[str, float]:
    """3D unit-sphere speaker embedding cosine gate: sigmoid(12 * (cos - 0.5))."""
    e_enroll = np.array([0.0, 0.8, 0.6]) if wrong_embedding else np.array([1.0, 0.0, 0.0])
    e_target, e_interf = np.array([0.96, 0.28, 0.0]), np.array([0.0, 0.8, 0.6])
    cos_t, cos_i = float(np.dot(e_target, e_enroll)), float(np.dot(e_interf, e_enroll))
    gate_t, gate_i = float(1.0 / (1.0 + np.exp(-12.0 * (cos_t - 0.5)))), float(1.0 / (1.0 + np.exp(-12.0 * (cos_i - 0.5))))
    return {"cos_t": cos_t, "cos_i": cos_i, "gate_t": gate_t, "gate_i": gate_i, "ratio_db": float(20 * np.log10(max(gate_t, 1e-6) / max(gate_i, 1e-6)))}


def _read_wav(p: Path, max_s: float = 3.0) -> tuple[np.ndarray, int]:
    with wave.open(str(p), "rb") as wf:
        fs, ch, sw, nf = wf.getframerate(), wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
        raw = wf.readframes(min(nf, int(fs * max_s)))
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0 if sw == 2 else (np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2147483648.0 if sw == 4 else (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0)
    return (x.reshape(-1, ch)[:, 0] if ch > 1 else x), fs


def load_real_pair(real_wav: str | None) -> tuple[np.ndarray, np.ndarray, int, str]:
    root = Path(__file__).resolve().parents[1]
    rel = lambda p: str(p.resolve().relative_to(root)) if p.resolve().is_relative_to(root) else str(p)
    if real_wav:
        p = Path(real_wav).expanduser()
        p = p if p.is_file() else root / real_wav
        if not p.is_file():
            raise FileNotFoundError(f"WAV not found: {real_wav}")
        x, fs = _read_wav(p, 5.0)
        return x[: len(x) // 2], x[len(x) // 2 : 2 * (len(x) // 2)], fs, f"{rel(p)} (split-2)"
    rs = root / "micro_toys" / "real_samples"
    wavs = sorted(rs.glob("*.wav")) if rs.is_dir() else []
    pair = [root / "assets/real_audio_clinic/audio/g07_sep_male_a.wav", root / "assets/real_audio_clinic/audio/g07_sep_female_b.wav"]
    if len(wavs) >= 2 or all(p.is_file() for p in pair):
        p1, p2 = (wavs[0], wavs[1]) if len(wavs) >= 2 else (pair[0], pair[1])
        x1, fs1 = _read_wav(p1, 2.5)
        x2, _ = _read_wav(p2, 2.5)
        n = min(len(x1), len(x2))
        return x1[:n], x2[:n], fs1, f"{rel(p1)} + {rel(p2)}"
    p1 = next((c for c in [*wavs, root / "assets/real_audio_clinic/audio/g12_mix_target_silent_1p5s.wav", root / "assets/readme/cases/locata/before.wav"] if c.is_file()), Path())
    if not p1.is_file():
        raise FileNotFoundError("No real WAV found.")
    x, fs = _read_wav(p1, 5.0)
    return x[: len(x) // 2], x[len(x) // 2 : 2 * (len(x) // 2)], fs, f"{rel(p1)} (split-2)"


def _mfcc_emb(x: np.ndarray, fs: int) -> np.ndarray:
    N = 1 << int(np.ceil(np.log2(max(int(0.032 * fs), 256))))
    H = N // 2
    nf = max((len(x) - N) // H + 1, 1)
    fr = np.lib.stride_tricks.as_strided(x, shape=(nf, N), strides=(x.strides[0] * H, x.strides[0]))
    pwr, freqs = np.mean(np.abs(np.fft.rfft(fr * np.hanning(N), axis=1)) ** 2, axis=0), np.fft.rfftfreq(N, 1.0 / fs)
    mel = lambda f: 2595.0 * np.log10(1.0 + f / 700.0)
    fp = 700.0 * (10.0 ** (np.linspace(mel(80.0), mel(min(6500.0, fs * 0.45)), 26) / 2595.0) - 1.0)
    fb = np.maximum(0.0, np.minimum((freqs[None, :] - fp[:-2, None]) / (fp[1:-1, None] - fp[:-2, None] + 1e-9), (fp[2:, None] - freqs[None, :]) / (fp[2:, None] - fp[1:-1, None] + 1e-9)))
    c = np.cos(np.pi * np.arange(2, 16)[:, None] * (np.arange(24)[None, :] + 0.5) / 24.0) @ np.log(fb @ pwr + 1e-12)
    return c / (np.linalg.norm(c) + 1e-12)


def run_real_tse(real_wav: str | None, fault: str | None) -> dict[str, float | str]:
    s_n, s_f, fs, src = load_real_pair(real_wav)
    s_n, s_f = s_n / (np.std(s_n) + 1e-12), s_f / (np.std(s_f) + 1e-12)
    N, H, mic_x = 512, 128, np.array([-0.16, -0.08, 0.0, 0.08, 0.16])
    nf = (len(s_n) - N) // H + 1
    stft = lambda z: np.fft.rfft(np.lib.stride_tricks.as_strided(z, shape=(nf, N), strides=(z.strides[0] * H, z.strides[0])) * np.hanning(N), axis=1).T
    Sn, Sf, freqs = stft(s_n), stft(s_f), np.fft.rfftfreq(N, 1.0 / fs)
    e_n, e_f = 0.0, 0.0
    for fi, f_hz in enumerate(freqs):
        if 300.0 <= f_hz <= min(6000.0, fs * 0.45):
            an, af = nearfield_sv(0.35, mic_x, float(f_hz)), nearfield_sv(5.00, mic_x, float(f_hz))
            w = (np.ones(len(mic_x), dtype=complex) / np.sqrt(len(mic_x))) if fault == "farfield_model" else (lambda v: v / (an.conj() @ v))(np.linalg.solve(np.outer(af, af.conj()) + 1e-3 * np.eye(len(mic_x)), an))
            e_n += float(np.sum(np.abs((w.conj() @ an) * Sn[fi]) ** 2))
            e_f += float(np.sum(np.abs((w.conj() @ af) * Sf[fi]) ** 2))
    cut = int(0.4 * len(s_n))
    enr = _mfcc_emb(s_f[:cut] if fault == "wrong_embedding" else s_n[:cut], fs)
    ct, ci = float(np.dot(_mfcc_emb(s_n[cut:], fs), enr)), float(np.dot(_mfcc_emb(s_f[cut:], fs), enr))
    gt, gi = float(1.0 / (1.0 + np.exp(-10.0 * (ct - 0.5)))), float(1.0 / (1.0 + np.exp(-10.0 * (ci - 0.5))))
    return {"src": src, "fs": float(fs), "dur": len(s_n) / fs, "sir_db": float(10 * np.log10((e_n + 1e-12) / (e_f + 1e-12))), "cos_t": ct, "cos_i": ci, "gt": gt, "gi": gi, "ratio_db": float(20 * np.log10(max(gt, 1e-6) / max(gi, 1e-6)))}


def run_verify(en: bool) -> int:
    ok_b, bad_b = distance_bubble_demo(False), distance_bubble_demo(True)
    ok_g, bad_g = speaker_cosine_gate(False), speaker_cosine_gate(True)
    assert ok_b["sir_out_db"] > 30.0 and bad_b["sir_out_db"] < 1.0
    assert ok_g["gate_t"] > 0.95 and ok_g["gate_i"] < 0.05 and ok_g["ratio_db"] > 40.0
    assert bad_g["gate_t"] < 0.1 and bad_g["gate_i"] > 0.95 and bad_g["ratio_db"] < -20.0
    print("[PASS] toy12 spatial TSE checks: near-field bubble SIR>30 dB vs far-field fail, 3D cosine gate verified" if en else "[通过] toy12 空间目标提取断言全部通过：近场气泡 SIR>30 dB vs 远场失效，3D 声纹余弦门控生效")
    return 0


def print_student(en: bool) -> int:
    print(("=== Toy 12 Student Exercise (Ch.13 / 14 / 15) ===\nTarget functions: nearfield_sv, distance_bubble_demo & speaker_cosine_gate [lines 12-34]\nTask: Implement spherical near-field steering, MVDR distance bubble weights, and 3D cosine gate.\nHints:\n  1. Spherical vector: `(r_m / dist) * np.exp(-1j * 2*pi*f_hz*(dist - r_m)/c)` normalized to unit norm.\n  2. Solve `inv_a = np.linalg.solve(R, a_near)` and normalize `w = inv_a / (a_near.conj() @ inv_a)`.\n  3. Speaker gate: `cos = np.dot(e, e_enroll)` followed by `1.0 / (1.0 + np.exp(-12.0 * (cos - 0.5)))`.\nVerify: python micro_toys/toy12_spatial_tse_bubble.py --verify --en") if en else ("=== Toy 12 动手挖空练习（第 13 / 14 / 15 章）===\n目标函数：nearfield_sv、distance_bubble_demo 与 speaker_cosine_gate（第 12-34 行）\n任务：清空核心语句，亲手补全近场球面导向矢量、MVDR 距离气泡权重与 3D 声纹余弦门控。\n提示：\n  1. 球面导向矢量：`(r_m / dist) * np.exp(-1j * 2*pi*f_hz*(dist - r_m)/c)` 并做单位范数归一化。\n  2. 近场气泡权：`inv_a = np.linalg.solve(R, a_near)`，归一化 `w = inv_a / (a_near.conj() @ inv_a)`。\n  3. 3D 声纹门控：先算余弦 `cos = np.dot(e, e_enroll)`，再经 `1.0 / (1.0 + np.exp(-12.0 * (cos - 0.5)))` 门控。\n验收命令：python micro_toys/toy12_spatial_tse_bubble.py --verify"))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch.13/14/15 Micro-Toy 12: Near-Field Bubble & 3D Speaker Gate")
    ap.add_argument("--mode", choices=["baseline", "real"], default="baseline")
    ap.add_argument("--real-wav", default=None, help="Path to a real PCM WAV clip")
    ap.add_argument("--break", dest="fault", choices=["farfield_model", "wrong_embedding"], default=None)
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()
    if args.verify:
        return run_verify(args.en)
    if args.student:
        return print_student(args.en)
    if args.mode == "real" or args.real_wav:
        r = run_real_tse(args.real_wav, args.fault)
        tag = f"REAL:{args.fault}" if args.fault else "REAL"
        print((f"=== toy12 Real Multi-Mic Near-Field Bubble & Cosine Gate [{tag}] ===\nSource: {r['src']} ({int(r['fs'])} Hz, {r['dur']:.2f} s)\n5-mic 0.35m vs 5.0m wideband SIR: {r['sir_db']:+.2f} dB | MFCC emb cos={r['cos_t']:+.2f}/{r['cos_i']:+.2f} gate={r['gt']:.3f}/{r['gi']:.3f} (ratio={r['ratio_db']:+.1f} dB)") if args.en else (f"=== toy12 真实多麦近/远场距离气泡与声纹余弦门控 [{tag}] ===\n音频溯源：{r['src']}（{int(r['fs'])} Hz，{r['dur']:.2f} s）\n5麦 0.35m 对 5.0m 宽带 SIR：{r['sir_db']:+.2f} dB | 倒谱声纹 cos={r['cos_t']:+.2f}/{r['cos_i']:+.2f} 门控={r['gt']:.3f}/{r['gi']:.3f}（门比={r['ratio_db']:+.1f} dB）"))
        return 0
    bub, gat = distance_bubble_demo(args.fault == "farfield_model"), speaker_cosine_gate(args.fault == "wrong_embedding")
    if args.en:
        tag = f"BREAK:{args.fault}" if args.fault else "BASELINE"
        print(f"=== toy12 Near-Field Bubble & 3D Cosine Gate [{tag}] ===\n{'Cue Mechanism':<24} | {'Near/Target vs Far/Int':<28} | {'Separation'}\n" + "-" * 74)
        print(f"{'0-deg 0.35m vs 5.0m':<24} | g_near={bub['g_near']:.3f}  g_far={bub['g_far']:.4f}   | SIR={bub['sir_out_db']:+.1f} dB\n{'3D speaker cosine gate':<24} | cos={gat['cos_t']:.2f}/{gat['cos_i']:.2f} g={gat['gate_t']:.3f}/{gat['gate_i']:.3f} | ratio={gat['ratio_db']:+.1f} dB")
        print({"farfield_model": "Diagnosis: Far-field plane waves cannot distinguish distance at 0 deg; distant interferer passes unattenuated.", "wrong_embedding": "Diagnosis: Wrong enrollment vector opens the gate for the interferer and suppresses the true target."}.get(args.fault, "Takeaway: Wavefront curvature carves a near-field bubble at 0 deg, and 3D cosine gating locks onto target voice."))
    else:
        tag = f"故障注入:{args.fault}" if args.fault else "基线正常"
        print(f"=== toy12 近场距离气泡与 3D 声纹门控 [{tag}] ===\n{'线索机制':<20} | {'目标 vs 干扰响应':<28} | {'分离指标'}\n" + "-" * 72)
        print(f"{'同向0度 0.35m对5.0m':<20} | 近={bub['g_near']:.3f}  远={bub['g_far']:.4f}        | SIR={bub['sir_out_db']:+.1f} dB\n{'3D声纹单位球门控':<20} | cos={gat['cos_t']:.2f}/{gat['cos_i']:.2f} 门={gat['gate_t']:.3f}/{gat['gate_i']:.3f} | 门比={gat['ratio_db']:+.1f} dB")
        print({"farfield_model": "故障诊断：远场平面波在 0° 对近人与远人完全盲视，同向远处干扰原样放行，距离气泡彻底失效。", "wrong_embedding": "故障诊断：注册声纹拿错后余弦门控倒挂，真目标被关门掐断，干扰人反被全额放行。"}.get(args.fault, "核心结论：利用球面波前曲率可在同向 0° 抠出近场气泡，叠加 3D 声纹余弦门控精准锁定目标人声。"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
