# 教学代码与 283 段音频实验总索引（按章检索）

🌐 **简体中文** ｜ [English](README_EN.md)

**[← 返回项目主页](../../README.md)** · **[全书导读目录](../../chapters/00_overview.md)** · **[算法覆盖表 COVERAGE.md](ch00/COVERAGE.md)** · **[6 篇源码研究手册](ch00/research/README.md)** · **[跳到完整音频清单 ↓](#audio-inventory)**

本目录汇总全书 **360 道稳定编号练习**与 **283 段发布级 WAV 音频**的唯一真实实现。每章下的 `core/` 存放无黑箱封装的纯 NumPy 算法数值核，`examples/` 存放受控音频生成器与上游开源库接口探针。

同一算法核只在首次讲授的章节实现一次，后续章节直接导入复用（例如第 4 章 Capon 与第 5 章 MVDR/LCMV 共用的协方差校验与相对对角加载统一归档于 [`ch04/core/covariance.py`](ch04/core/covariance.py)）。共享目录 `ch00/` 承载第 0 章数学基础核与 16 道练习、跨章综合基线、主音频总清单、全书索引及上游获取工具。

## 按章运行入口一览

| 目录 | 主要实验模块（统一前缀 `codes.chapters.`） | 复算范围与边界 |
|---|---|---|
| [ch00](ch00/) | `ch00.chapter00_exercises`、`ch00.core.chapter00_math`、`ch00.cross_chapter.*` | `E00-01`～`E00-16`：球面几何、$\mathrm{SO}(3)$ 旋转、复相量/COLA、子空间投影/SVD/Woodbury、瑞利商/GEV/Khatri–Rao、Wirtinger/NNLS/MM、复高斯/CRLB/维纳/Kalman、匈牙利指派与 Bessel/Legendre/球谐函数；另含跨章练习、主音频总清单与上游锁表 |
| [ch01](ch01/) | `ch01.chapter01_experiments` | `E01-04`～`E01-11`：有限记录交叉项、残余延迟、刚球头 Woodworth ITD、混合功率、ILD/WNG、频率相关响应与硅麦 dBA 预算；数学输入与实际 PCM16 读回分开 |
| [ch02](ch02/) | `ch02.chapter02_experiments` | `E02-09`～`E02-20`：传播模型、DFT/STFT 谱分析、空间协方差、采样、已知激励数字扫频辨识与 STFT 一致性，不含硬件暗室实测 |
| [ch03](ch03/) | `ch03.chapter03_experiments`、`ch03.coarray_covariance_exercise`、`ch03.examples.self_calibration_demo` | 单章入口 `E03-08`～`E03-18`、差分协同阵 `E03-07` 与受外部相位锚约束的标定示例；几何、混叠、基线校准与虚拟滞后统计，不是全盲设备标定 |
| [ch04](ch04/) | `ch04.chapter04_experiments`、`ch04.doa_resolution_trials` | `E04-08`、`E04-12`～`E04-24`：相关误差 GLS、非酉聚焦噪声着色、双频酉聚焦秩、解析 root-MUSIC、相干反射、圆阵相位模式及离网格稀疏定位与 SELD 耦合；分辨率试验保留分类计数与统计分母 |
| [ch05](ch05/) | `ch05.chapter05_experiments`、`ch05.beamformer_common_input_demo` | 单章入口 `E05-05`～`E05-17`，双耳波束 `E05-18`～`E05-20` 见 `ch05.examples.binaural_beamforming_demo`，`E05-01`～`E05-04` 在跨章入口；导数约束、逐频相位与双耳波束均按所声明条件独立核验 |
| [ch06](ch06/) | `ch06.chapter06_experiments`、`ch06.aec_algorithm_minicases`、`ch06.aec_partitioned_demo`、`ch06.aec_affine_projection_demo`、`ch06.examples.generate_apa_audio`、`ch06.examples.generate_reference_audio` | `E06-07`～`E06-10`、`E06-12`～`E06-32` 及 AEC 缩例；含已知播放增益/尾声六段 PCM、APA 训练与留出分离、PBFDKF 双讲方差抬升与 RES/CNG 电平匹配 |
| [ch07](ch07/) | `ch07.chapter07_experiments`、`ch07.wpe_temporal_contract`、`ch07.examples.mint_teaching_demo`、`ch07.examples.generate_delay_audio`、`ch07.examples.audit_upstream_wpe_contracts` | 单章入口 `E07-08`～`E07-21`，`E07-01`～`E07-07` 在跨章入口；在线 WPE 时间与抽头次序、设计矩阵条件数、已知到达与历史回归对照及 MINT 逆滤波噪声权衡 |
| [ch08](ch08/) | `ch08.chapter08_experiments`、`ch08.gss_activity_error_demo`、`ch08.examples.mask_representation_demo`、`ch08.examples.generate_css_audio`、`ch08.examples.audit_upstream_separation_contracts` | 单章入口 `E08-10`～`E08-27`（含 AuxIVA 无求逆 ISS 与 IP 收敛对照），`E08-01`～`E08-09` 在跨章入口；含固定密度下活动标注误差灵敏度，不含官方 GPU 整链 |
| [ch09](ch09/) | `ch09.chapter09_experiments`、`ch09.tracking_crossing_dropout_demo` | `E09-06`、`E09-10`～`E09-23`：轨迹交叉与 JPDA/GNN 软硬关联对照、连续缺测、IMM 模式密度、双时钟生命周期与球面方向概率更新的限定算例 |
| [ch10](ch10/) | `ch10.chapter10_experiments`、`ch10.spectral_subtraction_demo`、`ch10.sro_closed_loop_demo` | `E10-13`、`E10-18`～`E10-28`：合成时间戳、有状态插值、噪声谱失配与已知坏麦子阵降维，不含声卡实时实测（单麦实测见 MacBook 专题） |
| [ch11](ch11/) | `ch11.chapter11_experiments` | `E11-10`～`E11-22`：硬约束筛选、会议转写评分与 FIR 抽头取舍，示意分数不代表产品测量 |
| [ch12](ch12/) | `ch12.chapter12_exercises`、`ch12.examples.generate_imaging_audio`、`ch12.examples.audit_upstream_imaging_contracts` | `E12-01`～`E12-18`（扩展专题Ⅰ）：球面 CSM/PSF、DAMAS 前向/双向扫描、小矩阵 NNLS、作者 full-CSM CLEAN-SC 与目标函数失配 |
| [ch13](ch13/) | `ch13.chapter13_exercises`、`ch13.examples.generate_distributed_audio`、`ch13.examples.audit_upstream_distributed_contracts` | `E13-01`～`E13-21`（扩展专题Ⅱ）：任务相关 MWF 线性压缩、广播后接收状态、GEVD/树形汇聚与 DWACD 盲 SRO 活动门控 |
| [ch14](ch14/) | `ch14.chapter14_exercises`、`ch14.examples.generate_wearable_audio` | `E14-01`～`E14-16`（扩展专题Ⅲ）：四面体 FOA 与二阶刚球 HOA 径向提升、声强 DirAC、BSM-MagLS、BMVDR 参考混合、跨模态抗风噪与通透梳状滤波 |
| [ch15](ch15/) | `ch15.chapter15_exercises`、`ch15.examples.generate_tse_audio` | `E15-01`～`E15-15`（扩展专题Ⅳ）：FiLM 条件调制、双态地板损失、零重叠旁路、近场球面波距离气泡、空谱 TS-VAD/GSS 门控、视听正滞后与遮挡回退、声纹串音门控 |
| [appendix_a](appendix_a/) | `appendix_a.appendix_a_experiments` | `E16-06`～`E16-15`：复投影、已知噪声加权、截断与正则、相关共轭、EVD 前提、实际 PCM 及完整相关噪声 GLS/同步白化；`E16-01`～`E16-05` 在跨章入口 |
| [appendix_b](appendix_b/) | `appendix_b.appendix_b_experiments`、`appendix_b.interpolation_exercise` | `E17-02`～`E17-13`：主音频插值 PCM、房间仿真结果与来源核验、TAC 共享通道置换、安全能量尺度、同 DRR 输出、$T_{20}$ 时间条件化与有限尾 EDC 及全链路六级排障归因 |

从仓库根目录以模块形式运行（使用根目录 `.venv` 虚拟环境），例如：

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python -m codes.chapters.ch04.chapter04_experiments
.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments
```

首次复现可先按[导读中的动手复现](../../chapters/00_overview.md#8-动手复现)配置 `.venv`，再运行第 0 章 16 道数学基础练习和三组跨章基线。这些脚本只向终端打印核对结果，不会改写磁盘音频。读输出时先核对输入约定与单位：例如 `GCC-PHAT tau12 (samples): 3.0` 表示第 1 路相对第 2 路晚到 3 个采样点（16 kHz 下为 187.5 μs）；`DSB target response` 与 `MVDR target response` 接近 1；STFT 往返重建误差接近浮点舍入精度。匹配无噪声 AEC 的极高 ERLE 是算术收敛检查，队列示例的超期次数来自构造负载，二者均不代表硬件实测。

旧的 `codes.examples.*` 与 `codes.array_tutorial.*` 路径已退出仓内接口，统一以上表章节模块为准。`ch00/cross_chapter/` 集中维护跨章基线（`ch02_05_baselines.py`、`ch06_09_baselines.py`、`front_end_recording.py`）与跨章练习，其每道稳定 ID 在[练习与音频手册](ch00/research/05_exercises_and_audio.md)中一一映射，修改时应保持“单题唯一实现”。

<a id="audio-inventory" name="audio-inventory"></a>

## 完整 283 段发布级音频目录与运行方式

全书发布音频共 **283 段 WAV**：主清单 109 段、以下 30 套独立合成实验 170 段、DEMAND 真实环境录音摘录及派生 4 段。静态站点构建会在 `site/` 下生成 283 份逐字节核验副本；[课程首页 LOCATA 案例](../../assets/readme/cases/locata/NOTICE.txt)另含 3 段首页试听与第 5 章 MVDR 基线（共 4 段 WAV），独立归档。Git 忽略的 `_downloads/` 缓存音频不计入发布资产；文件数既不等于独立实验次数，也不等于算法数量。

主清单由 `codes.chapters.ch00.examples.generate_audio_samples` 生成，27 组按章存放；其唯一定义见 [`ch00/audio/MANIFEST.json`](ch00/audio/MANIFEST.json) 与 [`scripts/code_layout.py`](../../scripts/code_layout.py)，附加 `--check` 可在内存中只读重算并核验全部 109 段 WAV。下表各模块统一加前缀 `codes.chapters.` 从仓库根目录运行：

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

前 29 套可在主环境直接运行：加 `--check` 执行只读核验（`binaural_beamforming_demo` 用 `--check` 替换 `--write`），不加则重建该套音频与清单。附录 B 房间套需区分：`room_srp_exercise --check` 只核对几何与吸声参数，18 段成片与报告的只读核验用 `codes.chapters.appendix_b.examples.check_room_assets`（`--replay` 需在隔离 `pyroomacoustics 0.10.0` 环境重跑），生成新资产则用 `room_srp_exercise --run` 输出至全新目录；完整命令见[构建说明](../../scripts/README.md#audio-regeneration)。真实环境录音通过 `codes.chapters.ch02.examples.prepare_real_recordings --check` 离线只读核验，来源与 CC BY-SA 3.0 协议见 [DEMAND R01 说明](ch02/real_audio/README.md)。

同一比较组共享明确导出增益，不做逐文件峰值归一化。评分先锁定参考信号、已知对齐与半开稳态窗，再分别报告解析值、浮点分量与实际 PCM16 整型结果。多声道播放可能发生系统自动下混，不能以耳听替代逐通道相位或 CSM 数值核查；已知全零残差与坏麦零通道属于刻意设计的实验对照。

## 按章实验要点、上游接口审计与实录对照

本节按章汇总各章的扩展实录脚本、独立音频重点与上游源码接口探针。所有上游审计脚本默认仅向终端打印结果，仅在显式传入 `--report` 时写入各自的 `*_current.json`，从不覆盖历史报告。

- **跨章与第 1 章**：[`ch00/cross_chapter/front_end_recording.py`](ch00/cross_chapter/front_end_recording.py) 在同一段双麦合成信号上串联比较 AEC、WPE、分离与追踪。第 1 章 `examples/` 提供双耳与方向谱形音频生成，以及 `libmysofa` 响度归一与 HRIR 插值接口探针。
- **第 2 章**：`E02-14`～`E02-18` 检查有限窗卷积、源噪声交叉项、窗归一化、已知指数扫频辨识（32000 点激励、三组 32160 点响应，65536 点全长 IR 与 161 点真值支持分开评分）及三帧 STFT 一致性。`generate_stft_convolution --check` 与 `generate_sweep_audio --check` 核对独立音频；[`audit_upstream_models.py`](ch02/examples/audit_upstream_models.py) 对固定 PRA/Acoular/doatools/pyfar 原方法作限定范围调用，完整选集状态与方法执行分栏记录。
- **第 3 章**：`E03-16` 在 500 Hz 单音、2400:29600 稳态窗与已知总时差小于 1 ms 前提下反求三维基线与固定相对时延，训练拟合与第 5 方向留出预测分开记录。`generate_geometry_audio --check` 与 `generate_baseline_audio --check` 核对两套音频；`ch03.examples.audit_upstream_coarray` 对固定 `doatools` 原方法作限定提取并如实保留原始输入报错。
- **第 4 章**：`E04-14`、`E04-17`～`E04-21` 复算相关误差 GLS、非酉/双频酉聚焦、解析 root-MUSIC、同源相干反射假峰与人工 $Q=2$ 帧 CTF 首比。`generate_reflection_audio --check` 与 `generate_focus_audio --check` 核对两套独立 WAV；`audit_upstream_doa` 与 `audit_said_compression` 核验 PRA/`doatools`/SAID 限定接口（详见[直达路径筛选与 ESP-SR](ch00/research/01_spatial_and_tracking.md#dp-rtf-espsr)和[SAID 核验](ch00/research/01_spatial_and_tracking.md#said-semantic-imaging)）。
- **第 5 章**：[`locata_estimated_steering.py`](ch05/examples/locata_estimated_steering.py) 从官方 LOCATA 开发集估计方向并与动捕真值导向对比。`generate_derivative_audio --check`、`binaural_beamforming_demo --check` 与 `generate_phase_audio --check` 核对三套音频；`examples/` 另含上游波束与 Intel SOF TDFB 审查脚本。
- **第 6 章**：[`aec_same_input_truth.py`](ch06/examples/aec_same_input_truth.py) 默认运行两份已记摘要的历史二进制，测新编译版本须通过 `--build-manifest` 传入实际 SHA-256 与编译配置并单独记录（见[AEC 研究手册](ch00/research/02_aec_wpe_separation.md#aec)）。本地 Microsoft AEC Challenge 配对录音仅用于忽略缓存中的接口对照，不进入发布音频。
- **第 7 章**：`mint_teaching_demo --check` 与 `generate_delay_audio --check` 核对已知路径逆与到达时差音频；`examples/` 提供在线/离线 WPE 外部对照、静音恢复边界与 NeMo 静态 AST 接口检查。
- **第 8 章**：`E08-17`～`E08-24` 复算白化与独立性、联合相合对角化边界、FastMNMF 雅可比项、STFT/混合一致性次序（复用第 2 章唯一 STFT 核）、OverIVA 背景正交约束与同钟重叠标量拟合。`mask_representation_demo --check`、`generate_css_audio --check` 与 `gss_teaching_demo --check`（严格核验 7 个普通成员与 `STATE.npz`）执行只读回放；OverIVA 与 MeCo 固定源码边界见[分离研究手册](ch00/research/02_aec_wpe_separation.md)。
- **第 9 章**：共 23 题，`E09-18`～`E09-23` 覆盖连续缺测 IMM 密度、PCM 单槽生命周期、已知姿态球面概率与对称交叉轨迹 JPDA/GNN 对比；[`tracking.py`](ch09/core/tracking.py) 是连续白角加速度 $Q$ 的唯一实现。第 9 章[同场 LOCATA 实录](../../chapters/09_source-tracking.md#locata-dicit-front-end)在 15 麦录音上复算完整前端；外部接口结果见 [`upstream_tracking_contracts_current.json`](ch09/reports/upstream_tracking_contracts_current.json) 与[来源研究](ch00/research/01_spatial_and_tracking.md#tracking-contract-audit)。
- **第 10 章**：共 28 题。`E10-17` 变长回调时序在 [`ch00/cross_chapter/engineering_boundary_exercises.py`](ch00/cross_chapter/engineering_boundary_exercises.py) 复算；[MacBook Air 单麦延迟实测](ch10/examples/macbook_audio_latency/README.md)提供原生 CoreAudio 程序与回调时间戳归档。`E10-26` [`channel_selection.py`](ch10/core/channel_selection.py) 复用第 5 章 MVDR 处理已知坏麦；`generate_noise_mismatch --check`、`generate_channel_audio --check` 与 [`audit_industrial_contracts.py`](ch10/examples/audit_industrial_contracts.py) 分开核验音频与限定原生接口。
- **第 11 章**：`E11-10`～`E11-22` 中，`E11-11` 并列报告迟到、未交付与分场景分母（并可结合 [R01 实录](ch02/real_audio/README.md)观察整段与最差 1 秒窗的差异）；`E11-20` 宽带 FIR 选型可通过 `.venv/bin/python -m codes.chapters.ch11.examples.wideband_selection` 复算（见[第 11 章 E11-20](../../chapters/11_selection-guide.md#e11-20-wideband)）。`generate_selection_audio --check` 核对 8 段双场景音频；`audit_meeting_kernel_contracts` 执行两份固定 MeetEval C++ 核（13 组用例），另由 `audit_meeting_scoring_interfaces` 审计 32 个 Python 模块导入。
- **第 12 章（扩展专题Ⅰ）**：18 题只读复算，其中 `E12-15`/`E12-16` 对比完整 CSM Gram 目标与扫描目标（图 75 覆盖 $151\times 101$ 局部网格）。`generate_imaging_audio --check` 核对 5 段 24 kHz 音频；`audit_upstream_imaging_contracts` 与 [`audit_damas_author_contracts.py`](ch12/examples/audit_damas_author_contracts.py)（9 组小算例，8 项吻合、零 CSM 保留原 `NameError`）分别审计 Acoular 与作者 GPLv3 模块，不运行 MATLAB/MEX 或风洞数据。
- **第 13 章（扩展专题Ⅱ）**：21 题只读复算。17 段 16 kHz 分布式音频分开稳态窗（1600:30400）与丢包窗（16000:16800），`generate_distributed_audio --check` 核验 18 个普通成员与 9 份源文件；已知 100 ppm 线性重采样改变频响与噪声统计，非盲时钟估计。实录对比工具包括[手机时钟实验](ch13/examples/clock_recovery.py)（加 `--libriwasn` 读公开实录）、[原版 DWACD](ch13/examples/dwacd_recording.py) 与[包迹例程](ch13/examples/network_clock_trace.py)；上游审计仅运行 `paderwasn` 三个 AST 助手与 MATLAB 静态审读。
- **第 14 章（扩展专题Ⅲ）**：16 题只读复算；`generate_wearable_audio --check` 严格核验 7 个普通成员与 6 份源文件，6 段 16 kHz WAV 在 1600:30400 稳态窗分开解析、浮点与实际 PCM 整型评分。
- **第 15 章（扩展专题Ⅳ）**：15 题只读复算；`generate_tse_audio --check` 核验 7 个普通成员与 6 份源文件。会议实录对照见 [AMI 实录脚本](ch15/examples/ami_meeting_comparison.py) 与 [SOT 脚本](ch15/examples/run_ami_sot.py)（统一时段对比两麦 GSS、单麦对照、`dicow` 与 SOT，结果归档于 [`ami_meeting_comparison.json`](ch15/reports/ami_meeting_comparison.json)），另可用[转写评分入口](ch15/examples/score_meeting_transcripts.py)复评分公开 NOTSOFAR 转写。
- **附录 A（第 16 章）**：共 15 题。`E16-07` 先经 `appendix_a.examples.check_main_math_audio` 核对主清单 20 份生成源再读回 3 段脉冲 WAV；`E16-14` 的 5 段已知噪声加权音频由 `generate_weighted_audio --check` 核验；`E16-15` 另用完整相关噪声协方差验证负权重与同步白化。`audit_upstream_solver_contracts` 从已核字节执行 `pb_bss` 模块，记录原 4 例、4 组复数/批形状算例与 2 组 NumPy 对照。
- **附录 B（第 17 章）**：共 13 题，涵盖主插值 PCM、TAC 共享通道置换、安全能量尺度、`E17-11` 同 DRR 五段音频（`generate_response_audio --check`）、`E17-12` $T_{20}$ 时间条件化与有限尾截断、以及 `E17-13` 六级级联排障归因。`check_room_assets` 核验房间目录 21 个普通成员与 18 段 PCM；`audit_tac_contracts` 默认只读检查 10 项 AST 接口约束，不导入 PyTorch 或执行神经层。

## 代码约定、资产溯源与双重许可

本仓库程序把正文公式落成可检查形状、单位、时延符号与边界的最小实验，不能直接替代产品级实时音频前端（实时线程、驱动、定点优化、模型权重与现场标定仍须按第 10 章工程化）。阅读实现前，请先确认输入输出维度、角度零点与相位符号：部分空间/频谱模块采用 `(通道, 频点, 帧)`，而 WPE 与分离模块采用 `(频点, 通道, 帧)`，跨模块调用需显式换轴。

所有音频清单与关键报告均绑定参与生成源的**路径与完整 SHA-256 摘要**；修改生成源后应重新生成、运行 `--check` 核对并同步更新插图与站点，不得手改单个 WAV、清单或报告。上游源码由 [`ch00/SOURCES.lock.json`](ch00/SOURCES.lock.json) 与 [`ch00/ARCHIVE_SOURCES.lock.json`](ch00/ARCHIVE_SOURCES.lock.json) 管理，历史整表快照归档于 [`ch00/source_snapshots/`](ch00/source_snapshots/) 并由 [`ch00/core/source_history.py`](ch00/core/source_history.py) 只读核验（详见[复现手册](ch00/research/04_source_reproduction.md#historical-source-bindings)）。截至 2026-11-17，129 个 Git 项目中 112 个已启用获取，[`ch00/SOURCE_STATUS.json`](ch00/SOURCE_STATUS.json) 记录 89 项通过、22 项旧 20 条稀疏规则保留原样、17 项仅索引与 1 项本地修改失败；HARKTOOL5 与 Vo RFS 两项归档单列于归档锁表。下载工作区始终留在 Git 忽略的 `_downloads/` 中，不纳入提交。

**双重许可说明**：本仓库原创软件、数值核、脚本与测试采用 **MIT 许可证**（[`../../LICENSE`](../../LICENSE)）；原创教材正文、研究手册与教学插图采用 **CC BY-NC-SA 4.0 许可证**（[`../../LICENSE-DOCS`](../../LICENSE-DOCS)）。第三方代码片段（`NumpyOnlineWPE011`、本地固定 MathJax/SRE）、公开数据集（DEMAND NRIVER 采用 CC BY-SA 3.0，LOCATA 摘录采用 ODC-By 1.0）及 `_downloads/` 下的上游源码均不重新许可，严格保留各自原协议（详见[`THIRD_PARTY.md`](ch00/THIRD_PARTY.md)）。

## 音频技术核验与人工听辨规程

全部 **283 段发布级 WAV** 均受实时确定性门禁约束：运行各套生成器的 `--check` 模式、`appendix_b.examples.check_room_assets`、`ch02.examples.prepare_real_recordings --check` 以及 `.venv/bin/python scripts/run_portable_ci.py`，即可逐文件复核 PCM16 格式、帧数、声道数、导出增益、SHA-256 摘要及稳态整型评分窗（`E`、`D`、`E/D`）。注意满刻度端点为零并不代表未削波：主清单中的工程削波算例刻意在较低数字阈值产生平顶，属于题设故障对照。

人工主观听辨与自动化技术核验分开记录。目前本仓库尚未开展正式真人听辨登记（已记录真人听辨文件数为 **0**），以下规程供教学自查与后续质量复核参考，不宣称符合 MUSHRA 等标准主观评测协议：

1. 听辨前先调低设备音量，关闭系统自动响度均衡，在同一比较组内保持播放增益一致，完整试听起音、稳态、切换瞬间与衰减尾音。
2. 多声道文件须逐路核听，不以播放器自动下混替代通道检查；比较组可按固定随机顺序盲听记录后再揭示标签。
3. 将刻意设计的实验对照（全零残差、全零坏麦、丢包缺口、增益跳变与相位翻转）与非预期合成伪影分开判定；如发现异常，先回查 PCM 波形与公式模型，再修改生成源码。
4. 数学纯音/白噪声不填写自然语音可懂度成绩；DEMAND 真实环境录音缺少干净目标真值，不以响度或数字功率下降宣称 SNR 提升。
