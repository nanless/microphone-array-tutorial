🌐 **简体中文** ｜ [English](../chapters_en/00_math-foundations.md)

> 第 0 章 · 前篇：[15 分钟入门指南](00a_quickstart.md) ｜ 后篇：[第 1 章 问题定义](01_problem-definition.md) ｜ [附录 C 进阶数学工具箱](18_appendix-advanced-math.md)

---

## 0. 全书数学基础与信号分析预备

阅读麦克风阵列教材时，初学者常常并不是被声学物理难住，而是被推导中途突然出现的复共轭、矩阵求逆或概率记号打断了节奏。本章把全书主线会用到的数学工具从最简单的向量与三角函数讲起，按**从头到尾线性推进、严格无前向依赖**的顺序铺平：在定义复数之前不提前使用复指数，在介绍矩阵之前不提前调用特征值或行列式。

为了减轻入门负担，本章把原本集中的数学预备化整为零，按**5 站穿插式数学驿站**（**关卡 1A → 关卡 1B → 关卡 2A → 关卡 2B → 关卡 2C**）线性推进：读者不必一次啃完所有推导，每通关一站即可立刻合上第 0 章，直接进入对应的声学章节实战；所有面向扩展专题与进阶选读的高阶工具（**关卡 3**）则独立收录在[附录 C：进阶数学工具箱](18_appendix-advanced-math.md)，首遍完全可以跳过，日后按需随查随用。全书统一符号表与英文缩写词典集中收录在[附录 A §16.1–§16.2](16_appendix-symbols-math.md#sec-16-1)。

| 数学驿站与定位 | 精确阅读范围（线性通读，零跳读） | 掌握的核心工具 | 学完立刻去哪章实战 |
|---|---|---|---|
| **【关卡 1A】零门槛基石** | [§0.1](#sec-0-1)（§0.1.1–§0.1.2） | 实向量点积、三角和差化积、默认方向角、分贝标度、初等期望与不相关方差叠加 | [第 1 章](01_problem-definition.md)、[第 11 章 §11.1–§11.2](11_selection-guide.md#sec-11-1) |
| **【关卡 1B】复变与时频起跳** | [§0.2](#sec-0-2)（§0.2.1–§0.2.5） | 球面夹角与菲涅耳近似、复相量与欧拉公式、DFT/STFT 与 COLA、复内积与厄米谱分解 | [第 2 章](02_basics-signal-model.md)、[第 3 章](03_array-geometry.md)主线 |
| **【关卡 2A】矩阵与特征值引擎** | [§0.3](#sec-0-3)（§0.3.1–§0.3.6） | 正交投影与 SI-SDR、Cholesky 预白化、SVD 与正则化、Woodbury、Toeplitz/循环阵、GEV | [第 4 章（声源定位 DOA）](04_doa-estimation.md) |
| **【关卡 2B】复微积分与约束优化** | [§0.4](#sec-0-4)（§0.4.1–§0.4.3） | Wirtinger 复梯度、复拉格朗日乘子、MVDR/LCMV/Frost 投影、Gauss–Newton 与 LM 迭代 | [第 5 章（波束形成）](05_beamforming.md)、[第 6 章（AEC）](06_aec.md) |
| **【关卡 2C】复统计与滤波底座** | [§0.5](#sec-0-5)（§0.5.1–§0.5.4） | 贝叶斯与复高斯、Fisher 信息与 CRLB、GLS/维纳/卡尔曼滤波、三维弥散场 $\operatorname{sinc}$ | [第 7～10 章](07_wpe-dereverberation.md)主线与[第 11 章](11_selection-guide.md) |
| **【关卡 3】专题深化工具箱** | [附录 C](18_appendix-advanced-math.md)（[§18.1](18_appendix-advanced-math.md#sec-18-1)–[§18.6](18_appendix-advanced-math.md#sec-18-6)） | 四系坐标桥与 $\mathrm{SO}(3)$/四元数、Z 域/多相、低秩截断/舒尔补/张量积、矩阵复微分/凸优化/MM、EM/非高斯/PF/匈牙利/统计门控、贝塞尔与球谐函数 | [第 12～15 章](12_acoustic-imaging.md)扩展专题与 `[★★★ 专题深化]`（**首遍可直接跳过**） |

> **适用范围与复现提示**：本章正文提供五组可纸笔复算的**锚点手算**（`锚点手算 0-1`～`0-5`）与 14 张核心配图。其中图 84～87 将练习数值可视化，与锚点算例交叉印证；图 88、116、118、120、123 与图 129～133 为几何、时频、优化与声场机理示意图；其余高阶原理图收录于[附录 C](18_appendix-advanced-math.md)。章末 [§0.6.3](#sec-0-6-3) 保留全部十六道纯 NumPy 练习（`E00-01`～`E00-16`），并提供对应的命令行核对入口。

---

<a name="sec-0-1"></a>

### 0.1 关卡 1A：三维实向量、分贝与初等方差（解锁第 1 章）

> **【关卡 1A 驿站导览】** 本驿站只用到高中实向量、三角函数与基础对数运算，全程不出现复数与矩阵分解。学完本节的 2 个小节，即可直接解锁 [第 1 章](01_problem-definition.md) 与 [第 11 章 §11.1–§11.2](11_selection-guide.md#sec-11-1)。

<a name="sec-0-1-1"></a>

#### 0.1.1 三维空间坐标、方向角与默认单位向量

阵列处理的物理起点非常朴素：同一声源发出的声波到达不同位置的麦克风，走过的路程不一样长。路程差带来传播时间差，而时间差在单频正弦波上就表现为相位差。为了用几何语言准确描述路程差，先复习三维实向量的两个基本运算。

给定两个三维实列向量 $\vec a = [a_1, a_2, a_3]^\top$ 与 $\vec b = [b_1, b_2, b_3]^\top$，其中上标 $^\top$ 表示把行与列互换的**转置**。它们的**欧氏点积（内积）**与**欧氏二范数（长度）**定义为：

$$\begin{aligned}
\vec a^\top\vec b &= a_1 b_1 + a_2 b_2 + a_3 b_3 = \|\vec a\|_2\|\vec b\|_2\cos\gamma,\\
\|\vec a\|_2 &= \sqrt{\vec a^\top\vec a} = \sqrt{a_1^2 + a_2^2 + a_3^2},
\end{aligned}$$

其中 $\gamma \in [0, \pi]$ 是两向量之间的空间夹角。当向量长度为 $1$（$\|\vec u\|_2 = 1$）时，称 $\vec u$ 为**单位方向向量**。任意位置向量 $\vec r$ 在方向 $\vec u$ 上的有向投影长度，就是点积 $\vec r^\top\vec u$。

接下来看叠加正弦声波离不开的三组实三角恒等式。从两角和差公式 $\cos(\alpha\mp\beta) = \cos\alpha\cos\beta \pm \sin\alpha\sin\beta$ 与 $\sin(\alpha\mp\beta) = \sin\alpha\cos\beta \mp \cos\alpha\sin\beta$ 出发，将 $\cos(\alpha+\beta)$ 与 $\cos(\alpha-\beta)$ 分别相加、相减，再做变量代换 $A = \alpha + \beta$、$B = \alpha - \beta$（反解得 $\alpha = \frac{A+B}{2}$、$\beta = \frac{A-B}{2}$），就得到和差化积公式。

再取 $\alpha = \beta = \delta/2$，把 $\cos\delta = \cos^2(\delta/2) - \sin^2(\delta/2)$ 结合 $\cos^2 + \sin^2 = 1$ 改写并移项，得到半角公式：

$$\begin{aligned}
\cos(\alpha \mp \beta) &= \cos\alpha\cos\beta \pm \sin\alpha\sin\beta,\\
\sin(\alpha \mp \beta) &= \sin\alpha\cos\beta \mp \cos\alpha\sin\beta,\\
\cos A + \cos B &= 2\cos\!\left(\frac{A+B}{2}\right)\cos\!\left(\frac{A-B}{2}\right),\\
\cos A - \cos B &= -2\sin\!\left(\frac{A+B}{2}\right)\sin\!\left(\frac{A-B}{2}\right),\\
1 - \cos\delta &= 2\sin^2\!\left(\frac{\delta}{2}\right),\qquad
1 + \cos\delta = 2\cos^2\!\left(\frac{\delta}{2}\right).
\end{aligned}\tag{0-1}$$

只靠实数三角式(0-1)，就能算明白最简单的双麦克风阵列如何“挑方向”。设两支麦克风收到的等幅单频声波相差相位 $\psi$，记为 $\cos(\omega t)$ 与 $\cos(\omega t - \psi)$（$\omega = 2\pi f$ 为连续角频率，单位 $\mathrm{rad/s}$）：

- **同相相加（延迟求和原型）**：令 $A = \omega t$、$B = \omega t - \psi$ 代入式(0-1)第三行，得到 $\cos(\omega t) + \cos(\omega t - \psi) = 2\cos(\psi/2)\cos(\omega t - \psi/2)$。输出振幅为 $2\lvert\cos(\psi/2)\rvert$；因为声波功率正比于振幅平方，将其平方除以单麦振幅平方 $1^2$，并代入式(0-1)半角公式 $2\cos^2(\psi/2) = 1 + \cos\psi$，即得功率与单麦之比为 $4\cos^2(\psi/2) = 2(1+\cos\psi)$。代入三个具体角度即可看清规律：正对声源 $\psi = 0$ 时功率放大 $4$ 倍；相差四分之一周期 $\psi = \pi/2$ 时功率为 $2$ 倍；反相 $\psi = \pm\pi$ 时彻底抵消为零。
- **反相相减（一阶差分原型）**：代入式(0-1)第四行，得到 $\cos(\omega t) - \cos(\omega t - \psi) = -2\sin(\psi/2)\sin(\omega t - \psi/2)$；同样将振幅 $2\lvert\sin(\psi/2)\rvert$ 平方并套用 $2\sin^2(\psi/2) = 1 - \cos\psi$，得功率比为 $4\sin^2(\psi/2) = 2(1-\cos\psi)$。此时正对方向 $\psi = 0$ 形成零陷，反相方向 $\psi = \pm\pi$ 达到峰值（见[第 3 章 §3.1](03_array-geometry.md#sec-3-1)、[第 5 章 §5.3.1](05_beamforming.md#sec-5-3-1) 与[第 15 章 §15.3](15_target-extraction-diarization.md#sec-15-3)）。

两支麦克风用实三角和差化积还算轻便，但一旦推广到 $8$ 支甚至 $64$ 支麦克风，反复套用和差化积会变得非常冗长。这正是我们在 §0.2.2 引入复数与欧拉公式的直接动因。

在平面阵与立体空间中，我们还需要把“声源在哪儿”写成单位方向向量。本书第 2～13 章默认使用右手笛卡尔系 $(x, y, z)$：一维线阵沿 $x$ 轴摆放，$+y$ 轴指向正前方（正横方向），$+z$ 轴垂直向上。记水平方位角 $\theta_{\mathrm{book}}$ 从 $+y$ 轴向 $+x$ 轴**顺时针**为正，俯仰角 $\phi_{\mathrm{el}} \in [-90^\circ, +90^\circ]$ 从水平面向上为正。先将长度 $1$ 的方向向量投影到水平面得长度 $\cos\phi_{\mathrm{el}}$，再分别投向 $x$ 轴与 $y$ 轴，得到本书默认的指源单位向量：

$$\begin{aligned}
\vec u &= \begin{bmatrix}u_x\\ u_y\\ u_z\end{bmatrix}\\
&= \begin{bmatrix}
\cos\phi_{\mathrm{el}}\sin\theta_{\mathrm{book}}\\
\cos\phi_{\mathrm{el}}\cos\theta_{\mathrm{book}}\\
\sin\phi_{\mathrm{el}}
\end{bmatrix},\\
\vec p &= r\vec u = \begin{bmatrix}x\\ y\\ z\end{bmatrix}.
\end{aligned}$$

当已知三维坐标 $\vec p = [x, y, z]^\top \neq \vec 0$ 需要反解角度时，先求距离 $r = \sqrt{x^2+y^2+z^2}$ 与俯仰角 $\phi_{\mathrm{el}} = \arcsin(z/r)$，再计算水平方位角。这里不能直接用普通单参数反正切 $\arctan(x/y)$，原因有两个：当 $y = 0$ 时会发生除零，且它只能输出 $(-\pi/2, \pi/2)$ 内的主值，无法区分第一象限 $(+1, +1)$ 与第三象限 $(-1, -1)$——两者商均为 $+1$，会丢失半个圆周。

工程上统一使用双参数四象限函数 $\operatorname{atan2}(x,y)$，它分别检验分子与分母的正负号，将整圈方向完整映射到 $(-\pi, \pi]$。

对本书默认系，由于 $x = r\cos\phi_{\mathrm{el}}\sin\theta_{\mathrm{book}}$ 充当对边、$y = r\cos\phi_{\mathrm{el}}\cos\theta_{\mathrm{book}}$ 充当邻边，反解公式为 $\theta_{\mathrm{book}} = \operatorname{atan2}(x, y)$（注意 $x$ 在前、$y$ 在后）。拿右侧 $+x$ 轴上的点 $(x, y) = (1, 0)$ 验算就能记住参数顺序：普通 $\arctan(1/0)$ 会除零无定义，而 $\operatorname{atan2}(1, 0) = +\pi/2 = +90^\circ$ 恰好指向顺时针右侧，正前方 $(0, 1)$ 则给出 $\operatorname{atan2}(0, 1) = 0^\circ$。仅当声源位于正天顶或正地底（$\lvert z\rvert = r$，水平投影为零）时，方位角无唯一定义。

![图88：三维球面坐标系与刚体姿态旋转预览](../figures/fig88_spherical_coords_so3.png)

读图 88 时，可对照左右两幅子图：

- **子图 (a) 本书平面阵球面参考系**：线阵沿 $+x$ 阵列轴排布，正横 $0^\circ$ 指向 $+y$、天顶指向 $+z$；红色箭头 $\vec u$ 指向声源，蓝色弧线标示从 $+y$ 向 $+x$ 顺时针量度的水平方位角 $\theta_{\mathrm{book}}$，绿色弧线标示离水平面向上的俯仰角 $\phi_{\mathrm{el}}$。
- **子图 (b) 刚体姿态旋转预览（阵列系 $A \to$ 世界系 $W$）**：展示虚线世界系与实线倾斜阵列系之间的偏航（Yaw）、俯仰（Pitch）与横滚（Roll）三维姿态几何（不涉及任何矩阵公式）；正交旋转矩阵、非交换性与单位四元数 SLERP 推导，将在矩阵代数铺垫完成后，由 [附录 C §18.1](18_appendix-advanced-math.md#sec-18-1) 完整展开。

跨阅球谐波束（[第 5 章 §5.8](05_beamforming.md#sec-5-8)）或空间音频 `SOFA`/AmbiX 标准（[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)）时，如需核对四套三维坐标系之间的精确换算，可随时查阅 [附录 C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1)。

<a name="sec-0-1-2"></a>

#### 0.1.2 分贝（dB）、功率比与初等期望方差

声压与数字信号的能量常常横跨好几个数量级，直接比拼小数或上百万倍的数字很不方便。工程上借助常用对数 $\log_{10}$ 构造**分贝（$\mathrm{dB}$）**标度，它满足 $\log_{10}(ab) = \log_{10}a + \log_{10}b$ 与 $\log_{10}(a^k) = k\log_{10}a$，能把乘除换算成加减。

分贝的根本定义始终绑定在**功率（或能量、方差）之比**上。只有当被比较的两个物理量在同一阻抗或同一基准下满足功率正比于幅值模平方（$P \propto \lvert A\rvert^2$）时，把平方的指数 $2$ 提到对数前面，系数 $10$ 才变成 $20$：

$$\begin{aligned}
\Delta L_{\mathrm{dB}} &= 10\log_{10}\!\left(\frac{P_2}{P_1}\right)\\
&= 10\log_{10}\!\left(\frac{\lvert A_2\rvert^2}{\lvert A_1\rvert^2}\right)\\
&= 20\log_{10}\!\left(\frac{\lvert A_2\rvert}{\lvert A_1\rvert}\right).
\end{aligned}\tag{0-2}$$

先拿一个最直观的入门例子练手：若信号波形幅值减半（$\lvert A_2/A_1\rvert = 0.5$，对应功率降至四分之一 $P_2/P_1 = 0.25$），代入式(0-2)即可验证 $20\log_{10}(0.5) = 10\log_{10}(0.25) \approx -6.02\ \mathrm{dB}$。

下表汇总阵列工程中最常用的分贝刻度：

| 分贝值 $\Delta L_{\mathrm{dB}}$ | 线性幅值比 $\lvert A_2/A_1\rvert$ | 线性功率比 $P_2/P_1$ | 典型声学与阵列工程含义 |
|---|---|---|---|
| $+6.02\ \mathrm{dB}$ | $\times 2$ | $\times 4$ | 距离减半的自由场声压增幅，或双麦同相目标功率增益 |
| $+3.01\ \mathrm{dB}$ | $\times \sqrt{2} \approx 1.414$ | $\times 2$ | 功率翻倍，或双麦对空间白噪声的理想 SNR 增益 |
| $0\ \mathrm{dB}$ | $\times 1$ | $\times 1$ | 单位无失真增益基准 |
| $-3.01\ \mathrm{dB}$ | $\times 1/\sqrt{2} \approx 0.707$ | $\times 1/2$ | **半功率点**：波束主瓣 $-3\ \mathrm{dB}$ 宽度与滤波器截止频率定义 |
| $-6.02\ \mathrm{dB}$ | $\times 1/2 = 0.500$ | $\times 1/4$ | **半幅度点**：波形幅值减半、功率降至四分之一 |
| $-20.00\ \mathrm{dB}$ | $\times 0.1$ | $\times 0.01$ | 幅度衰减十倍、功率衰减一百倍 |

**初等期望、方差、不相关求和与均方分解**

为什么把两支麦克风的信号相加时，目标声波功率放大 $4$ 倍（$+6\ \mathrm{dB}$），而彼此独立的电路白噪声功率只放大 $2$ 倍（$+3\ \mathrm{dB}$）？为了讲清这一阵列降噪的核心机理，我们先用最朴素的离散加权平均建立**数学期望**与**方差**。

若离散随机变量 $X$ 以概率 $p_r$ 取值 $x_r$（$\sum_r p_r = 1$），它的**期望（均值）**就是按概率加权的平均中心 $\mu_X = \mathbb{E}[X] = \sum_r p_r x_r$；它的**方差**衡量围绕中心起伏的平均平方幅度，$\operatorname{Var}(X) = \mathbb{E}[(X - \mu_X)^2]$。

两个变量 $X_i, X_j$ 是否“步调一致”，由**协方差** $\operatorname{Cov}(X_i, X_j) = \mathbb{E}[(X_i - \mu_i)(X_j - \mu_j)]$ 度量；若 $\operatorname{Cov}(X_i, X_j) = 0$，则称两变量**互不相关**。

先看一个随手可算的**双麦随机起伏玩具例**。设两支麦克风的电路热噪声 $X_1, X_2$ 各自独立地以等概率 $1/2$ 取 $+1$ 或 $-1$（各自均值 $0$、方差 $1$）。将两者直接相加，$Y = X_1 + X_2$ 有四种等可能组合：$(+1,+1)\mapsto +2$、$(+1,-1)\mapsto 0$、$(-1,+1)\mapsto 0$、$(-1,-1)\mapsto -2$。

因为反号组合会相互抵消，$Y^2$ 的均值只有 $\frac{4+0+0+4}{4} = 2$（方差变为 $2$ 倍）。相反，若两麦收到完全同相的目标波 $S_1 = S_2 \in \{+1, -1\}$，则 $S_1 + S_2$ 只取 $+2$ 或 $-2$，均方值为 $\frac{4+4}{2} = 4$（功率变为 $4$ 倍）。

先在 $M = 2$ 上把平方展开写清楚，看清交叉协方差项从何而来：

$$\begin{aligned}
&\operatorname{Var}(a_1 X_1 + a_2 X_2)\\
&\quad = \mathbb{E}\!\Bigl[\bigl(a_1(X_1-\mu_1) + a_2(X_2-\mu_2)\bigr)^2\Bigr]\\
&\quad = a_1^2\operatorname{Var}(X_1) + a_2^2\operatorname{Var}(X_2)\\
&\qquad + 2a_1 a_2\operatorname{Cov}(X_1, X_2).
\end{aligned}$$

现在把这个直觉推广到任意 $M$ 个实随机变量 $X_1, \ldots, X_M$ 与实常数权重 $a_1, \ldots, a_M$。将和的中心化误差 $\sum_{i=1}^M a_i(X_i - \mu_i)$ 展开平方并逐项取期望，同时把有限样本序列 $u[0], \ldots, u[N-1]$ 的总均方 $P_u = \frac{1}{N}\sum_{n=0}^{N-1} u[n]^2$ 拆成围绕样本均值 $\bar u = \frac{1}{N}\sum_{n=0}^{N-1} u[n]$ 的样本方差 $V_N = \frac{1}{N}\sum_{n=0}^{N-1}(u[n]-\bar u)^2$ 与直流功率 $\bar u^2$ 之和：

$$\begin{aligned}
\mathbb{E}\!\left[\sum_{i=1}^M a_i X_i\right] &= \sum_{i=1}^M a_i\,\mathbb{E}[X_i],\\
\operatorname{Var}\!\left(\sum_{i=1}^M a_i X_i\right)
&= \sum_{i=1}^M a_i^2\operatorname{Var}(X_i)\\
&\quad + 2\sum_{1\le i < j\le M} a_i a_j\operatorname{Cov}(X_i, X_j),\\
\operatorname{Var}\!\left(\sum_{i=1}^M a_i X_i\right)
&= \sum_{i=1}^M a_i^2\operatorname{Var}(X_i)\\
&\qquad \bigl(\operatorname{Cov}(X_i,X_j)=0,\ i\ne j\bigr),\\
P_u &= V_N + \bar u^2.
\end{aligned}\tag{0-3}$$

验证末项均方分解 $P_u = V_N + \bar u^2$：把 $V_N = \frac{1}{N}\sum_{n=0}^{N-1}(u[n]^2 - 2\bar u\,u[n] + \bar u^2)$ 按求和线性拆开，得到 $P_u - 2\bar u\cdot\bar u + \bar u^2 = P_u - \bar u^2$，移项便可写为 $P_u = V_N + \bar u^2$。

用 $4$ 点序列 $u = [3, 5, 3, 5]$ 核对：均值 $\bar u = 4$，总均方 $P_u = (9+25+9+25)/4 = 17$，去直流方差 $V_N = (1+1+1+1)/4 = 1$，恰好 $1 + 4^2 = 17$。如果在测量麦克风底噪时忘了去除直流偏置，就会把直流功率 $\bar u^2$ 误算进噪声起伏里。

把式(0-2)与式(0-3)合在一起，就能把 $M$ 元阵列的白噪声信噪比增益算得明明白白。设 $M$ 支麦克风的目标信号已精确对齐、幅值均为 $1$，等权相加后目标幅值变为 $M$ 倍、功率变为 $M^2$ 倍，目标增益为 $20\log_{10}M = 10\log_{10}(M^2)$。

同时，$M$ 路互不相关、方差同为 $\sigma^2$ 的白噪声相加时，式(0-3)中的交叉协方差项全部为零，总噪声方差按功率线性相加变为 $M\sigma^2$，噪声功率增益只有 $10\log_{10}M$。两者相减，白噪声信噪比净增益为 $10\log_{10}M$：例如 $M = 2$ 为 $+3.01\ \mathrm{dB}$，$M = 4$ 为 $+6.02\ \mathrm{dB}$（见练习 `E00-03`），$M = 8$ 为 $+9.03\ \mathrm{dB}$。

![图129 分贝功率/幅度双刻度尺与不相关噪声平方和收敛](../figures/fig129_db_scale_noise_averaging.png)

读图 129 时，可对照左右两幅子图把分贝标度与多麦平均增益连成一体：

- **左图（分贝功率/幅度双刻度尺）**：同一分贝刻度同时标出功率比（$10\log_{10}$）与幅值比（$20\log_{10}$），可一眼核对 $-3.01\ \mathrm{dB}$ 对应半功率、$-6.02\ \mathrm{dB}$ 对应半幅度，以及 $+6.02\ \mathrm{dB}$ 对应两倍幅值与四倍功率。
- **右图（不相关噪声叠加收敛曲线）**：横轴为麦克风数 $M$、纵轴为相对单麦的分贝增益。同相目标功率按 $20\log_{10}M$ 爬升，不相关白噪声仅按 $10\log_{10}M$ 增长，两条曲线之间的竖直落差正是净白噪声信噪比增益 $10\log_{10}M$，直观印证“阵元每翻倍、理想白噪声信噪比多赚 $+3.01\ \mathrm{dB}$”。

**多帧分贝统计顺序陷阱（均值不等式证明）**

评测多段语音的信噪比或回声抑制比（ERLE，见[第 6 章 §6.9](06_aec.md#sec-6-9)）时，“先逐帧取分贝再平均”和“先汇总能量求平均再取分贝”给出的数值并不一样。先看分母能量相等的情况，此时合并能量得到的比值等于各帧功率比的算术平均。

对任意两个正功率比 $r_1, r_2 > 0$，由完全平方非负得到算术—几何均值不等式（AM–GM）：

$$\begin{aligned}
\bigl(\sqrt{r_1} - \sqrt{r_2}\bigr)^2 \ge 0
&\;\Longleftrightarrow\; r_1 - 2\sqrt{r_1 r_2} + r_2 \ge 0\\
&\;\Longleftrightarrow\; \sqrt{r_1 r_2} \le \frac{r_1 + r_2}{2}.
\end{aligned}$$

因为 $\log_{10}$ 严格递增，对不等式两边同时取 $10\log_{10}$，左端恰好化为两帧分贝的算术平均：

$$\begin{aligned}
\frac{1}{2}\bigl(10\log_{10}r_1 + 10\log_{10}r_2\bigr)
&= 10\log_{10}\!\bigl(\sqrt{r_1 r_2}\bigr)\\
&\le 10\log_{10}\!\left(\frac{r_1 + r_2}{2}\right),
\end{aligned}$$

当且仅当 $r_1 = r_2$ 时取等号（多于两帧的一般情形由 [附录 C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2) 的詹森不等式保证）。例如两帧分母能量相同、功率比分别为 $4$（$+6.02\ \mathrm{dB}$）与 $16$（$+12.04\ \mathrm{dB}$）：逐帧分贝均值对应几何均值 $\sqrt{64} = 8$，为 $+9.03\ \mathrm{dB}$；而汇总功率比均值 $(4+16)/2 = 10$ 对应 $+10.00\ \mathrm{dB}$。练习 E00-03 用相等的分母能量和功率比 $1$、$99$ 复算这一情形。

若第 $i$ 帧分母能量为 $D_i>0$，功率比为 $r_i$，合并能量后的比值为 $\sum_i D_i r_i/\sum_i D_i$。例如上述两帧（功率比 $4$ 与 $16$）的分母能量分别为 $D_1 = 100$、$D_2 = 1$，则两帧分子能量分别为 $100\times 4 = 400$ 与 $1\times 16 = 16$，总分子为 $400 + 16 = 416$、总分母为 $100 + 1 = 101$，合并结果为 $10\log_{10}(416/101)\approx 6.15\ \mathrm{dB}$，低于逐帧分贝的等权均值 $9.03\ \mathrm{dB}$。要用均值不等式确定先后顺序，必须为两种平均使用同一组权重。

**定点均匀量化噪声与 $\mathrm{SQNR} = 6.02B + 1.76\ \mathrm{dB}$**（[第 10 章 §10.4](10_engineering-practice.md#sec-10-4)）

用 $B\ \mathrm{bit}$ 有符号均匀量化器覆盖满量程 $[-A, +A]$，共有 $2^B$ 个量化级，相邻台阶间隔为 $\Delta = \frac{2A}{2^B}$。当信号幅度远大于 $\Delta$ 且变化充分时，舍入误差 $e$ 近似均匀地落满单个量化区间 $[-\Delta/2, +\Delta/2]$。直接对区间做确定性均方积分，算出量化噪声平均功率：

$$\begin{aligned}
\sigma_e^2 &= \frac{1}{\Delta}\int_{-\Delta/2}^{\Delta/2} e^2\,\mathrm{d}e
= \frac{1}{\Delta}\left[\frac{e^3}{3}\right]_{-\Delta/2}^{\Delta/2}\\
&= \frac{1}{\Delta}\left(\frac{\Delta^3}{24} + \frac{\Delta^3}{24}\right)
= \frac{\Delta^2}{12}.
\end{aligned}$$

满幅正弦波 $A\cos(\omega t)$ 在一个周期 $T_0 = 2\pi/\omega$ 内的平均功率，可由式(0-1)半角降幂公式 $\cos^2(\omega t) = \frac{1+\cos(2\omega t)}{2}$ 算得 $P_s = \frac{A^2}{T_0}\int_0^{T_0} \frac{1+\cos(2\omega t)}{2}\,\mathrm{d}t = \frac{A^2}{2}$（余弦项积分为零）。代入 $\Delta = 2A/2^B$ 求比值并取 $10\log_{10}$，得到经典量化信噪比公式：

$$\begin{aligned}
\mathrm{SQNR}_{\mathrm{dB}} &= 10\log_{10}\!\left(\frac{A^2 / 2}{\Delta^2 / 12}\right)\\
&= 10\log_{10}\!\left(\frac{6A^2}{4A^2\cdot 2^{-2B}}\right)\\
&= 10\log_{10}\!\left(\frac{3}{2}\cdot 2^{2B}\right)
= 20B\log_{10}2 + 10\log_{10}(1.5)\\
&\approx 6.02B + 1.76\ \mathrm{dB}.
\end{aligned}\tag{0-4}$$

每增加 $1\ \mathrm{bit}$ 字长约增加 $6.02\ \mathrm{dB}$ 动态范围（$16\ \mathrm{bit}$ 满幅正弦约 $98.1\ \mathrm{dB}$）。正弦波的峰值 $A$ 与均方根 $A/\sqrt{2}$ 之比称为**波峰因数（crest factor）**，恰好等于 $\sqrt{2}$（约 $3.01\ \mathrm{dB}$）；而自然人声平缓段电平较低、爆破音瞬间尖峰很高，波峰因数通常达到 $13$～$15\ \mathrm{dB}$，比正弦波高出约 $10$～$12\ \mathrm{dB}$。若直接按正弦波满幅计算，人声尖峰会被削平失真，工程设计应按实际 RMS 电平预留 $10$～$15\ \mathrm{dB}$ 防削波余量。

> **关卡 1A 驿站打卡**：读到这里，你已经拿齐学习 [第 1 章（问题定义与双耳线索）](01_problem-definition.md) 和 [第 11 章 §11.1–§11.2](11_selection-guide.md#sec-11-1) 所需的全部数学工具。建议先去第 1 章建立客厅声学与双耳直觉，准备进入第 2～3 章时再回到下方 [§0.2 关卡 1B](#sec-0-2)。

---

<a name="sec-0-2"></a>

### 0.2 关卡 1B：球面近似、复相量与时频入门（解锁第 2～3 章）

> **【关卡 1B 驿站导览】** 本驿站打通近远场波前曲率、复相量旋转、DFT/STFT 窗函数与厄米协方差矩阵。学完这 5 个小节，即可直接解锁 [第 2 章（声学信号模型）](02_basics-signal-model.md) 与 [第 3 章（阵列几何主线）](03_array-geometry.md)。

<a name="sec-0-2-1"></a>

#### 0.2.1 球面夹角与菲涅耳远近场近似

先计算三维空间中任意两个方向 $(\theta_1, \phi_{\mathrm{el},1})$ 与 $(\theta_2, \phi_{\mathrm{el},2})$ 之间的空间张角 $\gamma \in [0, \pi]$。把 §0.1.1 给出的两个本书默认单位方向向量 $\vec u_1, \vec u_2$ 按分量逐项做欧氏点积，把前两项的公因子 $\cos\phi_{\mathrm{el},1}\cos\phi_{\mathrm{el},2}$ 提出来，再套用式(0-1)第一行 $\sin\theta_1\sin\theta_2 + \cos\theta_1\cos\theta_2 = \cos(\theta_1 - \theta_2)$，便推导出**球面余弦定理**：

$$\begin{aligned}
\cos\gamma &= \vec u_1^\top\vec u_2\\
&= (\cos\phi_{\mathrm{el},1}\sin\theta_1)(\cos\phi_{\mathrm{el},2}\sin\theta_2)\\
&\quad + (\cos\phi_{\mathrm{el},1}\cos\theta_1)(\cos\phi_{\mathrm{el},2}\cos\theta_2)\\
&\quad + \sin\phi_{\mathrm{el},1}\sin\phi_{\mathrm{el},2}\\
&= \cos\phi_{\mathrm{el},1}\cos\phi_{\mathrm{el},2}\bigl(\sin\theta_1\sin\theta_2 + \cos\theta_1\cos\theta_2\bigr)\\
&\quad + \sin\phi_{\mathrm{el},1}\sin\phi_{\mathrm{el},2}\\
&= \sin\phi_{\mathrm{el},1}\sin\phi_{\mathrm{el},2}
+ \cos\phi_{\mathrm{el},1}\cos\phi_{\mathrm{el},2}\cos(\theta_1 - \theta_2).
\end{aligned}\tag{0-5}$$

检验两个边界极限：当两方向均位于水平面（$\phi_{\mathrm{el},1} = \phi_{\mathrm{el},2} = 0^\circ$）时，式(0-5)退化为 $\cos\gamma = \cos(\theta_1 - \theta_2)$，即水平夹角本身；当两方向重合时，$\cos\gamma = \sin^2\phi_{\mathrm{el}} + \cos^2\phi_{\mathrm{el}} = 1$，张角 $\gamma = 0$。

接下来回答一个阵列物理中的关键问题：声源离阵列多远时，才能把球面波近似成平面波？

**先看一维直角三角形过渡**：假设声源在正前方距离 $r$ 处，一支偏离阵列中心水平距离 $x$ 的麦克风与阵列中心、声源正好构成直角三角形，斜边长 $r_x = \sqrt{r^2 + x^2} = r\sqrt{1 + (x/r)^2}$。当 $x \ll r$ 时，用本科一阶近似 $\sqrt{1+\varepsilon} \approx 1 + \frac{1}{2}\varepsilon$ 展开：

$$\Delta r = \sqrt{r^2 + x^2} - r = r\left(\sqrt{1 + \frac{x^2}{r^2}} - 1\right) \approx \frac{x^2}{2r}.$$

不需要任何三维向量记号就能看见物理实质：斜边多走的路程正比于偏距平方 $x^2$、反比于距离 $2r$，这就是球面波的弯曲弧高。现在把这一直觉推广到三维任意方向。设坐标原点位于阵列中心 $\vec 0$，声源位于 $\vec p = r\vec u$（$r = \|\vec p\|_2 > 0$），第 $m$ 支麦克风位于 $\vec r_m$（离原点径向偏距 $\rho_m = \|\vec r_m\|_2$）。将向量差 $\vec p - \vec r_m$ 的欧氏范数平方完整展开，得到精确传播距离 $r_m$：

$$\begin{aligned}
r_m &= \|\,r\vec u - \vec r_m\,\|_2
= \sqrt{(r\vec u - \vec r_m)^\top(r\vec u - \vec r_m)}\\
&= \sqrt{r^2\,\vec u^\top\vec u - 2r\,\vec r_m^\top\vec u + \vec r_m^\top\vec r_m}\\
&= r\sqrt{1 - \frac{2\,\vec r_m^\top\vec u}{r} + \frac{\rho_m^2}{r^2}}.
\end{aligned}\tag{0-6}$$

当声源远大于阵列尺寸（$\rho_m / r \ll 1$）时，令无量纲小量 $\xi = -\frac{2\,\vec r_m^\top\vec u}{r} + \frac{\rho_m^2}{r^2}$。对函数 $f(\xi) = \sqrt{1 + \xi} = (1+\xi)^{1/2}$ 在 $\xi = 0$ 处做二阶泰勒展开 $f(\xi) = f(0) + f'(0)\xi + \frac{1}{2!}f''(0)\xi^2 + O(\xi^3)$。依次计算各阶导数：

- 零阶值：$f(0) = 1$；
- 一阶导数：$f'(\xi) = \frac{1}{2}(1+\xi)^{-1/2}$，代入 $\xi = 0$ 得 $f'(0) = \frac{1}{2}$；
- 二阶导数：$f''(\xi) = -\frac{1}{4}(1+\xi)^{-3/2}$，代入 $\xi = 0$ 得 $f''(0) = -\frac{1}{4}$，故 $\frac{1}{2!}f''(0) = -\frac{1}{8}$。

因此 $\sqrt{1+\xi} = 1 + \frac{1}{2}\xi - \frac{1}{8}\xi^2 + O(\xi^3)$。把 $\xi^2$ 逐项展开，同时因 $\lvert\vec r_m^\top\vec u\rvert \le \rho_m$ 将三次及以上高阶项并入余项：

$$\begin{aligned}
\xi^2 &= \left(-\frac{2\,\vec r_m^\top\vec u}{r} + \frac{\rho_m^2}{r^2}\right)^2\\
&= \frac{4(\vec r_m^\top\vec u)^2}{r^2}
- \frac{4(\vec r_m^\top\vec u)\rho_m^2}{r^3}
+ \frac{\rho_m^4}{r^4}\\
&= \frac{4(\vec r_m^\top\vec u)^2}{r^2} + O\!\left(\frac{\rho_m^3}{r^3}\right).
\end{aligned}$$

将 $\xi$ 与 $\xi^2$ 代入相对原点的程差 $\Delta r_m = r_m - r = r\bigl(\frac{1}{2}\xi - \frac{1}{8}\xi^2 + O(\xi^3)\bigr)$。把括号外面的 $r$ 乘进每一项，括号内的 $O(\rho_m^3/r^3)$ 变为 $O(\rho_m^3/r^2)$，整理后得到**二阶菲涅耳（Fresnel）程差展开式**：

$$\begin{aligned}
\Delta r_m &= r_m - r
= r\Biggl[\frac{1}{2}\left(-\frac{2\,\vec r_m^\top\vec u}{r} + \frac{\rho_m^2}{r^2}\right)\\
&\quad - \frac{1}{8}\cdot\frac{4(\vec r_m^\top\vec u)^2}{r^2} + O\!\left(\frac{\rho_m^3}{r^3}\right)\Biggr]\\
&= \underbrace{-\vec r_m^\top\vec u}_{\Delta r_{m,1}}\\
&\quad + \underbrace{\frac{\|\vec r_m\|_2^2 - (\vec r_m^\top\vec u)^2}{2r}}_{\Delta r_{m,2}}\\
&\quad + O\!\left(\frac{\rho_m^3}{r^2}\right).
\end{aligned}\tag{0-7}$$

检查量纲与几何含义：第一项 $-\vec r_m^\top\vec u$ 单位为米，与声源距离 $r$ 无关，对应平行入射的平面波；第二项分子是阵元偏距垂直于入射方向的分量平方，除以 $2r$ 后单位仍为米，当 $r \to \infty$ 时趋于零。

以沿 $x$ 轴摆放的一维线阵为例，$\vec r_m = [x_m, 0, 0]^\top$，水平面声源（$\phi_{\mathrm{el}} = 0^\circ$）有 $\vec r_m^\top\vec u = x_m\sin\theta$，故二阶曲率项化为 $\frac{x_m^2(1 - \sin^2\theta)}{2r} = \frac{x_m^2\cos^2\theta}{2r}$。设阵列总孔径为 $D$，边缘阵元位于 $\lvert x_m\rvert \le D/2$，正横方向（$\cos\theta = 1$）曲率程差达到最大 $\Delta r_{\mathrm{curv},\max} = \frac{(D/2)^2}{2r} = \frac{D^2}{8r}$。

单频声波每传播一个波长 $\lambda = c/f$，相位变化 $2\pi\ \mathrm{rad}$。工程上以边缘曲率相位误差不超过 $\pi/8\ \mathrm{rad}$（$22.5^\circ$）作为远场边界：

$$\frac{2\pi}{\lambda}\cdot\frac{D^2}{8r} \le \frac{\pi}{8}
\quad\Longleftrightarrow\quad
r \ge r_{\mathrm{F}} \triangleq \frac{2D^2}{\lambda}.$$

这正是[第 2 章 §2.2](02_basics-signal-model.md#sec-2-2)的**夫琅禾费（Fraunhofer）远场距离**。在这个边界 $r = r_{\mathrm{F}}$ 上，若仍按远场平面波直接把长度为 $D$ 的均匀连续孔径在正横方向同相叠加，会损失多少幅度？用纯实数三角函数就能直接算出来。

沿孔径 $x \in [-D/2, D/2]$，将 $r_{\mathrm{F}} = 2D^2/\lambda$ 代入各点相对中心的曲率滞后相位并约去波长 $\lambda$：

$$\Delta\phi(x) = \frac{2\pi}{\lambda}\cdot\frac{x^2}{2r_{\mathrm{F}}} = \frac{2\pi}{\lambda}\cdot\frac{x^2}{2(2D^2/\lambda)} = \frac{\pi}{2}\left(\frac{x}{D}\right)^2,$$

在孔径两端 $x = \pm D/2$ 处恰为 $\frac{\pi}{2}\cdot\frac{1}{4} = \frac{\pi}{8}$。按式(0-1)第一行，把各点余弦波 $\cos\bigl(\omega t - \Delta\phi(x)\bigr)$ 拆成 $\cos\bigl(\Delta\phi(x)\bigr)\cos(\omega t) + \sin\bigl(\Delta\phi(x)\bigr)\sin(\omega t)$。

接下来沿孔径求均匀平均 $\frac{1}{D}\int_{-D/2}^{D/2}(\cdot)\,\mathrm{d}x$：作换元 $u = x/D$，则 $x = D u$、$\mathrm{d}x = D\,\mathrm{d}u$，积分上下限化为 $[-1/2, 1/2]$，因子 $D$ 与前端 $\frac{1}{D}$ 精确约去。于是合成波变为 $C\cos(\omega t) + S\sin(\omega t)$，其中 $C = \int_{-1/2}^{1/2}\cos(\frac{\pi}{2}u^2)\,\mathrm{d}u \approx 0.9847$、$S = \int_{-1/2}^{1/2}\sin(\frac{\pi}{2}u^2)\,\mathrm{d}u \approx 0.1295$。

再用高中辅助角公式求合成波振幅：提出公因子 $G_{\mathrm{F}} = \sqrt{C^2 + S^2}$，记 $\cos\psi_0 = C/G_{\mathrm{F}}$、$\sin\psi_0 = S/G_{\mathrm{F}}$（满足 $\cos^2\psi_0 + \sin^2\psi_0 = 1$），逆用式(0-1)第一行即得：

$$\begin{aligned}
C\cos(\omega t) + S\sin(\omega t)
&= G_{\mathrm{F}}\bigl(\cos\psi_0\cos(\omega t) + \sin\psi_0\sin(\omega t)\bigr)\\
&= G_{\mathrm{F}}\cos(\omega t - \psi_0).
\end{aligned}$$

因此相对理想平面波的归一化幅度比精确等于：

$$\begin{aligned}
G_{\mathrm{F}}^2 &= \left(\int_{-1/2}^{1/2}\cos\!\left(\frac{\pi}{2}u^2\right)\mathrm{d}u\right)^2\\
&\quad + \left(\int_{-1/2}^{1/2}\sin\!\left(\frac{\pi}{2}u^2\right)\mathrm{d}u\right)^2,\\
G_{\mathrm{F}} &= \sqrt{C^2 + S^2} \approx 0.9932.
\end{aligned}$$

按 §0.1.2 式(0-2)换算为分贝，$20\log_{10}(0.9932) \approx -0.06\ \mathrm{dB}$，可见夫琅禾费边界处均匀连续孔径的幅度衰减仅约 $0.7\%$；大阵元密集线阵（$M \ge 8$）损耗低于 $0.1\ \mathrm{dB}$，而仅含 $3$～$4$ 支阵元的稀疏小线阵损耗约 $0.13$～$0.15\ \mathrm{dB}$。

**锚点手算 0-1（默认单位向量、球面夹角与近场菲涅耳程差复算；`E00-01` 采用独立新参数）。**

- **（1）默认单位向量与球面夹角**：取本书默认系方向 $\theta_{\mathrm{book}} = 60^\circ$、$\phi_{\mathrm{el}} = 30^\circ$、距离 $r = 2.0\ \mathrm{m}$。代入 $\sin 30^\circ = \cos 60^\circ = 1/2$ 与 $\cos 30^\circ = \sin 60^\circ = \sqrt{3}/2$，按 §0.1.1 的本书默认单位方向向量公式算出：

    $$\begin{aligned}
    \vec u &= \begin{bmatrix}\frac{\sqrt{3}}{2}\cdot\frac{\sqrt{3}}{2}\\ \frac{\sqrt{3}}{2}\cdot\frac{1}{2}\\ \frac{1}{2}\end{bmatrix}\\
    &= \begin{bmatrix}0.750000\\ 0.433013\\ 0.500000\end{bmatrix},\\
    \vec p &= 2\vec u = \begin{bmatrix}1.500000\\ 0.866025\\ 1.000000\end{bmatrix}\ \mathrm{m}.
    \end{aligned}$$

    再取第二方向 $(\theta_2, \phi_{\mathrm{el},2}) = (0^\circ, 30^\circ)$，代入式(0-5)球面余弦定理得 $\cos\gamma = \sin^2 30^\circ + \cos^2 30^\circ\cos 60^\circ = \frac{1}{4} + \frac{3}{4}\cdot\frac{1}{2} = \frac{5}{8} = 0.625$，故空间张角 $\gamma = \arccos(0.625) \approx 51.32^\circ$。

- **（2）近场菲涅耳程差复算**：设声速 $c = 343\ \mathrm{m/s}$、频率 $f = 1715\ \mathrm{Hz}$（波长 $\lambda = 0.20\ \mathrm{m}$）、线阵孔径 $D = 0.40\ \mathrm{m}$，夫琅禾费远场边界为 $r_{\mathrm{F}} = 2(0.40)^2 / 0.20 = 1.60\ \mathrm{m}$。考察位于近场正横方向 $r = 1.00\ \mathrm{m} < r_{\mathrm{F}}$、$\theta = 0^\circ$ 的声源到右侧边缘阵元 $x_m = +0.20\ \mathrm{m}$ 的程差：

    - 精确距离（式(0-6)）：$r_m = \sqrt{1.00^2 + 0.20^2} = \sqrt{1.04} \approx 1.019804\ \mathrm{m}$，精确程差 $\Delta r_{\mathrm{exact}} = +19.804\ \mathrm{mm}$。
    - 一阶平面波近似：$\Delta r_1 = -0.20\sin 0^\circ = 0\ \mathrm{mm}$，程差误差达 $19.804\ \mathrm{mm}$，折合相位误差 $360^\circ\times 19.804/200 \approx 35.65^\circ$，已超出 $22.5^\circ$ 容限。
    - 二阶菲涅耳近似（式(0-7)）：$\Delta r_2 = 0 + \frac{0.20^2\times 1^2}{2\times 1.00} = +20.000\ \mathrm{mm}$，残余程差误差降到 $0.196\ \mathrm{mm}$，相位误差仅 $0.35^\circ$，精度提高逾百倍。

这个例子说明：在近场区，一阶平面波模型会漏掉关键的球面曲率相位（这正是第 15 章近场距离气泡区分远近说话人的物理特征），而二阶菲涅耳近似在 $r \approx 0.6\,r_{\mathrm{F}}$ 处仍能把相位误差压在 $1^\circ$ 以内。但当声源紧贴阵列、$\lvert x_m\rvert/r$ 趋近 $1$ 时，泰勒高阶余项不再微小，此时应直接按式(0-6)精确开方计算。

<a name="sec-0-2-2"></a>

#### 0.2.2 复数、欧拉公式与旋转相量

在 §0.1.1 我们看到，只用实三角函数叠加多支麦克风的相位差会迅速变得繁琐。引入虚数单位 $\mathrm{j} = \sqrt{-1}$（满足 $\mathrm{j}^2 = -1$）后，任意**复数**写作 $z = a + \mathrm{j}b \in \mathbb{C}$，其中实部 $a = \operatorname{Re}\{z\}$、虚部 $b = \operatorname{Im}\{z\}$，几何上对应二维复平面上的点 $(a, b)$。

初学者掌握下面四条基本规则，就能顺畅读通全书复数代数：

1. **加减、乘法与“乘以 $\mathrm{j}$ = 逆时针旋转 $90^\circ$”**：像普通多项式一样展开并代入 $\mathrm{j}^2 = -1$，得 $(a+\mathrm{j}b)(c+\mathrm{j}d) = (ac - bd) + \mathrm{j}(ad + bc)$。特别地，乘以 $\mathrm{j}$ 会把向量 $(a, b)$ 变为 $\mathrm{j}(a+\mathrm{j}b) = -b + \mathrm{j}a$（即 $1 \to \mathrm{j} \to -1 \to -\mathrm{j} \to 1$），几何上就是保持长度不变、**逆时针旋转 $90^\circ$**。
2. **复共轭（conjugate）**：把虚部取反 $z^* = a - \mathrm{j}b$。几何上，复共轭就是把点 $(a, b)$ 沿水平实轴翻折到镜像点 $(a, -b)$，即把辐角 $\phi$ 变为 $-\phi$；它满足 $(z_1 + z_2)^* = z_1^* + z_2^*$ 与 $(z_1 z_2)^* = z_1^* z_2^*$。
3. **模长与模平方**：点 $(a, b)$ 到原点的距离为 $\lvert z\rvert = \sqrt{a^2 + b^2}$。把复数与其共轭相乘得 $z z^* = (a+\mathrm{j}b)(a-\mathrm{j}b) = a^2 + b^2 = \lvert z\rvert^2 \ge 0$，结果总是非负实数。因此复数除法只需分子分母同乘分母共轭，把分母实数化：$\frac{z_1}{z_2} = \frac{z_1 z_2^*}{\lvert z_2\rvert^2}$。
4. **欧拉公式与极坐标乘除**：回忆高数麦克劳林级数 $e^x = 1 + x + \frac{x^2}{2!} + \frac{x^3}{3!} + \cdots$。形式代入 $x = \mathrm{j}\phi$ 并利用 $\mathrm{j}^2 = -1, \mathrm{j}^3 = -\mathrm{j}, \mathrm{j}^4 = 1$，将偶数次幂与奇数次幂分组：

$$\begin{aligned}
e^{\mathrm{j}\phi}
&= 1 + \mathrm{j}\phi - \frac{\phi^2}{2!} - \mathrm{j}\frac{\phi^3}{3!} + \frac{\phi^4}{4!} + \cdots\\
&= \left(1 - \frac{\phi^2}{2!} + \frac{\phi^4}{4!} - \cdots\right)\\
&\quad + \mathrm{j}\left(\phi - \frac{\phi^3}{3!} + \frac{\phi^5}{5!} - \cdots\right)
= \cos\phi + \mathrm{j}\sin\phi.
\end{aligned}$$

也可以用微分方程复核：令 $g(\phi) = \cos\phi + \mathrm{j}\sin\phi$，求导得 $g'(\phi) = -\sin\phi + \mathrm{j}\cos\phi = \mathrm{j}g(\phi)$ 且 $g(0) = 1$，与 $e^{\mathrm{j}\phi}$ 完全一致。由此得到**欧拉公式**及极坐标乘除律：

$$\begin{aligned}
e^{\mathrm{j}\phi} &= \cos\phi + \mathrm{j}\sin\phi,\\
\cos\phi &= \frac{e^{\mathrm{j}\phi} + e^{-\mathrm{j}\phi}}{2},\qquad
\sin\phi = \frac{e^{\mathrm{j}\phi} - e^{-\mathrm{j}\phi}}{2\mathrm{j}},\\
z_1 z_2 &= (\lvert z_1\rvert e^{\mathrm{j}\phi_1})(\lvert z_2\rvert e^{\mathrm{j}\phi_2})\\
&= \lvert z_1\rvert\lvert z_2\rvert\,e^{\mathrm{j}(\phi_1+\phi_2)},\\
\frac{z_1}{z_2} &= \frac{\lvert z_1\rvert}{\lvert z_2\rvert}\,e^{\mathrm{j}(\phi_1-\phi_2)}.
\end{aligned}\tag{0-8}$$

**实正弦波与复相量桥（从旋转箭头读出余弦波形）**

声压在空气中是纯实数，为什么声学计算却普遍改用复数？因为任意同频实正弦波都能写成复平面上一根匀速逆时针旋转箭头在水平实轴上的投影：

$$\begin{aligned}
A\cos(\omega t + \phi)
&= \operatorname{Re}\!\bigl\{A e^{\mathrm{j}(\omega t + \phi)}\bigr\}\\
&= \operatorname{Re}\!\Bigl\{\underbrace{\bigl(A e^{\mathrm{j}\phi}\bigr)}_{Z}\,e^{\mathrm{j}\omega t}\Bigr\}.
\end{aligned}$$

这里 $Z = A e^{\mathrm{j}\phi}$ 称为**复相量（phasor）**，它把与时间无关的振幅 $A$ 和初相 $\phi$ 打包成一个静止复数；所有同频声波共享同一旋转因子 $e^{\mathrm{j}\omega t}$，因此叠加多路同频实声波只需先把对应复相量首尾相接相加，最后再取实部投影即可。

看一个极小手算例：叠加 $\cos(\omega t) + \cos(\omega t - \pi/2)$。两路复相量分别为 $Z_1 = 1$ 与 $Z_2 = e^{-\mathrm{j}\pi/2} = -\mathrm{j}$，直接相加得合相量 $Z = 1 - \mathrm{j}$，其模长为 $\sqrt{1^2+(-1)^2} = \sqrt{2}$、辐角为 $-\pi/4$，故合波形为 $\sqrt{2}\cos(\omega t - \pi/4)$，全程无需翻查三角公式。

![图116 复平面欧拉旋转、共轭镜像与相量投影叠加](../figures/fig116_euler_rotating_phasor.png)

读图 116 时，可将左右两幅子图连起来看：

- **子图 (a) 复平面欧拉公式与基本运算**：单位圆上的点 $e^{\mathrm{j}\phi}$ 由水平实部 $\cos\phi$ 与竖直虚部 $\sin\phi$ 构成；共轭 $z^*$ 将箭头沿实轴翻折到镜像位置，乘以 $\mathrm{j}$ 则将其逆时针旋转 $90^\circ$。
- **子图 (b) 旋转相量投影与首尾合成**：箭头 $Z e^{\mathrm{j}\omega t}$ 逆时针匀速旋转时，其在实轴上的投影实时描出余弦波 $A\cos(\omega t+\phi)$；两路同频波相加等价于把两根相量箭头首尾相接直接求合向量。

现在解决 §0.1.1 留下的多阵元叠加问题，推导全书第 2、3、5 章反复出现的 **$M$ 元均匀线阵方向图因子（Dirichlet 核）**。先推导有限等比数列求和：对公比 $q \neq 1$，记 $S = \sum_{m=0}^{M-1} q^m = 1 + q + \cdots + q^{M-1}$，两边同乘 $q$ 得 $qS = q + q^2 + \cdots + q^M$，两式相减消去全部中间项，得 $(1-q)S = 1 - q^M$，从而 $S = \frac{1-q^M}{1-q}$。

对任意实相位增量 $u \in \mathbb{R}$（$u \neq 2k\pi$），令 $q = e^{-\mathrm{j}u}$。把分子 $1 - e^{-\mathrm{j}Mu}$ 提取一半相移因子 $e^{-\mathrm{j}Mu/2}$、分母 $1 - e^{-\mathrm{j}u}$ 提取一半相移因子 $e^{-\mathrm{j}u/2}$（两者之比为 $e^{-\mathrm{j}(M-1)u/2}$），再利用式(0-8)中的 $e^{\mathrm{j}\theta} - e^{-\mathrm{j}\theta} = 2\mathrm{j}\sin\theta$ 消去公因子 $2\mathrm{j}$：

$$\begin{aligned}
A_M(u) &= \sum_{m=0}^{M-1} e^{-\mathrm{j}m u}
= \frac{1 - e^{-\mathrm{j}M u}}{1 - e^{-\mathrm{j}u}}\\
&= e^{-\mathrm{j}\frac{M-1}{2}u}\frac{e^{\mathrm{j}Mu/2} - e^{-\mathrm{j}Mu/2}}{e^{\mathrm{j}u/2} - e^{-\mathrm{j}u/2}}\\
&= e^{-\mathrm{j}\frac{M-1}{2}u}\,\frac{2\mathrm{j}\sin(M u/2)}{2\mathrm{j}\sin(u/2)}\\
&= e^{-\mathrm{j}\frac{M-1}{2}u}\,\frac{\sin(M u/2)}{\sin(u/2)}\qquad(u \neq 2k\pi).
\end{aligned}\tag{0-9}$$

做一次 $M = 2$ 的极限自检：代入式(0-9)得 $A_2(u) = e^{-\mathrm{j}u/2}\frac{\sin u}{\sin(u/2)} = 2\cos(u/2)e^{-\mathrm{j}u/2}$，模长恰为 $2\lvert\cos(u/2)\rvert$，与 §0.1.1 用实三角和差化积推出的双麦结果完全吻合。

全书统一将等权延迟求和指向 $\theta_0$ 时、相邻两麦补偿后的残余空间相位差记为 $\psi = \kappa d(\sin\theta - \sin\theta_0) = \frac{2\pi d}{\lambda}(\sin\theta - \sin\theta_0)$，其中波数 $\kappa = 2\pi f/c = 2\pi/\lambda$（与[第 2 章 §2.6.1](02_basics-signal-model.md#sec-2-6-1)、[第 5 章式(5-5)](05_beamforming.md#sec-5-2)及[附录 A §16.1](16_appendix-symbols-math.md#sec-16-1)一致）。把 $u = -\psi$ 代入式(0-9)，指数负号抵消，得到归一化均匀线阵复方向图：

$$\begin{aligned}
\frac{1}{M}A_M(-\psi) &= \frac{1}{M}\sum_{m=0}^{M-1} e^{+\mathrm{j}m\psi}\\
&= e^{+\mathrm{j}\frac{M-1}{2}\psi}\frac{\sin(M\psi/2)}{M\sin(\psi/2)}.
\end{aligned}$$

从式(0-9)可以直接读出阵列的三条基本物理规律：

- **主瓣峰值**：当 $\psi = 0$（声源正对指向角）时，每项均为 $1$，未归一和达到最大值 $M$，归一化幅值为 $1$。
- **主瓣宽度与分辨率**：当 $M\psi/2 = \pm\pi$ 即 $\psi = \pm 2\pi/M$ 时，分子首次归零而分母非零，到达第一零点。取正横指向 $\theta_0 = 0^\circ$，将 $\psi = \frac{2\pi d}{\lambda}\sin\theta$ 代入 $\psi = \pm\frac{2\pi}{M}$ 并消去 $2\pi$，得 $\sin\theta_{\mathrm{null}} = \pm\frac{\lambda}{Md}$；当小角近似 $\sin\theta_{\mathrm{null}} \approx \theta_{\mathrm{null}}$ 成立时，正横角分辨尺度为 $\theta_{\mathrm{null}} \approx \frac{\lambda}{Md} \approx \frac{\lambda}{D}$（其中孔径 $D = (M-1)d$），阵列孔径越大主瓣越窄。
- **空间栅瓣与半波长准则**：当 $\lvert\psi\rvert = 2\pi$ 时，分子分母再次同时归零，极限幅值重新回升到主瓣等高，这就是**空间栅瓣（grating lobe）**。由于 $\lvert\sin\theta - \sin\theta_0\rvert \le 2$（在相反端射 $\pm 90^\circ$ 处取等号），若要在所有扫描与入射方向上都不出现栅瓣，需满足 $\frac{2\pi d}{\lambda}\cdot 2 < 2\pi$，解得经典的半波长准则 **$d < \lambda/2$**。在边界 $d = \lambda/2$ 且指向 $+90^\circ$ 时，$-90^\circ$ 处刚好触及栅瓣，详见[第 2 章 §2.6](02_basics-signal-model.md#sec-2-6) 与[第 3 章 §3.2](03_array-geometry.md#sec-3-2)。
- **用 $d = 4\ \mathrm{cm}$ 麦距算清高频上限**：智能音箱与桌面会议条常见相邻麦距 $d = 4\ \mathrm{cm}$。取室温声速 $c = 343\ \mathrm{m/s}$，令 $\lambda/2 = d$ 解得无栅瓣上限频率 $f_{\max} = \frac{c}{2d} = \frac{343}{0.08} \approx 4288\ \mathrm{Hz}$。它恰好覆盖人声最关键的基频与前两三个共振峰（$300$～$4000\ \mathrm{Hz}$）；一旦频率高于 $4.3\ \mathrm{kHz}$，半波长比麦距还短，来自别处的声波会在两麦间凑出整圈 $2\pi$ 的相同相位差，让阵列产生方向“重影”。

**连续时间傅里叶变换（CTFT）、时移相位律与群延迟**

对一般非单频的连续声波 $x(t)$，我们可以把它拆成无穷多个不同频率旋转相量的积分叠加。本书统一采用前向分析核 $e^{-\mathrm{j}2\pi f t}$ 与逆变换合成核 $e^{+\mathrm{j}2\pi f t}$，**连续时间傅里叶变换（CTFT）**及其逆变换定义为：

$$\begin{aligned}
X(f) &= \int_{-\infty}^{\infty} x(t)\,e^{-\mathrm{j}2\pi f t}\,\mathrm{d}t,\\
x(t) &= \int_{-\infty}^{\infty} X(f)\,e^{+\mathrm{j}2\pi f t}\,\mathrm{d}f.
\end{aligned}$$

前向积分的直觉很朴素：把信号乘以反向旋转的 $e^{-\mathrm{j}2\pi f t}$，恰好把信号中频率为 $f$ 的那根旋转相量“反拧回静止”，再沿时间积分累积出它的复幅相 $X(f)$，而其余频率仍在打转，长期积分相互抵消。若信号经传播延迟 $\tau_0 > 0$ 变为 $y(t) = x(t - \tau_0)$，作积分变量代换 $u = t - \tau_0$（即 $t = u + \tau_0$，$\mathrm{d}t = \mathrm{d}u$）：

$$\begin{aligned}
Y(f) &= \int_{-\infty}^{\infty} x(t - \tau_0)\,e^{-\mathrm{j}2\pi f t}\,\mathrm{d}t\\
&= \int_{-\infty}^{\infty} x(u)\,e^{-\mathrm{j}2\pi f(u + \tau_0)}\,\mathrm{d}u\\
&= e^{-\mathrm{j}2\pi f\tau_0}\int_{-\infty}^{\infty} x(u)\,e^{-\mathrm{j}2\pi f u}\,\mathrm{d}u\\
&= e^{-\mathrm{j}2\pi f\tau_0}\,X(f).
\end{aligned}\tag{0-10}$$

式(0-10)定下了全书的相位正负号基准：**迟到 $\tau_0 > 0$ 的信号在正频率 $f > 0$ 处产生负相位滞后 $\phi(f) = -2\pi f\tau_0$**。把式(0-7)远场一阶程差 $\Delta r_{m,1} = -\vec r_m^\top\vec u$ 换算为到达时延 $\tau_m = \Delta r_{m,1}/c = -\vec r_m^\top\vec u / c$，代入式(0-10)便得到全书统一的远场平面波导向矢量分量：

$$a_m(\theta) = e^{-\mathrm{j}2\pi f\tau_m} = e^{+\mathrm{j}\kappa\vec r_m^\top\vec u} = e^{+\mathrm{j}\kappa x_m\sin\theta}.$$

留意这里的“负负得正”：对沿 $x$ 轴摆放的水平线阵，当声源位于右侧（$\theta > 0$，即 $\sin\theta > 0$）时，右侧麦克风（$x_m > 0$）离声源更近、比原点**早到**，因此到达时延是负数 $\tau_m = -x_m\sin\theta / c < 0$；把负的 $\tau_m$ 代入式(0-10)的负号相移 $e^{-\mathrm{j}2\pi f\tau_m}$，两个负号相抵变成正号相位超前 $e^{+\mathrm{j}(2\pi f/c)x_m\sin\theta} = e^{+\mathrm{j}\kappa x_m\sin\theta}$。

以阵元坐标 $x_m = m d$（$m = 0, \ldots, M-1$）的均匀线阵为例，若对指向角 $\theta_0$ 取等权系数 $w_m = \frac{1}{M}e^{+\mathrm{j}\kappa m d\sin\theta_0}$，对其取复共轭 $w_m^* = \frac{1}{M}e^{-\mathrm{j}\kappa m d\sin\theta_0}$ 再与 $a_m(\theta)$ 逐麦相乘求和：

$$\begin{aligned}
&\sum_{m=0}^{M-1} w_m^* a_m(\theta)\\
&\quad = \frac{1}{M}\sum_{m=0}^{M-1} e^{-\mathrm{j}\kappa m d\sin\theta_0}\,e^{+\mathrm{j}\kappa m d\sin\theta}\\
&\quad = \frac{1}{M}\sum_{m=0}^{M-1} e^{+\mathrm{j}m\psi}
= \frac{1}{M}A_M(-\psi),
\end{aligned}$$

正好还原式(0-9)：在目标方向 $\theta = \theta_0$ 处共轭相位精确抵消，§0.2.5 将把该共轭内积简记为 $\vec w^H\vec a(\theta)$。

> **全书相位与时延正负号速查对照盒**
>
> | 物理对象 | 表达式 | 正负号记忆口诀 |
> |---|---|---|
> | 傅里叶时移（式(0-10)） | $x(t-\tau_0) \leftrightarrow e^{-\mathrm{j}2\pi f\tau_0}X(f)$ | 迟到（$\tau_0 > 0$）$\to$ 正频率相位滞后（取负号） |
> | 远场到达时延与导向矢量 | $\tau_m = -\frac{\vec r_m^\top\vec u}{c}$，$\ a_m = e^{+\mathrm{j}\kappa\vec r_m^\top\vec u}$ | 离声源更近（$\vec r_m^\top\vec u > 0$）$\to$ 早到（$\tau_m < 0$）$\to$ 导向相位超前（取正号） |
> | 波束加权输出 $\vec w^H\vec x$ | $w_m \propto e^{+\mathrm{j}\kappa\vec r_m^\top\vec u_0}$，实际乘子 $w_m^*$ 取负号 | 权重与导向同号，输出共轭内积自动翻负抵消超前相位 |
> | 离散互相关 $R_{12}[q]$ | $R_{12}[q] = \sum_n x_1[n]x_2^*[n-q]$ | 峰值 $q > 0$ 表示麦 1 晚于麦 2 收到信号 |

对一般相位响应 $\phi(f)$，为什么包络延迟取决于导数 $\mathrm{d}\phi/\mathrm{d}f$ 而非比值 $\phi/f$？取两束频率相近的余弦波 $f_1 = f_0 - \Delta f$ 与 $f_2 = f_0 + \Delta f$，在 $f_0$ 附近做一阶线性近似 $\phi(f_0 \pm \Delta f) \approx \phi_0 \pm \phi'_0\Delta f$，再套用式(0-1)和差化积公式：

$$\begin{aligned}
&\quad\cos\!\bigl(2\pi f_1 t + \phi(f_1)\bigr) + \cos\!\bigl(2\pi f_2 t + \phi(f_2)\bigr)\\
&= 2\cos\!\bigl(2\pi\Delta f\,t + \phi'_0\Delta f\bigr)\cos\!\bigl(2\pi f_0 t + \phi_0\bigr)\\
&= 2\cos\!\left(2\pi\Delta f\!\left(t + \frac{\phi'_0}{2\pi}\right)\right)\\
&\quad \times \cos\!\left(2\pi f_0\!\left(t + \frac{\phi_0}{2\pi f_0}\right)\right).
\end{aligned}$$

把上式末行想象成高频 $f_0$ 细密波纹被装在一个缓慢起伏的 $2\cos(2\pi\Delta f\cdot\cdots)$ 拍频包络“响度袋子”里。按“信号延迟 $\tau > 0$ 对应把 $t$ 替换为 $t - \tau$”的平移律，把括号里的 $t + \frac{\phi_0}{2\pi f_0}$ 与 $t + \frac{\phi'_0}{2\pi}$ 改写成 $t - \bigl(-\frac{\phi_0}{2\pi f_0}\bigr)$ 与 $t - \bigl(-\frac{\phi'_0}{2\pi}\bigr)$，负号由此而来：高频载波的平移量是**相延迟（phase delay）** $\tau_p(f) = -\frac{\phi(f)}{2\pi f}$，缓慢起伏的拍频包络平移量正是**群延迟（group delay）** $\tau_g(f) = -\frac{1}{2\pi}\frac{\mathrm{d}\phi(f)}{\mathrm{d}f}$。当系统为纯延迟 $\phi(f) = -2\pi f\tau_0$ 时，斜率 $\phi'_0 = -2\pi\tau_0$ 为负，式中的负号恰好把它翻回正延迟 $+\tau_0$。

对纯时延系统，解缠绕后的相位是过原点的直线，两者处处相等且等于 $\tau_0$。需要注意**相位缠绕（phase wrapping）**边界：数值函数 `atan2` 只输出 $(-\pi, \pi]$ 内的主值，当 $f\tau_0$ 每越过 $0.5$ 时相位便跳变 $2\pi$，求斜率或群延迟前须先做相位解缠绕（见[第 2 章 §2.3](02_basics-signal-model.md#sec-2-3)与[第 4 章 §4.2](04_doa-estimation.md#sec-4-2)）。

最后看实值信号频谱的对称性与**负频率 $-f$ 的物理含义**。因为实信号满足 $x^*(t) = x(t)$，对前向傅里叶积分两边整体取复共轭：

$$\begin{aligned}
X^*(f) &= \left(\int_{-\infty}^{\infty} x(t)\,e^{-\mathrm{j}2\pi f t}\,\mathrm{d}t\right)^*\\
&= \int_{-\infty}^{\infty} x(t)\,e^{+\mathrm{j}2\pi f t}\,\mathrm{d}t\\
&= \int_{-\infty}^{\infty} x(t)\,e^{-\mathrm{j}2\pi (-f) t}\,\mathrm{d}t = X(-f).
\end{aligned}$$

这就是实信号频谱的**厄米共轭对称性** $X(-f) = X^*(f)$：幅度偶对称 $\lvert X(-f)\rvert = \lvert X(f)\rvert$，相位奇对称 $\phi(-f) = -\phi(f)$。

初学者常疑惑：“自然界哪有负频率？”对照式(0-8)的 $\cos(2\pi f_0 t) = \frac{1}{2}e^{+\mathrm{j}2\pi f_0 t} + \frac{1}{2}e^{-\mathrm{j}2\pi f_0 t}$ 就能看懂：单根逆时针旋转相量（正频率 $+f_0$）总带虚部，必须配一根等速**顺时针**旋转的共轭搭档（负频率 $-f_0$），两者的虚部才能在每一瞬间精确抵消，合成出纯实声波。

<a name="sec-0-2-3"></a>

#### 0.2.3 离散傅里叶变换（DFT）与循环相关

把连续声波 $x(t)$ 以采样率 $f_s$（采样间隔 $T_s = 1/f_s$）等距采样成离散序列 $x[n] = x(nT_s)$ 后，其频谱会以 $f_s$ 为周期无限重复。

生活中最直观的采样混叠，是老电影里高速旋转的马车车轮看起来像在静止甚至倒转：摄影机每秒只拍 24 帧，车轮辐条在相邻两帧之间转过超过半格时，人眼会把高频正向旋转误读成低频反向旋转。声音离散采样完全同理：根据**奈奎斯特—香农（Nyquist–Shannon）采样定理**，只有信号最高频率严格低于奈奎斯特频率 $f_s / 2$ 时，各周期频谱才互不重叠；高于 $f_s/2$ 的频率 $f_0$ 会折叠成假频 $\lvert f_0 - m f_s\rvert \le f_s/2$，例如 $f_s = 16\ \mathrm{kHz}$ 下未滤除的 $10\ \mathrm{kHz}$ 正弦波会混叠成 $6\ \mathrm{kHz}$。

对有限长 $N$ 点序列 $x[0], \ldots, x[N-1]$，前向**离散傅里叶变换（DFT）**、逆变换 **IDFT** 以及有符号物理频轴映射（对应 `numpy.fft.fftfreq` 与实信号单边谱 `rfftfreq`）定义为：

$$\begin{aligned}
X[k] &= \sum_{n=0}^{N-1} x[n]\,e^{-\mathrm{j}\frac{2\pi}{N}kn}\qquad(0 \le k < N),\\
x[n] &= \frac{1}{N}\sum_{k=0}^{N-1} X[k]\,e^{+\mathrm{j}\frac{2\pi}{N}kn}\qquad(0 \le n < N),\\
f_k^{\mathrm{full}} &= \begin{cases}
\dfrac{k}{N}f_s, & 0 \le k < \lceil N/2\rceil,\\
\dfrac{k - N}{N}f_s, & \lceil N/2\rceil \le k < N.
\end{cases}
\end{aligned}\tag{0-11}$$

为什么高半区索引 $N - k$ 对应负频率 $-k f_s / N$？因为对任意整数 $n$ 都有 $e^{-\mathrm{j}2\pi n} = 1$，展开旋转因子即可核实：

$$\begin{aligned}
e^{-\mathrm{j}\frac{2\pi}{N}(N - k)n}
&= e^{-\mathrm{j}2\pi n}\,e^{+\mathrm{j}\frac{2\pi}{N}kn}\\
&= e^{-\mathrm{j}\frac{2\pi}{N}(-k)n}.
\end{aligned}$$

偶数长度 $N$ 下，双边 `fftfreq` 按 $\lceil N/2\rceil$ 分界把奈奎斯特频点 $k = N/2$ 记为 $-f_s/2$，而单边 `rfftfreq`（保留 $0 \le k \le \lfloor N/2\rfloor$）记为 $+f_s/2$。由于对任意整数 $n$ 均有 $e^{\pm\mathrm{j}\pi n} = (-1)^n$，两者代表同一个离散频点（与[附录 A 式(16-1)](16_appendix-symbols-math.md#sec-16-1)一致）。在编程中，不能把高半区下标 $k > N/2$ 直接当作高于 $f_s/2$ 的正频率代入导向矢量 $e^{-\mathrm{j}2\pi f_k\tau}$。

DFT 有三条支撑全书的核心定理：**帕塞瓦尔能量守恒**、**循环卷积定理**与**离散互相关定理**。三者共用同一条基础引理——**单位根正交和**：对任意整数 $d$，若 $d$ 是 $N$ 的整数倍，则 $e^{-\mathrm{j}\frac{2\pi}{N}kd} = 1$ 对所有 $k$ 成立，求和等于 $N$。

若 $d$ 不是 $N$ 的整数倍，公比 $q = e^{-\mathrm{j}\frac{2\pi}{N}d} \neq 1$ 且满足 $q^N = e^{-\mathrm{j}2\pi d} = 1$，由等比求和公式得 $\frac{1-q^N}{1-q} = 0$。汇总写为 $\frac{1}{N}\sum_{k=0}^{N-1} e^{-\mathrm{j}\frac{2\pi}{N}kd} = \delta_N[d]$（模 $N$ 冲激，当且仅当 $d \equiv 0\pmod N$ 时为 $1$，其余为 $0$）。

**1. 帕塞瓦尔（Parseval）能量守恒定理**

直觉上，DFT 只是把信号换到一组正交复正弦基下表示，换坐标系不该凭空增加或减少总能量。把频域模平方和按式(0-11)展开，交换有限求和次序并代入单位根正交和（因 $0 \le n, m < N$，模 $N$ 冲激退化为普通冲激 $\delta[n-m]$）：

$$\begin{aligned}
&\frac{1}{N}\sum_{k=0}^{N-1}\lvert X[k]\rvert^2\\
&\quad = \frac{1}{N}\sum_{k=0}^{N-1}\left(\sum_{n=0}^{N-1}x[n]e^{-\mathrm{j}\frac{2\pi}{N}kn}\right)\\
&\qquad \times \left(\sum_{m=0}^{N-1}x^*[m]e^{+\mathrm{j}\frac{2\pi}{N}km}\right)\\
&= \sum_{n=0}^{N-1}\sum_{m=0}^{N-1}x[n]x^*[m]\\
&\quad \times \underbrace{\left(\frac{1}{N}\sum_{k=0}^{N-1}e^{-\mathrm{j}\frac{2\pi}{N}k(n-m)}\right)}_{\delta[n-m]}\\
&= \sum_{n=0}^{N-1}\lvert x[n]\rvert^2.
\end{aligned}\tag{0-12}$$

**2. 循环卷积定理与补零线性卷积等价**

把两段 $N$ 点频谱逐点相乘 $Y[k] = X[k]H[k]$ 再做 $N$ 点 IDFT，将式(0-11)的 $X[k] = \sum_{r=0}^{N-1} x[r]e^{-\mathrm{j}\frac{2\pi}{N}kr}$ 与 $H[k] = \sum_{m=0}^{N-1} h[m]e^{-\mathrm{j}\frac{2\pi}{N}km}$ 代入、合并旋转因子指数并交换求和次序：

$$\begin{aligned}
y_{\mathrm{circ}}[n]
&= \frac{1}{N}\sum_{k=0}^{N-1} X[k]H[k]\,e^{+\mathrm{j}\frac{2\pi}{N}kn}\\
&= \frac{1}{N}\sum_{k=0}^{N-1}\left(\sum_{r=0}^{N-1} x[r]e^{-\mathrm{j}\frac{2\pi}{N}kr}\right)\left(\sum_{m=0}^{N-1} h[m]e^{-\mathrm{j}\frac{2\pi}{N}km}\right)e^{+\mathrm{j}\frac{2\pi}{N}kn}\\
&= \sum_{r=0}^{N-1}\sum_{m=0}^{N-1} x[r]h[m]\underbrace{\left(\frac{1}{N}\sum_{k=0}^{N-1}e^{+\mathrm{j}\frac{2\pi}{N}k(n-r-m)}\right)}_{\delta_N[n-r-m]}\\
&= \sum_{m=0}^{N-1} h[m]\,x\bigl[(n - m)\bmod N\bigr]
\triangleq (x \circledast_N h)[n],
\end{aligned}$$

其中模 $N$ 冲激 $\delta_N[n-r-m]$ 在 $0 \le r < N$ 范围内唯一挑出下标 $r = (n - m)\bmod N$。

由于单位根正交和筛选的是模 $N$ 同余项 $r \equiv n - m\pmod N$，频域逐点相乘对应的是首尾相连的**循环卷积**。然而物理房间的因果声学传播是非周期**线性卷积** $y_{\mathrm{lin}}[n] = \sum_{m=0}^{L_h-1} h[m]x[n-m]$：当 $x$ 非零长 $L_x$、$h$ 非零长 $L_h$ 时，完整输出非零长度为 $L_{\mathrm{lin}} = L_x + L_h - 1$。若未补零直接做 $N = L_x$ 点 FFT 相乘，超出范围 $n \ge N$ 的 $L_h - 1$ 个尾部样本就会按 $n\bmod N$ 折回覆盖帧首，造成时域循环混叠（见[第 6 章 §6.2.1](06_aec.md#sec-6-2-1)）。

只要在变换前给两序列末尾补零，使变换点数 $N_{\mathrm{pad}}$ 至少覆盖完整线性卷积长度，尾部就不会越界折返，循环卷积与线性卷积完全重合：

$$\begin{aligned}
N_{\mathrm{pad}} &\ge L_x + L_h - 1 \;\Longrightarrow\\
\operatorname{IDFT}_{N_{\mathrm{pad}}}\!\bigl\{X_{\mathrm{pad}}[k]\,H_{\mathrm{pad}}[k]\bigr\}[n]
&= (x * h)[n]\\
&\qquad(0 \le n < L_x + L_h - 1).
\end{aligned}\tag{0-13}$$

**3. 离散互相关与 Wiener–Khinchin 功率谱定理**

要测出同一声源到达两支麦克风的时间差，最直接的思路就是把第二路波形 $x_2$ 沿着时间轴向右平移 $q$ 个采样点，再与第一路波形 $x_1$ 逐点相乘求和：平移量 $q$ 恰好对上真实传播延迟时，两路波峰对齐，内积达到最大。

先用极简 $3$ 点脉冲把滞后正负号算清楚。设麦 2 在 $n = 0$ 收到脉冲 $x_2 = [1, 0, 0]$，麦 1 比麦 2 晚 $1$ 个采样点收到同一脉冲，即 $x_1 = [0, 1, 0]$。定义滞后 $q$ 处的离散互相关为 $R_{12}[q] = \sum_{n\in\mathbb{Z}} x_1[n]x_2^*[n - q]$（序列范围外视为 $0$），逐点代入计算：

- $q = -1$：$R_{12}[-1] = x_1[0]x_2^*[1] + x_1[1]x_2^*[2] = 0$；
- $q = 0$：$R_{12}[0] = x_1[0]x_2^*[0] + x_1[1]x_2^*[1] + x_1[2]x_2^*[2] = 0$；
- $q = +1$：$R_{12}[+1] = x_1[1]x_2^*[0] = 1\cdot 1 = 1$（峰值恰好落在 $q = +1$，正号表示“麦 1 晚于麦 2”）。

若交换两路顺序计算 $R_{21}[q]$，峰值则落在 $q = -1$。接下来把互相关转化到频域，完整写出代数替换步骤。记时间反转并取共轭的新序列 $\tilde x_2[n] \triangleq x_2^*[-n]$，则 $x_2^*[n - q] = x_2^*[-(q - n)] = \tilde x_2[q - n]$，于是互相关写成标准的线性卷积形式 $R_{12}[q] = \sum_n x_1[n]\tilde x_2[q - n] = (x_1 * \tilde x_2)[q]$。

设两段有限长序列长度分别为 $L_1, L_2$，要避免循环缠绕须先补零至 $N_{\mathrm{pad}} \ge L_1 + L_2 - 1$。将互相关结果按模 $N_{\mathrm{pad}}$ 布局存为数组 $R_{12}^{\mathrm{wrap}}[r]$——非负滞后 $q \ge 0$ 存于 $r = q$，负滞后 $q < 0$ 存于数组尾端 $r = N_{\mathrm{pad}} + q$。

同样地，时间反转共轭序列 $\tilde x_2[n] = x_2^*[-n]$ 的非零样本落在负下标 $n = -m$（$m = 0, \ldots, L_2 - 1$）处；装入长度 $N_{\mathrm{pad}}$ 的循环 DFT 数组时，这些负下标按模 $N_{\mathrm{pad}}$ 卷绕到数组尾端位置 $r = (N_{\mathrm{pad}} - m)\bmod N_{\mathrm{pad}}$（$m = 0$ 落在 $r = 0$，$m = 1$ 落在 $r = N_{\mathrm{pad}} - 1$，依此类推）。利用整数 $k$ 恒有 $e^{-\mathrm{j}2\pi k} = 1$ 化简旋转因子，对 $\tilde x_2$ 做 $N_{\mathrm{pad}}$ 点 DFT：

$$\begin{aligned}
\tilde X_2[k] &= \sum_{m=0}^{L_2-1} x_2^*[m]\,e^{-\mathrm{j}\frac{2\pi}{N_{\mathrm{pad}}}k\bigl((N_{\mathrm{pad}} - m)\bmod N_{\mathrm{pad}}\bigr)}\\
&= \sum_{m=0}^{L_2-1} x_2^*[m]\,\underbrace{e^{-\mathrm{j}2\pi k}}_{1}\,e^{+\mathrm{j}\frac{2\pi}{N_{\mathrm{pad}}}km}\\
&= \left(\sum_{m=0}^{L_2-1} x_2[m]\,e^{-\mathrm{j}\frac{2\pi}{N_{\mathrm{pad}}}km}\right)^*
= X_{2,\mathrm{pad}}^*[k].
\end{aligned}$$

这一模长卷绕布局也直接打通了[入门前哨（`00a`）第 2 节](00a_quickstart.md)里的代码写法：正因为负滞后 $q < 0$ 自动排在循环 IFFT 输出数组的尾端 $N_{\mathrm{pad}} + q$，Python 中用负索引数组 `cc[lags]` 就能直接把负滞后与正滞后连续取出来。

将此结果代入式(0-13)线性卷积定理，并令 $x_1 = x_2$ 给出自相关与功率谱的傅里叶对应关系，就得到离散互相关与 **Wiener–Khinchin 定理**（与 `scipy.signal.correlate` 定义一致）：

$$\begin{aligned}
R_{12}[q] &\triangleq \sum_{n\in\mathbb{Z}} x_1[n]\,x_2^*[n - q]\\
&\qquad \bigl(N_{\mathrm{pad}} \ge L_1 + L_2 - 1\bigr),\\
&\operatorname{DFT}_{N_{\mathrm{pad}}}\!\bigl\{R_{12}^{\mathrm{wrap}}\bigr\}[k]\\
&\quad = X_{1,\mathrm{pad}}[k]\,X_{2,\mathrm{pad}}^*[k],\\
S_{xx}[k] &= \operatorname{DFT}_{N_{\mathrm{pad}}}\!\bigl\{R_{xx}^{\mathrm{wrap}}\bigr\}[k]\\
&= \lvert X_{\mathrm{pad}}[k]\rvert^2.
\end{aligned}\tag{0-14}$$

用刚才的 $3$ 点脉冲（$L_1 = L_2 = 3$，取 $N_{\mathrm{pad}} = 6 \ge 5$）手算核对模长数组排布：长度 $6$ 的 IDFT 输出下标 $0, 1, 2, 3, 4, 5$ 依次存放滞后 $q = 0, +1, +2, -3, -2, -1$。

因此 $R_{12}^{\mathrm{wrap}} = [0, 1, 0, 0, 0, 0]^\top$，峰值 $q = +1$ 落在下标 $1$；交换两路后的 $R_{21}^{\mathrm{wrap}} = [0, 0, 0, 0, 0, 1]^\top$，峰值 $q = -1$ 卷绕至下标 $6 - 1 = 5$。读取关于零滞后对称的搜索窗时，需配合 `fftshift` 重排或按 $N_{\mathrm{pad}} + q$ 折算（见[第 4 章 §4.2](04_doa-estimation.md#sec-4-2) GCC-PHAT）。

**锚点手算 0-2（帕塞瓦尔能量、逐点线性卷积与循环混叠复算；`E00-04` 采用独立新序列）。**

取 $L_x = 4$ 点输入 $x = [1, 1, -1, 0]^\top$ 与 $L_h = 3$ 点因果滤波器 $h = [1, -0.5, 0.5]^\top$。时域能量为 $1^2 + 1^2 + (-1)^2 + 0^2 = 3.0$。由式(0-11)取 $W_4 = e^{-\mathrm{j}\pi/2} = -\mathrm{j}$ 手算 $4$ 点 DFT：

$$\begin{aligned}
X[0] &= 1 + 1 - 1 + 0 = 1,\\
X[1] &= 1 + 1(-\mathrm{j}) + (-1)(-1) + 0 = 2 - \mathrm{j},\\
X[2] &= 1 - 1 - 1 + 0 = -1,\\
X[3] &= 1 + 1(\mathrm{j}) + (-1)(-1) + 0 = 2 + \mathrm{j} = X^*[1].
\end{aligned}$$

频域能量为 $\frac{1}{4}\bigl(1^2 + (2^2+1^2) + (-1)^2 + (2^2+1^2)\bigr) = \frac{12}{4} = 3.0$，与时域能量严格相等，验证了式(0-12)。再逐点写出 $L_{\mathrm{lin}} = 4 + 3 - 1 = 6$ 点完整线性卷积 $y_{\mathrm{lin}}[n] = \sum_{m=0}^2 h[m]x[n-m]$：

- $y[0] = 1(1) = 1.0$；$y[1] = 1(1) + (-0.5)(1) = 0.5$；
- $y[2] = 1(-1) + (-0.5)(1) + 0.5(1) = -1.0$；$y[3] = 1(0) + (-0.5)(-1) + 0.5(1) = 1.0$；
- $y[4] = (-0.5)(0) + 0.5(-1) = -0.5$；$y[5] = 0.5(0) = 0.0$。

如果不补零直接做 $N = 4$ 点 FFT 乘积逆变换，尾部样本 $y_{\mathrm{lin}}[4] = -0.5$ 会按 $4\bmod 4 = 0$ 折回叠加到 $n = 0$，把首点篡改为 $1.0 + (-0.5) = 0.5$，输出 $[0.5, 0.5, -1.0, 1.0]^\top$。按式(0-13)将两序列补零至 $N_{\mathrm{pad}} = 8 \ge 6$ 后，前 $6$ 点精确还原为 $[1.0, 0.5, -1.0, 1.0, -0.5, 0.0]^\top$。

<a name="sec-0-2-4"></a>

#### 0.2.4 短时傅里叶变换（STFT）、窗函数与 COLA 重构

真实语音的频率成分每隔几十毫秒就会改变，不能把整段录音一口气做一次长 DFT。工程前端使用窗长 $N$、帧移（hop size）$H$ 的滑动分析窗 $w_a[r]$ 将长信号切分为重叠短帧，计算短时傅里叶变换（STFT）：

$$\begin{aligned}
X[k, \ell] &= \sum_{r=0}^{N-1} x[\ell H + r]\,w_a[r]\,e^{-\mathrm{j}\frac{2\pi}{N}kr}\\
&\qquad (0 \le k < N,\ \ell \in \mathbb{Z}).
\end{aligned}$$

> **全书 STFT 轴序统一约定**：本书第 2、5、8 章及附录 A 统一将**频点指标 $k$ 写在前、时间帧指标 $\ell$ 写在后**，写作 $X_m[k, \ell]$，与 Python / SciPy / Librosa 默认的 `F × T` 二维矩阵轴序一致。仅在第 7 章 WPE 去混响中，为沿用 Nakatani 与 `nara_wpe` 领域习惯，局部写作帧号在前、频点在后的 $X(n, f)$，调用软件接口时需要注意两轴顺序。

**什么是频谱泄漏？** 想象拿一把剪刀把一条绵延平滑的单频正弦波硬生生剪出 $N$ 个采样点，切口处从波形瞬间跌落到零的陡峭台阶，必须靠大量旁频分量叠加才能拼出来。这种“硬截断”在数学上等价于时域乘以**矩形窗**；按卷积与乘积对偶关系，频域中的理想单根谱线会与式(0-9)的 Dirichlet 核卷积，把强窄带声源的能量漏到邻近频点上。

这里 $u = 2\pi(f - f_0)/f_s$ 是相对单频信号的数字角频率偏移（沿用式(0-9)的归一化相位增量符号），矩形窗谱即 $N$ 点 Dirichlet 核 $A_N(u) = e^{-\mathrm{j}\frac{N-1}{2}u}\frac{\sin(Nu/2)}{\sin(u/2)}$，主瓣峰值为 $N$。令 $v = Nu/2$，当 $N$ 很大且 $u$ 较小时 $\sin(u/2) \approx u/2$，归一化幅度近似为 $|\sin v/v|$。第一旁瓣在 $v=\pi$ 与 $v=2\pi$ 之间。对 $\sin v/v$ 求导并令分子 $v\cos v-\sin v=0$，得峰值位置 $v\approx4.4934$，比 $3\pi/2$ 略靠左。由此算得峰值相对主瓣约为 $-13.26\ \mathrm{dB}$（[Harris，1978，图 13](https://doi.org/10.1109/PROC.1978.10837)）。

为了压低旁瓣，工程上常用**周期型（DFT-even）汉宁窗**。下式分母为 $N$，取样范围是 $r=0,\dots,N-1$。窗从 $r=0$ 的零值升起，下一个零值在下一周期起点 $r=N$，最后一个保留样本通常仍大于零。

$$\begin{aligned}
w_{\mathrm{Hann}}[r] &= \frac{1}{2}\!\left(1 - \cos\frac{2\pi r}{N}\right)\\
&= \frac{1}{2} - \frac{1}{4}e^{+\mathrm{j}\frac{2\pi r}{N}} - \frac{1}{4}e^{-\mathrm{j}\frac{2\pi r}{N}}
\quad(0 \le r < N).
\end{aligned}$$

由 DFT 频移性质，时域乘以 $e^{\pm\mathrm{j}\frac{2\pi r}{N}}$ 会使频谱移动 $\pm 1$ 格：$\sum_{r=0}^{N-1} w[r]e^{\pm\mathrm{j}\frac{2\pi r}{N}}e^{-\mathrm{j}\frac{2\pi}{N}kr} = W[(k\mp 1)\bmod N]$。因此汉宁窗频谱等于 $\frac{1}{2}A_N(u) - \frac{1}{4}A_N(u - \frac{2\pi}{N}) - \frac{1}{4}A_N(u + \frac{2\pi}{N})$。

为什么左右移 $1$ 格相减能把远区旁瓣大幅压下去？将 $u \pm \frac{2\pi}{N}$ 代入 $A_N(u)$ 时，分子 $\sin(Nu/2 \pm \pi) = -\sin(Nu/2)$ 翻号，而前导线性相位因子 $e^{-\mathrm{j}\frac{N-1}{2}(u \pm 2\pi/N)}$ 同步引入约 $-1$ 的半周相移，两负相消使移位后的远区旁瓣与中央 $\frac{1}{2}A_N(u)$ 几乎同号；再用减号做 $\frac{1}{2} - \frac{1}{4} - \frac{1}{4}$ 组合，远区按 $1/u$ 慢衰减的主导旁瓣便互相反号抵消，第一旁瓣骤降至 **$-31.5\ \mathrm{dB}$**（代价是主瓣宽度加倍），高频滚降也从 $6\ \mathrm{dB/oct}$ 陡增至 $18\ \mathrm{dB/oct}$。

![图130 STFT 滑窗分帧过程与常用窗函数主瓣—旁瓣权衡](../figures/fig130_stft_window_tradeoff.png)

读图 130 时，可对照时域切帧与频域窗谱两幅视图把握 STFT 的核心取舍：

- **时域滑窗分帧视图**：窗长 $N$ 决定单帧观察视野、帧移 $H$ 决定相邻两帧的重叠步长，平滑窗（如汉宁窗）把帧首帧尾自然压回零，消除矩形窗“剪刀切口”带来的跳变。
- **频域窗谱主瓣—旁瓣权衡视图**：横轴为相对频偏、纵轴为归一化对数幅度（$\mathrm{dB}$）。矩形窗主瓣最窄但第一旁瓣高达 $-13.3\ \mathrm{dB}$；汉宁、汉明与布莱克曼窗依次把旁瓣压低数十 $\mathrm{dB}$，代价是主瓣逐步加宽，直观体现“频率分辨力与抗频谱泄漏之间的权衡”。

切帧分析并处理完毕后，还需把各帧拼回完整时域波形。若未修改频谱，对每帧 $X[k, \ell]$ 做 $N$ 点 IDFT（精确还原 $x[\ell H + r]w_a[r]$），乘以合成窗 $w_s[r]$ 再按帧移 $H$ 移位相加。令 $r = n - \ell H$（窗外取零），第 $n$ 个全局采样点上的重建值为：

$$\begin{aligned}
\hat x[n] &= \sum_{\ell \in \mathbb{Z}} \bigl(x[n]\,w_a[n - \ell H]\bigr)\,w_s[n - \ell H]\\
&= x[n]\underbrace{\sum_{\ell \in \mathbb{Z}} w_a[n - \ell H]\,w_s[n - \ell H]}_{g[n]}.
\end{aligned}$$

因此在不额外逐点相除时，稳态内部区间实现完美重建（$\hat x[n] = x[n]$）的充要条件是**加权恒定重叠相加（COLA / WOLA）条件**：

$$g[n] \triangleq \sum_{\ell \in \mathbb{Z}} w_a[n - \ell H]\,w_s[n - \ell H] = 1\qquad(\forall\,n \in \mathbb{Z}).\tag{0-15}$$

下面把周期汉宁窗在 $50\%$ 与 $75\%$ 重叠下的三种经典窗和逐步算清楚，全程只用到 $\cos(\theta + \pi) = -\cos\theta$ 与降幂公式 $\cos^2\theta = \frac{1+\cos 2\theta}{2}$：

1. **$50\%$ 重叠（$H = N/2$）一次和**：相邻两帧相位相差 $\frac{2\pi(N/2)}{N} = \pi$，两余弦项正好反号抵消。
2. **$50\%$ 重叠平方和（常见误用反例）**：分析窗和合成窗都用周期汉宁窗时，各帧的窗积是 $w_{\mathrm{Hann}}^2$。两帧窗积相加后，一次余弦项相互抵消，留下倍频项 $\frac{1}{4}\cos\frac{4\pi r}{N}$。窗积和落在 $[0.5,1]$，未经归一化时的幅度起伏最大约为 $6.02\ \mathrm{dB}$。离散采样在 $r=N/4$ 处取到 $0.5$，因此窗长 $N$ 必须能被 $4$ 整除才会达到下界。
3. **$75\%$ 重叠（$H = N/4$）四帧平方和**：把 $q = 0, 2$ 与 $q = 1, 3$ 分成两组 $50\%$ 重叠平方和；第二组相对第一组平移 $N/4$，使倍频余弦相位正好移动 $\frac{4\pi(N/4)}{N} = \pi$ 而反号抵消，总和恒为常数 $1.5$。

将上述三步代数汇总如下：

$$\begin{aligned}
&(1)\quad H=N/2,\quad 0\le r<N/2,\\
&\quad w_{\mathrm{Hann}}[r] + w_{\mathrm{Hann}}\!\left[r+\tfrac{N}{2}\right]\\
&\qquad = \frac{1-\cos\frac{2\pi r}{N}}{2} + \frac{1+\cos\frac{2\pi r}{N}}{2} = 1;\\
&(2)\quad H=N/2,\quad 0\le r<N/2,\\
&\quad w_{\mathrm{Hann}}^2[r] + w_{\mathrm{Hann}}^2\!\left[r+\tfrac{N}{2}\right]
= \left(\frac{1-\cos\frac{2\pi r}{N}}{2}\right)^2 + \left(\frac{1+\cos\frac{2\pi r}{N}}{2}\right)^2\\
&\qquad = \frac{2 + 2\cos^2\frac{2\pi r}{N}}{4}
= \frac{1+\cos^2\frac{2\pi r}{N}}{2}
= \frac{3}{4} + \frac{1}{4}\cos\frac{4\pi r}{N} \in [0.50,\ 1.00];\\
&(3)\quad H=N/4,\quad 0\le r<N/4,\\
&\quad \sum_{q=0}^{3} w_{\mathrm{Hann}}^2\!\left[r+\tfrac{qN}{4}\right]
= \left(\frac{3}{4}+\frac{1}{4}\cos\frac{4\pi r}{N}\right)\\
&\qquad + \left(\frac{3}{4}-\frac{1}{4}\cos\frac{4\pi r}{N}\right) = 1.5.
\end{aligned}\tag{0-16}$$

式(0-16)清晰对应三种工程做法：一是分析用汉宁窗、合成用矩形窗的纯 OLA（$50\%$ 重叠，$g \equiv 1$）；二是两端对称使用**开方汉宁窗** $w_a = w_s = \sqrt{w_{\mathrm{Hann}}}$ 的 $50\%$ 重叠 WOLA，既保持 $w_a w_s = w_{\mathrm{Hann}}$ 与 $g \equiv 1$，又能平滑频域修改后的帧边缘跳变；三是若两端都乘完整汉宁窗，在 $50\%$ 重叠下直接相加会强加 $6.02\ \mathrm{dB}$ 的幅度颤音，必须逐点除以非零分母 $g[n]$（满足 NOLA 条件），或将重叠提高到 $75\%$（$H = N/4$）后整体除以常数 $1.5$（见 `E00-05`）。

![图84 复数相量旋转、时延线性相位斜率、补零线性卷积与 COLA 重叠相加重建](../figures/fig84_complex_phasor_fourier.png)

图 84 展示 `E00-03`～`E00-05` 的数值结果，可与正文锚点手算相互参照。窄屏设备可[打开图 84 原图](../figures/fig84_complex_phasor_fourier.png)，依次阅读相量、时延相位、卷积与加窗合成四个子图。

- **子图 (a) 复平面相量合成**：在 $f = 1\ \mathrm{kHz}$ 处，直达相量 $Z_1 = 1$（蓝色实线）与滞后 $\Delta\tau = 250\ \mu\mathrm{s}$（四分之一周期，相移 $-\pi/2$）的相量 $Z_2 = -\mathrm{j}$（橙色虚线）首尾相接，合成相量 $Z = 1 - \mathrm{j}$（红色实线）模长 $\sqrt{2} \approx 1.414$、相位 $-45^\circ$。
- **子图 (b) 纯时延线性相位斜率（$f_s = 16\ \mathrm{kHz}$）**：延迟 $1, 2, 4$ 个采样点（$62.5, 125, 250\ \mu\mathrm{s}$）对应三条过原点的负斜率直线，蓝点标出 `E00-03` 的三频点采样。
- **子图 (c) 循环卷积尾部缠绕与补零线性卷积**：蓝色杆状与空心圆为 `E00-04` 的 $6$ 点线性卷积真值，绿色方块为补零 $N_{\mathrm{pad}} = 8$ 的 FFT 逆变换（逐点重合）；红色三角显示未补零 $N = 4$ 将 $y[4] = 0.5$ 折回至 $n = 0$，产生 $1.5$ 的混叠值。
- **子图 (d) STFT 合成窗分母包络（窗长 $N = 32$）**：稳态内部区间内，$50\%$ 重叠汉宁 OLA（蓝色）与开方汉宁 WOLA（绿色）分母恒为 $1.0$；$75\%$ 重叠平方汉宁（紫色）恒为 $1.5$；未归一的 $50\%$ 重叠平方汉宁（红色）在 $0.50$～$1.00$ 之间明显波动。

若后续阅读第 4、6、7、10 章需要查阅 Z 变换极零点、多通道 Bézout 互素逆滤波、分数时延滚降与多相滤波器组，可直接查阅 [附录 C §18.2](18_appendix-advanced-math.md#sec-18-2)。

<a name="sec-0-2-5"></a>

#### 0.2.5 复向量内积与厄米矩阵谱分解

**矩阵运算热身、复内积范数与柯西—施瓦茨不等式**

进入多通道窄带频域后，$M$ 支麦克风在同一频点的复相量排成列向量 $\vec x = [x_1, \ldots, x_M]^\top \in \mathbb{C}^{M\times 1}$，多通道线性系统与二阶统计则用复矩阵 $\mathbf A \in \mathbb{C}^{M\times K}$ 表达。先用五条基础法则把全书矩阵算子打牢：

1. **矩阵乘法与共轭转置**：对 $\mathbf A \in \mathbb{C}^{M\times K}$ 与 $\mathbf B \in \mathbb{C}^{K\times P}$，乘积第 $(i, j)$ 项为 $(\mathbf A\mathbf B)_{ij} = \sum_{k=1}^K A_{ik}B_{kj}$，且顺序一般不可交换（$\mathbf A\mathbf B \neq \mathbf B\mathbf A$）。复矩阵的**共轭转置（Hermitian transpose）**将行列互换并逐元素取复共轭，记作 $(\mathbf A^H)_{ij} = A_{ji}^*$，满足反序律 $(\mathbf A\mathbf B)^H = \mathbf B^H\mathbf A^H$。
2. **$2\times 2$ 行列式、求逆与矩阵秩**：矩阵列向量中极大线性无关组的个数称为**秩** $\operatorname{rank}(\mathbf A)$。对 $2\times 2$ 矩阵，行列式 $\det\mathbf M = ad - bc \neq 0$ 是其满秩可逆的充要条件，逆矩阵只需主对角互换、副对角变号再除以行列式（见式(0-17)）。例如下面这个对称阵的行列式为 $3$，与逆矩阵相乘恰好还原为单位阵 $\mathbf I_2$：

   $$\mathbf M = \begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix},\qquad
   \mathbf M^{-1} = \frac{1}{3}\begin{bmatrix}2 & -1\\ -1 & 2\end{bmatrix}.$$

3. **特征值与特征向量**：若标量 $\lambda$ 与非零向量 $\vec v$ 满足 $\mathbf A\vec v = \lambda\vec v$，表示变换对该方向只做伸缩、不改指向，称 $\lambda$ 为特征值、$\vec v$ 为特征向量，由特征方程 $\det(\mathbf A - \lambda\mathbf I) = 0$ 求解。对上例同一矩阵 $\mathbf M$，解 $(2-\lambda)^2 - 1 = 0$ 得 $\lambda_1 = 3$（$\vec v_1 \propto [1, 1]^\top$）与 $\lambda_2 = 1$（$\vec v_2 \propto [1, -1]^\top$），特征值之和等于主对角元和 $4$，乘积等于行列式 $3$。
4. **矩阵迹与迹循环置换律**：方阵主对角元素之和称为**迹** $\operatorname{tr}(\mathbf C) = \sum_i C_{ii}$。对维度兼容的 $\mathbf A \in \mathbb{C}^{M\times K}$ 与 $\mathbf B \in \mathbb{C}^{K\times M}$，直接交换双重有限求和次序便证得**迹循环置换律**：
   $$\begin{aligned}
   \operatorname{tr}(\mathbf A\mathbf B) &= \sum_{i=1}^M \sum_{j=1}^K A_{ij}B_{ji}\\
   &= \sum_{j=1}^K \sum_{i=1}^M B_{ji}A_{ij} = \operatorname{tr}(\mathbf B\mathbf A).
   \end{aligned}$$
5. **向量范数与矩阵范数**：向量常用 $\ell_1$ 范数 $\|\vec x\|_1 = \sum_i \lvert x_i\rvert$（刻画稀疏度）、欧氏 $\ell_2$ 范数 $\|\vec x\|_2 = \sqrt{\vec x^H\vec x} = \sqrt{\sum_i \lvert x_i\rvert^2}$（能量开方）与 $\ell_\infty$ 范数 $\|\vec x\|_\infty = \max_i \lvert x_i\rvert$（峰值幅度）。矩阵常用 **Frobenius 范数** $\|\mathbf A\|_F = \sqrt{\sum_{i,j}\lvert A_{ij}\rvert^2} = \sqrt{\operatorname{tr}(\mathbf A^H\mathbf A)}$ 与**谱二范数** $\|\mathbf A\|_2 = \max_{\|\vec x\|_2 = 1}\|\mathbf A\vec x\|_2$（最大拉伸倍数）。

将四条高频算子汇总如下：

$$\begin{aligned}
\begin{bmatrix}a & b\\ c & d\end{bmatrix}^{-1}
&= \frac{1}{ad - bc}\begin{bmatrix}d & -b\\ -c & a\end{bmatrix}\quad(ad \neq bc),\\
\operatorname{tr}(\mathbf A\mathbf B) &= \operatorname{tr}(\mathbf B\mathbf A),\qquad
\|\mathbf A\|_F = \sqrt{\operatorname{tr}(\mathbf A^H\mathbf A)},\\
\|\vec x\|_2^2 &= \vec x^H\vec x = \sum_{m=1}^M \lvert x_m\rvert^2.
\end{aligned}\tag{0-17}$$

**为什么复向量内积必须对其中一个向量取共轭？** 看一个 $2$ 维反例就明白：取非零向量 $\vec x = [1, \mathrm{j}]^\top$，若不取共轭而直接算 $\vec x^\top\vec x = 1^2 + \mathrm{j}^2 = 1 - 1 = 0$，非零向量竟然算出了零长度！取共轭内积 $\vec x^H\vec x = 1\cdot 1 + (-\mathrm{j})\cdot\mathrm{j} = 2$，才保证任意非零复向量的长度平方严格为正实数。

与本科实点积相比，**复内积** $\langle\vec u, \vec v\rangle = \vec u^H\vec v = \sum_{m=1}^M u_m^* v_m$ 有三条关键运算规律：

- **共轭对称**：交换次序必须取整体复共轭，$\vec v^H\vec u = (\vec u^H\vec v)^*$。
- **左共轭线性、右线性**：标量从左侧提出来要取共轭，$(\alpha\vec u)^H\vec v = \alpha^*(\vec u^H\vec v)$；从右侧提出来保持原样，$\vec u^H(\beta\vec v) = \beta(\vec u^H\vec v)$。
- **正定模长**：$\vec u^H\vec u = \sum_{m=1}^M \lvert u_m\rvert^2 \ge 0$，当且仅当 $\vec u = \vec 0$ 时取零。

本书统一将波束形成器线性输出定义为共轭内积 $y = \vec w^H\vec x = \sum_{m=1}^M w_m^* x_m$。对任意复向量 $\vec u, \vec v \in \mathbb{C}^M$，**柯西—施瓦茨（Cauchy–Schwarz）不等式**给出内积模平方的紧上界：

$$\lvert\vec u^H \vec v\rvert^2 \le (\vec u^H \vec u)(\vec v^H \vec v) = \|\vec u\|_2^2\,\|\vec v\|_2^2,\tag{0-18}$$

等号成立当且仅当 $\vec u$ 与 $\vec v$ 复共线，即存在复标量 $\alpha \in \mathbb{C}$ 使 $\vec u = \alpha\vec v$，或至少其一为零。下面写出完整证明：若 $\vec v = \vec 0$ 则两端皆为零；若 $\vec v \neq \vec 0$，取投影系数 $\alpha = \frac{\vec v^H\vec u}{\vec v^H\vec v}$（其共轭为 $\alpha^* = \frac{\vec u^H\vec v}{\vec v^H\vec v}$），展开非负残差向量 $\vec u - \alpha\vec v$ 的模平方：

$$\begin{aligned}
0 \le \|\vec u - \alpha\vec v\|_2^2
&= (\vec u - \alpha\vec v)^H(\vec u - \alpha\vec v)\\
&= \vec u^H\vec u - \alpha\vec u^H\vec v - \alpha^*\vec v^H\vec u + \lvert\alpha\rvert^2\vec v^H\vec v\\
&= \|\vec u\|_2^2 - \frac{\lvert\vec u^H\vec v\rvert^2}{\|\vec v\|_2^2}\\
&\quad - \frac{\lvert\vec u^H\vec v\rvert^2}{\|\vec v\|_2^2}
+ \frac{\lvert\vec u^H\vec v\rvert^2}{\|\vec v\|_2^2}\\
&= \|\vec u\|_2^2 - \frac{\lvert\vec u^H\vec v\rvert^2}{\|\vec v\|_2^2}.
\end{aligned}$$

将负项移到不等号左侧并同乘正数 $\|\vec v\|_2^2$，便证得式(0-18)，且等号仅在残差 $\vec u - \alpha\vec v = \vec 0$ 时成立。

把式(0-18)直接用到白噪声信噪比优化：设单源信号功率 $\phi_s$、导向矢量 $\vec a$，各麦独立白噪声方差均为 $\sigma_n^2$。波束输出的目标功率为 $\phi_s\lvert\vec w^H\vec a\rvert^2$，白噪声功率为 $\sigma_n^2\|\vec w\|_2^2$，套用式(0-18)得：

$$\begin{aligned}
\mathrm{SNR}_{\mathrm{out}}
&= \frac{\phi_s\lvert\vec w^H\vec a\rvert^2}{\sigma_n^2\|\vec w\|_2^2}\\
&\le \frac{\phi_s}{\sigma_n^2}\,\|\vec a\|_2^2,
\end{aligned}$$

当且仅当 $\vec w \propto \vec a$ 时取等号。这就证明了在空间白噪声下，延迟求和匹配滤波器是信噪比最优线性波束（见[第 5 章 §5.2](05_beamforming.md#sec-5-2)）。

**厄米对称、酉矩阵与谱分解噪声着色**

借助 §0.1.2 已建立的数学期望，多通道窄带信号向量 $\vec x \in \mathbb{C}^M$ 的**空间协方差矩阵**定义为 $\mathbf R_{xx} = \mathbb{E}[\vec x\vec x^H] \in \mathbb{C}^{M\times M}$（中心化协方差需先减均值）。对任意通道对 $(i, j)$，元素 $(\mathbf R_{xx})_{ij} = \mathbb{E}[x_i x_j^*] = (\mathbb{E}[x_j x_i^*])^* = (\mathbf R_{xx})_{ji}^*$，所以它天然满足**厄米对称** $\mathbf R^H = \mathbf R$。

对初学者而言，最容易看懂空间协方差的方式是直接拆开 $M = 2$ 的 $2\times 2$ 矩阵 $\mathbf R_{xx} = \begin{bmatrix}R_{11} & R_{12}\\ R_{21} & R_{22}\end{bmatrix}$，对照各元素的物理含义：

| 矩阵元素 | 数学表达式 | 物理含义（双麦听到的真实信息） |
|---|---|---|
| 主对角元 $R_{11},\ R_{22}$ | $\mathbb{E}[\lvert x_1\rvert^2],\ \mathbb{E}[\lvert x_2\rvert^2]$ | 麦 1 与麦 2 各自在该频点的平均信号功率（必为非负实数） |
| 非对角元模长 $\lvert R_{12}\rvert$ | $\lvert\mathbb{E}[x_1 x_2^*]\rvert$ | 两麦信号有多“同源同步”：独立白噪声为 $0$，单点源满相干时等于 $\sqrt{R_{11}R_{22}}$ |
| 非对角元相角 $\angle R_{12}$ | $\arg\bigl(\mathbb{E}[x_1 x_2^*]\bigr)$ | 两麦之间的平均相位差，直接编码了声源方向（DOA 估计的核心线索） |
| 下三角元 $R_{21}$ | $R_{12}^*$ | 与 $R_{12}$ 互为复共轭镜像，满足厄米对称而不增加独立未知量 |

复空间里为什么用 $\vec w^H\mathbf R\vec w$ 表示功率而不能用 $\vec w^\top\mathbf R\vec w$？取 $\mathbf R = \mathbf I_2$、$\vec w = [1, \mathrm{j}]^\top$，不取共轭的 $\vec w^\top\mathbf R\vec w = 1^2 + \mathrm{j}^2 = 0$，一般复二次型甚至会取到虚值。

改用共轭二次型后，必有 $(\vec w^H\mathbf R\vec w)^H = \vec w^H\mathbf R^H\vec w = \vec w^H\mathbf R\vec w \in \mathbb{R}$，且对协方差阵恒有 $\vec w^H\mathbf R_{xx}\vec w = \mathbb{E}[\lvert\vec w^H\vec x\rvert^2] \ge 0$。满足该性质的厄米阵称为**半正定**（$\mathbf R \succeq \mathbf 0$）；对一切非零 $\vec w$ 严格大于零时称**正定**（$\mathbf R \succ \mathbf 0$）。

与本科实对称阵的正交对角化对应，复空间需要**酉矩阵（unitary matrix）** $\mathbf U \in \mathbb{C}^{M\times M}$：其列向量两两复正交且单位长，即 $\mathbf U^H\mathbf U = \mathbf U\mathbf U^H = \mathbf I_M$（逆阵直接等于共轭转置 $\mathbf U^{-1} = \mathbf U^H$）。几何上，左乘酉矩阵是复空间的刚性旋转，严格保持向量长度 $\|\mathbf U\vec v\|_2 = \|\vec v\|_2$ 与夹角内积 $(\mathbf U\vec a)^H(\mathbf U\vec b) = \vec a^H\vec b$。

厄米矩阵之所以在阵列处理中特别好用，是因为它的特征值必为实数、不同特征值对应的特征向量必相互复正交：

- **实特征值证明**：设 $\mathbf R\vec u = \lambda\vec u$（$\vec u \neq \vec 0$），两边左乘 $\vec u^H$ 得 $\lambda\|\vec u\|_2^2 = \vec u^H\mathbf R\vec u$。整体取共轭转置并代入 $\mathbf R^H = \mathbf R$，得 $\lambda^*\|\vec u\|_2^2 = (\vec u^H\mathbf R\vec u)^H = \vec u^H\mathbf R\vec u = \lambda\|\vec u\|_2^2$；因 $\|\vec u\|_2^2 > 0$，故 $\lambda^* = \lambda \in \mathbb{R}$。
- **特征向量正交证明**：设 $\mathbf R\vec u_1 = \lambda_1\vec u_1$，$\mathbf R\vec u_2 = \lambda_2\vec u_2$ 且 $\lambda_1 \neq \lambda_2$。一方面 $\vec u_2^H(\mathbf R\vec u_1) = \lambda_1\vec u_2^H\vec u_1$；另一方面利用实特征值与厄米性得 $\vec u_2^H\mathbf R\vec u_1 = (\mathbf R\vec u_2)^H\vec u_1 = \lambda_2\vec u_2^H\vec u_1$。两式相减得 $(\lambda_1 - \lambda_2)\vec u_2^H\vec u_1 = 0$，故 $\vec u_2^H\vec u_1 = 0$。

**极小复厄米 $2\times 2$ 手算例**：考察复厄米阵 $\mathbf R$，列特征方程 $(2-\lambda)^2 - (\mathrm{j})(-\mathrm{j}) = (2-\lambda)^2 - 1 = 0$，解得两个正实特征值 $\lambda_1 = 3, \lambda_2 = 1$：

$$\begin{aligned}
\mathbf R &= \begin{bmatrix}2 & \mathrm{j}\\ -\mathrm{j} & 2\end{bmatrix},\\
\vec u_1 &= \frac{1}{\sqrt{2}}\begin{bmatrix}1\\ -\mathrm{j}\end{bmatrix},\qquad
\vec u_2 = \frac{1}{\sqrt{2}}\begin{bmatrix}1\\ +\mathrm{j}\end{bmatrix}.
\end{aligned}$$

核验复正交性：$\vec u_1^H\vec u_2 = \frac{1}{2}\bigl(1\cdot 1 + (+\mathrm{j})(+\mathrm{j})\bigr) = \frac{1}{2}(1 - 1) = 0$；谱重构 $3\vec u_1\vec u_1^H + 1\vec u_2\vec u_2^H$ 精确还原 $\mathbf R$。

**厄米谱定理**保证任意厄米矩阵都可用标准正交特征基构成的酉矩阵 $\mathbf U$ 对角化为 $\mathbf R = \mathbf U\boldsymbol{\Lambda}\mathbf U^H$。当 $\mathbf R \succ \mathbf 0$ 时（所有 $\lambda_m > 0$），便可唯一定义**厄米正定平方根** $\mathbf R^{1/2}$ 及其逆 $\mathbf R^{-1/2}$：

$$\begin{aligned}
\mathbf R &= \mathbf U\boldsymbol{\Lambda}\mathbf U^H = \sum_{m=1}^M \lambda_m\vec u_m\vec u_m^H,\\
\mathbf R^{\pm 1/2} &= \mathbf U\boldsymbol{\Lambda}^{\pm 1/2}\mathbf U^H.
\end{aligned}\tag{0-19}$$

一步验算平方根性质：因为 $\mathbf U^H\mathbf U = \mathbf I_M$，直接相乘得 $\mathbf R^{1/2}\mathbf R^{1/2} = \mathbf U\boldsymbol{\Lambda}^{1/2}(\mathbf U^H\mathbf U)\boldsymbol{\Lambda}^{1/2}\mathbf U^H = \mathbf U\boldsymbol{\Lambda}\mathbf U^H = \mathbf R$；又因 $\lambda_m > 0$ 为实数，$(\mathbf R^{1/2})^H = \mathbf U(\boldsymbol{\Lambda}^{1/2})^H\mathbf U^H = \mathbf R^{1/2}$，自身仍保持厄米对称。

**相关噪声着色（coloring）直觉**：把单位独立白噪声向量 $\vec z$（$\mathbb{E}[\vec z\vec z^H] = \mathbf I_M$）左乘矩阵平方根得 $\vec v = \mathbf R^{1/2}\vec z$，核验输出协方差：

$$\begin{aligned}
\mathbb{E}\bigl[\vec v\vec v^H\bigr]
&= \mathbf R^{1/2}\,\mathbb{E}\bigl[\vec z\vec z^H\bigr]\,(\mathbf R^{1/2})^H\\
&= \mathbf R^{1/2}\mathbf I_M\mathbf R^{1/2} = \mathbf R.
\end{aligned}$$

这正是[第 2 章 §2.5.2](02_basics-signal-model.md#sec-2-5-2) 把独立高斯随机数拉伸成三维扩散相关噪声的数学机制。

> **关卡 1B 驿站打卡**：至此，你已经具备通读 [第 2 章（声学信号模型）](02_basics-signal-model.md) 与 [第 3 章（阵列几何主线）](03_array-geometry.md) 的全部数学预备。建议先切去第 2～3 章建立声场与阵列几何直觉，等准备学习声源定位（DOA）时再回到下方 [§0.3 关卡 2A](#sec-0-3)。

---

<a name="sec-0-3"></a>

### 0.3 关卡 2A：核心矩阵分解与特征值工具（解锁第 4 章）

> **【关卡 2A 驿站导览】** 进入核心算法引擎第一站：本驿站涵盖子空间投影、Cholesky 预白化、SVD 正则化、Woodbury 与特征值分解。学完本节，即可直接解锁 [第 4 章（声源定位 DOA）](04_doa-estimation.md)。

<a name="sec-0-3-1"></a>

#### 0.3.1 最小二乘、正交投影与广义逆

在声源定位与语音分离中，我们常把多麦克风接收到的 $M$ 维观测向量拆成两部分：“落在目标声源张成空间内的有用分量”与“垂直于该空间的残余分量”。设复矩阵 $\mathbf A \in \mathbb{C}^{M\times K}$ 具有秩 $r = \operatorname{rank}(\mathbf A)$，由列向量或行向量全体线性组合构成的集合称为子空间，其极大线性无关组称为基，基向量个数即子空间维数。

在看下表之前，先在脑海里立起一幅直观画面：想象三维空间里有一块过原点的二维平坦桌面（由 $3\times 2$ 满列秩矩阵 $\mathbf A$ 的两根不共线列向量张成），这张桌面就是**列空间** $\mathcal R(\mathbf A)$；垂直穿透桌面、竖直向上的一条直线就是**左零空间** $\mathcal N(\mathbf A^H)$，桌面上任意向量都与它垂直。而在二维输入空间里，因为两列线性无关、没有非零输入会被压扁成零，**零空间** $\mathcal N(\mathbf A)$ 只剩原点 $\{\vec 0\}$，整个二维输入平面都是**行共轭空间** $\mathcal R(\mathbf A^H)$。

线性代数基本定理将输入空间 $\mathbb{C}^K$ 与观测空间 $\mathbb{C}^M$ 正交拆分为两对互补子空间（复空间必须配共轭转置 $\mathbf A^H$）：

| 基本子空间 | 数学定义 | 所在空间与维数 | 在阵列信号处理中的典型物理含义 |
|---|---|---|---|
| 列空间 $\mathcal R(\mathbf A)$ | $\{\mathbf A\vec z : \vec z \in \mathbb{C}^K\}$ | $\mathbb{C}^M$，维数 $r$ | $K$ 个声源导向矢量张成的信号（或已知干扰）子空间 |
| 左零空间 $\mathcal N(\mathbf A^H)$ | $\{\vec y \in \mathbb{C}^M : \mathbf A^H\vec y = \vec 0\}$ | $\mathbb{C}^M$，维数 $M - r$ | 与信号子空间正交的 MUSIC 噪声子空间或 GSC 阻塞子空间 |
| 行共轭空间 $\mathcal R(\mathbf A^H)$ | $\{\mathbf A^H\vec y : \vec y \in \mathbb{C}^M\}$ | $\mathbb{C}^K$，维数 $r$ | 可由阵列观测唯一辨识的源幅度组合空间 |
| 零空间 $\mathcal N(\mathbf A)$ | $\{\vec z \in \mathbb{C}^K : \mathbf A\vec z = \vec 0\}$ | $\mathbb{C}^K$，维数 $K - r$ | 阵列因空间混叠或重列而完全失明的源模糊子空间 |

核验两对互补子空间的正交性：任取列空间向量 $\mathbf A\vec z \in \mathcal R(\mathbf A)$ 与左零空间向量 $\vec y \in \mathcal N(\mathbf A^H)$（满足 $\mathbf A^H\vec y = \vec 0$），复内积为 $(\mathbf A\vec z)^H\vec y = \vec z^H(\mathbf A^H\vec y) = 0$，故 $\mathcal R(\mathbf A) \perp \mathcal N(\mathbf A^H)$。

同理，任取 $\mathbf A^H\vec y \in \mathcal R(\mathbf A^H)$ 与 $\vec z \in \mathcal N(\mathbf A)$，有 $(\mathbf A^H\vec y)^H\vec z = \vec y^H(\mathbf A\vec z) = 0$，故 $\mathcal R(\mathbf A^H) \perp \mathcal N(\mathbf A)$。

为什么 $\mathbf A$ 列满秩（$r = K$）时，Gram 矩阵 $\mathbf A^H\mathbf A \in \mathbb{C}^{K\times K}$ 一定可逆？只需核查其零空间：若 $(\mathbf A^H\mathbf A)\vec z = \vec 0$，左乘 $\vec z^H$ 得 $\|\mathbf A\vec z\|_2^2 = \vec z^H\mathbf A^H\mathbf A\vec z = 0$。

由此必有 $\mathbf A\vec z = \vec 0$；因 $\mathbf A$ 各列线性无关，只能 $\vec z = \vec 0$，故方阵 $\mathbf A^H\mathbf A$ 满秩可逆（即满足 §0.2.5 的严格正定条件 $\|\mathbf A\vec z\|_2^2 > 0$）。

现在求解最小二乘投影：给定观测向量 $\vec b \in \mathbb{C}^M$，希望在列空间 $\mathcal R(\mathbf A)$ 中寻找距 $\vec b$ 最近的逼近 $\vec b_\parallel = \mathbf A\hat{\vec z}$。几何上，从点 $\vec b$ 向平面 $\mathcal R(\mathbf A)$ 作垂线，残差 $\vec b_\perp = \vec b - \mathbf A\hat{\vec z}$ 必须与 $\mathbf A$ 的每一列正交，即满足复正规方程：

$$\begin{aligned}
\mathbf A^H(\vec b - \mathbf A\hat{\vec z}) = \vec 0
&\;\Longleftrightarrow\;
(\mathbf A^H\mathbf A)\hat{\vec z} = \mathbf A^H\vec b\\
&\;\Longleftrightarrow\;
\hat{\vec z} = (\mathbf A^H\mathbf A)^{-1}\mathbf A^H\vec b.
\end{aligned}$$

将 $\hat{\vec z}$ 左乘 $\mathbf A$ 得到列空间正交投影算子 $\mathbf P_{\mathcal R(\mathbf A)}$ 及其正交补算子 $\mathbf P_{\mathcal R(\mathbf A)}^\perp$。核验残差落入左零空间：

$$\begin{aligned}
&\mathbf A^H\bigl(\mathbf I_M - \mathbf P_{\mathcal R(\mathbf A)}\bigr)\\
&\quad = \mathbf A^H - \bigl(\mathbf A^H\mathbf A\bigr)\bigl(\mathbf A^H\mathbf A\bigr)^{-1}\mathbf A^H\\
&\quad = \mathbf A^H - \mathbf A^H = \mathbf 0.
\end{aligned}$$

特别地，取 $K = 1$ 并把 $\mathbf A$ 换作实参考语音向量 $\vec s \in \mathbb{R}^{N\times 1}$（$\vec s \neq \vec 0$），此时 $\mathbf A^H = \vec s^\top$、$\mathbf A^H\mathbf A = \|\vec s\|_2^2$。

为什么评测分离语音时常用**尺度不变信失真比（SI-SDR）**？设想算法输出的语音清晰干净，只是整体音量比干净参考小了一半——人耳拧大音量就毫无损失，普通逐点相减误差却会误判成严重失真。

把分离估计 $\hat{\vec s}$ 正交投影到参考语音 $\vec s$ 上，等价于先自动调好最贴合的缩放倍率 $\alpha = \vec s^\top\hat{\vec s}/\|\vec s\|_2^2$。沿 $\vec s$ 方向的投影分量就是真实目标 $\vec s_{\mathrm{target}}$，垂直残差 $\vec e_{\mathrm{noise}}$ 才是无法靠调音量消除的残留噪声与失真（[第 8 章 §8.5](08_speech-separation.md#sec-8-5)、[第 15 章 §15.2](15_target-extraction-diarization.md#sec-15-2)）：

$$\begin{aligned}
\mathbf P_{\mathcal R(\mathbf A)} &= \mathbf A(\mathbf A^H\mathbf A)^{-1}\mathbf A^H,\\
\mathbf P_{\mathcal R(\mathbf A)}^\perp &= \mathbf I_M - \mathbf P_{\mathcal R(\mathbf A)},\\
\vec s_{\mathrm{target}} &= \frac{\vec s^\top\hat{\vec s}}{\|\vec s\|_2^2}\,\vec s,\\
\vec e_{\mathrm{noise}} &= \hat{\vec s} - \vec s_{\mathrm{target}},\\
&\mathrm{SI\text{-}SDR}\\
&\quad = 10\log_{10}\!\left(\frac{\|\vec s_{\mathrm{target}}\|_2^2}{\|\vec e_{\mathrm{noise}}\|_2^2}\right).
\end{aligned}\tag{0-20}$$

先用 $2$ 点实语音玩具例体会尺度不变性：设干净语音片段 $\vec s = [1, 1]^\top$，含噪估计 $\hat{\vec s} = [3, 1]^\top$。代入式(0-20)得缩放投影 $\vec s_{\mathrm{target}} = [2, 2]^\top$（能量 $8$）与正交失真 $\vec e_{\mathrm{noise}} = [1, -1]^\top$（能量 $2$），故 $\mathrm{SI\text{-}SDR} = 10\log_{10}(8/2) \approx +6.02\ \mathrm{dB}$。

如果把估计音量整体放大 $5$ 倍变为 $[15, 5]^\top$，目标与残差能量会同时乘以 $25$，比值不变，SI-SDR 依然严格保持 $+6.02\ \mathrm{dB}$。

核对正交投影矩阵 $\mathbf P = \mathbf P_{\mathcal R(\mathbf A)}$ 的三条代数性质：

- **共轭自对称**：记 $\mathbf M^{-H} \triangleq (\mathbf M^H)^{-1} = (\mathbf M^{-1})^H$；因 $(\mathbf A^H\mathbf A)^H = \mathbf A^H\mathbf A$，故 $(\mathbf A^H\mathbf A)^{-H} = (\mathbf A^H\mathbf A)^{-1}$，由此 $\mathbf P^H = \mathbf A(\mathbf A^H\mathbf A)^{-H}\mathbf A^H = \mathbf P$（满足 §0.2.5 的厄米对称性）。
- **幂等性与特征值只取 $\{0, 1\}$**：直接相乘得 $\mathbf P^2 = \mathbf A(\mathbf A^H\mathbf A)^{-1}(\mathbf A^H\mathbf A)(\mathbf A^H\mathbf A)^{-1}\mathbf A^H = \mathbf P$。设 $\mathbf P\vec v = \lambda\vec v$（$\vec v \neq \vec 0$），两边再左乘 $\mathbf P$ 得 $\lambda\vec v = \mathbf P\vec v = \mathbf P^2\vec v = \lambda^2\vec v$，即 $(\lambda^2 - \lambda)\vec v = \vec 0$，故特征值只能取 $0$ 或 $1$。
- **迹等于子空间维数**：由式(0-17)迹循环置换律得 $\operatorname{tr}(\mathbf P) = \operatorname{tr}\!\bigl((\mathbf A^H\mathbf A)^{-1}\mathbf A^H\mathbf A\bigr) = \operatorname{tr}(\mathbf I_K) = K$。

因为 $\vec b = \vec b_\parallel + \vec b_\perp$ 且垂直分量与列空间分量满足 $\vec b_\parallel^H\vec b_\perp = \vec b^H\mathbf P^H(\mathbf I_M - \mathbf P)\vec b = \vec b^H(\mathbf P - \mathbf P^2)\vec b = 0$，展开模平方 $\|\vec b_\parallel + \vec b_\perp\|_2^2 = \|\vec b_\parallel\|_2^2 + \vec b_\parallel^H\vec b_\perp + \vec b_\perp^H\vec b_\parallel + \|\vec b_\perp\|_2^2$ 时两个交叉项精确归零，便得到复空间勾股定理 $\|\vec b\|_2^2 = \|\vec b_\parallel\|_2^2 + \|\vec b_\perp\|_2^2$。

式(0-20)第二行也指出了 SI-SDR 的物理边界：当目标说话人处于静音段、参考波形 $\vec s = \vec 0$ 时，分母 $\|\vec s\|_2^2 = 0$ 会引发除零奇异性，第 15 章条件目标提取在静音段需切换到专用能量损失函数。

**锚点手算 0-3（复列空间投影逐项复算；`E00-06` 采用独立新矩阵）。**

取观测向量 $\vec b = [1, 1, 0]^\top$（$\|\vec b\|_2^2 = 2$）与满列秩复矩阵 $\mathbf A \in \mathbb{C}^{3\times 2}$（注意其共轭转置第 $3$ 列 $+\mathrm{j}$ 取共轭变为 $-\mathrm{j}$）：

$$\mathbf A = \begin{bmatrix}1 & 0\\ 0 & 1\\ \mathrm{j} & 1\end{bmatrix},\qquad
\mathbf A^H = \begin{bmatrix}1 & 0 & -\mathrm{j}\\ 0 & 1 & 1\end{bmatrix}.$$

逐项手算 Gram 矩阵、投影系数与正交分解：

$$\begin{aligned}
\mathbf A^H\mathbf A &= \begin{bmatrix}1\cdot 1 + 0 + (-\mathrm{j})\mathrm{j} & 0 + 0 + (-\mathrm{j})\cdot 1\\ 0 + 0 + 1\cdot\mathrm{j} & 0 + 1\cdot 1 + 1\cdot 1\end{bmatrix}\\
&= \begin{bmatrix}2 & -\mathrm{j}\\ \mathrm{j} & 2\end{bmatrix}\quad(\det = 4 - 1 = 3),\\
(\mathbf A^H\mathbf A)^{-1} &= \frac{1}{3}\begin{bmatrix}2 & \mathrm{j}\\ -\mathrm{j} & 2\end{bmatrix},\qquad
\mathbf A^H\vec b = \begin{bmatrix}1\\ 1\end{bmatrix},\\
\hat{\vec z} &= (\mathbf A^H\mathbf A)^{-1}\mathbf A^H\vec b = \frac{1}{3}\begin{bmatrix}2+\mathrm{j}\\ 2-\mathrm{j}\end{bmatrix},\\
\vec b_\parallel &= \mathbf A\hat{\vec z} = \frac{1}{3}\begin{bmatrix}2+\mathrm{j}\\ 2-\mathrm{j}\\ \mathrm{j}(2+\mathrm{j}) + (2-\mathrm{j})\end{bmatrix}\\
&= \frac{1}{3}\begin{bmatrix}2+\mathrm{j}\\ 2-\mathrm{j}\\ 1+\mathrm{j}\end{bmatrix},\\
\vec b_\perp &= \vec b - \vec b_\parallel = \frac{1}{3}\begin{bmatrix}1-\mathrm{j}\\ 1+\mathrm{j}\\ -1-\mathrm{j}\end{bmatrix}.
\end{aligned}$$

核对正交内积：

$$\begin{aligned}
\vec b_\parallel^H\vec b_\perp
&= \frac{1}{9}\bigl((2-\mathrm{j})(1-\mathrm{j}) + (2+\mathrm{j})(1+\mathrm{j})\\
&\quad + (1-\mathrm{j})(-1-\mathrm{j})\bigr)\\
&= \frac{1}{9}\bigl((1-\mathrm{j}3) + (1+\mathrm{j}3) - 2\bigr) = 0.
\end{aligned}$$

两分量模平方为 $\|\vec b_\parallel\|_2^2 = \frac{5+5+2}{9} = \frac{4}{3}$、$\|\vec b_\perp\|_2^2 = \frac{2+2+2}{9} = \frac{2}{3}$，相加恰等于 $2 = \|\vec b\|_2^2$。

这一闭式做法的数值边界在于：当 $\mathbf A$ 的两列近乎共线、$\det(\mathbf A^H\mathbf A)$ 接近零时，显式形成 $\mathbf A^H\mathbf A$ 再求逆会把微弱舍入误差急剧放大（§0.3.3 将把这种敏感度量化为条件数平方律），工程上应改用 §0.3.3 的 QR 或 SVD 构造列空间标准正交基 $\mathbf U_r$ 并以 $\mathbf P_{\mathcal R(\mathbf A)} = \mathbf U_r\mathbf U_r^H$ 计算投影。

<a name="sec-0-3-2"></a>

#### 0.3.2 Cholesky 分解与预白化

实际算法中每次求 $\mathbf R^{1/2}$ 都要做完整特征分解，计算开销较大。对严格正定厄米阵 $\mathbf R \succ \mathbf 0$，改用 **Cholesky 下三角分解** $\mathbf R = \mathbf L\mathbf L^H$（主对角元 $L_{jj} > 0$）的算力只有高斯消元的一半，在 $2\times 2$ 玩具例上逐项展开 $\mathbf L\mathbf L^H = \mathbf R$ 即可看清递推来源：

$$\begin{aligned}
&\begin{bmatrix}L_{11} & 0\\ L_{21} & L_{22}\end{bmatrix}
\begin{bmatrix}L_{11} & L_{21}^*\\ 0 & L_{22}\end{bmatrix}\\
&\quad = \begin{bmatrix}L_{11}^2 & L_{11}L_{21}^*\\ L_{21}L_{11} & \lvert L_{21}\rvert^2 + L_{22}^2\end{bmatrix}\\
&\quad = \begin{bmatrix}R_{11} & R_{12}\\ R_{21} & R_{22}\end{bmatrix}.
\end{aligned}$$

对照各元素依次解出 $L_{11} = \sqrt{R_{11}}$、$L_{21} = R_{21} / L_{11}$ 与 $L_{22} = \sqrt{R_{22} - \lvert L_{21}\rvert^2}$；推广到一般 $M\times M$ 严格正定厄米阵，逐列递推公式为：

$$\begin{aligned}
\mathbf R &= \mathbf L\mathbf L^H\quad\Longleftrightarrow\quad
L_{jj} = \sqrt{R_{jj} - \sum_{k=1}^{j-1}\lvert L_{jk}\rvert^2},\\
L_{ij} &= \frac{1}{L_{jj}}\!\left(R_{ij} - \sum_{k=1}^{j-1} L_{ik}L_{jk}^*\right)\qquad(i > j).
\end{aligned}$$

代入具体正定阵可得 $L_{11} = 2$、$L_{21} = 1$、$L_{22} = \sqrt{5-1} = 2$：

$$\mathbf R = \begin{bmatrix}4 & 2\\ 2 & 5\end{bmatrix}
\quad\Longrightarrow\quad
\mathbf L = \begin{bmatrix}2 & 0\\ 1 & 2\end{bmatrix}.$$

与噪声着色互逆的操作称为**预白化（pre-whitening）**：将协方差为 $\mathbf R$ 的相关噪声观测 $\vec v$ 左乘 $\mathbf L^{-1}$（或 $\mathbf R^{-1/2}$），输出协方差变为 $\mathbf L^{-1}(\mathbf L\mathbf L^H)\mathbf L^{-H} = \mathbf I_M$，把任意倾斜椭圆分布的相关噪声还原成各向同性的标准白噪声（§0.3.6 广义特征值与 §0.5.3 广义最小二乘均以此为核心引擎）。

![图131 厄米协方差椭球与 Cholesky 预白化几何变换](../figures/fig131_hermitian_whitening_geometry.png)

读图 131 时，可顺着左右两幅几何变换观察预白化到底改变了什么：

- **左图（原始观测空间中的相关噪声椭球）**：相关噪声在不同方向上起伏强弱悬殊，等概率轮廓呈倾斜椭圆（长轴对应强相关噪声方向，短轴对应较安静方向），此时直接拿欧氏距离比较各方向会偏袒低噪轴。
- **右图（左乘 $\mathbf L^{-1}$ 后的预白化空间）**：Cholesky 逆因子沿椭圆主轴定向缩放并消去倾斜相关性，将噪声等概率轮廓还原成各向同性的单位正圆（协方差 $\mathbf I$），目标向量也随之偏转，从而把相关噪声下的优化直接变回标准白噪声问题。

需要注意正定性与可逆性的区别：可逆仅要求所有特征值非零（$\lambda_m \neq 0$），而正定要求所有特征值严格为正（$\lambda_m > 0$）。若因差分估计误差出现负特征值，Cholesky 分解会在开平方根时中止报错，强行求逆也会得到非物理的负功率。

<a name="sec-0-3-3"></a>

#### 0.3.3 奇异值分解（SVD）、条件数与 Tikhonov 正则化

**1. 奇异值分解的几何直觉与 $2\times 2$ 椭圆玩具例**

在声学成像字典（[第 12 章 §12.7](12_acoustic-imaging.md#sec-12-7)）或双耳匹配矩阵（[第 14 章 §14.5](14_spatial-wearable-arrays.md#sec-14-5)）中，传播矩阵 $\mathbf G \in \mathbb{C}^{M\times N}$ 常常是长方形或非对称的，不能直接套用方阵特征分解。但奇异值分解（SVD）告诉我们一个极直观的几何事实：任何线性矩阵变换都只是“先把输入空间旋转对齐主轴（$\mathbf V^H$）$\to$ 再沿各正交轴独立拉伸 $\sigma_i$ 倍（$\boldsymbol{\Sigma}$）$\to$ 最后在输出空间旋转摆放（$\mathbf U$）”三步复合，把单位圆精确映成一个椭圆。

先看一个可手算的 $2\times 2$ 椭圆玩具例，取非对称矩阵 $\mathbf G$ 并直接计算 $\mathbf G^\top\mathbf G$：

$$\mathbf G = \frac{1}{\sqrt{2}}\begin{bmatrix}3 & -1\\ 3 & 1\end{bmatrix},\qquad
\mathbf G^\top\mathbf G = \begin{bmatrix}9 & 0\\ 0 & 1\end{bmatrix}.$$

它的两列分别是沿 $45^\circ$ 方向、长度为 $3$ 的 $\vec g_1 = \frac{3}{\sqrt{2}}[1, 1]^\top$ 与沿 $135^\circ$ 方向、长度为 $1$ 的 $\vec g_2 = \frac{1}{\sqrt{2}}[-1, 1]^\top$。

由此读出右奇异阵 $\mathbf V = \mathbf I_2$、奇异值 $\sigma_1 = 3$ 与 $\sigma_2 = 1$、左奇异向量 $\vec u_1 = \frac{1}{\sqrt{2}}[1, 1]^\top$ 与 $\vec u_2 = \frac{1}{\sqrt{2}}[-1, 1]^\top$：$\mathbf G$ 把输入单位圆的水平轴拉长 $3$ 倍、竖直轴保持 $1$ 倍，再整体逆时针旋转 $45^\circ$。

对一般复矩阵 $\mathbf G \in \mathbb{C}^{M\times N}$，利用 $\mathbf G^H\mathbf G \in \mathbb{C}^{N\times N}$ 恒为厄米半正定阵这一事实，对其做式(0-19)谱分解得 $\mathbf G^H\mathbf G = \mathbf V\boldsymbol{\Lambda}\mathbf V^H$。记前 $r = \operatorname{rank}(\mathbf G)$ 个正特征值的平方根为**奇异值** $\sigma_i = \sqrt{\lambda_i} > 0$，定义左奇异向量 $\vec u_i = \frac{1}{\sigma_i}\mathbf G\vec v_i$（即 $\mathbf G\vec v_i = \sigma_i\vec u_i$）。核验正交性：

$$\begin{aligned}
\vec u_i^H\vec u_j &= \frac{1}{\sigma_i\sigma_j}\vec v_i^H(\mathbf G^H\mathbf G)\vec v_j\\
&= \frac{\lambda_j}{\sigma_i\sigma_j}\vec v_i^H\vec v_j = \delta_{ij},
\end{aligned}$$

其中 $\delta_{ij}$ 为 Kronecker $\delta$ 符号（$i = j$ 时取 $1$，否则取 $0$）。至于剩余 $j > r$ 的零特征值列（$\lambda_j = 0$），直接算模平方得 $\|\mathbf G\vec v_j\|_2^2 = \vec v_j^H(\mathbf G^H\mathbf G)\vec v_j = \lambda_j\|\vec v_j\|_2^2 = 0$，故必有 $\mathbf G\vec v_j = \vec 0$。

将 $\vec u_1, \ldots, \vec u_r$ 补全为 $M\times M$ 酉矩阵 $\mathbf U$，把上述 $N$ 列关系 $\mathbf G\vec v_i = \sigma_i\vec u_i$（$i \le r$）与 $\mathbf G\vec v_j = \vec 0$（$j > r$）并排拼成矩阵等式 $\mathbf G\mathbf V = \mathbf U\boldsymbol{\Sigma}$，两端同右乘 $\mathbf V^H$（利用 $\mathbf V\mathbf V^H = \mathbf I_N$），就完成了 **SVD** $\mathbf G = \mathbf U\boldsymbol{\Sigma}\mathbf V^H$ 及其**紧致（thin）形式** $\mathbf G = \mathbf U_r\boldsymbol{\Sigma}_r\mathbf V_r^H$ 的构造闭环。下表对照两类 SVD 各因子的矩阵维数与几何作用：

| 因子 | 完整 SVD 维数 | 紧致 SVD 维数 | 几何含义与性质 |
|---|---|---|---|
| $\mathbf U$ / $\mathbf U_r$ | $M\times M$ | $M\times r$ | 输出空间标准正交基（前 $r$ 列张成列空间 $\mathcal R(\mathbf G)$） |
| $\boldsymbol{\Sigma}$ / $\boldsymbol{\Sigma}_r$ | $M\times N$ | $r\times r$ | 非负奇异值对角阵 $\sigma_1 \ge \cdots \ge \sigma_r > 0$（沿各主轴拉伸倍数） |
| $\mathbf V^H$ / $\mathbf V_r^H$ | $N\times N$ | $r\times N$ | 输入空间标准正交基（前 $r$ 列张成行共轭空间 $\mathcal R(\mathbf G^H)$） |

对满列秩（$r = N$）矩阵，定义**二范数条件数（condition number）** $\kappa_2(\mathbf G) \triangleq \sigma_1 / \sigma_r \ge 1$，衡量输出椭圆最长轴与最短轴的扁平比。

同时，令 $\tilde{\vec x} = \mathbf V^H\vec x$，由酉矩阵保范性可得 $\|\mathbf G\vec x\|_2^2 = \sum_{i=1}^r \sigma_i^2\lvert\tilde x_i\rvert^2 \le \sigma_1^2\|\vec x\|_2^2$，在 $\vec x = \vec v_1$ 处取等，故谱二范数 $\|\mathbf G\|_2 = \sigma_1$；同理伪逆满足 $\|\mathbf G^+\|_2 = 1/\sigma_r$。这里 $\boldsymbol{\Sigma}^+ \in \mathbb{R}^{N\times M}$ 由 $\boldsymbol{\Sigma}$ 先转置形状、再将每个非零奇异值取倒数 $\sigma_i \mapsto 1/\sigma_i$（其余零元保持为零）构成。当 $\mathbf G$ 满列秩（$r = N$）时，将紧致 SVD $\mathbf G = \mathbf U_N\boldsymbol{\Sigma}_N\mathbf V^H$ 代入 §0.3.1 的正规方程左逆即可核验两者完全一致：

$$(\mathbf G^H\mathbf G)^{-1}\mathbf G^H = (\mathbf V\boldsymbol{\Sigma}_N^2\mathbf V^H)^{-1}(\mathbf V\boldsymbol{\Sigma}_N\mathbf U_N^H) = \mathbf V\boldsymbol{\Sigma}_N^{-2}(\mathbf V^H\mathbf V)\boldsymbol{\Sigma}_N\mathbf U_N^H = \mathbf V\boldsymbol{\Sigma}_N^{-1}\mathbf U_N^H = \mathbf G^+.$$

汇总 **SVD**、**Moore–Penrose 伪逆** $\mathbf G^+$ 与满列秩下的**正规方程条件数平方律**：

$$\begin{aligned}
\mathbf G &= \mathbf U\boldsymbol{\Sigma}\mathbf V^H = \sum_{i=1}^r \sigma_i\,\vec u_i\vec v_i^H\qquad(\sigma_1 \ge \cdots \ge \sigma_r > 0),\\
\mathbf G^+ &= \mathbf V\boldsymbol{\Sigma}^+\mathbf U^H = \sum_{i=1}^r \frac{1}{\sigma_i}\,\vec v_i\vec u_i^H,\\
\kappa_2(\mathbf G^H\mathbf G) &= \frac{\sigma_1^2}{\sigma_r^2} = \kappa_2(\mathbf G)^2.
\end{aligned}\tag{0-21}$$

需要留意两项数值规律：若 $r < N$，$\mathbf G^H\mathbf G$ 奇异，其通常二范数条件数为无穷，不能把非零奇异值之比误作该奇异矩阵的条件数。

在列秩亏损或欠定情形下，为什么伪逆 $\hat{\vec x} = \mathbf G^+\vec y$ 是所有最小二乘解中二范数最小的那一个？因为任意最小二乘解都可写为 $\vec x = \mathbf G^+\vec y + \vec z$，其中 $\vec z \in \mathcal N(\mathbf G)$。

由于 $\mathbf G^+\vec y \in \mathcal R(\mathbf G^H)$ 与零空间向量 $\vec z$ 正交，勾股定理给出 $\|\vec x\|_2^2 = \|\mathbf G^+\vec y\|_2^2 + \|\vec z\|_2^2$，唯一在 $\vec z = \vec 0$ 时取极小。

当 $\mathbf G$ 满列秩时，求解最小二乘宜优先使用 **QR 分解**——通过 Gram–Schmidt 或 Householder 镜像把 $\mathbf G = \mathbf Q\mathbf R$ 拆成列正交阵与上三角阵，回代解 $\mathbf R\vec x = \mathbf Q^H\vec y$。这样做能把条件数维持在 $\kappa_2(\mathbf G) = \sigma_1/\sigma_r$，避免正规方程 $\mathbf G^H\mathbf G$ 把条件数平方为 $\kappa_2(\mathbf G)^2$（例如 $\kappa_2 = 10^5$ 平方后升至 $10^{10}$，双精度损失约 $10$ 位有效数字）。

**2. 病态逆噪声放大与 Tikhonov / TSVD 正则化**

设真实观测满足 $\vec y = \vec y_0 + \Delta\vec y$（$\vec y_0 = \mathbf G\vec x_{\mathrm{true}}$），且**真值无零空间失明分量，即 $\vec x_{\mathrm{true}} \in \mathcal R(\mathbf G^H)$**（$\mathbf G$ 列满秩时自动满足）。

此时 $\mathbf G^+\mathbf G\vec x_{\mathrm{true}} = \vec x_{\mathrm{true}}$，直接施用伪逆得 $\mathbf G^+\vec y = \vec x_{\mathrm{true}} + \sum_{i=1}^r \frac{\vec u_i^H\Delta\vec y}{\sigma_i}\vec v_i$；若 $\vec x_{\mathrm{true}}$ 含零空间分量，该分量会被 $\mathbf G$ 湮灭而无法还原。一旦存在微弱奇异值 $\sigma_r \ll \sigma_1$，落在 $\vec u_r$ 方向的微弱噪声就会被 $1/\sigma_r$ 剧烈放大。

把两条范数界 $\|\Delta\vec x\|_2 = \|\mathbf G^+\Delta\vec y\|_2 \le \frac{1}{\sigma_r}\|\Delta\vec y\|_2$ 与 $\|\vec y_0\|_2 = \|\mathbf G\vec x_{\mathrm{true}}\|_2 \le \sigma_1\|\vec x_{\mathrm{true}}\|_2$ 相乘，再同除正数 $\|\vec x_{\mathrm{true}}\|_2\|\vec y_0\|_2$（对非零 $\vec x_{\mathrm{true}} \in \mathcal R(\mathbf G^H)$），得到相对误差紧界：

$$\frac{\|\Delta\vec x\|_2}{\|\vec x_{\mathrm{true}}\|_2} \le \kappa_2(\mathbf G)\frac{\|\Delta\vec y\|_2}{\|\vec y_0\|_2}.$$

![图118 SVD 几何三步变换与病态求逆噪声放大及 Tikhonov 阻尼](../figures/fig118_svd_geometry_conditioning.png)

读图 118 时，可将左右两幅子图分别对应到正演拉伸与病态反演：

- **子图 (a) SVD 三步几何变换与秩一截断**：输入单位圆依次经历 $\mathbf V^H$ 旋转对齐、$\boldsymbol{\Sigma}$ 沿正交主轴按 $(\sigma_1 = 3, \sigma_2 = 1)$ 拉伸与 $\mathbf U$ 旋转摆放，成为倾斜椭圆；丢弃短轴 $\sigma_2$ 便得到沿长轴的一维秩一最佳逼近。
- **子图 (b) 高条件数逆映射与 Tikhonov 阻尼**：扁椭圆求逆 $\mathbf G^+$ 会把沿短轴的微小观测噪声拉伸放大 $1/\sigma_2$ 倍；加入 Tikhonov 岭参数 $\varepsilon$ 后，弱奇异模态增益被平滑压低，阻断了噪声失控发散。

为了驯服弱奇异模态的噪声放大，先看最简单的 **1D 标量 Tikhonov 特例**：假设观测只有一个数 $y = \sigma x + n$。当通道增益极弱（如 $\sigma = 0.01$）时，直接求逆 $\hat x = y/\sigma$ 会把噪声 $n$ 放大 $100$ 倍；若在误差上加一项权重能量惩罚，最小化 $(\sigma x - y)^2 + \varepsilon x^2$（$\varepsilon > 0$），令一阶导数为零并整理得到：

$$\hat x_\varepsilon = \frac{\sigma}{\sigma^2 + \varepsilon}\,y = \frac{\sigma^2}{\sigma^2 + \varepsilon}\cdot\frac{y}{\sigma}.$$

规律一目了然：当 $\sigma$ 很大（$\sigma^2 \gg \varepsilon$）时，因子 $\frac{\sigma^2}{\sigma^2+\varepsilon} \approx 1$，几乎原样保留；当 $\sigma$ 极小（$\sigma^2 \ll \varepsilon$）时，分母被 $\varepsilon$ 托住，增益平缓回落到 $\sigma/\varepsilon \to 0$，不再除零发散。

现在把这一招推广到多维矩阵，引入 **Tikhonov（岭回归 / 对角加载）**目标 $J_\varepsilon(\vec x) = \|\mathbf G\vec x - \vec y\|_2^2 + \varepsilon\|\vec x\|_2^2$（绝对加载量 $\varepsilon > 0$）。借助酉矩阵保范性做正交坐标旋转 $\tilde{\vec x} = \mathbf V^H\vec x$、$\tilde{\vec y} = \mathbf U^H\vec y$（第 $i$ 个分量 $\tilde y_i = \vec u_i^H\vec y$），原矩阵目标完全解耦为逐模态标量之和：

$$\begin{aligned}
J_\varepsilon(\vec x)
&= \|\boldsymbol{\Sigma}\tilde{\vec x} - \tilde{\vec y}\|_2^2 + \varepsilon\|\tilde{\vec x}\|_2^2\\
&= \sum_{i=1}^r \Bigl(\lvert\sigma_i\tilde x_i - \tilde y_i\rvert^2 + \varepsilon\lvert\tilde x_i\rvert^2\Bigr)\\
&\quad + \sum_{i>r}^M \lvert\tilde y_i\rvert^2 + \varepsilon\sum_{i>r}^N \lvert\tilde x_i\rvert^2.
\end{aligned}$$

对每个模态项做复数配方展开，先展开二次项再提取公因子 $(\sigma_i^2 + \varepsilon)$ 配成完全模平方：

$$\begin{aligned}
&\lvert\sigma_i\tilde x_i - \tilde y_i\rvert^2 + \varepsilon\lvert\tilde x_i\rvert^2\\
&\quad = (\sigma_i^2 + \varepsilon)\lvert\tilde x_i\rvert^2
- \sigma_i\tilde x_i^*\tilde y_i\\
&\qquad - \sigma_i\tilde x_i\tilde y_i^* + \lvert\tilde y_i\rvert^2\\
&\quad = (\sigma_i^2 + \varepsilon)\left\lvert\tilde x_i - \frac{\sigma_i}{\sigma_i^2 + \varepsilon}\tilde y_i\right\rvert^2\\
&\qquad + \frac{\varepsilon}{\sigma_i^2 + \varepsilon}\lvert\tilde y_i\rvert^2.
\end{aligned}$$

唯一极小点落在 $\tilde x_i = \frac{\sigma_i}{\sigma_i^2 + \varepsilon}\tilde y_i$（$i > r$ 时 $\tilde x_i = 0$）。左乘 $\mathbf V$ 回到原坐标，并与正规方程交叉核验：把 $\mathbf G = \mathbf U\boldsymbol{\Sigma}\mathbf V^H$ 与 $\mathbf I_N = \mathbf V\mathbf V^H$ 代入 $(\mathbf G^H\mathbf G + \varepsilon\mathbf I_N)^{-1}\mathbf G^H\vec y$，利用酉阵消去 $\mathbf V^H\mathbf V = \mathbf I_N$：

$$\begin{aligned}
(\mathbf G^H\mathbf G + \varepsilon\mathbf I_N)^{-1}\mathbf G^H\vec y
&= \mathbf V\bigl(\boldsymbol{\Sigma}^\top\boldsymbol{\Sigma} + \varepsilon\mathbf I_N\bigr)^{-1}\mathbf V^H\bigl(\mathbf V\boldsymbol{\Sigma}^\top\mathbf U^H\vec y\bigr)\\
&= \mathbf V\bigl(\boldsymbol{\Sigma}^\top\boldsymbol{\Sigma} + \varepsilon\mathbf I_N\bigr)^{-1}\boldsymbol{\Sigma}^\top\mathbf U^H\vec y
= \sum_{i=1}^r \frac{\sigma_i}{\sigma_i^2 + \varepsilon}(\vec u_i^H\vec y)\vec v_i.
\end{aligned}$$

这就把正规方程写法与奇异值谱收缩逐项打通，汇总 **Tikhonov 软收缩**与**截断 SVD（TSVD）硬门限**（相对门限 $\rho \ge 0$）两条闭式解：

$$\begin{aligned}
\hat{\vec x}_\varepsilon &= (\mathbf G^H\mathbf G + \varepsilon\mathbf I_N)^{-1}\mathbf G^H\vec y\\
&= \sum_{i=1}^r w_i(\varepsilon)\,\frac{\vec u_i^H\vec y}{\sigma_i}\,\vec v_i,\\
w_i(\varepsilon) &\triangleq \frac{\sigma_i^2}{\sigma_i^2 + \varepsilon},\\
\hat{\vec x}_{\mathrm{TSVD}} &= \sum_{\sigma_i > \rho\sigma_1} \frac{\vec u_i^H\vec y}{\sigma_i}\,\vec v_i.
\end{aligned}\tag{0-22}$$

检查两端极限：对强模态（$\sigma_i^2 \gg \varepsilon$），收缩因子 $\frac{\sigma_i^2}{\sigma_i^2 + \varepsilon} \to 1$，几乎无偏保留；对病态弱模态（$\sigma_i^2 \ll \varepsilon$），有效逆增益从发散的 $1/\sigma_i$ 平滑压低到 $\sigma_i/\varepsilon \to 0$。

全书统一区分两类协方差对角加载记号：**绝对对角加载**记为 $\mathbf R + \varepsilon\mathbf I$（$\varepsilon$ 与功率同量纲，输入整体缩放时会改变正则强度）；**无量纲相对对角加载**记为 $\mathbf R + \alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\mathbf R)}{M}\mathbf I$，它随输入尺度自动缩放，但在纯静音 $\operatorname{tr}(\mathbf R) = 0$ 时需加底噪下限保护（见 `E00-07` 与[附录 A §16.3](16_appendix-symbols-math.md#sec-16-3)）。

若在学习 ESPRIT 或子空间微扰分析（[第 4 章 §4.6](04_doa-estimation.md#sec-4-6)）时需要最佳低秩逼近（Eckart–Young–Mirsky 定理）、总体最小二乘（TLS）及 Weyl / Davis–Kahan 子空间微扰界，可查阅 [附录 C §18.3.1](18_appendix-advanced-math.md#sec-18-3-1)。

<a name="sec-0-3-4"></a>

#### 0.3.4 Woodbury 矩阵求逆恒等式

在递推最小二乘（RLS，[第 6 章 §6.6.4](06_aec.md#sec-6-6-4)）、在线 WPE（[第 7 章 §7.4](07_wpe-dereverberation.md#sec-7-4)）与单干扰解析 MVDR 中，协方差矩阵常写成“易求逆基底 $\mathbf A \in \mathbb{C}^{M\times M}$ 加上低秩修正 $\mathbf U\mathbf C\mathbf V$”，其中 $\mathbf U \in \mathbb{C}^{M\times K}$、$\mathbf C \in \mathbb{C}^{K\times K}$、$\mathbf V \in \mathbb{C}^{K\times M}$ 且 $K \ll M$。

先看 **1D 标量特例与秩一直觉**：对正数 $a$ 与增量 $c u^2$，简单通分就能把“相加后的倒数”改写成“原倒数减去一项修正”：

$$\frac{1}{a + c u^2} = \frac{1}{a} - \frac{c u^2}{a(a + c u^2)} = a^{-1} - a^{-1}u\bigl(c^{-1} + u a^{-1} u\bigr)^{-1} u a^{-1}.$$

推广到 $M$ 支麦克风时，往底噪阵里加入单个点干扰 $\sigma_i^2\vec u\vec u^H$（秩一）或 $K$ 个点干扰 $\mathbf U\mathbf C\mathbf V$（秩 $K$），几何上只沿着这 $K$ 个方向弯曲了原矩阵，不必每次都重做 $O(M^3)$ 整阵求逆。

**分块消元四步推导 Woodbury 引理**：不必死背结论再去乘积验算，我们直接解线性方程组 $(\mathbf A + \mathbf U\mathbf C\mathbf V)\vec x = \vec b$。引入 $K$ 维辅助向量 $\vec y \triangleq \mathbf C\mathbf V\vec x$，在 $\mathbf A$、$\mathbf C$ 与小矩阵 $\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U$ 均可逆的条件下，分四步消元：

1. 把原方程改写为 $\mathbf A\vec x + \mathbf U\vec y = \vec b$，解出 $\vec x = \mathbf A^{-1}(\vec b - \mathbf U\vec y)$；
2. 把辅助定义改写为 $\mathbf C^{-1}\vec y - \mathbf V\vec x = \vec 0$；
3. 将第 1 步的 $\vec x$ 代入第 2 步，消去高维变量 $\vec x$：
   $$\begin{aligned}
   &\mathbf C^{-1}\vec y - \mathbf V\mathbf A^{-1}(\vec b - \mathbf U\vec y) = \vec 0\\
   &\quad \Longrightarrow\quad
   \bigl(\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U\bigr)\vec y = \mathbf V\mathbf A^{-1}\vec b;
   \end{aligned}$$
4. 解出低维向量 $\vec y = (\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U)^{-1}\mathbf V\mathbf A^{-1}\vec b$，代回第 1 步便得到任意 $\vec b$ 下的解 $\vec x = \bigl[\mathbf A^{-1} - \mathbf A^{-1}\mathbf U(\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U)^{-1}\mathbf V\mathbf A^{-1}\bigr]\vec b$。

由于 $\vec b$ 任意，方括号内的矩阵正是 $(\mathbf A + \mathbf U\mathbf C\mathbf V)^{-1}$，这便是 **Sherman–Morrison–Woodbury 矩阵求逆引理**（把求逆规模从 $O(M^3)$ 降至 $O(K^3)$）：

$$\begin{aligned}
&(\mathbf A + \mathbf U\mathbf C\mathbf V)^{-1}\\
&\quad = \mathbf A^{-1} - \mathbf A^{-1}\mathbf U\bigl(\mathbf C^{-1} + \mathbf V\mathbf A^{-1}\mathbf U\bigr)^{-1}\mathbf V\mathbf A^{-1}.
\end{aligned}\tag{0-23}$$

下面逐步从式(0-23)导出单干扰情形的 **Sherman–Morrison 秩一求逆公式**：取 $K = 1$、$\mathbf A = \sigma_n^2\mathbf I_M$（$\mathbf A^{-1} = \frac{1}{\sigma_n^2}\mathbf I_M$）、$\mathbf U = \vec u$、$\mathbf C = [\sigma_i^2]$（$\mathbf C^{-1} = \sigma_i^{-2}$）、$\mathbf V = \vec u^H$ 代入式(0-23)：

$$\begin{aligned}
\bigl(\sigma_n^2\mathbf I_M + \sigma_i^2\vec u\vec u^H\bigr)^{-1}
&= \frac{1}{\sigma_n^2}\mathbf I_M\\
&\quad - \frac{1}{\sigma_n^4}\vec u\left(\frac{1}{\sigma_i^2} + \frac{\vec u^H\vec u}{\sigma_n^2}\right)^{-1}\vec u^H\\
&= \frac{1}{\sigma_n^2}\mathbf I_M\\
&\quad - \frac{\sigma_i^2\,\vec u\vec u^H}{\sigma_n^2(\sigma_n^2 + \sigma_i^2\|\vec u\|_2^2)}.
\end{aligned}\tag{0-24}$$

第二行是将标量分数的分子分母同乘 $\sigma_n^2\sigma_i^2$ 约分得到的。把式(0-24)右乘干扰导向矢量 $\vec u$，记阵列级干扰噪声比 $\mathrm{INR} = \frac{\sigma_i^2\|\vec u\|_2^2}{\sigma_n^2}$，可得：

$$\begin{aligned}
\mathbf R^{-1}\vec u
&= \frac{1}{\sigma_n^2}\vec u\\
&\quad - \frac{\sigma_i^2\|\vec u\|_2^2}{\sigma_n^2(\sigma_n^2 + \sigma_i^2\|\vec u\|_2^2)}\,\vec u\\
&= \frac{1}{\sigma_n^2(1+\mathrm{INR})}\vec u.
\end{aligned}$$

看一个极小 $2\times 2$ 整数手算例：取 $\sigma_n^2 = 1$、$\sigma_i^2 = 2$、$\vec u = [1, 1]^\top$（$\|\vec u\|_2^2 = 2,\ \mathrm{INR} = 4$）。矩阵 $\mathbf R = \mathbf I_2 + 2\vec u\vec u^\top$ 与式(0-24)逆阵分别为：

$$\begin{aligned}
\mathbf R &= \begin{bmatrix}3 & 2\\ 2 & 3\end{bmatrix},\\
\mathbf R^{-1} &= \mathbf I_2 - \frac{2}{1 + 4}\begin{bmatrix}1 & 1\\ 1 & 1\end{bmatrix}
= \frac{1}{5}\begin{bmatrix}3 & -2\\ -2 & 3\end{bmatrix},
\end{aligned}$$

核验 $\mathbf R\mathbf R^{-1} = \mathbf I_2$ 且 $\mathbf R^{-1}\vec u = \frac{1}{5}\vec u = (1+\mathrm{INR})^{-1}\vec u$，清晰说明协方差求逆如何在强干扰方向压出深度为 $(1+\mathrm{INR})^{-1}$ 的自适应零陷。

工程在线实现中需要注意一条数值边界：连续多帧执行秩一减法递推更新逆协方差 $\mathbf P$ 时，浮点舍入累积会逐渐破坏厄米对称性与正定性，建议定期执行对称化 $\mathbf P \leftarrow \frac{1}{2}(\mathbf P + \mathbf P^H)$ 或改用 Cholesky / QR 平方根递推。

一般分块矩阵的 LDU 分解、舒尔补（Schur complement）求逆及 Sylvester 行列式恒等式收录于 [附录 C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2)。

<a name="sec-0-3-5"></a>

#### 0.3.5 Toeplitz、循环矩阵与离散傅里叶对角化

阵列信号处理中的许多快速算法与多源可辨识性定理，都来自下面三类高度规则的结构矩阵：

1. **Toeplitz 矩阵（平稳自相关与均匀线阵协方差）**：沿每条平行于主对角线的斜线元素完全相等，即 $T_{ij} = t_{i-j}$，只需 $O(N)$ 存储而非 $O(N^2)$。典型例子包括第 2、4、6 章的平稳语音自相关阵与均匀线阵扩散噪声相干阵；若矩阵同时厄米对称，还满足 $t_{-k} = t_k^*$。
2. **循环矩阵（Circulant Matrix，FFT 对角化的代数核心）**：每一列都是前一列向下循环移一位的特殊 Toeplitz 阵，即 $C_{ij} = c_{(i-j)\bmod N}$。记 $N$ 点酉 DFT 矩阵为 $\mathbf F$，元素为 $F_{kn} = \frac{1}{\sqrt{N}}e^{-\mathrm{j}\frac{2\pi}{N}kn}$（满足 $\mathbf F^H\mathbf F = \mathbf I_N$）。考察 $\mathbf C$ 作用在第 $k$ 个共轭傅里叶基向量 $\vec f_k$ 上的第 $m$ 个分量，其中 $(\vec f_k)_n = \frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}kn}$，并作模 $N$ 下标代换 $r = (m - n)\bmod N$（即 $n \equiv m - r \pmod N$）：

$$\begin{aligned}
(\mathbf C\vec f_k)_m
&= \sum_{n=0}^{N-1} c_{(m-n)\bmod N}\,\frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}kn}\\
&= \sum_{r=0}^{N-1} c_r\,\frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}k(m - r)}\\
&= \left(\sum_{r=0}^{N-1} c_r\,e^{-\mathrm{j}\frac{2\pi}{N}kr}\right)\frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}km}\\
&= \lambda_k\,(\vec f_k)_m.
\end{aligned}$$

注意 $(\vec f_k)_n = \frac{1}{\sqrt{N}}e^{+\mathrm{j}\frac{2\pi}{N}kn} = F_{kn}^* = (\mathbf F^H)_{nk}$，即 $\vec f_k$ 正好是 $\mathbf F^H$ 的第 $k$ 列。把 $k = 0, \ldots, N-1$ 全部 $N$ 列拼接起来写成矩阵等式 $\mathbf C\mathbf F^H = \mathbf F^H\operatorname{diag}(\lambda_0, \ldots, \lambda_{N-1})$，两边同左乘 $\mathbf F$（利用 $\mathbf F\mathbf F^H = \mathbf I_N$）即得下式(0-25)第一行 $\mathbf F\mathbf C\mathbf F^H = \operatorname{diag}\!\bigl(\operatorname{DFT}(\vec c)\bigr)$。这说明**任意循环矩阵的特征向量永远是同一组傅里叶基，特征值恰好就是其首列 $\vec c$ 的 $N$ 点 DFT**。频域块自适应滤波（FDAF，第 6 章）正是据此用 $O(N\log N)$ 的 FFT 把矩阵卷积化为逐频标量乘法。

3. **Vandermonde 矩阵（均匀线阵流形与多源可辨识性）**：按 §0.2.2 全书正向相位约定，$M$ 元均匀线阵对 $K$ 个远场声源的导向矩阵为 $A_{mk} = z_k^{m-1}$，其中 $m = 1, \ldots, M$ 且 $z_k = e^{+\mathrm{j}\kappa d\sin\theta_k}$，称为复 Vandermonde 矩阵。考察方阵 $M = K$ 的行列式 $D_K(z_1, \ldots, z_K)$：

    - 将 $D_K$ 视为关于末变量 $z_K$ 的 $K-1$ 次多项式；每当 $z_K$ 取值等于前序任意节点 $z_i$（$i < K$）时，矩阵出现两列完全相同，行列式归零，故 $D_K$ 必含全部一次因式 $\prod_{i=1}^{K-1}(z_K - z_i)$。
    - 按末列拉普拉斯展开，$z_K^{K-1}$ 的首项系数正好是 $(K-1)$ 阶子行列式 $D_{K-1}(z_1, \ldots, z_{K-1})$，故 $D_K = D_{K-1}\prod_{i=1}^{K-1}(z_K - z_i)$。由 $K = 2$ 时 $D_2 = z_2 - z_1$ 逐阶归纳，便得到完整乘积闭式：

$$\begin{aligned}
\mathbf F\mathbf C\mathbf F^H &= \operatorname{diag}\!\bigl(\operatorname{DFT}(\vec c)\bigr),\\
&\det\!\begin{bmatrix}
1 & 1 & \cdots & 1\\
z_1 & z_2 & \cdots & z_K\\
\vdots & \vdots & \ddots & \vdots\\
z_1^{K-1} & z_2^{K-1} & \cdots & z_K^{K-1}
\end{bmatrix}\\
&\quad = \prod_{1 \le i < j \le K} (z_j - z_i).
\end{aligned}\tag{0-25}$$

式(0-25)给出均匀线阵导向矩阵列满秩的条件。源数须满足 $K\le M$，且空间相位节点 $z_1,\ldots,z_K$ 两两不同。同一相位节点可能来自不同方向，例如 $d=\lambda/2$ 时，$+90^\circ$ 与 $-90^\circ$ 的相位节点都等于 $-1$。第 4 章的 MUSIC 和 ESPRIT 还要求 $K<M$。MUSIC 至少要有一维噪声子空间，ESPRIT 的移位子阵则至少要有 $K$ 行以保住全部信号维度。

![图85 列空间正交投影分解、奇异值谱、Tikhonov 对角加载与 Woodbury 秩一更新](../figures/fig85_subspace_projection_svd.png)

图 85 可视化 `E00-06`～`E00-08` 的独立数值算例，对照印证 §0.3.1～§0.3.4 的四项线性代数机制：

- **子图 (a) 列空间正交投影与左零空间分解**：按 `E00-06` 长度构造的二维保长正交截面（$\|\vec b\|_2^2 = 2.000$），观测向量 $\vec b$ 被唯一正交拆分为列空间逼近 $\vec b_\parallel = \mathbf P_{\mathcal R(\mathbf A)}\vec b$（绿色箭头，$\|\vec b_\parallel\|_2^2 = 1.333$）与左零空间垂直残差 $\vec b_\perp$（红色箭头，$\|\vec b_\perp\|_2^2 = 0.667$），满足复空间勾股定理。
- **子图 (b) Tikhonov 谱收缩因子**：横轴为对数奇异值 $\sigma$，纵轴为权重 $\sigma^2/(\sigma^2+\varepsilon)$。当 $\varepsilon = 0.1$（橙色点划线）时，强模态 $\sigma_1 = 10$ 保留权重 $0.999$，弱模态 $\sigma_2 = 0.01$ 权重被压低至约 $10^{-3}$，阻断了小奇异值除零放大。
- **子图 (c) 固定扰动与收缩误差折中**：固定 $\Delta\vec y = 0.10\vec u_2$，随加载量 $\varepsilon$ 从 $10^{-6}$ 增至 $10^2$，扰动放大项（红色虚线）单调下降，正则化收缩误差项（蓝色点划线）缓慢上升，合成总误差（黑色实线）在 $\varepsilon^\star \approx 0.3169$ 处形成清晰谷底。
- **子图 (d) Woodbury 秩一更新干扰抑制深度（$\sigma_n^2 = 1$）**：蓝色解析曲线 $-20\log_{10}(1+\mathrm{INR})$ 与直接矩阵求逆采样点（红色圆点）逐点重合，绿色菱形标出 `E00-08` 在 $\mathrm{INR} = 6$（$7.78\ \mathrm{dB}$）时产生的 $1/7$（$-16.90\ \mathrm{dB}$）压制。

<a name="sec-0-3-6"></a>

#### 0.3.6 瑞利商与广义特征值分解（GEV）

**厄米矩阵瑞利商极值与主轴能量边界**

在主成分分析与空间能量最大化中，我们想知道：调整非零复权重 $\vec w \in \mathbb{C}^M \setminus \{\vec 0\}$ 的指向，二次型输出功率与权重自身能量之比——即**瑞利商（Rayleigh quotient）** $R(\mathbf H, \vec w) = \frac{\vec w^H\mathbf H\vec w}{\vec w^H\vec w}$——最大和最小能取到多少？其中 $\mathbf H = \mathbf H^H$，特征值降序排列为 $\lambda_1 \ge \cdots \ge \lambda_M$。

先看一条基本性质——**尺度不变性**：把 $\vec w$ 乘以任意非零复数 $\alpha$，分子分母同乘 $\lvert\alpha\rvert^2$ 恰好约去，$R(\mathbf H, \alpha\vec w) = R(\mathbf H, \vec w)$。因此瑞利商只取决于权重方向，在全空间求极值等价于在单位球面 $\|\vec w\|_2 = 1$ 上求极值。

几何直觉非常直接：厄米矩阵 $\mathbf H$ 定义了一组相互正交的主轴 $\vec u_1, \ldots, \vec u_M$，沿每条主轴的能量增益就是对应特征值 $\lambda_m$。任意权重 $\vec w$ 都可以分解到这组主轴上，于是瑞利商就变成了各特征值的加权平均，自然无法越过最大和最小特征值。

先在 §0.2.5 的 $2\times 2$ 矩阵 $\mathbf H = \begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix}$（特征值 $\lambda_1 = 3, \lambda_2 = 1$）上试算三个方向：取 $\vec w_a = [1, 0]^\top$ 得 $R = 2/1 = 2$；取主特征方向 $\vec w_b = [1, 1]^\top$ 得 $R = 6/2 = 3 = \lambda_1$；取次特征方向 $\vec w_c = [1, -1]^\top$ 得 $R = 2/2 = 1 = \lambda_2$。

写出完整代数推导：将式(0-19)谱分解 $\mathbf H = \mathbf U\boldsymbol{\Lambda}\mathbf U^H$ 代入瑞利商，令酉变换坐标 $\vec z = \mathbf U^H\vec w$。因酉矩阵保范，$\vec z^H\vec z = \|\vec w\|_2^2 > 0$，记非负归一化权重 $p_m = \lvert z_m\rvert^2 / \|\vec z\|_2^2 \ge 0$（满足 $\sum_{m=1}^M p_m = 1$）：

$$\begin{aligned}
R(\mathbf H, \vec w) &= \frac{\vec w^H\mathbf U\boldsymbol{\Lambda}\mathbf U^H\vec w}{\vec w^H\vec w}
= \frac{\vec z^H\boldsymbol{\Lambda}\vec z}{\vec z^H\vec z}\\
&= \sum_{m=1}^M \lambda_m\,\frac{\lvert z_m\rvert^2}{\|\vec z\|_2^2}
\in \bigl[\lambda_M,\ \lambda_1\bigr],\\
\lambda_k(\mathbf H) &= \max_{\dim\mathcal V = k}\ \min_{\vec w \in \mathcal V \setminus \{\vec 0\}} R(\mathbf H, \vec w),\\
\max_{\mathbf W^H\mathbf W = \mathbf I_K} \operatorname{tr}(\mathbf W^H\mathbf H\mathbf W) &= \sum_{k=1}^K \lambda_k.
\end{aligned}\tag{0-26}$$

式(0-26)第一行是初学阶段最常用的核心结论：瑞利商严格夹在 $[\lambda_{\min}, \lambda_{\max}]$ 之间，当且仅当 $\vec w$ 落在最大或最小特征子空间内时取得极值。

> **选读注记（多维子空间推广）**：式(0-26)后两行供后续阅读多源子空间与分布式压缩时按需查阅——第二行说明任挑一个 $k$ 维子空间 $\mathcal V$，其内部最弱方向的增益不会超过 $\lambda_k$，恰好选前 $k$ 个主特征向量张成的子空间时取到 $\lambda_k$（文献常称 Courant–Fischer 变分原理）；第三行说明用 $K$ 根正交单位波束同时提取能量，总输出上限为 $\sum_{k=1}^K \lambda_k$（Ky Fan 迹极大定理）。

**广义瑞利商、广义特征值问题（GEV）与白化合同联合对角化**

真实房间的背景噪声在不同麦克风之间往往高度相关（$\mathbf R_{nn} \neq \sigma^2\mathbf I_M$）。此时最大化窄带输出信干噪比（Max-SNR / GEV 波束形成，见[第 5 章 §5.9](05_beamforming.md#sec-5-9)与[第 13 章 §13.12](13_distributed-enhancement.md#sec-13-12)）等价于最大化**广义瑞利商** $\frac{\vec w^H\mathbf R_{ss}\vec w}{\vec w^H\mathbf R_{nn}\vec w}$，其中目标协方差 $\mathbf R_{ss} \succeq \mathbf 0$、噪声协方差 $\mathbf R_{nn} \succ \mathbf 0$。

几何上看，相关噪声把原权重空间里的单位噪声等值球“压扁”成了一个倾斜椭圆，直接比较方向不再公平。只要先做一次坐标拉伸（**预白化**），把噪声椭圆拉回正圆，广义瑞利商就立刻变回上文的标准瑞利商！

为什么把观测数据预白化为 $\tilde{\vec x} = \mathbf L^{-1}\vec x$ 时，权重向量反而要乘以 $\mathbf L^H$ 变为 $\tilde{\vec w} = \mathbf L^H\vec w$？因为输出标量必须保持不变，中间插入恒等式 $\mathbf L\mathbf L^{-1} = \mathbf I_M$ 便看出**数据白化与权重反变对偶律**：

$$\begin{aligned}
y &= \vec w^H\vec x = \vec w^H\mathbf L\mathbf L^{-1}\vec x\\
&= \bigl(\mathbf L^H\vec w\bigr)^H\bigl(\mathbf L^{-1}\vec x\bigr)
= \tilde{\vec w}^H\tilde{\vec x}.
\end{aligned}$$

反解得 $\vec w = \mathbf L^{-H}\tilde{\vec w}$，其中记号 $\mathbf L^{-H} \triangleq (\mathbf L^H)^{-1}$。因为求逆与共轭转置可交换，必有 $(\mathbf L^{-H})^H = \bigl((\mathbf L^H)^H\bigr)^{-1} = \mathbf L^{-1}$。

在数值实现上，不建议直接对非厄米乘积 $\mathbf R_{nn}^{-1}\mathbf R_{ss}$ 调用通用非对称特征求解器，以免舍入误差产生虚假虚部。稳健的做法是用 Cholesky 因子 $\mathbf R_{nn} = \mathbf L\mathbf L^H$ 作上述白化代换：

$$\begin{aligned}
\vec w^H\mathbf R_{ss}\vec w
&= \bigl(\mathbf L^{-H}\tilde{\vec w}\bigr)^H\mathbf R_{ss}\bigl(\mathbf L^{-H}\tilde{\vec w}\bigr)\\
&= \tilde{\vec w}^H\bigl(\mathbf L^{-1}\mathbf R_{ss}\mathbf L^{-H}\bigr)\tilde{\vec w}
= \tilde{\vec w}^H\tilde{\mathbf R}_{ss}\tilde{\vec w},\\
\vec w^H\mathbf R_{nn}\vec w
&= \bigl(\mathbf L^{-H}\tilde{\vec w}\bigr)^H\mathbf L\mathbf L^H\bigl(\mathbf L^{-H}\tilde{\vec w}\bigr)\\
&= \tilde{\vec w}^H\bigl(\mathbf L^{-1}\mathbf L\mathbf L^H\mathbf L^{-H}\bigr)\tilde{\vec w}
= \tilde{\vec w}^H\tilde{\vec w},\\
&\frac{\vec w^H\mathbf R_{ss}\vec w}{\vec w^H\mathbf R_{nn}\vec w}\\
&\quad = \frac{\tilde{\vec w}^H\,\tilde{\mathbf R}_{ss}\,\tilde{\vec w}}{\tilde{\vec w}^H\tilde{\vec w}},\\
\tilde{\mathbf R}_{ss} &\triangleq \mathbf L^{-1}\mathbf R_{ss}\mathbf L^{-H}.
\end{aligned}\tag{0-27}$$

检验白化目标矩阵 $\tilde{\mathbf R}_{ss}$ 的对称性与半正定性。一方面，取共轭转置得：

$$\begin{aligned}
\tilde{\mathbf R}_{ss}^H
&= (\mathbf L^{-H})^H\mathbf R_{ss}^H(\mathbf L^{-1})^H\\
&= \mathbf L^{-1}\mathbf R_{ss}\mathbf L^{-H}
= \tilde{\mathbf R}_{ss};
\end{aligned}$$

另一方面，对任意 $\vec z \in \mathbb{C}^M$ 有 $\vec z^H\tilde{\mathbf R}_{ss}\vec z = (\mathbf L^{-H}\vec z)^H\mathbf R_{ss}(\mathbf L^{-H}\vec z) \ge 0$。因此 $\tilde{\mathbf R}_{ss}$ 严格厄米半正定，可直接调用标准厄米特征求解器。

取酉矩阵 $\mathbf Q = [\vec q_1, \ldots, \vec q_M]$ 将 $\tilde{\mathbf R}_{ss}$ 对角化为 $\tilde{\mathbf R}_{ss} = \mathbf Q\boldsymbol{\Lambda}_{\mathrm{GEV}}\mathbf Q^H$，即 $\mathbf L^{-1}\mathbf R_{ss}\mathbf L^{-H}\vec q_m = \lambda_m^{\mathrm{GEV}}\vec q_m$。

还原回原权重坐标 $\vec\phi_m = \mathbf L^{-H}\vec q_m$（即 $\vec q_m = \mathbf L^H\vec\phi_m$），并在等式两边同左乘 $\mathbf L$，得到广义特征方程 $\mathbf R_{ss}\vec\phi_m = \lambda_m^{\mathrm{GEV}}\mathbf R_{nn}\vec\phi_m$。拼成矩阵 $\boldsymbol{\Phi} = \mathbf L^{-H}\mathbf Q$，即实现两协方差矩阵的**合同联合对角化**：

$$\begin{aligned}
\boldsymbol{\Phi}^H\mathbf R_{nn}\boldsymbol{\Phi} &= \mathbf Q^H\mathbf L^{-1}(\mathbf L\mathbf L^H)\mathbf L^{-H}\mathbf Q = \mathbf I_M,\\
\boldsymbol{\Phi}^H\mathbf R_{ss}\boldsymbol{\Phi} &= \mathbf Q^H\tilde{\mathbf R}_{ss}\mathbf Q = \boldsymbol{\Lambda}_{\mathrm{GEV}}\\
&= \operatorname{diag}\!\bigl(\lambda_1^{\mathrm{GEV}}, \ldots, \lambda_M^{\mathrm{GEV}}\bigr).
\end{aligned}\tag{0-28}$$

注意区分**合同变换（congruence）** $\boldsymbol{\Phi}^H\mathbf R\boldsymbol{\Phi}$ 与本科线代的**相似变换（similarity）** $\mathbf S^{-1}\mathbf R\mathbf S$：相似变换保持矩阵特征值不变，但当 $\mathbf S$ 非酉时会破坏厄米对称性；合同变换虽会改变单矩阵特征值，却始终保持厄米对称性与正负惯性（半正定性），因此能把一对协方差同时化成实对角阵。

当目标为单点源秩一结构 $\mathbf R_{ss} = \phi_s\vec a\vec a^H$ 时，记白化向量 $\vec v = \mathbf L^{-1}\vec a$，则白化矩阵 $\tilde{\mathbf R}_{ss} = \phi_s\vec v\vec v^H$。直接乘算即可核验：$\tilde{\mathbf R}_{ss}\vec v = \phi_s\vec v(\vec v^H\vec v) = (\phi_s\|\vec v\|_2^2)\vec v$，而对任意与 $\vec v$ 正交的向量 $\vec z$ 均有 $\tilde{\mathbf R}_{ss}\vec z = \vec 0$；同时 $\|\vec v\|_2^2 = \vec a^H\mathbf L^{-H}\mathbf L^{-1}\vec a = \vec a^H(\mathbf L\mathbf L^H)^{-1}\vec a = \vec a^H\mathbf R_{nn}^{-1}\vec a$。因此它只有一个非零特征值 $\lambda_{\max}^{\mathrm{GEV}} = \phi_s\|\mathbf L^{-1}\vec a\|_2^2 = \phi_s\vec a^H\mathbf R_{nn}^{-1}\vec a$。

其对应主特征向量满足 $\vec q_1 \propto \mathbf L^{-1}\vec a$，还原回原空间便得最优权重方向 $\vec w_{\mathrm{GEV}} \propto \mathbf L^{-H}(\mathbf L^{-1}\vec a) = \mathbf R_{nn}^{-1}\vec a$。

再推导工程上常见的**语音泄漏特征值压缩律**。若噪声协方差估计混入了 $\epsilon > 0$ 倍的目标语音，变为 $\tilde{\mathbf R}_{nn} = \mathbf R_{nn} + \epsilon\mathbf R_{ss}$，代入广义特征方程并移项合并 $\mathbf R_{ss}\vec w$：

$$\begin{aligned}
\mathbf R_{ss}\vec w &= \tilde\lambda(\mathbf R_{nn} + \epsilon\mathbf R_{ss})\vec w\\
\Longrightarrow\quad
(1 - \epsilon\tilde\lambda)\mathbf R_{ss}\vec w &= \tilde\lambda\mathbf R_{nn}\vec w\\
\Longrightarrow\quad
\mathbf R_{ss}\vec w &= \frac{\tilde\lambda}{1 - \epsilon\tilde\lambda}\mathbf R_{nn}\vec w.
\end{aligned}$$

与原方程对比可知 $\frac{\tilde\lambda}{1 - \epsilon\tilde\lambda} = \lambda^{\mathrm{GEV}}$，解出 $\tilde\lambda = \frac{\lambda^{\mathrm{GEV}}}{1 + \epsilon\lambda^{\mathrm{GEV}}}$。这表明：语音泄漏虽未立即改变广义特征向量方向，但会把特征值上限压低至不超过 $1/\epsilon$，从而失真地压小依赖 $\lambda^{\mathrm{GEV}}$ 的后置增益（如 GEV-BAN 或维纳后置滤波）。

**锚点手算 0-4（空调远近双麦场景：整数 Cholesky 白化与非对称相关噪声 GEV 增益；`E00-09` 采用对称噪声独立参数）。**

想象会议桌上的两支麦克风：麦 2 更靠近空调出风口，噪声功率为 $5$，略高于麦 1 的噪声功率 $4$；两支麦同时收到这台空调的嗡嗡声，互相关协方差为 $2$。由此得到行列式为 $16$ 的非对称相关噪声协方差 $\mathbf R_{nn}$，目标声源导向矢量为 $\vec a = [2, \mathrm{j}2]^\top$（$\mathbf R_{ss} = \vec a\vec a^H$，$\|\vec a\|_2^2 = 8$），结合 §0.3.2 的整数 Cholesky 因子 $\mathbf L$ 写出其逆阵与白化导向矢量：

$$\begin{aligned}
\mathbf R_{nn} &= \begin{bmatrix}4 & 2\\ 2 & 5\end{bmatrix},\qquad
\mathbf R_{nn}^{-1} = \frac{1}{16}\begin{bmatrix}5 & -2\\ -2 & 4\end{bmatrix},\\
\mathbf L &= \begin{bmatrix}2 & 0\\ 1 & 2\end{bmatrix},\qquad
\mathbf L^{-1} = \frac{1}{4}\begin{bmatrix}2 & 0\\ -1 & 2\end{bmatrix},\\
\mathbf L^{-1}\vec a &= \begin{bmatrix}1\\ -0.5 + \mathrm{j}\end{bmatrix}.
\end{aligned}$$

对比未白化匹配滤波（$\vec w = \vec a$）与 GEV 最优波束：

$$\begin{aligned}
\mathrm{SINR}_{\mathrm{MF}}
&= \frac{\|\vec a\|_2^4}{\vec a^H\mathbf R_{nn}\vec a}\\
&= \frac{64}{4(4) + 2(2)(-\mathrm{j}2) + 2(2)(\mathrm{j}2) + 5(4)}\\
&= \frac{64}{36} = \frac{16}{9} \approx 1.7778\quad(+2.50\ \mathrm{dB}),\\
\lambda_{\max}^{\mathrm{GEV}}
&= \|\mathbf L^{-1}\vec a\|_2^2 = 1^2 + (-0.5)^2 + 1^2\\
&= \frac{9}{4} = 2.2500\quad(+3.52\ \mathrm{dB}),\\
\vec w_{\mathrm{GEV}} &\propto \mathbf R_{nn}^{-1}\vec a
= \frac{1}{16}\begin{bmatrix}5 & -2\\ -2 & 4\end{bmatrix}\begin{bmatrix}2\\ \mathrm{j}2\end{bmatrix}\\
&= \frac{1}{8}\begin{bmatrix}5 - \mathrm{j}2\\ -2 + \mathrm{j}4\end{bmatrix}.
\end{aligned}$$

这个例子说明：在不对称相关噪声下，GEV 通过 $\mathbf R_{nn}^{-1}$ 同时自动调节两通道的权重幅度比（$\sqrt{29} : \sqrt{20}$）与相对相位，不增加麦克风就多赢回 $+1.02\ \mathrm{dB}$ 信干噪比（若噪声对角相等如 `E00-09`，最优权重退化为等幅仅调相位）。需要注意边界：一旦噪声协方差混入语音泄漏且叠加导向矢量失配，固定无失真约束容易引发目标自相消（见[第 5 章 §5.4.1](05_beamforming.md#sec-5-4-1)）。

![图86 厄米瑞利商极值轨迹、广义特征值联合对角化与 Khatri–Rao 虚拟孔径展开](../figures/fig86_hermitian_rayleigh_gev.png)

图 86 可视化 `E00-09` 与 `E00-10` 的数值算例，对照印证本节的瑞利商、GEV 白化以及 [附录 C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3) 的协同阵虚拟孔径规律：

- **子图 (a) 厄米矩阵标准瑞利商轨迹**：对 `E00-09` 中主对角为 $2$、非对角为 $1$ 的对称噪声阵 $\mathbf R_{nn}$，实单位向量 $\vec w(\psi) = [\cos\psi, \sin\psi]^\top$ 的瑞利商 $2 + \sin(2\psi)$ 严格夹在最小特征值 $\lambda_{\min} = 1.0$（$\psi = -45^\circ$）与最大特征值 $\lambda_{\max} = 3.0$（$\psi = +45^\circ$）之间。
- **子图 (b) 广义瑞利商极值与未白化匹配滤波差距**：在相关噪声下，未白化匹配滤波（蓝色圆点 $\phi = 90^\circ$）仅获 $\mathrm{SINR} = 1.00$，而 GEV 最优权重（红色五角星 $\phi^\star \approx 143.1^\circ$）触及全局上界 $\lambda_{\max} = 4/3 \approx 1.333$。
- **子图 (c) 白化合同变换（二维实权重截面）**：原权重空间的单位噪声椭圆 $\vec w^\top\mathbf R_{nn}\vec w = 1$（橙色实线）沿强正相关轴 $+45^\circ$ 压缩为短半轴 $1/\sqrt{3}\approx 0.58$、沿差分轴 $-45^\circ$ 保留长半轴 $1.00$；经 Cholesky 代换 $\tilde{\vec w} = \mathbf L^\top\vec w$ 后还原为单位正圆（蓝色虚线）。
- **子图 (d) Khatri–Rao 差分协同阵虚拟孔径对比**：同样 $3$ 支麦克风，稀疏阵 $\{0, 1, 3\}d$（蓝色柱）无空洞覆盖 $-3d$～$+3d$ 共 $7$ 个滞后，而等距线阵 $\{0, 1, 2\}d$（橙色柱）把冗余耗在 $\pm 1d$ 重复项上，仅覆盖 $5$ 个滞后（Khatri–Rao 积与虚拟孔径完整推导见 [附录 C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3)）。

> **关卡 2A 驿站打卡**：学完投影、白化、SVD、Woodbury 与特征值工具，你已经拿齐了攻克 [第 4 章（声源定位与 DOA 估计）](04_doa-estimation.md) 的全部矩阵武器。建议现在先切去第 4 章实战 GCC-PHAT、MUSIC 与 ESPRIT；准备学习波束形成与回声消除时，再回到下方 [§0.4 关卡 2B](#sec-0-4)。

---

<a name="sec-0-4"></a>

### 0.4 关卡 2B：复微积分、约束波束形成与非线性最小二乘（解锁第 5～6 章）

> **【关卡 2B 驿站导览】** 本驿站从大一高数偏导自然过渡到复梯度、MVDR/LCMV 约束波束优化与非线性迭代。学完这 3 个小节，即可直接解锁 [第 5 章（波束形成）](05_beamforming.md) 与 [第 6 章（声学回声消除 AEC）](06_aec.md)。

<a name="sec-0-4-1"></a>

#### 0.4.1 复数 Wirtinger 微分与最速下降

当我们需要调节复数波束权重 $\vec w = \vec w_{\mathrm{R}} + \mathrm{j}\vec w_{\mathrm{I}} \in \mathbb{C}^M$，去最小化实值输出功率 $J(\vec w) = \vec w^H\mathbf R\vec w \in \mathbb{R}$ 时，大一高数其实已经够用了。

先拿最简单的单个复数抛物碗 $J(w) = \lvert w\rvert^2 = w_{\mathrm{R}}^2 + w_{\mathrm{I}}^2$ 练手。把复数 $w$ 拆成实部 $w_{\mathrm{R}}$ 与虚部 $w_{\mathrm{I}}$ 两个普通实坐标，函数就是三维空间里一只开口向上的光滑碗，最低点在原点 $(0, 0)$。

站在虚轴上的具体点 $w_0 = \mathrm{j}$（实坐标 $(w_{\mathrm{R}}, w_{\mathrm{I}}) = (0, 1)$），用普通二元实偏导算出梯度：

$$\left(\frac{\partial J}{\partial w_{\mathrm{R}}},\ \frac{\partial J}{\partial w_{\mathrm{I}}}\right) = (2w_{\mathrm{R}},\ 2w_{\mathrm{I}})\Big|_{(0,1)} = (0,\ 2).$$

沿负梯度 $(0, -2)$ 向下挪一小步，就能稳稳滑向碗底 $(0, 0)$。

单个复数拆成两个实数很轻松，可一旦阵列有 $M$ 支麦克风，把复向量全部拆成实部与虚部拼接，会让原本紧凑的 $M\times M$ 复协方差矩阵膨胀成 $2M\times 2M$ 的实分块矩阵，推导与程序都会迅速变臃肿。

为了既沿用实偏导的可靠结果、又把矩阵维度稳稳留在 $M\times M$，我们把一对实偏导重新打包成一个复数——系数 $\frac{1}{2}$ 刚好用来抵消平方求导带出来的因子 $2$：

$$\frac{\partial J}{\partial w^*} \triangleq \frac{1}{2}\left(\frac{\partial J}{\partial w_{\mathrm{R}}} + \mathrm{j}\frac{\partial J}{\partial w_{\mathrm{I}}}\right).$$

代回刚才的抛物碗 $J(w) = w_{\mathrm{R}}^2 + w_{\mathrm{I}}^2$ 检查：$\frac{1}{2}(2w_{\mathrm{R}} + \mathrm{j}\,2w_{\mathrm{I}}) = w_{\mathrm{R}} + \mathrm{j}w_{\mathrm{I}} = w$，在 $w_0 = \mathrm{j}$ 处恰好等于 $+\mathrm{j}$，直接指向上坡方向，取负号 $-\mathrm{j}$ 便直指碗底！

更巧妙的是，如果我们把 $J(w) = w^* w$ 里的 $w$ 固定成常数、只对 $w^*$ 按普通求导法则求导，结果也正好是 $w$。这就是 **Wirtinger 微积分**（$\mathbb{CR}$-calculus，Wirtinger 1927；Brandwood 1983）的核心算子——把复变量与其共轭 $(\vec w, \vec w^*)$ 当作**形式独立**的两个变量直接求导：

$$\begin{aligned}
\frac{\partial}{\partial\vec w}
&\triangleq \frac{1}{2}\left(\frac{\partial}{\partial\vec w_{\mathrm{R}}} - \mathrm{j}\frac{\partial}{\partial\vec w_{\mathrm{I}}}\right),\\
\frac{\partial}{\partial\vec w^*}
&\triangleq \frac{1}{2}\left(\frac{\partial}{\partial\vec w_{\mathrm{R}}} + \mathrm{j}\frac{\partial}{\partial\vec w_{\mathrm{I}}}\right).
\end{aligned}\tag{0-29}$$

在单个复数 $w = w_{\mathrm{R}} + \mathrm{j}w_{\mathrm{I}}$（对应 $w^* = w_{\mathrm{R}} - \mathrm{j}w_{\mathrm{I}}$）上逐项验算，看清“把 $w$ 与 $w^*$ 视作形式独立变量”的代数来源：

$$\begin{aligned}
\frac{\partial w}{\partial w} &= \frac{1}{2}\bigl(1 - \mathrm{j}(\mathrm{j})\bigr) = 1,\\
\frac{\partial w}{\partial w^*} &= \frac{1}{2}\bigl(1 + \mathrm{j}(\mathrm{j})\bigr) = 0,\\
\frac{\partial w^*}{\partial w^*} &= \frac{1}{2}\bigl(1 + \mathrm{j}(-\mathrm{j})\bigr) = 1,\\
\frac{\partial w^*}{\partial w} &= \frac{1}{2}\bigl(1 - \mathrm{j}(-\mathrm{j})\bigr) = 0.
\end{aligned}$$

为什么乘法求导法则对 $\partial/\partial w^*$ 依然成立？因为 $\partial/\partial w^*$ 只是普通实偏导 $\partial/\partial w_{\mathrm{R}}$ 与 $\partial/\partial w_{\mathrm{I}}$ 的线性组合，两项各自满足莱布尼茨乘积律，故 $\frac{\partial(fg)}{\partial w^*} = \frac{\partial f}{\partial w^*}g + f\frac{\partial g}{\partial w^*}$ 自动成立。

**为什么实二次型对 $\vec w^*$ 求导没有因子 $2$？** 用一维例 $J(w) = r\lvert w\rvert^2 = r(w_{\mathrm{R}}^2 + w_{\mathrm{I}}^2)$（$r \in \mathbb{R}$）对照：按实偏导算得 $\partial J/\partial w_{\mathrm{R}} = 2r w_{\mathrm{R}}$、$\partial J/\partial w_{\mathrm{I}} = 2r w_{\mathrm{I}}$，代入式(0-29)后 $\frac{1}{2}$ 恰好约去 $2$，得 $\frac{\partial J}{\partial w^*} = r w$。

若直接把 $w, w^*$ 视作形式独立变量按乘积律求导，同样得 $r\cdot 1\cdot w + r w^*\cdot 0 = r w$。Brandwood（1983，式 (6) 与 (13)）的复梯度定义保留 $\frac{1}{2}$。另有约定使用两倍的共轭偏导作为梯度，比较步长时应计入该倍数。两种约定求得相同的驻点。

将标量法则逐分量推广到列向量 $\vec w \in \mathbb{C}^M$：$\vec a^H\vec w = \sum_m a_m^* w_m$ 不含 $w_m^*$，对 $w_m^*$ 偏导为零；$\vec w^H\vec a = \sum_m w_m^* a_m$ 对 $w_m^*$ 偏导剩 $a_m$。

对于厄米二次型 $\vec w^H\mathbf R\vec w = \sum_{m,i} w_m^* R_{mi} w_i$，把 $w_i$ 视为常因子对 $w_m^*$ 求偏导，恰好留下第 $m$ 行乘积 $\sum_i R_{mi} w_i = [\mathbf R\vec w]_m$。简记 $\nabla_{\vec w^*} \equiv \frac{\partial}{\partial\vec w^*}$，汇总为全书高频调用的**三条复向量 Wirtinger 恒等式**：

$$\begin{aligned}
\nabla_{\vec w^*}\bigl(\vec a^H\vec w\bigr) &= \vec 0,\qquad
\nabla_{\vec w^*}\bigl(\vec w^H\vec a\bigr) = \vec a,\\
\nabla_{\vec w^*}\bigl(\vec w^H\mathbf R\vec w\bigr) &= \mathbf R\vec w\qquad(\mathbf R = \mathbf R^H).
\end{aligned}\tag{0-30}$$

**为什么最速下降方向指向 $-\nabla_{\vec w^*}J$，而错用 $-\nabla_{\vec w}J$ 会沿虚轴反向爬坡？** 写出实值函数 $J(\vec w)$ 在微扰 $\delta\vec w = \delta\vec w_{\mathrm{R}} + \mathrm{j}\delta\vec w_{\mathrm{I}}$ 下的一阶全微分。因为 $J$ 是实值函数，两个实偏导 $\frac{\partial J}{\partial\vec w_{\mathrm{R}}}$ 与 $\frac{\partial J}{\partial\vec w_{\mathrm{I}}}$ 均为纯实向量，对 $\nabla_{\vec w^*}J = \frac{1}{2}\bigl(\frac{\partial J}{\partial\vec w_{\mathrm{R}}} + \mathrm{j}\frac{\partial J}{\partial\vec w_{\mathrm{I}}}\bigr)$ 取共轭转置时，只需把 $+\mathrm{j}$ 翻号为 $-\mathrm{j}$ 并转置，便得到 $(\nabla_{\vec w^*}J)^H = \frac{1}{2}\bigl(\frac{\partial J}{\partial\vec w_{\mathrm{R}}} - \mathrm{j}\frac{\partial J}{\partial\vec w_{\mathrm{I}}}\bigr)^\top$。再利用 $\operatorname{Re}\{(a - \mathrm{j}b)(c + \mathrm{j}d)\} = ac + bd$ 把两项实偏导拼回复内积：

$$\begin{aligned}
\mathrm{d}J &= \left(\frac{\partial J}{\partial\vec w_{\mathrm{R}}}\right)^\top\delta\vec w_{\mathrm{R}}
+ \left(\frac{\partial J}{\partial\vec w_{\mathrm{I}}}\right)^\top\delta\vec w_{\mathrm{I}}\\
&= 2\operatorname{Re}\Biggl\{\frac{1}{2}\left(\frac{\partial J}{\partial\vec w_{\mathrm{R}}} - \mathrm{j}\frac{\partial J}{\partial\vec w_{\mathrm{I}}}\right)^\top\\
&\qquad\qquad\cdot\bigl(\delta\vec w_{\mathrm{R}} + \mathrm{j}\delta\vec w_{\mathrm{I}}\bigr)\Biggr\}\\
&= 2\operatorname{Re}\Bigl\{\bigl(\nabla_{\vec w^*}J\bigr)^H\delta\vec w\Bigr\}.
\end{aligned}\tag{0-31}$$

按式(0-18)柯西—施瓦茨不等式，固定步长 $\|\delta\vec w\|_2$ 时，取 $\delta\vec w = -\mu\,\nabla_{\vec w^*}J$（$\mu > 0$）使 $\mathrm{d}J = -2\mu\|\nabla_{\vec w^*}J\|_2^2 \le 0$ 下降最快，且无约束驻点等价于 $\nabla_{\vec w^*}J = \vec 0$。

用一维反例 $J(w) = \lvert w\rvert^2$ 在虚轴点 $w_0 = \mathrm{j}$ 处验算错向后果：正确共轭梯度 $\nabla_{w^*}J = w_0 = +\mathrm{j}$，更新 $w_0 - \mu\nabla_{w^*}J = (1 - \mu)\mathrm{j}$ 指向原点下降。

若误用全纯梯度 $\nabla_w J = w_0^* = -\mathrm{j}$，更新 $w_0 - \mu\nabla_w J = (1 + \mu)\mathrm{j}$ 反而沿虚轴向上爬坡发散（见下文图 120a，也是[第 6 章 §6.1](06_aec.md#sec-6-1) 复数 LMS 误差取共轭的原因）。

> **选读注记（与传统复变全纯函数的区别）**：学过复变函数论的读者或许会想起柯西—黎曼（Cauchy–Riemann）方程：复函数 $f(w) = u + \mathrm{j}v$ 全纯要求 $\partial u/\partial w_{\mathrm{R}} = \partial v/\partial w_{\mathrm{I}}$ 且 $\partial u/\partial w_{\mathrm{I}} = -\partial v/\partial w_{\mathrm{R}}$，等价于 $\partial f/\partial w^* \equiv 0$。而实值功率函数 $J(w)$ 的虚部恒为零，除常数外从不满足柯西—黎曼方程，因此在传统意义下不可复微；Wirtinger 算子恰恰绕开全纯限制，把普通实多元微分用复数紧凑打包。

面向解混矩阵与正定协方差阵的矩阵 Wirtinger 求导（含对数行列式梯度与 Burg 矩阵散度全局极小证明），收录于 [附录 C §18.4.1](18_appendix-advanced-math.md#sec-18-4-1)。

<a name="sec-0-4-2"></a>

#### 0.4.2 复拉格朗日乘子、MVDR/LCMV 与 Frost 投影

拉格朗日乘子法的几何直觉非常清晰：如果只能在一条直线或一个平面（约束可行域）上移动去寻找山谷的最低点，那么走到最低点时，山坡的最陡方向（目标梯度）一定**严格垂直于这个约束平面**——否则只要沿着约束平面切线方向再挪一小步，高度还能继续下降。垂直于平面，等价于目标梯度可以写成约束法向量的线性组合。

设协方差矩阵 $\mathbf R \in \mathbb{C}^{M\times M}$ 严格正定，约束矩阵 $\mathbf C \in \mathbb{C}^{M\times K}$（$K \le M$，列满秩），期望复响应 $\vec f \in \mathbb{C}^K$。我们要在复线性约束 $\mathbf C^H\vec w = \vec f$ 下最小化输出功率 $\vec w^H\mathbf R\vec w$。

为什么拉格朗日项要写成共轭对称和 $2\operatorname{Re}\{\vec\lambda^H\vec h\} = \vec\lambda^H\vec h + \vec h^H\vec\lambda$？以单约束 $h = h_{\mathrm R} + \mathrm{j}h_{\mathrm I} = 0$ 与复乘子 $\lambda = \lambda_{\mathrm R} + \mathrm{j}\lambda_{\mathrm I}$ 展开，得 $2\operatorname{Re}\{\lambda^* h\} = 2\lambda_{\mathrm R}h_{\mathrm R} + 2\lambda_{\mathrm I}h_{\mathrm I}$。

它既保持拉格朗日函数严格为实数，又恰好等价于用 $2K$ 个独立实乘子同时约束 $\mathbf C^H\vec w - \vec f$ 的实部与虚部为零：

$$\begin{aligned}
\mathcal L(\vec w, \vec\lambda)
&= \vec w^H\mathbf R\vec w + \vec\lambda^H(\mathbf C^H\vec w - \vec f)\\
&\quad + (\vec w^H\mathbf C - \vec f^H)\vec\lambda.
\end{aligned}\tag{0-32}$$

按式(0-30)对 $\vec w^*$ 求 Wirtinger 偏导并令其为零（第二项不含 $\vec w^*$，其偏导为零）：

$$\begin{aligned}
\nabla_{\vec w^*}\mathcal L &= \mathbf R\vec w + \mathbf C\vec\lambda = \vec 0
\;\Longrightarrow\; \vec w = -\mathbf R^{-1}\mathbf C\vec\lambda,\\
\mathbf C^H\vec w &= -\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)\vec\lambda = \vec f\\
&\Longrightarrow\quad \vec\lambda = -\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\vec f.
\end{aligned}$$

因 $\mathbf R \succ \mathbf 0$ 且 $\mathbf C$ 列满秩，小矩阵 $\mathbf C^H\mathbf R^{-1}\mathbf C \succ \mathbf 0$ 必定可逆。将 $\vec\lambda$ 代回 $\vec w$ 得到 $\vec w_{\mathrm{LCMV}}$；再将其代入输出功率 $\vec w_{\mathrm{LCMV}}^H\mathbf R\vec w_{\mathrm{LCMV}}$，利用 $\mathbf R$ 与 $(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}$ 的厄米对称性依次消去 $\mathbf R^{-1}\mathbf R = \mathbf I_M$ 与 $(\mathbf C^H\mathbf R^{-1}\mathbf C)(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1} = \mathbf I_K$：

$$\begin{aligned}
P_{\min}^{\mathrm{LCMV}}
&= \vec w_{\mathrm{LCMV}}^H\mathbf R\vec w_{\mathrm{LCMV}}\\
&= \vec f^H\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\mathbf C^H\mathbf R^{-1}\mathbf R\mathbf R^{-1}\mathbf C\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\vec f\\
&= \vec f^H\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\vec f.
\end{aligned}$$

连同单约束特例 $K = 1$（$\mathbf C = \vec a,\ f = 1$），汇总 **LCMV** 与 **MVDR** 的闭式最优解与最小输出功率：

$$\begin{aligned}
\vec w_{\mathrm{LCMV}} &= \mathbf R^{-1}\mathbf C\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\vec f,\\
P_{\min}^{\mathrm{LCMV}} &= \vec f^H\bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\vec f,\\
\vec w_{\mathrm{MVDR}} &= \frac{\mathbf R^{-1}\vec a}{\vec a^H\mathbf R^{-1}\vec a},\\
P_{\min}^{\mathrm{MVDR}} &= \frac{1}{\vec a^H\mathbf R^{-1}\vec a}.
\end{aligned}\tag{0-33}$$

做一次全局唯一极小检验（配方证明）：任取另一满足 $\mathbf C^H\vec w = \vec f$ 的可行权重，写为 $\vec w = \vec w_* + \vec d$（其中 $\vec w_* = \vec w_{\mathrm{LCMV}}$），相减得 $\mathbf C^H\vec d = \vec 0$。

因 $\mathbf R\vec w_* = \mathbf C(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f$，展开输出功率的交叉项为零：

$$\begin{aligned}
\vec d^H\mathbf R\vec w_*
&= (\mathbf C^H\vec d)^H(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f = 0\\
&\Longrightarrow\quad
\vec w^H\mathbf R\vec w = \vec w_*^H\mathbf R\vec w_* + \vec d^H\mathbf R\vec d.
\end{aligned}$$

由于 $\mathbf R \succ \mathbf 0$，只要 $\vec d \neq \vec 0$ 必有 $\vec d^H\mathbf R\vec d > 0$，证明了 $\vec w_*$ 是全局唯一极小点。

使用式(0-33)时有一处易错的共轭符号：若要求波束输出响应 $\vec w^H\vec c_k = g_k$ 为非实复数，则因 $(\mathbf C^H\vec w)_k = (\vec w^H\vec c_k)^*$，约束向量右端应填入共轭值 $f_k = g_k^*$。

![图120 复平面 Wirtinger 最速下降方向与 MVDR/Frost 约束几何](../figures/fig120_wirtinger_mvdr_frost_geometry.png)

读图 120 时，可将左右两幅子图分别对应到 §0.4.1 的复梯度方向与本节的约束波束几何：

- **子图 (a) 复平面 Wirtinger 最速下降与镜像错向对比**：绿色箭头 $-\nabla_{w^*}J$ 始终垂直等值圆直指谷底；红色箭头 $-\nabla_w J$ 仅在实轴上同向，在虚轴方向却反指外侧爬坡。
- **子图 (b) MVDR 椭圆相切最优点与 Frost 投影锯齿**：无失真约束超平面 $\vec a^H\vec w = 1$ 与最小噪声协方差等值椭圆相切处即为闭式 MVDR 解；本节后半的 Frost 投影梯度则从静态初值出发，在约束面上锯齿逼近切点。

**锚点手算 0-5（MVDR 与双约束硬零陷 LCMV 的完整分步求逆复算；`E00-11` 采用复干扰独立算例）。**

在三元阵列中取目标导向 $\vec a_{\mathrm{tar}} = [1, 1, 1]^\top$、干扰导向 $\vec a_{\mathrm{int}} = [1, -1, 1]^\top$，两者满足 $\vec a_{\mathrm{tar}}^H\vec a_{\mathrm{int}} = 1$ 且 $\|\vec a_{\mathrm{int}}\|_2^2 = 3$。

总协方差为 $\mathbf R = \mathbf I_3 + \vec a_{\mathrm{int}}\vec a_{\mathrm{int}}^H$，先由式(0-24)写出秩一逆 $\mathbf R^{-1} = \mathbf I_3 - \frac{1}{4}\vec a_{\mathrm{int}}\vec a_{\mathrm{int}}^H$：

- **（1）单约束 MVDR**：算得 $\mathbf R^{-1}\vec a_{\mathrm{tar}} = \vec a_{\mathrm{tar}} - \frac{1}{4}\vec a_{\mathrm{int}} = \frac{1}{4}[3, 5, 3]^\top$，分母 $\vec a_{\mathrm{tar}}^H\mathbf R^{-1}\vec a_{\mathrm{tar}} = 3 - \frac{1}{4} = \frac{11}{4}$，代入式(0-33)得：

    $$\begin{aligned}
    \vec w_{\mathrm{MVDR}} &= \frac{1}{11}\begin{bmatrix}3\\ 5\\ 3\end{bmatrix},\qquad
    P_{\min}^{\mathrm{MVDR}} = \frac{4}{11} \approx 0.363636,\\
    \vec w_{\mathrm{MVDR}}^H\vec a_{\mathrm{int}} &= \frac{3 - 5 + 3}{11} = \frac{1}{11} \neq 0.
    \end{aligned}$$

- **（2）双约束硬零陷 LCMV**：令 $\mathbf C = [\vec a_{\mathrm{tar}}, \vec a_{\mathrm{int}}]$、$\vec f = [1, 0]^\top$。因 $\mathbf R^{-1}\vec a_{\mathrm{int}} = \frac{1}{4}\vec a_{\mathrm{int}}$，依次构造 $\mathbf R^{-1}\mathbf C$、约束 Gram 矩阵及其 $2\times 2$ 逆（式(0-17)）：

    $$\begin{aligned}
    \mathbf R^{-1}\mathbf C &= \frac{1}{4}\begin{bmatrix}3 & 1\\ 5 & -1\\ 3 & 1\end{bmatrix},\\
    \mathbf C^H\mathbf R^{-1}\mathbf C &= \frac{1}{4}\begin{bmatrix}11 & 1\\ 1 & 3\end{bmatrix}
    \quad\left(\det = \frac{33 - 1}{16} = 2\right),\\
    \bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1} &= \frac{1}{8}\begin{bmatrix}3 & -1\\ -1 & 11\end{bmatrix},\\
    \bigl(\mathbf C^H\mathbf R^{-1}\mathbf C\bigr)^{-1}\vec f &= \frac{1}{8}\begin{bmatrix}3\\ -1\end{bmatrix},\\
    \vec w_{\mathrm{LCMV}} &= \frac{1}{32}\begin{bmatrix}3\cdot 3 - 1\cdot 1\\ 3\cdot 5 - 1(-1)\\ 3\cdot 3 - 1\cdot 1\end{bmatrix}\\
    &= \begin{bmatrix}1/4\\ 1/2\\ 1/4\end{bmatrix},\\
    P_{\min}^{\mathrm{LCMV}} &= \frac{3}{8} = 0.375000.
    \end{aligned}$$

这个例子说明：硬零陷 LCMV 精确满足 $\vec w^H\vec a_{\mathrm{tar}} = 1$ 与 $\vec w^H\vec a_{\mathrm{int}} = 0$，但增加约束缩小了可行域，总输出功率比 MVDR 高出 $\frac{3}{8} - \frac{4}{11} = \frac{1}{88} \approx 0.0114$；只有当干扰功率趋于无穷大时，MVDR 才会极限收敛到同一方向的硬零陷解。

**Frost 投影 Wirtinger 梯度下降与步长收敛界**（[第 5 章 §5.5](05_beamforming.md#sec-5-5) 与图 87a）

在线自适应 LCMV 不必每帧都对协方差矩阵求逆，而是采用“先下坡、再投影回平面”的两步循环：先沿负共轭梯度迈出一小步得 $\vec z = \vec w^{(t)} - \mu\,\mathbf R\vec w^{(t)}$，再求距离 $\vec z$ 最近的约束面内点 $\Pi_{\mathcal H}(\vec z) = \arg\min_{\mathbf C^H\vec w = \vec f}\|\vec w - \vec z\|_2^2$。

**推导正交投影公式**：令偏移量 $\Delta\vec w = \vec w - \vec z$，则约束变为 $\mathbf C^H\Delta\vec w = \vec f - \mathbf C^H\vec z$。直接套用式(0-33)取 $\mathbf R = \mathbf I_M$，解出最小范数偏移 $\Delta\vec w = \mathbf C(\mathbf C^H\mathbf C)^{-1}(\vec f - \mathbf C^H\vec z)$，加回 $\vec z$ 便推出：

$$\begin{aligned}
\Pi_{\mathcal H}(\vec z) &= \vec z + \mathbf C(\mathbf C^H\mathbf C)^{-1}(\vec f - \mathbf C^H\vec z)\\
&= \mathbf P_\perp\vec z + \vec w_{\mathrm q},
\end{aligned}$$

其中静态特解 $\vec w_{\mathrm{q}} = \mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$，正交补投影阵 $\mathbf P_\perp = \mathbf I_M - \mathbf C(\mathbf C^H\mathbf C)^{-1}\mathbf C^H$，它们满足 $\mathbf C^H\mathbf P_\perp = \mathbf 0$ 且 $\mathbf P_\perp\vec w_{\mathrm{q}} = \vec 0$。代入 $\vec z = \vec w^{(t)} - \mu\mathbf R\vec w^{(t)}$，便得到 **Frost 投影梯度更新**及其误差收敛条件：

$$\begin{aligned}
\vec w^{(t+1)} &= \mathbf P_\perp\bigl(\vec w^{(t)} - \mu\,\mathbf R\vec w^{(t)}\bigr) + \vec w_{\mathrm{q}},\\
\vec e^{(t+1)} &\triangleq \vec w^{(t+1)} - \vec w_{\mathrm{LCMV}}\\
&= \bigl(\mathbf I_M - \mu\,\mathbf P_\perp\mathbf R\mathbf P_\perp\bigr)\vec e^{(t)},\\
0 &< \mu < \frac{2}{\lambda_{\max}(\mathbf P_\perp\mathbf R\mathbf P_\perp)}.
\end{aligned}\tag{0-34}$$

写出完整收敛证明：因为当前权重 $\vec w^{(t)}$ 与最优解 $\vec w_{\mathrm{LCMV}}$ 同在约束平面上，差向量 $\vec e^{(t)} = \vec w^{(t)} - \vec w_{\mathrm{LCMV}}$ 满足 $\mathbf C^H\vec e^{(t)} = \vec 0$，从而 $\mathbf P_\perp\vec e^{(t)} = \vec e^{(t)}$。

先看固定点分解为何成立：因 $\vec w_{\mathrm{LCMV}}$ 满足 $\mathbf C^H\vec w_{\mathrm{LCMV}} = \vec f$，直接展开投影式便知 $\mathbf P_\perp\vec w_{\mathrm{LCMV}} + \vec w_{\mathrm{q}} = \vec w_{\mathrm{LCMV}} - \mathbf C(\mathbf C^H\mathbf C)^{-1}(\mathbf C^H\vec w_{\mathrm{LCMV}}) + \mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f = \vec w_{\mathrm{LCMV}}$。

又在最优点处，式(0-33)给出的梯度 $\mathbf R\vec w_{\mathrm{LCMV}} = \mathbf C(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f$ 落在 $\mathbf C$ 的列空间内，由 $\mathbf P_\perp\mathbf C = \mathbf 0$ 得 $\mathbf P_\perp\mathbf R\vec w_{\mathrm{LCMV}} = \vec 0$。将 $\vec w_{\mathrm{LCMV}} = \mathbf P_\perp\vec w_{\mathrm{LCMV}} + \vec w_{\mathrm{q}}$ 与迭代式相减：

$$\begin{aligned}
\vec e^{(t+1)} &= \mathbf P_\perp\vec e^{(t)} - \mu\,\mathbf P_\perp\mathbf R\vec w^{(t)}\\
&\quad + \mu\,\mathbf P_\perp\mathbf R\vec w_{\mathrm{LCMV}}\\
&= \vec e^{(t)} - \mu\,\mathbf P_\perp\mathbf R\vec e^{(t)}\\
&= \bigl(\mathbf I_M - \mu\,\mathbf P_\perp\mathbf R\mathbf P_\perp\bigr)\vec e^{(t)}.
\end{aligned}$$

对厄米半正定阵 $\mathbf H_\perp \triangleq \mathbf P_\perp\mathbf R\mathbf P_\perp$ 作谱分解 $\mathbf H_\perp = \mathbf U\boldsymbol{\Lambda}\mathbf U^H$，并将误差旋至特征基坐标 $\tilde{\vec e}^{(t)} = \mathbf U^H\vec e^{(t)}$，矩阵递推便完全解耦为 $M$ 条独立标量递推 $\tilde e_i^{(t+1)} = (1 - \mu\lambda_i)\tilde e_i^{(t)}$，即 $\tilde e_i^{(t)} = (1 - \mu\lambda_i)^t\tilde e_i^{(0)}$。

读者常会问一个关键问题：$\mathbf P_\perp\mathbf R\mathbf P_\perp$ 在约束列空间 $\mathcal R(\mathbf C)$ 里有 $K$ 个零特征值（$\lambda_i = 0$，衰减因子 $1 - \mu\cdot 0 = 1$ 并不收缩），为什么不会破坏收敛？原因恰恰在于误差始终满足 $\mathbf C^H\vec e^{(t)} = \vec 0$，即 $\vec e^{(t)}$ 严格垂直于 $\mathcal R(\mathbf C)$，因此误差在这 $K$ 个零特征方向上的投影分量从头到尾恒为零（$\tilde e_i^{(0)} = 0$）。收敛性只由正交补子空间 $\mathcal N(\mathbf C^H)$ 内其余 $M - K$ 个严格正特征值决定，令 $\lvert 1 - \mu\lambda_i\rvert < 1$ 便解得充要稳定步长区间 $0 < \mu < 2/\lambda_{\max}(\mathbf P_\perp\mathbf R\mathbf P_\perp)$。

在图 87a 的白噪声加单秩干扰算例中，$\mathbf P_\perp\mathbf R\mathbf P_\perp$ 两个非零特征值为 $\{1, 19/3\}$；从静态初值 $\vec w^{(0)} = \vec w_{\mathrm{q}}$ 出发时，初始误差完全落在特征值 $\lambda_{\max} = 19/3$ 对应的一维子空间内，故取 $\mu^\star = 3/19 \approx 0.1579$ 可单步收敛至闭式 MVDR 解。

如需查阅凸优化、詹森不等式、二阶锥规划（SOCP）、非负最小二乘 KKT 条件、MagLS 交替投影、$\ell_1$ 软阈值与半正定规划（SDP），可按需查阅 [附录 C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2)–[§18.4.3](18_appendix-advanced-math.md#sec-18-4-3)。

<a name="sec-0-4-3"></a>

#### 0.4.3 高斯–牛顿与 Levenberg–Marquardt 迭代

在近场声源几何定位（[第 4 章 §4.4](04_doa-estimation.md#sec-4-4)）中，测量时差残差 $\vec r(\vec p)$ 是声源三维坐标 $\vec p$ 的非线性函数，目标 $\min_{\vec p}\frac{1}{2}\|\vec r(\vec p)\|_2^2$ 无法直接解线性方程。几何思路很朴素：站在当前位置 $\vec p^{(t)}$，用一条切平面局部近似弯曲的残差函数，把非线性问题拆成一串线性最小二乘子问题，并加上阻尼项防止步子迈得过大脱离近似有效区。

将残差在当前点作一阶泰勒展开 $\vec r(\vec p^{(t)} + \Delta\vec p) \approx \vec r^{(t)} + \mathbf J^{(t)}\Delta\vec p$（其中雅可比矩阵 $[\mathbf J]_{mi} = \partial r_m / \partial p_i$），并加上阻尼惩罚 $\frac{\lambda_{\mathrm{LM}}}{2}\|\Delta\vec p\|_2^2$（$\lambda_{\mathrm{LM}} \ge 0$）。写出二次近似目标并关于 $\Delta\vec p$ 求梯度令零：

$$\begin{aligned}
\tilde J(\Delta\vec p) &= \frac{1}{2}\bigl\|\vec r^{(t)} + \mathbf J^{(t)}\Delta\vec p\bigr\|_2^2\\
&\quad + \frac{\lambda_{\mathrm{LM}}}{2}\|\Delta\vec p\|_2^2,\\
\nabla_{\Delta\vec p}\tilde J &= \mathbf J^{(t)\top}\bigl(\vec r^{(t)} + \mathbf J^{(t)}\Delta\vec p\bigr) + \lambda_{\mathrm{LM}}\Delta\vec p = \vec 0.
\end{aligned}$$

移项整理得到 **Gauss–Newton / Levenberg–Marquardt（LM）** 迭代方程：

$$\begin{aligned}
&\Bigl(\mathbf J^\top\bigl(\vec p^{(t)}\bigr)\mathbf J\bigl(\vec p^{(t)}\bigr) + \lambda_{\mathrm{LM}}\mathbf I\Bigr)\Delta\vec p^{(t)}\\
&\qquad = -\mathbf J^\top\bigl(\vec p^{(t)}\bigr)\vec r\bigl(\vec p^{(t)}\bigr),\\
&\vec p^{(t+1)} = \vec p^{(t)} + \Delta\vec p^{(t)}.
\end{aligned}\tag{0-35}$$

检查阻尼参数的两端极限：当 $\lambda_{\mathrm{LM}}$ 很大时，$\mathbf J^\top\mathbf J$ 可相对忽略，更新步 $\Delta\vec p^{(t)} \approx -\frac{1}{\lambda_{\mathrm{LM}}}\mathbf J^\top\vec r$ 自动退化为稳健的梯度下降；当接近谷底、残差很小时调小 $\lambda_{\mathrm{LM}} \to 0$，它退化为纯 Gauss–Newton 步，享有接近二阶牛顿法的局部快速收敛速度。

看一个一维极小手算例：用残差 $r(p) = p^2 - 2$ 求解 $\sqrt{2} \approx 1.4142$，从初值 $p^{(0)} = 1$ 出发，有 $r(1) = -1$、雅可比导数 $J(1) = 2p^{(0)} = 2$。代入式(0-35)，纯 Gauss–Newton（$\lambda_{\mathrm{LM}} = 0$）得 $\Delta p = -\frac{2(-1)}{4} = +0.5$、$p^{(1)} = 1.5$；加阻尼 LM（$\lambda_{\mathrm{LM}} = 1$）得 $\Delta p = -\frac{2(-1)}{4 + 1} = +0.4$、$p^{(1)} = 1.4$，步子更稳健且更贴近真值。

![图132 高斯–牛顿线性化步长与 LM 阻尼信任域](../figures/fig132_gauss_newton_lm_step.png)

读图 132 时，可把左侧的局部切线/等高线近似与右侧的阻尼步长轨迹合起来看：

- **纯 Gauss–Newton 步（$\lambda_{\mathrm{LM}} = 0$）**：完全信任当前点的局部线性切平面，在残差弯曲剧烈或接近病态的区域可能迈出有效范围、造成目标反弹过冲。
- **LM 阻尼信任域轨迹（$\lambda_{\mathrm{LM}} > 0$）**：随阻尼 $\lambda_{\mathrm{LM}}$ 增大，更新步长逐步缩短并平滑转向稳健的负梯度方向；工程上在误差下降时调小阻尼提速、误差反弹时调大阻尼收步，兼具全局稳健与局部快收敛。

面向非光滑稀疏惩罚与复杂时变方差目标的主化—最小化（MM）与迭代重加权最小二乘（IRLS）推导，收录于 [附录 C §18.4.4](18_appendix-advanced-math.md#sec-18-4-4)。

> **关卡 2B 驿站打卡**：掌握 Wirtinger 复梯度、MVDR/LCMV 约束波束形成与 LM 非线性迭代后，现在可以直接进入 [第 5 章（波束形成）](05_beamforming.md) 与 [第 6 章（声学回声消除 AEC）](06_aec.md) 实战自适应算法。等准备进入去混响、语音分离与追踪时，再回到下方 [§0.5 关卡 2C](#sec-0-5)。

---

<a name="sec-0-5"></a>

### 0.5 关卡 2C：复高斯统计、CRLB、维纳–卡尔曼与扩散场（解锁第 7～11 章）

> **【关卡 2C 驿站导览】** 核心底座的最后一站：补齐复高斯统计、估计精度下界、维纳/卡尔曼滤波与三维弥散场模型。学完这 4 个小节，即可全线打通 [第 7～10 章](07_wpe-dereverberation.md) 主线与 [第 11 章选型指南](11_selection-guide.md)。

<a name="sec-0-5-1"></a>

#### 0.5.1 贝叶斯推断、复高斯分布与协方差估计

**贝叶斯推断、对数几率与三大估计准则**

在 §0.1.2 我们已经掌握了期望线性性、方差叠加与样本均方分解（式(0-3)）。现在补上全书统计推断的三件基础工具：

- **贝叶斯定理、对数几率与 Sigmoid / Softmax**：由联合概率对称性 $P(H_1\mid E)P(E) = P(E\mid H_1)P(H_1)$ 得到贝叶斯公式。在语音活动检测（VAD）与多线索融合（[第 15 章 §15.5](15_target-extraction-diarization.md#sec-15-5)）中，将两假设的后验概率比取自然对数变成**对数几率（log-odds）** $\ell = \ln\frac{p}{1-p}$，条件独立多线索的概率相乘就化为简便的加法累加。把实值对数几率映回 $(0, 1)$ 概率的反函数正是 **Sigmoid** $\sigma(\ell) = \frac{1}{1+e^{-\ell}}$，推广到 $K$ 个互斥类别即为 **Softmax**：

$$\begin{aligned}
\ln\frac{P(H_1\mid E)}{P(H_0\mid E)}
&= \ln\frac{P(H_1)}{P(H_0)}\\
&\quad + \ln\frac{P(E\mid H_1)}{P(E\mid H_0)},\\
\sigma(\ell) &= \frac{1}{1+e^{-\ell}},\\
\operatorname{softmax}_k(\vec z) &= \frac{e^{z_k}}{\sum_{j=1}^K e^{z_j}}.
\end{aligned}\tag{0-36}$$

- **实高斯分布与三大估计准则（MLE / MAP / MMSE）**：$M$ 维实高斯 $\vec x \sim \mathcal N(\vec\mu, \boldsymbol{\Sigma})$（$\boldsymbol{\Sigma} \succ \mathbf 0$）的概率密度为：

    $$\begin{aligned}
    p(\vec x) &= (2\pi)^{-M/2}(\det\boldsymbol{\Sigma})^{-1/2}\\
    &\quad \times \exp\!\left(-\frac{1}{2}(\vec x-\vec\mu)^\top\boldsymbol{\Sigma}^{-1}(\vec x-\vec\mu)\right).
    \end{aligned}$$

    从含噪观测 $\vec x$ 反推未知参数 $\theta$ 有三种常用口径：

    - **最大似然估计（MLE）**：寻找使当前观测出现概率最大的参数 $\arg\max_\theta p(\vec x\mid\theta)$，不依赖先验分布；
    - **最大后验估计（MAP）**：纳入先验 $p(\theta)$ 后取后验峰值 $\arg\max_\theta p(\vec x\mid\theta)p(\theta)$，高斯先验下等价于 Tikhonov 岭正则；
    - **最小均方误差估计（MMSE）**：令 $\mu_{\theta|\vec x} \triangleq \mathbb{E}[\theta\mid\vec x]$ 为后验均值，在条件均方误差中插入并减去 $\mu_{\theta|\vec x}$ 展开：

        $$\begin{aligned}
        \mathbb{E}\bigl[(\theta - \hat\theta)^2 \mid \vec x\bigr]
        &= \mathbb{E}\bigl[(\theta - \mu_{\theta|\vec x} + \mu_{\theta|\vec x} - \hat\theta)^2 \mid \vec x\bigr]\\
        &= \operatorname{Var}(\theta\mid\vec x) + (\hat\theta - \mu_{\theta|\vec x})^2
        \ge \operatorname{Var}(\theta\mid\vec x),
        \end{aligned}$$

        交叉项因 $\mathbb{E}[\theta - \mu_{\theta|\vec x}\mid\vec x] = 0$ 消去，故后验期望 $\hat\theta_{\mathrm{MMSE}} = \mathbb{E}[\theta\mid\vec x]$ 唯一最优（线性高斯情形下 MAP 与 MMSE 重合，即 §0.5.3 维纳与卡尔曼滤波）。

- **总体矩与有限样本协方差**：收集同一频点 $L$ 帧快拍 $\{\vec x_\ell\}_{\ell=1}^L$，样本均值 $\bar{\vec x} = \frac{1}{L}\sum_\ell \vec x_\ell$。将中心化样本协方差 $\hat{\mathbf C} = \frac{1}{L}\sum_\ell (\vec x_\ell - \bar{\vec x})(\vec x_\ell - \bar{\vec x})^H$ 逐项展开，与未中心化二阶矩 $\hat{\mathbf R} = \frac{1}{L}\sum_\ell \vec x_\ell\vec x_\ell^H$ 之间恰好相差样本均值的秩一外积 $\hat{\mathbf C} = \hat{\mathbf R} - \bar{\vec x}\bar{\vec x}^H$（式(0-3)中 $P_u = V_N + \bar u^2$ 的复向量推广）。即便总体理论均值为零，有限快拍样本均值 $\bar{\vec x}$ 通常仍非零；且当快拍数 $L < M$ 时，样本协方差的秩至多为 $L$，必然奇异不可逆。

**恰当（Proper）复高斯与实信号 DFT 端点非圆对称例外**

刻画频域复随机向量 $\vec z = \vec u + \mathrm{j}\vec v \in \mathbb{C}^M$ 的二阶统计特性时，单看厄米协方差 $\mathbf R_{zz} = \mathbb{E}[(\vec z - \vec\mu)(\vec z - \vec\mu)^H]$ 还不够，还须检查不取共轭的**伪协方差（pseudo-covariance）** $\mathbf C_{zz} = \mathbb{E}[(\vec z - \vec\mu)(\vec z - \vec\mu)^\top]$。在零均值标量 $z = u + \mathrm{j}v$ 上展开两者：

$$\begin{aligned}
R_{zz} &= \mathbb{E}[\lvert z\rvert^2] = \sigma_u^2 + \sigma_v^2,\\
C_{zz} &= \mathbb{E}[z^2] = (\sigma_u^2 - \sigma_v^2) + \mathrm{j}\,2\mathbb{E}[uv].
\end{aligned}\tag{0-37}$$

当且仅当中心化伪协方差 $\mathbf C_{zz} = \mathbf 0$ 时，称 $\vec z$ 为二阶**恰当（Proper）**复随机向量；对标量而言，这意味着实虚部等方差 $\sigma_u^2 = \sigma_v^2$ 且互不相关 $\operatorname{Cov}(u, v) = 0$。恰当向量允许非零均值 $\vec\mu \neq \vec 0$，而更强的**圆对称**要求分布旋转不变 $\vec z \overset{d}{=} e^{\mathrm{j}\alpha}\vec z$，必然强制 $\vec\mu = \vec 0$。在零均值复高斯情形下，恰当性与圆对称性完全等价（Schreier & Scharf 2010）。

把大量样本画在复平面上看成一团散点云，画面一目了然：伪协方差实部 $\sigma_u^2 - \sigma_v^2$ 刻画点云在水平实轴与竖直虚轴上的“胖瘦扁平差”，虚部 $2\mathbb{E}[uv]$ 刻画点云相对坐标轴的“倾斜程度”；只有点云既不压扁也不倾斜、呈各向同性正圆时（对照下文图 87b 蓝圆与红虚线椭圆），伪协方差才为零。

**为什么恰当复高斯密度里没有实高斯的系数 $\frac{1}{2}$？** 先看最直观的标量零均值情形 $M = 1$（$z = u + \mathrm{j}v$，总方差 $R_{zz} = \sigma^2$）。因 $C_{zz} = 0$，实部与虚部互不相关且方差各占一半，即 $\sigma_u^2 = \sigma_v^2 = \sigma^2/2$，二维实联合协方差为 $\boldsymbol{\Sigma}_2 = \frac{\sigma^2}{2}\mathbf I_2$。代入二维实高斯密度公式：

$$\begin{aligned}
p(u, v) &= \frac{1}{(2\pi)^{2/2}\sqrt{(\sigma^2/2)^2}}\\
&\quad \times \exp\!\left(-\frac{u^2 + v^2}{2(\sigma^2/2)}\right)\\
&= \frac{1}{\pi\sigma^2}\exp\!\left(-\frac{\lvert z\rvert^2}{\sigma^2}\right).
\end{aligned}$$

系数中的两处 $2$ 全部精确抵消！再借助厄米谱分解四步推出一般 $M$ 维 **Proper 复高斯 $\mathcal{CN}(\vec\mu, \mathbf R_{zz})$** 密度：

1. 对 $\mathbf R_{zz} \succ \mathbf 0$ 作谱分解 $\mathbf R_{zz} = \mathbf U\boldsymbol{\Lambda}\mathbf U^H$（$\lambda_m > 0$），作酉旋转坐标变换 $\tilde{\vec z} = \mathbf U^H(\vec z - \vec\mu)$；
2. 将逆变换 $\vec z - \vec\mu = \mathbf U\tilde{\vec z}$ 的酉阵拆为实虚部 $\mathbf U = \mathbf A + \mathrm{j}\mathbf B$，其在 $2M$ 维实虚坐标下对应实分块阵 $\mathbf Q_{\mathrm{real}} = \begin{bmatrix}\mathbf A & -\mathbf B\\ \mathbf B & \mathbf A\end{bmatrix}$（第 1 步前向变换 $\mathbf U^H = \mathbf A^\top - \mathrm{j}\mathbf B^\top$ 对应其转置 $\mathbf Q_{\mathrm{real}}^\top$）；由 $\mathbf U^H\mathbf U = \mathbf I_M$ 可验证 $\mathbf Q_{\mathrm{real}}^\top\mathbf Q_{\mathrm{real}} = \mathbf I_{2M}$，因此两者均为正交阵且雅可比行列式绝对值 $\lvert\det\mathbf Q_{\mathrm{real}}\rvert = \lvert\det\mathbf Q_{\mathrm{real}}^\top\rvert = 1$，对应刚性保体积正交旋转，概率密度不变 $p(\vec z) = p(\tilde{\vec z})$；
3. 检查变换后的二阶矩：协方差化为对角阵 $\mathbb{E}[\tilde{\vec z}\tilde{\vec z}^H] = \mathbf U^H\mathbf R_{zz}\mathbf U = \boldsymbol{\Lambda}$；求伪协方差时需用**普通转置**（不取共轭）$\tilde{\vec z}^\top = (\vec z - \vec\mu)^\top(\mathbf U^H)^\top = (\vec z - \vec\mu)^\top\mathbf U^*$，因此 $\mathbb{E}[\tilde{\vec z}\tilde{\vec z}^\top] = \mathbf U^H\mathbf C_{zz}\mathbf U^* = \mathbf 0$，各分量 $\tilde z_m \sim \mathcal{CN}(0, \lambda_m)$ 彼此独立；
4. 把 $M$ 个标量密度直接连乘，并代回 $\prod_{m=1}^M \lambda_m = \det\mathbf R_{zz}$ 与 $\tilde{\vec z}^H\boldsymbol{\Lambda}^{-1}\tilde{\vec z} = (\vec z - \vec\mu)^H\mathbf R_{zz}^{-1}(\vec z - \vec\mu)$：

$$\begin{aligned}
p(\vec z) &= \prod_{m=1}^M \frac{1}{\pi\lambda_m}\exp\!\left(-\frac{\lvert\tilde z_m\rvert^2}{\lambda_m}\right)\\
&= \frac{1}{\pi^M\det(\mathbf R_{zz})}\exp\!\Bigl(-(\vec z - \vec\mu)^H\mathbf R_{zz}^{-1}(\vec z - \vec\mu)\Bigr).
\end{aligned}$$

对 $L$ 帧独立零均值快拍连乘密度并计算 $-\frac{1}{L}\ln\prod_{\ell=1}^L p(\vec z_\ell)$，略去常数 $M\ln\pi$。对二次型求和施用“标量变迹”技巧——$1\times 1$ 标量等于自身的迹，再套用式(0-17)迹循环律把 $\vec z_\ell^H$ 挪到最右侧：

$$\frac{1}{L}\sum_{\ell=1}^L \vec z_\ell^H\mathbf R_{zz}^{-1}\vec z_\ell = \frac{1}{L}\sum_{\ell=1}^L \operatorname{tr}\!\bigl(\vec z_\ell^H\mathbf R_{zz}^{-1}\vec z_\ell\bigr) = \operatorname{tr}\!\left(\mathbf R_{zz}^{-1}\cdot\frac{1}{L}\sum_{\ell=1}^L \vec z_\ell\vec z_\ell^H\right) = \operatorname{tr}\!\bigl(\mathbf R_{zz}^{-1}\hat{\mathbf R}\bigr),$$

便得到平均负对数似然：

$$\begin{aligned}
p(\vec z) &= \frac{1}{\pi^M\det(\mathbf R_{zz})}\\
&\quad \times \exp\!\Bigl(-(\vec z - \vec\mu)^H\mathbf R_{zz}^{-1}(\vec z - \vec\mu)\Bigr),\\
\mathcal L_{\mathrm{NLL}}(\mathbf R_{zz})
&= -\frac{1}{L}\sum_{\ell=1}^L \ln p(\vec z_\ell) - M\ln\pi\\
&= \ln\det\mathbf R_{zz} + \operatorname{tr}\!\bigl(\mathbf R_{zz}^{-1}\hat{\mathbf R}\bigr).
\end{aligned}\tag{0-38}$$

当 $\hat{\mathbf R} \succ \mathbf 0$ 时，仅凭 §0.2.5 的厄米谱分解即可直接证明最大似然解唯一为 $\hat{\mathbf R}_{\mathrm{MLE}} = \hat{\mathbf R}$。

先在 $\mathbf R_{zz} = \hat{\mathbf R}$ 处算得基准值 $\mathcal L_{\mathrm{NLL}}(\hat{\mathbf R}) = \ln\det\hat{\mathbf R} + \operatorname{tr}(\hat{\mathbf R}^{-1}\hat{\mathbf R}) = \ln\det\hat{\mathbf R} + M$；再令正定阵 $\mathbf M = \hat{\mathbf R}^{1/2}\mathbf R_{zz}^{-1}\hat{\mathbf R}^{1/2} \succ \mathbf 0$，记其特征值为 $\mu_1, \ldots, \mu_M > 0$。结合迹循环律 $\operatorname{tr}(\mathbf R_{zz}^{-1}\hat{\mathbf R}) = \operatorname{tr}(\mathbf M) = \sum_{m=1}^M \mu_m$ 与行列式乘积律 $\det\mathbf M = \det(\hat{\mathbf R}) / \det(\mathbf R_{zz}) = \prod_{m=1}^M \mu_m$，逐行相减展开：

$$\begin{aligned}
\mathcal L_{\mathrm{NLL}}(\mathbf R_{zz}) - \mathcal L_{\mathrm{NLL}}(\hat{\mathbf R})
&= \bigl(\ln\det\mathbf R_{zz} + \operatorname{tr}(\mathbf R_{zz}^{-1}\hat{\mathbf R})\bigr) - \bigl(\ln\det\hat{\mathbf R} + M\bigr)\\
&= \operatorname{tr}(\mathbf M) - M - \ln\!\left(\frac{\det\hat{\mathbf R}}{\det\mathbf R_{zz}}\right)\\
&= \operatorname{tr}(\mathbf M) - M - \ln\det\mathbf M\\
&= \sum_{m=1}^M \bigl(\mu_m - 1 - \ln\mu_m\bigr) \ge 0.
\end{aligned}$$

因标量函数 $g(x) = x - 1 - \ln x$ 在 $x > 0$ 上满足 $g'(x) = 1 - 1/x$，在 $(0, 1)$ 递减、在 $(1, \infty)$ 递增且 $g(1) = 0$，故各项均非负；当且仅当全部 $\mu_m = 1$、即 $\mathbf M = \mathbf I_M$ 且 $\mathbf R_{zz} = \hat{\mathbf R}$ 时取等。如需从矩阵微分视角复核驻点，亦可参见 [附录 C §18.4.1](18_appendix-advanced-math.md#sec-18-4-1) 式(18-8)。

| 对比维度 | $M$ 维实高斯 $\mathcal N(\vec\mu, \boldsymbol{\Sigma})$ | $M$ 维恰当（零均值时圆对称）复高斯 $\mathcal{CN}(\vec\mu, \mathbf R_{zz})$ |
|---|---|---|
| 二阶矩完备条件 | 对称正定 $\boldsymbol{\Sigma} \succ \mathbf 0$ | 厄米正定 $\mathbf R_{zz} \succ \mathbf 0$ 且中心化伪协方差 $\mathbf C_{zz} = \mathbf 0$ |
| 归一化前缀 | $(2\pi)^{-M/2}(\det\boldsymbol{\Sigma})^{-1/2}$ | $\pi^{-M}(\det\mathbf R_{zz})^{-1}$（无 $-1/2$ 幂次） |
| 指数与似然系数 | $-\frac{1}{2}(\vec x-\vec\mu)^\top\boldsymbol{\Sigma}^{-1}(\vec x-\vec\mu)$；$\frac{1}{2}\ln\det\boldsymbol{\Sigma}$ | $-(\vec z-\vec\mu)^H\mathbf R_{zz}^{-1}(\vec z-\vec\mu)$；$\ln\det\mathbf R_{zz}$ |
| 实信号偶数点 DFT 频点 | 直流 $k=0$ 与奈奎斯特 $k=N/2$（纯实数） | 内部复频点 $1 \le k < N/2$ |

**验证实信号 DFT 端点非圆对称例外（图 87c 与 `E00-13`）**：对实白噪声 $x[n] \sim \mathcal N(0, \sigma^2)$（$\mathbb{E}[x[n]x[m]] = \sigma^2\delta[n-m]$）做偶数点 $N$ 的酉 DFT $X[k] = \frac{1}{\sqrt{N}}\sum_{n=0}^{N-1} x[n]e^{-\mathrm{j}\frac{2\pi}{N}kn}$，计算伪方差：

$$\begin{aligned}
C_{XX}[k] &= \mathbb{E}\bigl[X[k]^2\bigr]\\
&= \frac{1}{N}\sum_{n,m=0}^{N-1} \mathbb{E}[x[n]x[m]]\,e^{-\mathrm{j}\frac{2\pi}{N}k(n+m)}\\
&= \frac{\sigma^2}{N}\sum_{n=0}^{N-1} e^{-\mathrm{j}\frac{4\pi}{N}kn}.
\end{aligned}$$

当 $1 \le k < N/2$ 时，$2k$ 不是 $N$ 的整数倍，由 §0.2.3 单位根正交和知 $C_{XX}[k] = 0$（严格圆对称）；唯独直流 $k = 0$ 与奈奎斯特 $k = N/2$ 处 $e^{-\mathrm{j}\frac{4\pi}{N}kn} \equiv 1$，故 $C_{XX}[0] = C_{XX}[N/2] = \sigma^2 \neq 0$。这两个端点是纯实数高斯变量，严格写对数似然时须乘回系数 $\frac{1}{2}$。

含隐变量的 EM 算法、KL / Itakura–Saito 散度、IS-NMF 乘性更新以及超高斯拉普拉斯、cACG 等声学非高斯先验，收录于 [附录 C §18.5.1](18_appendix-advanced-math.md#sec-18-5-1)–[§18.5.2](18_appendix-advanced-math.md#sec-18-5-2)。

<a name="sec-0-5-2"></a>

#### 0.5.2 Fisher 信息与克拉美–罗下界（CRLB）

一次观测 $\vec x$ 给出一条对数似然曲线。曲线在给定参数 $\theta$ 处的负二阶导数称为观测信息，其大小会随数据变化。固定真值，按该真值下的分布对观测取期望，在下述正则条件下得到 Fisher 信息 $I(\theta) = -\mathbb{E}[\partial_\theta^2\ln p] = \mathbb{E}[(\partial_\theta\ln p)^2]$。

这两项等价只需对归一条件 $\int p(\vec x;\theta)\,\mathrm{d}\vec x = 1$ 连续求两次导即可看清：首次求导得 $\int (\partial_\theta\ln p)\,p\,\mathrm{d}\vec x = 0$，再按乘积律求导并代入 $\partial_\theta p = p\,\partial_\theta\ln p$：

$$\begin{aligned}
0 &= \partial_\theta\int (\partial_\theta\ln p)\,p\,\mathrm{d}\vec x
= \int (\partial_\theta^2\ln p)\,p\,\mathrm{d}\vec x + \int (\partial_\theta\ln p)\,(\partial_\theta p)\,\mathrm{d}\vec x\\
&= \mathbb{E}\bigl[\partial_\theta^2\ln p\bigr] + \mathbb{E}\bigl[(\partial_\theta\ln p)^2\bigr]
\;\Longrightarrow\; -\mathbb{E}\bigl[\partial_\theta^2\ln p\bigr] = \mathbb{E}\bigl[(\partial_\theta\ln p)^2\bigr].
\end{aligned}$$

若参数略微偏离真值便使期望对数似然明显下降，信息量就大；曲线越平缓，可从观测中区分的小变化越有限。单次观测的峰可以偏离真值。

本节假定概率密度关于参数 $\vec\theta \in \mathbb{R}^P$ 可微、积分支撑域不随参数变化、求导与积分可交换，且 Fisher 信息矩阵有限正定。在这些正则条件下，任何无偏估计量 $\hat{\vec\theta}(\vec x)$（$\mathbb{E}[\hat{\vec\theta}] = \vec\theta$）的误差协方差都存在不可突破的理论下限——**克拉美—罗下界（CRLB）**，由 **Fisher 信息矩阵（FIM）** $\mathbf I(\vec\theta)$ 的逆给出：

$$\begin{aligned}
\operatorname{Cov}(\hat{\vec\theta}) &= \mathbb{E}\!\bigl[(\hat{\vec\theta} - \vec\theta)(\hat{\vec\theta} - \vec\theta)^\top\bigr] \succeq \mathbf I^{-1}(\vec\theta),\\
&[\mathbf I(\vec\theta)]_{ij}\\
&\quad = \mathbb{E}\!\bigl[\partial_{\theta_i}\ln p(\vec x;\vec\theta)\,\partial_{\theta_j}\ln p(\vec x;\vec\theta)\bigr],\\
[\mathbf I(\vec\theta)]_{ij}^{\mathrm{SB}} &= L\operatorname{tr}\!\bigl(\mathbf C^{-1}\partial_i\mathbf C\,\mathbf C^{-1}\partial_j\mathbf C\bigr)\\
&\quad + 2L\operatorname{Re}\!\bigl\{(\partial_i\vec\mu)^H\mathbf C^{-1}(\partial_j\vec\mu)\bigr\}.
\end{aligned}\tag{0-39}$$

先推导标量情形的一维 CRLB，看清它本质上就是柯西—施瓦茨不等式。利用 $\partial_\theta p = p\,\partial_\theta\ln p$，分别对无偏条件 $\int \hat\theta p\,\mathrm{d}\vec x = \theta$ 与归一条件 $\int p\,\mathrm{d}\vec x = 1$ 关于 $\theta$ 求导：

$$\begin{aligned}
\int \hat\theta(\vec x)\,\bigl(\partial_\theta\ln p\bigr)\,p(\vec x;\theta)\,\mathrm{d}\vec x &= 1,\\
\int \bigl(\partial_\theta\ln p\bigr)\,p(\vec x;\theta)\,\mathrm{d}\vec x &= 0,\\
\mathbb{E}\bigl[(\hat\theta - \theta)\,(\partial_\theta\ln p)\bigr] &= 1 - \theta\cdot 0 = 1,\\
1 &= \Bigl(\mathbb{E}\bigl[(\hat\theta - \theta)\,(\partial_\theta\ln p)\bigr]\Bigr)^2\\
&\le \mathbb{E}\bigl[(\hat\theta - \theta)^2\bigr]\,\mathbb{E}\bigl[(\partial_\theta\ln p)^2\bigr]\\
&= \operatorname{Var}(\hat\theta)\,I(\theta),\\
\operatorname{Var}(\hat\theta) &\ge \frac{1}{I(\theta)}.
\end{aligned}$$

对 $L$ 帧独立恰当复高斯观测 $\vec x_\ell \sim \mathcal{CN}(\vec\mu(\vec\theta), \mathbf C(\vec\theta))$，式(0-39)末行的 **Slepian–Bangs 公式**同时计入了协方差变化项与均值变化项（Stoica & Nehorai 1989, 1990；Kay 1993）。

当噪声为与参数无关的白噪声 $\mathbf C = \sigma_v^2\mathbf I_M$（$\partial_i\mathbf C = \mathbf 0$）时，迹项归零。定义第 $\ell$ 帧白噪声残差为 $\vec v_\ell \triangleq \vec x_\ell - \vec\mu(\vec\theta) \sim \mathcal{CN}(\vec 0, \sigma_v^2\mathbf I_M)$，其关于实参数 $\theta_i$ 的导数为 $\partial_i\vec v_\ell = -\partial_i\vec\mu$。对式(0-38)的对数似然 $\ln p = -\frac{1}{\sigma_v^2}\sum_{\ell=1}^L \vec v_\ell^H\vec v_\ell + \text{const}$ 按乘积律求偏导，两个负号相抵变为正号：

$$\begin{aligned}
s_i &= \partial_i\ln p
= -\frac{1}{\sigma_v^2}\sum_{\ell=1}^L \bigl((\partial_i\vec v_\ell)^H\vec v_\ell + \vec v_\ell^H(\partial_i\vec v_\ell)\bigr)\\
&= \frac{1}{\sigma_v^2}\sum_{\ell=1}^L \bigl((\partial_i\vec\mu)^H\vec v_\ell + \vec v_\ell^H(\partial_i\vec\mu)\bigr)
= \frac{2}{\sigma_v^2}\sum_{\ell=1}^L \operatorname{Re}\!\bigl\{(\partial_i\vec\mu)^H\vec v_\ell\bigr\}.
\end{aligned}$$

再求 $\mathbb{E}[s_i s_j]$：因各帧独立零均值，跨帧交叉项归零、留下 $L$ 份相同单帧项。记 $a_i = (\partial_i\vec\mu)^H\vec v_\ell$、$a_j = (\partial_j\vec\mu)^H\vec v_\ell$ 并用 $2\operatorname{Re}\{a_i\} = a_i + a_i^*$ 展开，由于圆对称噪声的伪协方差 $\mathbb{E}[\vec v_\ell\vec v_\ell^\top] = \mathbf 0$，不共轭项 $\mathbb{E}[a_i a_j] = (\partial_i\vec\mu)^H\mathbb{E}[\vec v_\ell\vec v_\ell^\top](\partial_j\vec\mu)^* = 0$ 精确消失，余下两项共轭配对合成系数 $2$：

$$\begin{aligned}
[\mathbf I(\vec\theta)]_{ij} &= \mathbb{E}[s_i s_j]
= \frac{L}{\sigma_v^4}\,\mathbb{E}\!\bigl[(a_i + a_i^*)(a_j + a_j^*)\bigr]\\
&= \frac{L}{\sigma_v^4}\Bigl(\underbrace{\mathbb{E}[a_i a_j] + \mathbb{E}[a_i^* a_j^*]}_{0} + \mathbb{E}[a_i a_j^*] + \mathbb{E}[a_i^* a_j]\Bigr)\\
&= \frac{L}{\sigma_v^4}\cdot 2\operatorname{Re}\!\Bigl\{(\partial_i\vec\mu)^H\underbrace{\mathbb{E}[\vec v_\ell\vec v_\ell^H]}_{\sigma_v^2\mathbf I_M}(\partial_j\vec\mu)\Bigr\}
= \frac{2L}{\sigma_v^2}\operatorname{Re}\!\bigl\{(\partial_i\vec\mu)^H(\partial_j\vec\mu)\bigr\}.
\end{aligned}$$

下面直接利用 §0.2.5 式(0-17)的 $2\times 2$ 矩阵求逆公式，完整算出双麦窄带 TDOA 定位下界。取麦 1 为参考，记两麦到达时差为 $\tau_{21} = t_2 - t_1$（本节推导中简记为 $\tau$），$\varphi$ 为参考麦处的初相。两麦观测均值为 $\vec\mu(\tau, \varphi) = A e^{\mathrm{j}\varphi}[1,\ e^{-\mathrm{j}\omega\tau}]^\top$，信噪比 $\mathrm{SNR} = \lvert A\rvert^2/\sigma_v^2$。分别对时延 $\tau$ 与源初相 $\varphi$ 求偏导：

$$\begin{aligned}
\partial_\tau\vec\mu &= A e^{\mathrm{j}\varphi}\begin{bmatrix}0\\ -\mathrm{j}\omega e^{-\mathrm{j}\omega\tau}\end{bmatrix},\\
\partial_\varphi\vec\mu &= \mathrm{j}A e^{\mathrm{j}\varphi}\begin{bmatrix}1\\ e^{-\mathrm{j}\omega\tau}\end{bmatrix}.
\end{aligned}$$

逐项代入白噪声 Slepian–Bangs 公式，注意 $(\partial_\tau\vec\mu)^H$ 把 $-\mathrm{j}\omega$ 共轭为 $+\mathrm{j}\omega$，得到 $2\times 2$ 联合 FIM：

$$\begin{aligned}
I_{\tau\tau} &= \frac{2L}{\sigma_v^2}\omega^2\lvert A\rvert^2 = 2L\omega^2\mathrm{SNR},\\
I_{\varphi\varphi} &= \frac{2L}{\sigma_v^2}(2\lvert A\rvert^2) = 4L\mathrm{SNR},\\
I_{\tau\varphi} &= \frac{2L}{\sigma_v^2}\operatorname{Re}\!\bigl\{(+\mathrm{j}\omega)(+\mathrm{j})\lvert A\rvert^2\bigr\} = -2L\omega\mathrm{SNR}.
\end{aligned}$$

若源初相 $\varphi$ 已知（主动导频测距），时延方差下界为 $1/I_{\tau\tau}$；在被动语音定位中初相 $\varphi$ 未知，按式(0-17)对 $2\times 2$ 矩阵 $\mathbf I$ 求逆可得 $[\mathbf I^{-1}]_{11} = \frac{I_{\varphi\varphi}}{I_{\tau\tau}I_{\varphi\varphi} - I_{\tau\varphi}^2} = (I_{\tau\tau} - I_{\tau\varphi}^2 / I_{\varphi\varphi})^{-1}$。

由此算出有效信息量 $I_{\mathrm{eff}}(\tau) = L\omega^2\mathrm{SNR}$——未知初相正好扣掉一半信息量，使时延标准差下界展宽为 $\sqrt{2}$ 倍（一般高维分块舒尔补见 [附录 C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2) 式(18-5)）。

![图123 Fisher 信息曲率直觉与二维参数舒尔补边际投影展宽](../figures/fig123_fisher_curvature_schur_crlb.png)

读图 123 时，可对照左右两幅子图理解一维曲率与多维耦合下界：

- **子图 (a) 期望对数似然的局部曲率**：两条曲线用 $-\tfrac12 I(\tau)(\Delta\tau)^2$ 表示真值附近的期望对数似然变化。曲率越大，时延的标准差下界 $1/\sqrt{I(\tau)}$ 越小。
- **子图 (b) 二维 $(\tau, \varphi)$ 倾斜置信椭圆与舒尔补边际投影**：已知初相相当于沿水平切片取截面，宽度较窄；未知初相须把倾斜椭圆整体垂直投影到 $\tau$ 轴上，边际标准差下界恰好展宽为 $\sqrt{2}$ 倍。

**模型复杂度惩罚（供第 4 章估计未知声源个数按需查阅）**。在[第 4 章 §4.6.5](04_doa-estimation.md#sec-4-6-5) 判断房间里有几个声源时，只看拟合度往往会偏爱更多参数——就像拿高次曲线硬穿每个噪声点反而把噪声当成信号。工程上在负对数似然后面加上一项随自由度 $p_k$ 递增的惩罚账单，便得到信息准则 $\mathrm{AIC}$ 与 $\mathrm{MDL}$。

在复高斯空间白噪声模型下，$k$ 个信号特征值与 $k$ 维正交信号子空间的独立实自由度为 $p_k = k(2M - k)$（不含与 $k$ 无关的噪声方差自由度 $+1$；逐项计数见[第 4 章 §4.6.5](04_doa-estimation.md#sec-4-6-5)）。$\mathrm{MDL}$ 因惩罚系数含 $\ln L$ 而在大快拍下具强一致性，Wax–Kailath（1985）似然项则用末尾 $M - k$ 个噪声特征值的几何均值与算术均值之比刻画噪声白度：

$$\begin{aligned}
I_{\mathrm{eff}}(\tau) &= I_{\tau\tau} - \frac{I_{\tau\varphi}^2}{I_{\varphi\varphi}} = L\omega^2\mathrm{SNR},\\
\operatorname{Var}(\hat\tau) &\ge \frac{1}{4\pi^2 f^2 L\,\mathrm{SNR}},\\
\mathrm{AIC}(k) &= -2\ln\mathcal L(\hat{\vec\theta}_k) + 2p_k,\\
\mathrm{MDL}(k) &= -\ln\mathcal L(\hat{\vec\theta}_k) + \frac{1}{2}p_k\ln L,\\
-\ln\mathcal L_{\mathrm{WK}}(k) &= -L(M - k)\ln\!\left(\frac{G_k}{A_k}\right),\\
G_k &= \Bigl(\prod_{i=k+1}^M \hat\lambda_i\Bigr)^{1/(M-k)},\\
A_k &= \frac{1}{M-k}\sum_{i=k+1}^M \hat\lambda_i.
\end{aligned}\tag{0-40}$$

留意 Wax–Kailath 似然与 §0.1.2 均值不等式的直接联系：由算术—几何均值不等式（AM–GM），末尾 $M - k$ 个正噪声特征值的几何均值永远不超过算术均值，故括号内比值 $\le 1$、取负对数恒非负。当且仅当所有噪声特征值严格相等（纯白噪声平坦基底）时，该负对数似然归零；若错误多估声源数，虽然能微弱压低似然项，却会触发自由度惩罚项 $\frac{1}{2}p_k\ln L$ 陡增。

拿 $M = 4$ 支麦克风、$L = 100$ 帧、实测特征值 $\hat{\vec\lambda} = [100, 1, 1, 1]$（对应 $1$ 个强声源加平坦白噪）心算三档便一目了然：

- 猜 $k = 0$ 个声源：全部 $4$ 个特征值的 $G_0 = 100^{1/4} \approx 3.162$、$A_0 = 25.75$，似然惩罚高达 $-400\ln(3.162/25.75) \approx +838.9$，$p_0 = 0$，故 $\mathrm{MDL}(0) \approx 838.9$；
- 猜 $k = 1$ 个声源：末尾 $3$ 个噪声特征值 $[1, 1, 1]$ 完全平坦，似然项归零，$p_1 = 1\times(8 - 1) = 7$，故 $\mathrm{MDL}(1) = 0 + \frac{1}{2}\cdot 7\ln(100) \approx 16.1$（全局最低）；
- 猜 $k = 2$ 个声源：末尾 $[1, 1]$ 似然仍为零，但自由度增至 $p_2 = 2\times(8 - 2) = 12$，罚项跳升至 $\mathrm{MDL}(2) = \frac{1}{2}\cdot 12\ln(100) \approx 27.6 > 16.1$。

MDL 由此稳稳选出真实源数 $k = 1$。

补充一条跨越第 0 章与第 2、4 章的等价关系：在本书坐标中 $\tau_{21} = t_2 - t_1 = -d\sin\theta/c$。改以相反顺序 $\tau_{12} = t_1 - t_2$ 为参数时，信息矩阵的交叉项 $I_{\tau\varphi}$ 翻号；式(0-40)只用到交叉项的平方，因此时延方差下界保持不变。

按此几何关系换算为角度下界后，其下界与假定每帧复源幅 $s_\ell = A_\ell e^{\mathrm{j}\varphi_\ell}$ 均独立未知的确定性 CRLB 在 $M = 2$ 时完全相等。原因在于：实幅度偏导 $\partial_A\vec\mu$ 与时延偏导 $\partial_\tau\vec\mu$ 在 $\operatorname{Re}\{\cdot\}$ 内积下严格正交，未知实幅不折损时延信息；而在双麦模型中，无论各帧共享初相还是独立初相，每帧可提取的时延信息都只来自两麦含噪相位之差，两路噪声叠加恰好使每帧信息减半。

<a name="sec-0-5-3"></a>

#### 0.5.3 维纳滤波（Wiener–Hopf）与卡尔曼滤波

**一、高斯—马尔可夫定理与广义最小二乘（GLS / WLS）**（[第 4 章 §4.4](04_doa-estimation.md#sec-4-4)、[第 7 章 §7.2](07_wpe-dereverberation.md#sec-7-2) 与[附录 A §16.3](16_appendix-symbols-math.md#sec-16-3)）

考虑含噪线性模型 $\vec b = \mathbf A\vec x_* + \vec n$，其中 $\mathbf A \in \mathbb{C}^{m\times p}$ 列满秩，噪声零均值且已知正定协方差 $\mathbf C_{nn} = \mathbb{E}[\vec n\vec n^H] \succ \mathbf 0$。当各通道噪声强弱不等或存在相关时，普通最小二乘（OLS）平等对待所有通道不再最优。

沿用 §0.3.2 的 **Cholesky 预白化**思路：分解 $\mathbf C_{nn} = \mathbf L\mathbf L^H$，对观测方程两边左乘白化阵 $\mathbf W = \mathbf L^{-1}$ 得 $\tilde{\vec b} = \tilde{\mathbf A}\vec x_* + \tilde{\vec n}$，此时白化噪声协方差还原为 $\mathbf I_m$。

利用 $\mathbf W^H\mathbf W = \mathbf C_{nn}^{-1}$，在白化空间求普通最小二乘：

$$\min_{\vec x}\|\tilde{\mathbf A}\vec x - \tilde{\vec b}\|_2^2
= (\mathbf A\vec x - \vec b)^H\mathbf C_{nn}^{-1}(\mathbf A\vec x - \vec b),$$

由此得到广义最小二乘（GLS / WLS）闭式解与加权正交性：

$$\begin{aligned}
\hat{\vec x}_{\mathrm{GLS}} &= \bigl(\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A\bigr)^{-1}\mathbf A^H\mathbf C_{nn}^{-1}\vec b,\\
\operatorname{Cov}(\hat{\vec x}_{\mathrm{GLS}}) &= \bigl(\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A\bigr)^{-1},\\
\mathbf A^H\mathbf C_{nn}^{-1}(\mathbf A\hat{\vec x}_{\mathrm{GLS}} - \vec b) &= \vec 0,\\
\operatorname{Cov}(\tilde{\vec x}) - \operatorname{Cov}(\hat{\vec x}_{\mathrm{GLS}}) &= \mathbf D\mathbf C_{nn}\mathbf D^H \succeq \mathbf 0.
\end{aligned}\tag{0-41}$$

下面证明**高斯—马尔可夫（Gauss–Markov）最佳线性无偏估计（BLUE）定理**：记 $\mathbf G_{\mathrm{GLS}} = (\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A)^{-1}\mathbf A^H\mathbf C_{nn}^{-1}$，把任意其他线性无偏估计写为 $\tilde{\vec x} = (\mathbf G_{\mathrm{GLS}} + \mathbf D)\vec b$。

由无偏条件 $(\mathbf G_{\mathrm{GLS}} + \mathbf D)\mathbf A = \mathbf I_p$ 结合 $\mathbf G_{\mathrm{GLS}}\mathbf A = \mathbf I_p$，立即给出 $\mathbf D\mathbf A = \mathbf 0$，展开估计协方差：

$$\begin{aligned}
\operatorname{Cov}(\tilde{\vec x}) &= (\mathbf G_{\mathrm{GLS}} + \mathbf D)\mathbf C_{nn}(\mathbf G_{\mathrm{GLS}} + \mathbf D)^H\\
&= \mathbf G_{\mathrm{GLS}}\mathbf C_{nn}\mathbf G_{\mathrm{GLS}}^H
+ \mathbf G_{\mathrm{GLS}}\mathbf C_{nn}\mathbf D^H\\
&\quad + \mathbf D\mathbf C_{nn}\mathbf G_{\mathrm{GLS}}^H
+ \mathbf D\mathbf C_{nn}\mathbf D^H.
\end{aligned}$$

因交叉项严格消去：

$$\begin{aligned}
\mathbf G_{\mathrm{GLS}}\mathbf C_{nn}\mathbf D^H
&= (\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A)^{-1}\mathbf A^H\mathbf D^H\\
&= (\mathbf A^H\mathbf C_{nn}^{-1}\mathbf A)^{-1}(\mathbf D\mathbf A)^H = \mathbf 0,
\end{aligned}$$

于是得到：

$$\begin{aligned}
\operatorname{Cov}(\tilde{\vec x})
&= \operatorname{Cov}(\hat{\vec x}_{\mathrm{GLS}}) + \mathbf D\mathbf C_{nn}\mathbf D^H\\
&\succeq \operatorname{Cov}(\hat{\vec x}_{\mathrm{GLS}}),
\end{aligned}$$

全程无需高斯分布假设。

有趣的是，当两通道噪声强正相关时，GLS 甚至会给高噪通道分配**负权重**。取 $\mathbf A = [1, 1]^\top$ 与下式噪声协方差，套用式(0-17)的 $2\times 2$ 逆公式（$\det\mathbf C_{nn} = 1\times 2 - 1.2^2 = 0.56$）即可手算核验：

$$\begin{aligned}
\mathbf C_{nn} &= \begin{bmatrix}1 & 1.2\\ 1.2 & 2\end{bmatrix},\qquad
\mathbf C_{nn}^{-1} = \frac{1}{0.56}\begin{bmatrix}2 & -1.2\\ -1.2 & 1\end{bmatrix},\\
\mathbf A^\top\mathbf C_{nn}^{-1} &= \frac{1}{0.56}\bigl[0.8,\ -0.2\bigr],\qquad
\mathbf A^\top\mathbf C_{nn}^{-1}\mathbf A = \frac{0.6}{0.56},\\
\vec g_{\mathrm{GLS}}^\top &= (\mathbf A^\top\mathbf C_{nn}^{-1}\mathbf A)^{-1}\mathbf A^\top\mathbf C_{nn}^{-1}
= \frac{1}{0.6}\bigl[0.8,\ -0.2\bigr] = \left[+\frac{4}{3},\ -\frac{1}{3}\right].
\end{aligned}$$

最优权重约为 $[+1.333, -0.333]^\top$（和仍为 $1$），借通道相减抵消共模噪声，把估计方差从单麦的 $1.0$ 进一步压低到 $0.56 / 0.6 = 14/15 \approx 0.933$。

**二、维纳—霍夫（Wiener–Hopf）正交原理与 MVDR 串联等价性**

当随机目标信号 $s$（方差 $\phi_s$）与多麦观测 $\vec x$ 的互相关向量为 $\vec r_{xs} = \mathbb{E}[\vec x s^*]$ 时，把线性估计误差的均方值展开为：

$$\begin{aligned}
\mathrm{MSE}(\vec w) &= \mathbb{E}\bigl[\lvert s - \vec w^H\vec x\rvert^2\bigr]\\
&= \phi_s - \vec w^H\vec r_{xs} - \vec r_{xs}^H\vec w + \vec w^H\mathbf R_{xx}\vec w.
\end{aligned}$$

按式(0-30)令 $\nabla_{\vec w^*}\mathrm{MSE} = -\vec r_{xs} + \mathbf R_{xx}\vec w = \vec 0$，便得到**维纳—霍夫方程** $\vec w_{\mathrm{W}} = \mathbf R_{xx}^{-1}\vec r_{xs}$ 与**正交原理**（最优估计残差与观测空间正交）。

再考察单源加独立总干扰噪声模型 $\vec x = \vec a s + \vec n$。全书统一以 $\mathbf R_{nn}$ 记总干扰加噪声协方差，故 $\mathbf R_{xx} = \mathbf R_{nn} + \phi_s\vec a\vec a^H$、$\vec r_{xs} = \phi_s\vec a$。记 $\beta \triangleq \vec a^H\mathbf R_{nn}^{-1}\vec a$，先验算 MVDR 输出信干噪比：由式(0-33)知 $\vec w_{\mathrm{MVDR}} = \mathbf R_{nn}^{-1}\vec a / \beta$ 满足无失真 $\vec w_{\mathrm{MVDR}}^H\vec a = 1$（输出目标功率 $\phi_s$）且输出干扰加噪声功率为 $P_{\min}^{\mathrm{MVDR}} = 1/\beta$，故 $\mathrm{SINR}_{\mathrm{MVDR}} = \phi_s / (1/\beta) = \phi_s\beta$。

将 $\mathbf A = \mathbf R_{nn}$、$\mathbf U = \vec a$、$\mathbf C = [\phi_s]$（$\mathbf C^{-1} = \phi_s^{-1}$）、$\mathbf V = \vec a^H$ 代入式(0-23)一般秩一 Woodbury 逆公式，先写出 $\mathbf R_{xx}^{-1}$ 再右乘 $\vec a$：

$$\begin{aligned}
\mathbf R_{xx}^{-1} &= \bigl(\mathbf R_{nn} + \phi_s\vec a\vec a^H\bigr)^{-1}\\
&= \mathbf R_{nn}^{-1} - \mathbf R_{nn}^{-1}\vec a\bigl(\phi_s^{-1} + \vec a^H\mathbf R_{nn}^{-1}\vec a\bigr)^{-1}\vec a^H\mathbf R_{nn}^{-1}\\
&= \mathbf R_{nn}^{-1} - \frac{\phi_s\mathbf R_{nn}^{-1}\vec a\vec a^H\mathbf R_{nn}^{-1}}{1 + \phi_s\beta},\\
\mathbf R_{xx}^{-1}\vec a
&= \left(1 - \frac{\phi_s\beta}{1+\phi_s\beta}\right)\mathbf R_{nn}^{-1}\vec a
= \frac{\mathbf R_{nn}^{-1}\vec a}{1 + \phi_s\beta}.
\end{aligned}$$

将末式两边同乘 $\phi_s$，并在分子分母同乘 $\beta$ 凑出 $\vec w_{\mathrm{MVDR}} = \mathbf R_{nn}^{-1}\vec a / \beta$：

$$\vec w_{\mathrm{W}} = \mathbf R_{xx}^{-1}(\phi_s\vec a) = \frac{\phi_s\beta}{1 + \phi_s\beta}\cdot\frac{\mathbf R_{nn}^{-1}\vec a}{\beta} = \left(\frac{\mathrm{SINR}_{\mathrm{MVDR}}}{1 + \mathrm{SINR}_{\mathrm{MVDR}}}\right)\vec w_{\mathrm{MVDR}},$$

由此证得核心分解定理：多通道维纳滤波严格等价于**无失真 MVDR 空间波束串联单通道实标量维纳后置滤波**（[第 5 章 §5.5.1](05_beamforming.md#sec-5-5-1)）：

$$\begin{aligned}
\vec w_{\mathrm{W}} &= \mathbf R_{xx}^{-1}\vec r_{xs},\\
\mathbb{E}\!\bigl[(s - \vec w_{\mathrm{W}}^H\vec x)\vec x^H\bigr] &= \vec 0^\top,\\
\mathrm{MMSE} &= \phi_s - \vec r_{xs}^H\mathbf R_{xx}^{-1}\vec r_{xs},\\
\vec w_{\mathrm{W}} &= \left(\frac{\mathrm{SINR}_{\mathrm{MVDR}}}{1 + \mathrm{SINR}_{\mathrm{MVDR}}}\right)\vec w_{\mathrm{MVDR}},\\
\mathrm{SINR}_{\mathrm{MVDR}} &= \phi_s\vec a^H\mathbf R_{nn}^{-1}\vec a.
\end{aligned}\tag{0-42}$$

**三、卡尔曼（Kalman）滤波器与 Joseph 稳定化协方差更新**（[第 6 章 §6.6.5](06_aec.md#sec-6-6-5) 与[第 9 章 §9.2](09_source-tracking.md#sec-9-2)）

**前置复习：一维标量卡尔曼“精度相加”热身**。在进入矩阵递推前，先看如何融合同一个静态位置的两个独立含噪标量估计：上一时刻预测 $\hat s^-$（误差方差 $P^-$）与新传感器读数 $z$（观测方差 $R$）。方差的倒数（$1/P^-$ 与 $1/R$）代表各自的**信息精度**，**按方差反比（按精度正比）**对两者做加权平均可得：

$$\begin{aligned}
K &= \frac{1/R}{1/P^- + 1/R} = \frac{P^-}{P^- + R},\\
\hat s^+ &= (1 - K)\hat s^- + K z = \hat s^- + K(z - \hat s^-).
\end{aligned}$$

由式(0-3)不相关误差方差叠加，直接算出融合后的后验方差与精度相加律：

$$P^+ = (1 - K)^2 P^- + K^2 R = \frac{R^2 P^- + (P^-)^2 R}{(P^- + R)^2} = \frac{P^- R}{P^- + R} \;\Longrightarrow\; \frac{1}{P^+} = \frac{1}{P^-} + \frac{1}{R}.$$

检验两端极限：若传感器极准（$R \to 0$），增益 $K \to 1$（完全信任新观测）；若传感器噪声极大（$R \to \infty$），增益 $K \to 0$（忽略观测、坚持原预测），且融合后总精度恒高于任一单独来源。矩阵卡尔曼正是这一精度相加规律的高维推广。

设线性高斯状态空间模型为状态转移 $\vec s_t = \mathbf F\vec s_{t-1} + \vec w_t$（过程噪声 $\vec w_t \sim \mathcal N(\vec 0, \mathbf Q)$）与观测方程 $\vec z_t = \mathbf H\vec s_t + \vec v_t$（观测噪声 $\vec v_t \sim \mathcal N(\vec 0, \mathbf R)$），过程噪声、观测噪声与历史误差彼此独立。分四个步骤完整推出全部递推方程：

1. **时间预测与先验误差**：由上一时刻后验预测当前状态 $\hat{\vec s}_{t|t-1} = \mathbf F\hat{\vec s}_{t-1|t-1}$，则先验误差为 $\tilde{\vec s}_{t|t-1} = \vec s_t - \hat{\vec s}_{t|t-1} = \mathbf F\tilde{\vec s}_{t-1|t-1} + \vec w_t$。因 $\vec w_t$ 与历史误差独立，外积取期望时交叉项为零，得先验协方差 $\mathbf P_{t|t-1} = \mathbf F\mathbf P_{t-1|t-1}\mathbf F^\top + \mathbf Q$。
2. **新息与任意增益下的线性更新误差**：定义观测新息 $\vec\nu_t = \vec z_t - \mathbf H\hat{\vec s}_{t|t-1} = \mathbf H\tilde{\vec s}_{t|t-1} + \vec v_t$，其协方差为 $\mathbf S_t = \mathbb{E}[\vec\nu_t\vec\nu_t^\top] = \mathbf H\mathbf P_{t|t-1}\mathbf H^\top + \mathbf R$。对**任意**增益矩阵 $\mathbf K$，线性修正 $\hat{\vec s}_{t|t} = \hat{\vec s}_{t|t-1} + \mathbf K\vec\nu_t$ 对应的后验误差为：
   $$\begin{aligned}
   \tilde{\vec s}_{t|t} &= \vec s_t - \hat{\vec s}_{t|t}\\
   &= \tilde{\vec s}_{t|t-1} - \mathbf K(\mathbf H\tilde{\vec s}_{t|t-1} + \vec v_t)\\
   &= (\mathbf I - \mathbf K\mathbf H)\tilde{\vec s}_{t|t-1} - \mathbf K\vec v_t.
   \end{aligned}$$
3. **Joseph 稳定化协方差公式与逐项展开**：对上式外积取期望 $\mathbf P_{t|t}(\mathbf K) = \mathbb{E}[\tilde{\vec s}_{t|t}\tilde{\vec s}_{t|t}^\top]$，利用 $\tilde{\vec s}_{t|t-1}$ 与 $\vec v_t$ 独立消去交叉项，得到恒为两项半正定合同之和的 **Joseph 形式**，再乘开并归并 $\mathbf S_t = \mathbf H\mathbf P_{t|t-1}\mathbf H^\top + \mathbf R$：

   $$\begin{aligned}
   \mathbf P_{t|t}(\mathbf K)
   &= (\mathbf I - \mathbf K\mathbf H)\mathbf P_{t|t-1}(\mathbf I - \mathbf K\mathbf H)^\top + \mathbf K\mathbf R\mathbf K^\top\\
   &= \mathbf P_{t|t-1} - \mathbf K\mathbf H\mathbf P_{t|t-1}\\
   &\quad - \mathbf P_{t|t-1}\mathbf H^\top\mathbf K^\top + \mathbf K\mathbf S_t\mathbf K^\top.
   \end{aligned}$$

4. **纯配方法得出最优卡尔曼增益（零矩阵微积分）**：设新息协方差 $\mathbf S_t \succ \mathbf 0$，无需引入任何高阶矩阵求导，只需仿照初中二次函数配方法，令候选增益 $\mathbf K_t \triangleq \mathbf P_{t|t-1}\mathbf H^\top\mathbf S_t^{-1}$。由对称性知 $\mathbf K_t\mathbf S_t = \mathbf P_{t|t-1}\mathbf H^\top$ 且 $\mathbf S_t\mathbf K_t^\top = \mathbf H\mathbf P_{t|t-1}$，在第 3 步展开式中同时减去并加上同一项 $\mathbf K_t\mathbf S_t\mathbf K_t^\top$，直接配成完全矩阵平方：

   $$\begin{aligned}
   \mathbf P_{t|t}(\mathbf K)
   &= \mathbf P_{t|t-1} - \mathbf K\mathbf S_t\mathbf K_t^\top
   - \mathbf K_t\mathbf S_t\mathbf K^\top + \mathbf K\mathbf S_t\mathbf K^\top\\
   &= \mathbf P_{t|t-1} - \mathbf K_t\mathbf S_t\mathbf K_t^\top\\
   &\quad + \bigl(\mathbf K\mathbf S_t\mathbf K^\top - \mathbf K\mathbf S_t\mathbf K_t^\top
   - \mathbf K_t\mathbf S_t\mathbf K^\top + \mathbf K_t\mathbf S_t\mathbf K_t^\top\bigr)\\
   &= \bigl(\mathbf P_{t|t-1} - \mathbf K_t\mathbf S_t\mathbf K_t^\top\bigr)\\
   &\quad + (\mathbf K - \mathbf K_t)\mathbf S_t(\mathbf K - \mathbf K_t)^\top.
   \end{aligned}$$

   由于 $\mathbf S_t \succ \mathbf 0$，最后一项 $(\mathbf K - \mathbf K_t)\mathbf S_t(\mathbf K - \mathbf K_t)^\top \succeq \mathbf 0$ 恒为半正定矩阵（所有对角方差分量与矩阵迹均非负），当且仅当 $\mathbf K = \mathbf K_t$ 时归零。因此 $\mathbf K_t = \mathbf P_{t|t-1}\mathbf H^\top\mathbf S_t^{-1}$ 同时把总均方误差与每个状态分量的后验方差压到最小。

汇总完整卡尔曼递推组如下：

$$\begin{aligned}
\hat{\vec s}_{t|t-1} &= \mathbf F\hat{\vec s}_{t-1|t-1},\\
\mathbf P_{t|t-1} &= \mathbf F\mathbf P_{t-1|t-1}\mathbf F^\top + \mathbf Q,\\
\vec\nu_t &= \vec z_t - \mathbf H\hat{\vec s}_{t|t-1},\qquad
\mathbf S_t = \mathbf H\mathbf P_{t|t-1}\mathbf H^\top + \mathbf R,\\
\mathbf K_t &= \mathbf P_{t|t-1}\mathbf H^\top\mathbf S_t^{-1},\\
\hat{\vec s}_{t|t} &= \hat{\vec s}_{t|t-1} + \mathbf K_t\vec\nu_t,\\
\mathbf P_{t|t} &= (\mathbf I - \mathbf K_t\mathbf H)\mathbf P_{t|t-1}(\mathbf I - \mathbf K_t\mathbf H)^\top\\
&\quad + \mathbf K_t\mathbf R\mathbf K_t^\top.
\end{aligned}\tag{0-43}$$

为什么工程代码应优先采用 Joseph 形式，而非教科书常见的简写式 $(\mathbf I - \mathbf K_t\mathbf H)\mathbf P_{t|t-1}$？把最优关系 $\mathbf K_t\mathbf S_t = \mathbf P_{t|t-1}\mathbf H^\top$ 代入 Joseph 展开式，后两项 $-\mathbf P_{t|t-1}\mathbf H^\top\mathbf K_t^\top + \mathbf K_t\mathbf S_t\mathbf K_t^\top$ 恰好抵消才化为简写式；一旦定点量化或近似使实际增益偏离为 $\tilde{\mathbf K}_t$，简写式不再等于真实后验协方差，甚至会丢失对称性或出现负特征值。

Joseph 形式写成两项半正定合同之和，能可靠守住对称半正定性（Bucy & Joseph 1968；见 `E00-14`）。对[第 6 章 §6.6.5](06_aec.md#sec-6-6-5) 的复值频域卡尔曼滤波（FDKF），只需把式(0-43)中的全部实转置 $^\top$ 替换为共轭转置 $^H$，所有性质均保持不变。

![图87 Wirtinger 投影梯度下降、复高斯圆对称与实频点非圆性、卡尔曼 Joseph 协方差递推](../figures/fig87_wirtinger_probability_bayesian.png)

图 87 可视化 `E00-11`、`E00-13` 与 `E00-14` 的独立算例，与 §0.4～§0.5 的优化及统计推导逐一对应：

- **子图 (a) Frost 投影 Wirtinger 梯度下降轨迹**：按式(0-34)从等权延迟求和初值出发，不同步长均单调趋近 `E00-11` MVDR 闭式下界 $7/19 \approx 0.368$（低于紫色点划线 LCMV 硬零陷功率 $3/8 = 0.375$）。本例 $\lambda_{\max} = 19/3$，收敛界为 $6/19 \approx 0.3158$，单步最优步长为 $3/19 \approx 0.1579$，故 $\mu = 0.16$ 首步便逼近最优点，较小步长则平滑下降。
- **子图 (b) 圆对称与非圆对称复高斯分布（含 $2\sigma$ 等值线）**：蓝色圆点与实线圆为 Proper 样本（$\lvert C_{zz}\rvert = 0$），红色三角与虚线椭圆为非圆对称样本（$\lvert C_{zz}\rvert \approx 0.721$）；闭合等值线对应马氏半径 $d = 2$（$d^2 = 4$，二维理论覆盖率 $1 - e^{-2} \approx 86.5\%$）。
- **子图 (c) 实白噪声 $8$ 点酉 DFT 的端点非圆对称性**：全部 $8$ 个频点方差（蓝色柱）恒为 $1.0$，但直流 $k = 0$ 与奈奎斯特 $k = 4$ 处的伪协方差模（橙色柱）等于 $1.0$，直观展现端点频点的实高斯退化。
- **子图 (d) 卡尔曼预测—新息—Joseph 协方差递推**：尽管单帧观测方差高达 $R = 3.0$（蓝色点线）、先验预测方差爬升至约 $6.0$（橙色虚线），Joseph 更新首步便将位置方差由 $(\mathbf P_{1|0})_{11} = 5.000$ 降至后验 $(\mathbf P_{1|1})_{11} = 1.875$（绿色实线），随后稳于约 $2.0$。

非线性状态追踪（EKF / UKF / 粒子滤波 / PHD）、离散马尔可夫链、二分图匈牙利最优指派及马氏 $\chi^2$ 门控与统计置信区间，集中收录于 [附录 C §18.5.2](18_appendix-advanced-math.md#sec-18-5-2)–[§18.5.4](18_appendix-advanced-math.md#sec-18-5-4)。

<a name="sec-0-5-4"></a>

#### 0.5.4 三维弥散场空间相干与 sinc 推导

分析混响房间的背景噪声时（[第 5 章 §5.1](05_beamforming.md#sec-5-1) 与[第 14 章 §14.8](14_spatial-wearable-arrays.md#sec-14-8)），三维各向同性弥散声场把环境声建模为：从单位球面 $S^2$ 所有立体角 $\Omega = (\vartheta, \alpha)$ 独立、等功率均匀入射的平面波叠加。为什么间距 $d = \|\vec r_i - \vec r_j\|_2$ 的两支全向麦克风在波数 $\kappa = 2\pi f/c$ 处的空间相干系数恰好是一个 $\operatorname{sinc}$ 函数？

先直观理解球面积分微元 $\mathrm{d}\Omega = \sin\vartheta\,\mathrm{d}\vartheta\,\mathrm{d}\alpha$：在余纬角 $\vartheta$ 处，水平纬圈的半径是 $\sin\vartheta$，沿方位角走一小步的弧长是 $\sin\vartheta\,\mathrm{d}\alpha$，乘以沿经线走一小步的弧长 $\mathrm{d}\vartheta$ 就得到球面小方片的面积，总立体角为 $\int_0^{2\pi}\mathrm{d}\alpha\int_0^\pi\sin\vartheta\,\mathrm{d}\vartheta = 4\pi$。

由于三维弥散场从球面各方向等功率均匀入射、没有特定偏好轴，我们可以直接把球坐标系的北极 $+z$ 轴选在两支麦克风的连线方向上，此时来自余纬角 $\vartheta$ 的单束平面波在两麦间引入的相对相位因子为 $e^{\mathrm{j}\kappa d\cos\vartheta}$。

因为不同方向 $\Omega \neq \Omega'$ 的平面波彼此统计独立，计算两麦互相关 $\mathbb{E}[x_1 x_2^*]$ 时，跨方向交叉项期望全部归零，只留下同方向各束平面波的相位因子按等功率密度 $1/(4\pi)$ 叠加积分；再除以单麦总功率，空间相干系数就化为 $e^{\mathrm{j}\kappa d\cos\vartheta}$ 在单位球面上的均匀平均值。作变量代换 $x = \cos\vartheta$，微元为 $\mathrm{d}x = -\sin\vartheta\,\mathrm{d}\vartheta$，积分上下限 $\vartheta = 0 \to \pi$ 变为 $x = +1 \to -1$，交换上下限后正好消去负号：

$$\begin{aligned}
\gamma_{\mathrm{3D}}(f)
&= \frac{1}{4\pi}\int_0^{2\pi}\mathrm{d}\alpha\int_0^\pi e^{\mathrm{j}\kappa d\cos\vartheta}\sin\vartheta\,\mathrm{d}\vartheta\\
&= \frac{1}{2}\int_{-1}^{1} e^{\mathrm{j}\kappa d x}\,\mathrm{d}x
= \frac{1}{2}\left[\frac{e^{\mathrm{j}\kappa d x}}{\mathrm{j}\kappa d}\right]_{-1}^{1}\\
&= \frac{e^{\mathrm{j}\kappa d} - e^{-\mathrm{j}\kappa d}}{2\mathrm{j}\kappa d}
= \frac{\sin(\kappa d)}{\kappa d}\\
&= \operatorname{sinc}\!\left(\frac{2fd}{c}\right)\qquad
\left(\operatorname{sinc}(u) \triangleq \frac{\sin(\pi u)}{\pi u}\right).
\end{aligned}\tag{0-44}$$

核对末行换元关系：代入 $\kappa = 2\pi f/c$ 得 $\kappa d = \frac{2\pi f d}{c} = \pi\left(\frac{2fd}{c}\right)$，故 $\frac{\sin(\kappa d)}{\kappa d} = \frac{\sin(\pi u)}{\pi u} = \operatorname{sinc}(u)$（其中 $u = 2fd/c$）。编写 Python 代码时有一处常见失误：NumPy 的 `np.sinc(u)` 采用的正是带 $\pi$ 的归一化定义 $\frac{\sin(\pi u)}{\pi u}$，调用时直接传入 `np.sinc(2 * f * d / c)` 即可，注意不要多乘一次 $\pi$ 写成 `np.sinc(kappa * d)`，否则首个零点会被错算到真实频率的 $1/\pi$ 处。

检查边界与物理含义：当 $d \to 0$ 或 $f \to 0$ 时 $\gamma_{\mathrm{3D}} \to 1$（低频长波在两支邻近麦克风上几乎同相，噪声高度相关）；首个空间零相干点恰好落在半波长 $d = \lambda/2$（$\kappa d = \pi$）处。

**$d = 4\ \mathrm{cm}$ 麦距三频手算例**（$c = 343\ \mathrm{m/s}$，无量纲参数 $u = 2fd/c$）：

- **低频 $f = 500\ \mathrm{Hz}$**：$u = \frac{2\times 500\times 0.04}{343} \approx 0.1166$，$\gamma_{\mathrm{3D}} = \frac{\sin(0.1166\pi)}{0.1166\pi} \approx +0.978$——两麦收到的低频弥散嗡嗡声高度一致，常规延迟求和几乎压不下去；
- **中频 $f = 2000\ \mathrm{Hz}$**：$u \approx 0.4665$，$\gamma_{\mathrm{3D}} \approx +0.678$——相关性明显回落，多麦空间滤波开始显效；
- **半波长临界频点 $f = 4287.5\ \mathrm{Hz}$**：$u = 1.000$，$\gamma_{\mathrm{3D}} = \frac{\sin\pi}{\pi} = 0$——两麦弥散噪声首次完全不相关，高于此频进入负相干衰减振荡区。

![图133 三维弥散场 sinc 与二维圆柱场 J0 空间相干](../figures/fig133_diffuse_coherence_sinc_j0.png)

读图 133 时，可沿横轴无量纲尺度 $2fd/c = 2d/\lambda$（同步对照 $d = 4\ \mathrm{cm}$ 频率刻度）对比两条经典弥散场曲线：

- **三维球面各向同性场 $\operatorname{sinc}(2fd/c)$（实线）**：低频贴近 $+1$，在 $2d/\lambda = 1$（即半波长 $d = \lambda/2$）处首次精准过零，随后幅值按 $1/(\kappa d)$ 包络振荡衰减。
- **二维水平圆柱场 $J_0(\kappa d)$（虚线，贝塞尔推导见 [附录 C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)）**：因为能量集中在水平面内而非分散到上下立体角，其首个零点来得更早（$\kappa d \approx 2.405$，即 $d \approx 0.383\lambda$），且高频振荡旁瓣衰减更慢。

> **关卡 2C 驿站打卡**：恭喜通关全部 5 站核心数学驿站！你现在已经拿齐通读 [第 7～10 章](07_wpe-dereverberation.md)（WPE 去混响、语音分离、声源追踪与工程实践）与 [第 11 章选型验收](11_selection-guide.md) 的全部数学底座。后续学习 [第 12～15 章扩展专题](12_acoustic-imaging.md) 或带 `[★★★ 专题深化]` 标识的小节时，再按需查阅 [附录 C：进阶数学工具箱](18_appendix-advanced-math.md)。

---

<a name="sec-0-6"></a>

### 0.6 全书数学检索表与基础练习

<a name="sec-0-6-1"></a>

#### 0.6.1 第 1～15 章与附录 A、B 数学依赖速查表

已经熟悉部分线性代数或统计基础的读者，在阅读后续第 1～15 章及附录 A、B 遇到具体推导时，可按下表直接定位到本章（§0.1–§0.5）或[附录 C](18_appendix-advanced-math.md)（§18.1–§18.6）对应小节与公式编号：

| 章节 | 核心声学与信号处理算法 | 依赖的本章数学预备节与核心公式 | 常见数学误区与数值陷阱 |
|---|---|---|---|
| [第 1 章](01_problem-definition.md)（[双耳定位线索](01_problem-definition.md#sec-1-2)） | 多麦同相叠加降噪、信噪比增益与双耳定位线索 | **关卡 1A**：§0.1.1 基础几何；§0.1.2 式(0-2)～式(0-3) 分贝、初等期望与不相关方差叠加（相关噪声着色见 §0.2.5） | 混用幅值 $20\log_{10}$ 与不相关噪声功率 $10\log_{10}$；未去直流偏置直接把 $P_u$ 算作底噪方差 |
| [第 2 章 §2.2](02_basics-signal-model.md#sec-2-2)、[§2.5](02_basics-signal-model.md#sec-2-5)、[§2.6](02_basics-signal-model.md#sec-2-6) | 近远场分界、平面波 Dirichlet 核、STFT 与扩散着色 | **关卡 1B**：§0.2.1 式(0-7) 菲涅耳展开；§0.2.2 式(0-9)～式(0-10)；§0.2.4 式(0-15) COLA；§0.2.5 式(0-19) 噪声着色；进阶 [§18.2.3](18_appendix-advanced-math.md#sec-18-2-3) 式(18-4) | 把迟到信号在正频处的相移写反为正号；分析与合成双乘完整汉宁窗在 $50\%$ 重叠产生波纹 |
| [第 3 章 §3.2](03_array-geometry.md#sec-3-2)、[§3.3](03_array-geometry.md#sec-3-3) | 阵列孔径分辨率、空间混叠、基线校准与稀疏协同阵 | **核心（关卡 1B）**：§0.1.1、§0.2.1 与 §0.2.2 式(0-9) 栅瓣。**进阶 §3.3.2**：§0.3.3 SVD；§0.3.5 Vandermonde；[§18.3.3](18_appendix-advanced-math.md#sec-18-3-3) 式(18-7) 协同阵 | 将二维/三维角度零点混代；把 $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$ 中的 $\mathbf B^\top$ 误写为 $\mathbf B^H$ |
| [第 4 章 §4.2](04_doa-estimation.md#sec-4-2)、[§4.4](04_doa-estimation.md#sec-4-4)、[§4.6](04_doa-estimation.md#sec-4-6)、[§4.7](04_doa-estimation.md#sec-4-7)、[§4.8](04_doa-estimation.md#sec-4-8) | GCC-PHAT、SRP-PHAT、Chan/LM 定位、Capon、MUSIC/Root-MUSIC/ESPRIT、稀疏 DOA 与 MDL | **关卡 2A**（及 §0.4.3/§0.5.2）：§0.2.3 式(0-14)；§0.3.1 式(0-20)；§0.4.2 Capon；§0.4.3 式(0-35) LM；§0.5.2 式(0-40) CRLB/MDL；进阶 [§18.2](18_appendix-advanced-math.md#sec-18-2)、[§18.3.1](18_appendix-advanced-math.md#sec-18-3-1) TLS/微扰、[§18.4.3](18_appendix-advanced-math.md#sec-18-4-3) $\ell_1$、[§18.6.1](18_appendix-advanced-math.md#sec-18-6-1) $J_n$ | 相干强反射破坏源协方差满秩使 MUSIC 漏峰；快拍数 $L < M$ 时样本子空间退化 |
| [第 5 章 §5.4](05_beamforming.md#sec-5-4)、[§5.8](05_beamforming.md#sec-5-8) | DSB、超指向加载、MVDR、LCMV、Frost/GSC、MWF 与球谐波束 | **关卡 2B**：§0.2.5 式(0-18)；§0.3.6 式(0-28) GEV；§0.4.2 式(0-33) LCMV 与式(0-34) Frost；§0.5.4 式(0-44)；进阶 [§18.4.2](18_appendix-advanced-math.md#sec-18-4-2)–[§18.4.3](18_appendix-advanced-math.md#sec-18-4-3) SOCP/SDP、[§18.6.2](18_appendix-advanced-math.md#sec-18-6-2)–[§18.6.3](18_appendix-advanced-math.md#sec-18-6-3) 式(18-20)–(18-21) | LCMV 复相位约束右端漏取共轭；超小孔径低频求逆无加载导致白噪声增益急剧恶化 |
| [第 6 章 §6.1](06_aec.md#sec-6-1)、[§6.2](06_aec.md#sec-6-2)、[§6.6](06_aec.md#sec-6-6) | LMS/NLMS、FDAF、仿射投影、RLS 与卡尔曼回声消除 | **关卡 2B**：§0.2.3 式(0-13) 补零卷积；§0.3.4 式(0-23) Woodbury；§0.3.5 循环阵；§0.4.1 式(0-30)；§0.5.3 式(0-43)；进阶 [§18.2.4](18_appendix-advanced-math.md#sec-18-2-4) 多相/Noble | 频域块滤波未清零环绕梯度导致循环混叠；双讲段未冻结更新使近端人声污染回声滤波器 |
| [第 7 章 §7.1](07_wpe-dereverberation.md#sec-7-1)、[§7.2](07_wpe-dereverberation.md#sec-7-2)、[§7.3](07_wpe-dereverberation.md#sec-7-3)、[§7.4](07_wpe-dereverberation.md#sec-7-4)、[§7.6](07_wpe-dereverberation.md#sec-7-6) | 离线/在线多通道 WPE 去混响与多通道 MINT 逆滤波 | **关卡 2C**：§0.3.4 Woodbury；§0.5.1 式(0-38)；§0.5.3 式(0-41)；进阶 [§18.2.2](18_appendix-advanced-math.md#sec-18-2-2) 式(18-3) Bézout 互素、[§18.3.3](18_appendix-advanced-math.md#sec-18-3-3) Kronecker、[§18.4.4](18_appendix-advanced-math.md#sec-18-4-4) 式(18-11) MM | 静音帧功率 $\lambda_{nf}\to 0$ 未设下限保护引发除零爆炸；忽略 DC/Nyquist 实频点系数差异 |
| [第 8 章 §8.3](08_speech-separation.md#sec-8-3)、[§8.6](08_speech-separation.md#sec-8-6) | AuxIVA、ILRMA、cACGMM/GSS 空间混合模型、PIT 与 SI-SDR | §0.3.1 式(0-20) SI-SDR；进阶 [§18.4.1](18_appendix-advanced-math.md#sec-18-4-1) 式(18-8) 矩阵对数行列式、[§18.4.4](18_appendix-advanced-math.md#sec-18-4-4) 式(18-11) MM、[§18.5.1](18_appendix-advanced-math.md#sec-18-5-1)–[§18.5.3](18_appendix-advanced-math.md#sec-18-5-3) 式(18-12)/cACG/式(18-15) | 分离通道频点间排列不一致造成频谱拼错；跨块拼接贪心匹配在静音段引发说话人跳变 |
| [第 9 章 §9.2](09_source-tracking.md#sec-9-2)、[§9.3](09_source-tracking.md#sec-9-3) | 卡尔曼/EKF/UKF/IMM、粒子滤波、vMF、PHD 与多目标 GNN 关联 | §0.5.3 式(0-43) Joseph；进阶 [§18.1.2](18_appendix-advanced-math.md#sec-18-1-2)–[§18.1.3](18_appendix-advanced-math.md#sec-18-1-3) 式(18-2) $\mathrm{SO}(3)$/SLERP、[§18.5.2](18_appendix-advanced-math.md#sec-18-5-2)–[§18.5.4](18_appendix-advanced-math.md#sec-18-5-4) 式(18-13)～式(18-16) | 用非对称简写 $(\mathbf I - \tilde{\mathbf K}\mathbf H)\mathbf P$ 在量化误差下丧失正定性；圆周角跨越 $\pm 180^\circ$ 未折叠最短角差 |
| [第 10 章 §10.2](10_engineering-practice.md#sec-10-2)、[§10.4](10_engineering-practice.md#sec-10-4) | 采样率偏差（SRO）、定点量化动态范围与实时因子（RTF）预算 | §0.1.2 式(0-2)、式(0-4) 分贝与 SQNR；§0.2.4 帧移缓冲；§0.3.3 条件数与数值精度；进阶 [§18.2.3](18_appendix-advanced-math.md#sec-18-2-3)–[§18.2.4](18_appendix-advanced-math.md#sec-18-2-4) 分数时延与多相/Noble | 误拿窗长 $N/f_s$ 代替帧移 $H/f_s$ 作实时因子分母；多块评测混淆先取 $\mathrm{dB}$ 平均与先汇总功率 |
| [第 11 章 §11.3](11_selection-guide.md#sec-11-3)、[§11.5](11_selection-guide.md#sec-11-5) | 几何与算法联合选型、Pareto 前沿与统计置信验收判据 | §0.2.1 近场距离 $r_{\mathrm{F}} = 2D^2/\lambda$；§0.2.2 式(0-9) 角分辨尺度 $\lambda/D$；§0.3.3 Tikhonov 加载折中；进阶 [§18.4.2](18_appendix-advanced-math.md#sec-18-4-2) Pareto、[§18.5.4](18_appendix-advanced-math.md#sec-18-5-4) 式(18-16) Wilson 与 Bonferroni | 场景权重变化产生的总体均值波动误判为算法升级；对零失误小样本错用 Wald 区间得出零风险上界 |
| [第 12 章 §12.5](12_acoustic-imaging.md#sec-12-5)、[§12.7](12_acoustic-imaging.md#sec-12-7) | 波束脏图、点扩散函数（PSF）、DAMAS、NNLS 与 CSM 拟合 | [§18.3.3](18_appendix-advanced-math.md#sec-18-3-3) 式(18-6)～式(18-7) 向量化；[§18.4.2](18_appendix-advanced-math.md#sec-18-4-2)–[§18.4.3](18_appendix-advanced-math.md#sec-18-4-3) 式(18-9) NNLS/DAMAS 与 SDP Schur 补 LMI（无网格 ANM） | 把无约束最小二乘负解直接截断置零冒充 NNLS 最优解；未校准灵敏度直接标称 $\mathrm{dB\ SPL}$ |
| [第 13 章 §13.3](13_distributed-enhancement.md#sec-13-3)、[§13.12](13_distributed-enhancement.md#sec-13-12) | 集中式与分布式多通道维纳滤波（DANSE）及 GEV 压缩传输 | §0.3.1 正交投影与子空间分解（无损压缩定理推于[第 13 章 §13.6](13_distributed-enhancement.md#sec-13-6)）；§0.3.6 式(0-27)～式(0-28) 联合对角化；§0.5.3 式(0-42) 维纳滤波 | 异构节点异步采样率偏移破坏跨节点互协方差相干性；广播信号维数小于目标子空间秩导致有损 |
| [第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)、[§14.6](14_spatial-wearable-arrays.md#sec-14-6) | FOA/HOA、ACN/SN3D/N3D、DirAC、双耳匹配 BSM-MagLS 与头部追踪 | §0.2.5 式(0-18)；进阶 [§18.1](18_appendix-advanced-math.md#sec-18-1) 式(18-1)–(18-2) SOFA/头部逆旋转/SLERP、[§18.4.3](18_appendix-advanced-math.md#sec-18-4-3) 式(18-10) MagLS、[§18.6.2](18_appendix-advanced-math.md#sec-18-6-2)–[§18.6.3](18_appendix-advanced-math.md#sec-18-6-3) 式(18-20)～式(18-21) | 头部追踪漏写旋转转置 $\mathbf R^\top$；开球阵在 $\kappa R = \pi$ 零陷处强行逆均衡放大底噪 |
| [第 15 章 §15.2](15_target-extraction-diarization.md#sec-15-2)、[§15.3](15_target-extraction-diarization.md#sec-15-3)、[§15.4](15_target-extraction-diarization.md#sec-15-4) | 条件目标提取、近场距离气泡、对数几率融合与多通道日志（DER） | §0.2.1 式(0-7) 近场曲率；§0.3.1 式(0-20) SI-SDR 零目标奇异性；§0.5.1 式(0-36) 对数几率/Sigmoid；进阶 [§18.5.3](18_appendix-advanced-math.md#sec-18-5-3) 式(18-15) | 目标沉默段套用标准 SI-SDR 引发 $\vec 0/\lVert\vec 0\rVert_2$ 除零无定义；误以为合法 $\mathrm{DER}$ 不能超过 $100\%$ |
| [附录 A §16.1](16_appendix-symbols-math.md#sec-16-1)、[§16.3](16_appendix-symbols-math.md#sec-16-3) | 全书符号总表、有符号 DFT 频轴、WLS/GLS 与对角加载尺度不变性 | §0.2.3 式(0-11) `fftfreq`；§0.3.3 式(0-21)～式(0-22) 伪逆/TSVD/岭正则；§0.5.3 式(0-41) 高斯—马尔可夫加权 | 把完整 DFT 高半区索引 $k > N/2$ 误读为高于奈奎斯特的正频率；协方差缩放后未同步缩放绝对加载量 |
| [附录 B §17.4](17_appendix-guide.md#sec-17-4)、[§17.5](17_appendix-guide.md#sec-17-5) | 学习路线、常见工程排障诊断卡、核心公式速查与房间仿真复现 | §0.1～§0.5 与[附录 C](18_appendix-advanced-math.md)全部核心守恒量与判据（条件数、能量守恒、正交残差、厄米半正定与相位斜率） | 只凭最终听感或单一总分排查故障，跳过逐级物理守恒量与子空间正交性中间断言 |

使用上表排查算法异常时，可遵循“先验守恒律 $\to$ 再查矩阵谱 $\to$ 最后查统计假设”的三步诊断顺序：频域分块与重构先核对式(0-12)帕塞瓦尔能量与式(0-15) COLA 分母；矩阵求逆与子空间分解先检查厄米半正定最小特征值与条件数 $\kappa_2$；最大似然或递推追踪则检查圆对称伪协方差、马氏门控与 Joseph 更新的对称半正定性。

<a name="sec-0-6-2"></a>

#### 0.6.2 经典数学与声学信号处理参考资料

以下原始论文与权威教材支撑本章（§0.1–§0.5）及[附录 C](18_appendix-advanced-math.md)（§18.1–§18.6）各节的定义、定理与推导体系：

- Wirtinger, W.，*Zur formalen Theorie der Funktionen von mehr komplexen Veränderlichen*，*Mathematische Annalen* 97，1927，第 357～375 页；以及 Brandwood, D. H.，*A Complex Gradient Operator and Its Application in Adaptive Array Theory*，*IEE Proceedings F* 130(1)，1983，第 11～16 页：奠定 §0.4 与 [§18.4](18_appendix-advanced-math.md#sec-18-4) 复变 Wirtinger 偏导算子及其在自适应波束形成与拉格朗日约束极值中的应用。
- Horn, R. A. 与 Johnson, C. R.，*Matrix Analysis*（第 2 版），Cambridge University Press，2012；Golub, G. H. 与 Van Loan, C. F.，*Matrix Computations*（第 4 版），Johns Hopkins University Press，2013；以及 Sidiropoulos, N. D. 与 Bro, R.，*On the Uniqueness of Multilinear Decomposition of N-Way Arrays*，*Journal of Chemometrics* 14(3)，2000，第 229～239 页：系统论述 §0.2.5、§0.3 与 [§18.1](18_appendix-advanced-math.md#sec-18-1)、[§18.3](18_appendix-advanced-math.md#sec-18-3) 的四个基本子空间、QR/SVD 扰动界、Woodbury 引理、Schur 补、结构矩阵、三维旋转 $\mathrm{SO}(3)$、瑞利商变分原理与 Kronecker/Khatri–Rao 积。
- Oppenheim, A. V. 与 Schafer, R. W.，*Discrete-Time Signal Processing*（第 3 版），Pearson，2009；Griffin, D. W. 与 Lim, J. S.，*Signal Estimation from Modified Short-Time Fourier Transform*，*IEEE TASSP* 32(2)，1984，第 236～243 页；以及 Smith, J. O.，*Spectral Audio Signal Processing*，W3K Publishing（CCRMA），2011：系统建立 §0.2 与 [§18.2](18_appendix-advanced-math.md#sec-18-2) 的采样定理、DFT/STFT 频谱泄漏、COLA/WOLA 重建、Z 变换极零点及分数时延滤波器理论。
- Schreier, P. J. 与 Scharf, L. L.，*Statistical Signal Processing of Complex-Valued Data: The Theory of Improper and Noncircular Signals*，Cambridge University Press，2010：严格建立 §0.5.1 复随机向量的协方差与伪协方差二阶刻画、恰当与圆对称复高斯分布及实频点退化性质。
- Kay, S. M.，*Fundamentals of Statistical Signal Processing: Estimation Theory*（Vol. 1），Prentice Hall，1993；Stoica, P. 与 Nehorai, A.，*MUSIC, Maximum Likelihood, and Cramér–Rao Bound*，*IEEE TASSP* 37(5)，1989，第 720～741 页（及 *Performance Study of Conditional and Unconditional Direction-of-Arrival Estimation*，*IEEE TASSP* 38(10)，1990，第 1783～1795 页）；Wax, M. 与 Kailath, T.，*Detection of Signals by Information Theoretic Criteria*，*IEEE TASSP* 33(2)，1985，第 387～392 页；Bucy, R. S. 与 Joseph, P. D.，*Filtering for Stochastic Processes with Applications to Guidance*，Interscience，1968；以及 Wilson, E. B.，*Probable Inference, the Law of Succession, and Statistical Inference*，*Journal of the American Statistical Association* 22(158)，1927，第 209～212 页：给出 §0.5.2～§0.5.3 与 [§18.5.4](18_appendix-advanced-math.md#sec-18-5-4) Slepian–Bangs FIM、CRLB、AIC/MDL、高斯—马尔可夫 WLS、维纳正交原理、Joseph 协方差递推及 Wilson 置信区间。
- Kuhn, H. W.，*The Hungarian Method for the Assignment Problem*，*Naval Research Logistics Quarterly* 2(1–2)，1955，第 83～97 页；Hunter, D. R. 与 Lange, K.，*A Tutorial on MM Algorithms*，*The American Statistician* 58(1)，2004，第 30～37 页；以及 Févotte, C. 与 Idier, J.，*Algorithms for Nonnegative Matrix Factorization with the $\beta$-Divergence*，*Neural Computation* 23(9)，2011，第 2421～2456 页：分别建立 [§18.5.3](18_appendix-advanced-math.md#sec-18-5-3) 匈牙利指派算法、[§18.4.4](18_appendix-advanced-math.md#sec-18-4-4) MM 单调收敛理论与 [§18.5.1](18_appendix-advanced-math.md#sec-18-5-1) IS-NMF 乘性更新证明。
- Williams, E. G.，*Fourier Acoustics: Sound Radiation and Nearfield Acoustical Holography*，Academic Press，1999；Rafaely, B.，*Fundamentals of Spherical Array Processing*，Springer，2015；Nachbar, C., Zotter, F., Deleflie, E. 与 Sontacchi, A.，*AmbiX — A Suggested Ambisonics Format*，*Ambisonics Symposium*，2011；以及 Zotter, F. 与 Frank, M.，*Ambisonics: A Practical 3D Audio Theory for Recording, Studio Production, Sound Reinforcement, and Virtual Reality*，Springer，2019：系统推导 §0.5.4 与 [§18.6](18_appendix-advanced-math.md#sec-18-6) 柱/球贝塞尔函数、Jacobi–Anger 展开、刚性球朗斯基恒等式、球谐函数加法定理及 AmbiX ACN/SN3D 标准。

<a name="sec-0-6-3"></a>

#### 0.6.3 十六道可运行数学基础练习导览

以下十六道练习（`E00-01`～`E00-16`）完整覆盖本章（§0.1–§0.5）与[附录 C](18_appendix-advanced-math.md)（§18.1–§18.6）的核心定理，采用独立于正文锚点手算的参数设置，并在题干中给出全部输入矩阵与测试点。建议按关卡顺序先动笔纸算，再运行纯 NumPy 命令行入口核对中间矩阵与最终数值：

```bash
.venv/bin/python codes/chapters/ch00/chapter00_exercises.py --list
.venv/bin/python codes/chapters/ch00/chapter00_exercises.py --exercise E00-11 --json
```

下表按 5 站数学驿站与难度分层汇总全部十六道题（题号保持原地顺序不变，标有 `[★★★ 专题深化]` 的 5 道纯附录 C 题目配套[附录 C](18_appendix-advanced-math.md)按需选做）：

| 题号 | 所属数学驿站 | 练习分层 | 对应章节与配图 |
|---|---|---|---|
| [E00-01](#e00-01) | 关卡 1B（含附录 C 四系桥） | 核心巩固 | §0.1.1、§0.2.1 与 [附录 C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1) |
| [E00-02](#e00-02) | 关卡 3 `[★★★ 专题深化]` | 专题深化 | [附录 C §18.1.2](18_appendix-advanced-math.md#sec-18-1-2)（第 9、14 章） |
| [E00-03](#e00-03) | 关卡 1A / 1B | 核心巩固 | §0.1.2、§0.2.2（图 84a–b、图 129） |
| [E00-04](#e00-04) | 关卡 1B | 核心巩固 | §0.2.3（图 84c） |
| [E00-05](#e00-05) | 关卡 1B | 核心巩固 | §0.2.4（图 84d、图 130） |
| [E00-06](#e00-06) | 关卡 2A | 核心推导 | §0.3.1（图 85a） |
| [E00-07](#e00-07) | 关卡 2A | 核心推导 | §0.3.3（图 85b–c） |
| [E00-08](#e00-08) | 关卡 2A（含附录 C 舒尔补） | 核心推导 | §0.3.4 与 [附录 C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2)（图 85d） |
| [E00-09](#e00-09) | 关卡 2A | 核心推导 | §0.3.2、§0.3.6（图 86a–c、图 131） |
| [E00-10](#e00-10) | 关卡 3 `[★★★ 专题深化]` | 专题深化 | [附录 C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3)（图 86d；第 3、12 章） |
| [E00-11](#e00-11) | 关卡 2B | 核心推导 | §0.4.1–§0.4.2（图 87a、图 120） |
| [E00-12](#e00-12) | 关卡 3 `[★★★ 专题深化]` | 专题深化 | [附录 C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2)、[§18.4.4](18_appendix-advanced-math.md#sec-18-4-4)（第 7、12 章） |
| [E00-13](#e00-13) | 关卡 2C | 核心推导 | §0.5.1–§0.5.2（图 87b–c） |
| [E00-14](#e00-14) | 关卡 2C | 核心推导 | §0.5.3（图 87d） |
| [E00-15](#e00-15) | 关卡 3 `[★★★ 专题深化]` | 专题深化 | [附录 C §18.5.3](18_appendix-advanced-math.md#sec-18-5-3)（第 8、9、15 章） |
| [E00-16](#e00-16) | 关卡 3 `[★★★ 专题深化]` | 专题深化 | [附录 C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)–[§18.6.3](18_appendix-advanced-math.md#sec-18-6-3)（第 5、14 章） |

<a id="e00-01"></a>

#### E00-01：球面/AES69 坐标变换、空间方向余弦与二阶菲涅耳球面波程差近似

**题目。** *初学分流提示：首遍学习关卡 1B 时，只需完成第（1）问里的本书坐标 $\vec p$、空间张角 $\gamma$ 与第（2）问全部菲涅耳计算；球谐与 AES69/SOFA 四系换算依赖[附录 C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1)，留待学习第 5、14 章时再回来补做即可。*

（1）给定本书平面阵坐标系方向 $\theta_{\mathrm{book}} = 30^\circ$、俯仰角 $\phi_{\mathrm{el}} = 45^\circ$、距离 $r = 1.5\ \mathrm{m}$，求对应的球谐逆时针方位角 $\alpha$、余纬角 $\vartheta$ 与 AES69/SOFA 球面坐标 $(\phi_{\mathrm{SOFA}}, \delta_{\mathrm{SOFA}})$。

再求本书三维笛卡尔坐标 $\vec p$ 与 AmbiX/SOFA 局部笛卡尔坐标 $\vec p_{\mathrm{AmbiX}}$，并用球面余弦定理求其与第二方向 $(\theta_2, \phi_{\mathrm{el},2}) = (-60^\circ, 0^\circ)$ 的空间张角 $\gamma$。

（2）在声速 $c = 343\ \mathrm{m/s}$、频率 $f = 3430\ \mathrm{Hz}$、线阵孔径 $D = 0.20\ \mathrm{m}$ 下，计算夫琅禾费远场边界 $r_{\mathrm{F}}$，并对比近场声源 $r = 0.50\ \mathrm{m}$、偏角 $\theta = 30^\circ$ 到右侧阵元 $x_m = +0.10\ \mathrm{m}$ 的精确程差、一阶平面波近似误差与二阶菲涅耳近似相位误差。

**参考答案。** 按 [附录 C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1) 式(18-1) 与本章式(0-5)～式(0-7)分两问复算：

- **（1）四系坐标桥与空间夹角**：由式(18-1)算得球谐角 $\alpha = 90^\circ - 30^\circ = 60.0^\circ$、余纬角 $\vartheta = 90^\circ - 45^\circ = 45.0^\circ$；AES69/SOFA 球面方位角 $\phi_{\mathrm{SOFA}} = -\theta_{\mathrm{book}} = -30.0^\circ$、俯仰角 $\delta_{\mathrm{SOFA}} = \phi_{\mathrm{el}} = +45.0^\circ$。代入 $\sin 30^\circ = \frac{1}{2}$、$\cos 30^\circ = \frac{\sqrt{3}}{2}$、$\sin 45^\circ = \cos 45^\circ = \frac{\sqrt{2}}{2}$，得本书坐标与 AmbiX/SOFA 局部坐标：

    $$\begin{aligned}
    \vec u &= \begin{bmatrix}\frac{\sqrt{2}}{2}\cdot\frac{1}{2}\\ \frac{\sqrt{2}}{2}\cdot\frac{\sqrt{3}}{2}\\ \frac{\sqrt{2}}{2}\end{bmatrix}\\
    &= \begin{bmatrix}\frac{\sqrt{2}}{4}\\ \frac{\sqrt{6}}{4}\\ \frac{\sqrt{2}}{2}\end{bmatrix}
    \approx \begin{bmatrix}0.353553\\ 0.612372\\ 0.707107\end{bmatrix},\\
    \vec p &= 1.5\vec u \approx \begin{bmatrix}0.530330\\ 0.918559\\ 1.060660\end{bmatrix}\ \mathrm{m},\\
    \vec u_{\mathrm{AmbiX}} &= \begin{bmatrix}u_y\\ -u_x\\ u_z\end{bmatrix}
    = \begin{bmatrix}\frac{\sqrt{6}}{4}\\ -\frac{\sqrt{2}}{4}\\ \frac{\sqrt{2}}{2}\end{bmatrix}\\
    &\approx \begin{bmatrix}0.612372\\ -0.353553\\ 0.707107\end{bmatrix},\\
    \vec p_{\mathrm{AmbiX}} &= 1.5\vec u_{\mathrm{AmbiX}} \approx \begin{bmatrix}0.918559\\ -0.530330\\ 1.060660\end{bmatrix}\ \mathrm{m}.
    \end{aligned}$$

    用 SOFA 球面反推核对（偏差精确为 $0.0$）：

    $$\begin{aligned}
    &\bigl[\cos 45^\circ\cos(-30^\circ),\ \cos 45^\circ\sin(-30^\circ),\ \sin 45^\circ\bigr]^\top\\
    &\quad = \left[\frac{\sqrt{6}}{4},\ -\frac{\sqrt{2}}{4},\ \frac{\sqrt{2}}{2}\right]^\top
    = \vec u_{\mathrm{AmbiX}}.
    \end{aligned}$$

    对第二方向 $(-60^\circ, 0^\circ)$，有 $\vec u_2 = [-\frac{\sqrt{3}}{2}, \frac{1}{2}, 0]^\top$ 且 $\theta_1 - \theta_2 = 90^\circ$，点积与式(0-5)球面余弦定理均给出 $\cos\gamma = 0 + \frac{\sqrt{2}}{2}\cdot 1\cdot\cos 90^\circ = 0$，即两方向严格正交（$\gamma = 90.0^\circ$）。

- **（2）近场菲涅耳程差精度对比**：波长 $\lambda = 343 / 3430 = 0.10\ \mathrm{m}$，夫琅禾费边界 $r_{\mathrm{F}} = 2(0.20)^2 / 0.10 = 0.80\ \mathrm{m} > r = 0.50\ \mathrm{m}$，处于近场区。由式(0-6)算得精确距离 $r_m = \sqrt{0.50^2 - 2(0.50)(0.10)(0.5) + 0.10^2} = \sqrt{0.21} \approx 0.458258\ \mathrm{m}$，精确程差 $\Delta r_{\mathrm{exact}} = \sqrt{0.21} - 0.50 \approx -0.041742\ \mathrm{m}$。一阶平面波近似 $\Delta r_1 = -0.10\sin 30^\circ = -0.050000\ \mathrm{m}$，误差达 $8.258\ \mathrm{mm}$（相位误差 $360^\circ\times 0.008258/0.10 \approx 29.73^\circ$）；代入 $\cos^2 30^\circ = 3/4 = 0.75$ 得式(0-7)二阶菲涅耳近似 $\Delta r_2 = -0.05 + \frac{0.01\times 0.75}{2\times 0.50} = -0.042500\ \mathrm{m}$，误差降至 $0.758\ \mathrm{mm}$（相位误差仅 $2.73^\circ$，精度提高 $10.9$ 倍）。

<a id="e00-02"></a>

#### E00-02：三维正交旋转矩阵 $\mathrm{SO}(3)$ 复合、逆变换保范性与刚体坐标映射 [★★★ 专题深化]

`[★★★ 专题深化]` 配套 [附录 C §18.1](18_appendix-advanced-math.md#sec-18-1)（支撑第 9、14 章刚体姿态变换；详见[附录 C §18.1.2](18_appendix-advanced-math.md#sec-18-1-2)）。

**题目。** 构造 [附录 C §18.1.2](18_appendix-advanced-math.md#sec-18-1-2) 式(18-2)基元旋转矩阵 $\mathbf R_z(90^\circ)$ 与 $\mathbf R_y(90^\circ)$：（1）显式计算复合矩阵 $\mathbf R_{zy} = \mathbf R_z(90^\circ)\mathbf R_y(90^\circ)$ 与 $\mathbf R_{yz} = \mathbf R_y(90^\circ)\mathbf R_z(90^\circ)$，比较两者对基向量 $\vec e_x = [1, 0, 0]^\top$ 的映射结果并求交换子 Frobenius 范数 $\|\mathbf R_{zy} - \mathbf R_{yz}\|_F$。

（2）对向量 $\vec v = [1, 2, 2]^\top$ 验证旋转保范性与转置逆还原 $\mathbf R_{zy}^\top(\mathbf R_{zy}\vec v) = \vec v$。

**参考答案。** 代入 $\cos 90^\circ = 0$、$\sin 90^\circ = 1$ 写出两基元矩阵并分别按两种顺序相乘：

$$\begin{aligned}
\mathbf R_{zy} &= \begin{bmatrix}0 & -1 & 0\\ 1 & 0 & 0\\ 0 & 0 & 1\end{bmatrix}
\begin{bmatrix}0 & 0 & 1\\ 0 & 1 & 0\\ -1 & 0 & 0\end{bmatrix}\\
&= \begin{bmatrix}0 & -1 & 0\\ 0 & 0 & 1\\ -1 & 0 & 0\end{bmatrix},\\
\mathbf R_{yz} &= \begin{bmatrix}0 & 0 & 1\\ 0 & 1 & 0\\ -1 & 0 & 0\end{bmatrix}
\begin{bmatrix}0 & -1 & 0\\ 1 & 0 & 0\\ 0 & 0 & 1\end{bmatrix}\\
&= \begin{bmatrix}0 & 0 & 1\\ 1 & 0 & 0\\ 0 & 1 & 0\end{bmatrix},\\
\mathbf R_{zy} - \mathbf R_{yz} &= \begin{bmatrix}0 & -1 & -1\\ -1 & 0 & 1\\ -1 & -1 & 0\end{bmatrix}.
\end{aligned}$$

- **（1）正交性与非交换性**：核验 $\mathbf R_{zy}^\top\mathbf R_{zy} = \mathbf I_3$（误差 $0.0$）、$\det\mathbf R_{zy} = +1.0$。作用在 $\vec e_x$ 上取首列得 $\mathbf R_{zy}\vec e_x = [0, 0, -1]^\top$，而 $\mathbf R_{yz}\vec e_x = [0, 1, 0]^\top$；差矩阵含 $6$ 个 $\pm 1$ 元素，故 $\|\mathbf R_{zy} - \mathbf R_{yz}\|_F = \sqrt{6} \approx 2.449490$。
- **（2）保范与被动逆变换**：$\|\vec v\|_2 = \sqrt{1+4+4} = 3.0$，主动旋转 $\mathbf R_{zy}\vec v = [-2, 2, -1]^\top$ 的范数仍为 $\sqrt{4+4+1} = 3.0$；左乘被动转置逆 $\mathbf R_{zy}^\top$ 精确还原 $[1, 2, 2]^\top$（浮点残差 $\approx 2.22 \times 10^{-16}$）。

<a id="e00-03"></a>

#### E00-03：复相量合成、微秒级时延相位斜率与幅值/功率分贝换算

**题目。** （1）在 $f_0 = 1000\ \mathrm{Hz}$ 下计算直达单位相量与滞后 $\tau_q = 250\ \mu\mathrm{s}$ 及 $\tau_d = 500\ \mu\mathrm{s}$ 两路相量的合成模长与相位；（2）已知纯时延通道在 $\{500, 1500, 2500\}\ \mathrm{Hz}$ 处的解缠绕相位为 $\{-\pi/8, -3\pi/8, -5\pi/8\}\ \mathrm{rad}$，检验线性关系并反推群延迟 $\tau_0$；（3）核算 $M = 4$ 元阵列同相目标增益、不相关白噪声增益与净信噪比增益，并在分母能量相等时对比两帧功率比 $\{1, 99\}$ 的逐帧分贝均值与总能量分贝值。

**参考答案。** 按式(0-8)、式(0-10)、式(0-2)与式(0-3)逐项计算：

- **（1）双径干涉相量**：$1000\ \mathrm{Hz}$ 周期为 $1000\ \mu\mathrm{s}$。当 $\tau_q = 250\ \mu\mathrm{s}$ 时，相移 $-2\pi(1000)(2.5\times 10^{-4}) = -\pi/2$，合成相量 $1 + e^{-\mathrm{j}\pi/2} = 1 - \mathrm{j}$，模长 $\sqrt{1^2+(-1)^2} = \sqrt{2} \approx 1.414214$、功率 $2.0$、相位 $\operatorname{atan2}(-1, 1) = -45.0^\circ$；当 $\tau_d = 500\ \mu\mathrm{s}$ 时相移 $-\pi$，合成 $1 + e^{-\mathrm{j}\pi} = 0$（完全相消）。
- **（2）线性相位斜率还原时延**：三点相邻频率间隔均为 $\Delta f = 1000\ \mathrm{Hz}$，相位差均为 $-\pi/4\ \mathrm{rad}$，严格共线；斜率 $\frac{\mathrm{d}\phi}{\mathrm{d}f} = -\frac{\pi}{4000}\ \mathrm{rad/Hz}$，故群延迟 $\tau_0 = -\frac{1}{2\pi}\left(-\frac{\pi}{4000}\right) = \frac{1}{8000}\ \mathrm{s} = 125.0\ \mu\mathrm{s}$。
- **（3）分贝口径与均值不等式差距**：四麦同相信号幅值放大 $4$ 倍（功率 $16$ 倍），目标增益 $20\log_{10}(4) = 10\log_{10}(16) \approx +12.0412\ \mathrm{dB}$；四路不相关白噪声方差相加放大 $4$ 倍，噪声增益 $10\log_{10}(4) \approx +6.0206\ \mathrm{dB}$；净白噪声信噪比增益 $+6.0206\ \mathrm{dB}$。对两帧功率比 $\{1, 99\}$，几何均值为 $\sqrt{1\times 99} \approx 9.9499$ 而算术均值为 $(1+99)/2 = 50$：

    $$\begin{aligned}
    \overline{L}_{\mathrm{dB}} &= 10\log_{10}\sqrt{99} \approx +9.9782\ \mathrm{dB},\\
    L_{\mathrm{pool},\mathrm{dB}} &= 10\log_{10}(50) \approx +16.9897\ \mathrm{dB},\\
    L_{\mathrm{pool},\mathrm{dB}} - \overline{L}_{\mathrm{dB}} &\approx 7.0115\ \mathrm{dB}.
    \end{aligned}$$

<a id="e00-04"></a>

#### E00-04：DFT 酉性帕塞瓦尔能量守恒、循环卷积混叠与补零线性卷积精确等价

**题目。** 给定 $x = [1, 2, -1, 0]^\top$ 与 $h = [1, 0.5, -0.5]^\top$：（1）求 $4$ 点 DFT $X[k]$ 并验证共轭对称性与式(0-12)帕塞瓦尔恒等式；（2）逐点手算 $6$ 点线性卷积真值，对比未补零 $N = 4$ 循环卷积的缠绕误差与补零 $N_{\mathrm{pad}} = 8$ FFT 卷积的最大绝对误差。

**参考答案。** 分别核对频域能量守恒与卷积边界：

- **（1）DFT 与帕塞瓦尔恒等式**：代入旋转因子 $W_4 = e^{-\mathrm{j}\pi/2} = -\mathrm{j}$ 写出 $4$ 点 DFT 矩阵乘法：

    $$\begin{aligned}
    &\begin{bmatrix}X[0]\\ X[1]\\ X[2]\\ X[3]\end{bmatrix}\\
    &\quad = \begin{bmatrix}
    1 & 1 & 1 & 1\\
    1 & -\mathrm{j} & -1 & \mathrm{j}\\
    1 & -1 & 1 & -1\\
    1 & \mathrm{j} & -1 & -\mathrm{j}
    \end{bmatrix}\\
    &\qquad \times \begin{bmatrix}1\\ 2\\ -1\\ 0\end{bmatrix}\\
    &\quad = \begin{bmatrix}2\\ 2 - \mathrm{j}2\\ -2\\ 2 + \mathrm{j}2\end{bmatrix},
    \end{aligned}$$

    满足共轭对称 $X[3] = X^*[1]$ 及实端点 $X[0], X[2] \in \mathbb{R}$。时域能量 $1^2 + 2^2 + (-1)^2 + 0^2 = 6.0$，频域能量 $\frac{1}{4}(4 + 8 + 4 + 8) = 6.0$，绝对误差 $0.0$。

- **（2）逐点线性卷积与循环混叠**：$L_{\mathrm{lin}} = 4 + 3 - 1 = 6$，按 $y_{\mathrm{lin}}[n] = \sum_{m=0}^2 h[m]x[n-m]$ 逐点展开：

    - $y[0] = 1(1) = 1.0$；$y[1] = 1(2) + 0.5(1) = 2.5$；
    - $y[2] = 1(-1) + 0.5(2) - 0.5(1) = -0.5$；$y[3] = 1(0) + 0.5(-1) - 0.5(2) = -1.5$；
    - $y[4] = 0.5(0) - 0.5(-1) = +0.5$；$y[5] = -0.5(0) = 0.0$。

    未补零 $N = 4$ 点 FFT 相乘并做逆变换时，$H_4 = [1, 1.5 - \mathrm{j}0.5, 0, 1.5 + \mathrm{j}0.5]^\top$，结果等价于将 $y_{\mathrm{lin}}[4] = +0.5$ 折回 $4 \bmod 4 = 0$，得到 $[1.5, 2.5, -0.5, -1.5]^\top$（混叠二范数误差 $0.5$）；按式(0-13)补零至 $N_{\mathrm{pad}} = 8 \ge 6$ 后，前 $6$ 点与线性卷积真值的最大绝对误差仅 $5.55 \times 10^{-17}$。

<a id="e00-05"></a>

#### E00-05：汉宁窗与开方汉宁分析—合成窗的 COLA 重叠相加完美重建检验

**题目。** 对窗长 $N = 8$ 的周期型汉宁窗 $w_{\mathrm{Hann}}[r] = \frac{1}{2}\bigl(1 - \cos\frac{2\pi r}{8}\bigr)$（$r = 0, \ldots, 7$），使用 $32$ 点双音测试序列 $x[n] = \cos\!\left(\frac{2\pi\cdot 3n}{32}\right) + 0.5\sin\!\left(\frac{2\pi\cdot 7n}{32}\right)$（$n = 0, 1, \ldots, 31$）。

对比以下四种配置的稳定内部窗分母包络与重建最大绝对误差：（1）$50\%$ 重叠汉宁分析 + 矩形合成 OLA；（2）$50\%$ 重叠双端开方汉宁 WOLA；（3）未归一的 $50\%$ 重叠双端完整汉宁窗；（4）分母归一后的 $75\%$ 重叠双端完整汉宁窗。

**参考答案。** 写出 $8$ 点周期汉宁窗抽头向量：

$$\begin{aligned}
\vec w_{\mathrm{Hann}}
&= \biggl[0,\ \frac{2-\sqrt{2}}{4},\ 0.5,\ \frac{2+\sqrt{2}}{4},\\
&\qquad 1.0,\ \frac{2+\sqrt{2}}{4},\ 0.5,\ \frac{2-\sqrt{2}}{4}\biggr]^\top\\
&\approx \bigl[0,\ 0.146447,\ 0.5,\ 0.853553,\\
&\qquad 1.0,\ 0.853553,\ 0.5,\ 0.146447\bigr]^\top.
\end{aligned}$$

- **配置（1）与（2）**：由式(0-16)第一行，在 $50\%$ 重叠（$H = 4$）下 $w_{\mathrm{Hann}}[r] + w_{\mathrm{Hann}}[r+4] \equiv 1$，故纯 OLA 与双端开方汉宁 WOLA 在稳定内部区间 $[4, 28)$ 的叠加分母恒为 $1.000000$，重建最大绝对误差分别仅 $2.22 \times 10^{-16}$ 与 $4.44 \times 10^{-16}$。
- **配置（3）反例**：双端误乘完整汉宁窗且保持 $H = 4$ 时，由式(0-16)第二行得：

    $$\begin{aligned}
    &w_{\mathrm{Hann}}^2[r] + w_{\mathrm{Hann}}^2[r + 4]\\
    &\quad = \frac{3}{4} + \frac{1}{4}\cos\frac{\pi r}{2} \in [0.50,\ 1.00],
    \end{aligned}$$

    在 $r = 0, 4$ 处为 $1.00$、在 $r = 2, 6$ 处跌至 $0.50$（波纹幅度 $0.50$，峰谷比 $6.0206\ \mathrm{dB}$），在给定 $32$ 点测试序列上造成高达 $0.6929$ 的最大绝对重建误差。

- **配置（4）高重叠恢复**：取 $75\%$ 重叠（$H = 2$），每点被 $4$ 帧覆盖：由式(0-16)第三行，四帧平方和拆为两对相差半周期的余弦波纹 $\bigl(\frac{3}{4} + \frac{1}{4}\cos\frac{\pi r}{2}\bigr) + \bigl(\frac{3}{4} - \frac{1}{4}\cos\frac{\pi r}{2}\bigr) \equiv 1.500000$（以 $r = 0$ 验算：$0^2 + 0.5^2 + 1^2 + 0.5^2 = 1.5$），除以常数 $1.5$ 后最大重建误差回落至 $4.44 \times 10^{-16}$。

<a id="e00-06"></a>

#### E00-06：复列空间正交投影算子 $\mathbf P_{\mathcal R(\mathbf A)}$、幂等厄米性与四基本子空间正交分解

**题目。** 给定满列秩复矩阵 $\mathbf A$ 与向量 $\vec b = [1, 0, \mathrm{j}]^\top$：

$$\mathbf A = \begin{bmatrix}1 & 0\\ \mathrm{j} & 1\\ 0 & -\mathrm{j}\end{bmatrix}.$$

求列空间投影矩阵 $\mathbf P_{\mathcal R(\mathbf A)}$、左零空间单位基向量 $\vec u_n \in \mathcal N(\mathbf A^H)$、正交分解 $\vec b = \vec b_\parallel + \vec b_\perp$，并核验幂等性、正交内积与勾股范数等式。

**参考答案。** 写出 $\mathbf A^H$ 并依次计算 Gram 矩阵、其逆阵（$\det = 4 - 1 = 3$）及左乘因子：

$$\begin{aligned}
\mathbf A^H &= \begin{bmatrix}1 & -\mathrm{j} & 0\\ 0 & 1 & \mathrm{j}\end{bmatrix},\qquad
\mathbf A^H\mathbf A = \begin{bmatrix}2 & -\mathrm{j}\\ \mathrm{j} & 2\end{bmatrix},\\
(\mathbf A^H\mathbf A)^{-1} &= \frac{1}{3}\begin{bmatrix}2 & \mathrm{j}\\ -\mathrm{j} & 2\end{bmatrix},\\
\mathbf A(\mathbf A^H\mathbf A)^{-1} &= \frac{1}{3}\begin{bmatrix}2 & \mathrm{j}\\ \mathrm{j} & 1\\ -1 & -\mathrm{j}2\end{bmatrix}.
\end{aligned}$$

再右乘 $\mathbf A^H$ 得式(0-20)一对正交补投影矩阵：

$$\begin{aligned}
\mathbf P_{\mathcal R(\mathbf A)} &= \frac{1}{3}\begin{bmatrix}2 & -\mathrm{j} & -1\\ \mathrm{j} & 2 & \mathrm{j}\\ -1 & -\mathrm{j} & 2\end{bmatrix},\\
\mathbf P_{\mathcal R(\mathbf A)}^\perp &= \mathbf I_3 - \mathbf P_{\mathcal R(\mathbf A)}\\
&= \frac{1}{3}\begin{bmatrix}1 & \mathrm{j} & 1\\ -\mathrm{j} & 1 & -\mathrm{j}\\ 1 & \mathrm{j} & 1\end{bmatrix} = \vec u_n\vec u_n^H.
\end{aligned}$$

求左零空间基向量 $\mathbf A^H\vec u = \vec 0$：展开两行方程 $u_1 - \mathrm{j}u_2 = 0$ 与 $u_2 + \mathrm{j}u_3 = 0$，取自由元 $u_3 = 1$ 得 $u_2 = -\mathrm{j}$、$u_1 = \mathrm{j}(-\mathrm{j}) = 1$，归一化得 $\vec u_n = \frac{1}{\sqrt{3}}[1, -\mathrm{j}, 1]^\top$。

再由 $\mathbf A^H\vec b = [1, -1]^\top$ 得 $\hat{\vec z} = \frac{1}{3}[2-\mathrm{j}, -2-\mathrm{j}]^\top$、$\vec b_\parallel = \mathbf A\hat{\vec z} = \frac{1}{3}[2-\mathrm{j}, -1+\mathrm{j}, -1+\mathrm{j}2]^\top$ 与 $\vec b_\perp = \vec b - \vec b_\parallel = \frac{1}{3}[1+\mathrm{j}, 1-\mathrm{j}, 1+\mathrm{j}]^\top$。

数值核验得 $\operatorname{tr}(\mathbf P_{\mathcal R(\mathbf A)}) = 2.0$、幂等误差 $1.57 \times 10^{-16}$、正交内积 $\lvert\vec b_\parallel^H\vec b_\perp\rvert \approx 6.48 \times 10^{-17}$，且勾股范数平方 $\frac{4}{3} + \frac{2}{3} = 2.0 = \|\vec b\|_2^2$（对应图 85a）。

<a id="e00-07"></a>

#### E00-07：奇异值分解二范数条件数、病态逆噪声放大与 Tikhonov 对角加载正则化

**题目。** 设 $\mathbf G = \mathbf U\operatorname{diag}(10.0, 0.01)$，右奇异阵 $\mathbf V = \mathbf I_2$，左奇异阵为：

$$\mathbf U = [\vec u_1, \vec u_2] = \frac{1}{\sqrt{2}}\begin{bmatrix}1 & 1\\ 1 & -1\end{bmatrix}.$$

取真值 $\vec x_{\mathrm{true}} = [1, 0]^\top$，观测混入沿弱左奇异向量的微扰 $\Delta\vec y = 0.10\vec u_2$（相对微扰 $1\%$）。求条件数 $\kappa_2(\mathbf G)$、无正则直接逆解误差，以及 Tikhonov 加载 $\varepsilon = 0.10$ 后的解与误差缩减倍数。

**参考答案。** $\mathbf G$ 的奇异值为 $\sigma_1 = 10.0$、$\sigma_2 = 0.01$，二范数条件数 $\kappa_2(\mathbf G) = \sigma_1/\sigma_2 = 1000.0$。干净观测 $\vec y_0 = \mathbf G\vec x_{\mathrm{true}} = 10.0\vec u_1$（$\|\vec y_0\|_2 = 10.0$），故相对观测微扰 $\|\Delta\vec y\|_2 / \|\vec y_0\|_2 = 0.10 / 10.0 = 1\%$：

- **无正则病态逆放大**：因 $\mathbf G^{-1} = \operatorname{diag}(1/10, 1/0.01)\mathbf U^\top$，有 $\mathbf G^{-1}\vec u_1 = [0.1, 0]^\top$、$\mathbf G^{-1}\vec u_2 = [0, 100]^\top$，故 $\hat{\vec x}_{\mathrm{unreg}} = \vec x_{\mathrm{true}} + 0.10[0, 100]^\top = [1.0, 10.0]^\top$。解误差二范数为 $10.0$，恰好触及理论最坏放大紧界 $\kappa_2(\mathbf G)\frac{\|\Delta\vec y\|_2}{\|\vec y_0\|_2} = 1000 \times 0.01 = 10.0$。
- **Tikhonov 谱收缩修复**：取 $\varepsilon = 0.10$ 代入式(0-22)，两模态投影 $\vec u_1^H\vec y = 10.0$、$\vec u_2^H\vec y = 0.10$ 经谱收缩因子缩放后：

    $$\begin{aligned}
    \hat x_1 &= \frac{\sigma_1}{\sigma_1^2 + \varepsilon}(\vec u_1^H\vec y)\\
    &= \frac{10}{100.1}\times 10 = \frac{100}{100.1} \approx 0.999001,\\
    \hat x_2 &= \frac{\sigma_2}{\sigma_2^2 + \varepsilon}(\vec u_2^H\vec y)\\
    &= \frac{0.01}{0.1001}\times 0.10 \approx 0.009990,\\
    \|\hat{\vec x}_{0.1} - \vec x_{\mathrm{true}}\|_2
    &= \sqrt{(-0.000999)^2 + 0.009990^2}\\
    &\approx 0.010040.
    \end{aligned}$$

    加载后的误差范数约为原来的 $1/996.03$。

<a id="e00-08"></a>

#### E00-08：Sherman–Morrison–Woodbury 矩阵求逆引理、秩一协方差递推与分块 Schur 补行列式

**题目。** *初学分流提示：首遍学习关卡 2A 时，完成第（1）问的秩一 Woodbury 求逆与干扰零陷压缩比即可；第（2）问的分块 Schur 补行列式依赖[附录 C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2)，可留待进阶选读时再做。*

设 $\mathbf R = \mathbf I_3 + 2\vec u\vec u^H$，其中 $\vec u = [1, \mathrm{j}, -1]^\top$：（1）显式写出 $\mathbf R$，用式(0-24)手算逆矩阵 $\mathbf R^{-1}$ 及对干扰方向的模长压缩比 $\|\mathbf R^{-1}\vec u\|_2 / \|\vec u\|_2$。

（2）将 $\mathbf R$ 按左上 $2\times 2$ 子块 $\mathbf A_{11}$ 与右下标量 $a_{22}$ 分块，求 Schur 补 $S$ 并验证 [附录 C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2) 式(18-5)行列式恒等式 $\det\mathbf R = \det(\mathbf A_{11})\cdot S = 1 + 2\|\vec u\|_2^2$。

**参考答案。** 先写出外积 $\vec u\vec u^H$ 与总矩阵 $\mathbf R$：

$$\begin{aligned}
\vec u\vec u^H &= \begin{bmatrix}1 & -\mathrm{j} & -1\\ \mathrm{j} & 1 & -\mathrm{j}\\ -1 & \mathrm{j} & 1\end{bmatrix},\\
\mathbf R &= \begin{bmatrix}3 & -\mathrm{j}2 & -2\\ \mathrm{j}2 & 3 & -\mathrm{j}2\\ -2 & \mathrm{j}2 & 3\end{bmatrix}.
\end{aligned}$$

- **（1）秩一求逆与干扰零陷**：因 $\|\vec u\|_2^2 = 3$，式(0-24)标量分母为 $1 + 2\times 3 = 7$（对应 $\mathrm{INR} = 6 \approx 7.78\ \mathrm{dB}$）：

    $$\begin{aligned}
    \mathbf R^{-1} &= \mathbf I_3 - \frac{2}{7}\vec u\vec u^H
    = \frac{1}{7}\begin{bmatrix}5 & \mathrm{j}2 & 2\\ -\mathrm{j}2 & 5 & \mathrm{j}2\\ 2 & -\mathrm{j}2 & 5\end{bmatrix},\\
    \mathbf R^{-1}\vec u &= \left(1 - \frac{6}{7}\right)\vec u = \frac{1}{7}\vec u,
    \end{aligned}$$

    与直接求逆 Frobenius 差仅 $1.36 \times 10^{-16}$，干扰模长压缩比精确为 $1/7 \approx 0.142857$（$-16.90\ \mathrm{dB}$，对应图 85d 绿菱形锚点）。

- **（2）分块 Schur 补行列式**：左上块 $\mathbf A_{11}$ 的行列式为 $\det\mathbf A_{11} = 9 - 4 = 5$，其与逆矩阵分别为：

    $$\mathbf A_{11} = \begin{bmatrix}3 & -\mathrm{j}2\\ \mathrm{j}2 & 3\end{bmatrix},\qquad
    \mathbf A_{11}^{-1} = \frac{1}{5}\begin{bmatrix}3 & \mathrm{j}2\\ -\mathrm{j}2 & 3\end{bmatrix}.$$

    取右上块 $\vec a_{12} = [-2, -\mathrm{j}2]^\top$ 与 $a_{22} = 3$，代入分块 Schur 补：

    $$\begin{aligned}
    \mathbf A_{11}^{-1}\vec a_{12} &= \frac{1}{5}\begin{bmatrix}-6 + 4\\ \mathrm{j}4 - \mathrm{j}6\end{bmatrix} = \frac{1}{5}\begin{bmatrix}-2\\ -\mathrm{j}2\end{bmatrix},\\
    \vec a_{12}^H\mathbf A_{11}^{-1}\vec a_{12} &= \frac{4 + 4}{5} = \frac{8}{5},\\
    S &= 3 - \frac{8}{5} = \frac{7}{5} = 1.4.
    \end{aligned}$$

    乘积 $\det(\mathbf A_{11})\cdot S = 5 \times 1.4 = 7.0$，与 Sylvester 恒等式 $1 + 2(3) = 7.0$ 严格一致。

<a id="e00-09"></a>

#### E00-09：厄米矩阵瑞利商极值、广义特征值问题（GEV）与白化合同联合对角化

**题目。** 给定目标秩一协方差 $\mathbf R_{ss} = \vec a\vec a^H$（$\vec a = [1, \mathrm{j}]^\top$）与对称相关噪声协方差：

$$\mathbf R_{nn} = \begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix}.$$

逐步手算 Cholesky 因子 $\mathbf L$、白化目标向量 $\mathbf L^{-1}\vec a$、广义特征值与联合对角化矩阵 $\boldsymbol{\Phi}$，并对比 GEV 最优信干噪比与未白化匹配滤波 $\vec w = \vec a$ 的增益。

**参考答案。** 按 §0.3.2 的 Cholesky 分解与式(0-27)～式(0-28)逐步手算：

- **第 1 步（$2\times 2$ Cholesky 与前代求白化向量）**：$L_{11} = \sqrt{2}$、$L_{21} = 1/\sqrt{2}$、$L_{22} = \sqrt{2 - 1/2} = \sqrt{3/2}$。解下三角方程 $\mathbf L\vec y = \vec a$：首行 $\sqrt{2}y_1 = 1 \Rightarrow y_1 = \frac{1}{\sqrt{2}}$；次行回代解得：

    $$\begin{aligned}
    \frac{1}{\sqrt{2}}\cdot\frac{1}{\sqrt{2}} + \sqrt{\frac{3}{2}}\,y_2 &= \mathrm{j}\\
    \Longrightarrow\quad
    y_2 &= \frac{-1/2 + \mathrm{j}}{\sqrt{3/2}} = \frac{-1 + \mathrm{j}2}{\sqrt{6}},\\
    \mathbf L &= \begin{bmatrix}\sqrt{2} & 0\\ \frac{1}{\sqrt{2}} & \sqrt{\frac{3}{2}}\end{bmatrix},\\
    \vec y &= \mathbf L^{-1}\vec a = \begin{bmatrix}\frac{1}{\sqrt{2}}\\ \frac{-1 + \mathrm{j}2}{\sqrt{6}}\end{bmatrix},\\
    \lambda_{\max}^{\mathrm{GEV}} &= \|\vec y\|_2^2 = \frac{1}{2} + \frac{1+4}{6} = \frac{4}{3}.
    \end{aligned}$$

- **第 2 步（回代 $\mathbf L^H\vec\phi_2 = \vec q_2$ 与合同检验）**：白化矩阵 $\tilde{\mathbf R}_{ss} = \vec y\vec y^H$ 特征值为 $\{0, 4/3\}$，主单位特征向量为 $\vec q_2 = \vec y / \|\vec y\|_2 = \frac{\sqrt{3}}{2}\vec y = \bigl[\frac{\sqrt{3}}{2\sqrt{2}},\ \frac{-1+\mathrm{j}2}{2\sqrt{2}}\bigr]^\top$。展开上三角方程 $\mathbf L^H\vec\phi_2 = \vec q_2$ 逐行回代：

    $$\begin{aligned}
    \sqrt{\frac{3}{2}}\,\phi_{22} &= \frac{-1+\mathrm{j}2}{2\sqrt{2}}
    \;\Longrightarrow\; \phi_{22} = \frac{-1+\mathrm{j}2}{2\sqrt{3}},\\
    \sqrt{2}\,\phi_{21} + \frac{1}{\sqrt{2}}\,\phi_{22} &= \frac{\sqrt{3}}{2\sqrt{2}},\\
    \phi_{21} &= \frac{1}{2}\!\left(\frac{\sqrt{3}}{2} - \frac{-1+\mathrm{j}2}{2\sqrt{3}}\right)
    = \frac{2-\mathrm{j}}{2\sqrt{3}},
    \end{aligned}$$

    即 $\vec\phi_2 \approx [0.577350-\mathrm{j}0.288675,\ -0.288675+\mathrm{j}0.577350]^\top$（两通道等幅且相对相角 $\phi^\star \approx 143.13^\circ$，见图 86b 五角星）。

    回代 $\boldsymbol{\Phi} = \mathbf L^{-H}\mathbf Q$ 核验合同对角化误差：$\|\boldsymbol{\Phi}^H\mathbf R_{nn}\boldsymbol{\Phi} - \mathbf I_2\|_F \approx 5.50 \times 10^{-16}$，$\|\boldsymbol{\Phi}^H\mathbf R_{ss}\boldsymbol{\Phi} - \operatorname{diag}(0, 4/3)\|_F \approx 1.35 \times 10^{-16}$。

- **第 3 步（增益对比）**：未白化匹配滤波分母为 $\vec a^H\mathbf R_{nn}\vec a = [1, -\mathrm{j}]\begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix}\begin{bmatrix}1\\ \mathrm{j}\end{bmatrix} = (2+\mathrm{j}) - \mathrm{j}(1+\mathrm{j}2) = 4$，故 $\mathrm{SINR}_{\mathrm{MF}} = \frac{\lvert\vec a^H\vec a\rvert^2}{\vec a^H\mathbf R_{nn}\vec a} = \frac{4}{4} = 1.0000$，GEV 达到 $4/3 \approx 1.333333$，净增 $10\log_{10}(4/3) \approx +1.2494\ \mathrm{dB}$。

<a id="e00-10"></a>

#### E00-10：列主序向量化 $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$、Kronecker 积谱性质与 Khatri–Rao 积对角协方差恒等式 [★★★ 专题深化]

`[★★★ 专题深化]` 配套 [附录 C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3)（支撑第 3、7、12 章张量积与协同阵）。

**题目。** （1）给定下列复 $2\times 2$ 矩阵，检验式(18-6) $\operatorname{vec}(\mathbf A\mathbf X\mathbf B) = (\mathbf B^\top\otimes\mathbf A)\operatorname{vec}(\mathbf X)$，并计算误写为 $(\mathbf B^H\otimes\mathbf A)\operatorname{vec}(\mathbf X)$ 时的二范数误差：

$$\begin{aligned}
\mathbf A &= \begin{bmatrix}1 & \mathrm{j}2\\ -\mathrm{j} & 0.5\end{bmatrix},\qquad
\mathbf X = \begin{bmatrix}2 & -1+\mathrm{j}\\ \mathrm{j}0.5 & 3\end{bmatrix},\\
\mathbf B &= \begin{bmatrix}1+\mathrm{j} & -0.5\\ 2 & 1-\mathrm{j}2\end{bmatrix}.
\end{aligned}$$

（2）对 $\mathbf P = \operatorname{diag}(2, 5)$ 与下列对称矩阵 $\mathbf Q$，验证 Kronecker 迹与特征值谱：

$$\mathbf Q = \begin{bmatrix}3 & 1\\ 1 & 3\end{bmatrix}.$$

（3）对稀疏三元阵位置 $\{0, 1, 3\}d$、双源空间相移 $\psi_1 = 0.35\pi,\ \psi_2 = -0.55\pi$（导向阵按全书正向相位约定取 $A_{mk} = e^{+\mathrm{j}p_m\psi_k}$）、源功率 $\vec p = [2, 1]^\top$、白噪方差 $\sigma_v^2 = 0.25$，验证式(18-7) Khatri–Rao 虚拟孔径展开与 Hadamard 积半正定性。

**参考答案。** 逐项验证三组张量恒等式：

- **（1）列向量化转置陷阱**：写出列拉直 $\operatorname{vec}(\mathbf X) = [2,\ \mathrm{j}0.5,\ -1+\mathrm{j},\ 3]^\top$、普通转置 $\mathbf B^\top$（虚部**不变号**），以及逐次矩阵乘积：

  $$\begin{aligned}
  \mathbf B^\top &= \begin{bmatrix}1+\mathrm{j} & 2\\ -0.5 & 1-\mathrm{j}2\end{bmatrix},\\
  \mathbf A\mathbf X &= \begin{bmatrix}1 & -1+\mathrm{j}7\\ -\mathrm{j}1.75 & 2.5+\mathrm{j}\end{bmatrix},\\
  \mathbf A\mathbf X\mathbf B &= \begin{bmatrix}-1+\mathrm{j}15 & 12.5+\mathrm{j}9\\ 6.75+\mathrm{j}0.25 & 4.5-\mathrm{j}3.125\end{bmatrix}.
  \end{aligned}$$

  右端 $(\mathbf B^\top\otimes\mathbf A)\operatorname{vec}(\mathbf X)$ 拉直还原为 $[-1+\mathrm{j}15,\ 6.75+\mathrm{j}0.25,\ 12.5+\mathrm{j}9,\ 4.5-\mathrm{j}3.125]^\top$，与 $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$ 最大绝对偏差精确为 $0.0$；若误取共轭转置 $\mathbf B^H$，重构二范数误差高达 $30.5328$。

- **（2）Kronecker 谱乘积律**：$\operatorname{tr}(\mathbf P\otimes\mathbf Q) = \operatorname{tr}(\mathbf P)\operatorname{tr}(\mathbf Q) = (2+5)(3+3) = 42.0$；由特征方程 $(3-\lambda)^2 - 1 = 0$ 得 $\operatorname{eig}(\mathbf Q) = \{2, 4\}$，结合 $\operatorname{eig}(\mathbf P) = \{2, 5\}$，四阶直积特征值精确为两两乘积 $\{4.0, 8.0, 10.0, 20.0\}$。
- **（3）Khatri–Rao 虚拟孔径与 Schur 定理**：三元稀疏位置 $\{0, 1, 3\}$ 的两两差集 $\{p_m - p_n\}$ 完整覆盖 $\{-3, -2, -1, 0, +1, +2, +3\}$ 共 $7$ 个连续滞后（图 86d 蓝色柱）；式(18-7) $(\mathbf A^*\diamond\mathbf A)\vec p + 0.25\operatorname{vec}(\mathbf I_3)$ 重构 $\operatorname{vec}(\mathbf R_{xx})$ 的最大绝对误差仅 $2.22 \times 10^{-16}$；两半正定阵 $(\mathbf A\mathbf A^H)$ 与 $(\mathbf A\mathbf A^H)^*$ 的 Hadamard 积最小特征值为 $+0.3093 > 0$，印证 Schur 乘积定理。

<a id="e00-11"></a>

#### E00-11：Wirtinger 共轭偏导数验证与复线性等式约束拉格朗日乘子法闭式求解 MVDR/LCMV

**题目。** 在三元阵列协方差 $\mathbf R = \mathbf I_3 + 2\vec a_{\mathrm{int}}\vec a_{\mathrm{int}}^H$ 下，设 $\vec a_{\mathrm{tar}} = [1, 1, 1]^\top$、$\vec a_{\mathrm{int}} = [1, \mathrm{j}, -1]^\top$。

（1）在测试点 $\vec w_0 = [0.4-\mathrm{j}0.2,\ -0.3+\mathrm{j}0.5,\ 0.2+\mathrm{j}0.1]^\top$ 与复微扰方向 $\delta\vec w = [0.3+\mathrm{j}0.4,\ -0.2+\mathrm{j}0.1,\ 0.5-\mathrm{j}0.3]^\top$ 处，用中心有限差分（步长 $\epsilon = 10^{-6}$）验证式(0-30) Wirtinger 共轭梯度 $\nabla_{\vec w^*}(\vec w^H\mathbf R\vec w) = \mathbf R\vec w$ 及式(0-31)方向导数。

（2）逐步手算单约束 MVDR 权重，以及取 $\mathbf C = [\vec a_{\mathrm{tar}}, \vec a_{\mathrm{int}}]$、$\vec f = [1, 0]^\top$ 时的双约束硬零陷 LCMV 权重，对比两者输出功率。

**参考答案。** 分别完成复微积分核验与 $2\times 2$ 约束矩阵求逆：

- **（1）Wirtinger 偏导差分核验**：解析共轭梯度 $\mathbf R\vec w_0 = [1.8-\mathrm{j}0.2,\ -0.3+\mathrm{j}1.9,\ -1.2+\mathrm{j}0.1]^\top$ 与中心差分 $\frac{1}{2}(\partial_{\vec w_{\mathrm{R}}}J + \mathrm{j}\partial_{\vec w_{\mathrm{I}}}J)$ 最大绝对偏差仅 $7.74 \times 10^{-11}$；沿 $\delta\vec w$ 的解析方向导数 $2\operatorname{Re}\{(\mathbf R\vec w_0)^H\delta\vec w\} = 0.160000$ 与中心差分仅差 $8.42 \times 10^{-11}$。
- **（2）MVDR 与硬零陷 LCMV 完整手算**：复用 `E00-08` 秩一逆 $\mathbf R^{-1} = \mathbf I_3 - \frac{2}{7}\vec a_{\mathrm{int}}\vec a_{\mathrm{int}}^H$，且满足 $\vec a_{\mathrm{int}}^H\vec a_{\mathrm{tar}} = -\mathrm{j}$、$\mathbf R^{-1}\vec a_{\mathrm{int}} = \frac{1}{7}\vec a_{\mathrm{int}}$：

    - **MVDR**：计算白化向量：

        $$\begin{aligned}
        \mathbf R^{-1}\vec a_{\mathrm{tar}}
        &= \vec a_{\mathrm{tar}} - \frac{2(-\mathrm{j})}{7}\vec a_{\mathrm{int}}\\
        &= \frac{1}{7}\bigl[7+\mathrm{j}2,\ 5,\ 7-\mathrm{j}2\bigr]^\top,
        \end{aligned}$$

        分母 $\vec a_{\mathrm{tar}}^H\mathbf R^{-1}\vec a_{\mathrm{tar}} = 3 - \frac{2}{7} = \frac{19}{7}$，代入式(0-33)得 $\vec w_{\mathrm{MVDR}} = \frac{1}{19}[7+\mathrm{j}2,\ 5,\ 7-\mathrm{j}2]^\top$，$P_{\min}^{\mathrm{MVDR}} = \frac{7}{19} \approx 0.368421$，干扰残余响应 $\vec w_{\mathrm{MVDR}}^H\vec a_{\mathrm{int}} = \frac{\mathrm{j}}{19}$。

    - **双约束 LCMV（完整 $2\times 2$ 求逆）**：写出 $\mathbf R^{-1}\mathbf C$ 与约束 Gram 矩阵 $\mathbf G = \mathbf C^H\mathbf R^{-1}\mathbf C$：

        $$\begin{aligned}
        \mathbf R^{-1}\mathbf C &= \frac{1}{7}\begin{bmatrix}7+\mathrm{j}2 & 1\\ 5 & \mathrm{j}\\ 7-\mathrm{j}2 & -1\end{bmatrix},\\
        \mathbf G &= \mathbf C^H\mathbf R^{-1}\mathbf C = \frac{1}{7}\begin{bmatrix}19 & \mathrm{j}\\ -\mathrm{j} & 3\end{bmatrix},\\
        \det(7\mathbf G) &= 19\times 3 - (\mathrm{j})(-\mathrm{j}) = 56,\\
        \mathbf G^{-1} &= \frac{7}{56}\begin{bmatrix}3 & -\mathrm{j}\\ \mathrm{j} & 19\end{bmatrix} = \frac{1}{8}\begin{bmatrix}3 & -\mathrm{j}\\ \mathrm{j} & 19\end{bmatrix},\\
        \vec w_{\mathrm{LCMV}} &= (\mathbf R^{-1}\mathbf C)\bigl(\mathbf G^{-1}\vec f\bigr)\\
        &= \frac{1}{56}\begin{bmatrix}7+\mathrm{j}2 & 1\\ 5 & \mathrm{j}\\ 7-\mathrm{j}2 & -1\end{bmatrix}\begin{bmatrix}3\\ \mathrm{j}\end{bmatrix}\\
        &= \frac{1}{56}\begin{bmatrix}21+\mathrm{j}7\\ 14\\ 21-\mathrm{j}7\end{bmatrix}
        = \frac{1}{8}\begin{bmatrix}3+\mathrm{j}\\ 2\\ 3-\mathrm{j}\end{bmatrix},
        \end{aligned}$$

        输出总功率为 $P_{\mathrm{LCMV}} = (\mathbf G^{-1})_{11} = \frac{3}{8} = 0.375000$（比 MVDR 微增 $\frac{1}{152} \approx 0.006579$），干扰方向响应严格归零（数值残差 $3.69 \times 10^{-17}$）。

<a id="e00-12"></a>

#### E00-12：非负最小二乘（NNLS）KKT 互补松弛条件检验与主化—最小化（MM）替代上界单调下降 [★★★ 专题深化]

`[★★★ 专题深化]` 配套 [附录 C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2) 与 [§18.4.4](18_appendix-advanced-math.md#sec-18-4-4)（支撑第 7、8、12 章非负与代理优化）。

**题目。** （1）给定矩阵 $\mathbf P$ 与右端 $\vec b = [1.0, -0.2]^\top$，对比无约束最小二乘解、朴素负值截断解 $\max(\vec q_{\mathrm{LS}}, \vec 0)$ 与真实 NNLS 解的目标值及式(18-9) KKT 条件；同时（2）给定观测矩阵 $\mathbf A$ 与由稀疏真值 $\vec x_{\mathrm{sp}} = [1.5, 0, -0.8]^\top$ 生成的无噪观测 $\vec y = \mathbf A\vec x_{\mathrm{sp}} = [1.74, -0.10]^\top$：

$$\begin{aligned}
\mathbf P &= \begin{bmatrix}1.0 & 0.5\\ 0.5 & 1.0\end{bmatrix},\\
\mathbf A &= \begin{bmatrix}1.0 & 0.6 & -0.3\\ 0.2 & 1.0 & 0.5\end{bmatrix}.
\end{aligned}$$

在第（2）问中，对目标 $J(\vec x) = \frac{1}{2}\|\mathbf A\vec x - \vec y\|_2^2 + 0.05\sum_{i=1}^3\sqrt{\lvert x_i\rvert^2 + 10^{-4}}$（$\delta = 10^{-2}$）从 $\vec x^{(0)} = \vec 0$ 出发手算第 $1$ 步 IRLS 迭代，并检验 $25$ 步 MM 迭代的替代上界性与单调下降性。

**参考答案。** 分别核查不等式 KKT 与 MM 迭代下降：

- **（1）NNLS 与负值截断反例**：先求逆矩阵并乘以 $\vec b = [1.0, -0.2]^\top$ 得无约束解 $\vec q_{\mathrm{LS}}$：

    $$\begin{aligned}
    \mathbf P^{-1} &= \frac{4}{3}\begin{bmatrix}1 & -0.5\\ -0.5 & 1\end{bmatrix},\\
    \vec q_{\mathrm{LS}} &= \mathbf P^{-1}\vec b = \frac{4}{3}\begin{bmatrix}1.1\\ -0.7\end{bmatrix}
    = \begin{bmatrix}22/15\\ -14/15\end{bmatrix}.
    \end{aligned}$$

    朴素截断 $\vec q_{\mathrm{clip}} = [22/15, 0]^\top$ 对应的残差为 $\mathbf P\vec q_{\mathrm{clip}} - \vec b = [7/15, 14/15]^\top$，目标值高达 $\frac{1}{2}\bigl((7/15)^2 + (14/15)^2\bigr) = 49/90 \approx 0.544444$，且在活动分量 $q_1 > 0$ 上残留梯度 $+0.933333 \neq 0$，违背式(18-9)互补松弛。而在活动子集 $q_2^\star = 0$ 上对第 $1$ 列 $\vec p_1 = [1.0, 0.5]^\top$ 重做正交投影：

    $$\begin{aligned}
    q_1^\star &= \frac{\vec p_1^\top\vec b}{\|\vec p_1\|_2^2} = \frac{1.0 - 0.1}{1.25} = 0.72,\\
    \vec\mu^\star &= \mathbf P^\top(\mathbf P\vec q^\star - \vec b)\\
    &= \begin{bmatrix}1.0 & 0.5\\ 0.5 & 1.0\end{bmatrix}\begin{bmatrix}-0.28\\ +0.56\end{bmatrix}\\
    &= \begin{bmatrix}0.00\\ +0.42\end{bmatrix} \ge \vec 0,
    \end{aligned}$$

    互补松弛误差仅 $1.60 \times 10^{-16}$，最优目标值降至 $0.196000$。

- **（2）MM IRLS 首步手算与 $25$ 步收敛**：初值 $\vec x^{(0)} = \vec 0$ 处 $J(\vec 0) = \frac{1}{2}(1.74^2 + 0.10^2) + 0.05(3\times 0.01) = 1.520300$，初始权重 $w_i^{(0)} = 1/\delta = 100$，故 $\lambda w_i^{(0)} = 5.0$。写出式(18-11)首步系数矩阵与右端向量：

    $$\begin{aligned}
    \mathbf A^\top\mathbf A + 5\mathbf I_3
    &= \begin{bmatrix}6.04 & 0.80 & -0.20\\ 0.80 & 6.36 & 0.32\\ -0.20 & 0.32 & 5.34\end{bmatrix},\\
    \mathbf A^\top\vec y &= \begin{bmatrix}1.720\\ 0.944\\ -0.572\end{bmatrix},
    \end{aligned}$$

    解线性方程组得 $\vec x^{(1)} \approx [0.265378,\ 0.120299,\ -0.104386]^\top$，目标值降至 $J(\vec x^{(1)}) \approx 0.989012$；持续运行 $25$ 步，每步严格满足 $Q(\vec x^{(t+1)}\mid\vec x^{(t)}) \ge J(\vec x^{(t+1)})$ 且目标单调不增地收敛至 $0.111532$。

<a id="e00-13"></a>

#### E00-13：圆对称复高斯（Proper vs Improper）伪协方差判据、实频点例外与标量时延 CRLB

**题目。** （1）计算 $(\sigma_u^2, \sigma_v^2, \rho) = (0.5, 0.5, 0)$ 与 $(0.8, 0.2, 0.5)$ 两组零均值复随机变量的方差 $R_{zz}$ 与伪协方差 $C_{zz}$；（2）求单位方差实白噪声 $8$ 点酉 DFT 各频点的理论方差与伪协方差；（3）在 $f = 1000\ \mathrm{Hz}$、$\mathrm{SNR} = 10$、快拍数 $L = 25$ 下，写出联合 $2\times 2$ Fisher 信息矩阵并计算已知源初相与未知源初相下的双麦时延 CRLB 标准差。

**参考答案。** 按式(0-37)与式(0-40)逐项核算：

- **（1）Proper 伪协方差判据**：两组变量总功率均为 $R_{zz} = \sigma_u^2 + \sigma_v^2 = 1.0$；第一组 $C_{zz} = (0.5 - 0.5) + \mathrm{j}0 = 0$，为圆对称 Proper 分布；第二组 $C_{zz} = (0.8 - 0.2) + \mathrm{j}2(0.5)\sqrt{0.16} = 0.6 + \mathrm{j}0.4$，模长 $\lvert C_{zz}\rvert = \sqrt{0.52} \approx 0.721110 > 0$（对应图 87b 红虚线椭圆）。
- **（2）实白噪声 $8$ 点酉 DFT 端点例外**：由 §0.5.1 求和公式 $C_{XX}[k] = \frac{1}{8}\sum_{n=0}^7 e^{-\mathrm{j}\frac{4\pi}{8}kn} = \frac{1}{8}\sum_{n=0}^7 (-\mathrm{j})^{kn}$，当 $k \in \{1,2,3,5,6,7\}$ 时公比不等于 $1$、等比和归零（浮点残差 $\le 8.88 \times 10^{-16}$）；唯独 $k = 0$（DC）与 $k = 4$（Nyquist）处每项皆为 $+1$，给出 $C_{XX}[0] = C_{XX}[4] = +1.0$（图 87c）。
- **（3）$2\times 2$ FIM 与双麦时延 CRLB**：角频率 $\omega = 2000\pi\ \mathrm{rad/s}$，$L\cdot\mathrm{SNR} = 250$，联合 FIM 为：

    $$\mathbf I(\tau, \varphi) = \begin{bmatrix}500\omega^2 & -500\omega\\ -500\omega & 1000\end{bmatrix}.$$

    已知初相直接取 $I_{\tau\tau}^{-1}$；未知初相经 Schur 补 $I_{\mathrm{eff}}(\tau) = 500\omega^2 - \frac{(-500\omega)^2}{1000} = 250\omega^2$：

    $$\begin{aligned}
    \sigma_{\tau,\mathrm{known}} &= \frac{1}{2000\pi\sqrt{500}} \approx 7.1176\ \mu\mathrm{s},\\
    \sigma_{\tau,\mathrm{unknown}} &= \frac{1}{2000\pi\sqrt{250}}\\
    &= \sqrt{2}\,\sigma_{\tau,\mathrm{known}} \approx 10.0658\ \mu\mathrm{s}.
    \end{aligned}$$

<a id="e00-14"></a>

#### E00-14：LMMSE 维纳—霍夫正交原理验证与线性高斯卡尔曼预测—新息—Joseph 协方差更新

**题目。** （1）设 $\vec x = \vec a s + \vec n$，其中 $\phi_s = 2.0$、$\vec a = [1, 1]^\top$，噪声协方差 $\mathbf R_{nn}$ 见下式；求维纳权重 $\vec w_{\mathrm{W}}$、最小均方误差 $\mathrm{MMSE}$，验证正交残差 $\mathbb{E}[e\vec x^H] = \vec 0^\top$ 及式(0-42) MVDR 串联标量维纳后置恒等式：

$$\mathbf R_{nn} = \begin{bmatrix}1.0 & 0.5\\ 0.5 & 1.0\end{bmatrix},\qquad
\mathbf F = \begin{bmatrix}1 & 1\\ 0 & 1\end{bmatrix}.$$

（2）对匀速转移阵 $\mathbf F$、$\mathbf H = [1, 0]$、$\mathbf Q = \operatorname{diag}(0, 1)$、$R = 3.0$、初值 $\hat{\vec s}_{0|0} = [10, 2]^\top$、$\mathbf P_{0|0} = \operatorname{diag}(4, 1)$ 与观测 $z_1 = 13.5$，逐步手算单步卡尔曼预测、增益、后验状态与 Joseph 协方差矩阵。

再检验当增益偏离为 $\tilde{\mathbf K} = [0.75, 0.20]^\top$ 时，简写式 $(\mathbf I - \tilde{\mathbf K}\mathbf H)\mathbf P_{1|0}$ 的非对称畸变及其与真实 Joseph 协方差的 Frobenius 偏差。

**参考答案。** 分别核对批处理维纳滤波与递推卡尔曼更新：

- **（1）维纳正交原理与波束后置分解**：总协方差 $\mathbf R_{xx} = \mathbf R_{nn} + \phi_s\vec a\vec a^H$ 与互相关 $\vec r_{xs} = [2, 2]^\top$ 为：

    $$\mathbf R_{xx} = \begin{bmatrix}3.0 & 2.5\\ 2.5 & 3.0\end{bmatrix}.$$

    因 $\mathbf R_{xx}[1, 1]^\top = 5.5[1, 1]^\top$，解出 $\vec w_{\mathrm{W}} = [2/5.5, 2/5.5]^\top = [4/11, 4/11]^\top \approx [0.363636, 0.363636]^\top$，正交残差为 $0.0$，$\mathrm{MMSE} = 2 - \frac{16}{11} = \frac{6}{11} \approx 0.545455$。

    同时 $\vec w_{\mathrm{MVDR}} = [0.5, 0.5]^\top$、输出噪声功率 $0.75$、$\mathrm{SINR}_{\mathrm{MVDR}} = 2/0.75 = 8/3$，乘以标量维纳后置 $\frac{8/3}{1 + 8/3} = \frac{8}{11}$ 精确重现 $[4/11, 4/11]^\top$（误差 $1.24 \times 10^{-16}$）。

- **（2）卡尔曼与 Joseph 逐步矩阵展开**：代入式(0-43)：

    - 预测：

        $$\begin{aligned}
        \hat{\vec s}_{1|0} &= \begin{bmatrix}1 & 1\\ 0 & 1\end{bmatrix}\begin{bmatrix}10\\ 2\end{bmatrix} = \begin{bmatrix}12\\ 2\end{bmatrix},\\
        \mathbf P_{1|0} &= \begin{bmatrix}1 & 1\\ 0 & 1\end{bmatrix}\begin{bmatrix}4 & 0\\ 0 & 1\end{bmatrix}\begin{bmatrix}1 & 0\\ 1 & 1\end{bmatrix}\\
        &\quad + \begin{bmatrix}0 & 0\\ 0 & 1\end{bmatrix} = \begin{bmatrix}5 & 1\\ 1 & 2\end{bmatrix};
        \end{aligned}$$

    - 新息与增益：$\nu_1 = 13.5 - 12 = 1.5$，$S_1 = 5 + 3 = 8.0$，$\mathbf K_1 = \frac{1}{8}[5, 1]^\top = [0.625, 0.125]^\top$，后验状态 $\hat{\vec s}_{1|1} = [12, 2]^\top + 1.5[0.625, 0.125]^\top = [12.9375, 2.1875]^\top$；
    - Joseph 两项展开：先写出 $\mathbf I - \mathbf K_1\mathbf H$，再计算两项半正定和：

        $$\begin{aligned}
        \mathbf F_1 &\triangleq \mathbf I - \mathbf K_1\mathbf H = \begin{bmatrix}0.375 & 0\\ -0.125 & 1\end{bmatrix},\\
        &\mathbf P_{1|1}^{\mathrm{Joseph}}\\
        &\quad = \underbrace{\begin{bmatrix}0.703125 & 0.140625\\ 0.140625 & 1.828125\end{bmatrix}}_{\mathbf F_1\mathbf P_{1|0}\mathbf F_1^\top}\\
        &\qquad + \underbrace{\begin{bmatrix}1.171875 & 0.234375\\ 0.234375 & 0.046875\end{bmatrix}}_{\mathbf K_1 R\mathbf K_1^\top}\\
        &\quad = \begin{bmatrix}1.875 & 0.375\\ 0.375 & 1.875\end{bmatrix},\qquad \lambda_{\min}(\mathbf P_{1|1}^{\mathrm{Joseph}})=1.5>0.
        \end{aligned}$$

    - 量化扰动增益对照：取 $\tilde{\mathbf K} = [0.75, 0.20]^\top$，简写式与真实 Joseph 后验协方差分别为：

        $$\begin{aligned}
        (\mathbf I - \tilde{\mathbf K}\mathbf H)\mathbf P_{1|0}
        &= \begin{bmatrix}1.25 & 0.25\\ 0.00 & 1.80\end{bmatrix},\\
        \mathbf P_{1|1}^{\mathrm{Joseph}}(\tilde{\mathbf K})
        &= \begin{bmatrix}2.00 & 0.45\\ 0.45 & 1.92\end{bmatrix},
        \end{aligned}$$

        简写式出现非对称 Frobenius 畸变 $\sqrt{2\times 0.25^2} \approx 0.3536$，且偏离对称正定真值达 $0.9052$。

<a id="e00-15"></a>

#### E00-15：置换不变代价矩阵、贪心局部指派次优反例与匈牙利二分图全局最优指派 [★★★ 专题深化]

`[★★★ 专题深化]` 配套 [附录 C §18.5.3](18_appendix-advanced-math.md#sec-18-5-3)（支撑第 8、9、15 章多说话人置换与数据关联）。

**题目。** 给定 $3\times 3$ 代价矩阵 $\mathbf C$（统一采用 1-based 数学行列编号 $1, 2, 3$）：

$$\mathbf C = \begin{bmatrix}1 & 2 & 9\\ 2 & 9 & 9\\ 9 & 3 & 4\end{bmatrix}.$$

分别计算局部最小贪心指派与匈牙利全局最优指派的映射关系和总代价，逐步构造线性规划对偶势向量 $(\vec u, \vec v)$ 验证式(18-15)零对偶间隙，并检验按行列同步重排 $[3, 1, 2]$（对应 0-based `[2, 0, 1]`）下的置换不变性。

**参考答案。** 对比局部贪心锁死效应与全局对偶最优解（括号内注明 Python 0-based 下标）：

- **贪心局部次优**：全局最小元位于第 $1$ 行第 $1$ 列 $C_{11} = 1$；抢占 $(1\mapsto 1)$ 锁死第 $1$ 列后，第 $2$ 行在剩余第 $2, 3$ 列只能承受高额惩罚 $9$，最终贪心指派 $(1\mapsto 1,\ 2\mapsto 3,\ 3\mapsto 2)$（0-based `[0, 2, 1]`）总代价高达 $1 + 9 + 3 = 13.0$。
- **匈牙利逐步归约与强对偶证书**：第一步做**行归约**（各行减 $\vec u^{(0)} = [1, 2, 3]^\top$），第二步做**列归约**（第 $3$ 列减 $1$，$\vec v^{(0)} = [0, 0, 1]^\top$），依次得到：

    $$\begin{aligned}
    \tilde{\mathbf C}^{(0)} &= \begin{bmatrix}0 & 1 & 8\\ 0 & 7 & 7\\ 6 & 0 & 1\end{bmatrix}\\
    &\longrightarrow\;
    \tilde{\mathbf C}^{(1)} = \begin{bmatrix}0 & 1 & 7\\ 0 & 7 & 6\\ 6 & 0 & 0\end{bmatrix}.
    \end{aligned}$$

    第三步做**零边覆盖与对偶更新**，第 $1$ 列与第 $3$ 行两条线即可盖住全部零，未覆盖最小元 $\delta = 1$（位于 $(1, 2)$），给未覆盖第 $1, 2$ 行加 $\delta = 1$、已覆盖第 $1$ 列减 $\delta = 1$，得 $\vec u^{(1)} = [2, 3, 3]^\top$、$\vec v^{(1)} = [-1, 0, 1]^\top$。整体平移 $\vec u + 1, \vec v - 1$ 得到求解器输出的等价对偶势 $\vec u = [3, 4, 4]^\top$、$\vec v = [-2, -1, 0]^\top$：

    $$\begin{aligned}
    \mathbf C - (\vec u\vec 1^\top + \vec 1\vec v^\top)
    &= \begin{bmatrix}0 & 0 & 6\\ 0 & 6 & 5\\ 7 & 0 & 0\end{bmatrix} \ge \mathbf 0,\\
    \sum_{i=1}^3 u_i + \sum_{j=1}^3 v_j &= 11 - 3 = 8.0.
    \end{aligned}$$

    全局最优指派 $(1\mapsto 2,\ 2\mapsto 1,\ 3\mapsto 3)$（0-based `[1, 0, 2]`）所选三条边全落在零约化元上，总代价 $2 + 2 + 4 = 8.0$（比贪心法净省 $5.0$），对偶间隙精确为 $0.0$；行列同步置换后最优总代价恒为 $8.0$。

<a id="e00-16"></a>

#### E00-16：柱/球贝塞尔函数递推、奇次 Legendre 多项式区间正交解耦与球谐函数加法定理检验 [★★★ 专题深化]

`[★★★ 专题深化]` 配套 [附录 C §18.6](18_appendix-advanced-math.md#sec-18-6)（支撑第 5 章 §5.8 与第 14 章球谐空间音频）。

**题目。** （1）计算 $x = 2.0$ 处的柱贝塞尔函数 $J_0(2), J_1(2), J_2(2)$ 验证三项递推式(18-17)，并检验 $\kappa r = 1.8,\ \alpha - \alpha_s = 0.65\ \mathrm{rad}$ 处截断阶数 $\lvert m\rvert \le 18$ 的式(18-18) Jacobi–Anger 展开精度。

（2）在开球首个零陷频率 $\kappa R = \pi$ 处由 $j_0'(x), y_0'(x)$ 核验球贝塞尔朗斯基恒等式，对比开球与刚性球零阶径向模态幅值 $\lvert b_0(\pi)\rvert$。

（3）用 $5$ 点高斯—勒让德求积检验 $0$～$3$ 阶 Legendre 多项式在 $[-1, 1]$ 上的正交矩阵，检验奇次多项式在 $x = 0.6$ 处的反对称性 $P_3(-0.6) + P_3(0.6) = 0$，并在两空间方向 $(\vartheta_1, \alpha_1) = (0.70, 0.45)\ \mathrm{rad}$ 与 $(\vartheta_2, \alpha_2) = (1.25, -0.85)\ \mathrm{rad}$ 上检验 $0$～$3$ 阶复球谐函数加法定理式(18-21)。

**参考答案。** 逐一核对三类声学特殊函数恒等式：

- **（1）柱贝塞尔递推与平面波圆谐展开**：在 $x = 2.0$ 处幂级数给出 $J_0(2) \approx 0.223891$、$J_1(2) \approx 0.576725$、$J_2(2) \approx 0.352834$，满足 $\frac{2\times 1}{2}J_1(2) = J_0(2) + J_2(2)$（误差 $2.22 \times 10^{-16}$）；式(18-18) Jacobi–Anger 级数截断至 $\lvert m\rvert \le 18$ 时相对精确平面波 $e^{\mathrm{j}1.8\cos 0.65}$ 的绝对误差仅 $2.62 \times 10^{-16}$。
- **（2）刚性球朗斯基去零陷核验**：由 [附录 C §18.6.2](18_appendix-advanced-math.md#sec-18-6-2) 商求导法则得 $j_0'(x) = \frac{x\cos x - \sin x}{x^2}$、$y_0'(x) = \frac{x\sin x + \cos x}{x^2}$。代入 $x = \pi$（$\sin\pi = 0,\ \cos\pi = -1$）得 $j_0(\pi) = 0$、$y_0(\pi) = +\frac{1}{\pi}$、$j_0'(\pi) = -\frac{1}{\pi}$、$y_0'(\pi) = -\frac{1}{\pi^2}$，于是 $h_0^{(2)\prime}(\pi) = -\frac{1}{\pi} + \mathrm{j}\frac{1}{\pi^2}$，模长 $\lvert h_0^{(2)\prime}(\pi)\rvert = \frac{1}{\pi}\sqrt{1 + 1/\pi^2} = \frac{\sqrt{\pi^2 + 1}}{\pi^2}$。代入朗斯基行列式与式(18-20)：

    $$\begin{aligned}
    W\{j_0, y_0\}(\pi) &= 0\cdot\left(-\frac{1}{\pi^2}\right) - \left(-\frac{1}{\pi}\right)\cdot\frac{1}{\pi}\\
    &= \frac{1}{\pi^2} \approx 0.101321,\\
    \bigl\lvert b_0^{\mathrm{rigid}}(\pi)\bigr\rvert
    &= \frac{4\pi}{\pi^2\sqrt{(-1/\pi)^2 + (1/\pi^2)^2}}\\
    &= \frac{4}{\sqrt{1 + 1/\pi^2}}
    = \frac{4\pi}{\sqrt{\pi^2 + 1}} \approx 3.811562,
    \end{aligned}$$

    开球零阶模值 $\lvert 4\pi j_0(\pi)\rvert \approx 4.90 \times 10^{-16}$ 彻底归零，而刚性球保持充沛增益。

- **（3）Legendre 正交性与球谐加法定理**：$5$ 点高斯—勒让德求积（节点为 $P_5(x)$ 的五个实根）精确积分所有 $9$ 次以内多项式，测得 $0$～$3$ 阶内积矩阵与理论对角阵 $\operatorname{diag}(2,\ 2/3,\ 2/5,\ 2/7)$ 的 Frobenius 误差仅 $1.36 \times 10^{-16}$；奇次多项式 $P_3(x) = \frac{1}{2}(5x^3 - 3x)$ 在 $x = 0.6$ 处满足 $\lvert P_3(-0.6) + P_3(0.6)\rvert = 0.0$；在 $(\vartheta_1, \alpha_1) = (0.70, 0.45)\ \mathrm{rad}$ 与 $(\vartheta_2, \alpha_2) = (1.25, -0.85)\ \mathrm{rad}$ 上，$l = 0, 1, 2, 3$ 各阶式(18-21)加法定理左右两端最大绝对误差仅 $8.33 \times 10^{-17}$。

---

> 📄 本篇信息：配图 14 张 ｜ [回首页](00_overview.md)
