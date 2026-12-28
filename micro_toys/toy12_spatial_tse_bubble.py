#!/usr/bin/env python3
"""Ch.13/14/15 Micro-Toy 12: Near-Field Distance Bubble vs Far-Field Failure & 3D Speaker Cosine Gate."""
from __future__ import annotations

import argparse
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
    a_near = nearfield_sv(0.35, mic_x)
    a_far = nearfield_sv(5.00, mic_x)
    if use_farfield:
        w = np.ones(len(mic_x), dtype=complex) / np.sqrt(len(mic_x))
    else:
        R = np.outer(a_far, a_far.conj()) + 1e-3 * np.eye(len(mic_x))
        inv_a = np.linalg.solve(R, a_near)
        w = inv_a / (a_near.conj() @ inv_a)
    g_near = abs(w.conj() @ a_near)
    g_far = abs(w.conj() @ a_far)
    sir_out_db = float(20 * np.log10(g_near / max(g_far, 1e-9)))
    far_supp_db = float(20 * np.log10(max(g_far, 1e-9) / max(g_near, 1e-9)))
    return {"g_near": float(g_near), "g_far": float(g_far), "sir_out_db": sir_out_db, "far_supp_db": far_supp_db}


def speaker_cosine_gate(wrong_embedding: bool = False) -> dict[str, float]:
    """3D unit-sphere speaker embedding cosine gate: sigmoid(12 * (cos - 0.5))."""
    e_enroll = np.array([0.0, 0.8, 0.6]) if wrong_embedding else np.array([1.0, 0.0, 0.0])
    e_target = np.array([0.96, 0.28, 0.0])
    e_interf = np.array([0.0, 0.8, 0.6])
    cos_t = float(np.dot(e_target, e_enroll))
    cos_i = float(np.dot(e_interf, e_enroll))
    gate_t = float(1.0 / (1.0 + np.exp(-12.0 * (cos_t - 0.5))))
    gate_i = float(1.0 / (1.0 + np.exp(-12.0 * (cos_i - 0.5))))
    ratio_db = float(20 * np.log10(max(gate_t, 1e-6) / max(gate_i, 1e-6)))
    return {"cos_t": cos_t, "cos_i": cos_i, "gate_t": gate_t, "gate_i": gate_i, "ratio_db": ratio_db}


def run_verify(en: bool) -> int:
    ok_b = distance_bubble_demo(use_farfield=False)
    bad_b = distance_bubble_demo(use_farfield=True)
    ok_g = speaker_cosine_gate(wrong_embedding=False)
    bad_g = speaker_cosine_gate(wrong_embedding=True)
    assert ok_b["sir_out_db"] > 30.0 and bad_b["sir_out_db"] < 1.0
    assert ok_g["gate_t"] > 0.95 and ok_g["gate_i"] < 0.05 and ok_g["ratio_db"] > 40.0
    assert bad_g["gate_t"] < 0.1 and bad_g["gate_i"] > 0.95 and bad_g["ratio_db"] < -20.0
    msg = "[PASS] toy12 spatial TSE checks: near-field bubble SIR>30 dB vs far-field fail, 3D cosine gate verified"
    if not en:
        msg = "[通过] toy12 空间目标提取断言全部通过：近场气泡 SIR>30 dB vs 远场失效，3D 声纹余弦门控生效"
    print(msg)
    return 0


def print_student(en: bool) -> int:
    if en:
        print("=== Toy 12 Student Exercise (Ch.13 / 14 / 15) ===\n"
              "Target functions: nearfield_sv, distance_bubble_demo & speaker_cosine_gate [lines 10-45]\n"
              "Task: Implement spherical near-field steering, MVDR distance bubble weights, and 3D cosine gate.\n"
              "Hints:\n"
              "  1. Spherical vector: `(r_m / dist) * np.exp(-1j * 2*pi*f_hz*(dist - r_m)/c)` normalized to unit norm.\n"
              "  2. Solve `inv_a = np.linalg.solve(R, a_near)` and normalize `w = inv_a / (a_near.conj() @ inv_a)`.\n"
              "  3. Speaker gate: `cos = np.dot(e, e_enroll)` followed by `1.0 / (1.0 + np.exp(-12.0 * (cos - 0.5)))`.\n"
              "Verify: python micro_toys/toy12_spatial_tse_bubble.py --verify --en")
    else:
        print("=== Toy 12 动手挖空练习（第 13 / 14 / 15 章）===\n"
              "目标函数：nearfield_sv、distance_bubble_demo 与 speaker_cosine_gate（第 10-45 行）\n"
              "任务：清空核心语句，亲手补全近场球面导向矢量、MVDR 距离气泡权重与 3D 声纹余弦门控。\n"
              "提示：\n"
              "  1. 球面导向矢量：`(r_m / dist) * np.exp(-1j * 2*pi*f_hz*(dist - r_m)/c)` 并做单位范数归一化。\n"
              "  2. 近场气泡权：`inv_a = np.linalg.solve(R, a_near)`，归一化 `w = inv_a / (a_near.conj() @ inv_a)`。\n"
              "  3. 3D 声纹门控：先算余弦 `cos = np.dot(e, e_enroll)`，再经 `1.0 / (1.0 + np.exp(-12.0 * (cos - 0.5)))` 门控。\n"
              "验收命令：python micro_toys/toy12_spatial_tse_bubble.py --verify")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Ch.13/14/15 Micro-Toy 12: Near-Field Bubble & 3D Speaker Gate")
    ap.add_argument("--mode", choices=["baseline"], default="baseline")
    ap.add_argument("--break", dest="fault", choices=["farfield_model", "wrong_embedding"], default=None)
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()

    if args.verify:
        return run_verify(args.en)
    if args.student:
        return print_student(args.en)

    bub = distance_bubble_demo(use_farfield=(args.fault == "farfield_model"))
    gat = speaker_cosine_gate(wrong_embedding=(args.fault == "wrong_embedding"))

    if args.en:
        tag = f"BREAK:{args.fault}" if args.fault else "BASELINE"
        print(f"=== toy12 Near-Field Bubble & 3D Cosine Gate [{tag}] ===")
        print(f"{'Cue Mechanism':<24} | {'Near/Target vs Far/Int':<28} | {'Separation'}")
        print("-" * 74)
        print(f"{'0-deg 0.35m vs 5.0m':<24} | g_near={bub['g_near']:.3f}  g_far={bub['g_far']:.4f}   | SIR={bub['sir_out_db']:+.1f} dB")
        print(f"{'3D speaker cosine gate':<24} | cos={gat['cos_t']:.2f}/{gat['cos_i']:.2f} g={gat['gate_t']:.3f}/{gat['gate_i']:.3f} | ratio={gat['ratio_db']:+.1f} dB")
        if args.fault == "farfield_model":
            print("Diagnosis: Far-field plane waves cannot distinguish distance at 0 deg; distant interferer passes unattenuated.")
        elif args.fault == "wrong_embedding":
            print("Diagnosis: Wrong enrollment vector opens the gate for the interferer and suppresses the true target.")
        else:
            print("Takeaway: Wavefront curvature carves a near-field bubble at 0 deg, and 3D cosine gating locks onto target voice.")
    else:
        tag = f"故障注入:{args.fault}" if args.fault else "基线正常"
        print(f"=== toy12 近场距离气泡与 3D 声纹门控 [{tag}] ===")
        print(f"{'线索机制':<20} | {'目标 vs 干扰响应':<28} | {'分离指标'}")
        print("-" * 72)
        print(f"{'同向0度 0.35m对5.0m':<20} | 近={bub['g_near']:.3f}  远={bub['g_far']:.4f}        | SIR={bub['sir_out_db']:+.1f} dB")
        print(f"{'3D声纹单位球门控':<20} | cos={gat['cos_t']:.2f}/{gat['cos_i']:.2f} 门={gat['gate_t']:.3f}/{gat['gate_i']:.3f} | 门比={gat['ratio_db']:+.1f} dB")
        if args.fault == "farfield_model":
            print("故障诊断：远场平面波在 0° 对近人与远人完全盲视，同向远处干扰原样放行，距离气泡彻底失效。")
        elif args.fault == "wrong_embedding":
            print("故障诊断：注册声纹拿错后余弦门控倒挂，真目标被关门掐断，干扰人反被全额放行。")
        else:
            print("核心结论：利用球面波前曲率可在同向 0° 抠出近场气泡，叠加 3D 声纹余弦门控精准锁定目标人声。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
