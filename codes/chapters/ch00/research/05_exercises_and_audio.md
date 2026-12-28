# 章节代码练习与音频实验

🌐 **简体中文** ｜ [English](../research_en/05_exercises_and_audio.md)

本手册按教科书章节顺序，集中索引全书 **360 道带稳定编号的纯 NumPy 代码练习**（`E00-01`–`E17-13`）、**1 套公开真实录音练习**（`R01`）、**32 套发布音频清单（共 283 段 WAV）** 与附录 B 的 17 道综合实战题，同时衔接配套的 **12 组 53 段真实音频听诊素材**、**7 个浏览器交互实验室**与 **12 个纯 NumPy 教学微玩具**。建议学习节奏为：**先纸笔手算推导 → 再运行脚本复算 → 最后按同增益试听对照**。

## 1. 五分钟快速上手：安全试听与复算指南

在播放任何试听样本或复算数值指标前，请先了解以下三条基本约定：

1. **安全音量与固定电平**：每组音频共享唯一的导出增益（`common_export_gain`，峰值通常不超过 0.8），不做单文件峰值归一化或响度匹配，网页播放器一律禁用自动播放。**试听前请先调低设备音量**，并在同组对照文件间保持音量固定，不要为了听清残差临时拉高音量。多声道 WAV（3/4/6/16 通道）在浏览器中可能被自动下混，做通道分析时请直接用 Python 读取原始多声道文件。
2. **三类音频的证据边界**：全书 283 段 WAV 分为三类——① **261 段数学合成对照音频**（主清单 109 段 + 分章 29 套独立清单 152 段），用于孤立验证单一算法机理，不能替代自然语音可懂度或主观听测；② **4 段公开真实同步录音**（`R01`，DEMAND NRIVER，CC BY-SA 3.0），不含干净语音真值，仅用于核验真实阵列通道交叉项；③ **18 段隔离环境房间仿真白噪声**（附录 B，`pyroomacoustics==0.10.0`），用于配对分析 DRR、$T_{20}$ 与 SRP-PHAT 定位误差。
3. **三层数值对账原则**：各音频清单分别记录量化前的**解析期望**、**未量化浮点分量**与编码为 PCM16 后重新读回的**实际 PCM 指标**（按最近偶数舍入、无抖动或自动限幅，除以 32768 解码），三者互不混用；精确 64 位整数能量分子 $E$、分母 $D$ 与完整源文件摘要均保存在各自的 `MANIFEST.json` 中，正文表格只保留 3–4 位有效数字便于阅读。

> **音频口径与只读复算提示**
>
> 所有音频生成器均复用 [`io_contracts.py`](../io_contracts.py) 的统一只读守卫：附加 `--check` 参数时只在内存中完整重算并逐字节比对磁盘文件与清单摘要，**不会修改或覆写已有资产**。各章正文 `#eXX-YY` 处保留题干与折叠思路提示，全部 360 道标准习题的完整分步题解集中收录于 Layer 3 [独立题解卷](../../../../solutions/README.md)；本手册聚焦运行入口、核心物理指标、试听播放器与复现边界。

在仓库根目录执行以下三条入门命令，即可体验第 0 章数学练习、只读核验主音频清单并跑通全套代码单元测试：

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python codes/chapters/ch00/examples/generate_audio_samples.py --check
.venv/bin/python -m unittest discover -s tests -p 'test_codes*.py' -v
```

## 2. 全书 360 道代码练习（E00-01–E17-13）与 32 套音频清单总索引

### 2.1 练习入口总表（按教科书章节顺序）

全书 360 道代码题分布于 18 个分章入口与 9 个跨章/专题模块中（全部采用稳定题号，与附录 B 的综合题 1–17 各自独立）：

| 教科书章节 | 题号范围（题数） | 主要运行入口 | 本手册对应小节 |
|---|---|---|---|
| 第 0 章 数学与信号分析预备 | `E00-01`–`E00-16`（16） | [`chapter00_exercises.py`](../chapter00_exercises.py) | [§3](#3-第-0-章数学与信号分析预备e00-01e00-16图-84878889116123) |
| 第 1 章 问题定义与双耳线索 | `E01-01`–`E01-11`（11） | [`exercises_spatial.py`](../cross_chapter/exercises_spatial.py)（01–03）；[`chapter01_experiments.py`](../../ch01/chapter01_experiments.py)（04–11） | [§4](#4-第-1-章问题定义与双耳线索e01-01e01-11图-19091) |
| 第 2 章 声学传播与信号模型 | `E02-01`–`E02-20`（20）+ `R01` | 跨章空间核（01–08）；[`chapter02_experiments.py`](../../ch02/chapter02_experiments.py)（09–20） | [§5](#chapter-02-exercises) |
| 第 3 章 麦克风阵列几何 | `E03-01`–`E03-18`（18） | 跨章空间核（01–06）；[`coarray_covariance_exercise.py`](../../ch03/coarray_covariance_exercise.py)（07）；[`chapter03_experiments.py`](../../ch03/chapter03_experiments.py)（08–18） | [§6](#6-第-3-章麦克风阵列几何与标定e03-01e03-18图-810464793) |
| 第 4 章 声源定位 DOA | `E04-01`–`E04-24`（24） | 跨章空间核（01–07, 09–11）；[`doa_resolution_trials.py`](../../ch04/doa_resolution_trials.py)（08）；[`chapter04_experiments.py`](../../ch04/chapter04_experiments.py)（12–24） | [§7](#7-第-4-章声源定位-doae04-01e04-24图-11142848499495) |
| 第 5 章 波束形成 | `E05-01`–`E05-20`（20） | 跨章空间核（01–04）；[`chapter05_experiments.py`](../../ch05/chapter05_experiments.py)（05–17）；[`binaural_beamforming_demo.py`](../../ch05/examples/binaural_beamforming_demo.py)（18–20） | [§8](#8-第-5-章波束形成e05-01e05-20图-15175051689697) |
| 第 6 章 声学回声消除 AEC | `E06-01`–`E06-32`（32） | 跨章增强核（01–06, 11）；[`aec_algorithm_minicases.py`](../../ch06/aec_algorithm_minicases.py)（07）；[`aec_advanced_exercises.py`](../../ch06/aec_advanced_exercises.py)（08–10）；[`aec_affine_projection_demo.py`](../../ch06/aec_affine_projection_demo.py)（21–24）；[`chapter06_experiments.py`](../../ch06/chapter06_experiments.py)（12–20, 26–27, 29–32）；APA/参考音频核（25, 28） | [§9](#9-第-6-章声学回声消除-aece06-01e06-32图-18192527313452536998124) |
| 第 7 章 去混响与 WPE | `E07-01`–`E07-21`（21） | 跨章增强核（01–07）；[`chapter07_experiments.py`](../../ch07/chapter07_experiments.py)（08–21） | [§10](#10-第-7-章去混响与-wpee07-01e07-21图-2023547099100) |
| 第 8 章 多通道语音分离 | `E08-01`–`E08-27`（27） | 跨章增强核（01–09）；[`chapter08_experiments.py`](../../ch08/chapter08_experiments.py)（10–27） | [§11](#11-第-8-章多通道语音分离e08-01e08-27图-37385571101103) |
| 第 9 章 声源追踪 | `E09-01`–`E09-23`（23） | 跨章增强/时序核（01–05, 07–09）；[`tracking_crossing_dropout_demo.py`](../../ch09/tracking_crossing_dropout_demo.py)（06）；[`chapter09_experiments.py`](../../ch09/chapter09_experiments.py)（10–23） | [§12](#12-第-9-章声源追踪e09-01e09-23图-21395672104105125) |
| 第 10 章 实时工程与评测 | `E10-01`–`E10-28`（28） | 跨章工程/时序核（01–12, 14–17）；[`spectral_subtraction_demo.py`](../../ch10/spectral_subtraction_demo.py)（13）；[`chapter10_experiments.py`](../../ch10/chapter10_experiments.py)（18–28） | [§13](#13-第-10-章实时工程实现与故障恢复e10-01e10-28图-22243540575873106107) |
| 第 11 章 系统综合与选型 | `E11-01`–`E11-22`（22） | 跨章工程/时序核（01–09）；[`chapter11_experiments.py`](../../ch11/chapter11_experiments.py)（10–22） | [§14](#14-第-11-章系统综合与选型决策e11-01e11-22图-41425974108) |
| 第 12 章 声学成像与诊断 | `E12-01`–`E12-18`（18） | [`chapter12_exercises.py`](../../ch12/chapter12_exercises.py) | [§15](#15-第-12-章声学成像与噪声诊断e12-01e12-18图-626475109110) |
| 第 13 章 分布式无线阵列 | `E13-01`–`E13-21`（21） | [`chapter13_exercises.py`](../../ch13/chapter13_exercises.py) | [§16](#16-第-13-章分布式无线麦克风阵列e13-01e13-21图-6567111112) |
| 第 14 章 空间与可穿戴阵列 | `E14-01`–`E14-16`（16） | [`chapter14_exercises.py`](../../ch14/chapter14_exercises.py) | [§17](#17-第-14-章空间声场与可穿戴阵列e14-01e14-16图-7679113114) |
| 第 15 章 条件提取与日志 | `E15-01`–`E15-15`（15） | [`chapter15_exercises.py`](../../ch15/chapter15_exercises.py) | [§18](#18-第-15-章条件目标提取与多说话人日志e15-01e15-15图-8083115126) |
| 附录 A 符号、术语与陷阱 | `E16-01`–`E16-15`（15） | 跨章工程/空间核（01–05）；[`appendix_a_experiments.py`](../../appendix_a/appendix_a_experiments.py)（06–15） | [§19](#19-附录-a符号规范数值陷阱与加权最小二乘e16-01e16-15图-434460) |
| 附录 B 路线、排错与实战 | `E17-01`–`E17-13`（13）+ 综合 1–17 | 跨章工程核（01）；[`interpolation_exercise.py`](../../appendix_b/interpolation_exercise.py)（02）；[`appendix_b_experiments.py`](../../appendix_b/appendix_b_experiments.py)（03–13） | [§20](#appendix-b-exercises) |

> 跨章共享入口补充：[`spatial_precision_exercises.py`](../cross_chapter/spatial_precision_exercises.py)（`E02-07`、`E04-10`、`E05-03`）、[`spatial_model_exercises.py`](../cross_chapter/spatial_model_exercises.py)（`E02-08`、`E04-11`、`E05-04`、`E16-05`）、[`exercises_enhancement.py`](../cross_chapter/exercises_enhancement.py)、[`enhancement_step_exercises.py`](../cross_chapter/enhancement_step_exercises.py)（`E06-11`、`E07-06`、`E08-07`、`E08-08`）、[`enhancement_structure_exercises.py`](../cross_chapter/enhancement_structure_exercises.py)（`E07-07`、`E08-09`、`E09-09`）、[`tracking_time_exercises.py`](../cross_chapter/tracking_time_exercises.py)（`E09-07`、`E09-08`、`E10-15`、`E11-08`）、[`exercises_engineering.py`](../cross_chapter/exercises_engineering.py) 与 [`engineering_boundary_exercises.py`](../cross_chapter/engineering_boundary_exercises.py)（`E10-16`、`E10-17`、`E11-09`）。全书 **220 张编号图**（含导读 `00_overview.md` 中的 `图 29` 与 `图 181`–`图 182`、入门前哨 `00a_quickstart.md` 中的 `图 127`–`图 128` 与 `图 183`，以及 `fig127`–`fig180` 共 54 张教学直觉图与 `fig181`–`fig220` 共 40 张 2.0 直觉/机制图）的生成脚本索引见 [源码复现手册 §3](04_source_reproduction.md)。

### 2.2 32 套音频清单与 283 段 WAV 总索引

| 清单分组 | 清单数 | WAV 数 | 只读核验命令 |
|---|---:|---:|---|
| 主清单（[`ch00/audio/MANIFEST.json`](../audio/MANIFEST.json)，按章归档 27 组） | 1 | 109 | `.venv/bin/python codes/chapters/ch00/examples/generate_audio_samples.py --check` |
| 第 1～5 章独立清单（`binaural`, `spectral`, `stft`, `sweep`, `baseline`, `geometry`, `focus`, `reflection`, `binaural_beamforming`, `derivative`, `phase`） | 11 | 44 | 各章 `generate_*` / `binaural_beamforming_demo` 加 `--check` |
| 第 6～11 章独立清单（`apa`, `reference`, `delay`, `mint`, `css`, `gss`, `mask`, `moving`, `tracking`, `channel`, `noise`, `scenario`） | 12 | 64 | 各章 `generate_*` / `mint_teaching_demo` / `gss_teaching_demo` / `mask_representation_demo` / `chapter09_tracking_audio` / `moving_source_audio` 加 `--check` |
| 第 12～15 章与附录 A/B 独立合成清单（`imaging`, `distributed`, `wearable`, `tse`, `weighted`, `response`） | 6 | 44 | 各章 `generate_*` 加 `--check` |
| 真实同步录音 `R01`（[`ch02/real_audio/MANIFEST.json`](../../ch02/real_audio/MANIFEST.json)） | 1 | 4 | `.venv/bin/python codes/chapters/ch02/examples/prepare_real_recordings.py --check` |
| 隔离房间仿真（[`appendix_b/room_audio/MANIFEST.json`](../../appendix_b/room_audio/MANIFEST.json)） | 1 | 18 | `.venv/bin/python codes/chapters/appendix_b/examples/check_room_assets.py` |
| **合计** | **32** | **283** | — |

> **配套真实音频听诊室、7 个浏览器实验室与 12 个微玩具**：除上述 32 套 283 段发布级清单音频外，本仓库另在 [`assets/real_audio_clinic/MANIFEST.json`](../../../../assets/real_audio_clinic/MANIFEST.json) 维护 **12 组 53 段真实音频听诊对比 WAV**（含 53 张波形与语谱 WebP，只读核验命令 `.venv/bin/python scripts/make_real_audio_clinic.py --check`），在 [`assets/readme/lab/README.md`](../../../../assets/readme/lab/README.md) 提供 **7 个零安装浏览器交互声学实验室**（`array-lab`、`doa-lab`、`aec-lab`、`wpe-lab`、`separation-lab`、`tracking-lab`、`pipeline-lab`，只读核验命令 `.venv/bin/python scripts/labs/build_labs.py --check` 与 `node assets/readme/lab/export-lab.mjs --check`），并在 [`micro_toys/README.md`](../../../../micro_toys/README.md) 提供 **12 个纯 NumPy 教学微玩具**（`toy01`–`toy12`，单元测试 `.venv/bin/python -m unittest discover -s tests -p 'test_micro_toys*.py' -v`）。

<a id="math-foundations-exercises"></a>

## 3. 第 0 章：数学与信号分析预备（E00-01–E00-16，图 84–87、88–89、116–123）

[第 0 章正文](../../../../chapters/00_math-foundations.md) 将全书反复使用的几何、复相量、时频分析、子空间线性代数、复变约束优化、统计估计与声学特殊函数整理为 16 道纯 NumPy 练习（不生成 WAV、无外部依赖），配图包括数值验证图 `图 84`–`图 87`（[`make_math_figures.py`](../../../../scripts/make_math_figures.py)）、原理示意图 `图 88`–`图 89`、`图 116`–`图 123`（[`make_concept_figures.py`](../../../../scripts/make_concept_figures.py)）以及教学直觉图 `图 129`–`图 133`（[`make_pedagogy_figures.py`](../../../../scripts/make_pedagogy_figures.py)；其中 `图 89、117、119、121–122` 与教学直觉图 `图 179`–`图 180` 位于[附录 C](../../../../chapters/18_appendix-advanced-math.md)）。

| 题号 | 核函数（[`chapter00_math.py`](../core/chapter00_math.py)） | 核验的数学性质 |
|---|---|---|
| `E00-01` | `spherical_and_fresnel_geometry_example` | 球面/AES69 坐标变换、方向余弦与二阶菲涅耳球面波程差近似 |
| `E00-02` | `so3_rotation_matrix_composition_example` | 三维正交旋转 $\mathrm{SO}(3)$ 复合、逆变换保范性与刚体坐标映射 |
| `E00-03` | `phasor_delay_and_decibel_budget_example` | 复相量合成、微秒时延相位斜率与幅值/功率分贝换算 |
| `E00-04` | `dft_parseval_and_zero_padded_conv_example` | 酉 DFT 帕塞瓦尔能量守恒、循环卷积混叠与补零线性卷积等价 |
| `E00-05` | `stft_cola_window_reconstruction_example` | 周期 Hann 与开方 Hann 窗的 COLA / WOLA 精确重建 |
| `E00-06` | `orthogonal_projection_and_four_subspaces_example` | 复列空间正交投影矩阵、厄米幂等性与四大基本子空间分解 |
| `E00-07` | `svd_condition_and_tikhonov_loading_example` | SVD 二范数条件数、病态求逆噪声放大与 Tikhonov 对角加载 |
| `E00-08` | `woodbury_and_schur_complement_example` | Sherman–Morrison–Woodbury 矩阵求逆引理、RLS 秩一更新与分块 Schur 补 |
| `E00-09` | `rayleigh_quotient_and_gev_diagonalization_example` | 厄米瑞利商极值、广义特征值（GEV）与白化合同对角化 |
| `E00-10` | `vec_kronecker_and_khatri_rao_example` | 列优先 `vec` 恒等式、Kronecker 谱与 Khatri–Rao 对角协方差恒等式 |
| `E00-11` | `wirtinger_lagrange_mvdr_and_lcmv_example` | Wirtinger 共轭微积分检验与 MVDR / LCMV 闭式复拉格朗日解 |
| `E00-12` | `nnls_kkt_and_mm_reweighted_l1_example` | 活跃集 NNLS KKT 互补松弛与 MM 代理上界单调下降 |
| `E00-13` | `proper_complex_gaussian_and_crlb_example` | 圆对称真复高斯伪协方差检验、实频点例外与标量 TDOA Fisher CRLB |
| `E00-14` | `wiener_orthogonality_and_kalman_joseph_example` | 线性最小均方维纳正交原理与数值对称 Joseph 型卡尔曼更新 |
| `E00-15` | `hungarian_bipartite_assignment_example` | 置换不变代价矩阵、贪心次优反例与全局最优匈牙利指派 |
| `E00-16` | `bessel_legendre_and_spherical_harmonics_example` | 柱/球贝塞尔递推、奇次 Legendre 区间正交与球谐加法定理 |

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python scripts/make_math_figures.py
```

## 4. 第 1 章：问题定义与双耳线索（E01-01–E01-11，图 1、90–91）

[第 1 章正文](../../../../chapters/01_problem-definition.md) 配有 11 道练习与 3 组音频（14 段 WAV）：`E01-01` 相关噪声与平均增益、`E01-02` 幅度与功率标度、`E01-03` 不等噪声方差加权、`E01-04` 有限记录源噪交叉项、`E01-05` 残余一采样时差（主音频见[本手册 §5.2](#fractional-delay-audio)）、`E01-06` 刚性球头 ITD、`E01-07` 混合信号二阶分解、`E01-08` 双耳时间差/声级差线索、`E01-09` 固定响应 WNG、`E01-10` 方向相关频谱加权，以及 `E01-11` 硅麦 dBA 信噪比陷阱与差分低频自噪声预算。对应 `图 1`、概念图 `图 90`–`图 91` 及教学直觉图 `图 134`–`图 135`、`图 184`–`图 185`。

### 4.1 延迟对齐与等权平均（主清单 5 WAV，关联 E01-01、E01-05、E04-01）

两通道接收同一调幅谐波音，通道 1 比通道 2 晚 3 个采样（$187.5\,\mu\mathrm{s}$），叠加标准差 `0.07` 的独立噪声。将通道 2 延迟 3 点后平均可恢复相干目标；评分排除前 3 个样本启动期。

- [延迟后的目标参考](../../ch01/audio/spatial_reference.wav)
- [两通道阵列输入](../../ch01/audio/spatial_array.wav)
- [单麦输入](../../ch01/audio/spatial_mic1.wav)
- [未对齐平均](../../ch01/audio/spatial_unaligned.wav)
- [对齐后平均](../../ch01/audio/spatial_aligned.wav)

### 4.2 双耳 ITD、ILD 与相反线索（独立清单 5 WAV，关联 E01-08）

5 段 16 kHz 双声道合成四音（500/800/1300/2400 Hz，左在前，导出增益 1），通过 8 点左延迟（$+500\,\mu\mathrm{s}$）与 `0.5` 幅度缩放（$\pm 6.02\,\mathrm{dB}$）分别构造单线索、同向线索与矛盾线索，佩戴保留左右声道的耳机试听对比。完整相关曲线与 PCM 指标见 [`binaural_audio/MANIFEST.json`](../../ch01/binaural_audio/MANIFEST.json)。

| 文件 | 左延迟 | 左右增益 | 解析 ITD / ILD | 实际 PCM ITD / ILD |
|---|---:|---|---|---|
| [同相同幅参考](../../ch01/binaural_audio/reference.wav) | 0 点 | `1, 1` | `0 μs` / `0 dB` | `0 点` / `0.00 dB` |
| [仅时间差](../../ch01/binaural_audio/itd_only.wav) | 8 点 | `1, 1` | `+500 μs` / `0 dB` | `8 点` / `0.00 dB` |
| [仅声级差](../../ch01/binaural_audio/ild_only.wav) | 0 点 | `0.5, 1` | `0 μs` / `+6.02 dB` | `0 点` / `+6.02 dB` |
| [两种线索同向](../../ch01/binaural_audio/consistent.wav) | 8 点 | `0.5, 1` | `+500 μs` / `+6.02 dB` | `8 点` / `+6.02 dB` |
| [两种线索相反](../../ch01/binaural_audio/conflicting.wav) | 8 点 | `1, 0.5` | `+500 μs` / `−6.02 dB` | `8 点` / `−6.02 dB` |

### 4.3 方向相关频谱与源谱加权（独立清单 4 WAV，关联 E01-10）

固定两条人工短 FIR $h_L=[1,0.5]$、$h_R=[1,-0.5]$，在 1 kHz 产生 $-8.24\,\mathrm{dB}$、7 kHz 产生 $+8.24\,\mathrm{dB}$ 的逐频 ILD（IPD 均为 $+27.0^\circ$）。

同一对滤波器作用于 1/7 kHz 等幅源时全带 ILD 为 `0.00 dB`，而改用低频偏重源 `(0.12, 0.04)` 后，全带 PCM ILD 变为 **`−5.90 dB`**（左均方 `0.0159` vs 右 `0.00409`）。这说明逐频复比消去源谱，但全带 ILD 强烈依赖源谱权重；完整指标见 [`spectral_audio/MANIFEST.json`](../../ch01/spectral_audio/MANIFEST.json)。

| 条件 | 单声道源 | 双通道人工响应输出 |
|---|---|---|
| 两音等幅 | [flat_source.wav](../../ch01/spectral_audio/flat_source.wav) | [flat_stereo.wav](../../ch01/spectral_audio/flat_stereo.wav) |
| 改变源谱 | [tilted_source.wav](../../ch01/spectral_audio/tilted_source.wav) | [tilted_stereo.wav](../../ch01/spectral_audio/tilted_stereo.wav) |

```bash
.venv/bin/python -m codes.chapters.ch01.chapter01_experiments
.venv/bin/python -m codes.chapters.ch01.examples.generate_binaural_cues --check
.venv/bin/python -m codes.chapters.ch01.examples.generate_spectral_cues --check
```

<a id="chapter-02-exercises"></a>

## 5. 第 2 章：声学传播与阵列信号模型（E02-01–E02-20 & R01，图 2–7、45、92）

[第 2 章正文](../../../../chapters/02_basics-signal-model.md) 包含 20 道练习与 5 组音频（19 段 WAV），对应 `图 2`–`图 7`、`图 45`、概念图 `图 92` 及教学直觉图 `图 136`–`图 137`、`图 186`–`图 187`：

- **基础与跨章题**：`E02-01` STFT 帧数、`E02-02` 复协方差厄米性、`E02-03` 边缘重建、`E02-04` 有效权重、`E02-05` 递推启动、`E02-06` 整体权重缩放、`E02-07` 遗忘因子物理时间、`E02-08` 单边谱功率。
- **声学模型逐步题**：`E02-09` 球面与平面波响应、`E02-10` 三维方向性指数 DI、`E02-11` EDC 与时轴（衰减音频见[本手册 §10.2](#decay-drr-audio)）、`E02-12` 四点 STFT、`E02-13` 单反射卷积、`E02-14` 有限窗卷积与乘法近似、`E02-15` 空间白噪声仍需源噪不相关、`E02-16` 周期 Hann 窗相干幅度增益 $G=1/2$ 与功率增益 $U=3/8$、`E02-17` 已知激励反卷积、`E02-18` 端点合法却不一致的单边 STFT 谱（WOLA 投影相对残差 `1/2`）、`E02-19` 三维球面与二维柱面弥散相干零点、`E02-20` 加窗 sinc 分数延迟对比线性插值。

### 5.1 R01：真实 16 麦河流录音中的空间通道交叉项（独立清单 4 WAV）

本练习摘取 [DEMAND v1.0](https://zenodo.org/records/1227121) NRIVER 场景 16 kHz 版本前 10 s（`[0, 160000)`，16 麦 5 cm 交错阵，[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)）。署名、许可与完整校验信息见 [`ATTRIBUTION.txt`](../../ch02/real_audio/ATTRIBUTION.txt)、[`LICENSE.txt`](../../ch02/real_audio/LICENSE.txt) 与 [`MANIFEST.json`](../../ch02/real_audio/MANIFEST.json)。

对未校准的通道 1–2 与 1–16 做零时延等权平均，实际数字功率 $P_{\mathrm{PCM}}$ 分别比忽略交叉项的对角预测 $P_{\mathrm{diag}}$ 高出 **`+0.727 dB`** 与 **`+4.215 dB`**（10 个连续 1 s 子块跨度为 `0.25–2.36 dB` 与 `2.23–9.40 dB`）。这直观印证真实声场中通道非对角交叉项不可忽略；由于片段不含语音参考，功率下降不代表 SNR 增益。

| 统计量（数字满刻度幅度平方） | 2 通道平均 | 16 通道平均 |
|---|---:|---:|
| 对角预测 $P_{\mathrm{diag}}$ | $5.65\times 10^{-6}$ | $6.86\times 10^{-7}$ |
| 交叉项贡献 | $1.03\times 10^{-6}$ | $1.12\times 10^{-6}$ |
| 读回 WAV 功率 $P_{\mathrm{PCM}}$ | $6.68\times 10^{-6}$ | $1.81\times 10^{-6}$ |
| $10\log_{10}(P_{\mathrm{PCM}}/P_{\mathrm{diag}})$（dB） | `+0.727` | `+4.215` |

- [16 通道同步输入（供下载分析）](../../ch02/real_audio/demand_nriver_16ch_10s.wav)
- [通道 1 对照](../../ch02/real_audio/demand_nriver_ch01_10s.wav)
- [2 通道零时延平均](../../ch02/real_audio/demand_nriver_mean02_10s.wav)
- [16 通道零时延平均](../../ch02/real_audio/demand_nriver_mean16_10s.wav)

<a id="fractional-delay-audio"></a>

### 5.2 一采样对齐误差与线性分数延迟失真（主清单 8 WAV，关联 E01-05、E02-20、E17-02）

**相差一采样的目标平均（`E01-05`）。** 1 kHz 与 4 kHz 双音在第二路晚 1 采样（$62.5\,\mu\mathrm{s}$）时直接平均，两频幅度分别降至 `0.981`（`-0.169 dB`）与 `0.707`（`-3.01 dB`），显示高频对时延失配更敏感：

- [延迟一采样的目标参考](../../ch02/audio/alignment_reference.wav)
- [第二路晚一采样输入](../../ch02/audio/alignment_array.wav)
- [未对齐平均](../../ch02/audio/alignment_unaligned.wav)
- [对齐后平均](../../ch02/audio/alignment_aligned.wav)

**两点线性分数延迟的高频滚降（`E17-02`、`E02-20`、`图 36`）。** 500/6000 Hz 双音经一次与两次 `[0.5, 0.5]` 线性插值后，6 kHz 幅度比骤降至 `0.383` 与 `0.146`（500 Hz 为 `0.995` 与 `0.990`）；比较时应按相同时延配对，避免把半采样与一采样输出直接相减：

- [理想半采样延迟](../../ch02/audio/interpolation_ideal_half.wav)
- [一次线性半采样插值](../../ch02/audio/interpolation_linear_half.wav)
- [理想一采样延迟](../../ch02/audio/interpolation_ideal_one.wav)
- [两次线性半采样插值](../../ch02/audio/interpolation_linear_twice.wav)

<a id="finite-window-stft-audio"></a>

### 5.3 有限窗 STFT 卷积近似（独立清单 3 WAV，关联 E02-14、图 45）

![图 45 有限窗 STFT 逐帧乘法与完整线性卷积的六点对比](../../../../figures/fig45_stft_convolution.png)

对 4 音间歇源（440/997/1733/2819 Hz）与 20 ms 稀疏反射 FIR 做 512 点 Hann / 128 帧移 WOLA：未改谱往返相对原源的浮点最大误差约 $8.3\times 10^{-17}$，但逐帧复谱乘法相对完整线性卷积参考的 PCM 相对误差能量仍高达 **`0.179`**（未改谱对照为 `0.201`），表明窄带乘法模型忽略了跨帧/跨带卷积耦合。详情见 [`stft_audio/MANIFEST.json`](../../ch02/stft_audio/MANIFEST.json)。

- [未修改谱往返](../../ch02/stft_audio/stft_roundtrip.wav)
- [完整时域卷积参考](../../ch02/stft_audio/full_convolution.wav)
- [逐帧复谱乘法近似](../../ch02/stft_audio/framewise_mtf.wav)

<a id="sweep-deconvolution-audio"></a>

### 5.4 已知指数扫频反卷积与尾部/量化效应（独立清单 4 WAV，关联 E02-17）

100–6000 Hz 指数扫频经两抽头路径（$h[0]=0.8,\,h[160]=0.25$）生成完整 32160 点输出、加噪输出与截尾补零输出，做 65536 点逐频正则逆（$\varepsilon=\rho\max|U|^2$）。无噪浮点零正则误差仅 $1.4\times 10^{-23}$，但独立 PCM16 量化后误差即升至 **`0.423`**（其中 99% 能量落在真值 161 点支持之外！），截尾补零更达 `301`；提高 $\rho$ 压制噪声放大却引入偏差。完整 24 行表见 [`sweep_audio/MANIFEST.json`](../../ch02/sweep_audio/MANIFEST.json)。

| 观测条件 | $\rho=0$（浮点 / PCM） | $\rho=10^{-8}$（浮点 / PCM） | $\rho=10^{-6}$（浮点 / PCM） | $\rho=10^{-4}$（浮点 / PCM） |
|---|---:|---:|---:|---:|
| 完整观测 | `1.37e-23` / `0.423` | `0.131` / `0.133` | `0.218` / `0.218` | `0.247` / `0.247` |
| 输出后加噪 | `1.07e+5` / `6.60e+4` | `62.9` / `66.4` | `0.413` / `0.414` | `0.249` / `0.249` |
| 尾部置零 | `290` / `301` | `1.15` / `1.16` | `0.264` / `0.264` | `0.253` / `0.253` |

- [已知扫频激励](../../ch02/sweep_audio/sweep_source.wav)
- [完整传播输出](../../ch02/sweep_audio/sweep_complete.wav)
- [输出后加噪](../../ch02/sweep_audio/sweep_noisy.wav)
- [截尾补零输出](../../ch02/sweep_audio/sweep_cut.wav)

```bash
.venv/bin/python -m codes.chapters.ch02.chapter02_experiments
.venv/bin/python codes/chapters/ch02/examples/prepare_real_recordings.py --check
.venv/bin/python -m codes.chapters.ch02.examples.generate_stft_convolution --check
.venv/bin/python -m codes.chapters.ch02.examples.generate_sweep_audio --check
```

## 6. 第 3 章：麦克风阵列几何与标定（E03-01–E03-18，图 8–10、46–47、93）

[第 3 章正文](../../../../chapters/03_array-geometry.md) 包含 18 道练习与 4 组音频（17 段 WAV），对应 `图 8`–`图 10`、`图 46`–`图 47`、概念图 `图 93` 及教学直觉图 `图 138`–`图 140`、`图 188`–`图 191`：

- **几何与协同阵题**：`E03-01` 差集重数、`E03-02` 端射角误差、`E03-03` 三维方位余弦、`E03-04` 近远场分界、`E03-05` 通道复增益标定、`E03-06` 已知双方向增益恢复与单方向不可辨识、`E03-07` 三麦 `{0,1,3}` 到四阶虚拟 Toeplitz 协同阵（单快拍半正定反例）、`E03-08` 完整相位歧义、`E03-09` 互耦噪声放大、`E03-10` 复增益最小二乘、`E03-11` 互质阵空洞、`E03-17` 刚性球障板散射孔径偏置、`E03-18` 硅麦密封垫泄漏声学高通极点失配。
- **标定与可辨识专题**：`E03-12` 双麦差分增益失配、`E03-13` 带噪参考导致最小二乘衰减偏差（`1.6` vs 真值 `2.0`）、`E03-14` 近共面满秩却条件数暴涨（$h=0.4\,\mathrm{mm}$ 时 $1\,\mu\mathrm{s}$ 扰动使 $\hat u_z$ 偏至 `0.00853`，破坏单位球面约束）、`E03-15` 六麦圆阵多频消歧、`E03-16` 已知四方向联合标定基线与电子延迟。

<a id="polarity-calibration-audio"></a>

### 6.1 极性接反与一阶差分增益失配（主清单 8 WAV，关联 E03-12、E10-09）

**极性接反抵消（`E10-09`）。** $x_1=s,\,x_2=-0.9s$ 直接平均仅余 $0.05s$，相对极性纠正后的 $0.95s$ 跌落 **`−25.58 dB`**：

- [极性目标参考](../../ch03/audio/polarity_reference.wav)
- [一路接反双通道输入](../../ch03/audio/polarity_array.wav)
- [未纠正极性平均](../../ch03/audio/polarity_uncorrected.wav)
- [极性纠正后平均](../../ch03/audio/polarity_corrected.wav)

**双麦一阶差分 1% 增益失配（`E03-12`）。** 1 cm 间距前后双麦，后路增益 `1.01`。前方 1 kHz 目标幅度几乎不变（未校正 `0.0916` vs 理想 `0.0911`），但后方 1.6 kHz 零陷从 `0` 退化为 `0.0025`（相对单麦 `-40 dB`），演示“目标听感几乎无差、后向零陷已被 1% 失配限死”：

- [双通道输入（后路增益 1.01）](../../ch03/audio/dma_calibration_array.wav)
- [理想目标差分参考](../../ch03/audio/dma_calibration_target.wav)
- [未校正增益差分输出](../../ch03/audio/dma_calibration_mismatch.wav)
- [真值增益校正差分输出](../../ch03/audio/dma_calibration_corrected.wav)

### 6.2 多频相位消歧与已知方向基线标定（独立清单 9 WAV，关联 E03-15、E03-16）

**6 麦圆阵 4/8 kHz 多频消歧（`E03-15`、`图 47`）。** 32 kHz 连续传播合成，方向 $\vec u$ 与 $\vec v$ 在 8 kHz 相对导向完全重合（残差 $\approx 3.9\times 10^{-9}$），但在 4 kHz 错方向归一化残差升至 **`0.889`**（理论 `8/9`），消去未知公共源幅后唯一辨识；详见 [`geometry_audio/MANIFEST.json`](../../ch03/geometry_audio/MANIFEST.json)：

- [圆心时间轴双频参考](../../ch03/geometry_audio/geometry_reference.wav)
- [方向 u 六通道观测](../../ch03/geometry_audio/geometry_u.wav)
- [方向 v 六通道观测](../../ch03/geometry_audio/geometry_v.wav)

**四方向联合标定基线与电子延迟（`E03-16`）。** 500 Hz 连续传播（基线 `(4, 3, 2) cm` + 通道 1 固定电子延迟 `+20 μs`），沿 `+x, -x, +y, +z` 四方向消元求解并检验第五留出方向（理想总时差 `-119.94 μs`）；若四方向同俯仰则增广矩阵降秩不可辨识。详见 [`baseline_audio/MANIFEST.json`](../../ch03/baseline_audio/MANIFEST.json)：

- [500 Hz 源](../../ch03/baseline_audio/baseline_source.wav)
- [+x 训练观测](../../ch03/baseline_audio/baseline_train_px.wav)
- [−x 训练观测](../../ch03/baseline_audio/baseline_train_nx.wav)
- [+y 训练观测](../../ch03/baseline_audio/baseline_train_py.wav)
- [+z 训练观测](../../ch03/baseline_audio/baseline_train_pz.wav)
- [留出方向观测](../../ch03/baseline_audio/baseline_heldout.wav)

```bash
.venv/bin/python -m codes.chapters.ch03.chapter03_experiments
.venv/bin/python -m codes.chapters.ch03.coarray_covariance_exercise
.venv/bin/python -m codes.chapters.ch03.examples.generate_geometry_audio --check
.venv/bin/python -m codes.chapters.ch03.examples.generate_baseline_audio --check
```

## 7. 第 4 章：声源定位 DOA（E04-01–E04-24，图 11–14、28、48–49、94–95）

[第 4 章正文](../../../../chapters/04_doa-estimation.md) 包含 24 道练习与 4 组音频（14 段 WAV），对应 `图 11`–`图 14`、`图 28`、`图 48`–`图 49`、概念图 `图 94`–`图 95` 及教学直觉图 `图 141`–`图 144`、`图 192`–`图 195`：

- **定位基础与分辨率**：`E04-01` 延迟正号、`E04-02` 相干源降秩、`E04-03` 栅瓣歧义、`E04-04` 空间平滑、`E04-05` MDL 源数估计、`E04-06` 窄带 MDL 200 次重复抽样边界实验（快拍数、相干双源与有色噪声对照）、`E04-07` 四麦分数采样对齐、`E04-08` 200 次重复抽样比较 Bartlett/Capon/MUSIC 双源分辨率与 Wilson 区间、`E04-09` ESPRIT 最小二乘（理想 `30°` vs 扰动 `28.90°`）、`E04-10` TDOA 闭合与共享参考误差、`E04-11` 有色噪声白化 MUSIC。
- **子空间、近场与直达路径进阶**：`E04-12` SRP 直求和与近场网格、`E04-13` ESPRIT 基与分支、`E04-14` 相关 TDOA 的 GLS 一步更新、`E04-15` 局部时延 CRLB、`E04-16` 纯音相位歧义与宽带约束、`E04-17` 非酉聚焦噪声着色（`图 48`）、`E04-18` 酉置换宽带聚焦恢复跨频秩 2（`图 49`）、`E04-19` 三麦解析 root-MUSIC 多项式二重根、`E04-20` 相干反射秩一与有限假峰、`E04-21` 首 CTF 比与整路径比之别、`E04-22` UCA 贝塞尔相位模式 ESPRIT、`E04-23` 双麦盲相干扩散比（CDR）筛选、`E04-24` $\ell_1$ 稀疏离网格失配与 SELD $F_{20^\circ}$ 耦合。

### 7.1 四麦分数采样对齐与纯音/宽带相位消歧（主清单 6 WAV，关联 E04-07、E04-16）

**四麦分数采样对齐（`E04-07`）。** 4 cm ULA 接收 $30^\circ$ 来波（相邻时差 `-0.933` 样本），几何对齐平均将稳态均方误差从 **`4.22×10⁻³`** 压低至 **`8.22×10⁻⁵`**：

- [无噪麦 1 参考](../../ch04/audio/fractional_reference.wav)
- [四麦输入](../../ch04/audio/fractional_array.wav)
- [直接平均](../../ch04/audio/fractional_unaligned.wav)
- [几何对齐平均](../../ch04/audio/fractional_aligned.wav)

**2 kHz 纯音别名 vs 365 频点宽带消歧（`E04-16`）。** 间距 20 cm、真时差 `+2` 点（$+12.4^\circ$），纯音在别名 `-6` 点（$-40.0^\circ$）同样给出满分 `1.000`，而 312.5–6000 Hz 宽带多正弦将错候选压至 **`−0.0443`**：

- [纯 2 kHz 双通道音频](../../ch04/audio/doa_ambiguity_tone.wav)
- [宽频多正弦双通道音频](../../ch04/audio/doa_ambiguity_broadband.wav)

### 7.2 已知酉置换聚焦与相干反射有限假峰（独立清单 8 WAV，关联 E04-18、E04-20）

**1/3 kHz 已知酉聚焦恢复秩 2（`E04-18`、`图 49`）。** 双相干源在单频与未聚焦池化下的 PCM 协方差均为秩 1（特征值 `[0, 0, 0, 8.00]`），按已知阵元置换 `[0, 3, 2, 1]` 聚焦 3 kHz 后恢复秩 2（`[0, 0, 4.00, 4.00]`）；详见 [`focus_audio/MANIFEST.json`](../../ch04/focus_audio/MANIFEST.json)：

- [单声道源参考](../../ch04/focus_audio/focus_reference.wav)
- [延迟 4 点源 2](../../ch04/focus_audio/focus_delayed_source.wav)
- [未聚焦四通道观测](../../ch04/focus_audio/focus_array.wav)
- [已知酉聚焦四通道观测](../../ch04/focus_audio/focus_known_focused.wav)

**4 kHz 相干反射制造有限假峰（`E04-20`）。** 直达 $0^\circ$（`[1, 1]`）叠加同源 $30^\circ$ 反射（`[1, j]`）形成总相量 `[2, 1+j]`：归一化复比相位给出假角 **`14.48°`**（既非 $0^\circ$ 也非 $30^\circ$），MUSIC 伪谱在 $14.48^\circ$ 仅达有限峰 **`17.49`**（$0^\circ$ 与 $30^\circ$ 均为 `3.00`），而信号秩仍为 1，证明高相干与秩一不能充当直达声充分判据。详见 [`reflection_audio/MANIFEST.json`](../../ch04/reflection_audio/MANIFEST.json)：

- [4 kHz 源参考](../../ch04/reflection_audio/reflection_reference.wav)
- [两麦直达分量](../../ch04/reflection_audio/reflection_direct.wav)
- [反射分量](../../ch04/reflection_audio/reflection_component.wav)
- [直达加反射总观测](../../ch04/reflection_audio/reflection_mixed.wav)

```bash
.venv/bin/python -m codes.chapters.ch04.chapter04_experiments
.venv/bin/python -m codes.chapters.ch04.doa_resolution_trials
.venv/bin/python -m codes.chapters.ch04.examples.generate_focus_audio --check
.venv/bin/python -m codes.chapters.ch04.examples.generate_reflection_audio --check
```

## 8. 第 5 章：波束形成（E05-01–E05-20，图 15–17、50–51、68、96–97）

[第 5 章正文](../../../../chapters/05_beamforming.md) 包含 20 道练习与 5 组音频（19 段 WAV，已将双耳波束 `E05-18`–`E05-20` 及其 4 段音频归回本章），对应 `图 15`–`图 17`、`图 50`–`图 51`、`图 68`、概念图 `图 96`–`图 97` 及教学直觉图 `图 145`–`图 146`、`图 196`–`图 200`：

- **经典约束与稳健波束**：`E05-01` 复响应约束、`E05-02` 有限干扰抑制、`E05-03` WNG 最坏失配界、`E05-04` 由目标 WNG 反求对角加载、`E05-05` GSC 零空间与相干相消、`E05-06` Frost 时域投影、`E05-07` Zelinski 非负性与 McCowan 弥散相干、`E05-08` MPDR 失配自抵消、`E05-09` 四麦球谐秩、`E05-10` GSC 泄漏与更新冻结、`E05-11` Souden/MWF 参考通道声像（含后滤波先验 $q$、后验 $p_s$ 与 OM-LSA 几何增益对照，见 `图 51`）、`E05-12` 逐通道预掩码导致协方差秩跳变、`E05-13` 范数球最坏幅度约束（WNG 分子须保留非单位名义响应平方）、`E05-14` 一阶导数平坦约束与噪声代价（`图 50`）、`E05-15` 逐频相位规范（`图 68`）、`E05-16` 一阶差分波束方向图、`E05-17` 平面阵 Kronecker 可分波束、`E05-18`–`E05-20` 双耳 MVDR / LCMV 线索保持。

### 8.1 相关噪声平均与 GSC 目标泄漏冻结（主清单 8 WAV，关联 E01-03、E05-10）

**独立噪声 vs 相同噪声两麦平均。** 等权两麦对独立噪声获得 **`+3.01 dB`** 功率改善，但对完全相同噪声改善为 **`0.00 dB`**（与单麦逐样本一致）：

- [对齐目标参考](../../ch05/audio/correlation_reference.wav)
- [单麦目标加噪声](../../ch05/audio/correlation_single.wav)
- [独立噪声两路平均](../../ch05/audio/correlation_independent.wav)
- [相同噪声两路平均](../../ch05/audio/correlation_common.wav)

**GSC 4% 增益失配导致目标泄漏（`E05-10`）。** 阻塞支路漏入 `0.02s` 目标，干扰段后继续更新会使目标投影增益坍塌至 **`0.000`**（归一误差 `1.000`），而按已知目标时段冻结权重则保留投影增益 **`0.920`**（归一误差 `0.080`）：

- [目标参考](../../ch05/audio/gsc_reference.wav)
- [双声道输入](../../ch05/audio/gsc_array.wav)
- [持续更新 GSC 输出](../../ch05/audio/gsc_always_adapt.wav)
- [真值门控冻结 GSC 输出](../../ch05/audio/gsc_gate_frozen.wav)

### 8.2 一阶导数约束的三麦 PCM 对账（独立清单 4 WAV，关联 E05-14、图 50）

三麦对称阵（噪声方差比 `1:2:4`，来波 $7.84^\circ$，1/3 kHz 双音）对比单约束权重 `[4, 2, 1]/7` 与零导数权重 `[4, 5, 4]/13`：零导数将干净目标失真压低约 **25 倍**（`6.05×10⁻⁵ → 2.45×10⁻⁶`），但输出噪声功率由 `2.26×10⁻⁴` 升至 `3.05×10⁻⁴`，导致总 PCM MSE 略升（`2.86×10⁻⁴ → 3.07×10⁻⁴`，归一误差 `0.211 → 0.219`）。详见 [`derivative_audio/MANIFEST.json`](../../ch05/derivative_audio/MANIFEST.json)。

- [因果目标参考](../../ch05/derivative_audio/derivative_reference.wav)
- [三麦带噪观测](../../ch05/derivative_audio/derivative_array.wav)
- [单约束输出](../../ch05/derivative_audio/derivative_single.wav)
- [零导数约束输出](../../ch05/derivative_audio/derivative_constrained.wav)

<a id="phase-reference-audio"></a>

### 8.3 逐频单位模相位变换与时域波形失真（独立清单 3 WAV，关联 E05-15、图 68）

![图 68 逐频相位变换对实际 PCM 功率与参考误差的影响](../../../../figures/fig68_phase_reference.png)

对 500/1500 Hz 等幅双音仅改变 1500 Hz 相位（反号或正交旋转 $90^\circ$）：三条波形解析总功率均为 `0.0100`（读回 PCM 约 `0.0100`），但相对原参考的 PCM 归一化均方误差分别高达 **`2.000`** 与 **`1.000`**，证明无参考通道锚定的逐频复标量自由度虽不改频点功率，却会严重改变时域波形。详见 [`phase_audio/MANIFEST.json`](../../ch05/phase_audio/MANIFEST.json)。

- [同钟参考](../../ch05/phase_audio/phase_reference.wav)
- [高频反号输出](../../ch05/phase_audio/phase_flip.wav)
- [高频正交输出](../../ch05/phase_audio/phase_quadrature.wav)

### 8.4 双耳 MVDR 与 LCMV 耳间线索保持（独立清单 4 WAV，关联 E05-18–E05-20）

`E05-18` 比较同等定向干扰抑制下的左右复比保真（`BMVDR` vs `BLCMV`），`E05-19` 单列弥散背景耳间相干性，`E05-20` 检验空间零陷处的相位无定义与共轭复约束。四段 16 kHz 双声道合成音频（稳窗 `[2400, 29600)`，共同增益 1）与指标见 [`binaural_beamforming_audio/MANIFEST.json`](../../ch05/binaural_beamforming_audio/MANIFEST.json)：

- [双声道原始参考输入](../../ch05/binaural_beamforming_audio/binaural_input.wav)
- [双耳 MVDR 输出](../../ch05/binaural_beamforming_audio/binaural_bmvdr.wav)
- [双耳 LCMV 线索约束输出](../../ch05/binaural_beamforming_audio/binaural_blcmv.wav)
- [干扰零陷输出](../../ch05/binaural_beamforming_audio/binaural_null.wav)

```bash
.venv/bin/python -m codes.chapters.ch05.chapter05_experiments
.venv/bin/python -m codes.chapters.ch05.examples.generate_derivative_audio --check
.venv/bin/python -m codes.chapters.ch05.examples.generate_phase_audio --check
.venv/bin/python -m codes.chapters.ch05.examples.binaural_beamforming_demo --check
```

## 9. 第 6 章：声学回声消除 AEC（E06-01–E06-32，图 18–19、25–27、31–34、52–53、69、98、124）

[第 6 章正文](../../../../chapters/06_aec.md) 包含全书最多的 32 道练习与 7 组音频（36 段 WAV），对应 `图 18`–`图 19`、`图 25`–`图 27`、`图 31`–`图 34`、`图 52`–`图 53`、`图 69`、概念图 `图 98`、`图 124` 及教学直觉图 `图 147`–`图 148`、`图 201`–`图 205`：

- **自适应核心与非线性**：`E06-01` NLMS 单步、`E06-02` 双讲冻结、`E06-03` 误差极性、`E06-04` 稳态失调与噪声底、`E06-05` 步长稳定界、`E06-06` 三次非线性谐波残差、`E06-07` 负极性延迟峰、`E06-08` IPNLMS 正则起步、`E06-09` RLS 记忆长度、`E06-10` 两带 Haar 延迟抽头、`E06-11` 批量与在线扰动。
- **多通道、参考断流与评测陷阱**：`E06-12` 多参考共同分母、`E06-13` 立体声非唯一性、`E06-14` 因果延迟对齐、`E06-15` 采样率漂移、`E06-16` 参考断流与历史尾、`E06-17` 先验与后验残差评分差异、`E06-18` 分块 ERLE 的 dB 均值偏差、`E06-19` NLMS 归一化偏差、`E06-20` 半合成注入增量分解。
- **仿射投影（APA）、播放增益与扩展模块**：`E06-21` 二维参数空间 APA 几何（`图 52`）、`E06-22` 窗口误差须用同一旧权重重算、`E06-23` 共线输入 Gram 秩亏与正则尺度、`E06-24` 外部路径先验留出验证、`E06-25` 有色参考冻结留出窗六 WAV（`图 53`）、`E06-26` 播放增益与卷积不可交换、`E06-27` 当前参考静音但纯回声尾犹存、`E06-28` 播放增益取点六 WAV（`图 69`）、`E06-29` 奇次幂与 Legendre 正交基 Hammerstein 扩维 AEC、`E06-30` 立体声时变全通去相关与主从双滤波器切换、`E06-31` PBFDKF 双讲观测方差抬升与状态遗忘权衡、`E06-32` 残余回声抑制维纳地板与舒适噪声（CNG）电平匹配。

<a name="sec-9-1"></a>

### 9.1 线性 AEC 冻结、三次非线性与四算法短路径对比（主清单 20 WAV）

- **已知双讲冻结（`E06-01`–`E06-03`）**：32 抽头 NLMS（$\mu=0.4$）在 0.6–1.1 s 远端单讲段收敛，1.2–1.8 s 加入近端音；对比真值冻结与不冻结双讲破坏：
    - [播放参考](../../ch06/audio/aec_far.wav)
    - [近端参考](../../ch06/audio/aec_near.wav)
    - [麦克风混合](../../ch06/audio/aec_microphone.wav)
    - [双讲冻结残差](../../ch06/audio/aec_frozen.wav)
    - [不冻结残差](../../ch06/audio/aec_unfrozen.wav)
- **三次非线性谐波残差（`E06-06`、`图 31`）**：500 Hz 播放正弦经 $d=x+2x^3$ 产生 1500 Hz 三次谐波；最佳线性拟合增益 `1.24` 后 ERLE 封顶 **`23.82 dB`**：
    - [500 Hz 播放参考](../../ch06/audio/nonlinear_reference.wav)
    - [三次非线性回声](../../ch06/audio/nonlinear_echo.wav)
    - [最佳线性估计](../../ch06/audio/nonlinear_estimate.wav)
    - [三次谐波残差](../../ch06/audio/nonlinear_residual.wav)
- **四算法短路径与路径突变对照**：4 抽头路径在 0.375 s 突变；稳态段 RLS/Kalman 误差更低（`1.9×10⁻⁷` / `3.5×10⁻⁷` vs NLMS `1.15×10⁻⁵`），但突变后 200 点瞬态恢复较慢（`5.23×10⁻³` / `3.75×10⁻³` vs `4.84×10⁻⁴`）：
    - [播放参考](../../ch06/audio/aec_methods_reference.wav)
    - [真值回声](../../ch06/audio/aec_methods_true_echo.wav)
    - [麦克风输入](../../ch06/audio/aec_methods_microphone.wav)
    - [NLMS 残差](../../ch06/audio/aec_methods_nlms_residual.wav)
    - [IPNLMS 残差](../../ch06/audio/aec_methods_ipnlms_residual.wav)
    - [RLS 残差](../../ch06/audio/aec_methods_rls_residual.wav)
    - [Kalman 残差](../../ch06/audio/aec_methods_kalman_residual.wav)
- **两带 Haar 子带缺失交叉项（`图 32`）**：$h=[0,1]$ 删除子带非对角交叉项产生误差均方 `0.00893`（真值回声均方 `0.0177`）：
    - [播放参考](../../ch06/audio/aec_subband_reference.wav)
    - [真实一拍回声](../../ch06/audio/aec_subband_true_echo.wav)
    - [仅保留同带项模型](../../ch06/audio/aec_subband_diagonal_model.wav)
    - [缺失交叉项](../../ch06/audio/aec_subband_missing_cross_terms.wav)

<a id="apa-reference-dropout"></a>

### 9.2 参考断流历史尾与有色参考 APA（主清单 4 WAV + 独立清单 6 WAV）

- **参考断流与 240 点历史污染尾（`E06-16`）**：算法参考在 `[0.75, 1.00) s` 置零而扬声器仍在发声；即使持有精确 256 抽头真值权重，参考恢复后仍须额外经过 `240` 点（`15 ms`）历史污染尾（误差 `0.0648`，断流段 `0.774`）才完全归零：
    - [合成近端目标](../../ch06/audio/aec_dropout_target.wav)
    - [麦克风混合](../../ch06/audio/aec_dropout_microphone.wav)
    - [完整参考残差](../../ch06/audio/aec_dropout_complete_reference_residual.wav)
    - [参考断流残差](../../ch06/audio/aec_dropout_missing_reference_residual.wav)
- **有色 AR(1) 参考下的 NLMS / APA2 / APA4（`E06-25`、`图 53`）**：$x[n]=0.98x[n-1]+\eta[n]$ 训练 1.5 s 后冻结留出 0.5 s 评分。无噪时高阶 APA 明显更快收敛至机器精度，但有噪时 `K=4` 系数噪声放大使留出 PCM 功率比由 NLMS 的 `22.05 dB` 降至 `20.63 dB`（APA2 为 `21.66 dB`）。详见 [`apa_audio/MANIFEST.json`](../../ch06/apa_audio/MANIFEST.json)：
    - [有色参考](../../ch06/apa_audio/apa_reference.wav)
    - [真实模型回声](../../ch06/apa_audio/apa_true_echo.wav)
    - [含噪麦克风](../../ch06/apa_audio/apa_microphone.wav)
    - [NLMS 残差](../../ch06/apa_audio/apa_nlms_residual.wav)
    - [APA2 残差](../../ch06/apa_audio/apa_apa2_residual.wav)
    - [APA4 残差](../../ch06/apa_audio/apa_apa4_residual.wav)

### 9.3 播放增益取点与纯回声尾声（独立清单 6 WAV，关联 E06-26–E06-28、图 69）

双音播放参考在 `t=1.0 s` 处音量翻倍（$g:1\to 2$），声学路径含 100 ms 延迟抽头（$h[0]=0.7,\,h[1600]=0.35$）。在增益切换窗 `[1.0, 1.1) s` 内，把当前增益直接乘到早参考预测上仍会因历史抽头错用新增益产生残差均方 `6.13×10⁻⁴`（早参考不补偿为 `2.45×10⁻³`）；播放停音后的 100 ms 尾窗 `[2.0, 2.1) s` 中，晚参考十帧全零而回声 RMS 仍超门限，仅凭当前两路活动会被误标为 `near_only`。详细三窗整数对账见 [`reference_audio/MANIFEST.json`](../../ch06/reference_audio/MANIFEST.json)。

| 文件 | 取点或输出 | 查看重点 |
|---|---|---|
| [早参考](../../ch06/reference_audio/reference_early.wav) | 播放增益之前 | 源在第 32000 点后为 0（稳窗均方 `5.00×10⁻³`） |
| [晚参考](../../ch06/reference_audio/reference_late.wav) | 播放增益之后、声学路径之前 | 第 16000 点起放大两倍（稳窗均方 `2.00×10⁻²`） |
| [真实数学回声](../../ch06/reference_audio/reference_echo.wav) | 晚参考经给定声学路径 | 播放停止后仍有 100 ms 纯回声尾（尾窗均方 `2.16×10⁻³`） |
| [早参考固定路径残差](../../ch06/reference_audio/reference_early_residual.wav) | 回声减冻结早参考预测 | 切换窗 `2.45×10⁻³`、稳窗 `5.51×10⁻³`、尾窗 `5.41×10⁻⁴` |
| [预测后乘增益残差](../../ch06/reference_audio/reference_wrong_gain_residual.wav) | 回声减当前增益乘早参考预测 | 稳窗与尾窗归零，但切换窗仍留历史失配 `6.13×10⁻⁴` |
| [晚参考固定路径残差](../../ch06/reference_audio/reference_late_residual.wav) | 回声减冻结晚参考预测 | 三窗 PCM 残差均为 `0`（已知路径理想基准） |

```bash
.venv/bin/python -m codes.chapters.ch06.chapter06_experiments
.venv/bin/python -m codes.chapters.ch06.aec_affine_projection_demo
.venv/bin/python -m codes.chapters.ch06.examples.generate_apa_audio --check
.venv/bin/python -m codes.chapters.ch06.examples.generate_reference_audio --check
```

## 10. 第 7 章：去混响与 WPE（E07-01–E07-21，图 20、23、54、70、99–100）

[第 7 章正文](../../../../chapters/07_wpe-dereverberation.md) 包含 21 道练习与 5 组音频（23 段 WAV），对应 `图 20`、`图 23`、`图 54`、`图 70`、概念图 `图 99`–`图 100` 及教学直觉图 `图 149`–`图 150`、`图 206`–`图 208`：

- **WPE 核心与病态逆**：`E07-01` 有效回归帧、`E07-02` 复数加权正规方程、`E07-03` 秩亏加载、`E07-04` 离线非因果性、`E07-05` WPD 联合去混响与波束、`E07-06` WPE 共享功率权重、`E07-07` WPD 分块消元、`E07-08` 复数拟合、`E07-09` 功率约束、`E07-10` 历史置换、`E07-11` 递推先验误差、`E07-12` 整块加载、`E07-13` 可预测周期目标被过度抵消、`E07-14` 最小/非最小相位路径具有相同实倒谱、`E07-15` 正规方程平方条件数丢失弱方向、`E07-16` 约束正则 MINT 权衡、`E07-17` 稀疏 MINT 六 WAV、`E07-18` $T_{60}$ 功率衰减单位、`E07-19` 分布式到达时差与预测历史对齐、`E07-20` 长静音在线 RLS-WPE 逆协方差爆炸与凸对角回拉、`E07-21` AEC+WPE 级联可辨识性与分频带阶数预算。

### 10.1 离线 WPE 稀疏回声与可预测周期目标反例（主清单 7 WAV，关联 E07-01–E07-03、E07-13）

- **稀疏回声 WPE 演示（`E07-01`–`E07-03`）**：40/80 ms 双副本回声经 4 抽头、3 帧保护延迟离线 WPE 处理，先听停音尾部缩短，再检查有声段谐波变化：
    - [无回声合成参考](../../ch07/audio/wpe_dry.wav)
    - [稀疏回声输入](../../ch07/audio/wpe_reverberant.wav)
    - [离线 WPE 输出](../../ch07/audio/wpe_output.wav)
- **可预测周期目标自抵消（`E07-13`）**：1 kHz 周期目标经 32 ms 反馈回声叠加；已知路径逆精确恢复目标（PCM 误差 `0`），而盲离线 WPE 虽将尾声压低 **`11.66 dB`**，也把稳态目标增益误压至 **`0.528`**（参考误差 `0.223`）：
    - [可预测目标纯音](../../ch07/audio/wpe_predictable_target.wav)
    - [反馈延迟观测](../../ch07/audio/wpe_predictable_reverberant.wav)
    - [已知路径精确逆](../../ch07/audio/wpe_predictable_oracle_inverse.wav)
    - [离线 WPE 输出](../../ch07/audio/wpe_predictable_output.wav)

<a id="decay-drr-audio"></a>

### 10.2 分开比较衰减时间与 DRR（主清单 4 WAV，关联 E02-11）

固定输入高斯突发分别通过“短尾 0.2 s / DRR 0 dB”“长尾 0.6 s / DRR 0 dB”“长尾 0.6 s / DRR 6 dB”三条响应：前两者 RIR DRR 相同但总 EDC 达 `-60 dB` 耗时分别为 `221.8 ms` 与 `599.6 ms`；后两者尾部归一化曲线完全相同（`600.6 ms`），仅因直达增强使总 EDC 阈值提前至 `562.2 ms`：

- [延迟对齐干参考](../../ch07/audio/room_decay_dry.wav)
- [短衰减 0 dB](../../ch07/audio/room_decay_short_drr0.wav)
- [长衰减 0 dB](../../ch07/audio/room_decay_long_drr0.wav)
- [长衰减 6 dB](../../ch07/audio/room_decay_long_drr6.wav)

<a name="sec-10-3"></a>

### 10.3 已知稀疏路径 MINT 噪声放大与正则权衡（独立清单 6 WAV，关联 E07-16–E07-17、图 54）

两路稀疏 FIR（反射系数 `0.5 / -0.5` 分离良好 vs `0.5 / 0.49` 近似公零点）叠加相同后路径噪声：近似公零点时精确逆权重 `[-49, 50]` 将噪声功率放大 **`4901` 倍**，而约束正则权重 `[-16, 17]` 将噪声增益压回 `545` 倍（代价是保留 `0.33` 残余反射）。详见 [`mint_audio/MANIFEST.json`](../../ch07/mint_audio/MANIFEST.json)。

- [共同源参考](../../ch07/mint_audio/mint_reference.wav)
- [分离系数双通道观测](../../ch07/mint_audio/mint_well_array.wav)
- [接近系数双通道观测](../../ch07/mint_audio/mint_near_array.wav)
- [分离系数精确逆](../../ch07/mint_audio/mint_well_exact.wav)
- [接近系数精确逆](../../ch07/mint_audio/mint_near_exact.wav)
- [接近系数正则逆](../../ch07/mint_audio/mint_near_regularized.wav)

<a id="known-arrival-audio"></a>

### 10.4 到达时差、预测历史对齐与 $T_{60}$ 功率单位（独立清单 6 WAV，关联 E07-18–E07-19、图 70）

![图 70 到达时差与预测历史对齐的三面板实验图](../../../../figures/fig70_prediction_delays.png)

当参考通道比辅助通道晚到 384 点（`24 ms`）时，仅把辅助通道后移统一保护延迟 384 点会让回归量恰好读入参考当前的同一源事件（拟合 $g=1$，残差归零即 **100% 目标自抵消**，NMSE `1.00`）；须按通道到达差把辅助历史补齐至 768 点才读取更早事件（$g=0$，保留目标，NMSE `0.00`）。

在 `E07-18` 中，$T_{60}=0.6\,\mathrm{s}$、步长 $8\,\mathrm{ms}$ 时每步**功率**衰减倍率为 $10^{-6\times 0.008/0.6}\approx 0.8318$（幅度倍率 $0.9120$ 若误用于方差，75 步只降 `30 dB`）。注意**图 70 仅包含 `(a)–(c)` 三个面板**，$T_{60}$ 功率衰减单位检验数据保存在 [`figure70_prediction_delays.json`](../../ch07/reports/figure70_prediction_delays.json) 与 [`delay_audio/MANIFEST.json`](../../ch07/delay_audio/MANIFEST.json)。

- [晚到参考](../../ch07/delay_audio/delay_reference.wav)
- [双通道观测](../../ch07/delay_audio/delay_array.wav)
- [统一历史（后移 384 点）](../../ch07/delay_audio/delay_common_history.wav)
- [校正历史（后移 768 点）](../../ch07/delay_audio/delay_aligned_history.wav)
- [统一历史残差（目标全消）](../../ch07/delay_audio/delay_common_residual.wav)
- [校正历史残差（目标保留）](../../ch07/delay_audio/delay_aligned_residual.wav)

```bash
.venv/bin/python -m codes.chapters.ch07.chapter07_experiments
.venv/bin/python -m codes.chapters.ch07.examples.mint_teaching_demo --check
.venv/bin/python -m codes.chapters.ch07.examples.generate_delay_audio --check
```

## 11. 第 8 章：多通道语音分离（E08-01–E08-27，图 37–38、55、71、101–103）

[第 8 章正文](../../../../chapters/08_speech-separation.md) 包含 27 道练习与 5 组音频（24 段 WAV），对应 `图 37`–`图 38`、`图 55`、`图 71`、概念图 `图 101`–`图 103` 及教学直觉图 `图 151`–`图 154`、`图 209`–`图 211`：

- **分离评价与经典盲分离**：`E08-01` SI-SDR 尺度不变性、`E08-02` 排列不变评分、`E08-03` 已知混合矩阵求逆与病态噪声、`E08-04` 最小失真回投影（Projection Back）、`E08-05` 掩码地板、`E08-06` 跨块身份关联、`E08-07` AuxIVA 单步迭代投影（IP）、`E08-08` ILRMA 非负谱模型、`E08-09` cACGMM 空间形状更新、`E08-10` 复数逐行 IP、`E08-11` 联合回投影、`E08-12` 静音活动门控先验反例、`E08-13` ILRMA 单步联合更新、`E08-14` 欠定 MNMF 辨识、`E08-15` 合同对角化重构。
- **CSS、掩码表示与进阶优化**：`E08-16` 跨块重叠区排列关联、`E08-17` 白化反例、`E08-18` 三矩阵共同对角边界、`E08-19` FastMNMF 雅可比、`E08-20` 加权混合一致性、`E08-21` 有界实/无界实/复理想掩码表示能力（`图 55`）、`E08-22` 混合一致性与 STFT 一致性不可交换（最大波形差 `1/8`）、`E08-23` Top-2 PCA 丢弱目标对比 OverIVA 背景正交约束、`E08-24` CSS 排列正确但跨块极性与标量增益跳变（`图 71`）、`E08-25` 卷积不变 CI-SDR 过拟合边界、`E08-26` 流式算力预算与单人段旁路门控、`E08-27` AuxIVA 无求逆秩一 ISS 对比 IP 收敛（5 轮均达最优值 $10^{-14}$ 内）。

### 11.1 已知矩阵解混与 CSS 重叠区排列对齐（主清单 9 WAV，关联 E08-02–E08-03、E08-16）

- **已知矩阵瞬时解混（`E08-02`–`E08-03`）**：双音源经已知混合矩阵 $\mathbf A=\begin{bmatrix}1 & 0.5\\ 0.2 & 1\end{bmatrix}$ 瞬时混合后直接求逆，用于验证排列与尺度约定：
    - [源 1](../../ch08/audio/separation_source1.wav)
    - [源 2](../../ch08/audio/separation_source2.wav)
    - [两通道混合](../../ch08/audio/separation_mixture.wav)
    - [恢复源 1](../../ch08/audio/separation_recovered1.wav)
    - [恢复源 2](../../ch08/audio/separation_recovered2.wav)
- **CSS 重叠区槽位排列对齐（`E08-16`）**：两段模拟分离块在 0.4 s 重叠区中槽位互换，利用重叠绝对相关匹配（`1.000` vs 错位 `20/101 ≈ 0.198`）重排并线性交叉淡化，将两槽 PCM SI-SDR 从 **`−3.34 dB`** 恢复至 **`+20.00 dB`**；低能量或模糊重叠时返回 `None` 拒绝盲猜：
    - [两条参考源](../../ch08/audio/css_overlap_reference.wav)
    - [单声道混合](../../ch08/audio/css_overlap_mixture.wav)
    - [未关联直接拼接](../../ch08/audio/css_overlap_naive.wav)
    - [关联后拼接](../../ch08/audio/css_overlap_aligned.wav)

<a name="sec-11-2"></a>

### 11.2 活动导引 GSS 教学链（独立清单 5 WAV + STATE.npz，关联 §8.4.5）

固定种子双麦双源合成模型，在正确活动标签下将参考麦去均值 SI-SDR 从 **`1.28 dB`** 提升至 **`13.76 dB`**；若目标活动全部漏标则旁路回参考麦。完整参数与中间掩码/协方差状态保存在 [`gss_audio/MANIFEST.json`](../../ch08/gss_audio/MANIFEST.json) 与 [`STATE.npz`](../../ch08/gss_audio/STATE.npz)：

- [源 1](../../ch08/gss_audio/source_1.wav)
- [源 2](../../ch08/gss_audio/source_2.wav)
- [双麦混合](../../ch08/gss_audio/mixture.wav)
- [正确活动输出](../../ch08/gss_audio/enhanced_correct.wav)
- [目标漏标输出](../../ch08/gss_audio/enhanced_missed.wav)

### 11.3 有界实、无界实与复理想掩码表示能力（独立清单 6 WAV，关联 E08-21、图 55）

双音混合在 500 Hz 发生相消（需增益 `5`）而在 1250 Hz 发生相位旋转（需复掩码 $(1+\mathrm j)/2$）。稳态窗读回 PCM 误差表明：有界实掩码（`[1, 0.5]`）NMSE 为 **`0.570`**，无界实掩码（`[5, 0.5]`）恢复幅度后仍留相位误差 **`0.250`**，仅复理想掩码归零（**`0.000`**）。详见 [`mask_audio/MANIFEST.json`](../../ch08/mask_audio/MANIFEST.json)。

- [目标源](../../ch08/mask_audio/mask_target.wav)
- [另一源](../../ch08/mask_audio/mask_other.wav)
- [两源混合](../../ch08/mask_audio/mask_mixture.wav)
- [有界实掩码](../../ch08/mask_audio/mask_bounded_real.wav)
- [无界实掩码](../../ch08/mask_audio/mask_unbounded_real.wav)
- [复理想掩码](../../ch08/mask_audio/mask_complex_oracle.wav)

<a name="sec-11-4"></a>

### 11.4 排列正确后的连续极性与标量增益拼接（独立清单 4 WAV，关联 E08-24、图 71）

前后两块槽位顺序完全一致，但后块带有 `−2×` 标量缩放；仅凭观测重叠区最小二乘可恢复精确校准因子 `−1/2`。在后稳态窗内，未校准拼接、仅翻极性与完整标量校准的解析 NMSE 分别为 **`9.00`**、**`1.00`** 与 **`0.00`**（SI-SDR 对单块缩放不敏感，不可单独用于验证增益连续性）。详见 [`css_audio/MANIFEST.json`](../../ch08/css_audio/MANIFEST.json)。

- [共同双槽参考](../../ch08/css_audio/css_reference.wav)
- [未校准拼接](../../ch08/css_audio/css_naive.wav)
- [仅翻极性](../../ch08/css_audio/css_polarity.wav)
- [完整标量校准](../../ch08/css_audio/css_corrected.wav)

```bash
.venv/bin/python -m codes.chapters.ch08.chapter08_experiments
.venv/bin/python -m codes.chapters.ch08.examples.gss_teaching_demo --check
.venv/bin/python -m codes.chapters.ch08.examples.mask_representation_demo --check
.venv/bin/python -m codes.chapters.ch08.examples.generate_css_audio --check
```

## 12. 第 9 章：声源追踪（E09-01–E09-23，图 21、39、56、72、104–105、125）

[第 9 章正文](../../../../chapters/09_source-tracking.md) 包含 **23 道代码练习**（`E09-01`–`E09-23`）与 3 组音频（6 段 WAV），对应 `图 21`、`图 39`、`图 56`、`图 72`、概念图 `图 104`–`图 105`、`图 125` 及教学直觉图 `图 155`–`图 157`、`图 212`–`图 214`：

- **基础滤波与多目标关联**：`E09-01` 缺测纯预测、`E09-02` 角度回绕差、`E09-03` 粒子权重归一化、`E09-04` 两类过程噪声建模、`E09-05` 马氏距离新息门控、`E09-06` 双轨交叉帧身份错配（未滤波 OSPA 为 0 却发生两次 ID 交换）、`E09-07` 两帧粒子先验支持、`E09-08` 观测时间外推、`E09-09` IMM 交互混合与均值散布、`E09-10` EKF 单步、`E09-11` 无迹变换矩、`E09-12` 圆周歧义与对数粒子权重、`E09-13` PHD 人数方差与伯努利空观测（存在概率 `2/7` vs `18/23`）、`E09-14` OSPA/GOSPA 边界、`E09-15` 固定滞后 RTS 平滑与乱序观测融合、`E09-16` 宽带移动双麦 PCM 追踪、`E09-17` 相关观测增益衰减与纯方位尺度不可辨识（`图 56`）。
- **生命周期、球面方向与复杂场景**：`E09-18` 两模式 IMM 连续缺测递推（保留跨模式均值散布项，首次融合均值 `1.95°`、方差 `0.897 deg²`）、`E09-19` 双麦 PCM 轨迹生命周期与两种龄期协议（`图 72`）、`E09-20` 已知刚体旋转与球面 $\mathbb S^2$ 共轭 von Mises–Fisher 更新（后验集中度 $\kappa=5$、方向 `[0.8, 0.6, 0]`、期望长度 `0.800 < 1`）、`E09-21` 本机扬声器残余回声杂波扇区门控、`E09-22` 视听异构延迟回溯与视场盲区漏检、`E09-23` 对称交叉轨迹 JPDA 边缘关联权重与均值散布扩散（$\tilde P_1=+0.0396\ \mathrm{deg}^2$）对比硬指派 GNN。

### 12.1 声像平移反例与自由场匀速移动声源（主清单 1 WAV + 独立清单 3 WAV）

- **等功率双声道声像移动（非物理波前）**：仅靠 $\cos\phi / \sin\phi$ 改变左右增益，无传播时差与 HRTF，不可用于验证 DOA 追踪误差：
    - [双声道声像移动](../../ch09/audio/tracking_pan.wav)
- **自由场静止 vs 匀速移动双麦接收（`moving_audio`）**：220/320 Hz 连续源从 `(-0.8, 1.5) m` 以 `0.8 m/s` 匀速运动，逐接收点求解迟滞发射时刻与 $1/r$ 衰减；完整每 10 ms 轨迹真值见 [`moving_audio/MANIFEST.json`](../../ch09/moving_audio/MANIFEST.json)：
    - [源时轴参考](../../ch09/moving_audio/source.wav)
    - [静止源双麦接收](../../ch09/moving_audio/static_array.wav)
    - [匀速移动源双麦接收](../../ch09/moving_audio/moving_array.wav)

<a id="tracking-model-lifecycle-sphere-exercises"></a>

### 12.2 宽带移动缺测追踪与双麦 PCM 轨迹生命周期（独立清单 2 WAV，关联 E09-16、E09-19、图 72）

32 音宽带源（300–3400 Hz，等幅 $1/\sqrt{32}$）在发射时轴 `[0.82, 1.08] s` 静音以制造真实缺测，双麦叠加独立传感器噪声（完整模型见 [`tracking_audio/MANIFEST.json`](../../ch09/tracking_audio/MANIFEST.json)）。每 512 点窗、160 点帧移共 197 帧（帧中心状态时刻早于整窗可用时刻 `16.03 ms`）：在 173 个有效检测帧上，Kalman 滤波将读回 PCM 原始 GCC-PHAT 角度 RMSE 从 **`2.82°`** 降至 **`1.15°`**；24 个缺测帧纯预测 RMSE 为 **`0.353°`**。

同一双麦 PCM 驱动单目标生命周期管理器（连续 3 帧确认、龄期严格大于 `0.20 s` 退役），两种时间协议给出不同发布帧数：

| 协议 | 首次确认事件可用时刻（s） | 退役帧与可用时刻 | 再次确认可用时刻（s） | 已确认发布帧数/总帧数 |
|---|---:|---|---:|---|
| 可用时刻减最近测量时刻 | 0.052 | 第 100 帧，1.032 s，龄期 6593 tick | 1.112 | 187/197 |
| 状态时刻减最近测量时刻 | 0.052 | 第 102 帧，1.052 s，龄期 6720 tick | 1.112 | 189/197 |

- [源参考](../../ch09/tracking_audio/source.wav)
- [带噪双麦观测](../../ch09/tracking_audio/array_noisy.wav)

```bash
.venv/bin/python -m codes.chapters.ch09.chapter09_experiments
.venv/bin/python -m codes.chapters.ch09.examples.moving_source_audio --check
.venv/bin/python -m codes.chapters.ch09.examples.chapter09_tracking_audio --check
.venv/bin/python -m codes.chapters.ch09.examples.tracking_lifecycle_demo
```

## 13. 第 10 章：实时工程实现与故障恢复（E10-01–E10-28，图 22、24、35、40、57–58、73、106–107）

[第 10 章正文](../../../../chapters/10_engineering-practice.md) 包含 28 道练习与 6 组音频（29 段 WAV），对应 `图 22`、`图 24`、`图 35`、`图 40`、`图 57`–`图 58`、`图 73`、概念图 `图 106`–`图 107` 及教学直觉图 `图 158`–`图 160`、`图 215`–`图 216`：

- **实时管线、定点与事件边界**：`E10-01` 时钟偏差累计、`E10-02` VAD 两帧尾音保持、`E10-03` 环形缓冲容量、`E10-04` 帧期限检查、`E10-05` 削波与低电平量化、`E10-06` AGC 增益更新、`E10-07` 帧/字节转换、`E10-08` 块长适配、`E10-09` 极性接反（音频见[本手册 §6.1](#polarity-calibration-audio)）、`E10-10` 固定点 Q 格式范围、`E10-11` 多级流水延迟、`E10-12` 丢包统计、`E10-13` 功率谱减与谱地板、`E10-14` 六帧预算（平均 RTF `0.75` 仍三次超时，峰值 `667.5 KiB`）、`E10-15` VAD 预卷/挂起半开区间、`E10-16` 服务时间等于到达周期的整数刻度零丢帧边界、`E10-17` 变长回调与 ADC-DAC 时间戳映射、`E10-18` 谱减截断偏差、`E10-19` 无抗混叠抽取混叠、`E10-20` 分块峰值 AGC、`E10-21` MCRA 软更新递推、`E10-22` 有限 RIR 尾部逆积分、`E10-23` 非抢占任务阻塞响应（`16 ms` vs 上界 `17 ms`）、`E10-24` 单设备外部计时尺度不可辨识（`图 57`）、`E10-25` 噪声突变统计失配（`图 58`）、`E10-26` 已知坏麦同步重建 MVDR 约束（`图 73`）、`E10-27` PDM CIC 抽取位宽滚降与边沿偏斜、`E10-28` ITU-T P.340 双工分级与 P.808 众包听测筛查。

### 13.1 削波/丢帧、谱减地板、100 ppm 时钟漂移与分块 AGC（主清单 17 WAV）

- **硬件与链路常见失真（`E10-05`–`E10-06`）**：±0.3 硬削波后回缩放、0.02 低电平直接量化与 100 ms 置零丢帧：
    - [原始合成音](../../ch10/audio/engineering_reference.wav)
    - [削波失真](../../ch10/audio/engineering_clipped.wav)
    - [低电平量化](../../ch10/audio/engineering_low_level.wav)
    - [100 ms 丢帧](../../ch10/audio/engineering_dropout.wav)
- **功率谱减与谱地板（`E10-13`）**：前 0.4 s 纯噪声估计固定噪声谱；前奏读回 RMS 由带噪 `0.0697` 降至 4% 地板 `0.0404` 与零地板 `0.0381`（零地板伴随稀疏颗粒化“音乐噪声”）：
    - [无噪目标](../../ch10/audio/spectral_clean.wav)
    - [独立噪声](../../ch10/audio/spectral_noise.wav)
    - [带噪输入](../../ch10/audio/spectral_noisy.wav)
    - [4% 谱地板输出](../../ch10/audio/spectral_floor04.wav)
    - [零谱地板输出](../../ch10/audio/spectral_floor00.wav)
- **100 ppm 采样时钟漂移（`图 35`）**：第二路以 `16001.6 Hz` 采样 500/1500 Hz 双音；按同索引直接平均在 `t ≈ 3.334 s` 触发 1500 Hz 首次完全相消零点：
    - [共同时钟参考](../../ch10/audio/clock_reference.wav)
    - [双时钟输入](../../ch10/audio/clock_array.wav)
    - [同索引直接平均](../../ch10/audio/clock_index_mean.wav)
    - [理想共同时钟目标](../../ch10/audio/clock_oracle_mean.wav)
- **分块峰值 AGC 的块长依赖（`E10-20`）**：时间常数同为 `20/200 ms`，100 ms 大块因整块寻峰将 `0.525 s` 强音前段提前压低（0.5–0.52 s 输出/输入 RMS 比 `0.933` vs 10 ms 块 `7.47`），误沿用 10 ms 系数在 1.0–1.1 s 释放严重滞后（`1.95` vs `6.41`）：
    - [共同输入](../../ch10/audio/agc_blocks_input.wav)
    - [10 ms 正确系数](../../ch10/audio/agc_blocks_10ms.wav)
    - [100 ms 正确系数](../../ch10/audio/agc_blocks_100ms.wav)
    - [100 ms 误用 10 ms 系数](../../ch10/audio/agc_blocks_100ms_wrong_alpha.wav)

### 13.2 噪声突变统计失配（独立清单 6 WAV，关联 E10-25、图 58）

500/1500 Hz 目标叠加噪声（1.2 s 处噪声标准差由 `0.03` 突增至 `0.12`，功率增 16 倍），对比纯噪声前奏固定估计、被目标活动污染的估计与已知逐样本方差离线基准；完整双窗浮点分解与 PCM 评分见 [`noise_audio/MANIFEST.json`](../../ch10/noise_audio/MANIFEST.json)。

- [目标参考](../../ch10/noise_audio/noise_reference.wav)
- [噪声实现](../../ch10/noise_audio/noise_component.wav)
- [目标加噪声输入](../../ch10/noise_audio/noise_mixture.wav)
- [前奏固定估计输出](../../ch10/noise_audio/noise_fixed.wav)
- [目标污染估计输出](../../ch10/noise_audio/noise_polluted.wav)
- [已知方差离线基准](../../ch10/noise_audio/noise_known_variance.wav)

<a id="known-channel-failure-exercise"></a>

### 13.3 已知坏麦后同步重建 MVDR 约束（独立清单 6 WAV，关联 E10-26、图 73）

三通道观测目标响应 $\vec d=[1,1,1]^\top$、噪声协方差由三角混合 $\mathbf B$ 生成，健康 MVDR 权重为 $[1,-1/2,1/2]^\top$。当通道 0 故障置零时，直接沿用旧权重会令有效权重退化为 $[-1/2,1/2]^\top$ 从而**完全抵消目标**（目标增益 `0`）。

将选择矩阵同步作用于观测、导向矢量与协方差并重解，可得 $[0,1/2,1/2]^\top$（目标增益恢复为 `1`）。两种故障后方案的总 NMSE 恰好同为 **`1.500`**，说明“相同总 MSE 可能掩盖完全相反的目标存活状态”；完整整数能量对账见 [`channel_audio/MANIFEST.json`](../../ch10/channel_audio/MANIFEST.json)。

| 方案 | 目标增益 | 目标损伤功率 | 残余噪声功率 | 解析 NMSE | 实际 PCM NMSE |
|---|---:|---:|---:|---:|---:|
| 健康 MVDR 权重 | `1` | `0` | `0.0025` | `0.500` | `0.500` |
| 坏麦后沿用旧权重 | `0` | `0.0050` | `0.0025` | `1.500` | `1.500` |
| 坏麦后同步重建约束 | `1` | `0` | `0.0075` | `1.500` | `1.500` |

- [目标参考](../../ch10/channel_audio/channel_reference.wav)
- [健康三通道观测](../../ch10/channel_audio/channel_healthy_array.wav)
- [第 0 路置零三通道观测](../../ch10/channel_audio/channel_faulty_array.wav)
- [健康权重输出](../../ch10/channel_audio/channel_healthy_output.wav)
- [坏麦沿用旧权重](../../ch10/channel_audio/channel_stale_output.wav)
- [重建约束输出](../../ch10/channel_audio/channel_recomputed_output.wav)

```bash
.venv/bin/python -m codes.chapters.ch10.chapter10_experiments
.venv/bin/python -m codes.chapters.ch10.examples.generate_noise_mismatch --check
.venv/bin/python -m codes.chapters.ch10.examples.generate_channel_audio --check
```

<a id="selection-audio"></a>

## 14. 第 11 章：系统综合与选型决策（E11-01–E11-22，图 41–42、59、74、108）

[第 11 章正文](../../../../chapters/11_selection-guide.md) 包含 22 道练习与 2 组音频（12 段 WAV），对应 `图 41`–`图 42`、`图 59`、`图 74`、概念图 `图 108` 及教学直觉图 `图 161`–`图 162`、`图 220`：

- **约束筛选与统计门禁**：`E11-01` 资源约束、`E11-02` 失败率统计、`E11-03` 合并微平均 WER、`E11-04` 延迟分位数、`E11-05` 圆阵间距选型、`E11-06` 会议单路延迟选型、`E11-07` 车载时钟偏移选型、`E11-08` 零失败单侧风险界、`E11-09` 六会话配对单侧符号检验（$p=0.1875$）、`E11-10` 硬约束 Pareto 集、`E11-11` 同时风险界与违约分母、`E11-12` 模块级联交互、`E11-13` 单场景 FIR 降噪与目标失真权衡、`E11-14` 区间支配与硬阈值三态判定、`E11-15` 两小时零误触发泊松 95% 率上界（`1.50 次/小时`）、`E11-16` ORC-WER 话段拆分敏感性、`E11-17` 时间窗编辑误差可超 100%、`E11-18` 跨两任务场景 FIR 权重切换、`E11-19` 评分缺失覆盖率与未定义总 WER、`E11-20` 同阵列 WNG/响应误差/延迟三态验收（`图 74`）、`E11-21` 车载多音区总线漂移与双讲保护、`E11-22` 座舱扩声（ICC）啸叫裕度与 3QUEST 判据。

### 14.1 干扰衰减 vs 目标高频失真（主清单 4 WAV，关联 E11-13）

双音目标（500/1500 Hz）叠加 3500 Hz 干扰，对比 500 Hz 单位归一的 3 抽头与 9 抽头对称 FIR（群延迟 `1` 点与 `4` 点）：9 抽头把 3500 Hz 干扰多压低 `27.6 dB`，却把 1500 Hz 目标压低至 `0.206`，导致按群延迟对齐后的整体 NMSE 反劣于 3 抽头。

| 候选 | 1500 Hz 幅度保留，浮点 / PCM | 3500 Hz 衰减，浮点 / PCM（dB） |
|---|---:|---:|
| 3 抽头 | `0.899 / 0.899` | `6.57 / 6.57` |
| 9 抽头 | `0.206 / 0.206` | `34.16 / 34.16` |

| 候选 | 对齐后整体 NMSE，浮点（dB） | 对齐后整体 NMSE，PCM（dB） |
|---|---:|---:|
| 3 抽头 | `−9.38` | `−9.38` |
| 9 抽头 | `−5.01` | `−5.01` |

- [双音目标参考](../../ch11/audio/selection_clean.wav)
- [共同混合输入](../../ch11/audio/selection_mixture.wav)
- [3 抽头输出](../../ch11/audio/selection_fir3.wav)
- [9 抽头输出](../../ch11/audio/selection_fir9.wav)

### 14.2 跨两任务场景选型与权重区间极小极大（独立清单 8 WAV，关联 E11-18、图 59）

同两款滤波器分别运行于单音 500 Hz 场景（9 抽头解析 NMSE **`0.000384`** 远优于 3 抽头 `0.220`）与双音 500/1500 Hz 场景（3 抽头 **`0.115`** 优于 9 抽头 `0.315`）。单音场景权重 $q$ 跨过切换点 `0.477` 时胜者翻转；当 $q\in[0.25, 0.75]$ 未知时，最坏组合 NMSE 选 3 抽头（`0.194` vs `0.237`）。完整 PCM 指标见 [`scenario_audio/MANIFEST.json`](../../ch11/scenario_audio/MANIFEST.json)。

- 单音场景：
    - [单音参考](../../ch11/scenario_audio/selection_single_target.wav)
    - [单音混合](../../ch11/scenario_audio/selection_single_mixture.wav)
    - [单音 3 抽头](../../ch11/scenario_audio/selection_single_fir3.wav)
    - [单音 9 抽头](../../ch11/scenario_audio/selection_single_fir9.wav)
- 双音场景：
    - [双音参考](../../ch11/scenario_audio/selection_dual_target.wav)
    - [双音混合](../../ch11/scenario_audio/selection_dual_mixture.wav)
    - [双音 3 抽头](../../ch11/scenario_audio/selection_dual_fir3.wav)
    - [双音 9 抽头](../../ch11/scenario_audio/selection_dual_fir9.wav)

```bash
.venv/bin/python -m codes.chapters.ch11.chapter11_experiments
.venv/bin/python -m codes.chapters.ch11.examples.generate_selection_audio --check
```

## 15. 第 12 章：声学成像与噪声诊断（E12-01–E12-18，图 62–64、75、109–110）

[第 12 章正文](../../../../chapters/12_acoustic-imaging.md) 包含 18 道练习与 1 套 24 kHz 快拍音频（5 段 WAV），对应 `图 62`–`图 64`、`图 75`、概念图 `图 109`–`图 110` 及教学直觉图 `图 163`–`图 166`、`图 217`。上游 Acoular 与 Chardon DAMAS 原代码契约见 [源码复现手册 §5.1](04_source_reproduction.md#imaging-author-source)。

<a id="imaging-exercises-audio"></a>

### 15.1 18 道声学成像练习核验要点（E12-01–E12-18）

| 题号 | 独立核验要点 | 关键数值与边界 |
|---|---|---|
| `E12-01` | 正频率复幅度、峰幅与均方 CSM | `0.2 cos` 复幅 `0.2` 对应均方 `0.02`；幅度翻倍使 CSM 四倍 |
| `E12-02` | DAMAS 顺序迭代与停止准则 | 前两轮手算、前向 vs 双向遍历、近重复列慢收敛 |
| `E12-03` | 跨快拍平衡相位码与时间正交 | 20 快拍交叉项抵消；同频 cos/sin 仍保持谱相干 |
| `E12-04` | 相干源下非相干逆解的假成功 | 真值 `(1, 0.25)` 被误解为 `(1.2, 0.45)`，扫描零残差但完整 CSM 残差非零 |
| `E12-05` | 重复列、离网格与 441 格二维泄漏 | 球面传播下弱源局部峰偏 `30 mm`，直接累加扫描图得 `72.17` 而非真总量 `1.25` |
| `E12-06` | 对角删除（DR）改变观测矩阵 | 目标自谱一并被删，导致不定矩阵与负扫描值 |
| `E12-07` | 已知增益矩阵校准 | 数据域校准，不可按每幅扫描图峰值独立归一 |
| `E12-08` | 单频区域积分与五 WAV 读回对账 | 源总量 `1.25` vs 扫描总和 `1.5625`；先线性求和再转 dB |
| `E12-09` | 完整 CSM CLEAN-SC 扣除分量 | 逐项核对 `B, h, G, D` 与累计分配量 |
| `E12-10` | 完整 Frobenius vs 半三角 CMF 目标 | 非对角实/虚部须乘 $\sqrt{2}$，最优解 `41/25` vs `41/21` |
| `E12-11` | 窗能量与单边谱 DC/Nyquist 端点 | 端频不翻倍，按实际完整帧数计数 |
| `E12-12` | 改变源参考位置 | 传播列与每源量同步变换，传感器 CSM 不变 |
| `E12-13` | 频带积分与点源量/面密度区别 | 离散点量不乘格面积，面密度才乘面积 |
| `E12-14` | 白噪声与源量联合可辨识性 | 两麦可联合解 `q=2, σ²=0.5`，单麦不可拆分 |
| `E12-15` | 同一合法 CSM 的两类 NNLS 目标（`图 75`） | 完整 CSM 拟合得 `(1, 0)`，扫描图 LS 得 `(16/17, 0)` |
| `E12-16` | 四传播列各异却秩 3 不可辨识 | 三个不同非负源分配产生同一 `2I` 观测 |
| `E12-17` | 函数波束形成特征谱幂次压缩 | $1/\nu$ 幂次与回代 $\nu$ 次保持单源真声级并压低旁瓣 |
| `E12-18` | 二阶厄米平方根、积分不守恒与弱源低估 | 闭式开方；高指数 $\nu$ 改变全图总和并压低邻近弱源 |

### 15.2 五份 24 kHz 已知传播快拍 WAV（独立清单 5 WAV）

20 个 2400 点快拍（2 kHz，保留 4 点因果传播尾共 48004 点），稳态窗 `[252, 2160)` 共 159 周期提取单频均方 CSM。相位编码条件读回 PCM 扫描约为 `(1.062, 0.500)`；同相条件为 `(1.312, 0.750)`，非相干模型误解为 `(1.200, 0.450)`。完整复幅度与清单见 [`imaging_audio/MANIFEST.json`](../../ch12/imaging_audio/MANIFEST.json)。

| 文件 | 通道 | 内容 |
|---|---:|---|
| [source_1.wav](../../ch12/imaging_audio/source_1.wav) | 1 | 共同第一源，2 kHz，块间相位不变 |
| [source_2_phase_code.wav](../../ch12/imaging_audio/source_2_phase_code.wav) | 1 | 第二源在 20 快拍取平衡正负相位码 |
| [source_2_coherent.wav](../../ch12/imaging_audio/source_2_coherent.wav) | 1 | 第二源始终与第一源同相 |
| [array_phase_code.wav](../../ch12/imaging_audio/array_phase_code.wav) | 2 | 相位码条件的真实两路 PCM 混合，麦 1 在前 |
| [array_coherent.wav](../../ch12/imaging_audio/array_coherent.wav) | 2 | 同相条件的真实两路 PCM 混合，麦 1 在前 |

```bash
.venv/bin/python -m codes.chapters.ch12.chapter12_exercises
.venv/bin/python -m codes.chapters.ch12.examples.generate_imaging_audio --check
```

<a id="distributed-exercises-audio"></a>

## 16. 第 13 章：分布式无线麦克风阵列（E13-01–E13-21，图 65–67、111–112）

[第 13 章正文](../../../../chapters/13_distributed-enhancement.md) 包含 21 道练习与 1 套 17 段 WAV 音频，对应 `图 65`–`图 67`、概念图 `图 111`–`图 112` 及教学直觉图 `图 167`–`图 170`。上游源码契约见 [源码复现手册 §5.2](04_source_reproduction.md#distributed-reproduction)。

基础设定为两节点四麦目标响应 $[1, 1/2, 2, -1/2]^\top$（节点 1 估计 $s$，节点 2 估计 $2s$）：白噪声集中式最优 NMSE 为 $2/13\approx 0.154$（仅本地 `4/9 ≈ 0.444`），相关噪声最优 NMSE 降至 $8/69\approx 0.116$。

### 16.1 21 道分布式练习核验要点（E13-01–E13-21）

| 题号 | 核验主题与核心结论 |
|---|---|
| `E13-01` | 复目标共轭方向：共轭定向向量与复广播向量须同步取共轭以保持互协方差一致 |
| `E13-02` | 广播复尺度不变性：远端广播乘以非零复标量并同步变换接收统计，全局权重与 NMSE (`2/13`) 严格不变 |
| `E13-03` | 单步顺序压缩更新：逐节点解析闭式更新逐步逼近集中式最小均方解 |
| `E13-04` | 轮转（round-robin）顺序更新：14 次更新后收敛至集中式最优 NMSE（`图 66`） |
| `E13-05` | 同时（simultaneous）与半步松弛更新：分别在 26 次与 76 次更新收敛；区分缓存接收系数组合与陈旧快照 |
| `E13-06` | 多目标一维广播秩亏：两目标仅传 1 路标量时第二目标 MSE 升至 `1/2`，需提升广播维度 |
| `E13-07` | 零广播删列回退策略：默认拒绝零压缩广播，显式删列后平稳回退至本地最优（NMSE `4/9`） |
| `E13-08` | 非半正定统计检验与对角加载：拒绝非 PSD 协方差，并量化对角加载引入的目标增益偏移 |
| `E13-09` | 通信带宽预算：单通道 PCM16 广播需 `256 kbit/s`，未压缩复 STFT 传输需 `1.028 Mbit/s` |
| `E13-10` | 节点矩阵内存对比：每节点仅维护局部压缩协方差（`400 B`）对比集中式全阵列协方差（`1024 B`） |
| `E13-11` | 100 ppm 采样率漂移补偿：不补偿直接融合 NMSE 恶化至 `0.351`，已知速率连续状态线性 SRC 恢复至 `0.136` |
| `E13-12` | 连续 5 包（800 点）丢包缺口：缺口内远端补零 NMSE 升至 `0.682`，显式切回本地 MWF 稳在 `0.444`（`图 67`） |
| `E13-13` | 远端广播 PCM16 传输量化：给出量化扰动误差上界，并在 17 段 WAV 上完成解析/浮点/PCM 三层对账 |
| `E13-14` | 三变量 Jacobi 发散对照：不松弛同时更新发散，0.5 步长松弛迭代 40 步稳定收敛 |
| `E13-15` | Robbins–Monro 在线步长条件：核验 $\sum \mu_t=\infty$ 且 $\sum \mu_t^2<\infty$ 对在线统计跟踪的收敛边界 |
| `E13-16` | 三节点树形汇聚协议：验证汇聚消息总次数及减去自身贡献后的去自身和计算 |
| `E13-17` | 秩一 GEVD 压缩方向：验证广义特征值 (`5, 1`) 与主特征向量对应的最优压缩空间 |
| `E13-18` | 广播坐标缩放后的统计重映射：广播乘 2 后若不重映射统计，矩阵虽保持正定却导致错误权重 |
| `E13-19` | AES67/PTPv2 与自由晶振相位预算：对比 `±1 μs` 同步时钟与 100 ppm 自由晶振在高频的相位偏移 |
| `E13-20` | DASF 统一子空间与双约束 LCMV：展示压缩维数不足时双线性约束锁死，提高广播秩后解锁复原 |
| `E13-21` | DWACD 双窗互谱相位斜率与联合活动门控：静音或单讲门控无效帧不参与 SRO 斜率回归 |

### 16.2 17 份 16 kHz 分布式对照音频（独立清单 17 WAV，图 65–67）

稳态评分窗 `[1600, 30400)`（28800 点），丢包缺口窗 `[16000, 16800)`（800 点）；完整整数分母与浮点分量分解见 [`distributed_audio/MANIFEST.json`](../../ch13/distributed_audio/MANIFEST.json)。

| 音频文件 | 通道 | 实验设定与稳态 PCM NMSE |
|---|---:|---|
| [reference_node1.wav](../../ch13/distributed_audio/reference_node1.wav) | 1 | 节点 1 干目标参考 $s$ |
| [reference_node2.wav](../../ch13/distributed_audio/reference_node2.wav) | 1 | 节点 2 干目标参考 $2s$ |
| [array_white.wav](../../ch13/distributed_audio/array_white.wav) | 4 | 空间不相关干扰四通道观测 |
| [array_correlated.wav](../../ch13/distributed_audio/array_correlated.wav) | 4 | 空间相关干扰四通道观测 |
| [local_node1.wav](../../ch13/distributed_audio/local_node1.wav) | 1 | 仅节点 1 本地 MWF（稳态 NMSE `0.444`） |
| [remote_scalar_white.wav](../../ch13/distributed_audio/remote_scalar_white.wav) | 1 | 远端压缩标量广播 $2x_3-x_4/2$（非增强输出） |
| [central_white.wav](../../ch13/distributed_audio/central_white.wav) | 1 | 白噪声集中式参考（`0.154`） |
| [compressed_white.wav](../../ch13/distributed_audio/compressed_white.wav) | 1 | 白噪声等效固定压缩广播（`0.154`，与集中式一致） |
| [central_correlated.wav](../../ch13/distributed_audio/central_correlated.wav) | 1 | 相关噪声集中式参考（`0.116`） |
| [compressed_correlated.wav](../../ch13/distributed_audio/compressed_correlated.wav) | 1 | 相关噪声适配压缩广播（`0.116`，与集中式一致） |
| [stale_correlated.wav](../../ch13/distributed_audio/stale_correlated.wav) | 1 | 相关场景沿用旧白噪声广播方向（退化至 `0.154`） |
| [central_node2_correlated.wav](../../ch13/distributed_audio/central_node2_correlated.wav) | 1 | 相关场景节点 2 集中式参考输出（`0.116`） |
| [transport_pcm16_white.wav](../../ch13/distributed_audio/transport_pcm16_white.wav) | 1 | 远端广播经 PCM16 量化读回再融合（`0.154`） |
| [clock_misaligned_white.wav](../../ch13/distributed_audio/clock_misaligned_white.wav) | 1 | 远端快 100 ppm 直接融合（恶化至 `0.351`） |
| [clock_linear_corrected_white.wav](../../ch13/distributed_audio/clock_linear_corrected_white.wav) | 1 | 已知速率线性 SRC 补偿融合（`0.136`） |
| [packet_zerofill_white.wav](../../ch13/distributed_audio/packet_zerofill_white.wav) | 1 | 800 点缺口远端补零（稳窗 `0.169`，缺口内 `0.682`） |
| [packet_local_fallback_white.wav](../../ch13/distributed_audio/packet_local_fallback_white.wav) | 1 | 800 点缺口显式切回本地 MWF（稳窗 `0.162`，缺口内 `0.444`） |

```bash
.venv/bin/python -m codes.chapters.ch13.chapter13_exercises
.venv/bin/python -m codes.chapters.ch13.examples.generate_distributed_audio --check
```

<a id="wearable-exercises-audio"></a>

## 17. 第 14 章：空间声场与可穿戴阵列（E14-01–E14-16，图 76–79、113–114）

[第 14 章正文](../../../../chapters/14_spatial-wearable-arrays.md) 配有 16 道纯 NumPy 练习与 1 套 6 段 WAV 音频，对应 `图 76`–`图 79`、概念图 `图 113`–`图 114` 及教学直觉图 `图 171`–`图 174`、`图 218`：

- **球谐声场、DirAC 与渲染解码**：`E14-01` 四面体 FOA 编码、`E14-02` 开球径向模态零陷、`E14-03` 三维欧拉旋转对偶、`E14-04` 有功声强与扩散度、`E14-05` DirAC 直达/扩散流能量分解、`E14-14` FOA `max-rE` 扬声器解码、`E14-15` SOFA `SimpleFreeFieldHRIR` 坐标约定与头部追踪延迟容限、`E14-16` 刚性球二阶 HOA 对比 FOA 低频 WNG 跌落 `22.22 dB`。
- **可穿戴双耳匹配、风噪与通透**：`E14-06` BSM-MagLS 交替相位投影与目标单调性、`E14-07` BSM 方向加权与 Tikhonov 正则化权衡、`E14-08` BMVDR 参考麦混合系数 $\beta$ 折中、`E14-09` Corcos 湍流风噪相干长度、`E14-10` 气导与耳道内麦跨模态 MVDR/MMSE 融合及朴素逆均衡噪声放大、`E14-11` TWS 通透模式处理延迟与梳状陷波、`E14-12` 可穿戴 SoC 算力/SRAM/帧延迟预算、`E14-13` 六 WAV 解析/浮点/PCM16 三层对账。

六份 16 kHz、2.0 s 数学合成样本（目标 250/4000 Hz 双音，稳窗 `[1600, 30400)`，共同增益 1）：外麦在 125/375 Hz 承受强非相干风噪，内麦 4000 Hz 衰减至 `0.1×`；单通道朴素逆均衡将 5000 Hz 底噪功率放大 **`100` 倍**，而跨模态分频带 MVDR 融合将稳态 MSE 降至 **`2.97×10⁻⁴`**；通透模式 `2.0 ms`（32 点）延迟令 250 Hz 半波反相相消、4000 Hz 同相倍增。详见 [`wearable_audio/MANIFEST.json`](../../ch14/wearable_audio/MANIFEST.json)。

- [干净双音自语音参考](../../ch14/wearable_audio/wearable_clean_ref.wav)
- [受风双麦气导观测](../../ch14/wearable_audio/wearable_air_wind_2ch.wav)
- [耳道闭塞内麦观测](../../ch14/wearable_audio/wearable_inear_occluded.wav)
- [内麦单通道朴素逆均衡](../../ch14/wearable_audio/wearable_inear_equalized.wav)
- [气导+内麦跨模态 MVDR 融合](../../ch14/wearable_audio/wearable_fused_output.wav)
- [直达漏声+2 ms 通透梳状](../../ch14/wearable_audio/wearable_hearthrough_comb.wav)

```bash
.venv/bin/python -m codes.chapters.ch14.chapter14_exercises
.venv/bin/python -m codes.chapters.ch14.examples.generate_wearable_audio --check
.venv/bin/python scripts/make_wearable_figures.py
```

<a id="tse-exercises-audio"></a>

## 18. 第 15 章：条件目标提取与多说话人日志（E15-01–E15-15，图 80–83、115、126）

[第 15 章正文](../../../../chapters/15_target-extraction-diarization.md) 配有 15 道纯 NumPy 练习与 1 套 6 段 WAV 音频，对应 `图 80`–`图 83`、概念图 `图 115`、`图 126` 及教学直觉图 `图 175`–`图 176`、`图 219`：

- **条件目标提取与距离气泡**：`E15-01` 目标存在/沉默双态地板损失、`E15-02` 单人擦音零重叠旁路门限、`E15-03` 球面波同向距离气泡 LCMV、`E15-04` 纯相位与球面 $1/r$ 衰减距离气泡失配分析、`E15-05` 小孔径（$d = 2\ \mathrm{cm}$）Tikhonov 正则化权衡、`E15-12` 二抽头距离气泡三层 PCM 对账、`E15-14` 注册声纹串音污染与排他门控池化净化、`E15-15` FiLM 仿射条件调制与唇部遮挡视觉置信度门控回退（临界置信度 $c_v^\star=0.55$）。
- **多说话人日志与视听同步**：`E15-06` 六帧重叠会议 DER 分解与标签置换不变性、`E15-07` 硬单标签聚类 DER 理论下界、`E15-08` 虚警与漏检叠加导致合法超 100% DER 构造、`E15-09` 空谱联合 TS-VAD 贝叶斯对数几率融合、`E15-10` 排他软门控 GSS 掩码驱动 MVDR、`E15-11` 相机正滞后词首截断（0/40/80/120 ms 分别截断 1/4/6/8 帧；首帧未到时 `valid_video_mask=False`，不取 `-1` 索引）、`E15-13` EEND-EDA 吸引子存在性门控与固定双槽 PIT 误差下界。

六份 16 kHz 近场球面波距离气泡样本（正侧向 $0^\circ$ 共存 `0.40 m` 处 3200 Hz 目标与 `4.00 m` 处 2500 Hz 干扰，共同增益 1）：远场平面波 DSB 无法区分同向距离（PCM 归一误差比 **`1.223`**）；`10 cm` 间距二抽头因果距离气泡将远场干扰压低逾 **`21.7 dB`**（误差比降至 **`0.0246`**）；间距缩至 `2 cm` 时近远场导向近共线，底噪放大令误差比飙升至 **`2.276`**。详见 [`tse_audio/MANIFEST.json`](../../ch15/tse_audio/MANIFEST.json)。

- [0.4 m 近场目标参考](../../ch15/tse_audio/tse_near_target_ref.wav)
- [4.0 m 同向远场干扰参考](../../ch15/tse_audio/tse_far_interferer_ref.wav)
- [10 cm 三元线阵混合](../../ch15/tse_audio/tse_array_3ch.wav)
- [远场平面波 DSB 输出](../../ch15/tse_audio/tse_farfield_dsb.wav)
- [10 cm 距离气泡输出](../../ch15/tse_audio/tse_bubble_d10cm.wav)
- [2 cm 病态距离气泡输出](../../ch15/tse_audio/tse_bubble_d2cm_illcond.wav)

```bash
.venv/bin/python -m codes.chapters.ch15.chapter15_exercises
.venv/bin/python -m codes.chapters.ch15.examples.generate_tse_audio --check
.venv/bin/python scripts/make_tse_figures.py
```

<a id="weighted-noise-exercises"></a>

## 19. 附录 A：符号规范、数值陷阱与加权最小二乘（E16-01–E16-15，图 43–44、60）

[附录 A 正文](../../../../chapters/16_appendix-symbols-math.md) 包含 15 道数值陷阱题与 3 组音频（13 段 WAV），对应 `图 43`–`图 44`、`图 60` 及教学直觉图 `图 177`：

- **基础陷阱与线性求解**：`E16-01` 卷积长度与支持、`E16-02` 复二阶矩、`E16-03` 秩亏最小二乘零残差不保证唯一、`E16-04` 空间矩阵白化与 GCC-PHAT 标量相位归一之别、`E16-05` 奇异协方差伪逆不等于零噪声 MVDR、`E16-06` 有符号 FFT 频点、`E16-07` 分块 FFT 重叠相加 vs 块内循环回绕、`E16-08` SDW-MWF 噪声零空间极限、`E16-09` 绝对与迹相对对角加载缩放、`E16-10` 复最小二乘共轭转置 $A^H r=0$、`E16-11` 显式 `rcond` 奇异值截断 vs ridge 加载与方阵空 `residuals`、`E16-12` 复互相关共轭反序 $R_{21}[q]=R_{12}^*[-q]$、`E16-13` `eigh` 只读单三角且忽略对角虚部、`E16-14` 已知对角噪声方差加权 WLS 与五 WAV 对账、`E16-15` 相关噪声完整 GLS 负权重（`5/4, -1/4`）与同步白化。上游 `pb_bss` `stable_solve` 静默整数全零截断（通过 `zeros_like(B)`）见 [源码复现手册 §5.3](04_source_reproduction.md#appendix-solver-contracts)。

### 19.1 病态矩阵噪声放大与分块 FFT 尾部回绕（主清单 8 WAV，关联 E16-03、E16-07）

- **条件数 3 vs 199 的噪声放大（`E16-03`、`E08-03`）**：双音源经已知矩阵 $\mathbf A_1=\begin{bmatrix}1 & 0.5\\ 0.5 & 1\end{bmatrix}$（$\kappa_2=3$）与 $\mathbf A_2=\begin{bmatrix}1 & 0.99\\ 0.99 & 1\end{bmatrix}$（$\kappa_2=199$）混合并加相同微弱噪声后直接求逆，展示可逆但病态的矩阵对微噪的剧烈放大：
    - [双源参考](../../appendix_a/audio/conditioning_reference.wav)
    - [条件数 3 含噪混合](../../appendix_a/audio/conditioning_well_input.wav)
    - [条件数 199 含噪混合](../../appendix_a/audio/conditioning_ill_input.wav)
    - [条件数 3 恢复](../../appendix_a/audio/conditioning_well_output.wav)
    - [条件数 199 恢复](../../appendix_a/audio/conditioning_ill_output.wav)
- **分块 FFT 丢尾部导致块内提前回绕（`E16-07`）**：512 点分块配 121 抽头稀疏 FIR（$h[0]=1, h[120]=0.6$），位于 $n=500$ 的干脉冲正确延迟响应在 $n=620$；未补零逐块循环卷积会按模 512 提前折回到 $n=108$（PCM 幅度 `0.180`），并非声学预回声：
    - [共同干脉冲](../../appendix_a/audio/math_block_dry.wav)
    - [正确重叠相加线性卷积](../../appendix_a/audio/math_block_linear.wav)
    - [错误逐块循环卷积](../../appendix_a/audio/math_block_circular.wav)

### 19.2 已知噪声方差比 1:4 的加权最小二乘（独立清单 5 WAV，关联 E16-14、图 60）

700 Hz 目标（功率 `0.02`）叠加 3500/4000 Hz 已知噪声（功率比 `1:4`）。三种总和为 1 的无失真权重在稳窗 `[1600, 30400)` 上给出清晰对比——反方差 GLS 权重 `(0.8, 0.2)` 的残余 MSE 最低；完整整数能量对账见 [`weighted_audio/MANIFEST.json`](../../appendix_a/weighted_audio/MANIFEST.json) 与 [`figure60_weighted_noise.json`](../../appendix_a/reports/figure60_weighted_noise.json)。

| 权重方案 | 解析 MSE | 实际 PCM MSE | 解析 NMSE | 实际 PCM NMSE |
|---|---:|---:|---:|---:|
| 等权 OLS `(0.5, 0.5)` | `5.625×10⁻⁴` | `5.625×10⁻⁴` | `0.0281` | `0.0281` |
| 正确方差权重 GLS `(0.8, 0.2)` | `3.600×10⁻⁴` | `3.600×10⁻⁴` | `0.0180` | `0.0180` |
| 反置权重 `(0.2, 0.8)` | `1.170×10⁻³` | `1.170×10⁻³` | `0.0585` | `0.0585` |

- [共同目标参考](../../appendix_a/weighted_audio/weighted_target.wav)
- [双通道输入](../../appendix_a/weighted_audio/weighted_array.wav)
- [OLS 输出](../../appendix_a/weighted_audio/weighted_ols.wav)
- [GLS 输出](../../appendix_a/weighted_audio/weighted_gls.wav)
- [反置权重输出](../../appendix_a/weighted_audio/weighted_reversed.wav)

```bash
.venv/bin/python -m codes.chapters.appendix_a.appendix_a_experiments
.venv/bin/python -m codes.chapters.appendix_a.examples.generate_weighted_audio --check
```

<a id="appendix-b-exercises"></a>

## 20. 附录 B：房间仿真、通道聚合与综合实战（E17-01–E17-13 与综合题 1–17，图 30、36、61、ROOM_RESULTS）

[附录 B 正文](../../../../chapters/17_appendix-guide.md) 汇总全书学习路线、排错表、13 道代码练习（`E17-01`–`E17-13`）、17 道端到端综合实战题（**综合题 1–17**，题号独立于 `E17-*`）与 2 套独立音频（23 段 WAV），对应 `图 30`、`图 36`、`图 61`、教学直觉图 `图 178` 及房间仿真结果图 `ROOM_RESULTS.png`：

- **练习覆盖**：`E17-01` 同组共同增益 vs 独立归一化、`E17-02` 两点线性分数延迟幅度误差（主音频见[本手册 §5.2](#fractional-delay-audio)，`图 36`）、`E17-03` 六位置近/远配对（远位 DRR 低 `7.868 dB`、绝对 DOA 误差增 `1°`，但两随机种子位反例提示六点不足以推单调因果）、`E17-04` 逐麦 DRR 中位数 vs 先合并能量、`E17-05` 双麦 SRP 相位符号、`E17-06` 近左 PCM 读回峰延迟 `87` 点含 PRA 81 抽头滤波器约 `40` 点偏置、`E17-07` A/B/C 假设证据层级、`E17-08` 前 1 s vs 整段 38497 点 SRP 窗口差异、`E17-09` TAC 通道聚合的置换不变与逐通道等变（静态源码契约见 [源码复现手册 §5.3](04_source_reproduction.md#tac-contracts)）、`E17-10` DRR/EDC 共同幅度尺度与防溢出安全对数、`E17-11` 同 DRR 短 RIR 的源谱加权差异（`图 61`）、`E17-12` $T_{20}$ 时间原点条件化与截断尾长偏差、`E17-13` 全链路级联（回声+混响+底噪）排障归因。

### 20.1 六位置镜像源房间仿真与 SRP-PHAT（独立清单 18 WAV，关联 E17-03–E17-08、综合题 16）

本组实验在 `12 m × 10 m × 6 m` 房间中布设 4 麦方阵，使用 16 kHz 白噪声、镜像阶数 40（隔离环境 `pyroomacoustics==0.10.0` 生成，全部 18 段 WAV 共享增益 `0.1517`）。

完整逐麦 $T_{20}$ 外推 $T_{60}$、DRR、前 1 s SRP-PHAT 方位与三栏结果图见 [`room_audio/MANIFEST.json`](../../appendix_b/room_audio/MANIFEST.json)、[`RESULTS.json`](../../appendix_b/room_audio/RESULTS.json) 与 [`ROOM_RESULTS.png`](../../appendix_b/room_audio/ROOM_RESULTS.png)。

| 声源位置 | 源（1 通道） | 仅直达（4 通道） | 完整房间（4 通道） |
|---|---|---|---|
| 近左，1 m、−30° | [源](../../appendix_b/room_audio/fixed_near_left_source.wav) | [直达](../../appendix_b/room_audio/fixed_near_left_direct.wav) | [完整](../../appendix_b/room_audio/fixed_near_left_full.wav) |
| 近右，1 m、+30° | [源](../../appendix_b/room_audio/fixed_near_right_source.wav) | [直达](../../appendix_b/room_audio/fixed_near_right_direct.wav) | [完整](../../appendix_b/room_audio/fixed_near_right_full.wav) |
| 远左，2.5 m、−30° | [源](../../appendix_b/room_audio/fixed_far_left_source.wav) | [直达](../../appendix_b/room_audio/fixed_far_left_direct.wav) | [完整](../../appendix_b/room_audio/fixed_far_left_full.wav) |
| 远右，2.5 m、+30° | [源](../../appendix_b/room_audio/fixed_far_right_source.wav) | [直达](../../appendix_b/room_audio/fixed_far_right_direct.wav) | [完整](../../appendix_b/room_audio/fixed_far_right_full.wav) |
| 种子位置 1，1.10 m、−41.2° | [源](../../appendix_b/room_audio/seeded_1_source.wav) | [直达](../../appendix_b/room_audio/seeded_1_direct.wav) | [完整](../../appendix_b/room_audio/seeded_1_full.wav) |
| 种子位置 2，1.97 m、+2.4° | [源](../../appendix_b/room_audio/seeded_2_source.wav) | [直达](../../appendix_b/room_audio/seeded_2_direct.wav) | [完整](../../appendix_b/room_audio/seeded_2_full.wav) |

<a id="equal-drr-audio"></a>

### 20.2 同 DRR 频谱加权与 $T_{20}$ 外推口径（独立清单 5 WAV，关联 E17-11–E17-12、图 61）

- **同 DRR 短 RIR 产生不同误差（`E17-11`、`图 61`）**：两条直达均为 `[1, 0, 0]`、反射为 `[0, 1/2, 1/2]`（路径 A）与 `[0, 1/2, -1/2]`（路径 B）的短 FIR 具有相同 RIR DRR（`3.01 dB`），但在 2000/4000 Hz 双音激励下，路径 A 的低通反射放行 2 kHz（解析/PCM NMSE 均为 **`0.677`**），路径 B 压抑 2 kHz（解析/PCM NMSE 均为 **`0.323`**），说明脱离源谱谈 RIR DRR 无法唯一决定输出失真。详见 [`response_audio/MANIFEST.json`](../../appendix_b/response_audio/MANIFEST.json)：
    - [同源参考](../../appendix_b/response_audio/response_source.wav)
    - [路径 A 反射](../../appendix_b/response_audio/response_reflection_a.wav)
    - [路径 B 反射](../../appendix_b/response_audio/response_reflection_b.wav)
    - [路径 A 完整输出](../../appendix_b/response_audio/response_full_a.wav)
    - [路径 B 完整输出](../../appendix_b/response_audio/response_full_b.wav)
- **$T_{20}$ 时间原点条件化与截断尾长（`E17-12`）**：对大绝对时刻 $[10^{16}, 10^{16}+2, 10^{16}+4]\,\mathrm{s}$ 先减去起点再归一化拟合，避免病态设计矩阵。须严格区分两个量：**拟合直线下降 20 dB 的历时**为 $\Delta t_{20\,\mathrm{dB}}=-20/\beta$（本例 `4 s`），而标准 **ISO 3382 外推混响时间** $T_{20}=-60/\beta=3\Delta t_{20\,\mathrm{dB}}$（本例 `12 s`）本身已是 60 dB 外推值，**不可再乘 3**。此外，对真实 $T_{60}=0.600\,\mathrm{s}$ 的指数衰减，即使截断至 `0.20 s` 仍能跨过 `-25 dB` 拟合括号，缺少尾部能量却使外推 $T_{20}$ 严重偏短至 **`0.461 s`**（`0.60 s` 与 `2.00 s` 截断分别恢复至 `0.600 s`）。

### 20.3 附录 B 综合实战题 1–17 总览（关联 §17.6）

除上述 13 道独立编号代码题（`E17-01`–`E17-13`）外，[附录 B §17.6](../../../../chapters/17_appendix-guide.md#sec-17-6) 还设计了 **17 道跨章端到端综合实战题（综合题 1–17）**，将全书模块串联为完整的分析与验证练习：

| 专题分组（附录 B 小节） | 综合题号 | 串联章节与核心验收任务 |
|---|---|---|
| 基础与几何（§17.6.1） | 综合题 1–4 | 第 1～3 章：阵列增益边界、远近场判据、线阵/圆阵栅瓣与孔径预算 |
| 定位与波束（§17.6.2） | 综合题 5–8 | 第 4～5 章：GCC-PHAT/MUSIC 分辨率、DSB/MVDR 稳健性、导数约束与对角加载 |
| 增强、分离与追踪（§17.6.3） | 综合题 9–13 | 第 6～9 章：AEC 延迟与双讲、WPE 保护延迟、盲分离回投影与多目标轨迹关联 |
| 工程预算与方案选型（§17.6.4） | 综合题 14–15 | 第 10～11 章：实时帧预算、定点动态范围、多场景硬约束筛选与统计门禁 |
| 房间仿真端到端复核（§17.6.5） | 综合题 16 | 附录 B `room_audio/` 六位置镜像仿真：同步核对 $T_{20}$、DRR 与 SRP-PHAT 定位误差 |
| 公开系统源码复核（§17.6.6） | 综合题 17 | 结合 [源码复现手册](04_source_reproduction.md) 核查开源实现接口、许可与评测口径边界 |

```bash
.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments
.venv/bin/python -m codes.chapters.appendix_b.interpolation_exercise
.venv/bin/python codes/chapters/appendix_b/examples/check_room_assets.py
.venv/bin/python -m codes.chapters.appendix_b.examples.generate_response_audio --check
```
