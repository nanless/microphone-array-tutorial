🌐 **简体中文** ｜ [English](../chapters_en/13_distributed-enhancement.md)

> **第 13 章 · 扩展专题Ⅱ（分布式协同增强）** ｜ [导读首页](00_overview.md) ｜ 上一篇：[第 12 章](12_acoustic-imaging.md) ｜ 下一篇：[第 14 章](14_spatial-wearable-arrays.md) ｜ 按需速查：[附录 A 符号表](16_appendix-symbols-math.md#sec-16-1) · [统一数学工具箱](../deep-dives/math-toolbox.md#card-m02)

---

## 第 13 章：分布式无线阵列与异构多设备神经协同

> **章首导航**
> - **按基础直跳分流**：**初次接触无线分布式阵列的读者**先听 §13.1 的 G10 真实异步手机主听诊台，再沿第一轨顺读 `§13.1`～`§13.9`、§13.11 与 `§13.13`～`§13.15`（标 `[★★ 进阶选读]` 的证明首遍可跳过）；**熟悉 MWF 与实时时钟同步的工程师**可直跳 [§13.6](#sec-13-6)（DANSE 无损子空间定理）、[§13.11](#sec-13-11)（TI-DANSE 与 TI-DANSE$^+$ 树形零增流加速）、[§13.14](#sec-13-14)（主动剪枝与 DASF/F-DASF）及 [§13.15](#sec-13-15)（Online DWACD 闭环同步、异构多设备神经协同与真实基准总表）。
> - **三档参考耗时**：速览 **25 分钟**（听 G10 三部真机异步听诊台并抓图 111、167、112 与对比表）｜ 精读 **75 分钟**（手算白噪/相关噪压缩、盲 DWACD 与抖动去偏）｜ 动手 **120 分钟**（实跑 `toy14` 微玩具与 21 道练习）。
> - **跨章接力棒**：本章承接[第 5 章 §5.5.1](05_beamforming.md#sec-5-5-1) 的多通道维纳滤波与[第 10 章 §10.2](10_engineering-practice.md#sec-10-2) 的晶振漂移基础；本章先讲透无线节点如何只广播单路压缩流却逼近集中式最优性能（DANSE / GEVD-DANSE / $rS$-DANSE$^+$ / TI-DANSE$^+$ / DASF），再打通盲 SRO 跟踪（Online DWACD）、异构多设备置换等变神经架构（TAC / VarArray / UniArray / FlexIO / MN-TANGO）与压缩域盲分离（Compressed BSS）；下一站[第 14 章](14_spatial-wearable-arrays.md)将把这种跨设备极窄带协同带入人头两侧的耳戴与全景可穿戴阵列。

长会议桌上散放着三部消费级智能手机与一台便携会议麦，主讲人坐在一端，投影仪散热风扇就在第一部手机旁持续轰鸣。如果只靠单台设备的本地麦克风，近距离风噪仍会残留；若把全网所有原始通道原样回传给中心主机，无线空口带宽很快被挤满，而各设备独立晶振带来的**采样率偏移（SRO）**几秒内就会把跨设备相位搅散。现代自组织会议系统不仅要回答“经典线性压缩如何以单路广播逼近集中式最优”，还要回答“异构未知设备即插即用时，如何把盲时钟同步、轻量神经掩码与低码率压缩耦合进一条稳定流水线”。

| 阅读轨道 | 对应小节 | 本遍学习目标与时间建议 |
|---|---|---|
| **第一轨 · 经典线性分布式主干（约 45 分钟）** | `§13.1`（先听 G10 三部真机异步听诊）→ `§13.2`～`§13.6`（DANSE 无损压缩定理）→ `§13.7`～`§13.9`（极简算例与零 Oracle 盲 GEVD-DANSE 伪代码）→ `§13.11`（TI-DANSE 与 TI-DANSE$^+$）→ `§13.13`～`§13.15`（三时钟、主动剪枝与完整 DWACD） | 用真实异步手机建立听感直觉，掌握单路压缩无损条件、盲软 VAD 协方差递推、树形零增流加速与闭环 SRO 同步 |
| **第二轨 · 进阶理论与神经前沿（约 45 分钟）** | `§13.10`（$rS$-DANSE$^+$ 反号手算）、`§13.12`（白化 GEVD-MWF）、`§13.14`（DASF 与 F-DASF）、`§13.15` 现代神经与压缩前沿（TAC / FlexIO / MN-TANGO / Compressed BSS 与五大基准） | 贯通经典压缩子空间理论与 2020–2026 异构多设备神经协同、INT8 超轻量化双耳掩码及抖动量化率失真下界 |

| 核心缩写 / 符号 | 含义与全书 `N1–N10` 统一约定 | 本章角色 |
|---|---|---|
| WASN / DANSE | 无线声学传感器网络 / 分布式自适应节点特定信号估计 | 各节点保留本地麦并接收邻居压缩流，输出各自参考声像 |
| MWF / GEVD | 多通道维纳滤波 / 广义特征值分解 | 集中式 LMMSE 标杆与噪声白化低秩目标协方差估计器 |
| TI-DANSE$^+$ / DASF | 树形多支路零增流 DANSE / 分布式自适应信号融合框架 | 保留全部树入边分支提速收敛，并统一 MWF/LCMV/PCA/CCA |
| SRO / DWACD | 采样率偏移（$\rho_{\mathrm{sro}} = (f_d - f_s)/f_s$）/ 动态加权平均相干漂移 | 量化独立晶振速率差，由跨帧复相干斜率无参考盲估频偏 |
| TAC / FlexIO / MN-TANGO | 置换等变跨通道聚合 / 双弹性变麦变人分离 / 量化分布式双耳协同 | 代表现代几何无关神经前端与超低码率神经-线性混合范式 |
| $\vec x_u[k,\ell],\vec v,\mathbf R_{nn},\mathbf T_u$ | 节点 $u$ 本地观测；加性噪声与总噪声协方差；块稀疏投影矩阵 | 严格遵循 `N2`/`N5`/`N7`；麦数 $M_u$、节点数 $U$、广播路数 $Q$、源数 $S$ |

> **适用范围与复现提示**：本章开篇提供零合成、零 Oracle 的 **LibriWASN 3 部真实异步手机主听诊台（G10）**，配套动手微玩具位于 [toy14_distributed_danse_sro.py](../micro_toys/toy14_distributed_danse_sro.py)，纯 NumPy 求解核位于[分布式核心求解模块](../codes/chapters/ch13/core/distributed.py)与[DASF 与同步模块](../codes/chapters/ch13/core/dasf_and_ptp.py)。运行 `.venv/bin/python -m codes.chapters.ch13.chapter13_exercises` 可复算全部 21 道练习，更多实录细则与级联交互体验见[工业实现手册](../codes/chapters/ch00/research/03_industrial_deployment.md)、[全链路交互实验室](../assets/readme/lab/pipeline-lab.html)与[统一数学工具箱](../deep-dives/math-toolbox.md#card-m02)。

<a name="sec-13-1"></a>

### 13.1 先听 30 秒：多个节点为何要交换声音

#### 首屏听诊钩子：真实分布式协同听诊室（G10）

进入矩阵推导之前，请先调低耳机音量，亲耳听一段**零 Oracle、零合成的真实异步多手机主听诊台（听诊组 G10，LibriWASN 16 kHz / 6.0 s，同组共增益 `1.1661` 导出）**。该场景直接取自帕德博恩大学开源 [LibriWASN](https://doi.org/10.5281/zenodo.7960972) 语料的 3 部真实异步智能手机原录（Pixel 7、Xiaomi、Pixel 6a，保留独立晶振 SRO），完整校验指标与许可见[真实听诊室 v3 指标清单](../assets/real_audio_clinic_v3/MANIFEST.json)与[数据溯源声明](../assets/real_audio_clinic_v3/NOTICE.txt)：

| 试听音频（点击播放） | 处理模式与盲测实况（零 Oracle `Rs/Rn`） | 关键实测指标 | 听感与物理诊断 |
|---|---|---|---|
| 1. [节点 1 手机原始远场录音](../assets/real_audio_clinic_v3/audio/g10_libriwasn_node0_raw.wav) | Pixel 7 原始单机拾音（`6.0 s`） | RMS `-20.14 dBFS` ｜ 峰值 `-1.00 dBFS` ｜ **SRMR `16.23 dB`** | 真实房间混响叠加持续电脑风扇底噪，无任何人工标量拼接 |
| 2. [未补偿 SRO 跨设备盲 DANSE](../assets/real_audio_clinic_v3/audio/g10_unsync_danse_collapse.wav) | 3 部手机未同步直接盲 DANSE（$Q=1$，4 轮，盲均值 SPP `0.321`） | RMS `-20.79 dBFS` ｜ 2～6 kHz 相对节点 1 衰减 **`-0.68 dB`** | 独立晶振随时间持续滑移，跨机相位相干性崩塌，高频发虚起梳状染色 |
| 3. [盲 DWACD 同步 + 盲 GEVD-DANSE](../assets/real_audio_clinic_v3/audio/g10_dwacd_sync_blind_danse.wav) | 盲 DWACD 估得跨机 SRO **`-285.67 ppm`**（初偏 `50.4` 采样）与 **`+124.94 ppm`**（初偏 `-47.27` 采样）并重采样对齐，再跑盲软 VAD GEVD-DANSE（$Q=1$，4 轮） | RMS `-22.68 dBFS` ｜ **SRMR `16.23 → 16.42 dB`** | 零真值先验下抑制远场风扇底噪并稳住清晰度，印证“先盲同步再协同”的刚性次序 |

![G10 样本 1：LibriWASN 节点 1 手机原始远场录音波形与语谱图](../assets/real_audio_clinic_v3/plots/g10_libriwasn_node0_raw.webp)

![G10 样本 2：未补偿 SRO 跨设备盲 DANSE 融合晶振漂移退化波形与语谱图](../assets/real_audio_clinic_v3/plots/g10_unsync_danse_collapse.webp)

![G10 样本 3：盲 DWACD 同步与盲软 VAD GEVD-DANSE 协同输出波形与语谱图](../assets/real_audio_clinic_v3/plots/g10_dwacd_sync_blind_danse.webp)

> **动手实跑微玩具与交互实验**：打开终端执行下方命令，可在真实 LibriWASN 三手机录音上即时复现 DWACD 盲 SRO 估计与 $Q=1$ 单路压缩广播，并主动注入两类致命故障（未补偿晶振漂移与写反共轭方向）；随后可在[全链路交互实验室](../assets/readme/lab/pipeline-lab.html)里把前端级联与时钟容限串成闭环体验：
>
> ```bash
> .venv/bin/python micro_toys/toy14_distributed_danse_sro.py --real-wav libriwasn_3phones_3ch.wav
> .venv/bin/python micro_toys/toy14_distributed_danse_sro.py --break sro_uncompensated
> .venv/bin/python micro_toys/toy14_distributed_danse_sro.py --break wrong_cross_conj
> ```

##### 受控单因素 SRO 理想同步机制对照（历史归档组）

为了把“**物理理想同步时的压缩增益上限**”与上方“**真实异步三手机零 Oracle 盲协同**”彻底区分开，这里保留一组**受控单因素 SRO 理想同步机制对照**（16 kHz / 3.6 s，同组共增益导出）。该组设定零晶振漂移与固定已知跨节点声学结构，专门孤立验证单路压缩广播的理论上限，不代表真实异步无线实测：

| 机制对照音频（受控理想同步） | 设定工况 | 理想受控输出 SNR | 教学定位说明 |
|---|---|---:|---|
| 1. [受控对照：节点 1 单麦拾音](../assets/real_audio_clinic/audio/g10_node1_raw.wav) | 节点 1 近风扇单麦基线 | **$-5.76\,\mathrm{dB}$** | 孤立对比基线：近距强机械噪掩蔽人声 |
| 2. [受控对照：本地 2 麦独立 MWF](../assets/real_audio_clinic/audio/g10_local_node_only.wav) | 仅靠本地 $2$ 麦独立滤波 | **$+19.98\,\mathrm{dB}$** | 展示小孔径单机的空间自由度天花板 |
| 3. [受控对照：3 节点理想同步 DANSE](../assets/real_audio_clinic/audio/g10_danse_coop.wav) | 零 SRO 下远端各广播 **$1$ 路** | **$+29.25\,\mathrm{dB}$** | 孤立验证单路压缩的 $+9.27\,\mathrm{dB}$ 理论跨节点上限 |

把上面两张表对照来看，分布式声学增强的物理全貌就立住了。跨设备协作之所以有价值，是因为远端节点既可能更靠近主讲人，也可能紧贴干扰源提供纯净噪声参考；但脱离实验室的理想同步后，把真实无线设备联成一台“跨桌大阵列”，立刻会撞上两堵现实高墙：

1. **空口带宽墙**：把每台设备的全部原始麦克风上传给融合中心，无线流量随总通道数 $\sum_u M_u$ 线性暴涨；
2. **晶振异步墙（SRO）**：没有有线时钟相连的消费级设备，哪怕晶振只差 $100\,\mathrm{ppm}$，两秒内就足以让 $2.4\,\mathrm{kHz}$ 声波转成反相 $180^\circ$，把跨设备波束抵消成高频发虚（硬件时钟与重采样基础见[第 10 章 §10.2](10_engineering-practice.md#sec-10-2)）。

图 111 先把“集中式全通道回传”与“DANSE 本地线性压缩广播”的架构分水岭画清楚。

![图111：分布式声学网络（WASN）与 DANSE 压缩广播拓扑对比](../figures/fig111_wasn_danse_topology.png)

读图 111 抓住核心对比：(a) 集中式架构把全部 $M_u$ 路原始流送往融合中心（FC），数据率与 $\sum_u M_u$ 成正比；(b) **DANSE 压缩广播**让每个节点先把本地 $M_u$ 路麦线性浓缩成少数 $Q$ 路流（$\vec z_u = \mathbf F_u^H\vec x_u$）再广播，发送音频数据率降至原来的 $Q/M_u$，而各节点融合本地麦与邻居压缩流后，在满足 §13.6 无损条件时仍能恢复各自的集中式最优波形。

| 协作层级 | 节点间交换内容 | 输出形态与核心边界 |
|---|---|---|
| 集中式全通道增强 | 全部原始多麦波形或全局互谱 | 融合中心集中求解，高带宽回传且须严密采样同步 |
| 最佳设备选择 | 质量评分与单台选中音频 | 放弃其余落选设备的空间孔径对消能力 |
| **波形级分布式增强（经典主线）** | 经本地线性压缩的 $Q$ 路波形/复谱 | 各节点恢复专属参考声像，须满足压缩子空间与 SRO 同步 |
| **特征/掩码级神经协同（现代扩展）** | 压缩隐特征或 $8$～$32\,\mathrm{kbit/s}$ 软掩码 | 带宽再降一个量级，容忍拓扑变化与适度异步，高频相干对消弱于波形级 |
| 识别文本后融合 | 词元、置信度与时间戳 | 仅拼合转写文本，不产生波形级降噪语音 |

<a name="sec-13-2"></a>

### 13.2 把本地观测与节点参考分别写出来

设网络有 $U$ 个节点，节点 $u$ 含 $M_u$ 支本地麦克风，全网总阵元数 $M = \sum_{u=1}^U M_u$。在固定频点 $k$、帧 $\ell$ 下（后文单频推导省去 $[k,\ell]$），把各节点本地观测 $\vec x_u[k,\ell]\in\mathbb{C}^{M_u\times 1}$ 纵向拼成全局观测向量 $\vec x\in\mathbb{C}^{M\times 1}$。对单目标声源标量 $s$ 与全网加性噪声 $\vec v\in\mathbb{C}^{M\times 1}$：

$$\begin{gathered}
\vec x=[\vec x_1^\top,\ldots,\vec x_U^\top]^\top,\\
\vec x=\vec a s+\vec v,\qquad d_u=c_u s.
\end{gathered}\tag{13-1}$$

其中 $\vec a\in\mathbb{C}^{M\times 1}$ 是声源到全网各麦的声学传递向量，$d_u = c_u s$ 是**节点 $u$ 希望恢复的专属参考声像**（常选节点 $u$ 某支本地参考麦 $r_u$ 的干净声像 $c_u = a_{r_u}$）。在零均值、源噪正交 $\mathbb{E}[s\vec v^H]=\vec 0^H$ 条件下，干源功率 $\phi_s$、总噪声协方差 $\mathbf R_{nn}$ 与全局观测协方差 $\mathbf R_{xx}$ 写为：

$$\begin{aligned}
\phi_s&=\mathbb{E}[|s|^2],\qquad
\mathbf R_{nn}=\mathbb{E}[\vec v\vec v^H],\\
\mathbf R_{xx}&=\mathbb{E}[\vec x\vec x^H]
=\phi_s\vec a\vec a^H+\mathbf R_{nn}.
\end{aligned}\tag{13-2}$$

<a name="sec-13-3"></a>

### 13.3 集中式 MWF 标杆与参考互相关

集中式多通道维纳滤波（MWF）的详细推导已由[第 5 章 §5.5.1](05_beamforming.md#sec-5-5-1) 完整给出（Wirtinger 梯度细节见[数学工具箱 M-08](../deep-dives/math-toolbox.md#card-m08)），此处直接引用其通用均方误差代价与正规方程作为全章标杆。记参考功率 $\phi_{d_u}=\mathbb{E}[|d_u|^2]$、互相关向量 $\vec r_{xd_u}=\mathbb{E}[\vec x d_u^*]$，对**任意给定**权重 $\vec w\in\mathbb{C}^{M\times 1}$（含迭代中途或陈旧权重），真实均方误差为：

$$\begin{aligned}
J_u(\vec w)&=\mathbb{E}\big[|d_u-\vec w^H\vec x|^2\big]\\
&=\phi_{d_u}-2\operatorname{Re}(\vec w^H\vec r_{xd_u})
+\vec w^H\mathbf R_{xx}\vec w.
\end{aligned}\tag{13-3}$$

当 $\mathbf R_{xx}\succ 0$ 时，由[第 5 章 §5.5.1](05_beamforming.md#sec-5-5-1) 维纳—霍夫正规方程得出唯一集中式最优权重 $\vec w_u^\star$ 与最小均方误差下界 $J_u^\star$：

$$\begin{aligned}
\mathbf R_{xx}\vec w_u^\star&=\vec r_{xd_u},\qquad
\vec w_u^\star=\mathbf R_{xx}^{-1}\vec r_{xd_u},\\
J_u^\star&=\phi_{d_u}
-\vec r_{xd_u}^H\mathbf R_{xx}^{-1}\vec r_{xd_u}.
\end{aligned}\tag{13-4}$$

分布式实现中最关键的一条前提是：**不能拿带噪参考麦 $x_{r_u}$ 冒充干净参考 $d_u$**。否则正规方程会退化为 $\mathbf R_{xx}\vec w=\mathbf R_{xx}\vec e_{r_u}$，解出平凡选择向量 $\vec e_{r_u}$，降噪量为零。

实际系统借助软 VAD 或神经掩码分别估计语音段 $\hat{\mathbf R}_{xx}$ 与静音段 $\hat{\mathbf R}_{nn}$，再由目标协方差 $\hat{\mathbf R}_{ss}=\hat{\mathbf R}_{xx}-\hat{\mathbf R}_{nn}$（或 §13.12 的白化 GEVD 低秩重构）取出第 $r_u$ 列 $\vec r_{xd_u}=\hat{\mathbf R}_{ss}\vec e_{r_u}$ 送入求解器。

<a name="sec-13-4"></a>

### 13.4 秩一模型：为什么全网只需共享一维方向？

把单源模型 $d_u=c_u s$ 代入二阶统计，得互相关向量与参考功率：

$$\begin{aligned}
\vec r_{xd_u}&=\mathbb{E}[(\vec a s+\vec v)c_u^* s^*]
=\phi_s c_u^*\vec a,\\
\phi_{d_u}&=\mathbb{E}[|c_u s|^2]=|c_u|^2\phi_s.
\end{aligned}\tag{13-5}$$

记全局最大输出信噪比因子 $q=\vec a^H\mathbf R_{nn}^{-1}\vec a > 0$。将 $\mathbf R_{nn}^{-1}\vec a$ 代入 $\mathbf R_{xx}$ 可展开为：

$$\mathbf R_{xx}(\mathbf R_{nn}^{-1}\vec a)=(\mathbf R_{nn}+\phi_s\vec a\vec a^H)\mathbf R_{nn}^{-1}\vec a=(1+\phi_s q)\vec a.$$

两端同除以 $(1+\phi_s q)$ 并乘以 $\phi_s c_u^*$，便推得节点 $u$ 的集中式最优权重、绝对 MSE 与归一化均方误差（NMSE）：

$$\begin{aligned}
\vec w_u^\star&=\frac{\phi_s c_u^*}{1+\phi_s q}
\mathbf R_{nn}^{-1}\vec a,\\
J_u^\star&=\frac{|c_u|^2\phi_s}{1+\phi_s q},\qquad
\operatorname{NMSE}_u^\star=\frac{J_u^\star}{\phi_{d_u}}
=\frac{1}{1+\phi_s q}.
\end{aligned}\tag{13-6}$$

把式(13-6)拆成三个串联算子，就能看透分布式压缩的几何本质：

$$\vec w_u^\star = \underbrace{\left(\frac{1}{q}\mathbf R_{nn}^{-1}\vec a\right)}_{\vec w_{\mathrm{MVDR}}\text{ 全网同一把空间刀}} \cdot \underbrace{c_u^*}_{\text{节点声像刻度}} \cdot \underbrace{\frac{\phi_s q}{1+\phi_s q}}_{\text{单通道维纳收缩}}.$$

**全网所有节点的最优权重 $\vec w_u^\star$ 都是同一根全局向量 $\mathbf R_{nn}^{-1}\vec a$ 的复标量倍数。** 推广到 $Q$ 个独立目标源（$\vec x=\mathbf A\vec s+\vec v$，节点参考 $\vec d_u=\mathbf E_u^H\mathbf A\vec s$）时，令 $\mathbf B_u=\mathbf R_{ss}\mathbf A_u^H\mathbf E_u\in\mathbb{C}^{Q\times Q}$。只要目标满秩使 $\mathbf B_u,\mathbf B_v$ 非奇异，任意两节点的集中式最优矩阵严格满足线性基底变换关系：

$$\mathbf W_v^\star = \mathbf R_{xx}^{-1}\mathbf A\mathbf B_v = \big(\mathbf R_{xx}^{-1}\mathbf A\mathbf B_u\big)\big(\mathbf B_u^{-1}\mathbf B_v\big) = \mathbf W_u^\star\,\mathbf M_{uv}.$$

把上式按节点行块拆开，可知节点 $u$ 最优解在远端节点 $v$ 处的子块严格等于 $\mathbf W_{u,v}^\star=\mathbf W_{vv}^\star\mathbf M_{vu}$。也就是说，远端节点 $v$ 无需上传全部 $M_v$ 路原始麦，只要传出自己本地最优子块压缩成的 $Q$ 路流，就足以张成全网所有节点所需的全部跨机空间子空间！

另外，比较不同节点的降噪效果应采用**归一化误差 $\operatorname{NMSE}_u$** 而非绝对 $J_u$；否则参考声压大一倍的近麦节点会因 $J_u^\star\propto |c_u|^2$ 被误判为误差大 $4$ 倍（见 [E13-01](#e13-01)）。

<a name="sec-13-5"></a>

### 13.5 压缩后的协方差与有效全局权重

引入无线带宽限制：每个远端节点 $v$ 用压缩矩阵 $\mathbf F_v\in\mathbb{C}^{M_v\times Q}$ 将 $M_v$ 路本地麦浓缩为 $Q$ 路广播 $\vec z_v=\mathbf F_v^H\vec x_v$。节点 $u$ 把自己的 $M_u$ 路本地原始通道与其余 $U-1$ 个节点的广播拼成 $L_u = M_u + (U-1)Q$ 维局部观测 $\tilde{\vec x}_u$，可写作全局向量 $\vec x$ 经块稀疏投影矩阵 $\mathbf T_u\in\mathbb{C}^{M\times L_u}$ 的线性映射：

$$\begin{gathered}
\tilde{\vec x}_u=[\vec x_u^\top,\vec z_{-u}^\top]^\top,\qquad
L_u=M_u+(U-1)Q,\\
\tilde{\vec x}_u=\mathbf T_u^H\vec x,\qquad
\mathbf T_u\in\mathbb{C}^{M\times L_u}.
\end{gathered}\tag{13-7}$$

以 $U=3$ 节点、当前观察节点 $u=1$ 为例，全局观测 $\vec x$ 经块稀疏矩阵 $\mathbf T_1$ 投影为局部观测 $\tilde{\vec x}_1$ 的结构如下（本地块保留恒等映射 $\mathbf I_{M_1}$，远端块仅留 $Q$ 列压缩基 $\mathbf F_2,\mathbf F_3$）：

```text
全局 M 维观测 x         块稀疏压缩矩阵 T_1 (M x L_1)         局部 L_1 维输入
┌─────────┐           ┌─────────┬─────────┬─────────┐         ┌───────────┐
│  x_1    │ M_1       │ I_{M_1} │    0    │    0    │         │ x_1 (原麦)│
├─────────┤           ├─────────┼─────────┼─────────┤         ├───────────┤
│  x_2    │ M_2  ──►  │    0    │   F_2   │    0    │  T_1^H  │ z_2 (Q路) │
├─────────┤           ├─────────┼─────────┼─────────┤   ──►   ├───────────┤
│  x_3    │ M_3       │    0    │    0    │   F_3   │         │ z_3 (Q路) │
└─────────┘           └─────────┴─────────┴─────────┘         └───────────┘
                        M_1 列     Q 列      Q 列              L_1=M_1+2Q
```

![图167：3节点 DANSE 本地压缩广播拓扑、有效全局权重与无线带宽节省对比](../figures/fig167_danse_compression_broadcast.png)

读图 167 看清带宽红利：(a) 3 节点场景中节点 2 与节点 3 各自把本地多麦压缩成 1 路标量 $z_2,z_3$ 广播，节点 1 局部求解 $\vec h_1$ 等效于施加全局权重 $\vec w_{1,\mathrm{eff}}=\mathbf T_1\vec h_1$；(b) 集中式全通道回传路数 $UM_u$ 随每节点麦数线性飙升，而单路 DANSE 始终锁定 $U=3$ 路，当每节点 $M_u=8$ 麦时全网无线带宽直降 **$87.5\%$**。

在固定压缩矩阵 $\mathbf T_u$ 下，节点 $u$ 仅凭局部统计就能写出 $L_u$ 维局部维纳正规方程。只要 $\mathbf R_{xx}\succ 0$ 且 $\mathbf T_u$ 列满秩，$\tilde{\mathbf R}_u$ 即严格正定可逆（零广播退化回退见 [E13-07](#e13-07)）：

$$\begin{aligned}
\tilde{\mathbf R}_u&=\mathbb{E}[\tilde{\vec x}_u\tilde{\vec x}_u^H]
=\mathbf T_u^H\mathbf R_{xx}\mathbf T_u,\\
\tilde{\vec r}_u&=\mathbb{E}[\tilde{\vec x}_u d_u^*]
=\mathbf T_u^H\vec r_{xd_u},\\
\tilde{\mathbf R}_u\vec h_u^\star&=\tilde{\vec r}_u.
\end{aligned}\tag{13-8}$$

把局部权重 $\vec h_u$ 折算回全网 $M$ 支原始麦克风上，得到**有效全局权重（effective global weight）**：

$$\begin{aligned}
\hat d_u&=\vec h_u^H(\mathbf T_u^H\vec x)
=(\mathbf T_u\vec h_u)^H\vec x,\\
\vec w_{u,\mathrm{eff}}&=\mathbf T_u\vec h_u,
\qquad\vec w_{u,\mathrm{eff}}\in\mathbb{C}^{M\times 1}.
\end{aligned}\tag{13-9}$$

编写代码时留意共轭顺序：本地系数 $g_{uv}$ 作用于远端广播 $z_v=\vec f_v^H\vec x_v$ 时，输出为 $g_{uv}^*(\vec f_v^H\vec x_v)=(\vec f_v g_{uv})^H\vec x_v$，远端有效分块是不带共轭的 $\vec f_v g_{uv}$；广播缩放因子会在有效权重中自动抵消（见 [E13-02](#e13-02)）。

<a name="sec-13-6"></a>

### 13.6 DANSE 压缩无损定理：什么时候一分钱性能都不丢？

把 $M$ 路压缩成 $L_u<M$ 路，均方误差究竟增加了多少？令偏差 $\vec e = \mathbf T_u\vec h - \vec w_u^\star$，把 $\vec w = \vec w_u^\star + \vec e$ 代入式(13-3)并展开：

$$\begin{aligned}
J_u(\vec w_u^\star+\vec e)-J_u(\vec w_u^\star)
&=\vec e^H\mathbf R_{xx}\vec e
 +2\operatorname{Re}\!\big(\vec e^H(\mathbf R_{xx}\vec w_u^\star-\vec r_{xd_u})\big).
\end{aligned}$$

由集中式正规方程 $\mathbf R_{xx}\vec w_u^\star=\vec r_{xd_u}$，括号内的一次交叉项恒为零，由此得到超额均方误差的正交分解：

$$\begin{aligned}
J_u(\vec w_u^\star+\vec e)-J_u(\vec w_u^\star)
=\vec e^H\mathbf R_{xx}\vec e\ge 0.
\end{aligned}\tag{13-10}$$

当 $\mathbf R_{xx}\succ 0$ 时，超额误差为零当且仅当 $\vec e=\vec 0$，即**DANSE 压缩无损充要条件**（子空间包含定理）：

$$\vec w_u^\star\in\operatorname{range}(\mathbf T_u).\tag{13-11}$$

**几何直觉与失效边界**：线性压缩把可行解锁进了低维子空间 $\operatorname{range}(\mathbf T_u)$。只要集中式最优权重 $\vec w_u^\star$ 在每个远端节点 $v$ 上的分块都落在广播矩阵 $\mathbf F_v$ 的列空间内，压缩对当前 LMMSE 估计任务就**零性能损失**；一旦同时活跃声源数 $S>Q$ 或远端权重偏出该子空间，哪怕局部方程解得再准，也会硬亏 $\vec e^H\mathbf R_{xx}\vec e > 0$。需要说明的是，“无损”限定在指定目标与二阶统计的 LMMSE 准则下，并不代表能从 1 路压缩流反推出远端全部原始麦波形。

<a name="sec-13-7"></a>

### 13.7 白噪声锚点：两支远端麦何时能合成一路

建立贯穿后文的 2 节点 4 麦锚点（节点 1 含麦 $1,2$，节点 2 含麦 $3,4$）：取 $\vec a=[1,\,0.5,\,2,\,-0.5]^\top$、$\phi_s=1$、$\mathbf R_{nn}=\mathbf I_4$，节点 1 恢复 $d_1=s$（$c_1=1$）。

- **仅本地 2 麦**：局部信噪比 $q_{\mathrm{loc}}=1+0.25=1.25$，最优误差高达 $J_{\mathrm{loc}}=1/(1+1.25)=4/9\approx 0.44$；
- **集中式 4 麦**：全局信噪比 $q=1+0.25+4+0.25=5.5$，代入式(13-6)得最优权重 $\vec w_1^\star=\frac{1}{13}[2,\,1,\,4,\,-1]^\top$，最小误差降至 $J_1^\star=2/13\approx 0.15$（约为纯本地的三分之一）；
- **单路压缩无损验证**：节点 2 不传两路原始波形，只广播 $1$ 路匹配组合 $z_2 = 2x_3 - 0.5x_4$（$\vec f_2=[2,-0.5]^\top$）。因为集中式远端分块 $\frac{1}{13}[4,-1]^\top$ 正好平行于 $\vec f_2$，满足式(13-11)，节点 1 用三维局部输入 $[x_1,x_2,z_2]^\top$ 解得 $\vec h_1^\star=\frac{1}{13}[2,1,2]^\top$，折算回全局精确复原 $\vec w_1^\star$ 与误差 $2/13\approx 0.15$。

<a name="sec-13-8"></a>

### 13.8 相关噪声反例：听不见人声的“噪声探针”也能救命

保持上面所有声源几何不变，仅让远端噪声与本地第 1 麦产生跨节点相关性（如空调管道振动同时传入两台设备）：

$$\mathbf R_{nn}=
\begin{bmatrix}
1 & 0 & 0.2 & 0.8\\
0 & 1 & 0 & 0\\
0.2 & 0 & 1 & 0\\
0.8 & 0 & 0 & 1
\end{bmatrix}.$$

此时集中式 4 麦利用跨节点噪声相干性，把最优解推进到 $\vec w_1^\star=\frac{1}{69}[25,\,4,\,11,\,-24]^\top$，最小 MSE 进一步跌至 $8/69\approx 0.116$。但如果节点 2 仍广播白噪声时的纯语音匹配组合 $z_2=2x_3-0.5x_4$，其与本地噪声 $v_1$ 的互相关 $2(0.2)-0.5(0.8)=0$ 恰好抵消为零，节点 1 的 MSE 停留在 $0.154$，白丢跨节点消噪收益。

把最优远端分块 $[11,-24]^\top$ 拆成“纯目标方向”与“正交阻塞方向”，原因便一目了然：

$$\begin{bmatrix}11\\-24\end{bmatrix}
=8\begin{bmatrix}2\\-0.5\end{bmatrix}
-10\begin{bmatrix}0.5\\2\end{bmatrix}.$$

第二项 $p_2=0.5x_3+2x_4$ 对目标说话人响应精确为零（监听它听不到人声），却与本地噪声 $v_1$ 高度相关（互相关 $1.7$），相当于把远端节点变成了[第 5 章 GSC](05_beamforming.md)里的**分布式纯噪声探针**。节点 2 只需把广播改为融合两者的单路适配流 $z'_2=11x_3-24x_4$，即可再次以 $Q=1$ 恢复集中式下界 $8/69\approx 0.116$。

图 168 对比了“在线自适应 DANSE”与“固定非自适应投影基”在广播维数 $Q$ 上的关键边界。

![图168：分布式压缩维数边界：白噪声单路无损等价与强相关干扰增维恢复](../figures/fig168_distributed_dim_boundary.png)

读图 168 看清两条底线：(a) 白噪声下 $Q=1$ 绿圈线与集中式 8 麦蓝线精确重合（误差 $0.00\,\mathrm{dB}$）；(b) 存在 $K_{\mathrm{int}}=2$ 个强相关干扰时，若发送端不做跨节点自适应、仅用固定子空间基，必须传足 $Q=1+K_{\mathrm{int}}=3$ 路才够到 $10.9\,\mathrm{dB}$ 上限，而在线自适应 DANSE 只需广播 $Q=1$ 路就能收敛到同一上限。

<a name="sec-13-9"></a>

### 13.9 顺序 DANSE：极简两位小数迭代与盲软 VAD 闭环伪代码

远端节点事先并不知道跨节点噪声协方差，如何自动摸索出 $[11,-24]^\top$？[Bertrand 与 Moonen 2010](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf) 的**顺序 DANSE** 采用令牌轮转机制：将节点 $u$ 的局部权重拆为本地块 $\vec f_u\in\mathbb{C}^{M_u\times 1}$ 与远端接收块 $\vec g_u\in\mathbb{C}^{(U-1)\times 1}$，严格区分对外广播 $z_u$ 与自用增强输出 $\hat d_u$：

$$\begin{aligned}
z_u&=\vec f_u^H\vec x_u,\\
\hat d_u&=\vec f_u^H\vec x_u+\vec g_u^H\vec z_{-u}.
\end{aligned}\tag{13-12}$$

**为何不能把完整输出 $\hat d_u$ 广播出去？** 把混有邻居广播的 $\hat d_u$ 再发回全网，就像两台开着免提外放的电话彼此凑近，声音在节点间循环回流形成反馈振荡；只发纯粹本地投影 $z_u=\vec f_u^H\vec x_u$ 才能守住无环子空间结构。

#### 30 秒极简 2 节点 4 麦两位小数 DANSE 迭代口算例

沿用 §13.7 白噪声 2 节点 4 麦模型，取 $\vec a=[1,\,0.5,\,2,\,-0.5]^\top$、节点 1 目标 $d_1=s$、节点 2 目标 $d_2=2s$，两节点最初各发第 1 支麦 $\vec f_1^{(0)}=\vec f_2^{(0)}=[1,0]^\top$。按 $1\to 2\to 1$ 轮转，用两位小数追踪每一步的权重与真实 NMSE：

| 轮转步骤 | 活动节点与动作 | 新广播滤波器 $\vec f_u$ | 节点 1 实时生效权重 $\vec w_{1,\mathrm{eff}}$ | 节点 1 NMSE | 节点 2 NMSE |
|---|---|---|---|---:|---:|
| 初始 | 仅本地 2 麦独立滤波 | $\vec f_1=[1,0]^\top,\;\vec f_2=[1,0]^\top$ | $[0.44,\,0.22,\,0,\,0]^\top$ | $0.44$ | $0.19$ |
| 第 1 步 | 激活节点 1（收 $z_2=x_3$） | $\vec f_1^{(1)}=[0.16,\,0.08]^\top$ | $[0.16,\,0.08,\,0.32,\,0]^\top$ | **$0.16$** | $0.19$ |
| 第 2 步 | 激活节点 2（收新 $z_1$） | $\vec f_2^{(2)}=[0.62,\,-0.15]^\top$ | 节点 1 仍用旧接收权 $g_1=0.32$ 乘新 $z_2$：<br>$[0.16,\,0.08,\,0.20,\,-0.05]^\top$ | **$0.22$（瞬态反弹）** | **$0.15$（已最优）** |
| 第 3 步 | 再激活节点 1（重算 $g_1=0.50$） | $\vec f_1^{(3)}=[0.15,\,0.08]^\top$ | $[0.15,\,0.08,\,0.31,\,-0.08]^\top$ | **$0.15$（已最优）** | **$0.15$（已最优）** |

看第 2 步那行高亮数字就能躲开实时开发的典型暗坑：**节点 2 刚切换新广播、节点 1 尚未重算接收系数 $g_1$ 的空档期，节点 1 的实时 NMSE 会从 $0.16$ 暂时反弹至 $0.22$**，直到第 3 步把 $g_1$ 调成 $0.50$ 才双双落定集中式最优下界 $2/13\approx 0.15$。

##### 零 Oracle 盲软 VAD 局部协方差递推与低秩 GEVD-DANSE 闭环伪代码

真实无线节点永远拿不到全知矩阵 $\mathbf R_{xx}$ 或导向矢量 $\vec a$。节点 $u$ 在本地只能看到自己的 STFT 帧 `X_local_frames`、邻居发来的压缩广播帧 `Z_neigh_frames`，以及由前端能量或轻量模型估得的软语音活跃后验 `vad_prob` $p[\ell]\in[0,1]$。下方纯 NumPy 闭环伪代码展示单节点的完整盲估计与更新流程（采用严格软 VAD 凸组合防语音段噪声协方差衰减，并经 Cholesky 白化 GEVD 杜绝 $\hat{\mathbf R}_{xx}-\hat{\mathbf R}_{nn}$ 非半正定崩溃）：

```python
import numpy as np

def danse_node_step_blind(
    X_local_frames, Z_neigh_frames, vad_prob, F_u_prev,
    lam_x=0.95, lam_n=0.98, R_tilde_xx=None, R_tilde_nn=None, eps_dl=1e-4,
):
    """节点 u 单频点盲软 VAD GEVD-DANSE 更新（零 Oracle Rs/Rn）"""
    X_tilde = np.vstack([X_local_frames, Z_neigh_frames])      # [L_u, T_blk]
    L_u, T_blk = X_tilde.shape
    M_u, Q = X_local_frames.shape[0], F_u_prev.shape[1]
    if R_tilde_xx is None:
        R_tilde_xx = eps_dl * np.eye(L_u, dtype=np.complex128)
        R_tilde_nn = eps_dl * np.eye(L_u, dtype=np.complex128)
    # 1. 严格软 VAD 凸组合递推局部观测与噪声协方差（杜绝语音段 R_nn 衰减）
    for t in range(T_blk):
        xt = X_tilde[:, t:t + 1]
        outer = xt @ xt.conj().T
        p = float(vad_prob[t])
        alpha_x = (1.0 - lam_x) * p
        alpha_n = (1.0 - lam_n) * (1.0 - p)
        R_tilde_xx = (1.0 - alpha_x) * R_tilde_xx + alpha_x * outer
        R_tilde_nn = (1.0 - alpha_n) * R_tilde_nn + alpha_n * outer
    # 2. 噪声 Cholesky 白化 + 前 Q 阶广义特征模态低秩重构
    tr_scale = max(float(np.trace(R_tilde_nn).real) / L_u, 1e-12)
    R_nn_reg = R_tilde_nn + eps_dl * tr_scale * np.eye(L_u)
    L_chol = np.linalg.cholesky(R_nn_reg)
    L_inv = np.linalg.inv(L_chol)
    M_white = L_inv @ R_tilde_xx @ L_inv.conj().T
    eigvals, eigvecs = np.linalg.eigh(0.5 * (M_white + M_white.conj().T))
    idx = np.argsort(eigvals)[::-1][:Q]
    lam_q = np.maximum(eigvals[idx], 1.0 + 1e-6)
    U_q = eigvecs[:, idx]
    Q_mat = L_chol @ U_q
    W_tilde = (L_inv.conj().T @ U_q) @ np.diag(1.0 - 1.0 / lam_q) @ Q_mat[:Q, :].conj().T
    F_u_new = W_tilde[:M_u, :]                                 # 仅向外广播本地子块
    d_hat_u = W_tilde.conj().T @ X_tilde
    return d_hat_u, F_u_new, R_tilde_xx, R_tilde_nn
```

该盲闭环配合前置 DWACD 时钟对齐，正是 §13.1 中 LibriWASN 三部真实异步手机听诊台（G10）背后的实际算法骨架。在已知精确协方差的受控理论验证中，8 轮令牌轮转同样可让 §13.8 的跨节点相关噪声 MSE 由 $0.1538 \to 0.1251 \to 0.1159$，精确收敛至集中式最优 $8/69$（详见[分布式核心求解模块](../codes/chapters/ch13/core/distributed.py)）。

![图65：集中式、本地与压缩方向的误差分解](../figures/fig65_distributed_compression.png)

图 65 展示白噪声与相关噪声六种固定权重方案的 NMSE 分解（橙柱目标失真、蓝斜纹柱残余噪声、白菱形为 16 位稳窗实测验证）：(a) 白噪声下正确单路压缩与集中式 $0.154$ 持平；(b) 相关噪声下沿用旧方向停在 $0.154$，改用融合阻塞探针的适配单路压缩立刻恢复集中式下界 $0.116$。

<a name="sec-13-10"></a>

### 13.10 顺序、同时、松弛与异步协议的收敛边界

为什么顺序轮转能保证收敛，而让全部节点同时切换广播反而可能振荡发散？

1. **顺序轮转收敛机理 `[★★ 进阶选读]`**：把各节点目标除以各自参考尺度 $c_u$ 后，所有节点都在极小化**同一张**严格凸二次碗面 $J_s(\tilde{\vec w})=\mathbb{E}[|s-\tilde{\vec w}^H\vec x|^2]$；上一轮最优解总落在当前活动节点的压缩子空间 $\operatorname{range}(\mathbf T_u^{(i)})$ 内，因此共享代理代价严格单调不增，不动点处拼出完整集中式方程 $\mathbf R_{xx}\tilde{\vec w}^\circ=\vec r_{xs}$（要求 $\mathbf R_{xx}\succ 0$、$Q=S$ 且广播不塌缩为零）。
2. **同时更新（Jacobi）与简化松弛**：全网同时用旧广播求解再一起切换，好比两人在走廊迎面让路却同时朝同一侧迈步——强耦合下无松弛（$\alpha=1$）会按负特征值剧烈震荡发散（见 [E13-14](#e13-14)）。工程常引入阻尼步长 $0<\alpha_i\le 1$ 做简化凸混合：

$$\begin{aligned}
\vec f_u^{i+1}
&=(1-\alpha_i)\vec f_u^i+\alpha_i\vec f_{u,\mathrm{new}}.
\end{aligned}\tag{13-13}$$

3. **带基底对齐的可证明收敛协议 $rS$-DANSE$^+$ `[★★ 进阶选读]`**：若旧广播恰巧与新解反号（$-s$ 对 $+s$），直接半步相加会抵消归零。[Bertrand 与 Moonen 2010 Part II](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf) 在混合前先用纯广播辅助方程 $\hat{\mathbf G}_u^{i+1}=\mathbf R_{zz,i}^{-1}\mathbf R_{zd_u,i}$ 抽出自对齐子块 $\mathbf G_{uu}^{i+1}$，把旧广播旋转缩放到与新解一致的坐标系后再做松弛混合：

$$\begin{aligned}
\mathbf F_u^{i+1}
&=(1-\alpha_i)\mathbf F_u^i\mathbf G_{uu}^{i+1}
+\alpha_i\mathcal F_u(\{\mathbf F_v^i\}).
\end{aligned}\tag{13-14}$$

在精确统计、$Q=S$ 与每轮辅助阵满秩前提下，确定性递减步长满足以下三条 Robbins–Monro 准则即保证收敛（[E13-15](#e13-15)）：

$$\begin{gathered}
\alpha_i\in(0,1],\\
\lim_{i\to\infty}\alpha_i=0,\\
\sum_{i=0}^{\infty}\alpha_i=\infty.
\end{gathered}\tag{13-15}$$

**基底翻转抵消手算锚点与 $rS$-DANSE$^+$ 消歧机理**

考虑极简 $U=2, Q=1$ 标量反号场景：设第 $i$ 轮节点 1 广播 $z_1^i = +w_1 x_1$，第 $i+1$ 轮因符号自由度翻转算得新方向 $\hat w_1^{i+1} = -w_1$（与 $+w_1$ 张成完全相同的一维子空间，仅差负号）。若套用式(13-13)直接取 $\alpha_i = 0.5$ 平均，得到 $f_1^{i+1} = 0.5 w_1 + 0.5(-w_1) = 0$，**广播信号瞬间抵消归零**！而在 $rS$-DANSE$^+$ 中，辅助方程估出自对齐系数 $G_{11}^{i+1}=-1$：

- 按式(13-14)将旧基对齐到新解坐标系，得 $0.5(w_1\cdot(-1)) + 0.5(-w_1) = -w_1$；
- 等价地，也可右乘 $(G_{11}^{i+1})^{-1}$ 将新解对齐回旧基坐标系，得 $0.5 w_1 + 0.5((-w_1)/(-1)) = +w_1$。

两种写法仅差一个非零全局标量，均把反号抵消风险彻底清零。图 169 并排对比了四种协议的收敛轨迹：顺序轮询（蓝实线）单调逼近；强耦合无松弛同时更新（红虚线）过冲发散；带基底对齐与递减步长的 $rS$-DANSE$^+$（绿点划线）与异步 $rA$-DANSE$^+$（橙点线）平稳收敛。需要牢记：**参数更新异步（$rA$-DANSE$^+$）依然要求底层音频采样时钟严格同步**，且单节点更新过稀导致有效步长之和有限时仍会停滞。

![图169：分布式 DANSE 四种更新协议的超额均方误差收敛轨迹与稳定性条件](../figures/fig169_danse_update_convergence.png)

<a name="sec-13-11"></a>

### 13.11 多目标、网络拓扑与树形 TI-DANSE

#### 树形逐跳求和与发送端逆变换规范化（TI-DANSE）

全连接网络中节点 $u$ 的局部维数 $L_u=M_u+(U-1)Q$ 随节点数线性膨胀，单机分解开销按 $O(U^3)$ 暴增，点对点无线单播链路数更按 $O(U^2)$ 扩张。在无环生成树 $\mathcal T=(\mathcal V,\mathcal E)$ 上，[Szurley 等 2017（TI-DANSE）](https://homes.esat.kuleuven.be/~abertran/reports/15-87.pdf) 让每条有向边 $(v\to u)$ 严格遵循**去自环部分和递推**，避免音频在树边来回累加引发无限回声自环：

$$\vec\eta_{v\to u} = \vec z_v + \sum_{w\in\mathcal N_v\setminus\{u\}}\vec\eta_{w\to v}, \qquad \vec z_{-u,\mathrm{sum}} = \sum_{v\in\mathcal N_u}\vec\eta_{v\to u} = \sum_{v\neq u}\vec z_v.$$

全网每帧仅需 $2(U-1)$ 条有向消息（见 [E13-16](#e13-16)），每个节点的局部维数恒定锁定在 $M_u + Q$。为让各节点在树上直接相加时不混尺度，节点 $u$ 发送前先将本地块 $\mathbf F_u$ 右乘 $\mathbf G_u^{-1}$（数值实现加对角加载 $\mathbf P_u = \mathbf F_u(\mathbf G_u + \varepsilon_{\mathrm{dl}}\mathbf I_Q)^{-1}$ 防远距节点 $\|\mathbf G_u\|\to 0$ 引发数值爆炸），把本地贡献对齐到统一全局坐标系：

$$\begin{aligned}
\hat{\vec d}_u
&=\mathbf F_u^H\vec x_u
  +\mathbf G_u^H\sum_{v\ne u}\vec z_v
 =\mathbf G_u^H\!\left(
  \mathbf G_u^{-H}\mathbf F_u^H\vec x_u
  +\sum_{v\ne u}\vec z_v\right),\\
\vec z_u
&=\mathbf P_u^H\vec x_u,\qquad
\mathbf P_u=\mathbf F_u\mathbf G_u^{-1}.
\end{aligned}\tag{13-16}$$

##### TI-DANSE$^+$（IEEE TSIPN 2026）：保留入边支路零增流加速与协方差基底切换

经典 TI-DANSE 把全部邻居来流强行压成一个总和 $\vec z_{-u,\mathrm{sum}}$，等于把全网其余 $U-1$ 个节点捆绑在同一个增益 $\mathbf G_u$ 上，收敛轮数明显慢于全连接 DANSE。Didier 等（[IEEE TSIPN 2026](https://doi.org/10.1109/TSIPN.2026.3674663)，[arXiv:2506.02797](https://arxiv.org/html/2506.02797v2)）指出一个关键事实：**节点 $u$ 在物理链路上本就是分别从 $|\mathcal N_u|$ 条独立树边收到部分和 $\{\vec\eta_{v\to u}\}_{v\in\mathcal N_u}$ 的**，收到后再手动相加白白丢弃了 $|\mathcal N_u|-1$ 组空间自由度！

**TI-DANSE$^+$ 在树边音频流量零增加的前提下完成两项改进**：

1. **保留全部邻居入边分支**：更新节点 $u$ 直接拼接本地麦与所有 $|\mathcal N_u|$ 条入边部分和，局部维数扩展为 $M_u + |\mathcal N_u|Q$：

$$\tilde{\vec x}_u^+ = \big[\vec x_u^\top,\;\vec\eta_{v_1\to u}^\top,\;\dots,\;\vec\eta_{v_{|\mathcal N_u|}\to u}^\top\big]^\top, \qquad \mathbf H_u^+ = \big[\mathbf W_{uu}^\top,\;\mathbf G_{u,v_1}^\top,\;\dots,\;\mathbf G_{u,v_{|\mathcal N_u|}}^\top\big]^\top.$$

求解局部正规方程后，节点 $u$ 仅向各子树回传极小的 $Q\times Q$ 尺度对齐矩阵 $\mathbf G_{u,v_j}$（子树内节点同步右乘 $\mathbf P_k\leftarrow \mathbf P_k\mathbf G_{u,v_j}$），同时自身直接置 $\mathbf P_u\leftarrow \mathbf W_{uu}$。

2. **协方差基底平滑切换免冷启动**：当子树应用新对齐矩阵 $\mathbf G_{u,v_j}$ 时，入边流切换为 $\vec\eta'_{v_j\to u}=\mathbf G_{u,v_j}^H\vec\eta_{v_j\to u}$。无需丢弃历史快拍重估，在本地用块对角阵 $\mathbf C_{\mathrm{coord}}=\operatorname{blkdiag}(\mathbf I_{M_u},\mathbf G_{u,v_1},\dots)$ 直接执行线性坐标更新 $\tilde{\mathbf R}_{xx,u}^{\mathrm{new}}=\mathbf C_{\mathrm{coord}}^H\tilde{\mathbf R}_{xx,u}^{\mathrm{old}}\mathbf C_{\mathrm{coord}}$（与 §13.13 式(13-20)同源），收敛速度大幅逼近全连接 DANSE。

**树形拓扑失效边界**：若网络退化为直径 $D_{\mathcal T}=U-1$ 的长链，每跳引入一帧转发延迟（5 跳在 $16\,\mathrm{ms}$ 帧移下即增 $80\,\mathrm{ms}$ 端到端异步时延）；无线节点掉电断边时须立即触发最小生成树重建与受影响支路统计隔离。

图 170 对照了三种主流 WASN 拓扑的通信链路、跳数延迟与局部求解维数：

![图170：无线声学传感器网络三种拓扑的链路带宽、跳数延迟与局部维数对照](../figures/fig170_wasn_topology_comm_latency.png)

读图 170 选型一目了然：(a) **全连接完全图**仅 1 跳延迟最低，但单播链路数 $O(U^2)$、局部维数 $M_u+(U-1)Q$ 随节点暴涨；(b) **星形中心汇聚**通过完整双向链路连接中心 FC 与各外围节点，链路数降至 $U-1$、跳数为 2 跳，但中心 FC 存在单点拥塞瓶颈；(c) **树形 TI-DANSE / TI-DANSE$^+$** 借上行累加与下行回传仅需 $2(U-1)$ 条消息，分别将局部维数控制在 $M_u+Q$ 与 $M_u+|\mathcal N_u|Q$。

#### 多目标广播维数门槛：$S$ 个独立源至少传 $Q=S$ 路

当空间存在 $S$ 个独立目标（$\vec x=\mathbf A\vec s+\vec v$）且各节点希望恢复 $Q$ 维目标声像 $\vec d_u=\mathbf B_u\vec s$ 时，无损条件推广为矩阵列空间包含 $\operatorname{range}(\mathbf W_u^\star)\subseteq\operatorname{range}(\mathbf T_u)$。用四麦双源正交传递矩阵即可验证（见 [E13-06](#e13-06)）：

$$\mathbf A=\begin{bmatrix}
1 & 0\\
0 & 1\\
1 & 1\\
1 & -1
\end{bmatrix}.\tag{13-17}$$

四麦集中式估计 $s_1,s_2$ 的最优 MSE 均为 $1/4=0.25$（仅节点 1 本地双麦均为 $0.50$）。若节点 2 只发 1 路和信号 $x_3+x_4=2s_1+v_3+v_4$，则 $s_2$ 正负相消归零、MSE 停在 $0.50$；必须增至 $Q=2$ 路同时发和信号与差信号 $x_3-x_4$，才能让两路同时恢复 $0.25$。

<a name="sec-13-12"></a>

### 13.12 GEVD 低秩重构与 DANSE 家族前沿扩展

#### 噪声白化 GEVD-MWF：根治相减负特征值 `[★★ 进阶选读]`

用有限帧语音协方差直接减去静音协方差（$\hat{\mathbf R}_{xx}-\hat{\mathbf R}_{nn}$）极易出现负特征值，且满秩噪声涨落会淹没低秩语音。**广义特征值分解（GEVD）**先用 $\mathbf W_n=\mathbf R_{nn}^{-1/2}$ 把各向异性噪声椭球白化成标准单位球，使白化总协方差 $\mathbf C=\mathbf W_n\mathbf R_{xx}\mathbf W_n$ 的广义特征值满足 $\lambda_1\ge\cdots\ge\lambda_M\ge 1$，有限样本下小于 $1$ 的特征值截断至 $1$。

仅保留前 $S$ 个主白化特征向量 $\mathbf V_S=[\vec v_1,\ldots,\vec v_S]$，即可得到低秩 **GEVD-MWF** 闭式滤波算子（[Serizel 等 2014；Hassani 等 2016](https://ftp.esat.kuleuven.be/SISTA/abertran/reports/GEVD_DS_TSP2016.pdf)）：

$$\begin{aligned}
\mathbf W_n&=\mathbf R_{nn}^{-1/2},\qquad
\mathbf C=\mathbf W_n\mathbf R_{xx}\mathbf W_n,\qquad
\mathbf C\vec v_j=\lambda_j\vec v_j,\\
\mathbf W_{\mathrm{GEVD}}^H
&=\mathbf R_{nn}^{1/2}\mathbf V_S
  \operatorname{diag}\!\left(1-\frac{1}{\lambda_1},\ldots,1-\frac{1}{\lambda_S}\right)
  \mathbf V_S^H\mathbf R_{nn}^{-1/2}.
\end{aligned}\tag{13-18}$$

从右向左代读式(13-18)：白化观测 → 投影至 $S$ 维主目标子空间 → 逐维施加维纳收缩 $1-1/\lambda_j$ → 映回原物理麦克风坐标（取第 $r_u$ 列即参考麦权重）。数值实现中常用 Cholesky 下三角白化 $\mathbf R_{nn}=\mathbf L\mathbf L^H$ 替代矩阵平方根，两者酉相似、特征值严格相同（见[数学工具箱 M-06](../deep-dives/math-toolbox.md#card-m06)）。将其直接代入节点 $u$ 的 $L_u\times L_u$ 局部压缩协方差对 $(\hat{\tilde{\mathbf R}}_{xx,u},\hat{\tilde{\mathbf R}}_{nn,u})$，就构成 §13.9 伪代码所执行的 **GEVD-DANSE**。在二阶相关噪声算例（$\vec a=[1,2]^\top,\;\phi_s=1$，详见 [E13-17](#e13-17)）：

$$\mathbf R_{nn}=\begin{bmatrix}1 & 1/2\\1/2 & 1\end{bmatrix},\tag{13-19}$$

Cholesky 白化可得广义特征值 $\lambda_1=5,\;\lambda_2=1$，两种路线均精准给出最优干源权重 $[0,\,2/5]^\top$ 与最小 MSE $0.20$（因第 2 麦已构成充分统计量）。

#### DANSE 家族前沿扩展路线选型表

| 扩展方法 | 改变的核心环节 | 工程适用场景与边界 |
|---|---|---|
| **GEVD-DANSE**（Hassani 等 2016） | 局部压缩空间先做式(13-18)低秩重构再更新 | 小快拍强噪声下稳健；截断秩低于真源数会损伤语音 |
| **SRO 感知 DANSE**（Didier 等 2023，[arXiv:2211.02489](https://arxiv.org/html/2211.02489v2)） | 嵌入盲 SRO 估计与 WOLA 整滑移加相位补偿 | 无硬件锁相无线自组网必选；丢包与跳变须配门控 |
| **Distributed WPE**（Yang 等 2023，[arXiv:2312.03034](https://arxiv.org/abs/2312.03034)） | 将多通道预测去混响推广到分布式低带宽网络 | 强混响大厅会议中置入波束前端，抑制长尾反射 |
| **TI-GEVD-DANSE**（EUSIPCO 2024，[arXiv:2407.14172](https://arxiv.org/abs/2407.14172)） | 树形拓扑下共享坐标系执行分布式 GEVD 低秩过滤 | 大规模多跳高噪网络，需维护跨边正交尺度一致性 |
| **TI-DANSE$^+$ / TI-dMWF**（Didier 等 2025–2026，[arXiv:2506.02797](https://arxiv.org/html/2506.02797v2) / [arXiv:2607.05561](https://arxiv.org/abs/2607.05561)） | 保留全部入边分支部分和 + 协方差坐标平滑切换；或两趟树非迭代求解 | 多跳会议网零增流提速；换根或断边须隔离新旧统计 |

> **前沿动态指针**：针对全局源与严格局部源二分假设下的非迭代两趟树求解等近期预印本进展，统一收录并滚动核验于[活体生态年鉴分布式阵列前沿追踪](../ecosystem/frontiers.md#sec-wasn-frontiers)。

此外，在约束波束（MVDR/LCMV）、分布式 PCA/CCA 等更广任务中，KU Leuven 提出的 **DASF 统一框架**（详见 §13.14 式(13-21)与 [E13-20](#e13-20)）将上述信号广播算法收归同一套子空间投影模板；注意区分“信号广播范式（DANSE/DASF，用于波形级协同）”与“参数融合范式（Diffusion LMS，仅交换标量参数/DOA 共识，无法构成跨节点空间内积）”。

<a name="sec-13-13"></a>

### 13.13 有限 WOLA：三时钟节拍与广播版本坐标变换

落到连续实时音频流时，系统通过加权重叠相加（WOLA，COLA 条件见[第 0 章 §0.2.4](00_math-foundations.md#sec-0-2-4)）逐帧处理。在线流式架构里，“本地帧节拍”“广播更新生效”与“远端 SRO/丢包”是**三条彼此错开的时间轴**，图 112 将三时钟协同与断流回退机制一次画明。

![图112：分布式三时钟节拍、SRO 相位漂移与丢包回退时间轴](../figures/fig112_distributed_three_clocks.png)

读图 112 盯紧三条轨道：① **时钟 1（本地 WOLA 帧节拍）**驱动固定分析—合成硬截止边界；② **时钟 2（广播更新与生效）**在 $t_{\mathrm{upd}}$ 算出新权重后先暂存，推迟到下一帧边界 $t_{\mathrm{apply}}$ 统一生效以防帧内咔哒跳变，并锚定“缓存最新接收权重 $\vec h_u$”区间；③ **时钟 3（远端 SRO 与丢包）**随 $\Delta t=\rho_{\mathrm{sro}} t$ 缓慢漂移，遇无线丢包缺口时本地立刻无阻塞切回本地 MWF，链路恢复后经 SRC 重对齐贴回本地帧边界再重入协同。

**广播改版后，旧统计必须先换坐标**：哪怕声场完全平稳，远端一旦把广播增益翻倍，新旧协方差就处于不同坐标系——若直接拿遗忘因子混平均，矩阵依然正定零报错，真实物理误差却会暗中抬升（[E13-18](#e13-18)）。只要新旧输入满足已知可逆线性变换 $\vec y'=\mathbf C\vec y$ 且参考目标 $d'=d$ 不变，旧协方差、互相关与接收权重须按坐标变换律同步搬移后再续算：

$$\begin{aligned}
\vec y'&=\mathbf C\vec y,\qquad d'=d,\\
\mathbf R'&=\mathbf C\mathbf R\mathbf C^H,\qquad
\vec p'=\mathbf C\vec p,\qquad
\vec h'=\mathbf C^{-H}\vec h.
\end{aligned}\tag{13-20}$$

若新广播切换到了旧压缩流未覆盖的全新正交维度，旧统计无法可逆找回新方向，须分批重估。同时，无线间歇丢包时不应在互异时间窗上分别拼凑不同通道对的相关系数（逐对正定拼成整阵仍可能出现负特征值令 Cholesky 崩溃），协方差只能在“全通道同时有效且同属同一广播版本”的完整快拍上累加。

<a name="sec-13-14"></a>

### 13.14 主动节点选择、拓扑剪枝、预算与 DASF 统一框架

#### 1. 主动节点选择与拓扑剪枝（什么节点该留，什么节点该踢？）

在动辄 $10$～$20$ 台设备的真实会议室或开放办公区里，盲目把所有节点全接入协同网络不仅浪费空口带宽与电量，还会因为远端低信噪比、高丢包或强混响节点的统计估计方差拖累主节点。工程系统因此引入**主动节点选择与动态拓扑剪枝**策略：

- **效用驱动的节点准入与剪枝**：节点 $u$ 评估候选邻居 $v$ 带来的增量输出信噪比 $\Delta\mathrm{SNR}_{u\leftarrow v}$ 或广义特征值跃升 $\Delta\lambda_1$；若新增一条无线广播链路换来的降噪增益低于门限（如 $<1.0\,\mathrm{dB}$），或该链路丢包率与 SRO 残差超标，便将其剪枝出协作子集，既保降噪又把空口能耗压低。
- **全连接掉线缩维与重连“零权重旁听席”热启动**：远端节点 $q$ 掉线或被主动剪枝时，无需重置全网统计，只需从局部协方差 $\tilde{\mathbf R}_{xx,u}$ 与 $\tilde{\mathbf R}_{nn,u}$ 中删去对应 $\vec z_q$ 的 $Q$ 行 $Q$ 列，抽取正定主子阵并以不变的本地参考索引 $r_u^{\mathrm{loc}}$ 直接求解缩维正规方程 $\vec h_u^{\mathrm{red}}=(\tilde{\mathbf R}_{xx,u}^{\mathrm{red}})^{-1}\tilde{\mathbf R}_{ss,u}^{\mathrm{red}}\vec e_{r_u^{\mathrm{loc}}}$，平滑过渡到剩余协作网（2 节点即自动回退纯本地 MWF）。反之，新节点入网或重连时，在协方差右下角拼入独立正定对角块 $\sigma_0^2\mathbf I_Q$（总协方差与噪声协方差新块相同、互协方差块为零），使其入网瞬间目标协方差新块为零、接收权重精确为零——宛如安排一张“**零权重旁听席**”，不惊动正在输出的音频，待互协方差稳步累积后自然并网。（树形 TI-DANSE 断边则须先触发最小生成树重构。）

#### 2. DASF 统一压缩子空间模板 `[★★★ 专题深化]`

除无约束 MWF 外，[Musluoglu 等 2023（DASF）](https://doi.org/10.1109/TSP.2023.3277738) 证明：只要集中式目标 $\varphi$ 与约束 $\eta_j$ 仅通过线性滤波输出 $\mathbf W^H\vec x$ 及确定性线性投影 $\mathbf W^H\mathbf B_k$ 依赖全局矩阵 $\mathbf W\in\mathbb{C}^{M\times R}$，将 $\mathbf W=\mathbf T_u\mathbf H_u$ 代入便可在每个节点导出**形式完全同构**的缩维子问题。下面同时列出一般形式以及 $R=1$、含 $P$ 重线性约束 $\mathbf C_{\mathrm c}^H\vec w=\vec g_{\mathrm c}$ 的 DASF-LCMV 特例：

$$\begin{aligned}
\min_{\mathbf H_u\in\mathbb{C}^{L_u\times R}}\;&
\varphi\big(\mathbf H_u^H\tilde{\vec x}_u,\;\mathbf H_u^H\tilde{\mathbf B}_{0,u}\big),\qquad
\text{s.t.}\;\eta_j\big(\mathbf H_u^H\tilde{\vec x}_u,\;\mathbf H_u^H\tilde{\mathbf B}_{j,u}\big)\le 0,\\
\text{LCMV 特例}\quad
\min_{\vec h_u}\;&\vec h_u^H(\mathbf T_u^H\mathbf R_{nn}\mathbf T_u)\vec h_u,\qquad
\text{s.t.}\;(\mathbf T_u^H\mathbf C_{\mathrm c})^H\vec h_u=\vec g_{\mathrm c}.
\end{aligned}\tag{13-21}$$

下表给出 DASF 统一母体覆盖六大经典阵列算法的精确物理映射：

| 目标阵列算法 | 全局观测 $\vec x$ | 确定性约束块 $\mathbf B$ | 目标函数 $\varphi$ | 约束 $\eta_j$ |
|---|---|---|---|---|
| **MWF / DANSE** | 含噪多麦 $\vec x$ | 目标参考选通 | $\mathbb{E}[\|\vec d-\mathbf W^H\vec x\|_2^2]$ | 无 |
| **MVDR** | 噪声观测 $\vec v$ | 导向矢量 $\vec a\in\mathbb{C}^{M\times 1}$ | $\vec w^H\mathbf R_{vv}\vec w$ | $\vec w^H\vec a=1$ |
| **LCMV** | 干扰加噪 $\vec v$ | 约束矩阵 $\mathbf C_{\mathrm c}=[\vec a,\vec b_1,\dots]$ | $\vec w^H\mathbf R_{nn}\vec w$ | $\vec w^H\mathbf C_{\mathrm c}=\vec g_{\mathrm c}^H$ |
| **GEVD / Max-SNR** | 混合 $\vec x$ 与噪声 $\vec v$ | 无 | $-\operatorname{tr}((\mathbf W^H\mathbf R_{vv}\mathbf W)^{-1}(\mathbf W^H\mathbf R_{xx}\mathbf W))$ | $\mathbf W^H\mathbf R_{vv}\mathbf W=\mathbf I_R$ |
| **分布式 PCA** | 零均值信号 $\vec x$ | 无 | $-\operatorname{tr}(\mathbf W^H\mathbf R_{xx}\mathbf W)$ | $\mathbf W^H\mathbf W=\mathbf I_R$ |
| **分布式 CCA** | 拼接双视角 $[\vec x^\top,\vec y^\top]^\top$ | 视角分区指示块 | $-\operatorname{Re}\operatorname{tr}(\mathbf W_1^H\mathbf R_{xy}\mathbf W_2)$ | $\mathbf W_1^H\mathbf R_{xx}\mathbf W_1=\mathbf W_2^H\mathbf R_{yy}\mathbf W_2=\mathbf I_R$ |

##### 动态根树四步闭环、F-DASF（2025）交错降算力与总架构框图

DASF 在一般连通图上按动态定根循环执行四步：① 轮转选定节点 $q$ 为根并修剪出指向 $q$ 的生成树；② 非根节点用**同一矩阵**同步压缩音频 $\hat{\vec x}_k^i=(\mathbf W_k^i)^H\vec x_k$ 与确定性约束块 $\hat{\mathbf B}_k^i=(\mathbf W_k^i)^H\mathbf B_k$ 沿树累加至根 $q$；③ 根 $q$ 在 $\tilde M_q = M_q + |\mathcal N_q|R$ 维上调用任意现成集中式求解器解同构子问题；④ 根 $q$ 仅向各子树回传极小 $R\times R$ 矩阵 $\mathbf G_{q,n}^{i+1}$，各分支节点按 $\mathbf W_k^{i+1}=\mathbf W_k^i\mathbf G_{q,n}^{i+1}$ 更新。

对于 Max-SNR 等分数规划目标 $\min_{\mathbf W} f(\mathbf W^H\vec x)/g(\mathbf W^H\vec x)$，**F-DASF**（Musluoglu 与 Bertrand，[IEEE TSIPN 2025](https://doi.org/10.1109/TSIPN.2025.3546462)，[arXiv:2309.06278](https://arxiv.org/abs/2309.06278)）将 **Dinkelbach 迭代**交错嵌入 DASF 外循环：每轮开始前计算当前全局比值 $\lambda^{(i)}=f/g$，根节点只需解无分母简化子问题 $\min_{\mathbf H_q}[f(\mathbf H_q^H\tilde{\vec x}_q^i)-\lambda^{(i)}g(\mathbf H_q^H\tilde{\vec x}_q^i)]$，显著压低边缘算力。

下方框图汇总了经典线性分布式家族从本地压缩到动态树汇聚的完整数据流：

```text
节点 u 本地 M_u 观测 x_u -> 线性压缩 F_u^H (M_u->Q, 省 83%~87.5%)
                                   │
       ┌───────────────────────────┼───────────────────────────┐
       ▼                           ▼                           ▼
[全连通广播 DANSE]         [树形部分和 η_{v->u}]       [同步压缩 x_k, B_k]
rS-DANSE+: G_uu^-1         TI-DANSE+: 保留 |N_u|       DASF / F-DASF: 动态
消除反号基底抵消           全部入边(零增流加速)        定根+Dinkelbach降算
       │                           │                           │
       └────────────► 回传 QxQ 矩阵 G_{u,vj} ◄─────────────────┘
                                   │
                                   ▼
                   块对角协方差平滑换基 (免冷启动)
```

约束型 DASF 有一条**剩余自由度硬红线**：局部观测维数必须严格满足 $L_u > P$！一旦约束数追平局部维数（$L_u=P$），方阵约束直接把 $\vec h_u$ 锁死，交替迭代第 1 步即停滞，必须增加广播路数 $R$ 并以 Gram–Schmidt 正交补足满秩列池方能解锁（三阶段手算见 [E13-20](#e13-20)）。

#### 3. 通信比特率、内存账与全局相对残差

工程落地前需要算清三笔硬预算（详算见 [E13-09](#e13-09)、[E13-10](#e13-10)）：

- **$16\,\mathrm{kHz}$ 单路净载荷**：时域 PCM16 为 $256\,\mathrm{kbit/s}$，`float32` 为 $512\,\mathrm{kbit/s}$；若直接传 $N=512,H=256$ 的 `complex64` 单边复谱，速率高达 $\frac{f_s}{H}(\lfloor N/2\rfloor+1)Q\times 64 = 1.028\,\mathrm{Mbit/s}$（超过 PCM16 的 $4$ 倍），因此无线端常先逆 WOLA 回时域再编码（权衡增加一帧缓冲与轻微跨带混叠）。
- **单机内存省、全网总内存升**：$U=4,M_u=2$ 时，分布式单机 $5\times 5$ `complex128` 协方差仅占 $400\,\mathrm{B}$（低于 8 麦集中式 $1024\,\mathrm{B}$），但 4 台合占 $1600\,\mathrm{B}$。
- **公平对比与全局校验**：比较收敛速度须对齐累计节点求解次数；离线校验不能只看局部零残差，须代回集中式正规方程计算**全局相对残差 $\eta_u$**：

$$\begin{aligned}
\vec\rho_u&=\mathbf R_{xx}\vec w_{u,\mathrm{eff}}-\vec r_{xd_u},\\
\eta_u&=\frac{\|\vec\rho_u\|_2}{\|\vec r_{xd_u}\|_2}.
\end{aligned}\tag{13-22}$$

![图66：实际节点求解预算与更新状态](../figures/fig66_distributed_updates.png)

图 66 在四麦相关噪声上对齐累计节点求解数，清晰再现了第 4 次求解处的陈旧接收权重瞬态尖峰（$0.438$），以及顺序轮转（$16$ 次求解收敛）相对全步长同时更新（$28$ 次）与半步松弛（$78$ 次）的效率优势，(b) 追踪最大全局相对残差 $\max_u\eta_u$ 降至 $10^{-8}$。

<a name="sec-13-15"></a>

### 13.15 无线无参考盲 SRO 估计（DWACD）、丢包回退与现代异构多设备神经协同

硬件晶振频偏 $\rho_{\mathrm{sro}}=(f_d-f_s)/f_s$ 的线性漂移机理与异步重采样（SRC）基础详见[第 10 章 §10.2](10_engineering-practice.md#sec-10-2)。在 $2.4\,\mathrm{kHz}$ 下，仅 $100\,\mathrm{ppm}$ 频偏经 $t_{\mathrm{null}}=1/(2f\rho_{\mathrm{sro}})\approx 2.08\,\mathrm{s}$ 就会转至 $180^\circ$ 反相相消（[E13-19](#e13-19)）。由于消费级无线设备缺少 AES67/PTPv2 硬件锁相，系统必须直接从带噪异步音频中完成**无参考盲 SRO 估计与闭环补偿**。

#### 1. 盲 SRO 估计核心：跨帧互谱相干漂移（DWACD）

当远端晶振更快（$\rho_{\mathrm{sro}}>0$）时，如同走快的手表在更早的物理时刻 $(1-\rho_{\mathrm{sro}})n/f_s$ 采样，令远端复谱每推进 $1$ 帧（跳长 $H$）积累负相位滞后 $-\mathrm{j}2\pi f_k\rho_{\mathrm{sro}} H/f_s$。在全书互谱约定 $\hat G_{12}[k,\ell]=\hat{\mathbb{E}}[X_1[k,\ell]X_2^*[k,\ell]]$ 下，共轭负负得正，使相隔 $L$ 帧的共轭相干乘积 $P_k[\ell]$ 严格消去未知静态传播时差 $\tau_0$ 与初始采样时间偏置（STO），仅留下与频率 $f_k$ 成正比的纯净线性相位斜坡：

$$\begin{aligned}
\hat G_{12}[k,\ell]
&=\hat{\mathbb{E}}\big[X_1[k,\ell]\,X_2^*[k,\ell]\big],\\
\Delta\phi_k
&=+2\pi f_k\frac{\rho_{\mathrm{sro}} H}{f_s},\\
P_k[\ell]
&=\hat G_{12}[k,\ell+L]\,\hat G_{12}^*[k,\ell]
\propto\exp\!\left(+\mathrm{j}2\pi f_k\frac{\rho_{\mathrm{sro}} L H}{f_s}\right).
\end{aligned}\tag{13-23}$$

##### Online DWACD 完整零跳步步骤、闭环同步伪代码与重采样方式对比

原始互谱幅值由 $200$～$500\,\mathrm{Hz}$ 强低频基音主导（高低频能量可差 $30\,\mathrm{dB}$），若不归一化会浪费分辨率最高的 $1$～$6\,\mathrm{kHz}$ 中高频信息。**Online DWACD**（Gburrek 等，ICASSP 2022，[arXiv:2110.12820](https://arxiv.org/abs/2110.12820)）通过四步构成高精度闭环估计器（受控宽带条件下可逼近 $0.005\,\mathrm{ppm}$ 级精化，真实混响语音中稳定压至 $< 0.05$～$1\,\mathrm{ppm}$）：

1. **复相干归一化**：用各自谱估计将互谱拉至单位圆量纲 $\Gamma_{12}[k,\ell] = \hat G_{12}[k,\ell] / (\sqrt{\hat\Phi_{11}[k,\ell]\hat\Phi_{22}[k,\ell]} + \varepsilon_{\mathrm{dl}})$，让各频点按空间相干信噪比自然加权；
2. **联合语音活动与切换门控**：仅当双节点在帧 $\ell$ 与帧 $\ell-L$（典型跨度 $LH/f_s \approx 2$～$4\,\mathrm{s}$）同时活跃且未发生说话人方位突变时置门控 $g[\ell]=1$，避免静音质心偏移把 $+100\,\mathrm{ppm}$ 错估为 $+120.1\,\mathrm{ppm}$（见 [E13-21](#e13-21)）；
3. **动态指数遗忘平均**：在 $g[\ell]=1$ 时按 $\bar P[k,\ell]=\alpha\bar P[k,\ell-1]+(1-\alpha)\Gamma_{12}[k,\ell]\Gamma_{12}^*[k,\ell-L]$ 递推平滑，静音段保持冻结；
4. **无卷绕复内积黄金分割寻峰**：直接在复平面最大化 $\operatorname{Re}\{\sum_{k=k_{\min}}^{k_{\max}}\bar P[k,\ell]\exp(-\mathrm{j}2\pi k\rho L H/N)\}$（粗网格锁定主峰后执行黄金分割搜索，彻底规避相位解卷绕 `unwrap` 跳 $2\pi$ 错误）。

强混响大间距房间亦可选 **DXCP-PhaT**（Chinaev 等 2021）。下方框图与 Python 伪代码展示完整的闭环 STFT 整样本滑移 + 分数相位同步器（以待同步节点相对参考节点 $\Phi_{ji}=\mathbb E[X_{\mathrm{sync}}X_{\mathrm{ref}}^*]$ 计残余漂移，环路积分增益 $K_I=0.01$ 满足 $K_I L < 1$ 以防 $L$ 帧环路延迟引发反馈振荡）：

```text
异步节点音频 ─► 粗 STO (GCC-PHAT) ─► 整样本指针滑移 n_int
                                             │
   ┌───── 闭环更新 ρ̂(ℓ) 与偏移 τ(ℓ) ◄────────┤
   │                                         ▼
[黄金分割寻峰] ◄─ [VAD/切换门控+平滑] ◄─ 分数移相 e^{+j2πkδ/N}
                                             │
                                             ▼
                                已同步复谱 X_sync -> DANSE/神经前端
```

```python
class ClosedLoopDwacdSync:
    """闭环 Online DWACD + STFT 整样本滑移与分数相位同步器"""
    def __init__(self, N=4096, H=1024, L_lag=32, alpha=0.96, k_min=16, k_max=1536):
        self.N, self.H, self.L_lag, self.alpha = N, H, L_lag, alpha
        self.k_min, self.k_max = k_min, k_max
        self.rho_hat, self.tau_acc = 0.0, 0.0          # 累计 SRO (无量纲) 与样点漂移
        self.gamma_ring = []
        n_bins = N // 2 + 1
        self.P_bar = np.zeros(n_bins, dtype=np.complex128)
        self.Phi_ii = np.zeros(n_bins); self.Phi_jj = np.zeros(n_bins)
        self.Phi_ji = np.zeros(n_bins, dtype=np.complex128)

    def sync_and_update(self, x_ref_frame, x_node_buf, read_ptr, is_speech_active):
        n_int = int(np.round(self.tau_acc))
        delta = self.tau_acc - n_int                   # 残余分数漂移 ∈ [-0.5, 0.5]
        x_node_frame = x_node_buf[read_ptr + n_int : read_ptr + n_int + self.N]
        win = np.hanning(self.N)
        X_ref = np.fft.rfft(x_ref_frame * win)
        X_node = np.fft.rfft(x_node_frame * win)
        k = np.arange(self.N // 2 + 1)
        X_sync = X_node * np.exp(+1j * 2.0 * np.pi * k * delta / self.N)
        beta = 0.90
        self.Phi_ii = beta * self.Phi_ii + (1.0 - beta) * (np.abs(X_ref) ** 2)
        self.Phi_jj = beta * self.Phi_jj + (1.0 - beta) * (np.abs(X_sync) ** 2)
        self.Phi_ji = beta * self.Phi_ji + (1.0 - beta) * (X_sync * X_ref.conj())
        gamma = self.Phi_ji / (np.sqrt(self.Phi_ii * self.Phi_jj) + 1e-12)
        self.gamma_ring.append(gamma)
        if len(self.gamma_ring) > self.L_lag:
            gamma_old = self.gamma_ring.pop(0)
            if is_speech_active:
                self.P_bar = self.alpha * self.P_bar + (1.0 - self.alpha) * (gamma * gamma_old.conj())
                d_rho = golden_section_peak(self.P_bar[self.k_min:self.k_max],
                                            k[self.k_min:self.k_max], self.N, self.L_lag * self.H)
                self.rho_hat += 0.01 * d_rho           # K_I * L_lag = 0.32 < 1 保稳定
        self.tau_acc += self.rho_hat * self.H
        return X_ref, X_sync, self.rho_hat * 1e6
```

**STFT 相位旋转补偿 vs 时域 Farrow / Sinc 重采样对比**：

| 补偿方式 | 核心原理 | 算力与延迟 | 物理失效红线 |
|---|---|---|---|
| **STFT 整滑移 + 分数移相** | 读指针步进 $+m_\ell$ + 频域乘 $\exp(+\mathrm{j}\frac{2\pi k}{N}\Delta_\ell)$ | 极低，零额外时域滤波延迟 | 要求帧内漂移 $|\rho_{\mathrm{sro}}|N\ll 1$；若 $500\,\mathrm{ppm}$ 配 $N=4096$ 单帧滑移达 $2.05$ 采样，引发严重频带泄漏 |
| **时域 Farrow / 加窗 Sinc SRC** | 按精确连续时刻 $(1+\hat\rho_{\mathrm{sro}})n$ 逐样本多项式或 Sinc 插值 | 算力略高，增加半滤波器群延迟 | 容忍大 SRO 与长 STFT 窗，但两点线性插值会引入高频低通衰减改变统计 |

**DWACD 失效边界**：在强混响（$T_{60}>0.8\,\mathrm{s}$）叠加说话人每 $<1\,\mathrm{s}$ 快速轮换的激烈争论中，相隔 $L$ 帧（$2$～$4\,\mathrm{s}$）常跨越不同说话人，空间传递函数跳变会污染相干积 $P_k[\ell]$，必须缩短 $L$ 或接入说话人日志门控。

![图256：分布式无线阵列双环协同架构：外环 DWACD 同步与内环 TI-DANSE+ / F-DASF 融合](../figures/fig256_dwacd_sro_and_tidanse_dasf_flow.png)

图 256 给出异步无线声学传感器网络的双环协同流程。外环经 Online DWACD 盲估晶振漂移并执行闭环重采样，内环再运行去自环树状广播 TI-DANSE$^+$ 或 F-DASF 分布式融合，无中心算力瓶颈地逼近全局大孔径性能。

<a id="clock-recovery-recordings"></a>

#### 2. 三部手机实录（LibriWASN）验证与丢包/量化评分

在三部消费级手机（Pixel 7、Pixel 6a、小米手机）的 [LibriWASN 1.0.0](https://doi.org/10.5281/zenodo.7960972) 真实房间录音（$T_{60}\approx 200\,\mathrm{ms}$）上，分别测试了分段 GCC-PHAT 斜率跟踪（带缺包 $3$ 块后重连门控）与开源 `paderwasn` 原版 `DynamicWACD`：

| 输入及参考时钟 | 分段 GCC-PHAT 估计（ppm） | DWACD 估计（ppm） | 补偿前时差斜率（ppm） | DWACD 补偿后斜率（ppm） |
|---|---:|---:|---:|---:|
| 合成对照（$+100\,\mathrm{ppm}$） | $+99.73$ | $+100.50$ | $+100.11$ | **$-0.51$** |
| 合成对照（$-75\,\mathrm{ppm}$） | $-74.86$ | $-75.10$ | $-74.85$ | **$+0.09$** |
| 手机实录：Pixel 6a 对 Pixel 7 | $+2.76$ | $+3.21$ | $+4.00$ | **$+0.08$** |
| 手机实录：小米 对 Pixel 7 | $-16.38$ | $-15.16$ | $-15.51$ | **$-1.68$** |

两种路线均将真实手机晶振漂移压回个位数 $\mathrm{ppm}$ 以内。图 67 进一步对比了 $+100\,\mathrm{ppm}$ 错位补偿与连续 $5$ 包（$50\,\mathrm{ms}$）无线丢包缺口策略（对应 [E13-11](#e13-11)、[E13-12](#e13-12)）：

![图67：时钟校正与缺口策略的有限记录对照](../figures/fig67_distributed_transport.png)

读图 67 抓住两条反直觉结论：(a) 未补偿 $+100\,\mathrm{ppm}$ 频偏把 NMSE 从 $0.154$ 恶化至 $0.351$，线性插值补偿后降至 $0.136$（低于同步基准是因为两点线性插值自带高频低通，额外压低了高频噪声、改变了输入统计）；(b) 连续 $5$ 包缺口时，整段平均看似相差无几（$0.169$ 对 $0.162$），但缺口内局部评分撕开了巨大差距——**远端补零飙升至 $0.682$，而显式切回本地双麦 MWF 稳守 $0.444$**。单通道 VoIP 变速抖动缓冲（如 NetEQ）和神经 PLC 会改写相位，波形级协同应运行在同步 SRC 与显式缺包掩码之上。

#### 3. 无线物理层选型与 16 位链路量化界

| 传输物理层 | 净载荷与时延抖动 | 同步与波形级协同适用性 |
|---|---|---|
| **BLE LE Audio（LC3/BIS）** | $16$～$320\,\mathrm{kbit/s}$，$10$～$30\,\mathrm{ms}$ 等时帧 | 低功耗适合可穿戴，但有损 LC3 改写线性相位，更适合低码率掩码/特征协同 |
| **Wi-Fi（802.11）** | 数十至数百 $\mathrm{Mbit/s}$，$5$～$100\,\mathrm{ms}$ 随机抖动 | 适合桌面未压缩协同，须配软件盲 SRO（DWACD）与硬截止本地回退 |
| **UWB（802.15.4z）** | 亚毫秒低抖动脉冲通信 | 纳秒级时间戳加厘米级双向测距，极佳的同步与几何自定位辅助链路 |
| **有线 AES67 / PTPv2** | $48\,\mathrm{kHz}$ PCM24 净载荷 $1.152\,\mathrm{Mbit/s}$ | 须实测 ADC 是否真硬件锁相至主时钟，而非仅有 PTP 时间戳 |

经 16 位整型定点链路（步长 $\Delta = 2^{-15}$）无削波传输时，先在发送端本地合成标量广播再单次量化，可将白噪声例最大幅度增量从 $5\Delta/26$ 收紧至 $\Delta/13$（见 [E13-13](#e13-13)）。逐麦量化后本地加权的误差界与实测稳窗归一化误差定义为：

$$\begin{aligned}
|e_{\mathrm{link}}[n]|&\le\frac{\Delta}{2}\sum_{m}|w_{r,m}|,\qquad
\frac{1}{|\mathcal I|}\sum_{n\in\mathcal I}|e_{\mathrm{link}}[n]|^2
\le\left(\frac{\Delta}{2}\sum_{m}|w_{r,m}|\right)^2,
\end{aligned}\tag{13-24}$$

$$\begin{aligned}
E_{\mathrm{PCM}}&=\sum_{n\in\mathcal I}(Y[n]-D[n])^2,\qquad
P_{\mathrm{ref}}=\sum_{n\in\mathcal I}D[n]^2,\qquad
\mathrm{NMSE}_{\mathrm{PCM}}=E_{\mathrm{PCM}}/P_{\mathrm{ref}}.
\end{aligned}\tag{13-25}$$

> **配套代码与确定性对照音频**：纯 NumPy 求解核位于[分布式核心求解模块](../codes/chapters/ch13/core/distributed.py)、[DASF 与同步模块](../codes/chapters/ch13/core/dasf_and_ptp.py)与[分布式音频核模块](../codes/chapters/ch13/core/distributed_audio.py)；运行 `.venv/bin/python -m codes.chapters.ch13.chapter13_exercises` 可一键复算全部 21 道练习。完整 $16\,\mathrm{kHz}$ 确定性多音受控对照音频集合（共 17 条 WAV 与[音频校验清单](../codes/chapters/ch13/distributed_audio/MANIFEST.json)，按参考源、四通道观测、压缩融合、PCM16 传输、时钟补偿与缺包回退分组）：[节点 1 干参考](../codes/chapters/ch13/distributed_audio/reference_node1.wav) ｜ [节点 2 干参考](../codes/chapters/ch13/distributed_audio/reference_node2.wav) ｜ [白噪四通道观测](../codes/chapters/ch13/distributed_audio/array_white.wav) ｜ [相关噪四通道观测](../codes/chapters/ch13/distributed_audio/array_correlated.wav) ｜ [白噪仅本地](../codes/chapters/ch13/distributed_audio/local_node1.wav) ｜ [白噪远端标量广播](../codes/chapters/ch13/distributed_audio/remote_scalar_white.wav) ｜ [白噪集中式](../codes/chapters/ch13/distributed_audio/central_white.wav) ｜ [白噪正确压缩](../codes/chapters/ch13/distributed_audio/compressed_white.wav) ｜ [相关噪集中式](../codes/chapters/ch13/distributed_audio/central_correlated.wav) ｜ [相关噪适配压缩](../codes/chapters/ch13/distributed_audio/compressed_correlated.wav) ｜ [相关噪旧方向](../codes/chapters/ch13/distributed_audio/stale_correlated.wav) ｜ [相关噪节点 2 集中式](../codes/chapters/ch13/distributed_audio/central_node2_correlated.wav) ｜ [白噪 PCM16 传输融合](../codes/chapters/ch13/distributed_audio/transport_pcm16_white.wav) ｜ [时钟错位融合](../codes/chapters/ch13/distributed_audio/clock_misaligned_white.wav) ｜ [线性补偿](../codes/chapters/ch13/distributed_audio/clock_linear_corrected_white.wav) ｜ [丢包补零](../codes/chapters/ch13/distributed_audio/packet_zerofill_white.wav) ｜ [丢包本地回退](../codes/chapters/ch13/distributed_audio/packet_local_fallback_white.wav)。完整实验脚本与手机实录复现归档于[工业实现手册](../codes/chapters/ch00/research/03_industrial_deployment.md)与[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

##### 现代深度学习分布式增强：节点与拓扑无关架构（TAC / VarArray / UniArray / Distributed SpatialNet）

经典 DANSE / DASF 依赖线性二阶统计与跨节点采样相位严格对齐，在高度非平稳多人重叠、极低码率链路或异构设备随意插拔的真实会议中仍会碰到瓶颈。2020–2026 年，深度学习把“**对阵列几何与节点数完全无关**”和“**神经特征低带宽协同**”推进到了实用阶段。

**1. 跨设备置换等变聚合：TAC / FaSNet-TAC 与 VarArray**

当会议桌上随时增加或拿走一台手机，网络必须对**通道总数 $M$** 和**通道排列顺序**完全不敏感。**TAC（Transform–Average–Concatenate）**（Luo 等，ICASSP 2020，[arXiv:1910.14104](https://arxiv.org/abs/1910.14104)）与 **VarArray**（Yoshioka 等，ICASSP 2022，[arXiv:2110.05745](https://arxiv.org/abs/2110.05745)）用三步对称算子取代固定通道卷积：设第 $m$ 通道的隐特征为 $\mathbf H_m\in\mathbb{R}^{D\times T}$，通过共享线性映射、跨通道对称均值聚合与拼接残差实现严格置换等变：

$$\begin{aligned}
\mathbf U_m &= \operatorname{PReLU}(\mathbf W_1\mathbf H_m + \vec b_1), \qquad
\bar{\mathbf U} = \frac{1}{M}\sum_{m=1}^{M}\mathbf U_m,\\
\mathbf V &= \operatorname{PReLU}(\mathbf W_2\bar{\mathbf U} + \vec b_2), \qquad
\mathbf H'_m = \operatorname{LN}\!\Big(\mathbf H_m + \mathbf W_3\big[\mathbf U_m^\top,\;\mathbf V^\top\big]^\top + \vec b_3\Big).
\end{aligned}\tag{13-26}$$

**FaSNet-TAC** 在时域帧上用互相关特征配合 TAC 完成低延迟流式滤波；**VarArray** 则交替堆叠“单通道时间维 Conformer”与“跨通道 TAC”，并采用随机房间、随机麦数 $M\sim\mathcal U\{2,\dots,M_{\max}\}$ 与随机 STO/SRO 增广，结合滑窗 uPIT/Graph-PIT 损失做连续语音分离（CSS）：

$$\mathcal L_{\mathrm{uPIT}} = \min_{\pi\in\mathcal P_S}\frac{1}{S}\sum_{s=1}^{S}\mathcal L_{\mathrm{sep}}\!\big(\hat{\vec s}_{\pi(s)},\;\vec s_s\big).\tag{13-27}$$

**2. 打破 $O(M)$ 算力膨胀：UniArray（2025）与 Distributed SpatialNet / EaBNet 适配**

TAC 的等权均值 $\frac{1}{M}\sum$ 有两个现实短板：远距极低 SNR 手机会稀释近距好设备的特征，且主干算力随 $M$ 线性暴涨。两条新路线分别击破了这两处痛点：

- **UniArray（Chen 等，2025，[arXiv:2503.05110](https://arxiv.org/abs/2503.05110)）**：前端经**虚拟麦克风估计（VME）**用跨通道置换不变注意力将任意 $M$ 路物理输入投影到固定数量的规范虚拟阵 $M_{\mathrm{virt}}$，再经**频点级空间字典学习（SDL）**软匹配空间原子字典，使后续双路径分离主干的计算量与真实接入设备数 $M$ 彻底解耦。
- **Distributed SpatialNet / EaBNet 与 OnlineSpatialNet MIMO（[arXiv:2604.11179](https://arxiv.org/abs/2604.11179)）**：将窄带跨帧空间聚类（SpatialNet）或嵌入式波束（EaBNet）适配到分布式节点——各边缘节点本地先做单节点编码与通道内波束压维，仅把压缩后的低维特征或方向保真 MIMO 神经协方差传至汇聚端融合，兼顾多通道空间分辨率与无线带宽约束。

```text
[路线 A: TAC / VarArray 置换等变]         [路线 B: UniArray 虚拟阵定算力]
任意 M 设备特征 H_m [B,M,D,T]             任意 M 麦复谱 X [B,2M,F,T]
        │                                         │
        ▼ (逐通道共享权)                           ▼ VME 置换不变投影
[时间维 Conformer] -> U_m                 固定虚拟阵 X_virt [B,2M_v,F,T]
        │                                         │ (算力与 M 彻底解耦)
        ▼ 平均池化 (1/M)Σ U_m                     ▼ SDL 频点空间字典软匹配
[跨通道 TAC 拼接残差] -> H'_m             空谱融合表征 Z_0 [B,H,F,T]
        │                                         │
        ▼ 跨麦池化 -> S 路掩码/MVDR               ▼ 层次双路径 -> S 路复谱
```

##### 2025–2026 前沿异构多设备模型：FlexIO、MN-TANGO 与压缩域盲分离（Compressed BSS）

**1. FlexIO（ICASSP 2026，[arXiv:2510.21485](https://arxiv.org/abs/2510.21485)）：输入麦数与输出人数双弹性统一架构**

传统几何无关模型只放开了输入麦数 $M$，输出轨数仍写死为 2 路或 3 路。MERL 提出的 **FlexIO** 通过**跨通道通信层 + $S$ 个可学习输出查询 Prompt**，用**单一模型权重**同时贯通“单麦/多麦任意插拔（$M\in\{1,\dots,5+\}$，无缝退化至 $M=1$）”与“单人降噪/多人分离按需切换（$S\in\{1,2,3+\}$）”。记输入融合特征为 $\mathbf Z\in\mathbb R^{D\times F\times T}$，第 $s$ 条输出轨经 Prompt 向量 $\vec p_s$ 交叉调制生成独立解码流，训练按混合构型 $(M,S)$ 随机采样执行自适应 uPIT：

$$\hat{\mathbf S}_s = \mathcal D_{\theta}\!\Big(\operatorname{CrossAttn}\!\big(\vec p_s,\;\mathbf Z\big)\Big), \qquad \mathcal L_{\mathrm{FlexIO}} = \mathbb E_{(M,S)}\!\left[\min_{\pi\in\mathcal P_S}\frac{1}{S}\sum_{s=1}^{S}\mathcal L_{\mathrm{sep}}\!\big(\hat{\vec s}_{\pi(s)},\;\vec s_s\big)\right].\tag{13-28}$$

工程侧由此告别“按设备型号与人数维护十几套权重”的运维负担；其失效边界在于依赖上层说话人计数或场景路由给出正确的 $S$，若低估同时发言人数，多出的人声会合并残留。

**2. MN-TANGO（[arXiv:2607.08645](https://arxiv.org/abs/2607.08645)）与 RT-Tango（[arXiv:2607.01834](https://arxiv.org/abs/2607.01834)）：4.65 MMAC/s INT8 量化分布式双耳协同**

针对 BLE 助听器与极窄带穿戴互联，Benslimane、Serizel 等在 2026 年提出 **MN-TANGO**（及其低延迟流式版 **RT-Tango**），揭示了一条极具启发性的物理规律：**当下游采用解析线性空间滤波器（BMWF/BMVDR）时，二阶空间协方差的时间统计平均会天然吸收上游神经掩码器的激进 INT8 量化误差！**

各节点本地仅运行一个经 ERB 频带压缩和分组因果循环层搭建的 INT8 轻量掩码器，跨节点只交换低帧率实值掩码（无线带宽压至 **$8$～$32\,\mathrm{kbit/s}$**，较原始 4 麦 PCM16 的 $1024\,\mathrm{kbit/s}$ 与线性 DANSE 的 $256\,\mathrm{kbit/s}$ 降低一到两个数量级），算力仅 **`4.65 MMAC/s`**、模型总重仅 **`0.177 MB`**。下游由联合掩码 $m_s[k,\ell], m_n[k,\ell]\in[0,1]$ 递推协方差驱动双耳线索保持滤波：

$$\begin{aligned}
\hat{\mathbf R}_{ss}[k,\ell] &= \lambda_s\hat{\mathbf R}_{ss}[k,\ell-1] + (1-\lambda_s)m_s[k,\ell]\,\vec x[k,\ell]\vec x^H[k,\ell],\\
\hat{\mathbf R}_{nn}[k,\ell] &= \lambda_n\hat{\mathbf R}_{nn}[k,\ell-1] + (1-\lambda_n)m_n[k,\ell]\,\vec x[k,\ell]\vec x^H[k,\ell].
\end{aligned}\tag{13-29}$$

```text
[FlexIO 双弹性统一架构]              [MN-TANGO 神经-线性混合协同]
可变 M∈{1..5+} X [B,M,2,F,T]        双耳/多节点本地 STFT X_L, X_R
        │                                    │
        ▼ 置换不变跨通道通信                 ▼ INT8 ERB 因果网(4.65 MMAC/s)
固定融合特征 Z [B,D,F,T]             本地掩码 M_s, M_n (0.177 MB)
        │  ◄─ S 个 Prompt P_1..P_S           │  ◄─ 无线交换 (8~32 kbit/s)
        ▼ 条件交叉注意力主干                 ▼ 下游线性滤波 BMWF / BMVDR
精确 S 路复谱 Ŝ -> iSTFT             二阶平均吸收 INT8 量化噪 -> ŝ_L,ŝ_R
```

![图286：三类现代异构分布式协同架构：VarArray/UniArray、FlexIO 与 MN-TANGO](../figures/fig286_vararray_flexio_mntango_arch.png)

图 286 对照了三类几何无关的现代分布式协同架构，基于 Yoshioka 等（2022）、MERL（2025）与 Benslimane 等（2026）对应论文独立重绘。子图 (a)–(c) 依次展示置换等变与虚拟阵定算力、变麦变人 Prompt 路由，以及 8–32 kbps 超窄带 INT8 掩码协同。

**3. 低码率压缩域盲分离（Compressed BSS，Weiss, *IEEE TSP* 2026，[arXiv:2611.23024](https://arxiv.org/abs/2611.23024)）**

如果必须直接把压缩波形上传融合中心做盲源分离（BSS / ICA），传统确定性低比特量化（如每样点 $R_u = 2$～$4\,\mathrm{bit}$）会让量化误差与语音高度相关，扭曲协方差非对角元与高阶累积量，直接破坏混合矩阵可辨识性。Weiss（2026）引入**抖动量化（Dithered Quantization）**与高斯率失真下界建立严密理论防线：

- **抖动量化与无偏统计重建**：量化前注入独立均匀随机抖动 $d_u\sim\mathcal U[-\Delta_u/2,\Delta_u/2]$。在收发共享伪随机种子的减法抖动 $\tilde x_u = Q_{\Delta_u}(x_u + d_u) - d_u = x_u + q_u$ 下，Schuchman 条件严格保证量化误差 $q_u$ 与任意输入统计独立、各节点互不相关且精确方差为 $\sigma_{q,u}^2=\Delta_u^2/12$（非减法三角分布 TPDF 抖动下则无需同步种子，加性噪声方差严格为 $\Delta_u^2/4$）。融合中心仅需减去已知对角阵即可无偏复原原始协方差（四阶自累积量同步减去 $-\Delta_u^4/120$）：

$$\hat{\mathbf R}_{xx}^{\mathrm{debiased}} = \hat{\mathbf R}_{\tilde x\tilde x} - \operatorname{diag}\!\big(\sigma_{q,1}^2,\dots,\sigma_{q,M}^2\big).\tag{13-30}$$

- **高斯率失真（Rate-Distortion）CRLB 下界与手算锚点**：节点 $u$ 以每样点 $R_u$ bit 传输方差 $\sigma_{x,u}^2$ 的高斯信号时，任意编码器能达到的最小等效编码噪声方差受信息论率失真界制约：

$$D_u(R_u) \ge \sigma_{x,u}^2\,2^{-2R_u}.\tag{13-31}$$

**快速手算例**：取单位方差 $\sigma_{x,u}^2=1$，每样点分给 $R_u=2\,\mathrm{bit}$ 时最小编码失真高达 $2^{-4}=0.0625$（约 $-12.0\,\mathrm{dB}$），提到 $R_u=4\,\mathrm{bit}$ 则降至 $2^{-8}\approx 0.00391$（约 $-24.1\,\mathrm{dB}$），每加 $1\,\mathrm{bit}$ 改善约 $6.02\,\mathrm{dB}$；将该最小失真对角阵代入 Fisher 信息矩阵可推导出速率受限分离精度下界（RD-CRLB），并指导总比特预算 $\sum_u R_u\le R_{\mathrm{tot}}$ 优先向高信干比、高空间条件数贡献的节点倾斜。**失效边界**：若低码率下语音峰值发生过载削波，Schuchman 条件破裂、式(13-30)去偏失效；同时 Opus / BLE LC3 / EnCodec 等感知编解码器主动改写相位，不可直接混入线性相干 BSS/DANSE，须改走 MN-TANGO 类掩码统计协同。

![图287：低码率压缩域盲源分离的抖动量化失真、高斯 RD-CRLB 与注水比特分配](../figures/fig287_compressed_bss_rd_crlb.png)

图 287 展示了压缩域盲源分离的率失真下界与比特分配规律，基于 Weiss（2026，`arXiv:2611.23024`）理论曲线独立重绘。子图 (a) 标出减法均匀抖动与非减法 TPDF 抖动相对高斯下界的恒定间距；子图 (b) 说明总码率受限时应向高 SIR 节点倾斜分配比特。

**三类分布式范式工程选型总表**：

| 范式类别 | 跨节点传输内容与典型带宽 | 跨机高频相位相干 | 端侧算力需求 | SRO 敏感度 | 最适产品形态 |
|---|---|---|---|---|---|
| **经典线性压缩（DANSE / TI-DANSE$^+$ / DASF）** | $Q$ 路压缩波形（$256\,\mathrm{kbit/s}$/路） | 强（精确空间零陷） | 低（小型矩阵求解） | 高（必配 DWACD/SRC） | 桌面 Wi-Fi 无线会议麦、专业分布式拾音 |
| **置换等变神经前端（TAC / VarArray / UniArray / FlexIO）** | 多通道复谱或压缩隐特征 | 中～强（数据驱动） | 中～高（GPU/强 NPU） | 中（需增广或前同步） | 云边会议室主机、多手机自组织分离转写 |
| **量化神经-线性混合（MN-TANGO / RT-Tango）** | 实值掩码或统计量（$8$～$32\,\mathrm{kbit/s}$） | 弱～中（靠本地+双耳滤波） | 极低（`4.65 MMAC/s`） | 低～中 | BLE 双耳助听器、超低功耗 AR 眼镜/TWS |

##### Ad-hoc 多手机会议前端全链路与真实异步多设备国际基准总表

把全章经典算法与现代神经组件串起来，就得到工业界落地的 **Ad-hoc 异构多手机会议前端五级流水线**，其结构与 CHiME-8 DASR 代表体系 STCON / NTT 流水线（[arXiv:2407.16447](https://arxiv.org/abs/2407.16447)、[arXiv:2410.13411](https://arxiv.org/abs/2410.13411)、[arXiv:2502.09859](https://arxiv.org/abs/2502.09859)）及 MOVER 跨系统融合方案（[arXiv:2508.05055](https://arxiv.org/abs/2508.05055)）一脉相承：

```text
[1. 异构多设备原录] ─► [2. 粗 STO + Online DWACD 闭环 SRO 同步]
   (手机/平板/音箱)                    │
                                       ▼
[4. 跨设备日志 TS-VAD] ◄─ [3. 主动节点优选剪枝 (效用-带宽-丢包)]
   (DiariZen / EEND)                   │
        │                              ▼
        └─► 软掩码驱动 ─► [5. 分布式 WPE+盲 DANSE/GSS/神经分离 → ASR]
```

流水线中，第 3 级主动节点准入按候选节点 $v$ 的边际信噪比增益与链路开销比值决策，第 5 级由跨设备日志输出的说话人后验掩码 $m_{s}[k,\ell]$ 驱动加权空间协方差与波束形成：

$$\hat{\mathbf R}_{xx}^{(s)}[k] = \frac{\sum_\ell m_s[k,\ell]\,\vec x[k,\ell]\vec x^H[k,\ell]}{\sum_\ell m_s[k,\ell] + \varepsilon_{\mathrm{dl}}},\tag{13-32}$$

$$\mathcal U(v) = \Delta\mathrm{SNR}_{u\leftarrow v} - \gamma_{\mathrm{bw}} R_v - \gamma_{\mathrm{drop}} p_{\mathrm{loss},v} > \tau_{\mathrm{admit}}.\tag{13-33}$$

其中 $R_v$ 为节点 $v$ 上行码率、$p_{\mathrm{loss},v}$ 为实时丢包率、$\gamma_{\mathrm{bw}},\gamma_{\mathrm{drop}}$ 为系统能耗与可靠性惩罚权重；仅当综合效用 $\mathcal U(v)$ 超过准入门限 $\tau_{\mathrm{admit}}$ 时才纳入协同，否则自动剪枝以保护主输出免受劣质远端节点拖累。

![图257：Ad-hoc 异构多手机会议前端五级流水线与容错降级机制](../figures/fig257_adhoc_multiphone_meeting_flow.png)

图 257 汇总了多手机即席会议网络从异构拾音、DWACD 同步、效用剪枝到跨设备日志与分布式增强的五级全链路。当单机遭遇 Wi-Fi 突发高丢包或断连时，第 3 级节点剪枝立即隔离故障源并无缝回退至剩余本地通道。

下表汇总五大国际真实异步/多设备基准的实测 SRO 范围、硬件拓扑与工程选型准则，帮助开发者选对评测标尺：

| 国际基准 | 设备形态与物理拓扑 | 实测 SRO 范围与同步属性 | 房间声学与核心挑战 | 工程选型与评测准则 |
|---|---|---|---|---|
| **LibriWASN**（[Zenodo 7960972](https://doi.org/10.5281/zenodo.7960972)） | 真实消费手机（Pixel 7 / 6a / Xiaomi）与嵌入式多麦节点混组 | 跨设备实测数 $\mathrm{ppm}$ 至数百 $\mathrm{ppm}$（如 G10 实测 `-285.7` / `+124.9 ppm`），完全异步 | $T_{60}\approx 200$ 与 $800\,\mathrm{ms}$ 双室，含真实风扇噪 | 验证盲 DWACD 同步精度与零 Oracle 盲 GEVD-DANSE 的首选基准 |
| **DiPCo**（[Zenodo 8122551](https://doi.org/10.5281/zenodo.8122551)） | 5 台跨房间 7 麦圆阵家庭晚宴散放（共 35 通道） | 独立硬件时钟存在未锁相偏置与轻微 SRO | 客厅/厨房自然对话、高重叠、说话人走动 | 检验跨房间主动节点剪枝、噪声探针与多通道日志的核心场景 |
| **CHiME-8 DASR**（聚合 CHiME-6 / DiPCo / Mixer 6 / NOTSOFAR-1） | 4 类截然不同的异构远场阵型与可变设备数 | 涵盖异步多 Kinect、多圆阵、异构混麦与单设备 | 跨领域零针对重训的通用会议转写（tcpWER） | 考察 TAC / VarArray / FlexIO 几何泛化与 GSS+MOVER 多系统融合 |
| **ASN-UPB**（帕德博恩大学开源平台） | 树莓派 + 多麦板卡自组织无线节点集群（配套 `paderwasn`） | 实测廉价晶振几十至上百 $\mathrm{ppm}$ 温漂与 Wi-Fi 抖动 | 真实实验室开放办公区，支持实机回环 | 端到端实测实时 WOLA、UDP 突发丢包回退与闭环 DWACD 协议栈 |
| **NOTSOFAR-1**（Interspeech 2024） | 会议桌中心单台 7 麦圆阵（原任务属单设备，非异步多设备） | 单设备内硬件同源采样（$\rho_{\mathrm{sro}}=0$） | 30 间真实会议室、4～8 人高重叠自然会议 | **口径注意**：单独评测仅验证单阵重叠分离；须并入 CHiME-8 DASR 联合检验跨设备泛化 |

<a name="sec-13-16"></a>

### 13.16 二十一道练习：从压缩方向到完整系统检验

本节二十一道练习按难度原地分为两层，全部题号均由 `chapter13_exercises.run_experiments()` 复算。除题干另注外，标量目标默认 $d = s$、$\phi_s = 1$，每次求得有效全局权重后均代回式(13-3)核对总均方误差：

| 练习层级 | 题号范围 | 核心训练主题 |
|---|---|---|
| **基础巩固与核心推导** | [E13-01](#e13-01)～[E13-12](#e13-12) | 复参考共轭、广播尺度不变性、轮转/同时更新、多目标秩、秩亏与对角加载、带宽内存核算、SRO 线性插值与丢包回退 |
| **★ 进阶与系统深化** | [E13-13](#e13-13)～[E13-21](#e13-21) | PCM16 传输界与三层对账、Jacobi 发散反例与 $rS$-DANSE$^+$ 步长、树上求和、GEVD 白化、广播坐标变换、PTPv2 同步预算、DASF 约束子空间与 DWACD 双窗门控 |

<a id="e13-01"></a>
#### E13-01：复参考的共轭不能省略

**题目**：在 §13.7 空间白噪声四麦模型下，取 $\vec a = [1, 1/2, 2, -1/2]^\top$、$\mathbf R_{nn} = \mathbf I_4$，将参考目标改为复声像 $d = (1 + \mathrm{j})s$。求互相关向量、最优权重、绝对 MSE 与 NMSE，并说明为何不能直接拿不同参考幅度的两节点绝对 MSE 比大小。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-01">
<summary>查看思路提示与独立解答（卷三 · E13-01）</summary>

- **思考切入点**：将 $d=c_u s$ 代入互相关向量 $\vec r_{xd}=\mathbb E[\vec x d^*]$ 时保留复共轭 $c_u^*$，再检查参考增益 $|c_u|^2$ 如何缩放绝对 MSE 而不改变 NMSE。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-01](../solutions/exercises/ch13.md#e13-01)
</details>

<a id="e13-02"></a>
#### E13-02：广播尺度改变但有效权重不变

**题目**：将 §13.7 的远端广播滤波器 $\vec f_2 = [2, -1/2]^\top$ 乘以非零复常数 $\vec f'_2 = \gamma\vec f_2$（取 $\gamma = 2\mathrm{j}$）。写出新广播信号与新接收系数的变换关系，并说明何时不宜盲目做范数归一化。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-02">
<summary>查看思路提示与独立解答（卷三 · E13-02）</summary>

- **思考切入点**：先按共轭线性写出缩放后广播信号 $z'_2=(\gamma\vec f_2)^H\vec x_2=\gamma^* z_2$，再反解使全局有效权重 $\vec w_{\mathrm{eff}}$ 保持不变的新接收系数 $g'_1$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-02](../solutions/exercises/ch13.md#e13-02)
</details>

<a id="e13-03"></a>
#### E13-03：真正轮转更新与陈旧状态快照

**题目**：按 §13.9 白噪声模型与初值 $\vec f_1^{(0)} = \vec f_2^{(0)} = [1, 0]^\top$ 依次执行节点 $1 \to 2 \to 1$ 三步轮转更新，列出各步广播、局部权重与实际生效的全局权重，解释为何第 $2$ 步结束瞬间不能宣称全网输出一致改善。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-03">
<summary>查看思路提示与独立解答（卷三 · E13-03）</summary>

- **思考切入点**：每步仅更新当前活动节点的局部滤波器而冻结另一节点的接收标量，并用式(13-3)在各节点实时生效的全局权重 $\mathbf T_u\vec h_u$ 上核算 MSE。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-03](../solutions/exercises/ch13.md#e13-03)
</details>

<a id="e13-04"></a>
#### E13-04：有限预算要报告方向和全局残差

**题目**：当算力预算只允许执行一、二、三次顺序更新时，应如何衡量当前状态离集中式最优解的距离？为什么只检查刚更新节点的局部方程残差远远不够？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-04">
<summary>查看思路提示与独立解答（卷三 · E13-04）</summary>

- **思考切入点**：区分当前刚更新节点的局部正规方程残差与全网各节点实时有效权重相对集中式最优解的全局 MSE 差距。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-04](../solutions/exercises/ch13.md#e13-04)
</details>

<a id="e13-05"></a>
#### E13-05：同时更新与有限步松弛对比算例

**题目**：在 §13.8 四麦相关噪声模型上（初值同 [E13-04](#e13-04)），分别运行全步长同时更新（$\alpha = 1$）与固定半步简化松弛（$\alpha = 1/2$），记录有效权重、NMSE、更新轮数与累计求解次数，并说明能否直接套用 $rS$-DANSE$^+$ 收敛定理。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-05">
<summary>查看思路提示与独立解答（卷三 · E13-05）</summary>

- **思考切入点**：在 §13.8 相关噪声模型上分别同步更新两节点（$\alpha=1$ 与简化半步 $\alpha=1/2$），逐轮统计有效权重、NMSE 与累计矩阵求解次数，再核对简化松弛是否满足 $rS$-DANSE$^+$ 定理的步长与更新结构前提。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-05](../solutions/exercises/ch13.md#e13-05)
</details>

<a id="e13-06"></a>
#### E13-06：多目标广播的秩不足

**题目**：采用式(13-17)的双源正交模型，节点 $1$ 需同时恢复 $s_1$ 和 $s_2$，但节点 $2$ 只广播单路和信号 $x_3 + x_4$。求两源的集中式最优 MSE、该单路广播下的实际 MSE，并给出达到双源无损的最小改动。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-06">
<summary>查看思路提示与独立解答（卷三 · E13-06）</summary>

- **思考切入点**：对照 DANSE 无损秩条件比较目标子空间维数（$S=2$）与节点 2 广播维数（$Q=1$），分别核算标量广播下两源的实际 MSE 并确定最小扩容路数。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-06](../solutions/exercises/ch13.md#e13-06)
</details>

<a id="e13-07"></a>
#### E13-07：零压缩和本地回退

**题目**：当远端节点因静音门控或故障发出全零广播（$\vec f_2 = \vec 0$）时，局部压缩协方差会出现什么异常？应如何安全回退？为何“远端广播为零”不等同于“远端噪声被滤除”？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-07">
<summary>查看思路提示与独立解答（卷三 · E13-07）</summary>

- **思考切入点**：将 $\vec f_2=\vec 0$ 代入局部压缩协方差 $\tilde{\mathbf R}_1$ 检查对应行列归零引发的奇异性，据此设计切除远端通道的本地双麦回退，并区分信号置零与噪声被抑制。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-07](../solutions/exercises/ch13.md#e13-07)
</details>

<a id="e13-08"></a>
#### E13-08：非半正定输入、病态矩阵与加载目标

**题目**：主对角为 $1$、非对角为 $2$ 的 $2 \times 2$ 实对称矩阵能否作为合法噪声协方差？它与正定病态矩阵 $\operatorname{diag}(1, 10^{-12})$ 有何本质区别？给协方差加对角加载 $\varepsilon\mathbf I$（$\varepsilon > 0$，遵循规范 `N6` 绝对对角加载约定）只是数值求逆技巧吗？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-08">
<summary>查看思路提示与独立解答（卷三 · E13-08）</summary>

- **思考切入点**：求两个矩阵的特征值以区分“含负特征值的非半正定矩阵”与“正定但高条件数的病态矩阵”，再从叠加独立各向同性传感器白噪声的角度解释对角加载 $\varepsilon\mathbf I$ 的物理含义。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-08](../solutions/exercises/ch13.md#e13-08)
</details>

<a id="e13-09"></a>
#### E13-09：PCM、浮点、复谱与发送方式

**题目**：计算 $16\,\mathrm{kHz}$ 单路时域 PCM16、时域 `float32`，以及 $N = 512, H = 256$ 的 `complex64` 单边复谱流净载荷比特率。四节点全连接网络每节点发一路时，物理层广播与逐接收者单播每周期各发几份报文？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-09">
<summary>查看思路提示与独立解答（卷三 · E13-09）</summary>

- **思考切入点**：用采样率或帧率乘每样本比特数（或每帧移 $H$ 对应的 $(N/2+1)$ 个复频点字节数）求净载荷速率，再统计 $U=4$ 全连接网中物理广播与逐接收者单播每周期发送的报文数。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-09](../solutions/exercises/ch13.md#e13-09)
</details>

<a id="e13-10"></a>
#### E13-10：每节点、全网矩阵与实际求解次数

**题目**：四个节点各有两支麦并各广播一路，以 `complex128`（每元素 $16$ 字节）存一套单频局部协方差。求单节点与全网总字节数并对比八麦集中式中心；说明为何不能拿外层更新轮数充当算力预算。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-10">
<summary>查看思路提示与独立解答（卷三 · E13-10）</summary>

- **思考切入点**：比较局部协方差维数 $L_u=M_u+(U-1)Q$ 与集中式总维数 $M=\sum_u M_u$ 对应的字节数（每节点 $16\,L_u^2$ 对集中式 $16\,M^2$），并按单节点实际线性求解次数而非外层轮数统计算力。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-10](../solutions/exercises/ch13.md#e13-10)
</details>

<a id="e13-11"></a>
#### E13-11：已知SRO与线性SRC补偿对照

**题目**：对比同步远端广播、$+100\,\mathrm{ppm}$ 错位远端流，以及按已知频偏做线性插值（SRC）补偿后的融合流。说明插值坐标方向，并解释补偿后稳窗 NMSE 为何能低于同步基准 $2/13$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-11">
<summary>查看思路提示与独立解答（卷三 · E13-11）</summary>

- **思考切入点**：先由远端实际采样率 $f_2=f_s(1+\rho_{\mathrm{sro}})$ 确定把远端样点映射回参考时间轴的插值索引方向，再从线性插值自带的低通平滑效应分析补偿后稳窗 NMSE 为何能略低于同步基准 $2/13$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-11](../solutions/exercises/ch13.md#e13-11)
</details>

<a id="e13-12"></a>
#### E13-12：缺口策略必须使用同一评分分母

**题目**：远端广播在稳窗中途连续丢失 $5$ 包（$800$ 点），对比“远端补零（保留原权重）”与“显式切回本地双麦 MWF”两种策略，手算缺口内解析误差与整段 $28800$ 点平均误差，说明为何两套窗口指标缺一不可。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-12">
<summary>查看思路提示与独立解答（卷三 · E13-12）</summary>

- **思考切入点**：先分别求 $800$ 样点丢包缺口内的解析 MSE，再将缺口 $800$ 点与正常稳窗 $28000$ 点合并到统一的 $28800$ 样点分母下核算整段平均误差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-12](../solutions/exercises/ch13.md#e13-12)
</details>

<a id="e13-13"></a>
#### E13-13：PCM16 远端传输界与三层稳窗评分对账

**题目**：（1）将白噪声算例的标量广播 $z_2 = 2x_3 - x_4 / 2$ 编码为 16 位 WAV（$\Delta = 1/32768$）并重读回浮点，乘接收系数 $2/13$ 融合，求链路量化幅度误差上界并与实测比对，再对比“两麦分别量化后加权”的上界；（2）说明图 65 的解析层、浮点层与磁盘 PCM 整型比值 $E_{\mathrm{PCM}} / P_{\mathrm{ref}}$（式(13-25)）为何接近却不必逐位相等。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-13">
<summary>查看思路提示与独立解答（卷三 · E13-13）</summary>

- **思考切入点**：先按均匀量化最大半步误差 $\Delta/2$ 乘接收权重 $|g_1|=2/13$ 求单路量化融合误差上界并与两麦分别量化后的误差上界对比，再从有限样本方差与磁盘整型截断解释图 65 三层比值的细微差异。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-13](../solutions/exercises/ch13.md#e13-13)
</details>

<a id="e13-14"></a>
#### E13-14：固定Jacobi耦合的发散反例

**题目**：设 $3 \times 3$ 矩阵 $\mathbf R$ 主对角元全为 $1$、非对角元全为 $0.9$，右端 $\vec r = [1, 1, 1]^\top$。从零初值执行块同时迭代 $\vec w^{i+1} = \vec w^i + \alpha\vec\rho^i$（$\vec\rho^i = \vec r - \mathbf R\vec w^i$），对比 $\alpha = 1$ 与 $\alpha = 1/2$ 的收敛性。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-14">
<summary>查看思路提示与独立解答（卷三 · E13-14）</summary>

- **思考切入点**：对 $\mathbf R=0.1\mathbf I_3+0.9\,\vec 1\vec 1^\top$ 写出迭代矩阵 $\mathbf M(\alpha)=\mathbf I_3-\alpha\mathbf R$ 的两个特征值，分别检查 $\alpha=1$ 与 $\alpha=1/2$ 时的谱半径是否小于 $1$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-14](../solutions/exercises/ch13.md#e13-14)
</details>

<a id="e13-15"></a>
#### E13-15：原定理的三个步长条件

**题目**：检验 $\alpha_i = 1/(i + 1)$、常值 $1/2$、几何序列 $2^{-i-1}$ 与平方倒数 $1/(i + 1)^2$（$i = 0, 1, 2, \ldots$）是否满足式(13-15)的三条准则；满足步长条件后，能否直接套用到不含 $\mathbf G_{uu}^{i+1}$ 的简化松弛更新？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-15">
<summary>查看思路提示与独立解答（卷三 · E13-15）</summary>

- **思考切入点**：逐项检验四个序列是否同时满足非增有界、级数发散（$\sum\alpha_i=\infty$）与平方级数收敛（$\sum\alpha_i^2<\infty$），再核对原定理对矩阵增益 $\mathbf G_{uu}^{i+1}$ 的结构依赖。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-15](../solutions/exercises/ch13.md#e13-15)
</details>

<a id="e13-16"></a>
#### E13-16：树上同样本求和的消息路径

**题目**：三节点链 $1 \leftrightarrow 2 \leftrightarrow 3$ 选节点 $1$ 为根，同一采样时刻各节点待累加标量为 $z_1 = 1, z_2 = 2, z_3 = 3$。列出上行与下行的每条有向消息，算出各节点恢复的其余节点之和，并说明断边或混入旧帧的后果。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-16">
<summary>查看思路提示与独立解答（卷三 · E13-16）</summary>

- **思考切入点**：在以节点 $1$ 为根的链 $1\leftrightarrow 2\leftrightarrow 3$ 上，先自叶向根累加子树部分和，再自根向叶分发“不含接收子树”的补集和，验证各节点恢复的其余节点之和并分析断边与帧错位后果。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-16](../solutions/exercises/ch13.md#e13-16)
</details>

<a id="e13-17"></a>
#### E13-17：GEVD白化与直接MWF相互核对

**题目**：针对式(13-19)的二阶相关噪声矩阵 $\mathbf R_{nn}$（主对角 $1$、非对角 $1/2$）与传递向量 $\vec a = [1, 2]^\top$，求白化总协方差的两个特征值，用 GEVD 低秩重构与直接正规方程核对权重及 MSE，并解释删去小特征值方向的物理意义。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-17">
<summary>查看思路提示与独立解答（卷三 · E13-17）</summary>

- **思考切入点**：对 $\mathbf R_{nn}=\mathbf L\mathbf L^H$ 做 Cholesky 分解并构造白化总协方差 $\mathbf L^{-1}\mathbf R_{xx}\mathbf L^{-H}$，求出两个特征值并验证仅保留 $\lambda_1>1$ 时恰好还原 $\vec w_{\mathrm{MWF}}$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-17](../solutions/exercises/ch13.md#e13-17)
</details>

<a id="e13-18"></a>
#### E13-18：广播版本切换后，怎样把统计换到同一坐标

**题目**：两节点观测 $x_1 = s + v_1$、$x_2 = s + v_2$（$d = s$，$s, v_1, v_2$ 零均值、互不相关、方差均为 $1$）。旧输入为 $\vec y = [x_1, x_2]^\top$；远端广播放大两倍后，新输入变为 $\vec y' = [x_1, 2x_2]^\top$。手算：（1）新旧各自一致坐标下的协方差、互相关与最优权重；（2）未经转换直接将新旧统计各取一半平均得到的混合权重与真实物理 MSE；（3）结合 §13.13 式(13-20)说明如何无损复用旧统计，并给出一般子空间切换不可逆的反例。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-18">
<summary>查看思路提示与独立解答（卷三 · E13-18）</summary>

- **思考切入点**：写出坐标变换矩阵 $\mathbf C=\operatorname{diag}(1,2)$ 使 $\vec y'=\mathbf C\vec y$，对比直接对新旧统计各半平均与按式(13-20)变换 $\mathbf C\mathbf R\mathbf C^H$ 后再合并的真实物理 MSE。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-18](../solutions/exercises/ch13.md#e13-18)
</details>

<a id="e13-19"></a>
#### E13-19：AES67/PTPv2亚微秒硬件同步预算与软件SRO-DANSE对照

**题目**：考察采样率 $f_s = 48\,\mathrm{kHz}$、分析频率 $f = 2.4\,\mathrm{kHz}$ 的双节点系统。

（1）在有线 AES67 / IEEE 1588 PTPv2 系统中，假设两个节点的 ADC 采样时钟均锁定到同一主时钟（$\rho_{\mathrm{sro}} = 0$），每个节点的固定偏置满足 $|\tau_u| \le \tau_{\mathrm{PTP}} = 1\,\mu\mathrm{s}$。求采样周期 $T_s$、最坏反向偏置相位差 $\phi_{\max}$，以及等权叠加 $\hat s = \frac{1}{2}(1 + e^{-\mathrm{j}\phi_{\max}})s$ 的功率衰减和相对节点 1 的归一化复波形误差功率。

（2）无线节点的晶振自由运行，相对采样率偏移为 $\rho_{\mathrm{sro}} = 100\,\mathrm{ppm}$。假设两路目标等幅且在起点同相。求每秒滑移样本数、滑过 $1$ 样本的时长、相位旋转速率、等权叠加首次 $180^\circ$ 相消时刻 $t_{\mathrm{null}}$，以及 $N = 1024, H = 512$ 下每帧补偿量。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-19">
<summary>查看思路提示与独立解答（卷三 · E13-19）</summary>

- **思考切入点**：第一问由 $T_s=1/f_s$ 与最坏相对偏置 $2\tau_{\mathrm{PTP}}$ 算出 $2.4\ \mathrm{kHz}$ 处的相移 $\phi_{\max}$ 及叠加功率衰减；第二问按 $\rho_{\mathrm{sro}}=100\ \mathrm{ppm}$ 计算每秒滑移样点、反相静音时刻 $t_{\mathrm{null}}=1/(2f\rho_{\mathrm{sro}})$ 与每帧移 $H=512$ 的相位补偿步长。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-19](../solutions/exercises/ch13.md#e13-19)
</details>

<a id="e13-20"></a>
#### E13-20：DASF统一子空间：分布式MWF、MVDR、GEVD与LCMV何时同方向、何时分道扬镳

**题目**：沿用 §13.8 的四麦跨节点相关噪声模型，取 $\vec a = [1, 1/2, 2, -1/2]^\top$、$\phi_s = 1$、$\mathbf R_{nn}^{-1}\vec a = [25, 4, 11, -24]^\top / 8$、$q = 61/8$，按 §13.14 的 DASF 框架分三阶段手算：

（1）证明集中式 MWF、单约束 MVDR（$\vec a^\top\vec w = 1$）与单位噪声范数主 GEVD 共线，并验证 $z_2 = 11x_3 - 24x_4$ 对三者同时无损；（2）加入干扰零陷 $\vec b = [0, 1, 1, 0]^\top$（$\mathbf C = [\vec a, \vec b], \vec f = [1, 0]^\top, P = 2$），求集中式 LCMV 解 $P_{n,\mathrm{LCMV}}^\star$ 与旧 MVDR 广播的噪声功率 $P_{n,\mathrm{stale}}$；

（3）再加入第三约束 $\vec c_3 = [0, 0, 0, 1]^\top$（$P = 3$），说明单路广播（$R = 1, L_u = 3$）为何锁死及 $R = 2$ 如何解锁。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-20">
<summary>查看思路提示与独立解答（卷三 · E13-20）</summary>

- **思考切入点**：先检验单目标下的集中式 MWF、MVDR 与主 GEVD 是否均与 $\mathbf R_{nn}^{-1}\vec a$ 共线，再随线性约束个数 $P$ 增加清点节点局部剩余自由度 $L_u-P$，看清 $R=1$ 锁死与 $R=2$ 解锁的界线。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-20](../solutions/exercises/ch13.md#e13-20)
</details>

<a id="e13-21"></a>
#### E13-21：DWACD启发的双窗互谱斜率估计与语音活动门控

本题构造了 DWACD 启发的双窗相位差法合成对照，专门验证互谱漂移斜率与已知活动门控的作用（不含原 DWACD 的相干归一化与递归状态；估计之后的插值重采样与缺包重连流程可回看[§13.15 的三部手机实录](#clock-recovery-recordings)）。

**题目**：沿用 §13.15 式(13-23)的互谱符号约定 $\hat G_{12}[k,\ell] = \hat{\mathbb{E}}[X_1[k,\ell]\,X_2^*[k,\ell]]$，设 $f_s = 16\,\mathrm{kHz}, N = 512, H = 256$（$16\,\mathrm{ms}$），真实频偏 $\rho_{\mathrm{sro}} = +100\,\mathrm{ppm} = 10^{-4}$，静态时差 $\tau_0 = 1.75$ 样本。

取两段各长 $L_w = 100$ 帧、名义间距 $B = 200$ 帧（$3.2\,\mathrm{s}$）的分析段，在 $k \in [16, 128]$（$500$～$4000\,\mathrm{Hz}$）上用 $P[k] = \bar G_{12}^{(2)}[k]\big(\bar G_{12}^{(1)}[k]\big)^*$ 与复内积寻峰估计 $\hat\rho_{\mathrm{sro}}$：

（1）手算累积漂移 $\Delta n_{\mathrm{true}}$、相位斜率 $\alpha_{\mathrm{true}}$、端点相位与帧内漂移 $|\rho_{\mathrm{sro}}| N$，并说明为何复内积寻峰不受 $k = 128$ 处 $2\pi$ 主值卷绕影响；（2）活动帧设相干宽带语音加独立底噪（$P_s = 100, P_n = 1$），非活动帧设不相关静音或突发噪，在固定种子 `13021`、$20$ 次重复下对比**联合活动门控双窗估计**与**无门控平均**在对称/非对称静音及突发噪声工况下的精度。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch13.md#e13-21">
<summary>查看思路提示与独立解答（卷三 · E13-21）</summary>

- **思考切入点**：先由间距 $B=200$ 帧（$3.2\ \mathrm{s}$）和 $\rho_{\mathrm{sro}}=+100\ \mathrm{ppm}$ 算出累积漂移 $\Delta n_{\mathrm{true}}$、相位斜率及 $k=128$ 处的端点相位，说明复内积寻峰为何绕开主值卷绕，再对比联合活动门控与无门控平均在静音及局部突发噪声下的稳健性。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch13.md#e13-21](../solutions/exercises/ch13.md#e13-21)
</details>

<a name="sec-13-17"></a>

### 13.17 原始资料与继续阅读

以下文献、开源数据集与技术规范支撑本章的分布式压缩子空间理论、树形拓扑加速、盲时钟同步、异构多设备神经前端与低码率压缩边界：

- Bertrand, A. 与 Moonen, M.，*Distributed Adaptive Node-Specific Signal Estimation in Fully Connected Sensor Networks — Part I: Sequential Node Updating*，*IEEE Transactions on Signal Processing* 58(10), 5277–5291, 2010（[技术报告 09-65](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf)）及 *Part II: Simultaneous and Asynchronous Node Updating*，*IEEE Transactions on Signal Processing* 58(10), 5292–5306, 2010（[技术报告 09-178](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf)）：确立顺序 DANSE、基底对齐同时更新 $rS$-DANSE$^+$ 与异步 $rA$-DANSE$^+$ 理论。
- Bertrand, A. 等，IWAENC 2010（[作者全文](https://homes.esat.kuleuven.be/~abertran/reports/IWAENC10.pdf)）：给出频域 SDW-MWF 接入 WOLA 帧处理的在线实现细节。
- Szurley, J.、Bertrand, A. 与 Moonen, M.，*Topology-Independent Distributed Adaptive Node-Specific Signal Estimation in Wireless Sensor Networks*，*IEEE TSIPN* 3(1), 130–144, 2017（[技术报告 15-87](https://homes.esat.kuleuven.be/~abertran/reports/15-87.pdf)）：提出基于树形去自环部分和与发送端逆变换规范化 $\mathbf P_u = \mathbf F_u\mathbf G_u^{-1}$ 的 TI-DANSE。
- Serizel 等 (2014) 与 Hassani、Bertrand、Moonen，*GEVD-Based Low-Rank Approximation for DANSE*，2016（[作者稿](https://ftp.esat.kuleuven.be/SISTA/abertran/reports/GEVD_DS_TSP2016.pdf)）：推导噪声白化 GEVD 低秩重构与顺序 GEVD-DANSE 收敛。
- Didier、van Waterschoot、Doclo 与 Moonen，*SRO Estimation and Compensation for DANSE*，*IEEE OJSP* 4, 71–79, 2023（[arXiv:2211.02489v2](https://arxiv.org/html/2211.02489v2)）；Didier 等，TI-GEVD-DANSE（EUSIPCO 2024，[作者稿](https://ftp.esat.kuleuven.be/sista/pdidier/eusipco2024/eusipco24_pdidier_submission_v1.pdf)，[arXiv:2407.14172](https://arxiv.org/abs/2407.14172)）、TI-DANSE$^+$（[2025 会议稿](https://arxiv.org/html/2506.20001v1)；[IEEE TSIPN 2026](https://doi.org/10.1109/TSIPN.2026.3674663)，[arXiv:2506.02797v2](https://arxiv.org/html/2506.02797v2)）与 TI-dMWF（[arXiv:2607.05561](https://arxiv.org/abs/2607.05561)）；前沿持续追踪见[活体生态年鉴分布式阵列前沿追踪](../ecosystem/frontiers.md#sec-wasn-frontiers)。
- Musluoglu、Hovine 与 Bertrand，*DASF Part I/II*，*IEEE TSP* 71, 1863–1894, 2023（[DOI: 10.1109/TSP.2023.3277738](https://doi.org/10.1109/TSP.2023.3277738)）；Musluoglu 与 Bertrand，*F-DASF*，*IEEE TSIPN* 2025（[DOI: 10.1109/TSIPN.2025.3546462](https://doi.org/10.1109/TSIPN.2025.3546462)，[arXiv:2309.06278](https://arxiv.org/abs/2309.06278)）；Yang 等，*Distributed WPE*（[arXiv:2312.03034](https://arxiv.org/abs/2312.03034)）；Markovich-Golan 等，*IEEE TASLP* 21(2), 343–356, 2013。
- Cattivelli 与 Sayed，*IEEE TSP* 58(3), 1035–1048, 2010；Sayed，*Foundations and Trends in ML* 7(4–5), 311–801, 2014（[DOI: 10.1561/2200000051](https://doi.org/10.1561/2200000051)）：阐述 Diffusion LMS 参数融合范式。
- 盲 SRO 估计与开源异步基准：Gburrek、Schmalenstroeer 与 Haeb-Umbach，*Online WACD/DWACD*，ICASSP 2022（[arXiv:2110.12820](https://arxiv.org/abs/2110.12820)）；Chinaev 等，*IEEE/ACM TASLP* 29, 1881–1896, 2021（DXCP-PhaT）；[LibriWASN 1.0.0](https://doi.org/10.5281/zenodo.7960972)；[DiPCo](https://doi.org/10.5281/zenodo.8122551)。
- 几何无关神经前端、量化协同与压缩域 BSS：Luo 等，*TAC / FaSNet-TAC*，ICASSP 2020（[arXiv:1910.14104](https://arxiv.org/abs/1910.14104)）；Yoshioka 等，*VarArray*，ICASSP 2022（[arXiv:2110.05745](https://arxiv.org/abs/2110.05745)）；Chen 等，*UniArray*，2025（[arXiv:2503.05110](https://arxiv.org/abs/2503.05110)）；Masuyama 等，*FlexIO*，ICASSP 2026（[arXiv:2510.21485](https://arxiv.org/abs/2510.21485)）；OnlineSpatialNet MIMO 神经协方差（[arXiv:2604.11179](https://arxiv.org/abs/2604.11179)）；Benslimane、Serizel 等，*MN-TANGO*（[arXiv:2607.08645](https://arxiv.org/abs/2607.08645)）与 *RT-Tango*（[arXiv:2607.01834](https://arxiv.org/abs/2607.01834)）；Weiss，*Distributed BSS from Compressed Mixtures*，*IEEE TSP* 2026（[arXiv:2611.23024](https://arxiv.org/abs/2611.23024)）。
- 异构多设备会议转写基准：CHiME-8 DASR 与 STCON / NTT 流水线（[arXiv:2407.16447](https://arxiv.org/abs/2407.16447)、[arXiv:2410.13411](https://arxiv.org/abs/2410.13411)）及 MOVER 跨系统融合（[arXiv:2502.09859](https://arxiv.org/abs/2502.09859)、[arXiv:2508.05055](https://arxiv.org/abs/2508.05055)）；NOTSOFAR-1（Vinnikov 等，Interspeech 2024，原任务为单设备）。
- 同步协议与本仓手册：RTP/RTCP（[RFC 3550 §5.1/§6.4.1](https://www.rfc-editor.org/rfc/rfc3550)）；缺失协方差非半正定说明（[R `cor` 文档](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/cor.html)）；本仓[工业实现手册](../codes/chapters/ch00/research/03_industrial_deployment.md)与[练习音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

> **章尾接力棒**：掌握无线节点压缩协同、盲 SRO 闭环同步与异构多设备神经前沿后，下一章[第 14 章：空间声场采集、参数化编码与可穿戴阵列](14_spatial-wearable-arrays.md)转向耳机、助听器与智能眼镜形态。

---

> 📄 本篇信息：编号插图 9 张 + 真实音频听诊室语谱图 3 张 ｜ [回首页](00_overview.md)
