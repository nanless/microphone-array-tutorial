🌐 **简体中文** ｜ [English](../chapters_en/05_beamforming.md)

> 第 5 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 4 章](04_doa-estimation.md) ｜ 下一篇：[第 6 章](06_aec.md) · 数学预备：[第 0 章关卡 2B](00_math-foundations.md#sec-0-4)

---

## 5. 波束形成（Beamforming）

> **章首导航**
> - **按基础直跳**：**零基础读者**请先戴上耳机听完下方 LOCATA 15 麦与 G04 双人声冰火对照，再沿下方双轨表的 **第一轨核心主干** 顺读；**语音 / 阵列工程师**可直跳 [§5.3 含目标 MPDR 失配自消与对角加载](#sec-5-3)、[§5.6 GSC 泄漏保护](#sec-5-6) 与 [§5.9 神经掩码 CW/Souden MVDR](#sec-5-9)。
> - **三档参考耗时**：速览 **25 分钟**（听两段实录 + 抓图 200 演进主线与 2 麦风扇口算例）｜ 精读 **90 分钟**（推通 MVDR/LCMV/SDW-MWF/GSC 统一架构）｜ 动手 **120 分钟**（跑通 Toy 06、四麦实验室与核心习题）。
> - **跨章接力棒**：承接[第 4 章](04_doa-estimation.md)估出的声源方向与精度边界；本章确立全书 **MVDR、LCMV、MWF 与对角加载** 的统一推导底座并贯通神经掩码混合架构；下一站[第 6 章](06_aec.md)将对付比房间侧向干扰更猛烈的近端扬声器回声（AEC）。

### 章首导航：学完收获、演进全景与首屏真实听诊钩子

**① 本章目标与双轨阅读节奏**：上一章我们找出了说话人在哪个方向；本章要回答下一个核心问题——**怎样组合多只麦克风的波形，把目标说话人干净捞出来、把旁侧干扰与背景噪压下去？**全章确立全书 **MVDR、LCMV、MWF 与对角加载**的唯一主推导来源。读完本章，你将能用一个纯实数 2 麦风扇口算例打通 DSB / MVDR / LCMV / WNG / GSC 五大核心，亲眼看清为何含目标 MPDR 偏 $3^\circ$ 就会自消 $-23.25\ \mathrm{dB}$，并掌握工业界最常用的神经掩码导引 MVDR 混合架构。

| 阅读轨道 | 对应小节 | 本遍学习目标 |
|---|---|---|
| **第一轨 · 核心主干（首遍顺读）** | `§5.1` → `§5.2`（DSB）→ `§5.3`（MVDR / MPDR 与对角加载）→ `§5.4`（超指向 WNG 权衡）→ `§5.5`（LCMV 与 SDW-MWF）→ `§5.6`（GSC）→ `§5.7`（后置滤波 SPP）→ `§5.9`（DNN 掩码 MVDR / GEV-BAN）→ `§5.10` | 贯通“固定对齐 → 自适应挖零陷 → 弥散特例权衡 → 多约束与维纳折中 → GSC 在线对消 → SPP 与神经掩码波束”完整主干 |
| **第二轨 · `[★★ 进阶选读]`（按需细读）** | `§5.3.1`（稳健 SOCP / RCB / FIB）、`§5.4.1`（一阶/高阶 DMA 与垫圈漏气）、`§5.5.2`（时域 Frost）、`§5.8`（球谐三维指针） | 深入抗失配凸优化（完整证明见[进阶深度手册](../deep-dives/doa-bf-advanced.md#sec-5-1)）、紧凑差分阵列气密雷区、低延迟时域投影与球谐扩展 |

**② 五大算法演进全景与核心缩写**：先看清全章五大算法如何步步修补上一代的痛点（图 200），再记住四个高频缩写：**SCM**（空间协方差矩阵）、**RTF**（相对传递函数）、**MVDR / MPDR**（基于纯噪 $\mathbf R_{nn}$ / 总观测 $\mathbf R_{xx}$ 的最小方差/最小功率无失真波束）、**SPP**（逐时频点语音存在概率）。

![图200：第 5 章五大波束形成算法演进全景](../figures/fig200_beamforming_family_roadmap.png)

> **怎么读图 200**：从左到右构成一条无缝修补链——`01 DSB` 只对齐目标不看干扰；`02 MVDR` 学会在干扰处挖深坑并用对角加载防自消；`03 LCMV / GSC` 升级多约束并拆成无约束在线自适应；`04 MWF / SDW-MWF` 放宽 $0\ \mathrm{dB}$ 硬约束、用 $\mu$ 连续权衡降噪与保真；`05 神经掩码 MVDR` 引入深度学习估 $\hat{\mathbf R}_{nn}$，守住线性无失真底线。

**③ 首屏真实听诊钩子（LOCATA 15 麦实录 + G04 双人声冰火对照）**：在看第一条公式之前，先戴上耳机调低音量，依次试听两段真实音频，直接听见“延迟求和 vs 自适应零陷 vs 失配自消”的差别（也可同步打开零安装交互页[四麦波束形成实验室](../assets/readme/lab/array-lab.html)拖动指向角与对角加载）：

- **真实房间 15 麦实录（LOCATA 开发集，A 为目标、B 为竞争干扰，同组共用增益）**：
  [单麦原始第 7 路](../assets/readme/cases/locata/before.wav) ｜ [15 麦延迟求和 DSB（干扰降 9.0 dB）](../assets/readme/cases/locata/after.wav) ｜ [15 麦加载 MVDR（干扰降 16.4 dB）](../assets/readme/cases/locata/mvdr.wav) ｜ [MVDR + 后置滤波（干扰降 21.9 dB）](../assets/readme/cases/locata/focus.wav)（数据说明与电平图见[LOCATA 说明](../assets/readme/cases/locata/NOTICE.txt)与[电平对比图](../assets/readme/cases/locata/levels.svg)）。
- **G04 真实中文男女声 4 麦听诊**：场景为 $0^\circ$ 目标男声、$+55^\circ$ 干扰女声叠加真实房间底噪，试听时务必分清纯噪 MVDR 与含目标 MPDR：

| 试听成员 | 工作模式与协方差来源 | 输出 SINR | 目标男声增益 | 可听现象 |
|---|---|---:|---:|---|
| 1. [单麦原始混合](../assets/real_audio_clinic/audio/g04_single_mic.wav) | 单麦原始拾音 | $-0.04\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | 男女声等响缠绕，难以专注听清男声 |
| 2. [4 麦延迟求和 DSB](../assets/real_audio_clinic/audio/g04_dsb.wav) | 对准 $0^\circ$ 固定等权相加 | $+0.77\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | 主瓣较宽，女声干扰仅略微减弱 |
| 3. [纯噪协方差 $\mathbf R_{nn}$ 精准 MVDR](../assets/real_audio_clinic/audio/g04_mvdr.wav) | **纯噪 $\mathbf R_{nn}$** + 精准 $0^\circ$ 导向 | **$+26.18\ \mathrm{dB}$** | $0.00\ \mathrm{dB}$ | $+55^\circ$ 女声被深零陷压净，男声干净浮现 |
| 4. [总观测协方差 $\mathbf R_{xx}$ 失配 $12^\circ$ MPDR](../assets/real_audio_clinic/audio/g04_mvdr_mismatch_12deg.wav) | **含目标 $\mathbf R_{xx}$** + 偏 $12^\circ$（极小加载） | $+6.54\ \mathrm{dB}$ | **$-5.92\ \mathrm{dB}$** | 含目标协方差误把男声当干扰压制，男声明显发虚自消 |

> **适用范围与复现提示**：本章听诊组包含公开真实多麦录音（LOCATA）与真实中文人声（AISHELL-3 / OpenSLR SLR28），数理核验练习保留可控合成 WAV，通用口径见[15 分钟入门指南](00a_quickstart.md)；开源波束形成库接口差异汇总于[空间处理研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md)。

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

当满足无失真约束 $\vec w^H\vec a=1$ 时，$G_{\mathrm{WNG}}=1/\|\vec w\|_2^2$。看一组极简数字感受 WNG 的威力：对正横双麦 $\vec a=[1,1]^\top$，等权平均 $\vec w=[0.5,0.5]^\top$ 把白噪功率减半为 $0.5$（$\mathrm{WNG}=+3.01\ \mathrm{dB}$）；若硬用大数反相权重 $\vec w=[+5,-4]^\top$，虽然目标响应仍为 $5-4=1$，不相关底噪功率却按平方暴涨到 $5^2+(-4)^2=41$ 倍（$\mathrm{WNG}=-16.13\ \mathrm{dB}$），底噪瞬间炸响！

#### 时域滤波与频域权重

宽带语音既可用 STFT 逐频点加权再重叠相加，也可在时域做多抽头 FIR 滤波求和（如 §5.5.2 的 Frost）。从频域权重回到因果时域实现须守住三条底线：正负频共轭对称保证实输出、补零避免圆周卷积混叠，以及引入统一基准延迟并用分数延迟 FIR（Farrow 或加窗 $\operatorname{sinc}$）实现斜入射亚采样对齐（[第 2 章 E02-20](02_basics-signal-model.md#e02-20)）。

<a name="sec-5-2"></a>

### 5.2 延迟求和波束形成器（DSB）：“合唱前先把大家对齐”

**延迟求和波束形成器（Delay-and-Sum Beamformer，DSB）**不依赖任何在线噪声统计，只按目标导向 $\vec a(\theta_0)$ 对齐各路相位后等权平均（非单位模导向写作 $\vec a/\|\vec a\|_2^2$）：

$$\vec{w}_{\mathrm{DSB}} = \frac{1}{M}\vec{a}(\theta_0).\tag{5-4}$$

![图196：延迟求和波束（DSB）双重视角——时域拉齐波峰与频域拨正表针](../figures/fig196_dsb_clock_dial_alignment.png)

> **怎么读图 196**：延迟求和在时域和频域干的是同一件事——左列 (a)→(c) 把错开的 4 路波形波峰经延迟线拉到同一条绿虚线上；右列 (b)→(d) 在复平面把散开的 4 根时钟表针乘以补偿相位 $e^{+\mathrm{j}m\Delta\phi}$ 齐刷刷拨回 3 点钟 $0^\circ$ 方向，实现满格 $4\times$ 同相叠加！

#### 双麦手算、阵因子与白噪声增益硬上限

取双麦 $d=4\ \mathrm{cm}$、$f=1\ \mathrm{kHz}$、$\theta_0=30^\circ$：几何时差 $\Delta\tau=58.3\ \mu\mathrm{s}$（相位差 $0.366\ \mathrm{rad}\approx 21^\circ$），$\vec a=[1,e^{+\mathrm{j}0.366}]^\top$，$\vec w_{\mathrm{DSB}}=\vec a/2$。在 $y=\vec w^H\vec x$ 中，麦 2 乘 $w_2^*=0.5e^{-\mathrm{j}0.366}$（等效推迟 $58.3\ \mu\mathrm{s}$）实现同相叠加，独立白噪声功率减半，信噪比提升 $+3.01\ \mathrm{dB}$。

相比之下，从另一侧端射 $-90^\circ$ 来的干扰两路夹角拉大到 $63^\circ$，合成幅度缩至 $0.853$（$-1.38\ \mathrm{dB}$）。若把间距放宽到半波长 $d=\lambda/2$ 且瞄准正横 $0^\circ$，端射 $+90^\circ$ 干扰两路恰好反相 $180^\circ$ 直接抵消归零。

记残余相位差 $\psi=(2\pi d/\lambda)(\sin\theta-\sin\theta_0)$，单位响应均匀线阵的复方向图（推导见[第 2 章 §2.6](02_basics-signal-model.md#sec-2-6)）为

$$B_{\mathrm{DSB}}(\psi)=e^{\mathrm{j}(M-1)\psi/2}\frac{\sin(M\psi/2)}{M\sin(\psi/2)}.\tag{5-5}$$

记住 DSB 的三条铁律：① 大阵主瓣宽度 $\Delta\theta_{3\mathrm{dB}}\approx 0.886\lambda/(Md\cos\theta_0)$，$d>\lambda/2$ 时出现空间混叠栅瓣；② 均匀加权第一旁瓣随 $M=3,4,8,\infty$ 依次为 $-9.5,-11.3,-12.8,-13.3\ \mathrm{dB}$，换 Dolph–Chebyshev 窗可压旁瓣但会展宽主瓣；③ 由柯西—施瓦茨不等式 $1=|\vec w^H\vec a|^2\le M\|\vec w\|_2^2$，**任何无失真线性波束都无法超越 DSB 的白噪声增益硬上限 $G_{\mathrm{WNG}}\le M$**！

DSB 的 $+3.01\ \mathrm{dB}$ 增益严格依赖通道噪声互不相关。按序试听以下四段同增益合成对照音频（请先调低音量）：

- [对齐目标参考](../codes/chapters/ch05/audio/correlation_reference.wav) ｜ [单麦含噪观测](../codes/chapters/ch05/audio/correlation_single.wav) ｜ [独立噪声两麦平均（降噪 $3.01\ \mathrm{dB}$）](../codes/chapters/ch05/audio/correlation_independent.wav) ｜ [完全相同噪声两麦平均（改善 $0\ \mathrm{dB}$）](../codes/chapters/ch05/audio/correlation_common.wav)

总结：DSB 零病态、算力极省、WNG 最高，是最可靠的保底基线；但它看不见房间里的强干扰，低频主瓣极胖。下一节我们让波束形成器“睁开眼睛”看噪声统计，直奔自适应 MVDR。

<a name="sec-5-3"></a>

### 5.3 最小方差无失真响应（MVDR 与 MPDR）与对角加载

DSB 对所有干扰一视同仁；**最小方差无失真响应（MVDR，亦称 Capon 波束形成器）**则从噪声统计出协方差 $\mathbf R_{nn}=\mathbb E[\vec n\vec n^H]$，在保证目标方向原样通过（$\vec w^H\vec a(\theta_0)=1$）的铁律下，把输出噪声总功率 $\vec w^H\mathbf R_{nn}\vec w$ 压到最低：

$$\min_{\vec w}\;\vec w^H\mathbf R_{nn}\vec w,\qquad \text{s.t.}\;\vec w^H\vec a(\theta_0)=1.\tag{5-6}$$

> **随读微卡片：复向量 Wirtinger 求导三法则**
>
> 实值功率 $J(\vec w)=\vec w^H\mathbf R_{nn}\vec w$ 同时依赖 $\vec w$ 与共轭 $\vec w^*$，不满足复变解析条件。Wirtinger 微积分把 $\vec w$ 和 $\vec w^*$ 形式上当作**两个独立变量**，固定 $\vec w$ 仅对 $\vec w^*$ 求偏导并令其为零，等价于同时令实部与虚部梯度全为零（[第 0 章 §0.4.1](00_math-foundations.md#sec-0-4-1)）。实战只需背三条规则：
>
> 1. $\dfrac{\partial(\vec w^H\mathbf R\vec w)}{\partial\vec w^*}=\mathbf R\vec w$（$\vec w$ 视作常数，无系数 $2$！）；
> 2. $\dfrac{\partial(\vec w^H\vec a)}{\partial\vec w^*}=\vec a$，而仅含 $\vec w$ 的 $\dfrac{\partial(\vec a^H\vec w)}{\partial\vec w^*}=\vec 0$；
> 3. 复约束须成对写成实值项 $\lambda_{\mathrm{LM}}(1-\vec w^H\vec a)+\lambda_{\mathrm{LM}}^*(1-\vec a^H\vec w)$，以保证拉格朗日函数恒为实数。

**闭式解与全局最优证明**：设 $\mathbf R_{nn}\succ\mathbf 0$ 且 $\vec a\ne\vec 0$，记 $q=\vec a^H\mathbf R_{nn}^{-1}\vec a>0$。构造实值拉格朗日函数 $L(\vec w,\lambda_{\mathrm{LM}})=\vec w^H\mathbf R_{nn}\vec w+\lambda_{\mathrm{LM}}(1-\vec w^H\vec a)+\lambda_{\mathrm{LM}}^*(1-\vec a^H\vec w)$。

应用上述三条法则对 $\vec w^*$ 求导置零，得 $\mathbf R_{nn}\vec w-\lambda_{\mathrm{LM}}\vec a=\vec 0\Rightarrow\vec w=\lambda_{\mathrm{LM}}\mathbf R_{nn}^{-1}\vec a$。代回约束 $1=\vec w^H\vec a=\lambda_{\mathrm{LM}}^* q$ 解得实数乘子 $\lambda_{\mathrm{LM}}=1/q$，由此导出全书 **MVDR 唯一核心闭式解**（最小残留噪声功率 $P_{n,\min}=1/q$）：

$$\vec w_{\mathrm{MVDR}}=\frac{\mathbf R_{nn}^{-1}\vec a}{\vec a^H\mathbf R_{nn}^{-1}\vec a}.\tag{5-7}$$

从代数与几何两方面确认最优性：第一，任取满足 $\vec w^H\vec a=1$ 的权重写成 $\vec w_{\mathrm{MVDR}}+\Delta\vec w$（$\Delta\vec w^H\vec a=0$），展开后交叉项精确消去，得 $\vec w^H\mathbf R_{nn}\vec w=\frac{1}{q}+\Delta\vec w^H\mathbf R_{nn}\Delta\vec w\ge\frac{1}{q}$，故式(5-7)是唯一全局最小值。

第二，定义白化观测 $\tilde{\vec x}=\mathbf R_{nn}^{-1/2}\vec x$ 与反变权重 $\tilde{\vec w}=\mathbf R_{nn}^{+1/2}\vec w$（见下方图 96(a)），在白化空间中噪声化为单位阵，最优解退化为普通匹配滤波 $\tilde{\vec w}\propto\tilde{\vec a}$，映回原空间恰好就是 $\vec w\propto\mathbf R_{nn}^{-1}\vec a$！

#### 灵魂门槛 5：纯实数 2 麦风扇口算例 `[1.75, -0.75]`（一例打通五概念！）

不碰一个虚数，用小学加减乘除 30 秒看穿 DSB、MVDR、LCMV、WNG 与 GSC 如何血脉相连！

**场景**：两只麦克风收前方人声，目标到达两麦完全同相且等强（$\vec a_0=[1,1]^\top$）；屋角有一台大嗓门落地扇紧挨麦 2，风扇声到达麦 1 与麦 2 的相对幅度比为 $\vec a_i=[0.3,\,0.7]^\top$（麦 2 比麦 1 响两倍多）。

1. **DSB 等权平均** $\vec w_{\mathrm{DSB}}=[0.5,\,0.5]^\top$：人声响应 $0.5+0.5=1$，风扇仍残留 $0.5\times 0.3+0.5\times 0.7=\mathbf{0.50}$（功率只减半），$\|\vec w\|_2^2=0.50\implies\mathrm{WNG}=\mathbf{+3.01\ \mathrm{dB}}$。
2. **硬挖零陷（LCMV）与强干扰 MVDR 极限**：要求人声保真（$w_1+w_2=1$）且风扇归零（$0.3w_1+0.7w_2=0\Rightarrow w_1=-\frac{7}{3}w_2$），解得 $-\frac{4}{3}w_2=1\Rightarrow w_2=-0.75, w_1=+1.75$，即

$$\vec w=[1.75,\,-0.75]^\top.$$

验算：人声 $1.75\times 1+(-0.75)\times 1=\mathbf{1.00}$ 原样保住；风扇 $1.75\times 0.3+(-0.75)\times 0.7=0.525-0.525=\mathbf{0}$ 彻底静音！当风扇功率远强于底噪时，MVDR 式(5-7)自动收敛到这同一组权重。

3. **白噪声代价（WNG）**：权重范数平方 $\|\vec w\|_2^2=1.75^2+(-0.75)^2=3.0625+0.5625=\mathbf{3.625}\implies\mathrm{WNG}=10\log_{10}(1/3.625)\approx\mathbf{-5.59\ \mathrm{dB}}$——为了反相抵消麦 2 里的风扇，电子底噪比单麦放大了 $3.625$ 倍（比 DSB 恶化 $8.60\ \mathrm{dB}$）！
4. **预告 §5.6 GSC 透视**：把上支路定为 $\vec w_q=[0.5,0.5]^\top$、下支路阻塞阵定为 $\mathbf B=[1,-1]^\top$（挡死人声 $1-1=0$，只留风扇差值），只需一个标量自适应权重 $h=-1.25$，就能拼出 $\vec w_q-h\mathbf B=[0.5,0.5]^\top-(-1.25)[1,-1]^\top=\mathbf{[1.75,-0.75]^\top}$——五套理论在这一组数上完全合龙！

#### 算例 5-1：复数 2 麦 MVDR——为什么它故意“少拧 $2.73^\circ$”？

回到半波长双麦线阵（$d=\lambda/2$），目标在 $0^\circ$（$\vec a_0=[1,1]^\top$），干扰在 $+30^\circ$（$\vec a_i=[1,+\mathrm{j}]^\top$，功率 $10$），单麦白噪方差为 $1$，噪声协方差为 $\mathbf R_{nn}=10\vec a_i\vec a_i^H+\mathbf I_2=\begin{bmatrix}11&-10\mathrm{j}\\+10\mathrm{j}&11\end{bmatrix}$。代入式(5-7)得

$$\vec w_{\mathrm{MVDR}}=\frac{1}{22}\begin{bmatrix}11+10\mathrm{j}\\11-10\mathrm{j}\end{bmatrix}\approx\begin{bmatrix}0.500+0.455\mathrm{j}\\0.500-0.455\mathrm{j}\end{bmatrix}.$$

按共轭内积 $y=w_1^*x_1+w_2^*x_2$，麦 1 与麦 2 各自缩放 $0.676$ 倍并旋转 $\mp 42.27^\circ$：在 $0^\circ$ 目标处虚部对消合为 $1.00$；在 $+30^\circ$ 干扰处两相量夹角拉至 $174.55^\circ$，将干扰压至 **$-23.84\ \mathrm{dB}$**。此时残余干扰功率 $0.041$ 加上白噪功率 $0.913$ 得总噪 $0.955$，$\mathrm{WNG}=+0.39\ \mathrm{dB}$。

若多拧 $2.73^\circ$ 到 $\pm 45^\circ$ 强挖硬零陷（$[0.5+0.5\mathrm j,0.5-0.5\mathrm j]^\top$），虽然干扰归零，但白噪涨到 $1.000$，总输出噪声反从 $0.955$ 恶化至 $1.000$！MVDR 精确权衡总功率后把零点留在 $+32.03^\circ$（规律见 [E05-02](#e05-02)）。

![图16 波束图对比](../figures/fig16_beampattern.png)

> **怎么读图 16**：8 麦线阵上，(a) $d=0.5\lambda$ 时蓝实线 DSB 第一旁瓣 $-12.8\ \mathrm{dB}$，红虚线 MVDR 在 $+20^\circ$ 干扰处砸出 **$-50.7\ \mathrm{dB}$** 深零陷（无干扰左侧旁瓣略抬 $1$～$3\ \mathrm{dB}$）；(b) 紧凑阵 $d=0.2\lambda$ 下绿点划线超指向大幅收窄主瓣（详见 §5.4）。

#### 灵魂警报：纯噪 MVDR vs 含目标 MPDR（仅偏 $3^\circ$ 自消 $-23.25\ \mathrm{dB}$！）

工程现场往往拿不到纯静音段，若直接把**包含目标语音的总观测协方差 $\mathbf R_{xx}=\mathbf R_{nn}+\phi_s\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H$** 代入式(5-7)，就变成了 **MPDR（最小功率无失真响应）**。

用一句大白话点破它的致命风险：假如真说话人站在 $+3^\circ$，系统却把无失真约束钉在 $0^\circ$（一个空位），此时说话人嗓门越大，在追求最小总功率的 MPDR 眼里就越像挡路的头号强干扰——它会死守 $0^\circ$ 空位为 $1$，反手在 $+3^\circ$ 真说话人头上刺出一道深零陷！

记 $q_0=\vec a^H\mathbf R_{nn}^{-1}\vec a$、$q_t=\vec a_{\mathrm{true}}^H\mathbf R_{nn}^{-1}\vec a_{\mathrm{true}}$、$r=\vec a^H\mathbf R_{nn}^{-1}\vec a_{\mathrm{true}}$，以及柯西—施瓦茨非负失配量 $\Delta_{\mathrm{CS}}=q_0q_t-|r|^2\ge 0$。由 Sherman–Morrison 秩一求逆引理，MPDR 对真目标的复响应精确等于

$$\vec w_{\mathrm{MPDR}}^H\vec a_{\mathrm{true}}=\frac{r}{q_0+\phi_s\Delta_{\mathrm{CS}}}.$$

- **零失配（$\Delta_{\mathrm{CS}}=0$）**：$\phi_s$ 消失，MPDR 与 MVDR 精确相等；
- **微小失配（$\Delta_{\mathrm{CS}}>0$）**：真目标响应随输入信噪比 $\phi_s$ 增大按 $1/\phi_s$ 暴跌！

拿半波长双麦白噪阵实算冰火两重天：设 $\mathbf R_{nn}=\mathbf I_2$、名义指向 $0^\circ$，真说话人仅偏 **$3^\circ$**，对应 $\Delta_{\mathrm{CS}}=4\sin^2(\frac{\pi}{2}\sin 3^\circ)\approx 0.0270$：

- **纯噪 MVDR**（不含目标）：$+3^\circ$ 仅损 **$-0.03\ \mathrm{dB}$**，纹丝不动；
- **$0\ \mathrm{dB}$ 低信噪比 MPDR（$\phi_s=1$）**：衰减 $-0.15\ \mathrm{dB}$，几乎无感；
- **$30\ \mathrm{dB}$ 高信噪比 MPDR（$\phi_s=1000$）**：暴跌至 **$-23.25\ \mathrm{dB}$**——越安静的环境，仅 $3^\circ$ 指向偏差越把人声杀成蚊子叫！
- **对角加载救场（$\varepsilon=100$）**：立刻把真说话人拉回 **$-1.12\ \mathrm{dB}$**！

![图197：MVDR vs MPDR 仅偏 3° 冰火对照与对角加载救场](../figures/fig197_mvdr_vs_mpdr_3deg_self_cancel.png)

> **怎么读图 197**：名义 $0^\circ$ 被强钉在 $0\ \mathrm{dB}$，红实线 30 dB 含目标 MPDR 在 $+3^\circ$ 真说话人处砸出 **$-23.25\ \mathrm{dB}$** 的刺刀深坑；蓝实线纯噪 MVDR 几乎水平贴着 $-0.03\ \mathrm{dB}$；绿虚线给 MPDR 加上对角加载 $\varepsilon=100$ 后成功拉回 $-1.12\ \mathrm{dB}$。

**10 行纯噪 MVDR vs 30 dB MPDR 自消对比微代码**，完整互动实验见[微玩具 Toy 06（MVDR vs MPDR 偏 3° 自消与加载救场）](../micro_toys/toy06_mvdr_self_cancel.py)：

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
# 亲手跑出 -0.03 dB vs -23.25 dB 刺刀深坑与病态近干扰零加载崩溃
python micro_toys/toy06_mvdr_self_cancel.py
python micro_toys/toy06_mvdr_self_cancel.py --break mpdr_3deg
python micro_toys/toy06_mvdr_self_cancel.py --break zero_loading
python micro_toys/toy06_mvdr_self_cancel.py --student
```

#### 对角加载（全书统一定义）与 LOCATA 实录对照

**对角加载**把估计协方差替换为 $\hat{\mathbf R}_{nn}+\varepsilon\mathbf I$：物理上等于假想每支麦叠了一层方差为 $\varepsilon$ 的虚拟独立白噪，重罚大范数权重，从而等价于施加白噪声增益下限 $G_{\mathrm{WNG}}\ge G_{\mathrm{WNG},\min}$。

由 Cox–Zeskind–Owen 对偶定理，约束激活时存在唯一正加载量 $\varepsilon^\star>0$（完整 KKT 证明见[进阶深度手册：Cox KKT 对偶](../deep-dives/doa-bf-advanced.md#sec-5-1)，闭式反推见 [E05-04](#e05-04)）。工程上统一使用尺度不变的**相对对角加载** $\alpha_{\mathrm{dl}}\ge 0$：

$$\hat{\mathbf R}_{nn,\mathrm{load}}=\hat{\mathbf R}_{nn}+\alpha_{\mathrm{dl}}\,\frac{\operatorname{tr}(\hat{\mathbf R}_{nn})}{M}\mathbf I.\tag{5-8}$$

![图96：MVDR 几何直觉——噪声白化椭圆与对角加载连续谱](../figures/fig96_mvdr_whitening_loading.png)

> **怎么读图 96**：(a) 白化 $\mathbf R_{nn}^{-1/2}$ 把拉长的有色干扰椭圆压回单位圆，使反变权重 $\tilde{\vec w}$ 与白化导向 $\tilde{\vec a}$ 共线；(b) 在 6 麦端射线阵上扫过 $\alpha_{\mathrm{dl}}\in[10^{-4},40]$，左端高 DI（$11.9\ \mathrm{dB}$）伴随深负 WNG（$-18.3\ \mathrm{dB}$），右端退回 DSB（WNG $+7.8\ \mathrm{dB}$、DI $3.1\ \mathrm{dB}$），绿色区间 $\alpha_{\mathrm{dl}}\approx 0.05$～$0.6$ 是工程兼顾甜点（评分均代回未加载物理协方差）。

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

工程失配主要有四类根源：**导向失配、有限快拍误差、相干强早反射与目标泄漏进 $\hat{\mathbf R}_{nn}$**。除固定相对对角加载式(5-8)外，四条进阶加固工具的完整凸优化证明均收归[进阶深度手册：鲁棒波束形成与 FIB](../deep-dives/doa-bf-advanced.md#sec-5-2)，此处总结核心思路与排障表：

1. **最差情况范数球 SOCP 与稳健 Capon（RCB）**（[Vorobyov 等, 2003](https://doi.org/10.1109/TSP.2002.806865)；[Li 等, 2003](https://doi.org/10.1109/TSP.2003.812831)）：在导向不确定球 $\|\vec e\|_2\le\varepsilon_a$ 内强制最坏响应不低于 $1$，经相位旋转化为凸二阶锥规划 $\min\vec w^H\hat{\mathbf R}_{nn}\vec w\ \text{s.t.}\ \operatorname{Re}(\vec w^H\vec a_0)\ge 1+\varepsilon_a\|\vec w\|_2$（名义响应垫高大于 1，手算见 [E05-13](#e05-13)），与 RCB 自适应加载解仅差正标量。
2. **特征空间投影（[Chang & Yeh, 1992](https://doi.org/10.1109/8.202711)）与空间谱积分重构（[Gu & Leshem, 2012](https://doi.org/10.1109/TSP.2012.2194289)）**：前者把名义导向投影到主导信号加干扰子空间抑噪，后者挖除目标扇区后沿补集积分重构纯净 $\hat{\mathbf R}_{nn}$ 防止自消。
3. **宽带频率不变波束形成（FIB）**：固定孔径主瓣宽度随频率成反比收窄，导致偏轴低通声染色。可通过连续孔径缩放（Ward–Kennedy–Williamson 原理）或带 WNG 下限的 SOCP 方向图匹配消除声染色，但在低频 $D/\lambda\lesssim 0.5$ 下受物理孔径硬边界制约，必须在放宽主瓣与让渡 WNG 间折中。

| 现场症状 | 主因 | 首选方案 | 备选/联合 |
|---|---|---|---|
| DOA 偏差导致目标衰减 | 导向失配 | 相对对角加载 / SOCP / RCB | 导数约束 LCMV（§5.5）展宽平顶 |
| 噪声段混入人声后发闷自消 | 目标泄漏 | 改进 SPP 门控或 DNN 掩码（§5.9） | 谱积分协方差重构 / 特征投影 |
| 少快拍求逆发散、底噪飙升 | 估计病态 | 加大 $\alpha_{\mathrm{dl}}$ + 帧间平滑 | 减少硬约束或回退 DSB |

<a name="sec-5-4"></a>

### 5.4 超指向与差分麦克风阵列：MVDR 在弥散噪声下的特例

刚才我们推出了通用的 MVDR 式(5-7)。现在看一个极其重要的特例：在耳机、智能眼镜等厘米级小设备上，房间里的晚期混响在低频表现为高度相关的球面弥散噪声（$\mathbf R_{nn}=\phi_d\mathbf\Gamma$）。直接把 $\mathbf R_{nn}=\mathbf\Gamma$ 代入式(5-7)，就得到最大化弥散场指向性指数（DI）的**超指向波束形成器（Superdirective Beamformer）**：

$$\vec w_{\mathrm{SD}}=\frac{\mathbf\Gamma^{-1}\vec a}{\vec a^H\mathbf\Gamma^{-1}\vec a}.\tag{5-9}$$

为什么把超指向放在 MVDR 之后才一目了然？因为在低频小间距极限（$d/\lambda\to 0$）下，$[\mathbf\Gamma]_{ij}=\operatorname{sinc}(2fd_{ij}/c)\to 1$，整个噪声协方差矩阵逼近秩一奇异阵 $\vec 1\vec 1^\top$！式(5-9)为了抵消几乎同相的弥散噪声，被迫给相邻通道施加幅值巨大的正负反相权重——弥散噪声是抵消掉了，但各麦互不相关的电子白噪却按权重平方急剧放大，导致 **WNG 瞬间崩塌成深负分贝**！

**Uzkov 定理（1946）与 WNG–DI 跷跷板**：在 $d/\lambda\to 0$ 端射方向（$\theta_0=\pm 90^\circ$），$M$ 元等距线阵的最大弥散指向因数趋近于 $Q_{\max}=M^2$，即 $\mathrm{DI}_{\max}=20\log_{10}M$（如 2 麦达 $6.02\ \mathrm{dB}$）；正横方向因目标与同相弥散噪声重叠，对称 2 麦仅有 $Q=1$。图 198 与图 15 直观揭示了这一帕累托跷跷板：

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

| 一阶模式名称 | 延迟比 $\alpha$ | 零陷角 $\varphi_{\mathrm{null}}$ | 指向因数 $Q$ | $\mathrm{DI}$ | 优化准则 |
|---|---:|---:|---:|---:|---|
| 偶极子（Dipole） | $0$ | $90.0^\circ$ | $3$ | $4.77\ \mathrm{dB}$ | 侧向零陷 |
| **超心形（Hypercardioid）** | $1/3$ | $109.5^\circ$ | **$4$** | **$6.02\ \mathrm{dB}$** | 最大化球面 DI（达双麦 Uzkov 极限） |
| 超级心形（Supercardioid） | $1/\sqrt 3$ | $125.3^\circ$ | $3.73$ | $5.72\ \mathrm{dB}$ | 最大化前后半球功率比（$11.4\ \mathrm{dB}$） |
| 心形（Cardioid） | $1$ | $180.0^\circ$ | $3$ | $4.77\ \mathrm{dB}$ | 正后方单向宽零陷 |

![图145：一阶与二阶差分麦克风极坐标方向图族及低频均衡白噪声代价](../figures/fig145_dma_patterns_eq_cost.png)

> **怎么读图 145**：(a) 极坐标展示四种一阶与二阶心形方向图；(b) 均衡 $+6\ \mathrm{dB/oct}$（一阶）与 $+12\ \mathrm{dB/oct}$（二阶）低频滚降后，$d=1.5\ \mathrm{cm}$ 阵在 $200\ \mathrm{Hz}$ 处一阶 WNG 跌至 $-22.8\ \mathrm{dB}$、二阶跌至 $-47.4\ \mathrm{dB}$。

一阶 DMA 工程量产须紧盯三条物理红线：

- **$1/f^3$ 硅麦底噪反转**：$1/f^2$ 均衡增益叠乘硅麦低频 $1/f$ 闪烁噪，按[第 1 章 E01-11](01_problem-definition.md#e01-11) 算例，A 计权领先 $1.6\ \mathrm{dB}$ 的高闪烁噪硅麦装入 $1\ \mathrm{cm}$ 差分阵后反恶化约 $5\ \mathrm{dB}$；
- **近讲效应**：嘴距 $10\ \mathrm{cm}$ 时球面波幅度衰减 $1/r$ 在 $100\ \mathrm{Hz}$ 带来 $+9.3\ \mathrm{dB}$（心形）低音抬升；
- **密封垫圈漏气崩坏零陷**：$d=1\ \mathrm{cm}$ 在 $200\ \mathrm{Hz}$ 真实声程相移仅 $2.1^\circ$，垫圈微漏气引入 $+5^\circ$ 寄生相移即可让后向反比前向响出 $15.9\ \mathrm{dB}$，瞬间把心形麦倒挂成废阵（手算见 [E05-16](#e05-16)）。

<a name="sec-5-5"></a>

### 5.5 线性约束最小方差（LCMV）与多通道维纳滤波

当需要同时固定目标响应、已知干扰硬零陷或主瓣导数平坦时，将 $K_c$ 条线性约束按列拼成满列秩矩阵 $\mathbf C\in\mathbb C^{M\times K_c}$，把期望响应的**共轭**排成 $\vec f\in\mathbb C^{K_c}$，写成 $\mathbf C^H\vec w=\vec f$；指定复响应 $g_k=\vec w^H\vec c_k$ 须传 $f_k=g_k^*$（见 [E05-01](#e05-01)）。对实值拉格朗日函数求 Wirtinger 梯度置零并代回约束，导出 **LCMV 唯一闭式解**（$K_c=1$ 退化为 MVDR 式 5-7）：

$$\mathbf G=\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C,\qquad
\vec w_{\mathrm{LCMV}}=\mathbf R_{nn}^{-1}\mathbf C\mathbf G^{-1}\vec f.\tag{5-11}$$

每增加 1 条独立约束就消耗 1 个复自由度，仅剩 $M-K_c$ 维零空间用于自适应压噪。例如 3 麦线阵锁死 $0^\circ$ 目标为 $1$、$+30^\circ$ 干扰为 $0$ 后仍余 1 个自由度：当第 3 麦底噪飙升 $9$ 倍时，LCMV 自动压低第 3 麦权重，在严守双约束的同时将总输出噪声砍半（直降 $3.12\ \mathrm{dB}$）。

**一阶导数平坦约束（图 50）**：在对称三麦 $[-d,0,d]$（中心为相位原点）附加 $\vec a'(0)^H\vec w=0$，相当于把尖顶主瓣削成“平顶台地”。对 $\mathbf R_{nn}=\operatorname{diag}(1,2,4)$，单约束 MVDR $\vec w_V=[4,2,1]^\top/7$ 噪声最低（$0.571$），但留有非零一阶虚导数、误差按 $O(\phi^2)$ 增长；零导数 LCMV $\vec w_D=[4,5,4]^\top/13$ 强迫对称、将小偏角复响应误差压至 $O(\phi^4)$（失真降近 25 倍），代价是输出噪声略升至 $0.769$（[E05-14](#e05-14)）。

![图50：导数约束的局部复响应与噪声代价](../figures/fig50_derivative_constraints.png)

> **怎么读图 50**：(a) 零导数曲线（橙）紧贴实轴平缓左移，单约束（蓝）偏离即向下弯折；(b) 对数纵轴显示小偏角下 $\phi^4$ 相对 $\phi^2$ 低 2～3 个数量级；(c) 底部堆叠柱对比含噪总 MSE，直观展示“目标音色保真”与“噪声底抬升”的权衡。

**两项进阶结构提示 [★★ 进阶选读]**：第一，**平面阵克罗内克分解**——当矩形阵噪声协方差可分离 $\mathbf R_{nn}=\mathbf R_x\otimes\mathbf R_y$ 时，联合 MVDR 精确拆为 $\vec w_x\otimes\vec w_y$，但面对斜向点干扰会产生误伤旁向的“十字零陷槽”（完整证明与手算见 [E05-17](#e05-17)）。

第二，**双耳波束（BMVDR vs BLCMV）**——只保目标双耳声像的单约束 BMVDR 会让两耳权重共线、把所有干扰与背景噪声的耳间相干压成 $1$（听感塌缩成单声道）；**BLCMV**（[Hadad 等, 2016](https://sharongannot.group/wp-content/uploads/2021/04/2016030110.pdf)）以缩放因子 $\eta\in(0,1)$ 附加第二条约束，在衰减干扰 $20\log_{10}(1/\eta)\ \mathrm{dB}$ 的同时保留其双耳空间方位（[E05-18](#e05-18)～[E05-20](#e05-20)，穿戴应用见[第 14 章 §14.7](14_spatial-wearable-arrays.md#sec-14-7)）：

$$\vec w_e^H\vec a=a_e,\qquad \vec w_e^H\vec b=\eta b_e\qquad (e\in\{\mathrm{L},\mathrm{R}\}).\tag{5-12}$$

<a name="sec-5-5-1"></a>

#### 5.5.1 多通道维纳滤波（MWF / SDW-MWF）与秩一分解

MVDR 死守目标 $0\ \mathrm{dB}$ 无失真；但在极低信噪比频点，宁可让目标轻微衰减一点，也能换回大幅度降噪。**语音失真加权多通道维纳滤波（SDW-MWF，[Doclo 等, 2007](https://hal.science/hal-00499178v1/document)）**无需显式导向矢量，直接用参考麦选择向量 $\vec e_r$ 指定第 $r$ 支麦的干净目标声像 $\vec e_r^H\vec s$，用权衡系数 $\mu>0$ 联合最小化目标失真功率 $J_s=(\vec w-\vec e_r)^H\mathbf R_{ss}(\vec w-\vec e_r)$ 与输出噪声功率 $J_n=\vec w^H\mathbf R_{nn}\vec w$。对 $\vec w^*$ 求 Wirtinger 梯度置零可得：

$$\begin{aligned}
J(\vec w)&=J_s+\mu J_n,\\
\vec w_{\mathrm{SDW}}&=(\mathbf R_{ss}+\mu\mathbf R_{nn})^{-1}\mathbf R_{ss}\vec e_r.
\end{aligned}\tag{5-13}$$

当 $\mu=1$ 时即标准 MMSE **多通道维纳滤波（MWF）**；$\mu<1$ 偏保真，$\mu>1$ 偏猛降噪（奇异噪声边界见[附录 A E16-08](16_appendix-symbols-math.md#e16-08)）。当目标满足秩一模型 $\mathbf R_{ss}=\phi_s\vec a\vec a^H$（$a_r=1$）且 $\mathbf R_{nn}\succ\mathbf 0$ 时，对式(5-13)应用 Sherman–Morrison 引理，SDW-MWF 精确分解为 **无失真 MVDR 串联一级单通道标量维纳后置滤波**（令 $\mu\to 0^+$ 平滑收敛回 MVDR）：

$$q=\vec a^H\mathbf R_{nn}^{-1}\vec a,\qquad
G_\mu=\frac{\phi_s q}{\mu+\phi_s q},\qquad
\vec w_{\mathrm{SDW}}=G_\mu\vec w_{\mathrm{MVDR}}.\tag{5-14}$$

其中 $\xi_{\mathrm{out}}=\phi_s q$ 恰为 MVDR 输出端的先验信噪比！强混响导致 $\mathbf R_{ss}$ 满秩时不可套用式(5-14)，须直接解一般方程式(5-13)（见 [E05-11](#e05-11)）。

![图146：SDW-MWF 分解为 MVDR 级联单通道维纳后滤及失真权重 μ 权衡](../figures/fig146_sdw_mwf_decomposition.png)

> **怎么读图 146 与 $\mu$ 调音档位**：(a) 揭示秩一 SDW-MWF 等价于“级 1 MVDR 空域波束 + 级 2 单通道维纳后滤 $G_\mu$”；(b) 绘出语音失真与总抑噪帕累托曲线——在 $\xi_{\mathrm{out}}=1$（$0\ \mathrm{dB}$）处，$\mu=0.1$ 仅衰减 $-0.83\ \mathrm{dB}$（偏保真），$\mu=1$ 衰减 $-6.02\ \mathrm{dB}$（居中折中），$\mu=10$ 猛压 $-20.83\ \mathrm{dB}$（强降噪但人声易发闷）。

<a name="sec-5-5-2"></a>

#### 5.5.2 Frost 时域约束波束形成 [★★ 进阶选读]

若硬件不容忍 STFT 帧延迟，**Frost 算法（[Frost, 1972](https://doi.org/10.1109/PROC.1972.8817)）**直接在时域预对齐后的 $M$ 路 $J$ 抽头 FIR 上运行约束投影 LMS。

取块对角约束阵 $\mathbf C=\mathbf I_J\otimes\vec 1_M$、静态特解 $\vec w_q=\mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$ 与零空间投影阵 $\mathbf P=\mathbf I_{MJ}-\mathbf C(\mathbf C^H\mathbf C)^{-1}\mathbf C^H$，每步先走无约束梯度再重投影防舍入漂移；均值收敛步长需满足 $0<\mu_{\mathrm{step}}<2/\lambda_{\max}(\mathbf P\mathbf R_{xx}\mathbf P)$（手算见 [E05-06](#e05-06)）：

$$\vec v[l]=\vec w[l]-\mu_{\mathrm{step}}\vec x[l]y^*[l],\qquad
\vec w[l+1]=\mathbf P\vec v[l]+\vec w_q.\tag{5-15}$$

<a name="sec-5-6"></a>

### 5.6 广义旁瓣对消器（GSC）：约束下的自适应对消

**广义旁瓣对消器（GSC，[Griffiths & Jim, 1982](https://doi.org/10.1109/TAP.1982.1142739)）**把带约束 LCMV 无损改写成“空间版主动降噪耳机”：上支路用固定权重 $\vec w_q$（$\mathbf C^H\vec w_q=\vec f$）拾取目标加旁瓣干扰 $d$；下支路用满足正交阻塞 $\mathbf C^H\mathbf B=\mathbf 0$ 的**阻塞矩阵 $\mathbf B$**（常用相邻差分、酉 QR 或自适应阻塞矩阵 ABM）把目标人声挡在门外，只抽出纯净干扰参考 $\vec u=\mathbf B^H\vec x$，再经无约束自适应滤波器 $\vec h$ 合成干扰副本从上支路精准减掉！

![图17 GSC 结构](../figures/fig17_gsc.png)

对**任意有限** $\vec h$，GSC 总等效权重在结构上恒满足线性约束，且在 $\mathbf R_{nn}\succ\mathbf 0$ 与满零空间前提下，下支路维纳最优解 $\vec h_{\mathrm{opt}}=(\mathbf B^H\mathbf R_{nn}\mathbf B)^{-1}\mathbf B^H\mathbf R_{nn}\vec w_q$ 对应的稳态等效权重**与 LCMV / MVDR 逐元素完全相等**（[Breed & Strauss, 2002](https://doi.org/10.1109/LSP.2002.800506)；核验见 [E05-05](#e05-05)）：

$$\begin{aligned}
d&=\vec w_q^H\vec x,\qquad \vec u=\mathbf B^H\vec x,\qquad
e=d-\vec h^H\vec u=(\vec w_q-\mathbf B\vec h)^H\vec x,\\
\vec w&=\vec w_q-\mathbf B\vec h,\qquad
\mathbf C^H\vec w=\mathbf C^H\vec w_q-(\mathbf C^H\mathbf B)\vec h=\vec f.
\end{aligned}\tag{5-16}$$

#### 算例 5-3 与 2 麦 GSC 目标泄漏透视（图 199）

在半波长双麦上，设 $0^\circ$ 目标为 $\vec a_0=[1,1]^\top$、$60^\circ$ 干扰为 $\vec a_{60}\approx[1,-0.913+0.409\mathrm j]^\top$，取 $\vec w_q=[0.5,0.5]^\top$、$\mathbf B=[1,-1]^\top$：上支路泄漏 $g_u\approx 0.044+0.204\mathrm j$，下支路挡死目标（$\mathbf B^H\vec a_0=0$）并抽出强干扰 $g_\ell\approx 1.913-0.409\mathrm j$。维纳最优对消权重与在线复数 NLMS 更新分别为

$$h_{\mathrm{opt}}=\frac{\mathbb{E}[ud^*]}{\mathbb{E}[|u|^2]}=\frac{g_u^*}{g_\ell^*}\approx -0.107\mathrm{j},\tag{5-17}$$

$$\Delta h_l=\mu_{\mathrm{step}}\frac{u_l e_l^*}{|u_l|^2+\varepsilon},\qquad h_{l+1}=h_l+\Delta h_l.\tag{5-18}$$

**GSC 的阿喀琉斯之踵——目标泄漏自消**：一旦说话人偏离准星（如偏 $15^\circ$），两麦人声不再相等，部分人声就会穿过阻塞支路 $u=x_1-x_2$ 漏进下支路！自适应滤波器 $\vec h$ 分不清漏进来的是人声还是干扰，立刻调权重把它从上支路一并减掉（图 199）。因此实用 GSC 必须配齐三道护栏：① 高语音存在概率时段**冻结 $\vec h$ 更新**（试听见 [E05-10](#e05-10)）；② 权重范数限幅防爆炸；③ 引入自适应阻塞矩阵（ABM）追踪真实房间传递函数。

![图199：2 麦 GSC 内部信号流透视与失配目标泄漏自消对照](../figures/fig199_gsc_two_mic_xray.png)

> **怎么读图 199**：(a) 2 麦 GSC 内部透视——准星 $0^\circ$ 时 $s_1=s_2$，下路阻塞输出 $u=x_1-x_2$ 零人声；偏 $15^\circ$ 时人声漏进下路被自适应滤波器 $\vec h$ 当干扰减掉。(b) 实算柱图对照：准星 $0^\circ$（绿柱）保住 `0.0 dB` 目标同时压低干扰 `−12.5 dB`；偏 $15^\circ$（红斜纹柱）让目标语音自己被削掉 `−2.3 dB`。

<a name="sec-5-7"></a>

### 5.7 后置滤波：从单通道 SPP 到神经掩码的桥梁

空间波束受限于阵元数与低频孔径，输出端仍残留弥散噪与晚期混响。**后置滤波**接在波束输出之后，对每个时频格乘上实数非负增益 $G[k,\ell]$，按噪声估计思路分为三条经典路线：

| 路线 | 代表文献 | 核心做法与边界 |
|---|---|---|
| **Zelinski 互谱** | [Zelinski, 1988](https://doi.org/10.1109/ICASSP.1988.197172) | 预对齐通道自谱减互谱 $A-C$ 估独立噪并乘 $\|\vec w\|_2^2$；低频正相关弥散噪会低估残噪（[E05-07](#e05-07)） |
| **McCowan 修正** | [McCowan & Bourlard, 2003](https://doi.org/10.1109/TSA.2003.818212) | 除以 $1-\Gamma_{12}$ 修正弥散相关性；极低频 $\Gamma_{12}\to 1$ 处分母趋零须设下限保护 |
| **LSA / OM-LSA** | [Ephraim & Malah, 1985](https://doi.org/10.1109/TASSP.1985.1164550)；[Cohen & Berdugo, 2001](https://israelcohen.com/wp-content/uploads/2018/05/sp_Nov2001.pdf) | 对数谱幅度准则 + 逐格语音存在概率 $p_s$ 几何组合，大幅减轻音乐噪声 |

现代校正后的 Zelinski 输出端残余噪声功率估计（$M\ge 2$）为

$$\begin{aligned}
A&=\frac{1}{M}\sum_{i=1}^M\Phi_{ii},\qquad
C=\frac{2}{M(M-1)}\sum_{1\le i<j\le M}\operatorname{Re}\Phi_{ij},\\
\hat\phi_{n,\mathrm{in}}&=A-C,\qquad
\hat\Phi_{n,\mathrm{out}}=\hat\phi_{n,\mathrm{in}}\|\vec w\|_2^2.
\end{aligned}\tag{5-19}$$

<a name="sec-5-7-1"></a>

#### 5.7.1 逐时频点语音存在概率（SPP）与 MCRA

帧级 VAD 只能输出整帧 $0/1$ 硬开关，**语音存在概率（SPP）**在每个时频格 $[k,\ell]$ 给出连续软概率。**最小值控制递归平均（MCRA，[Cohen & Berdugo, 2002](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Jan2002.pdf)）**追踪各频点滑窗功率最小值导出门控语音存在概率 $p_n[k,\ell]$（注意：$p_n\to 1$ 表示有语音、冻结底噪更新，不要与噪声概率写反），递推更新波束输出端残余噪声谱 $\hat\lambda_d[k,\ell]$（规范 N4）：

$$\begin{aligned}
\tilde\alpha_d[k,\ell]&=\alpha_d+(1-\alpha_d)\,p_n[k,\ell],\\
\hat\lambda_d[k,\ell+1]&=\tilde\alpha_d[k,\ell]\hat\lambda_d[k,\ell]
+\big(1-\tilde\alpha_d[k,\ell]\big)|Y[k,\ell]|^2.
\end{aligned}\tag{5-20}$$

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

**自然衔接到神经网络掩码**：无论是 MCRA 的 $p_n[k,\ell]$ 还是 OM-LSA 的 $p_s[k,\ell]$，本质上都是在用传统单通道能量统计预测“每个时频格是语音还是噪声”——一旦面对非平稳干扰人声，这种能量概率极易误判。如果我们把这块“时频标注员”直接交给深度神经网络，把学出来的软掩码反哺回 §5.3 MVDR 估计纯净 $\hat{\mathbf R}_{nn}$ 与 $\hat{\mathbf R}_{ss}$，就走通了现代工业界最主流的**神经掩码混合波束**（§5.9）！

<a name="sec-5-8"></a>

### 5.8 球谐域三维波束形成（延伸指针）

当麦克风布置在刚性球壳表面以追求三维全空间无镜像、旋转不变波束时，需将声压场投影到球谐函数正交基 $Y_l^m(\Omega)$。$N$ 阶球阵在任意指向均可达到与 §5.4 Uzkov 定理同源的最大指向因数 $Q_{\max}=(N+1)^2$，但须配合 Tikhonov 径向正则化解低频 $(\kappa R)^{-2l}$ 底噪悬崖。

为保持本章主干连贯，球谐坐标系换算、开球/刚性球径向权重、一阶全景声（FOA / ACN / SN3D）编码与头部追踪逆旋转统一收归 **[第 14 章 §14.2～§14.4](14_spatial-wearable-arrays.md#sec-14-2)** 与 **[附录 C §18.6](18_appendix-advanced-math.md#sec-18-6)**（正四面体 4 麦采样条件数核验见章末 [E05-09](#e05-09)）。下面顺着 §5.7 的 SPP 思路，直接进入深度神经网络掩码波束形成。

<a name="sec-5-9"></a>

### 5.9 深度神经网络（DNN）掩码波束形成

**掩码统计混合波束形成（Mask-based Beamforming）**完美结合了深度学习的非平稳感知力与解析波束的低失真物理边界：神经网络不直接改写波形，只担任“智能时频标注员”，预测实数非负软掩码 $m_s[k,\ell], m_n[k,\ell]\in[0,1]$；再用掩码加权多麦快拍汇总空间协方差，交由解析 MVDR / Souden / GEV 输出线性低失真语音（图 97）。

![图97：神经时频掩码导引解析波束形成（混合架构桥）](../figures/fig97_mask_guided_beamforming.png)

固定频点 $k$，记类别 $c\in\{s,n\}$ 的掩码权重和 $W_c=\sum_\ell m_c[k,\ell]$ 与正保护地板 $\varepsilon>0$。实数非负掩码保证了半正定性，流式场景可改用带遗忘因子 $\lambda_{\mathrm{f}}$ 的因果递推（边界见 [E05-12](#e05-12)），批处理掩码空间协方差矩阵写为：

$$D_c=\max(W_c,\varepsilon),\qquad
\mathbf Q_c=\sum_\ell m_c[k,\ell]\vec x[k,\ell]\vec x^H[k,\ell],\qquad
\hat{\mathbf R}_{cc}=\mathbf Q_c/D_c.\tag{5-24}$$

<a name="sec-5-9-1"></a>

#### 5.9.1 实用 RTF 估计（CS vs CW）与 Souden MVDR / GEV-BAN 统一

拿到 $\hat{\mathbf R}_{xx},\hat{\mathbf R}_{ss},\hat{\mathbf R}_{nn}$ 后，混响房间中不依赖几何角度的三大主力求解路线构成了全章代数统一的高潮：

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

**五路波束形成器的惊人代数统一**：在秩一目标模型 $\mathbf R_{ss}=\phi_s\vec b\vec b^H$（$q_b=\vec b^H\mathbf R_{nn}^{-1}\vec b$）下，**MVDR、MPDR、GSC、Souden MVDR、GEV 与秩一 SDW-MWF 全部共线于同一最优空间方向 $\mathbf R_{nn}^{-1}\vec b$**，拥有完全相同的最大窄带输出 SNR，只差逐频标量后滤！

**“同步秒表”直觉——为何工业界偏爱 Souden / CW-MVDR 而慎用裸 GEV-BAN？** 把数百个频点想成数百位合奏乐手。**Souden MVDR**（自动挂上参考麦共轭 $b_r^*$，既免除以 $b_r$ 防零点爆炸，又将所有频点对齐到同一只“参考麦秒表”）完整保住幅度与跨频相位；而 **GEV-BAN** 的实系数 $g_{\mathrm{BAN}}>0$ 只拉平了各频点响度（幅度），却保留了逐频任意相位旋转 $e^{\mathrm j\varphi_c}$，相当于每位乐手各自乱拨秒表起点——逐频功率和 SNR 全对，合成时域波形却已面目全非（图 68，且无法靠全局纯延迟补偿，证明见 [E05-15](#e05-15)）。

| 掩码波束形态 | 秩一闭式权重 | 对参考声像 $b_r S$ 响应 | 跨频幅相保真 |
|---|---|---|---|
| 裸 GEV | $c\,\mathbf R_{nn}^{-1}\vec b$ | 任意复数 | 幅度与相位均逐频失真 |
| GEV-BAN（式 5-26） | $e^{\mathrm j\varphi_c}\frac{\mathbf R_{nn}^{-1}\vec b}{q_b}\frac{\|\vec b\|_2}{\sqrt M}$ | 模长归一，留任意相位 $e^{-\mathrm j\varphi_c}$ | 恢复幅频响应，不保参考相位 |
| **CW-RTF / Souden MVDR** | $\frac{b_r^*\mathbf R_{nn}^{-1}\vec b}{q_b}$ | **精确为 $1$** | 完整保住参考麦幅度与相位（Souden 满秩失效，见 [E05-11](#e05-11)） |
| 秩一 SDW-MWF（式 5-14） | $G_\mu\vec w_{\mathrm{MVDR}}$ | 实数维纳收缩 $G_\mu\in(0,1)$ | 无额外相偏，最小化加权 MSE |

![图68：同功率的两频分量与参考波形](../figures/fig68_phase_reference.png)

> **怎么读图 68**：保持 $500\ \mathrm{Hz}$ 不动、仅把 $1500\ \mathrm{Hz}$ 权重乘 $-1$（红）或 $+\mathrm j$（绿），三种波形平均功率全等于 $0.010$，波形却彻底畸变（相对参考 MSE 分别为 $0.000, 0.020, 0.010$），印证跨频相位参考对齐的必要性。

**神经空间滤波演进速览**：从“掩码 + 解析波束”（Heymann 2016 / Erdogan 2016）走向神经权重预测（FaSNet / EaBNet）、频时联合非线性滤波（FT-JNF，[Tesch & Gerkmann, 2023](https://doi.org/10.1109/TASLP.2022.3221046)）、全带—子带映射（TF-GridNet，[Wang 等, 2023](https://doi.org/10.1109/TASLP.2023.3304482)）及流式窄带—跨带架构（SpatialNet，[Quan & Li, 2024](https://doi.org/10.1109/TASLP.2024.3357036)），全神经端到端方案上限更高，但放弃了硬性无失真与 WNG 解析界；在跨阵列泛化与 ASR 低畸变要求下，**“因果神经掩码 + CW / Souden MVDR + WNG 保护”**仍是工业首选。

<a name="sec-5-9-2"></a>

#### 5.9.2 可执行基线与上线检查

本书第 5 章纯 NumPy 教学基线实现了 DSB、弥散相干阵、相对加载 MVDR / 超指向、LCMV、GSC 与 Wiener 后滤，全线统一 $y=\vec w^H\vec x$ 与 `(通道, 频点, 帧)` 轴序（对接第 8 章 `(频点, 通道, 帧)` 须先转置前两轴），内部全部用线性方程组求解并拦截奇异或非厄米输入。

上线状态机与对接开源库须核查三点：① **空掩码与病态回退**：持续监控条件数与 $\mathrm{WNG}_{\mathrm{dB}}$，空掩码或双讲突变时无咔嗒声回退至上一组有效权重或 DSB；② **开源接口口径**：核验第三方 BAN 是否漏掉 $1/\sqrt M$ 缩放、SDW-MWF 是否写死秩一迹公式（强混响满秩须解全矩阵式 5-13）；③ **区分增强波形与成像热力图**：Acoular 等声学成像库（第 12 章）输出的是空间声功率图而非可播放语音。

<a name="sec-5-10"></a>

### 5.10 波束形成算法总对比

下表把全章主流波束形成方法按优化目标、统计先验、保真条件与典型失效模式统一对照：

| 方法 | 优化准则 | 所需先验/统计 | 目标保真与延迟 | 主要失效模式 |
|---|---|---|---|---|
| **DSB** | 对齐后等权平均 | 导向矢量 | 零收敛延迟，WNG 达上限 $M$ | 低频波束胖、无零陷、混叠 |
| **MVDR / 加载 MVDR** | $\vec w^H\vec a=1$ 下最小残噪 | 纯噪 $\mathbf R_{nn}$、导向/RTF | 保参考相位；需协方差平滑 | 协方差病态、失配、目标泄漏自消 |
| **超指向 / DMA** | 弥散场最大化 DI | 几何、$\mathbf\Gamma$ 或延迟比 | 离线预计算 / 亚毫秒低延迟 | 低频 WNG 暴跌、硅麦 $1/f^3$ 与垫圈漏气 |
| **LCMV** | 多线性约束最小残噪 | $\mathbf R_{nn}$、$\mathbf C,\vec f$ | 可控多零陷、平顶与双耳比 | 约束耗尽自由度、模型失配 |
| **GSC** | 零空间无约束自适应 | $\vec w_q$、阻塞阵 $\mathbf B$ | 时域低延迟，稳态等价 LCMV | 目标泄漏进下支路引发自消 |
| **MWF / SDW-MWF** | 最小化 $J_s+\mu J_n$ | $\mathbf R_{ss},\mathbf R_{nn}$、参考麦 | $\mu$ 连续折中，无额外相偏 | 统计失配、$\mu$ 过大发闷 |
| **掩码 + MVDR** | DNN 估 SCM + 解析求解 | 训练掩码 + 多麦谱 | CW/Souden 完整保相，低 ASR 畸变 | 掩码泄漏、域外阵列失配 |
| **全神经空谱滤波** | 损失驱动端到端映射 | 训练数据与固定几何 | 视帧前瞻，无硬解析边界 | 域外几何泛化、NPU 算力约束 |

以参考麦 $\vec e_r$ 为基准，定义线性波束的**噪声降低量**：

$$\mathrm{NR}_{\mathrm{ref}}=10\log_{10}\frac{\vec e_r^H\mathbf R_{nn}\vec e_r}{\vec w^H\mathbf R_{nn}\vec w}.\tag{5-27}$$

汇报 $\mathrm{NR}_{\mathrm{ref}}$ 时务必同时汇报真实目标增益与输出 SINR，防止靠整体缩权重虚抬降噪分贝。

#### 同输入算例：零陷、WNG 与目标损伤

在四麦 ULA（$x=[0,4,8,12]\ \mathrm{cm}$、$f=2\ \mathrm{kHz}$）上，名义指向 $0^\circ$、**真实目标偏至 $10^\circ$**（功率 $1$）、干扰在 $40^\circ$（功率 $10$）、单麦白噪 $1$（单麦输入 SINR 为 $-10.41\ \mathrm{dB}$）。四法共用精确 $\mathbf R_{in}=10\vec a_{40}\vec a_{40}^H+\mathbf I_4$ 并按式(5-28)统一评分：

$$P_s=|\vec w^H\vec a_{10}|^2,\qquad
P_{in}=10|\vec w^H\vec a_{40}|^2+\|\vec w\|_2^2,\qquad
\mathrm{SINR}_{\mathrm{out}}=10\log_{10}(P_s/P_{in}).\tag{5-28}$$

| 方法 | $10^\circ$ 真实目标增益 | $40^\circ$ 干扰响应幅度 | 名义 WNG | 输出 SINR |
|---|---:|---:|---:|---:|
| DSB | $-0.35\ \mathrm{dB}$ | $0.524$ | $+6.02\ \mathrm{dB}$ | $-5.12\ \mathrm{dB}$ |
| MVDR | $-1.90\ \mathrm{dB}$ | $0.018$ | $+4.70\ \mathrm{dB}$ | **$+2.76\ \mathrm{dB}$** |
| 加载 MVDR（$\alpha_{\mathrm{dl}}=1$） | $-1.46\ \mathrm{dB}$ | $0.153$ | $+5.27\ \mathrm{dB}$ | $+1.28\ \mathrm{dB}$ |
| LCMV（$40^\circ$ 硬零陷） | $-1.96\ \mathrm{dB}$ | $0$ | $+4.63\ \mathrm{dB}$ | $+2.66\ \mathrm{dB}$ |

四行数字浓缩了全章权衡：MVDR 将 SINR 狂提超 $13\ \mathrm{dB}$，但陡峭主瓣令 $10^\circ$ 失配目标衰减 $1.90\ \mathrm{dB}$；LCMV 硬置零多耗白噪余量，SINR 反略逊 MVDR；对角加载换回更高 WNG 与更轻目标损伤，代价是零陷变浅。

<a name="sec-5-10-1"></a>

#### 5.10.1 延伸阅读：Kumatani 等的远场语音阵列处理综述

推荐精读 Kumatani、McDonough 与 Raj 的经典综述（*IEEE SPM*, 2012, [DOI](https://doi.org/10.1109/MSP.2012.2205285)）。该文在 $T_{60}\approx 525\ \mathrm{ms}$ 房间重放 TIMIT 的实测有力印证了前文规律：直径仅 $8.4\ \mathrm{cm}$ 的 32 麦刚性球阵在 $28^\circ$ 与 $68^\circ$ 的词错率（WER）稳守 $10.2\%$ 与 $9.7\%$；而 $1.26\ \mathrm{m}$ 长的 64 麦线阵在 $28^\circ$ 虽达 $9.3\%$，一到近端射 $68^\circ$ 就因投影孔径缩水退化至 $12.8\%$。同时牢记，前端 SNR 提高并不自动等价于后端识别率改善，前后端须联合验收。

> **本章小结与跨章接力棒**：DSB 守住白噪上限 $M$；MVDR 借 $\mathbf R_{nn}^{-1}$ 白化干扰挖深零陷，并用对角加载挡住含目标 MPDR 失配自消；超指向与 DMA 是弥散噪特例，需严守 WNG 与气密配对底线；LCMV、SDW-MWF 与 GSC 分别解决多约束、失真折中与在线无约束自适应；后置滤波 SPP 与神经掩码将物理波束推向复杂非平稳声场。带着这套空域滤波底座，下一章[第 6 章（声学回声消除）](06_aec.md)将直面最棘手的强近端干扰——设备自身扬声器的回声（AEC）。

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

> 📄 本篇信息：配图 15 张 ｜ [回首页](00_overview.md)
