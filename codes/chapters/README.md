# 教学代码运行与 283 段音频实操导航

🌐 **简体中文** ｜ [English](README_EN.md)

**[← 返回项目主页](../../README.md)** · **[全书导读目录](../../chapters/00_overview.md)** · **[正文—代码—单测覆盖总表 COVERAGE.md](ch00/COVERAGE.md)** · **[18 个教学微玩具](../../micro_toys/README.md)** · **[360 题独立题解卷](../../solutions/README.md)** · **[6 篇源码研究手册](ch00/research/README.md)** · **[跳到 283 段音频清单 ↓](#audio-inventory)**

本页专注“**怎么跑代码、去哪找脚本、怎么验音频**”。全书算法—源码—习题—测试的逐项对应关系见 [`ch00/COVERAGE.md`](ch00/COVERAGE.md)，上游仓库逐行分析见 [`ch00/research/README.md`](ch00/research/README.md)。按全书四层物理架构，各目录分工明确：

- **教学微玩具与离线真实样本（[`micro_toys/`](../../micro_toys/README.md)）**：承载 **18 个自包含纯 NumPy 教学微玩具**（`toy01`～`toy18` + 共享加载器 `_real_audio.py`）及 [`micro_toys/real_samples/`](../../micro_toys/real_samples/MANIFEST.json)（8 个 16 kHz PCM16 真实物理 WAV / 1.81 MiB），面向初学者与跨领域读者在 1.5 秒内跑通真实录音基线、故障反差与挖空自检；
- **零 Oracle 真实音频听诊室（[`assets/real_audio_clinic_v3/`](../../assets/real_audio_clinic_v3/MANIFEST.json)）与实验室离线包（[`assets/readme/lab/real_audio/`](../../assets/readme/lab/real_audio/MANIFEST.json)）**：分别承载 **16 组 66 轨**真实多麦物理录音与旗舰论文官方 Demo A/B 听感对照（13.02 MiB，0 Oracle / 0 合成 / 0 纯音，保留旧版 [`assets/real_audio_clinic/`](../../assets/real_audio_clinic/MANIFEST.json) 12 组 53 段向后兼容）及 7 大浏览器交互实验室离线真实多麦音频包（27 WAV / 23 条目 / 8.33 MiB）；
- **独立题解与深度推导（[`solutions/`](../../solutions/README.md)、[`deep-dives/`](../../deep-dives/README.md)）**：承载 360 道标准习题完整题解（36 份中英分章题解统一采用独立 `\tag{S{c}-k}` 命名空间零跨卷撞号）、听感排错速查卡、18 张按章数学急救卡与进阶长推导；
- **本目录 `codes/chapters/`**：专注全书无黑箱封装的可复现纯 NumPy 数值参考核、360 题双轨 CLI 验算、上游源码契约审计与 283 段可控边界配套 WAV 的逐样本严格验证。

每章下的 `core/` 存放无黑箱封装的纯 NumPy 算法核，`examples/` 存放受控音频生成器与上游接口探针。同一数值核只在首次讲授的章节实现一次，后续章节直接导入复用（例如第 4 章 Capon 与第 5 章 MVDR/LCMV 共用的协方差校验与相对对角加载统一归档于 [`ch04/core/covariance.py`](ch04/core/covariance.py)）。共享目录 `ch00/` 集中承载入门演示、双轨 CLI 辅助模块、第 0 章 16 道数学基础练习、跨章基线、主音频总清单与上游锁表。

## 新手第一步与统一双轨 CLI

首次克隆仓库后，按[导读中的动手复现](../../chapters/00_overview.md#8-动手复现与配套音频试听)建好根目录 `.venv`，第一步先运行零配置两麦入门实验 [`ch00/quickstart_two_mic.py`](ch00/quickstart_two_mic.py)（对应[15 分钟入门前哨](../../chapters/00a_quickstart.md)）：

```bash
# 第一步：默认打印中文对比表与一句话物理结论（默认不写磁盘文件）
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic

# 自由试参、切换英文表、导出同增益对比 WAV 或输出机器 JSON
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --angle 30 --spacing-cm 4 --snr-db 6
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --en
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --json
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --save-dir /tmp/two_mic_demo
```

默认参数（2 麦间距 `4.0 cm`、采样率 `16 kHz`、来波 `+30.0°`、单麦 SNR `6.0 dB`）下，GCC-PHAT 估计角度为 `+30.16°`（时差 `+58.59 μs`），两麦延迟求和（DSB）对齐叠加获得 `+3.02 dB` 净 SNR 增益（贴近两麦 `+3.01 dB` 理论上限），目标分量保留度 `100.00%`。

### 章节实验统一双轨 CLI（[`ch00/cli_summary.py`](ch00/cli_summary.py)）

全书章节实验入口统一按 [`ch00/cli_summary.py`](ch00/cli_summary.py)（`run_chapter_cli`）设计双轨命令行接口，把“人类终端阅读”与“自动化机器回归”拆开，同时只打印结果而不改写磁盘音频：

| 运行模式 | 命令示例（从仓库根目录执行） | 输出内容与适用场景 |
|---|---|---|
| **默认人类摘要** | `.venv/bin/python -m codes.chapters.ch04.chapter04_experiments` | 打印对齐的中文指标摘要表，自动带物理单位并将长数组折叠为长度与极值，不刷屏 |
| **列出本章题号** | `.venv/bin/python -m codes.chapters.ch04.chapter04_experiments --list` | 列出该入口包含的全部稳定练习 ID 与中英主题摘要 |
| **单题详细复算** | `.venv/bin/python -m codes.chapters.ch04.chapter04_experiments --exercise E04-12` | 仅运行并展开指定题号的全部标量指标与数组范围 |
| **机器严格 JSON** | `.venv/bin/python -m codes.chapters.ch04.chapter04_experiments --json` | 输出严格有限 UTF-8 JSON（`allow_nan=False`，保留完整原始数组），供单元测试与脚本回归 |
| **英文摘要视图** | `.venv/bin/python -m codes.chapters.ch04.chapter04_experiments --en` | 在人类摘要或 `--list` / `--exercise` 模式下切换为英文表头与提示 |

> 说明：全仓共 **38 个**章节/练习双轨 CLI（35 个直接调用 `run_chapter_cli` + 3 个扩展参数入口 `ch00.chapter00_exercises`、`ch04.doa_resolution_trials`、`ch15.chapter15_exercises` 复用 `cli_summary` 格式化器）支持以上全部五种模式；连同入门脚本 `ch00.quickstart_two_mic`，全仓共 **39 个** `--en` 双语 CLI 保证英文视图零 CJK 泄漏。其余独立脚本（如 `ch02_05_baselines`、`ch06_09_baselines`）以只读严格有限 JSON 或文本摘要运行，同样在仓库根目录通过 `.venv/bin/python -m codes.chapters.<模块>` 调用。读输出前请先核对单位与符号约定（例如 `GCC-PHAT tau12 (samples): 3.0` 表示第 1 路比第 2 路晚到 3 个采样点；匹配无噪 AEC 的高 ERLE 属于算术收敛检查，不代表真机指标）。本地静态站预览与浏览器七大交互实验室见 [`scripts/serve_site.py`](../../scripts/serve_site.py) 与 [`assets/readme/lab/`](../../assets/readme/lab/README.md)。

## 按章共享核与实验入口导航

全书 **360 道稳定编号练习**（`E00-01`～`E17-13`）按章组织如下，所有模块均以 `codes.chapters.` 为前缀从仓库根目录调用（旧 `codes.examples.*` 与 `codes.array_tutorial.*` 路径已退出仓内接口）：

| 目录 | 共享数值核与主要运行入口（省略前缀 `codes.chapters.`） | 覆盖题号与边界提示 |
|---|---|---|
| [ch00](ch00/) | `ch00.quickstart_two_mic`、`ch00.cli_summary`、`ch00.chapter00_exercises`、`ch00.core.chapter00_math`、`ch00.cross_chapter.*` | 两麦入门演示、双轨 CLI 辅助、`E00-01`～`E00-16` 数学基础核、跨章基线（`ch02_05_baselines`、`ch06_09_baselines`、`front_end_recording`）、主音频清单与上游锁表 |
| [ch01](ch01/) | `ch01.chapter01_experiments`、`ch01.core.spatial_coherence_and_dba` | `E01-04`～`E01-11`：有限记录交叉项、Woodworth ITD、ILD/WNG、空间相干着色与硅麦 dBA 预算；数学输入与 PCM16 读回分开 |
| [ch02](ch02/) | `ch02.chapter02_experiments`、`ch02.core.{spectral,deconvolution,diffuse_and_fractional,real_recordings}` | `E02-09`～`E02-20`：传播模型、STFT/iSTFT、扫频正则反卷积、弥散相干与分数时延；含 DEMAND R01 只读核验入口 |
| [ch03](ch03/) | `ch03.chapter03_experiments`、`ch03.coarray_covariance_exercise`、`ch03.examples.self_calibration_demo`、`ch03.core.{geometry,covariance,calibration,baseline_calibration,baffle_and_vent}` | 单章 `E03-08`～`E03-18`、协同阵 `E03-07` 与外锚定标示例；几何、混叠、基线校准与障板泄气极点，非全盲硬件标定 |
| [ch04](ch04/) | `ch04.chapter04_experiments`、`ch04.doa_resolution_trials`、`ch04.core.{doa,covariance,uca_cdr}` | `E04-08`、`E04-12`～`E04-24`：GCC/SRP-PHAT、Capon/MUSIC/ESPRIT、宽带聚焦、相干反射、圆阵相位模式与盲 CDR 筛选 |
| [ch05](ch05/) | `ch05.chapter05_experiments`、`ch05.beamformer_common_input_demo`、`ch05.examples.binaural_beamforming_demo`、`ch05.core.{beamforming,gsc,dma_kronecker}` | 单章 `E05-05`～`E05-17`，双耳波束 `E05-18`～`E05-20`，`E05-01`～`E05-04` 在跨章入口；含导数约束、GSC 状态、DMA 与 Kronecker 波束 |
| [ch06](ch06/) | `ch06.chapter06_experiments`、`ch06.aec_algorithm_minicases`、`ch06.aec_advanced_exercises`、`ch06.aec_partitioned_demo`、`ch06.aec_affine_projection_demo`、`ch06.core.*` | `E06-07`～`E06-10`、`E06-12`～`E06-32`：NLMS、PBFDAF、IPNLMS、子带/交叉带、APA、RLS、Kalman、DTD、播放增益尾声与立体声非线性解耦 |
| [ch07](ch07/) | `ch07.chapter07_experiments`、`ch07.wpe_temporal_contract`、`ch07.examples.mint_teaching_demo`、`ch07.core.{dereverberation,mint_teaching,prediction_delays,online_and_cascade}` | 单章 `E07-08`～`E07-21`，`E07-01`～`E07-07` 在跨章入口；离线/在线 WPE、保护间隔、MINT 逆滤波、静音回拉门控与 AEC+WPE 级联次序 |
| [ch08](ch08/) | `ch08.chapter08_experiments`、`ch08.gss_activity_error_demo`、`ch08.examples.{mask_representation_demo,gss_teaching_demo}`、`ch08.core.*` | 单章 `E08-10`～`E08-27`，`E08-01`～`E08-09` 在跨章入口；AuxIVA、cACGMM/GSS、掩码表示、CSS 拼接、OverIVA 与 CI-SDR 算力预算 |
| [ch09](ch09/) | `ch09.chapter09_experiments`、`ch09.tracking_crossing_dropout_demo`、`ch09.core.{tracking,imm_teaching,lifecycle,spherical_tracking,echo_av_fusion}` | `E09-06`、`E09-10`～`E09-23`：角度 Kalman、圆周粒子滤波、IMM、单槽生命周期、球面 vMF、JPDA/GNN 与视听 OOSM 追踪 |
| [ch10](ch10/) | `ch10.chapter10_experiments`、`ch10.spectral_subtraction_demo`、`ch10.sro_closed_loop_demo`、`ch10.core.{engineering,noise_suppression,channel_selection,pdm_and_eval}` | `E10-13`、`E10-18`～`E10-28`：环形缓冲、截止期队列、SRO 拟合与插值、谱减、坏麦降维、PDM CIC 与 P.340/P.808 评测 |
| [ch11](ch11/) | `ch11.chapter11_experiments`、`ch11.examples.wideband_selection`、`ch11.core.{selection,selection_physics,automotive_selection}` | `E11-10`～`E11-22`：硬约束筛选、会议转写评分、宽带 FIR 选型与车载多音区/ICC 验收预算（示意分数非商业实测） |
| [ch12](ch12/) | `ch12.chapter12_exercises`、`ch12.core.{imaging,functional_beamforming}` | `E12-01`～`E12-18`（扩展专题Ⅰ）：球面 CSM/PSF、DAMAS、小矩阵 NNLS、full-CSM CLEAN-SC 与函数波束形成 |
| [ch13](ch13/) | `ch13.chapter13_exercises`、`ch13.core.{distributed,dasf_and_ptp}` | `E13-01`～`E13-21`（扩展专题Ⅱ）：任务相关 MWF 压缩、DANSE 广播迭代、GEVD/树形汇聚、DWACD 与 PTP/DASF 统一求解 |
| [ch14](ch14/) | `ch14.chapter14_exercises`、`ch14.core.{spatial_parametric,binaural_matching,wearable_fusion,ambisonic_sofa_rendering}` | `E14-01`～`E14-16`（扩展专题Ⅲ）：四面体 FOA、径向均衡、DirAC、BSM-MagLS、抗风噪跨模态融合、通透梳状与 SOFA 渲染 |
| [ch15](ch15/) | `ch15.chapter15_exercises`、`ch15.core.{conditional_tse,distance_bubble,diarization_tsvad,av_alignment,eend_enrollment_robustness}` | `E15-01`～`E15-15`（扩展专题Ⅳ）：FiLM 调制、双态损失、近场距离气泡、TS-VAD/GSS、视听滞后回退与注册声纹净化 |
| [appendix_a](appendix_a/) | `appendix_a.appendix_a_experiments`、`appendix_a.core.{math_foundations,kronecker_khatri_rao}` | `E16-06`～`E16-15`：分块卷积、相关噪声 GLS/同步白化、EVD 前提与 Kronecker/Khatri–Rao 恒等式；`E16-01`～`E16-05` 在跨章入口 |
| [appendix_b](appendix_b/) | `appendix_b.appendix_b_experiments`、`appendix_b.interpolation_exercise`、`appendix_b.core.diagnostic_roadmap` | `E17-02`～`E17-13`：主音频插值、房间仿真复核、TAC 通道置换、同 DRR 输出、$T_{20}$ 有限尾截断与六级级联排障归因 |

### 实录脚本与上游接口探针速查

以下脚本用于实录对照与限定上游接口审计；所有上游审计脚本默认只向终端打印结果，仅在显式传入 `--report` 时写入各自的 `*_current.json`，从不覆盖历史报告：

| 类别 | 常用脚本（省略前缀 `codes.chapters.`） | 说明与边界 |
|---|---|---|
| **真实录音与硬件实测** | `ch02.examples.prepare_real_recordings --check`；[`ch10/examples/macbook_audio_latency/`](ch10/examples/macbook_audio_latency/README.md) | DEMAND `NRIVER` 10 s 摘录（4 WAV，CC BY-SA 3.0，目录严格锁定 8 个文件）；MacBook Air 单麦 CoreAudio 延迟归档（`sha256.txt` 原字节不变） |
| **公开语料前端对照** | `ch05.examples.locata_estimated_steering`、`ch06.examples.aec_same_input_truth`、`ch13.examples.{clock_recovery,dwacd_recording}`、`ch15.examples.{ami_meeting_comparison,score_meeting_transcripts}` | LOCATA 导向估计、AEC3 固定二进制对照（新版本须传 `--build-manifest`）、LibriWASN 时钟追踪、AMI/NOTSOFAR 转写评分 |
| **上游源码契约审计** | `ch02.examples.audit_upstream_models`、`ch03.examples.audit_upstream_coarray`、`ch04.examples.{audit_upstream_doa,audit_said_compression}`、`ch07.examples.audit_upstream_wpe_contracts`、`ch08.examples.audit_upstream_separation_contracts`、`ch10.examples.audit_industrial_contracts`、`ch11.examples.audit_meeting_kernel_contracts`、`ch12.examples.{audit_upstream_imaging_contracts,audit_damas_author_contracts}`、`ch13.examples.audit_upstream_distributed_contracts`、`appendix_a.examples.audit_upstream_solver_contracts`、`appendix_b.examples.audit_tac_contracts` | 对固定版本上游源码作限定范围调用或 AST 静态核验，具体结论归档于各章 `reports/*_current.json` 及 [6 篇源码研究手册](ch00/research/README.md) |

<a id="audio-inventory" name="audio-inventory"></a>

## 完整 283 段发布级音频目录与校验

全书 `codes/chapters/` 下共发布 **283 段发布级配套 WAV**（合计 32 套清单）：主清单 **109 段**、下表 **30 套独立合成实验 170 段**（31 套确定性合成合计 279 段）、DEMAND 真实环境录音摘录及派生 **4 段**（1 套实录）。静态站点构建会在 `site/` 下生成 283 份逐字节核验副本（`site_en/` 通过相对 `../site/` 路径复用）；另按分工独立归档 **[零 Oracle 真实音频听诊室 v3（16 组 66 轨真实物理录音与官方论文 Demo WAV + WebP，13.02 MiB）](../../assets/real_audio_clinic_v3/MANIFEST.json)**（由 `scripts/make_real_audio_clinic_v3.py --check` 执行 AST 与反纯音只读核验，1 套清单）、向后兼容的旧版 **[真实音频听诊室（12 组 53 段真实语音/房间/噪声衍生 WAV + WebP）](../../assets/real_audio_clinic/MANIFEST.json)**（由 `scripts/make_real_audio_clinic.py --check` 只读核验，1 套清单）以及 **[课程首页 LOCATA 案例](../../assets/readme/cases/locata/NOTICE.txt)**（3 段首页试听与第 5 章 MVDR 基线，共 4 段 WAV，1 套清单）。连同这些独立归档，站点交互音频索引（`site/assets/audio_index.json` 与 `site_en/assets/audio_index.json`）共收录 **35 套清单、406 条入站音轨**（279 合成 + 4 DEMAND + 4 LOCATA + 53 旧版听诊室 + 66 轨 v3 零 Oracle 听诊室）；浏览器实验室离线包 [`assets/readme/lab/real_audio/`](../../assets/readme/lab/real_audio/MANIFEST.json)（27 WAV / 23 条目 / 8.33 MiB）与微玩具真实样本包 [`micro_toys/real_samples/`](../../micro_toys/real_samples/MANIFEST.json)（8 WAV / 1.81 MiB）分别服务于互动实验与脚本实跑。Git 忽略的 `_downloads/` 缓存音频不计入发布资产；文件数既不等于独立实验次数，也不等于算法数量。

主清单 27 组（109 段 WAV）由 `codes.chapters.ch00.examples.generate_audio_samples` 生成，唯一定义见 [`ch00/audio/MANIFEST.json`](ch00/audio/MANIFEST.json) 与 [`scripts/code_layout.py`](../../scripts/code_layout.py)，附加 `--check` 可在内存中只读重算并核验全部 109 段 WAV。下表各模块统一加前缀 `codes.chapters.` 从仓库根目录运行：

| 独立目录与清单 | WAV 数 | 生成/实验模块 | 信号模型与解释边界 |
|---|---:|---|---|
| [ch01/binaural_audio](ch01/binaural_audio/MANIFEST.json) | 5 | `ch01.examples.generate_binaural_cues` | 双耳时间差/声级差；人工声像，非实测 HRTF |
| [ch01/spectral_audio](ch01/spectral_audio/MANIFEST.json) | 4 | `ch01.examples.generate_spectral_cues` | 已知两抽头方向 FIR 与两类源谱；非盲方向估计 |
| [ch02/stft_audio](ch02/stft_audio/MANIFEST.json) | 3 | `ch02.examples.generate_stft_convolution` | 完整线性卷积与逐帧 MTF 近似；完整尾部单列 |
| [ch02/sweep_audio](ch02/sweep_audio/MANIFEST.json) | 4 | `ch02.examples.generate_sweep_audio` | 已知指数扫频数字辨识；全长 IR 与真值支持分开评分 |
| [ch03/geometry_audio](ch03/geometry_audio/MANIFEST.json) | 3 | `ch03.examples.generate_geometry_audio` | 双频六麦几何消歧；稳态窗逐频相位拟合，不用试听定方向 |
| [ch03/baseline_audio](ch03/baseline_audio/MANIFEST.json) | 6 | `ch03.examples.generate_baseline_audio` | 已知方向与主值范围内 3D 基线标定；训练与留出分开 |
| [ch04/reflection_audio](ch04/reflection_audio/MANIFEST.json) | 4 | `ch04.examples.generate_reflection_audio` | 同源相干镜面反射假峰；不运行盲 DP-RTF |
| [ch04/focus_audio](ch04/focus_audio/MANIFEST.json) | 4 | `ch04.examples.generate_focus_audio` | 已知双频酉聚焦置换分量；非完整盲 CSSM |
| [ch05/derivative_audio](ch05/derivative_audio/MANIFEST.json) | 4 | `ch05.examples.generate_derivative_audio` | 三麦点约束与导数主瓣约束；目标畸变与噪声放大分开 |
| [ch05/binaural_beamforming_audio](ch05/binaural_beamforming_audio/MANIFEST.json) | 4 | `ch05.examples.binaural_beamforming_demo --write` | 已知目标/干扰分量、左右复比与扩散相干；`--check` 只读 |
| [ch05/phase_audio](ch05/phase_audio/MANIFEST.json) | 3 | `ch05.examples.generate_phase_audio` | 已知逐频相位畸变；等功率不代表波形误差相同 |
| [ch06/apa_audio](ch06/apa_audio/MANIFEST.json) | 6 | `ch06.examples.generate_apa_audio` | 有色参考训练后冻结 NLMS/APA；留出窗与 13 点尾分开 |
| [ch06/reference_audio](ch06/reference_audio/MANIFEST.json) | 6 | `ch06.examples.generate_reference_audio` | 已知播放增益跳变与停播尾声；正确参考残差可为零 |
| [ch07/delay_audio](ch07/delay_audio/MANIFEST.json) | 6 | `ch07.examples.generate_delay_audio` | 已知整数到达时差与单抽头实回归；错误保护延迟会消掉直达声 |
| [ch07/mint_audio](ch07/mint_audio/MANIFEST.json) | 6 | `ch07.examples.mint_teaching_demo` | 已知稀疏双路 FIR 精确/正则化 MINT 逆滤波噪声权衡 |
| [ch08/mask_audio](ch08/mask_audio/MANIFEST.json) | 6 | `ch08.examples.mask_representation_demo` | 已知实/复时频掩码表示；未从混合录音盲估计掩码 |
| [ch08/css_audio](ch08/css_audio/MANIFEST.json) | 4 | `ch08.examples.generate_css_audio` | 既定双槽极性与增益跳变；重叠区标量拟合，非盲 CSS |
| [ch08/gss_audio](ch08/gss_audio/MANIFEST.json) | 5 | `ch08.examples.gss_teaching_demo` | 受控 `cACGMM → SCM → MVDR` 教学链（另含 `STATE.npz`） |
| [ch09/moving_audio](ch09/moving_audio/MANIFEST.json) | 3 | `ch09.examples.moving_source_audio` | 自由场连续移动声源与精确轨迹真值；纯合成 |
| [ch09/tracking_audio](ch09/tracking_audio/MANIFEST.json) | 2 | `ch09.examples.chapter09_tracking_audio` | 实际 PCM → GCC-PHAT → 门控/卡尔曼滤波；双时间戳分开 |
| [ch10/noise_audio](ch10/noise_audio/MANIFEST.json) | 6 | `ch10.examples.generate_noise_mismatch` | 固定/目标污染/已知方差噪声 PSD 对照；非盲自适应跟踪 |
| [ch10/channel_audio](ch10/channel_audio/MANIFEST.json) | 6 | `ch10.examples.generate_channel_audio` | 已知第 0 麦失效全零 vs. 陈旧权重 vs. 降维子阵 MVDR |
| [ch11/scenario_audio](ch11/scenario_audio/MANIFEST.json) | 8 | `ch11.examples.generate_selection_audio` | 双场景 × 3/9 抽头 FIR 候选；加权与逐场景最坏分开 |
| [ch12/imaging_audio](ch12/imaging_audio/MANIFEST.json) | 5 | `ch12.examples.generate_imaging_audio` | 正交相位编码与相干快拍 CSM；空间功率图不等于分离音频 |
| [ch13/distributed_audio](ch13/distributed_audio/MANIFEST.json) | 17 | `ch13.examples.generate_distributed_audio` | 已知统计 DANSE 压缩、陈旧广播、100 ppm SRO 与丢包对照 |
| [ch14/wearable_audio](ch14/wearable_audio/MANIFEST.json) | 6 | `ch14.examples.generate_wearable_audio` | 双音风噪/耳道闭塞跨模态融合与 2 ms 通透梳状滤波 |
| [ch15/tse_audio](ch15/tse_audio/MANIFEST.json) | 6 | `ch15.examples.generate_tse_audio` | 同向近场目标与远场干扰二抽头因果距离气泡；非自然语音盲分离 |
| [appendix_a/weighted_audio](appendix_a/weighted_audio/MANIFEST.json) | 5 | `appendix_a.examples.generate_weighted_audio` | 已知不等方差噪声 OLS/GLS/反权对照（正交纯音≠随机独立） |
| [appendix_b/response_audio](appendix_b/response_audio/MANIFEST.json) | 5 | `appendix_b.examples.generate_response_audio` | 同 RIR DRR 两短 FIR 在双音源下呈现相反输出误差 |
| [appendix_b/room_audio](appendix_b/room_audio/MANIFEST.json) | 18 | `appendix_b.examples.room_srp_exercise` | 固定 `pyroomacoustics 0.10.0` 六位置白噪声房间仿真（隔离环境） |

前 29 套可在 `.venv` 直接运行：加 `--check` 执行只读核验（`binaural_beamforming_demo` 用 `--check` 替换 `--write`），不加则重建该套音频与清单。附录 B 房间套的 18 段成片与报告由 `codes.chapters.appendix_b.examples.check_room_assets` 只读核验（`--replay` 需在隔离 `pyroomacoustics 0.10.0` 环境重跑），生成新资产用 `room_srp_exercise --run` 输出至新目录；完整命令见[构建说明](../../scripts/README.md#audio-regeneration)。真实环境录音通过 `codes.chapters.ch02.examples.prepare_real_recordings --check` 离线核验，来源与 CC BY-SA 3.0 条款见 [DEMAND R01 说明](ch02/real_audio/README.md)。

同一比较组共享显式导出增益，不做逐文件峰值归一化；评分先锁定参考信号、已知对齐与半开稳态窗，再分开报告解析值、浮点分量与实际 PCM16 整型结果。

## 代码约定、资产溯源与听辨规程

- **张量轴序与教学边界**：部分空间/频谱模块采用 `(通道, 频点, 帧)`，WPE 与分离模块采用 `(频点, 通道, 帧)`，跨模块调用需显式换轴。本目录程序验证公式、单位、时延符号与边界，不直接替代产品级实时音频前端。
- **清单绑定与上游锁表**：所有音频清单与关键报告均绑定参与生成源的路径与 SHA-256 摘要，修改源码后须重新生成并跑 `--check`，不得手改 WAV、清单或报告。上游 129 项 Git 源与 2 项归档源由 [`ch00/SOURCES.lock.json`](ch00/SOURCES.lock.json) 与 [`ch00/ARCHIVE_SOURCES.lock.json`](ch00/ARCHIVE_SOURCES.lock.json) 管理，历史快照归档于 [`ch00/source_snapshots/`](ch00/source_snapshots/) 并由 [`ch00/core/source_history.py`](ch00/core/source_history.py) 只读核验；下载缓存保留在 Git 忽略的 `_downloads/` 中。
- **双重许可**：原创软件、数值核、脚本与测试采用 **MIT 许可证**（[`../../LICENSE`](../../LICENSE)），原创正文、研究手册与插图采用 **CC BY-NC-SA 4.0 许可证**（[`../../LICENSE-DOCS`](../../LICENSE-DOCS)）；第三方代码与公开数据集均保留各自原协议（见 [`ch00/THIRD_PARTY.md`](ch00/THIRD_PARTY.md)）。
- **10 个非冻结音频脚本的 macOS 补丁版本兼容逻辑**：针对以下 10 个常规合成音频生成器——`ch01/examples/generate_{binaural,spectral}_cues.py`、`ch02/examples/generate_{stft_convolution,sweep_audio}.py`、`ch09/examples/{chapter09_tracking_audio,moving_source_audio}.py`、`ch10/examples/generate_noise_mismatch.py`、`ch11/examples/generate_selection_audio.py`、`appendix_a/examples/generate_weighted_audio.py` 与 `appendix_b/examples/generate_response_audio.py`——其 `--check` 清单比对仅对 `environment.platform` 字段中的 macOS 次版本与补丁号做归一化放行（例如将同主版本 `macOS-27.x.y-arm64-...` 视为与 `macOS-27-arm64-...` 等价），而 Python/NumPy 版本、全部 WAV 逐字节 SHA-256 摘要、整型 PCM 读回指标以及全部冻结红线资产（`ch02/real_audio/` 严格 8 文件、`ch10/examples/macbook_audio_latency/sha256.txt`、`appendix_b/room_audio/` 严格 21 文件）均保持零容忍原字节核验。
- **技术核验与人工听辨规程**：全部 **283 段发布级配套 WAV**（32 套清单）通过各套 `--check`、`appendix_b.examples.check_room_assets`、`ch02.examples.prepare_real_recordings --check` 与 `.venv/bin/python scripts/run_portable_ci.py` 逐文件核验；独立归档的 **16 组 66 轨零 Oracle 真实音频听诊室 v3**（1 套清单）通过 `.venv/bin/python scripts/make_real_audio_clinic_v3.py --check` 逐文件核验，实验室与微玩具离线真实样本包通过 `.venv/bin/python scripts/prepare_v3_real_samples.py --check` 核验，向后兼容的旧版 **12 组 53 段真实音频听诊室**（1 套清单）通过 `.venv/bin/python scripts/make_real_audio_clinic.py --check` 核验，连同 **4 段首页 LOCATA 案例**（1 套清单），站点交互音频索引（`site/assets/audio_index.json` 与 `site_en/assets/audio_index.json`）共收录 **35 套清单、406 条入站音轨**（279 合成 + 4 DEMAND + 4 LOCATA + 53 旧版听诊室 + 66 轨 v3 零 Oracle 听诊室）。目前本仓库尚未开展正式真人听辨登记（已记录真人听辨文件数为 **0**）。自查听辨时请先调低音量并关闭系统响度均衡，保持同组播放增益一致，多声道文件逐路核听，将刻意构造的故障对照（全零残差、坏麦零通道、丢包缺口、增益跳变）与非预期伪影分开判定，且不对数学纯音或无干净参考的 DEMAND 录音填写语音可懂度或 SNR 增益。
