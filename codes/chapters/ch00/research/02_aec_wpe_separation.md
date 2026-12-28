# AEC、去混响与语音分离：算法、工业实现与源码研究

🌐 **简体中文** ｜ [English](../research_en/02_aec_wpe_separation.md)

本手册按教材章节顺序梳理**第 6 章声学回声消除（AEC）、第 7 章盲去混响（WPE）与第 8 章语音分离（BSS、GSS 与神经分离）**的核心开源实现、接口约定、实跑核验与静态缺陷边界。第 15 章条件目标提取（TSE）与多通道说话人日志已归入[数值核验陷阱与前沿专题手册](06_frontier_and_verification.md#ch15-tse)，本篇仅保留简洁跳转指针。

> **适用范围与复现提示**：文中以 `[已实跑核验]` 标注本地已执行的纯 NumPy 基线或隔离上游方法核验，以 `[源码静态核查]` 标注未导入深度学习框架、仅按固定提交源码与语法树核对的接口契约，以 `[原理与文献索引]` 标注无明确许可源码的学术线索。轴序须显式核对：本仓库通用复谱为 `(通道, 频点, 帧)`，教学 WPE 与掩码 SCM 为 `(频点, 通道, 帧)`，ESPnet `DNN_WPE` 为 `(批, 帧, 通道, 频点)`，`pyroomacoustics` 盲分离为 `(帧, 频点, 通道)`。全部上游固定提交、核实日期与独立许可条款见 [SOURCES.lock.json](../SOURCES.lock.json)、[SOURCE_STATUS.json](../SOURCE_STATUS.json) 与 [THIRD_PARTY.md](../THIRD_PARTY.md)。

| 任务 | 必需输入 | 必须保留的状态或条件 | 最小验收对象 |
|---|---|---|---|
| AEC | 同步麦克风与播放参考 | 参考缓冲、滤波器、延迟、自适应步长控制 | 远端单讲回声、双讲近端保护、路径突变 |
| WPE | 保留复相位的单/多通道 STFT | 延迟历史、预测抽头、时变功率与加权统计 | 晚期拖尾衰减、早期目标损伤、启动与静音 |
| 盲分离（BSS） | 多通道观测及声明源数 | 解混矩阵或源 SCM、回投影尺度、跨频排列 | 分离度、尺度恢复、局部最优、病态输入 |
| 导引分离（GSS） | 多通道录音与说话人活动标注 | 活动掩码、空间聚类后验、SCM、参考麦 | 活动错漏敏感性、上下文裁剪、跨频一致性 |
| 神经分离与 TSE | 混合音频，必要时附条件线索 | 模型权重、归一化、时序缓存、输出槽位 | 域外输入、全静音除零、目标误抑制、因果性 |
| 连续分离（CSS） | 长录音与重叠分块方案 | 重叠窗、跨块排列与极性/增益拼接、流数 | 换人、长静音、跨槽重复泄漏、长时内存 |

---

<a id="aec"></a>

## 1. 声学回声消除（第 6 章 · AEC 源码与契约）

对应[第 6 章](../../../../chapters/06_aec.md)。AEC 利用已知播放参考估计并减去声学回声，工程验收须严格区分**线性抵消残差**与**残余回声抑制（RES/NLP）最终输出**，避免把后级压制误判为线性路径已收敛。

### 1.1 时域 NLMS、PBFDAF 与多抽头频域自适应（对应 §6.1～§6.2）

`[已实跑核验]` 时域 NLMS 与泄漏 NLMS 的教学推导和可运行入口位于 [§6.1.2](../../../../chapters/06_aec.md#sec-6-1-2) 与 [`aec.py`](../../ch06/core/aec.py) 的 `nlms()`。阅读实现时按“参考延迟向量 $\to$ 回声估计 $\to$ 先验误差 $\to$ 能量归一分母 $\to$ 冻结门控 $\to$ 权重更新”顺序追踪。

已执行的 [E06-11](../../../../chapters/06_aec.md#e06-11) 将“统计期望偏差”与“有限样本在线漂移”分开：在参考与近端严格正交的四点序列上，批量最小二乘真值为 $0.8$，但从真值出发的四次在线 NLMS 更新末值仍漂移至 $0.89375$；若近端与参考呈 $0.25$ 倍相关，批量解本身移至 $1.05$。单次有限样本轨迹末值不能直接归结为算法期望有偏。

分区块频域自适应滤波（PBFDAF/MDF）见 [§6.2.1](../../../../chapters/06_aec.md#sec-6-2-1) 与 [§6.2.2](../../../../chapters/06_aec.md#sec-6-2-2)（式 (6-4)～(6-5)）。对照文献与代码前，须先确认“频域多抽头 NLMS”指代哪一种抽头域：

1. **逐样本时域 NLMS**：$L$ 个抽头为样本级延迟。
2. **分区重叠保存 PBFDAF**：固定 DFT 频点持有 $P$ 个参考块历史，联合表示精确 $L$ 点线性 FIR。只有当块长、有效区误差、功率分母、步长、时域投影与冻结调度全部一致时，才与式 (6-5) 逐分量等价；历史来源见 [Páez Borrallo & García Otero (1992)](https://doi.org/10.1016/0165-1684%2892%2990077-A) 与 [Soo & Pang (1990)](https://doi.org/10.1109/29.103078)。
3. **加窗 STFT 同频跨帧滤波**：即使分析与合成窗满足完美重建，样本级 FIR 路径仍诱发跨频带混叠项，原始推导见 [Avargel & Cohen (2007, §II 式 (7)～(11))](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/TASL_May2007.pdf)。

记 $2N$ 点 DFT 矩阵为 $\mathbf F$、后半有效块选择矩阵为 $\mathbf S$，重叠保存误差谱须写为 $\vec E = \mathbf F\mathbf S^\top(\vec d - \mathbf S\mathbf F^{-1}\vec Q)$，而非未经截断的 $\vec D - \vec Q$。[Shynk (1992, §IV 图 5 与式 (30))](https://course.ece.cmu.edu/~ece792/handouts/Shynk92.pdf) 明确区分“有效区输出截取”与“梯度时域投影约束”。

无梯度约束仍是可研究的合法变体，而丢弃有效区截取会直接破坏线性卷积。式 (6-5) 按逐频标量总功率 $\sum_p |X_p|^2 + \delta$ 归一化，随后投影又重新耦合频点，因此并不等同于精确时域 NLMS 或完整 $P\times P$ 块 RLS（[Schneider & Kellermann 2016, §§3～4](https://doi.org/10.1186/s13634-015-0302-2)）。

教学实现 [`aec_partitioned.py`](../../ch06/core/aec_partitioned.py) 与两块手算演示 [`aec_partitioned_demo.py`](../../ch06/aec_partitioned_demo.py) 已核对 $N=P=2$ 边界：第 1 块第一分区候选权重的非法第 3 个时域抽头为 $1/3$，经投影归零，第二分区合法首抽头保留 $1/3$。

用白噪声或纯音分别训练后冻结评估同一宽带留出集，纯音训练残差虽小而留出误差大，表明“消掉窄带训练信号”不等于辨识宽带路径。正文算例 6-2 的 `224 / 736` 次每样本仅计核心变换与复乘，未含每块重算 $|X|^2$ 的至少 `+32` 次及 Python 诊断 IFFT。

### 1.2 进阶线性路线：子带、IPNLMS、APA、RLS 与 FDKF/PBFDKF（对应 §6.6）

`[已实跑核验]` 本节对应重排后的 [§6.6](../../../../chapters/06_aec.md#sec-6-6)，梳理五类经典进阶线性路线的纯 NumPy 核与锁定上游入口。

- **子带 AEC 与 IPNLMS**：对应 [§6.6.1](../../../../chapters/06_aec.md#sec-6-6-1)、[§6.6.2](../../../../chapters/06_aec.md#sec-6-6-2) 与 Layer 2 深度手册[《声学回声消除进阶》](../../../../deep-dives/aec-advanced-filters.md)（式 (A-3)～(A-6)）。[`aec_ipnlms.py`](../../ch06/core/aec_ipnlms.py) 在 $\kappa=-1$ 且 NLMS 正则取 $L\delta$ 时与 NLMS 逐步对齐；零初值叠加 $\kappa=1$ 时比例份额全零，形成可复算的停滞边界。[`aec_subband.py`](../../ch06/core/aec_subband.py) 与 [`aec_crossband_demo.py`](../../ch06/aec_crossband_demo.py) 依次核验两带 Haar 精确交叉矩阵、对角同带 NLMS 与全交叉四路 NLMS；经典对照包括 [Gilloire & Vetterli (1992)](https://doi.org/10.1109/78.149989) 临界采样交叉项、[Lee & Gan (2004)](https://doi.org/10.1109/LSP.2004.833445) 全带更新 NSAF 及 `pyroomacoustics` [`adaptive/subband_lms.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/adaptive/subband_lms.py)。图 32 与 4 份子带结构音频属已知路径代数对照，与 7 份短路径线性残差 WAV 一起归档于[练习音频手册 §9.1](05_exercises_and_audio.md#sec-9-1)。

<a id="apa-original-audit"></a>

- **仿射投影 APA**：对应 [§6.6.3](../../../../chapters/06_aec.md#sec-6-6-3) 与[《声学回声消除进阶》](../../../../deep-dives/aec-advanced-filters.md)（式 (A-7)～(A-8)）。[Ozeki & Umeda (1984)](https://doi.org/10.1002/ecja.4400670503) 用最近 $P$ 拍因果回归向量构造 $P\times P$ 格拉姆系统改善有色语音收敛。`pyroomacoustics` v0.10.0 不含 APA，锁定 Apache-2.0 [`pyaec` `apa.py`](https://github.com/ewan-xu/pyaec/blob/5b9c02c57075d790b7df8652884618189d49bbc4/time_domain_adaptive_filters/apa.py) 硬编码 $0.01\mathbf I$ 加载且每次调用清零缓冲。由 [`audit_upstream_apa.py`](../../ch06/examples/audit_upstream_apa.py) 直接完整加载原文件核验（[当前报告](../../ch06/reports/upstream_apa_current.json)）：

| 固定确定输入（步长 $\mu=1$） | 上游 `apa()` 实际返回先验残差 | 检验的接口边界 |
|---|---|---|
| 6 点零参考、观测 $1\text{～}6$，$N=P=2$ | $[1, 2, 3, 4]$ | 循环上界 `len - N` 静默截断末尾 2 点 |
| $x=[1,2,3,4,5], d=2x$，$N=P=1$ | $[2, 4/101, 6/(101\times 401), 8/(101\times 401\times 901)]$ | 退化为硬编码 $0.01$ 正则的标量 NLMS |
| $x=[1,1,0,0,0], d=[1,3,2,0,0]$，$N=P=2$ | $[1, 203/101, 40502/1040401]$ | 双过去观测共享旧权重并截断末尾 2 点 |
| 5 点复数 $x=\mathrm{j}, d=1$，$N=P=1$ | $[1, 1, 1, 1]$，触发 `ComplexWarning` | 实数 `np.zeros` 缓冲静默丢弃虚部 |

- **时域 RLS**：对应 [§6.6.4](../../../../chapters/06_aec.md#sec-6-6-4) 与[《声学回声消除进阶》](../../../../deep-dives/aec-advanced-filters.md)（式 (A-9)）。有限初值 $\mathbf P_{-1}=\delta^{-1}\mathbf I$ 须与目标函数中的惩罚项 $\lambda^{n+1}\delta\|\vec w-\vec w_{-1}\|_2^2$ 配套，才在前几拍与批量加权最小二乘一致；教学实现见 [`aec_rls.py`](../../ch06/core/aec_rls.py)、[`aec_rls_demo.py`](../../ch06/aec_rls_demo.py) 与 [`aec_rls_kalman_comparison.py`](../../ch06/aec_rls_kalman_comparison.py)。标准 $L$ 抽头递推代数主项为 $O(L^2)$，教学代码每拍另做 Cholesky 正定检查（$O(L^3)$），其 Python 耗时不代表优化 C 实现。结构化快速 RLS 路线如 [Cioffi & Kailath (1984)](https://doi.org/10.1109/TASSP.1984.1164334) 与 [Slock & Maouche (1994)](https://doi.org/10.1016/0165-1684%2894%2990018-3) 另有专属稳定条件；注意 [MathWorks `dsp.RLSFilter`](https://www.mathworks.com/help/dsp/ref/dsp.rlsfilter-system-object.html) 提供平方根与 QR 选项，而其 [AEC 示例](https://www.mathworks.com/help/audio/ug/acoustic-echo-cancellation-aec.html) 实际使用 FDAF。

- **卡尔曼滤波与 FDKF/PBFDKF**：对应 [§6.6.5](../../../../chapters/06_aec.md#sec-6-6-5) 与[《声学回声消除进阶》](../../../../deep-dives/aec-advanced-filters.md)（式 (A-10)～(A-14)）。状态空间模型以过程协方差 $\mathbf Q$ 刻画路径漂移、以观测方差 $\Psi$ 刻画近端语音与底噪，仅当特设 $\mathbf A=\mathbf I, \Psi=1, \mathbf Q_n=(\lambda^{-1}-1)\mathbf P_{n-1}$ 时与遗忘 RLS 增益同式。单复频点演示 [`aec_kalman_scalar_demo.py`](../../ch06/aec_kalman_scalar_demo.py) 复算 $K=3/7$、后验 $22/35$、方差 $3/35$；当 $\Psi$ 由 $0.4$ 升至 $4$ 时增益降至 $3/16$，$X=\mathrm{j}$ 时 $K=-\mathrm{j}/2$。两抽头实矩阵 Joseph 演示 [`aec_kalman_matrix_demo.py`](../../ch06/aec_kalman_matrix_demo.py) 在 $\mathbf P^-=\operatorname{diag}(1,4), \vec x=[1,1]^\top, \Psi=1$ 下核得 $\vec K=[1/6,2/3]^\top$ 与非对角项 $-2/3$，强行对角化会将第 2 步创新方差由 $9/2$ 误算为 $19/6$。

频域状态空间近似源于 [Enzner & Vary (2006, §§2～4)](https://doi.org/10.1016/j.sigpro.2005.09.013)（[作者说明](https://homepages.ruhr-uni-bochum.de/gerald.enzner/StateSpaceFDAF.html)），分区化扩展与多参考块对角划分（`VD-PBFDKF` 对比 `SD-PBFDKF`）分别见 [Kuech, Mabande & Enzner (ICASSP 2014)](https://doi.org/10.1109/ICASSP.2014.6853806) 与 [Zhu 等 (Interspeech 2021)](https://www.isca-archive.org/interspeech_2021/zhu21d_interspeech.pdf)。

工业参考中，[Wang 等 (AEC Challenge 2021)](https://arxiv.org/pdf/2102.08551) 的 `GCC-PHAT -> 5-tap wRLS -> Deep-FSMN`（`0.61 ms/帧` 含 `0.42 ms` 后滤与 1 帧前瞻）以及商业文档 [DSP Concepts `SbKalmanAEC4RefV1`](https://documentation.dspconcepts.com/awe-designer/8.D.2.7/sbkalmanaec4refv1)（默认开启残余抑制）均属系统级证据，不含可再分发核心源码。可读上游入口汇总如下：

| 锁定上游入口与许可 | 实际实现内容 | 已核实的缺口与边界 |
|---|---|---|
| [`pyroomacoustics` `adaptive/rls.py`](https://github.com/LCAV/pyroomacoustics/blob/0dd39f2614b7fc44b2cc63dbe7d60f4641068890/pyroomacoustics/adaptive/rls.py)（MIT） | 通用实数 `RLS` 与 `BlockRLS` | `BlockRLS` 仅在块末更新；无延迟搜索、DTD 与 RES |
| [`pyaec` `rls.py`](https://github.com/ewan-xu/pyaec/blob/5b9c02c57075d790b7df8652884618189d49bbc4/time_domain_adaptive_filters/rls.py)（Apache-2.0） | 时域 RLS/Kalman 及频域 FDKF/PFDKF 教学脚本 | `rls()`/`kalman()` 漏掉末尾 $N$ 点；`fdkf()`/`PFDKF()` 因 `np.complex` 报错 |
| [`MetaAF` `optimizer_rls.py`](https://github.com/adobe-research/MetaAF/blob/56c4665bdc51c2e0595a7c0cd9b1266408adceff/metaaf/optimizer_rls.py)（UIUC/NCSA + `zoo/` Adobe 非商用研究） | JAX 复数频域每频点矩阵 RLS 与 `zoo/aec/` 基线 | 未安装 JAX/Haiku 运行；`zoo/` 与权重受非商用研究许可约束 |
| [`echocatzh/PFDKF` `pfdkf.py`](https://github.com/echocatzh/PFDKF/blob/7c8c86b5691966c330015d8e0960db0733b4844f/pfdkf.py)（MIT） | 第三方独立分区频域卡尔曼演示 | 默认 `res=True` 叠加残余后滤，第二返回值在零权重时仍非零（见 §5.1） |
| [`Subband_Kalman_AEC`](https://github.com/changxuding/Subband_Kalman_AEC/tree/f0c4f7030769d94dea2da3c814837448f171d422)（MIT） | MATLAB 子带卡尔曼、平方根与信息滤波形式 | 缺示例音频与 `.mat`，需 MATLAB 运行，默认可含后滤 |
| [`nay0648/bssaec2020`](https://github.com/nay0648/bssaec2020/tree/a3f52249ee61f19e2369823f65c6c31392dcf042/SimulatedExperiment)（无明确许可，`index_only`） | Aux-ICA / 加权 RLS 的 MATLAB 仿真脚本 | 逐样本直接求逆，并非 $O(L^2)$ 递推或 C++ 工程实现 |

### 1.3 工业引擎契约：WebRTC AEC3、SpeexDSP AUMDF、SOF 与 XMOS（对应 §6.4、§6.7～§6.8）

`[源码静态核查]` `[已实跑核验]` 双讲保护与工业闭环见 [§6.4.1](../../../../chapters/06_aec.md#sec-6-4-1)、[§6.7.2](../../../../chapters/06_aec.md#sec-6-7-2) 与 [§6.8.2](../../../../chapters/06_aec.md#sec-6-8-2)。

**双讲检测与历史回声尾声。** 教学脚本 [`double_talk.py`](../../ch06/core/double_talk.py) 与 [`aec_dtd_demo.py`](../../ch06/aec_dtd_demo.py) 在 16 kHz、160 点帧的四状态合成对照中，启用冻结门控将双讲段已知回声残差 RMS 由 `0.1492` 降至 `0.0812`；但在仅有远端播放、路径由 $[0.6, 0.25]$ 突变为 $[0.1, 0.75]$ 的反例中，全部 `20/20` 帧被误判为双讲而停滞。

此外，当前参考帧静音不等于历史回声消失。锁定 WebRTC [`residual_echo_estimator.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/residual_echo_estimator.cc#307) 与 [`reverb_model.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/reverb_model.cc) 在正衰减系数下持续递推旧参考功率，说明不能仅凭当前帧能量门控断言近端单讲。

**WebRTC AEC3 模块流与 APM 边界。** 建议按数据流顺序阅读 [`modules/audio_processing/aec3/`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/)：从 `echo_canceller3.cc` 经 `block_processor.cc`、`render_delay_buffer.cc` 与 `render_delay_controller.cc` 进入 `echo_path_delay_estimator.cc`（降采样匹配滤波）。

随后流经 `subtractor.cc`（同对齐滞后下的 `refined`/`coarse` 双滤波器）、`residual_echo_estimator.cc`、`suppression_gain.cc` 与 `comfort_noise_generator.cc`。

应用层通过 [`api/audio/audio_processing.h`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/api/audio/audio_processing.h#509) 逐 10 ms 帧调用 `ProcessReverseStream()` $\to$ `set_stream_delay_ms()` $\to$ `ProcessStream()`。阅读锁定源码需把握四项关键契约：

1. **采样率与内部块分层**：`int16` 交织接口仅支持 8、16、32、48 kHz 且收放速率与布局须一致；浮点分列接口支持较宽采样率（如 44.1 kHz）。[`echo_canceller3_config.h`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/api/audio/echo_canceller3_config.h) 默认 `refined`/`coarse` 长度为 13 个 64 点子带块（16 kHz 下 832 点，约 52 ms 线性尾长），与 [`audio_processing_impl.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/audio_processing_impl.cc) 中 `set_stream_delay_ms()` 的 `[0, 500]` ms 截断上限分属不同层级。
2. **播放音量通知不是样本补偿**：`CreatePlayoutVolumeChange()` 传入整数通知并在捕获侧置位 `gain_change`，但 [`refined_filter_update_gain.cc` 第 52 行](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/refined_filter_update_gain.cc#52) 的处理分支仍为空 `TODO`，仅在 [`aec_state.cc` 第 157 行](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/aec_state.cc#157) 重置 ERLE 状态，并未按已知时变增益重标定参考波形。
3. **线性段公开取点**：配置 `export_linear_aec_output = true` 后调用 `GetLinearAecOutput()` 可取得 16 kHz、10 ms 线性抵消输出（通道数由 `num_proc_channels()` 决定），应与 `ProcessStream()` 最终输出分开归档并对齐采样区间。
4. **缓冲异常与时钟漂移**：[`block_processor.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/aec3/block_processor.cc) 在首帧参考到达前跳过采集处理，欠载或溢出时重置延迟控制器；`HasClockdrift()` 仅传递状态标志，不会自动对双设备 PCM 做异步重采样（ASRC）。

**SpeexDSP AUMDF 接口边界。** 锁定 [`libspeexdsp/mdf.c`](https://gitlab.xiph.org/xiph/speexdsp/-/blob/8e29a256ef0235ebbe7fcb8417b5ac7731eb8307/libspeexdsp/mdf.c) 采用交替约束 MDF（AUMDF）：分区数 $M>1$ 时每块投影首分区与一个轮转分区（投影变换占比 $2/M$，其余分区仍做梯度更新），并用连续泄漏学习率替代二值 DTD（[Valin 2007](https://people.xiph.org/~jm/papers/valin_taslp2006.pdf)）。初始化将采样率默认置为 `8000` Hz，16 kHz 下须显式调用 `SPEEX_ECHO_SET_SAMPLING_RATE` 并读回验证；请求长度 4096 点按 160 点帧向上取整为 26 分区（4160 抽头）；内部含 DC 陷波与预/去加重，故全零参考也不等于恒等旁路。

异步接口 [`speex_echo_playback/capture()`](https://gitlab.xiph.org/xiph/speexdsp/-/blob/8e29a256ef0235ebbe7fcb8417b5ac7731eb8307/libspeexdsp/mdf.c#L687-733) 每次只搬运单通道 `frame_size` 样本，多通道须由上层维护交织参考队列并调用同步 `speex_echo_cancellation()`。多参考初始化 `speex_echo_state_init_mc` 须核对 `nb_mic` 与 `nb_speakers` 顺序，相关立体声参考存在 [§6.7.2](../../../../chapters/06_aec.md#sec-6-7-2) 与 [E06-13](../../../../chapters/06_aec.md#e06-13) 的路径不可辨识性。残余抑制须另通过 `SPEEX_PREPROCESS_SET_ECHO_STATE` 绑定 [`preprocess.c`](https://gitlab.xiph.org/xiph/speexdsp/-/blob/8e29a256ef0235ebbe7fcb8417b5ac7731eb8307/libspeexdsp/preprocess.c)（[手册 §6.2](https://www.speex.org/docs/manual/speex-manual/node7.html)）；另注意 [`xiph/rnnoise`](https://github.com/xiph/rnnoise) 为单输入降噪，不含播放参考。

**SOF 与 XMOS 嵌入式边界。** SOF `src/audio/google/`（BSD-3-Clause，详见[工业部署手册](03_industrial_deployment.md)）只是接入包装层，`Kconfig` 默认 48 kHz、200 KB 内存与 44 ms 标称延迟，其 `google_rtc_audio_processing_mock.c` 仅把麦克风与参考相加检验通道连通性，真实构建须另链外部库。XMOS [`lib_voice`](https://github.com/xmos/lib_voice/tree/c9f1a9bf95cd88c7950adf4bf631c217f900ad25)（XMOS 专用许可，`aec_defines.h`）定义 240 点帧推进、512 点窗、257 实频点与 10 主 / 5 影子分区，未在 XCORE 硬件运行。

| 实现 | 输入与持续状态 | 延迟、双讲与残余处理契约 |
|---|---|---|
| 本书 `NLMSState` | 等长 1D 浮点数组；保留参考延迟线与抽头；调用者传入 `freeze` | 无内部延迟搜索、DTD、RES 或重采样；用作真值冻结算术基线 |
| WebRTC AEC3（经 APM） | 约 10 ms 收放帧；跨帧保留 APM、参考队列及双滤波器状态 | 上层报告流延迟，内部匹配滤波对齐；开启标志后可导出 16 kHz 线性段 |
| SpeexDSP AUMDF | `spx_int16_t` 收放帧（头文件建议 10～20 ms 帧、100～500 ms 尾长） | 同步接口无额外播放缓冲，异步辅助仅支持单通道；连续学习率；RES 须另绑预处理器 |

| 故障征兆 | 首先检查的遥测信号 | 区分实验与优先修复层 |
|---|---|---|
| 启动伊始即有大量回声 | 先参考后采集次序、`set_stream_delay_ms` 警告与读回值、线性段输出 | 对宽带参考施加已知时移；先修参考取点、时间戳或尾长，不先调 RES |
| 长时运行后逐步恶化 | 分窗互相关滞后轨迹、硬件时间戳、队列水位与丢帧事件 | 恒定偏置查尾长；线性斜率属时钟偏移须加 ASRC；阶跃跳变查丢帧或切设备 |
| 最终输出安静而线性段仍有回声 | 同区间对齐的 `GetLinearAecOutput()` 与 `ProcessStream()`、近端辅音截断 | 后级 RES 正在掩盖线性失配；先排查参考线性度、延迟与双讲冻结 |

### 1.4 同输入对比、真实配对录音实验与未测硬件边界（对应 §6.9～§6.10）

`[已实跑核验]` 练习 [E06-04～E06-06](../../../../chapters/06_aec.md#sec-6-10)（[`exercises_enhancement.py`](../cross_chapter/exercises_enhancement.py)）先建立三项代数基线：反相副本相减使回声能量增至四倍（$+6\ \mathrm{dB}$）；背景噪声保留会封顶输入/输出总功率比；500 Hz 纯音经三次非线性产生线性 FIR 无法表示的 1500 Hz 谐波。

**同输入合成真值 PCM 对照。** [`aec_same_input_truth.py`](../../ch06/examples/aec_same_input_truth.py) 采用 16 kHz、6 s 无噪合成激励，种子固定为 `20260924`，路径取五抽头 $[0.70, 0, -0.25, 0, 0.12]$，并在 `[3, 4)` s 于 PCM16 域精确叠加已知近端。

远端单讲评分 `[2, 3)` s，双讲注入按 [§6.9.1 式 (6-16)](../../../../chapters/06_aec.md#sec-6-9-1) 计算输出增量 $\Delta$、投影增益 $g_\Delta$ 与相对误差 $E_\Delta$。下表针对固定历史构建并按独立脉冲测得的固定输出延迟对齐（未对齐时 AEC3 线性段 $g_\Delta$ 跌至 `0.199`）；自定义构建须通过 `--build-manifest` 清单独立记录摘要，不直接沿用下表数值：

| 输出取点 | 脉冲测得固定输出延迟（样本） | 对齐后回声输入／总输出功率比（dB） | 注入增量增益 $g_\Delta$ | 增量误差 $E_\Delta$ |
|---|---:|---:|---:|---:|
| 教学 NLMS 线性残差（真值冻结） | 0 | 79.27 | 1.000 | $\approx 0$ |
| SpeexDSP 同步核心输出 | 0 | 37.12 | 0.982 | 0.027 |
| WebRTC AEC3 导出线性段 | 64 | 60.58 | 0.964 | 0.241 |
| WebRTC AEC3 最终输出 | 128 | 30.63 | 0.193 | 0.763 |

**真实配对录音离线接口实测。** 从 [Microsoft AEC Challenge 固定数据说明](https://github.com/microsoft/AEC-Challenge/blob/6c633d0a9d2a143a0e364899b91b06f127315b18/datasets/README.md)（数据许可与代码 MIT 分列，仅存本地忽略缓存）选取远端单讲与双讲两对 16 kHz 真实录音，以 3 s 为适应期，统一计算评分区总数字功率变化 $10\log_{10}(\sum d[n]^2 / \sum e[n]^2)$。

真实录音缺少干净回声与近端真值，因此该比值**不是干净回声 ERLE**，不同处理取点亦不作横向排名。各路复现脚本依次为 [`aec_real_pair_experiment.py`](../../ch06/examples/aec_real_pair_experiment.py)、[`aec_doubletalk_experiment.py`](../../ch06/aec_doubletalk_experiment.py)、[`aec_pbfdaf_real_pair_compare.py`](../../ch06/examples/aec_pbfdaf_real_pair_compare.py)、[`aec3_offline_compare.py`](../../ch06/examples/aec3_offline_compare.py) 与 [`aec_controlled_doubletalk.py`](../../ch06/aec_controlled_doubletalk.py)：

| 实现与取点 | 远端单讲 `[3, 11.77)` s | 双讲 `[3, 8)` s | 关键对照与解释边界 |
|---|---:|---:|---|
| SpeexDSP 同步核心（160 点帧，4096 点请求） | `+5.57` dB | `+2.234` dB | 全零参考仍达 `+3.95` / `+2.204` dB（受 DC 陷波与预/去加重影响）；晚 1 s 参考跌至 `-0.23` / `+2.200` dB |
| WebRTC `audioproc_f` 线性段（`rc` 顺序） | `+7.685` dB | `+3.384` dB | 须用 `--custom_call_order_file` 设 `rc` 覆盖 [`wav_based_simulator.cc`](https://webrtc.googlesource.com/src/+/0467d2b91cc20b9b001c2bbb73d43ea6b2491f3e/modules/audio_processing/test/wav_based_simulator.cc) 默认 `cr` |
| WebRTC `audioproc_f` 最终输出（含后处理） | `+15.731` dB | `+3.851` dB | 含非线性抑制，不能与纯线性核心输出排统一名次 |
| 无控制教学 PBFDAF（26 分区，无 DTD/延迟） | `-6.700` dB | `-6.363` dB | 沿用合成超参且无冻结控制导致真实音频发散；晚 1 s 对照达 `-18.017` dB 并溢出 PCM16 |

在受控近端注入检查中（[`aec_controlled_doubletalk.py`](../../ch06/aec_controlled_doubletalk.py)），合成构造算例下真值冻结 NLMS 得 $g_\Delta=1.000, E_\Delta=0$，持续更新 NLMS 退化至 $g_\Delta=0.936, E_\Delta=0.322$；半合成叠加上 Speex 正确参考得 $g_\Delta=0.922, E_\Delta=0.140$，全零参考得 $g_\Delta=0.923, E_\Delta=0.128$，且 `[8, 11)` s 恢复段仍留存 `111.04` 计数输出差，印证先前注入会持续影响自适应器与预处理状态。

**真实硬件链路未测边界。** 本机 macOS CoreAudio 设备枚举及一次短时内置单麦采集探测仅确认无外部回环端点或经验证的声学回声路径。因此，真实硬件链路上的 AEC 性能仍属未测项，不应与合成留出实验结果混为一谈。

### 1.5 学习型混合 AEC、联合 AEC/NR 与近年候选（对应 §6.3、§6.5.2）

`[源码静态核查]` `[原理与文献索引]` 按 [Seidel 等 (*IEEE SPM* 2024)](https://doi.org/10.1109/MSP.2024.3449557)（[作者版 §III 表 I](https://arxiv.org/html/2501.16367v1#S3)）的分类，神经 AEC 需按“网络究竟替换自适应闭环中的哪一环”来读码与设计消融：

| 方法与来源 | 相对线性基线的核心改动 | 输出取点与结构前提 | 源码与许可状态 |
|---|---|---|---|
| [DTLN-aec](https://github.com/breizhn/DTLN-aec/tree/9d24e128b4f409db18227b8babb343016625921f)（ICASSP 2021） | 两阶段网络（STFT 幅度掩码 + 学习时域基），无显式线性 FIR | 最终输出；16 kHz 单声道，512/128 OLA，文件级重置循环状态 | MIT 代码已核（正向单侧限幅缺陷见 §5.1）；TFLite 权重另核 |
| [NKF-AEC](https://github.com/fjiang9/NKF-AEC/tree/8ac58fb8fb9ced48579f9aa310745c54f98d7e1f)（2022） | 复数 RNN 预测多抽头卡尔曼增益，保留线性频域递推 | 线性抵消残差；16 kHz，要求预先补偿大延迟 | 仓库无明确许可，`index_only`；区别于 ASRU 2023 `NeuralKalman` |
| [NeuralKalman](https://doi.org/10.1109/ASRU57964.2023.10389780) / [Deep Adaptive AEC](https://minjekim.com/wp-content/uploads/icassp2022_hzhang.pdf) / [DeepVQE](https://www.isca-archive.org/interspeech_2023/ristea23_interspeech.html) | 分别学习参考非线性与状态转移、参考特征与增益、联合对齐回声降噪 | 前两者输出线性残差（综述比较版），DeepVQE 输出联合后处理语音 | 未确认许可明确的官方完整发布；综述复现不代原作者软件 |
| [MetaAF](https://github.com/adobe-research/MetaAF/tree/56c4665bdc51c2e0595a7c0cd9b1266408adceff)（2022） | 以 GRU/FGRU 元学习复频域自适应优化器（`zoo/aec/`） | 线性滤波更新轨迹；需与同结构 NLMS/Kalman/RLS 基线同条件比较 | 核心 UIUC/NCSA，`zoo/` 为 Adobe 非商用研究许可；未执行 JAX |
| [Haubner CTF-AEC](https://github.com/ThomasHaubner/e2e_dnn_ad_control_for_lin_aec/tree/7a003133d742698de7acba9510d9586d7d57a584)（TASLP 2024） | 网络预测频率选择性步长与误差归一掩码，保留线性 CTF 路径 | 线性残差；`center_stft=True` 且每批重置参数，非零前视流式 | BSD-4-Clause 源码已取得，不含预训练权重 |
| [Integrated_AEC_NR](https://github.com/Arnout-Roebben/Integrated_AEC_NR/tree/23c6b567c7863a8ee9bafd38bad0d3ff2f25e185)（TASLPRO 2025） | 多麦多扬声器下对比 MWF、AEC$\to$NR 与 NR$\to$AEC 顺序 | MATLAB `process.m` 直接用干净语音/回声生成理想活动判决 | MIT 源码已取得（示例 `Audio/sig.mat` 许可另核），未执行 |

下表梳理原论文实证与 2024～2026 年近年研究候选，仅作架构与消融选型索引（不作跨条件排名）：

| 候选与一手出处 | 针对的失效问题与关键改动 | 适用边界与当前状态 |
|---|---|---|
| [PercepNet AEC (Valin 等 2021)](https://arxiv.org/pdf/2102.05245) | 150 ms Speex AUMDF 后接 32 ERB 增益与梳状滤波；后级送入未对齐参考 $f(n)$ | 含 2 帧前瞻（40 ms 算法延迟）；无公开完整系统源码 |
| [DVSS (Ivry 等 2022)](https://israelcohen.com/wp-content/uploads/2022/04/Deep_Adaptation_Control_for_Acoustic_Echo_Cancellation.pdf) | 每 8 ms 预测连续 NLMS 步长（过去 96 ms 上下文），加速路径跳变重收敛 | 基线为无 DTD 常步长 NLMS；训练配方未在本地复现 |
| 非线性路径（[Stenger & Rabenstein 1999](https://www.eurasip.org/Proceedings/Ext/NSIP99/Nsip99/papers/146.pdf)；[Nollett & Jones 1997](https://www.iwaenc.org/proceedings/1997/nsip97/pdf/author/ns970521.pdf)；[Shah 等 2015](https://doi.org/10.1109/TASLP.2015.2425955)） | 区分无记忆削波、对称二阶 Volterra 与 LNL 级联；另可引入扬声器电信号参考 | [`pyaec/volterra.py`](https://github.com/ewan-xu/pyaec/blob/5b9c02c57075d790b7df8652884618189d49bbc4/nonlinear_adaptive_filters/volterra.py) 为因子化二阶级联且截尾；Shah 2015 仅留路线索引 |
| [Align-ULCNet (EUSIPCO 2025)](https://eusipco2025.org/wp-content/uploads/pdfs/0000406.pdf) / [LMPAN (Interspeech 2026)](https://arxiv.org/html/2607.02062v1) | 对线性残差与播放参考做双编码软对齐，缓解残余回声与延迟失配 | 均未核到许可明确的官方 AEC 权重；LMPAN 窗口与最大滞后文字口径须另核 |
| [E2E-AEC (ICASSP 2026)](https://arxiv.org/html/2601.16774v1) / [MSA-EchoLite (2026)](https://arxiv.org/html/2608.03650v1) | 分别为阶段式单向 GRU 端到端模型（GCC-PHAT 伪标签）与 Bark 压缩后滤 | 缺完整官方权重与配置；单模块参数量少不能直接推出整链低延迟 |
| [立体声路径先验 (Wang 等 Interspeech 2025)](https://www.isca-archive.org/interspeech_2025/wang25o_interspeech.pdf) / [DiffVQE (Interspeech 2026)](https://arxiv.org/pdf/2605.08189v2) | 分别利用预校准设备路径改善相关立体声重收敛，以及单步分数修正判别估计 | 前者依赖固定几何先验（联系 E06-13）；后者含双向 GRU 与离线 GCC-PHAT，属非因果 |

评测标准方面，[ITU-T P.862 (PESQ)](https://www.itu.int/rec/T-REC-P.862/en) 官方已标为删除，[ITU-T P.863 (POLQA)](https://www.itu.int/rec/T-REC-P.863/en) 仍在有效期内（商业许可）；[`ifnspaml/EC-Evaluation-Toolbox`](https://github.com/ifnspaml/EC-Evaluation-Toolbox/tree/aec8873325ed8e4d93eadc53e5c0af84be4db4fd) 无明确许可文件，保留为 `index_only`。

---

<a id="wpe"></a>

## 2. 盲去混响（第 7 章 · WPE 与多通道去混响源码）

对应[第 7 章](../../../../chapters/07_wpe-dereverberation.md)。WPE 利用麦克风自身延迟历史预测并减去晚期混响，同时以时变逆功率权重保护突发语音；多通道回归维数为 `通道数 × 抽头数`，跨框架移植时须逐项核对**延迟索引、通道/抽头展开次序、功率地板作用域与长静音状态发散**。

### 2.1 离线与在线 `nara_wpe`：历史排列、延迟偏移与长静音边界（对应 §7.2～§7.5）

`[已实跑核验]` 离线 MIMO-WPE 教学实现见 [`dereverberation.py`](../../ch07/core/dereverberation.py)，上游对照为 MIT 许可的 [`nara_wpe/wpe.py`](https://github.com/fgnt/nara_wpe/blob/a166779cca2088817e330481bd20af1a2c598555/nara_wpe/wpe.py)。原论文 [Yoshioka & Nakatani (2012, §§V～VI)](https://www.audiolabs-erlangen.de/resources/aps-w23/papers/sap_Yoshioka2012.pdf) 区分了逐输出对角协方差与共享球形协方差，并指出部分脉冲响应尾部能量可能抬升。

1. **双精度离线一致性与非因果性**：[`compare_wpe_reference.py`](../../ch07/examples/compare_wpe_reference.py) 在 `complex128` 合成复谱 `(4, 2, 192)`（2 抽头、延迟 3、`statistics_mode="valid"`、零平滑与零加载）下对比 `offline_wpe()` 与 `nara_wpe 0.0.11` `wpe_v6()` 的 8 组配置，完整历史后的最大绝对复误差为 `3.17e-15`，最大相对 $L_2$ 误差为 `5.76e-16`（前 4 帧教学版旁路，上游零填充预测）。[E07-04](../../../../chapters/07_wpe-dereverberation.md#e07-04) 验证离线统计的未来依赖（末帧变化使首个有效输出由 `0` 变为 `-1/9`）；[E07-06](../../../../chapters/07_wpe-dereverberation.md#e07-06) 导出球形方差为跨通道均方模（$[1+\mathrm{j}, 2] \to 3$，次通道翻倍后变为 $9$）。
2. **功率地板作用域与辅助函数陷阱**：`wpe` 默认指向 `wpe_v7`，`_stable_solve()` 仅在直接求解失败后回退最小二乘，不含相对对角加载。`get_power_inverse()` 以**整块传入数组最大功率**的 $10^{-10}$ 为相对地板，导致同时传全频点的 `wpe_v6/v7` 与逐频循环的 `wpe_v8` 在大动态范围输入上不等价：两频单麦六帧实谱（频点 0 为 $[1,2,1,4,2,1]$，频点 1 为 $10^{-8}[1,3,2,1,5,2]$）下，`v6/v7` 将频点 1 逆功率全部钳位至 `6.25e8` 得抽头 `13/20`，`v8` 则得 `2940/5693`。另须注意辅助函数 `get_power()` 在 `psd_context=1` 时实际沿**频率轴**平均，传元组 `(0, 2)` 直接抛 `ValueError`（主函数改走 `get_power_inverse()`）。
3. **在线 `delay` 偏移与多通道展开次序（[§7.5](../../../../chapters/07_wpe-dereverberation.md#sec-7-5)）**：逐帧递推理论见 [Caroselli 等 (2017, §3)](https://www.isca-archive.org/interspeech_2017/caroselli17_interspeech.pdf) 与 [Drude 等 (ITG 2018, §4.3)](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf)。在锁定 0.0.11 版中，单频单麦单抽头序列 `[10, 20, 30, 40]` 令 `delay=1`、抽头为 `1`，在零起始第 3 帧（$X_3=40$）时三入口实际读取三个不同滞后：`build_y_tilde()` 取 $X_{t-1}=30$（残差 10），无状态 `online_wpe_step()` 取 $X_{t-2}=20$（残差 20），有状态 `OnlineWPE.step_frame()` 在写入当前帧前读旧缓冲取 $X_{t-3}=10$（残差 30）。扩展至双通道（`[10..60]` 与 `[100..600]`）、2 抽头、`delay=1`、零起始第 5 帧时，[`audit_upstream_wpe_contracts.py`](../../ch07/examples/audit_upstream_wpe_contracts.py)（[当前报告](../../ch07/reports/upstream_wpe_contracts_current.json)）核得三套完全不同的展平次序：

| `nara_wpe 0.0.11` 入口 | 第 5 帧实际展开历史向量 | 轴序与时间方向 |
|---|---|---|
| `build_y_tilde()` | `[50, 500, 40, 400]` | 抽头优先、通道在内；新到旧 |
| `online_wpe_step()` | `[40, 30, 400, 300]` | 通道优先、抽头在内；新到旧 |
| `OnlineWPE._get_prediction()`（2D 逐帧） | `[20, 30, 200, 300]` | 通道优先、抽头在内；**旧到新** |

当第 0 通道预测系数设为 `[1, 2, 3, 4]`、当前观测为 $60$ 时，手算预测值与未修改上游输出严格一致：

$$
\begin{aligned}
p_{\mathrm{stateless}} &= 40 + 2\times 30 + 3\times 400 + 4\times 300 = 2500 \implies e_{\mathrm{stateless}} = -2440,\\
p_{\mathrm{state}} &= 20 + 2\times 30 + 3\times 200 + 4\times 300 = 1880 \implies e_{\mathrm{state}} = -1820.
\end{aligned}
$$

4. **流式连续性、块在线限制与长静音溢出**：[`compare_online_wpe_reference.py`](../../ch07/examples/compare_online_wpe_reference.py) 核验独立 NumPy 递推与 `OnlineWPE` 误差为 `2.39e-15`，外层任意分块按位一致，而中途重建对象立即引入 `2.56` 跳变。[`wpe_temporal_contract.py`](../../ch07/wpe_temporal_contract.py) 对第 30 帧加扰 $+5+2\mathrm{j}$，确认 `OnlineWPE.step_frame` 严格因果（前缀最大差 `0`，当帧 $\sqrt{29}$），离线 `wpe_v6` 反向泄漏 `0.210`。块接口方面，`OnlineWPE.step_block()` 仅支持 `block_shift=1`；静态审读 [`tf_wpe.py`](https://github.com/fgnt/nara_wpe/blob/a166779cca2088817e330481bd20af1a2c598555/nara_wpe/tf_wpe.py) 显示 `block_wpe_step()` 默认 2 s 块内非因果且 `forgetting_factor=0.7` 实际按 `0.3*旧 + 0.7*新` 更新，`recursive_wpe(only_use_final_filters=True)` 属离线重滤。更关键的是，[`wpe_silence_boundary.py`](../../ch07/examples/wpe_silence_boundary.py)（[当前报告](../../ch07/reports/chapter07_online_wpe_silence_current.json)）证实长静音下逆相关矩阵反复除以 $\alpha$ 会溢出非有限值：$\alpha=0.5$ 于第 `1024` 帧、$\alpha=0.95$ 于第 `13838` 帧首次出现非有限值且后续语音无法自愈，工程部署须增设静音冻结或状态上界。

### 2.2 框架集成：ESPnet DNN-WPE/WPD、NVIDIA NeMo 与工业 C++ 入口（对应 §7.6～§7.8）

`[源码静态核查]` 同名 DNN-WPE 在不同框架中的张量轴序、掩码幂次与求解保护差异显著，移植前须逐项对照。

- **ESPnet `DNN_WPE` 与 `WPD`**：[Kinoshita 等 (2017, §5.1.2)](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.pdf) 采用 2 s 非重叠块、$\alpha=0.7$、512/128 STFT、延迟 3 与单向 LSTM，但网络输入含左右各 5 帧上下文，不能视为零前视。静态语法树核查锁定 [ESPnet `dnn_wpe.py`](https://github.com/espnet/espnet/blob/be79590bb2ff26ffb01bc825c5f68cb9418b7f0d/espnet2/enh/layers/dnn_wpe.py)（外层 `(B, T, C, F)` 转为 `(B, F, C, T)`，默认双向 `blstmp`）发现三项隐藏边界：① 构造器保存了 `diagonal_loading`、`diag_eps` 与 `use_torch_solver`，但 `forward()` 从未读取或传入 `wpe_one_iteration()`，底层 `get_filter_matrix_conj()` 固定加 $10^{-10}\mathbf I$ 后直接求 `.inverse()`；② `MaskEstimator` 第 82 行调用非原位 `masked_fill()` 后丢弃返回值，未在统计前清零补齐帧掩码；③ `normalization=True` 缺少分母正地板。联合去混响波束 WPD 由 [Nakatani & Kinoshita (2019)](https://doi.org/10.1109/LSP.2019.2911179) 提出，[Boeddeker 等 (2020)](https://arxiv.org/pdf/1910.13707) 证明匹配权重与加载下的舒尔补分解（手算见 [E07-05](../../../../chapters/07_wpe-dereverberation.md#e07-05) 与 [E07-07](../../../../chapters/07_wpe-dereverberation.md#e07-07)）；[ESPnet `beamformer.py`](https://github.com/espnet/espnet/blob/be79590bb2ff26ffb01bc825c5f68cb9418b7f0d/espnet2/enh/layers/beamformer.py) 分设 `wpd`（`get_WPD_filter_with_rtf`）与 `wpd_souden`（`get_WPD_filter_v2`），并与 `beamformer_th.py` 路径分离。

<a id="nemo-wpe"></a>

- **NVIDIA NeMo `WPEFilter` / `MaskBasedDereverbWPE`**：锁定 Apache-2.0 `v2.4.0` 的 [`masking.py`](https://github.com/NVIDIA-NeMo/Speech/blob/2381f42f6979449b5b99538f8f80135831009b51/nemo/collections/audio/modules/masking.py#L1028-L1063)、[`multichannel.py`](https://github.com/NVIDIA-NeMo/Speech/blob/2381f42f6979449b5b99538f8f80135831009b51/nemo/collections/audio/parts/submodules/multichannel.py#L754-L1034) 与 [`enhancement.py`](https://github.com/NVIDIA-NeMo/Speech/blob/2381f42f6979449b5b99538f8f80135831009b51/nemo/collections/audio/models/enhancement.py#L99-L134)。外层复谱为 `(B, C, F, T)`，内部默认 `complex128` 批量计算且无持续缓存，12 项静态核验记录于 [`upstream_wpe_contracts_current.json`](../../ch07/reports/upstream_wpe_contracts_current.json)：

| 核对维度 | 固定 NeMo 行为 | 跨框架移植影响 |
|---|---|---|
| 掩码与功率 | 首轮按 $\lambda=(m\lvert X\rvert)^2$ 跨通道平均（$m$ 限幅 $[10^{-10}, 1]$） | 对掩码取平方，与 ESPnet 线性 $m\lvert X\rvert^2$ 不可直接互换 |
| 多轮迭代观测 | `self.filter(input=output, power=power)` 对上一轮残差再滤波 | 偏离始终预测原始观测 $X$、仅更新功率的标准 WPE |
| 启动与有效长度 | 历史左补零并在统计前清零超长帧权重 | 与 NARA `"valid"` 及 ESPnet 求解后清零均不一致 |
| 功率与矩阵加载 | 逆权重 `1/(mean_power+eps)`；矩阵加载 `diag_reg*trace(Q)+eps` | 迹未除以 `通道×抽头` 维数；`diag_reg=None/0` 跳过矩阵加载 |
| 线性方程求解 | 直接调用 `torch.linalg.solve` | 奇异矩阵下无 `lstsq` 自动回退 |

独立有理算例可直观量化第二项差异：单通道序列 `[1, 2, 3, 4]`（1 抽头、延迟 1、零补历史、单位初功率）首轮残差为 `[1, 4/7, 1/7, -2/7]`；第二轮以该残差平方为功率，继续预测原观测得系数 `146/101` 与输出 `[1, 56/101, 11/101, -34/101]`，改预测残差则得系数 `28/103` 与输出 `[1, 216/721, -9/721, -234/721]`。

- **工业 C++ 与多任务集成入口**：[Google Home (Li 等 2017)](https://www.cs.cmu.edu/~chanwook/MyPapers/b_li_interspeech_2017.pdf) 展示双麦自适应 WPE 接声学模型（无公开量产代码）；[NTT WPE 评估页](https://www.rd.ntt/cs/team_project/media/signal/wpe/) 仅提供受限 MATLAB p-code（`index_only`）。BTK20 C++ [`dereverberation.cc`](https://github.com/kkumatani/distant_speech_recognition/blob/feff19ec8bcb770f6530fe280dc3ccafc2f5984a/btk20_src/dereverberation/dereverberation.cc) 使用闭区间 `[lowerN, upperN]`、独立逐输出功率与 GSL Cholesky，且虽名为 `FeatureStream`，实际先缓存整段迭代求解再回放，属批处理实现。GPU-GSS [`gss/core/enhancer.py`](https://github.com/desh2608/gss/blob/10fad18cae85e2e4342c77421abc70c9c5da23ed/gss/core/enhancer.py) 与 [`desh2608/wpe`](https://github.com/desh2608/wpe/tree/bd2857b5b8de36df4f436a93574c088bea142042) 默认 15 s 上下文、10 抽头、延迟 2、3 迭代与 1024/256 STFT，OOM 重试改变频率分块数时会同步改变全局最大功率地板。联合去混响分离 AR-FastMNMF 见 [ICASSP 2021](https://ieeexplore.ieee.org/document/9414857) 及学术机构专用许可的 [`sekiguchi92/SoundSourceSeparation`](https://github.com/sekiguchi92/SoundSourceSeparation/tree/897fe87fea3d85a243d8a3fd36c2232bb0548ad3)。

### 2.3 传统前置路线：MINT 条件数、倒谱与晚期谱方差（对应 §7.1、§7.10）

`[已实跑核验]` `[原理与文献索引]` 三类前置路线面对不同物理前提，均不可直接等同于盲 WPE：

- **已知路径多通道逆滤波（MINT）**：[Miyoshi & Kaneda (1988)](https://www.kanedayyy.jp/asp/pub/sig_ac/MINT1988paper.pdf) 要求多通道已知 FIR 多项式严格互素。互素仅保证精确逆存在，一旦存在近公共零点、RIR 估计误差或传感器加性噪声，矩阵条件数会急剧恶化并放大底噪。QR/SVD 病态边界、正则化权衡及重读 PCM 评分见 [E07-15～E07-17](../../../../chapters/07_wpe-dereverberation.md#e07-15) 与[练习音频手册 §10.3](05_exercises_and_audio.md#sec-10-3)。
- **同态倒谱滤波**：[Oppenheim, Schafer & Stockham (1968, §VI)](https://dsp-group.mit.edu/wp-content/uploads/2024/11/nonnlinearfiltering_1968.pdf) 讨论规则回声分离。实功率倒谱 $\operatorname{IFFT}(\log\lvert X\rvert^2) = 2\operatorname{IFFT}(\log\lvert X\rvert)$ 完全丢弃相位（见 [E07-14](../../../../chapters/07_wpe-dereverberation.md#e07-14)），稠密房间混响不再集中于单一倒频峰，MFCC 倒谱提升也不属于去混响算法。
- **晚期混响谱方差估计**：[Habets, Gannot & Cohen (2009, §§II～V)](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Sep2009.pdf) 依赖频率相关 $T_{60}(f)$ 与直混比 DRR。在 [E07-18](../../../../chapters/07_wpe-dereverberation.md#e07-18) 中，当 $T_{60}=0.6\ \mathrm{s}$、帧移 $H=8\ \mathrm{ms}$ 时每帧功率乘 `0.831764`，75 帧降 60 dB。注意锁定 SpeexDSP `preprocess.c` 虽留有 `SET_DEREVERB` 枚举，其核心能量更新行已被注释，不构成可用去混响模块。

### 2.4 神经去混响扩展、分布式时差补偿与近年候选（对应 §7.9）

`[源码静态核查]` `[原理与文献索引]` 已有两项源码可核的神经 WPE 扩展分别针对“更新器”与“回归通道”设计明确消融：

- **MetaAF-WPE**（[`zoo/wpe/wpe.py`](https://github.com/adobe-research/MetaAF/blob/56c4665bdc51c2e0595a7c0cd9b1266408adceff/zoo/wpe/wpe.py)，[论文 §VII-C 图 13](https://arxiv.org/pdf/2204.11942)）：保留频域线性预测，以 GRU/FGRU 生成更新（使用非共轭 `w * d_input`，平方根 Hann 512/256 窗）。原文图 13 显示 SRR 提升可伴随 STOI 下降，提示仅凭残差降低不足以选型。本地已提取未修改 `nara_wpe_eval.py::fit_nara()` 实跑核验（[`wpe_upstream_interfaces_current.json`](../../ch07/reports/wpe_upstream_interfaces_current.json)），确认其向 `OnlineWPE.step_frame()` 传入三维整窗与直接逐帧调用误差为 `0`。
- **TSO-VACE-WPE**（[Yang & Chang 2022](https://doi.org/10.1109/TASLP.2022.3205752)，MIT [`dreadbird06/tso_vace_wpe`](https://github.com/dreadbird06/tso_vace_wpe/tree/10ee77dd020d58af508feb77251f9353208cb33a)）：由单麦合成虚拟第二通道后再走批量双通道 WPE（PSD 网络仅读实麦，`1024/256` STFT，抽头 `30/15`）；静态审读 `wpe_th_utils.py` 原生复数分支发现其按每频时间最大功率的 $10^{-10}$ 设地板，全零静音谱未受保护。

<a id="known-arrival-control"></a>

- **分布式阵列到达时差补偿**：[Lohmann 等 (ICASSP 2023, §4)](https://arxiv.org/html/2301.07649v1) 将分布式麦间 TDOA 分解为整数帧、整数样本与分数样本，指出统一保护延迟会使早到辅助麦的历史恰好复制参考麦当前直达声并将其抵消。[E07-19](../../../../chapters/07_wpe-dereverberation.md#e07-19)、[图 70](../../../../figures/fig70_prediction_delays.png)、[`delay_audio/MANIFEST.json`](../../ch07/delay_audio/MANIFEST.json) 与[练习手册 §10.4](05_exercises_and_audio.md#known-arrival-audio) 用 6 份合成 PCM 音频实证该机制，同时提醒负相对时移可能引入非因果未来帧依赖。同作者 2024 年两篇延伸分别利用组稀疏筛选辅助麦子集（[arXiv:2401.08486](https://arxiv.org/pdf/2401.08486)）与输出稀疏度优选参考麦（[arXiv:2411.03168](https://arxiv.org/pdf/2411.03168)），目前均为 `index_only`。

<a id="two-stage-dereverb"></a>
<a id="pnp-wpe-candidate"></a>
<a id="rir-encoder-candidate"></a>
<a id="usdnet-plus-candidate"></a>

下表汇总其余四项去混响研究候选的改动点与核查边界：

| 候选与一手出处 | 相对标准 WPE 改变的步骤 | 源码与复现边界 |
|---|---|---|
| 两阶段早声可调目标（[Lemercier 等 2023](https://doi.org/10.1186/s13636-023-00285-8)） | 对 WPE 输出直接施损并接神经维纳后滤，按助听器（前 40 ms）或人工耳蜗（前 16 ms）定制早声目标 | [`sp-uhh/2sderev`](https://github.com/sp-uhh/2sderev) 仅含推理且无明确源码许可，未取得权重；训练排除启动段 |
| PnPWPE（[2023 预印本](https://arxiv.org/pdf/2312.02773)） | 将带噪 WPE 与去噪正则（RED）先验组成变量分裂迭代，改变目标函数本身 | 仅保留 `index_only` 线索，无许可确认的官方代码与匹配去噪器 |
| 房间对比嵌入 `rir-encoder`（[Khanagha & Gerkmann 2026](https://arxiv.org/html/2606.09557v1)） | 学习共享 RIR 对比嵌入并以 FiLM 调制恢复网络（嵌入不等于辨识物理 RIR） | MIT [`sp-uhh/rir-encoder`](https://github.com/sp-uhh/rir-encoder/tree/8ee0ba7e083c8e38170dc13632cc9937a702d0f0) 仅含编码器 8 文件：训练 `center=False` 与提取默认居中不一致、`AdaptiveAvgPool1d(1)` 跨填充帧平均、`train.py` 顶层含副作用 |
| USDnet++（[Pang 等 Interspeech 2026](https://www.isca-archive.org/interspeech_2026/pang26_interspeech.pdf)） | 将 WPE/WPD 输出作弱监督重构约束，结合 FCP（含可选未来抽头）与双网络交替细化 | `index_only`，无许可确认的官方完整实现；全句滤波与双模型开销不代表流式实时 |

---

<a id="bss"></a>

## 3. 盲源分离与空间统计模型（第 8 章 · BSS）

对应[第 8 章 §8.3～§8.5](../../../../chapters/08_speech-separation.md#sec-8-3)。统计盲分离与导引分离共享多通道复谱几何，但在**轴序约定、回投影共轭、初值原地修改、线性求解回退与评分滤波口径**上存在大量跨库陷阱。

### 3.1 FDICA、AuxIVA、OverIVA 与回投影契约（对应 §8.3、§8.5）

`[已实跑核验]` 频域 ICA（[`ssspy/bss/fdica.py`](https://github.com/tky823/ssspy/blob/38b9389e8b1914422561f1936d9b28d042d62d2c/ssspy/bss/fdica.py)）逐频解混后须解决跨频排列，这与整句输出槽位评估的 PIT 是两个独立问题（教学 `pit_permutation()` 全排列枚举限 $K\le 8$，更大源数对可加代价改用线性指派求解器）。

**AuxIVA 实跑核验与更新分支区分。** AuxIVA（[Ono 2011](https://doi.org/10.1109/ASPAA.2011.6082320)）通过跨频联合源分布自然耦合排列。[`ssspy/bss/iva.py`](https://github.com/tky823/ssspy/blob/38b9389e8b1914422561f1936d9b28d042d62d2c/ssspy/bss/iva.py) 提供 `IP1/IP2/ISS1/ISS2/IPA`，而锁定 `pyroomacoustics 0.10.0` `auxiva.py` 仅实现 IP 求解。

已执行的 [`reproduce_auxiva_reference.py`](../../ch08/examples/reproduce_auxiva_reference.py) 调用隔离 `ssspy` `AuxLaplaceIVA`，输入为 8 kHz、4 s 双调制高斯源经瞬时满秩矩阵 $\mathbf M=\begin{bmatrix}1 & 0.9\\ 0.8 & 1\end{bmatrix}$ 混合（256/64 周期 Hann、30 轮 IP、参考麦 0 回投影），平均 SI-SDR 由 `-0.02` dB 提升至 `37.25` dB（`SI-SDRi = 37.27` dB，RMS 比 `0.999, 0.999`）；改喂强包络相关的确定谐波教材 WAV 仅得 `0.14` dB，秩 1 混合则抛 `LinAlgError`。

**三种 `projection_back` 契约与 PRA 初始化缺陷。** 固定两相关输出 `[1, 0, 1]`、`[0, 1, 1]` 与参考麦 `[1, 2, 3]`（[E08-04](../../../../chapters/08_speech-separation.md#e08-04)、[E08-11](../../../../chapters/08_speech-separation.md#e08-11)），`ssspy` 联合最小二乘与解混逆矩阵首行均给出 `[1, 2]`，而 `pyroomacoustics` 逐输出标量拟合各自吸收相关分量，返回 `[2, 2.5]`。

对单输出 $[1, \mathrm j]$ 与 $(2+\mathrm j)$ 倍参考，PRA 公共函数返回共轭值 `2 - j`（应用时再取共轭）。此外，锁定 PRA `auxiva.py` 输入轴为 `(帧, 频点, 通道)`、内部 `W` 实为 `(频点, 源, 通道)`（文档后两轴反写），且两麦一源调用 `init_eig=True` 时即使 `n_iter=0` 也因 `(2, 1)` 写入 `(1, 2)` 触发 `ValueError`。

**OverIVA 与 FIVE。** 过定情形（$M > N_{\mathrm{src}}$）下，OverIVA（[Scheibler & Ono 2019](https://arxiv.org/html/1905.07880v2)）用正交平稳高斯背景子空间替代按总能量截断的 PCA，避免强背景掩盖弱目标。[E08-23](../../../../chapters/08_speech-separation.md#e08-23) 以 $\operatorname{diag}(9,4,1)$ 构造 PCA 丢失弱目标反例，[`overiva_teaching.py`](../../ch08/core/overiva_teaching.py) 对 $\mathbf W=[1, 0.5]$、$\mathbf C=\begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix}$ 核验 $J=0.8$、$\mathbf U=[0.8,-1]$、$\det=-1.4$。

静态审读 MIT 作者源码 [`onolab-tmu/overiva`](https://github.com/onolab-tmu/overiva/tree/1cb3189112889ebfe2ccbbde0f55b1db6020fc48) 需留意：目标滤波器存为列布局 `(频点, 通道, 目标)` 且回投影只缩放 `Y` 不乘 `W`，`auxiva_pca.py` 中 `kwargs.pop('proj_back')` 无默认值；另注意 [`fakufaku/piva`](https://github.com/fakufaku/piva/tree/7fa273e9aa597aba57067aef2e7b6c999dadef26)（含单目标 `FIVE`）为 GPL-3.0 许可。

**分离评分口径（[§8.5](../../../../chapters/08_speech-separation.md#sec-8-5)）。** 去均值 SI-SDR 仅允许单个标量投影而不补偿时移，不可与允许 512 抽头失真滤波器的 BSS Eval（[Vincent 等 2006](https://doi.org/10.1109/TSA.2005.858005)）互换：[`mir_eval 0.8.2`](https://github.com/mir-evaluation/mir_eval/blob/8db0b3812e2032544c1fc00d02d4256cab043f3d/mir_eval/separation.py)（v3）把滤波目标计入 SDR 分子，而 [`museval 0.4.1`](https://github.com/sigsep/sigsep-mus-eval/blob/b2a2246f343eeb3c17dd69882db3eb73b6714617/museval/metrics.py) 默认 `bsseval_sources_version=False` 将空间失真 `e_spat` 计入分母且默认整段共用滤波。

CI-SDR 方面，锁定 [`fgnt/ci_sdr` `pt/sdr.py`](https://github.com/fgnt/ci_sdr/blob/ab4f88c14f34cf4dfd9d39789154b041ec61c72e/ci_sdr/pt/sdr.py) 第 352～355 行在完整卷积区间 $N+L-1$ 上计能并给估计尾补 $L-1$ 个零；[`ci_sdr_toeplitz`](../../ch08/core/separation_metrics_streaming.py) 在 [E08-25](../../../../chapters/08_speech-separation.md#e08-25) 核得完整区间 `-3.0103 dB`，而截尾仅拟合前 4 点会给出虚假零残差。

### 3.2 ILRMA、MNMF、FastMNMF/2、TRINICON 与 mfFCA（对应 §8.3）

`[已实跑核验]` `[源码静态核查]` 谱低秩与满秩空间模型在锁定 `pyroomacoustics 0.10.0` 与 `ssspy` 中的核心接口差异如下：

- **ILRMA**（[Kitamura 等 2016](https://doi.org/10.1109/TASLP.2016.2577880)，[E08-08](../../../../chapters/08_speech-separation.md#e08-08)）：[`ssspy/bss/ilrma.py`](https://github.com/tky823/ssspy/blob/38b9389e8b1914422561f1936d9b28d042d62d2c/ssspy/bss/ilrma.py) 实际按 `(源, 频点, 基) @ (源, 基, 帧)` 执行 `T @ V`，但文档注释把两轴角色互换。在 `pyroomacoustics` [`bss/ilrma.py`](https://github.com/LCAV/pyroomacoustics/blob/v0.10.0/pyroomacoustics/bss/ilrma.py) 上实跑 `(9, 3, 2)` 复谱（2 基、1 迭代、关闭回投影）核到一项实测缺陷：尺度补偿误用 `W[:, :, s]` 缩放**输入通道列**而非源行，且返回的 `Y` 为缩放前频谱，导致 `Y` 与同次返回的 `W @ X` 最大绝对差达 `3.7390`。
- **MNMF 与 FastMNMF / FastMNMF2**：[Sawada 等 (2013)](https://www.kecl.ntt.co.jp/icl/signal/sawada/mypaper/IEEEtaslp2013sawada.pdf) 与 [`ssspy/bss/mnmf.py`](https://github.com/tky823/ssspy/blob/38b9389e8b1914422561f1936d9b28d042d62d2c/ssspy/bss/mnmf.py) 建模满秩源 SCM，多通道维纳重构天然满足各源图像之和等于混合观测，故混合求和一致并不证明分离成功。FastMNMF（[Sekiguchi 等 2019](https://www.eurasip.org/Proceedings/Eusipco/eusipco2019/Proceedings/papers/1570533283.pdf)，逐频对角 `G_NFM`）与 FastMNMF2（[TASLP 2020](https://doi.org/10.1109/TASLP.2020.3019181)，跨频共享 `g_NM`）在 MIT [`pyroomacoustics` `fastmnmf.py`](https://github.com/LCAV/pyroomacoustics/blob/v0.10.0/pyroomacoustics/bss/fastmnmf.py) / [`fastmnmf2.py`](https://github.com/LCAV/pyroomacoustics/blob/v0.10.0/pyroomacoustics/bss/fastmnmf2.py) 中实跑 0 迭代均发现**原地改写调用者初值**（`Q_FMM = W0` 无拷贝，传入 `2I` 被直接归一为 `I`），`mic_index="all"` 返回轴为 `(麦, 帧, 频点, 源)`；且 `fastmnmf2.py` 第 143～147 行 `accelerate=False` 分支先用旧 `Y` 缓存 `tmp1/tmp2` 再刷新 `lambda/Y`。另注意作者整库 `SoundSourceSeparation` 限学术机构使用，而 [Distributed FastMNMF (2026 预印本)](https://arxiv.org/html/2605.19388v1) 属同步集中式按阵列分块对角近似（`index_only`）。
- **TRINICON 时域块自适应**：锁定 `pyroomacoustics` [`bss/trinicon.py`](https://github.com/LCAV/pyroomacoustics/blob/v0.10.0/pyroomacoustics/bss/trinicon.py)（依据 [Aichner 等 2006 表 1](https://www.buchner-net.com/lnt2006_19.pdf)，固定两输出通道、输入轴 `(通道, 样本)`）在关闭适应 `j_max=0`（滤长 4、块长 8、步长 4、斜坡输入 `0.001*n`）实跑时，16 点输入返回精确 16 点，但 **17 点输入返回 19 点且原区间第 16 号有效输出被清零**（`0.0` 对比精确卷积 `0.014`），根因为补零取模误用了通道轴而非样本轴。

<a id="mffca"></a>

- **mfFCA（多帧满秩空间协方差分析）**：[Sawada 等 (*IEEE/ACM TASLP* 2023)](https://doi.org/10.1109/TASLP.2023.3313446)（[作者版](https://www.kecl.ntt.co.jp/icl/signal/sawada/mypaper/IEEEtaslp2023sawada.pdf)）将移位多帧堆叠进高维复高斯协方差，联合建模跨帧混响与满秩空间特性。本地已按内部评估许可取得 [`nttcslab-sp/mfFCA`](https://github.com/nttcslab-sp/mfFCA/tree/1d6b422fc56f5f9ef612fd87ae1402e1311c5c3c) 9 份源码（非 MIT/Apache 开源，不可随书再分发）：`fca.py::mfFCA` 接收 `(帧, 频点, 麦)`，`_shifted_matrix()` 的正移位读取**未来帧**（非严格因果），`optimizationEM()` 默认 `param_floor=1e-4`；`main_synthetic.ipynb` 与 CuPy `main_speech.py` 均未在本地执行。

### 3.3 `pb_bss` cACGMM、GSS 活动导引与 `stable_solve` 数值边界（对应 §8.4）

`[已实跑核验]` `[源码静态核查]` 复角中心高斯混合（cACGMM，[Ito 等 2016 式 (14)](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2016/papers/1570256519.pdf)）对单位化复方向向量软聚类，而波束形成所需的功率 SCM 须由**未归一化的原混合复谱**构造（见 [§8.4](../../../../chapters/08_speech-separation.md#sec-8-4)、[E08-09](../../../../chapters/08_speech-separation.md#e08-09) 与 [`pb_bss/distribution/cacgmm.py`](https://github.com/fgnt/pb_bss/blob/10acc347fc9ea21e3d312806a0bd751d0d0af183/pb_bss/distribution/cacgmm.py)）。

**`pb_bss` `stable_solve` 整数静默全零截断边界。** 复用 `pb_bss` 线性求解与波束形成模块时，须警惕 `pb_bss/utils/solve.py::stable_solve` 在奇异矩阵回退分支中的数组分配陷阱：该函数以 `np.zeros_like(B)` 初始化结果数组，当右端项 `B` 为整型（如整数单位阵）时，浮点最小二乘解会被静默截断为**全零整数矩阵**且无异常抛出；当批次中混入单个奇异块时，实数 `B` 还会连带剥离其余非奇异复数块的虚部，同时该入口拒绝一维右端向量。完整实跑证据与奇异 MVDR 对比见[源码复现手册 §5.3](04_source_reproduction.md#appendix-solver-contracts)与[空间与追踪手册](01_spatial_and_tracking.md#part-5-beamforming)。

**活动导引 GSS 教学链与错误标注敏感性。** 原始 GSS（[Boeddeker 等 CHiME-5 2018](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)）在说话人分量外固定添加恒活动背景噪声类，避免全静音帧除零。[`gss_activity_error_demo.py`](../../ch08/gss_activity_error_demo.py) 调用 [`guided_activity_posterior()`](../../ch08/core/separation.py)，在先验 `[0.4, 0.4, 0.2]`、相对密度 `[8, 1, 1]` 下核得正确标注后验为 `16/17`、漏标归 `0`；全静音帧误标说话人 1 活动时，其后验跃升至 `2/3`。

完整纯 NumPy 教学链 [`gss_teaching.py`](../../ch08/core/gss_teaching.py)（[§8.4.5](../../../../chapters/08_speech-separation.md#sec-8-4-5)、[`gss_audio/MANIFEST.json`](../../ch08/gss_audio/MANIFEST.json)、[练习手册 §11.2](05_exercises_and_audio.md#sec-11-2)）在 16 kHz、2 s 无混响双源合成输入上将 `[3200, 23200)` 评分区 SI-SDR 由参考麦 `1.28` dB 提升至 `13.76` dB（PCM 重读一致），目标活动全漏标时平滑回退至参考麦 0，可通过 `.venv/bin/python -m codes.chapters.ch08.examples.gss_teaching_demo --check` 只读核验（独立状态快照另区分最后一次 E 步与参数更新后状态）。

**GPU-GSS、NeMo `MaskEstimatorGSS` 与 `ssspy`/`ESPnet` 集成边界。** 隔离环境已核验 `ssspy` `CACGMM` 零次分离迭代的固定后验与一次形状更新（最大误差 `0`）。[GPU-GSS (`desh2608/gss`)](https://github.com/desh2608/gss/tree/10fad18cae85e2e4342c77421abc70c9c5da23ed) 来自 [Raj 等 (Interspeech 2023)](https://www.isca-archive.org/interspeech_2023/raj23_interspeech.pdf)，其 CHiME-6 实测采用**六台四麦阵列共 24 通道**，不应简写为“六麦阵列”。

下表对比 GPU-GSS 与 NeMo [`MaskEstimatorGSS`](https://github.com/NVIDIA-NeMo/Speech/blob/2381f42f6979449b5b99538f8f80135831009b51/nemo/collections/audio/modules/masking.py) 在后验算术与活动消费上的四项关键差异；后验与功率 SCM 算术核验提取自 `gss/cacgmm/utils.py` 与 `get_power_spectral_density_matrix()`，详见 [`upstream_separation_contracts_current.json`](../../ch08/reports/upstream_separation_contracts_current.json)：

| 迁移核对维度 | 锁定 GPU-GSS (`desh2608/gss`) | 锁定 NeMo `MaskEstimatorGSS` |
|---|---|---|
| 接口范围与活动消费 | 整链串联 WPE、cACGMM 与 Souden MVDR；默认 `bss_iterations_post=1` 时最终 `predict()` **不再传入活动掩码** | 批处理层 `(B, M, F, T) -> (B, K, F, T)`，仅返回掩码；波束形成由独立层承担 |
| 恒活动背景类 | 入口自动追加始终活动的噪声分量 | 调用者须在 `activity` 轴显式追加背景行 |
| 方向归一化与功率取点 | 零范数除数保护；`bf_block()` 正确向功率 SCM 传入未归一化 WPE 复谱（小权重 $10^{-12}$ 触发分母 $10^{-10}$ 地板，破坏缩放不变性） | $x/(\|x\|+\epsilon)$，微弱幅度下不严格单位范数 |
| 后验裁剪与下溢风险 | 先按**全部分量**最大对数密度平移再乘掩码并裁剪到 $[10^{-10}, 1-10^{-10}]$（不重归一）；若非活动分量对数密度为 `1000` 而活动分量为 `0`，活动后验下溢为全零（精确值应为 `[0, 3/8, 5/8]`） | 同样先跨全部分量平移再门控并加分母 $\epsilon$，存在同源非活动峰值下溢边界 |

另在 `torchaudio`、Asteroid 与 ESPnet 生态中集成 GSS 时，应保持“外部日志 RTTM $\to$ 活动导引掩码 $\to$ 未归一化功率 SCM $\to$ Souden MVDR”的清晰接口分层，单独统计日志错漏与波束失真，避免将 diarization 误差全部归咎于分离后端。

---

<a id="neural"></a>

## 4. 神经多通道分离、长音频流式拼接与目标提取指针（第 8 章 · 神经分离）

对应[第 8 章 §8.6](../../../../chapters/08_speech-separation.md#sec-8-6)。深度分离网络在命名、归一化缩写、因果性与长音频拼接契约上高度分化，本节通过对比表与静态语法树核查标清各主流骨干的实际边界。

### 4.1 判别式骨干对比：Conv-TasNet、DPRNN、SepFormer、TF-GridNet、SpatialNet 与 Mamba 家族（对应 §8.6）

`[源码静态核查]` 下表对比九类代表性判别式分离骨干的固定源码行为与流式边界（均未加载预训练权重运行推理）：

| 骨干与锁定入口 | 核心表示与通道假设 | 因果性、归一化与已核查的静态边界 | 许可与复现前提 |
|---|---|---|---|
| **Conv-TasNet**（[Asteroid `conv_tasnet.py`](https://github.com/asteroid-team/asteroid/blob/fce87469132760fbab41c20616ea0f0e079aad38/asteroid/models/conv_tasnet.py)） | 短窗学习编解码 + TCN，单通道 | 缩写冲突：原论文 `cLN` 指累计因果归一，Asteroid `norms.py` 中 `cLN=ChanLN`（逐帧通道归一），`cgLN=CumLN` 才为累计归一；默认非因果用 `gLN` | MIT；需独立训练配方与权重 |
| **DPRNN**（[Asteroid `dprnn_tasnet.py`](https://github.com/asteroid-team/asteroid/blob/fce87469132760fbab41c20616ea0f0e079aad38/asteroid/models/dprnn_tasnet.py)） | 重叠分块双路径 RNN，单通道 | `masknn/recurrent.py` 块内 RNN **始终双向**，`bidirectional=False` 仅控制块间方向；默认 `gLN` 仍读整句，内部 OLA 不解决跨块身份追踪 | MIT；需单测未来扰动核因果 |
| **SepFormer**（[SpeechBrain `dual_path.py`](https://github.com/speechbrain/speechbrain/blob/89ead74d163463d30c62329a09cfdb4c54f5abc1/speechbrain/lobes/models/dual_path.py)） | 重叠分块双路径自注意力，单通道 | 整句上下文与二次显存增长；须分别核对注意力掩码、全局归一与外层长录音分块拼接 | Apache-2.0；配置须与权重严格匹配 |
| **TF-GridNet**（[ESPnet `tfgridnet_separator.py`](https://github.com/espnet/espnet/blob/be79590bb2ff26ffb01bc825c5f68cb9418b7f0d/espnet2/enh/separator/tfgridnet_separator.py)） | STFT 频/时双路径 + 全频注意力，支持固定 `n_imics` 多通道 | 显式离线接口；`forward()` 直接除以整段 `torch.std(..., dim=(1,2))` **无零方差保护**，静音或常量输入存在 `NaN/Inf` 风险 | Apache-2.0；改变阵列几何须重训 |
| **Online SpatialNet**（[NBSS `OnlineSpatialNet.py`](https://github.com/Audio-WestlakeU/NBSS/blob/cc42fc8ad2e6642c09b8f4169a85b4766dc22b7e/models/arch/OnlineSpatialNet.py)） | 多通道窄带/宽带在线增强（[SPL 2024](https://doi.org/10.1109/LSP.2024.3418714)），支持掩码注意力、Retention 与 Mamba | 源码附因果前缀自测，但顶层 `forward()` 向各子层一律传 `state=None`，**未在顶层暴露跨调用缓存状态** | MIT；Mamba 路径依赖 `mamba-ssm` 与 CUDA |
| **FaSNet**（[Luo 等 2019](https://arxiv.org/abs/1909.13387)） | 时域帧级滤波求和（显式估计通道滤波器权重） | 通过参考通道与跨通道余弦相似性实现阵列数量无关，但仍依赖训练域几何分布与帧级延迟窗口 | 文献对照路线；区别于固定 `n_imics` 频谱映射网络 |
| **S4M**（[`JusperLee/S4M`](https://github.com/JusperLee/S4M)） | 结构化状态空间骨干（[Interspeech 2023](https://doi.org/10.21437/Interspeech.2023-696)） | 仅提供网络结构文件，**缺数据准备、训练入口与权重**；含状态空间层不自动等价于端到端因果 | MIT 骨干源码 |
| **SPMamba**（[`JusperLee/SPMamba`](https://github.com/JusperLee/SPMamba/tree/f939f60a10db8a66aa69ec09685684307af47412)） | 以双向 Mamba 替换 TF-GridNet 双向时序层 | 明确读取过去与未来上下文，线性序列复杂度不等于零前视流式因果；依赖 CUDA Mamba 扩展 | Apache-2.0 源码；语料与权重另核 |
| **Mamba-TasNet / Dual-Path Mamba**（[`xi-j/Mamba-TasNet`](https://github.com/xi-j/Mamba-TasNet/tree/a35c692f27213781a11b1606c375cda1e1f0fb62)） | 时域双路径 Mamba 架构 | 仓库 README 分别对应 [*Speech Slytherin*](https://arxiv.org/abs/2407.09732) 与 [*Dual-Path Mamba*](https://arxiv.org/abs/2403.18257) 两篇预印本，与 SPMamba 不兼容 | **GPL-3.0**（再分发义务区别于 MIT/Apache） |

工程选型应始终把**“整句计算图因果”**、**“长度线性复杂度 $O(T)$”**与**“支持跨块持久化状态的流式 API”**当作三项独立指标分别验证。缺少顶层状态输入输出的网络，外层切块推理只能借助滑窗重算或重叠拼接，并须单独评估块边界伪影。

<a id="tflocoformer"></a>

### 4.2 TF-Locoformer：局部卷积、全局注意力与复谱静态契约

`[源码静态核查]` TF-Locoformer（[Saijo 等 IWAENC 2024](https://arxiv.org/pdf/2408.03440)）用 `SwiGLUConvDeconv1d` 局部卷积前馈与自注意力替代 TF-GridNet 的双向 RNN，直接将复谱映射为 $N$ 路分离复谱。锁定 Apache-2.0 MERL 官方仓库 [`merlresearch/tf-locoformer`](https://github.com/merlresearch/tf-locoformer/tree/7a615460d347ff7334a13dbb831d16280da72cdc) 的核心入口如下：

| 源码阅读入口 | 实际输入输出契约 | 核对要点 |
|---|---|---|
| `standalone/tflocoformer_separator.py::TFLocoformerSeparator` | 复谱 `[B, T, F] -> [B, N, T, F]` | 纯频域模块，不含 STFT/iSTFT；`B` 为批维而非麦克风维 |
| `TFLocoformerBlock` / `LocoformerBlock` | 频率路径与时间路径交替建模 | Macaron FFN 残差源码直接按 `1.0` 相加（论文式 (2)、(4) 为 `1/2`，作者注释为兼容权重保留） |
| `espnet2/enh/separator/tflocoformer_separator.py` | 复谱 $\to$ 复谱列表、长度、空字典 | 文档注释称返回波形，实际返回复谱 |
| `egs2/whamr/enh1/conf/tuning/train_enh_tflocoformer.yaml` | 8 kHz、256/64 STFT、6 层、隐维 128、4 头、FFN 192、核长 8 | 尺寸不同于论文表 1；原 ESPnet WHAMR 配方须改双源去混响任务 |

沿 $B=2, T=50, F=129$、隐维 128、双源追踪张量流：三维复谱拼实虚得 `[2, 2, 50, 129]` $\to$ `3×3` 编码卷积与覆盖整幅特征图的 `GroupNorm(1, 128)` $\to$ `tf_order="ft"` 下频路注意力 `[100, 129, 128]`（$BHTF^2$ 分数元素）与**无因果掩码**的时路注意力 `[258, 50, 128]`（$BHFT^2$ 分数元素）$\to$ 反卷积重排为 `[2, 2, 50, 129]` 复谱。块内 `RMSGroupNorm` 仅对单时频点隐藏通道组求均方根，与入口全局归一位置不同；即使将位置编码改为 `pos_enc="nope"`，整句归一与非因果时路注意力仍限定其为离线模型。

已执行的纯语法树审计 [`tflocoformer_source_audit.py`](../../ch08/examples/tflocoformer_source_audit.py)（[当前报告](../../ch08/reports/tflocoformer_source_audit_current.json)）在不导入 PyTorch 的前提下定位了三项静态缺陷：

1. standalone 与 ESPnet 构造器默认 `norm_type="rmsgrouporm"` 漏写字母 `n`，通不过 `LocoformerBlock` 的断言校验（官方测试因显式传正确值而绕过）。
2. 四维输入分支先断言 `input.shape[1]==1` 再 `transpose(1, 2)`，按 `[B, T, 1, F]` 传入在 $T\neq 1$ 时断言失败，按 `[B, 1, T, F]` 传入经实虚拼接变为 `[B, 2T, 1, F]`，同样不匹配 2 通道编码卷积。
3. 推理示例 `separate.py` 执行 `mix /= mix.std(axis=-1)` 无零方差保护且硬编码 `cuda:0`。

### 4.3 连续语音分离（CSS）、跨块拼接与 NOTSOFAR-1（对应 §8.6）

`[已实跑核验]` `[源码静态核查]` 连续语音分离（[LibriCSS 2020](https://arxiv.org/abs/2001.11482)）在任意长会议录音上滑动窗口并输出固定条数不重叠语音流。核心验收边界不在单窗 PIT，而在跨块拼接与多流转写口径：

- **跨块槽位与极性/增益拼接**：[E08-06](../../../../chapters/08_speech-separation.md#e08-06) 构造四点反例，两块各自最优 PIT 均为 `20 dB`，但第二块槽位互换后直接拼接所得长流双双跌至 `-3.69 dB`。即使排列完全正确，相邻窗标量增益与极性跳变仍会造成接缝失真，量化对照见[练习手册 §11.4](05_exercises_and_audio.md#sec-11-4)。
- **ORC-WER 与 cpWER 口径区分**：按 [MeetEval (CHiME-7 2023, §3.2、§3.4)](https://www.isca-archive.org/chime_2023/neumann23_chime.pdf)，对时序话段 `A:a, B:c, A:b, B:d`，假设流 `H0="a d", H1="c b"` 的最优流分配误差 `ORC-WER = 0/4`，而在要求整场说话人身份一致的全局双射下 `cpWER = 2/4`。
- **NOTSOFAR-1 源码边界**：[`microsoft/NOTSOFAR1-Challenge`](https://github.com/microsoft/NOTSOFAR1-Challenge)（MIT 代码 / CC-BY-4.0 数据）主流水线经 `run_training_css_local.py` 与 [`run_inference.py`](https://github.com/microsoft/NOTSOFAR1-Challenge/blob/6f58e08b008f7530ba4141f0aeb02447c70b6fd7/run_inference.py) 调度；即使开启单会话调试配置，推理入口仍先触发完整开发集与模型下载。旧示例 `css/css_with_conformer/separate.py::Separator` 构造参数为 `device`，同文件示例却传 `device_id`，属静态关键字冲突（不影响主流水线 `css/css.py`）。

<a id="streamfm"></a>

### 4.4 生成式与流匹配分离：SGMSE+、StoRM、ArrayDPS、Stream.FM 与 MeCo

`[源码静态核查]` 生成式恢复与分离以迭代分数求解或流匹配采样替代单次回归，工程核查重点转向**实际生效的采样器分派、零峰值保护、求解步数/阶段数（NFE）以及推理期是否依赖真值停止**。

- **SGMSE+ 与 StoRM**（[`sp-uhh/sgmse`](https://github.com/sp-uhh/sgmse)、[`sp-uhh/storm`](https://github.com/sp-uhh/storm)，MIT，[源码复现桥](04_source_reproduction.md#appendix-b-reproduction)）：审读 `sgmse/model.py`（第 426～467 行与第 720～777 行）表明，`ScoreModel.enhance()` 在 OUVE/SBVE 路径读取 `self.sde.sampler_type` 而忽略同名公开形参，`StochasticRegenerationModel.enhance()` 则按形参分派 PC/ODE；两者均以整句输入峰值归一化且缺少零峰值保护，全静音输入会触发 `NaN`。
- **ArrayDPS**（[`ArrayDPS/ArrayDPS`](https://github.com/ArrayDPS/ArrayDPS/tree/750ac2b7c75458f4ca5bad203dafda528f575e55)，MIT，[原文 v3](https://arxiv.org/html/2505.05657v3)）：将 8 kHz 单说话人扩散先验与多通道 FCP 相对 RIR 残差指导结合，以 2048/256、100 轮高斯 IVA 初始化。实际调用由 `separate.py` 第 414 行进入 `src/sampler_spatial_v1_reverb_iva_8kHz.py::Sampler`（非通用 `src/sampler.py`），且四层超参默认值彼此不一致：

| 参数配置层 | FCP FFT / 帧移 | FCP 功率相对地板 | 历史 / 未来帧抽头 |
|---|---|---|---|
| 论文附录 C.3 | `512 / 64` 点 | `0.001` | 按多帧模型固定 |
| `Sampler.__init__` 默认 | `512 / 128` 点 | `0.01` | `0 / 0` |
| `separate.py` 命令行默认 | `512 / 128` 点 | `0.01` | `20 / 0` |
| README 分离配方 | `512 / 128` 点 | `0.001` | `13 / 0` |

更须留意，`separate.py` 第 161 行按首麦干净源真值 `sources[:, 0, :]` 计算 SDR（变量名 `max_snr`），第 180～186 行据此控制重试预算。命令行默认预算为 `2/3/4`（阈值 `18/13/10` dB），README 配方为 `5/5/5`（阈值 `35/14/10` dB），均属于评测驾驶器的真值停止规则，不同于原文 §4.2 仅凭混合重构似然的盲选样（ML）口径。

- **Stream.FM**（[*IEEE TASLPRO* 2026](https://doi.org/10.1109/TASLPRO.2026.3696215)，[作者版 v3](https://arxiv.org/html/2512.19442v3)，AGPL-3.0 [`sp-uhh/streamfm`](https://github.com/sp-uhh/streamfm/tree/ab2700c1154acc5c2ce67a5344182028336413f5)）：面向单通道因果恢复与去混响，严格区分**物理音频帧时间 $t$** 与 **ODE 流时间 $\tau\in[0,1]$**——同一音频帧在各求解阶段须维护独立卷积缓存，不可覆盖共用。训练以同一高斯样本 $Z$ 耦合 $X_0=Y+\sigma_y Z$ 与 $X_1=X+\sigma_x Z$（速度目标 $X_1-X_0$）；`solve_ode()` 对显式 Runge–Kutta 每步含多个阶段，总网络调用为 `步数 × 阶段数`，且默认 `enhance_from_features()` 属整句离线求解。纯语法树审计 [`streamfm_source_audit.py`](../../ch08/examples/streamfm_source_audit.py)（[当前报告](../../ch08/reports/streamfm_source_audit_current.json)）定位两项直接契约冲突：① `CausalResnetBlockBigGANpp.init_state()` 返回 5 元组，而 `forward_step()` 将 `state` 解包为 6 项；② `CausalConv2d.forward_step()` 读取未在本类定义的 `self.depthwise_separable` 与 `self.pointwise_conv`（归属相邻类 `CausalDecoupledConv2d`），且卷积缓存按 `x[0, :, :, 0]` 隐含 `batch=1, time=1`。

<a id="meco-candidate"></a>
<a id="sis-candidate"></a>

- **MeCo 与其余条件/训练监督候选**：[MeCo (2026 预印本)](https://arxiv.org/html/2606.09677v1) 在已有分离估计上叠加 `0.487*z` 复高斯噪声，沿无量纲流时间 $1.0 \to 0.03$ 执行 1 NFE 平均速度纠正。本地仅从 [`rlaehghks5/MECO`](https://github.com/rlaehghks5/MECO/tree/375ac4dee2a8e193aaa48553289499a6f43d93e6) 取得 16 份 MIT 核心文本，排除了仓库内第三方 Apache-2.0 助手与 NVIDIA 非商用 CUDA 核（静态核查明细见 §4.5）。其余候选摘要如下：

| 候选与来源 | 任务与条件形式 | 关键边界与许可状态 |
|---|---|---|
| **SIS**（[MERL TR2026-137](https://www.merl.com/publications/docs/TR2026-137.pdf)） | 同说话人辅助语料仅作**训练期**身份对比监督（推理无需注册，联系 [E08-22](../../../../chapters/08_speech-separation.md#e08-22)） | 作者仓库 [`merlresearch/sis_sep`](https://github.com/merlresearch/sis_sep) 仅为预告页，无算法代码 |
| **AudioSep**（[`audio-agi/audiosep`](https://github.com/audio-agi/audiosep/tree/944583f18b84589dc965de3ad77525c945334252)，TASLP 2024） | CLAP 文本查询通用声音事件分离 | `pipeline.py` 自动下混重采样为 32 kHz 单声道，不保留多通道空间相位；MIT 代码与模型许可分列 |
| **FlowSep**（[ICASSP 2025](https://doi.org/10.1109/ICASSP49660.2025.10890129)） | 文本查询整流流潜空间声音分离（输出梅尔谱经声码器解码） | [`Audio-AGI/FlowSep`](https://github.com/Audio-AGI/FlowSep/tree/d8164db58bd461ef5bb6df8ffd372b536ee6afb4) 根目录无许可文件，`index_only` |
| **SAM Audio** / **FLASeformer**（2025） | 文本/视觉/时间跨度流匹配；线性注意力长序列分离（[Interspeech 2025](https://www.isca-archive.org/interspeech_2025/wang25j_interspeech.pdf)） | [`sam-audio`](https://github.com/facebookresearch/sam-audio) 为专用 SAM License 且依赖多仓；FLASeformer 未核定固定官方代码 |
| **SpeakerBeam** / **DiCoW v1** | 注册语音目标提取；四类分段掩码条件目标说话人转写（输出文字） | SpeakerBeam 限评估许可（入口已改名 `td_speakerbeam.py`）；DiCoW 多层许可与完整分析见 [前沿专题手册 §5](06_frontier_and_verification.md#ch15-tse) |

<a id="separation-upstream-audit"></a>

### 4.5 分离与生成上游源码静态契约核查总表

`[源码静态核查]` 下表汇总 `MeCo`（[`data_module_multichannel.py`](https://github.com/rlaehghks5/MECO/blob/375ac4dee2a8e193aaa48553289499a6f43d93e6/flowmse/data_module_multichannel.py)、[`evaluate.py`](https://github.com/rlaehghks5/MECO/blob/375ac4dee2a8e193aaa48553289499a6f43d93e6/evaluate.py)）及核心神经分离入口在固定提交源码中的静态事实与推断禁区，避免把单一默认配置误读为通用流式或跨阵列能力：

| 要核的条件 | 固定源码静态事实 | 不能推出的判断 |
|---|---|---|
| 输入麦数 | MeCo 多通道骨干硬编码 6 复通道 / 12 实通道（状态与估计各 1 路、原混合 4 路）；TF-GridNet 固定 `n_imics` | 不能推出模型可直接适配单麦或任意麦克风数 |
| 分析与训练截取 | MeCo 数据模块默认 16 kHz、FFT 510、帧移 64、256 帧（1.02 s）；ArrayDPS 配方与附录帧移及抽头层各异 | 不能把 4 ms 帧移等同全系统时延或原论文 4 s 配置 |
| 评价取点与因果 | MeCo 整句峰值归一并补至 64 帧倍数；TF-Locoformer 与 Online SpatialNet 顶层均无跨调用流式缓存 | 不能以 1 NFE、`nope` 或子层因果推出逐帧流式部署 |
| 随机性 | MeCo `evaluate.py` 声明 `--seed 1234` 参数，但所读入口未消费该值或设置随机种子 | 不能宣称该命令行参数已固定 `0.487*z` 随机初值 |
| 静音与零方差 | MeCo 训练用估计最大幅度归一无下限（评价有 `1e-12`）；TF-GridNet、SGMSE+、StoRM 与 TF-Locoformer `separate.py` 均缺零幅保护 | 不能把非静音测试通过当作全静音安全验收 |
| 配对与真值依赖 | MeCo 依赖外部预备 `(clean, estimate, mixture)` 三元组；ArrayDPS `separate.py` 以真值 `max_snr` 门控重试预算 | 不能视为自动完成上游分离、说话人归属或盲停止规则 |
| 代理评分 | MeCo `evaluate.py` 以 `estimate - clean` 充当噪声代理计算 SI-SIR/SAR | 不能把代理残差等同于多源 BSS Eval 真实分量分解 |

离线核查脚本 [`audit_separation_upstream_interfaces.py`](../../ch08/examples/audit_separation_upstream_interfaces.py) 与 [`audit_upstream_separation_contracts.py`](../../ch08/examples/audit_upstream_separation_contracts.py) 已分别归档当前报告 [`separation_upstream_interfaces_current.json`](../../ch08/reports/separation_upstream_interfaces_current.json) 与 [`upstream_separation_contracts_current.json`](../../ch08/reports/upstream_separation_contracts_current.json)，将隔离包实跑、NumPy 提取核验与静态神经读码三类证据严格分栏。

<a id="target-extraction-diarization"></a>

### 4.6 条件目标提取（TSE）与多通道说话人日志（第 15 章专题指针）

对应[第 15 章（扩展专题Ⅳ）](../../../../chapters/15_target-extraction-diarization.md)。为避免跨手册重复维护，第 15 章的五个纯 NumPy 教学核与四类上游源码契约已完整收归[数值核验陷阱与前沿专题手册 · 第 15 章](06_frontier_and_verification.md#ch15-tse)。

其中纯 NumPy 核涵盖 `conditional_tse.py`、`distance_bubble.py`、`diarization_tsvad.py`、`av_alignment.py` 与 `eend_enrollment_robustness.py`；上游源码契约涵盖 `wesep` 弧度制空间线索与双注册指针 C++ 引擎、`SpeakerBeam` 调制层、`DiCoW v1` 四类 STNO 掩码与多层资产许可，以及 `MeetEval` 的 DER、cpWER、tcpWER 与 ORC-WER 口径。

第 15 章 6 份合成距离气泡音频与 15 道练习核验见[练习与音频实验手册 · 第 15 章](05_exercises_and_audio.md#tse-exercises-audio)；AMI 三段远场会议离线对照与公开 NOTSOFAR 转写复评分脚本入口见 [`ami_meeting_comparison.py`](../../ch15/examples/ami_meeting_comparison.py)、[`run_ami_sot.py`](../../ch15/examples/run_ami_sot.py)、[`score_meeting_transcripts.py`](../../ch15/examples/score_meeting_transcripts.py) 与归档报告 [`ami_meeting_comparison.json`](../../ch15/reports/ami_meeting_comparison.json)（环境依赖与复现边界并见[源码复现手册](04_source_reproduction.md)）。

---

## 5. 跨任务上游源码审查疑点与验收边界

本节集中汇总第 6～8 章在锁定上游源码中已实跑或静态确认的具体缺陷与接口边界，便于工程集成前逐项排雷。

### 5.1 已实跑核验的跨任务上游缺陷与边界总表

| 归属任务 | 上游项目与入口 | 已核实的缺陷或接口边界 | 工程验收防范措施 |
|---|---|---|---|
| 第 6 章 AEC | `pyaec` `rls.py` / `kalman.py` / `apa.py` / `fdkf.py` | 时域函数循环截断末尾 $N$ 点；`apa()` 硬编码 $0.01\mathbf I$ 且丢复数虚部；`fdkf()`/`PFDKF()` 因 `np.complex` 报错 | 仅作源码阅读对照；调用前先以零参考短序列验证长度与数据类型 |
| 第 6 章 AEC | `echocatzh/PFDKF` `pfdkf.py` | 默认 `res=True` 使零权重 `filt()` 第二返回值等于 `d - final_output`（非线性回声估计），便利函数隐藏 `res` | 显式传 `res=False` 采集线性残差，勿把总差值当作已学回声 |
| 第 6 章 AEC | `DTLN-aec` `run_aec.py::process_file()` | 仅检测正向最大值 `max(out) > 1` 缩放 `+2.0 -> 0.99`，负峰值 `-2.0` 未被限幅 | 导出 PCM 前按 `max(abs(out))` 对称保护并单测负峰输入 |
| 第 6 章 AEC | WebRTC AEC3 / SpeexDSP `mdf.c` | AEC3 音量通知分支为 `TODO`、`stream_delay` 限 `[0, 500]` ms、`audioproc_f` 默认 `cr`；Speex 默认 8 kHz 且异步缓冲仅单通道 | 固定 `rc` 调用序、单独记录音量变更时刻、显式设置并读回 Speex 采样率 |
| 第 7 章 WPE | `nara_wpe 0.0.11` `wpe.py` | 三同名 `delay` 入口差 0～2 帧且展平次序互异；全局最大功率地板令 `v6/v7` 与 `v8` 分裂；`get_power()` 跨频平均；长静音下 `OnlineWPE` 溢出非有限值 | 移植前先跑递增整数单抽头探针；部署在线 WPE 须增静音冻结与范数上限 |
| 第 7 章 WPE | ESPnet `DNN_WPE` / NeMo `WPEFilter` | ESPnet `forward()` 未消费加载与求解开关且丢弃 `masked_fill()` 返回；NeMo 平方掩码并把上轮残差当新观测再滤 | 跨框架不宜直接复用未换算掩码；在单测中核查奇异输入与多轮迭代轨迹 |
| 第 8 章 BSS | `pyroomacoustics 0.10.0` `bss/*` | `AuxIVA` `init_eig=True` 两麦一源报错；`projection_back` 逐源标量且共轭；`ILRMA` 缩错轴致 `Y` 与 `W@X` 差 `3.739`；`FastMNMF/2` 原地改写 `W0`；`TRINICON` 取模用错轴清零尾部 | 每次传入 `W0.copy()`；对比实现时分别检验回投影公式、输出一致性和非整块长度 |
| 第 8 章 GSS | `pb_bss` `stable_solve` / GPU-GSS `utils.py` | `stable_solve` 以 `zeros_like(B)` 静默将整数右端最小二乘截断为全零；GPU-GSS 全分量最大对数密度平移触发活动后验下溢为全零，且 `bss_iterations_post=1` 弃用活动掩码 | 调用 `stable_solve` 前强制浮点/复数转换并校验残差；GSS 仅在活动支持集内做 log-sum-exp |
| 第 8 章神经 | `TF-GridNet` / `OnlineSpatialNet` / `SGMSE+` / `Stream.FM` / `TF-Locoformer` / `ArrayDPS` / `MeCo` | 静音除零风险；顶层 `forward()` 丢弃流式状态；5/6 元组解包与缺属性冲突；`norm_type` 拼写错与 4D 轴错；真值停止与未消费 `--seed` | 上线前必过四项门禁：全静音输入、未来帧扰动、跨块状态续算与固定随机种子复现 |

### 5.2 离线只读核验与报告复跑入口

以下只读命令均在仓库根目录使用 `.venv` 运行。默认仅向标准输出打印 JSON 而不改写任何文件；仅在显式追加 `--report` 或 `--output` 时，才覆盖对应的 `*_current.json` 当前快照。所有历史报告均保留原字节不变，配套离线单元测试集中在 `tests/` 目录，无需联网或下载大模型权重：

```bash
# 第 6 章：APA 与 AEC 上游原函数核验
.venv/bin/python -m codes.chapters.ch06.examples.audit_upstream_apa
.venv/bin/python -m codes.chapters.ch06.examples.audit_aec_upstream_interfaces

# 第 7 章：nara_wpe / NeMo / ESPnet 契约与长静音溢出边界
.venv/bin/python -m codes.chapters.ch07.examples.audit_upstream_wpe_contracts
.venv/bin/python -m codes.chapters.ch07.examples.audit_wpe_upstream_interfaces
.venv/bin/python -m codes.chapters.ch07.examples.wpe_silence_boundary --upstream

# 第 8 章：BSS/GSS 上游接口与 Stream.FM / TF-Locoformer 静态 AST 审计
.venv/bin/python -m codes.chapters.ch08.examples.audit_separation_upstream_interfaces
.venv/bin/python -m codes.chapters.ch08.examples.audit_upstream_separation_contracts
.venv/bin/python -m codes.chapters.ch08.examples.streamfm_source_audit
.venv/bin/python -m codes.chapters.ch08.examples.tflocoformer_source_audit
```

需要隔离运行 `pyroomacoustics 0.10.0` 方法核验时，将上述第 8 章前两条命令的解释器替换为本机已装 `pyroomacoustics==0.10.0` 的独立虚拟环境即可；工具会在执行前校验原文件摘要与工作树洁净状态，并将“限定实跑”“NumPy 后端提取”与“静态语法树核查”分栏报告。

---

## 6. 复现实验的共同记录表

| 记录组 | 必须写出的内容 | 缺失后不能判断的问题 |
|---|---|---|
| 输入 | 文件摘要、采样率、通道/源数、参考麦、目标定义 | 是否在处理相同任务 |
| 时间 | STFT 窗/帧移、padding、参考延迟、前瞻、块拼接 | 是算法失真还是时移/截断 |
| 状态 | 初始化、跨块保留、冻结、重置、异常恢复 | 能否用于持续录音 |
| 数值 | 精度、下限、加载、停止条件、种子 | 是否由病态矩阵或随机性造成差别 |
| 模型 | 源码提交、配置、权重摘要、预处理 | 能否复现相同网络 |
| 指标 | 取点、活动区间、对齐、排列、输入基线 | 数字是否可比较 |
| 资源 | 硬件、线程、批量、计时范围、峰值内存 | 是否满足目标设备预算 |
| 权利 | 代码、权重、数据、第三方组件的独立许可 | 哪些资产可以使用或分发 |

建议按“解析小例 $\to$ 合成回归 $\to$ 固定公开录音 $\to$ 目标设备长时录音”四级逐步提升复杂度：合成例用于证明实现严格符合所写方程，公开录音用于跨实验室复现对比，真实设备录音用于检验参考取点、晶振时钟偏移、驱动缓冲、扬声器非线性与实际交互。三类证据各司其职，彼此不可替代。
