🌐 **简体中文** ｜ [English](../chapters_en/05_beamforming.md)

> 第 5 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 4 章](04_doa-estimation.md) ｜ 下一篇：[第 6 章](06_aec.md) · 数学预备：[第 0 章关卡 2B](00_math-foundations.md#sec-0-4)

---

## 5. 波束形成（Beamforming）

> **章首导航**
> - **按基础直跳**：**零基础读者**请先戴上耳机听完下方 **G04-BF 零 Oracle 真实多麦波束主听诊台** 与 LOCATA 15 麦实录，再沿双轨表的 **第一轨核心主干** 顺读；**语音 / 阵列工程师**可直跳 [§5.3 含目标 MPDR 失配自消与特征域 $O(M)$ 二分对角加载](#sec-5-3)、[§5.6 GSC 阻塞矩阵与泄漏保护](#sec-5-6) 与 [§5.9 可微混合波束与全神经空谱滤波](#sec-5-9)。
> - **三档参考耗时**：速览 **30 分钟**（听 G04-BF 五轨真实演进 + 抓图 200 主线与 2 麦风扇口算例）｜ 精读 **120 分钟**（推通 MVDR/LCMV/GSC/SDW-MWF 经典体系与 SpatialNet/oSpatialNet 现代架构）｜ 动手 **150 分钟**（跑通 Toy 06、Toy 15、四麦实验室与核心习题）。
> - **跨章接力棒**：承接[第 4 章](04_doa-estimation.md)估出的声源方向与精度边界；本章确立全书 **MVDR、LCMV、GSC、SDW-MWF、特征域 WNG 对角加载** 的统一物理推导底座，并深入拆解至 2026 年的**可微混合波束与全神经空谱滤波**；下一站[第 6 章](06_aec.md)将对付比房间侧向干扰更猛烈的近端扬声器回声（AEC）。

### 章首导航：学完收获、演进全景与首屏真实听诊钩子

**① 本章目标与双轨阅读节奏**：上一章我们找出了说话人在哪个方向；本章回答下一个核心问题——**如何组合多只麦克风的波形，把目标说话人干净捞出来、把旁侧干扰与背景噪声压下去？**全章以“经典物理波束（约 55%）+ 现代可微混合波束与全神经空谱滤波（约 45%）”双支柱编排：前半部确立全书 MVDR、LCMV、GSC、SDW-MWF 与特征域对角加载的唯一主推导来源；后半部完整剖析从掩码解析波束、复数可微求解、ADL-MVDR/GRNN-BF、FaSNet-TAC、FT-JNF/McNet/NBSS/TF-GridNet、EaBNet/TaylorBeamformer 到 SpatialNet/oSpatialNet-Mamba 及 2025–2026 几何自适应前沿的精确张量流、训练配方、流式因果缓存与实测榜单。

| 阅读轨道 | 对应小节 | 本遍学习目标 |
|---|---|---|
| **第一轨 · 核心主干（首遍顺读）** | `§5.1` → `§5.2`（DSB）→ `§5.3`（MVDR/MPDR 与特征域 WNG 加载）→ `§5.4`（超指向 WNG 权衡）→ `§5.5`（LCMV 与 SDW-MWF）→ `§5.6`（GSC）→ `§5.7`（后置滤波与盲 MCRA-SPP）→ `§5.9`（可微波束与全神经空谱滤波）→ `§5.10` | 贯通“固定对齐 → 自适应零陷 → 弥散特例权衡 → 多约束与维纳折中 → GSC 在线对消 → 盲 SPP 与现代可微/全神经空谱滤波”完整主线 |
| **第二轨 · `[★★ 进阶选读]`（按需细读）** | `§5.3.1`（稳健 SOCP / RCB / FIB）、`§5.4.1`（一阶与二阶 DMA 与垫圈漏气）、`§5.5.2`（时域 Frost）、`§5.8`（球谐三维指针） | 深入抗失配凸优化（完整证明见[进阶深度手册](../deep-dives/doa-bf-advanced.md#sec-5-1)）、紧凑差分阵列气密雷区、低延迟时域投影与球谐扩展 |

**② 五大经典与现代演进全景及核心缩写**：先看清经典五大波束如何步步修补上一代的痛点（图 200），再记住五个高频缩写：**SCM**（空间协方差矩阵）、**RTF**（相对传递函数）、**MVDR / MPDR**（基于纯噪 $\mathbf R_{nn}$ / 总观测 $\mathbf R_{xx}$ 的最小方差/最小功率无失真波束）、**SPP**（逐时频点语音存在概率）与 **SSM**（选择性状态空间模型，如 Mamba）。

![图200：第 5 章五大波束形成算法演进全景](../figures/fig200_beamforming_family_roadmap.png)

> **怎么读图 200**：从左到右构成一条无缝修补链——`01 DSB` 只对齐目标不看干扰；`02 MVDR` 学会在干扰处挖深坑并用对角加载防自消；`03 LCMV / GSC` 升级多约束并拆成无约束在线自适应；`04 MWF / SDW-MWF` 放宽 $0\ \mathrm{dB}$ 硬约束、用 $\mu$ 连续权衡降噪与保真；`05 神经掩码与全神经空谱滤波` 引入深度学习估计 $\hat{\mathbf R}_{nn}$ 或端到端建模空谱特征，推动真实远场性能跨代跃升。

**③ 首屏主听诊台：`G04-BF` 零 Oracle 真实多麦波束演进（RealMAN 真录 + WestlakeU SpatialNet 官方实跑）**：在看第一条公式之前，先戴上耳机调低音量，依次试听 **G04-BF 真实多麦主听诊台** 的 5 段真实音频并对照波形语谱图。全部 5 轨均来自真实物理阵列录音与官方开源模型实跑，**不使用任何真值干扰谱或 Oracle 掩码**；同时可打开零安装交互页[四麦波束形成实验室](../assets/readme/lab/array-lab.html)拖动指向角与对角加载，或运行微玩具 [Toy 06](../micro_toys/toy06_mvdr_self_cancel.py) 与 [Toy 15](../micro_toys/toy15_diff_mvdr_wng.py) 复现关键现象。

| 试听成员与真实母带 | 算法与盲运行配置（0 Oracle） | 实测 SRMR 清晰度 | 可听与语谱特征 |
|---|---|---:|---|
| 1. [RealMAN 单麦原始直录](../assets/real_audio_clinic_v3/audio/g04bf_single_mic_raw.wav) | `OfficeRoom3` 麦 1 真实移动单麦直录 | `13.42 dB` | 真实室内混响与环境底噪清晰可见，作零 Oracle 基线 |
| 2. [盲 GCC-PHAT 延迟求和 DSB](../assets/real_audio_clinic_v3/audio/g04bf_blind_dsb.wav) | 4 麦盲时延 `[0.00, 0.79, 0.97, 0.86]` 样本对齐求和 | `13.26 dB` | 无目标自消风险，但在真实房间相干底噪下改善温和 |
| 3. [盲 MCRA-SPP 加载 MVDR](../assets/real_audio_clinic_v3/audio/g04bf_blind_mcra_mvdr.wav) | 盲 MCRA-SPP（`mean_spp=0.376`）+ 盲 GEVD-RTF + `diag_load=0.02` | **`14.05 dB`** | 全程零 Oracle，真实室内背景噪声与混响拖尾明显收敛 |
| 4. [SpatialNet 官方输入（REVERB 远场）](../assets/real_audio_clinic_v3/audio/g04bf_spatialnet_demo_in.wav) | REVERB Challenge 真实远场多麦参考未处理输入 | `14.49 dB` | 远场强混响导致音节拖尾粘连、高频齿音糊散 |
| 5. [SpatialNet 官方实跑输出](../assets/real_audio_clinic_v3/audio/g04bf_spatialnet_demo_out.wav) | WestlakeU `SpatialNet-small` 窄带-跨带全神经空谱滤波 | **`16.39 dB`** | 语谱谐波边界锐利，混响尾与背景噪声被大幅剥离 |

![G04-BF 轨 1：RealMAN 真实移动单麦直录波形与语谱图](../assets/real_audio_clinic_v3/plots/g04bf_single_mic_raw.webp)

![G04-BF 轨 2：盲 GCC-PHAT 4 麦延迟求和 DSB 波形与语谱图](../assets/real_audio_clinic_v3/plots/g04bf_blind_dsb.webp)

![G04-BF 轨 3：盲 MCRA-SPP + 盲 GEVD-RTF 加载 MVDR 波形与语谱图](../assets/real_audio_clinic_v3/plots/g04bf_blind_mcra_mvdr.webp)

![G04-BF 轨 4：REVERB 远场真实录音输入（SpatialNet 官方配对基准）](../assets/real_audio_clinic_v3/plots/g04bf_spatialnet_demo_in.webp)

![G04-BF 轨 5：WestlakeU SpatialNet-small 官方实跑输出波形与语谱图](../assets/real_audio_clinic_v3/plots/g04bf_spatialnet_demo_out.webp)

**延伸双组实录与可控上限对照（保留 LOCATA 15 麦大阵 + 可控双人声机制解剖）**：

- **真实房间 15 麦实录（LOCATA 开发集，A 为目标、B 为竞争干扰，同组共用增益）**：
  [单麦原始第 7 路](../assets/readme/cases/locata/before.wav) ｜ [15 麦延迟求和 DSB（干扰降 9.0 dB）](../assets/readme/cases/locata/after.wav) ｜ [15 麦加载 MVDR（干扰降 16.4 dB）](../assets/readme/cases/locata/mvdr.wav) ｜ [MVDR + 后置滤波（干扰降 21.9 dB）](../assets/readme/cases/locata/focus.wav)（数据说明与电平图见[LOCATA 说明](../assets/readme/cases/locata/NOTICE.txt)与[电平对比图](../assets/readme/cases/locata/levels.svg)）。
- **可控自由场机制对照（仅作理论纯噪上界与失配自消解剖，区别于上方零 Oracle 盲跑）**：场景为 $0^\circ$ 目标男声、$+55^\circ$ 干扰女声叠加底噪，用以对比理论纯噪 $\mathbf R_{nn}$ 天花板与含目标 $\mathbf R_{xx}$ 偏 $12^\circ$ 自消的反差：

| 试听成员（机制对照） | 工作模式与协方差来源 | 输出 SINR | 目标男声增益 | 可听现象 |
|---|---|---:|---:|---|
| 1. [单麦原始混合](../assets/real_audio_clinic/audio/g04_single_mic.wav) | 单麦原始拾音 | $-0.04\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | 男女声等响缠绕，难以专注听清男声 |
| 2. [4 麦延迟求和 DSB](../assets/real_audio_clinic/audio/g04_dsb.wav) | 对准 $0^\circ$ 固定等权相加 | $+0.77\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | 主瓣较宽，女声干扰仅略微减弱 |
| 3. [纯噪协方差 $\mathbf R_{nn}$ 精准 MVDR](../assets/real_audio_clinic/audio/g04_mvdr.wav) | **理论纯噪 $\mathbf R_{nn}$ 上界** + 精准 $0^\circ$ 导向 | **$+26.18\ \mathrm{dB}$** | $0.00\ \mathrm{dB}$ | $+55^\circ$ 女声被深零陷压净，男声干净浮现 |
| 4. [总观测协方差 $\mathbf R_{xx}$ 失配 $12^\circ$ MPDR](../assets/real_audio_clinic/audio/g04_mvdr_mismatch_12deg.wav) | **含目标 $\mathbf R_{xx}$** + 偏 $12^\circ$（极小加载） | $+6.54\ \mathrm{dB}$ | **$-5.92\ \mathrm{dB}$** | 含目标协方差误把男声当干扰压制，男声明显发虚自消 |

> **适用范围与复现提示**：本章主听诊台 G04-BF 采用 RealMAN（CC-BY-4.0）真实多麦录音与 WestlakeU SpatialNet 官方配对音频，并辅以 LOCATA 15 麦实录（ODC-By 1.0）；数理核验练习保留可控合成 WAV，通用口径见[15 分钟入门指南](00a_quickstart.md)；开源波束形成库接口差异汇总于[空间处理研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md)。

<a name="sec-5-1"></a>

### 5.1 统一问题表述

把麦克风阵列想成一盏可调角度的**“声学手电筒”**：把各麦的传播时差补齐后相加，目标方向汇聚成高亮的**主瓣**；偏离方向被压成较弱的**旁瓣**；自适应波束还能在干扰方向专门挖出黑暗的**零陷**。

在 STFT 频域中，全书统一采用下标 $[k,\ell]$（频点 $k$ 在前、帧 $\ell$ 在后）。把第 $k$ 频点、第 $\ell$ 帧的 $M$ 路复数谱排成列向量 $\vec x[k,\ell]\in\mathbb C^{M\times 1}$，复权重列向量记为 $\vec w[k,\ell]\in\mathbb C^{M\times 1}$，波束形成输出是一个复标量：

$$y[k,\ell] = \vec{w}^H[k,\ell]\,\vec{x}[k,\ell].\tag{5-1}$$

沿用全书几何与前向傅里叶核 $e^{-\mathrm{j}2\pi ft}$ 约定：均匀线阵麦 1 在原点 $x_1=0$，后续阵元沿 $+x$ 轴等距排列（间距 $d$）；方位角 $\theta$ 自正横 $+y$ 轴向 $+x$ 顺时针量起，第 $m$ 麦（$m=1,\dots,M$）的远场导向矢量分量为

$$a_m(f,\theta)=e^{+\mathrm{j}2\pi f(m-1)d\sin\theta/c}.\tag{5-2}$$

后文固定单时频点推导时省略 $[k,\ell]$。牢记式(5-1)的共轭内积约定：真正乘到第 $m$ 路信号 $x_m$ 上的是共轭复系数 $w_m^*=|w_m|e^{-\mathrm j\angle w_m}$——幅度 $|w_m|$ 调这一路音量，相角 $-\angle w_m$ 给波形移相，最后 $M$ 路相加。

工程声场中的背景噪声通常拆成三类空间协方差模型（遵循规范 N2，严格区分传感器底噪 $\mathbf R_{vv}$ 与总干扰加噪声 $\mathbf R_{nn}$）：

- **空间白噪声**（$\mathbf R_{vv}=\phi_v\mathbf I$）：各麦电子热噪互不相关，无法靠通道相减消除；
- **三维各向同性弥散噪声**（$\mathbf R_{\mathrm{diff}}=\phi_d\mathbf\Gamma$）：房间晚期混响，空间相干矩阵元素为 $[\mathbf\Gamma]_{ij}=\operatorname{sinc}(2fd_{ij}/c)$（二维水平面换为 $J_0(2\pi fd_{ij}/c)$，[第 0 章 §0.5.4](00_math-foundations.md#sec-0-5-4)）；低频小间距时 $[\mathbf\Gamma]_{ij}\to 1$，相邻阵元高度同相；
- **定向点干扰**（$\phi_i\vec a(\theta_i)\vec a^H(\theta_i)$）：秩一外积矩阵，各麦波形锁死固定相位差，旋转相减即可挖出深零陷。

用两把标尺衡量任意权重 $\vec w$ 的稳健性与降噪能力——**白噪声增益（WNG）**与**球面弥散指向性指数（DI）**：

$$\begin{aligned}
G_{\mathrm{WNG}}&=\frac{|\vec{w}^H\vec{a}|^2}{\vec{w}^H\vec{w}},\qquad
\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}G_{\mathrm{WNG}},\\
Q&=\frac{|\vec{w}^H\vec{a}|^2}{\vec{w}^H\mathbf{\Gamma}\vec{w}},\qquad
\mathrm{DI}=10\log_{10}Q.
\end{aligned}\tag{5-3}$$

当满足无失真约束 $\vec w^H\vec a=1$ 时，$G_{\mathrm{WNG}}=1/\|\vec w\|_2^2$。看一组极简数字感受 WNG 的威力：对正横双麦 $\vec a=[1,1]^\top$，等权平均 $\vec w=[0.5,0.5]^\top$ 把白噪功率减半为 $0.5$（$\mathrm{WNG}=+3.01\ \mathrm{dB}$）；若硬用大数反相权重 $\vec w=[+5,-4]^\top$，虽然目标响应仍为 $5-4=1$，不相关底噪功率却按平方暴涨到 $5^2+(-4)^2=41$ 倍（$\mathrm{WNG}=-16.13\ \mathrm{dB}$），底噪瞬间放大。

#### 时域滤波与频域权重

宽带语音既可用 STFT 逐频点加权再重叠相加，也可在时域做多抽头 FIR 滤波求和（如 §5.5.2 的 Frost）。从频域权重回到因果时域实现须守住三条底线：正负频共轭对称保证实输出、补零避免圆周卷积混叠，以及引入统一基准延迟并用分数延迟 FIR（Farrow 或加窗 $\operatorname{sinc}$）实现斜入射亚采样对齐（[第 2 章 E02-20](02_basics-signal-model.md#e02-20)）。

<a name="sec-5-2"></a>

### 5.2 延迟求和波束形成器（DSB）：“合唱前先把大家对齐”

**延迟求和波束形成器（Delay-and-Sum Beamformer，DSB）**不依赖任何在线噪声统计，只按目标导向 $\vec a(\theta_0)$ 对齐各路相位后等权平均（非单位模导向写作 $\vec a/\|\vec a\|_2^2$）：

$$\vec{w}_{\mathrm{DSB}} = \frac{1}{M}\vec{a}(\theta_0).\tag{5-4}$$

![图196：延迟求和波束（DSB）双重视角——时域拉齐波峰与频域拨正表针](../figures/fig196_dsb_clock_dial_alignment.png)

> **怎么读图 196**：延迟求和在时域和频域干的是同一件事——左列 (a)→(c) 把错开的 4 路波形波峰经延迟线拉到同一条绿虚线上；右列 (b)→(d) 在复平面把散开的 4 根时钟表针乘以补偿相位 $e^{+\mathrm{j}m\Delta\phi}$ 齐刷刷拨回 3 点钟 $0^\circ$ 方向，实现满格 $4\times$ 同相叠加。

#### 双麦手算、阵因子与白噪声增益硬上限

取双麦 $d=4\ \mathrm{cm}$、$f=1\ \mathrm{kHz}$、$\theta_0=30^\circ$：几何时差 $\Delta\tau=58.3\ \mu\mathrm{s}$（相位差 $0.366\ \mathrm{rad}\approx 21^\circ$），$\vec a=[1,e^{+\mathrm{j}0.366}]^\top$，$\vec w_{\mathrm{DSB}}=\vec a/2$。在 $y=\vec w^H\vec x$ 中，麦 2 乘 $w_2^*=0.5e^{-\mathrm{j}0.366}$（等效推迟 $58.3\ \mu\mathrm{s}$）实现同相叠加，独立白噪声功率减半，信噪比提升 $+3.01\ \mathrm{dB}$。

相比之下，从另一侧端射 $-90^\circ$ 来的干扰两路夹角拉大到 $63^\circ$，合成幅度缩至 $0.853$（$-1.38\ \mathrm{dB}$）。若把间距放宽到半波长 $d=\lambda/2$ 且瞄准正横 $0^\circ$，端射 $+90^\circ$ 干扰两路恰好反相 $180^\circ$ 直接抵消归零。

记残余相位差 $\psi=(2\pi d/\lambda)(\sin\theta-\sin\theta_0)$，单位响应均匀线阵的复方向图（推导见[第 2 章 §2.6](02_basics-signal-model.md#sec-2-6)）为

$$B_{\mathrm{DSB}}(\psi)=e^{\mathrm{j}(M-1)\psi/2}\frac{\sin(M\psi/2)}{M\sin(\psi/2)}.\tag{5-5}$$

记住 DSB 的三条物理规律：① 大阵主瓣宽度 $\Delta\theta_{3\mathrm{dB}}\approx 0.886\lambda/(Md\cos\theta_0)$，$d>\lambda/2$ 时出现空间混叠栅瓣；② 均匀加权第一旁瓣随 $M=3,4,8,\infty$ 依次为 $-9.5,-11.3,-12.8,-13.3\ \mathrm{dB}$，换 Dolph–Chebyshev 窗可压旁瓣但会展宽主瓣；③ 由柯西—施瓦茨不等式 $1=|\vec w^H\vec a|^2\le M\|\vec w\|_2^2$，**任何无失真线性波束都无法超越 DSB 的白噪声增益硬上限 $G_{\mathrm{WNG}}\le M$**。

```text
多通道 STFT X[k,l] (M, F, T) ──► 目标导向 a(f_k, theta_0) (M, F)
                                         │
                                         ▼  w_DSB[k] = a[k] / ||a[k]||_2^2
                                 逐频共轭内积 Y[k,l] = w_DSB^H[k] X[k,l]
                                         │
                                         ▼  WOLA iSTFT
                                 输出波形 y[n] (WNG 达硬上限 M, 零收敛延迟)
```

DSB 的 $+3.01\ \mathrm{dB}$ 增益严格依赖通道噪声互不相关。按序试听以下四段同增益合成对照音频（请先调低音量）：

- [对齐目标参考](../codes/chapters/ch05/audio/correlation_reference.wav) ｜ [单麦含噪观测](../codes/chapters/ch05/audio/correlation_single.wav) ｜ [独立噪声两麦平均（降噪 $3.01\ \mathrm{dB}$）](../codes/chapters/ch05/audio/correlation_independent.wav) ｜ [完全相同噪声两麦平均（改善 $0\ \mathrm{dB}$）](../codes/chapters/ch05/audio/correlation_common.wav)

**DSB 失效边界**：DSB 零病态、算力极省、WNG 最高，是最可靠的保底基线；但它看不见房间里的强定向干扰，低频孔径不足时主瓣极宽，且在强相干环境噪声下（如主听诊台 `g04bf_blind_dsb.wav` 的真实办公室场景）增益远低于白噪理想上界。下一节我们让波束形成器观测噪声统计，直奔自适应 MVDR。

<a name="sec-5-3"></a>

### 5.3 最小方差无失真响应（MVDR 与 MPDR）与对角加载

DSB 对所有干扰一视同仁；**最小方差无失真响应（MVDR，亦称 Capon 波束形成器）**则从噪声统计出协方差 $\mathbf R_{nn}=\mathbb E[\vec n\vec n^H]$，在保证目标方向原样通过（$\vec w^H\vec a(\theta_0)=1$）的条件下，把输出噪声总功率 $\vec w^H\mathbf R_{nn}\vec w$ 压到最低：

$$\min_{\vec w}\;\vec w^H\mathbf R_{nn}\vec w,\qquad \text{s.t.}\;\vec w^H\vec a(\theta_0)=1.\tag{5-6}$$

> **随读微卡片：复向量 Wirtinger 求导三法则**
>
> 实值功率 $J(\vec w)=\vec w^H\mathbf R_{nn}\vec w$ 同时依赖 $\vec w$ 与共轭 $\vec w^*$，不满足复变解析条件。Wirtinger 微积分把 $\vec w$ 和 $\vec w^*$ 形式上当作**两个独立变量**，固定 $\vec w$ 仅对 $\vec w^*$ 求偏导并令其为零，等价于同时令实部与虚部梯度全为零（[第 0 章 §0.4.1](00_math-foundations.md#sec-0-4-1)）。实战只需记住三条规则：
>
> 1. $\dfrac{\partial(\vec w^H\mathbf R\vec w)}{\partial\vec w^*}=\mathbf R\vec w$（$\vec w$ 视作常数，无系数 $2$）；
> 2. $\dfrac{\partial(\vec w^H\vec a)}{\partial\vec w^*}=\vec a$，而仅含 $\vec w$ 的 $\dfrac{\partial(\vec a^H\vec w)}{\partial\vec w^*}=\vec 0$；
> 3. 复约束须成对写成实值项 $\lambda_{\mathrm{LM}}(1-\vec w^H\vec a)+\lambda_{\mathrm{LM}}^*(1-\vec a^H\vec w)$，以保证拉格朗日函数恒为实数。

**闭式解与全局最优证明**：设 $\mathbf R_{nn}\succ\mathbf 0$ 且 $\vec a\ne\vec 0$，记 $q=\vec a^H\mathbf R_{nn}^{-1}\vec a>0$。构造实值拉格朗日函数 $L(\vec w,\lambda_{\mathrm{LM}})=\vec w^H\mathbf R_{nn}\vec w+\lambda_{\mathrm{LM}}(1-\vec w^H\vec a)+\lambda_{\mathrm{LM}}^*(1-\vec a^H\vec w)$。

应用上述三条法则对 $\vec w^*$ 求导置零，得 $\mathbf R_{nn}\vec w-\lambda_{\mathrm{LM}}\vec a=\vec 0\Rightarrow\vec w=\lambda_{\mathrm{LM}}\mathbf R_{nn}^{-1}\vec a$。代回约束 $1=\vec w^H\vec a=\lambda_{\mathrm{LM}}^* q$ 解得实数乘子 $\lambda_{\mathrm{LM}}=1/q$，由此导出全书 **MVDR 唯一核心闭式解**（最小残留噪声功率 $P_{n,\min}=1/q$）：

$$\vec w_{\mathrm{MVDR}}=\frac{\mathbf R_{nn}^{-1}\vec a}{\vec a^H\mathbf R_{nn}^{-1}\vec a}.\tag{5-7}$$

从代数与几何两方面确认最优性：第一，任取满足 $\vec w^H\vec a=1$ 的权重写成 $\vec w_{\mathrm{MVDR}}+\Delta\vec w$（$\Delta\vec w^H\vec a=0$），展开后交叉项精确消去，得 $\vec w^H\mathbf R_{nn}\vec w=\frac{1}{q}+\Delta\vec w^H\mathbf R_{nn}\Delta\vec w\ge\frac{1}{q}$，故式(5-7)是唯一全局最小值。

第二，定义白化观测 $\tilde{\vec x}=\mathbf R_{nn}^{-1/2}\vec x$ 与反变权重 $\tilde{\vec w}=\mathbf R_{nn}^{+1/2}\vec w$（见下方图 96(a)），在白化空间中噪声化为单位阵，最优解退化为普通匹配滤波 $\tilde{\vec w}\propto\tilde{\vec a}$，映回原空间恰好就是 $\vec w\propto\mathbf R_{nn}^{-1}\vec a$。

#### 灵魂门槛 5：纯实数 2 麦风扇口算例 `[1.75, -0.75]`（一例打通五概念！）

不碰一个虚数，用四则运算 30 秒看穿 DSB、MVDR、LCMV、WNG 与 GSC 如何血脉相连。

**场景**：两只麦克风收前方人声，目标到达两麦完全同相且等强（$\vec a_0=[1,1]^\top$）；屋角有一台大嗓门落地扇紧挨麦 2，风扇声到达麦 1 与麦 2 的相对幅度比为 $\vec a_i=[0.3,\,0.7]^\top$（麦 2 比麦 1 响两倍多）。

1. **DSB 等权平均** $\vec w_{\mathrm{DSB}}=[0.5,\,0.5]^\top$：人声响应 $0.5+0.5=1$，风扇仍残留 $0.5\times 0.3+0.5\times 0.7=\mathbf{0.50}$（功率只减半），$\|\vec w\|_2^2=0.50\implies\mathrm{WNG}=\mathbf{+3.01\ \mathrm{dB}}$。
2. **硬挖零陷（LCMV）与强干扰 MVDR 极限**：要求人声保真（$w_1+w_2=1$）且风扇归零（$0.3w_1+0.7w_2=0\Rightarrow w_1=-\frac{7}{3}w_2$），解得 $-\frac{4}{3}w_2=1\Rightarrow w_2=-0.75, w_1=+1.75$，即

$$\vec w=[1.75,\,-0.75]^\top.$$

验算：人声 $1.75\times 1+(-0.75)\times 1=\mathbf{1.00}$ 原样保住；风扇 $1.75\times 0.3+(-0.75)\times 0.7=0.525-0.525=\mathbf{0}$ 彻底静音。当风扇功率远强于底噪时，MVDR 式(5-7)自动收敛到这同一组权重。

3. **白噪声代价（WNG）**：权重范数平方 $\|\vec w\|_2^2=1.75^2+(-0.75)^2=3.0625+0.5625=\mathbf{3.625}\implies\mathrm{WNG}=10\log_{10}(1/3.625)\approx\mathbf{-5.59\ \mathrm{dB}}$——为了反相抵消麦 2 里的风扇，电子底噪比单麦放大了 $3.625$ 倍（比 DSB 恶化 $8.60\ \mathrm{dB}$）。
4. **预告 §5.6 GSC 透视**：把上支路定为 $\vec w_q=[0.5,0.5]^\top$、下支路阻塞阵定为 $\mathbf B=[1,-1]^\top$（挡死人声 $1-1=0$，只留风扇差值），只需一个标量自适应权重 $h=-1.25$，就能拼出 $\vec w_q-h\mathbf B=[0.5,0.5]^\top-(-1.25)[1,-1]^\top=\mathbf{[1.75,-0.75]^\top}$——五套理论在这一组数上完全合龙。

#### 算例 5-1：复数 2 麦 MVDR——为什么它故意“少拧 $2.73^\circ$”？

回到半波长双麦线阵（$d=\lambda/2$），目标在 $0^\circ$（$\vec a_0=[1,1]^\top$），干扰在 $+30^\circ$（$\vec a_i=[1,+\mathrm{j}]^\top$，功率 $10$），单麦白噪方差为 $1$，噪声协方差为 $\mathbf R_{nn}=10\vec a_i\vec a_i^H+\mathbf I_2=\begin{bmatrix}11&-10\mathrm{j}\\+10\mathrm{j}&11\end{bmatrix}$。代入式(5-7)得

$$\vec w_{\mathrm{MVDR}}=\frac{1}{22}\begin{bmatrix}11+10\mathrm{j}\\11-10\mathrm{j}\end{bmatrix}\approx\begin{bmatrix}0.500+0.455\mathrm{j}\\0.500-0.455\mathrm{j}\end{bmatrix}.$$

按共轭内积 $y=w_1^*x_1+w_2^*x_2$，麦 1 与麦 2 各自缩放 $0.676$ 倍并旋转 $\mp 42.27^\circ$：在 $0^\circ$ 目标处虚部对消合为 $1.00$；在 $+30^\circ$ 干扰处两相量夹角拉至 $174.55^\circ$，将干扰压至 **$-23.84\ \mathrm{dB}$**。此时残余干扰功率 $0.041$ 加上白噪功率 $0.913$ 得总噪 $0.955$，$\mathrm{WNG}=+0.39\ \mathrm{dB}$。

若多拧 $2.73^\circ$ 到 $\pm 45^\circ$ 强挖硬零陷（$[0.5+0.5\mathrm j,0.5-0.5\mathrm j]^\top$），虽然干扰归零，但白噪涨到 $1.000$，总输出噪声反从 $0.955$ 恶化至 $1.000$。MVDR 精确权衡总功率后把零点留在 $+32.03^\circ$（规律见 [E05-02](#e05-02)）。

![图16 波束图对比](../figures/fig16_beampattern.png)

> **怎么读图 16**：8 麦线阵上，(a) $d=0.5\lambda$ 时蓝实线 DSB 第一旁瓣 $-12.8\ \mathrm{dB}$，红虚线 MVDR 在 $+20^\circ$ 干扰处砸出 **$-50.7\ \mathrm{dB}$** 深零陷（无干扰左侧旁瓣略抬 $1$～$3\ \mathrm{dB}$）；(b) 紧凑阵 $d=0.2\lambda$ 下绿点划线超指向大幅收窄主瓣（详见 §5.4）。

#### 灵魂警报：纯噪 MVDR vs 含目标 MPDR（仅偏 $3^\circ$ 自消 $-23.25\ \mathrm{dB}$！）

工程现场往往拿不到纯静音段，若直接把**包含目标语音的总观测协方差 $\mathbf R_{xx}=\mathbf R_{nn}+\phi_s\vec a_t\vec a_t^H$**（$\vec a_t$ 为真实目标导向，$\vec a_0$ 为名义指向）代入式(5-7)，就变成了 **MPDR（最小功率无失真响应）**。

其失效机理非常直观：假如真说话人站在 $+3^\circ$，系统却把无失真约束钉在 $0^\circ$（一个空位），此时说话人嗓门越大，在追求最小总功率的 MPDR 眼里就越像挡路的强干扰——它会死守 $0^\circ$ 空位为 $1$，反手在 $+3^\circ$ 真说话人头上刺出一道深零陷。下面用 **Sherman–Morrison 秩一求逆引理** 完整展开这一过程。记 $q_{ij}\triangleq\vec a_i^H\mathbf R_{nn}^{-1}\vec a_j$（其中 $i,j\in\{0,t\}$），将 $\mathbf R_{xx}^{-1}$ 显式展开：

$$\mathbf R_{xx}^{-1}=\left(\mathbf R_{nn}+\phi_s\vec a_t\vec a_t^H\right)^{-1}=\mathbf R_{nn}^{-1}-\frac{\phi_s\mathbf R_{nn}^{-1}\vec a_t\vec a_t^H\mathbf R_{nn}^{-1}}{1+\phi_s q_{tt}}.$$

把上式代入 MPDR 权重 $\vec w_{\mathrm{MPDR}}=\mathbf R_{xx}^{-1}\vec a_0/(\vec a_0^H\mathbf R_{xx}^{-1}\vec a_0)$，并对真实目标导向 $\vec a_t$ 计算复增益（分子分母同乘 $1+\phi_s q_{tt}$ 后，分子的 $\phi_s q_{0t}q_{tt}$ 项精确抵消）：

$$\vec w_{\mathrm{MPDR}}^H\vec a_t
=\frac{\vec a_0^H\mathbf R_{xx}^{-1}\vec a_t}{\vec a_0^H\mathbf R_{xx}^{-1}\vec a_0}
=\frac{q_{0t}-\dfrac{\phi_s q_{0t}q_{tt}}{1+\phi_s q_{tt}}}{q_{00}-\dfrac{\phi_s|q_{0t}|^2}{1+\phi_s q_{tt}}}
=\frac{q_{0t}}{q_{00}+\phi_s\bigl(q_{00}q_{tt}-|q_{0t}|^2\bigr)}.$$

定义白化空间中的广义失配夹角余弦平方 $\cos^2\psi\triangleq |q_{0t}|^2/(q_{00}q_{tt})\in[0,1]$，以及柯西—施瓦茨非负失配量 $\Delta_{\mathrm{CS}}=q_{00}q_{tt}-|q_{0t}|^2=q_{00}q_{tt}\sin^2\psi\ge 0$。两类工况截然分化：

- **零失配（$\sin\psi=0 \implies \Delta_{\mathrm{CS}}=0$）**：$\phi_s$ 彻底消失，MPDR 与 MVDR 逐元素相等；
- **微小失配（$\Delta_{\mathrm{CS}}>0$）**：真目标响应随输入信噪比 $\phi_s$ 增大按 $1/\phi_s$ 暴跌——环境越安静，说话人被自己压死得越狠。

拿半波长双麦白噪阵实算：设 $\mathbf R_{nn}=\mathbf I_2$、名义指向 $0^\circ$，真说话人仅偏 **$3^\circ$**，对应 $\Delta_{\mathrm{CS}}=4\sin^2(\frac{\pi}{2}\sin 3^\circ)\approx 0.0270$：

- **纯噪 MVDR**（不含目标）：$+3^\circ$ 仅损 **$-0.03\ \mathrm{dB}$**，纹丝不动；
- **$0\ \mathrm{dB}$ 低信噪比 MPDR（$\phi_s=1$）**：衰减 $-0.15\ \mathrm{dB}$，几乎无感；
- **$30\ \mathrm{dB}$ 高信噪比 MPDR（$\phi_s=1000$）**：暴跌至 **$-23.25\ \mathrm{dB}$**；
- **对角加载救场（$\varepsilon=100$）**：立刻把真说话人拉回 **$-1.12\ \mathrm{dB}$**。

![图197：MVDR vs MPDR 仅偏 3° 冰火对照与对角加载救场](../figures/fig197_mvdr_vs_mpdr_3deg_self_cancel.png)

> **怎么读图 197**：名义 $0^\circ$ 被强钉在 $0\ \mathrm{dB}$，红实线 30 dB 含目标 MPDR 在 $+3^\circ$ 真说话人处砸出 **$-23.25\ \mathrm{dB}$** 的深坑；蓝实线纯噪 MVDR 几乎水平贴着 $-0.03\ \mathrm{dB}$；绿虚线给 MPDR 加上对角加载 $\varepsilon=100$ 后成功拉回 $-1.12\ \mathrm{dB}$。

**10 行纯噪 MVDR vs 30 dB MPDR 自消对比微代码**，完整互动实验（支持真实 WAV 复跑）见[微玩具 Toy 06（MVDR vs MPDR 偏 3° 自消与加载救场）](../micro_toys/toy06_mvdr_self_cancel.py)：

```python
import numpy as np

def mvdr_resp_db(R, a_nom, a_true, loading=0.0):
    u = np.linalg.solve(R + loading * np.eye(len(a_nom)), a_nom)
    w = u / (a_nom.conj() @ u)
    return 20.0 * np.log10(abs(w.conj() @ a_true))

a0 = np.array([1.0, 1.0])
a3 = np.array([1.0, np.exp(1j * np.pi * np.sin(np.deg2rad(3.0)))])
Rnn = np.eye(2, dtype=complex)
Rxx = 1000.0 * np.outer(a3, a3.conj()) + Rnn
print(f"MVDR: {mvdr_resp_db(Rnn,a0,a3):.2f} dB | MPDR: {mvdr_resp_db(Rxx,a0,a3):.2f} dB | Loaded: {mvdr_resp_db(Rxx,a0,a3,100):.2f} dB")
```

```bash
# 亲手跑出 -0.03 dB vs -23.25 dB 自消深坑、零加载崩溃与真实录音实测
python micro_toys/toy06_mvdr_self_cancel.py
python micro_toys/toy06_mvdr_self_cancel.py --break mpdr_3deg
python micro_toys/toy06_mvdr_self_cancel.py --break zero_loading
python micro_toys/toy06_mvdr_self_cancel.py --mode real
python micro_toys/toy06_mvdr_self_cancel.py --student
```

#### 对角加载（全书统一定义）与 WNG 约束特征域 $O(M)$ 二分求解

**对角加载**把估计协方差替换为 $\hat{\mathbf R}_{nn}+\delta_{\mathrm{dl}}\mathbf I$：物理上等于假想每支麦叠了一层方差为 $\delta_{\mathrm{dl}}$ 的虚拟独立白噪，重罚大范数权重，从而等价于施加白噪声增益下限 $G_{\mathrm{WNG}}\ge G_{\mathrm{WNG},\min}$。

由 Cox–Zeskind–Owen 对偶定理，约束激活时存在唯一正加载量 $\delta_{\mathrm{dl}}^\star>0$（完整 KKT 证明见[进阶深度手册：Cox KKT 对偶](../deep-dives/doa-bf-advanced.md#sec-5-1)，双麦闭式反推见 [E05-04](#e05-04)）。工程上最基础的静态写法是尺度不变的**相对对角加载** $\alpha_{\mathrm{dl}}\ge 0$：

$$\hat{\mathbf R}_{nn,\mathrm{load}}=\hat{\mathbf R}_{nn}+\alpha_{\mathrm{dl}}\,\frac{\operatorname{tr}(\hat{\mathbf R}_{nn})}{M}\mathbf I.\tag{5-8}$$

![图96：MVDR 几何直觉——噪声白化椭圆与对角加载连续谱](../figures/fig96_mvdr_whitening_loading.png)

> **怎么读图 96**：(a) 白化 $\mathbf R_{nn}^{-1/2}$ 把拉长的有色干扰椭圆压回单位圆，使反变权重 $\tilde{\vec w}$ 与白化导向 $\tilde{\vec a}$ 共线；(b) 在 6 麦端射线阵上扫过 $\alpha_{\mathrm{dl}}\in[10^{-4},40]$，左端高 DI（$11.9\ \mathrm{dB}$）伴随深负 WNG（$-18.3\ \mathrm{dB}$），右端退回 DSB（WNG $+7.8\ \mathrm{dB}$、DI $3.1\ \mathrm{dB}$），绿色区间 $\alpha_{\mathrm{dl}}\approx 0.05$～$0.6$ 是工程兼顾甜点（评分均代回未加载物理协方差）。

##### WNG 约束特征域 $O(M)$ 二分对角加载（与 Toy 15 精确对应）

静态相对加载 $\alpha_{\mathrm{dl}}$ 的缺陷在于跨频段一刀切：在低频小间距处加载不够会引发 WNG 崩塌，在高频处同样比例又会把干扰零陷填浅。更优的物理做法是直接锁定下限 $G_{\mathrm{WNG}}\ge G_{\mathrm{WNG},\min}$（即 $\|\vec w\|_2^2\le \gamma_{\max}=1/G_{\mathrm{WNG},\min}$，且须满足 $G_{\mathrm{WNG},\min}<\|\vec a_0\|_2^2$ 否则无解），并将求解搬到特征域实现零重复矩阵求逆。

**推导与单调性证明**：对厄米正定 $\hat{\mathbf R}_{nn}$ 做**一次性特征分解** $\hat{\mathbf R}_{nn}=\mathbf U\boldsymbol\Lambda\mathbf U^H$，其中 $\boldsymbol\Lambda=\operatorname{diag}(\lambda_1,\dots,\lambda_M)$，并计算导向矢量在各特征方向上的投影 $\vec p=\mathbf U^H\vec a_0$ 与投影功率 $c_i=|p_i|^2$。对任意加载量 $\delta\ge 0$，载荷矩阵的逆即为 $\mathbf U(\boldsymbol\Lambda+\delta\mathbf I)^{-1}\mathbf U^H$，代入式(5-7)化简可得标量形式：

$$\vec w(\delta)=\frac{\mathbf U\big(\vec p\oslash(\vec\lambda+\delta)\big)}{\sum_{i=1}^M \dfrac{c_i}{\lambda_i+\delta}},\qquad
G_{\mathrm{WNG}}(\delta)=\frac{1}{\|\vec w(\delta)\|_2^2}
=\frac{\left(\sum_{i=1}^M \dfrac{c_i}{\lambda_i+\delta}\right)^2}{\sum_{i=1}^M \dfrac{c_i}{(\lambda_i+\delta)^2}}.$$

对 $\|\vec w(\delta)\|_2^2$ 关于 $\delta$ 求导，记 $S_r(\delta)=\sum_{i=1}^M c_i(\lambda_i+\delta)^{-r}$（$r=1,2,3$），化简分子可得 $\frac{\mathrm d}{\mathrm d\delta}\|\vec w(\delta)\|_2^2=\frac{2}{S_1^3}\big(S_2^2-S_1 S_3\big)$。由柯西—施瓦茨不等式，令 $u_i=\sqrt{c_i}(\lambda_i+\delta)^{-1/2}$、$v_i=\sqrt{c_i}(\lambda_i+\delta)^{-3/2}$，必有 $S_2^2=(\sum u_i v_i)^2\le(\sum u_i^2)(\sum v_i^2)=S_1 S_3$。因此 $G_{\mathrm{WNG}}(\delta)$ 关于 $\delta\ge 0$ **严格单调递增**（$\delta=0$ 为裸 MVDR 最低 WNG，$\delta\to\infty$ 趋近 DSB 天花板 $\|\vec a_0\|_2^2$）。只需一次 $O(M^3)$ 特征分解，随后每次迭代仅做 $O(M)$ 标量乘加，二分 40～60 步即可锁定机器精度唯一解 $\delta^\star$！

```text
输入: R_nn (M,M), a0 (M,), 下限 WNG_min_dB
  │
  ▼  1. 一次特征分解 R_nn = U diag(lam) U^H, 算 p = U^H a0, c = |p|^2
  │
  ├──► 若 G_WNG(0) >= WNG_min: 无需加载 (delta*=0), 直接还原 w*
  │
  └──► 若 G_WNG(0) <  WNG_min:
         2. 右边界倍增 hi *= 2, 直到 G_WNG(hi) >= WNG_min
         3. 特征域 O(M) 标量二分 60 步锁定唯一根 delta*
         4. 一次反变换 w* = U(p / (lam + delta*)) / S1(delta*)
```

```python
import numpy as np

def wng_eigendomain(lam: np.ndarray, c: np.ndarray, delta: float) -> float:
    denom = np.maximum(lam + delta, 1e-18)
    s1 = float(np.sum(c / denom))
    s2 = float(np.sum(c / (denom ** 2)))
    return (s1 * s1) / max(s2, 1e-30)

def bisect_wng_mvdr(R_nn: np.ndarray, a0: np.ndarray, wng_min_db: float = 0.0):
    wng_target = min(10.0 ** (wng_min_db / 10.0), float(np.real(a0.conj() @ a0)) * (1.0 - 1e-6))
    lam, U = np.linalg.eigh(0.5 * (R_nn + R_nn.conj().T))
    lam = np.maximum(lam, 0.0)
    p = U.conj().T @ a0
    c = np.abs(p) ** 2
    if wng_eigendomain(lam, c, 0.0) >= wng_target:
        delta = 0.0
    else:
        lo, hi = 0.0, max(float(np.max(lam)), 1.0)
        while wng_eigendomain(lam, c, hi) < wng_target:
            hi *= 2.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if wng_eigendomain(lam, c, mid) < wng_target else (lo, mid)
        delta = hi
    u = U @ (p / np.maximum(lam + delta, 1e-18))
    return float(delta), u / (a0.conj() @ u)
```

上述 25 行代码与[微玩具 Toy 15（特征域 $O(M)$ 二分搜索 WNG 约束稳健 MVDR）](../micro_toys/toy15_diff_mvdr_wng.py)精确一致。在 8 麦紧凑线阵（$d=2\ \mathrm{cm}, f=400\ \mathrm{Hz}$，球面弥散噪 + $55^\circ$ 强干扰，叠加 RealMAN 真实语音算得等效 SNR $=25.8\ \mathrm{dB}$）上实跑对照：不设 WNG 下限时，低频超指向把 WNG 砸至 **$-49.12\ \mathrm{dB}$**（含扰动输出 SINR 暴跌至 $-0.45\ \mathrm{dB}$）；含目标 MPDR 在 $3^\circ$ 偏差下自消 **$-22.72\ \mathrm{dB}$**；特征域二分搜索锁定 $\delta^\star=1.74381$ 后，精确守住 $\mathrm{WNG}=0.00\ \mathrm{dB}$，$3^\circ$ 失配目标仅损 **$-0.41\ \mathrm{dB}$**，输出 SINR 达 **$+22.82\ \mathrm{dB}$**。

```bash
# 实跑 Toy 15：对比无约束崩塌、MPDR 自消与加载 G04-BF 真实录音验收
python micro_toys/toy15_diff_mvdr_wng.py --real-wav assets/real_audio_clinic_v3/audio/g04bf_single_mic_raw.wav
python micro_toys/toy15_diff_mvdr_wng.py --break no_wng_cap
python micro_toys/toy15_diff_mvdr_wng.py --break mpdr_mismatch
python micro_toys/toy15_diff_mvdr_wng.py --student
```

**失效边界**：若将 $G_{\mathrm{WNG},\min}$ 设得过于贴近 DSB 理论极限 $M$，则 $\delta^\star\to\infty$，波束退化为 DSB 而丧失干扰零陷；工程上对大孔径阵通常取 $0$～$+3\ \mathrm{dB}$，对小孔径超指向阵取 $-10$～$-3\ \mathrm{dB}$。

<a id="locata-estimated-steering"></a>

#### 把实录估出的方向交给波束

把[第 4 章 §4.3](04_doa-estimation.md#sec-4-3)在公开 **LOCATA 15 麦 DICIT 实录**中估出的 $+34^\circ$ 方位角送入加载 MVDR：取 $\alpha_{\mathrm{dl}}=0.1$，用 B 单讲段 $3.48$～$3.94\ \mathrm{s}$ 估计 $\hat{\mathbf R}_{nn}$，最低 WNG 约 $4.14\ \mathrm{dB}$。

下表对比四种导向在独立 A 目标窗 $[2.86,3.10)\ \mathrm{s}$ 与 B 干扰窗 $[4.08,4.68)\ \mathrm{s}$ 内相对单麦第 7 路的 $300$～$3400\ \mathrm{Hz}$ 带内功率变化（单位 dB）；完整复现归档于[空间处理研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md)，双讲波形参考见[第 9 章同场实录](09_source-tracking.md#locata-dicit-front-end)：

| 导向取法 | DSB，A 窗 | DSB，B 窗 | MVDR，A 窗 | MVDR，B 窗 |
|---|---:|---:|---:|---:|
| 录音估计方位（$+34^\circ$），平面波 | $-5.87$ | $-6.13$ | $-5.26$ | $-15.39$ |
| 动捕真值方位（$+33.64^\circ$），平面波 | $-5.88$ | $-6.09$ | $-5.24$ | $-15.31$ |
| 动捕三维位置，球面波 | $-3.55$ | $-8.96$ | $-4.87$ | **$-16.38$** |
| 刻意指偏 $20^\circ$，平面波 | $-5.00$ | $-7.01$ | $-6.00$ | $-15.42$ |

结果清晰印证三点：其一，实录估计的 $+34^\circ$ 与动捕真值在四项功率上相差不到 $0.08\ \mathrm{dB}$；其二，改用近场球面波模型后，DSB 与 MVDR 在目标窗与干扰窗上均获进一步改善；其三，刻意指偏 $20^\circ$ 时干扰窗几乎没变，目标窗却再掉 $0.74\ \mathrm{dB}$——验收波束不能只看降噪量，必须同时核对目标保真度。

<a name="sec-5-3-1"></a>

#### 5.3.1 稳健波束形成与宽带频率不变（FIB）概览 [★★ 进阶选读]

工程失配主要有四类根源：**导向失配、有限快拍误差、相干强早反射与目标泄漏进 $\hat{\mathbf R}_{nn}$**。除特征域 WNG 二分加载与固定相对对角加载式(5-8)外，四条进阶加固工具的完整凸优化证明均收归[进阶深度手册：鲁棒波束形成与 FIB](../deep-dives/doa-bf-advanced.md#sec-5-2)，此处总结核心思路与排障表：

1. **最差情况范数球 SOCP 与稳健 Capon（RCB）**（[Vorobyov 等, 2003](https://doi.org/10.1109/TSP.2002.806865)；[Li 等, 2003](https://doi.org/10.1109/TSP.2003.812831)）：在导向不确定球 $\|\vec e\|_2\le\varepsilon_a$ 内强制最坏响应不低于 $1$，经相位旋转化为凸二阶锥规划 $\min\vec w^H\hat{\mathbf R}_{nn}\vec w\ \text{s.t.}\ \operatorname{Re}(\vec w^H\vec a_0)\ge 1+\varepsilon_a\|\vec w\|_2$（名义响应垫高大于 1，手算见 [E05-13](#e05-13)）。在特征域中，RCB 归结为严格单调递减的拉格朗日**久期方程** $\sum_{i=1}^M c_i/(1+\lambda\lambda_i)^2=\varepsilon_a^2$，求唯一正根 $\lambda^\star$ 后等效加载量恰为 $\delta_{\mathrm{RCB}}=1/\lambda^\star$，与 WNG 二分对角加载代数同源。
2. **特征空间投影（[Chang & Yeh, 1992](https://doi.org/10.1109/8.202711)）与空间谱积分重构（[Gu & Leshem, 2012](https://doi.org/10.1109/TSP.2012.2194289)）**：前者把名义导向投影到主导信号加干扰子空间抑噪，后者挖除目标扇区后沿补集积分重构纯净 $\hat{\mathbf R}_{nn}$ 防止自消。
3. **宽带频率不变波束形成（FIB）**：固定孔径主瓣宽度随频率成反比收窄，导致偏轴低通声染色。可通过连续孔径缩放（Ward–Kennedy–Williamson 原理）或带 WNG 下限的 SOCP 方向图匹配消除声染色，但在低频 $D/\lambda\lesssim 0.5$ 下受物理孔径硬边界制约，必须在放宽主瓣与让渡 WNG 间折中。

| 现场症状 | 主因 | 首选方案 | 备选/联合 |
|---|---|---|---|
| DOA 偏差导致目标衰减 | 导向失配 | 特征域 WNG 二分加载 / SOCP / RCB | 导数约束 LCMV（§5.5）展宽平顶 |
| 噪声段混入人声后发闷自消 | 目标泄漏 | 改进盲 MCRA-SPP 或 DNN 掩码（§5.9） | 谱积分协方差重构 / 特征投影 |
| 少快拍求逆发散、底噪飙升 | 估计病态 | 加大 $\alpha_{\mathrm{dl}}$ + 帧间平滑 | 减少硬约束或回退 DSB |

<a name="sec-5-4"></a>

### 5.4 超指向与差分麦克风阵列：MVDR 在弥散噪声下的特例

在耳机、智能眼镜等厘米级小设备上，房间里的晚期混响在低频表现为高度相关的球面弥散噪声（$\mathbf R_{nn}=\phi_d\mathbf\Gamma$）。直接把 $\mathbf R_{nn}=\mathbf\Gamma$ 代入式(5-7)，就得到最大化弥散场指向性指数（DI）的**超指向波束形成器（Superdirective Beamformer）**：

$$\vec w_{\mathrm{SD}}=\frac{\mathbf\Gamma^{-1}\vec a}{\vec a^H\mathbf\Gamma^{-1}\vec a}.\tag{5-9}$$

超指向呈现鲜明的**双端物理极限**：

- **低频小间距极限（$d/\lambda\to 0$）**：$[\mathbf\Gamma]_{ij}=\operatorname{sinc}(2fd_{ij}/c)\to 1$，整个协方差矩阵逼近秩一奇异阵 $\vec 1\vec 1^\top$，最小特征值按 $(d/\lambda)^{2(M-1)}$ 趋零。式(5-9)被迫施加幅值巨大的正负反相权重，使弥散噪声抵消、理论端射指向因数趋近 **Uzkov 极限** $Q_{\max}=M^2$（$\mathrm{DI}_{\max}=20\log_{10}M$），但传感器独立白噪按 $\|\vec w\|_2^2$ 暴涨，**WNG 瞬间崩塌成深负分贝**；
- **高频半波长退化（$d\ge\lambda/2$）**：在半波长处 $\operatorname{sinc}(1)=0\implies\mathbf\Gamma=\mathbf I_M$，超指向波束**自动退化为普通 DSB**，不再具有额外指向性红利；进一步进入 $d>\lambda/2$ 混叠区后，栅瓣引入大量弥散噪声，DI 不升反降。

![图198：白噪声增益（WNG）与指向性指数（DI）“跷跷板”权衡](../figures/fig198_wng_di_seesaw.png)

> **怎么读图 198**：4 麦紧凑端射阵（$d=2\ \mathrm{cm}, f=1\ \mathrm{kHz}$）随相对加载 $\alpha_{\mathrm{dl}}$ 滑动的帕累托前沿——最左超指向区（$\alpha_{\mathrm{dl}}\approx 10^{-5}$）DI 高达 `+10.7 dB`，但 WNG 崩塌至 `−30.8 dB`；中间加载 MVDR 甜点区（$\alpha_{\mathrm{dl}}\approx 0.02$）在守住 `+6.6 dB` 指向性的同时将 WNG 稳在 `−2.7 dB`；最右 DSB 端 WNG 达上限 `+6.0 dB`，但 DI 仅 `+1.0 dB`。

**算例 5-2（双麦端射超指向扫间距代价表）**：在端射 $90^\circ$ 下，固定三维球面弥散场 $\rho=\operatorname{sinc}(2d/\lambda)$，随 $d/\lambda$ 缩小单麦权重模长与 WNG 急剧恶化。例如 $d=0.05\lambda$ 时 $\vec w_{\mathrm{SD}}\approx[0.50-2.36\mathrm j,\,-0.25+2.40\mathrm j]^\top$，靠正负大虚部对消拼出 $1$，对 $1\%$ 通道增益偏差的敏感度是 DSB 的近 5 倍（严界见 [E05-03](#e05-03)）：

| 阵元间距 $d$ | $0.5\lambda$ | $0.1\lambda$ | $0.05\lambda$ | $0.02\lambda$ | $0.01\lambda$ |
|---|---:|---:|---:|---:|---:|
| 单通道权重模长 $\lvert w_i\rvert$ | $0.50$ | $1.24$ | $2.41$ | $5.98$ | $11.94$ |
| $\mathrm{WNG}_{\mathrm{dB}}$ | $+3.0\ \mathrm{dB}$ | $-4.9\ \mathrm{dB}$ | $-10.6\ \mathrm{dB}$ | $-18.5\ \mathrm{dB}$ | $-24.6\ \mathrm{dB}$ |
| $\mathrm{DI}$ | $+3.0\ \mathrm{dB}$ | $+5.9\ \mathrm{dB}$ | $+6.0\ \mathrm{dB}$ | $+6.0\ \mathrm{dB}$ | $+6.0\ \mathrm{dB}$ |

![图15 WNG–DI 权衡](../figures/fig15_wng_di.png)

> **怎么读图 15**：6 麦 $4\ \mathrm{cm}$ 半径圆阵，(a) 空间白噪下 DSB 恒为 $+7.78\ \mathrm{dB}$，超指向在 $100\ \mathrm{Hz}$ 深跌至 $-43.7\ \mathrm{dB}$，至约 $2.4\ \mathrm{kHz}$ 才跨回 $0\ \mathrm{dB}$；(b) 弥散噪声下超指向在 $400$～$1500\ \mathrm{Hz}$ 语音核心区维持超 $10.5\ \mathrm{dB}$ 高平台，高频与 DSB 汇合。

<a name="sec-5-4-1"></a>

#### 5.4.1 差分麦克风：从一阶心形到高阶设计与垫圈漏气 [★★ 进阶选读]

TWS 耳机与眼镜常把超指向直接落地成时域**差分麦克风阵列（DMA）**。对沿轴间距 $d$、传播时间 $T=d/c$ 的端射双麦（正前为 $\varphi=0$），把后麦延迟 $\tau=\alpha T$（无量纲延迟比 $\alpha\in[0,1]$）再从前麦减掉：$y(t)=x_1(t)-x_2(t-\alpha T)$。

例如 $d=1.5\ \mathrm{cm}$ 心形（$\alpha=1,\tau\approx 44\ \mu\mathrm s$）下，正后方噪声先到后麦、被内部再拖 $44\ \mu\mathrm s$ 后恰好与前麦重合抵消归零；正前方人声则错开 $88\ \mu\mathrm s$ 被清晰留存。低频小间距（$\kappa d\ll 1$）一阶泰勒展开导出通式（[Elko & Pong, 1997](https://doi.org/10.1109/ICASSP.1997.599609)）：

$$\begin{aligned}
H(\omega,\varphi)&\approx\mathrm{j}\kappa d(\alpha+\cos\varphi),\qquad
D(\varphi)=\frac{\alpha+\cos\varphi}{\alpha+1},\\
\varphi_{\mathrm{null}}&=\arccos(-\alpha),\qquad
Q(\alpha)=\frac{(\alpha+1)^2}{\alpha^2+1/3}.
\end{aligned}\tag{5-10}$$

**二阶与 $N$ 阶差分级联扩展**：将两级一阶差分串联在三麦等距端射阵上，可得二阶响应 $H_2(\omega,\varphi)\approx (\mathrm{j}\kappa d)^2(\alpha_1+\cos\varphi)(\alpha_2+\cos\varphi)$，既可在两个不同后向角度同时安放独立零陷，又将球面 DI 推向 3 麦 Uzkov 上限 $9.54\ \mathrm{dB}$；但代价是低频幅响按 $(\kappa d)^2\propto f^2$ 陡降（需 $+12\ \mathrm{dB/oct}$ 均衡），WNG 随阶数呈指数恶化。

| 一阶模式名称 | 延迟比 $\alpha$ | 零陷角 $\varphi_{\mathrm{null}}$ | 指向因数 $Q$ | $\mathrm{DI}$ | 优化准则 |
|---|---:|---:|---:|---:|---|
| 偶极子（Dipole） | $0$ | $90.0^\circ$ | $3$ | $4.77\ \mathrm{dB}$ | 侧向零陷 |
| **超心形（Hypercardioid）** | $1/3$ | $109.5^\circ$ | **$4$** | **$6.02\ \mathrm{dB}$** | 最大化球面 DI（达双麦 Uzkov 极限） |
| 超级心形（Supercardioid） | $1/\sqrt 3$ | $125.3^\circ$ | $3.73$ | $5.72\ \mathrm{dB}$ | 最大化前后半球功率比（$11.4\ \mathrm{dB}$） |
| 心形（Cardioid） | $1$ | $180.0^\circ$ | $3$ | $4.77\ \mathrm{dB}$ | 正后方单向宽零陷 |

![图145：一阶与二阶差分麦克风极坐标方向图族及低频均衡白噪声代价](../figures/fig145_dma_patterns_eq_cost.png)

> **怎么读图 145**：(a) 极坐标展示四种一阶与二阶心形方向图；(b) 均衡 $+6\ \mathrm{dB/oct}$（一阶）与 $+12\ \mathrm{dB/oct}$（二阶）低频滚降后，$d=1.5\ \mathrm{cm}$ 阵在 $200\ \mathrm{Hz}$ 处一阶 WNG 跌至 $-22.8\ \mathrm{dB}$、二阶跌至 $-47.4\ \mathrm{dB}$。

一阶与二阶 DMA 工程量产须紧盯三条物理红线：

- **$1/f^3$ 硅麦底噪反转**：$1/f^2$ 均衡增益叠乘硅麦低频 $1/f$ 闪烁噪，按[第 1 章 E01-11](01_problem-definition.md#e01-11) 算例，A 计权领先 $1.6\ \mathrm{dB}$ 的高闪烁噪硅麦装入 $1\ \mathrm{cm}$ 差分阵后反恶化约 $5\ \mathrm{dB}$；
- **近讲效应**：嘴距 $10\ \mathrm{cm}$ 时球面波幅度衰减 $1/r$ 在 $100\ \mathrm{Hz}$ 带来 $+9.3\ \mathrm{dB}$（心形）低音抬升；
- **密封垫圈漏气崩坏零陷**：$d=1\ \mathrm{cm}$ 在 $200\ \mathrm{Hz}$ 真实声程相移仅 $2.1^\circ$，垫圈微漏气引入 $+5^\circ$ 寄生相移即可让后向反比前向响出 $15.9\ \mathrm{dB}$，瞬间把心形麦倒挂成废阵（手算见 [E05-16](#e05-16)）。

<a name="sec-5-5"></a>

### 5.5 线性约束最小方差（LCMV）与多通道维纳滤波

当需要同时固定目标响应、已知干扰硬零陷、主瓣平顶或零陷展宽时，将 $K_c$ 条线性约束（$K_c<M$）按列拼成满列秩矩阵 $\mathbf C\in\mathbb C^{M\times K_c}$，把期望响应的**共轭**排成 $\vec f\in\mathbb C^{K_c}$，写成 $\mathbf C^H\vec w=\vec f$；指定复响应 $g_k=\vec w^H\vec c_k$ 须传 $f_k=g_k^*$（见 [E05-01](#e05-01)）。

构造实值拉格朗日函数 $L(\vec w,\vec\lambda)=\vec w^H\mathbf R_{nn}\vec w-(\vec w^H\mathbf C-\vec f^H)\vec\lambda-\vec\lambda^H(\mathbf C^H\vec w-\vec f)$，对 $\vec w^*$ 求 Wirtinger 梯度置零得 $\vec w=\mathbf R_{nn}^{-1}\mathbf C\vec\lambda$，代回 $\mathbf C^H\vec w=\vec f$ 解出 $\vec\lambda=(\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C)^{-1}\vec f$，导出 **LCMV 唯一闭式解**（$K_c=1$ 退化为 MVDR 式 5-7）：

$$\mathbf G=\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C,\qquad
\vec w_{\mathrm{LCMV}}=\mathbf R_{nn}^{-1}\mathbf C\mathbf G^{-1}\vec f.\tag{5-11}$$

每增加 1 条独立约束就消耗 1 个复自由度，仅剩 $M-K_c$ 维零空间用于自适应压噪。例如 3 麦线阵锁死 $0^\circ$ 目标为 $1$、$+30^\circ$ 干扰为 $0$ 后仍余 1 个自由度：当第 3 麦底噪飙升 $9$ 倍时，LCMV 自动压低第 3 麦权重，在严守双约束的同时将总输出噪声砍半（直降 $3.12\ \mathrm{dB}$）。

**质心原点证明与一阶／二阶导数展宽约束**

**一阶导数平顶约束为何必须以阵列质心为相位原点？** 考察方向图功率响应对角度的一阶导数：$\left.\frac{\partial |\vec w^H\vec a(\theta)|^2}{\partial\theta}\right|_{\theta_0}=2\operatorname{Re}\!\left\{(\vec w^H\vec a_0)^*(\vec w^H\vec a'(\theta_0))\right\}$。对均匀线阵，第 $m$ 麦坐标为 $x_m$，则 $\vec a'(\theta_0)=\mathrm{j}\frac{2\pi f\cos\theta_0}{c}\operatorname{diag}(x_1,\dots,x_M)\vec a(\theta_0)$。若选**阵列质心为原点**（$\sum_{m=1}^M x_m=0$），则 $\vec a_0^H\vec a'(\theta_0)=\mathrm{j}\frac{2\pi f\cos\theta_0}{c}\sum x_m=0$，两列约束严格正交，附加 $\vec a'(\theta_0)^H\vec w=0$ 不会与 $\vec a_0^H\vec w=1$ 冲突而拉垮 WNG；若错选麦 1 为原点（$x_m\ge 0$），则 $\vec a'(\theta_0)$ 在 $\vec a_0$ 方向有巨大非零投影，强行同时满足两条约束会让权重范数剧增。

**一阶与二阶导数零陷展宽约束**：在已知干扰方向 $\theta_i$ 存在小幅摆动时，单点硬零陷 $\vec a(\theta_i)^H\vec w=0$ 过于尖窄。可在约束矩阵 $\mathbf C$ 中追加一阶与二阶导数列：

$$\mathbf C=\big[\vec a(\theta_0),\;\vec a(\theta_i),\;\vec a'(\theta_i),\;\vec a''(\theta_i)\big],\qquad
\vec f=\big[1,\;0,\;0,\;0\big]^\top.$$

其中 $\vec a''(\theta_i)$ 的主要项按坐标平方 $\operatorname{diag}(x_1^2,\dots,x_M^2)\vec a(\theta_i)$ 缩放。一阶导数置零把干扰谷底压平为 $O((\theta-\theta_i)^4)$ 宽谷，二阶导数进一步扩至 $O((\theta-\theta_i)^6)$；但每多一阶约束都多耗 1 个自由度，阵列至少需 $M\ge K_c+1$ 才保留剩余抗噪自由度。

在对称三麦 $[-d,0,d]$（中心为相位原点）对主瓣附加 $\vec a'(0)^H\vec w=0$，相当于把尖顶主瓣削成“平顶台地”。对 $\mathbf R_{nn}=\operatorname{diag}(1,2,4)$，单约束 MVDR $\vec w_V=[4,2,1]^\top/7$ 噪声最低（$0.571$），但留有非零一阶虚导数、误差按 $O(\phi^2)$ 增长；零导数 LCMV $\vec w_D=[4,5,4]^\top/13$ 强迫对称、将小偏角复响应误差压至 $O(\phi^4)$（失真降近 25 倍），代价是输出噪声略升至 $0.769$（图 50，手算见 [E05-14](#e05-14)）。

![图50：导数约束的局部复响应与噪声代价](../figures/fig50_derivative_constraints.png)

> **怎么读图 50**：(a) 零导数曲线（橙）紧贴实轴平缓左移，单约束（蓝）偏离即向下弯折；(b) 对数纵轴显示小偏角下 $\phi^4$ 相对 $\phi^2$ 低 2～3 个数量级；(c) 底部堆叠柱对比含噪总 MSE，直观展示“目标音色保真”与“噪声底抬升”的权衡。

**两项进阶结构提示 [★★ 进阶选读]**：第一，**平面阵克罗内克分解**——当矩形阵噪声协方差可分离 $\mathbf R_{nn}=\mathbf R_x\otimes\mathbf R_y$ 时，联合 MVDR 精确拆为 $\vec w_x\otimes\vec w_y$，但面对斜向点干扰会产生误伤旁向的“十字零陷槽”（完整证明与手算见 [E05-17](#e05-17)）。

第二，**双耳波束（BMVDR 空间坍缩证明 vs BLCMV）**——在左右耳分别求解单约束 $\vec w_e^H\vec a=a_e$（$e\in\{\mathrm L,\mathrm R\}$）时，解得 $\vec w_{\mathrm R}=(a_{\mathrm R}^*/a_{\mathrm L}^*)\vec w_{\mathrm L}$，两耳权重严格共线。代入残余噪声耳间复相干度 $\Gamma_{n,\mathrm{out}}=\vec w_{\mathrm L}^H\mathbf R_{nn}\vec w_{\mathrm R}/\sqrt{(\vec w_{\mathrm L}^H\mathbf R_{nn}\vec w_{\mathrm L})(\vec w_{\mathrm R}^H\mathbf R_{nn}\vec w_{\mathrm R})}$，比例系数约去后恒有 $|\Gamma_{n,\mathrm{out}}|\equiv 1$ 且相位等于目标声像——所有背景噪声与干扰瞬间塌缩成与目标重合的单点声源。**BLCMV**（[Hadad 等, 2016](https://sharongannot.group/wp-content/uploads/2021/04/2016030110.pdf)）以缩放因子 $\eta\in(0,1)$ 附加第二条约束，在衰减干扰 $20\log_{10}(1/\eta)\ \mathrm{dB}$ 的同时保留其双耳方位；工程上也可在 BMVDR 输出混入 $15\%$～$30\%$ 原耳信号恢复空间宽感（详算见 [E05-18](#e05-18)～[E05-20](#e05-20)，穿戴应用见[第 14 章 §14.7](14_spatial-wearable-arrays.md#sec-14-7)）：

$$\vec w_e^H\vec a=a_e,\qquad \vec w_e^H\vec b=\eta b_e\qquad (e\in\{\mathrm{L},\mathrm{R}\}).\tag{5-12}$$

<a name="sec-5-5-1"></a>

#### 5.5.1 多通道维纳滤波（MWF / SDW-MWF）与秩一分解

MVDR 死守目标 $0\ \mathrm{dB}$ 无失真；但在极低信噪比频点，宁可让目标轻微衰减一点，也能换回大幅度降噪。**语音失真加权多通道维纳滤波（SDW-MWF，[Doclo 等, 2007](https://hal.science/hal-00499178v1/document)）**无需显式导向矢量，直接用参考麦选择向量 $\vec e_r$ 指定第 $r$ 支麦的干净目标声像 $\vec e_r^H\vec s$，用权衡系数 $\mu>0$ 联合最小化目标失真功率 $J_s=(\vec w-\vec e_r)^H\mathbf R_{ss}(\vec w-\vec e_r)$ 与输出噪声功率 $J_n=\vec w^H\mathbf R_{nn}\vec w$。

展开 $J(\vec w)=\sigma_{s,r}^2-\vec w^H\mathbf R_{ss}\vec e_r-\vec e_r^H\mathbf R_{ss}\vec w+\vec w^H(\mathbf R_{ss}+\mu\mathbf R_{nn})\vec w$，对 $\vec w^*$ 求 Wirtinger 梯度置零得 $(\mathbf R_{ss}+\mu\mathbf R_{nn})\vec w=\mathbf R_{ss}\vec e_r$，由此导出闭式解：

$$\begin{aligned}
J(\vec w)&=J_s+\mu J_n,\\
\vec w_{\mathrm{SDW}}&=(\mathbf R_{ss}+\mu\mathbf R_{nn})^{-1}\mathbf R_{ss}\vec e_r.
\end{aligned}\tag{5-13}$$

当 $\mu=1$ 时即标准 MMSE **多通道维纳滤波（MWF）**；$\mu<1$ 偏保真，$\mu>1$ 偏强降噪（奇异噪声边界见[附录 A E16-08](16_appendix-symbols-math.md#e16-08)）。

**秩一分解与 $\mu\to 0^+$ 退化证明**：设目标满足秩一模型 $\mathbf R_{ss}=\phi_s\vec a\vec a^H$（$a_r=1$）且 $\mathbf R_{nn}\succ\mathbf 0$，记 $q=\vec a^H\mathbf R_{nn}^{-1}\vec a$。对 $(\mu\mathbf R_{nn}+\phi_s\vec a\vec a^H)^{-1}$ 应用 Sherman–Morrison 引理并右乘 $\phi_s\vec a\vec a^H\vec e_r=\phi_s\vec a$：

$$\begin{aligned}
\vec w_{\mathrm{SDW}}
&=\frac{1}{\mu}\left(\mathbf R_{nn}^{-1}-\frac{\phi_s\mathbf R_{nn}^{-1}\vec a\vec a^H\mathbf R_{nn}^{-1}}{\mu+\phi_s q}\right)\phi_s\vec a\\
&=\frac{\phi_s}{\mu}\left(1-\frac{\phi_s q}{\mu+\phi_s q}\right)\mathbf R_{nn}^{-1}\vec a
=\frac{\phi_s}{\mu+\phi_s q}\mathbf R_{nn}^{-1}\vec a
=\frac{\phi_s q}{\mu+\phi_s q}\cdot\frac{\mathbf R_{nn}^{-1}\vec a}{q}.
\end{aligned}$$

整理为全书核心分解式：

$$q=\vec a^H\mathbf R_{nn}^{-1}\vec a,\qquad
G_\mu=\frac{\phi_s q}{\mu+\phi_s q},\qquad
\vec w_{\mathrm{SDW}}=G_\mu\vec w_{\mathrm{MVDR}}.\tag{5-14}$$

该式给出两条关键结论：① 令 $\mu\to 0^+$，$G_\mu\to 1$，SDW-MWF 精确退化为无失真 MVDR；② $\xi_{\mathrm{out}}=\phi_s q$ 恰为 MVDR 输出端的先验信噪比，因实标量 $G_\mu\in(0,1)$ 同乘信号与噪声，**秩一 SDW-MWF 对任意 $\mu>0$ 均与 MVDR 拥有完全相同的最大窄带输出信噪比**，等价于无失真 MVDR 级联一级单通道维纳后置滤波。强混响导致 $\mathbf R_{ss}$ 满秩时不可套用式(5-14)，须直接解一般方程式(5-13)（见 [E05-11](#e05-11)）。

![图146：SDW-MWF 分解为 MVDR 级联单通道维纳后滤及失真权重 μ 权衡](../figures/fig146_sdw_mwf_decomposition.png)

> **怎么读图 146 与 $\mu$ 调音档位**：(a) 揭示秩一 SDW-MWF 等价于“级 1 MVDR 空域波束 + 级 2 单通道维纳后滤 $G_\mu$”；(b) 绘出语音失真与总抑噪帕累托曲线——在 $\xi_{\mathrm{out}}=1$（$0\ \mathrm{dB}$）处，$\mu=0.1$ 仅衰减 $-0.83\ \mathrm{dB}$（偏保真），$\mu=1$ 衰减 $-6.02\ \mathrm{dB}$（居中折中），$\mu=10$ 猛压 $-20.83\ \mathrm{dB}$（强降噪但人声易发闷）。

##### GEVD 降秩稳健 SDW-MWF（R1-MWF）与防负特征值伪代码

工程中若通过相减 $\hat{\mathbf R}_{ss}=\hat{\mathbf R}_{xx}-\hat{\mathbf R}_{nn}$ 估计语音协方差，有限快拍误差常使 $\hat{\mathbf R}_{ss}$ 出现负特征值而令式(5-13)失稳。稳健解法是对 $(\hat{\mathbf R}_{xx},\hat{\mathbf R}_{nn})$ 做 Cholesky 白化广义特征分解（GEVD），仅保留大于 $1$ 的最大广义特征值 $\lambda_{\max}$ 构造严格半正定的秩一主分量：

```text
R_xx, R_nn (F,M,M)
  │
  ▼  1. Cholesky 白化 R_nn_reg = L L^H -> eigh(L^-1 R_xx L^-H)
  │
  ▼  2. 取最大广义特征值 lam_max 与特征向量 v_max
  ├──► lam_max <= 1 (纯噪): 地板泄漏 W[k,r] = 0.1 (防抽吸)
  └──► lam_max >  1 (语音): 反白化 q1 = L^-H v_max, h1 = L v_max
       W[k] = ((lam_max - 1) / (lam_max - 1 + mu)) * conj(h1[r]) * q1
```

```python
def r1_sdw_mwf_weights(R_xx, R_nn, mu=1.0, ref_mic=0, diag_load=1e-4):
    F, M, _ = R_nn.shape
    W = np.zeros((F, M), dtype=np.complex128)
    I_M = np.eye(M, dtype=np.complex128)
    for k in range(F):
        Rxx = 0.5 * (R_xx[k] + R_xx[k].conj().T)
        Rnn = 0.5 * (R_nn[k] + R_nn[k].conj().T)
        Rnn_reg = Rnn + (diag_load * max(float(np.real(np.trace(Rnn))), 1e-12) / M) * I_M
        L = np.linalg.cholesky(Rnn_reg)
        L_inv = np.linalg.solve(L, I_M)
        T = L_inv @ Rxx @ L_inv.conj().T
        evals, evecs = np.linalg.eigh(0.5 * (T + T.conj().T))
        lam_max = float(evals[-1])
        if lam_max <= 1.0 + 1e-6:
            W[k, ref_mic] = 0.1
            continue
        v_max = evecs[:, -1]
        q_1 = np.linalg.solve(L.conj().T, v_max)
        h_1 = L @ v_max
        gain = (lam_max - 1.0) / (lam_max - 1.0 + mu)
        W[k] = gain * np.conj(h_1[ref_mic]) * q_1
    return W
```

**失效边界**：强混响房间内若早期反射来自多个方向使 $\mathbf R_{ss}$ 存在 2～3 个显著特征值，强行秩一截断会损失部分早期反射能量，此时需保留全部满足 $\lambda_m>1$ 的多秩分量。

<a name="sec-5-5-2"></a>

#### 5.5.2 Frost 时域约束波束形成 [★★ 进阶选读]

若硬件不容忍 STFT 帧延迟，**Frost 算法（[Frost, 1972](https://doi.org/10.1109/PROC.1972.8817)）**直接在时域预对齐后的 $M$ 路 $J$ 抽头 FIR 上运行约束投影 LMS。

取块对角约束阵 $\mathbf C=\mathbf I_J\otimes\vec 1_M\in\mathbb R^{MJ\times J}$、静态特解 $\vec w_q=\mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$ 与零空间正交投影阵 $\mathbf P=\mathbf I_{MJ}-\mathbf C(\mathbf C^H\mathbf C)^{-1}\mathbf C^H$。验证易见 $\mathbf P^2=\mathbf P$（幂等性）且 $\mathbf C^H\mathbf P=\mathbf 0$。每步先走无约束梯度再重投影：

$$\vec v[l]=\vec w[l]-\mu_{\mathrm{step}}\vec x[l]y^*[l],\qquad
\vec w[l+1]=\mathbf P\vec v[l]+\vec w_q.\tag{5-15}$$

**为何每次必须用 $\mathbf P\vec v[l]+\vec w_q$ 重投影而非只做增量投影？** 若仅写成 $\vec w[l+1]=\vec w[l]-\mu_{\mathrm{step}}\mathbf P\vec x[l]y^*[l]$，有限字长浮点舍入误差会沿 $\mathcal R(\mathbf C)$ 方向逐样本累积，运行数分钟后权重就会漂离约束超平面；而式(5-15)每步将整个权重拉回精确约束面 $\mathbf C^H\vec w[l+1]=\vec f$，根除长期漂移。均值收敛步长需满足 $0<\mu_{\mathrm{step}}<2/\lambda_{\max}(\mathbf P\mathbf R_{xx}\mathbf P)$（手算见 [E05-06](#e05-06)）。

```text
预对齐 M 路时域延迟线 x[l] (MJ,)
  │
  ▼  滤波输出 y[l] = w^H[l] x[l]
  │
  ▼  无约束梯度 v = w - mu * x * conj(y)
  │
  ▼  零空间重投影 w[l+1] = P v + w_q (强拉回 C^H w = f, 零漂移)
```

```python
def frost_lms_step(x_stack, w, P, w_q, mu_step=0.05, norm_eps=1e-6):
    y = np.vdot(w, x_stack)
    # 归一化步长防突发强信号发散
    step = mu_step / (float(np.real(np.vdot(x_stack, x_stack))) + norm_eps)
    v = w - step * x_stack * np.conj(y)
    w_next = P @ v + w_q
    return y, w_next
```

**失效边界**：当目标方向预对齐存在亚采样延迟误差时，高信噪比下 Frost 同样会在时域触发类似 MPDR 的目标自消，需结合约束导数展宽或目标活跃冻结。

<a name="sec-5-6"></a>

### 5.6 广义旁瓣对消器（GSC）：约束下的自适应对消

**广义旁瓣对消器（GSC，[Griffiths & Jim, 1982](https://doi.org/10.1109/TAP.1982.1142739)）**把带约束 LCMV 无损改写成“空间版主动降噪耳机”：上支路用固定权重 $\vec w_q=\mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$ 拾取目标加旁瓣干扰 $d$；下支路用满足正交阻塞 $\mathbf C^H\mathbf B=\mathbf 0$ 的**阻塞矩阵 $\mathbf B\in\mathbb C^{M\times(M-K_c)}$**把目标人声挡在门外，只抽出纯净干扰参考 $\vec u=\mathbf B^H\vec x$，再经无约束自适应滤波器 $\vec h$ 合成干扰副本从上支路精准减掉（图 17）。

![图17 GSC 结构](../figures/fig17_gsc.png)

对**任意有限** $\vec h$，GSC 总等效权重在结构上恒满足线性约束：

$$\begin{aligned}
d&=\vec w_q^H\vec x,\qquad \vec u=\mathbf B^H\vec x,\qquad
e=d-\vec h^H\vec u=(\vec w_q-\mathbf B\vec h)^H\vec x,\\
\vec w&=\vec w_q-\mathbf B\vec h,\qquad
\mathbf C^H\vec w=\mathbf C^H\vec w_q-(\mathbf C^H\mathbf B)\vec h=\vec f.
\end{aligned}\tag{5-16}$$

**Schur 补等价 LCMV 证明**：最小化输出功率 $\mathbb E[|e|^2]=(\vec w_q-\mathbf B\vec h)^H\mathbf R_{nn}(\vec w_q-\mathbf B\vec h)$，对 $\vec h^*$ 求 Wirtinger 梯度置零得下支路维纳最优解 $\vec h_{\mathrm{opt}}=(\mathbf B^H\mathbf R_{nn}\mathbf B)^{-1}\mathbf B^H\mathbf R_{nn}\vec w_q$。构造酉基 $\mathbf U=[\mathbf Q_1,\mathbf Q_2]$（其中 $\mathbf Q_1=\mathbf C(\mathbf C^H\mathbf C)^{-1/2}$、$\mathbf Q_2=\mathbf B$ 满足 $\mathbf B^H\mathbf B=\mathbf I$），将 $\mathbf U^H\mathbf R_{nn}\mathbf U$ 分块为 $\begin{bmatrix}\mathbf R_{11}&\mathbf R_{12}\\\mathbf R_{21}&\mathbf R_{22}\end{bmatrix}$。由 $2\times 2$ 分块矩阵逆的 Schur 补公式，块逆左上列恰为 $\begin{bmatrix}\mathbf I\\-\mathbf R_{22}^{-1}\mathbf R_{21}\end{bmatrix}\mathbf S_1^{-1}$（$\mathbf S_1=\mathbf R_{11}-\mathbf R_{12}\mathbf R_{22}^{-1}\mathbf R_{21}$），左乘 $\mathbf U$ 并按约束归一后精确得到 $\vec w_q-\mathbf B\vec h_{\mathrm{opt}}\equiv\mathbf R_{nn}^{-1}\mathbf C(\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C)^{-1}\vec f=\vec w_{\mathrm{LCMV}}$（[Breed & Strauss, 2002](https://doi.org/10.1109/LSP.2002.800506)；手算见 [E05-05](#e05-05)）。

**阻塞矩阵 $\mathbf B$ 四种工业构造、ABM 抗泄漏与 TJR 冻结状态机**

工程落地 GSC 的成败取决于阻塞矩阵 $\mathbf B$ 的构造与防泄漏门控，常用四种方案：

1. **相邻差分阵**（面向预对齐 $0^\circ$ 单约束 $\vec c=\vec 1$）：$B_{m,m}=1,\ B_{m+1,m}=-1$，双对角稀疏阵、零乘法开销，但各路参考噪声相关；
2. **Griffiths–Jim Walsh–Hadamard 阵**：当 $M=2^p$ 时取 Hadamard 阵去掉全 $1$ 首列，列正交且各路白噪声互不相关；
3. **通用完整 QR 零空间法**（适用任意多约束 $\mathbf C\in\mathbb C^{M\times K_c}$）：做完整 QR 分解 $\mathbf C=[\mathbf Q_1,\mathbf Q_2]\mathbf R$，取正交补 $\mathbf B=\mathbf Q_2\in\mathbb C^{M\times(M-K_c)}$，满足 $\mathbf B^H\mathbf B=\mathbf I$，数值条件数最优；
4. **Hoshuyama 自适应阻塞矩阵（ABM）**：面对真实房间早反射与指向偏差，固定 $\mathbf B$ 会发生目标语音泄漏。ABM 用带系数范数限幅的自适应滤波器 $\vec g_m[\ell]$ 拿上支路主输出 $d$ 去抵消各通道目标语音：$u_m[\ell]=x_m[\ell]-\vec g_m^H[\ell]\vec d[\ell]$，只在**目标主讲段**更新 $\vec g_m$ 并钳位 $\|\vec g_m\|_2\le g_{\max}$ 防止误吞干扰，而在**干扰主导段**冻结 ABM、放行下支路 $\vec h$ 更新！

```text
M 麦输入 x[k,l] ─┬─► 静态波束 w_q ─► d (目标+旁瓣) ──────┐
                 │                                       ▼ (+)
                 └─► 阻塞 B/ABM ─► u ─► NLMS w_a ─► (-) ─► 输出 e
                       ▲                  ▲
                       │ [TJR 能量比门控]  │
                       └─ 目标主讲: 更新 ABM, 冻结 w_a
                          干扰主导: 冻结 ABM, 更新 w_a (Leaky+限幅)
```

```python
def gsc_online_step(x_frame, C_mat, f_vec, state, mu_wa=0.1, leaky=1e-4,
                    tjr_thresh_db=3.0, max_norm=5.0, eps=1e-8):
    if "B" not in state:
        M, Kc = C_mat.shape
        Q_full, _ = np.linalg.qr(C_mat, mode="complete")
        state["B"] = Q_full[:, Kc:]
        state["w_q"] = C_mat @ np.linalg.solve(C_mat.conj().T @ C_mat, f_vec)
        state["w_a"] = np.zeros(M - Kc, dtype=np.complex128)
    y_q = np.vdot(state["w_q"], x_frame)
    u = state["B"].conj().T @ x_frame
    y_out = y_q - np.vdot(state["w_a"], u)
    p_tar = abs(y_q) ** 2
    p_jam = float(np.real(np.vdot(u, u))) / max(len(u), 1)
    tjr_db = 10.0 * np.log10((p_tar + eps) / (p_jam + eps))
    if tjr_db < tjr_thresh_db:
        norm_u2 = float(np.real(np.vdot(u, u))) + eps
        w_a = (1.0 - leaky) * state["w_a"] + mu_wa * np.conj(y_out) * u / norm_u2
        nrm = float(np.linalg.norm(w_a))
        state["w_a"] = w_a * (max_norm / nrm) if nrm > max_norm else w_a
    return y_out
```

#### 算例 5-3 与 2 麦 GSC 目标泄漏透视（图 199）

在半波长双麦上，设 $0^\circ$ 目标为 $\vec a_0=[1,1]^\top$、$60^\circ$ 干扰为 $\vec a_{60}\approx[1,-0.913+0.409\mathrm j]^\top$，取 $\vec w_q=[0.5,0.5]^\top$、$\mathbf B=[1,-1]^\top$：上支路泄漏 $g_u\approx 0.044+0.204\mathrm j$，下支路挡死目标（$\mathbf B^H\vec a_0=0$）并抽出强干扰 $g_\ell\approx 1.913-0.409\mathrm j$。维纳最优对消权重与在线复数 NLMS 更新分别为

$$h_{\mathrm{opt}}=\frac{\mathbb{E}[ud^*]}{\mathbb{E}[|u|^2]}=\frac{g_u^*}{g_\ell^*}\approx -0.107\mathrm{j},\tag{5-17}$$

$$\Delta h_l=\mu_{\mathrm{step}}\frac{u_l e_l^*}{|u_l|^2+\varepsilon},\qquad h_{l+1}=h_l+\Delta h_l.\tag{5-18}$$

**GSC 的核心失效边界——目标泄漏自消**：一旦说话人偏离准星（如偏 $15^\circ$），两麦人声不再相等，部分人声就会穿过阻塞支路 $u=x_1-x_2$ 漏进下支路。自适应滤波器 $\vec h$ 分不清漏进来的是人声还是干扰，立刻调权重把它从上支路一并减掉（图 199）。因此实用 GSC 必须配齐三道护栏：① 高语音存在概率或高 TJR 时段**冻结 $\vec h$ 更新**（试听见 [E05-10](#e05-10)）；② 权重范数限幅与 Leaky 衰减防漂移；③ 强混响下采用 ABM 追踪真实房间传递函数。

![图199：2 麦 GSC 内部信号流透视与失配目标泄漏自消对照](../figures/fig199_gsc_two_mic_xray.png)

> **怎么读图 199**：(a) 2 麦 GSC 内部透视——准星 $0^\circ$ 时 $s_1=s_2$，下路阻塞输出 $u=x_1-x_2$ 零人声；偏 $15^\circ$ 时人声漏进下路被自适应滤波器 $\vec h$ 当干扰减掉。(b) 实算柱图对照：准星 $0^\circ$（绿柱）保住 `0.0 dB` 目标同时压低干扰 `−12.5 dB`；偏 $15^\circ$（红斜纹柱）让目标语音自己被削掉 `−2.3 dB`。

<a name="sec-5-7"></a>

### 5.7 后置滤波：从单通道 SPP 到神经掩码的桥梁

空间波束受限于阵元数与低频孔径，输出端仍残留弥散噪与晚期混响。**后置滤波**接在波束输出之后，对每个时频格乘上实数非负增益 $G[k,\ell]$，按噪声估计思路分为三条经典路线：

| 路线 | 代表文献 | 核心做法与边界 |
|---|---|---|
| **Zelinski 互谱** | [Zelinski, 1988](https://doi.org/10.1109/ICASSP.1988.197172) | 预对齐通道自谱减互谱 $A-C$ 估独立噪并乘 $\|\vec w\|_2^2$；低频正相关弥散噪会低估残噪（[E05-07](#e05-07)） |
| **McCowan 修正** | [McCowan & Bourlard, 2003](https://doi.org/10.1109/TSA.2003.818212) | 除以 $1-\operatorname{Re}\Gamma_{ij}$ 修正弥散相关性；极低频 $\Gamma_{ij}\to 1$ 处分母趋零须设下限保护 |
| **LSA / OM-LSA** | [Ephraim & Malah, 1985](https://doi.org/10.1109/TASSP.1985.1164550)；[Cohen & Berdugo, 2001](https://israelcohen.com/wp-content/uploads/2018/05/sp_Nov2001.pdf) | 对数谱幅度准则 + 逐格语音存在概率 $p_s$ 几何组合，大幅减轻音乐噪声 |

现代校正后的 Zelinski 输出端残余噪声功率估计（$M\ge 2$）为

$$\begin{aligned}
A&=\frac{1}{M}\sum_{i=1}^M\Phi_{ii},\qquad
C=\frac{2}{M(M-1)}\sum_{1\le i<j\le M}\operatorname{Re}\Phi_{ij},\\
\hat\phi_{n,\mathrm{in}}&=A-C,\qquad
\hat\Phi_{n,\mathrm{out}}=\hat\phi_{n,\mathrm{in}}\|\vec w\|_2^2.
\end{aligned}\tag{5-19}$$

当房间处于弥散噪声场时，通道互谱满足 $\operatorname{Re}\Phi_{ij}=\phi_s+\operatorname{Re}(\Gamma_{ij})\phi_n$，**McCowan 修正**将成对通道差除以 $1-\operatorname{Re}\Gamma_{ij}$ 并在低频设地板 $\max(1-\operatorname{Re}\Gamma_{ij},\,\delta_\Gamma)$（典型 $\delta_\Gamma=0.1$）避免除零放大估计方差。

<a name="sec-5-7-1"></a>

#### 5.7.1 逐时频点语音存在概率（SPP）与 MCRA

帧级 VAD 只能输出整帧 $0/1$ 硬开关，**语音存在概率（SPP）**在每个时频格 $[k,\ell]$ 给出连续软概率。**最小值控制递归平均（MCRA，[Cohen & Berdugo, 2002](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Jan2002.pdf)）**追踪各频点滑窗功率最小值导出门控语音存在概率 $p_n[k,\ell]$（注意：$p_n\to 1$ 表示有语音、冻结底噪更新，不要与噪声概率写反），递推更新波束输出端残余噪声谱 $\hat\lambda_d[k,\ell]$（规范 N4）：

$$\begin{aligned}
\tilde\alpha_d[k,\ell]&=\alpha_d+(1-\alpha_d)\,p_n[k,\ell],\\
\hat\lambda_d[k,\ell+1]&=\tilde\alpha_d[k,\ell]\hat\lambda_d[k,\ell]
+\big(1-\tilde\alpha_d[k,\ell]\big)|Y[k,\ell]|^2.
\end{aligned}\tag{5-20}$$

##### 盲 MCRA-SPP 多通道噪声协方差实时递归估计（零 Oracle MVDR 闭环）

把单通道 MCRA 思想推广到多通道空间协方差矩阵，正是章首 **G04-BF 第 3 轨**所用的经典零 Oracle 盲波束内核：`g04bf_blind_mcra_mvdr.wav` 在无真值掩码下将 RealMAN 实录 SRMR 由 `13.42 dB` 提升至 `14.05 dB`。具体步骤是先对各麦平滑功率谱做最小值追踪，估出噪声存在权重 $m_n[k,\ell]=1-p_n[k,\ell]$ 与语音权重 $m_s[k,\ell]=p_n[k,\ell]$，再按时变遗忘因子递归更新多通道协方差，最后用盲 GEVD-RTF（见 §5.9.1）与对角加载求 MVDR 权重。

```text
M 麦复谱 X[k,l] ─► 跨麦均值功率 P[k,l] ─► 滑窗最小值追踪 S_min[k,l]
  │
  ▼  比值门控得连续语音存在概率 SPP p_n[k,l] in [0, 1]
  ├── R_nn[k,l] = (1-beta*(1-p_n)) R_nn[k,l-1] + beta*(1-p_n) X X^H
  └── R_xx[k,l] = (1-beta*p_n)     R_xx[k,l-1] + beta*p_n     X X^H
  │
  ▼  对角加载 + 盲 GEVD-RTF ─► MVDR 权重 w[k,l]
```

```python
def blind_mcra_spp_cov_step(X_frame, state, alpha_s=0.8, beta_cov=0.05, ratio_th=2.0):
    """单频单帧盲 MCRA-SPP 与多通道协方差递归更新（零 Oracle）"""
    p_cur = float(np.mean(np.abs(X_frame) ** 2))
    state["S"] = alpha_s * state["S"] + (1.0 - alpha_s) * p_cur
    # 滑窗最小值追踪（带缓慢回升避免锁死在极小瞬态值）
    state["S_min"] = min(state["S_min"] * 1.005, state["S"])
    ratio = state["S"] / max(state["S_min"], 1e-12)
    # 软 sigmoid 映射为连续语音存在概率 p_n ∈ [0, 1]
    p_n = 1.0 / (1.0 + np.exp(-2.0 * (ratio - ratio_th)))
    outer = np.outer(X_frame, X_frame.conj())
    w_noise = beta_cov * (1.0 - p_n)
    w_speech = beta_cov * p_n
    state["R_nn"] = (1.0 - w_noise) * state["R_nn"] + w_noise * outer
    state["R_xx"] = (1.0 - w_speech) * state["R_xx"] + w_speech * outer
    return p_n
```

**失效边界**：MCRA 依赖“噪声变化慢于语音音节停顿”的平稳假设；当遇到突然爆发的非平稳干扰人声（持续超过滑窗长度 $1$～$2\ \mathrm{s}$）时，滑窗最小值会被抬高，导致干扰被误判为目标语音或目标语音漏入 $\hat{\mathbf R}_{nn}$。这正是 §5.9 用深度神经网络替代 MCRA 预测软掩码的直接动因。

<a name="sec-5-7-2"></a>

#### 5.7.2 Wiener、LSA 与 OM-LSA 后置滤波（含图 51）

有了输出总功率 $\Phi_{yy}$ 与残噪估计 $\hat\lambda_d$，带地板 $G_{\min}\in(0,1)$ 的**单通道 Wiener 后滤**（保护分母防零除）为

$$r=\hat\lambda_d/\Phi_{yy},\qquad
G=\max(1-r,G_{\min}),\qquad
\hat S=GY.\tag{5-21}$$

贴合人耳对数响度的 **LSA** 准则记先验信噪比 $\xi=\phi_s/\hat\lambda_d$、后验信噪比 $\gamma=|Y|^2/\hat\lambda_d$ 与 $\nu=\frac{\xi}{1+\xi}\gamma$，配合判决引导（DD）递推（$\alpha_{\mathrm{DD}}\in[0.95,0.98]$）抑制波动：

$$\begin{aligned}
G_{H_1}&=\frac{\xi}{1+\xi}\exp\!\left(\frac{1}{2}E_1(\nu)\right),\qquad
E_1(\nu)=\int_\nu^\infty\frac{e^{-t}}{t}\,\mathrm{d}t,\\
\hat\xi[k,\ell]&=\alpha_{\mathrm{DD}}\frac{|G[k,\ell-1]Y[k,\ell-1]|^2}{\hat\lambda_d[k,\ell-1]}
+(1-\alpha_{\mathrm{DD}})\max\!\big(\gamma[k,\ell]-1,\,0\big).
\end{aligned}\tag{5-22}$$

进一步引入先验无语音概率 $q_0=P(H_0)$ 与贝叶斯后验语音存在概率 $p_s$，导出 **OM-LSA 几何组合增益**：

$$\begin{aligned}
\Lambda&=(1+\xi)\exp\!\left(-\frac{\gamma\xi}{1+\xi}\right),\qquad
p_s=\left[1+\frac{q_0}{1-q_0}\Lambda\right]^{-1},\\
G&=G_{H_1}^{p_s}G_{\min}^{1-p_s}.
\end{aligned}\tag{5-23}$$

![图51：先验、语音存在后验与给定条件增益的组合](../figures/fig51_omlsa_probability.png)

> **怎么读图 51**：固定 $\xi=3, G_{H_1}=0.8, G_{\min}=0.1$。(a) 后验 $p_s$ 随 $\gamma$ 单调趋近 1：在 $\gamma=4$ 处，$q_0=0.5$ 得 $p_s=0.834$，$q_0=0.2$ 得 $p_s=0.953$；(b) 由加权 AM–GM 不等式，几何组合（实线）在中低信噪比过渡区始终比算术混合（蓝虚线）更柔和地收向地板 $G_{\min}$，有效减轻毛刺。

<a name="sec-5-7-3"></a>

#### 5.7.3 音乐噪声与算例 5-4

时频增益剧烈抖动会催生刺耳闪烁的**音乐噪声**，工程靠三枚旋钮权衡：适度抬高地板 $G_{\min}$（如 $-12\ \mathrm{dB}$）、调大判决引导平滑 $\alpha_{\mathrm{DD}}$、谨慎使用过减因子 $\alpha_{\mathrm{os}}>1$。

**算例 5-4（Zelinski 相关噪声低估）**：三麦对齐后目标 $\phi_s=3$、噪声 $\mathbf R_{nn}=0.7\mathbf I+0.3\vec 1\vec 1^\top$、等权 $\vec w=\vec 1/3$。真实输出残噪 $0.533$ 对应理想 Wiener 增益 $0.849$；忽略正相关性的 Zelinski 式(5-19)把 $0.3$ 相关噪声误算进目标，仅估出 $0.233$ 残噪，给出偏高增益 $0.934$ 导致降噪不足。

![图230：MVDR、WNG 约束、GSC 旁瓣对消与 SDW-MWF 统一工程流程](../figures/fig230_mvdr_wng_gsc_sdwmwf_unified_flow.png)

> **怎么读图 230**：四条经典求解路线（WNG 二分 MVDR、GSC/ABM、LCMV/Frost 与 SDW-MWF）在秩一目标模型下全部共线于最优空域方向 $\mathbf R_{nn}^{-1}\vec b$，仅差逐频实标量增益。尾部衔接零 Oracle 盲 MCRA-SPP 与 OM-LSA 后置滤波压制残余弥散噪，构成完整经典物理前端闭环。

**自然衔接到现代可微波束与全神经空谱滤波**：无论是 MCRA 的 $p_n[k,\ell]$ 还是 OM-LSA 的 $p_s[k,\ell]$，本质上都在用单通道能量统计预测每个时频格是语音还是噪声；一旦面对非平稳干扰人声或强混响，传统能量门控极易误判。把“时频标注员”交给深度神经网络，甚至让网络直接端到端学习复数空谱滤波映射，正是 §5.9 现代多麦空间滤波爆发式演进的起点。

<a name="sec-5-8"></a>

### 5.8 球谐域三维波束形成（延伸指针）

当麦克风布置在刚性球壳表面以追求三维全空间无镜像、旋转不变波束时，需将声压场投影到球谐函数正交基 $Y_l^m(\Omega)$。$N$ 阶球阵在任意指向均可达到与 §5.4 Uzkov 定理同源的最大指向因数 $Q_{\max}=(N+1)^2$，但须配合 Tikhonov 径向正则化解低频 $(\kappa R)^{-2l}$ 底噪悬崖。

为保持本章主干连贯，球谐坐标系换算、开球/刚性球径向权重、一阶全景声（FOA / ACN / SN3D）编码与头部追踪逆旋转统一收归 **[第 14 章 §14.2～§14.4](14_spatial-wearable-arrays.md#sec-14-2)** 与 **[附录 C §18.6](18_appendix-advanced-math.md#sec-18-6)**（正四面体 4 麦采样条件数核验见章末 [E05-09](#e05-09)）。下面顺着 §5.7 的 SPP 思路，进入本章另一大核心支柱——可微混合波束与全神经空谱滤波。

<a name="sec-5-9"></a>

### 5.9 可微混合波束与全神经空谱滤波（2016–2026 完整谱系）

2016 年以来的十年间，多通道波束形成经历了从“**神经掩码 + 解析闭式求解**”向“**端到端可微物理层 → 循环网络替代求逆 → 时域置换等变 → 纯频域窄带-全带空谱滤波 → 选择性状态空间（Mamba）流式长程建模 → 几何自适应大模型前端**”的五代演进：

```text
[第 1 代 · 掩码解析与可微波束 (2016-2026)]
  DNN 软掩码 M_s, M_n ─► R_ss, R_nn ─► Souden/CW/GEV-MVDR (保真)
  2026: Deng26 可微 WNG-MVDR; Middelberg26 分布式逐通道在线掩码

[第 2 代 · 循环网络替代求逆 (2021)]
  ADL-MVDR / GRNN-BF: GRU/LSTM 替代 R_nn^-1 与 PEV ─► 逐帧复权重

[第 3 代 · 时域置换等变与 3D 嵌入解耦 (2020-2022)]
  FaSNet-TAC (4ms 窗 + TAC 通道无关) | EaBNet | TaylorBeamformer

[第 4 代 · 纯频域窄带-全带联合空谱滤波 (2022-2024)]
  FT-JNF (2层 F-T LSTM) ─► McNet ─► NBSS/NBC2 ─► MC TF-GridNet

[第 5 代 · 流式 SSM 与几何自适应 (2024-2026)]
  SpatialNet ─► oSpatialNet-Mamba (O(1) 缓存, 32ms) | DeFT-Mamba
  几何自适应: AmbiDrop | Geo-DConv+TACT | Spatial-Magnifier | FlexIO
```

![图97：神经时频掩码导引解析波束形成（混合架构桥）](../figures/fig97_mask_guided_beamforming.png)

固定频点 $k$，记类别 $c\in\{s,n\}$ 的实数非负软掩码 $m_c[k,\ell]\in[0,1]$、权重和 $W_c=\sum_\ell m_c[k,\ell]$ 与正保护地板 $\varepsilon>0$。实数非负性保证协方差半正定，流式场景可改用遗忘因子 $\lambda_{\mathrm{f}}$ 的因果递推（边界见 [E05-12](#e05-12)），批处理掩码空间协方差矩阵写为：

$$D_c=\max(W_c,\varepsilon),\qquad
\mathbf Q_c=\sum_\ell m_c[k,\ell]\vec x[k,\ell]\vec x^H[k,\ell],\qquad
\hat{\mathbf R}_{cc}=\mathbf Q_c/D_c.\tag{5-24}$$

<a name="sec-5-9-1"></a>

#### 5.9.1 掩码解析波束（CW-RTF / Souden / GEV-BAN）与端到端可微自动微分

掩码导引解析波束范式由 Heymann 等（ICASSP 2016）与 Erdogan 等（Interspeech 2016）确立。拿到 $\hat{\mathbf R}_{xx},\hat{\mathbf R}_{ss},\hat{\mathbf R}_{nn}$ 后，混响房间中不依赖几何角度的三大主力求解路线构成代数统一的核心：

1. **协方差白化 RTF（CW-RTF，[Markovich-Golan & Gannot, 2015](https://doi.org/10.1109/ICASSP.2015.7178028)；[Gannot 等, 2017](https://doi.org/10.1109/TASLP.2016.2647702)）**：相比直接相减 $\hat{\mathbf R}_{xx}-\hat{\mathbf R}_{nn}$（CS，有限快拍可能失去半正定），CW 全程在正定阵上先白化、取主特征向量（$\operatorname{PEV}$）、再反白化并按参考麦归一，再代入式(5-7) MVDR：

$$\begin{aligned}
\tilde{\mathbf R}_{xx}&=\hat{\mathbf R}_{nn}^{-1/2}\hat{\mathbf R}_{xx}\hat{\mathbf R}_{nn}^{-H/2},\qquad
\vec v_{\max}=\operatorname{PEV}(\tilde{\mathbf R}_{xx}),\\
\hat{\vec d}&=\hat{\mathbf R}_{nn}^{1/2}\vec v_{\max},\qquad
\hat{\vec a}_{\mathrm{CW}}=\hat{\vec d}/\hat d_r.
\end{aligned}\tag{5-25}$$

2. **Souden 迹归一化 MVDR（[Souden 等, 2010](https://doi.org/10.1109/TASL.2009.2025790)）**与 **广义特征值 GEV + 盲解析归一化 BAN（[Warsitz & Haeb-Umbach, 2007](https://doi.org/10.1109/TASL.2007.898454)）**：最大化窄带输出信噪比瑞利商 $\frac{\vec v^H\hat{\mathbf R}_{ss}\vec v}{\vec v^H\hat{\mathbf R}_{nn}\vec v}$ 导出广义特征方程 $\hat{\mathbf R}_{ss}\vec v=\lambda_{\max}\hat{\mathbf R}_{nn}\vec v$，配合 BAN 实缩放因子或 Souden 参考麦闭式解直接输出权重：

$$\hat{\mathbf R}_{ss}\vec v=\lambda_{\max}\hat{\mathbf R}_{nn}\vec v,\qquad
g_{\mathrm{BAN}}=\frac{\sqrt{\|\hat{\mathbf R}_{nn}\vec v\|_2^2/M}}{\vec v^H\hat{\mathbf R}_{nn}\vec v},\qquad
\vec w_{S,r}=\frac{\hat{\mathbf R}_{nn}^{-1}\hat{\mathbf R}_{ss}\vec e_r}{\operatorname{tr}(\hat{\mathbf R}_{nn}^{-1}\hat{\mathbf R}_{ss})}.\tag{5-26}$$

**五路波束形成器的代数统一**：在秩一目标模型 $\mathbf R_{ss}=\phi_s\vec b\vec b^H$（$q_b=\vec b^H\mathbf R_{nn}^{-1}\vec b$）下，**MVDR、MPDR、GSC、Souden MVDR、GEV 与秩一 SDW-MWF 全部共线于同一最优空间方向 $\mathbf R_{nn}^{-1}\vec b$**，拥有完全相同的最大窄带输出 SNR，只差逐频标量后滤。工程上常按最大后验信噪比自动挑选参考麦 $r^\star=\arg\max_r \sum_k[\hat{\mathbf R}_{ss}[k]]_{rr}/\sum_k[\hat{\mathbf R}_{nn}[k]]_{rr}$，防止某麦被手捂住导致 $\hat d_r\approx 0$ 失真。

**“同步秒表”直觉——为何工业界偏爱 Souden / CW-MVDR 而慎用裸 GEV-BAN？** 把数百个频点想成数百位合奏乐手。**Souden MVDR**（自动挂上参考麦共轭 $b_r^*$，既免除以 $b_r$ 防零点爆炸，又将所有频点对齐到同一只“参考麦秒表”）完整保住幅度与跨频相位；而 **GEV-BAN** 的实系数 $g_{\mathrm{BAN}}>0$ 只拉平了各频点响度（幅度），却保留了逐频任意相位旋转 $e^{\mathrm j\varphi_c}$——逐频功率和 SNR 全对，合成时域波形却已畸变（图 68，无法靠全局纯延迟补偿，证明见 [E05-15](#e05-15)）。若使用 GEV-BAN，须追加参考麦零相位对齐 $\vec w[k]\leftarrow \vec w[k]e^{-\mathrm{j}\angle w_r[k]}$ 或相邻频内积相位连续对齐。

| 掩码波束形态 | 秩一闭式权重 | 对参考声像 $b_r S$ 响应 | 跨频幅相保真 |
|---|---|---|---|
| 裸 GEV | $c\,\mathbf R_{nn}^{-1}\vec b$ | 任意复数 | 幅度与相位均逐频失真 |
| GEV-BAN（式 5-26） | $e^{\mathrm j\varphi_c}\frac{\mathbf R_{nn}^{-1}\vec b}{q_b}\frac{\|\vec b\|_2}{\sqrt M}$ | 模长归一，留任意相位 $e^{-\mathrm j\varphi_c}$ | 恢复幅频响应，不保参考相位 |
| **CW-RTF / Souden MVDR** | $\frac{b_r^*\mathbf R_{nn}^{-1}\vec b}{q_b}$ | **精确为 $1$** | 完整保住参考麦幅度与相位（Souden 满秩失效，见 [E05-11](#e05-11)） |
| 秩一 SDW-MWF（式 5-14） | $G_\mu\vec w_{\mathrm{MVDR}}$ | 实数维纳收缩 $G_\mu\in(0,1)$ | 无额外相偏，最小化加权 MSE |

![图68：同功率的两频分量与参考波形](../figures/fig68_phase_reference.png)

> **怎么读图 68**：保持 $500\ \mathrm{Hz}$ 不动、仅把 $1500\ \mathrm{Hz}$ 权重乘 $-1$（红）或 $+\mathrm j$（绿），三种波形平均功率全等于 $0.010$，波形却彻底畸变（相对参考 MSE 分别为 $0.000, 0.020, 0.010$），印证跨频相位参考对齐的必要性。

下面给出工程可直接复用的 **Souden-MVDR（自动最优参考麦）与带参考相位修复的 GEV-BAN** 统一求解伪代码，兼顾防奇异相对对角加载与静默帧回退：

```python
def souden_or_gev_ban(R_ss, R_nn, mode="souden", diag_load=1e-4, ref_mic=None):
    """R_ss, R_nn: complex128 (F, M, M) -> 返回权重 W (F, M) 与参考麦索引"""
    F, M, _ = R_nn.shape
    W = np.zeros((F, M), dtype=np.complex128)
    I_M = np.eye(M, dtype=np.complex128)
    if ref_mic is None:
        p_s = np.real(np.diagonal(R_ss, axis1=1, axis2=2)).sum(axis=0)
        p_n = np.real(np.diagonal(R_nn, axis1=1, axis2=2)).sum(axis=0)
        ref_mic = int(np.argmax(p_s / (p_n + 1e-12)))
    for k in range(F):
        Rss = 0.5 * (R_ss[k] + R_ss[k].conj().T)
        Rnn = 0.5 * (R_nn[k] + R_nn[k].conj().T)
        tr_nn = max(float(np.real(np.trace(Rnn))), 1e-12)
        Rnn_reg = Rnn + (diag_load * tr_nn / M) * I_M
        if mode == "souden":
            M_mat = np.linalg.solve(Rnn_reg, Rss)
            denom = float(np.real(np.trace(M_mat)))
            W[k] = M_mat[:, ref_mic] / denom if denom > 1e-10 else I_M[ref_mic]
        else:  # gev_ban + 参考麦零相移跨频对齐
            L = np.linalg.cholesky(Rnn_reg)
            L_inv = np.linalg.solve(L, I_M)
            T = L_inv @ Rss @ L_inv.conj().T
            _, vecs = np.linalg.eigh(0.5 * (T + T.conj().T))
            w_gev = np.linalg.solve(L.conj().T, vecs[:, -1])
            Rnn_w = Rnn_reg @ w_gev
            g_ban = np.sqrt(max(float(np.real(np.vdot(Rnn_w, Rnn_w))) / M, 1e-18)) / max(
                float(np.real(np.vdot(w_gev, Rnn_w))), 1e-12
            )
            w_ban = g_ban * w_gev
            phi_r = np.angle(w_ban[ref_mic]) if abs(w_ban[ref_mic]) > 1e-10 else 0.0
            W[k] = w_ban * np.exp(-1j * phi_r)
    return W, ref_mic
```

##### 端到端可微波束自动微分、复数 Cholesky 奇异梯度爆炸与 WNG-MVDR（2026）

早期掩码波束用离线理想二值/比值掩码（IBM/IRM）训练网络，与最终波形质量或 ASR 词错率存在目标错配。端到端可微波束（Boeddeker 等 ICASSP 2018、Ochiai 等）将复数线性求解 $\hat{\mathbf R}_{nn}\mathbf U=\hat{\mathbf R}_{ss}$ 直接纳入计算图，让波形 SI-SDR 或复数谱损失的梯度反向穿过 MVDR 闭式解更新掩码网络。

**复数线性求解的伴随反向传播与奇异梯度爆炸**：记实值训练损失为 $\mathcal L$，对线性方程 $\mathbf R\vec u=\vec a$（其中 $\mathbf R=\hat{\mathbf R}_{nn}+\delta\mathbf I$ 为厄米正定阵），求微分 $\mathbf R\,\mathrm d\vec u+(\mathrm d\mathbf R)\vec u=\mathrm d\vec a$ 并利用 Wirtinger 伴随恒等式 $\mathrm d\mathcal L=2\operatorname{Re}(\bar{\vec u}^H\mathrm d\vec u)$，导出损失关于 $\mathbf R$ 的复数反向梯度：

$$\bar{\vec v}=\mathbf R^{-1}\bar{\vec u},\qquad
\frac{\partial\mathcal L}{\partial\mathbf R^*}=-\bar{\vec v}\,\vec u^H=-\mathbf R^{-1}\bar{\vec u}\,\vec u^H.\tag{5-27}$$

观察式(5-27)右侧同时出现两次 $\mathbf R^{-1}$（一次藏在 $\vec u=\mathbf R^{-1}\vec a$，一次在 $\bar{\vec v}=\mathbf R^{-1}\bar{\vec u}$）：一旦某帧掩码把所有背景声误标为零，或阵元间距小导致 $\hat{\mathbf R}_{nn}$ 出现极小特征值 $\lambda_{\min}\to 0$，梯度范数会按 **$1/\lambda_{\min}^2$** 呈二次方爆炸，瞬间在反向传播中触发 `NaN`（尤其在 `FP16` 混合精度下）！工程防炸四守则：① 协方差与线性求解强制升至 **`FP32 / Complex64`**（或 `Complex128`）执行；② 用 `torch.linalg.cholesky` + `cholesky_solve` 取代显式 `inv()`；③ 施加可微相对对角加载 $\delta=\alpha_{\mathrm{dl}}\operatorname{tr}(\hat{\mathbf R}_{nn})/M+\varepsilon_{\mathrm{floor}}$；④ 梯度范数裁切（`clip_grad_norm_=5.0`）。

**2026 物理-神经可微 WNG 突破（Deng 等, Interspeech 2026, `arXiv:2606.24137`）**：传统可微 MVDR 仍需人工预设静态 $\alpha_{\mathrm{dl}}$。Deng 等人提出双分支可微 **WNG-MVDR**——分支 1 预测逐时频噪声掩码构造 $\hat{\mathbf R}_{nn}[k]$，分支 2 预测频变白噪声增益下限 $\gamma[k]\in(0,M)$，通过可微 WNG 约束层隐式解对角加载量 $\delta^\star(\gamma[k])$：

$$\vec w(\delta^\star)=\frac{\big(\hat{\mathbf R}_{nn}[k]+\delta^\star\mathbf I\big)^{-1}\vec a[k]}{\vec a^H[k]\big(\hat{\mathbf R}_{nn}[k]+\delta^\star\mathbf I\big)^{-1}\vec a[k]},\qquad
\text{s.t.}\;\|\vec w(\delta^\star)\|_2^2\le \frac{1}{\gamma[k]}.\tag{5-28}$$

依托隐函数定理，梯度无需展开数十步二分循环即可穿过 $\delta^\star(\gamma[k])$ 直接反传至两分支，**无需任何人工标注的 WNG 真值**，由波形 SI-SDR/复谱损失端到端学会在低频自动收紧加载保护自噪、在高频放宽加载挖深零陷。

```text
多麦复谱 X: [B, M, F, T] (FP32 / Complex64 精度隔离区)
  ├──► Branch 1 (掩码网): 预测 M_s, M_n ─► 加权统计 R_ss, R_nn
  └──► Branch 2 (WNG 头): 预测频变下限 γ[k] in (0, M)
  ▼
[可微 WNG-MVDR 层]:
  前向: Cholesky / 特征域二分得 δ*(γ[k]) ─► w[k] (WNG >= γ[k])
  反向: 隐函数伴随梯度 + Cholesky Solve 反传至 M_s, M_n 与 γ[k]
  ▼
线性滤波 Ŝ = w^H X ─► iSTFT ─► 波形 SI-SDR + 复谱 L1 联合损失
```

```python
def differentiable_souden_mvdr_torch(X_c64, M_s, M_n, ref_mic=0,
                                     alpha_dl=1e-3, eps_floor=1e-6):
    """端到端可微 Souden-MVDR 前向伪代码（强制 Complex64 防 FP16 Cholesky NaN）"""
    # X_c64: [B, M, F, T] complex64; M_s, M_n: [B, F, T] float32 in [0, 1]
    R_ss = einsum("bft,bmft,bnft->bfmn", M_s, X_c64, X_c64.conj())
    R_nn = einsum("bft,bmft,bnft->bfmn", M_n, X_c64, X_c64.conj())
    R_ss = R_ss / M_s.sum(dim=-1).clamp_min(1e-5)[..., None, None]
    R_nn = R_nn / M_n.sum(dim=-1).clamp_min(1e-5)[..., None, None]
    # 相对对角加载 + 绝对地板确保 Cholesky 严格正定与梯度有界
    M = X_c64.shape[1]
    tr_nn = R_nn.diagonal(dim1=-2, dim2=-1).real.sum(dim=-1).clamp_min(eps_floor)
    eye_m = eye(M, dtype=R_nn.dtype, device=R_nn.device)
    R_nn_reg = R_nn + (alpha_dl * tr_nn / M + eps_floor)[..., None, None] * eye_m
    L = linalg_cholesky(R_nn_reg)                         # 替代 inv(), 稳定反传
    Phi = cholesky_solve(R_ss, L)                         # R_nn_reg^{-1} R_ss
    denom = Phi.diagonal(dim1=-2, dim2=-1).real.sum(dim=-1).clamp_min(eps_floor)
    w = Phi[..., :, ref_mic] / denom[..., None]           # [B, F, M]
    S_hat = einsum("bfm,bmft->bft", w.conj(), X_c64)
    return S_hat, w
```

**2026 分布式逐通道掩码在线研究（Middelberg 等, IWAENC 2026, [arXiv:2607.26623](https://arxiv.org/abs/2607.26623)）**：在空间分布式麦克风阵中，各麦信噪比差异极大，传统“跨麦取中值共享掩码”会被极低 SNR 远麦拖垮；但若直接用每麦独立预测掩码做平方根预滤波 $\vec z_\ell=\sqrt{\vec m_\ell}\odot\vec x_\ell$ 再算外积，其 §3.1 严格证明：通道各异的时变掩码会**扭曲真实相对传递函数（RTF）并人为抬高目标协方差秩**（手算验证见 [E05-12](#e05-12)），在线流式协方差更新必须改用指数遗忘加权 $\hat{\mathbf R}_{nn}[k,\ell]=\alpha\hat{\mathbf R}_{nn}[k,\ell-1]+(1-\alpha)m_n[k,\ell]\vec x\vec x^H$ 并谨慎处理跨节点掩码融合。以 $F=257,M=6$ 计，流式在线掩码 MVDR 显式缓存仅需 `R_ss, R_nn: [257, 6, 6]`（`Complex64` 约 `144.6 KiB`），延迟锁定在 STFT 窗长 `32 ms`。

![图272：可微稳健 WNG-MVDR 架构与 RealMAN 32 麦仿真-实录域间鸿沟对比](../figures/fig272_diff_wng_mvdr_and_realman_gap.png)

> **怎么读图 272**：(a) 可微 WNG-MVDR 双分支联合预测噪声掩码与频变下限 $\gamma[k]$，借隐函数梯度端到端学习最优对角加载；(b) RealMAN 32 麦实测柱图揭示纯仿真训练全神经模型的 CER 反噬，凸显实录对齐与线性物理保底的价值。本图基于 Deng 等（2026，`arXiv:2606.24137`）与 Yang 等（2024）独立重绘。

##### 全深度混合波束：ADL-MVDR 与 GRNN-BF

为彻底绕开反向传播穿过 $\mathbf R_{nn}^{-1}$ 与特征分解的病态风险，同时守住末级线性滤波求和的低 ASR 失真特性，研究者提出了用循环神经网络替代矩阵求逆的全深度混合波束路线：

- **ADL-MVDR（Zhang 等, ICASSP 2021, `arXiv:2008.06994`）**：先由前端复数比值掩码（cRM）网络估出语音/噪声复掩码并逐帧算外积 $\mathbf\Phi_{ss},\mathbf\Phi_{nn}\in\mathbb C^{M\times M}$，展平实虚部为 $2M^2$ 维向量，分别送入两组逐频共享的循环网络 `RNN_inv`（隐式替代 $\mathbf R_{nn}^{-1}$）与 `RNN_pca`（隐式替代主特征分解求导向矢量），再合并输出逐帧复数波束权重 $\vec w[k,\ell]$ 做严格线性求和。
- **GRNN-BF（门控循环波束形成器）**：进一步省去 $O(M^2)$ 协方差外积展平，将当前帧多麦复谱特征与上一帧波束权重 $\vec w[k,\ell-1]$ 直接送入单向门控循环单元（GRU），在隐状态中隐式追踪二阶统计并递归增量更新 $\vec w[k,\ell]$，大幅削减中小阵列在线延迟与显存。

```text
多麦 STFT 复谱 Y: [B, 2M, F, T] (+ 可选方向/声纹线索)
  ▼
[前端 cRM 因果 CNN/TCN] ─► 复掩码 M_s, M_n: [B, 2, F, T]
  ├──► 外积 Φ_ss [B,F,T,M,M] ─► [B*F,T,2M^2] ─► RNN_pca (代 PEV)
  └──► 外积 Φ_nn [B,F,T,M,M] ─► [B*F,T,2M^2] ─► RNN_inv (代逆阵)
  ▼  合并层 (LayerNorm + FC) ─► 逐帧复权重 w: [B, F, T, M, 2]
  ▼  线性求和: S_hat[k,l] = w^H[k,l] Y[k,l] ─► iSTFT ─► [B, L]
```

**训练配方、因果性与失效边界**：采用多通道空间化语音 + 图像源法 RIR 仿真，以端到端波形 **SI-SDR** 损失驱动 Adam 优化（STFT `512` 点、`32 ms` 窗 / `16 ms` 移，免去中间协方差监督）；前端卷积与双路 RNN 全部单向因果化后，算法延迟锁定 `32 ms`（消除块级 MVDR 等整句统计的延迟）。其失效边界在于：输入维随 $2M^2$ 平方增长且强绑定固定通道数 $M$（适合 $M\le 8$），且神经预测的权重不再满足解析无失真约束 $\vec w^H\vec a=1$。

##### 时域与通道无关多麦架构：FaSNet-TAC

STFT 窗长通常带来 `16`～`32 ms` 起步算法延迟，难以满足助听器或主动降噪耳机 `< 10 ms` 的超低延迟红线；同时消费级无线设备阵列麦数与摆放次序经常变动。**FaSNet-TAC**（Luo 等，ASRU 2019 与 ICASSP 2020，`arXiv:1910.14104`）通过“两阶段极短时域滤-合 + 置换等变 TAC 模块”一举攻克这两大痛点。

```text
任意 M 麦波形 x: [B, M, L] ─► 极短分帧 (W=64=4ms, H=32=2ms @16kHz)
  │  张量: [B, M, T, W]
  ▼
[Stage 1]: 跨麦归一化互相关 (NCC) + 1D Conv ─► [B, M, N, T]
  ▼
[堆叠 B 个 DPRNN + TAC 块]:
  ① 通道独立双路径 RNN: Intra/Inter-chunk 作用于 [B*M, N, K_c, S_c]
  ② TAC (Transform-Average-Concatenate, 通道数与排列双不变):
       通道独立投影 ─► 跨 M 麦求均值 ─► 广播拼接再投影
  ▼
[权重头]: 预测各麦时域 FIR 核 h_{s,m,t}: [B, S_spk, M, T, L_f]
  ▼
[Filter-and-Sum]: y_s = sum_m (x_m * h_{s,m,t}) ─► OLA ─► [B, S_spk, L]
```

**TAC 置换等变与通道数不变核心公式**：记第 $m$ 通道在某层的特征向量为 $\vec f_m\in\mathbb R^N$，共享非线性变换为 $\mathcal T(\cdot)$、合并投影与归一化为 $\mathcal H(\cdot)$，则 TAC 对任意通道数 $M$ 与任意通道排列 $\pi$ 严格保持置换等变：

$$\vec g_m=\mathcal T(\vec f_m),\qquad
\bar{\vec g}=\frac{1}{M}\sum_{j=1}^M \vec g_j,\qquad
\tilde{\vec f}_m=\vec f_m+\mathcal H\!\left(\big[\vec g_m;\,\bar{\vec g}\big]\right).\tag{5-29}$$

**训练、因果延迟与失效边界**：在随机 2～6 麦 Ad-hoc 空间化 WSJ0-2mix 动态 RIR 数据上用 **uPIT 负 SI-SDR** 损失与 Adam 训练；全模型仅 **`0.7M`～`2.6M`** 参数（`1`～`5 GMACs/s`），因果化块间 RNN 后总算法延迟可压至 **`2`～`8 ms`**。为直观把握其多通道置换等变实现，下方给出 TAC 单步块与时域滤-合核心逻辑：

```python
def tac_block_forward(F_in, fc_tr, fc_avg, fc_out, norm_layer):
    """F_in: [B, M, N, T] -> 任意通道数 M 与任意排序均严格置换等变"""
    G = prelu(fc_tr(F_in))                                # [B, M, N', T]
    G_avg = G.mean(dim=1, keepdim=True)                   # [B, 1, N', T] 跨麦均值
    G_avg_proj = prelu(fc_avg(G_avg)).expand_as(G)        # 广播至全部 M 麦
    G_cat = concat([G, G_avg_proj], dim=2)                # [B, M, 2N', T]
    return F_in + norm_layer(fc_out(G_cat))               # 残差回加 [B, M, N, T]
```

失效边界在于：TAC 均值池化平等对待每只麦克风，若某只远麦信噪比极低或损坏，直接平均会稀释全局空间表征；且缺少频域窄带精细分解，强混响长尾分离上限弱于 TF-GridNet 与 SpatialNet。工程上若存在坏麦或高异构信噪比节点，可将式(5-29)的等权平均升级为注意力加权聚合（如 ASA Beamformer），自动压低劣质通道权重。

![图269：FaSNet-TAC 置换等变时域多麦架构](../figures/fig269_fasnet_tac_architecture.png)

> **怎么读图 269**：(a) 两阶段时域滤-合主链路以极短帧长把因果算法延迟压至 `2–8 ms`；(b) 展开 TAC 变换-均值-拼接三步算子，从结构上严格满足任意麦数 $M$ 与麦序置换双等变。本图基于 Luo 等（2020，`arXiv:1910.14104`）独立重绘。

##### 纯频域窄带-全带联合空谱滤波：FT-JNF、McNet、NBSS / NBC2 与 MC TF-GridNet

过去很长一段时间内，阵列研究者认为神经网络必须看懂整张二维时频图才能做降噪。**FT-JNF（[Tesch & Gerkmann, 2023](https://doi.org/10.1109/TASLP.2022.3221046)）**与 **NBSS / NBC2（Quan & Li, ICASSP/TASLP）**彻底颠覆了这一直觉，揭示了一个深刻的物理机理：**为何仅靠单个频点沿时间轴的窄带递归，就能利用通道间空间相位差完成强抗混响降噪与分离？**

答案藏在多通道声学平稳性里：固定一个频点 $k$，目标直达声在 $M$ 支麦之间形成稳定复相位比（RTF），沿时间帧 $\ell$ 呈高度相干的窄带子空间轨迹；而房间晚期混响与多方向散射噪声在时间上呈现随机漫散相位抖动。因此，**共享参数的窄带时间序列网络（BLSTM / Conformer）本质上在每个频点独立执行非线性、时变的空间协方差聚类与隐式波束滤波**！但纯窄带模型看不见其他频率，在多说话人分离时会遭遇经典跨频排列歧义（频点 $k_1$ 把男声放通道 1、频点 $k_2$ 放通道 2）。为此，现代纯频域空谱架构统一走向**“窄带跨时间 + 全带跨频率”双轴交替联合建模**：

- **FT-JNF（极简双层 LSTM 空谱美学）**：先沿频率轴逐帧跑双向 `F-LSTM`（提取跨频线性 IPD 斜率与谐波结构，**天然零时间前瞻**），再沿时间轴逐频跑 `T-LSTM`（追踪窄带空域平稳性），直接预测参考麦复数比值掩码（cIRM）。消融实证“先 F 后 T”显著胜过“先 T 后 F”；将第 2 层换为单向 `Uni-LSTM` 即为严格帧因果，窗移 `32/16 ms`，参数仅 `1.2M`～`1.4M`，单向 `T-LSTM` 隐状态 `[1, 257, 128]` × 2 仅占 `257.0 KiB` FP32 缓存。
- **McNet（四线索显式级联，Yang 等, ICASSP 2023, `arXiv:2211.08872`）**：把声学线索显式拆成四级串联——全带空间（沿 F）→ 窄带空间（沿 T）→ 子带频谱（邻近 $\pm N$ 频点沿 T）→ 全带频谱（沿 F），因果版 `1.9M` 参数 / `29.7 GFLOPs/s`。
- **NBSS / NBC2（窄带 Conformer + 全带 PIT）**：用多头自注意加局部卷积的窄带 Conformer 取代窄带 LSTM，以全带波形 SI-SDR / uPIT 反向打通跨频排列一致性（WestlakeU 官方 8 麦重叠演示中 `NBC2-large` 显著优于 `FaSNet-TAC`）。
- **Multi-channel TF-GridNet（[Wang 等, 2023](https://doi.org/10.1109/TASLP.2023.3304482)）**：在每个模块内严格串联三路——帧内全带 BiLSTM（沿 F）+ 子带时序 BiLSTM（沿 T）+ 跨帧全局多头自注意（捕获全句声纹与声学一致性），两阶段与线性 MVDR/MFWF 联用曾刷新 SMS-WSJ 标杆（`8M`～`14.7M` 参数，4 s 多通道输入高达 `462 G MACs`，原生非因果）。

```text
[FT-JNF 精确张量流 (仅 2 层 LSTM, F=257)]
  X [B,T,F,2M] ─► [B*T,F,2M] ─► F-BiLSTM(H=256, 零前瞻) ─► [B*T,F,512]
               ─► [B*F,T,512] ─► T-LSTM(H=128) ─► Linear+tanh
               ─► 参考麦 cIRM [B, F, T, 2] ─► 复乘 X_ref ─► iSTFT

[McNet 四线索级联张量流 (因果版 1.9M, 29.7 GFLOPs/s)]
  X [B,F,T,2M] ─► S1 全带空间(沿F) ─► S2 窄带空间(拼原谱沿T)
               ─► S3 子带频谱(邻±N频沿T) ─► S4 全带频谱(沿F) ─► cIRM

[MC TF-GridNet 精确张量流 (堆叠 6 块, D=48)]
  X [B, 2M, T, F] ─► Conv2d(3x3)+gLN ─► Z [B, D, T, F]
  每块串联: ① 帧内全带 Unfold+BiLSTM(沿F) ─► ② 子带时序 BiLSTM(沿T)
            ─► ③ 压通道 E=4/8 展平 [B,T,E*F] + 4头 MHSA ─► [B,D,T,F]
  ─► Deconv2d(3x3) ─► S 路参考麦复谱 [B, 2S, T, F] ─► iSTFT
```

![图295：多通道 TF-GridNet 官方总架构原图](../figures/fig295_paper_mc_tfgridnet.png)

> **怎么读图 295**：多通道 TF-GridNet 在每个模块内依次串联帧内全频带 BiLSTM、子带时序 BiLSTM 与跨帧全局多头自注意力，实现高分辨率空时频联合复谱映射。原图来源：Wang et al., *IEEE/ACM TASLP* 2023, `arXiv:2211.12433`, Fig. 2，CC BY 4.0。

下表对比四类纯频域空谱滤波架构的核心拓扑差异、因果流式可行性与资源开销：

| 架构 | 跨频建模（沿 $F$） | 跨时建模（沿 $T$） | 因果流式改造成本 | 代表参数 / 算力 |
|---|---|---|---|---|
| **FT-JNF** | 第 1 层双向 F-LSTM | 第 2 层单向/双向 T-LSTM | 极低：第 2 层改单向即严格因果 | `1.2M–1.4M`（状态缓存 `257 KiB`） |
| **McNet** | S1/S4 沿 $F$ 递归 | S2/S3 沿 $T$ 单向递归 | 原生支持因果流式 | `1.9M` / `29.7 GFLOPs/s` |
| **NBSS / NBC2** | 无显式跨频层（靠全带 PIT 对齐） | 共享窄带 Conformer 跨 $T$ | 需改因果卷积与因果注意力 | 中等（Conformer 块数可调） |
| **MC TF-GridNet** | 帧内 Unfold + BiLSTM | 子带 BiLSTM + 全句跨帧 MHSA | 较高：须双改单向并限滑窗注意力 | `8M–14.7M` / `462 G MACs`(4s) |

![图296：两阶段 TF-GridNet + MFWF 神经物理混合框架与单麦原版对照原图](../figures/fig296_paper_twostage_tfgridnet.png)

> **怎么读图 296**：(a) 两阶段框架在 DNN1 初分离与 DNN2 精修之间插入物理多帧维纳滤波 MFWF，兼顾物理空间抑噪与神经谱修复；(b) 对照单级基础 TF-GridNet 复谱映射骨干。原图来源：Wang et al., `arXiv:2211.12433` 与 `arXiv:2209.03952`，CC BY 4.0。

##### 3D 空谱嵌入与泰勒展开解耦：EaBNet 与 TaylorBeamformer

若想兼具“神经网络的高维表征力”与“多通道空间滤波的结构归纳偏置”，**EaBNet** 与 **TaylorBeamformer** 走出两条极具启发性的结构化路线：

- **EaBNet**（Li 等，ICASSP 2022，`arXiv:2109.00265`）：摒弃显式估计二阶空间协方差矩阵，先用严格因果的 2D U-Net 编码器 + 18 层因果空洞 `S-TCN`（扩张率 $\{1,2,4,8,16,32\}\times 3$）提取高维 **3D 复数空谱嵌入张量** $\tilde{\mathbf E}\in\mathbb C^{F\times T\times 64}$，再由逐频共享的 2 层因果 LSTM 将嵌入直接映射为复数波束权重 $\tilde{\mathbf M}\in\mathbb C^{F\times T\times M}$ 并执行线性滤波求和。全模型严格帧因果（时间卷积核 $k_t=2$、零前瞻），仅 **`2.84M`** 参数（`7.42 GMACs/s`），在 Intel Core i5-4300 CPU 上实测 **`RTF = 0.59`**，2 层 BM-LSTM 状态缓存为 `257.0 KiB`；在 DNS 9 麦仿真上以幅值幂压缩（$\beta=0.5$）复谱损失训得 PESQ `2.90` / ESTOI `75.97%` / SDR `5.73 dB`（接 PostNet 达 `3.03 / 78.06% / 6.12 dB`）。
- **TaylorBeamformer（Li 等, Interspeech 2022, `arXiv:2203.07195`）**：受复变函数泰勒级数展开启发，把从含噪多麦频谱 $\mathbf X$ 到干净参考麦频谱 $S$ 的复杂非线性映射 $\mathcal F(\mathbf X)$ 显式拆解为 **0 阶空间线性波束滤波 + $Q$ 阶残差非线性精修**：

$$\hat S[k,\ell]=\underbrace{\vec w_0^H[k,\ell]\,\vec x[k,\ell]}_{\text{0 阶: 神经线性空域波束 (保真抽目标)}}
+\sum_{q=1}^{Q}\underbrace{\frac{1}{q!}\,\mathcal G_q\!\left(\hat S^{(q-1)}[k,\ell],\,\mathbf Z[k,\ell]\right)}_{\text{1-Q 阶: 残差非线性去噪与去混响精修}}.\tag{5-30}$$

```text
[EaBNet 严格因果 3D 嵌入张量流 (F=257)]
  X [B,2M,T,257] ─► 5层因果 2D-GLU ─► [B,64,T,4] ─► 展平 [B,256,T]
    ─► 3x6层因果 S-TCN ─► 5层 DeGLU 跳连 ─► 复嵌入 E [B,64,T,257]x2
    ─► [B*257,T,128] ─► 2层单向 LSTM(H=64) ─► 复权重 [B,257,T,M,2]
    ─► 线性求和 S_bf = sum(M* ⊙ X) ─► (可选 PostNet) ─► iSTFT

[TaylorBeamformer 零阶+高阶解耦张量流]
  X [B, 2M, T, F] ─► 共享因果编码器 Z [B, C, T, F']
    ├─► 0 阶分支: 预测复权重 w_0 [B,M,T,F] ─► S^(0) = w_0^H X
    └─► 1..Q 阶: 逐阶以 S^(q-1) 与 Z 预测高阶残差 dS^(q) 累加 ─► S_hat
```

TaylorBeamformer 的优势在于把“空间定向抑干扰”与“单通道谱精修”显式解耦，显著减轻单级全黑盒映射在低信噪比下的语音涂抹；二者共同边界是固定绑定训练阵列的麦数与几何排布，且在快速移动说话人下记忆追踪弱于下文 Mamba 流式架构。

![图270：FT-JNF/McNet、EaBNet 与 TaylorBeamformer 架构对比](../figures/fig270_ftjnf_eabnet_taylorbf_arch.png)

> **怎么读图 270**：横向并置三条代表路线——(a) FT-JNF 先频后时极简双层 LSTM 到 McNet 四线索级联，(b) EaBNet 用 3D 复数嵌入替代显式协方差矩阵，(c) TaylorBeamformer 拆分为 0 阶线性空滤与高阶泰勒残差精修。本图基于 Tesch & Gerkmann（2023）与 Li 等（2022，`arXiv:2203.07195`）独立重绘。

##### SpatialNet、严格因果流式 oSpatialNet 与 Mamba 空谱滤波（2024–2026 旗舰）

**SpatialNet（[Quan & Li, 2024](https://doi.org/10.1109/TASLP.2024.3357036)）**与严格因果流式版 **OnlineSpatialNet / `oSpatialNet`**（Quan & Li，*IEEE SPL* 2024，`arXiv:2403.07675`）已成为当前多麦语音增强、去混响与分离统一架构的标杆（章首 G04-BF 第 5 轨即为 WestlakeU `SpatialNet-small` 官方实跑输出）。其精髓在于将网络彻底解耦为 $L$ 层交替堆叠的**跨带块（Cross-Band Block）**与**窄带块（Narrow-Band Block）**：

```text
M 麦 STFT 实虚部 X: [B, F, T, 2M] (16kHz F=257)
  ▼  输入 1D Conv (沿 T, k=5, 流式左填充, 2M->H) ─► Z: [B, F, T, H]
     [small: L=8, H=96, C'=192, C''=8; large: L=12, H=192, C'=384]
  ▼  循环 L 层 [Cross-Band 跨带块 ─► Narrow-Band 窄带块]:
  ├──【Cross-Band (逐帧 [B*T, F, H] — 天然严格零前瞻因果)】
  │    ① F-Conv1d(k=3) + SiLU + 残差 (邻频 IPD 局部相位斜率)
  │    ② Full-Band Linear: H->C'' ─► F->F 全局对齐 ─► C''->H
  │    ③ F-Conv1d(k=3) + SiLU + 残差
  └──【Narrow-Band (逐频 [B*F, T, H] — 隐式空间协方差聚类)】
       ① 时间序列核 (四选一):
          • SpatialNet (离线): 全句 MHSA
          • oSpatialNet-MSA:   因果掩码 MHSA (O(T^2) 缓存随长膨胀)
          • oSpatialNet-Ret:   因果 Retention (固定遗忘 γ, O(1))
          • oSpatialNet-Mamba: 因果选择性 SSM (输入门控, O(1)/帧)
       ② T-ConvFFN: LN ─► Linear(H->C') ─► SiLU
                    ─► 深度时序 Conv1d(k=5, 左填充) ─► Linear(C'->H)
  ▼  输出 Linear(H->2*S_spk) ─► [B,F,T,2*S_spk] ─► iSTFT ─► [B,S,L]
```

**为何 `oSpatialNet-Mamba` 能同时驯服“静止说话人长程锁死”与“移动说话人瞬时跟踪”？** 因果掩码自注意（MSA）的 KV-Cache 随音频时长 $O(T)$ 膨胀，且容易被陈旧历史位置拖累；固定遗忘因子 Retention 无法区分说话人是否走动。选择性状态空间（Mamba）将离散状态转移矩阵 $\bar{\mathbf A}_t$ 与输入投影 $\bar{\mathbf B}_t$ 设为**当前帧输入 $\vec u_t$ 的函数**（通过步长参数 $\Delta_t=\operatorname{softplus}(\mathbf W_\Delta\vec u_t+\vec b_\Delta)$ 门控）：

$$\bar{\mathbf A}_t=\exp(\Delta_t\mathbf A),\qquad
\bar{\mathbf B}_t=(\Delta_t\mathbf A)^{-1}(\exp(\Delta_t\mathbf A)-\mathbf I)\Delta_t\mathbf B(\vec u_t),\qquad
\vec h_t=\bar{\mathbf A}_t\vec h_{t-1}+\bar{\mathbf B}_t\vec u_t,\qquad
\vec y_t=\mathbf C(\vec u_t)\vec h_t.\tag{5-31}$$

当说话人静止时，网络输出极小步长 $\Delta_t\to 0$，使 $\bar{\mathbf A}_t\to\mathbf I$，死死锁定长程累积的空间统计；一旦说话人转身或走动导致相位突变，网络瞬时放大 $\Delta_t$ 衰减过期旧状态 $\vec h_{t-1}$，秒级切入新方位！

**完整训练流程、损失函数与超参配置**：

- **数据与动态仿真混音**：在线动态采样干声（WSJ0 / LibriSpeech / AISHELL）与多房间 RIR（`gpuRIR` 图像法 + 实测 RIR 混合，覆盖多档 $T_{60}\in[0.1,1.0]\ \mathrm{s}$、随机信噪比与连续移动轨迹）叠加扩散/定向噪声；在 **RealMAN** 真实 32 麦数据上直接用实录混合与近讲参考训练以消除 Sim-to-Real 鸿沟。
- **两阶段长流训练（ST+LF）**：`oSpatialNet` 独创 **Short-signal Training + Long-signal Fine-tuning**——先在 `4 s` 短句高并发批上快速收敛空谱表征，再切换至长流移动音频微调解锁分钟级外推能力。
- **损失与优化器**：离线 SpatialNet 采用**负平均 SI-SDR**（多说话人配 uPIT）或与复数谱 L1/幅值压缩损失联合，Adam 优化器，初始 `lr = 1e-3`、每轮按 $0.99^{\text{epoch}}$ 指数衰减；流式 `oSpatialNet` 采用**负 SNR 损失**以维持尺度稳定，其中 `MSA/Ret` 用 Adam，**`oSpatialNet-Mamba` 用 AdamW（`weight_decay = 0.001`）**。

**严格因果流式 `oSpatialNet` 逐帧状态缓存预算与实测源码陷阱**：

- **算法总延迟**：跨带块逐帧独立（0 前瞻），全部时序卷积严格左填充（0 前瞻），因果 Mamba 仅看历史与当前帧（0 前瞻），故总算法延迟等于 STFT 窗长 **`32 ms`**（16 kHz / 512 点窗 / 256 点 `16 ms` 帧移）。
- **常数 $O(1)$ 显式状态缓存账本（FP32 按 4 B 核算，与流时长无关）**：以 `oSpatialNet-Mamba`（$L=8, F=257, H=96, C'=192$，Mamba 扩展维 $E_d=2H=192$、状态维 $d_{\mathrm{state}}=16$、局部卷积核 $d_{\mathrm{conv}}=4$）为例，逐层需跨帧透传三组张量：
  1. 窄带 Mamba 状态 `ssm_state: [F, E_d, d_state]` —— 单层 `257×192×16×4 B = 3.01 MiB`（8 层共 `24.1 MiB`，FP16 减半至 `12.0 MiB`）；
  2. Mamba 短因果卷积缓冲 `conv_state: [F, E_d, 3]` —— 8 层共 `4.52 MiB`（FP16 `2.26 MiB`）；
  3. `T-ConvFFN` 左填充 4 帧缓冲 `tconv_buf: [F, C', 4]` —— 8 层共 `6.02 MiB`（FP16 `3.01 MiB`），外加输入 `k=5` 卷积缓冲 `0.09 MiB`。
- **关键工程排雷**：实查西湖大学上游仓库源码 `OnlineSpatialNet.py` 可见，其虽带因果前缀单测，但**顶层 `forward()` 向各子层默认传入 `state=None`，未在顶层暴露跨调用流式缓存接口**；工程导出 ONNX/TensorRT 部署时，必须手动将上述 3 组状态张量抽离为显式输入/输出端口并做跨块数值一致性验收。下方给出逐帧单步流式推理的标准显式状态接口模板：

```python
def ospatialnet_mamba_stream_step(x_frame, states, model):
    """
    严格因果逐帧流式步进（B=1, T=1, 零前瞻, 总算法延迟=32 ms STFT 窗长）
    x_frame: [1, F, 1, 2M] 当前帧 M 麦 STFT 实虚部
    states:  dict 显式透传 {'in_buf', 'ssm_states'[L], 'conv_states'[L], 'tconv_bufs'[L]}
    """
    # 1. 输入因果左填充 Conv1d (k=5): 拼接过去 4 帧缓冲后卷成单帧
    x_win = concat([states["in_buf"], x_frame], dim=2)    # [1, F, 5, 2M]
    states["in_buf"] = x_win[:, :, 1:, :]                 # 滚动更新输入缓存
    z = model.in_conv(x_win)                              # [1, F, 1, H]

    # 2. L 层交替 [Cross-Band(零跨帧状态) -> Narrow-Band Mamba + T-ConvFFN]
    for l in range(model.num_layers):
        # 2a. Cross-Band 跨带块仅在当前单帧 F 维交互，无需跨帧缓存
        z = model.cross_band[l](z)                        # [1, F, 1, H]
        # 2b. Narrow-Band Mamba 逐频单步更新 O(1) 选择性状态与短卷积缓存
        z_nb, states["ssm_states"][l], states["conv_states"][l] = (
            model.nb_mamba[l].step(z, states["ssm_states"][l], states["conv_states"][l])
        )
        z = z + z_nb
        # 2c. T-ConvFFN 深度时序左填充卷积 (k=5) 滚动更新 4 帧缓存
        h = silu(model.ffn_in[l](layer_norm(z)))          # [1, F, 1, C']
        h_win = concat([states["tconv_bufs"][l], h], dim=2)
        states["tconv_bufs"][l] = h_win[:, :, 1:, :]
        z = z + model.ffn_out[l](model.ffn_dwconv[l](h_win))

    # 3. 线性投影输出当前帧目标复谱 [1, F, 1, 2*S_spk] -> WOLA iSTFT 合成
    return model.out_linear(z), states
```

下表汇总流式 `oSpatialNet` 三种窄带时间核与经典 EaBNet 的逐帧状态特性与动态场景权衡：

| 流式模型 | 窄带时间核 | 缓存随流时长增长 | 移动说话人适应机理 | 静态 / 移动 SDR |
|---|---|---|---|---:|
| **EaBNet** | 因果 S-TCN + 单向 LSTM | $O(1)$ 常数 | 固定递归门控，长程抗漂移较弱 | `8.9 / 7.2 dB` |
| **oSpatialNet-MSA** | 因果掩码多头自注意 | $O(T)$ KV 膨胀 | 需截断滑窗防旧方位历史拖累 | `14.5 / 10.8 dB` |
| **oSpatialNet-Ret** | 因果多头 Retention | $O(1)$ 常数 | 固定指数衰减 $\gamma$，动静权衡受限 | 居中（略逊 Mamba） |
| **oSpatialNet-Mamba** | 因果选择性状态空间 | **$O(1)$ 常数** | **输入依赖 $\Delta_t$ 动态锁静、瞬忘旧位** | **`15.2 / 12.2 dB`** |

![图271：SpatialNet 与因果 oSpatialNet-Mamba 跨带/窄带交替架构及 32 ms 缓存清单](../figures/fig271_spatialnet_ospatialnet_mamba_arch.png)

> **怎么读图 271**：(a)–(c) 拆解主干流水线、逐帧零前瞻的 Cross-Band 跨带块，以及采用选择性 SSM 的因果 Narrow-Band 窄带块与 `32 ms` 定长 $O(1)$ 状态缓存清单。本图基于 Quan & Li（2024）独立重绘。
- **同族 Mamba 三强补充（2024–2025）**：**DeFT-Mamba**（KAIST, `arXiv:2409.12413`）将门控局部卷积与位置混合 Mamba 结合，4 s 音频仅 **`4.2M / 58.2 G MACs`**（对比同口径 TF-GridNet 的 `462 G MACs` 暴降近 8 倍）；**MCMamba**（`arXiv:2409.10376`）将 McNet 四级全换为 Mamba；**MC-SEMamba-6**（`arXiv:2409.17898`）在单麦 SEMamba 首层极简扩展 6 通道，仅 **`2.3M`** 参数即创 CHiME-3 新高。

![图297：DeFT-Mamba 三维全空时频建模官方原图](../figures/fig297_paper_deft_mamba.png)

> **怎么读图 297**：DeFT-Mamba 将门控卷积块 GCB、Flash Attention 多头自注意力与双向 Mamba2-FFN 在频率与时间轴交替组合，以大幅降低的计算开销完成多通道分离与分类。原图来源：Lee et al., `arXiv:2409.12413`, Fig. 1，CC BY 4.0。

**多麦主流基准权威实测总榜单（CHiME-3/4 · SMS-WSJ · RealMAN）**：

| 评测基准与条件 | 模型架构 | 因果/流式 | 参数 / 算力 | 关键客观与识别实测指标 |
|---|---|---|---|---|
| **CHiME-3 6 麦**（参考 Ch5，未处理 SDR `7.5 dB` / WB-PESQ `1.27`） | FT-JNF | 双向/可因果 | `1.2M–1.4M` | NB-PESQ `2.80` / WB-PESQ `2.23` / STOI `95.4%` / SDR `16.9 dB` |
| CHiME-3 6 麦 | McNet（因果） | 严格因果 | `1.9M` / `29.7 GFLOPs/s` | NB-PESQ `3.29` / WB-PESQ `2.67` / STOI `97.2%` / SDR `19.0 dB` |
| CHiME-3 6 麦 | MCMamba（因果 / 非因果） | 因果 / 离线 | — | 因果 SDR **`19.8 dB`** / WB-PESQ `2.89`；离线 SDR **`20.8 dB`** / `2.98` |
| CHiME-3 6 麦 | **MC-SEMamba-6** | 非因果 | **`2.3M`** | NB-PESQ `3.50` / WB-PESQ **`3.07`** / STOI **`98.5%`** / SDR **`21.9 dB`** |
| **CHiME-4 6 麦实录**（`et05_real`） | 掩码 MVDR + WavLM ASR | 离线块级 | 混合波束 | 端到端识别 **WER `1.77%`**（线性无失真保底） |
| CHiME-4 6 麦实录（`et05_real`） | MC TF-GridNet 联合 ASR | 离线 | `8M–14.7M` | 端到端识别 **WER `2.00%`** |
| **SMS-WSJ 6 麦圆阵**（双人分离+去混响） | MC TF-GridNet（单阶 / 两阶+波束） | 离线 | `14.7M` / `462 G MACs`(4s) | SI-SDR `19.9` → **`22.8 dB`** / PESQ `3.89–4.08` / WER `6.76%` |
| SMS-WSJ 6 麦圆阵 | **SpatialNet-large** | 离线 | `6.5M–7.3M` / `71.8 G MACs`(4s) | SI-SDR **`25.1 dB`** / SDR **`27.1 dB`** / NB-PESQ **`4.17`** / WER **`6.70%`** |
| **静态 / 移动双工况**（`oSpatialNet` Table I） | EaBNet | 严格因果 | `2.4M–2.84M` / `4.4–7.4G/s` | 静态 SDR `8.9 dB` / 移动 SDR `7.2 dB`（i5 CPU 实测 `RTF=0.59`） |
| 静态 / 移动双工况 | **`oSpatialNet-Mamba`** | **严格因果 32ms** | **`1.4M` / `18.4 GFLOPs/s`** | 静态 SDR **`15.2 dB`** (ESTOI `0.880`) / 移动 SDR **`12.2 dB`** (ESTOI `0.836`) |
| **RealMAN 32 麦实录**（`arXiv:2406.19959`，未处理中文 CER `19.9%`） | SpatialNet（纯仿真训练） | 离线 | `1.6M–6.5M` | **Sim-to-Real 反噬**：SI-SDR `-2.6 dB`、CER 反恶化至 **`26.5%`** |
| RealMAN 32 麦实录 | **SpatialNet（RealMAN 实录训练）** | 离线 | `1.6M–6.5M` | SI-SDR **`+6.1 dB`**、DNSMOS-OVR **`2.62`**、CER 降至 **`16.0%`** |

> **核心工程警钟（Sim-to-Real 鸿沟）**：RealMAN 实测表最值得工程师铭记——纯用理想鞋盒仿真训练的全神经空谱滤波在真实物理阵列上会因微米级阵位偏差、器件相幅不一致与真实散射场而发生严重负优化（CER 从 `19.9%` 倒退至 `26.5%`）；要么引入真实物理录音数据微调（将 CER 拉低至 `16.0%`），要么采用“神经掩码 + 物理线性 MVDR”混合架构守住零负优化底线。

##### 2025–2026 前沿趋势：阵列几何自适应与多麦语音大模型前端衔接

传统全神经模型（EaBNet / FT-JNF / SpatialNet）最大的工程软肋是**首层通道维 $2M$ 写死特定阵列几何**——换一款麦克风间距或减掉一只麦，整个大模型就得重训。2025–2026 年学术与工业界围绕**几何自适应**与**原生语音大模型前端**形成五条标志性路线：

1. **球谐统一域自适应（AmbiDrop，Tatarjitzky & Rafaely, `arXiv:2509.14855`）**：先用 Ambisonics 信号匹配（ASM）线性投影将任意 $M$ 麦信号统一映射至固定 $(N+1)^2$ 维球谐域，训练期施加通道级 Dropout 模拟不同物理阵列的编码截断误差，使标准 FT-JNF 零真实数据重训即可跨硬件泛化到未见 AR 眼镜阵列。
2. **显式 3D 坐标动态卷积（Geo-DConv + TACT，Liu 等, Interspeech 2026, `arXiv:2607.18658`）**：将任意阵列的 3D 麦位坐标 $\mathbf P\in\mathbb R^{M\times 3}$ 送入拓扑感知坐标 Transformer（TACT），动态生成适配该几何的卷积核 $W_{\mathrm{dyn}}(\mathbf P)$ 投影至统一隐维再接 SpatialNet 主干；静止阵列只需在设备上电初始化运行一次 TACT，在线推理零额外算力开销。
3. **虚拟麦克风空间上采样（Spatial-Magnifier，Meta & KAIST, `arXiv:2605.04749`）**：面向少麦穿戴设备，在 STFT 域用对抗生成器与空间音频表征学习合成高保真虚拟麦克风信号，软件拓宽等效孔径（但须警惕生成幻觉对高保真 ASR 的潜在风险）。
4. **可变输入通道 + 可变输出说话人**：**FlexIO**（Masuyama 等，MERL，ICASSP 2026，`arXiv:2510.21485`）与同期 **UniArray**（`arXiv:2503.05110`）结合阵列无关跨通道通信层与 Prompt 路由，一套权重同时兼容 $1$～$5+$ 麦动态输入与 $1$～$3+$ 人目标输出。

```text
[2025-2026 三条阵列几何自适应主干张量流对比]
A. AmbiDrop:
   X [B,M,F,T] ─► ASM 投影 ─► 球谐 [B,(N+1)^2,F,T] ─► Drop ─► FT-JNF

B. Geo-DConv + TACT:
   坐标 P [M,3] ─► TACT(仅上电算一次) ─► 动态核 W_dyn(P)
   X [B,F,T,2M] ─► Geo-DConv(X; W_dyn) ─► [B,F,T,H] ─► SpatialNet

C. Spatial-Magnifier:
   少麦 X [B,M_s,F,T] ─► STFT GAN + SARL ─► 虚拟麦 [B,M_s+M_v,F,T]
```

| 几何自适应路线 | 是否需 3D 麦位坐标 | 在线额外开销 | 跨硬件迁移优势 | 核心失效边界 |
|---|---|---|---|---|
| **TAC / VarArray** | 否（盲 Ad-hoc） | 极低 | 任意通道数与排列双不变 | 坏麦均值稀释、缺显式几何先验 |
| **AmbiDrop** | 是（算 ASM 矩阵） | 一次小矩阵乘 | 零真实数据重训泛化 AR 眼镜 | 高频受球谐阶数 $N$ 空间混叠截断 |
| **Geo-DConv + TACT** | 是（3D 坐标输入） | **静止阵在线零开销** | 保留 SpatialNet 高上限 | 强依赖精确标定坐标，未知拓扑失效 |
| **Spatial-Magnifier** | 视训练配置 | 中高（生成器） | 软件扩充少麦穿戴虚拟孔径 | GAN 生成幻觉对高保真 ASR 存风险 |
| **FlexIO / UniArray** | 否（跨通道通信） | 中等 | 麦数与目标人数双向动态可变 | 异步跨设备仍须前置 SRO/STO 同步 |

![图298：AmbiDrop 几何无关多麦泛化官方原图](../figures/fig298_paper_ambidrop.png)

> **怎么读图 298**：(a) 展示训练期球谐通道随机丢弃与推理期任意阵列 ASM 编码的统一接口；(b) 对照 6 种训练阵型与 6 种未见测试阵型，验证跨硬件零重训泛化能力。原图来源：Tatarjitzky & Rafaely（2025）, `arXiv:2509.14855`, Figs. 1–3，CC BY 4.0。

5. **多麦波束与全双工语音大模型（Speech LLM）前端衔接**：新一代原生多模态语音大模型直接消费离散音频词元（Audio Codec Tokens）或端到端语音编码特征。实践表明，激进的单通道或纯黑盒全神经降噪极易破坏高频清辅音相位与细微韵律，引发 Codec 词元失真与 ASR 错词。2026 工业前沿普遍转向三项准则：① **低延迟线性保真优先**（`≤ 32 ms` 因果掩码/可微 WNG-MVDR 或实录对齐的 `oSpatialNet-Mamba`）；② **观测加回（Observation Adding）**——在增强波形中按比例混回 `-15`～`-20 dB` 原始对齐语音，填平过抑制黑洞并保护语音大模型词元分布；③ **与回声消除、打断检测联调**（详接[第 6 章](06_aec.md)与[第 15 章](15_target-extraction-diarization.md)）。

<a name="sec-5-9-2"></a>

#### 5.9.2 可执行基线与上线检查

本书第 5 章纯 NumPy 教学基线实现了 DSB、弥散相干阵、相对加载 MVDR / 超指向、LCMV、GSC 与 Wiener 后滤，全线统一 $y=\vec w^H\vec x$ 与 `(通道, 频点, 帧)` 轴序（对接第 8 章 `(频点, 通道, 帧)` 须先转置前两轴），内部全部用线性方程组求解并拦截奇异或非厄米输入。

无论是经典解析波束还是现代流式神经空间滤波，上线状态机均须通过七项门禁核查：

1. **空掩码与病态回退**：持续监控协方差条件数与 $\mathrm{WNG}_{\mathrm{dB}}$，空掩码或双讲突变时无咔嗒声回退至上一组有效权重或 DSB；
2. **开源接口口径核对**：核验第三方 BAN 是否漏掉 $1/\sqrt M$ 缩放、SDW-MWF 是否写死秩一迹公式（强混响满秩须解全矩阵式 5-13）；
3. **区分增强波形与成像热力图**：Acoular 等声学成像库（第 12 章）输出的是空间声功率图而非可播放语音；
4. **全静音与零除保护**：输入全零波形通过掩码波束或全神经模型时，输出必须严格有限（零 `NaN/Inf`）；
5. **未来帧因果扰动单测**：随机修改第 $t+1$ 帧及之后的输入样本，因果流式模型在第 $t$ 帧的输出差分须低于 $10^{-6}$；
6. **跨块状态续算等价性**：逐帧/逐块透传显式状态（`ssm_state` / `conv_state` / `R_nn`）的流式输出，须与整句因果前向在数值精度内一致；
7. **Sim-to-Real 与后端 ASR 联验**：不可仅凭仿真 SI-SDR 或 DNSMOS 放行上线，必须在真实物理录音上同步验证目标保真度与下游 ASR WER。

![图231：可微物理 WNG-MVDR 与端到端因果神经空滤双路线训练与推理流程](../figures/fig231_diff_mvdr_and_neural_spatial_flow.png)

> **怎么读图 231**：同一多麦动态 RIR 与实录数据入口分流两条现代路线——路线 A 在 `Complex64` 精度区运行可微 WNG-MVDR 与 Wirtinger 伴随反传，主打线性保真与低 WER；路线 B 以 `oSpatialNet-Mamba` 显式透传 `32 ms` 定长 $O(1)$ 状态缓存，主打强抑噪与移动追踪。

<a name="sec-5-10"></a>

### 5.10 波束形成算法总对比

下表把全章经典物理波束、可微混合波束与全神经空谱滤波按优化准则、所需先验、保真与延迟及典型失效模式统一对照：

| 方法 | 优化准则 / 核心机理 | 所需先验 / 统计 | 目标保真与算法延迟 | 主要失效模式 |
|---|---|---|---|---|
| **DSB** | 对齐后等权平均 | 导向矢量 | 零收敛延迟，WNG 达上限 $M$ | 低频主瓣胖、无零陷、相干噪收益有限 |
| **MVDR / WNG-MVDR** | $\vec w^H\vec a=1$ 下最小残噪 + 特征域二分加载 | 纯噪 $\mathbf R_{nn}$、导向或 RTF | 完整保参考相位；需协方差平滑 | 目标泄漏自消（MPDR）、低频 WNG 换零陷 |
| **超指向 / DMA** | 弥散场最大化 DI | 几何、$\mathbf\Gamma$ 或延迟比 | 离线预计算 / 亚毫秒低延迟 | 低频 WNG 悬崖、硅麦 $1/f^3$ 与垫圈漏气 |
| **LCMV（含导数/双耳）** | 多线性约束最小残噪 | $\mathbf R_{nn}$、$\mathbf C,\vec f$ | 可控多零陷、平顶与双耳线索 | 约束耗尽自由度、质心原点误设 |
| **GSC / ABM / Frost** | 零空间无约束自适应 / 投影 LMS | $\vec w_q$、阻塞阵 $\mathbf B$ | 时域低延迟，稳态等价 LCMV | 目标泄漏进下支路自消、未冻结发散 |
| **SDW-MWF / R1-MWF** | 最小化 $J_s+\mu J_n$ + GEVD 降秩 | $\mathbf R_{ss},\mathbf R_{nn}$、参考麦 | $\mu$ 连续折中，无额外相偏 | 统计失配、强混响秩一截断损早反射 |
| **盲 MCRA-SPP MVDR** | 滑窗最小值追踪 SPP + 盲 GEVD-RTF | 零 Oracle、仅多麦观测 | 低延迟流式，实时在线更新 | 长时非平稳干扰人声致滑窗底噪抬升 |
| **可微掩码 MVDR（含 Deng26）** | DNN 估掩码/WNG 阈 + 可微解析解 | 训练数据 + 多麦谱 | CW/Souden 完整保相，ASR 低畸变 | 奇异梯度爆炸、分布式逐通道掩码扭曲 RTF |
| **ADL-MVDR / GRNN-BF** | 循环网替代 $\mathbf R_{nn}^{-1}$ 与 PEV | 训练数据 + 固定 $M$ | 因果 `32 ms`，保留线性求和 | $2M^2$ 维膨胀、失硬性无失真界 |
| **FaSNet-TAC** | 极短时域滤-合 + TAC 置换等变 | 训练数据，**任意 $M$ 与麦序** | 极低因果延迟 **`2`～`8 ms`** | 均值聚合易被坏麦稀释、强混响上限偏低 |
| **FT-JNF / McNet / TF-GridNet** | 频域全带-窄带/子带联合复谱映射 | 训练数据 + 固定阵列 | 因果 `32 ms`（FT-JNF/McNet）至离线 | 固定通道绑定、TF-GridNet 算力沉重 |
| **EaBNet / TaylorBeamformer** | 3D 复嵌入权重 / 0 阶线性 + 高阶残差 | 训练数据 + 固定阵列 | 因果 `32 ms`，EaBNet 实测 CPU 可实时 | 固定阵列绑定、移动源追踪弱于 Mamba |
| **SpatialNet / oSpatialNet-Mamba** | Cross-Band + Narrow-Band 交替 / 选择性 SSM | 实录+仿真数据 | 因果 **`32 ms` 零前瞻**，$O(1)$ 状态缓存 | 纯仿真训易遇 Sim-to-Real 反噬、需抽离缓存 |
| **AmbiDrop / Geo-DConv / FlexIO** | 球谐统一 / 3D 坐标动态核 / 可变 I/O | 阵元坐标或球谐投影 | 跨硬件与可变麦数泛化 | 高频球谐截断或依赖精确 3D 标定坐标 |

以参考麦 $\vec e_r$ 为基准，定义线性波束的**噪声降低量**：

$$\mathrm{NR}_{\mathrm{ref}}=10\log_{10}\frac{\vec e_r^H\mathbf R_{nn}\vec e_r}{\vec w^H\mathbf R_{nn}\vec w}.\tag{5-32}$$

汇报 $\mathrm{NR}_{\mathrm{ref}}$ 时务必同时汇报真实目标增益与输出 SINR，防止靠整体缩权重虚抬降噪分贝。

#### 同输入算例：零陷、WNG 与目标损伤

在四麦 ULA（$x=[0,4,8,12]\ \mathrm{cm}$、$f=2\ \mathrm{kHz}$）上，名义指向 $0^\circ$、**真实目标偏至 $10^\circ$**（功率 $1$）、干扰在 $40^\circ$（功率 $10$）、单麦白噪 $1$（单麦输入 SINR 为 $-10.41\ \mathrm{dB}$）。四法共用精确 $\mathbf R_{in}=10\vec a_{40}\vec a_{40}^H+\mathbf I_4$ 并按式(5-33)统一评分：

$$P_s=|\vec w^H\vec a_{10}|^2,\qquad
P_{in}=10|\vec w^H\vec a_{40}|^2+\|\vec w\|_2^2,\qquad
\mathrm{SINR}_{\mathrm{out}}=10\log_{10}(P_s/P_{in}).\tag{5-33}$$

| 方法 | $10^\circ$ 真实目标增益 | $40^\circ$ 干扰响应幅度 | 名义 WNG | 输出 SINR |
|---|---:|---:|---:|---:|
| DSB | $-0.35\ \mathrm{dB}$ | $0.524$ | $+6.02\ \mathrm{dB}$ | $-5.12\ \mathrm{dB}$ |
| MVDR | $-1.90\ \mathrm{dB}$ | $0.018$ | $+4.70\ \mathrm{dB}$ | **$+2.76\ \mathrm{dB}$** |
| 加载 MVDR（$\alpha_{\mathrm{dl}}=1$） | $-1.46\ \mathrm{dB}$ | $0.153$ | $+5.27\ \mathrm{dB}$ | $+1.28\ \mathrm{dB}$ |
| LCMV（$40^\circ$ 硬零陷） | $-1.96\ \mathrm{dB}$ | $0$ | $+4.63\ \mathrm{dB}$ | $+2.66\ \mathrm{dB}$ |

四行数字浓缩了经典波束的权衡：MVDR 将 SINR 提升超 $13\ \mathrm{dB}$，但陡峭主瓣令 $10^\circ$ 失配目标衰减 $1.90\ \mathrm{dB}$；LCMV 硬置零多耗白噪余量，SINR 反略逊 MVDR；对角加载换回更高 WNG 与更轻目标损伤，代价是零陷变浅。

<a name="sec-5-10-1"></a>

#### 5.10.1 延伸阅读：Kumatani 等的远场语音阵列处理综述

推荐精读 Kumatani、McDonough 与 Raj 的经典综述（*IEEE SPM*, 2012, [DOI](https://doi.org/10.1109/MSP.2012.2205285)）。该文在 $T_{60}\approx 525\ \mathrm{ms}$ 房间重放 TIMIT 的实测有力印证了前文规律：直径仅 $8.4\ \mathrm{cm}$ 的 32 麦刚性球阵在 $28^\circ$ 与 $68^\circ$ 的词错率（WER）稳守 $10.2\%$ 与 $9.7\%$；而 $1.26\ \mathrm{m}$ 长的 64 麦线阵在 $28^\circ$ 虽达 $9.3\%$，一到近端射 $68^\circ$ 就因投影孔径缩水退化至 $12.8\%$。同时牢记，前端 SNR 提高并不自动等价于后端识别率改善，前后端须联合验收。

> **本章小结与跨章接力棒**：DSB 守住白噪上限 $M$；MVDR 借 $\mathbf R_{nn}^{-1}$ 白化干扰挖深零陷，并靠特征域 $O(M)$ 二分 WNG 对角加载挡住含目标 MPDR 失配自消；超指向与 DMA 是弥散噪特例，需严守 WNG 与气密配对底线；LCMV、SDW-MWF、Frost 与 GSC 分别解决多约束、失真折中与在线无约束自适应；盲 MCRA-SPP 搭起通向可微混合波束与全神经空谱滤波的桥梁，从 Souden/WNG-MVDR、ADL-MVDR、FaSNet-TAC、FT-JNF/McNet/TF-GridNet、EaBNet/TaylorBeamformer 到 `oSpatialNet-Mamba` 与几何自适应前沿，构成现代多麦语音增强的完整武器库。下一章[第 6 章（声学回声消除）](06_aec.md)将直面最棘手的强近端干扰——设备自身扬声器的回声（AEC）。

<a name="sec-5-11"></a>

### 5.11 本章练习

本节汇集全章 20 道可复算练习（`E05-01`～`E05-20`），各题保持原有编号与锚点不变。对应复算入口分为五组：`E05-01`～`E05-02` 见[空间约束练习集](../codes/chapters/ch00/cross_chapter/exercises_spatial.py)，`E05-03` 见[空间精度练习集](../codes/chapters/ch00/cross_chapter/spatial_precision_exercises.py)，`E05-04` 见[空间模型练习集](../codes/chapters/ch00/cross_chapter/spatial_model_exercises.py)，`E05-05`～`E05-17` 统一见[第 5 章实验总入口](../codes/chapters/ch05/chapter05_experiments.py)，`E05-18`～`E05-20` 见[双耳波束示例](../codes/chapters/ch05/examples/binaural_beamforming_demo.py)（完整命令行见[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)）。

下表按学习进阶将全部 20 题分为三级，初学可先完成基础巩固与核心推导两级，再按专题选做星标进阶题：

| 层级 | 建议题号 | 核心主题与对应小节 |
|---|---|---|
| **基础巩固** | [E05-01](#e05-01)～[E05-04](#e05-04)、[E05-16](#e05-16) | 复约束共轭（§5.5）、MVDR 零点漂移与 WNG 误差界（§5.3）、最小对角加载（§5.3）、一阶 DMA 低频 WNG 与垫圈漏气（§5.4.1） |
| **核心推导** | [E05-05](#e05-05)～[E05-08](#e05-08)、[E05-10](#e05-10)、[E05-11](#e05-11)、[E05-15](#e05-15) | GSC 零空间等价与冻结（§5.6）、Frost 投影（§5.5.2）、后置滤波（§5.7）、MPDR 自消（§5.3）、GEV/Souden/MWF 统一与跨频相位畸变（§5.9） |
| **★ 进阶与跨章延伸** | [E05-09](#e05-09)、[E05-12](#e05-12)～[E05-14](#e05-14)、[E05-17](#e05-17)～[E05-20](#e05-20) | 一阶球谐四面体采样（§5.8）、掩码非负性与秩跳变（§5.9）、SOCP 范数球最坏约束（§5.3.1）、导数约束双音 MSE（§5.5）、平面阵克罗内克分解（§5.5）、双耳 BMVDR/BLCMV 线索（§5.5） |

> **跨章联动练习**：本章推导与以下三道前章练习互为印证，建议对照完成——
>
> - [第 1 章 E01-11](01_problem-definition.md#e01-11)：MEMS 与 ECM 麦克风的 $1/f^3$ 差分底噪预算反转（衔接 §5.4.1）；
> - [第 2 章 E02-19](02_basics-signal-model.md#e02-19)：3D 球面与 2D 柱面弥散相干失配对超指向权重的影响（衔接 §5.1、§5.4）；
> - [第 3 章 E03-17](03_array-geometry.md#e03-17)：刚性球体散射在低频带来的 $1.5\times$ 等效孔径增益（衔接 §5.8）。

<a id="e05-01"></a>

#### E05-01：复数约束为何要先取共轭？

取 $\mathbf R_{nn}=\mathbf I_2$、约束矩阵 $\mathbf C=\mathbf I_2$，希望波束对两列基向量的实际输出复响应 $\vec w^H\mathbf C$ 恰好等于 $[1,\ +\mathrm{j}]$。分别计算将 $[1,\ +\mathrm{j}]^\top$ 原样作为 $\vec f$ 传入式(5-11)与先取共轭 $[1,\ -\mathrm{j}]^\top$ 传入时的权重及实际输出响应。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-01">
<summary>查看思路提示与独立解答（卷三 · E05-01）</summary>

- **思考切入点**：将 $\mathbf R_{nn}=\mathbf I_2$、$\mathbf C=\mathbf I_2$ 代入式(5-11)先化简出 $\vec w=\vec f$，再按波束输出定义 $y=\vec w^H\vec x$ 分别计算 $\vec w^H\mathbf C$ 在传入 $[1,+\mathrm{j}]^\top$ 与其共轭 $[1,-\mathrm{j}]^\top$ 时的虚部符号。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-01](../solutions/exercises/ch05.md#e05-01)
</details>

<a id="e05-02"></a>

#### E05-02：干扰方向的抑制为何不等于精确零陷？

沿用算例 5-1 半波长双麦：目标 $0^\circ$ 导向为 $\vec a_0=[1,1]^\top$，干扰 $30^\circ$ 导向为 $\vec a_i=[1,+\mathrm{j}]^\top$，单麦白噪方差为 $1$。设线性干噪比 $\beta>0$，即 $\mathbf R_{nn}=\beta\vec a_i\vec a_i^H+\mathbf I_2$，推导一般 $\beta$ 下的 MVDR 权重、$30^\circ$ 干扰复响应及 $[-90^\circ,90^\circ]$ 内精确零点随 $\beta=1,10,100$ 的漂移轨迹。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-02">
<summary>查看思路提示与独立解答（卷三 · E05-02）</summary>

- **思考切入点**：对 $2\times 2$ 矩阵 $\mathbf R_{nn}=\beta\vec a_i\vec a_i^H+\mathbf I_2$ 直接求逆代入式(5-7)得出 $\vec w(\beta)$，再分别代入 $30^\circ$ 干扰矢量 $\vec a_i$ 与令 $w_1^*+w_2^*e^{\mathrm{j}\pi\sin\theta}=0$ 解出真实零点随 $\beta$ 的移动。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-02](../solutions/exercises/ch05.md#e05-02)
</details>

<a id="e05-03"></a>

#### E05-03：白噪声增益如何限制最坏导向误差？

双麦名义导向 $\vec a_0=[1,1]^\top$，对比等权平均 $\vec w_A=[0.5,0.5]^\top$ 与差分权重 $\vec w_B=[2,-1]^\top$。若真实导向满足 $\|\vec a_{\mathrm{true}}-\vec a_0\|_2\le\varepsilon_a=0.02$，推导复响应偏差 $|\vec w^H\vec a_{\mathrm{true}}-1|$ 的精确上界，并构造达到上界的最坏扰动向量。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-03">
<summary>查看思路提示与独立解答（卷三 · E05-03）</summary>

- **思考切入点**：把导向误差写为 $\vec e=\vec a_{\mathrm{true}}-\vec a_0$，利用无失真条件 $\vec w^H\vec a_0=1$ 将响应偏差化为 $|\vec w^H\vec e|$，再对 $\vec w$ 与 $\vec e$ 应用柯西—施瓦茨不等式并由取等条件构造反共线最坏扰动。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-03](../solutions/exercises/ch05.md#e05-03)
</details>

<a id="e05-04"></a>

#### E05-04：给定白噪声增益要求，加载量至少应取多少？

双麦名义目标 $\vec a=[1,1]^\top$、干扰 $\vec b=[1,+\mathrm{j}]^\top$，未加载协方差 $\mathbf R_{nn}=\mathbf I_2+10\vec b\vec b^H=\begin{bmatrix}11&-10\mathrm{j}\\+10\mathrm{j}&11\end{bmatrix}$，施加绝对加载 $\mathbf R_\varepsilon=\mathbf R_{nn}+\varepsilon\mathbf I_2$（$\varepsilon\ge 0$）。

若硬件规格要求线性白噪声增益 $G_{\mathrm{WNG}}\ge 1.6$（$2.0412\ \mathrm{dB}$），解析求出最小绝对加载量 $\varepsilon^\star$、对应式(5-8)的相对加载系数 $\alpha_{\mathrm{dl}}^\star$，以及在未加载原始协方差下的干扰代价。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-04">
<summary>查看思路提示与独立解答（卷三 · E05-04）</summary>

- **思考切入点**：记 $h=11+\varepsilon$ 将 $\mathbf R_\varepsilon$ 写成含单参数的 $2\times 2$ 厄米阵，由式(5-7)求出 $\vec w_\varepsilon$ 与 $\|\vec w_\varepsilon\|_2^2$ 的闭式表达式，再令 $\|\vec w_\varepsilon\|_2^2\le 1/1.6$ 反解最小 $\varepsilon^\star$ 并代回未加载 $\mathbf R_{nn}$ 核算干扰增益。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-04](../solutions/exercises/ch05.md#e05-04)
</details>

<a id="e05-05"></a>

#### E05-05：GSC 零空间等价 LCMV 与单快拍／相干相消边界

分两部分核验 GSC 的代数等价与统计边界：

1. **非正交阻塞阵的零空间等价性**：三麦目标 $\vec a=\vec 1$，$\mathbf R_{nn}=\operatorname{diag}(1,2,4)$，取 $\vec w_q=\vec 1/3$ 与非正交阻塞阵 $\mathbf B=\begin{bmatrix}1&1\\-1&0\\0&-1\end{bmatrix}$。求维纳最优 $\vec h_{\mathrm{opt}}$ 并验证合成权重与 MVDR/LCMV 相等；再随意改填 $\vec h=[1+2\mathrm{j},-3\mathrm{j}]^\top$ 检验目标响应。
2. **单快拍清零与相关干扰相消**：在算例 5-3 单帧（$s=i=1$）上对比总体传递比 $h_{\mathrm{opt}}$ 与令单帧 $|e|^2=0$ 的 $h_{\mathrm{single}}=(d/u)^*$；再设正交模型 $\vec a=[1,1]^\top,\ \vec b=\mathbf B=[1,-1]^\top,\ \mathbb{E}[|s|^2]=\mathbb{E}[|i|^2]=1,\ \mathbb{E}[is^*]=\rho\in[0,1]$，求总体最优 $h_{\mathrm{opt}}$ 与输出总功率 $\mathbb{E}[|e|^2]$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-05">
<summary>查看思路提示与独立解答（卷三 · E05-05）</summary>

- **思考切入点**：第一部分直接计算 $\mathbf R_{uu}=\mathbf B^H\mathbf R_{nn}\mathbf B$ 与 $\vec r_{ud}=\mathbf B^H\mathbf R_{nn}\vec w_q$ 解出 $\vec h_{\mathrm{opt}}$ 并核验 $\mathbf B^H\vec a=\vec 0$；第二部分分别在单帧上求使 $e=d-h^*u=0$ 的 $h_{\mathrm{single}}$，以及在相关模型下由 $\mathbb E[ud^*]=2\rho$ 导出 $h_{\mathrm{opt}}$ 与 $\mathbb E[|e|^2]$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-05](../solutions/exercises/ch05.md#e05-05)
</details>

<a id="e05-06"></a>

#### E05-06：Frost 的一次投影究竟修正了什么？

双麦两抽头（$M=2,J=2$）时域 Frost 波束形成器，按“当前两路、前一时刻两路”排列，取 §5.5.2 块对角约束阵 $\mathbf C=\mathbf I_2\otimes\vec 1_2$、$\vec f=[1,0]^\top$、初值 $\vec w_0=[0.5,0.5,0,0]^\top$、输入 $\vec x=[1,3,2,0]^\top$、步长 $\mu_{\mathrm{step}}=0.1$，对比一步无约束 LMS 与式(5-15) Frost 投影结果。

再另取复约束列 $\mathbf C=[1,+\mathrm{j},0]^\top,\ f=1,\ \vec w_0=\mathbf C/2,\ \vec x=[1,2\mathrm{j},1-\mathrm{j}]^\top$ 核验复共轭投影。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-06">
<summary>查看思路提示与独立解答（卷三 · E05-06）</summary>

- **思考切入点**：先算一步无约束 LMS 中间权重 $\vec v=\vec w_0-\mu_{\mathrm{step}}y^*\vec x$ 并检查 $\mathbf C^H\vec v$ 偏离 $\vec f$ 多少，再代入 $\mathbf P=\mathbf I-\mathbf C(\mathbf C^H\mathbf C)^{-1}\mathbf C^H$ 与静态特解 $\vec w_q$ 验证一步投影如何把权重拉回约束超平面；复数情形留意 $y^*$ 与 $\mathbf C^H$ 的共轭。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-06](../solutions/exercises/ch05.md#e05-06)
</details>

<a id="e05-07"></a>

#### E05-07：Zelinski 非负恒等式、McCowan 相干边界与 OM-LSA 概率增益组合

分三问剖析 §5.7 多通道后置滤波噪声估计与概率增益组合的代数性质与数值边界：

1. **Zelinski 非负性与失配偏差**：给定三麦三快拍 $\mathbf X=\begin{bmatrix}1&\mathrm{j}&2\\2\mathrm{j}&1&0\\-1&2&\mathrm{j}\end{bmatrix}$、$\mathbf\Phi=\frac{1}{3}\mathbf X\mathbf X^H$，求式(5-19)的 $\hat\phi_{n,\mathrm{in}}=A-C$，证明其恒等于成对通道差分均方的平均值（故必然非负），再构造无噪双麦失配反例 $[1,0.8]^\top$ 与 $[1,+\mathrm{j}]^\top$ 检验其有偏性。
2. **McCowan 相干修正与 $\rho\to 1$ 放大**：双麦对齐模型满足 $A=\phi_s+\sigma_n^2,\ C=\phi_s+\rho\sigma_n^2$（已知弥散相干 $\rho$）。反解 $(\sigma_n^2,\phi_s)$，在 $\phi_s=3,\sigma_n^2=1,\rho=0.3$ 上计算准确等权输出端 Wiener 增益，并比较互谱产生 $+0.01$ 扰动时 $\rho=0.3$ 与 $\rho=0.99$ 的噪声估计误差。
3. **OM-LSA 贝叶斯后验与几何／算术增益对比**：沿用 §5.7.2 式(5-23)与图 51 设定，取线性先验信噪比 $\xi=3$、后验信噪比 $\gamma=4$、给定条件增益 $G_{H_1}=0.8$ 与地板 $G_{\min}=0.1$，对四组先验无语音概率 $q_0\in\{0.5,\,0.2,\,0,\,1\}$ 分别计算语音存在后验 $p_s$、OM-LSA 几何组合增益 $G_{\mathrm{geo}}=G_{H_1}^{p_s}G_{\min}^{1-p_s}$ 与同权重算术混合 $G_{\mathrm{arith}}=p_s G_{H_1}+(1-p_s)G_{\min}$，并结合 AM–GM 不等式说明退化端点与内部区间的差异。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-07">
<summary>查看思路提示与独立解答（卷三 · E05-07）</summary>

- **思考切入点**：第一问把全部成对通道差分均方 $\hat{\mathbb E}[|x_i-x_j|^2]$ 展开求和并与 $A-C$ 对比；第二问联立 $A,C$ 线性方程反解 $(\sigma_n^2,\phi_s)$ 并观察分母 $1-\rho$ 在 $\rho\to 1$ 时的误差放大；第三问先算 $\nu$ 与似然比 $\Lambda$ 求出 $p_s$，再借加权 AM–GM 不等式比较 $G_{\mathrm{geo}}$ 与 $G_{\mathrm{arith}}$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-07](../solutions/exercises/ch05.md#e05-07)
</details>

<a id="e05-08"></a>

#### E05-08：MPDR 协方差混入目标为何在导向失配时触发自消？

设真实空间白噪声为 $\mathbf I_2$，约束固定为 $\vec a=[1,1]^\top$，按 §5.3 MPDR 形式把含目标矩阵 $\mathbf I_2+\eta\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H$（目标信噪比 $\eta\in\{0,1,10,100\}$）代入式(5-7)。对比导向精确匹配（$\vec a_{\mathrm{true}}=\vec a$）与失配（$\vec a_{\mathrm{true}}=\vec b=[1,+\mathrm{j}]^\top$）两种情形下的权重、真实目标响应与输出白噪声功率。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-08">
<summary>查看思路提示与独立解答（卷三 · E05-08）</summary>

- **思考切入点**：先验证精确匹配时目标项 $\eta|\vec w^H\vec a|^2=\eta$ 为常数、不影响最优权重；失配时把 $\mathbf I_2+\eta\vec b\vec b^H$ 对照 E05-02 的干扰协方差结构直接套用逆矩阵，观察目标响应 $\vec w^H\vec b$ 如何随信噪比 $\eta$ 增大反被压低。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-08](../solutions/exercises/ch05.md#e05-08)
</details>

<a id="e05-09"></a>

#### E05-09：四支麦克风为何未必能采样四个一阶球谐模式？

选用与[附录 C 式(18-21)](18_appendix-advanced-math.md#sec-18-6-3) $l=0,1$ 张成相同四维空间的未归一化实基 $[1,x,y,z]$，对比“赤道均匀四点”$(\pm 1,0,0),(0,\pm 1,0)$ 与“正四面体四顶点”$\frac{1}{\sqrt 3}(\pm 1,\pm 1,\pm 1)$（偶次负号）的 $4\times 4$ 采样矩阵 $\mathbf A$ 的 Gram 矩阵、秩、奇异值与条件数。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-09">
<summary>查看思路提示与独立解答（卷三 · E05-09）</summary>

- **思考切入点**：分别把两组四麦三维坐标代入基函数行向量 $[1,x,y,z]$ 拼出 $4\times 4$ 采样阵 $\mathbf A$，重点观察赤道四点的 $z$ 列是否全零导致秩亏损，再计算正四面体的 $\mathbf A^\top\mathbf A$ 检验列正交性与条件数。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-09](../solutions/exercises/ch05.md#e05-09)
</details>

<a id="e05-10"></a>

#### E05-10：逐样本更新的 GSC 为什么需要冻结目标泄漏？

在 $16\ \mathrm{kHz}$、$2\ \mathrm{s}$（$32000$ 点）时域 GSC 链路中：目标 $s[n]$ 仅在 $[0.6,2.0)\ \mathrm{s}$ 发声，干扰 $i[n]$ 仅在 $[0,0.5)\ \mathrm{s}$ 发声；麦 2 存在 $4\%$ 目标增益负偏差，使 $d=0.98s+0.75i$、阻塞输出 $u=0.02s+0.25i$。

按式(5-18)逐样本执行实数 NLMS（初值 $h=0,\ \mu_{\mathrm{step}}=0.1,\ \varepsilon=10^{-8}$），预测并借助下方四段合成 WAV 在稳态窗 $[16000,30000)$ 上对比“全时段更新”与“干扰段后冻结”的投影增益 $g_p$ 与归一化均方根误差：

- [目标参考](../codes/chapters/ch05/audio/gsc_reference.wav) ｜ [双麦输入](../codes/chapters/ch05/audio/gsc_array.wav) ｜ [始终更新输出](../codes/chapters/ch05/audio/gsc_always_adapt.wav) ｜ [门控冻结输出](../codes/chapters/ch05/audio/gsc_gate_frozen.wav)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-10">
<summary>查看思路提示与独立解答（卷三 · E05-10）</summary>

- **思考切入点**：把两个活动时段拆开分析——仅干扰段 $[0,0.5)\ \mathrm{s}$ 时 NLMS 收敛至使 $0.75-0.25h=0$ 的稳态权值 $h=3$，进入仅目标段 $[0.6,2.0)\ \mathrm{s}$ 后若不冻结，泄漏分量 $0.02s$ 会驱使 $h$ 冲向 $0.98/0.02=49$ 从而抵消目标。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-10](../solutions/exercises/ch05.md#e05-10)
</details>

<a id="e05-11"></a>

#### E05-11：GEV、Souden MVDR 与 MWF 的参考声像、尺度失真与满秩边界

固定 $\mathbf R_{nn}=\operatorname{diag}(2,1)$ 与源功率 $\phi_s=3$，分两步核验 §5.9.1 的统一关系：

1. **尺度与总 MSE**：设 $\vec a=[1,1]^\top$、$\mathbf R_{ss}=3\vec a\vec a^H$（以第 $1$ 麦为参考），对比按第 $2$ 分量定标为 $1$ 的 GEV 特征向量 $\vec v$、$2\vec v$、MVDR 与普通 MWF（$\mu=1$）的输出 SNR 与参考 MSE。
2. **Souden 复数参考声像与满秩边界**：改设未归一化物理传递向量 $\vec b=[2,1+\mathrm{j}]^\top$（$\mathbf R_{ss}=3\vec b\vec b^H$），按式(5-26)分别求选第 $1,2$ 麦为参考的 Souden 权重 $\vec w_{S,r}$ 并与第 $2$ 麦普通 MWF 对照；最后改设满秩目标 $\mathbf R_{ss}=\operatorname{diag}(2,1)$、$\mathbf R_{nn}=\mathbf I_2$（参考麦 $1$），检验一般式(5-13)与秩一迹公式（及 Souden 迹归一）的差异。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-11">
<summary>查看思路提示与独立解答（卷三 · E05-11）</summary>

- **思考切入点**：第一部分先求 $\mathbf R_{nn}^{-1}\vec a$ 与 $q=\vec a^H\mathbf R_{nn}^{-1}\vec a$，验证四个权重彼此仅差标量因子、输出 SNR 相同，再代入 $J_s+J_n$ 看尺度如何改变总 MSE；第二部分用式(5-26)核算不同参考麦 $r=1,2$ 的复声像保留，并在满秩 $\mathbf R_{ss}=\operatorname{diag}(2,1)$ 下对照一般式(5-13)与秩一迹公式的偏差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-11](../solutions/exercises/ch05.md#e05-11)
</details>

<a id="e05-12"></a>

#### E05-12：掩码非负性、有效样本量与逐通道预滤波导致的秩跳变

分两步核验 §5.9 掩码统计的数学边界：

1. **掩码非负性与 Kish $N_{\mathrm{eff}}$**：对两帧正交观测 $\vec x_1=[1,0]^\top,\vec x_2=[0,1]^\top$ 代入式(5-24)（$\varepsilon=10^{-12}$），说明为何拒绝负掩码 $[2,-1]$，并对比 $[1,1]$、$[1,0]$ 与极小等权掩码 $[c,c]$（取 $0<c\ll\varepsilon$）的权重总和 $W$、非零帧数与有效样本量 $N_{\mathrm{eff}}=(\sum_\ell m_\ell)^2/\sum_\ell m_\ell^2$。
2. **逐通道掩码平方根预滤波**：对两帧相同观测 $\vec x_1=\vec x_2=[1,1]^\top$（原秩 $1$），先做 $\vec z_\ell=\sqrt{\vec m_\ell}\odot\vec x_\ell$ 再求两帧平均外积：对比固定不等通道掩码 $\vec m_1=\vec m_2=[1,1/4]^\top$ 与随帧交替掩码 $\vec m_1=[1,1/4]^\top,\vec m_2=[1/4,1]^\top$ 对 RTF 与矩阵秩的破坏（参见 [Middelberg 等, IWAENC 2026 录用，§3.1](https://arxiv.org/abs/2607.26623)）。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-12">
<summary>查看思路提示与独立解答（卷三 · E05-12）</summary>

- **思考切入点**：第一部分先核对二次型 $\vec v^H\hat{\mathbf R}_{cc}\vec v=\sum_\ell m_c|\vec v^H\vec x_\ell|^2/D_c$ 何时因负权重失去半正定性，并对比 $W$ 与 Kish $N_{\mathrm{eff}}$ 对整体缩放的敏感度；第二部分直接写出逐通道缩放后的两帧外积平均，观察固定不等掩码如何扭曲 RTF 以及交替掩码如何把原秩 $1$ 抬升为秩 $2$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-12](../solutions/exercises/ch05.md#e05-12)
</details>

<a id="e05-13"></a>

#### E05-13：最坏范数球约束为什么不保持名义单位响应？

双麦名义导向 $\vec a_0=[1,1]^\top$，白噪声 $\mathbf R_{nn}=\mathbf I_2$，不确定球 $\|\vec e\|_2\le\varepsilon_a=0.2$。不用凸优化求解器，解析求解 §5.3.1 的最差情况优化问题并核验名义响应与真实 $G_{\mathrm{WNG}}$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-13">
<summary>查看思路提示与独立解答（卷三 · E05-13）</summary>

- **思考切入点**：先将球内最坏约束写成 $|\vec w^H\vec a_0|-\varepsilon_a\|\vec w\|_2\ge 1$，再对 $|\vec w^H\vec a_0|\le\|\vec a_0\|_2\|\vec w\|_2$ 应用柯西—施瓦茨不等式推出 $\|\vec w\|_2$ 下界与共线最优解 $\vec w=[t,t]^\top$，并回到式(5-3)完整定义核算名义 $G_{\mathrm{WNG}}$，避免直接套用 $1/\|\vec w\|_2^2$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-13](../solutions/exercises/ch05.md#e05-13)
</details>

<a id="e05-14"></a>

#### E05-14：导数约束局部复响应与双音合成总波形误差权衡

沿用 §5.5 图 50 的三麦阵（$[-0.04,0,0.04]\ \mathrm{m},\ f_s=16\ \mathrm{kHz}$）与 $\mathbf R_{nn}=\operatorname{diag}(1,2,4)$，比较单约束 MVDR $\vec w_V=[4,2,1]^\top/7$ 与零导数 LCMV $\vec w_D=[4,5,4]^\top/13$。

测试信号为偏角 $\theta_s\approx 7.8439^\circ$ 的双音余弦，$1\ \mathrm{kHz}$ 与 $3\ \mathrm{kHz}$ 分别对应 $\phi=0.1,0.3\ \mathrm{rad}$，每频幅度 $0.08$，叠加方差 $0.02^2\operatorname{diag}(1,2,4)$ 白噪。验证 $\phi=0.2\ \mathrm{rad}$ 处两法复响应，并对照稳态窗 $[2400,29600)$ 内的解析期望与配套合成 WAV 实测总 MSE：

- [共同参考](../codes/chapters/ch05/derivative_audio/derivative_reference.wav) ｜ [三麦观测](../codes/chapters/ch05/derivative_audio/derivative_array.wav) ｜ [单约束输出](../codes/chapters/ch05/derivative_audio/derivative_single.wav) ｜ [导数约束输出](../codes/chapters/ch05/derivative_audio/derivative_constrained.wav) ｜ [独立音频清单](../codes/chapters/ch05/derivative_audio/MANIFEST.json) ｜ [参数与复现说明](../codes/chapters/ch00/research/05_exercises_and_audio.md)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-14">
<summary>查看思路提示与独立解答（卷三 · E05-14）</summary>

- **思考切入点**：把对称三麦导向 $\vec a(\phi)=[e^{-\mathrm{j}\phi},1,e^{+\mathrm{j}\phi}]^\top$ 代入 $\vec w_V^H\vec a(\phi)$ 与 $\vec w_D^H\vec a(\phi)$，观察对称权重如何消去一阶虚部偏置；再将双音稳态总 MSE 拆为两个频点的复响应失真均方之和加上 $\vec w^H\mathbf R_{nn}\vec w$ 输出噪声功率。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-14](../solutions/exercises/ch05.md#e05-14)
</details>

<a id="e05-15"></a>

#### E05-15：逐频信噪比相同，为何跨频相位旋转仍会破坏波形？

沿用 §5.9 图 68 的双音对照模型，即幅度各为 $0.1$ 的 $500\ \mathrm{Hz}$ 与 $1500\ \mathrm{Hz}$ 余弦（稳态窗 $[2400,29600)$ 共 $27200$ 点）。保持 $500\ \mathrm{Hz}$ 权重不动，将 $1500\ \mathrm{Hz}$ 权重分别乘 $c=-1$（**高频反号**）与 $c=+\mathrm{j}$（**高频正交相位**），计算三条波形稳态功率、相对参考的误差均方 $P_e$ 与 NMSE，证明该畸变不能由任意全局纯延迟 $\tau$ 补偿，并试听三段合成 WAV：

- [原相位参考](../codes/chapters/ch05/phase_audio/phase_reference.wav) ｜ [高频反号](../codes/chapters/ch05/phase_audio/phase_flip.wav) ｜ [高频正交相位](../codes/chapters/ch05/phase_audio/phase_quadrature.wav) ｜ [独立音频清单](../codes/chapters/ch05/phase_audio/MANIFEST.json) ｜ [参数与复现说明](../codes/chapters/ch00/research/05_exercises_and_audio.md)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-15">
<summary>查看思路提示与独立解答（卷三 · E05-15）</summary>

- **思考切入点**：先按正交余弦分量的均方功率公式验证三条波形的稳态总功率与 $P_e$；反证纯延迟不可补偿时，联立 $500\ \mathrm{Hz}$ 与 $1500\ \mathrm{Hz}$ 在同一延迟 $\tau$ 下的线性相移方程 $2\pi f_1\tau\equiv 0$ 与 $2\pi f_2\tau\equiv\Delta\phi\pmod{2\pi}$，检验是否存在公共解。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-15](../solutions/exercises/ch05.md#e05-15)
</details>

<a id="e05-16"></a>

#### E05-16：一阶差分阵低频白噪声放大与 $5^\circ$ 密封垫圈漏气量化

取紧凑端射双麦 $d=1\ \mathrm{cm}$、$c=343\ \mathrm{m/s}$ 的标准一阶心形 DMA（$\alpha=1$，均衡前向精确单位响应）。推导均衡后的精确线性白噪声增益公式，分别手算 $200\ \mathrm{Hz}$ 与 $100\ \mathrm{Hz}$ 的 $\mathrm{WNG}_{\mathrm{dB}}$，并计算 $200\ \mathrm{Hz}$ 处麦 2 存在 $\delta\phi=+5^\circ$ 密封垫圈漏气相移时的后向 $180^\circ$ 残留幅度增益。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-16">
<summary>查看思路提示与独立解答（卷三 · E05-16）</summary>

- **思考切入点**：先写出端射一阶心形未均衡响应 $B_{\mathrm{raw}}(f,0^\circ)=1-e^{-\mathrm{j}2\kappa d}$ 及其模长 $2|\sin(\kappa d)|$，结合 $\|\vec w_{\mathrm{raw}}\|_2^2=2$ 除以均衡增益平方导出 $G_{\mathrm{WNG}}(f)=2\sin^2(\kappa d)$；再在麦 2 乘入寄生相移 $e^{+\mathrm{j}\delta\phi}$ 计算后向 $180^\circ$ 残留幅度并与真实前向响应对比。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-16](../solutions/exercises/ch05.md#e05-16)
</details>

<a id="e05-17"></a>

#### E05-17：平面阵克罗内克分解何时精确最优、何时“十字连坐”误伤旁向？

考察 $2\times 2$ 均匀矩形平面阵，导向 $\vec a(\psi_x,\psi_y)=\vec a_x(\psi_x)\otimes\vec a_y(\psi_y)$，正横目标位于 $(0,0)$：

1. **可分离噪声下的精确等价**：设噪声协方差为 $\mathbf R_{nn}=\mathbf R_x\otimes\mathbf R_y$，其中

    $$\mathbf R_x=\begin{bmatrix}2&-\mathrm{j}\\\mathrm{j}&2\end{bmatrix},\qquad
    \mathbf R_y=\operatorname{diag}(1,3).$$

    证明克罗内克 MVDR 与联合 $4\times 4$ MVDR 精确等价并手算复权重。

2. **斜向点干扰下的十字零陷**：改设白噪 $\mathbf I_4$ 加单个斜向点干扰 $(\pi/2,\pi/2)$，对比可分离置零波束与联合 $4\times 4$ LCMV 的 $G_{\mathrm{WNG}}$ 及旁观方向 $(\pi/2,0)$ 保留功率。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-17">
<summary>查看思路提示与独立解答（卷三 · E05-17）</summary>

- **思考切入点**：第一部分利用克罗内克混合积性质 $(\mathbf R_x\otimes\mathbf R_y)^{-1}=\mathbf R_x^{-1}\otimes\mathbf R_y^{-1}$ 将式(5-7)拆成两个二维因子乘积；第二部分先构造仅在一维置零的可分离权重，再与满足单点零陷约束的四维 LCMV 对比旁观方向 $(\pi/2,0)$ 响应和 $\|\vec w\|_2^2$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-17](../solutions/exercises/ch05.md#e05-17)
</details>

<a id="e05-18"></a>

#### E05-18：两耳都保留了目标，干扰的位置线索还在吗？

三麦目标导向 $\vec a=[1,1,1]^\top$、干扰导向 $\vec b=[1,-1,1]^\top$，左、右耳参考选第 $1,2$ 麦（原始干扰右/左复比 $b_{\mathrm{R}}/b_{\mathrm{L}}=-1$，反相），背景白噪 $\mathbf R_{nn}=\mathbf I_3$。分别手算双耳 BMVDR 与式(5-12)取 $\eta=1/3$ 的双耳 BLCMV 权重，比较干扰的左右耳输出与复比。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-18">
<summary>查看思路提示与独立解答（卷三 · E05-18）</summary>

- **思考切入点**：先按单约束 BMVDR 写出左右耳权重 $\vec w_{\mathrm L},\vec w_{\mathrm R}$ 并观察二者为何共线，代入干扰 $\vec b$ 验证右/左复比如何坍缩；再把式(5-12)的两条线性约束拼成 $\mathbf C=[\vec a,\vec b]$，用式(5-11)分别求解左右耳 BLCMV 权重并核验输出复比。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-18](../solutions/exercises/ch05.md#e05-18)
</details>

<a id="e05-19"></a>

#### E05-19：一个方向的复比保住了，背景也保住了吗？

沿用 E05-18 三组双耳权重，在三通道单位白噪背景 $\mathbf R_{vv}=\mathbf I_3$ 下，计算各耳背景功率 $P_e=\|\vec w_e\|_2^2$、双耳互功率 $C_{\mathrm{LR}}=\vec w_{\mathrm{L}}^H\vec w_{\mathrm{R}}$ 与归一化耳间相干模长 $|C_{\mathrm{LR}}|/\sqrt{P_{\mathrm{L}}P_{\mathrm{R}}}$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-19">
<summary>查看思路提示与独立解答（卷三 · E05-19）</summary>

- **思考切入点**：直接取 E05-18 的三组左右耳权重 $(\vec w_{\mathrm L},\vec w_{\mathrm R})$，在 $\mathbf R_{vv}=\mathbf I_3$ 下逐项计算两耳范数平方 $P_e=\|\vec w_e\|_2^2$、内积互功率 $C_{\mathrm{LR}}=\vec w_{\mathrm L}^H\vec w_{\mathrm R}$ 与归一化耳间相干模长 $|C_{\mathrm{LR}}|/\sqrt{P_{\mathrm L}P_{\mathrm R}}$，观察自由度减少如何拉高背景相关性。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-19](../solutions/exercises/ch05.md#e05-19)
</details>

<a id="e05-20"></a>

#### E05-20：把干扰完全消掉，还能评估干扰相位吗？

在 E05-18 中完成三项检验：

1. 将干扰缩放改为硬零陷 $\eta=0$，求权重并检视右/左复比；
2. 将干扰导向换为复向量 $\vec b=[1,+\mathrm{j},1]^\top$、恢复 $\eta=1/3$，指出右耳传入式(5-11)的共轭符号；
3. 戴上耳机试听下方四段同增益双声道合成音频，其包含 $500\ \mathrm{Hz}$ 目标、$1500\ \mathrm{Hz}$ 反相干扰以及 $750/1000/1250\ \mathrm{Hz}$ 正交背景：

- [原始参考直通](../codes/chapters/ch05/binaural_beamforming_audio/binaural_input.wav) ｜ [BMVDR](../codes/chapters/ch05/binaural_beamforming_audio/binaural_bmvdr.wav) ｜ [BLCMV（$\eta=1/3$）](../codes/chapters/ch05/binaural_beamforming_audio/binaural_blcmv.wav) ｜ [干扰置零（$\eta=0$）](../codes/chapters/ch05/binaural_beamforming_audio/binaural_null.wav) ｜ [独立音频清单](../codes/chapters/ch05/binaural_beamforming_audio/MANIFEST.json) ｜ [参数与复现说明](../codes/chapters/ch00/research/05_exercises_and_audio.md)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch05.md#e05-20">
<summary>查看思路提示与独立解答（卷三 · E05-20）</summary>

- **思考切入点**：第一问沿用 E05-18 的 $\mathbf G=\mathbf C^H\mathbf C$ 将右侧约束向量改为 $[1,0]^\top$，观察两耳干扰输出同时归零为何使复比化为 $0/0$；第二问由期望右耳输出 $\vec w_{\mathrm R}^H\vec b=+\mathrm{j}/3$ 取共轭确定传入式(5-11)的 $f_{2,\mathrm R}$ 符号；第三问戴耳机重点辨别 $1500\ \mathrm{Hz}$ 干扰的居中坍缩、保留反相与彻底消失。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch05.md#e05-20](../solutions/exercises/ch05.md#e05-20)
</details>

---

> 📄 本篇信息：编号插图 15 张 + G04-BF 真实听诊语谱图 5 张 ｜ [回首页](00_overview.md)
