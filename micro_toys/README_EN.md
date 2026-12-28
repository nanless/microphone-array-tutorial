# Microphone Array Micro-Toys

🌐 [简体中文](README.md) ｜ **English**

`micro_toys/` provides **12 standalone, pure-NumPy teaching micro-toys** accompanying *Microphone Array Signal Processing: From First Principles to Industrial Practice*. Every script depends only on the Python standard library and `numpy`, stays within 90-160 lines, keeps its core algorithm to 5-15 readable lines, and runs in under one second.

Use this directory to see acoustic physics and classic implementation pitfalls directly in the terminal before diving into full derivations or the comprehensive chapter verification code under `codes/chapters/`.

## 3-Step Workflow

Every script shares the same CLI contract:

1. **Run the baseline**: Execute `--mode baseline` (default) to observe the expected physical behavior and hand-checkable metrics.
   ```bash
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --mode baseline --en
   ```
2. **Break it on purpose**: Inject a specific physics or coding fault via `--break <fault>` (flipped delay sign, dropped conjugation, un-smoothed coherent MUSIC, 3 deg MPDR mismatch, etc.) and inspect how the metrics collapse.
   ```bash
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --break mpdr_3deg --en
   ```
3. **Fill in and verify**: Run `--student` to locate the 5-15 core lines to rewrite yourself, clear that function body, implement your own version, and run `--verify` (exit code `0` on pass, non-zero on failure).
   ```bash
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --student --en
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --verify --en
   ```

## Complete Catalog of 12 Micro-Toys

| # | Script | Chapter(s) | Core Topic | Recommended `--break` Commands |
|---:|---|---|---|---|
| 01 | [`toy01_two_mic_align.py`](toy01_two_mic_align.py) | Quickstart / Ch.01 | Two-mic delay-and-sum alignment and `+3.01 dB` independent noise halving | `--break wrong_sign`, `--break correlated_noise` |
| 02 | [`toy02_steering_conjugate.py`](toy02_steering_conjugate.py) | Ch.02 | Steering vector conjugation `w^H a = 1` vs `w^T a = 0` self-cancel and broadband linear phase | `--break drop_conj`, `--break phase_warp` |
| 03 | [`toy03_spatial_aliasing.py`](toy03_spatial_aliasing.py) | Ch.03 | 4-mic ULA spatial aliasing grating lobes and 3-frequency broadband debunking | `--break wide_spacing` |
| 04 | [`toy04_gcc_phat_vs_cc.py`](toy04_gcc_phat_vs_cc.py) | Ch.04 | GCC-PHAT sharp needle vs plain CC wide loaf and noisy deadband amplification | `--break no_phat`, `--break noisy_deadband` |
| 05 | [`toy05_music_spatial_smooth.py`](toy05_music_spatial_smooth.py) | Ch.04 | 4-mic coherent MUSIC rank collapse, `eigh` ascending slice bug, and 2-line forward smoothing | `--break coherent_sources`, `--break wrong_order` |
| 06 | [`toy06_mvdr_self_cancel.py`](toy06_mvdr_self_cancel.py) | Ch.05 | Noise-only MVDR vs 30 dB MPDR 3-deg self-cancellation (`-23.25 dB`) and diagonal loading | `--break mpdr_3deg`, `--break zero_loading` |
| 07 | [`toy07_aec_pbfdaf_doubletalk.py`](toy07_aec_pbfdaf_doubletalk.py) | Ch.06 | AEC phase mismatch, 4-point FFT overlap-save, and NLMS double-talk divergence | `--break keep_first_half`, `--break no_dtd` |
| 08 | [`toy08_wpe_irls_guard.py`](toy08_wpe_irls_guard.py) | Ch.07 | WPE IRLS variance weighting (`5.25 -> 0.50`) and prediction guard delay Delta | `--break delta1`, `--break no_weighting` |
| 09 | [`toy09_ica_kurtosis_perm.py`](toy09_ica_kurtosis_perm.py) | Ch.08 | ICA max-kurtosis rotation (`36.9 deg`) and cross-band permutation alignment | `--break perm_swap`, `--break gaussian_source` |
| 10 | [`toy10_kf_pf_circular.py`](toy10_kf_pf_circular.py) | Ch.09 | Kalman trust seesaw, systematic particle resampling, and circular mean at +-179 deg | `--break linear_mean_179`, `--break no_resample` |
| 11 | [`toy11_realtime_three_killers.py`](toy11_realtime_three_killers.py) | Ch.10 / 06 / 13 | Real-time three killers: WOLA delay, 100 ppm SRO drift, and BF-before-AEC jump | `--break sro_100ppm`, `--break bf_before_aec` |
| 12 | [`toy12_spatial_tse_bubble.py`](toy12_spatial_tse_bubble.py) | Ch.13 / 14 / 15 | Near-field acoustic bubble vs far-field failure and 3D speaker cosine gating | `--break farfield_model`, `--break wrong_embedding` |

## Shared CLI Options

| Flag | Behavior |
|---|---|
| `--mode baseline` | Default mode; runs the sound configuration and prints metrics plus a one-line physical takeaway |
| `--break <fault>` | Injects the named physics or coding fault and prints the degraded metrics with diagnosis |
| `--student` | Prints fill-in exercise instructions, target function lines, and hints |
| `--verify` | Runs built-in independent physical assertions (exit code `0` on pass, non-zero on failure) |
| `--en` | Outputs English-only text with zero CJK or full-width punctuation characters |

## Automated Test Suite

```bash
.venv/bin/python -m unittest discover -s tests -p 'test_micro_toys*.py' -v
```
