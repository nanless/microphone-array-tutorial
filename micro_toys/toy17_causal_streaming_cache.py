#!/usr/bin/env python3
"""Toy 17 (Ch.10): Causal Dilated Conv1D + GRU Explicit State Cache (Batch == Stream Parity)."""
from __future__ import annotations

import argparse
import sys
import numpy as np

T_FRAMES, C_IN, H_DIM, K_SIZE, DILATION = 48, 4, 6, 3, 2


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def init_weights(seed: int = 2026) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    return {
        "Wc": rng.standard_normal((K_SIZE, C_IN, C_IN)) * 0.35, "bc": rng.standard_normal(C_IN) * 0.1,
        "Wz": rng.standard_normal((C_IN, H_DIM)) * 0.3, "Uz": rng.standard_normal((H_DIM, H_DIM)) * 0.25,
        "Wr": rng.standard_normal((C_IN, H_DIM)) * 0.3, "Ur": rng.standard_normal((H_DIM, H_DIM)) * 0.25,
        "Wh": rng.standard_normal((C_IN, H_DIM)) * 0.3, "Uh": rng.standard_normal((H_DIM, H_DIM)) * 0.25,
    }


# === CORE ALGORITHM (student fill-in target: 36 lines) ===
def gru_step(x_t: np.ndarray, h_prev: np.ndarray, p: dict[str, np.ndarray]) -> np.ndarray:
    """Single-frame GRU transition using explicit previous hidden state h_prev."""
    z = _sigmoid(x_t @ p["Wz"] + h_prev @ p["Uz"])
    r = _sigmoid(x_t @ p["Wr"] + h_prev @ p["Ur"])
    h_tilde = np.tanh(x_t @ p["Wh"] + (r * h_prev) @ p["Uh"])
    return (1.0 - z) * h_prev + z * h_tilde


def forward_batch(X: np.ndarray, p: dict[str, np.ndarray], noncausal: bool = False) -> np.ndarray:
    """Full-utterance dilated Conv1D + GRU (causal left-pad vs broken symmetric pad)."""
    T, C, L = X.shape[0], X.shape[1], (K_SIZE - 1) * DILATION
    pad_l, pad_r = (L // 2, L - L // 2) if noncausal else (L, 0)
    Xp = np.pad(X, ((pad_l, pad_r), (0, 0)), mode="constant")
    h, Y = np.zeros(H_DIM), np.zeros((T, H_DIM))
    for t in range(T):
        acc = p["bc"] + sum(Xp[t + k * DILATION] @ p["Wc"][k] for k in range(K_SIZE))
        h = gru_step(np.tanh(acc), h, p)
        Y[t] = h
    return Y


def forward_stream(X: np.ndarray, p: dict[str, np.ndarray], reset_every: int = 0) -> np.ndarray:
    """Frame-by-frame streaming inference with explicit shift cache (GTCRN style)."""
    T, C, L = X.shape[0], X.shape[1], (K_SIZE - 1) * DILATION
    conv_buf, h, Y = np.zeros((L, C)), np.zeros(H_DIM), np.zeros((T, H_DIM))
    for t in range(T):
        if reset_every > 0 and t > 0 and (t % reset_every == 0):
            conv_buf.fill(0.0)
            h.fill(0.0)
        window = np.vstack([conv_buf, X[t : t + 1]])
        acc = p["bc"] + sum(window[k * DILATION] @ p["Wc"][k] for k in range(K_SIZE))
        conv_buf = window[1:]
        h = gru_step(np.tanh(acc), h, p)
        Y[t] = h
    return Y


def make_features(real_wav: np.ndarray | None = None) -> np.ndarray:
    if real_wav is not None and len(real_wav) >= T_FRAMES * 16:
        spec = np.abs(np.fft.rfft(real_wav[: T_FRAMES * 16].reshape(T_FRAMES, 16), axis=1))[:, 1:5]
        X = np.log1p(spec * 20.0)
        return (X - np.mean(X)) / max(float(np.std(X)), 1e-6)
    rng, t = np.random.default_rng(7), np.linspace(0.0, 2.0 * np.pi, T_FRAMES)
    return np.column_stack([np.sin(t), np.cos(2 * t), np.sin(3 * t + 0.4), np.cos(t - 0.5)]) + 0.25 * rng.standard_normal((T_FRAMES, C_IN))


def evaluate_parity(fault: str | None = None, real_wav: np.ndarray | None = None) -> dict[str, float]:
    p, X = init_weights(), make_features(real_wav)
    noncausal, reset_every = (fault == "noncausal_pad"), (8 if fault == "reset_cache" else 0)
    y_batch = forward_batch(X, p, noncausal=noncausal)
    y_stream = forward_stream(X, p, reset_every=reset_every)

    X_fut = X.copy()
    X_fut[26] += 5.0
    future_leak = float(np.max(np.abs(forward_batch(X_fut, p, noncausal=noncausal)[24] - y_batch[24])))
    diffs = np.linalg.norm(np.diff(y_stream, axis=0), axis=1)
    click_ratio = float(np.mean(diffs[np.arange(7, T_FRAMES - 1, 8)]) / max(float(np.mean(diffs)), 1e-9))
    return {"max_err": float(np.max(np.abs(y_stream - y_batch))), "future_leak": future_leak, "click_ratio": click_ratio}


def run_verify(en: bool) -> int:
    base, rst, nc = evaluate_parity(None), evaluate_parity("reset_cache"), evaluate_parity("noncausal_pad")
    assert base["max_err"] < 1e-12 and base["future_leak"] == 0.0
    assert rst["max_err"] > 0.15 and rst["click_ratio"] > base["click_ratio"] + 0.3
    assert nc["future_leak"] > 0.05 and nc["max_err"] > 0.15
    print(f"[PASS] Toy 17 verified: stream==batch err={base['max_err']:.2e} (<1e-12), "
          f"reset_cache err={rst['max_err']:.3f}, noncausal leak={nc['future_leak']:.3f}." if en else
          f"[通过] Toy 17 验收通过：流式与整句误差 {base['max_err']:.2e} (<1e-12)，"
          f"清缓存误差 {rst['max_err']:.3f}，非因果未来泄漏 {nc['future_leak']:.3f}。")
    return 0


def print_student(en: bool) -> int:
    print(
        "=== Toy 17 Student Exercise (Ch.10) ===\n"
        "Target functions: gru_step, forward_batch & forward_stream [lines 27-61]\n"
        "Task: Implement causal left-padded dilated Conv1D + GRU and bit-exact streaming cache.\n"
        "Hints:\n"
        "  1. Causal dilated conv uses left-pad `L = (K - 1) * dilation` and zero right-pad.\n"
        "  2. Streaming keeps `conv_buf` of shape `(L, C)` and shifts `conv_buf = window[1:]` each frame.\n"
        "Verify: python micro_toys/toy17_causal_streaming_cache.py --verify --en"
        if en else
        "=== Toy 17 动手挖空练习（第 10 章）===\n"
        "目标函数：gru_step、forward_batch 与 forward_stream（第 27-61 行）\n"
        "任务：清空函数体，补全因果扩张 Conv1D + GRU 的整句前向与逐帧显式缓存流式推理。\n"
        "提示：\n"
        "  1. 严格因果扩张卷积只做左侧补零 `L = (K - 1) * dilation`，右侧补零必须为 0。\n"
        "  2. 流式推理维护 `(L, C)` 历史缓存 `conv_buf` 与隐状态 `h`，每帧后滚动 `conv_buf = window[1:]`。\n"
        "验收命令：python micro_toys/toy17_causal_streaming_cache.py --verify"
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Toy 17: Causal Dilated Conv1D + GRU Explicit Streaming Cache.")
    ap.add_argument("--mode", default="baseline", choices=["baseline"])
    ap.add_argument("--break", dest="fault", choices=["reset_cache", "noncausal_pad"], default=None)
    ap.add_argument("--real-wav", default=None)
    ap.add_argument("--math-check", action="store_true")
    ap.add_argument("--student", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--en", action="store_true")
    args = ap.parse_args()
    if args.student:
        return print_student(args.en)
    if args.verify or args.math_check:
        return run_verify(args.en)

    prov, wav = None, None
    from _real_audio import maybe_load_real_wav  # type: ignore
    loaded = maybe_load_real_wav(args.real_wav, target_len=T_FRAMES * 16, channel=0)
    if loaded is not None:
        _, wav, prov = loaded

    m, tag = evaluate_parity(args.fault, real_wav=wav), (args.fault or args.mode)
    if args.en:
        print(f"=== Toy 17: Causal Dilated Conv1D + GRU Cache [{tag}] ===")
        if prov:
            print(f"Real WAV source: {prov}")
        print(f"{'Metric':<28} | {'Value':>14}\n" + "-" * 46)
        print(f"{'Max |Stream - Batch|':<28} | {m['max_err']:>14.3e}")
        print(f"{'Future Frame Leakage':<28} | {m['future_leak']:>14.4f}")
        print(f"{'Boundary Jump Ratio':<28} | {m['click_ratio']:>14.3f}")
        msg = ("Diagnosis: Clearing conv/GRU cache at chunk boundaries causes periodic clicks and large batch drift."
               if args.fault == "reset_cache" else
               "Diagnosis: Symmetric padding peeks into future frames (leak > 0), breaking real-time causality."
               if args.fault == "noncausal_pad" else
               "Takeaway: Explicit conv/GRU state cache achieves < 1e-12 stream-vs-batch parity with zero future leak.")
        print(msg)
    else:
        print(f"=== Toy 17：因果扩张卷积 + GRU 显式状态缓存 [{tag}] ===")
        if prov:
            print(f"真实音频来源：{prov}")
        print(f"{'指标':<22} | {'数值':>14}\n" + "-" * 40)
        print(f"{'流式与整句最大误差':<20} | {m['max_err']:>14.3e}")
        print(f"{'未来帧扰动泄漏':<20} | {m['future_leak']:>14.4f}")
        print(f"{'分块边界跳变比':<20} | {m['click_ratio']:>14.3f}")
        msg = ("故障诊断：每块清空卷积与 GRU 缓存会在块边界产生周期咔哒跳变，且严重偏离整句推理。"
               if args.fault == "reset_cache" else
               "故障诊断：对称补零偷看未来帧，破坏严格因果性，在线流式与离线结果无法对齐。"
               if args.fault == "noncausal_pad" else
               "物理结论：显式维护扩张卷积移位缓存与 GRU 隐状态，逐帧流式与整句批推理误差 < 1e-12 且零未来泄漏。")
        print(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
