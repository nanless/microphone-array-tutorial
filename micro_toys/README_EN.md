# Microphone Array Micro-Toys

🌐 [简体中文](README.md) ｜ **English**

`micro_toys/` provides **18 standalone, pure-NumPy teaching micro-toys** (`toy01`-`toy18`) plus a shared zero-dependency real-WAV loader ([`_real_audio.py`](_real_audio.py)) accompanying *Microphone Array Signal Processing: From First Principles to Industrial Practice*. Every script depends only on the Python standard library (including `wave`) and `numpy`, stays within 139-179 lines, keeps its core algorithm to 4-38 readable lines, and runs in under 1.5 seconds.

Use this directory to observe acoustic physics, quantitative contrasts, and classic implementation pitfalls directly in the terminal before working through full derivations or the comprehensive chapter verification code under [`codes/chapters/`](../codes/chapters/README_EN.md).

## 3-Step Workflow

Every script follows the same CLI workflow:

1. **Run the baseline**: Execute `--mode baseline` (default) to observe the sound physical configuration and hand-checkable metrics.
   ```bash
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --mode baseline --en
   ```
2. **Break it on purpose**: Inject a specific physics or coding fault via `--break <fault>` (flipped delay sign, dropped conjugation, keeping the CSM diagonal, uncompensated SRO drift, naive SI-SDR on silent targets, etc.) and inspect how the metrics collapse.
   ```bash
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --break mpdr_3deg --en
   ```
3. **Fill in and verify**: Run `--student` to locate the target function name and line range, clear its body, write your own implementation, and run `--verify` (exit code `0` on pass, non-zero on failure; `toy13`-`toy18` also accept `--math-check` as an alias).
   ```bash
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --student --en
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --verify --en
   ```

## Complete Catalog of 18 Micro-Toys

| # | Script | Chapter(s) | Core Physics Topic & Measured Contrast | Recommended `--break` Commands |
|---:|---|---|---|---|
| 01 | [`toy01_two_mic_align.py`](toy01_two_mic_align.py) | Quickstart / Ch.01 | Two-mic delay-and-sum alignment and `+3.01 dB` independent noise halving; flipped sign cancels the target, correlated noise removes the gain | `--break wrong_sign`, `--break correlated_noise` |
| 02 | [`toy02_steering_conjugate.py`](toy02_steering_conjugate.py) | Ch.02 | Steering vector conjugation `w^H a = 1.0000` vs dropped conjugate `w^T a = 0.0000` self-cancel and broadband linear phase | `--break drop_conj`, `--break phase_warp` |
| 03 | [`toy03_spatial_aliasing.py`](toy03_spatial_aliasing.py) | Ch.03 | 4-mic ULA spatial aliasing `0.00 dB` grating lobes and 3-frequency broadband debunking | `--break wide_spacing` |
| 04 | [`toy04_gcc_phat_vs_cc.py`](toy04_gcc_phat_vs_cc.py) | Ch.04 | GCC-PHAT sharp needle (zero error, FWHM `<= 2`) vs plain CC wide loaf and noisy deadband amplification | `--break no_phat`, `--break noisy_deadband` |
| 05 | [`toy05_music_spatial_smooth.py`](toy05_music_spatial_smooth.py) | Ch.04 | 4-mic coherent source (`-20 deg` / `+25 deg`) MUSIC rank collapse, `eigh` ascending slice bug, and 2-line forward smoothing | `--break coherent_sources`, `--break wrong_order` |
| 06 | [`toy06_mvdr_self_cancel.py`](toy06_mvdr_self_cancel.py) | Ch.05 | Noise-only MVDR (`-0.03 dB`) vs 30 dB MPDR 3-deg self-cancellation (`-23.25 dB`) and zero-loading WNG collapse (`-22.22 dB`) | `--break mpdr_3deg`, `--break zero_loading` |
| 07 | [`toy07_aec_pbfdaf_doubletalk.py`](toy07_aec_pbfdaf_doubletalk.py) | Ch.06 | 90-deg raw subtraction (`+3.01 dB`), 4-point FFT overlap-save (`[7.0, 10.0]` vs wrong first half `[9.0, 4.0]`), and NLMS double-talk kick (`0.5 -> 5.5`) | `--break keep_first_half`, `--break no_dtd` |
| 08 | [`toy08_wpe_irls_guard.py`](toy08_wpe_irls_guard.py) | Ch.07 | WPE IRLS variance weighting (`5.25 -> 0.50`) and speech over-cancellation when guard delay Delta is too small | `--break delta1`, `--break no_weighting` |
| 09 | [`toy09_ica_kurtosis_perm.py`](toy09_ica_kurtosis_perm.py) | Ch.08 | ICA max-kurtosis rotation (`36.9 deg`), Gaussian unidentifiability, and cross-band permutation alignment | `--break perm_swap`, `--break gaussian_source` |
| 10 | [`toy10_kf_pf_circular.py`](toy10_kf_pf_circular.py) | Ch.09 | Kalman trust seesaw, systematic particle resampling, and circular mean at +-179 deg preventing 180-deg flip | `--break linear_mean_179`, `--break no_resample` |
| 11 | [`toy11_realtime_three_killers.py`](toy11_realtime_three_killers.py) | Ch.10 / 06 / 13 | Real-time three killers: WOLA latency, 100 ppm SRO high-frequency nulling, and BF-before-AEC path jump | `--break sro_100ppm`, `--break bf_before_aec` |
| 12 | [`toy12_spatial_tse_bubble.py`](toy12_spatial_tse_bubble.py) | Ch.13 / 14 / 15 | Near-field spherical-wave acoustic bubble vs far-field failure and 3D speaker cosine gating | `--break farfield_model`, `--break wrong_embedding` |
| 13 | [`toy13_acoustic_imaging_clean_sc.py`](toy13_acoustic_imaging_clean_sc.py) | Ch.12 | 64-mic Vogel golden-angle spiral, CSM diagonal removal (DR), and CLEAN-SC: baseline PSF PSLR `+21.32 dB`, weak-source contrast `+108.21 dB`, CLEAN-SC dynamic range `+90.07 dB`; keeping the diagonal drops contrast to `+2.58 dB`, 4-spoke periodic grid drops PSLR to `+4.44 dB` | `--break no_dr`, `--break wrong_golden_angle` |
| 14 | [`toy14_distributed_danse_sro.py`](toy14_distributed_danse_sro.py) | Ch.13 | 3-node (2 mics/node) `Q=1` distributed DANSE and online DWACD `+100 ppm` SRO tracking: baseline estimates `+100.11 ppm`, coherence `1.0000`, SINR `+18.19 dB` (`0.00 dB` gap vs centralized MWF); uncompensated SRO drops SINR to `+4.43 dB`, missing cross-conjugate collapses it to `-3.92 dB` | `--break sro_uncompensated`, `--break wrong_cross_conj` |
| 15 | [`toy15_diff_mvdr_wng.py`](toy15_diff_mvdr_wng.py) | Ch.05 | 8-mic compact ULA (`d=2 cm`, `f=400 Hz`) `O(M)` eigendomain bisection WNG-constrained MVDR: baseline `delta*=1.74381` pins `WNG=+0.00 dB` and SINR `+22.01 dB`; uncapped WNG plunges to `-49.12 dB` (SINR `-4.15 dB`), 3-deg MPDR mismatch drops target gain to `-16.13 dB` | `--break no_wng_cap`, `--break mpdr_mismatch` |
| 16 | [`toy16_upit_graph_pit.py`](toy16_upit_graph_pit.py) | Ch.08 / 15 | 3-speaker `3!` uPIT permutation matching and dual-mode silence-aware loss: baseline matches `(2, 0, 1)` at `+21.88 dB` SI-SDR with target-absent grad norm `8.68` (`-120.00 dB` leak); fixed order drops to `-56.16 dB`, naive SI-SDR on silence spikes grad norm to `8599.89` (`-16.70 dB` leak) | `--break naive_sisdr_silent`, `--break fixed_order` |
| 17 | [`toy17_causal_streaming_cache.py`](toy17_causal_streaming_cache.py) | Ch.10 | Strictly causal dilated Conv1D + GRU explicit shift cache: baseline stream-vs-batch max error `0.000e+00` (`< 1e-12`), zero future leak; chunk cache reset pushes error to `0.489` (boundary jump ratio `2.263`), symmetric padding leaks `0.5076` from future frames | `--break reset_cache`, `--break noncausal_pad` |
| 18 | [`toy18_flow_matching_ode.py`](toy18_flow_matching_ode.py) | Ch.07 / 08 | Straight-line OT-CFM (Rectified Flow) and Euler ODE sampling: baseline `1-NFE` MSE `0.0002` (`5/20-NFE` `< 0.0001`); negated ODE sign blows `20-NFE` MSE up to `89.02`, curved path pushes `1-NFE` MSE to `156.69` (`20-NFE` `0.0896`) | `--break reverse_sign`, `--break high_curvature_1step` |

## Re-Running Micro-Toys on Real Physical Recordings (`--mode real` / `--real-wav`)

All 18 scripts accept real physical PCM WAV recordings instead of synthetic waveforms, with two clear CLI patterns:

- **`toy01`-`toy12`**: Support both `--mode real` (auto-selecting a built-in real recording from the repository) and `--real-wav <path>` (loading a specific PCM WAV clip and automatically enabling real-audio mode), combinable with `--break <fault>`. All 12 scripts search [`micro_toys/real_samples/`](real_samples/NOTICE.txt) first; if unavailable, `toy01`-`toy06` fall back to [`assets/readme/cases/locata/before.wav`](../assets/readme/cases/locata/before.wav) and DEMAND recordings, while `toy07`-`toy12` fall back to scenario-matched clips under [`assets/real_audio_clinic/audio/`](../assets/real_audio_clinic/NOTICE.txt) (such as `g06_dry_ref.wav`, `g06_reverb_1mic.wav`, `g07_sep_male_a.wav`, `g08_single_mic_moving.wav`, and `g09_clean_ref.wav`).
- **`toy13`-`toy18`**: Use the shared zero-dependency read-only loader [`_real_audio.py`](_real_audio.py) (stdlib `wave` + `numpy`, supporting 8/16/24/32-bit mono and multichannel PCM WAVs, returning `(sample_rate, float64_audio, provenance)` and printing a provenance line). Running `--mode baseline` automatically detects clips in [`micro_toys/real_samples/`](real_samples/NOTICE.txt) via `maybe_load_real_wav()`, or pass `--real-wav <path_or_name>` to target a specific recording.

### Search Priority in `_real_audio.py`

When `resolve_real_wav(name)` or `--real-wav <name>` runs, [`_real_audio.py`](_real_audio.py) resolves clips in the following strict order (supporting full paths, repository-relative paths, subpaths, and filename-stem prefixes):

1. **Direct path**: Checks the literal path, repository-root relative path, and `assets/readme/cases/<name>` (for example `locata/before.wav`).
2. **`micro_toys/real_samples/` (highest-priority built-in real sample pack)**: Ships **8 real 16 kHz PCM16 physical WAV clips** (~1.80 MiB total, searched first by all 18 toys), covering LOCATA Task 1 (`locata_t1_4ch.wav`, 4-ch), DEMAND OMEETING (`demand_omeeting_4ch.wav`, 4-ch), Microsoft AEC-Challenge real double-talk (`aec_dt_lpb.wav` / `aec_dt_mic.wav`), StoRM reverberant input (`wpe_reverb_real.wav`), LibriWASN 3 asynchronous smartphones with raw SRO preserved (`libriwasn_3phones_3ch.wav`, 3-ch), EPFL Pyramic 8-ch imaging subset (`ch12_pyramic_8ch.wav`), and Inria DREGON quadcopter ego-noise (`dregon_egonoise_4ch.wav`, 4-ch). Full checksums and licenses live in [`real_samples/MANIFEST.json`](real_samples/MANIFEST.json) and [`real_samples/NOTICE.txt`](real_samples/NOTICE.txt).
3. **`assets/real_audio_clinic/audio/` (Real Audio Listening Clinic)**: Real processed and reference WAV clips; full source provenance and licenses are listed in [`assets/real_audio_clinic/NOTICE.txt`](../assets/real_audio_clinic/NOTICE.txt).
4. **`assets/readme/cases/locata/` (LOCATA array recordings)**: Includes [`before.wav`](../assets/readme/cases/locata/before.wav) (48 kHz real array capture); attribution and license details live in [`assets/readme/cases/locata/NOTICE.txt`](../assets/readme/cases/locata/NOTICE.txt).
5. **`codes/chapters/ch02/real_audio/` (DEMAND ambient noise)**: Includes mono [`demand_nriver_ch01_10s.wav`](../codes/chapters/ch02/real_audio/demand_nriver_ch01_10s.wav) and 16-channel [`demand_nriver_16ch_10s.wav`](../codes/chapters/ch02/real_audio/demand_nriver_16ch_10s.wav), resolvable by prefix short name `demand_nriver_ch01.wav`; attribution lives in [`codes/chapters/ch02/real_audio/ATTRIBUTION.txt`](../codes/chapters/ch02/real_audio/ATTRIBUTION.txt).

### One-Line Real-Audio Commands

```bash
# toy01-toy12: run directly on micro_toys/real_samples/ or built-in recordings (combinable with --break)
.venv/bin/python micro_toys/toy01_two_mic_align.py --mode real --en
.venv/bin/python micro_toys/toy07_aec_pbfdaf_doubletalk.py --mode real --break no_dtd --en
.venv/bin/python micro_toys/toy08_wpe_irls_guard.py --mode real --real-wav micro_toys/real_samples/wpe_reverb_real.wav --en

# toy13-toy18: load real WAV clips via _real_audio.py by short name from real_samples/ or repo assets
.venv/bin/python micro_toys/toy13_acoustic_imaging_clean_sc.py --real-wav ch12_pyramic_8ch.wav --en
.venv/bin/python micro_toys/toy14_distributed_danse_sro.py --real-wav libriwasn_3phones_3ch.wav --en
.venv/bin/python micro_toys/toy17_causal_streaming_cache.py --real-wav locata_t1_4ch.wav --en
```

## Shared CLI Options

| Flag | Applies To | Behavior |
|---|---|---|
| `--mode baseline` | All 18 | Default mode; runs the sound configuration and prints metrics plus a one-line physical takeaway |
| `--mode real` | `toy01`-`toy12` | Auto-loads a real physical WAV from `micro_toys/real_samples/` or built-in repository recordings |
| `--real-wav <path>` | All 18 | Loads a specified real PCM WAV (`toy13`-`toy18` also resolve short names and prefixes via `_real_audio.py`) |
| `--break <fault>` | All 18 | Injects the named physics or coding fault and prints the degraded metrics with diagnosis |
| `--student` | All 18 | Prints fill-in exercise instructions, target function names, line ranges, and hints |
| `--verify` | All 18 | Runs built-in independent physical assertions (exit code `0` on pass, non-zero on failure) |
| `--math-check` | `toy13`-`toy18` | Alias for `--verify` covering math assertions and positive-exponent steering conventions |
| `--en` | All 18 | Outputs English-only text with zero CJK or full-width punctuation characters |

## Automated Test Suite

The following command runs `test_micro_toys_part1.py`, `test_micro_toys_part2.py`, and `test_micro_toys_v3.py` (19 unit tests covering all 18 scripts, baseline-vs-fault physics contrasts, positive-exponent steering conventions, `--en` purity, and `_real_audio.py` WAV loading):

```bash
.venv/bin/python -m unittest discover -s tests -p 'test_micro_toys*.py' -v
```
