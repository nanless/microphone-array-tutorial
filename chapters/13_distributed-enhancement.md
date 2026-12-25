🌐 **简体中文** ｜ [English](../chapters_en/13_distributed-enhancement.md)

> **第 13 章 · 扩展专题Ⅱ（分布式协同增强）** ｜ [首页导读](00_overview.md) ｜ 上一篇：[第 12 章](12_acoustic-imaging.md) ｜ 下一篇：[第 14 章](14_spatial-wearable-arrays.md) ｜ 按需速查：[附录 A 符号表](16_appendix-symbols-math.md) · [附录 C 进阶数学](18_appendix-advanced-math.md)

---

## 第 13 章：分布式麦克风协同增强

> **双轨阅读提示**：本章无标小节构成核心主干，顺着“集中式 MWF → 压缩投影与无损条件 → 白噪与相关噪手算 → 顺序 DANSE → 带宽/时钟/丢包落地”走完全程。标有 `[★★ 进阶选读]` 或 `[★★★ 专题深化]` 的小节收拢了分块顺序收敛证明、基底对齐与稀疏异步反例、白化 GEVD、DASF 统一框架与 TI-dMWF，首遍可跳过，按需深入。

<a name="sec-13-1"></a>

### 13.1 多个节点为何要交换声音

#### 先确定协作的输出目标

想象一张长会议桌上摆着两台拾音设备，每台各有两支麦克风：第一台紧挨主讲人，第二台靠近空调出风口或投影仪风扇。从信号处理的角度看，远端设备的录音有两种协作价值——它可能更靠近目标说话人，提供高信噪比的语音观测；也可能紧挨干扰源，为本地设备提供纯净的噪声参考。

如果只凭音量大小“挑最响的一台设备拾音”，就会丢弃另一台设备的空间降噪能力。反过来，若让每台设备各自跑完语音识别再拼合文字，则会彻底放弃跨设备麦克风之间的波形级相位协同。

本章聚焦**波形级分布式协同增强**。在无线声学传感器网络（WASN）中，每个节点保留自身的全部本地麦克风信号，同时接收其他节点广播过来的少数几路线性压缩流，在本地融合输出各自的增强波形。

![图111：分布式声学网络（WASN）与 DANSE 压缩广播拓扑对比](../figures/fig111_wasn_danse_topology.png)

读图 111 可以直观把握分布式协同与集中式架构的分水岭：

- **子图 (a) 集中式原始回传**。每个节点将全部 $M_u$ 路原始音频送往融合中心（FC）。在各路采样率和样本位宽相同的情况下，音频数据率与总通道数 $\sum_u M_u$ 成正比。
- **子图 (b) DANSE 压缩广播**。每个节点先把本地 $M_u$ 路麦克风信号线性浓缩成少数 $Q$ 路压缩音频流（后文 §13.5 记作 $\vec z_u = \mathbf F_u^H\vec x_u$）向其他节点广播，再用本地原始通道和收到的压缩流估计自己的目标。若采样率和位宽与原始流相同，节点 $u$ 发出的音频数据率是原来的 $Q/M_u$，实际空口占用还取决于广播方式、协议开销和重传。在参考目标共享低维子空间、统计量与更新方式满足[§13.10](#sec-13-10)条件时，顺序 DANSE 可达到与各节点对应的集中式多通道维纳滤波（MWF）解。

不同节点通常希望恢复各自位置听到的目标声像，例如双耳助听器左右耳节点需要保留各自的头相关双耳线索，因此各节点的最优输出波形不必逐点相同。要想把这一机制说清，必须把“通信压缩丢掉了哪些维度”“各节点以哪一路声像为参考”以及“时钟与广播滤波器何时变化”纳入同一套数学模型。

[第 10 章 §10.2](10_engineering-practice.md#sec-10-2)已从系统工程角度梳理了跨设备时钟偏移、采样同步与缓冲架构。本章深入算法核心，循序回答四个问题：只传少数压缩流时，满足何种条件仍能达到集中式全阵列最优估计？各节点如何在不知全局统计时交替逼近最优广播？多声源与非全连接拓扑怎样约束广播维数？落到有限帧长、16 位量化、采样率偏移与无线丢包时，又该如何转换统计坐标并如实评分？

| 协作层级 | 节点间主要交换什么 | 输出形态与核心限制 |
|---|---|---|
| 集中式全通道增强 | 全部原始多通道波形，或等价的全局互谱统计量 | 由单一融合中心集中求解，要求高带宽回传且各路采样时刻严格对齐 |
| 最佳通道/设备选择 | 语音质量评分与被选中节点的音频流 | 直接输出单台较优设备音频，无法利用其余落选节点的空间孔径对消干扰 |
| 波形级分布式增强 | 经本地线性压缩的少数几路波形/短时复谱及状态信息 | 各节点独立解算自身参考目标的增强波形，须满足压缩子空间与采样同步条件 |
| 识别文本后融合 | 词元序列、置信度分数与说话人时间戳 | 仅输出合并后的转写文本，不再生成跨设备协同降噪后的可听语音波形 |

#### 本篇的术语与先修内容

本章核心术语与缩写整理如下表，阅读推导时可随时回查：

| 缩写 | 中文名与英文全称 | 在本章中的作用 |
|---|---|---|
| WASN | 无线声学传感器网络（Wireless Acoustic Sensor Network） | 由多个自带麦克风阵元、本地处理器与通信链路的拾音节点组成的协作网络 |
| LMMSE | 线性最小均方误差（Linear Minimum Mean-Squared Error） | 在给定观测的线性组合空间内，使目标声像均方估计误差最小的统计准则 |
| MWF | 多通道维纳滤波（Multichannel Wiener Filter） | 利用多通道混合观测二阶统计量，按 LMMSE 准则估计指定参考通道的目标声像 |
| DANSE | 分布式自适应节点特定信号估计（Distributed Adaptive Node-specific Signal Estimation） | 让各节点交替或同步更新本地估计权重与对外广播压缩滤波器的经典分布式算法 |
| TI | 拓扑无关（Topology Independent） | 指脱离全连接广播假设，在树形或连通图上通过多跳聚合传播实现协同的扩展方案 |
| GEVD | 广义特征值分解（Generalized Eigenvalue Decomposition） | 在噪声协方差白化度量下提取低秩目标语音子空间，抑制小快拍协方差估计误差 |
| WOLA | 加权重叠相加（Weighted Overlap-Add） | 将时域流分帧加窗变换至频域滤波，再经逆变换加合成窗重叠拼回连续波形的时频框架 |
| SRO | 采样率偏移（Sampling Rate Offset） | 不同拾音节点独立晶振之间的相对采样时钟速率偏差（常以百万分比 $\mathrm{ppm}$ 计） |

阅读本章前，建议先温习[第 5 章 §5.5.1 多通道维纳滤波（MWF）](05_beamforming.md#sec-5-5-1)，复内积、厄米正定矩阵与广义特征值可回看[第 0 章 §0.2.5](00_math-foundations.md#sec-0-2-5) 与[§0.3](00_math-foundations.md#sec-0-3)及[附录 A §16.3](16_appendix-symbols-math.md#sec-16-3)。

为先把“压缩成一路广播为何可以不损性能”的几何直觉立稳，§13.2～§13.11 先从同步采样下的单频点、已知精确二阶统计起步。看清子空间压缩与迭代收敛的本质后，再由 §13.12～§13.15 依次展开低秩子空间估计、WOLA 三时钟时序、带宽算力预算以及采样率偏移与丢包恢复。

<a name="sec-13-2"></a>

### 13.2 把本地观测与节点参考分别写出来

#### 全局列向量按节点分块

设网络共有 $U$ 个协作节点，第 $u$ 个节点配有 $M_u$ 支本地麦克风（$u = 1, \ldots, U$），全网总阵元数为 $M = \sum_{u=1}^U M_u$。固定频点 $k$，记第 $\ell$ 帧节点 $u$ 的本地频域观测为列向量 $\vec x_u[k, \ell] \in \mathbb{C}^{M_u \times 1}$。

将全网 $U$ 个节点的本地观测纵向拼接，得到 $M$ 维全局观测向量 $\vec x \in \mathbb{C}^{M \times 1}$。先考察单个潜在目标声源标量 $s$ 的接收模型（下文省去固定的 $[k, \ell]$ 索引）：

$$\begin{gathered}
\vec x=[\vec x_1^\top,\ldots,\vec x_U^\top]^\top,\\
\vec x=\vec a s+\vec n,\qquad d_u=c_u s.
\end{gathered}\tag{13-1}$$

式中 $s \in \mathbb{C}$ 为该频点的干源复系数，$\vec a \in \mathbb{C}^{M \times 1}$ 是从声源到全网 $M$ 支麦克风的声学传递向量，$\vec n \in \mathbb{C}^{M \times 1}$ 是全网加性噪声向量。

式(13-1)右侧的 $d_u = c_u s$ 定义了**节点 $u$ 希望恢复的专属目标参考信号**，其中标量 $c_u \in \mathbb{C}$ 为节点 $u$ 选定的参考声学响应。工程上常把节点 $u$ 自身的某支麦克风（全局下标记作 $r_u$）设为参考麦，此时 $c_u = a_{r_u}$，目标是完整保留到达第 $r_u$ 支麦的真实幅相声像，同时滤除叠加噪声 $n_{r_u}$。

全章沿用本书前向傅里叶核 $e^{-\mathrm{j}2\pi f t}$ 与共轭内积波束输出 $y = \vec w^H\vec x$。下标约定为：频点 $k$、帧号 $\ell$、时域采样点 $n$、节点编号 $u, v$、迭代轮次 $i$；多源推广时的潜在目标维数记作 $S$，每节点广播通道数记作 $Q$，声波波数记作 $\kappa = 2\pi f / c$。

式(13-1)的传递向量 $\vec a$ 既可表示自由场直达路径，也可包含房间早期反射传递函数；至于单频复乘法落回时域后的有限帧长与因果等待，我们将在 §13.13 展开。

#### 功率单位与零均值条件

假定目标源 $s$ 与噪声向量 $\vec n$ 均为零均值随机变量、二阶矩有限，且满足源噪正交条件 $\mathbb{E}[s\vec n^H] = \vec 0^H$。由此定义干源功率 $\phi_s$、全局噪声协方差矩阵 $\mathbf R_{nn}$ 与全局观测协方差矩阵 $\mathbf R_{xx}$：

$$\begin{aligned}
\phi_s&=\mathbb{E}[|s|^2],\qquad
\mathbf R_{nn}=\mathbb{E}[\vec n\vec n^H],\\
\mathbf R_{xx}&=\mathbb{E}[\vec x\vec x^H]
=\phi_s\vec a\vec a^H+\mathbf R_{nn}.
\end{aligned}\tag{13-2}$$

这里 $\phi_s \ge 0$ 为实标量，$\mathbf R_{nn}$ 与 $\mathbf R_{xx}$ 为 $M \times M$ 厄米（Hermitian）半正定矩阵。未标定数字音频采用无量纲数字幅度平方单位，全部通道完成物理声压标定后才具有 $\mathrm{Pa}^2$ 量纲（传递向量 $\vec a$ 与滤波权重 $\vec w$ 均约定为无量纲比值）。切换不同 FFT 归一化比例时，$\mathbf R_{xx}$、互相关向量与参考功率 $\phi_{d_u}$ 须按同一尺度同步缩放。

需要留意有限样本统计的细微差别：用 $L$ 帧算出的外积平均 $\frac{1}{L}\sum_{\ell=1}^L \vec x_\ell\vec x_\ell^H$ 是未中心化样本二阶矩；即便总体均值为零，有限样本均值也未必精确为零，因此它与中心化样本协方差略有差异（见[附录 A E16-02](16_appendix-symbols-math.md#e16-02)）。前十一节的理论分析采用精确总体二阶矩，§13.15 的合成波形实验则说明有限稳窗的整数周期平均口径。

<a name="sec-13-3"></a>

### 13.3 集中式MWF究竟最小化什么

#### 对任意权重先写完整代价

讨论分布式压缩之前，先立好集中式标杆：假如通信不受限制，节点 $u$ 可对全网 $M$ 支麦克风做线性滤波 $\hat d_u = \vec w^H\vec x$，怎样的权重才算最优？多通道维纳滤波（MWF）以参考目标 $d_u$ 与滤波输出 $\hat d_u$ 之间的均方误差（MSE）作为准绳。

记参考目标功率 $\phi_{d_u} = \mathbb{E}[|d_u|^2]$、观测与参考目标的 $M \times 1$ 互相关列向量 $\vec r_{xd_u} = \mathbb{E}[\vec x d_u^*]$。对**任意给定的**权重 $\vec w \in \mathbb{C}^{M \times 1}$，逐步展开均方误差代价函数 $J_u(\vec w)$：

$$\begin{aligned}
J_u(\vec w)&=\mathbb{E}\big[|d_u-\vec w^H\vec x|^2\big]\\
&=\mathbb{E}\big[(d_u-\vec w^H\vec x)(d_u^*-\vec x^H\vec w)\big]\\
&=\phi_{d_u}-\vec w^H\vec r_{xd_u}-\vec r_{xd_u}^H\vec w
+\vec w^H\mathbf R_{xx}\vec w\\
&=\phi_{d_u}-2\operatorname{Re}(\vec w^H\vec r_{xd_u})
+\vec w^H\mathbf R_{xx}\vec w.
\end{aligned}\tag{13-3}$$

中间两项 $\vec w^H\vec r_{xd_u}$ 与 $\vec r_{xd_u}^H\vec w$ 互为共轭标量，相加后化为两倍实部 $2\operatorname{Re}(\vec w^H\vec r_{xd_u})$。无论 $\vec w$ 是全局最优解、迭代中途的近似权重，还是远端广播突变后尚未重算的陈旧权重，只要把实际生效的全局权重代入式(13-3)，都能得到准确的真实均方误差。

先看一维实标量抛物线的直觉：若只有单通道 $x$（方差 $R > 0$）、互相关 $r$，代价 $J(w) = \phi_d - 2rw + Rw^2$ 就是一条开口向上的抛物线，求导 $J'(w) = 2Rw - 2r = 0$ 得到唯一谷底 $w^\star = r / R$ 与最小误差 $J^\star = \phi_d - r^2 / R$。

把这一步推广到复数 $M$ 维：当全局观测协方差严格正定（$\mathbf R_{xx} \succ 0$）时，对式(13-3)关于共轭权重 $\vec w^*$ 求 Wirtinger 梯度（推导细则见[第 0 章 §0.4.1](00_math-foundations.md#sec-0-4-1)及[附录 A §16.3](16_appendix-symbols-math.md#sec-16-3)），得到 $\nabla_{\vec w^*} J_u(\vec w) = \mathbf R_{xx}\vec w - \vec r_{xd_u}$。令梯度为零，导出唯一的集中式维纳—霍夫正规方程、最优权重 $\vec w_u^\star$ 以及最小均方误差下界 $J_u^\star$：

$$\begin{aligned}
\mathbf R_{xx}\vec w_u^\star&=\vec r_{xd_u},\qquad
\vec w_u^\star=\mathbf R_{xx}^{-1}\vec r_{xd_u},\\
J_u^\star&=\phi_{d_u}
-\vec r_{xd_u}^H\mathbf R_{xx}^{-1}\vec r_{xd_u}.
\end{aligned}\tag{13-4}$$

数值求解时建议调用厄米正定方程组求解器（如 Cholesky 分解）直接解 $\mathbf R_{xx}\vec w_u^\star = \vec r_{xd_u}$，避免显式求逆矩阵 $\mathbf R_{xx}^{-1}$。

还要区分最优下界化简式与通用代价式的适用范围：式(13-4)末行把 $-\vec r_{xd_u}^H\vec w_u^\star + (\vec w_u^\star)^H\mathbf R_{xx}\vec w_u^\star$ 消去为零，依赖正规方程 $\mathbf R_{xx}\vec w_u^\star = \vec r_{xd_u}$ 成立。评估非最优或陈旧权重时，必须代回式(13-3)计算完整三项；集中式与节点特定维纳滤波的原始问题定义见 [Bertrand 与 Moonen 2010，Part I §II-A 式(1)、(2)](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf)。

#### 参考目标不能从混合录音直接读出

初学者常有一个疑问：既然参考选的是第 $r_u$ 支麦克风，能否直接拿它的带噪录音 $x_{r_u}$ 当作 $d_u$ 去算 $\mathbb{E}[\vec x x_{r_u}^*]$？答案是否定的。

因为 $x_{r_u} = c_u s + n_{r_u}$ 混有该通道自身的噪声 $n_{r_u}$。记全局 $M$ 维单位坐标选择向量为 $\vec e_{r_u} \in \{0, 1\}^{M \times 1}$（仅第 $r_u$ 个分量为 $1$、其余分量为 $0$），于是 $x_{r_u} = \vec e_{r_u}^H\vec x$，且互相关向量变为 $\mathbb{E}[\vec x x_{r_u}^*] = \mathbb{E}[\vec x\vec x^H]\vec e_{r_u} = \mathbf R_{xx}\vec e_{r_u}$。

拿 $x_{r_u}$ 冒充 $d_u$ 会使正规方程退化为 $\mathbf R_{xx}\vec w = \mathbf R_{xx}\vec e_{r_u}$，解出平凡选择向量 $\vec w = \vec e_{r_u}$——原封不动输出带噪参考通道，降噪量为零。

为了正确构造右端项，记全网各支麦克风接收到的纯净目标成分为 $\vec x_s = \vec x - \vec n$（单源式(13-1)下即 $\vec x_s = \vec a s$），并定义 $M \times M$ **目标信号协方差矩阵** $\mathbf R_{ss} = \mathbb{E}[\vec x_s\vec x_s^H]$（单源时 $\mathbf R_{ss} = \phi_s\vec a\vec a^H$）。

由源噪正交 $\mathbb{E}[\vec x_s\vec n^H] = \mathbf 0$ 可知总体满足 $\mathbf R_{xx} = \mathbf R_{ss} + \mathbf R_{nn}$。当参考目标取第 $r_u$ 支麦的干净声像 $d_u = \vec e_{r_u}^H\vec x_s$ 时，互相关向量恰好是 $\mathbf R_{ss}$ 的第 $r_u$ 列：$\vec r_{xd_u} = \mathbb{E}[(\vec x_s + \vec n)\vec x_s^H\vec e_{r_u}] = \mathbf R_{ss}\vec e_{r_u}$。

实际系统无法直接观测干净目标 $d_u$，通常借助语音活动检测（VAD）或时频掩码先分别估计静音段噪声协方差 $\hat{\mathbf R}_{nn}$ 与语音段总协方差 $\hat{\mathbf R}_{xx}$。两者相减得到 $\hat{\mathbf R}_{ss} = \hat{\mathbf R}_{xx} - \hat{\mathbf R}_{nn}$（或采用 §13.12 更稳健的 GEVD 低秩重构），再取出第 $r_u$ 列 $\vec r_{xd_u} = \hat{\mathbf R}_{ss}\vec e_{r_u}$ 送入正规方程。

需要注意，这一相减做法依赖**噪声短时平稳前提**——静音段与紧邻语音段的背景噪声统计必须保持一致。若说话期间突然出现敲门、翻书或瞬态撞击声，静音段估计的 $\hat{\mathbf R}_{nn}$ 来不及反映新干扰，直接相减就会把新增噪声误算进目标协方差 $\hat{\mathbf R}_{ss}$。

此外，式(13-3)对应失真与噪声等权的标准 MWF，即[第 5 章](05_beamforming.md)语音失真加权多通道维纳滤波（SDW-MWF）中权衡因子 $\mu_u = 1$ 的特例。一般地，SDW-MWF 在源噪正交下显式调节语音失真与残余噪声的比重：

$$J_{\mathrm{SDW},u}(\vec w)=\mathbb{E}\big[|d_u-\vec w^H\vec x_s|^2\big]+\mu_u\,\mathbb{E}\big[|\vec w^H\vec n|^2\big].$$

增大 $\mu_u > 1$ 会更激进地压低噪声并付出更多语音失真，减小 $\mu_u < 1$ 则偏向保真；当 $\mathbf R_{nn} \succ 0$ 且单源秩一（$\mathbf R_{ss} = \phi_s\vec a\vec a^H$）时，各节点即便设置不同的 $\mu_u > 0$，集中式最优权重仍沿同一条一维直线 $\mathbf R_{nn}^{-1}\vec a$ 共线，只改变标量维纳增益。

当目标为多源或高秩模型（$\operatorname{rank}(\mathbf R_{ss}) \ge 2$）时，最优权重仍落于噪声加权目标响应张成的共同子空间内，但不再保证共线，不同 $\mu_u$ 可能改变子空间内的方向。同时需要注意，§13.10 的顺序收敛定理要求广播维数 $Q = S$ 并将各节点代价折算到同一共同参考目标，因此单凭最优权重属于共同子空间，尚不足以推出各节点采用不同 $\mu_u$ 时分布式迭代必然收敛。

<a name="sec-13-4"></a>

### 13.4 秩一模型中的参考尺度与共轭

#### 一个公共源，各节点仍有不同目标

当空间中只有一个点声源（式(13-1)的秩一目标模型）时，式(13-4)的集中式最优权重可以化为直观的闭式结构。把 $d_u = c_u s$ 代入互相关向量与参考功率定义，并利用源噪正交 $\mathbb{E}[s\vec n^H] = \vec 0^H$，得到：

$$\begin{aligned}
\vec r_{xd_u}&=\mathbb{E}[(\vec a s+\vec n)c_u^* s^*]
=\phi_s c_u^*\vec a,\\
\phi_{d_u}&=\mathbb{E}[|c_u s|^2]=|c_u|^2\phi_s.
\end{aligned}\tag{13-5}$$

假定干源功率 $\phi_s > 0$、$\vec a \ne \vec 0$ 且全局噪声协方差严格正定（$\mathbf R_{nn} \succ 0$）。定义正标量 $q = \vec a^H\mathbf R_{nn}^{-1}\vec a > 0$：当 $\mathbf R_{nn}$ 以 $\mathrm{Pa}^2$ 标定且 $\vec a$ 为无量纲比值时，$q$ 的量纲为 $\mathrm{Pa}^{-2}$，而乘积 $\phi_s q$ 无量纲，物理上正是全阵列匹配滤波后的**全局最大输出信噪比**（未标定数字音频则沿用对应数字幅度口径）。

不需要背诵 Sherman–Morrison 矩阵求逆引理，把向量 $\mathbf R_{nn}^{-1}\vec a$ 左乘 $\mathbf R_{xx} = \mathbf R_{nn} + \phi_s\vec a\vec a^H$ 展开即可验证：

$$\begin{aligned}
\mathbf R_{xx}(\mathbf R_{nn}^{-1}\vec a)
&=(\mathbf R_{nn}+\phi_s\vec a\vec a^H)\mathbf R_{nn}^{-1}\vec a\\
&=\vec a+\phi_s\vec a(\vec a^H\mathbf R_{nn}^{-1}\vec a)
=(1+\phi_s q)\vec a.
\end{aligned}$$

两边同左乘 $\mathbf R_{xx}^{-1}$ 并除以正标量 $(1 + \phi_s q)$，得到 $\mathbf R_{xx}^{-1}\vec a = \mathbf R_{nn}^{-1}\vec a / (1 + \phi_s q)$。将这一恒等式与式(13-5)代入式(13-4)，推得秩一单源下节点 $u$ 的集中式最优权重、最小均方误差以及归一化均方误差（Normalized MSE，NMSE）：

$$\begin{aligned}
\vec w_u^\star&=\frac{\phi_s c_u^*}{1+\phi_s q}
\mathbf R_{nn}^{-1}\vec a,\\
J_u^\star&=\phi_{d_u}-\frac{\phi_s^2|c_u|^2 q}{1+\phi_s q}
=\frac{|c_u|^2\phi_s}{1+\phi_s q},\\
\operatorname{NMSE}_u^\star&=\frac{J_u^\star}{\phi_{d_u}}
=\frac{1}{1+\phi_s q}.
\end{aligned}\tag{13-6}$$

检验两个退化极限即可确认式(13-6)的物理合理性：高信噪比 $\phi_s q \to \infty$ 时，归一化误差 $\operatorname{NMSE}_u^\star \to 0$；目标消失 $\phi_s q \to 0$ 时，$\vec w_u^\star \to \vec 0$ 且 $\operatorname{NMSE}_u^\star \to 1$。计算 $\operatorname{NMSE}_u^\star$ 需要参考功率 $\phi_{d_u} > 0$，即 $\phi_s > 0$ 且 $c_u \ne 0$。

把式(13-6)第一行的分子分母同乘 $q = \vec a^H\mathbf R_{nn}^{-1}\vec a$，并记集中式 MVDR 波束为 $\vec w_{\mathrm{MVDR}} = (\mathbf R_{nn}^{-1}\vec a)/q$，就能把集中式最优权重拆解成**三个串联算子**：

$$\begin{aligned}
\vec w_{\mathrm{MVDR}}
&=\frac{1}{q}\mathbf R_{nn}^{-1}\vec a,\\
\vec w_u^\star&=\vec w_{\mathrm{MVDR}}\cdot c_u^*
\cdot\frac{\phi_s q}{1+\phi_s q}.
\end{aligned}$$

记标量维纳增益 $g_{\mathrm{W}} = \frac{\phi_s q}{1 + \phi_s q}$。将 $\vec w_u^\star$ 取共轭转置作用于 $\vec x$，得到 $\hat d_u = (\vec w_u^\star)^H\vec x = g_{\mathrm{W}} c_u(\vec w_{\mathrm{MVDR}}^H\vec x)$，每一步的物理分工十分明晰：

1. **全网统一的 MVDR 空间滤波**：无论哪个节点，先用同一个最小方差无失真响应（MVDR）波束 $\vec w_{\mathrm{MVDR}}$ 无失真提取干源 $s$ 并压低空间噪声，此时输出功率为 $\phi_s + 1/q$，输出信噪比恰为 $\rho = \phi_s q$；
2. **节点专属的声像映射**：乘以节点自身的参考响应 $c_u$，把干源映回第 $r_u$ 支麦的真实声像 $c_u s$；权重 $\vec w_u^\star$ 里写作共轭 $c_u^*$，经 $\vec w^H\vec x$ 再次共轭后正好还原为 $c_u$；
3. **单通道实数维纳收缩**：乘以标量增益 $g_{\mathrm{W}} = \frac{\rho}{1 + \rho} \in (0, 1)$，允许对目标幅度做适度收缩，换取残余噪声功率更大降幅，使归一化均方误差落在 $1/(1+\rho)$。

这一分解道出了分布式压缩的核心几何机制：**全网所有节点 $u = 1, \ldots, U$ 的集中式最优权重 $\vec w_u^\star$ 都是同一个全局向量 $\mathbf R_{nn}^{-1}\vec a$ 的复标量倍数，因此每个节点真正需要向全网共享的空间方向其实只有一维。**

把全局共享向量 $\vec w_{\mathrm{MVDR}}$ 按 $U$ 个节点纵向分块记作 $[\vec v_1^\top, \ldots, \vec v_U^\top]^\top$，全网空间内积就按节点自然拆成一连串标量之和：

$$\begin{aligned}
\vec w_{\mathrm{MVDR}}^H\vec x
&=\sum_{v=1}^{U}\vec v_v^H\vec x_v
 =\sum_{v=1}^{U} z_v,\\
\hat d_u
&=g_{\mathrm{W}}c_u\!\left(\vec v_u^H\vec x_u+\sum_{v\ne u} z_v\right).
\end{aligned}$$

这好比全桌人共用同一锅高汤，每人只按各自口味调节咸淡倍数（乘各自的参考响应 $c_u$）：每个远端节点不必把所有原始食材逐一传过来，只需先熬好递出一勺浓缩原液 $z_v = \vec v_v^H\vec x_v$，本地节点再把自己的那份与各家浓缩液汇合调味即可。

#### 为什么不能平均所有节点的绝对MSE来排名

利用式(13-6)可以避免分布式评测中的“绝对误差平均陷阱”。设节点 $1$ 离说话人较远，参考目标 $d_1 = s$；节点 $2$ 更靠近说话人，参考声压大一倍，为 $d_2 = 2s$。

由式(13-6)可知，节点 $2$ 的集中式最优权重是节点 $1$ 的 $2$ 倍，绝对均方误差 $J_2^\star = 4 J_1^\star$ 大了 $4$ 倍。但这并不说明节点 $2$ 效果更差——它的参考目标功率 $\phi_{d_2} = 4\phi_{d_1}$ 同样大了 $4$ 倍，除以各自参考功率后，$\operatorname{NMSE}_1^\star$ 与 $\operatorname{NMSE}_2^\star$ 同为 $1/(1 + \phi_s q)$。

如果直接把各节点的绝对 MSE 求平均，离声源最近的节点反而会主导平均误差，造成排名失真。编写代码时也要核对复数 $c_u$ 的共轭位置：若 $c_u = 1 + \mathrm{j}$，权重 $\vec w_u^\star$ 中须乘共轭 $c_u^* = 1 - \mathrm{j}$，才能让输出 $(\vec w_u^\star)^H\vec x$ 的目标相位准确回到 $1 + \mathrm{j}$（见 [E13-01](#e13-01) 与[第 5 章 E05-11](05_beamforming.md#e05-11)）。

<a name="sec-13-5"></a>

### 13.5 压缩后的协方差与有效全局权重

#### 广播是一组线性组合

现在引入通信带宽限制：节点 $v$ 拥有 $M_v$ 支本地麦克风，但无线链路只允许它向外广播 $Q$ 路压缩信号（通常 $Q \ll M_v$，单源时甚至 $Q = 1$）。先固定每个节点 $v$ 的本地压缩矩阵 $\mathbf F_v \in \mathbb{C}^{M_v \times Q}$，其广播的 $Q \times 1$ 维压缩信号为 $\vec z_v = \mathbf F_v^H\vec x_v$。

节点 $u$ 手头可用的全部输入由两部分拼成：本节点原样的 $M_u$ 路本地信号 $\vec x_u$，加上其余 $U - 1$ 个远端节点（$v \ne u$，按编号递增排列）的压缩广播拼接向量 $\vec z_{-u}$。把两者纵向叠成 $L_u = M_u + (U - 1)Q$ 维局部观测 $\tilde{\vec x}_u$，它可以写成全局向量 $\vec x \in \mathbb{C}^{M \times 1}$ 经块稀疏投影矩阵 $\mathbf T_u \in \mathbb{C}^{M \times L_u}$ 的线性映射：

$$\begin{gathered}
\tilde{\vec x}_u=[\vec x_u^\top,\vec z_{-u}^\top]^\top,\qquad
L_u=M_u+(U-1)Q,\\
\tilde{\vec x}_u=\mathbf T_u^H\vec x,\qquad
\mathbf T_u\in\mathbb{C}^{M\times L_u}.
\end{gathered}\tag{13-7}$$

矩阵 $\mathbf T_u$ 的块结构很直观：前 $M_u$ 列在节点 $u$ 的行块填入单位阵 $\mathbf I_{M_u}$（本地通道直通），后 $(U - 1)Q$ 列在各远端节点 $v$ 的行块依次填入 $\mathbf F_v$，其余块全为零。以最简单的两节点网络为例，节点 $1$ 的压缩投影矩阵就是 $2 \times 2$ 分块模板：

$$\mathbf T_1 =
\begin{bmatrix}
\mathbf I_{M_1} & \mathbf 0 \\
\mathbf 0 & \mathbf F_2
\end{bmatrix}
\in\mathbb{C}^{(M_1+M_2)\times(M_1+Q)},
\qquad
\mathbf T_1^H\vec x =
\begin{bmatrix}
\vec x_1 \\
\mathbf F_2^H\vec x_2
\end{bmatrix}
=\begin{bmatrix}
\vec x_1 \\
\vec z_2
\end{bmatrix}.$$

这里 $\mathbf T_u^H\vec x$ 只是把 $M$ 维全局信号降维到节点 $u$ 可见的 $L_u$ 维输入，并不会还原远端各支原始麦克风的波形。图 167 把 $3$ 节点本地压缩广播与无线带宽节省画成直观对照。

![图167：3节点 DANSE 本地压缩广播拓扑、有效全局权重与无线带宽节省对比](../figures/fig167_danse_compression_broadcast.png)

读图 167 可以一次看清压缩协作的机制与收益：

- **子图 (a) $3$ 节点压缩广播与有效全局权重**：节点 $2$ 与节点 $3$ 各自把本地多路麦克风压缩为单路标量 $z_2 = \vec f_2^H\vec x_2$、$z_3 = \vec f_3^H\vec x_3$ 对外广播；节点 $1$ 将本地 $\vec x_1$ 与两路压缩流拼成 $\tilde{\vec x}_1$ 求解局部权重 $\vec h_1$，等效于在全网通道上施加全局权重 $\vec w_{1,\mathrm{eff}} = \mathbf T_1\vec h_1$。
- **子图 (b) 全网无线通信带宽开销对比**：集中式全通道传输的广播总路数 $UM_u$ 随每节点麦数线性飙升，而单路 DANSE 广播始终锁定在 $U = 3$ 路；当每节点配 $M_u = 8$ 支麦时，全网带宽开销直降 $87.5\%$。

固定同一组广播矩阵、同一频点与同一统计窗口，将 $\tilde{\vec x}_u = \mathbf T_u^H\vec x$ 代入二阶矩定义，得到节点 $u$ 的局部协方差 $\tilde{\mathbf R}_u \in \mathbb{C}^{L_u \times L_u}$、局部互相关向量 $\tilde{\vec r}_u \in \mathbb{C}^{L_u \times 1}$ 以及 $L_u$ 维局部维纳正规方程：

$$\begin{aligned}
\tilde{\mathbf R}_u&=\mathbb{E}[\tilde{\vec x}_u\tilde{\vec x}_u^H]
=\mathbf T_u^H\mathbf R_{xx}\mathbf T_u,\\
\tilde{\vec r}_u&=\mathbb{E}[\tilde{\vec x}_u d_u^*]
=\mathbf T_u^H\vec r_{xd_u},\\
\tilde{\mathbf R}_u\vec h_u^\star&=\tilde{\vec r}_u.
\end{aligned}\tag{13-8}$$

何时能保证局部协方差 $\tilde{\mathbf R}_u$ 严格正定可逆？在全局 $\mathbf R_{xx} \succ 0$ 下，对任意非零 $\vec b \in \mathbb{C}^{L_u \times 1}$，令 $\vec v = \mathbf T_u\vec b$，则二次型 $\vec b^H\tilde{\mathbf R}_u\vec b = \vec v^H\mathbf R_{xx}\vec v > 0$ 成立的充要条件是 $\mathbf T_u\vec b \ne \vec 0$，也就是**压缩矩阵 $\mathbf T_u$ 必须列满秩**。

一旦某远端节点发送全零广播（$\mathbf F_v = \mathbf 0$）、广播列线性相关，或广播路数 $Q$ 超过了该节点自身阵元数 $M_v$，$\mathbf T_u$ 就会列秩亏，导致 $\tilde{\mathbf R}_u$ 奇异不可逆。对应的退化检测与本地回退见 [E13-07](#e13-07)。

#### 局部系数与全局作用不是同一向量

节点 $u$ 求出 $L_u$ 维局部权重 $\vec h_u$ 后，实际合成为 $\hat d_u = \vec h_u^H\tilde{\vec x}_u$。为了与 §13.3 的 $M$ 维集中式权重 $\vec w_u^\star$ 在同一坐标系下比较，把 $\tilde{\vec x}_u = \mathbf T_u^H\vec x$ 代入并合并共轭转置：

$$\begin{aligned}
\hat d_u&=\vec h_u^H(\mathbf T_u^H\vec x)
=(\mathbf T_u\vec h_u)^H\vec x,\\
\vec w_{u,\mathrm{eff}}&=\mathbf T_u\vec h_u,
\qquad\vec w_{u,\mathrm{eff}}\in\mathbb{C}^{M\times 1}.
\end{aligned}\tag{13-9}$$

向量 $\vec w_{u,\mathrm{eff}} = \mathbf T_u\vec h_u$ 称为节点 $u$ 作用在全网 $M$ 支原始麦克风上的**有效全局权重（effective global weight）**。

写代码时要格外留意共轭顺序：若远端节点 $v$ 发送标量广播 $z_v = \vec f_v^H\vec x_v$，本地接收系数为标量 $g_{uv}$，则该支路输出为 $g_{uv}^* z_v = g_{uv}^*(\vec f_v^H\vec x_v) = (\vec f_v g_{uv})^H\vec x_v$。因此它在远端原始通道上的有效权重是不带共轭的乘积 $\vec f_v g_{uv}$，而不是 $\vec f_v g_{uv}^*$。

工程实现常为改善条件数而对每路压缩输入做范数归一化，等价于右乘可逆对角阵 $\mathbf T'_u = \mathbf T_u\mathbf D$。此时解出的局部权重会自动缩放为 $\vec h'_u = \mathbf D^{-1}\vec h_u$，但折算后的有效全局权重 $\mathbf T'_u\vec h'_u = \mathbf T_u\vec h_u$ 与物理输出保持完全一致（见 [E13-02](#e13-02)）。

<a name="sec-13-6"></a>

### 13.6 怎样证明固定压缩对指定任务无损

#### 平方误差给出可检查的判据

把 $M$ 路观测压缩成 $L_u < M$ 路后，均方误差究竟增加了多少？什么时候能做到**增量为零**？借助误差正交分解即可看清充要条件。

记有效全局权重相对集中式最优权重的偏差为 $\vec e = \mathbf T_u\vec h - \vec w_u^\star$，把 $\vec w = \vec w_u^\star + \vec e$ 代入式(13-3)，逐项展开二次型与一次项，再利用集中式正规方程 $\mathbf R_{xx}\vec w_u^\star = \vec r_{xd_u}$ 消去全部一次交叉项：

$$\begin{aligned}
&J_u(\vec w_u^\star+\vec e)-J_u(\vec w_u^\star)\\
&\quad=\big[\phi_{d_u}-2\operatorname{Re}\big((\vec w_u^\star+\vec e)^H\vec r_{xd_u}\big)\\
&\qquad+(\vec w_u^\star+\vec e)^H\mathbf R_{xx}(\vec w_u^\star+\vec e)\big]\\
&\quad-\big[\phi_{d_u}-2\operatorname{Re}\big((\vec w_u^\star)^H\vec r_{xd_u}\big)\\
&\qquad+(\vec w_u^\star)^H\mathbf R_{xx}\vec w_u^\star\big]\\
&\quad=2\operatorname{Re}\big(\vec e^H\mathbf R_{xx}\vec w_u^\star\big)
-2\operatorname{Re}\big(\vec e^H\vec r_{xd_u}\big)\\
&\qquad+\vec e^H\mathbf R_{xx}\vec e\\
&\quad=\vec e^H\mathbf R_{xx}\vec e\ge 0.
\end{aligned}\tag{13-10}$$

在 $\mathbf R_{xx} \succ 0$ 正定条件下，二次型 $\vec e^H\mathbf R_{xx}\vec e$ 当且仅当 $\vec e = \vec 0$ 时为零。因此，固定压缩矩阵 $\mathbf T_u$ 能够达到与全网集中式相同的最小均方误差 $J_u^\star$，当且仅当存在某个局部权重 $\vec h \in \mathbb{C}^{L_u \times 1}$ 使 $\mathbf T_u\vec h = \vec w_u^\star$，即子空间包含条件：

$$\vec w_u^\star\in\operatorname{range}(\mathbf T_u).
\tag{13-11}$$

式(13-11)的几何含义非常明确：线性广播压缩把节点 $u$ 的可行权重限制在 $L_u$ 维子空间 $\operatorname{range}(\mathbf T_u)$ 内。只要集中式最优权重 $\vec w_u^\star$ 在每个远端节点 $v$ 上的分块都落在对应广播矩阵 $\mathbf F_v$ 的列空间里，压缩就不会引入任何 LMMSE 损失。

反过来，哪怕局部协方差 $\tilde{\mathbf R}_u$ 满秩可逆、局部方程解得非常精确，只要 $\vec w_u^\star$ 掉出 $\operatorname{range}(\mathbf T_u)$ 之外，就必然付出 $\vec e^H\mathbf R_{xx}\vec e > 0$ 的额外均方误差。若需同时无损估计多个独立目标构成的权重矩阵 $\mathbf W^\star$，其每一列都须落入 $\operatorname{range}(\mathbf T_u)$，这直接决定了最低广播维数 $Q$。

#### “无损”应限定到哪个估计问题

看到文献中的“无损压缩（lossless compression）”时，需要留意它的适用边界：式(13-11)保证的是**针对指定参考目标 $d_u$、在固定二阶统计下的 LMMSE 最优值不变**。

它既不意味着能从一路压缩流里恢复远端每支麦克风的原始波形，也不保证换一个不共线的说话人或噪声统计变化后依然无损。在非高斯噪声或强非线性神经增强中，高阶统计也未必能靠单一线性投影完全保留（联合高斯分布下 LMMSE 与一般条件均值 MMSE 一致）。因此本书统一表述为“对指定 LMMSE 任务无损”。

<a name="sec-13-7"></a>

### 13.7 白噪声锚点：两支远端麦何时能合成一路

#### 集中式与只用本地的差别

我们建立一个贯穿后续各节的四麦克风数字锚点，用有理数把式(13-6)～式(13-11)全部算通。这里的“空间白噪声”是指在当前分析频点上，四路噪声的空间协方差为单位阵 $\mathbf R_{nn} = \mathbf I_4$（各通道噪声互不相关且方差均为 $1$，不限制时间轴上的谱形状）。

**输入与口径**：网络有 $U = 2$ 个节点，每节点各含 $2$ 支麦克风（节点 $1$ 拥有通道 $1, 2$；节点 $2$ 拥有通道 $3, 4$；总阵元数 $M = 4$）。取实数传递向量、单位干源功率与节点 $1$ 的参考目标：

$$\vec a=\big[1,\;\tfrac{1}{2},\;2,\;-\tfrac{1}{2}\big]^\top,\qquad
\phi_s=1,\qquad
\mathbf R_{nn}=\mathbf I_4,\qquad
d_1=s\;\;(c_1=1).$$

**集中式与纯本地对比**：全网输出信噪比因子 $q = \vec a^\top\mathbf I_4^{-1}\vec a = 1 + 1/4 + 4 + 1/4 = 11/2$，分母 $1 + \phi_s q = 13/2$。代入式(13-6)，得到节点 $1$ 的**集中式四麦最优解**：

$$\begin{aligned}
\vec w_1^\star&=\frac{2}{13}[1,\;0.5,\;2,\;-0.5]^\top\\
&=\frac{1}{13}[2,\;1,\;4,\;-1]^\top,\\
J_1^\star&=\frac{1}{1+11/2}=\frac{2}{13}\approx 0.154.
\end{aligned}$$

把 $2/13$ 的误差拆开看其物理构成：对目标源 $s$ 的幅度响应 $(\vec w_1^\star)^\top\vec a = (2 + 1/2 + 8 + 1/2)/13 = 11/13$，对应的**目标失真功率**为 $(11/13 - 1)^2 = 4/169$。四路单位白噪声通过权重后的**残余噪声功率**为 $\|\vec w_1^\star\|_2^2 = (4 + 1 + 16 + 1)/169 = 22/169$。两项相加 $\frac{4 + 22}{169} = \frac{2}{13}$，精确吻合。

这也直观显示了 MWF 与 MVDR 的区别：MWF 有意把目标幅度收缩到 $11/13$，以此换取残余噪声功率的更大幅度下降。

若节点 $1$ 完全不接收节点 $2$ 的数据、只用本地两通道 $[1, 1/2]^\top$，局部信噪比降至 $q_{\mathrm{local}} = 1 + 1/4 = 5/4$。此时本地最优权重为 $[4, 2]^\top / 9$，均方误差高达 $J_{\mathrm{local}} = 4/9 \approx 0.444$，几乎是集中式 $2/13 \approx 0.154$ 的三倍——因为远端通道 $3$ 的目标幅度达 $2$，信噪比远高于本地。

#### 压缩矩阵与局部方程逐项计算

现在节点 $2$ 不传原始音频 $x_3, x_4$，只向节点 $1$ 广播**一路**线性组合 $z_2 = 2x_3 - \frac{1}{2}x_4$（广播向量 $\vec f_2 = [2, -1/2]^\top$）。我们来核验三维输入 $\tilde{\vec x}_1 = [x_1, x_2, z_2]^\top$ 能否无损恢复四麦集中式性能。

先按式(13-7)写出 $4 \times 3$ 压缩投影矩阵 $\mathbf T_1$：

$$\mathbf T_1=
\begin{bmatrix}
1 & 0 & 0\\
0 & 1 & 0\\
0 & 0 & 2\\
0 & 0 & -\tfrac{1}{2}
\end{bmatrix}.$$

接着算三维压缩空间里的二阶矩：局部互相关向量 $\tilde{\vec r}_1 = \mathbf T_1^\top\vec a$ 的第 $3$ 分量为 $2\times 2 + (-1/2)^2 = 17/4$，故 $\tilde{\vec r}_1 = [1, 1/2, 17/4]^\top$。

压缩后的噪声协方差为 $\tilde{\mathbf R}_{nn,1} = \mathbf T_1^\top\mathbf I_4\mathbf T_1 = \operatorname{diag}(1, 1, 17/4)$；注意第 $3$ 路广播自身的噪声方差已变为 $17/4$，不再是 $1$。把目标外积 $\tilde{\vec r}_1\tilde{\vec r}_1^\top$ 加到噪声矩阵上，得到 $3 \times 3$ 局部协方差 $\tilde{\mathbf R}_1$：

$$\begin{aligned}
\tilde{\mathbf R}_1
&=\tilde{\vec r}_1\tilde{\vec r}_1^\top
+\operatorname{diag}\!\big(1,\;1,\;\tfrac{17}{4}\big)\\
&=\begin{bmatrix}
2 & \tfrac{1}{2} & \tfrac{17}{4}\\
\tfrac{1}{2} & \tfrac{5}{4} & \tfrac{17}{8}\\
\tfrac{17}{4} & \tfrac{17}{8} & \tfrac{357}{16}
\end{bmatrix}.
\end{aligned}$$

解三维正规方程 $\tilde{\mathbf R}_1\vec h_1^\star = [1, 1/2, 17/4]^\top$，核对 $\vec h_1^\star = \frac{1}{13}[2, 1, 2]^\top$ 满足全部三行等式（如第 $1$ 行：$\frac{4 + 1/2 + 17/2}{13} = 1$）。按式(13-9)乘回 $\mathbf T_1$ 折算有效全局权重：

$$\begin{aligned}
\vec w_{1,\mathrm{eff}}&=\mathbf T_1\vec h_1^\star
=\frac{1}{13}[2,\;1,\;2\times 2,\;-1]^\top\\
&=\frac{1}{13}[2,\;1,\;4,\;-1]^\top=\vec w_1^\star.
\end{aligned}$$

结果与集中式四麦最优权重完全一致，MSE 精确降到 $2/13$。对照式(13-11)，原因是集中式权重在节点 $2$ 上的分块 $[4, -1]^\top / 13 = \frac{2}{13}[2, -1/2]^\top$ 正好平行于广播向量 $\vec f_2$。即便节点 $2$ 自身的目标是 $d_2 = 2s$，其集中式最优权重也只是整体乘 $2$（绝对 MSE 为 $8/13$，归一化 NMSE 仍为 $2/13$），共享同一条远端子空间直线。

<a name="sec-13-8"></a>

### 13.8 相关噪声反例：目标方向之外也有有用观测

#### 只改噪声，旧广播便不再足够

看完 §13.7，很容易产生一个直觉：“远端节点只要在本地做个匹配波束对准说话人（$\vec f_2 = \vec a_2 = [2, -1/2]^\top$）发过来就行。”下面保持说话人位置、功率与节点划分不变，只让远端噪声与本地第 $1$ 支麦的噪声产生**跨节点相关性**（例如空调管道或桌面振动同时耦合到两台设备），检验这一直觉何时失效。

将全局噪声协方差矩阵改为含跨节点非对角相关项的实对称矩阵：

$$\mathbf R_{nn}=
\begin{bmatrix}
1 & 0 & \tfrac{1}{5} & \tfrac{4}{5}\\
0 & 1 & 0 & 0\\
\tfrac{1}{5} & 0 & 1 & 0\\
\tfrac{4}{5} & 0 & 0 & 1
\end{bmatrix}.$$

先检验矩阵合法性：它的四个特征值为 $1, 1, 1 \pm \sqrt{17}/5$，最小特征值 $1 - \sqrt{17}/5 \approx 0.175 > 0$，严格正定。解 $\mathbf R_{nn}\vec u = \vec a$ 得 $\mathbf R_{nn}^{-1}\vec a = [25, 4, 11, -24]^\top / 8$，全局信噪比跃升至 $q = (25 + 2 + 22 + 12)/8 = 61/8$（分母 $1 + q = 69/8$）。代入式(13-6)得相关噪声下的**集中式最优解**：

$$\vec w_1^\star=\frac{1}{69}[25,\;4,\;11,\;-24]^\top,\qquad
J_1^\star=\frac{8}{69}\approx 0.116.$$

噪声相关性增强后，集中式最优 MSE 反而从白噪声时的 $2/13 \approx 0.154$ 降至 $8/69 \approx 0.116$，因为全阵列能借助远端通道对消本地通道 $1$ 里的同源干扰。

但如果节点 $2$ 仍沿用白噪声下的“纯目标匹配波束” $z_2 = 2x_3 - \frac{1}{2}x_4$，其噪声成分与本地噪声 $n_1$ 的互相关为 $\mathbb{E}[n_1(2n_3 - n_4/2)] = 2\times(1/5) - (1/2)\times(4/5) = 0$，恰好抵消为零。

于是节点 $1$ 看到的局部 $3 \times 3$ 协方差矩阵与白噪声时完全相同，局部解仍停留在 $[2, 1, 2]^\top / 13$，总均方误差卡在 $2/13 \approx 0.154$，白白损失了 $2/13 - 8/69 = 34/897 \approx 0.038$ 的降噪收益。根源在于子空间失配：最优远端分块 $[11, -24]^\top / 69$ 已偏离 $[2, -1/2]^\top$ 张成的直线，不再满足式(13-11)。

#### 没有目标的组合为何还能帮助增强

旧广播丢掉的关键信息长什么样？考察节点 $2$ 上与之正交的组合 $p_2 = \frac{1}{2}x_3 + 2x_4$（权重向量 $[1/2, 2]^\top$）：

- 它对目标说话人 $s$ 的响应为 $\frac{1}{2} \times 2 + 2 \times (-\frac{1}{2}) = 0$——**目标语音被彻底相消为零，监听 $p_2$ 只能听见纯噪声。**
- 它与本地第 $1$ 路噪声 $n_1$ 的互相关高达 $(1/2)\times(1/5) + 2\times(4/5) = 1.7$——**与本地干扰噪声高度相关。**

物理上，回到会议桌现场就能秒懂这个机制：节点 $1$ 紧挨发言人，而节点 $2$ 的麦 $3$、麦 $4$ 恰好靠在空调出风口旁。组合 $p_2$ 用零陷把发言人挡在门外，让麦 $3$、麦 $4$ 化身一台专职**空调噪声探针**，把纯净的同源风声参考传回节点 $1$，供节点 $1$ 精准对消 $x_1$ 中的干扰——它正是[第 5 章广义旁瓣相消器（GSC）](05_beamforming.md)中**分布式阻塞矩阵纯噪声参考支路**的化身。把最优远端权重 $[11, -24]^\top$ 沿“纯目标匹配方向”与“纯阻塞噪声参考方向”正交分解：

$$\begin{bmatrix}11\\-24\end{bmatrix}
=8\begin{bmatrix}2\\-\tfrac{1}{2}\end{bmatrix}
-10\begin{bmatrix}\tfrac{1}{2}\\2\end{bmatrix}.$$

只传第一项等于砍掉了整条分布式噪声相消支路。因此排障时，不能仅因为某路远端广播“听不到说话声”就判定该节点没有贡献。

而且节点 $2$ 仍只需发送**一路**适配广播 $z'_2 = 11x_3 - 24x_4$。此时三维输入 $[x_1, x_2, z'_2]^\top$ 的局部互相关向量为 $[1, 1/2, 34]^\top$，局部协方差矩阵为：

$$\tilde{\mathbf R}_1=
\begin{bmatrix}
2 & 1/2 & 17\\
1/2 & 5/4 & 17\\
17 & 17 & 1853
\end{bmatrix}.$$

节点 $1$ 解出局部权重 $\vec h_1^\star = [25, 4, 1]^\top / 69$，折算回全局恰好恢复集中式最优解 $[25, 4, 11, -24]^\top / 69$ 与最小 MSE $8/69$（若将广播向量先除以 $69$，第 $3$ 接收系数同步放大 $69$ 倍，有效全局权重完全不变）。

图 168 进一步对比了两类不同的远端压缩策略：上面手算的在线自适应 DANSE 利用跨节点噪声统计，在单目标场景下无论存在多少相关干扰都只需广播 $Q = 1$ 路适配流；而图 168 展示的是**不依赖跨节点噪声统计的固定子空间投影基**，此时压缩维数 $Q$ 必须同时包住目标与强相关干扰方向才能保持无损。下方的真实音频听诊室（G10）则让读者亲耳听见分布式协同收益。

![图168：分布式压缩维数边界：白噪声单路无损等价与强相关干扰增维恢复](../figures/fig168_distributed_dim_boundary.png)

读图 168 可以看清固定投影基下广播维数 $Q$ 的两条分界线：

- **子图 (a) 不相关白噪声**：单路标量压缩（$Q = 1$，绿色圆圈线）与集中式全网 $8$ 麦 MWF（蓝色实线）完全重合（误差 $0.00\,\mathrm{dB}$），比仅用本地 $4$ 麦稳定高出约 $3\,\mathrm{dB}$。
- **子图 (b) 强空间相关干扰（固定子空间投影基）**：当存在 $K_{\mathrm{int}} = 2$ 个强相关干扰且发送端不做跨节点噪声自适应时，只广播 $Q = 1$ 或 $Q = 2$ 路都卡在 $5.0\,\mathrm{dB}$；广播维数扩至 $Q = 1 + K_{\mathrm{int}} = 3$ 路以同时包住目标与两个干扰子空间后，输出 SINR 跃升至集中式最优上限 $10.9\,\mathrm{dB}$，与 $Q = 4$ 全通道回传持平。若改为在线自适应 DANSE，则仍只需 $Q = 1$ 路即可收敛到同一上限。

**真实分布式协同听诊室（G10，16 kHz / 3.6 s，同组共增益导出）**：在真实普通话女声叠加强机械/风扇噪声与真实多麦房间底噪的 $3$ 节点场景中，先听单麦被风扇轰鸣淹没的原始录音，再对比本地 $2$ 麦独立降噪与 $3$ 节点 DANSE 单路广播协同：

| 试听音频（点击播放） | 处理模式 | 实测输出 SNR | 听感要点 |
|---|---|---:|---|
| 1. [节点 1 单麦原始拾音](../assets/real_audio_clinic/audio/g10_node1_raw.wav) | 节点 1 单麦直接拾音 | **$-5.76\,\mathrm{dB}$** | 节点 1 紧邻风扇/机械噪声源，女声几乎被低中频轰鸣淹没 |
| 2. [仅本地节点 2 麦独立 MWF](../assets/real_audio_clinic/audio/g10_local_node_only.wav) | 仅靠本地 $2$ 麦独立滤波 | **$+19.98\,\mathrm{dB}$** | 较单麦提升 $25.74\,\mathrm{dB}$，但空间自由度受限，机械轰鸣仍明显残留 |
| 3. [3 节点 DANSE 协同输出](../assets/real_audio_clinic/audio/g10_danse_coop.wav) | 远端两节点各仅广播 $1$ 路 | **$+29.25\,\mathrm{dB}$** | 较本地 $2$ 麦再升 **$9.27\,\mathrm{dB}$**（较单麦净升 $35.01\,\mathrm{dB}$），相关机械噪联合消净、女声清晰浮现 |

剩下的问题是：节点 $2$ 事先并不知道跨节点噪声相关性，它如何自动摸索出 $[11, -24]^\top$？下一节的 DANSE 算法正是答案。

<a name="sec-13-9"></a>

### 13.9 顺序DANSE：本地估计与向外广播分别更新

#### 单路广播的状态与一次更新

当每个节点只能看见本地麦克风和邻居压缩广播时，如何自动把广播方向调整到包含全局最优权重的子空间？Bertrand 与 Moonen 提出的顺序 DANSE（Sequential DANSE）给出了简洁的轮转机制。

先看单目标、单路广播（$Q = 1$）情形。将节点 $u$ 的 $L_u = M_u + (U - 1)$ 维局部权重拆成两块：前 $M_u$ 维作用于本地麦克风，记作 $\vec f_u \in \mathbb{C}^{M_u \times 1}$；后 $U - 1$ 维作用于其余远端节点的标量广播，记作 $\vec g_u \in \mathbb{C}^{(U-1) \times 1}$。严格区分对外发送的广播 $z_u$ 与留给自己听的完整增强输出 $\hat d_u$：

$$\begin{aligned}
z_u&=\vec f_u^H\vec x_u,\\
\hat d_u&=\vec f_u^H\vec x_u+\vec g_u^H\vec z_{-u}.
\end{aligned}\tag{13-12}$$

初学者面对式(13-12)常有两个疑问：**第一，为何把本节点刚解出的本地分块 $\vec f_u$ 直接当作向外广播滤波器，就能帮到其他节点？第二，为何不把降噪更好的完整输出 $\hat d_u$ 广播出去？**

回顾 §13.4 的秩一结构即可想通：单源模型中，各节点的集中式最优权重只差一个全局复标量倍数。当活动节点 $u$ 在固定远端广播 $\vec z_{-u}$ 下求解式(13-8)时，前半块 $\vec f_u^H\vec x_u$ 恰好提取了**当前全局近似下本地通道 $\vec x_u$ 应贡献的最佳组合方向**。其余节点原本已直接收到其他人的广播，唯独缺少节点 $u$ 的本地投影，因此发送 $z_u = \vec f_u^H\vec x_u$ 恰好递出了最纯粹的本地更新。

反过来，若把混有远端广播 $\vec g_u^H\vec z_{-u}$ 的完整输出 $\hat d_u$ 再发回网络，就像两部开着免提外放的电话彼此凑近，对方声音从听筒传出又被话筒录回再传过去，形成不断叠加的回声环路。远端信号一旦在节点间反复回流形成闭环耦合，就会破坏全连接 DANSE 的无环子空间结构（原推导见 [Bertrand 与 Moonen 2010，Part I §III-A 式(6)～(14)](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf)）。

顺序轮转（Round-Robin）每次只激活一个持令牌节点 $u$（如 $1 \to 2 \to \cdots \to U \to 1 \to \cdots$）：其余节点保持广播不变，活动节点 $u$ 解局部正规方程(13-8)得新解 $[\vec f_u^\top, \vec g_u^\top]^\top$，随即将对外广播切换为新 $\vec f_u$，并把令牌交给下一个节点。

需要注意离线分析与在线流式实现的区别：在已知全局协方差 $\mathbf R_{xx}$ 的理论推演中，每次更新都能直接按 $\mathbf T_u^H\mathbf R_{xx}\mathbf T_u$ 算出新局部统计；而在实时流式设备上，历史已发出的旧样本无法撤回，接收端需等待新广播累积样本或做坐标转换（详见 §13.13）。

#### 三次更新的精确手算

沿用 §13.7 的四麦空间白噪声模型，取 $\vec a = [1, 1/2, 2, -1/2]^\top$、$\phi_s = 1$、$\mathbf R_{nn} = \mathbf I_4$，令节点 $1$ 估计 $d_1 = s$、节点 $2$ 估计 $d_2 = 2s$，逐步算完 $1 \to 2 \to 1$ 三次轮转更新。

**初始状态**：两节点最初都直接广播各自的第 $1$ 支麦克风，即 $\vec f_1^{(0)} = \vec f_2^{(0)} = [1, 0]^\top$（$z_1 = x_1, z_2 = x_3$）。

1. **第 1 次更新（激活节点 1）**：节点 $1$ 收到 $\tilde{\vec x}_1 = [x_1, x_2, x_3]^\top$，压缩目标响应为 $\tilde{\vec a}_1 = [1, 1/2, 2]^\top$、局部噪声协方差为 $\tilde{\mathbf R}_{nn,1} = \mathbf I_3$。局部信噪比 $q_1 = 1 + 1/4 + 4 = 21/4$（$1 + q_1 = 25/4$），代入式(13-6)得局部解 $\vec h_1^{(1)} = [\vec f_1^\top, g_1]^\top = [4, 2, 8]^\top / 25$。节点 $1$ 将广播更新为 $\vec f_1^{(1)} = [4, 2]^\top / 25$，有效全局权重变为 $[4, 2, 8, 0]^\top / 25$，MSE 由 $4/9 \approx 0.444$ 降至 $4/25 = 0.160$。

2. **第 2 次更新（激活节点 2）**：节点 $2$ 收到 $\tilde{\vec x}_2 = [x_3, x_4, z_1]^\top$，其中 $z_1 = \frac{4}{25}x_1 + \frac{2}{25}x_2$，目标为 $d_2 = 2s$（$c_2 = 2$）。先显式写出节点 $2$ 的 $4 \times 3$ 压缩投影矩阵 $\mathbf T_2^{(1)}$（前两列直通本地麦 $x_3, x_4$，第三列填入节点 $1$ 的新广播 $\vec f_1^{(1)}$）：

    $$\mathbf T_2^{(1)}=
    \begin{bmatrix}
    0 & 0 & 4/25\\
    0 & 0 & 2/25\\
    1 & 0 & 0\\
    0 & 1 & 0
    \end{bmatrix}.$$

    由此逐项算出压缩目标响应、压缩噪声协方差与局部信噪比：

    $$\begin{aligned}
    \tilde{\vec a}_2&=(\mathbf T_2^{(1)})^\top\vec a
    =\big[2,\;-\tfrac{1}{2},\;\tfrac{1}{5}\big]^\top,\\
    \tilde{\mathbf R}_{nn,2}&=(\mathbf T_2^{(1)})^\top\mathbf I_4\mathbf T_2^{(1)}
    =\operatorname{diag}\!\big(1,\;1,\;\tfrac{4}{125}\big),\\
    \tilde{\mathbf R}_{nn,2}^{-1}\tilde{\vec a}_2
    &=\big[2,\;-\tfrac{1}{2},\;\tfrac{25}{4}\big]^\top,\\
    q_2&=\tilde{\vec a}_2^\top\tilde{\mathbf R}_{nn,2}^{-1}\tilde{\vec a}_2
    =4+\tfrac{1}{4}+\tfrac{5}{4}=\tfrac{11}{2}.
    \end{aligned}$$

    分母 $1 + q_2 = 13/2$，代入式(13-6)并乘以参考尺度 $c_2^* = 2$，得 $\vec h_2^{(2)} = \frac{2}{13/2}[2, -1/2, 25/4]^\top = [8, -2, 25]^\top / 13$。

    左乘 $\mathbf T_2^{(1)}$ 折算有效全局权重：本地块 $[8, -2]^\top / 13$、远端块 $\frac{25}{13}[4, 2]^\top / 25 = [4, 2]^\top / 13$，合并为 $[4, 2, 8, -2]^\top / 13$。**第 2 步节点 2 已精确达到四麦集中式最优解**（绝对 MSE $8/13$，NMSE $2/13$），并将广播更新为 $\vec f_2^{(2)} = [8, -2]^\top / 13$。

3. **第 3 次更新（再次激活节点 1）**：节点 $1$ 收到新广播 $z_2 = \frac{8}{13}x_3 - \frac{2}{13}x_4$，其投影矩阵 $\mathbf T_1^{(2)}$ 将前两列设为本地单位阵、第三列后两行设为 $[8/13, -2/13]^\top$。同样逐项计算得 $\tilde{\vec a}_1 = [1, 1/2, 17/13]^\top$、$\tilde{\mathbf R}_{nn,1} = \operatorname{diag}(1, 1, 68/169)$、$\tilde{\mathbf R}_{nn,1}^{-1}\tilde{\vec a}_1 = [1, 1/2, 13/4]^\top$ 与 $q_1 = 5/4 + 17/4 = 11/2$。代入式(13-6)（$c_1 = 1, 1 + q_1 = 13/2$）得 $\vec h_1^{(3)} = [2/13, 1/13, 1/2]^\top$，折算远端块 $\frac{1}{2}[8, -2]^\top / 13 = [4, -1]^\top / 13$，拼上本地块恰好恢复 $[2, 1, 4, -1]^\top / 13$——**节点 1 同样抵达集中式最优解，MSE 锁定为 $2/13 \approx 0.154$。**

#### 陈旧接收权重会暂时增加误差

在这三步快速收敛背后，藏着一个实时实现里极易忽略的瞬态现象：**第 2 步节点 2 刚将广播换为 $\vec f_2^{(2)} = [8, -2]^\top / 13$，而第 3 步尚未轮到节点 1 重算权重时，节点 1 的实时输出发生了什么？**

在此空档期，节点 $1$ 仍用第 $1$ 步针对旧广播 $z_2 = x_3$ 算出的接收系数 $g_1^{(1)} = 8/25$ 去乘新广播 $\frac{8x_3 - 2x_4}{13}$，此时实际生效的全局权重变为：

$$\begin{aligned}
\vec w_{1,\mathrm{stale}}
&=\big[\tfrac{4}{25},\;\tfrac{2}{25},\;
\tfrac{8}{25}\cdot\tfrac{8}{13},\;
-\tfrac{8}{25}\cdot\tfrac{2}{13}\big]^\top\\
&=\frac{1}{325}[52,\;26,\;64,\;-16]^\top.
\end{aligned}$$

代回式(13-3)核对真实代价：目标幅度响应跌至 $\frac{52 + 13 + 128 + 8}{325} = \frac{201}{325}$，目标失真升至 $(1 - 201/325)^2 = \frac{15376}{105625}$，残余噪声功率为 $\frac{52^2 + 26^2 + 64^2 + 16^2}{325^2} = \frac{7732}{105625}$。总均方误差反弹至 $\frac{23108}{105625} \approx 0.219$，高于第 $1$ 步的 $0.160$，直到第 $3$ 步节点 $1$ 把接收系数调整为 $1/2$ 才回落。

这一算例说明：DANSE 的理论单调下降指的是全网**共享代理代价**在一致状态下的演化，不应误解为“任意节点一更新广播，其余未更新节点的实时输出也会立刻单调变好”。评测分布式算法时，应按每一步全网实际生效的最新广播与各节点缓存接收系数重组有效权重再评分。

![图65：集中式、本地与压缩方向的误差分解](../figures/fig65_distributed_compression.png)

图 65 对比了 §13.7 空间白噪声与 §13.8 跨节点相关噪声下的六种固定权重方案。纵轴为无量纲归一化均方误差（NMSE）；橙色柱与蓝色斜纹柱分别表示解析目标失真与解析噪声残留，柱顶白色菱形为 16 位合成音频在 $28800$ 点稳窗上重读测得的实际总误差比（标注保留三位有效数字）：

- **子图 (a) 空间不相关噪声**：仅靠节点 $1$ 本地双麦时，目标失真（$16/81 \approx 0.198$）与噪声残留（$20/81 \approx 0.247$）都偏高，总 NMSE 达 $4/9 \approx 0.444$；四麦集中式降至 $2/13 \approx 0.154$（失真 $4/169$、噪声 $22/169$）；节点 $2$ 发送单路正确广播 $2x_3 - \frac{1}{2}x_4$ 时，柱高与构成和集中式完全一致，印证了式(13-11)的任务无损性。
- **子图 (b) 相关噪声**：四麦集中式借助跨节点噪声相关性将总 NMSE 进一步压至 $8/69 \approx 0.116$；若远端沿用白噪声旧方向，因丢失阻塞噪声参考支路而停留在 $2/13 \approx 0.154$；改发融合目标与阻塞参考方向的单路适配广播 $11x_3 - 24x_4$ 后，再次恢复集中式下界 $8/69 \approx 0.116$。各方案的白色菱形实测值均与解析柱顶紧密吻合。

<a name="sec-13-10"></a>

### 13.10 顺序、同时、松弛与异步的保证分别是什么

#### 固定精确统计的顺序收敛 [★★★ 专题深化]

在 §13.9 的白噪声算例里，顺序 DANSE 三步就到达终点；而在 §13.8 的跨节点相关噪声中，两节点存在噪声耦合，需要多轮交替逼近。Bertrand 与 Moonen 在 [Part I §III-B 与 §IV-B](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf) 中证明了顺序更新的全局收敛性，下面在单源单路广播模型（$Q = S = 1$）下用分块矩阵完整拆解其证明。

为什么各节点只在自己的压缩低维空间里埋头求解，全网却能共同落到集中式全局最优？关键在于两件事：第一，除掉各自的参考尺度 $c_u$ 后，所有节点其实在轮流优化**同一张**严格凸二次碗面 $J_s(\tilde{\vec w})$；第二，每次轮转激活节点 $u$ 时，上一轮的全网权重已经落在当前压缩子空间 $\operatorname{range}(\mathbf T_u^{(i)})$ 里，且本地块 $\mathbf I_{M_u}$ 完整覆盖了节点 $u$ 的全部自由度，像接力坐标下降一样把误差一步步推向碗底。

在精确平稳二阶统计、$\mathbf R_{xx} \succ 0$（不要求源传递向量满秩）及各节点参考目标 $d_u = c_u s$（$c_u \ne 0$）的设定下，结合 §13.3 的严格凸二次代价式(13-3)与 §13.5 的块稀疏投影 $\mathbf T_u$ 及有效全局权重式(13-9)，定义公共干源目标 $s$ 的互相关向量 $\vec r_{xs} = \mathbb{E}[\vec x s^*] = \phi_s\vec a$ 与公共全局代理代价 $J_s(\tilde{\vec w}) = \mathbb{E}[|s - \tilde{\vec w}^H\vec x|^2]$，按三步完成分块矩阵不动点证明：

1. **第一步：各节点极小化同一全局代理代价 $J_s$。** 对节点 $u$ 的任意局部权重 $\vec h_u = [\vec f_u^\top, \vec g_u^\top]^\top$，提出非零参考常数 $c_u$，并定义归一化局部权重 $\tilde{\vec h}_u = \vec h_u / c_u^*$，由此 $(\mathbf T_u\tilde{\vec h}_u)^H = \frac{1}{c_u}(\mathbf T_u\vec h_u)^H$：

    $$\begin{aligned}
    J_u(\mathbf T_u\vec h_u)
    &=\mathbb{E}\big[|c_u s-(\mathbf T_u\vec h_u)^H\vec x|^2\big]\\
    &=|c_u|^2\,\mathbb{E}\big[|s-(\mathbf T_u\tilde{\vec h}_u)^H\vec x|^2\big]\\
    &=|c_u|^2\,J_s(\mathbf T_u\tilde{\vec h}_u).
    \end{aligned}$$

    因子 $|c_u|^2 > 0$ 与优化变量无关。因此，节点 $u$ 求解局部正规方程(13-8)，严格等价于把公共集中式代价 $J_s(\tilde{\vec w})$ 限制在压缩子空间 $\operatorname{range}(\mathbf T_u^{(i)})$（由 $[\vec x_u^\top, (\vec z_{-u}^{(i)})^\top]^\top$ 张成）内求全局极小。

2. **第二步：子空间包含与单调不增。** 设第 $i$ 步刚由前一活动节点 $p$ 算出归一化全局权重 $\tilde{\vec w}^{(i)}$，且节点 $p$ 已把自己的新本地块 $\vec f_p^{(i)} = c_p^*\tilde{\vec w}_p^{(i)}$ 设为最新广播。于是对全网每个节点 $v = 1, \ldots, U$，全局向量 $\tilde{\vec w}^{(i)}$ 的第 $v$ 块都是当前广播 $\vec f_v^{(i)}$ 的复标量倍 $\tilde{\vec w}_v^{(i)} = \beta_v^{(i)}\vec f_v^{(i)}$：对刚更新的节点 $p$ 取 $\beta_p^{(i)} = 1 / c_p^*$；对其余节点 $v \ne p$，第 $v$ 块本身由节点 $p$ 乘以接收系数得到，故 $\beta_v^{(i)} = g_{pv}^{(i)} / c_p^*$。

    此时令牌交给节点 $u$，其投影矩阵 $\mathbf T_u^{(i)}$ 在第 $u$ 块为单位阵 $\mathbf I_{M_u}$、在其余块 $v \ne u$ 为 $\vec f_v^{(i)}$。构造候选局部权重 $\bar{\vec h}_u$：本地块取 $\tilde{\vec w}_u^{(i)}$，远端接收系数取 $\{\beta_v^{(i)}\}_{v\ne u}$，逐块相乘得到：

    $$\begin{aligned}
    \big[\mathbf T_u^{(i)}\bar{\vec h}_u\big]_u
    &=\mathbf I_{M_u}\tilde{\vec w}_u^{(i)}=\tilde{\vec w}_u^{(i)},\\
    \big[\mathbf T_u^{(i)}\bar{\vec h}_u\big]_v
    &=\beta_v^{(i)}\vec f_v^{(i)}=\tilde{\vec w}_v^{(i)}
      \quad(v\ne u),\\
    \Longrightarrow\quad
    \tilde{\vec w}^{(i)}
    &=\mathbf T_u^{(i)}\bar{\vec h}_u
      \in\operatorname{range}\big(\mathbf T_u^{(i)}\big).
    \end{aligned}$$

    上一步全局解 $\tilde{\vec w}^{(i)}$ 已位于节点 $u$ 的可行子空间内，因此新最优解 $\tilde{\vec w}^{(i+1)}$ 必然满足 $J_s(\tilde{\vec w}^{(i+1)}) \le J_s(\tilde{\vec w}^{(i)})$；新广播 $\vec f_u^{(i+1)} = c_u^*\tilde{\vec w}_u^{(i+1)}$ 又将该包含性质传递给下一节点。在几何上，这好比 $U$ 个人站在开口向上的光滑大碗壁上，轮流沿着自己掌控的那组坐标轴径直滑向当前截面最低点，再把落点稳稳交棒给下一人，合力滑向唯一碗底。

    因为 $\tilde{\vec w}^{(i+1)}$ 是二次碗面 $J_s$ 在包含 $\tilde{\vec w}^{(i)}$ 的子空间内的极小点，两者之差 $\Delta\tilde{\vec w}^{(i)} = \tilde{\vec w}^{(i+1)} - \tilde{\vec w}^{(i)}$ 与最优一阶条件正交，展开式(13-10)同型二次差并由 $\mathbf R_{xx} \succ 0$ 的强凸性得：

    $$J_s(\tilde{\vec w}^{(i)})-J_s(\tilde{\vec w}^{(i+1)})
    =(\Delta\tilde{\vec w}^{(i)})^H\mathbf R_{xx}\Delta\tilde{\vec w}^{(i)}
    \ge\lambda_{\min}(\mathbf R_{xx})\,\|\Delta\tilde{\vec w}^{(i)}\|_2^2.$$

    单调不增且有下界 $J_s^\star \ge 0$ 保证左侧代价差趋于零，又因 $\lambda_{\min}(\mathbf R_{xx}) > 0$，相邻权重步差必然满足 $\|\tilde{\vec w}^{(i+1)} - \tilde{\vec w}^{(i)}\|_2 \to 0$。

3. **第三步：驻点处局部正规方程堆叠出完整集中式方程。** 设轮转抵达非零广播不动点 $\tilde{\vec w}^\circ$，在此处激活任意节点 $u$ 都满足归一化局部正规方程 $(\mathbf T_u^\circ)^H\mathbf R_{xx}\tilde{\vec w}^\circ = (\mathbf T_u^\circ)^H\vec r_{xs}$。记全局残差 $\vec\rho^\circ = \mathbf R_{xx}\tilde{\vec w}^\circ - \vec r_{xs}$，按节点分块写作 $\vec\rho^\circ = [(\vec\rho_1^\circ)^\top, \ldots, (\vec\rho_U^\circ)^\top]^\top$。

    观察 $(\mathbf T_u^\circ)^H$ 的前 $M_u$ 行恰好在第 $u$ 块为单位阵 $\mathbf I_{M_u}$、其余块全为零，展开 $(\mathbf T_u^\circ)^H\vec\rho^\circ = \vec 0$ 并取出前 $M_u$ 行：

    $$\begin{aligned}
    (\mathbf T_u^\circ)^H\vec\rho^\circ
    &=\begin{bmatrix}
      \mathbf I_{M_u}\vec\rho_u^\circ\\
      \big\{(\vec f_v^\circ)^H\vec\rho_v^\circ\big\}_{v\ne u}
    \end{bmatrix}
    =\vec 0\\
    \Longrightarrow\quad
    \vec\rho_u^\circ
    &=\big[\mathbf R_{xx}\tilde{\vec w}^\circ-\vec r_{xs}\big]_u
    =\vec 0,\qquad u=1,\ldots,U.
    \end{aligned}$$

    把 $u = 1, \ldots, U$ 的 $U$ 个分块零残差纵向拼起，恰好构成完整的 $M$ 维集中式维纳—霍夫方程 $\mathbf R_{xx}\tilde{\vec w}^\circ = \vec r_{xs}$，由此唯一确定全局最优解 $\vec w_u^\star = c_u^*\tilde{\vec w}^\circ = \mathbf R_{xx}^{-1}\vec r_{xd_u}$。

用 §13.9 的两节点白噪声轮转就能直接验算上述三步：初始纯本地 $J_s = 4/9 \approx 0.444$；第 $1$ 步节点 $1$ 得 $\tilde{\vec w}^{(1)} = [4, 2, 8, 0]^\top / 25$（$J_s = 4/25 = 0.160$），取 $\bar{\vec h}_2 = [8/25, 0, 1]^\top$ 恰好满足 $\mathbf T_2^{(1)}\bar{\vec h}_2 = \tilde{\vec w}^{(1)}$。

第 $2$ 步节点 $2$ 得 $\tilde{\vec w}^{(2)} = [2, 1, 4, -1]^\top / 13$（$J_s = 2/13 \approx 0.154$），取 $\bar{\vec h}_1 = [2/13, 1/13, 1/2]^\top$ 满足 $\mathbf T_1^{(2)}\bar{\vec h}_1 = \tilde{\vec w}^{(2)}$，且全网残差 $\mathbf R_{xx}\tilde{\vec w}^{(2)} - \vec r_{xs} = \vec 0$。

当同时估计 $S > 1$ 个潜在源时（见 §13.11），只要各节点目标均为同一 $S$ 维源向量的可逆线性变换且广播路数 $Q = S$，上述三步以矩阵形式原样成立。需要留意三类失效边界：若某节点广播塌缩为零向量（或高维接收矩阵 $\mathbf G_{uv}$ 奇异），局部协方差将失秩并可能陷入零测度鞍点；若广播路数 $Q < S$，则子空间不足以容纳多源最优解；此外本定理依赖精确平稳统计，不替写死不动的固定波束背书。

#### 同时更新使用的输入马上改变

顺序轮转每次只激活一个节点，其余 $U - 1$ 个节点都在等待。能否让全网 $U$ 个节点同时基于上一轮的广播解局部方程，再一起切换成新广播？这就是**同时更新（Simultaneous DANSE）**。

这种做法存在耦合风险：节点 $1$ 假设节点 $2$ 继续发送旧广播 $\vec f_2^i$，与此同时节点 $2$ 假设节点 $1$ 继续发送旧广播 $\vec f_1^i$。当两者同时上线新广播的一刻，彼此求解时依赖的远端输入全都变了——如同两人在走廊迎面让路时同时朝同一侧跨步。

因此，各节点分块各自最优并不自动保证同时切换一定稳定下降。例如在 $3 \times 3$ 对称正定耦合矩阵（主对角 $1$、非对角 $0.9$）上做无松弛 Jacobi 同时替换（$\alpha = 1$），误差按放大因子 $-1.8$ 剧烈震荡发散，迭代分量依次跳出 $1 \to -0.8 \to 2.44 \to -3.392 \to \cdots$；只有把步长压到 $\alpha = 1/2 < 5/7$ 后才平稳收敛（完整推导见 [E13-14](#e13-14)）。

为了阻尼同时更新的震荡，工程上常引入步长 $0 < \alpha_i \le 1$，把旧本地广播权重与刚求出的新局部权重 $\vec f_{u,\mathrm{new}}$ 做凸混合（简化松弛更新）：

$$\begin{aligned}
\vec f_u^{i+1}
&=(1-\alpha_i)\vec f_u^i+\alpha_i\vec f_{u,\mathrm{new}}.
\end{aligned}\tag{13-13}$$

使用式(13-13)时，实现文档须写清接收系数 $\vec g_u$ 是否同步松弛，以及实时输出采用哪一版系数。在本章四麦相关噪声锚点上，$\alpha_i = 1$ 与 $\alpha_i = 0.5$ 在数值上都能收敛，但“固定步长小于 $1$”本身并不能在理论上保证任意病态矩阵下的全局收敛。

图 169 把顺序轮询、同时更新、基底对齐松弛（$rS$-DANSE$^+$）与异步更新（$rA$-DANSE$^+$）四种协议的收敛行为与稳定性边界并排对照。

![图169：分布式 DANSE 四种更新协议的超额均方误差收敛轨迹与稳定性条件](../figures/fig169_danse_update_convergence.png)

读图 169 可以一眼区分四类更新协议的脾气：

- **子图 (a) 收敛轨迹**：顺序轮询（蓝色实线）单调逼近集中式最优；强耦合下的无松弛同时更新（红色虚线，$\alpha = 1$）因双向同步切换发生过冲振荡发散；引入基底对齐与递减步长的 $rS$-DANSE$^+$（绿点划线）和 $rA$-DANSE$^+$（橙点线）均稳步收敛。
- **子图 (b) 四类协议要点**：卡片概括了每次激活节点数、并发冲突风险、基底对齐要求与样本时钟前提，便于对照后文定理选型。

#### 有证明的松弛版本多了一步优化 [★★ 进阶选读]

为什么直接把旧广播与新解线性相加的式(13-13)难以给出一般收敛证明？看一个一维标量小例就能立刻明白：假设旧广播恰好带负号 $z^{\mathrm{old}} = -s$，而本轮新解指向正号 $z^{\mathrm{new}} = +s$——两者张成的是一模一样的一维子空间；可若直接取半步混合 $\frac{1}{2}(-s) + \frac{1}{2}(+s) = 0$，有效方向当场抵消归零。只有先求一个对齐因子 $G_{uu} = -1$ 把旧广播翻回 $+s$，再做混合才能保住子空间。

> **多源矩阵记号速览（$Q$ 路广播，衔接 §13.11）**
> - **本地滤波与压缩矩阵**：全连接 DANSE 全程统一使用粗体 $\mathbf F_u \in \mathbb{C}^{M_u \times Q}$ 表示节点 $u$ 的本地压缩矩阵（单源即 $\vec f_u$，部分文献记 $\mathbf W_{uu}$）；仅在 §13.11 树形 TI-DANSE 中另引入逆归一化发送矩阵 $\mathbf P_u = \mathbf F_u\mathbf G_u^{-1} \in \mathbb{C}^{M_u \times Q}$。
> - **$Q$ 路压缩广播流**：全连接节点 $u$ 将本地观测 $\vec x_u$（部分文献记 $\vec y_u$）压缩为 $\vec z_u = \mathbf F_u^H\vec x_u \in \mathbb{C}^{Q \times 1}$，第 $i$ 轮全网拼接为 $\vec z^i = [(\vec z_1^i)^\top, \ldots, (\vec z_U^i)^\top]^\top \in \mathbb{C}^{UQ \times 1}$。
> - **多通道目标与接收组合矩阵**：节点 $u$ 待恢复的 $Q$ 路参考目标记为 $\vec d_u \in \mathbb{C}^{Q \times 1}$，对应多通道目标矩阵 $\mathbf D$ 或 §13.11 的 $\mathbf B_u$（$Q = 1$ 时即标量 $d_u$）；下游节点 $v$ 作用于 $\vec z_u$ 的组合矩阵记为 $\mathbf G_{v,u} \in \mathbb{C}^{Q \times Q}$。

下面进一步说明多路广播的基底不变性，以及 Bertrand 与 Moonen 在 **$rS$-DANSE$^+$**（[Part II §IV-B](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf)）中如何用子空间基底对齐消除抵消风险。

从几何上看，一组线性压缩流真正传给全网的不是某几个特定坐标数字，而是这 $Q$ 列向量张成的**子空间**。只要在发送端对这 $Q$ 路流做任意可逆的线性混洗（如旋转、缩放或换号），接收端只需做逆混洗就能还原一模一样的增强波形——这正是松弛平均前必须先对齐坐标系的根源。

回看 §13.5 有效全局权重 $\mathbf W_{v,\mathrm{eff}}$ 的分块乘法规则：节点 $u$ 发送 $Q$ 路流 $\vec z_u = \mathbf F_u^H\vec x_u$，下游节点 $v$ 用组合矩阵 $\mathbf G_{v,u} \in \mathbb{C}^{Q \times Q}$ 合成 $\mathbf G_{v,u}^H\vec z_u = (\mathbf F_u\mathbf G_{v,u})^H\vec x_u$。

据此可以直接验证**广播基底不变性**：将压缩矩阵 $\mathbf F_u \in \mathbb{C}^{M_u \times Q}$ 右乘任意可逆 $\mathbf Q_u \in \mathbb{C}^{Q \times Q}$ 得 $\tilde{\mathbf F}_u = \mathbf F_u\mathbf Q_u$，并令下游组合矩阵取 $\tilde{\mathbf G}_{v,u} = \mathbf Q_u^{-1}\mathbf G_{v,u}$，使线性算子 $\tilde{\mathbf G}_{v,u}^H = \mathbf G_{v,u}^H\mathbf Q_u^{-H}$ 右吸 $\mathbf Q_u^{-H}$：

$$\begin{aligned}
\tilde{\vec z}_u
&=\tilde{\mathbf F}_u^H\vec x_u
 =(\mathbf F_u\mathbf Q_u)^H\vec x_u
 =\mathbf Q_u^H\vec z_u,\\
\tilde{\mathbf G}_{v,u}^H\tilde{\vec z}_u
&=\big(\mathbf G_{v,u}^H\mathbf Q_u^{-H}\big)\big(\mathbf Q_u^H\vec z_u\big)
 =\mathbf G_{v,u}^H\vec z_u.
\end{aligned}$$

两行等式清楚表明：右乘可逆 $\mathbf Q_u$ 不改变列空间 $\operatorname{range}(\tilde{\mathbf F}_u) = \operatorname{range}(\mathbf F_u)$。下游节点把 $\mathbf Q_u^{-H}$ 吸收进组合算子 $\mathbf G_{v,u}^H$ 后，有效全局权重分块 $\tilde{\mathbf F}_u\tilde{\mathbf G}_{v,u} = \mathbf F_u\mathbf Q_u\mathbf Q_u^{-1}\mathbf G_{v,u} = \mathbf F_u\mathbf G_{v,u}$ 与物理输出均保持完全不变。

为了在松弛混合前把旧压缩矩阵 $\mathbf F_u^i$ 对齐到本轮新解 $\mathcal F_u(\{\mathbf F_v^i\})$ 的目标坐标系，$rS$-DANSE$^+$ 让节点 $u$ 先在仅包含广播流的空间求解 $UQ$ 维辅助 LMMSE 问题。设 $\mathbf R_{xx}\succ 0$，且本轮每个压缩矩阵 $\mathbf F_v^i$ 均列满秩，则广播协方差 $\mathbf R_{zz,i}$ 可逆。

$$\begin{aligned}
\hat{\mathbf G}_u^{i+1}
&=\arg\min_{\mathbf G\in\mathbb{C}^{UQ\times Q}}
\mathbb{E}\bigl[\|\vec d_u-\mathbf G^H\vec z^i\|_2^2\bigr]\\
&=\mathbf R_{zz,i}^{-1}\mathbf R_{z d_u,i}.
\end{aligned}$$

这个秩条件与 [§13.5](#sec-13-5) 的局部协方差判据相同，只是辅助问题连本节点也使用压缩信号。若某节点在两列使用完全相同的非零权重，该节点的两路广播完全相同，$\mathbf R_{zz,i}$ 便会奇异，即使原始观测协方差为单位阵也一样。退化检测见 [E13-07](#e13-07)。

随后抽出作用于自身旧广播 $\vec z_u^i$ 的 $Q \times Q$ 子块 $\mathbf G_{uu}^{i+1}$。它的直觉很直接：如果节点 $u$ 此刻只靠全网旧广播 $\vec z^i$ 拼凑自己的目标 $\vec d_u$，$\mathbf G_{uu}^{i+1}$ 正是施加在自身旧广播上的最优旋转与缩放刻度。将旧广播 $\mathbf F_u^i$ 右乘 $\mathbf G_{uu}^{i+1}$，就把旧广播对齐到与新局部解 $\mathcal F_u(\{\mathbf F_v^i\})$ 一致的目标坐标系，再按步长 $\alpha_i$ 做凸组合就不会因符号或旋转错位而抵消：

$$\begin{aligned}
\mathbf F_u^{i+1}
&=(1-\alpha_i)\mathbf F_u^i\mathbf G_{uu}^{i+1}
+\alpha_i\mathcal F_u(\{\mathbf F_v^i\}).
\end{aligned}\tag{13-14}$$

Bertrand 与 Moonen 的定理 IV.1 给出了带基底对齐的同时更新 $rS$-DANSE$^+$ 的收敛结论。定理假设 $\mathbf R_{xx} \succ 0$、二阶统计精确已知，且 $Q=S$。所有节点的目标均为同一 $S$ 维潜在源向量的可逆变换 $\vec d_u = \mathbf B_u\vec s$（见 [§13.11](#sec-13-11)），确定性步长 $\{\alpha_i\}$ 满足以下三条条件。本章按矩阵逆来写更新式，使用这个结论前还须确认每轮的辅助求解与局部求解均有定义。

$$\begin{gathered}
\alpha_i\in(0,1],\\
\lim_{i\to\infty}\alpha_i=0,\\
\sum_{i=0}^{\infty}\alpha_i=\infty.
\end{gathered}\tag{13-15}$$

步长趋于零，使迭代后期同时更新的相互扰动减弱。步长之和发散，意味着算法没有固定的总步长预算。这组确定性条件无需额外要求步长平方之和有限。省去辅助基底对齐优化的简化版本，原论文 §IV-C 给出的是仿真结果。

回到 §13.7 四麦白噪声锚点（$Q = 1, d_1 = s$）看一个最小反例：假设第 $i$ 轮节点 $1$ 持有符号翻转的广播 $\vec f_1^i = -[2, 1]^\top / 13$（相当于 $\mathbf Q_1 = -1$），节点 $2$ 持有 $\vec f_2^i = [4, -1]^\top / 13$，本轮新局部解为 $\mathcal F_1 = +[2, 1]^\top / 13$。若直接用未对齐的式(13-13)取 $\alpha_i = 0.5$，新旧相加变成 $\frac{1}{2}(-[2, 1]^\top/13) + \frac{1}{2}([2, 1]^\top/13) = \vec 0$，广播瞬间塌缩为零。

改用 $rS$-DANSE$^+$ 后，纯广播辅助方程 $\mathbf R_{zz,i}\hat{\mathbf G}_1^{i+1} = \vec r_{zd_1,i}$ 精确解出 $\hat{\mathbf G}_1^{i+1} = [-1, 1]^\top$，即自对齐因子 $G_{11}^{i+1} = -1$。于是 $\vec f_1^i G_{11}^{i+1} = +[2, 1]^\top / 13$ 与新解同号，式(13-14)输出 $\vec f_1^{i+1} = +[2, 1]^\top / 13$，零抵消保持最优子空间。

常值 $0.5$ 和几何步长 $2^{-i-1}$ 分别违反式(13-15)的趋零与累积步长条件（见 [E13-15](#e13-15)）。即使步长满足条件，也要检查更新后的广播秩。

设两节点分别观测 $(x_{11},x_{12})$ 和 $x_2$，三路均为零均值、互不相关且方差为 $1$。两个节点都估计 $s=x_{11}+\eta$，其中 $\eta$ 为独立的零均值、单位方差噪声。起始广播为 $x_{11}$ 和 $x_2$，所以首轮 $\mathbf R_{zz,0}=\mathbf I_2$。节点 2 的对齐系数和新局部权重均为零，节点 1 仍广播 $x_{11}$。于是次轮 $\mathbf R_{zz,1}=\operatorname{diag}(1,0)$，辅助逆矩阵不存在。

单个对齐子块奇异时，应检查它与新局部解混合后的广播是否仍列满秩。实际遇到零广播可参考 [E13-07](#e13-07) 剔除无信息支路并回退。

对照原论文阅读时可记一下字母对应：原文用 $J, K, Q$ 依次表示节点数、广播路数与源数，对应本章的 $U, Q, S$，因此原文的 $K = Q$ 在本章记作 $Q = S$。

#### 异步更新仍需样本时间轴 [★★★ 专题深化]

$rA$-DANSE$^+$ 允许各节点在不同的时刻更新滤波参数。[原论文定理 IV.2](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf) 沿用前述统计和全局步长条件，式(33)要求每个节点更新无穷多次，脚注 8 要求参与融合的音频采样时刻同步。下面这个算例表明，按式(35)使用全局步长时，允许任意稀疏的更新时刻会留下一个收敛漏洞。

设节点 1 观测 $x_{11},x_{12}$，节点 2 观测 $x_2$，三路观测均为零均值、互不相关且方差为 $1$。两个节点的共同目标为 $s=x_{11}+x_2+\eta$，其中 $\eta$ 是独立的零均值、单位方差噪声。每个节点广播一路。节点 2 每轮更新，广播一直是 $x_2$。节点 1 以 $[1,1]^\top$ 初始化，只在 $i=2^m$（$m=0,1,\ldots$）更新。全局步长 $\alpha_i=1/(i+1)$ 满足式(13-15)，但节点 1 的有效步长之和有限，因为 $1/(2^m+1)<2^{-m}$。

节点 1 直接使用本地观测时，新解在本地的权重为 $[1,0]^\top$。若旧广播权重为 $[1,r]^\top$（斜率 $r>0$），则旧广播 $z_1 = x_{11} + r x_{12}$ 的方差为 $1+r^2$、与目标 $s$ 的互相关为 $1$，且与节点 2 的 $z_2 = x_2$ 互不相关。因此辅助方程解出自对齐因子 $G_{11} = 1/(1+r^2)$，对齐后的旧权重为 $[1,r]^\top/(1+r^2)$，按式(13-14)与新解 $[1,0]^\top$ 混合得：

$$\begin{aligned}
\vec f_1^{\mathrm{next}}
&=(1-\alpha_i)\frac{1}{1+r^2}\begin{bmatrix}1\\r\end{bmatrix}
  +\alpha_i\begin{bmatrix}1\\0\end{bmatrix}
 =\frac{1}{1+r^2}\begin{bmatrix}1+\alpha_i r^2\\ (1-\alpha_i)r\end{bmatrix},\\
r_{\mathrm{next}}
&=\frac{(1-\alpha_i)r}{1+\alpha_i r^2}.
\end{aligned}$$

由于斜率 $r$ 从 $1$ 开始递减，始终有 $1+\alpha_i r^2 \le 1+\alpha_i$，每次至少保留旧斜率的 $(1-\alpha_i)/(1+\alpha_i)$ 倍。代入更新时刻 $i = 2^m$ 对应的 $\alpha_i = 1/(2^m+1)$，化简得该下界因子为 $\frac{2^m}{2^m+2} = \frac{1}{1+2^{1-m}}$。

由 $1+x\le e^x$ 及 $\sum_{m=0}^{\infty}2^{1-m}=4$，这些因子的乘积至少为 $e^{-4}>0$。因此节点 1 的广播不能收敛到只含 $x_{11}$ 的方向。按递推计算，斜率约收敛至 $0.13283$，节点 2 的均方误差 $1+r^2/(1+r^2)$ 约为 $1.01734$，集中式最优误差为 $1$。

工程实现可按各节点自身的更新次数设调和步长，以排除这个有限总步长的问题。采用节点本地步长属于另一种迭代配置，其完整收敛条件需单独核对。

需要把“参数更新异步”与“ADC 采样时钟异步”严格区分开。如果两台设备的硬件晶振存在采样率偏移（SRO），同一帧编号下的跨节点相位差每秒都会旋转，底层的平稳空间协方差模型式(13-2)本身便不再成立。

在真实设备上，有限快拍涨落、说话人移动、广播切换引起的坐标跳变、VAD 误检漏检、对角加载、传输抖动与定点量化都会叠加在理想轨迹之上，须如 §13.13～§13.15 那样逐环核验。

<a name="sec-13-11"></a>

### 13.11 多目标与网络拓扑：广播维数决定保留哪些方向

#### 两个目标不能只检查一个权重

当场景中同时存在 $S$ 个独立目标声源（或 $S$ 维空间展宽目标）时，式(13-1)扩展为多源观测模型 $\vec x = \mathbf A\vec s + \vec n$，其中 $\mathbf A \in \mathbb{C}^{M \times S}$ 为多源传递矩阵，$\vec s \in \mathbb{C}^{S \times 1}$ 为潜在源向量。

设节点 $u$ 希望恢复 $Q$ 维目标声像向量 $\vec d_u = \mathbf B_u\vec s$（$\mathbf B_u \in \mathbb{C}^{Q \times S}$），对应的集中式最优权重矩阵 $\mathbf W_u^\star \in \mathbb{C}^{M \times Q}$ 满足多右端项正规方程。要使固定压缩矩阵 $\mathbf T_u$ 对全部 $Q$ 路输出同时保持 LMMSE 无损，式(13-11)自然推广为列空间包含关系：

$$\begin{aligned}
\mathbf R_{xx}\mathbf W_u^\star&=\mathbf R_{xd_u},\\
\operatorname{range}(\mathbf W_u^\star)
&\subseteq\operatorname{range}(\mathbf T_u).
\end{aligned}\tag{13-16}$$

式中互相关矩阵定义为 $\mathbf R_{xd_u} = \mathbb{E}[\vec x\vec d_u^H] \in \mathbb{C}^{M \times Q}$。评估多输出系统时，除了总误差迹之外，还要逐路检查每个目标的单独误差，避免一路无损掩盖另一路退化。当 $Q = S$ 且各 $\mathbf B_u$ 均可逆时，所有节点共享同一 $Q$ 维最优列空间 $\operatorname{range}(\mathbf R_{xx}^{-1}\mathbf R_{xs})$，§13.10 的顺序与 $rS$-DANSE$^+$ 收敛定理直接适用。

下面用四麦双源正交算例，把“两个独立目标为何至少需要两路广播”算清楚。设两个零均值源 $s_1, s_2$ 互不相关、方差均为 $1$，空间白噪声 $\mathbf R_{nn} = \mathbf I_4$，两节点（节点 $1$ 含麦 $1, 2$，节点 $2$ 含麦 $3, 4$）的传递矩阵为：

$$\mathbf A=\begin{bmatrix}
1 & 0\\
0 & 1\\
1 & 1\\
1 & -1
\end{bmatrix}.
\tag{13-17}$$

矩阵 $\mathbf A$ 两列内积为 $0 + 0 + 1 - 1 = 0$（正交），每列范数平方均为 $3$。因此四麦集中式估计 $s_1, s_2$ 完全解耦，每路的最小 MSE 都是 $1/(1 + 3) = 1/4 = 0.25$。

若只靠节点 $1$ 本地观测 $x_1 = s_1 + n_1$ 与 $x_2 = s_2 + n_2$，两路 MSE 均为 $1/(1 + 1) = 1/2 = 0.50$。假设节点 $2$ 受带宽限制只广播**一路**和信号 $z_2 = x_3 + x_4 = 2s_1 + (n_3 + n_4)$，则 $s_2$ 正负相消归零：节点 $1$ 估计 $s_1$ 的 MSE 降到集中式 $1/4$，但估计 $s_2$ 时远端帮不上忙，MSE 仍停在 $1/2$。

只有把广播扩充到 $Q = 2$ 路，同时发送和信号 $x_3 + x_4$ 与差信号 $x_3 - x_4 = 2s_2 + (n_3 - n_4)$，才满足式(13-16)的两维列空间包含，两目标同时恢复最优误差 $1/4$（见 [E13-06](#e13-06)）。

#### 完全图、树与通信求和不是同一个实现

前面讨论的经典 DANSE 假定网络是**全连接图（fully connected）**：每个节点的广播都能被其余 $U - 1$ 个节点直接收到。在大跨度会议厅、车载总线或多跳物联网中，节点常只能与相邻节点通信，形成链、星、树或一般连通图。

在无环**树形拓扑**中，基础通信原语是**逐跳同样本求和（in-network sum）**：各节点生成 $Q$ 维向量 $\vec z_u$，先自叶向根逐层累加（up-cast）得到全网总和 $\vec z_{\mathrm{sum}} = \sum_{v=1}^U \vec z_v$，再自根向叶分发（down-cast）；每个节点减去自身的 $\vec z_u$，就获得其余节点之和 $\vec z_{-u,\mathrm{sum}} = \vec z_{\mathrm{sum}} - \vec z_u$。

拿三节点链 $1 \leftrightarrow 2 \leftrightarrow 3$（根为节点 $1$，同帧标量 $z_1 = 1, z_2 = 2, z_3 = 3$）口算一遍消息流就能看透：上行两跳 $3 \to 2$ 发 $3$、$2 \to 1$ 发 $2 + 3 = 5$，根节点算出总和 $1 + 5 = 6$；下行两跳沿 $1 \to 2 \to 3$ 传回 $6$，各节点减去自身后立刻拿到其余节点之和 $5, 4, 3$——仅用 $2(U - 1) = 4$ 条有向消息，前提是所有相加数据包严格对齐同一采样时刻（[E13-16](#e13-16)）。

图 170 把全连接完全图、星形中心汇聚与树形 TI-DANSE 三种拓扑的通信链路、跳数与局部维数放在一起对比。

![图170：无线声学传感器网络三种拓扑的链路带宽、跳数延迟与局部维数对照](../figures/fig170_wasn_topology_comm_latency.png)

需要分清：**树上消息求和本身还不等于完整的拓扑无关 DANSE（TI-DANSE）**。在全连接网络中，节点 $u$ 要为其余 $U - 1$ 个邻居分别保留接收通道，局部维数 $L_u = M_u + (U - 1)Q$ 随节点数线性增长，单机矩阵分解计算量按 $O(U^3)$ 急剧攀升；而树形 TI-DANSE 每条树边恒只传 $Q$ 路聚合流，所有远端贡献合并为单个 $Q$ 维向量 $\vec z_{-u,\mathrm{sum}}$，把每个节点的局部维数锁死在 $M_u + Q$，不再随全网规模 $U$ 膨胀。

先看单路标量（$Q = 1$）下如何把本地项和邻居总和塞进同一把尺子：把局部输出中的非零接收标量 $g_u^*$ 提作公因子，得 $\hat d_u = \vec f_u^H\vec x_u + g_u^*\sum_{v\ne u} z_v = g_u^*\bigl((\vec f_u / g_u)^H\vec x_u + \sum_{v\ne u} z_v\bigr)$——发送端把本地权重除以 $g_u$ 再广播，本地贡献就能直接和邻居总和相加。

推广到多路广播（$Q \ge 1$），Szurley、Bertrand 与 Moonen 在 TI-DANSE（*IEEE TSIPN* 3(1)，2017 / [技术报告 15-87 §III–IV](https://homes.esat.kuleuven.be/~abertran/reports/15-87.pdf)）中把标量除法推广为**发送端逆变换规范化**：记节点 $u$ 的本地滤波块为 $\mathbf F_u$（原文记作 $\mathbf W_{uu}$）、作用于邻居总和的可逆接收矩阵为 $\mathbf G_u \in \mathbb{C}^{Q \times Q}$，构造发送压缩矩阵 $\mathbf P_u = \mathbf F_u\mathbf G_u^{-1}$。

可以把树上求和想象成向公共资金池汇款：各节点收到的汇总流都按同一种“公共货币”计价，再乘上自身接收刻度 $\mathbf G_u^H$ 折算回本地目标声像；因此节点 $u$ 往公共池里投递自己的本地滤波块 $\mathbf F_u$ 前，必须先右乘 $\mathbf G_u^{-1}$ 抵消自身专属的接收刻度，把本地贡献换算成统一货币后，树上才能直接相加而不混尺度。从局部输出中提出公因子 $\mathbf G_u^H$ 即可验证坐标对齐：

$$\begin{aligned}
\hat{\vec d}_u
&=\mathbf F_u^H\vec x_u
  +\mathbf G_u^H\sum_{v\ne u}\vec z_v\\
&=\mathbf G_u^H\!\left(
  \mathbf G_u^{-H}\mathbf F_u^H\vec x_u
  +\sum_{v\ne u}\vec z_v\right),\\
\vec z_u
&=\mathbf P_u^H\vec x_u
 =(\mathbf F_u\mathbf G_u^{-1})^H\vec x_u
 =\mathbf G_u^{-H}\mathbf F_u^H\vec x_u.
\end{aligned}$$

用 §13.9 第 2 步的两节点手算锚点即可一键验算这一规范化：节点 2 针对目标 $d_2 = 2s$ 解出局部块 $\vec f_2 = [8, -2]^\top / 13$ 与接收标量 $g_2 = 25 / 13$。往公共池发送前除以 $g_2$，得到规范化发送向量 $\vec p_2 = \vec f_2 / g_2 = [8, -2]^\top / 25$。此时全网公共总和 $z_1 + z_2 = \frac{1}{25}(4x_1 + 2x_2 + 8x_3 - 2x_4)$ 恰好对齐同一全局尺度，节点 2 乘回 $g_2 = 25 / 13$ 即还原最优声像 $d_2$，节点 1 收到 $z_2$ 乘以 $g_1 = 25 / 26$ 也同样还原最优声像 $d_1$。

令 $\vec z_u = \mathbf P_u^H\vec x_u$ 恰好将节点 $u$ 的本地贡献映入与邻居总和 $\sum_{v\ne u}\vec z_v$ 一致的 $Q$ 维全局坐标系，从而支持树上直接累加。[E13-16](#e13-16) 核验了树上路由与断边影响；工程部署还需配合生成树重建与统计过渡。

**掉线缩维与重连热启动（全连接自组网协方差动态重构）。** 下述删行删列缩维与补块热启动**适用于全连接 $U$ 节点自组网**（树形 TI-DANSE 一旦断边会隔离整棵子树，须先执行生成树重构）。在全连接网中，节点 $u$ 围绕 $\tilde{\vec x}_u = [\vec x_u^\top, \vec z_{-u}^\top]^\top$ 维护 $L_u \times L_u$ 局部总协方差 $\tilde{\mathbf R}_{xx, u}$ 与噪声协方差 $\tilde{\mathbf R}_{nn, u}$。

当远端节点 $q$（$q \ne u$）掉线离网时，存活节点无需重置全网，只需删去对应 $\vec z_q$ 的 $Q$ 行与 $Q$ 列，抽取 $(L_u - Q)$ 阶正定主子阵 $\tilde{\mathbf R}_{xx, u}^{\mathrm{red}}$ 与 $\tilde{\mathbf R}_{nn, u}^{\mathrm{red}}$，并构造缩维目标协方差 $\tilde{\mathbf R}_{ss, u}^{\mathrm{red}} = \tilde{\mathbf R}_{xx, u}^{\mathrm{red}} - \tilde{\mathbf R}_{nn, u}^{\mathrm{red}}$（或局部 GEVD 低秩重构）。

由于本地通道 $\vec x_u$ 始终位于 $\tilde{\vec x}_u$ 的前 $M_u$ 维，节点 $u$ 参考麦的**本地索引** $r_u^{\mathrm{loc}} \in \{1, \ldots, M_u\}$ 在缩维前后保持不变（不应误用全局下标 $r_u$，掉线后维度已变为 $L_u - Q$）。因此用 $(L_u - Q)$ 维本地坐标选择向量 $\vec e_{r_u^{\mathrm{loc}}}$ 求解缩维正规方程：

$$\vec h_u^{\mathrm{red}} = \big(\tilde{\mathbf R}_{xx, u}^{\mathrm{red}}\big)^{-1}\tilde{\mathbf R}_{ss, u}^{\mathrm{red}}\vec e_{r_u^{\mathrm{loc}}}.$$

这能保留其余存活节点的已收敛统计，得到剩余固定压缩空间内的最优解（两节点网络即平稳回退到本地 $M_u$ 麦 MWF），避免了 §13.15 中“缺包补零导致增益塌陷或矩阵秩亏”的问题。需要注意，删除掉线节点只给出剩余固定压缩空间内的最优解；若要逼近剩余全部原始通道的集中式最优，存活节点的广播方向仍需继续自适应调整。

当节点 $q$ 重连或有新节点加入时，就像给刚进会议室的新同事先安排一张**零权重旁听席**——入座瞬间不打断正在发言的成员，等听熟大家节奏后再正式参与。存活节点按分块对角热启动将协方差扩维至 $(L_u + Q) \times (L_u + Q)$：

$$\begin{aligned}
\tilde{\mathbf R}_{xx, u}^{\mathrm{new}}
&=\begin{bmatrix}
  \tilde{\mathbf R}_{xx, u}^{\mathrm{old}} & \mathbf 0 \\
  \mathbf 0 & \sigma_0^2\mathbf I_Q
\end{bmatrix},\\
\tilde{\mathbf R}_{nn, u}^{\mathrm{new}}
&=\begin{bmatrix}
  \tilde{\mathbf R}_{nn, u}^{\mathrm{old}} & \mathbf 0 \\
  \mathbf 0 & \sigma_0^2\mathbf I_Q
\end{bmatrix}.
\end{aligned}$$

该分块对角初始化确保扩维矩阵在 $\sigma_0^2 > 0$ 下立即可逆，且因新分支的互协方差块为零、总协方差与噪声协方差的新对角块相同，相减后的扩维目标协方差 $\tilde{\mathbf R}_{ss, u}^{\mathrm{new}}$ 在新块中全为零，从而让新节点入网瞬间的接收权重精确为零、存活节点的实时输出不产生任何跳变。随后在短暂过渡期内按常规递推更新（可适度加快遗忘因子并辅以 Cholesky 正定性核验），跨节点互协方差便会逐步累积非零值，使重连节点平滑融入分布式协同。

<a name="sec-13-12"></a>

### 13.12 GEVD与近年的扩展：每种方法究竟改变哪一步

#### 白化把噪声度量变成欧氏度量 [★★ 进阶选读]

在 §13.3 中，求解维纳正规方程 $\mathbf R_{xx}\vec w_u = \vec r_{xd_u}$ 依赖目标协方差 $\mathbf R_{ss}$ 的估计（$\vec r_{xd_u} = \mathbf R_{ss}\vec e_{r_u}$）。若简单用语音段估计的 $\hat{\mathbf R}_{xx}$ 减去静音段估计的 $\hat{\mathbf R}_{nn}$，有限快拍涨落既可能产生违背物理意义的负特征值，也会把本应只有低秩 $S$ 维的目标协方差污染成满秩矩阵。

**广义特征值分解（GEVD）**先将观测空间切换到“噪声白化坐标系”，把各向异性的噪声椭球拉回标准单位球，再按欧氏正交方向截断低秩目标子空间。设 $\mathbf R_{nn} \succ 0$，取其唯一的厄米正定平方根 $\mathbf R_{nn}^{1/2}$ 与逆 $\mathbf W_n = \mathbf R_{nn}^{-1/2}$。左乘 $\mathbf W_n$ 后噪声协方差变为单位阵 $\mathbf I$，白化总观测协方差 $\mathbf C$ 的标准特征分解直接等价于广义特征值问题：

$$\begin{aligned}
\mathbf W_n&=\mathbf R_{nn}^{-1/2},\qquad
\mathbf C=\mathbf W_n\mathbf R_{xx}\mathbf W_n,\\
\mathbf C\vec v_j&=\lambda_j\vec v_j,\qquad
\vec v_i^H\vec v_j=\delta_{ij},\\
\vec q_j&=\mathbf W_n\vec v_j,\\
\mathbf R_{xx}\vec q_j&=\lambda_j\mathbf R_{nn}\vec q_j.
\end{aligned}\tag{13-18}$$

为什么一定要先用 $\mathbf W_n$ 白化，而不能直接对 $\mathbf R_{xx}$ 做普通主成分分析（Principal Component Analysis，PCA）？因为在强方向性干扰下，$\mathbf R_{xx}$ 的主特征向量常被强干扰占据；而进入白化矩阵 $\mathbf C = \mathbf I + \mathbf W_n\mathbf R_{ss}\mathbf W_n$ 后，所有方向的背景噪声功率都被拉平为 $1$。

于是在理想统计 $\mathbf R_{ss} \succeq 0$ 下，广义特征值满足 $\lambda_1 \ge \lambda_2 \ge \cdots \ge \lambda_M \ge 1$：大于 $1$ 的特征方向携带目标语音（信噪比 $\lambda_j - 1$），等于 $1$ 的方向是纯噪声底。有限快拍出现 $\hat\lambda_j < 1$ 时只需截断置为 $1$，即可消除负目标功率。

把前 $S$ 个主白化特征向量排成 $M \times S$ 半酉矩阵 $\mathbf V_S = [\vec v_1, \ldots, \vec v_S]$（满足 $\mathbf V_S^H\mathbf V_S = \mathbf I_S$）。白化域中第 $j$ 个主方向的干净目标功率为 $\lambda_j - 1$，记对角阵 $\boldsymbol\Sigma_S = \operatorname{diag}(\lambda_1 - 1, \ldots, \lambda_S - 1)$，左右乘回 $\mathbf R_{nn}^{1/2}$ 还原到原麦克风物理坐标，得**秩 $S$ 目标协方差估计**：

$$\hat{\mathbf R}_{ss}
=\mathbf R_{nn}^{1/2}\mathbf V_S\boldsymbol\Sigma_S\mathbf V_S^H\mathbf R_{nn}^{1/2}.$$

由式(13-18)的白化谱分解，总协方差的逆写作 $\mathbf R_{xx}^{-1} = \mathbf R_{nn}^{-1/2}\bigl(\sum_{j=1}^M \lambda_j^{-1}\vec v_j\vec v_j^H\bigr)\mathbf R_{nn}^{-1/2}$。把 $\hat{\mathbf R}_{ss}$ 与 $\mathbf R_{xx}^{-1}$ 逐项相乘，利用 $\mathbf R_{nn}^{1/2}\mathbf R_{nn}^{-1/2} = \mathbf I$ 及正交关系 $\mathbf V_S^H\vec v_j = \vec e_j$（$j \le S$，其余为零）：

$$\begin{aligned}
\mathbf W_{\mathrm{GEVD}}^H
&=\hat{\mathbf R}_{ss}\mathbf R_{xx}^{-1}\\
&=\mathbf R_{nn}^{1/2}\mathbf V_S\boldsymbol\Sigma_S\mathbf V_S^H
  \left(\sum_{j=1}^M\lambda_j^{-1}\vec v_j\vec v_j^H\right)\mathbf R_{nn}^{-1/2}\\
&=\mathbf R_{nn}^{1/2}\mathbf V_S
  \operatorname{diag}\!\left(\frac{\lambda_1-1}{\lambda_1},\ldots,\frac{\lambda_S-1}{\lambda_S}\right)
  \mathbf V_S^H\mathbf R_{nn}^{-1/2}\\
&=\mathbf R_{nn}^{1/2}\mathbf V_S
  \operatorname{diag}\!\left(1-\frac{1}{\lambda_1},\ldots,1-\frac{1}{\lambda_S}\right)
  \mathbf V_S^H\mathbf R_{nn}^{-1/2}.
\end{aligned}$$

从右向左看这一算子作用在 $\vec x$ 上的物理链条十分清楚：先以 $\mathbf R_{nn}^{-1/2}$ 白化观测，再用 $\mathbf V_S^H$ 投影到 $S$ 维主目标子空间，对每维乘上维纳收缩增益 $1 - 1/\lambda_j$，再由 $\mathbf V_S$ 张回白化空间，最后经 $\mathbf R_{nn}^{1/2}$ 映回原物理坐标。

取出第 $r_u$ 行（即 $\vec w_u = \mathbf W_{\mathrm{GEVD}}\vec e_{r_u}$）便是参考通道 $r_u$ 的 GEVD-MWF 权重（推导见 [Serizel 等 2014 与 Hassani 等 2016 §III 式(9)～(17)](https://ftp.esat.kuleuven.be/SISTA/abertran/reports/GEVD_DS_TSP2016.pdf)）。若截断秩 $S$ 小于真实目标维数，被舍弃方向上的语音分量也会随之损失。

此外需区分“估计传感器声像 $c_u s$”与“估计未加声道增益的干源 $s$”。用最简的一维标量算例即可验算 GEVD 增益公式：设单通道 $x = 2s + n$（$\phi_s = 1, \sigma_n^2 = 1$），则 $R_{nn} = 1$、$R_{ss} = 4$、$R_{xx} = 5$，广义特征值 $\lambda_1 = R_{xx}/R_{nn} = 5$。恢复声像 $d = 2s$ 直接乘 $1 - 1/\lambda_1 = 1 - 1/5 = 4/5$（恰等于直接维纳增益 $R_{ss}/R_{xx} = 4/5$），而估计干源 $s$（$\mathbb{E}[x s^*] = 2$）须乘 $2/5$。广义特征值只反映信噪比，不替设计者选定参考尺度。

#### 一个可手算的小例子

用两通道相关噪声算例把 GEVD 白化与直接 MWF 两条路线对表算通。取传递向量 $\vec a = [1, 2]^\top$、干源功率 $\phi_s = 1$，噪声协方差为：

$$\mathbf R_{nn}=\begin{bmatrix}1 & 1/2\\1/2 & 1\end{bmatrix}.
\tag{13-19}$$

**路线 1（式(13-6)直接求解）**：$\mathbf R_{nn}^{-1}$ 主对角元为 $4/3$、非对角元为 $-2/3$，右乘 $\vec a = [1, 2]^\top$ 得 $\mathbf R_{nn}^{-1}\vec a = [0, 2]^\top$。于是全局信噪比 $q = \vec a^\top\mathbf R_{nn}^{-1}\vec a = 4$，两个广义特征值为 $\lambda_1 = 1 + q = 5$ 与 $\lambda_2 = 1$。估计干源 $s$ 的最优权重为 $[0, 2/5]^\top$，最小 MSE 为 $1/5 = 0.2$。

**路线 2（Cholesky 三角白化）**：数值代码通常将 $\mathbf R_{nn}$ 做下三角分解 $\mathbf R_{nn} = \mathbf L\mathbf L^H$，左乘 $\mathbf L^{-1}$ 白化观测，白化总协方差写作 $\tilde{\mathbf C} = \mathbf L^{-1}\mathbf R_{xx}\mathbf L^{-H}$——代入 $\mathbf R_{xx} = \mathbf L\mathbf L^H + \phi_s\vec a\vec a^H$ 后，噪声块恰好消成 $\mathbf L^{-1}(\mathbf L\mathbf L^H)\mathbf L^{-H} = \mathbf I_2$。

为何它与式(13-18)的对称平方根白化 $\mathbf C = \mathbf R_{nn}^{-1/2}\mathbf R_{xx}\mathbf R_{nn}^{-1/2}$ 具有完全相同的广义特征值？令 $\mathbf U = \mathbf L^{-1}\mathbf R_{nn}^{1/2}$，核验 $\mathbf U\mathbf U^H = \mathbf L^{-1}\mathbf R_{nn}\mathbf L^{-H} = \mathbf I$ 可知 $\mathbf U$ 为酉矩阵，因此 $\tilde{\mathbf C} = \mathbf U\mathbf C\mathbf U^H$ 是一次酉相似变换，全部特征值严格不变。

因为下三角阵 $\mathbf L$ 非厄米，右端与坐标回映均须乘共轭转置逆 $\mathbf L^{-H} = (\mathbf L^H)^{-1}$：

$$\begin{aligned}
\mathbf L&=\begin{bmatrix}
1 & 0\\
1/2 & \sqrt{3}/2
\end{bmatrix},\\
\mathbf L^{-1}&=\begin{bmatrix}
1 & 0\\
-1/\sqrt{3} & 2/\sqrt{3}
\end{bmatrix},\\
\mathbf L^{-1}\vec a&=[1,\;\sqrt{3}]^\top,\\
\tilde{\mathbf C}&=\mathbf L^{-1}\mathbf R_{xx}\mathbf L^{-H}
=\mathbf I_2+\begin{bmatrix}1\\\sqrt{3}\end{bmatrix}[1,\sqrt{3}]\\
&=\begin{bmatrix}2 & \sqrt{3}\\\sqrt{3} & 4\end{bmatrix}.
\end{aligned}$$

白化目标 $[1, \sqrt{3}]^\top$ 范数平方为 $1 + 3 = 4$，故沿 $[1, \sqrt{3}]^\top$ 的特征值为 $1 + 4 = 5$，沿正交方向 $[-\sqrt{3}, 1]^\top$ 的特征值为 $1$。最终权重 $[0, 2/5]^\top$ 中第 $1$ 支麦权重恰为零：第 $1$ 路目标幅度为第 $2$ 路的一半，噪声耦合系数同为 $1/2$，使第 $2$ 支麦已独自构成充分统计量（三条路线完整核验见 [E13-17](#e13-17)）。

#### 扩展方法的条件与实现边界

围绕基础 DANSE，近年研究从低秩子空间估计、异步晶振补偿与非全连接拓扑三个方向展开。下表把四项代表性扩展的核心改动、理论覆盖范围与工程边界整理到一起：

| 扩展方法 | 改变的关键算法步骤 | 理论保证与工程使用边界 |
|---|---|---|
| **GEVD-DANSE**（Hassani 等，2016） | 在局部压缩空间先做白化 GEVD 低秩重构 $\hat{\tilde{\mathbf R}}_{ss}$，再更新本地与广播权重 | 顺序轮转具备严格收敛证明，同时更新主要以实验验证；截断秩低于真实目标秩时会改变优化目标 |
| **SRO 感知 DANSE**（Didier 等，2023） | 用跨帧相干漂移估计频偏，通过整样本滑移和逐频点相位校正补偿 | 假定几何近似静止且观测窗内 SRO 恒定；丢包与时钟跳变须另配门控保护（上游估计器见 §13.15） |
| **TI-GEVD-DANSE**（Didier 等，2024） | 在树形逐跳求和架构中嵌入局部 GEVD，并对共享求和支路施加跨节点规范化以稳住尺度 | 规范化须同步作用于滤波器与协方差；低秩截断不能直接套用满秩收敛定理 |
| **TI-DANSE$^+$**（Didier 等，2025/2026） | 树根节点保留各子树分支的部分和向量做高维融合加速收敛，并按批次隔离不同广播版本的统计 | 根节点求解维数随邻居度数增长；拓扑切换或换根时须配合分批统计防混叠 |

选型时先定拓扑与同步约束，再定是否叠加低秩重构：固定有线全连接优先基础 DANSE 或 GEVD-DANSE，无硬件锁相的无线自组网必配 SRO 估计与补偿，多跳树形网络则按根节点算力在 TI-GEVD-DANSE 与 TI-DANSE$^+$ 之间权衡。

更进一步，KU Leuven 团队提出的**分布式自适应信号融合（Distributed Adaptive Signal Fusion，DASF）**框架把 DANSE、分布式 MVDR、线性约束最小方差（Linearly Constrained Minimum Variance，LCMV）、分布式 PCA、分布式 GEVD 与分布式典型相关分析（Canonical Correlation Analysis，CCA）统一进了同一个子空间投影优化母体。

#### DASF统一框架：压缩子空间何时对约束滤波同样无损 [★★★ 专题深化]

除无约束均方误差 $J_u(\vec w)$ 外，语音增强与多传感器融合还常求解 MVDR、最大信噪比（主广义特征向量）、PCA、CCA 以及带干扰零陷的 LCMV 波束形成。Musluoglu 等提出的 **DASF** 框架（*IEEE TSP* vol. 71，2023）把这些看似不同的算法统一成一套通用迭代模板。

沿用 §13.5 的块稀疏投影矩阵 $\mathbf T_u \in \mathbb{C}^{M \times L_u}$，设每个节点向外广播 $R$ 路线性压缩流（单源 MWF 时 $R = Q = 1$），全连接局部观测维数为 $L_u = M_u + (U - 1)R$。

为避免与 §13.12 前文的白化矩阵 $\mathbf C$、广播向量 $\vec f_u$、总麦数 $M$ 及源数 $S$ 撞车，下文统一记 LCMV 约束矩阵为 $\mathbf C_{\mathrm c} \in \mathbb{C}^{M \times P}$、响应向量为 $\vec g_{\mathrm c} \in \mathbb{C}^{P \times 1}$、约束 Gram 矩阵为 $\mathbf\Psi_{\mathrm c} = \mathbf C_{\mathrm c}^H\mathbf R_{nn}^{-1}\mathbf C_{\mathrm c}$（习题 [E13-20](#e13-20) 沿用简写 $\mathbf C, \vec f$）。

其背后的统一几何机制非常简洁：无论优化目标是最小化均方误差、在零陷约束下压低噪声方差，还是寻找最大信噪比或最大相关投影，只要目标函数和约束条件只通过线性滤波输出 $\mathbf W^H\vec x$ 依赖观测数据，把全网变量 $\mathbf W$ 限制在压缩子空间 $\mathbf W = \mathbf T_u\mathbf H_u$ 内，节点 $u$ 面对的就会是一道与集中式原问题**形式完全同构**的缩维子问题。

记全局 $R$ 列空间滤波矩阵为 $\mathbf W \in \mathbb{C}^{M \times R}$。假设目标 $\varphi$ 与约束 $\eta_j$ 仅通过滤波输出 $\mathbf W^H\vec x$ 和确定性线性投影 $\mathbf W^H\mathbf B_k$ 依赖 $\mathbf W$——其中 $\mathbf B_0$ 代表目标函数中已知的确定性加权矩阵（如无额外确定项时可省略），$\mathbf B_j$ 则代表各条约束里的确定性阵列矩阵（例如 LCMV 中的目标导向与干扰零陷约束矩阵 $\mathbf C_{\mathrm c}$）——由此写出集中式统一矩阵滤波模板：

$$\begin{aligned}
\min_{\mathbf W\in\mathbb{C}^{M\times R}}\;&
\varphi\big(\mathbf W^H\vec x,\;\mathbf W^H\mathbf B_0\big)\\
\text{s.t.}\;&
\eta_j\big(\mathbf W^H\vec x,\;\mathbf W^H\mathbf B_j\big)\le 0,
\quad j=1,\ldots,J.
\end{aligned}$$

将子空间约束 $\mathbf W = \mathbf T_u\mathbf H_u$（$\mathbf H_u \in \mathbb{C}^{L_u \times R}$）逐项代入：因为 $\mathbf W^H\vec x = \mathbf H_u^H(\mathbf T_u^H\vec x) = \mathbf H_u^H\tilde{\vec x}_u$ 且 $\mathbf W^H\mathbf B_j = \mathbf H_u^H(\mathbf T_u^H\mathbf B_j) = \mathbf H_u^H\tilde{\mathbf B}_{j,u}$，节点 $u$ 只需在本地求解完全同构的 $L_u$ 维压缩子问题：

$$\begin{aligned}
\min_{\mathbf H_u\in\mathbb{C}^{L_u\times R}}\;&
\varphi\big(\mathbf H_u^H\tilde{\vec x}_u,\;\mathbf H_u^H\tilde{\mathbf B}_{0,u}\big)\\
\text{s.t.}\;&
\eta_j\big(\mathbf H_u^H\tilde{\vec x}_u,\;\mathbf H_u^H\tilde{\mathbf B}_{j,u}\big)\le 0,
\quad j=1,\ldots,J.
\end{aligned}$$

解出 $\mathbf H_u = [\mathbf F_{u,\mathrm{new}}^\top, \mathbf G_u^\top]^\top$ 后，节点 $u$ 取出本地 $M_u \times R$ 分块更新压缩器 $\mathbf F_u \leftarrow \mathbf F_{u,\mathrm{new}}$ 并交出令牌。特化到 $R = 1$、带 $P$ 重线性约束的 DASF-LCMV 时，上述模板化为：

$$\begin{aligned}
\tilde{\mathbf R}_{nn,u}&=\mathbf T_u^H\mathbf R_{nn}\mathbf T_u,\qquad
\tilde{\mathbf C}_{\mathrm c,u}=\mathbf T_u^H\mathbf C_{\mathrm c},\\
\min_{\vec h_u}\;&\vec h_u^H\tilde{\mathbf R}_{nn,u}\vec h_u,\qquad
\text{s.t.}\;\tilde{\mathbf C}_{\mathrm c,u}^H\vec h_u=\vec g_{\mathrm c}.
\end{aligned}$$

下表将五类典型阵列与多视图优化问题统一映射到这一 DASF 模板中：

| 问题类别 | 集中式目标函数 | 约束条件 | 节点 $u$ 局部压缩问题 |
|---|---|---|---|
| **MWF（DANSE）** | $\min_{\mathbf W}\mathbb{E}[\|\vec d - \mathbf W^H\vec x\|_2^2]$ | 无约束（要求 $\mathbf R_{xx} \succ 0$） | 解 $\tilde{\mathbf R}_{xx,u}\mathbf H_u = \tilde{\mathbf R}_{xd,u}$（$R = Q$） |
| **LCMV（含 MVDR）** | $\min_{\vec w}\vec w^H\mathbf R_{nn}\vec w$ | $\mathbf C_{\mathrm c}^H\vec w = \vec g_{\mathrm c}$（$P$ 重约束，须 $L_u > P$） | $\min_{\vec h_u}\vec h_u^H\tilde{\mathbf R}_{nn,u}\vec h_u$，满足 $\tilde{\mathbf C}_{\mathrm c,u}^H\vec h_u = \vec g_{\mathrm c}$ |
| **PCA** | $\max_{\mathbf W}\operatorname{tr}(\mathbf W^H\mathbf R_{xx}\mathbf W)$ | $\mathbf W^H\mathbf W = \mathbf I_R$（列标准正交） | 解 $\tilde{\mathbf R}_{xx,u}\mathbf H_u = (\mathbf T_u^H\mathbf T_u)\mathbf H_u\mathbf\Lambda$（各 $\mathbf F_v$ 正交时化为标准 PCA） |
| **GEVD** | $\max_{\mathbf W}\operatorname{tr}(\mathbf W^H\mathbf R_{xx}\mathbf W)$ | $\mathbf W^H\mathbf R_{nn}\mathbf W = \mathbf I_R$（噪声白化正交） | 解局部广义特征值 $\tilde{\mathbf R}_{xx,u}\mathbf H_u = \tilde{\mathbf R}_{nn,u}\mathbf H_u\mathbf\Lambda$ |
| **CCA** | $\max_{\mathbf W_x,\mathbf W_y}\operatorname{Re}\operatorname{tr}(\mathbf W_x^H\mathbf R_{xy}\mathbf W_y)$ | $\mathbf W_x^H\mathbf R_{xx}\mathbf W_x = \mathbf I_R,\;\mathbf W_y^H\mathbf R_{yy}\mathbf W_y = \mathbf I_R$ | 在两视图压缩空间最大化 $\operatorname{Re}\operatorname{tr}(\mathbf H_{x,u}^H\tilde{\mathbf R}_{xy,u}\mathbf H_{y,u})$ 并满足局部单位方差约束 |

遇到节点 $u$ 求得的本地滤波块列数不足 $R$ 或列秩亏时（如单路 LCMV 为满足 $L_u > P$ 发送 $R = 2$ 路广播），不应直接补零列，而应把该有效块作为主方向，再依次拼接旧压缩矩阵列与单位基 $\mathbf I_{M_u}$ 构成候选列池。

随后对候选列池执行修正 Gram–Schmidt 正交化并剔除线性相关列，直至补足 $R$ 列标准正交基 $\mathbf F_u$（$\mathbf F_u^H\mathbf F_u = \mathbf I_R$）。这样既保留当前最优方向在 $\operatorname{range}(\mathbf F_u)$ 内，又保证了接收端 $\tilde{\mathbf R}_{nn,v} \succ 0$ 且 $\mathbf T_v^H\mathbf T_v = \mathbf I_{L_v}$ 条件良好。

回到 §13.8 的四麦相关噪声算例即可验算这一统一结论：在秩一单源模型下，集中式 MWF、单约束 MVDR（$\vec a^H\vec w = 1$）与主 GEVD 的全局方向全部平行于 $\mathbf R_{nn}^{-1}\vec a = [25, 4, 11, -24]^\top / 8$，因此节点 $2$ 发送单路适配广播 $z_2 = 11x_3 - 24x_4$ 时，节点 $1$ 的三类局部求解器会**同时恢复各自集中式最优解**。

加入干扰零陷 $\vec b = [0, 1, 1, 0]^\top$ 构成 $P = 2$ 约束 $\mathbf C_{\mathrm c} = [\vec a, \vec b]$、$\vec g_{\mathrm c} = [1, 0]^\top$，由 $\vec\mu = \mathbf\Psi_{\mathrm c}^{-1}\vec g_{\mathrm c}$ 解得集中式 $\vec w_{\mathrm{LCMV}}^\star = [125, -13, 13, -117]^\top / 203$（噪声 $34/203 \approx 0.167$），远端分块已偏离 $[11, -24]^\top$。

若仍沿用旧 MVDR 广播，局部节点虽保住零陷，输出噪声却升至 $2116/10397 \approx 0.204$；但因 $L_u = 3 > P = 2$ 留有 $1$ 个自由度，顺序 DASF-LCMV 会单调收敛回 $34/203$。

约束型 DASF 有一条**局部剩余自由度失效边界**：局部观测维数须严格满足 $L_u > P$。一旦再增一条约束使 $L_u = P = 3$，方阵方程 $\tilde{\mathbf C}_{\mathrm c,u}^H\vec h_u = \vec g_{\mathrm c}$ 会把 $\vec h_u$ 唯一锁定（剩余自由度 $L_u - P = 0$），交替更新在第 $1$ 步即锁死；必须增至 $R = 2$（配合 Gram–Schmidt 正交补足第二列使 $L_u = 4 > 3$）方能解锁（完整三阶段手算见 [E13-20](#e13-20)）。

从方法谱系看，更早的分布式多约束 GSC/LCMV（Markovich-Golan、Gannot 与 Cohen，*IEEE TASLP* 2013）在各节点分离固定波束与阻塞矩阵支路并交换低维投影，衔接了[第 5 章 GSC](05_beamforming.md)与上述 DASF-LCMV 理论。

同时应区分分布式阵列处理的两大范式：DANSE、DASF 与分布式 GSC 属于**信号广播（signal-broadcast）**范式；另一分支是以**扩散最小均方（Diffusion LMS）**（Cattivelli 与 Sayed，2010；Sayed，2014）和平均一致性算法为代表的**参数融合（parameter-fusion）**范式。参数融合假定各节点都能看到针对同一全局参数 $\vec\theta$ 的完整回归向量，适合噪声谱平均或 DOA 共识；而波形级语音增强中各节点只握有局部通道 $\vec x_u$，不交换压缩波形或复谱就无法构成跨节点空间内积 $\vec w^H\vec x$。

#### TI-dMWF：一次发现与估计需要不同的源模型 [★★★ 专题深化]

除了通过多轮迭代逼近最优子空间的 DANSE 家族，能否仅靠**有限趟树上传递**就一次性算出集中式 MWF？**TI-dMWF**（[2026 预印本 §2～3](https://arxiv.org/html/2607.05561v1)）给出了一条非迭代代数路线，但它要求**全局/严格局部源二分模型**。

该模型假定每个潜在语音源或干扰源要么被全网所有节点观测到（全局源），要么只被单个节点单独观测到（严格局部源），各源互不相关、全局混合矩阵列满秩，且根节点阵元数不小于包含全局干扰在内的全部全局源维数。在此前提下，算法经“自根向叶发现参考”与“自叶向根逐级局部 LMMSE 压缩”两趟传递即在根节点合成集中式 MWF。

需要留意其物理边界：无需固定统计迭代不等于省去了样本协方差累积或多跳延迟；一旦出现“只被两三个相邻节点听见、其余节点听不见”的局部跨节点干扰，二分假设被破坏，精确无损性质即不再成立。

<a name="sec-13-13"></a>

### 13.13 有限WOLA：统计更新、广播更新与波形生效有三个时刻

#### 从单频模型到有边界的波形

前面十二节为突出空间子空间关系，省去了频点下标 $k$ 与帧号 $\ell$。落到连续音频流时，工程实现普遍采用加权重叠相加（WOLA）时频框架（STFT 加窗与 COLA 完美重建条件详见[第 0 章 §0.2.4](00_math-foundations.md#sec-0-2-4)）：本地分帧加分析窗、做 $N$ 点 FFT、逐频点完成压缩与融合滤波，再经逆 FFT、合成窗与跳长 $H$ 重叠相加拼回波形。

回到有限帧长后，窗重叠归一化、帧移因果等待、跨帧滤波平滑与首尾边界都会影响重建波形，因此单频矩阵的代数无损不等同于整段时域波形逐样本无误差。

更重要的是，在线递推协方差流式系统中，“收到样本”“触发统计与权重更新”以及“新广播生效并面对远端时钟/丢包”分属**三条不同的时间节拍**，不能混成同一个迭代下标。

![图112：分布式三时钟节拍、SRO 相位漂移与丢包回退时间轴](../figures/fig112_distributed_three_clocks.png)

结合图 112 与下表，可以把三条时钟轨道的配合关系一眼看清：

- **时钟 1（本地 WOLA 帧节拍）**：驱动固定的分析—合成帧网格（帧 $\ell$ 到帧 $\ell+7$），竖直虚线标出每次 FFT 与重叠相加的硬截止边界。
- **时钟 2（广播更新与生效）**：系数更新在 $t_{\mathrm{upd}}$ 到达后，先暂存至下一帧边界 $t_{\mathrm{apply}} / \ell_{\mathrm{eff}}$ 再生效以避免帧内突变；蓝色横条标示生效后的持续窗口，顶部的“缓存最新接收权重 $\vec h_u$”锚定在时钟 2 的生效区间上，持续驱动后续帧的融合输出。
- **时钟 3（远端 SRO 与丢包）**：远端节点在帧 $0$～$3$ 期间累积晶振频偏 $\Delta t = \varepsilon t$，使帧边界相对本地网格逐步漂移；无线中断形成丢包缺口时，本地即刻无阻塞触发本地 MWF 回退；链路恢复后，远端帧 6、7 并非沿旧漂移位置硬拼，而是经采样率转换（Sample Rate Conversion，SRC）重对齐后恢复（图中“经 SRC 重对齐后恢复”的“恢复 6”“恢复 7”已重新贴齐本地帧 $\ell+6, \ell+7$ 边界）。

| 帧时序阶段 | 远端广播信道与时钟 3 状态 | 本地统计累积与求解动作 | 时钟 2 缓存权重与本地输出 |
|---|---|---|---|
| **时刻一：样本接收与缓存期**（帧 $\ell < \ell_{\mathrm{upd}}$） | 持续接收邻居旧滤波器 $\mathbf F_v^{\mathrm{old}}$ 的压缩流（时钟 3 随 $\Delta t = \varepsilon t$ 缓慢漂移） | 在一致的旧广播坐标系下用遗忘因子递推累积 $\hat{\tilde{\mathbf R}}_u^{\mathrm{old}}$ | 继续以旧权重 $\mathbf F_u^{\mathrm{old}}$ 发送广播，并用旧接收权重合成输出 |
| **时刻二：参数求解与更新到达**（$\ell = \ell_{\mathrm{upd}} / t_{\mathrm{upd}}$） | 本帧到达的数据包仍由更新前的旧广播滤波器产生 | 解局部正规方程得到 $\mathbf F_u^{\mathrm{new}}$ 与新接收权重 $\vec h_u$，在帧内暂存等待边界 | 避免帧内突变，新权重不改写当前正在合成的帧与历史已发帧 |
| **时刻三：帧边界生效与远端恢复**（$\ell \ge \ell_{\mathrm{eff}} / t_{\mathrm{apply}}$） | 新广播正式生效；若时钟 3 出现丢包缺口则触发本地 MWF 回退，恢复帧 6/7 经 SRC 重对齐后重入协同 | 邻居旧统计与新广播坐标发生跳变，须按坐标变换或分批重估对齐 | 时钟 2 激活并锚定“缓存最新接收权重 $\vec h_u$”区间，驱动后续协同输出 |

对比之下，前文的离线固定统计模型每次改完 $\mathbf T_u$ 都能立刻按 $\mathbf T_u^H\mathbf R_{xx}\mathbf T_u$ 算出无偏新统计，从而把空间子空间的纯代数性质剥离出来；而真实 WOLA 流式程序必须显式管理上述三阶段时序与活动帧积累。

#### 广播版本改变后，旧统计要先换坐标

观察上表的“时刻三”就能发现一类极易隐蔽的在线失配：哪怕说话人与背景噪声完全平稳，只要远端把广播增益放大 $2$ 倍，接收端收到的这路广播方差就会骤增为 $4$ 倍，它与本地通道的互谱也会变为 $2$ 倍。

新旧协方差在各自坐标系下都是合法的正定矩阵，但若不经转换就用遗忘因子直接平均，送入求解器的便是一锅坐标错位的混合统计——求解器不会报错，物理输出却必然多出额外失真。例如在两通道等方差模型上将远端增益翻倍后直接各取一半平均，混合矩阵依然严格正定（零报警），却把真实物理均方误差从 $1/3$ 隐蔽推高至 $329/961$（平白增加 $26/2883 \approx 0.00902$，完整手算见 [E13-18](#e13-18)）。

只要前后两版局部观测向量 $\vec y$ 与 $\vec y'$ 满足**已知可逆线性变换** $\vec y' = \mathbf C\vec y$（例如增益缩放或满秩基底旋转），而待保护的物理参考目标 $d' = d$ 保持不变，记局部协方差 $\mathbf R = \mathbb{E}[\vec y\vec y^H]$、局部互相关向量 $\vec p = \mathbb{E}[\vec y d^*]$ 与局部接收权重 $\vec h$。由期望的线性性，旧统计与权重须按如下坐标变换律同步搬移到新坐标系：

$$\begin{aligned}
\vec y'&=\mathbf C\vec y,\qquad d'=d,\\
\mathbf R'&=\mathbf C\mathbf R\mathbf C^H,\\
\vec p'&=\mathbf C\vec p,\\
\vec h'&=\mathbf C^{-H}\vec h.
\end{aligned}\tag{13-20}$$

式中 $\mathbf C^{-H} = (\mathbf C^H)^{-1}$。验证滤波输出不变性只需展开两步：$(\vec h')^H\vec y' = (\mathbf C^{-H}\vec h)^H(\mathbf C\vec y) = \vec h^H\mathbf C^{-1}\mathbf C\vec y = \vec h^H\vec y$。先按式(13-20)把旧统计转换到新坐标，再与新帧递推平均，即可无损复用历史统计（完整两通道数值验算与错误混合误差见 [E13-18](#e13-18)）。

不过，式(13-20)并非无条件适用：它无法凭空找回旧压缩矩阵已经抹掉的正交方向。一旦新广播切换到了旧广播未覆盖的全新麦克风组合方向，低维旧统计里不含那条新维度的二阶矩信息，此时需等待新广播攒够语音与静音帧重估，或从环形缓存的未压缩本地帧重算（详见 [TI-DANSE$^+$ 扩展稿 §III-G1](https://arxiv.org/html/2506.02797v2#S3.SS7.SSS1)）。

无线间歇丢包还会诱发另一种协方差拼接隐患：**每对通道分开算都正定，拼成整张矩阵却出现负特征值**。设三通道接收端因错位丢包，在不同时间窗内分别算得两两相关系数 $r_{12} = 0.9$、$r_{13} = 0.9$、$r_{23} = -0.9$。任意 $2 \times 2$ 子矩阵的特征值都是 $0.1$ 和 $1.9 > 0$。

然而把它们填进同一张 $3 \times 3$ 单位对角矩阵 $\mathbf R$，右乘检验向量 $\vec v = [-1, 1, 1]^\top$ 得 $\mathbf R\vec v = -0.8\vec v$——负特征值 $-0.8$ 对应非物理的负功率，会直接令 Cholesky 求解失败（参见 [R 语言 `cor` 文档](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/cor.html)）。因此，在线协方差应只在“全通道同时有效且同属一个广播版本”的完整快拍上累加，并记录有效快拍数。

#### 在线流式实现的平滑延迟、窗归一化与门控对齐

将理想矩阵公式写成在线 WOLA 流式代码时，以下四项细节直接决定数值稳定性（第三方参考实现的逐行核对见[工业实现手册](../codes/chapters/ch00/research/03_industrial_deployment.md)）：

1. **双滤波器平滑与生效滞后**：流式实现常把节点拆成“对外广播”与“本地输出”两条支路，由令牌触发目标权重重算，而实际权重在帧间做指数平滑以防跳变。若先用旧平滑权重处理当前帧、帧末再推进平滑器，目标变化会伴随固定的帧级生效滞后，在瞬态响应预算中须如实计入。
2. **白化 GEVD 优于直接相减特征分解**：直接对 $\hat{\mathbf R}_{xx} - \hat{\mathbf R}_{nn}$ 做普通特征分解忽略了各向异性噪声度量，且在出现负特征值时易受排序口径干扰。工程上应优先采用式(13-18)的白化 GEVD，并将小于 $1$ 的广义特征值显式截断至 $1$。
3. **WOLA 窗归一化与边界完整帧**：分析与合成端均用 $\sqrt{\text{Hann}}$ 窗且跳长为 $50\%$ 时，仅**周期**（DFT-even）Hann 窗天然满足单位 COLA 重叠和（见[第 0 章 §0.2.4](00_math-foundations.md#sec-0-2-4)）；若改用对称窗且未除以实际重叠窗平方和，稳态区会产生周期纹波。同时须检查帧循环末尾是否遗漏最后一帧，并为病态通道配置显式对角加载（对照 [Bertrand 等 IWAENC 2010](https://homes.esat.kuleuven.be/~abertran/reports/IWAENC10.pdf)）。
4. **同步估计中相关段与 VAD 门控对齐**：在 §13.15 的动态加权平均相干漂移 DWACD（Dynamic Weighted Average Coherence Drift）等跨帧互相关时钟跟踪中，计算互相关的时延切片与统计有效语音点数的 VAD 切片必须覆盖同一物理时间区间；若门控窗宽于相关切片，尾部语音会误放行静音段，使峰值落入纯底噪。

<a name="sec-13-14"></a>

### 13.14 通信、矩阵存储与更新预算怎样算

#### 先声明计数的信号表示

评估分布式压缩收益之前，需先把时域或频域流的净载荷比特率算清。以 $f_s = 16\,\mathrm{kHz}$ 单声道为例：16 位整型 PCM（PCM16）净载荷速率为 $16000 \times 16 = 256000\,\mathrm{bit/s}$（$32\,\mathrm{kB/s}$），32 位单精度浮点（`float32`）翻倍至 $512000\,\mathrm{bit/s}$（$64\,\mathrm{kB/s}$）；实际无线传输还需叠加上层包头、校验、加密与重传开销。

若节点不重建时域广播波形，而是直接发送 WOLA 的**单边复数谱**，比特率是升还是降？$N$ 点实信号 FFT 有 $\lfloor N/2 \rfloor + 1$ 个非负频点（含直流 $k = 0$，偶 $N$ 时还含 Nyquist 点 $k = N/2$）。帧移跳长为 $H$（每秒 $f_s / H$ 帧）、发送 $Q$ 路且每复数占 `complex64`（实部与虚部合占 $64$ 位）时，净载荷速率为：

$$\begin{aligned}
B_{\mathrm{spec}}
&=\frac{f_s}{H}(\lfloor N/2\rfloor+1)Q\times 64
\quad\text{bit/s}.
\end{aligned}\tag{13-21}$$

代入常用半窗重叠参数 $f_s = 16000\,\mathrm{Hz}, N = 512, H = 256, Q = 1$：每秒 $62.5$ 帧、每帧 $257$ 个复数，得 $B_{\mathrm{spec}} = 1028000\,\mathrm{bit/s}$——超过单路时域 PCM16 的四倍。原因在于 $50\%$ 重叠使样本率加倍，且未量化的 `complex64` 位宽远大于 16 位整型。

因此，除非在频域配合定点量化或仅传活跃子带，工程上常先经逆 WOLA 还原为单路时域流再编码发送（见 [E13-09](#e13-09)）。不过，这种“先逆变换回时域、收端再重新分帧进频域”的做法也会引入两项权衡：一是编解码两端各增加一帧合成与分析缓冲延迟，二是逐帧修改频域权重后经逆 WOLA 再做二次分帧，容易在相邻频点间产生轻微的跨频带混叠误差，因此系统需在空口比特率、端到端延迟与频域保真之间综合取舍。底层传输方式同样影响空口占用：物理层共享广播每帧全网共发 $U$ 份报文，全连接点对点单播需发 $U(U - 1)$ 份，树形拓扑上行加下行则消耗 $2(U - 1)$ 条有向边消息并伴随树深延迟。

#### 每节点更小不保证全网更小

再看内存与求解算力。单路广播（$Q = 1$）全连接 DANSE 中，节点 $u$ 的局部维数为 $L_u = M_u + U - 1$。单频点存一套双精度复数（`complex128`，每元素 $16$ 字节）协方差占 $16 L_u^2$ 字节；若同时存总协方差与噪声协方差再乘 $2$，$F$ 个频点再乘 $F$。

对比集中式与分布式：设 $U = 4$ 个节点、每节点 $M_u = 2$ 支麦（总计 $M = 8$）。集中式中心单频点存一套 $8 \times 8$ 矩阵占 $64 \times 16 = 1024$ 字节；分布式每节点 $L_u = 2 + 3 = 5$，单机仅占 $25 \times 16 = 400$ 字节（显著减轻了单机内存与 $O(L_u^3)$ 分解负担），但四台设备总计占 $1600$ 字节，因为广播流在各节点重复统计。

比较调度开销时，不能只看“外层更新轮数”：顺序轮转每事件仅做 $1$ 次节点局部求解，而同时更新每事件全网 $U$ 个节点全部求解一次（合计 $U$ 次）。因此收敛图横轴应对齐**累计节点矩阵求解次数**（见 [E13-10](#e13-10) 与图 66）。

#### 残差必须检查当前有效权重

线下检验算法离集中式最优还有多远时，刚更新完的活动节点在自身局部空间里的残差 $\tilde{\mathbf R}_u\vec h_u - \tilde{\vec r}_u$ 恒为零，即便压缩方向完全错误（如 §13.8 旧广播）也看不出异常。正确的离线标尺是把当前实际生效的全局权重 $\vec w_{u,\mathrm{eff}} = \mathbf T_u\vec h_u$ 代回集中式正规方程，计算**全局相对残差** $\epsilon_u$：

$$\begin{aligned}
\vec\rho_u&=\mathbf R_{xx}\vec w_{u,\mathrm{eff}}-\vec r_{xd_u},\\
\epsilon_u&=\frac{\|\vec\rho_u\|_2}{\|\vec r_{xd_u}\|_2}.
\end{aligned}\tag{13-22}$$

当 $\vec r_{xd_u} \ne \vec 0$ 时，$\epsilon_u$ 无量纲且与信号整体缩放无关（数值计算先按最大分量缩放以防平方下溢；遇到零目标退化情形则切换为归一化绝对残差）。某节点更新广播后，其余尚未重算的节点须用缓存接收系数乘以**最新广播**重组 $\vec w_{u,\mathrm{eff}}$ 再代入式(13-22)，才能如实捕捉瞬态失配。

![图66：实际节点求解预算与更新状态](../figures/fig66_distributed_updates.png)

图 66 在 §13.8 四麦跨节点相关噪声算例上（节点 $1$ 目标 $s$、节点 $2$ 目标 $2s$），从初值 $[1, 1/2]^\top$ 与 $[2, -1/2]^\top$ 出发，追踪了顺序轮转、全步长同时更新与 $\alpha = 0.5$ 半步松弛的收敛过程，横轴统一为含 $2$ 次初始本地求解在内的**累计节点矩阵求解数**：

- **子图 (a) 两节点较大 NMSE 演化**：蓝色实线（顺序轮转）在第 $3$ 次求解处为 $0.190$，随后在第 $4$ 次求解处升至约 $0.438$（红色虚线同时更新在首轮结束、即第 $4$ 次求解处出现同高度尖峰），直观再现了 §13.9 的陈旧接收系数失配；随后顺序轮转在累计 $16$ 次求解处抵达集中式下界 $8/69 \approx 0.116$，全步长同时更新与 $0.5$ 半步混合分别在累计 $28$ 次与 $78$ 次求解处收敛到同一水平。
- **子图 (b) 全局相对残差（对数纵轴）**：追踪两节点中较大的式(13-22)残差 $\max_u \epsilon_u$ 降至 $10^{-8}$ 停止线的过程。该诊断依赖已知全局 $\mathbf R_{xx}$（真实在线设备改看相邻轮权重或输出变化量），且不同初值与噪声条件下的相对快慢次序会有所变化。

<a name="sec-13-15"></a>

### 13.15 音频、采样率偏差与丢包：有限记录怎样诚实评分

#### 采样率偏差补偿改变观测统计，而非只改标签

跨设备波形协同落地时，首先要面对硬件时钟偏移与无线丢包（时钟偏移定义与重采样缓冲架构详见[第 10 章 §10.2.1](10_engineering-practice.md#sec-10-2-1)）。沿用第 10 章式(10-5)的正号约定，记参考节点采样率为 $f_s$，远端节点实际采样率为 $f_d = f_s(1 + \varepsilon)$，相对采样率偏移 $\varepsilon = (f_d - f_s)/f_s$ 常用百万分比 $\mathrm{ppm}$ 表示。

在会议室或演播室有线局域网中，支持 **AES67 / IEEE 1588 精确时间协议第二版（Precision Time Protocol，PTP；第二版即 PTPv2）**的专业接口只有通过硬件采样时钟伺服将 ADC 真正锁相到网络主时钟，才能消除长期 SRO（仅有 PTP 时间戳并不能证明采样时钟已锁相）。在 $48\,\mathrm{kHz}$ 下，$\pm 1\,\mu\mathrm{s}$ 最坏反向偏置在 $2.4\,\mathrm{kHz}$ 处仅引入 $1.728^\circ$ 恒定静态相移，等权叠加衰减不足 $0.001\,\mathrm{dB}$。

而手机、耳机或音箱临时组成的无线网络中，各设备独立晶振会持续拉大相位差。两台相差 $100\,\mathrm{ppm}$ 的设备对 $2.4\,\mathrm{kHz}$ 分量每秒积累 $360^\circ f\varepsilon = 86.4^\circ$ 相位漂移，跨节点互谱向量就像高速转圈的电风扇叶片，在协方差统计窗内转圈相抵，令跨节点相干度迅速塌缩。从同相出发，经过

$$t_{\mathrm{null}}=\frac{1}{2f\varepsilon}
=\frac{1}{2\times 2400\times 10^{-4}}\approx 2.083\,\mathrm{s}$$

即转过 $180^\circ$ 完全反相，等幅叠加时直接相消归零（完整预算见 [E13-19](#e13-19)）。

下面在 $16\,\mathrm{kHz}$ 合成四麦对照音频上观察 $+100\,\mathrm{ppm}$ 频偏的影响：远端节点 $2$ 实际采样率 $f_d = 16001.6\,\mathrm{Hz}$，两节点零时刻对齐。为重建本地时刻 $n / 16000\,\mathrm{s}$ 的远端波形，异步采样率转换（SRC）须在远端数组坐标 $m_n = n \times 1.0001$ 处插值。

最后一个输出点 $n = 31999$ 对应 $m_n = 32002.1999$，需要远端索引 $32002$ 与 $32003$ 两点，因此远端至少须提供 $32004$ 点（从索引 $0$ 起），流式处理则需等待插值右侧样本到达。

在 $28800$ 点浮点稳窗上，未校正的 $+100\,\mathrm{ppm}$ 频偏把融合 NMSE 从同步基准 $2/13 \approx 0.154$ 推高至 $0.351$；按已知速率做线性插值后（整段与有状态 $257$ 点分块逐点一致），NMSE 降为 $0.136$，竟然低于同步基准 $0.154$。

原因并不是突破了维纳下界，而是两点线性插值自带高频低通衰减，改变了噪声统计。把插值坐标拆成整数与小数部分 $m_n = \lfloor m_n \rfloor + \mu_n$（$\mu_n \in [0, 1)$），对远端离散数字角频率 $\Omega_{\mathrm{d}} = 2\pi f / f_d$（$\mathrm{rad/sample}$）的复指数分量，两点线性插值的频率响应模方展开如下：

$$\begin{aligned}
\big|(1-\mu_n)+\mu_n e^{\mathrm{j}\Omega_{\mathrm{d}}}\big|^2
&=(1-\mu_n)^2+\mu_n^2+2\mu_n(1-\mu_n)\cos\Omega_{\mathrm{d}}\\
&=1-2\mu_n(1-\mu_n)(1-\cos\Omega_{\mathrm{d}})\\
&=1-4\mu_n(1-\mu_n)\sin^2(\Omega_{\mathrm{d}}/2).
\end{aligned}$$

因 $\mu_n$ 随输出样本变化，插值衰减既随频率增大也随时间变化。本例中 $2900/3500\,\mathrm{Hz}$ 噪声载波比 $700/1300\,\mathrm{Hz}$ 目标受到更强衰减，重采样后的噪声协方差 $\mathbf R_{nn}$ 随之改变，因此 $0.136$ 与 $0.154$ 对应各自的输入统计。

无线链路连续丢包同样需要事先规定确定性策略：常见选项有“远端直接补零并保留原权重”或“检测到缺口立即切回本地双麦 MWF”。在稳窗中央 $[16000, 16800)$ 挖去连续 $5$ 个 $10\,\mathrm{ms}$ 音频包（共 $800$ 点）时，缺口内补零的 NMSE 暴涨至 $461/676 \approx 0.682$，而显式回退本地双麦 MWF 稳守在 $4/9 \approx 0.444$；若只看整段 $28800$ 点平均（$0.169$ 对比 $0.162$），长达 $50\,\mathrm{ms}$ 的音质塌陷会被正常段稀释掩盖。

实时协议层（如 [RFC 3550 §5.1、§6.4.1](https://www.rfc-editor.org/rfc/rfc3550)）还应把发送媒体时间戳、接收时刻与融合硬截止时刻分开：错过本地 DMA 截止时刻的迟到包不能改写已播波形。同样需要注意，单通道 VoIP 抖动缓冲变速伸缩（如 WebRTC NetEQ）及蓝牙 LC3 或神经丢包隐藏（PLC）会改写相位轨迹，破坏跨节点相干性，波形级相干波束应直接运行在同步重采样流与显式缺包掩码之上。

![图67：时钟校正与缺口策略的有限记录对照](../figures/fig67_distributed_transport.png)

图 67 汇总了 $16\,\mathrm{kHz}$ 合成音频在晶振频偏与连续 $5$ 包丢包缺口下的误差分解与双窗口实测对比（对应 [E13-11](#e13-11) 与 [E13-12](#e13-12)）：

- **子图 (a) 采样率偏移与线性校正**：同步压缩基准的稳窗 NMSE 为 $0.154$；未补偿 $+100\,\mathrm{ppm}$ 频偏使目标失真（橙柱）显著膨胀，总误差升至 $0.351$；按已知速率线性插值后，目标重新对齐且插值低通压低了高频噪声残留（蓝斜纹柱），总 NMSE 落在 $0.136$（对应重采样后的新噪声统计）。此外，未补偿 $+100\,\mathrm{ppm}$ 时载频偏离整数周期，在有限稳窗内还会产生幅度低于 $3 \times 10^{-5}$（约 $-2.3 \times 10^{-5}$）的归一化有符号目标—噪声交叉项。
- **子图 (b) 连续 $5$ 包（$800$ 点）丢包缺口**：整段 $28800$ 点稳窗平均（蓝柱，$0.169$ 对比 $0.162$）看似相近，但缺口内 $800$ 点局部评分（橙斜纹柱）清楚拉开了差距——远端补零飙升至 $0.682$，而显式回退本地双麦 MWF 稳定压在 $0.444$。

#### 盲 SRO 估计、节点几何自定位与无线物理层选型

上面假定 $\varepsilon = +100\,\mathrm{ppm}$ 已知；在无硬件锁相的消费级无线组网中，必须从异步音频流中**盲估计采样率偏移 $\varepsilon$**。设两节点间有固定初始时差 $\tau_0$ 与恒定频偏 $\varepsilon = (f_{s,2} - f_{s,1}) / f_{s,1}$（基准 $f_s = f_{s,1}$，$\varepsilon > 0$ 表示节点 $2$ 更快）。

对单频分量 $s(t) = e^{\mathrm{j}2\pi f_k t}$，节点 $1$ 采得 $x_1[n] = e^{\mathrm{j}2\pi f_k n / f_s}$。为什么节点 $2$ 的晶振走得更快（$\varepsilon > 0$），采样时刻反而出现减号 $1 - \varepsilon$？不妨想象一块走快了的手表：当快表走到第 $n$ 个刻度时，真实物理时间还没走满 $n/f_s$。

因此节点 $2$ 的第 $n$ 个样本实际采到了**更早的物理时刻** $\frac{n}{f_s(1+\varepsilon)}$；在 $|\varepsilon| \ll 1$ 下用 $\frac{1}{1+\varepsilon} \approx 1 - \varepsilon$ 近似，物理时刻约为 $(1 - \varepsilon)\frac{n}{f_s}$，于是 $x_2[n] = s\!\left(\frac{n}{f_s(1 + \varepsilon)} - \tau_0\right) \approx e^{\mathrm{j}2\pi f_k[(1 - \varepsilon)n / f_s - \tau_0]}$。

在帧移为 $H$ 点的 STFT 域，把采样下标拆成第 $\ell$ 帧起点与帧内偏移 $n = \ell H + r$（$r = 0, \ldots, N - 1$），代入 $x_2[n]$ 的相位指数：

$$(1 - \varepsilon)\frac{\ell H + r}{f_s} = \frac{\ell H + r}{f_s} - \frac{\varepsilon\ell H}{f_s} - \frac{\varepsilon r}{f_s}.$$

若两路已粗对齐且单帧内漂移 $-\varepsilon r / f_s$ 引起的相位变化可以忽略，把帧首累积项提到帧外，第 $\ell$ 帧复谱近似满足 $X_2[k, \ell] \approx X_1[k, \ell]\exp\!\big(-\mathrm{j}2\pi f_k(\tau_0 + \varepsilon\ell H / f_s)\big)$。

沿用全书与式(13-2)一致的互谱约定，为避免与下文三维弥散场相干函数 $\Gamma_{uv}(f)$ 混记，此处跨节点互谱记作 $\hat G_{12}[k, \ell] = \hat{\mathbb{E}}\big[X_1[k, \ell]\,X_2^*[k, \ell]\big]$。跨节点互谱每推进一帧沿**正向**旋转相位 $+2\pi f_k \varepsilon H / f_s$。取相隔 $L$ 帧的共轭相干乘积 $P_k[\ell] = \hat G_{12}[k, \ell + L]\,\hat G_{12}^*[k, \ell]$，静态声学相位与 $\tau_0$ 严格抵消，仅留下与频率 $f_k$ 成正比的线性相位斜坡：

$$\begin{aligned}
\hat G_{12}[k,\ell]
&=\hat{\mathbb{E}}\big[X_1[k,\ell]\,X_2^*[k,\ell]\big],\\
\Delta\phi_k
&=+2\pi f_k\frac{\varepsilon H}{f_s},\\
P_k[\ell]
&=\hat G_{12}[k,\ell+L]\,\hat G_{12}^*[k,\ell]
\propto\exp\!\left(+\mathrm{j}2\pi f_k\frac{\varepsilon L H}{f_s}\right).
\end{aligned}\tag{13-23}$$

实现式(13-23)需核对两项约束。第一是**共轭符号约定**：在 $\hat G_{12} = \hat{\mathbb{E}}[X_1 X_2^*]$ 下，$\varepsilon > 0$ 给出正相位斜率；例如取 $f_s = 16\,\mathrm{kHz}$、$\varepsilon = +100\,\mathrm{ppm}$、$f_k = 2\,\mathrm{kHz}$、$H = 128$、$L = 10$，可得 $\arg P_k \approx +0.1005\,\mathrm{rad}$。若代码改用反向共轭 $\hat{\mathbb{E}}[X_1^* X_2]$ 却未配套取反，送入重采样器反而会把频偏放大一倍。

第二是**逐频主值相位的无卷绕条件与静音质心偏漂**：要使最高分析频率 $f_{\max}$（常取 $f_s / 2$）跨越 $L$ 帧的相位增量留在 $(-\pi, \pi)$ 内，须满足 $|\varepsilon| L H f_{\max} / f_s < 1/2$（例如 $|\varepsilon| = 100\,\mathrm{ppm}$ 时控制 $L H < 10^4$ 点）。

直接用复数寻峰可容许个别频点卷绕，但仍须配语音活动门控：若两段窗口的静音分布不对称（如前段语音质心在帧 $29.5$、后段在帧 $269.5$），实际语音间距会从名义 $B = 200$ 帧拉长到 $240$ 帧，无门控平均会把 $+100\,\mathrm{ppm}$ 错估成 $+120.1\,\mathrm{ppm}$（$+20\%$ 偏差），而联合活动门控可把误差稳压在 $0.35\,\mathrm{ppm}$ 以内（详见 [E13-21](#e13-21)）。

基于式(13-23)的相干漂移机理，盲 SRO 估计与会议评测基准的主流路线归纳如下：

| 路线 / 基准 | 核心机理或任务设定 | 适用场景与核对边界 |
|---|---|---|
| **WACD / DWACD**（Gburrek 等，ICASSP 2022） | 加权平均相干漂移（Weighted Average Coherence Drift，WACD）及动态版 DWACD：对 $P_k[\ell]$ 做跨频加权相位斜率回归或复内积寻峰，配 VAD 门控刷新参考段 | 适合跟踪温漂与说话人切换，须保证活动门控与信号窗严格对齐 |
| **DXCP-PhaT**（Chinaev 等，*IEEE TASLP* 2021） | 相位变换双互相关处理器 DXCP-PhaT（Double-Cross-Correlation Processor with Phase Transform）：在 STFT 域构造经相位变换白化的二阶互相关，联合估计 SRO 与残余时间偏移 | 对强混响与大间距节点鲁棒，可与 §13.12 的 SRO 感知 DANSE 闭环配合 |
| **远场会议基准**（CHiME-5～8；NOTSOFAR-1，2024） | CHiME 系列随届次调整多设备拓扑与协议；NOTSOFAR-1 聚焦单设备远场识别 | 对比成绩须按具体赛道核对同步与分离配置，NOTSOFAR-1 原任务非异步多设备 SRO 评测 |

选型时，稳态或温漂慢变场景可优先试 DWACD，强混响大跨度房间可选 DXCP-PhaT；而引用公开会议榜单时，不能把数据集名称直接等同于多设备盲 SRO 闭环收益。

**WOLA-SRO 的整样本滑移与分数相位补偿。** 设远端采样率为 $f_{s,q}=f_s(1+\varepsilon)$，两个设备在零时刻对齐。到本地第 $\ell$ 帧起点 $t_\ell=\ell H/f_s$，远端相对于本地多采了 $\delta(\ell)=\varepsilon\ell H$ 个样本。可以在缓冲区先移动最接近该偏移的整数样本数 $m_\ell$，再在频域补偿带正负号的余量 $\Delta_\ell$。

在 §13.2 前向傅里叶核 $e^{-\mathrm{j}2\pi k r / N}$ 下，将一帧长度为 $N$ 的信号向左提前（读取更靠后的采样点 $r + \Delta$）等价于在频点 $k$ 上乘以正相位因子 $e^{+\mathrm{j}\frac{2\pi k}{N}\Delta}$；同时式(13-23)已表明，$\varepsilon > 0$ 时远端未补偿复谱带负相位滞后 $X_q[k,\ell] \approx X_1[k,\ell]\exp(-\mathrm{j}\frac{2\pi k}{N}\varepsilon\ell H)$。

据此，将第 $\ell$ 帧的累积样本漂移 $\delta(\ell) = \varepsilon\ell H$ 拆成最近整数滑移 $m_\ell$ 与残余分数偏移 $\Delta_\ell$：

$$\begin{aligned}
\delta(\ell)
&=\varepsilon\ell H = m_\ell + \Delta_\ell,\\
m_\ell
&=\operatorname{round}\!\big(\delta(\ell)\big)\in\mathbb{Z},
\qquad |\Delta_\ell|\le 0.5.
\end{aligned}$$

在帧内第 $r$ 个采样时刻，$r=0,\ldots,N-1$，精确的远端索引为 $(\ell H+r)(1+\varepsilon)=\ell H+r+m_\ell+\Delta_\ell+\varepsilon r$。其中 $\varepsilon r$ 是从本帧起点到该采样时刻又积累的漂移。

如果一个窗内的漂移足够小，可把偏移固定为帧首的 $\delta(\ell)$，将远端索引近似为 $\ell H+r+m_\ell+\Delta_\ell$。先移动读指针 $+m_\ell$ 个样本，取出 $x_q^{(\mathrm{slip})}[r]=x_q[\ell H+m_\ell+r]$，再对这一帧近似施加分数移位 $+\Delta_\ell$。当 $r=0$ 时，上述索引近似与精确映射相同。

第二步对第 $k$ 频点（$f_k = k f_s / N$）的复正弦分量代入时域前移 $r \mapsto r + \Delta_\ell$，直接导出频域相位补偿公式：

$$\begin{aligned}
x_q^{(\mathrm{slip})}[r+\Delta_\ell]
&\approx e^{+\mathrm{j}\frac{2\pi k}{N}\Delta_\ell}\,
  x_q^{(\mathrm{slip})}[r],\\
\tilde X_q[k,\ell]
&=X_q^{(\mathrm{slip})}[k,\ell]\,
  \exp\!\left(+\mathrm{j}\frac{2\pi k}{N}\Delta_\ell\right),
\end{aligned}$$

上式作用于非负频点 $k = 0, 1, \ldots, N/2$（负频点取共轭对称、Nyquist 点取实部）。逐项读懂这里的**双正号**：

- **第一个正号（读指针 $+m_\ell$）**：$\varepsilon > 0$ 时 $m_\ell$ 每增 $1$ 跳过 $1$ 个多余样本，$\varepsilon < 0$ 时每减 $1$ 回退 $1$ 点，把大跨度整数漂移直接消在缓冲区读取处。
- **第二个正号（相位因子 $+\mathrm{j}\frac{2\pi k}{N}\Delta_\ell$）**：$\Delta_\ell = \delta(\ell) - m_\ell > 0$ 时说明整数滑移还落后 $\Delta_\ell$ 点，正号相位把波形继续向前微调；若四舍五入使 $m_\ell > \delta(\ell)$（滑移略微超前），$\Delta_\ell < 0$ 会自动令指数变负，把相位平稳拉回，精确抵消残余相位滞后 $e^{-\mathrm{j}\frac{2\pi k}{N}\Delta_\ell}$。

编写 SRO 估计与补偿代码时，可按以下四行双正号速查表一键核对符号，防止前后反号把漂移放大一倍：

| 环节 | 表达式 | $\varepsilon > 0$（远端更快）时的符号约定 |
|---|---|---|
| 1. 相对频偏定义 | $\varepsilon = (f_{s,q} - f_s)/f_s$ | **正号**：每本地帧多积累 $\varepsilon H$ 个远端样本 |
| 2. 跨帧互谱相位斜率 | $\hat G_{12} = \hat{\mathbb{E}}[X_1 X_2^*],\; \Delta\phi_k = +2\pi f_k\varepsilon H/f_s$ | **正号**：WACD 复内积匹配核取负指数 $e^{-\mathrm{j}\frac{2\pi k}{N}\tau}$ |
| 3. 缓冲区整样本滑移 | $m_\ell = \operatorname{round}(\varepsilon\ell H)$，读指针 $+m_\ell$ | **正号**：跳过多采的整样本，消除大跨度漂移 |
| 4. 频域分数相位补偿 | $\tilde X_q[k,\ell] = X_q^{(\mathrm{slip})}[k,\ell]\exp(+\mathrm{j}\frac{2\pi k}{N}\Delta_\ell)$ | **正号**：$\Delta_\ell = \varepsilon\ell H - m_\ell \in [-0.5, 0.5]$ 自动追平余量 |

代入一组典型参数即可直观感受跳变与回拉：取 $f_s = 16\,\mathrm{kHz}$、$N = 512$、$H = 256$、$\varepsilon = +100\,\mathrm{ppm} = 10^{-4}$，考察 $k = 64$（$f_k = 2\,\mathrm{kHz}$）：第 $\ell = 10$ 帧累积漂移 $\delta(10) = 0.256$ 点，故 $m_{10} = 0$、$\Delta_{10} = +0.256$，频域乘以正相移 $+\frac{2\pi\cdot 64}{512}(+0.256) = +0.064\pi \approx +0.201\,\mathrm{rad}$（$+11.52^\circ$）。

推进到第 $\ell = 20$ 帧时 $\delta(20) = 0.512$ 点，此时 $m_{20} = +1$（读指针前移跳过 $1$ 点），余量翻负为 $\Delta_{20} = -0.488$，频域相移自动转为 $-\,0.122\pi \approx -0.383\,\mathrm{rad}$（$-21.96^\circ$），把多跳的 $0.488$ 点顺滑拉回。

这一近似要求单帧内漂移满足 $|\varepsilon|N\ll1$。取 $N=512$、$\varepsilon=100\,\mathrm{ppm}$，窗末 $r=511$ 处漏计的漂移是 $0.0511$ 个样本。若帧内漂移超过相位误差预算，应使用逐样本重采样。信号还应严格带限于 Nyquist 频率以下。以 $x[n]=(-1)^n$ 为例，Nyquist 系数经旋转并取实部后，幅度乘以 $\cos(\pi\Delta_\ell)$；当 $|\Delta_\ell|=0.5$ 时，因 $\cos(\pi/2)=0$ 而完全消失。

为什么盲 DANSE 不提前测量各台设备的摆放坐标，也能实现跨节点协同降噪？因为 DANSE 直接从同步录音中估计跨通道协方差矩阵，把设备间距与房间反射路径隐式吸收进了二阶统计量里。

但若系统还需输出说话人的物理方位角或在指定角度布设 DASF-LCMV 零陷，就必须先执行**节点几何自定位**：常见方法包括多源 TDOA 多维标度（MDS）反演，或利用三维扩散声场相干函数 $\operatorname{Re}\{\Gamma_{uv}(f)\} \approx \operatorname{sinc}(2f d_{uv}/c)$ 的首个过零点 $f_0 = c / (2 d_{uv})$ 反算节点间距 $d_{uv} = c / (2 f_0)$。下表对比了四类传输物理层的同步与丢包特征：

| 传输物理层 / 协议 | 典型净载荷与编码形态 | 时延与抖动特征 | 时钟同步能力 | 丢包形态与波形级协同适用性 |
|---|---|---|---|---|
| **BLE LE Audio**（LC3 / ISO / Auracast） | 约 $16$～$320\,\mathrm{kbit/s}$ 有损 LC3 帧；支持广播等时流（BIS） | $10$～$30\,\mathrm{ms}$ 级固定等时帧间隔，抖动较小 | 等时同步锚点（约数微秒～数十微秒级），跨芯片仍常有残余 SRO | 帧级丢失；适合低功耗可穿戴单路压缩广播，但有损编码会改变频域线性相位，须在解码后谨慎做相干合并 |
| **Wi-Fi**（IEEE 802.11 CSMA/CA） | 数十至数百 $\mathrm{Mbit/s}$，可承载未压缩 PCM16 / 浮点流 | 信道竞争导致 $5$～$100\,\mathrm{ms}$ 强随机抖动与重传突发 | 依赖应用层 RTCP 或 TSF 硬件时间戳，通常需软件 SRO 跟踪 | 突发连续丢包（易形成几十毫秒采样缺口）；适合会议室桌面多设备高带宽协同，须配硬截止回退策略 |
| **UWB**（IEEE 802.15.4z） | 数至数十 $\mathrm{Mbit/s}$（短距脉冲通信） | 亚毫秒级短帧低抖动 | 纳秒级硬件时间戳与厘米级双向测距（TWR） | 兼具精确节点自测距与高精度时钟锚定能力，极适合作为多节点空间标定与同步辅助链路 |
| **有线以太网 AES67 / PTPv2** | $48\,\mathrm{kHz}$ PCM24 每通道净音频负载 $1.152\,\mathrm{Mbit/s}$，另计协议开销 | 交换转发和接收缓冲受设备与网络负载影响 | PTPv2 提供时间基准，须实测 ADC 采样时钟是否锁相及剩余时差 | 按播放截止时刻核对迟到和丢包 |

<a id="clock-recovery-recordings"></a>

#### 三部手机实录：估计时钟偏差，缺包后重新对齐

在独立设备临时组网的真实录音中，软件只能拿到各设备各自时钟录下的波形。若声源在观测段内位置固定，传播时差近似恒定，隔一段音频估计一次相对时差 $d_i$，其随参考样本序号 $n_i$ 的变化斜率便是相对频偏 $\varepsilon = (f_d - f_s)/f_s$ 的估计。

**互谱共轭符号与逆 DFT 峰值方向的衔接。** 前文式(13-23)沿用全书互谱 $\hat G_{12}[k] = \hat{\mathbb{E}}[X_1[k]X_2^*[k]] \propto e^{+\mathrm{j}\frac{2\pi k}{N} D}$（$D = \tau_0 f_s + \varepsilon n > 0$ 表示远端更快、需从远端更靠后的索引读取），因此 WACD 搜索使用**负指数**匹配核 $\sum_k \hat G_{12}[k] e^{-\mathrm{j}\frac{2\pi k}{N} d}$ 才能在 $d = +D > 0$ 处取峰。

而在标准 GCC-PHAT 时域逆变换实现中，逆 DFT（如 NumPy `irfft`）内置**正指数**核 $e^{+\mathrm{j}\frac{2\pi k}{N} d}$。为使 `irfft` 输出的相关峰同样落在**正横坐标** $d = +D > 0$（与第 10 章 $\varepsilon = (f_d - f_s)/f_s > 0$ 同号），GCC-PHAT 输入须取共轭互谱 $\hat G_{21}[k] = X_2[k]X_1^*[k] = \hat G_{12}^*[k] \propto e^{-\mathrm{j}\frac{2\pi k}{N} D}$。

可见两者在符号上严格等价：核指数与互谱共轭同时取反，峰值坐标 $d = +D$ 保持不变。

在三部手机的 [LibriWASN 1.0.0](https://doi.org/10.5281/zenodo.7960972) 实录对照中，程序将参考与远端切为 $8192$ 点块（$0.512\,\mathrm{s}$），在 $300$～$4000\,\mathrm{Hz}$ 做 GCC-PHAT 寻峰（搜索范围 $\pm 128$ 点），用最近最多 $12$ 个有效峰拟合直线 $d_i \approx b + \varepsilon n_i$：

$$\hat{\varepsilon}=\operatorname{median}_{i<j}\frac{d_j-d_i}{n_j-n_i},
\qquad
\hat b=\operatorname{median}_i(d_i-\hat{\varepsilon}n_i).$$

常数项 $\hat b$ 吸收起录时差与固定传播时差，补偿时在 $m(n) = n + \hat b + \hat{\varepsilon}n$ 处两点线性插值。遇到缺包、弱峰或本块预测残差超过 $2$ 样点时，放弃旧拟合让远端退出，待连续积累 $4$ 块有效观测且斜率落在 $\pm 500\,\mathrm{ppm}$ 内（并留 $130$ 点缓冲）再重新接入。

人为标记第 $12$～$14$ 块缺失后，第 $15$～$18$ 块重建拟合，最早在第 $19$ 块加缓冲处交出对齐结果，距缺口结束 $2.568\,\mathrm{s}$。下表对比固定时差与逐块更新的残差。LibriWASN200 实录为 $25$ 个 $8192$ 点块的单讲摘录，所在房间的混响时间约为 $T_{60}\approx200\,\mathrm{ms}$（[数据集论文 §2](https://ris.uni-paderborn.de/download/48270/48483/SchTgbHaeb2023Final.pdf#page=1)）。

| 输入及参考时钟 | 频偏估计中位数（ppm） | 固定时差块中心残差 RMS（样点） | 跟踪更新块中心残差 RMS（样点） |
|---|---:|---:|---:|
| 合成，远端设为 $+100\,\mathrm{ppm}$ | $+99.73$ | $10.4637$ | $0.0336$ |
| 合成，远端设为 $-75\,\mathrm{ppm}$ | $-74.86$ | $7.8231$ | $0.0287$ |
| LibriWASN，Pixel 6a 相对 Pixel 7 | $+2.76$ | $0.3248$ | $0.0249$ |
| LibriWASN，小米手机相对 Pixel 7 | $-16.38$ | $1.4631$ | $0.1073$ |

在合成对照上，对齐后的波形相对干净真值的 NMSE 从 $1.883$ 降至 $0.0105$（$+100\,\mathrm{ppm}$）与从 $1.824$ 降至 $0.0108$（$-75\,\mathrm{ppm}$）。若说话人移动，声程变化也会引起峰位缓移，单靠两通道斜率难以区分运动与晶振频偏。

在同一段三部手机录音上，我们也将开源 `paderwasn` 的原版 `DynamicWACD` 与 `compensate_sro` 拿来对照：前 $16$ 块约 $8.19\,\mathrm{s}$ 用于估计频偏（默认 $40$ 对窗门槛约需 $6.02\,\mathrm{s}$ 才给出首估），在后 $8$ 块测重采样前后的时差漂移斜率：

| 输入及参考时钟 | DWACD 估计（ppm） | 补偿前时差斜率（ppm） | 补偿后时差斜率（ppm） |
|---|---:|---:|---:|
| 合成，远端设为 $+100\,\mathrm{ppm}$ | $+100.50$ | $+100.11$ | $-0.51$ |
| 合成，远端设为 $-75\,\mathrm{ppm}$ | $-75.10$ | $-74.85$ | $+0.09$ |
| LibriWASN，Pixel 6a 相对 Pixel 7 | $+3.21$ | $+4.00$ | $+0.08$ |
| LibriWASN，小米手机相对 Pixel 7 | $-15.16$ | $-15.51$ | $-1.68$ |

两种路线都把三部手机的漂移斜率压回个位数 $\mathrm{ppm}$ 以内。落地到实时播放缓冲时还须顾及“包虽已到达、播放头却已越过”的硬期限现象：公开跨地点包迹数据集 [DUST](https://doi.org/10.5281/zenodo.12726671) 与本机 UDP 丢包重放均显示，适度预留接收缓冲（例如 $1$ 个包长）可大幅减少错过截止的样本数，而迟到包必须按硬期限丢弃而非改写已播输出（实录时间戳、DUST 包迹表、UDP 回放与原版 DWACD 活动切片核验详载于[工业实现手册](../codes/chapters/ch00/research/03_industrial_deployment.md)）。

#### PCM16远端传输的误差界

把浮点广播量化为 16 位整型（PCM16，步长 $\Delta = 1/32768$）通过无线链路传输时，会在融合端引入多大的定点误差？我们比较两种传输架构的确定性上界。

**架构一（逐麦量化回传）**：远端各麦先分别做无削波四舍五入量化（每路误差 $|e_m[n]| \le \Delta / 2$），本地再乘远端权重分块 $\vec w_r$ 求和。由三角不等式得到链路量化引入的瞬时幅度上界与窗口均方功率上界：

$$\begin{aligned}
|e_{\mathrm{link}}[n]|&\le\frac{\Delta}{2}\sum_{m}|w_{r,m}|,\\
\frac{1}{|\mathcal I|}\sum_{n\in\mathcal I}|e_{\mathrm{link}}[n]|^2
&\le\left(\frac{\Delta}{2}\sum_{m}|w_{r,m}|\right)^2.
\end{aligned}\tag{13-24}$$

对 §13.7 白噪声远端权重分块 $\vec w_r = [4, -1]^\top / 13$，逐路量化上界为 $(\Delta / 2)(5/13) = 5\Delta / 26$。

**架构二（本地先合成标量广播再量化）**：远端先以双精度算出 $z_2 = 2x_3 - \frac{1}{2}x_4$ 并只做一次 PCM16 量化，本地读回后乘接收系数 $g_{12} = 2/13$。此时融合输出最大幅度增量收紧至 $(2/13)(\Delta / 2) = \Delta / 13 \approx 2.348 \times 10^{-6}$；实测重读 `remote_scalar_white.wav` 融合后的最大增量为 $2.347 \times 10^{-6}$，严格落在理论界内（见 [E13-13](#e13-13)）。

在实盘回读 16 位整型 WAV（按标准满量程 $32768$ 对齐）并核验上述传输与对齐机制时，参考文件 $D[n]$ 与融合输出 $Y[n]$ 各自经历独立的定点舍入，因此须在同一整数周期稳窗 $\mathcal I = [1600, 30400)$（$28800$ 点，$1.8\,\mathrm{s}$）上单独核算实测归一化均方误差（不做任何事后增益或时延拟合）：

$$\begin{aligned}
E_{\mathrm{PCM}}&=\sum_{n\in\mathcal I}(Y[n]-D[n])^2,\\
P_{\mathrm{ref}}&=\sum_{n\in\mathcal I}D[n]^2,\\
\mathrm{NMSE}_{\mathrm{PCM}}&=E_{\mathrm{PCM}}/P_{\mathrm{ref}}.
\end{aligned}\tag{13-25}$$

> **配套代码、合成试听音频与复现入口**：本章纯 NumPy 求解核位于[分布式核心求解模块](../codes/chapters/ch13/core/distributed.py)、[DASF 与同步模块](../codes/chapters/ch13/core/dasf_and_ptp.py)与[分布式音频核模块](../codes/chapters/ch13/core/distributed_audio.py)（注意代码按行传入映射矩阵 $\mathbf B = \mathbf T^H$）。运行 `.venv/bin/python -m codes.chapters.ch13.examples.generate_distributed_audio --check` 可只读核验全部 $17$ 份 $16\,\mathrm{kHz}$ 确定性多音对照音频（用于隔离验证压缩方向、PCM16 链路、时钟插值与丢包回退，非自然语音盲分离；真实人声协同听诊组 G10 见 §13.8）及[独立音频清单](../codes/chapters/ch13/distributed_audio/MANIFEST.json)。
>
> 参考与混合观测：[节点1参考](../codes/chapters/ch13/distributed_audio/reference_node1.wav) ｜ [节点2参考](../codes/chapters/ch13/distributed_audio/reference_node2.wav) ｜ [四麦白噪混合](../codes/chapters/ch13/distributed_audio/array_white.wav) ｜ [四麦相关噪混合](../codes/chapters/ch13/distributed_audio/array_correlated.wav)。
>
> 协同压缩与节点输出：[白噪仅本地](../codes/chapters/ch13/distributed_audio/local_node1.wav) ｜ [白噪集中式](../codes/chapters/ch13/distributed_audio/central_white.wav) ｜ [白噪正确压缩](../codes/chapters/ch13/distributed_audio/compressed_white.wav) ｜ [相关噪集中式](../codes/chapters/ch13/distributed_audio/central_correlated.wav) ｜ [相关噪适配压缩](../codes/chapters/ch13/distributed_audio/compressed_correlated.wav) ｜ [相关噪旧方向](../codes/chapters/ch13/distributed_audio/stale_correlated.wav) ｜ [相关噪集中式节点2](../codes/chapters/ch13/distributed_audio/central_node2_correlated.wav)。
>
> 链路量化、时钟与丢包：[远端标量广播](../codes/chapters/ch13/distributed_audio/remote_scalar_white.wav) ｜ [PCM16传输后融合](../codes/chapters/ch13/distributed_audio/transport_pcm16_white.wav) ｜ [时钟错位融合](../codes/chapters/ch13/distributed_audio/clock_misaligned_white.wav) ｜ [已知速率线性补偿](../codes/chapters/ch13/distributed_audio/clock_linear_corrected_white.wav) ｜ [丢包补零](../codes/chapters/ch13/distributed_audio/packet_zerofill_white.wav) ｜ [丢包本地回退](../codes/chapters/ch13/distributed_audio/packet_local_fallback_white.wav)。
>
> 完整合成配方、三层误差对账、三部手机 LibriWASN 实录、原版 DWACD、DUST 包迹与 UDP 回放脚本明细，见[工业实现手册](../codes/chapters/ch00/research/03_industrial_deployment.md)、[练习、音频与复现手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)及[前沿方法与接口核验手册](../codes/chapters/ch00/research/06_frontier_and_verification.md)。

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

**参考答案**：由式(13-5)注意共轭位置：互相关 $\vec r_{xd} = \mathbb{E}[\vec x d^*] = (1 - \mathrm{j})\vec a$，最优权重为 $\vec w^\star = (1 - \mathrm{j})[2, 1, 4, -1]^\top / 13$。代入输出 $(\vec w^\star)^H\vec x$ 时，$(1 - \mathrm{j})^*$ 变回期望目标相位 $(1 + \mathrm{j})$。

因参考功率变为 $|1 + \mathrm{j}|^2 = 2$，绝对 MSE 翻倍为 $4/13$，归一化 NMSE 仍为 $2/13$。若漏写共轭，输出相位会偏转 $90^\circ$；同理，节点 $2$ 若以 $d_2 = 2s$ 为参考，绝对 MSE 是节点 $1$ 的 $4$ 倍但 NMSE 相同，横向比较须先归一化。配套代码还用复传递向量 $[1, \mathrm{j}/2, 2, -1/2]^\top$、参考麦 $2$（$d = (\mathrm{j}/2)s$）验证了绝对 MSE $1/26$ 与不变 NMSE $2/13$。

<a id="e13-02"></a>
#### E13-02：广播尺度改变但有效权重不变

**题目**：将 §13.7 的远端广播滤波器 $\vec f_2 = [2, -1/2]^\top$ 乘以非零复常数 $\vec f'_2 = \gamma\vec f_2$（取 $\gamma = 2\mathrm{j}$）。写出新广播信号与新接收系数的变换关系，并说明何时不宜盲目做范数归一化。

**参考答案**：新广播信号 $z'_2 = (\vec f'_2)^H\vec x_2 = \gamma^* z_2 = -2\mathrm{j}z_2$。为保持输出项 $(g'_{12})^* z'_2 = g_{12}^* z_2$ 不变，本地接收系数须同步变为 $g'_{12} = g_{12} / \gamma$，且局部协方差按新压缩坐标重算。

在精确算术下，对任意 $\gamma \in \mathbb{C}\setminus\{0\}$，上述共轭发送缩放与倒数接收补偿严格抵消，有效全局权重与输出波形不变。在有限精度代码中，遇到零广播时不应除以零范数，面对极微弱广播也应设置正能量门限而非强行放大舍入噪声。

<a id="e13-03"></a>
#### E13-03：真正轮转更新与陈旧状态快照

**题目**：按 §13.9 白噪声模型与初值 $\vec f_1^{(0)} = \vec f_2^{(0)} = [1, 0]^\top$ 依次执行节点 $1 \to 2 \to 1$ 三步轮转更新，列出各步广播、局部权重与实际生效的全局权重，解释为何第 $2$ 步结束瞬间不能宣称全网输出一致改善。

**参考答案**：三次激活节点求出的局部权重依次为 $[4, 2, 8]^\top / 25$、$[8, -2, 25]^\top / 13$（节点 $2$ 输入为 $[x_3, x_4, z_1]^\top$）与 $[2/13, 1/13, 1/2]^\top$。

第 $2$ 步节点 $2$ 刚将广播换为 $[8, -2]^\top / 13$ 的瞬间，节点 $1$ 尚未重算，仍沿用 $g_1 = 8/25$，重组出的有效全局权重变为 $[52, 26, 64, -16]^\top / 325$，真实 MSE 反弹至 $23108/105625 \approx 0.219 > 0.160$，直到第 $3$ 步重算后才降至 $2/13$。配套代码也在 §13.8 相关噪声模型上记录了前六步轮转快照，复现了同一瞬态失配。

<a id="e13-04"></a>
#### E13-04：有限预算要报告方向和全局残差

**题目**：当算力预算只允许执行一、二、三次顺序更新时，应如何衡量当前状态离集中式最优解的距离？为什么只检查刚更新节点的局部方程残差远远不够？

**参考答案**：刚更新完的活动节点在自身压缩子空间内精确解出了式(13-8)，其局部残差恒为零，会掩盖压缩方向偏离与其余节点的陈旧系数失配。正确做法是将每个节点的缓存接收系数与**当前最新广播**重组为 $\vec w_{u,\mathrm{eff}}$，同时代入式(13-3)算真实 MSE 并代入式(13-22)算全局相对残差 $\epsilon_u$。

在 §13.8 相关噪声轨迹中，顺序轮转经 $14$ 轮更新事件（加上 $2$ 次初始本地求解，累计 $16$ 次线性求解）即可使全网各节点的全局相对残差均低于 $10^{-8}$。

<a id="e13-05"></a>
#### E13-05：同时更新与有限步松弛对比算例

**题目**：在 §13.8 四麦相关噪声模型上（初值同 [E13-04](#e13-04)），分别运行全步长同时更新（$\alpha = 1$）与固定半步简化松弛（$\alpha = 1/2$），记录有效权重、NMSE、更新轮数与累计求解次数，并说明能否直接套用 $rS$-DANSE$^+$ 收敛定理。

**参考答案**：每轮更新中，两节点基于同一份旧广播快照各自求局部解，随后同时上线新广播（半步松弛将发送广播取新旧各半混合，保留缓存接收系数并按新广播重组有效权重）。

在该算例上，达到全网残差低于 $10^{-8}$ 时，全步长同时更新耗时 $13$ 轮（含初始求解共 $28$ 次矩阵求解），固定半步松弛耗时 $38$ 轮（共 $78$ 次矩阵求解），两者均收敛至下界 $8/69$。不过常值 $\alpha = 1/2$ 不满足式(13-15)的趋零条件，且简化混合未含式(13-14)的基底对齐矩阵 $\mathbf G_{uu}^{i+1}$，故不能直接援引 $rS$-DANSE$^+$ 定理作普适保证。

<a id="e13-06"></a>
#### E13-06：多目标广播的秩不足

**题目**：采用式(13-17)的双源正交模型，节点 $1$ 需同时恢复 $s_1$ 和 $s_2$，但节点 $2$ 只广播单路和信号 $x_3 + x_4$。求两源的集中式最优 MSE、该单路广播下的实际 MSE，并给出达到双源无损的最小改动。

**参考答案**：集中式四麦下 $s_1, s_2$ 各自的最小 MSE 均为 $1/(1 + 3) = 1/4$。节点 $2$ 只发 $x_3 + x_4 = 2s_1 + n_3 + n_4$ 时，$s_2$ 在远端广播中被抵消，节点 $1$ 估计 $s_1$ 无损（MSE 为 $1/4$），而 $s_2$ 只能靠本地 $x_2$，MSE 退化至 $1/2$。

只需增发第二路差信号 $x_3 - x_4$（使 $Q = 2$），即可令 $\mathbf W_1^\star$ 的两列同时落入 $\operatorname{range}(\mathbf T_1)$，满足式(13-16)。这说明检查列空间包含关系比单看矩阵秩更本质。

<a id="e13-07"></a>
#### E13-07：零压缩和本地回退

**题目**：当远端节点因静音门控或故障发出全零广播（$\vec f_2 = \vec 0$）时，局部压缩协方差会出现什么异常？应如何安全回退？为何“远端广播为零”不等同于“远端噪声被滤除”？

**参考答案**：全零广播使 $\mathbf T_1$ 出现全零列，局部协方差 $\tilde{\mathbf R}_1 = \mathbf T_1^H\mathbf R_{xx}\mathbf T_1$ 随之出现全零行与全零列，丧失正定性而奇异不可逆。

正定求解器检测到零广播列后，应剔除该无信息支路并平稳回退到本地独立 MWF（白噪声锚点下返回本地最优 MSE $4/9$）。把远端广播置零只是切断通信链路，目标语音与背景噪声被一并截断，并非零噪声增强。

<a id="e13-08"></a>
#### E13-08：非半正定输入、病态矩阵与加载目标

**题目**：主对角为 $1$、非对角为 $2$ 的 $2 \times 2$ 实对称矩阵能否作为合法噪声协方差？它与正定病态矩阵 $\operatorname{diag}(1, 10^{-12})$ 有何本质区别？给协方差加对角加载 $\delta\mathbf I$（$\delta > 0$，以 $\delta$ 代记全书对角加载 $\varepsilon$ 以避开 §13.15 频偏）只是数值求逆技巧吗？

**参考答案**：矩阵 $\begin{bmatrix}1 & 2 \\ 2 & 1\end{bmatrix}$ 的特征值为 $3$ 和 $-1 < 0$，属于不定矩阵（在 $[1, -1]^\top$ 方向给出非物理负功率），须拦截并排查上游统计错误（如 §13.13 的逐对缺包拼接）。而 $\operatorname{diag}(1, 10^{-12})$ 特征值全正、物理合法，但条件数高达 $10^{12}$，易放大有限快拍与舍入误差。

解 $(\mathbf R_{xx} + \delta\mathbf I)\vec w = \vec r_{xd_u}$ 等价于最小化带权重惩罚的正则化代价 $J_u(\vec w) + \delta\|\vec w\|_2^2$（物理上相当于各通道混入方差 $\delta$ 的虚拟白噪声）。对角加载改变了原问题，报告须写明 $\delta$ 的量纲并把求出的权重代回未加载的式(13-3)评估真实误差；配套代码在 $\mathbf R_{nn} = \operatorname{diag}(1, 10^{-14}), \delta = 10^{-3}$ 上展示了这一权衡。

<a id="e13-09"></a>
#### E13-09：PCM、浮点、复谱与发送方式

**题目**：计算 $16\,\mathrm{kHz}$ 单路时域 PCM16、时域 `float32`，以及 $N = 512, H = 256$ 的 `complex64` 单边复谱流净载荷比特率。四节点全连接网络每节点发一路时，物理层广播与逐接收者单播每周期各发几份报文？

**参考答案**：由式(13-21)及采样率计算，三种格式的单路净载荷依次为 $256000$、$512000$ 与 $1028000\,\mathrm{bit/s}$（`complex64` 实部与虚部合计 $64$ 位）。四节点物理层共享广播每周期全网发 $4$ 份报文，点对点单播则需 $4 \times 3 = 12$ 份（未计包头与重传）。

代码 `resource_control` 另用 $H = 128$（帧率加倍），故单路复谱速率为 $2056000\,\mathrm{bit/s}$。若保持 $H = 256$ 改取奇数 $N = 511$，非负频点为 $256$ 个，速率变为 $1024000\,\mathrm{bit/s}$，且最高频点 $\frac{255}{511}f_s < f_s/2$ 含非零虚部，不能当作实数 Nyquist 点省略。

<a id="e13-10"></a>
#### E13-10：每节点、全网矩阵与实际求解次数

**题目**：四个节点各有两支麦并各广播一路，以 `complex128`（每元素 $16$ 字节）存一套单频局部协方差。求单节点与全网总字节数并对比八麦集中式中心；说明为何不能拿外层更新轮数充当算力预算。

**参考答案**：每节点局部维数 $L_u = 2 + 3 = 5$，单节点一套矩阵占 $5^2 \times 16 = 400$ 字节，四节点全网合计 $1600$ 字节；集中式 $8 \times 8$ 矩阵占 $64 \times 16 = 1024$ 字节（同时存总协方差与噪声协方差再乘 $2$，$F$ 个频点再乘 $F$）。分布式压低了单机内存与分解维数，但因广播副本使全网总存储上升。

算力核算方面，一次同时更新事件触发 $U$ 次局部求解，而一次顺序轮转事件仅触发 $1$ 次（外加初始本地求解），故应统一比较累计线性方程组求解次数。

<a id="e13-11"></a>
#### E13-11：已知SRO与线性SRC补偿对照

**题目**：对比同步远端广播、$+100\,\mathrm{ppm}$ 错位远端流，以及按已知频偏做线性插值（SRC）补偿后的融合流。说明插值坐标方向，并解释补偿后稳窗 NMSE 为何能低于同步基准 $2/13$。

**参考答案**：远端采样率 $f_d = 16001.6\,\mathrm{Hz}$ 时，第 $m$ 点对应时刻 $m / f_d$；重建本地时刻 $n / 16000$ 须在远端坐标 $m = 1.0001 n$ 处插值，输出 $32000$ 点需远端 $32004$ 点边界支撑（整段与有状态 $257$ 点分块逐点一致）。

稳窗浮点 NMSE 由错位时的 $0.351$ 降至插值后的 $0.136$，低于同步理论值 $2/13 \approx 0.154$。原因在于两点线性插值的频率响应 $1 - 4\mu_n(1 - \mu_n)\sin^2(\Omega_{\mathrm{d}}/2)$ 更强衰减了 $2900/3500\,\mathrm{Hz}$ 高频噪声，改变了重采样后的输入噪声协方差 $\mathbf R_{nn}$，并非突破维纳下界。

<a id="e13-12"></a>
#### E13-12：缺口策略必须使用同一评分分母

**题目**：远端广播在稳窗中途连续丢失 $5$ 包（$800$ 点），对比“远端补零（保留原权重）”与“显式切回本地双麦 MWF”两种策略，手算缺口内解析误差与整段 $28800$ 点平均误差，说明为何两套窗口指标缺一不可。

**参考答案**：先独立手算 $800$ 点缺口期内的解析误差：

1. **远端补零但保留原权重**：节点 $1$ 等效权重截断为 $[2, 1, 0, 0]^\top / 13$，目标幅度响应跌至 $5/26$，目标失真升至 $(1 - 5/26)^2 = 441/676$，叠加本地残余噪声 $5/169 = 20/676$，缺口内解析 MSE 为 $461/676 \approx 0.682$（PCM 实测 $0.682$）。
2. **显式回退本地双麦 MWF**：切回本地最优权重 $[4, 2, 0, 0]^\top / 9$，缺口内解析 MSE 稳定在 $4/9 \approx 0.444$（PCM 实测 $0.444$），显著优于补零。

按缺口占比 $\eta = 800 / 28800 = 1 / 36$ 计算整段稳窗浮点平均 $(1 - \eta)(2/13) + \eta J_{\mathrm{gap}}$，两者分别为 $0.169$ 与 $0.162$。长窗口平均会稀释短暂丢包，唯有并列报告全窗与缺口窗（且保留同一分母不删缺口段），才能如实暴露丢包瞬间的听感跌落。

<a id="e13-13"></a>
#### E13-13：PCM16 远端传输界与三层稳窗评分对账

**题目**：（1）将白噪声算例的标量广播 $z_2 = 2x_3 - x_4 / 2$ 编码为 16 位 WAV（$\Delta = 1/32768$）并重读回浮点，乘接收系数 $2/13$ 融合，求链路量化幅度误差上界并与实测比对，再对比“两麦分别量化后加权”的上界；（2）说明图 65 的解析层、浮点层与磁盘 PCM 整型比值 $E_{\mathrm{PCM}} / P_{\mathrm{ref}}$（式(13-25)）为何接近却不必逐位相等。

**参考答案**：（1）先合成标量广播再做单次 PCM16 量化时，广播误差至多 $\Delta / 2$，乘本地 $2/13$ 得融合幅度增量上界 $(2/13)(\Delta / 2) = \Delta / 13 \approx 2.348 \times 10^{-6}$（均方功率增量为其平方）；实测最大增量 $2.347 \times 10^{-6}$ 严格落在界内。若远端两麦分别量化后再乘 $[4, -1]^\top / 13$，按式(13-24)上界放宽至 $(5/13)(\Delta / 2) = 5\Delta / 26$。

（2）三层对账分工明确：解析层由理想协方差算精确分数（如 $2/13 \approx 0.153846$、$8/69 \approx 0.115942$）；双精度浮点层因 $28800$ 点稳窗恰涵整数周期，交叉项正交抵消至机器精度；磁盘 PCM 实测层对参考 $D[n]$ 与融合输出 $Y[n]$ 各执行了一次 16 位取整（$0.153852$、$0.115945$、$0.153858$），真实反映定点舍入微扰，须将纯链路增量与最终输出量化分开记录。

<a id="e13-14"></a>
#### E13-14：固定Jacobi耦合的发散反例

**题目**：设 $3 \times 3$ 矩阵 $\mathbf R$ 主对角元全为 $1$、非对角元全为 $0.9$，右端 $\vec r = [1, 1, 1]^\top$。从零初值执行块同时迭代 $\vec w^{i+1} = \vec w^i + \alpha\vec\rho^i$（$\vec\rho^i = \vec r - \mathbf R\vec w^i$），对比 $\alpha = 1$ 与 $\alpha = 1/2$ 的收敛性。

**参考答案**：矩阵 $\mathbf R = 0.1\mathbf I_3 + 0.9\,\vec 1\vec 1^\top$ 的特征值为 $2.8, 0.1, 0.1 > 0$，严格对称正定，精确解 $\vec w^\star = \frac{5}{14}[1, 1, 1]^\top$。误差 $\vec e^i = \vec w^i - \vec w^\star$ 满足 $\vec e^{i+1} = (\mathbf I_3 - \alpha\mathbf R)\vec e^i$，收敛充要条件为 $\max_\lambda |1 - \alpha\lambda| < 1$，即 $0 < \alpha < 2 / 2.8 = 5/7$。

取 $\alpha = 1$（无松弛 Jacobi 同时替换）时，主特征方向放大因子为 $1 - 2.8 = -1.8$，分量依次跳出 $1, -0.8, 2.44, -3.392, \ldots$，剧烈发散。改取 $\alpha = 1/2 < 5/7$ 后，主方向缩放为 $-0.4$，平稳收敛至 $5/14$。此例展示了“分块各自最优却同时替换震荡”的机理（而 DANSE 同时更新还涉及非线性子空间重构，其严格条件见式(13-15)）。

<a id="e13-15"></a>
#### E13-15：原定理的三个步长条件

**题目**：检验 $\alpha_i = 1/(i + 1)$、常值 $1/2$、几何序列 $2^{-i-1}$ 与平方倒数 $1/(i + 1)^2$（$i = 0, 1, 2, \ldots$）是否满足式(13-15)的三条准则；满足步长条件后，能否直接套用到不含 $\mathbf G_{uu}^{i+1}$ 的简化松弛更新？

**参考答案**：逐项核对 $\alpha_i \in (0, 1]$、$\lim_{i\to\infty}\alpha_i = 0$ 与 $\sum_{i=0}^\infty \alpha_i = \infty$：

1. **调和序列 $1/(i + 1)$**：落在 $(0, 1]$ 且趋于零，按区间 $[2^j, 2^{j+1} - 1]$ 分组每块和不小于 $1/2$，故级数发散，**三条全部满足**；
2. **常值 $1/2$**：极限非零，违反趋零条件；
3. **几何序列 $2^{-i-1}$**：总和等于 $1 < \infty$，违反无穷总步程条件；
4. **平方倒数 $1/(i + 1)^2$**：总和收敛于 $\pi^2 / 6 < \infty$，同样违反发散条件。

需要注意，式(13-15)须与式(13-14)的基底对齐块 $\mathbf G_{uu}^{i+1}$、$\mathbf R_{xx} \succ 0$ 及 $Q = S$ 配套，单选调和步长不能直接给省去基底对齐的式(13-13)提供收敛保证。

<a id="e13-16"></a>
#### E13-16：树上同样本求和的消息路径

**题目**：三节点链 $1 \leftrightarrow 2 \leftrightarrow 3$ 选节点 $1$ 为根，同一采样时刻各节点待累加标量为 $z_1 = 1, z_2 = 2, z_3 = 3$。列出上行与下行的每条有向消息，算出各节点恢复的其余节点之和，并说明断边或混入旧帧的后果。

**参考答案**：分两趟共 $2(U - 1) = 4$ 条有向边消息完成全网同样本求和：

- **上行向根汇聚**：叶节点 $3 \to 2$ 发 $3$；节点 $2$ 加上自身 $2$ 后沿 $2 \to 1$ 发部分和 $5$；根节点 $1$ 加上自身 $1$ 得总和 $z_{\mathrm{sum}} = 6$。
- **下行自根分发**：根节点沿 $1 \to 2$ 发 $6$，节点 $2$ 再沿 $2 \to 3$ 转发 $6$。

各节点各自减去自身 $z_u$，节点 $1, 2, 3$ 依次得其余节点之和 $5, 4, 3$。若某边断开则整棵子树缺失，若未对齐时间戳把旧帧混入总和，则同步线性模型被破坏（完整 TI-DANSE 还须叠加 §13.11 的发送端坐标规范化）。

<a id="e13-17"></a>
#### E13-17：GEVD白化与直接MWF相互核对

**题目**：针对式(13-19)的二阶相关噪声矩阵 $\mathbf R_{nn}$（主对角 $1$、非对角 $1/2$）与传递向量 $\vec a = [1, 2]^\top$，求白化总协方差的两个特征值，用 GEVD 低秩重构与直接正规方程核对权重及 MSE，并解释删去小特征值方向的物理意义。

**参考答案**：先算 $\mathbf R_{nn}^{-1}\vec a = [0, 2]^\top$ 与 $q = 4$。记白化目标向量 $\vec b = \mathbf R_{nn}^{-1/2}\vec a$，其范数平方 $\|\vec b\|_2^2 = 4$，故白化矩阵 $\mathbf C = \mathbf I_2 + \vec b\vec b^H$ 沿 $\vec b$ 方向的主特征值为 $\lambda_1 = 5$，沿正交纯噪声方向的特征值为 $\lambda_2 = 1$。

本例真实目标为秩一（$S = 1$），截断 $\lambda_2 = 1$ 的纯噪声方向完全无损。干源 $s$ 的直接 MWF 权重为 $[0, 2/5]^\top$：目标响应 $4/5$（失真 $1/25$）加残余噪声 $4/25$，总 MSE 恰为 $1/5$。

代码自检可由 $\mathbf R_{nn}$ 的特征值（$3/2, 1/2$）构造对称正定平方根 $\mathbf G_n = \mathbf R_{nn}^{1/2}$，映射 $\vec q_j = \mathbf G_n^{-1}\vec v_j$，核验 $\vec q_i^H\mathbf R_{nn}\vec q_j = \delta_{ij}$、$\mathbf R_{xx}\vec q_j = \lambda_j\mathbf R_{nn}\vec q_j$ 及低秩重构：

$$\hat{\mathbf R}_{ss}=(\lambda_1-1)\mathbf G_n\vec v_1\vec v_1^H\mathbf G_n=\vec a\vec a^\top.$$

<a id="e13-18"></a>
#### E13-18：广播版本切换后，怎样把统计换到同一坐标

**题目**：两节点观测 $x_1 = s + n_1$、$x_2 = s + n_2$（$d = s$，$s, n_1, n_2$ 零均值、互不相关、方差均为 $1$）。旧输入为 $\vec y = [x_1, x_2]^\top$；远端广播放大两倍后，新输入变为 $\vec y' = [x_1, 2x_2]^\top$。手算：（1）新旧各自一致坐标下的协方差、互相关与最优权重；（2）未经转换直接将新旧统计各取一半平均得到的混合权重与真实物理 MSE；（3）结合 §13.13 式(13-20)说明如何无损复用旧统计，并给出一般子空间切换不可逆的反例。

**参考答案**：由正文 §13.13 的坐标变换律式(13-20)，有 $\vec y' = \mathbf C\vec y$、$\mathbf R' = \mathbf C\mathbf R\mathbf C^H$、$\vec p' = \mathbf C\vec p$ 与 $\vec h' = \mathbf C^{-H}\vec h$。本题变换矩阵为 $\mathbf C = \operatorname{diag}(1, 2)$，分四步验证：

**第一步：旧坐标与新坐标基准解。** 原始信号目标协方差全为 $1$、噪声协方差为 $\mathbf I_2$，故旧坐标（下标 $0$）与新坐标（下标 $1$）的二阶矩分别为：

$$\begin{aligned}
\mathbf R_0&=\begin{bmatrix}2 & 1\\1 & 2\end{bmatrix},\qquad
\vec p_0=[1,\;1]^\top,\\
\mathbf R_1&=\mathbf C\mathbf R_0\mathbf C^H
=\begin{bmatrix}2 & 2\\2 & 8\end{bmatrix},\\
\vec p_1&=\mathbf C\vec p_0=[1,\;2]^\top.
\end{aligned}\tag{13-26}$$

旧坐标解得 $\vec h_{\mathrm{old}}^\star = [1/3, 1/3]^\top$；新坐标解 $2h'_1 + 2h'_2 = 1$、$2h'_1 + 8h'_2 = 2$ 得 $\vec h_{\mathrm{new}}^\star = [1/3, 1/6]^\top$（与式(13-20)的 $\mathbf C^{-H}\vec h_{\mathrm{old}}^\star$ 完全吻合），作用在 $[x_1, 2x_2]^\top$ 上折算回原物理通道仍为 $[1/3, 1/3]^\top$。

**第二步：未转换直接平均造成的错配。** 若直接将新旧统计各取一半相加，解混合方程求 $\vec h_{\mathrm{mix}} = [u, v]^\top$：

$$\begin{aligned}
\mathbf R_{\mathrm{mix}}&=\frac{\mathbf R_0+\mathbf R_1}{2}
=\begin{bmatrix}2 & 3/2\\3/2 & 5\end{bmatrix},\\
\vec p_{\mathrm{mix}}&=\frac{\vec p_0+\vec p_1}{2}
=[1,\;3/2]^\top,\\
2u+\tfrac{3}{2}v&=1,\qquad
\tfrac{3}{2}u+5v=\tfrac{3}{2}.
\end{aligned}\tag{13-27}$$

消去 $u$ 得 $(31/8)v = 3/4 \Rightarrow v = 6/31, u = 11/31$。虽然 $\mathbf R_{\mathrm{mix}}$ 行列式为 $31/4 > 0$、严格正定不触发求解器警告，但将 $[11/31, 6/31]^\top$ 乘到当前新输入 $[x_1, 2x_2]^\top$ 上，折算出的物理权重偏成了 $[11/31, 12/31]^\top$。

**第三步：在同一物理通道上核对误差增量。** 对物理权重 $[w_1, w_2]^\top$，目标响应 $H = w_1 + w_2$，误差为 $(H - 1)^2 + w_1^2 + w_2^2$：

$$\begin{aligned}
J_{\mathrm{correct}}&=\left(\frac{2}{3}-1\right)^2+\frac{2}{9}
=\frac{1}{9}+\frac{2}{9}=\frac{1}{3},\\
H_{\mathrm{mix}}&=\frac{11+12}{31}=\frac{23}{31},\\
J_{\mathrm{mix}}&=(H_{\mathrm{mix}}-1)^2+\frac{11^2+12^2}{31^2}\\
&=\frac{64+265}{961}=\frac{329}{961},\\
\Delta J&=J_{\mathrm{mix}}-J_{\mathrm{correct}}
=\frac{329}{961}-\frac{1}{3}=\frac{26}{2883}>0.
\end{aligned}\tag{13-28}$$

未换坐标平均平白增加了 $\Delta J = \frac{26}{2883} \approx 0.00902$ 的均方误差。

**第四步：正确转换与不可逆子空间边界。** 平均前先按式(13-20)算 $\mathbf C\mathbf R_0\mathbf C^H = \mathbf R_1$ 与 $\mathbf C\vec p_0 = \vec p_1$，平均后仍为 $(\mathbf R_1, \vec p_1)$，无损恢复 $J_{\mathrm{correct}} = 1/3$。

但若三通道 $[x_1, x_2, x_3]^\top$ 的旧观测是 $\vec y = [x_1, x_2]^\top$、新观测切换为 $\vec y' = [x_1, x_3]^\top$，则输入 $[0, 0, 1]^\top$ 在旧观测中为零、在新观测中为 $[0, 1]^\top \ne \vec 0$，不存在任何 $2 \times 2$ 矩阵 $\mathbf C$ 能实现该映射，此时必须依靠新广播产生的新帧重估。可在仓库根目录运行 `.venv/bin/python -m codes.chapters.ch13.chapter13_exercises --exercise E13-18` 复核。

<a id="e13-19"></a>
#### E13-19：AES67/PTPv2亚微秒硬件同步预算与软件SRO-DANSE对照

**题目**：考察采样率 $f_s = 48\,\mathrm{kHz}$、分析频率 $f = 2.4\,\mathrm{kHz}$ 的双节点系统。

（1）在有线 AES67 / IEEE 1588 PTPv2 系统中，假设两个节点的 ADC 采样时钟均锁定到同一主时钟（$\varepsilon = 0$），每个节点的固定偏置满足 $|\tau_u| \le \tau_{\mathrm{PTP}} = 1\,\mu\mathrm{s}$。求采样周期 $T_s$、最坏反向偏置相位差 $\phi_{\max}$，以及等权叠加 $\hat s = \frac{1}{2}(1 + e^{-\mathrm{j}\phi_{\max}})s$ 的功率衰减和相对节点 1 的归一化复波形误差功率。

（2）无线节点的晶振自由运行，相对采样率偏移为 $\varepsilon = 100\,\mathrm{ppm}$。假设两路目标等幅且在起点同相。求每秒滑移样本数、滑过 $1$ 样本的时长、相位旋转速率、等权叠加首次 $180^\circ$ 相消时刻 $t_{\mathrm{null}}$，以及 $N = 1024, H = 512$ 下每帧补偿量。

**参考答案**：分两步对照核算：

**第一步：AES67 / PTPv2 硬件锁相静态预算。** 采样周期 $T_s = 1 / 48000\,\mathrm{s} = 125 / 6\,\mu\mathrm{s} \approx 20.833\,\mu\mathrm{s}$。单节点 $\tau_{\mathrm{PTP}} = 1\,\mu\mathrm{s}$ 仅占 $0.048\,T_s$，在 $2.4\,\mathrm{kHz}$ 处引入相移 $0.864^\circ$（$0.0048\pi\,\mathrm{rad}$）。

两节点反向偏置（$\pm 1\,\mu\mathrm{s}$）的最坏相对时差 $|\Delta\tau_{12}| = 2\,\mu\mathrm{s} = 0.096\,T_s$。记 $H = (1 + e^{-\mathrm{j}\phi_{\max}})/2$，由三角半角恒等式算得：

$$\begin{aligned}
\phi_{\max}&=4\pi f\tau_{\mathrm{PTP}}
=0.0096\pi\,\mathrm{rad}\approx 1.728^\circ,\\
|H|^2&=\cos^2(\phi_{\max}/2)\approx 0.99977262,\\
|H-1|^2&=\sin^2(\phi_{\max}/2)\approx 2.2738\times 10^{-4}.
\end{aligned}\tag{13-29}$$

功率衰减 $-10\log_{10}|H|^2 \approx 0.000988\,\mathrm{dB}$。相对节点 $1$ 的归一化复波形误差功率为 $|H-1|^2$，即 $10\log_{10}|H-1|^2 \approx -36.43\,\mathrm{dB}$。在同频且偏置固定的题设下，二者均恒定。

**第二步：自由运行 $100\,\mathrm{ppm}$ 晶振漂移。** $\varepsilon = 10^{-4}$ 对应样本滑移速率 $f_s\varepsilon = 4.8\,\text{样本/s}$，每 $t_{\mathrm{slip}} = 5/24\,\mathrm{s} \approx 0.208\,\mathrm{s}$ 滑过 $1$ 个整样本；$2.4\,\mathrm{kHz}$ 处相位以 $86.4^\circ/\mathrm{s}$ 持续旋转。配合 $N = 1024, H = 512$ 的 WOLA 帧移，关键指标如下：

$$\begin{aligned}
t_{\mathrm{null}}&=\frac{1}{2f\varepsilon}
=\frac{25}{12}\,\mathrm{s}\approx 2.083333\,\mathrm{s},\\
\Delta m_{\mathrm{hop}}&=H\varepsilon=0.0512,\\
\Delta\phi_{\mathrm{hop}}&=360^\circ f(H/f_s)\varepsilon\\
&=0.9216^\circ.
\end{aligned}\tag{13-30}$$

可见未补偿的 $100\,\mathrm{ppm}$ 漂移仅约 $2.08\,\mathrm{s}$ 就会在 $2.4\,\mathrm{kHz}$ 形成完全反相零陷。按 §13.15 的整数滑移与分数补偿方案，每帧未补偿相位多转 $0.9216^\circ$。读指针平均每 $19.53$ 帧滑移一个样本，频域只补偿滑移后的分数余量。运行 `.venv/bin/python -m codes.chapters.ch13.chapter13_exercises --exercise E13-19` 可复核全部数值。

<a id="e13-20"></a>
#### E13-20：DASF统一子空间：分布式MWF、MVDR、GEVD与LCMV何时同方向、何时分道扬镳

**题目**：沿用 §13.8 的四麦跨节点相关噪声模型，取 $\vec a = [1, 1/2, 2, -1/2]^\top$、$\phi_s = 1$、$\mathbf R_{nn}^{-1}\vec a = [25, 4, 11, -24]^\top / 8$、$q = 61/8$，按 §13.12 的 DASF 框架分三阶段手算：

（1）证明集中式 MWF、单约束 MVDR（$\vec a^\top\vec w = 1$）与单位噪声范数主 GEVD 共线，并验证 $z_2 = 11x_3 - 24x_4$ 对三者同时无损；（2）加入干扰零陷 $\vec b = [0, 1, 1, 0]^\top$（$\mathbf C = [\vec a, \vec b], \vec f = [1, 0]^\top, P = 2$），求集中式 LCMV 解 $P_{n,\mathrm{LCMV}}^\star$ 与旧 MVDR 广播的噪声功率 $P_{n,\mathrm{stale}}$；

（3）再加入第三约束 $\vec c_3 = [0, 0, 0, 1]^\top$（$P = 3$），说明单路广播（$R = 1, L_u = 3$）为何锁死及 $R = 2$ 如何解锁。

**参考答案**：分三阶段手算：

**第一阶段：秩一单源共享一维广播。** 记公共方向 $\vec v_0 = [25, 4, 11, -24]^\top = 8\mathbf R_{nn}^{-1}\vec a$：集中式 MWF 为 $\vec v_0 / 69$（MSE $8/69$），MVDR 为 $\vec v_0 / 61$（噪声 $8/61 \approx 0.131$），主 GEVD 为 $\vec v_0 / (2\sqrt{122})$（$\lambda_{\max} = 69/8$）。

节点 $2$ 发 $z_2 = 11x_3 - 24x_4$ 时，压缩响应 $\tilde{\vec a}_1 = [1, 1/2, 34]^\top$；节点 $1$ 局部 MWF $[25, 4, 1]^\top/69$、局部 MVDR $[25, 4, 1]^\top/61$ 与局部主 GEVD 左乘 $\mathbf T_1$ 均零误差恢复集中式解。

**第二阶段：双约束 LCMV 子空间偏转。** 解 $\mathbf R_{nn}\vec u_b = \vec b$ 得 $\mathbf R_{nn}^{-1}\vec b = [-5, 8, 9, 4]^\top / 8$。约束 Gram 矩阵 $\mathbf M = \mathbf C^\top\mathbf R_{nn}^{-1}\mathbf C$ 元素为 $M_{11} = 61/8$、$M_{12} = 15/8$、$M_{22} = 17/8$（$\det(8\mathbf M) = 812 = 4\times 203$）。

由此得乘子 $\vec\mu = \mathbf M^{-1}\vec f = \frac{2}{203}[17, -15]^\top$，代入 $\mathbf R_{nn}^{-1}\mathbf C\vec\mu$ 与 $\vec f^\top\vec\mu$ 得集中式最优解：

$$\begin{aligned}
\vec w_{\mathrm{LCMV}}^\star
&=\frac{1}{203}[125,\;-13,\;13,\;-117]^\top,\\
P_{n,\mathrm{LCMV}}^\star
&=\frac{34}{203}\approx 0.167488.
\end{aligned}\tag{13-31}$$

口算即验证 $\vec a^\top\vec w_{\mathrm{LCMV}}^\star = 1$、$\vec b^\top\vec w_{\mathrm{LCMV}}^\star = 0$，且远端分块 $\frac{13}{203}[1, -9]^\top$ 已偏离 $[11, -24]^\top$。

若节点 $2$ 仍发旧广播 $z_2 = 11x_3 - 24x_4$，局部约束矩阵 $\tilde{\mathbf C}_1$ 两列为 $[1, 1/2, 34]^\top$ 与 $[0, 1, 11]^\top$，压缩噪声非零元 $R_{11} = R_{22} = 1, R_{13} = -17, R_{33} = 697$。由约束消元 $h_2 = -11h_3$、$h_1 = 1 - \frac{57}{2}h_3$，输出噪声化为 $1 - 91h_3 + \frac{10397}{4}h_3^2$，取极小点 $h_3^\star = 182 / 10397$（$\vec h_{\mathrm{stale}} = [5210, -2002, 182]^\top / 10397$）：

$$\begin{aligned}
P_{n,\mathrm{stale}}
&=1-\frac{91^2}{10397}
=\frac{2116}{10397}\approx 0.203520,\\
P_{n,\mathrm{stale}}-P_{n,\mathrm{LCMV}}^\star
&=\frac{76050}{2110591}>0.
\end{aligned}\tag{13-32}$$

因 $L_u = 3 > P = 2$ 保有 $1$ 个降噪自由度，启动顺序 DASF-LCMV 后噪声功率单调收敛回 $34/203$。

**第三阶段：$P = 3 = L_u$ 锁死与双路广播解锁。** 加第三约束 $\vec c_3 = [0, 0, 0, 1]^\top$（$\vec f_3 = [1, 0, 0]^\top$），集中式最优解为 $[34, -26, 26, 0]^\top / 73$，最小输出噪声 $196/365 \approx 0.537$。

单路广播 $R = 1$ 时 $L_u = 3 = P$（剩余自由度为零），从 $[1, 0]^\top$ 与 $[11, -24]^\top$ 出发，$3 \times 3$ 约束把权重焊死在 $[1, 0, 0, 0]^\top$（噪声恒为 $1.0$）；改用 $R = 2$（$L_u = 4 > 3$）首轮即解锁恢复 $196/365$。运行 `.venv/bin/python -m codes.chapters.ch13.chapter13_exercises --exercise E13-20` 可复核。

<a id="e13-21"></a>
#### E13-21：DWACD启发的双窗互谱斜率估计与语音活动门控

本题构造了 DWACD 启发的双窗相位差法合成对照，专门验证互谱漂移斜率与已知活动门控的作用（不含原 DWACD 的相干归一化与递归状态；估计之后的插值重采样与缺包重连流程可回看[§13.15 的三部手机实录](#clock-recovery-recordings)）。

**题目**：沿用 §13.15 式(13-23)的互谱符号约定 $\hat G_{12}[k,\ell] = \hat{\mathbb{E}}[X_1[k,\ell]\,X_2^*[k,\ell]]$，设 $f_s = 16\,\mathrm{kHz}, N = 512, H = 256$（$16\,\mathrm{ms}$），真实频偏 $\varepsilon = +100\,\mathrm{ppm} = 10^{-4}$，静态时差 $\tau_0 = 1.75$ 样本。

取两段各长 $L_w = 100$ 帧、名义间距 $B = 200$ 帧（$3.2\,\mathrm{s}$）的分析段，在 $k \in [16, 128]$（$500$～$4000\,\mathrm{Hz}$）上用 $P[k] = \bar G_{12}^{(2)}[k]\big(\bar G_{12}^{(1)}[k]\big)^*$ 与复内积寻峰估计 $\hat\varepsilon$：

（1）手算累积漂移 $\Delta n_{\mathrm{true}}$、相位斜率 $\alpha_{\mathrm{true}}$、端点相位与帧内漂移 $|\varepsilon| N$，并说明为何复内积寻峰不受 $k = 128$ 处 $2\pi$ 主值卷绕影响；（2）活动帧设相干宽带语音加独立底噪（$P_s = 100, P_n = 1$），非活动帧设不相关静音或突发噪，在固定种子 `13021`、$20$ 次重复下对比**联合活动门控双窗估计**与**无门控平均**在对称/非对称静音及突发噪声工况下的精度。

**参考答案**：分三步核对：

**第一步：闭式漂移、相位斜率与搜索范围。** 跨越 $B = 200$ 帧推进 $B H = 51200$ 样本（$3.2\,\mathrm{s}$），真实漂移与相位斜率为：

$$\begin{aligned}
\Delta n_{\mathrm{true}} &= \varepsilon B H = 10^{-4}\times 200\times 256 = 5.12\ \text{样本},\\
\alpha_{\mathrm{true}} &= \frac{2\pi}{N}\Delta n_{\mathrm{true}} = \frac{2\pi}{512}\times 5.12 = 0.02\pi \approx 0.062832\ \mathrm{rad/bin}.
\end{aligned}$$

频带两端相位 $\phi(16) = 0.32\pi \approx 1.005\,\mathrm{rad}$、$\phi(128) = 2.56\pi \approx 8.042\,\mathrm{rad}$ 跨过 $\pi$ 发生主值卷绕，但相邻频点步进仅 $0.02\pi \ll \pi$。由式(13-23)静态时差 $\tau_0$ 在 $P[k]$ 中抵消，WACD 复内积寻峰最大化零截距目标：

$$\widehat{\Delta n} = \arg\max_{\tau}\operatorname{Re}\!\left\{\sum_{k=16}^{128} P[k]\,e^{-\mathrm{j}\frac{2\pi k}{N}\tau}\right\}, \qquad \hat\varepsilon = \frac{\widehat{\Delta n}}{B H}.$$

整数频格使搜索目标每 $N=512$ 个样本重复。保留相邻频格且相位符合上面的理想斜坡时，$[-256,256)$ 只取该周期的一份。代码实际在 $[-15,15]$ 样本内做粗搜，再用黄金分割细搜。可用量程还取决于窗内相干性和有效频格。

若每个窗的 $L_w$ 帧等权且都有相干信号，互谱平均保留的幅度比例为 $|A_k|$，其中 $A_k=L_w^{-1}\sum_{j=0}^{L_w-1}e^{\mathrm{j}2\pi k\varepsilon Hj/N}$。第一个非零偏移的相消点满足 $L_w H|\varepsilon|=N/k$。本题的 $4\ \mathrm{kHz}$ 频格在两窗间漂移 $|\Delta n|=8$ 点（$156.25\ \mathrm{ppm}$）时便失去贡献，其他频格仍可有信号。在 $100\ \mathrm{ppm}$ 时，该格的单窗幅值约保留 $45\%$。

还要核对单个 STFT 帧内的漂移。$100\ \mathrm{ppm}$ 时 $|\varepsilon|N=0.0512$ 点，可按 §13.15 检查相位误差预算。若把窗间漂移推到 $256$ 点，帧内漂移增至 $2.56$ 点，按帧首冻结偏移的 WOLA 近似已经失效。

**第二步：对称与非对称静音——质心错位如何引入系统偏差。** 在对称 $60\%$ 语音 + $40\%$ 低电平静音（两段均在前 $60$ 帧活动）下，联合活动门控双窗估计单次测得 $\hat\varepsilon = +100.062\,\mathrm{ppm}$（20 次 RMSE $0.265\,\mathrm{ppm}$）；若互谱误用反向共轭 $\hat{\mathbb{E}}[X_1^* X_2]$，结果直接翻号为 $-100.062\,\mathrm{ppm}$。

当静音分布打破对称——第 1 段在帧 $0$～$59$ 活动（质心 $29.5$）、第 2 段在帧 $240$～$299$ 活动（质心 $269.5$）——实际语音质心间距拉长至 $240$ 帧而非名义 $B = 200$ 帧。联合活动门控双窗估计仅配对精确相隔 $B = 200$ 帧的 $20$ 组联合活动帧，仍稳稳给出 $+99.905\,\mathrm{ppm}$（20 次 RMSE $0.129\,\mathrm{ppm}$）；无门控平均则把 $240$ 帧漂移除以名义 $B = 200$，在本例产生约 $+20\%$ 的系统偏差（单次 $+120.077\,\mathrm{ppm}$，20 次 RMSE $19.955\,\mathrm{ppm}$）。

若改成对两窗各自独立筛选活动帧，应在基准采样时间轴上计算加权活动帧的中心时刻，用两者的间隔换算频偏。等权连续活动帧且各频点仍在平均核的首零点以内时，中心时刻给出这个模型的相位。活动权重不对称时，窗内相位变化还须足够小才能采用质心近似。

**第三步：本地不相关突发噪声下的互谱塌陷。** 语音停顿期出现高方差单侧突发噪声时，无门控互谱被非活动项淹没，带均幅度平方相干性（Magnitude-Squared Coherence，MSC）急剧塌陷。四种工况的定量结果汇总如下：

| 工况（$\varepsilon = +100\,\mathrm{ppm}$） | 策略 | 解析互谱 SNR（dB） | 单次 $\hat\varepsilon$（ppm） | 带均 MSC | 相位 RMSE（rad） | 20 次 RMSE（ppm） |
|---|---|---|---|---|---|---|
| 对称 $60\%$ 语音 + $40\%$ 静音 | 联合门控 | $+16.913$ | $+100.062$ | $0.8198$ | $0.0784$ | $0.265$ |
| 非对称 $60\%$ 语音 + $40\%$ 静音 | 联合门控 / 无门控 | $+12.835$ / $+16.913$ | $+99.905$ / $+120.077$ | $0.9618$ / $0.8118$ | $0.0560$ / $0.9982$ | $0.129$ / $19.955$ |
| $60\%$ 语音 + $40\%$ 突发噪（$25 P_s$） | 联合门控 / 无门控 | $+16.913$ / $-9.209$ | $+99.654$ / $+105.751$ | $0.8239$ / $0.0270$ | $0.0977$ / $1.7628$ | $0.141$ / $223.156$ |
| $20\%$ 语音 + $80\%$ 突发噪（$10 P_s$） | 联合门控 / 无门控 | $+12.835$ / $-13.110$ | $+99.894$ / $-86.643$ | $0.9623$ / $0.0121$ | $0.0582$ / $1.7657$ | $0.135$ / $207.738$ |

在两类突发噪声下，无门控平均的互谱信噪比暴跌约 $26\,\mathrm{dB}$，带均 MSC 跌至 $0.012$～$0.027$，20 次 RMSE 飙升至 $207.7$～$223.2\,\mathrm{ppm}$；而联合活动门控双窗估计在全部四种工况下均将单次误差控制在 $0.35\,\mathrm{ppm}$ 内，20 次 RMSE 仅 $0.13$～$0.27\,\mathrm{ppm}$。运行 `.venv/bin/python -m codes.chapters.ch13.chapter13_exercises --exercise E13-21` 可复核全部指标。

<a name="sec-13-17"></a>

### 13.17 原始资料与继续阅读

以下文献与技术规范支撑本章的分布式压缩子空间理论、拓扑无关扩展、采样率偏差校正与流式实现边界：

- Bertrand, A. 与 Moonen, M.，*Distributed Adaptive Node-Specific Signal Estimation in Fully Connected Sensor Networks — Part I: Sequential Node Updating*，*IEEE Transactions on Signal Processing* 58(10), 5277–5291, 2010（[技术报告 09-65](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf)）及 *Part II: Simultaneous and Asynchronous Node Updating*，*IEEE Transactions on Signal Processing* 58(10), 5292–5306, 2010（[技术报告 09-178](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf)）。Part I 推导顺序更新；Part II 分别给出带基底对齐的同时更新 $rS$-DANSE$^+$ 和异步更新 $rA$-DANSE$^+$。[§13.10](#sec-13-10) 说明前者的逐轮可求解条件，以及后者使用全局步长时稀疏更新的反例。
- Bertrand, A. 等，IWAENC 2010（[作者全文](https://homes.esat.kuleuven.be/~abertran/reports/IWAENC10.pdf)）：§II-C 与 §III 讨论频域 SDW-MWF 接入加权重叠相加（WOLA）框架时的 $\sqrt{\text{Hann}}$ 窗重叠、指数协方差递推与在线实现细节。
- Szurley, J.、Bertrand, A. 与 Moonen, M.，*Topology-Independent Distributed Adaptive Node-Specific Signal Estimation in Wireless Sensor Networks*，*IEEE Transactions on Signal and Information Processing over Networks* 3(1), 130–144, 2017（[技术报告 15-87](https://homes.esat.kuleuven.be/~abertran/reports/15-87.pdf)）：提出基于树形逐跳求和与发送端逆变换规范化 $\mathbf P_u = \mathbf F_u\mathbf G_u^{-1}$ 的 TI-DANSE 算法及收敛证明。
- Serizel, R.、Moonen, M.、Van Dijk, B. 与 Wouters, J. (2014) 及 Hassani, A.、Bertrand, A. 与 Moonen, M.，*GEVD-Based Low-Rank Approximation for Distributed Adaptive Node-Specific Signal Estimation in Wireless Sensor Networks*，2016（[作者稿](https://ftp.esat.kuleuven.be/SISTA/abertran/reports/GEVD_DS_TSP2016.pdf)）：系统推导噪声白化 GEVD 低秩目标协方差重构与顺序 GEVD-DANSE 收敛分析。
- Didier, P.、van Waterschoot, T.、Doclo, S. 与 Moonen, M.，*Sampling Rate Offset Estimation and Compensation for Distributed Adaptive Node-Specific Signal Estimation in Wireless Acoustic Sensor Networks*，*IEEE Open Journal of Signal Processing* 4, 71–79, 2023（[arXiv:2211.02489v2](https://arxiv.org/html/2211.02489v2)）：将跨帧相干漂移 SRO 估计、逐频点线性相位补偿与整样本滑移融入在线 DANSE。
- Didier, P. 等，TI-GEVD-DANSE（EUSIPCO 2024，[作者稿](https://ftp.esat.kuleuven.be/sista/pdidier/eusipco2024/eusipco24_pdidier_submission_v1.pdf)）与 TI-DANSE$^+$（[2025 会议论文](https://arxiv.org/html/2506.20001v1)；[2026 扩展稿](https://arxiv.org/html/2506.02797v2)）：分别讨论树形 GEVD 的共享坐标规范化，以及根节点保留子树部分和、跨广播版本统计隔离与收敛加速。
- TI-dMWF（[2026 预印本](https://arxiv.org/html/2607.05561v1)）：在全局源与严格局部源二分且互不相关的结构假设下，给出两趟树上传递的非迭代分布式 MWF 求解路线。
- Musluoglu, C. 与 Bertrand, A. (*Part I*) 及 Musluoglu, C.、Hovine, C. 与 Bertrand, A. (*Part II*)，*A Unified Algorithmic Framework for Distributed Adaptive Signal Fusion*，*IEEE Transactions on Signal Processing* 71, 1863–1878 & 1879–1894, 2023；以及 Markovich-Golan, S.、Gannot, S. 与 Cohen, I.，*IEEE Transactions on Audio, Speech, and Language Processing* 21(2), 343–356, 2013（EUSIPCO 2012）：前者建立统一分布式 MWF、MVDR、GEVD 与约束 LCMV 的 DASF 子空间投影框架，后者提出全连接 WASN 中的分布式多约束 GSC/LCMV 架构。
- Cattivelli, F. S. 与 Sayed, A. H.，*IEEE Transactions on Signal Processing* 58(3), 1035–1048, 2010；以及 Sayed, A. H.，*Adaptation, Learning, and Optimization over Networks*，*Foundations and Trends in Machine Learning* 7(4–5), 311–801, 2014（[DOI: 10.1561/2200000051](https://doi.org/10.1561/2200000051)）：系统阐述扩散最小均方（Diffusion LMS）等参数融合范式，与本章的信号广播协同范式形成对照。
- 盲 SRO 原研究与远场会议基准：Gburrek, T.、Schmalenstroeer, J. 与 Haeb-Umbach, R.，ICASSP 2022（WACD/DWACD）；Chinaev, A.、Thüne, P. 与 Enzner, G.，*IEEE/ACM TASLP* 29, 1881–1896, 2021（DXCP-PhaT）；以及 CHiME-5/6/7/8（Barker 等 2018；Watanabe 等 2020；Cornell 等 2023/2024）与 NOTSOFAR-1（Vinnikov 等，Interspeech 2024）远场会议基准；其中 NOTSOFAR-1 原任务为单设备，不能统称为多设备异步评测。
- 流媒体同步协议、缺失协方差与本仓工程手册：RTP/RTCP 规范（[RFC 3550 §5.1 与 §6.4.1](https://www.rfc-editor.org/rfc/rfc3550)）；关于逐对缺失样本协方差非半正定性的经典说明（[R 语言 `cor` 文档](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/cor.html)）；以及本仓[工业实现手册](../codes/chapters/ch00/research/03_industrial_deployment.md)与[练习、音频和复现实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

---

> 📄 本篇信息：配图 9 张 ｜ [回首页](00_overview.md)
