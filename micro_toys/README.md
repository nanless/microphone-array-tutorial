# 麦克风阵列微玩具（Micro-Toys）

🌐 **简体中文** ｜ [English](README_EN.md)

`micro_toys/` 收录与《麦克风阵列信号处理：从入门到工业实践》配套的 **18 个纯 NumPy 教学微玩具**（`toy01`～`toy18`）与 1 个共享真实音频只读加载器 [`_real_audio.py`](_real_audio.py)。全部脚本仅依赖 Python 标准库（含 `wave`）与 `numpy`，单文件控制在 139～179 行，核心算法保持 4～38 行可读实现，单次运行耗时通常低于 1.5 秒。

本目录用于让读者先在终端里直接观察物理现象、数值反差与典型编码缺陷，再回到教材正文推导公式，与 [`codes/chapters/`](../codes/chapters/README.md) 中面向全书复现与严格契约验收的参考代码库互不重叠。

## 三步上手方法

全部 18 个脚本遵循一致的命令行交互流程，建议按以下三步逐个完成：

1. **跑通基线（Baseline）**：先运行默认 `--mode baseline`，记录正常物理配置下的对比指标与物理结论。
   ```bash
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --mode baseline
   ```
2. **一键破坏（Break）**：用 `--break <fault>` 主动注入典型物理或实现缺陷（如写反时延符号、漏写复共轭、保留 CSM 主对角线、未补偿采样率偏移、目标缺席时直接套用传统 SI-SDR 等），观察崩塌后的数字与故障诊断。
   ```bash
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --break mpdr_3deg
   ```
3. **挖空重写与自检（Student & Verify）**：运行 `--student` 查看目标核心函数名与行号提示，清空函数体自行重写后，运行 `--verify` 一键核验（返回码 `0` 表示全部物理断言通过；`toy13`～`toy18` 同时接受 `--math-check` 等价别名）。
   ```bash
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --student
   .venv/bin/python micro_toys/toy06_mvdr_self_cancel.py --verify
   ```

如需纯英文终端输出，在任意命令末尾追加 `--en` 即可。

## 全部 18 个微玩具清单

| 编号 | 脚本文件 | 对应章节 | 核心物理主题与实测反差 | 推荐破坏命令（`--break`） |
|---:|---|---|---|---|
| 01 | [`toy01_two_mic_align.py`](toy01_two_mic_align.py) | 入门前哨 / 第 1 章 | 两麦延迟对齐平均与 `+3.01 dB` 独立噪声减半；符号写反触发目标自消，相关噪声使增益归零 | `--break wrong_sign`、`--break correlated_noise` |
| 02 | [`toy02_steering_conjugate.py`](toy02_steering_conjugate.py) | 第 2 章 | 导向矢量共轭内积 `w^H a = 1.0000` 与漏共轭 `w^T a = 0.0000` 自消、宽带线性相位对齐 | `--break drop_conj`、`--break phase_warp` |
| 03 | [`toy03_spatial_aliasing.py`](toy03_spatial_aliasing.py) | 第 3 章 | 4 麦均匀线阵空间混叠 `0.00 dB` 等高栅瓣与三频宽带平均打假 | `--break wide_spacing` |
| 04 | [`toy04_gcc_phat_vs_cc.py`](toy04_gcc_phat_vs_cc.py) | 第 4 章 | 低频占优语音下 GCC-PHAT 细针（零误差、半高宽 `<= 2`）、普通 CC 宽馒头与纯噪死频段放大 | `--break no_phat`、`--break noisy_deadband` |
| 05 | [`toy05_music_spatial_smooth.py`](toy05_music_spatial_smooth.py) | 第 4 章 | 4 麦相干源（`-20°` / `+25°`）MUSIC 秩坍缩、`eigh` 升序切片反转与 2 行前向空间平滑 | `--break coherent_sources`、`--break wrong_order` |
| 06 | [`toy06_mvdr_self_cancel.py`](toy06_mvdr_self_cancel.py) | 第 5 章 | 纯噪 MVDR（`-0.03 dB`）vs 30 dB 含目标 MPDR 偏 3° 自消（`-23.25 dB`）与零对角加载 WNG 坍塌（`-22.22 dB`） | `--break mpdr_3deg`、`--break zero_loading` |
| 07 | [`toy07_aec_pbfdaf_doubletalk.py`](toy07_aec_pbfdaf_doubletalk.py) | 第 6 章 | 90° 直接相减功率翻倍（`+3.01 dB`）、4 点 FFT 重叠保留（`[7.0, 10.0]` vs 误留前半块 `[9.0, 4.0]`）与 NLMS 双讲权重踢飞（`0.5 -> 5.5`） | `--break keep_first_half`、`--break no_dtd` |
| 08 | [`toy08_wpe_irls_guard.py`](toy08_wpe_irls_guard.py) | 第 7 章 | WPE 迭代重加权方差估计（`5.25 -> 0.50`）与保护延迟 $\Delta$ 过小致直达语音过消 | `--break delta1`、`--break no_weighting` |
| 09 | [`toy09_ica_kurtosis_perm.py`](toy09_ica_kurtosis_perm.py) | 第 8 章 | ICA 最大峰度旋转（`36.9°`）、高斯源不可分与跨频带排列对齐 | `--break perm_swap`、`--break gaussian_source` |
| 10 | [`toy10_kf_pf_circular.py`](toy10_kf_pf_circular.py) | 第 9 章 | 卡尔曼信任跷跷板、粒子系统重采样防退化与 $\pm 179^\circ$ 圆周均值防 180° 甩飞 | `--break linear_mean_179`、`--break no_resample` |
| 11 | [`toy11_realtime_three_killers.py`](toy11_realtime_three_killers.py) | 第 10 / 6 / 13 章 | 实时三大杀手：WOLA 算法延迟、100 ppm 采样率偏移致高频归零与先波束后 AEC 路径突变 | `--break sro_100ppm`、`--break bf_before_aec` |
| 12 | [`toy12_spatial_tse_bubble.py`](toy12_spatial_tse_bubble.py) | 第 13 / 14 / 15 章 | 近场球面波声学气泡 vs 远场平面波模型失效与三维声纹余弦门控 | `--break farfield_model`、`--break wrong_embedding` |
| 13 | [`toy13_acoustic_imaging_clean_sc.py`](toy13_acoustic_imaging_clean_sc.py) | 第 12 章 | 64 麦 Vogel 黄金角螺旋阵、CSM 去对角（DR）与 CLEAN-SC 剥离：基线 PSF PSLR `+21.32 dB`、弱源峰底比 `+108.21 dB`、CLEAN-SC 动态范围 `+90.07 dB`；不去对角峰底比跌至 `+2.58 dB`，4 辐条规则布阵 PSLR 跌至 `+4.44 dB` | `--break no_dr`、`--break wrong_golden_angle` |
| 14 | [`toy14_distributed_danse_sro.py`](toy14_distributed_danse_sro.py) | 第 13 章 | 3 节点（每节点 2 麦）`Q=1` 分布式 DANSE 与在线 DWACD `+100 ppm` SRO 补偿：基线估计 `+100.11 ppm`、跨节点相干度 `1.0000`、SINR `+18.19 dB`（与集中式 MWF 差距 `0.00 dB`）；未补偿跌至 `+4.43 dB`，互谱漏共轭发散至 `-3.92 dB` | `--break sro_uncompensated`、`--break wrong_cross_conj` |
| 15 | [`toy15_diff_mvdr_wng.py`](toy15_diff_mvdr_wng.py) | 第 5 章 | 8 麦紧间距（`d=2 cm`、`f=400 Hz`）`O(M)` 特征域二分搜索 WNG 约束稳健 MVDR：基线 `delta*=1.74381` 锁定 `WNG=+0.00 dB`、输出 SINR `+22.01 dB`；无约束 WNG 跌至 `-49.12 dB`（SINR `-4.15 dB`），含目标 MPDR 3° 失配目标增益跌至 `-16.13 dB` | `--break no_wng_cap`、`--break mpdr_mismatch` |
| 16 | [`toy16_upit_graph_pit.py`](toy16_upit_graph_pit.py) | 第 8 / 15 章 | 3 说话人 `3!` uPIT 排列匹配与目标缺席双态静音感知损失：基线匹配 `(2, 0, 1)`、平均 SI-SDR `+21.88 dB`、静音梯度范数 `8.68`（残留 `-120.00 dB`）；固定顺序跌至 `-56.16 dB`，传统 SI-SDR 静音梯度飙至 `8599.89`（残留 `-16.70 dB`） | `--break naive_sisdr_silent`、`--break fixed_order` |
| 17 | [`toy17_causal_streaming_cache.py`](toy17_causal_streaming_cache.py) | 第 10 章 | 严格因果扩张 Conv1D + GRU 显式移位状态缓存：基线流式与整句最大误差 `0.000e+00`（`< 1e-12`）、未来帧泄漏 `0.0000`；分块清缓存误差升至 `0.489`（边界跳变比 `2.263`），对称补零未来帧泄漏 `0.5076` | `--break reset_cache`、`--break noncausal_pad` |
| 18 | [`toy18_flow_matching_ode.py`](toy18_flow_matching_ode.py) | 第 7 / 8 章 | 直线条件流匹配（OT-CFM / Rectified Flow）与 Euler ODE 少步采样：基线直线流 `1-NFE` MSE `0.0002`（`5/20-NFE` `< 0.0001`）；积分反号 `20-NFE` MSE 升至 `89.02`，高曲率轨道 `1-NFE` MSE 飙至 `156.69`（`20-NFE` `0.0896`） | `--break reverse_sign`、`--break high_curvature_1step` |

## 用真实物理录音复跑微玩具（`--mode real` / `--real-wav`）

全部 18 个脚本均支持脱离纯合成波形、直接接入真实物理 WAV 录音复跑对比，但两批脚本的命令行入口有所区分：

- **`toy01`～`toy12`**：直接支持 `--mode real`（自动选取仓内默认真实录音）以及 `--real-wav <路径>`（指定任意本地 PCM WAV，同时自动启用真实录音模式），并可与 `--break <fault>` 组合观察真实语音上的故障退化。全部 12 个脚本均优先读取 [`micro_toys/real_samples/`](real_samples/NOTICE.txt) 中的真实物理 WAV；未命中时，`toy01`～`toy06` 回落至 [`assets/readme/cases/locata/before.wav`](../assets/readme/cases/locata/before.wav) 与 DEMAND 实测录音，`toy07`～`toy12` 回落至 [`assets/real_audio_clinic/audio/`](../assets/real_audio_clinic/NOTICE.txt) 中与各自场景匹配的真实语音（如 `g06_dry_ref.wav`、`g06_reverb_1mic.wav`、`g07_sep_male_a.wav`、`g08_single_mic_moving.wav`、`g09_clean_ref.wav`）。
- **`toy13`～`toy18`**：统一调用共享零依赖只读加载器 [`_real_audio.py`](_real_audio.py)（仅用标准库 `wave` 与 `numpy`，支持 8/16/24/32-bit PCM 单通道与多通道 WAV，返回 `(sample_rate, float64_audio, provenance)` 并在终端打印音频溯源标签）。运行 `--mode baseline` 时会自动通过 `maybe_load_real_wav()` 检测 [`micro_toys/real_samples/`](real_samples/NOTICE.txt) 中的真实物理 WAV，也可传入 `--real-wav <路径或短名>` 显式指定任意录音。

### `_real_audio.py` 与仓内真实样本检索优先级

当调用 `resolve_real_wav(name)` 或 `--real-wav <name>` 时，[`_real_audio.py`](_real_audio.py) 按以下严格顺序解析音频文件（支持完整路径、相对仓库根路径、子路径或文件名前缀短名）：

1. **直接路径**：先查绝对/相对当前目录路径，再查仓库根目录下的相对路径及 `assets/readme/cases/<name>`（如 `locata/before.wav`）。
2. **`micro_toys/real_samples/`（最高优先级仓内真实多麦样本目录）**：内置 **8 个 16 kHz PCM16 真实物理录音**（共约 1.80 MiB，全部 18 个脚本优先从此目录自动检测），涵盖 LOCATA Task 1（`locata_t1_4ch.wav`，4 麦）、DEMAND OMEETING（`demand_omeeting_4ch.wav`，4 麦）、Microsoft AEC-Challenge 真实双讲配对（`aec_dt_lpb.wav` / `aec_dt_mic.wav`）、StoRM 官方混响输入（`wpe_reverb_real.wav`）、LibriWASN 3 部异步手机原始 SRO 实录（`libriwasn_3phones_3ch.wav`，3 通道）、EPFL Pyramic 声学成像 8 通道子集（`ch12_pyramic_8ch.wav`）与 Inria DREGON 四旋翼飞行自噪声（`dregon_egonoise_4ch.wav`，4 麦）；完整校验和与许可见 [`real_samples/MANIFEST.json`](real_samples/MANIFEST.json) 与 [`real_samples/NOTICE.txt`](real_samples/NOTICE.txt)。
3. **`assets/real_audio_clinic/audio/`（真实音频听诊室）**：仓内真实处理与对照 WAV，来源与许可记录在 [`assets/real_audio_clinic/NOTICE.txt`](../assets/real_audio_clinic/NOTICE.txt)。
4. **`assets/readme/cases/locata/`（LOCATA 实测阵列录音）**：如 [`before.wav`](../assets/readme/cases/locata/before.wav)（48 kHz 实录阵列语音），许可与归属见 [`assets/readme/cases/locata/NOTICE.txt`](../assets/readme/cases/locata/NOTICE.txt)。
5. **`codes/chapters/ch02/real_audio/`（DEMAND 实测环境噪声）**：包含单通道 [`demand_nriver_ch01_10s.wav`](../codes/chapters/ch02/real_audio/demand_nriver_ch01_10s.wav) 与 16 通道 [`demand_nriver_16ch_10s.wav`](../codes/chapters/ch02/real_audio/demand_nriver_16ch_10s.wav)，支持前缀短名 `demand_nriver_ch01.wav` 自动匹配，归属见 [`codes/chapters/ch02/real_audio/ATTRIBUTION.txt`](../codes/chapters/ch02/real_audio/ATTRIBUTION.txt)。

### 一键实跑示例

```bash
# toy01–toy12：一键在 micro_toys/real_samples/ 或仓内真实录音上复跑（可叠加 --break）
.venv/bin/python micro_toys/toy01_two_mic_align.py --mode real
.venv/bin/python micro_toys/toy07_aec_pbfdaf_doubletalk.py --mode real --break no_dtd
.venv/bin/python micro_toys/toy08_wpe_irls_guard.py --mode real --real-wav micro_toys/real_samples/wpe_reverb_real.wav

# toy13–toy18：经 _real_audio.py 按短名加载 real_samples/ 或其他仓内真实物理 WAV
.venv/bin/python micro_toys/toy13_acoustic_imaging_clean_sc.py --real-wav ch12_pyramic_8ch.wav
.venv/bin/python micro_toys/toy14_distributed_danse_sro.py --real-wav libriwasn_3phones_3ch.wav
.venv/bin/python micro_toys/toy17_causal_streaming_cache.py --real-wav locata_t1_4ch.wav
```

## 统一 CLI 选项速查

| 参数 | 适用脚本 | 作用 |
|---|---|---|
| `--mode baseline` | 全部 18 个 | 默认模式，运行正确物理配置并打印指标对比表与物理结论 |
| `--mode real` | `toy01`～`toy12` | 自动加载 `micro_toys/real_samples/` 或仓内默认真实物理 WAV 并运行对比 |
| `--real-wav <path>` | 全部 18 个 | 指定真实 PCM WAV 路径（`toy13`～`toy18` 经 `_real_audio.py` 同时支持短名与前缀匹配） |
| `--break <fault>` | 全部 18 个 | 注入指定物理或编码故障，输出指标崩塌数字与诊断说明 |
| `--student` | 全部 18 个 | 打印挖空练习指引，标明核心函数名、行号区间与实现提示 |
| `--verify` | 全部 18 个 | 运行内置独立物理断言；全部通过返回码 `0`，失败返回非 `0` |
| `--math-check` | `toy13`～`toy18` | 与 `--verify` 等价的数学与正指数导向矢量约定复核入口 |
| `--en` | 全部 18 个 | 切换纯英文终端输出（零汉字与全角标点） |

## 批量自动化测试

以下命令统一执行 `test_micro_toys_part1.py`、`test_micro_toys_part2.py` 与 `test_micro_toys_v3.py`（共 19 项单元测试，覆盖全部 18 个微玩具的基线、故障反差、正指数约定、英文纯度及 `_real_audio.py` 真实 WAV 读取）：

```bash
.venv/bin/python -m unittest discover -s tests -p 'test_micro_toys*.py' -v
```
