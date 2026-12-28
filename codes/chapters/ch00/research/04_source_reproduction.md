# 取得源码后怎样复现

🌐 **简体中文** ｜ [English](../research_en/04_source_reproduction.md)

本手册说明如何配置运行环境、复现全书 220 张编号图、32 套发布音频清单、12 组 53 段真实音频听诊素材、7 个浏览器交互实验室与 12 个纯 NumPy 教学微玩具、按锁定版本取得 129 个第三方参考源码，以及按章节运行受控的上游接口契约审计与原生 C/C++ 复现实验。所有第三方源码均保存在已被 Git 忽略的本地目录，本书只提交获取工具、锁定清单与可复核的只读核验报告。

## 1. 快速上手：环境配置与三条核验命令

复现任何算法前，先明确实验所处的层级与验收边界，避免把公式级核验误读为整机或端到端语音成绩：

| 复现层次 | 必要输入 | 核心验收目标 | 不能由此层外推的结论 |
|---|---|---|---|
| 公式层 | 小矩阵、向量、确定性序列 | 与纸笔手算或闭式解析解一致 | 完整论文系统或真实录音有效 |
| 模块层 | 合成/真实音频、采样率、连续状态 | 契约、轴序与故障边界符合预期 | 硬件实时性或主观听感质量 |
| 论文实验层 | 数据划分、权重、配置、评分版本 | 按原论文协议报告指标与差异来源 | 换房间、阵列或设备保持同等表现 |
| 设备链路层 | 硬件、驱动、固件、参考取点、时钟 | 连续运行、尾延迟、语音损伤与恢复 | 已覆盖所有产品与声学场景 |

**数据轴序与接口核验。** 本书的 STFT、定位与通用协方差核采用 `C × F × T`（通道、频点、帧），WPE 与分离核采用 `F × C × T`，二者通过显式 `spectrum.transpose(1, 0, 2)` 转换；外部库另常见 `T × F × C`。编写适配层时应使用三轴长度互不相等的张量做一次单元测试，防止方阵掩盖轴序错位。跨实现对比应遵循“先核约定、再核目标函数、最后比波形或指标”的顺序：

| 接口维度 | 复现前必须固定的约定 | 最小自检方法 |
|---|---|---|
| 时域输入 | 通道顺序、数值范围、采样率、起始时戳 | 单通道注入单位脉冲、其余静音，检查通道是否混排 |
| STFT 变换 | 窗函数、窗长、FFT 长度、帧移、中心填充、单边谱 | 未改谱分析—合成往返，核对内区重建误差与边界瞬态 |
| 时延与相位 | 互相关符号、FFT 正负号、方位角方向、导向矢量 | 人为引入已知整数样点延迟，核对时差符号与相位斜率 |
| 协方差与波束 | 共轭位置、帧权重归一、对角加载、参考通道 | 检查厄米性、半正定性、目标无失真响应与干扰零陷 |
| 分离与在线状态 | 源数、排列、回投影尺度、滤波历史与分数相位 | 交换两路输出核对排列无关评分；比较整段与分块流式输出 |

**按算法家族设计最小独立实验。**

- **定位与波束**：先在双麦无噪单平面波上翻转入射角正负与通道顺序，核对坐标约定；比较含特征分解的外部实现时，应对比投影矩阵、约束残差或输出噪声功率，而非忽略全局复相位直接逐元素比特征向量。
- **AEC 与 WPE**：AEC 先用短 FIR 路径分开收敛段与远端单讲评分段，再逐项叠加近端、延迟、突变与非线性；当前播放参考静音时仍可能存在历史回声尾（见 [第 6 章 E06-27](../../../../chapters/06_aec.md#e06-27)）。WPE 先核延迟回归向量与共轭约定，离线批处理与在线递推不可要求逐样点相同。
- **盲分离与神经系统**：先在已知 $2\times 2$ 混合上检验尺度与排列，代理目标下降不自动等价于 SI-SDR 提高；神经系统必须同时固定 `checkpoint` 权重版本、特征归一化、分块长度与设备，仅有训练脚本不等于已复现论文成绩。
- **追踪与实时工程**：分别测试匀速、跨角度回绕、连续缺测、双目标交叉与误检，将轨迹身份正确率与角度 RMSE 分开统计；实时回调须测试静音、过载、丢帧、采样率切换与队列积压，不可用离线文件测试替代回调线程验证。

**运行环境。** 全书 360 道教学练习、12 个纯 NumPy 微玩具、220 张编号图与 30 套主环境合成音频清单（外加 DEMAND 实录与房间仿真的离线只读核验）均只需仓库默认虚拟环境 `.venv`（Python + NumPy + Matplotlib）。涉及 `pyroomacoustics==0.10.0`、`SciPy` 或 `nara-wpe` 等可选外部依赖的复现实验，统一在独立隔离环境中运行，并用可移植变量 `$PRA_VENV/bin/python` 指向该环境解释器（例如 `export PRA_VENV=/path/to/pra-venv`），避免污染主 `.venv` 环境。

在仓库根目录执行以下三条命令，即可完成核心代码、主音频清单与本地上游源码的只读核验：

```bash
.venv/bin/python -m unittest discover -s tests -p 'test_codes*.py' -v
.venv/bin/python codes/chapters/ch00/examples/generate_audio_samples.py --check
.venv/bin/python codes/chapters/ch00/upstream/fetch_upstreams.py --verify
```

已保存的 129 项核验记录中有 22 项稀疏选集不匹配，另有 1 项本地改动，遇到这些状态时最后一条命令返回非零。需要保存诊断时可按第 4 节示例另加 `--report` 并指定写入路径。

## 2. 统一契约与核验约定

全书各章的上游契约审计脚本与音频生成器均复用 [`io_contracts.py`](../io_contracts.py) 的同一套只读安全规则，后续章节不再逐一重复声明。

> **统一复现与只读核验约定**
>
> 1. **默认只读输出**：审计脚本不带 `--report` / `--output` 时仅向标准输出打印严格 JSON，不改动仓库内任何文件；显式传入 `--report` 时仅允许原子写入各脚本指定的当前报告（路径见第 5 节，如第 2 章的 `upstream_model_contracts.json`）或仓库外的普通文件路径，历史归档报告保持原字节不变。
> 2. **本地写前守卫**：写报告与写音频前统一检查普通父目录链、禁止词法 `..`、符号链接、硬链接及非普通目标，严格拒绝重复 JSON 键、非有限浮点数与将布尔值当作数值参数。上述检查面向本地非并发流程，不宣称消除操作系统级并发竞态或保证断电持久性。
> 3. **源码直编与身份分栏**：执行上游 Python 源码时直接从已核验的原始字节在内存中编译执行，绕过已有 `.pyc` 缓存且不修改 `_downloads/`；报告中把“完整稀疏选集核验状态”与“本次实际载入的原源码/许可摘要”分栏登记，且获取工具报告中的 `execution: not_run` 仅代表获取工具本身不执行上游代码。
> 4. **如实保留负面发现**：上游原生异常、数值截断、无峰静音输出、编译可移植性失败以及可选依赖缺失均原样记录，不通过修改上游源码或删除失败用例来制造“全部通过”的假象。

<a id="historical-source-bindings"></a>

### 2.1 历史锁表快照与延续核验

随着全书扩展专题陆续完善，[`SOURCES.lock.json`](../SOURCES.lock.json) 从最初的 100 项逐步扩充至当前的 **129 项**。直接用最新锁表摘要覆盖旧报告会伪造当时的执行环境，而要求旧报告匹配最新整表摘要又会把无关的新增索引误判为算法源码变更。

为此，仓库在 [`source_snapshots/`](../source_snapshots/) 中逐字节保存了各阶段扩充前的原始锁表与获取状态快照，并由 [`source_history.py`](../core/source_history.py) 负责只读延续核验：先验证当前与历史快照的文件完整摘要，再针对每份报告实际引用的项目，逐字段核对仓库地址、锁定提交、许可与获取策略未发生变化。

| 历史锁表里程碑 | 归档快照位置 | 绑定的历史/阶段报告范围 |
|---|---|---|
| 100 项锁表与获取状态 | [`source_snapshots/`](../source_snapshots/) | 第 1～9 章及附录 A/B 早期历史契约报告 |
| 105 项锁表与获取状态 | [`source_snapshots/`](../source_snapshots/) | 第 13 章分布式原函数历史报告 |
| 106～114 项逐章扩充快照 | [`source_snapshots/`](../source_snapshots/) | 新增 WASN/LibriCSS、协同阵、DOA、WPE、分离与 LOCATA 期间快照 |
| 115 项锁表与获取状态 | [`source_snapshots/`](../source_snapshots/) | 纳入 Chardon DAMAS 原码后的 16 份当前契约报告 |
| 116 项锁表与获取状态 | [`source_snapshots/`](../source_snapshots/) | 纳入 `openMHA` 后、13 项纯文本扩充前的第 4/9/12 章当前报告 |

## 3. 复现全书 220 张编号图、音频清单与交互实验室

全书的 **220 张编号插图**（`fig01`–`fig220`）全部由 **15 个**无交互 Python 脚本确定性生成，并在 PNG 元数据中嵌入生成脚本、数值报告及音频清单摘要：其中 `fig01`–`fig126` 的英文版由 [`scripts/make_figures_en.py`](../../../../scripts/make_figures_en.py) 基于同一数值核与 [`figure_en_translations.json`](../../../../scripts/figure_en_translations.json) 同步生成，`fig127`–`fig180`（54 张教学直觉图）与 `fig181`–`fig220`（40 张 2.0 教学直觉/机制图）分别由 [`scripts/make_pedagogy_figures.py`](../../../../scripts/make_pedagogy_figures.py) 与 [`scripts/make_v2_intuition_figures.py`](../../../../scripts/make_v2_intuition_figures.py) 原生双语输出中英双版。附录 B 的 `ROOM_RESULTS.png`（及双语重绘图 `fig_room_results_{zh,en}.png`）单独保存在隔离环境房间仿真与插图目录中。

| 生成脚本 | 覆盖图号 | 张数 | 关联章节与主要内容 |
|---|---|---:|---|
| [`scripts/make_figures.py`](../../../../scripts/make_figures.py) | `fig01`–`fig24`, `fig28`–`fig31`, `fig35`–`fig67`, `fig75` | 62 | 第 1～13 章与附录 A/B 主体数值与实验图 |
| [`scripts/make_aec_figures.py`](../../../../scripts/make_aec_figures.py) | `fig25`–`fig27`, `fig32`–`fig34` | 6 | 第 6 章 AEC 算法收敛、子带与 PBFDAF 结构图 |
| [`scripts/make_beamforming_figures.py`](../../../../scripts/make_beamforming_figures.py) | `fig68` | 1 | 第 5 章逐频相位参考与 PCM 对账图 |
| [`scripts/make_reference_figures.py`](../../../../scripts/make_reference_figures.py) | `fig69` | 1 | 第 6 章播放增益取点与纯回声尾声时序图 |
| [`scripts/make_delay_figures.py`](../../../../scripts/make_delay_figures.py) | `fig70` | 1 | 第 7 章到达时差与预测历史三面板图 |
| [`scripts/make_css_figures.py`](../../../../scripts/make_css_figures.py) | `fig71` | 1 | 第 8 章 CSS 槽位拼接极性与标量增益图 |
| [`scripts/make_tracking_figures.py`](../../../../scripts/make_tracking_figures.py) | `fig72` | 1 | 第 9 章双麦 PCM 轨迹生命周期与龄期图 |
| [`scripts/make_channel_figures.py`](../../../../scripts/make_channel_figures.py) | `fig73` | 1 | 第 10 章已知坏麦重建 MVDR 约束对比图 |
| [`scripts/make_selection_figures.py`](../../../../scripts/make_selection_figures.py) | `fig74` | 1 | 第 11 章选型边界、缺失覆盖与物理约束图 |
| [`scripts/make_wearable_figures.py`](../../../../scripts/make_wearable_figures.py) | `fig76`–`fig79` | 4 | 第 14 章 FOA、BSM-MagLS、自语音融合与通透梳状图 |
| [`scripts/make_tse_figures.py`](../../../../scripts/make_tse_figures.py) | `fig80`–`fig83` | 4 | 第 15 章条件目标提取、距离气泡与视听异步图 |
| [`scripts/make_math_figures.py`](../../../../scripts/make_math_figures.py) | `fig84`–`fig87` | 4 | 第 0 章相量、STFT、SVD/GEV 与统计推断图 |
| [`scripts/make_concept_figures.py`](../../../../scripts/make_concept_figures.py) | `fig88`–`fig126` | 39 | 委托 `concept_figures_part1.py`（`88`–`101`）、`part2.py`（`102`–`115`）、`part3.py`（`116`–`126`）生成全书概念与几何原理图 |
| [`scripts/make_pedagogy_figures.py`](../../../../scripts/make_pedagogy_figures.py) | `fig127`–`fig180` | 54 | 委托 `pedagogy_figures_part1.py`（`127`–`140`）、`part2.py`（`141`–`154`）、`part3.py`（`155`–`168`）、`part4.py`（`169`–`180`）原生双语生成全书教学直觉图 |
| [`scripts/make_v2_intuition_figures.py`](../../../../scripts/make_v2_intuition_figures.py) | `fig181`–`fig220` | 40 | 委托 `v2_intuition_figures_part1.py`（`181`–`200`）与 `part2.py`（`201`–`220`）原生双语生成 2.0 教学直觉与机制图 |

```bash
# 按需重画概念图、教学直觉图（支持 --part 与 --only）、2.0 直觉图与英文版 fig01–fig126
.venv/bin/python scripts/make_concept_figures.py
.venv/bin/python scripts/make_figures_en.py
.venv/bin/python scripts/make_pedagogy_figures.py --part 1,2,3,4 --lang both
.venv/bin/python scripts/make_v2_intuition_figures.py --lang both

# 只读核验 12 组 53 段真实音频听诊室、7 个浏览器交互实验室与 12 个微玩具
.venv/bin/python scripts/make_real_audio_clinic.py --check
.venv/bin/python scripts/labs/build_labs.py --check
node assets/readme/lab/export-lab.mjs --check
.venv/bin/python -m unittest discover -s tests -p 'test_micro_toys*.py' -v
```

**32 套发布音频清单（共 283 段 WAV）及配套真实听诊与交互资产：**

- **主音频清单（1 套，109 段 WAV）**：[`ch00/audio/MANIFEST.json`](../audio/MANIFEST.json)，按章归档 27 组数学合成音频，由 [`generate_audio_samples.py`](../examples/generate_audio_samples.py) 统一生成与 `--check` 只读核验。
- **分章独立合成清单（29 套，152 段 WAV）**：覆盖第 1～15 章与附录 A/B 的专题实验（如双耳线索、有限窗 STFT 卷积、扫频反卷积、多频几何、基线标定、相干反射、宽带聚焦、导数/相位/双耳波束、APA、播放增益尾声、MINT、到达延迟、掩码/CSS/GSS、移动追踪、噪声失配、坏麦重建、场景选型、成像快拍、分布式 17 样本、可穿戴 6 样本与近场距离气泡 6 样本），全部支持各自生成器的 `--check` 内存重放核验。
- **真实同步录音（1 套，4 段 WAV）**：[`ch02/real_audio/MANIFEST.json`](../../ch02/real_audio/MANIFEST.json)（DEMAND v1.0 NRIVER，CC BY-SA 3.0），由 [`prepare_real_recordings.py --check`](../../ch02/examples/prepare_real_recordings.py) 离线核验。
- **隔离房间白噪声仿真（1 套，18 段 WAV + `ROOM_RESULTS.png`）**：[`appendix_b/room_audio/MANIFEST.json`](../../appendix_b/room_audio/MANIFEST.json)，在 `$PRA_VENV` 中生成，由 [`check_room_assets.py`](../../appendix_b/examples/check_room_assets.py) 离线只读核验。
- **真实音频听诊室（12 组，53 段 WAV + 53 张波形/语谱 WebP）**：[`assets/real_audio_clinic/MANIFEST.json`](../../../../assets/real_audio_clinic/MANIFEST.json)（Apache-2.0 / CC-BY-4.0 真实语音、真实 RIR/HRIR 与噪声源经各章纯 NumPy 核处理），由 [`scripts/make_real_audio_clinic.py`](../../../../scripts/make_real_audio_clinic.py) 管理并支持 `--check` 逐字节与 DSP 指标核验。
- **7 个零安装浏览器交互实验室**：[`assets/readme/lab/README.md`](../../../../assets/readme/lab/README.md)（`array-lab.html`、`doa-lab.html`、`aec-lab.html`、`wpe-lab.html`、`separation-lab.html`、`tracking-lab.html`、`pipeline-lab.html` 及 3 段同源基准 WAV），支持 [`scripts/labs/build_labs.py`](../../../../scripts/labs/build_labs.py) `--check` 与 `node assets/readme/lab/export-lab.mjs --check` 只读核验。
- **12 个纯 NumPy 教学微玩具（Layer 3）**：[`micro_toys/README.md`](../../../../micro_toys/README.md)（`toy01`–`toy12`，支持 `--mode` / `--break` / `--student` / `--verify` / `--en`），通过 `test_micro_toys*.py` 校验数值与双语输出。

全部 283 段发布音频的试听播放器、分章实验解读与逐套 `--check` 命令索引统一见 [章节代码练习与音频实验手册](05_exercises_and_audio.md)。

## 4. 上游源码获取（SOURCES.lock.json 共 129 个锁定项目）

第三方参考仓库的官方地址、精确锁定提交、许可标识与稀疏选集规则全部登记于 [`SOURCES.lock.json`](../SOURCES.lock.json)（共 **129 个 Git 项目**）；另有 2 项非 Git 官方归档（HARKTOOL5 3.5.0 与 Vo RFS 追踪源码）登记于 [`ARCHIVE_SOURCES.lock.json`](../ARCHIVE_SOURCES.lock.json)。获取工具的使用细节与排除规则见 [`upstream/README.md`](../upstream/README.md)，完整第三方版权与许可声明见 [`THIRD_PARTY.md`](../THIRD_PARTY.md)。

```bash
.venv/bin/python codes/chapters/ch00/upstream/fetch_upstreams.py --list
.venv/bin/python codes/chapters/ch00/upstream/fetch_upstreams.py --all --report tmp/source-acquisition.json
.venv/bin/python codes/chapters/ch00/upstream/fetch_upstreams.py --verify --report tmp/source-verification.json
.venv/bin/python codes/chapters/ch00/upstream/fetch_archives.py --verify --report tmp/archive-verification.json
```

129 项 Git 来源上次保存的离线 `--verify` 状态（见 [`SOURCE_STATUS.json`](../SOURCE_STATUS.json)）为：**89 项 `source_verified`**、**22 项历史稀疏规则不匹配（`source_selection_mismatch`）**、**17 项仅索引（`index_only`，因缺少明确开源许可或非商业限制不自动下载）**，以及 **1 项既有本地修改工作树失败**（AEC Challenge 缓存）；[第 0 章](../../../../chapters/00_math-foundations.md)纯 NumPy 自包含，无外部锁项。

<a id="overview-source-entrypoints"></a>

### 4.1 导读推荐的两个核心源码入口：WASN 与 LibriCSS

- **WASN（[`CN-UPB/WASN`](https://github.com/CN-UPB/WASN)，Apache-2.0，11 份限定文本）**：用于对照“时钟漂移估计（DXCP-PhaT）”与“按已知速率重采样（`STFTResampler`）”的接口分工。静态读码揭示一项关键单位陷阱：`STFTResampler.__init__(sro=...)` 按 **ppm** 输入并内部除以 $10^6$（正值模拟漂移，补偿须取负号），而当构造参数为 `None` 时，`__call__(..., sro)` 直接按**无量纲相对速差**进入相位递推（80 ppm 须传入 $80\times 10^{-6}$ 而非 `80`）；此外 `sim_sro.py` 不含显式流尾排空步骤。本选集未安装 SciPy/Pyro4 或执行硬件节点测试。
- **LibriCSS（[`chenzhuo1011/libri_css`](https://github.com/chenzhuo1011/libri_css)，MIT 代码，27 份限定文本）**：用于核对连续会议评测与已切分语句评测的协议差异。`asclite_libricss.py` 与 `report.py` 均按总参考词数加权计算合并微平均 WER（例如 10 词错 2 与 100 词错 10 合计为 $12/110\approx 10.91\%$，而非百分比算术均值 $15\%$）。本选集仅含准备与评分脚本，不含 CSS 神经网络、SCTK/PyKaldi 依赖或语音语料。

### 4.2 openMHA 与 2026-11-17 新增的 13 项纯文本参考选集

以下 14 个锁定项目均采用纯文本稀疏选集（不含二进制权重、音频数据集或预编译库，未执行模型训练或硬件测试），用于补齐各章的空间声学、阵列仿真、评价指标与轻量神经参考：

| 对应章节 | 锁表项目 ID | 许可证 | 选定源码范围与阅读边界 |
|---|---|---|---|
| 第 1/14 章 | `sofar` | MIT | AES69 SOFA 坐标与元数据规范及 NetCDF4 读写辅助（不含 SOFA 语料） |
| 第 2 章 | `anf-generator` | MIT | 频变相干矩阵与 EVD/Cholesky 着色的任意空间噪声场仿真参考 |
| 第 2 章 | `rir-generator` | MIT | Allen–Berkley 镜像源法 C++ 核心与分数延迟 sinc 插值（未编 CFFI） |
| 第 3/14 章 | `spharpy` | MIT | 球谐变换、球形阵列模态权重、球谐波束与旋转算子 |
| 第 5/14 章 | `openmha` | AGPL-3.0 | 助听器四入两出固定波束配置、附带数值滤波表与 `acSteer`/`steerbf` 源码（仅读码，不随本教程再分发） |
| 第 8 章 | `ci-sdr` | MIT | 卷积不变信噪比（CI-SDR）有限长 FIR Toeplitz 投影损失参考 |
| 第 9 章 | `py-motmetrics` | MIT | CLEAR MOT 多目标追踪评价（MOTA/MOTP、漏检、虚警与身份切换） |
| 第 10 章 | `oboe` | Apache-2.0 | Android 低延迟 C++ 音频回调流、全双工回声毛刺测试与多通道输入接口 |
| 第 10/11 章 | `p808` | MIT | ITU-T P.808 众包主观听测解析、金标/陷阱题过滤与方差分析汇总 |
| 第 13 章 | `dasf-toolbox` | BSD-3-Clause | 分布式自适应信号融合（DASF）MMSE、LCMV、GEVD 与 QCQP 求解参考 |
| 第 14 章 | `spaudiopy` | MIT | Ambisonics ACN/SN3D 球谐、AllRAD/EPAD 解码、MagLS 双耳与 DirAC |
| 第 14 章 | `sc-wind-noise-generator` | MIT | 单通道与可穿戴麦克风湍流风噪参数化合成参考 |
| 第 15 章 | `wesep` | Apache-2.0 | 条件目标说话人提取（声纹/空间/视觉线索）及 C++ 流式运行时头文件 |
| 第 10/14 章 | `gtcrn` | MIT | 超轻量分组时域卷积循环降噪网络结构与因果流式缓存参考 |

## 5. 按章节排列的上游契约审计入口（第 1～15 章与附录 A/B）

下表按教科书章节顺序汇总所有可复跑的上游接口/方法契约审计脚本。所有工具均遵循第 2 节约定：去掉 `--report` / `--output` 时默认仅向终端输出 JSON。

| 章节 | 核验的上游库 | CLI 命令（仓库根目录执行） | 当前报告路径 | 保留的已知原行为与未执行边界 |
|---|---|---|---|---|
| 第 1 章 | `libmysofa` | `.venv/bin/python -m codes.chapters.ch01.examples.audit_libmysofa_interpolation --report ...`；`audit_libmysofa_loudness --report ...` | `ch01/reports/libmysofa_interpolation.json`；`libmysofa_loudness_current.json` | 保留公共延迟中点衰减与人工结构响应；未测完整 SOFA 查询或实时渲染 |
| 第 2 章 | `pyroomacoustics`、`Acoular`、`doatools`、`pyfar` | `$PRA_VENV/bin/python -m codes.chapters.ch02.examples.audit_upstream_models --report ...` | `ch02/reports/upstream_model_contracts.json` | 声速项目仅登记说明/LabVIEW VI 选集；完整选集不匹配与未运行模块分栏保留 |
| 第 3 章 | `doatools` | `.venv/bin/python -m codes.chapters.ch03.examples.audit_upstream_coarray --report ...` | `ch03/reports/upstream_coarray_contracts.json` | 核 7 份源码的 DA/SS 协同阵与扰动；保留原输入校验异常，不导入整包 |
| 第 4 章 | `pyroomacoustics`、`doatools`、SAID | `$PRA_VENV/bin/python -m codes.chapters.ch04.examples.audit_upstream_doa --report ...`；`audit_said_compression --report ...` | `ch04/reports/upstream_doa_contracts.json`；`said_compression_contracts.json` | 保留 PRA TOPS `49°` 峰（独立真值 `30°`）与 `root-MUSIC` 类型异常；SAID 仅测 4 个张量压缩助手，未跑 Torch/DP-RTF MATLAB |
| 第 5 章 | `pb_bss`、MERL、`pyroomacoustics`、SOF | `$PRA_VENV/bin/python -m codes.chapters.ch05.examples.audit_upstream_beamformers --report ...`（及 `audit_beamformer_reference`、`audit_sof_tdfb_design`） | `ch05/reports/upstream_beamformers_current.json`（及 `beamformer_reference_current.json`、`sof_tdfb_design_current.json`） | 保留 `pb_bss` 5 项异常、MERL 特征向量误选、PRA 浮点切片失败及 SOF `sinc`/末方位静态问题；详见 §5.1 |
| 第 6 章 | `pyaec`、Echo、DTLN-aec | `.venv/bin/python -m codes.chapters.ch06.examples.audit_aec_upstream_interfaces --report ...`；`audit_upstream_apa --report ...` | `ch06/reports/aec_upstream_interfaces_current.json`；`upstream_apa_current.json` | 保留 `pyaec` 尾截断、`np.complex` 失效与实缓冲丢虚部警告；DTLN 仅用内存假解释器核 AST 流程，无 TensorFlow 推理 |
| 第 7 章 | `nara-wpe`、NeMo、MetaAF、ESPnet | `$PRA_VENV/bin/python -m codes.chapters.ch07.examples.audit_upstream_wpe_contracts --report ...`（及 `audit_wpe_upstream_interfaces`、`wpe_silence_boundary`） | `ch07/reports/upstream_wpe_contracts_current.json`（及 `wpe_upstream_interfaces_current.json`、`chapter07_online_wpe_silence_current.json`） | 保留长静音下在线 WPE 逆协方差非有限溢出；NeMo/ESPnet/MetaAF/`rir-encoder` 仅静态核对，未运行神经网络 |
| 第 8 章 | `ssspy`、OverIVA、MeCo、StreamFM、TF-Locoformer | `.venv/bin/python -m codes.chapters.ch08.examples.audit_upstream_separation_contracts --report ...`（及 `audit_separation_upstream_interfaces`） | `ch08/reports/upstream_separation_contracts_current.json`（及 `separation_upstream_interfaces_current.json`） | OverIVA/MeCo 仅保留纯文本选集与静态边界；StreamFM/TF-Locoformer 另有独立静态审查报告，均未执行 GPU 训练/推理 |
| 第 9 章 | ODAS、SAF、FilterPy、Stone Soup、LOCATA | `.venv/bin/python -m codes.chapters.ch09.examples.audit_upstream_tracking_contracts --report ...`；`audit_tracking_upstream_interfaces --output ...` | `ch09/reports/upstream_tracking_contracts_current.json`；`tracking_upstream_interfaces_current.json` | 保留 FilterPy `EKF.update(None)` `TypeError` 与局部 `K`/`S` 改写；LOCATA 仅静态读码，未运行 MATLAB 评分 |
| 第 10 章 | CMSIS-DSP、Speex、WebRTC VAD、RNNoise、FastEnhancer、`pystoi` | `.venv/bin/python -m codes.chapters.ch10.examples.audit_industrial_contracts --report ...`；`audit_industrial_upstream_interfaces --report ...` | `ch10/reports/industrial_contracts_current.json`；`industrial_upstream_interfaces_current.json` | VAD/RNNoise/FastEnhancer 明确替换推理核以核对帧路由与 RTF 分母（`0.125` vs `0.16`）；`pystoi` 另在隔离环境做 12 次接口探针，ViSQOL 未运行 |
| 第 11 章 | MeetEval（C++ 词编辑核与 Python 包装器） | `.venv/bin/python -B -m codes.chapters.ch11.examples.audit_meeting_kernel_contracts --report ...`；`audit_meeting_scoring_interfaces --output ...` | `ch11/reports/meeting_kernel_contracts_current.json`；`meeting_scoring_interfaces_current.json` | 原生编译 C++ 两核测试 13 个小输入（含 4 组零时长点时间边界）；原 Python 缺编译扩展失败保留，未跑生产 ASR |
| 第 12 章 | `Acoular`、Chardon `DAMAS` | `.venv/bin/python -B -m codes.chapters.ch12.examples.audit_upstream_imaging_contracts --report ...`；`$PRA_VENV/bin/python -B -m codes.chapters.ch12.examples.audit_damas_author_contracts --report ...` | `ch12/reports/upstream_imaging_contracts_current.json`；`damas_author_contracts_current.json` | 保留 Acoular full CLEAN-SC 过分配差异与 Chardon 零 CSM `NameError`；未跑 Traits/JIT/MATLAB/MEX，详见 §5.1 |
| 第 13 章 | Bertrand `WOLA_DANSE1.m`、`paderwasn` | `.venv/bin/python -B -m codes.chapters.ch13.examples.audit_upstream_distributed_contracts --report ...` | `ch13/reports/upstream_distributed_contracts_current.json` | `paderwasn` 3 助手 16 例中 13 匹配、1 短输入差异、2 无观测；MATLAB 未运行，详见 §5.2 |
| 第 14～15 章 | `spharpy`、`spaudiopy`、`openMHA`、`wesep`、`gtcrn` 等 | 章节纯 NumPy 练习与音频 `--check`（无上游方法实调脚本） | 见 `ch14/reports/`、`ch15/reports/`（图报告） | 上游均按纯文本选集静态核验；AMI 多说话人对照见 §6 |
| 附录 A | `pb_bss` (`solve.py::stable_solve`) | `.venv/bin/python -B -m codes.chapters.appendix_a.examples.audit_upstream_solver_contracts --report ...` | `appendix_a/reports/upstream_solver_contracts_current.json` | 保留整数回退静默全零截断、复批次丢虚部与矩形/1D 形状异常；详见 §5.3 |
| 附录 B | `yluo42/TAC` | `.venv/bin/python -B -m codes.chapters.appendix_b.examples.audit_tac_contracts --report ...` | `appendix_b/reports/tac_contracts_current.json` | 10 项静态 AST 结构检查（0 次网络执行，CC-BY-NC-SA-3.0-US）；详见 §5.3 |

> 注：第 4～13 章另有对应的历史归档报告（不带 `_current` 后缀），均保留原始运行时的字节与依赖摘要，详见 [第 2.1 节](#historical-source-bindings) 与四篇专题研究手册（[空间与追踪](01_spatial_and_tracking.md)、[AEC/WPE/分离](02_aec_wpe_separation.md)、[工业部署](03_industrial_deployment.md)、[数值核验陷阱与前沿专题](06_frontier_and_verification.md)）。

<a id="beamforming-current-contracts"></a>

<a id="imaging-author-source"></a>

### 5.1 第 5 章波束形成与第 12 章声学成像原源码边界

- **第 5 章三项波束形成契约**：`audit_upstream_beamformers` 在 33 组确定性用例上核对 13 个未修改 `pb_bss` 原函数 AST，保留 5 项原异常与 2D/3D 相位轴符号差异；`audit_beamformer_reference` 核对 MERL 单原函数与 `pyroomacoustics` 85 份安装源码，保留 `pb_bss` 缺 `paderbox` 导入失败、MERL 特征向量误选与 PRA Rake 浮点切片失败；`audit_sof_tdfb_design` 对 7 份固定 SOF MATLAB/许可文本做静态核验与 3 组独立标量复算。本书的 [E05-15 相位音频](05_exercises_and_audio.md#phase-reference-audio) 与 E05-12 预滤波矩阵全部使用独立解析模型，不调用上游算法生成答案。
- **第 12 章 Acoular 与 Chardon DAMAS 原实现**：`audit_upstream_imaging_contracts` 保存 21 组 Acoular 原数值对照（13 匹配、8 处目标或端点约定差异）、1 项缺 `scikit-learn` 的未执行 CMF，以及同一合法 CSM 串联 Base/PSF/DAMAS 的桥接验证。另从 [`gilleschardon/DAMAS`](https://github.com/gilleschardon/DAMAS)（GPLv3，原 README 已注明停止维护并指向 `acosolo`）取得 21 份纯文本，隔离运行 `audit_damas_author_contracts` 验证 9 组算例：8 组数值吻合、1 组全零 CSM 触发原 `lawson_hanson` 未绑定 `Gram` 的 `NameError`；其尾部 `unique=True` 仅检查当前活跃支持，不能证明全字典全局唯一（四列反例见 [E12-16](../../../../chapters/12_acoustic-imaging.md#e12-16)）。下表梳理复现 Chardon 原码时必须分清的接口边界：

| 原文件与入口 | 在算法中做什么 | 复现时必须分清什么 |
|---|---|---|
| `damas.py::proddamastranspose`、`proddamas`、`proddamasdr` | 不构造完整格点方阵，先形成传感器矩阵再计算各格二次型；DR 分支去掉传感器矩阵对角 | 输入是原传播矩阵，原未归一化 Gram 与本书单位匹配 PSF 通过行尺度对应；DR 不是把旧 PSF 原封不动重用 |
| `cmf_nnls.m`、`cmf_nnls_dr.m` 及 Python 同名实现 | 非负源量拟合完整 CSM 或去对角观测 | 观测、模板、噪声字典和预算都必须一致；原 CMF-NNLS 不等于 Yardibi 含稀疏约束的原 CMF-C |
| `damas_nnls.m`、`damas_nnls_dr.m` 及 Python 对应实现 | 最小化扫描图残差 | 正规方程出现 Gram 的平方；不能因同有 NNLS 名字就与 CSM 拟合合并 |
| `damas.c`、`damas_rand.c` | C 语言 MEX 的顺序/随机坐标更新源码 | 得到 C 源不代表已编译 MEX、启动 MATLAB 或复现论文实验；当前均未执行 |
| `figures/FIGS_2D_EXP.m`、`FIGS_3D_EXP.m`、`FIGS_2D_SIM.m` | 作者实验/仿真作图流程 | 原数据与运行依赖另核；README 声明仿真含随机性，不把单次输出当普遍性能 |

<a id="distributed-reproduction"></a>

### 5.2 第 13 章分布式协同源码核查与原函数对照

第 13 章 [`audit_upstream_distributed_contracts.py`](../../ch13/examples/audit_upstream_distributed_contracts.py) 同时核验两套独立上游工作树（详情与网络码率见 [工业部署](03_industrial_deployment.md#distributed-network-deployment)）：

1. **[`fgnt/paderwasn`](https://github.com/fgnt/paderwasn)（MIT，限定提取 3 个纯 NumPy 助手）**：

    - 跨越 16 组顶层用例共 13 组精确匹配、1 组短输入差异（`coarse_sync` 当 `len_sync=8` 大于 4 点脉冲时按 `len_sync-1` 扣减返回 `-4` 并裁出空数组）、2 组全零无峰输入却返回有限值，提示调用者必须检查信号能量与峰显著性。
    - 静态核查 `DynamicWACD` 源码 `sro_estimation.py` 第 349 行：默认参数下延迟麦活动切片跨度为 `16384` 点而非其他三段的 `8192` 点，独立数组门控对照证实二者在延迟段静音时会给出相反的布尔门控结果；完整 `paderwasn` 依赖 `paderbox`/SciPy，未运行完整同步器。

2. **[`AlexanderBertrandLab/Old_Code`](https://github.com/AlexanderBertrandLab/Old_Code)（`WOLA_DANSE1.m`，无根 LICENSE 且缺标准 BSD 免责条款，登记为 `LicenseRef-Bertrand-DANSE-3-Conditions`）**：保存 14 项行级静态核查（帧首真值 VAD、先广播后向旧目标平滑再改目标的次序、无加载 `inv()`、普通 `eig()` 取实部最大后取绝对值、末帧循环边界等），配 5 项独立 NumPy 数值对照；全程未探测或运行 MATLAB/Octave。
3. **未执行的其他候选**：[`p-didier/danse`](https://github.com/p-didier/danse) 因缺少代码许可仅登记 `index_only`；[`p-didier/tidanseplus_batch`](https://github.com/p-didier/tidanseplus_batch) 同提交中根 `LICENSE`（MIT）与 `README.md`（GPL-3.0-or-later）存在真实许可冲突，锁表如实保留冲突且未运行算法。

<a id="appendix-solver-contracts"></a>

<a id="appendix-b-reproduction"></a>

<a id="tac-contracts"></a>

### 5.3 附录 A 线性求解器与附录 B 研究任务及 TAC 静态契约

- **附录 A：[`pb_bss`](https://github.com/fgnt/pb_bss) `stable_solve` 与数值秩边界**。线性方程求解成功不等于满足物理目标或保留正确数据类型（参见 [E16-03](../../../../chapters/16_appendix-symbols-math.md#e16-03) 与 [E16-05](../../../../chapters/16_appendix-symbols-math.md#e16-05)）。原 `stable_solve` 在奇异矩阵回退分支中使用 `np.zeros_like(B)` 分配结果数组：当右端项 `B` 为整数单位阵时，浮点最小二乘解被静默截断为全零整数阵且无警告；当批次中混入单个奇异块时，实数 `B` 甚至会连带丢弃其余非奇异复数块的虚部（触发 `ComplexWarning`）。此外原助手要求方阵且拒绝 1D 右端向量，并且奇异协方差 $\operatorname{diag}(0,1)$ 的最小二乘方向 $[0,1]^\top$ 噪声功率为 1，并非最优 MVDR 零噪声权重 $[1,0]^\top$。另两项独立 `numpy.linalg.lstsq` 对照展示显式 `rcond` 改变数值秩且方阵返回空残差数组。
- **附录 B：前沿研究方向对齐与 TAC 静态 AST 核验**。选型或复现 [附录 B §17.3](../../../../chapters/17_appendix-guide.md#sec-17-3) 的前沿方向前，须先固定输出模态与资产前提，避免跨任务混排指标：

| 研究方向 | 输出模态与代表仓库 | 复现前必须固定的前提与边界 |
|---|---|---|
| CHiME-7/8/9 与 DiCoW | 分割/增强语音流（ECHI）或目标文字（DiCoW） | 固定前端、权重、分词与评分器；DiCoW `example.py`（v1）与 `app.py`（v2）模型卡与门控分割依赖须分别核对 |
| 目标说话人提取 | 单人波形（TEA-PSE 3.0、CIENet、SonicSieve、`wesep`） | 区分声纹注册、方向提示与物理外接声学结构；SonicSieve 依赖对齐微结构，不可迁移为纯软件效果 |
| 生成式增强与分离 | 条件扩散/流匹配波形（SGMSE+、StoRM、FlowSep、ArrayDPS/-Refine） | 固定采样分派入口（SGMSE+ 由 `self.sde.sampler_type` 分派，StoRM 按形参分派）、NFE、零峰值保护、参考麦定义与盲预算；FlowSep 无明确许可仅 `index_only`，ArrayDPS-Refine 仅论文索引 |
| 时频与几何无关框架 | 复谱增强（TF-GridNet）或变麦数会议链（Kamo 等、[`yluo42/TAC`](https://github.com/yluo42/TAC)） | 区分单阶段/两阶段与输入轴序；`audit_tac_contracts.py` 仅对 TAC 4 份纯文本（CC-BY-NC-SA-3.0-US）执行 10 项静态 AST 检查（0 次 Torch 调用），确认内部通道置换等变不自动推出外层 `FaSNet_TAC`（固定以通道 0 为参考）的任意重排不变性 |

## 6. 外部真实录音与原生 C/C++ 独立复现

以下实验连接公开真实录音或本地 C/C++ 源码编译，运行前请确认已具备对应本地工具链（CMake、`clang`/`gcc`）或外部隔离数据缓存：

| 复现对象 | 入口脚本与命令 | 关键实测边界与注意事项 |
|---|---|---|
| **DEMAND (R01)** 16 麦河流录音 | `.venv/bin/python codes/chapters/ch02/examples/prepare_real_recordings.py --check` | CC BY-SA 3.0；验证 16 通道与 2/16 麦零时延平均的交叉项贡献（高出对角预测 `+0.73 / +4.21 dB`），无语音真值，不计作 SNR 增益 |
| **LOCATA** 真实阵列与 **AMI** 会议切片 | `ch05/examples/locata_estimated_steering.py`；`ch15/examples/ami_meeting_comparison.py`、`run_ami_sot.py` | LOCATA 对比声学估计导向与光学真值导向；AMI 脚本离线评测共享短切片多说话人方案，须另行准备各自语料与模型权重 |
| **原生 C 音频工具库**（`libsoxr`、`libebur128`、`libsndfile`、`libsamplerate`、`STK DelayL`） | `.venv/bin/python codes/chapters/ch10/examples/run_industrial_interfaces.py --report ...`；`run_libsamplerate_sro.py`；`run_stk_delay_probe.py --report ...` | 在临时目录隔离编译标量单线程静态库：验证 48→16 kHz 分块重采样需显式统一 HQ 质量档与尾部排空（中途清状态仅得 `15566` 帧）；半幅响度下降 `6.0206 LU`、全静音为 `null`；PCM16 短读帧数 `3/3/1/0`；`DelayL` 逐块重置偏差 `0.1519` |
| **`libmysofa`** 双耳插值与响度 | `.venv/bin/python -m codes.chapters.ch01.examples.audit_libmysofa_interpolation --report ...`；`audit_libmysofa_loudness --report ...` | 隔离编译固定 C 源码，在 5 组人工结构上核对公共延迟与逐方向插值，不代表完整 SOFA 渲染 |
| **`pyroomacoustics==0.10.0`** 房间仿真 | `$PRA_VENV/bin/python codes/chapters/appendix_b/examples/room_srp_exercise.py --run --plot ... --audio-dir ... --results ...` | 离线只读验收用 `.venv/bin/python codes/chapters/appendix_b/examples/check_room_assets.py`；生成 6 位置 18 段合成白噪声 WAV 与 `ROOM_RESULTS.png`，含 81 抽头分数延迟约 40 点偏置 |
| **`ssspy` AuxIVA**、**SBL**、**SMP-PHAT**、**SpeexDSP/AEC3**、**`nara-wpe`** | `ch08/examples/reproduce_auxiva_reference.py`；`ch04/examples/reproduce_sbl_reference.py --output /path/to/out.json`；`reproduce_smpphat_reference.py` / `_portable_overlay.py`；`ch06/examples/aec_real_pair_experiment.py`、`aec3_offline_compare.py`；`ch07/examples/compare_wpe_reference.py` | 保留 SMP-PHAT 原版在 arm64 上负浮点转 `unsigned int` 的未定义行为失败（独立临时副本仅改两处有符号转换后与独立 DFT 误差 `<2e-4`）；SBL 低信噪比/错源数达上限保留未收敛；Speex/AEC3 真实配对仅报告总功率变化，无干净真值不作双讲 ERLE 或算法排名 |

**常用原生与隔离环境复跑示例：**

```bash
# 编译并核验 libsoxr / libebur128 / libsndfile 标量静态库接口
.venv/bin/python codes/chapters/ch10/examples/run_industrial_interfaces.py --report codes/chapters/ch10/reports/industrial_interfaces_current.json
# 在独立隔离环境核验房间仿真资产与第 5 章波束形成原接口
.venv/bin/python codes/chapters/appendix_b/examples/check_room_assets.py
$PRA_VENV/bin/python -m codes.chapters.ch05.examples.audit_upstream_beamformers --report codes/chapters/ch05/reports/upstream_beamformers_current.json
# 复跑 SBL 原作者参考实现（输出至仓库外普通路径）与 ssspy AuxIVA 对照
.venv/bin/python codes/chapters/ch04/examples/reproduce_sbl_reference.py --output tmp/sbl-rerun.json
.venv/bin/python -m codes.chapters.ch08.examples.reproduce_auxiva_reference
```

**实验日志模板与设备对比门槛。** 记录新复现实验时，未测字段统一显式填 `null`（不可填 `0` 混作测得零），并同时保留成功与失败条目：

```json
{
  "algorithm": "method and variant",
  "source_revision": "pinned Git revision in SOURCES.lock.json",
  "configuration": "path and content digest",
  "input": {"sample_rate_hz": null, "channels": null, "dataset_split": null},
  "environment": {"python": null, "dependencies": null, "hardware": null},
  "alignment": {"delay_samples": null, "reference_channel": null, "gain_rule": null},
  "random_seed": null,
  "evaluation": {"metric": null, "regions": null, "aggregation": null},
  "status": "not_run",
  "measurements": null
}
```

仅当两套候选共享完全相同的输入、评分窗与算法延迟口径时，才可进入横向性能对比；硬件验收须分开测量冷启动、稳态帧耗时、P99.9 与实测最大帧耗时、峰值内存及功耗状态——平均实时系数小于 1 仍可能出现连续帧超时。更多工业接口细则见 [工业部署与评测](03_industrial_deployment.md)。
