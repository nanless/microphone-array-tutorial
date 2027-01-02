🌐 **简体中文** ｜ [English](../chapters_en/02_basics-signal-model.md)

> 第 2 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 1 章](01_problem-definition.md) ｜ 下一篇：[第 3 章](03_array-geometry.md) · 数学预备：[第 0 章关卡 1B](00_math-foundations.md#sec-0-2)

---

## 2. 基础：声音到达阵列时发生了什么

> **章首导航**
> - **按基础直跳**：**零基础读者**请先听下方 30 秒 G03 实录，再按主线精读 §2.1～§2.6（标 `[★★ 进阶选读]` 的 §2.4.4、§2.5.3、§2.5.4 与 §2.7 首遍均可跳过）；**语音 / DSP 邻域工程师**可直跳 [§2.3.3 灵魂门槛 1（为何必须共轭转置）](#sec-2-3-3)、[§2.5.1 STFT/WOLA/COLA 唯一规范](#sec-2-5-1) 与 [§2.5.5 真实 16 麦河流实测](#sec-2-5-5)。
> - **三档参考耗时**：速览 **25 分钟**（听 G03/R01 + 抓两道全书统一定义与灵魂门槛 1）｜ 精读 **75 分钟**（手算远近场、导向共轭与 STFT 网格）｜ 动手 **110 分钟**（跑通 Toy 02 与基础习题）。
> - **跨章接力棒**：承接[第 1 章](01_problem-definition.md)的四麦对齐直觉与[第 0 章关卡 1B](00_math-foundations.md#sec-0-2)的复相量预备；本章确立全书两项唯一基准——**远近场分界 $r_F=2D^2/\lambda$** 与 **STFT/WOLA/COLA（统一 `[k,\ell]` 下标）**，打通导向矢量共轭 $\vec w^H\vec a=1$；下一站[第 3 章](03_array-geometry.md)将把模型落到 1D/2D/3D 几何排布与空间混叠打假。

### 开篇 30 秒实听：半个采样点的时延差，耳朵能听出来吗？

阵列算法把声源方向编码在微秒级的到达时间差里。调低音量，对比下面两段来自**真实音频听诊室 G03** 的 16 kHz 普通话女声实录——两段同组共增益，且都只延迟了恰好 **0.5 个采样点（31.25 μs）**，数据署名与许可见[听诊室数据说明](../assets/real_audio_clinic/NOTICE.txt)：

| 试听音频（G03 · 同组共增益） | 4～7.5 kHz 高频能量变化 | 听感与机理 |
|---|---:|---|
| 1. [半采样线性插值（唇齿音发闷）](../assets/real_audio_clinic/audio/g03_half_sample_linear.wav) | **`-6.35 dB`** | 相邻两点简单平均施加 $\cos(\pi f/f_s)$ 低通滚降，女声齿音与空气感明显变暗 |
| 2. [加窗 Sinc 分数时延（清脆透明）](../assets/real_audio_clinic/audio/g03_half_sample_sinc.wav) | `-0.03 dB` | 31 抽头加窗 Sinc 实现同样 $0.5$ 点延迟，全频带幅度平坦、齿音还原如初 |

仅仅半个采样点，用错插值就能把高频齿音抹掉超过 $6\ \mathrm{dB}$！这正是本章要花力气把时延、相位、房间混响与 STFT 建模讲透的原因：底层物理账本算准了，后续定位、波束和去混响才不会从根上跑偏。

<a name="sec-2-1"></a>

### 2.1 核心事实：同一声音，到达各麦克风有先有后

麦克风阵列能够辨别方向、增强语音，物理起点只有一个事实：同一个声源发出的声波到达不同麦克风时存在微小的路程差。本章沿着“几何路程差 → 远近场分界 → 频域导向矢量与共轭锁芯 → 房间混响 → STFT 与空间协方差 → DSB 手电筒方向图入门”的主线展开。

<a name="sec-2-1-1"></a>

#### 2.1.1 先固定坐标与时差的正负

本书算例统一取室温干空气声速 $c\approx 343\ \mathrm{m/s}$（温湿度修正见 [Cramer，JASA 1993](https://doi.org/10.1121/1.405827)）。推导阵列公式最容易出错的是正负号，动笔前先钉死一套全书统一的几何约定：

- 麦 1 放在原点 $x=0$，麦 2 放在 $x=d>0$；
- 垂直于两麦连线的**正横方向（broadside）**定为 $\theta=0^\circ$，正角从 $+y$ 轴顺时针偏向 $+x$ 轴（偏向麦 2）；沿两麦连线的**端射方向（endfire）**对应 $\theta=\pm 90^\circ$；
- 单位向量 $\vec u(\theta)=[\sin\theta,\cos\theta]^\top$ 从阵列**指向声源**（声波传播方向为 $-\vec u(\theta)$）；两麦有向**到达时间差（TDOA）**统一记为 $\tau_{ij}=t_i-t_j$。

当声源位于正角方向（$\theta>0^\circ$）时，麦 2 更靠近声源，波前先到麦 2、后到麦 1（$t_2<t_1$）。在平面波近似下，麦 1 比麦 2 多走的直线路程为直角三角形对边 $d\sin\theta$，除以声速 $c$ 便得到带符号时差：

$$
\tau_{12} = t_1 - t_2 = \frac{d\sin\theta}{c}, \qquad
\tau_{21} = t_2 - t_1 = -\frac{d\sin\theta}{c}.
$$

记住这句贯穿全书的六字口诀：**“近 → 早（$\tau<0$） → 超前（$+\phi$）”**——哪只麦离声源更近，声波就更早到（相对参考麦时延为负），进入频域后对应的相位就超前（正相移）。部分文献从阵列轴线起算角度（写作 $d\cos\theta/c$），跨文献对照公式前需先核对零点与正方向。

![图2 时延的几何来源与角度约定](../figures/fig02_dsin_geometry.png)

读图 2 按三幅子图依次核对：`(a)` 斜入射平面波先过麦 2，再多走红色对边 $d\sin\theta$ 才到麦 1，故 $\tau_{12}>0$、$\tau_{21}<0$；`(b)` 正横入射（$\theta=0^\circ$）波前同时压过两麦，$\tau_{12}=0$；`(c)` 正端射入射（$\theta=90^\circ$）路程差拉满整个麦距 $d$，时差达到最大极值 $d/c$（$d=4\ \mathrm{cm}$ 时约 $116.6\ \mu\mathrm{s}$）。

<a name="sec-2-1-2"></a>

#### 2.1.2 采样、同步与声速失配

数字系统以离散采样间隔记录波形。在 $16\ \mathrm{kHz}$ 下，相邻两点间隔 $62.5\ \mu\mathrm{s}$，声音已飞过约 $2.14\ \mathrm{cm}$——间距 $4\ \mathrm{cm}$ 双麦的最大物理时差（$116.6\ \mu\mathrm{s}$）还不到两个采样点。

因此工程定位必须采用**亚采样 TDOA 估计**（详见[第 4 章 §4.2](04_doa-estimation.md#sec-4-2)），而时域补偿分数延迟必须使用加窗 Sinc 等全通分数滤波器，不能用相邻两点线性平均。正如开篇 G03 实录所示，两点平均会在 $4\ \mathrm{kHz}$ 吃掉 $-3.01\ \mathrm{dB}$，并把双麦零陷从 $-48.66\ \mathrm{dB}$ 恶化到 $-10.67\ \mathrm{dB}$（详见 [E02-20](#e02-20)）。

另外两类硬件与环境偏差同样会污染时差。第一是**时钟同步**：跨设备独立晶振即便只有 $50\ \mathrm{ppm}$ 频偏，运行 $1$ 小时就会漂出 $0.18\ \mathrm{s}$，比微秒级声学时差大三个数量级（详见[第 10 章 §10.2](10_engineering-practice.md#sec-10-2)）。

第二是**声速失配**：在 $0\ ^\circ\mathrm{C}$ 干空气中真实声速约 $331\ \mathrm{m/s}$，若算法仍按 $343\ \mathrm{m/s}$ 反算 $\theta=60^\circ$ 的来波，会算出 $\hat\theta=\arcsin\!\bigl(\frac{343}{331}\sin 60^\circ\bigr)\approx 63.8^\circ$，产生 $+3.8^\circ$ 的系统性偏折。

<a name="sec-2-2"></a>

### 2.2 近场与远场（全书唯一判断基准）

<a name="sec-2-2-1"></a>

#### 2.2.1 球面波与平面波各省略了什么

点声源在自由空间激发出同心球面波。每秒辐射的声功率 $W$ 均匀摊在半径 $r$ 的球面 $4\pi r^2$ 上，声强按 $1/r^2$ 衰减，声压幅度随之按 $1/r$ 衰减（距离翻倍声压级降 $6.02\ \mathrm{dB}$）。三维球对称波动方程的外行通解简洁地打包了几何衰减与传播延迟：

$$
p(r,t) = \frac{A}{r}\,s_0\!\left(t - \frac{r}{c}\right).
$$

据此按声源距离与阵列孔径的相对大小，全书统一分为两档建模：

- **近场模型**：波前保持明显球面弯曲，各麦到声源的距离不同，信号在**到达时间和 $1/r$ 幅度上都有差别**；
- **远场模型**：截取到阵列局部的一小片球面近似平坦，各麦幅度近似相等，差异只剩由方向决定的**线性时延**。

<a name="sec-2-2-2"></a>

#### 2.2.2 全书唯一远近场分界：$r_F = 2D^2/\lambda$ 与三条件核对

> **全书统一定义（远近场分界）**：全书其余各章讨论远场平面波近似时，统一引用本节的夫琅禾费距离 $r_F=2D^2/\lambda$ 与三条件联合核对表，不再重复推导。

考虑孔径为 $D$、中心对称的阵列（半孔径 $a=D/2$），点声源位于法线上距中心 $r$ 处。球面波到达最远边缘阵元比中心多走了 $\Delta r = \sqrt{r^2+a^2}-r$。在 $r\gg a$ 下套用一阶泰勒展开 $\sqrt{1+x}\approx 1+x/2$（近远场速查见[第 0 章 §0.2.1](00_math-foundations.md#sec-0-2-1)）：

$$
\Delta r = r\!\left(\sqrt{1+(a/r)^2}-1\right) \approx \frac{a^2}{2r}.
$$

工程上以波前相位误差不超过 $\pi/8 = 22.5^\circ$ 作为平坦容限，即路程差 $\Delta r \le \lambda/16$，对应常规两路叠加幅度损耗仅 $0.17\ \mathrm{dB}$。将 $a=D/2$ 代入该条件，便导出经典的**夫琅禾费（Fraunhofer）远场距离**：

$$
\frac{a^2}{2r} \le \frac{\lambda}{16}
\quad\Longrightarrow\quad
r \ge \frac{8a^2}{\lambda} = \frac{2D^2}{\lambda} \triangleq r_F.
$$

如果阵列参考点不在中心，直接用参考点到最远阵元的距离 $a$ 按 $8a^2/\lambda$ 核算；自适应深零陷算法对相位更敏感，所需距离还会大于 $r_F$。**使用远场模型前，必须按最高工作频率同步核对三把尺子**：

| 核对维度 | 远场判据 | 典型失效反例 |
|---|---|---|
| **波前相位曲率** | $r \ge r_F = 2D^2/\lambda$ | $D=1.26\ \mathrm{m}$ 大型会议线阵在 $1\ \mathrm{kHz}$ 下 $r_F\approx 9.26\ \mathrm{m}$，普通会议室全程处于近场 |
| **距离孔径比与幅度** | $r \gg D$ 且 $r_{\max}/r_{\min}\approx 1$ | $D=7\ \mathrm{cm}$ 小圆阵在 $1\ \mathrm{kHz}$ 下 $r_F$ 仅 $2.86\ \mathrm{cm}$，但贴嘴 $3\ \mathrm{cm}$ 时 $1/r_m$ 幅度差巨大，绝非远场 |
| **反应近场与近讲效应** | $\kappa r = 2\pi r/\lambda \gg 1$（波数 $\kappa=2\pi/\lambda=2\pi f/c$） | 贴嘴 $r=3\ \mathrm{cm}$ 发 $150\ \mathrm{Hz}$ 低音时，$\kappa r\approx 0.082$，按 $1/r^2$ 衰减的近场声压梯度比远场行波大 $1/(\kappa r)\approx 12.1$ 倍（$+21.7\ \mathrm{dB}$），引发近讲低频轰鸣 |

![图3 近场与远场声场模型](../figures/fig03_near_far_field.png)

图 3 直观对比了两类波前：`(a)` 近场点声源激发弯曲球面弧，各麦既有非线性曲率时差又有 $1/r_m$ 幅度差；`(b)` 远场波前在阵列局部拉平为平行直线，各路等幅，只剩方向决定的线性时差。含 $1/r_m$ 与二阶曲率的完整近场数学模型集中安排在本章末尾的 `[★★ 进阶选读]` [§2.7](#sec-2-7)。

<a name="sec-2-3"></a>

### 2.3 信号模型：把“声音有先有后”写成数学

本节沿用全书排版习惯：标量用斜体（$s,\tau,f$，单频谱记 $X(f)$），列向量带箭头（$\vec x,\vec a,\vec w$），矩阵用正粗体（$\mathbf R,\mathbf I$），虚数单位用正体 $\mathrm{j}$，实转置用 $^\top$、共轭转置用 $^H$（全表见[附录 A](16_appendix-symbols-math.md#sec-16-1)）。我们分三步把几何时差写成频域向量模型，并彻底攻克全书第一道核心认知门槛——**为什么必须用共轭转置 $\vec w^H\vec a = 1$**。

<a name="sec-2-3-1"></a>

#### 2.3.1 时域：每个麦克风的相对时移

在远场自由场单声源条件下，设第 $m$ 只麦克风（$m=1,\dots,M$）坐标为 $\vec r_m$，以麦 1 为参考。位移向量 $\vec r_m-\vec r_1$ 在指向声源的单位向量 $\vec u$ 上的投影 $(\vec r_m-\vec r_1)^\top\vec u$ 量出第 $m$ 麦比麦 1 “朝声源探出去”了多少米；探出越多、声波越早到，故相对时延带负号：

$$
\tau_{m1} = -\frac{(\vec r_m-\vec r_1)^\top\vec u}{c}, \qquad
x_m(t) = s(t - \tau_{m1}) + v_m(t).
$$

其中 $s(t)$ 是参考麦 1 处的直达目标波形（已吸收声源到麦 1 的公共时延与衰减），$v_m(t)$ 为第 $m$ 路加性噪声，且参考麦自身恒有 $\tau_{11}=0$。在时域里，方向信息 $\tau_{m1}$ 被锁在未知波形 $s(t-\tau_{m1})$ 的自变量括号里；一旦变换到频域，时移就会跳出括号变成复数乘法。

<a name="sec-2-3-2"></a>

#### 2.3.2 频域：用变量代换得到相位因子

本书统一采用前向连续傅里叶核 $e^{-\mathrm{j}2\pi ft}$（详见[第 0 章 §0.2.2 式(0-5)](00_math-foundations.md#sec-0-2-2)）。对延迟 $\tau_m$ 的信号 $s(t-\tau_m)$ 做积分变量代换 $u=t-\tau_m$（$\mathrm{d}t=\mathrm{d}u$）：

$$
\mathcal{F}\{s(t-\tau_m)\}
= \int_{-\infty}^{\infty}s(u)\,e^{-\mathrm{j}2\pi f(u+\tau_m)}\,\mathrm{d}u
= e^{-\mathrm{j}2\pi f\tau_m}\,S(f).
$$

核对六字口诀**“近 → 早（$\tau<0$） → 超前（$+\phi$）”**：晚到（$\tau_m>0$）对应负相位滞后（相量顺时针旋转），早到（$\tau_m<0$）负负得正、对应正相位超前（逆时针旋转）。单位圆上模长恒为 $1$ 的因子 $e^{-\mathrm{j}2\pi f\tau_m}$ 只转动相位、不改幅度；延迟恰满一个周期 $\tau=1/f$ 时相位转满 $-2\pi$ 回到原点。

![图4 时延为什么变成复数相位](../figures/fig04_delay_phase.png)

图 4 用 $d=4\ \mathrm{cm}$ 双麦端射时差 $\tau=d/c\approx 0.1166\ \mathrm{ms}$ 串起三件事：`(a)` 正时延把 $1\ \mathrm{kHz}$ 波形向右推迟；`(b)` 在复平面里化作顺时针旋转 $42^\circ$ 的单位相量；`(c)` 跨频扫描时未缠绕相位 $\phi(f)=-2\pi f\tau$ 是一条过原点的直线（斜率 $-41.98^\circ/\mathrm{kHz}$），这正是第 4 章 GCC-PHAT 估计时延的物理基石。

<a name="sec-2-3-3"></a>

#### 2.3.3 多通道导向矢量与灵魂门槛 1：为何必须用 $\vec w^H\vec a = 1$

把 $M$ 个通道在频率 $f$ 处的方程 $X_m(f)=e^{-\mathrm{j}2\pi f\tau_{m1}(\theta)}S(f)+V_m(f)$ 竖排成列向量，省去显式频点 $(f)$ 并用 $s$ 记该频点标量源谱，就得到全书出镜率最高的窄带远场观测模型：

$$\vec{x} = \vec{a}(\theta)\,s + \vec{v}.\tag{2-1}$$

其中 $\vec x,\vec v\in\mathbb{C}^{M\times 1}$ 为观测与噪声列向量，$s\in\mathbb{C}$ 为参考麦源谱，$\vec a(\theta)\in\mathbb{C}^{M\times 1}$ 为**导向矢量（steering vector）**，第 $m$ 个分量为 $a_m(f,\theta)=e^{-\mathrm{j}2\pi f\tau_{m1}(\theta)}=e^{+\mathrm{j}\kappa(\vec r_m-\vec r_1)^\top\vec u(\theta)}$。

式中波数定义为 $\kappa=2\pi/\lambda=2\pi f/c$，麦 1 恒有 $a_1=1$，且各分量单位模长满足 $\|\vec a\|_2^2=M$。

**快速验算（3 麦 ULA）**：麦 1～3 位于 $x=0,0.04,0.08\ \mathrm{m}$，声源在 $\theta=+30^\circ$、$f=1\ \mathrm{kHz}$。麦 2、麦 3 分别早到 $\tau_{21}=-58.31\ \mu\mathrm{s}$、$\tau_{31}=-116.62\ \mu\mathrm{s}$，相邻相位增量 $+20.99^\circ$（$+0.3664\ \mathrm{rad}$），得 $\vec a(1\ \mathrm{kHz},30^\circ)=[1,\,e^{+\mathrm{j}0.3664},\,e^{+\mathrm{j}0.7327}]^\top$。

---

**灵魂门槛 1：为什么先存同号 $\vec w$ 再用 $^H$ 反手插锁芯，且目标必须钉死 $1+0\mathrm{j}$？**

初学阵列信号处理，几乎所有人都会在频域线性滤波 $y = \vec w^H \vec x$ 这一行卡壳两个问题：**第一，既然要抵消导向矢量 $\vec a$ 的相位，为什么不直接存个反号权重再做普通点乘 $\vec w^\top\vec x$，非要拐弯先存同号 $\vec w$ 再多写一个共轭转置 $^H$？第二，只要目标不缩水，让 $|\vec w^H\vec a|=1$ 不就行了吗，为什么教科书非要把无失真约束钉死成纯实数 $\vec w^H\vec a = 1 + 0\mathrm{j}$？**

把这两个问题一次讲透，后面第 4、5、8 章的复数矩阵就彻底通畅了：

1. **为什么先存同号 $\vec w$ 再用 $^H$“反手插锁芯”？** 把目标来波在各麦印下的相位指纹 $\vec a$ 想象成一把凹凸起伏的**锁芯**。按照线性代数和复内积的统一规矩，我们把空间滤波器的模板 $\vec w$ 也按**完全相同的正方向**存下来——例如最基础的延迟求和直接令 $\vec w = \frac{1}{M}\vec a$，使模板与来波同向，便于和协方差矩阵 $\mathbf R=\mathbb{E}[\vec x\vec x^H]$ 的共轭几何对齐；等到真正开锁提取语音时，写下厄米内积 $\vec w^H \vec x = \sum_{m=1}^M w_m^* X_m$，共轭符号 $*$ 自动把每个齿的相位取反，**反手插进锁芯把所有通道拧回同一条 $0^\circ$ 起跑线**。
2. **如果写代码漏掉 `.conj()`（误算 $\vec w^\top \vec a$），会发生什么？** 不仅拧不平，还会把原本的相位差**加倍错开**！在刚好相差 $90^\circ$ 的频点上，两路信号会被活生生拧成 $180^\circ$ 反相，**直接把目标语音彻底杀光**！
3. **为什么必须钉死纯实数 $1 + 0\mathrm{j}$，而不能只保模长 $|\vec w^H\vec a|=1$？** 语音是由几十个频率同时发声拼成的宽带脉冲波形。如果波束输出满足 $\vec w^H\vec a(f) = e^{+\mathrm{j}\pi/2} = \mathrm{j}$（虽然每个频点的模长都是 $1$、频谱能量丝毫未损），但它给全频带强行糊上了一个恒定的 $+90^\circ$ 歪相——对不同频率，恒定 $90^\circ$ 对应完全不同的时间平移（低频移得多、高频移得少），原本整齐咬合的谐波尖峰瞬间散架崩塌，波形严重畸变！

先看下面这张三联相量表盘图，把这三种结局一眼钉牢（窄屏设备可点击[查看图 186 原图](../figures/fig186_steering_conjugate_phasors.png)）：

![图186：导向矢量为什么要取共轭 w^H a？三联相量表盘与宽带脉冲波形对照](../figures/fig186_steering_conjugate_phasors.png)

**30 秒纸笔口算（$\vec a=[1,\mathrm{j}]^\top$ 漏共轭直接自杀）**：取 2 麦阵列在 $d=\lambda/2$、$\theta=+30^\circ$ 处，相邻相位差恰好为 $\pi\sin 30^\circ = +\pi/2$（即 $e^{+\mathrm{j}\pi/2}=\mathrm{j}$），故导向矢量 $\vec a=[1,\mathrm{j}]^\top$，同向等权模板 $\vec w=\tfrac{1}{2}\vec a=[0.5,\,0.5\mathrm{j}]^\top$：

- **正确共轭转置（$\vec w^H\vec a$，对应图 186(a)）**：把 $\vec w$ 虚部反号得 $\vec w^H=[0.5,\,-0.5\mathrm{j}]$，两支箭头首尾相接指着正实轴：

  $$
  \vec w^H\vec a = 0.5\cdot 1 + (-0.5\mathrm{j})(\mathrm{j}) = 0.5 - 0.5\mathrm{j}^2 = 0.5 + 0.5 = \mathbf{1 + 0\mathrm{j}} \quad (0\ \mathrm{dB}\ \text{精准保真}).
  $$

- **漏写共轭（$\vec w^\top\vec a$，对应图 186(b)）**：两支箭头一右一左精准打架，目标瞬间归零自杀：

  $$
  \vec w^\top\vec a = 0.5\cdot 1 + (0.5\mathrm{j})(\mathrm{j}) = 0.5 + 0.5\mathrm{j}^2 = 0.5 - 0.5 = \mathbf{0} \quad (-\infty\ \mathrm{dB}\ \text{完全自消}).
  $$

- **只保模长歪相 $+90^\circ$（对应图 186(c)）**：虽然幅值谱 $|H(f)|\equiv 1$ 毫无衰减，但 4 谐波人声脉冲的清脆尖峰彻底塌陷变形。

**10 行即贴即跑 Python 验证**：把下面 10 行纯 NumPy 代码粘进终端即可亲手复现上述三联结局：

```python
import numpy as np
a = np.array([1.0, 1.0j])                     # 2 麦 90° 相差导向矢量
w = 0.5 * a                                   # 同向等权模板 w = a / M
print("正确 w^H a =", np.vdot(w, a))           # (1+0j) -> 0.00 dB 精准保真
print("漏共轭 w^T a =", np.dot(w, a))          # 0j     -> -inf dB 直接自杀
t = np.linspace(0, 0.004, 600, endpoint=False)
s = sum((1/k)*np.cos(2*np.pi*500*k*t) for k in (1, 2, 3, 5))
s_warp = sum((1/k)*np.cos(2*np.pi*500*k*t + np.pi/2) for k in (1, 2, 3, 5))
nmse_db = 10*np.log10(np.mean((s_warp - s)**2) / np.mean(s**2))
print(f"等模歪相 +90° 波形相对误差 NMSE = {nmse_db:+.2f} dB")  # +3.01 dB 严重畸变
```

**动手实验（微玩具 Toy 02）**：运行 [Toy 02 导向矢量共轭微玩具](../micro_toys/toy02_steering_conjugate.py) 的正常基线与两种人为破坏模式，实时对照窄带幅值与宽带波形相关系数（追加 `--student` 可做挖空练习）：

```bash
.venv/bin/python micro_toys/toy02_steering_conjugate.py --mode baseline
.venv/bin/python micro_toys/toy02_steering_conjugate.py --break drop_conj
.venv/bin/python micro_toys/toy02_steering_conjugate.py --break phase_warp
.venv/bin/python micro_toys/toy02_steering_conjugate.py --verify
```

> **单元 A 自检（§2.1～2.3）**：① 牢记“近 → 早（$\tau<0$） → 超前（$+\phi$）”；② 远近场看 $r_F=2D^2/\lambda$、$r/D$ 与 $1/r_m$ 三条件；③ 永远用共轭内积 $\vec w^H\vec x$ 反手拧平相位，并把目标约束钉死在纯实数 $1+0\mathrm{j}$。

<a name="sec-2-4"></a>

### 2.4 房间声学：混响到底是怎么来的

真实房间里，麦克风除直达声外还会陆续收到墙面、地板和天花板弹回来的无数条反射波。本节用三个物理量刻画室内声场：**房间脉冲响应（RIR）**描述反射路径，**混响时间（$T_{60}$）**描述尾音衰减快慢，**直达混响比（DRR）**与**临界距离（$d_c$）**衡量直达声与混响谁占上风。

<a name="sec-2-4-1"></a>

#### 2.4.1 房间脉冲响应与早晚反射

当房间与声源、麦克风位置固定时，声学通道近似为**线性时不变（LTI）系统**。它在 $n=0$ 时刻对单位冲激 $\delta[n]$ 产生的整段直达加回声响应称为**房间脉冲响应（RIR）** $h_m[q]$（长度 $Q$）。利用线性叠加与时不变平移，声源激励 $u[n]$ 在第 $m$ 麦录得的波形写成离散线性卷积：

$$\begin{aligned}
x_m[n]&=\sum_{q=0}^{Q-1}h_m[q]\,u[n-q]+v_m[n].
\end{aligned}\tag{2-2}$$

每个非零抽头 $h_m[q]$ 都代表一条延迟 $q$ 点、幅度为 $h_m[q]$ 的反射路径；当房间全吸声只剩单一非零直达抽头时，式(2-2)自动退化回自由场式(2-1)（手算 6 点卷积见 [E02-13](#e02-13)）。按到达先后，一条典型室内 RIR 分为三段（对照图 92 与图 5）：

1. **直达声**：沿最短直线先到，携带真实几何方向；
2. **早期反射**：紧跟直达声约 $50$～$80\ \mathrm{ms}$ 内的稀疏镜面反射（图 92(a) 画出墙外一阶与二阶镜像虚源），与直达声高度相干，常把双麦相位斜率拉偏；
3. **晚期混响**：多次反射交织成的指数衰减稠密尾音——空间上常近似为四面八方均匀入射的弥散声场，时间上仍保留跨帧线性相关性（第 7 章 WPE 去混响正是靠这种跨帧可预测性剥离晚期尾音）。

![图92：镜像源法（ISM）虚拟声源几何与房间脉冲响应三段解剖](../figures/fig92_ism_rir_anatomy.png)

![图5 房间声学基础](../figures/fig05_room_acoustics.png)

图 92 将“矩形房间一阶/二阶镜像虚源”与“直达—早期—晚期三段 RIR 结构”一一对应；图 5 进一步把脉冲波形 `(a)`、单调下降的能量衰减曲线 `(b)` 与随距离跌落的直达混响比 `(c)` 放进同一套定量坐标。

<a name="sec-2-4-2"></a>

#### 2.4.2 混响时间：从吸声量算衰减

声源停止发声后，室内声能衰减 $60\ \mathrm{dB}$（剩余能量降为初始值百万分之一 $10^{-6}$）所需时间称为**混响时间 $T_{60}$**（实测规范见 [ISO 3382-2:2008](https://www.iso.org/standard/36201.html)）。在弱吸收各向同性扩散场下，声线在体积 $V$、总内表面积 $S$、等效吸声面积 $A=\sum_i \alpha_i S_i$（平均吸声系数 $\bar\alpha=A/S$）的房间里，每秒撞墙率 $cS/(4V)$ 乘以每次吸收比例 $\bar\alpha$ 给出声能衰减率 $cA/(4V)$，令 $e^{-\frac{cA}{4V}T_{60}}=10^{-6}$ 并代入 $c=343\ \mathrm{m/s}$，整理可得经典的**赛宾（Sabine）公式**：

$$\begin{aligned}
T_{60} &= \frac{24\ln 10}{c}\frac{V}{A} \approx 0.161\,\frac{V}{A}\ \text{(s)}.
\end{aligned}\tag{2-3}$$

当室内铺设强吸声材料（$\bar\alpha$ 较大）时，每次撞墙剩余 $(1-\bar\alpha)$ 导出更贴合强吸声的**艾林（Eyring）公式** $T_{60}\approx\frac{-0.161V}{S\ln(1-\bar\alpha)}$（因 $\ln(1-\bar\alpha)<0$，负负得正；$\bar\alpha\to 0$ 时自动退化回赛宾公式）。若顶地强吸声而四面玻璃全反射（三轴吸声极不均匀），可改用面积加权的 Fitzroy 修正（详见[数学工具箱 M-12](../deep-dives/math-toolbox.md#card-m12)）。

<a name="sec-2-4-3"></a>

#### 2.4.3 直达混响比与临界距离

$T_{60}$ 只说尾音多长，**直达混响比（DRR）**才回答麦克风处直达声能量 $E_d$ 与混响能量 $E_r$ 谁更强：$\mathrm{DRR}=10\log_{10}(E_d/E_r)$。直达声强按 $1/(4\pi r^2)$ 衰减，稳态扩散混响能量密度 $E_r=4W/(cA)$ 在室内近似均匀；令两者相等（$\mathrm{DRR}=0\ \mathrm{dB}$）并代入式(2-3)，就得到**临界距离（critical distance）** $d_c$（若声源朝正前方辐射指向性因子为 $Q_{\mathrm{dir}}$，全向源取 $Q_{\mathrm{dir}}=1$）：

$$d_c\approx 0.057\sqrt{\frac{Q_{\mathrm{dir}}\,V}{T_{60}}}\ \text{(m)}.\tag{2-4}$$

拿一间 $5\ \mathrm{m}\times 4\ \mathrm{m}\times 2.8\ \mathrm{m}$ 的典型客厅或小会议室核算，其体积 $V=56\ \mathrm{m^3}$、总内表面积 $S=90.4\ \mathrm{m^2}$、等效吸声面积 $A=18\ \mathrm{m^2}$。由此算出赛宾 $T_{60}\approx 0.50\ \mathrm{s}$（艾林 $0.45\ \mathrm{s}$）；全向声源（$Q_{\mathrm{dir}}=1$）的临界距离仅 **$d_c\approx 0.60\ \mathrm{m}$**，带指向性人声（$Q_{\mathrm{dir}}=4$）翻倍至 **$1.20\ \mathrm{m}$**。

一旦说话人退到 3 米外，混响能量已是直达声的数倍以上。注意 $T_{60}$ 与 DRR 可以独立变化：同一间 $T_{60}=0.6\ \mathrm{s}$ 的房间里，走近麦克风让 DRR 升高 $6\ \mathrm{dB}$，尾音斜率不变，但听感会立刻干爽许多（三组不同 $(T_{60},\mathrm{DRR})$ 配置的数值与衰减对比分析见 [E02-11](#e02-11)）。

此外，扩散场假设存在低频下界——**施罗德频率（Schroeder frequency）** $f_{\mathrm{Sch}}\approx 2000\sqrt{T_{60}/V}\ \mathrm{(Hz)}$（[Schroeder，JASA 1996](https://doi.org/10.1121/1.414868)）。上述 $56\ \mathrm{m^3}$ 房间的 $f_{\mathrm{Sch}}\approx 189\ \mathrm{Hz}$（小车厢可达 $300$～$500\ \mathrm{Hz}$），低于此频由离散驻波主导，不宜套用各向同性扩散模型。

从单条实测 RIR 提取 $T_{60}$ 时，标准工具是 **Schroeder 反向能量积分**（[Schroeder，1965](https://doi.org/10.1121/1.1909343)）：从时刻 $t\ge t_0$ 向后积分剩余能量 $E_{\mathrm{rem}}(t)=\int_t^\infty h^2(\tau)\,\mathrm{d}\tau$，再相对总能量取分贝 $D(t)=10\log_{10}[E_{\mathrm{rem}}(t)/E_{\mathrm{rem}}(t_0)]$（离散求和与复算见 [E02-11](#e02-11) 及[独立题解](../solutions/exercises/ch02.md#e02-11)）。

因为真实录音常在跌满 $60\ \mathrm{dB}$ 前撞上水平噪声底，标准做法（ISO 3382-2）取中间线性段 $-5$～$-25\ \mathrm{dB}$ 的耗时乘以 $3$，外推为等效 $60\ \mathrm{dB}$ 混响时间，称为 **$T_{20}$**（不是“降 20 dB 的时间”！同理 $T_{30}$ 取 $-5$～$-35\ \mathrm{dB}$ 乘以 $2$）。

![图136：Schroeder 逆积分 T60/T20 衰减与临界距离 dc 对照](../figures/fig136_schroeder_t60_critical_dist.png)

读图 136 时左右对照：左图 `(a)` 展示如何避开末尾底噪拐点、用 $-5$～$-25\ \mathrm{dB}$ 的 $T_{20}$ 直线段稳健外推出 $T_{60}\approx 0.50\ \mathrm{s}$；右图 `(b)` 直观标出 $1/r^2$ 直达声线与稳态混响坪 $E_r$ 的交点——全向源 $Q_{\mathrm{dir}}=1$ 在 $d_c=0.60\ \mathrm{m}$ 交汇，指向源 $Q_{\mathrm{dir}}=4$ 将临界距离外推至 $d_c=1.20\ \mathrm{m}$，越过交点便进入混响主导区（$\mathrm{DRR}<0$）。

<a name="sec-2-4-4"></a>

#### 2.4.4 仿真与实测房间脉冲响应 [★★ 进阶选读]

> **选读导引**：首遍只需记住“仿真用镜像源法 ISM、实测用指数扫频 ESS”即可直赴 [§2.5](#sec-2-5)。

- **镜像声源法（ISM）仿真**（[Allen 与 Berkley，1979](https://doi.org/10.1121/1.382599)）：如图 92(a) 把每次墙面镜面反射等效为墙外虚拟声源辐射，开源库 `pyroomacoustics` 提供现成实现。配置时注意区分墙面**能量吸声系数** $\alpha$ 与**声压反射系数** $\beta=\sqrt{1-\alpha}$，生成后仍应重算 Schroeder 曲线核验实测 $T_{60}$。
- **指数正弦扫频（ESS）实测**（[Farina，AES 2000](https://www.angelofarina.it/Public/papers/134-AES00.PDF)）：在时长 $T_s$ 内令瞬时频率从 $f_1$ 指数扫至 $f_2$（$f(t)=f_1 e^{t/L_s}$，$L_s=T_s/\ln(f_2/f_1)$）。因为第 $k$ 阶扬声器非线性谐波满足 $k\,f(t)=f(t+L_s\ln k)$，与反褶加权逆滤波器反卷积后，各阶谐波失真脉冲自动提前落在线性主脉冲左侧 $-L_s\ln k$ 处，与真实 RIR 干净剥离（手算与 16 kHz 音频实测见 [E02-17](#e02-17)）。

<a name="sec-2-5"></a>

### 2.5 数据怎么组织：STFT、WOLA/COLA 与空间协方差（全书唯一基准）

> **全书统一定义（STFT / WOLA / COLA）**：全书所有章节的短时傅里叶变换下标统一记为 **`[k,\ell]`**（$k$ 为频点号、$\ell$ 为帧号），前向分析、COLA 叠瓦、WOLA 合成与 MTF/CTF 边界均以本节为唯一定义源。

<a name="sec-2-5-1"></a>

#### 2.5.1 从波形到 $[k,\ell]$ 积木墙：STFT、COLA 与 MTF 边界

语音是宽带非平稳信号，**短时傅里叶变换（STFT）**把每路一维波形铺成一张二维**积木墙（乐谱五线谱）**：横轴是时间帧号 $\ell$，纵轴是频点序号 $k$，每块小积木 $X_m[k,\ell]\in\mathbb{C}$ 同时记录该时频格的响度（模长）与决定声源方向的跨麦到达差（相位）。

语音增强与波束常用 $32\ \mathrm{ms}$ 窗长配 $8\ \mathrm{ms}$ 帧移（$75\%$ 重叠）；ASR 前端常用 $25\ \mathrm{ms}$ 配 $10\ \mathrm{ms}$。设实分析窗 $g[q]$ 长 $N_w$ 点、帧移 $H$ 点、FFT 长度 $N\ge N_w$（本书前向 FFT 不除以 $N$），则前向分析式写为：

$$\begin{aligned}
z_{m,\ell}[q]&=x_m[\ell H+q]\,g[q],\\
X_m[k,\ell]&=\sum_{q=0}^{N_w-1}z_{m,\ell}[q]\,
e^{-\mathrm{j}2\pi kq/N},\\
f_k&=\frac{kf_s}{N},\qquad 0\le k\le\lfloor N/2\rfloor.
\end{aligned}\tag{2-5}$$

对实数音频，负频率复谱与正频率共轭对称、无额外信息，故实际存储仅保留单边非负频点 $0\le k\le\lfloor N/2\rfloor$。为了把切碎加窗的短帧在还原时严丝合缝地拼回原波形，分析窗错位叠加后须满足**常数重叠相加（Constant Overlap-Add，COLA）**——即把每一帧的窗曲线像屋顶瓦片一样错位平铺后，叠加总高在有效区拉成一条水平直线。先看图 187 直观建立叠瓦与 `[k,\ell]` 积木直觉（窄屏可[查看原图](../figures/fig187_stft_wola_tiles.png)）：

![图187：STFT 分帧叠瓦（COLA 常数相加）与时频格点 k、l 积木直觉](../figures/fig187_stft_wola_tiles.png)

读图 187 左右呼应：左上 `(a)` 的周期 Hann 窗在 $50\%$ 重叠（$H=N/2$）下叠瓦总和恒等于 `1.00`；左下 `(b)` 加密至 $75\%$ 重叠（$H=N/4$）时叠瓦总和恒等于 `2.00`，帧移更密、能容忍更剧烈的频域修改；右侧 `(c)` 展示每帧 FFT 竖列拼成的 `[k,\ell]` 积木墙，任取红框单块积木 $X_m[k,\ell]$ 就是一个装满幅度与相位的复数。

**快速算例（1 秒 4 麦 STFT 规模）**：取 $f_s=16\ \mathrm{kHz}$、时长 $1\ \mathrm{s}$（$16000$ 点），配 $32\ \mathrm{ms}$ 窗（$N_w=N=512$）与 $8\ \mathrm{ms}$ 帧移（$H=128$，重叠 $75\%$）。不补端点时共有 $\lfloor(16000-512)/128\rfloor+1=122$ 帧（若开启两端补半窗 `center=True` 则为 $126$ 帧，见 [E02-01](#e02-01)）。

单边频点共 $257$ 个，网格步长 $f_s/N=31.25\ \mathrm{Hz}$，整段 1 秒录音展成 $257\times 122=31354$ 个时频格，每格装一个 $4\times 1$ 空间复向量。注意区分两种“补零”：信号首尾补零增加时间帧数，帧内补零（$N>N_w$）只加密频率网格而不缩窄窗主瓣。

**乘性传递函数（MTF）近似与相机快门拖尾边界**：把时域卷积式(2-2)在每个时频格简化为单帧乘法 $X_m[k,\ell]\approx H_m[k]S[k,\ell]+V_m[k,\ell]$，称为 **MTF 近似**。把它想成**相机快门**：若房间回声比一帧 $32\ \mathrm{ms}$ 快门短得多（$N_w\gg Q$），单帧画面拍到的全是当前清晰快照，此时 MTF 准确。

一旦 $500\ \mathrm{ms}$ 混响远超单帧快门，上一拍的能量就会拖尾渗进后面十几帧，而把窗长硬拉到 $2\ \mathrm{s}$ 又会把几十个音节糊成一团并带来 $2\ \mathrm{s}$ 实时卡顿。此时第 6、7 章必须改用沿时间帧跨帧卷积的 **CTF 模型** $X_m[k,\ell]\approx\sum_{p=0}^{P-1}H_m[k,p]S[k,\ell-p]+V_m[k,\ell]$（[Talmon 等，IEEE TASLP 2009](https://doi.org/10.1109/TASL.2008.2009576)）。

![图45 有限窗乘法与完整卷积的三种结果](../figures/fig45_stft_convolution.png)

图 45 用 4 点玩具例演示了有限窗逐帧乘法的误差来源：`(a)` 真实时域线性卷积；`(b)` 4 点 DFT 乘法因循环卷积让延迟样本像“贪吃蛇穿墙”卷回帧头，污染了 $n=1$；`(c)` 帧内补零至 8 点消除了循环折叠，但加窗与卷积不可交换且截窗丢弃拖尾，仍留有偏差（逐帧手算见 [E02-14](#e02-14)）。

<a name="sec-2-5-2"></a>

#### 2.5.2 从多通道快拍到空间协方差矩阵

固定频点 $k$ 与帧号 $\ell$，把 $M$ 只麦克风在 $[k,\ell]$ 上的复谱排成列向量 $\vec x_\ell=\vec x[k,\ell]\in\mathbb{C}^{M\times 1}$，称为一个**快拍（snapshot）**。收集 $L$ 帧快拍求共轭外积平均，便得到样本**空间协方差矩阵**（二阶矩矩阵）：

$$\begin{aligned}
\vec x_\ell&=\vec x[k,\ell],\\
\hat{\mathbf R}_{xx}[k]
&=\frac1L\sum_{\ell=1}^{L}\vec x_\ell\vec x_\ell^H.
\end{aligned}\tag{2-6}$$

与第 1 章标量恒等式 $P_u=V_N+\bar u^2$ 完全同构，未减均值的二阶矩 $\hat{\mathbf R}_{xx}$ 与中心化样本协方差 $\hat{\mathbf C}_L=\frac1L\sum_{\ell=1}^L(\vec x_\ell-\bar{\vec x})(\vec x_\ell-\bar{\vec x})^H$ 满足：

$$\begin{aligned}
\hat{\mathbf C}_L
&=\frac1L\sum_{\ell=1}^{L}
(\vec x_\ell-\bar{\vec x})(\vec x_\ell-\bar{\vec x})^H,\\
\hat{\mathbf R}_{xx}
&=\hat{\mathbf C}_L+\bar{\vec x}\bar{\vec x}^{H}.
\end{aligned}\tag{2-7}$$

**一眼看懂 $M\times M$ 矩阵里装着什么**：拿单帧双麦快拍 $\vec x=[1,2\mathrm{j}]^\top$ 手算外积：

$$
\vec x\vec x^H = \begin{bmatrix}1\\2\mathrm{j}\end{bmatrix}\begin{bmatrix}1 & -2\mathrm{j}\end{bmatrix} = \begin{bmatrix}1 & -2\mathrm{j}\\ 2\mathrm{j} & 4\end{bmatrix}.
$$

记住两条直觉就够打通全书：

- **主对角线（$i=j$）= 单麦自身功率**：永远是非负实数 $|X_m|^2$，记录每只麦克风有多响；
- **非对角线（$i\ne j$）= 跨麦相干与方向相位差**：对称位置互为复共轭（$\mathbf R^H=\mathbf R$，即厄米矩阵）。设两麦目标复谱分别为 $A_\ell e^{\mathrm{j}\psi_\ell}$ 与 $A_\ell e^{\mathrm{j}(\psi_\ell+\phi)}$，其中 $\psi_\ell$ 随说话内容每帧乱跳、$\phi$ 由声源方向锁定不变，交叉项乘积 $X_{2,\ell}X_{1,\ell}^* = A_\ell^2 e^{\mathrm{j}\phi}$ 恰好**把随机语音初相 $\psi_\ell$ 全部约掉**，只留固定方向相位 $\phi$ 沿多帧稳步累积！

![图6 从波形到协方差矩阵](../figures/fig06_stft_cov.png)

读图 6 按 `(a) → (b) → (c)` 串起完整数据流：`(a)` 对波形加窗分帧；`(b)` 拼出语谱图并在白色叉号处取多通道快拍；`(c)` 画出 8 麦均匀线阵空间协方差模值 $|\mathbf R_{xx}|$，对角线装各麦总功率，平行斜线因共享相同物理基线而呈整齐的常对角斜纹（Toeplitz 结构），非对角辐角保存着声源方向信息（至于 `(d)` 如何通过矩阵特征值把强声源方向与底噪基底拆开，将在[第 4 章](04_doa-estimation.md)定位算法与[第 5 章](05_beamforming.md)自适应波束中正式展开）。

实际统计 $\hat{\mathbf R}_{xx}[k]$ 时要防一道硬伤——**快拍数不足导致的秩亏（不可逆）**。式(2-6)是 $L$ 个秩一外积之和，故 $\operatorname{rank}(\hat{\mathbf R}_{xx})\le \min(M,L)$；若 $L<M$（或因相邻帧 $75\%$ 重叠导致有效独立快拍稀缺），矩阵会出现零或极小特征值。工程上常采用**线性收缩估计**，记单通道平均功率 $\bar\sigma_x^2=\operatorname{tr}\hat{\mathbf R}_{xx}/M$、收缩系数 $\rho\in[0,1]$，把样本协方差向各向同性单位阵温和拉近：

$$\begin{aligned}
\hat{\mathbf R}_{\mathrm{shrink}}[k]
&=(1-\rho)\,\hat{\mathbf R}_{xx}[k]
+\rho\,\bar\sigma_x^2\mathbf I.
\end{aligned}\tag{2-8}$$

只要数据非全零且 $\rho>0$，所有特征值都被垫高为严格正值，确保后续求逆数值稳健。此外，理想分解 $\mathbf R_{xx}=\mathbf A\mathbf R_{ss}\mathbf A^H+\sigma^2\mathbf I$ 要求源与噪声互不相关（否则源噪交叉项会抵消信号功率，反例见 [E02-15](#e02-15)）且噪声为空间白噪声。

<a name="sec-2-5-3"></a>

#### 2.5.3 STFT 合成：WOLA、NOLA 与实谱端点 [★★ 进阶选读]

> **选读导引**：首遍只需知道“逆 FFT 后再乘合成窗、错位叠加并按窗平方和归一化（WOLA）即可还原波形”，写底层 STFT 代码时再精读本节。

频域处理完后，对每帧做逆实数 FFT 得 $z_{m,\ell}[q]$，再乘一遍两端归零的平滑合成窗 $g[q]$（平滑修改频谱后相邻帧边缘的接缝），错位叠加到全局时刻 $n$ 并除以窗平方和 $D_g[n]$，这就是**加权重叠相加（Weighted Overlap-Add，WOLA）**：

$$\begin{aligned}
q_\ell&=n-\ell H,\qquad
D_g[n]=\sum_\ell g^2[q_\ell],\\
\hat x_m[n]
&=\frac{1}{D_g[n]}\sum_\ell g[q_\ell]\,z_{m,\ell}[q_\ell].
\end{aligned}\tag{2-9}$$

当频谱未经修改时，$z_{m,\ell}[q_\ell]=x_m[n]g[q_\ell]$ 代入分子恰好约去分母 $D_g[n]$。因此只要每个保留样本位置都严格满足**非零重叠相加（NOLA）**条件 $D_g[n]>0$（实现常加保护阈值 $10^{-12}$），就能精确重构原波形（对照 [SciPy NOLA 文档](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.check_NOLA.html)）。开启两端补半窗 `center=True` 可防止周期 Hann 窗首尾零点吞掉信号端点（检验见 [E02-03](#e02-03)）。

修改单边频谱后逆变换前，还需守住**实谱端点约束**：实信号的直流项（$k=0$）与偶数点 FFT 的奈奎斯特项（$k=N/2$）必须为纯实数；奇数点 FFT 无 Nyquist 点，末频点须保留虚部（手算见 [E02-12](#e02-12)，相邻帧冲突的最小二乘折中见 [E02-18](#e02-18)）。

<a name="sec-2-5-4"></a>

#### 2.5.4 协方差递推：初始化与有效权重 [★★ 进阶选读]

实时流式处理常改用带遗忘因子 $\alpha\in(0,1)$ 与非负帧掩码 $q_\ell\ge 0$ 的**指数移动平均（EMA）**，从零矩阵 $\mathbf S_0=\mathbf 0$、累计权重 $b_0=0$ 出发同步更新：

$$
\mathbf S_\ell = \alpha\,\mathbf S_{\ell-1} + (1-\alpha)\,q_\ell\,\vec x_\ell\vec x_\ell^H, \qquad
b_\ell = \alpha\,b_{\ell-1} + (1-\alpha)\,q_\ell, \qquad
\hat{\mathbf R}_\ell = \frac{\mathbf S_\ell}{b_\ell}.
$$

同步除以 $b_\ell$ 可消除零初始化启动偏小效应（手算见 [E02-05](#e02-05)）；更改帧移 $\Delta t_{\mathrm{upd}}$ 时应按时间常数 $\tau_{\mathrm{ema}}=-\Delta t_{\mathrm{upd}}/\ln\alpha$ 重算 $\alpha$（见 [E02-07](#e02-07)）。若某频点 $b_\ell=0$ 说明无有效观测，应回退上一状态而不要硬加小常数伪造零矩阵；掩码极小时可先按峰值归一化再累加防下溢（见 [E02-06](#e02-06)）。

<a name="sec-2-5-5"></a>

#### 2.5.5 真实录音：交叉项为何不能随意省去

理论常说“平均 $M$ 路把噪声压到 $1/M$”，真实环境里差多少？我们截取公开 [DEMAND 数据库](https://zenodo.org/records/1227121)中 `NRIVER`（16 麦河岸流水声，CC BY-SA 3.0）$16\ \mathrm{kHz}$ 前 $10\ \mathrm{s}$，直接把等权平均功率拆成“仅对角独立预测”与“跨通道交叉项之和”两笔账：

$$
\frac{1}{N_{\mathrm{sig}}}\sum_{n=0}^{N_{\mathrm{sig}}-1}y^2[n]
= \frac{1}{M^2}\sum_{i=1}^{M}R_{ii} + \frac{1}{M^2}\sum_{i\ne j}R_{ij}.
$$

实测结果如下（单位为数字满刻度幅度平方 $\mathrm{FS}^2$，说明见[真实录音记录](../codes/chapters/ch02/real_audio/README.md)）：

| 参与平均的通道 | 仅对角项预测功率 | 保留交叉项的实际平均功率 | 相对仅对角预测的偏差（dB） |
|---|---:|---:|---:|
| 通道 1～2（$M=2$） | $5.653\times10^{-6}$ | $6.684\times10^{-6}$ | $+0.73$ |
| 通道 1～16（$M=16$） | $6.857\times10^{-7}$ | $1.810\times10^{-6}$ | **`+4.21`** |

叠加 16 路时共有 $240$ 个有向交叉项，实际残留噪声比独立白噪预测高出 **$4.21\ \mathrm{dB}$**（约 $2.64$ 倍）。调低音量试听下面四段随仓真实录音（同增益 1，详见[实验手册 R01](../codes/chapters/ch00/research/05_exercises_and_audio.md#51-r01真实-16-麦河流录音中的空间通道交叉项独立清单-4-wav)）：

- [通道 1 单麦河流参考](../codes/chapters/ch02/real_audio/demand_nriver_ch01_10s.wav)
- [2 通道零时延平均](../codes/chapters/ch02/real_audio/demand_nriver_mean02_10s.wav)（比独立预测高 `+0.73 dB`）
- [16 通道零时延平均](../codes/chapters/ch02/real_audio/demand_nriver_mean16_10s.wav)（比独立预测高 `+4.21 dB`，低频水流轰鸣仍在）
- [16 通道同步原始录音（供分析）](../codes/chapters/ch02/real_audio/demand_nriver_16ch_10s.wav)

来回切换第 1 段与第 3 段：高频水花嘶声在 16 麦平均后明显减弱（波长短、跨麦相关弱），而低频水流轰鸣依然厚重（波长长、跨麦同相叠在一起）——耳朵直接验证了真实声场的空间相关性。

<a name="sec-2-5-6"></a>

#### 2.5.6 语音信号会改变哪些估计条件

真实人声有三条特征直接塑造了后续章节的算法设计：① **浊音周期谐波**会让普通互相关冒出一排假周期峰，催生第 4 章的频域白化 GCC-PHAT；② **短时平稳（$20$～$30\ \mathrm{ms}$）、长时非平稳**决定了 STFT 帧长与在线 EMA 遗忘更新；③ **时频稀疏性（W-disjoint orthogonality）**让多人同时讲话时多数时频格仍由单人主导，成为第 8 章掩码分离的基石。

> **单元 B 自检（§2.4～2.5）**：① RIR 含直达、早期反射与晚期混响；$T_{60}$ 管尾长，DRR 与 $d_c$ 管直达是否占优；② STFT 统一记 `[k,\ell]`，OLA/WOLA 靠 COLA/NOLA 精确重构，长混响打破单帧 MTF；③ 空间协方差对角装单麦功率、非对角装跨麦相位，真实声场交叉项不可忽视。

<a name="sec-2-6"></a>

### 2.6 声学手电筒入门：均匀延迟求和（DSB）波束方向图

有了导向矢量 $\vec a(f,\Omega)$ 和权重向量 $\vec w$，单个频点上的线性空间滤波输出与阵列对任意方向 $\Omega$ 的复空间响应写作：

$$\begin{aligned}
y&=\vec w^H\vec x,\\
B(f,\Omega)&=\vec w^H\vec a(f,\Omega).
\end{aligned}\tag{2-10}$$

最基础、最稳健的波束形成器是**均匀延迟求和（Delay-and-Sum Beamforming，DSB）**：直接取 $\vec w = \frac{1}{M}\vec a(f,\Omega_0)$，按 §2.3.3 刚刚学过的“反手插锁芯”把目标方向 $\Omega_0$ 钉死在 $\vec w^H\vec a(f,\Omega_0)=1+0\mathrm{j}$。把不同入射方向上的增益 $|B(f,\Omega)|$ 画出来，就是**波束图（beampattern）**。

不妨把阵列想象成一盏朝空间扫射的**声学手电筒**（对照图 7）：**主瓣**是正对目标的中心光斑，**旁瓣**是外圈漏出的微弱光晕，**零点（零陷）**是完全消音的漆黑盲区；而当间距大于半波长出现**栅瓣**时，手电筒就会在另一个不该照亮的方向甩出同样刺眼的重影光斑。

![图7 波束图解剖与栅瓣](../figures/fig07_beampattern_anatomy.png)

读图 7：`(a)` 8 麦半波间距（$d=\lambda/2$）DSB 指向 $+30^\circ$，主瓣精准对准 $30^\circ$，$-3\ \mathrm{dB}$ 宽度约 $14.8^\circ$，最高旁瓣约 $-12.8\ \mathrm{dB}$；`(b)` 把间距拉大到 $d=\lambda$ 并指向 $+60^\circ$ 后，虽然主瓣变窄，却在 $-7.7^\circ$ 冒出了一座 $0\ \mathrm{dB}$ 等高栅瓣假峰。

下面用四把简明标尺快速读懂 DSB 方向图，更复杂的超指向、自适应 MVDR 与稳健优化留待[第 5 章](05_beamforming.md)系统深析。

<a name="sec-2-6-1"></a>

#### 2.6.1 半功率波束宽度（HPBW）：主瓣有多宽

**半功率波束宽度（HPBW）**指主瓣两侧功率跌到峰值一半（$-3.01\ \mathrm{dB}$，幅度 $1/\sqrt{2}$）处的两角之差。为方便对 $M$ 麦均匀线阵套用等比求和，此处临时用 $0$ 基循环序号 $i=0,1,\dots,M-1$ 记位置 $id$，令相邻残余相位差 $\psi=\frac{2\pi d}{\lambda}(\sin\theta-\sin\theta_0)$。

由此等权 DSB 幅度响应写为离散狄利克雷核 $|B(\psi)|=\bigl|\frac{\sin(M\psi/2)}{M\sin(\psi/2)}\bigr|$。当阵元较多且远离端射时，由 $|\sin x/x|=1/\sqrt{2}$ 的根 $x_{3\mathrm{dB}}\approx 1.39156$ 得到经典的窄主瓣近似（单位 $\mathrm{rad}$）：

$$\begin{aligned}
\mathrm{HPBW}&\approx\frac{0.886\,\lambda}{Md\cos\theta_0}.
\end{aligned}\tag{2-11}$$

物理规律一眼看清：孔径 $Md$ 相对波长 $\lambda$ 越大（高频或大阵列），光斑越窄；转向端射（$\theta_0\to\pm 90^\circ$）时 $\cos\theta_0$ 变小，光斑显著展宽。低频小孔径（如 $7\ \mathrm{cm}$ 阵列在 $1\ \mathrm{kHz}$）时近似式失效，须回精确阵因子检查是否存在 $-3\ \mathrm{dB}$ 交点（详见[第 3 章 §3.2.1](03_array-geometry.md#sec-3-2-1)）。

<a name="sec-2-6-2"></a>

#### 2.6.2 旁瓣电平（SLL）：其他方向漏进多少

**旁瓣电平（SLL）**是可见角域内最高旁瓣相对主瓣的分贝值。等权 DSB 相当于在空间孔径上截了一扇矩形窗，大阵列极限下第一旁瓣稳定在约 **$-13.26\ \mathrm{dB}$**；具体到有限阵列，4 麦半波线阵约 $-11.30\ \mathrm{dB}$，图 7(a) 的 8 麦约 $-12.8\ \mathrm{dB}$。改用中间大、两端小的加窗权重可压低旁瓣但会展宽主瓣；若要针对强干扰方向自动挖深零陷，则是[第 5 章 §5.3](05_beamforming.md#sec-5-3)自适应波束的主场。

<a name="sec-2-6-3"></a>

#### 2.6.3 指向性指数（DI）：弥散混响中的方向优势

**指向性指数（DI）**衡量目标方向功率增益相对全三维球面平均功率增益的分贝比，专门刻画波束压制四面八方晚期混响的能力，其中立体角微元为 $\mathrm{d}\Omega=\cos\phi_{\mathrm{el}}\,\mathrm{d}\theta\,\mathrm{d}\phi_{\mathrm{el}}$：

$$\begin{aligned}
\mathrm{DI}&=10\log_{10}\frac{|B(\Omega_0)|^2}
{\frac{1}{4\pi}\int_{4\pi} |B(\Omega)|^2\,\mathrm{d}\Omega}.
\end{aligned}\tag{2-12}$$

全向单麦恒有 $\mathrm{DI}=0\ \mathrm{dB}$；$\mathrm{DI}$ 越高，对各向同性房间混响压制越强（三维球面与二维水平圆周积分的区别见 [E02-10](#e02-10)，超指向最大化 DI 见[第 5 章 §5.4](05_beamforming.md#sec-5-4)）。

<a name="sec-2-6-4"></a>

#### 2.6.4 白噪声增益（WNG）：传感器自噪声是否被放大

承接[第 1 章 §1.1.6](01_problem-definition.md#sec-1-1-6) 的四麦独立底噪账本，**白噪声增益（WNG）**定义输出目标—白噪功率比相对单麦的提升倍数：

$$\begin{aligned}
\mathrm{WNG}&=\frac{|\vec w^H\vec a(\theta_0)|^2}{\|\vec w\|_2^2},\\
\mathrm{WNG}_{\mathrm{dB}}&=10\log_{10}\mathrm{WNG}.
\end{aligned}\tag{2-13}$$

满足无失真约束 $\vec w^H\vec a(\theta_0)=1$ 时，$\mathrm{WNG}=1/\|\vec w\|_2^2$。由柯西—施瓦茨不等式可知，等权 DSB 恰好达到理论天花板 $\mathrm{WNG}=M$（$10\log_{10}M\ \mathrm{dB}$）；反之，若权重正负大幅相减使 $\|\vec w\|_2^2>1$，则 $\mathrm{WNG}_{\mathrm{dB}}<0\ \mathrm{dB}$，意味着电路底噪反被放大。DI 与 WNG 在小孔径低频上此消彼长，具体权衡将在[第 5 章 §5.4](05_beamforming.md#sec-5-4)展开。

<a name="sec-2-6-5"></a>

#### 2.6.5 分辨率尺度与半波长混叠红线

常规 DSB 的角分辨尺度约 $\lambda/D$（子空间超分辨留待[第 4 章 §4.6](04_doa-estimation.md#sec-4-6)）。而避免全视场出现等高栅瓣（$\sin\theta-\sin\theta_0=\pm\lambda/d$ 在 $[-1,1]$ 内无解）的经典红线是 **$d<\lambda/2$**（即 $f<c/(2d)$）：$4\ \mathrm{cm}$ 间距对应 $4.29\ \mathrm{kHz}$，$2\ \mathrm{cm}$ 间距对应 $8.58\ \mathrm{kHz}$。至于“4 cm 智能音箱高于 4.3 kHz 混叠为何 16 kHz 语音没崩”，我们将在[第 3 章 §3.2.1](03_array-geometry.md#sec-3-2-1)专门做宽带打假拆解。

<a name="sec-2-6-6"></a>

#### 2.6.6 精度理论下界：克拉美－罗下界（CRLB）路标

任何无偏测角算法能达到的方差下限由**克拉美－罗下界（CRLB）**给出。只需先抓住五个直觉杠杆：孔径 $D$ 越大、阵元 $M$ 越多、频率越高、信噪比越高、独立快拍越多，下界越低；靠近端射（$\cos\theta\to 0$）时下界急剧恶化；且 CRLB 只测局部曲率，管不了全局栅瓣混叠。完整分块 Schur 补证明与预算算例集中于[第 4 章 §4.8.2](04_doa-estimation.md#sec-4-8-2)与[进阶推导专题](../deep-dives/doa-bf-advanced.md#sec-4-1)。

<a name="sec-2-6-7"></a>

#### 2.6.7 算例 2-1：4 麦半波长 DSB 的 DI 与 WNG 为何同为 6.02 dB

取 $M=4$ 元半波线阵（$d=\lambda/2$）、等权 DSB 指向正横 $\theta_0=0^\circ$（$\vec w=[1/4,1/4,1/4,1/4]^\top$）：

- **$\mathrm{WNG}_{\mathrm{dB}}$**：$\|\vec w\|_2^2=1/4$，故 $\mathrm{WNG}=4$，即 **$+6.02\ \mathrm{dB}$**；
- **$\mathrm{DI}$**：在三维各向同性球面弥散场中，相距 $r_{mn}$ 两只全向麦的空间相干系数为 $\Gamma_{\mathrm{3D}}(f,r_{mn})=\operatorname{sinc}(2r_{mn}/\lambda)$，采用归一化定义 $\operatorname{sinc}(x)=\sin(\pi x)/(\pi x)$，完整推导见[第 0 章 §0.5.4](00_math-foundations.md#sec-0-5-4)与[数学急救工具箱 Card M-12](../deep-dives/math-toolbox.md#card-m12)。恰在 $d=\lambda/2$ 时，任意不同阵元间距满足 $2r_{mn}/\lambda=|m-n|\in\mathbb{Z}^+$，相干系数全为零，于是 $\mathbf\Gamma_{\mathrm{3D}}=\mathbf I_4$，式(2-12)分母与白噪声功率重合，故 $\mathrm{DI}$ 也精确等于 **$+6.02\ \mathrm{dB}$**！

到了低频段（$d\ll\lambda/2$），相邻麦上的弥散声高度同相（$\operatorname{sinc}(2d/\lambda)\approx 1$），等权 DSB 的 $\mathrm{WNG}_{\mathrm{dB}}$ 仍为 $+6.02\ \mathrm{dB}$，$\mathrm{DI}$ 却跌向 $0\ \mathrm{dB}$——这正是 §2.5.5 试听 16 麦河流录音时高频嘶声被压下去、低频轰鸣却纹丝不动的根本原因（二维柱面弥散场的贝塞尔相干 $J_0(\kappa d)$ 见 [E02-19](#e02-19)）。

> **单元 C 自检（§2.6）**：① 把 DSB 波束图当成声学手电筒，分清主瓣（HPBW）、旁瓣（SLL）、混响压制（DI）与自噪放大（WNG）四把尺子；② 全视场防栅瓣红线为 $d<\lambda/2$；③ $d=\lambda/2$ 时三维球面弥散场跨麦相干恰好归零，令 DSB 的 DI 与 $\mathrm{WNG}_{\mathrm{dB}}$ 相等。

<a name="sec-2-7"></a>

### 2.7 近场模型：球面导向、距离信息与模型选择 [★★ 进阶选读]

> **选读导引（衔接 §2.2）**：初次通读可跳过本节直赴[第 3 章](03_array-geometry.md)；涉及贴嘴拾音或大型会议线阵时再精读球面导向与二阶菲涅耳曲率。

<a name="sec-2-7-1"></a>

#### 2.7.1 参考麦归一化的球面导向

设自由场点声源位于三维坐标 $\vec p$，到第 $m$ 麦的距离为 $r_m=\|\vec p-\vec r_m\|_2>0$。把麦 1 的公共传播因子 $\frac{1}{r_1}e^{-\mathrm{j}2\pi f r_1/c}$ 吸收进源谱 $s$，便得到**近场球面波导向矢量**：

$$\begin{aligned}
\phi_m&=\frac{2\pi f}{c}(r_m-r_1),\\
a_m(f,\vec p)&=\frac{r_1}{r_m}e^{-\mathrm{j}\phi_m}.
\end{aligned}\tag{2-14}$$

相比远场平面波，式(2-14)同时保留了精确距离差 $r_m-r_1$ 的**弯曲相位曲率**与无量纲**幅度比 $r_1/r_m$**。

<a name="sec-2-7-2"></a>

#### 2.7.2 距离信息与正横 / 端射对照

以阵列中心为原点，记声源 $\vec p=r\vec u$、第 $m$ 麦相对中心坐标 $\vec q_m$。在 $\|\vec q_m\|_2\ll r$ 下对 $r_m=\sqrt{r^2-2r\vec u^\top\vec q_m+\|\vec q_m\|_2^2}$ 做二阶泰勒展开，得**二阶菲涅耳展开**：

$$\begin{aligned}
r_m&=r-\vec u^\top\vec q_m
+\frac{\|\vec q_m\|_2^2-(\vec u^\top\vec q_m)^2}{2r}
+O\!\left(\frac{\|\vec q_m\|_2^3}{r^2}\right).
\end{aligned}\tag{2-15}$$

特化到沿 $x$ 轴排列的线阵，式(2-15)写为 $r_m\approx r - x_m\sin\theta + \frac{x_m^2\cos^2\theta}{2r}$。由此一眼看出正横与端射的鲜明反差（对照图 137，窄屏可[查看原图](../figures/fig137_nearfield_wavefront_mismatch.png)）：

![图137：近场球面波前曲率、1/rm 衰减与正横 / 端射对照](../figures/fig137_nearfield_wavefront_mismatch.png)

读图 137 左右两幅对照：

- **左图 `(a)` 正横 $0^\circ$ vs 端射 $90^\circ$**：正横 $0^\circ$ 时 $\cos^2 0^\circ=1$，波前曲率误差最大（$\Delta r\approx D^2/(8r)$），阵列可凭二次相位弯曲反推距离；而**端射 $90^\circ$ 时 $\cos^2 90^\circ=0$，球面相位曲率精确为 $0^\circ$**，但近端麦与远端麦的 $1/r_m$ 幅度衰减反差剧烈（如近端 $2\times$ 对远端 $1\times$，复算见 [E02-09](#e02-09)）。
- **右图 `(b)` 夫琅禾费远场边界**：画出 $D=10,20,30\ \mathrm{cm}$ 三档孔径在正横方向的最大相位误差随距离衰减曲线，与 $22.5^\circ$（$\pi/8$）容限水平线相交于 $r_F=0.23,0.93,2.10\ \mathrm{m}$；进入 $r\ge 2D^2/\lambda$ 的远场区后，正横相位曲率已足够平坦，但端射方向仍须单独检查 $1/r_m$ 幅度比。

<a name="sec-2-7-3"></a>

#### 2.7.3 模型选择需要同时检查相位和幅度

选用远场平面导向还是近场球面导向，须按**最高工作频率**依次核对三项条件：① $r\gg a$；② 曲率相位误差落在容限内（常规波束参考 $r\ge 2D^2/\lambda_{\min}$）；③ 阵元间幅度比 $r_{\max}/r_{\min}\approx 1$。任一条件不满足即切回式(2-14)球面流形（近场距离气泡闭式设计见[第 15 章 §15.3](15_target-extraction-diarization.md#sec-15-3)）。

至此，全书通用的声学与频域数学底座已全部搭牢。下一章我们将把麦克风摆进真实三维空间，系统剖析 1D 线阵、差分阵、2D 圆环、3D 球阵、稀疏阵列与硬件校准。

<a name="sec-2-8"></a>

### 2.8 本章练习

> **适用范围与复现提示**：本章合成音频用于隔离单项物理与 STFT 机理，通用试听口径见[15 分钟入门指南](00a_quickstart.md)与[音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。复算入口：`E02-01`～`E02-06` 见[跨章空间练习脚本](../codes/chapters/ch00/cross_chapter/exercises_spatial.py)，`E02-07`～`E02-08` 见[空间精度练习脚本](../codes/chapters/ch00/cross_chapter/spatial_precision_exercises.py)与[空间模型练习脚本](../codes/chapters/ch00/cross_chapter/spatial_model_exercises.py)，`E02-09`～`E02-20` 见[第 2 章配套实验脚本](../codes/chapters/ch02/chapter02_experiments.py)。

| 难度层级 | 题目编号 | 覆盖主题与学习建议 |
|---|---|---|
| **基础与核心练习** | `E02-01`～`E02-17`、`E02-20` | STFT 帧数与 NOLA、通道相位符号、协方差归一化与时间常数、单边谱能量与窗因子、近场幅相误差、DI 积分、$T_{60}$ 与 DRR、短 RIR 与 MTF 卷积、源噪相关反例、扫频反卷积与分数时延插值 |
| **★★ 进阶与跨章延伸** | `E02-18`、`E02-19` | `E02-18` 剖析 STFT 一致性正交投影边界；`E02-19` 第 1～2 问衔接 §2.6.7 与[第 0 章 §0.5.4](00_math-foundations.md#sec-0-5-4)、[附录 C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)的扩散相干零点，第 3 问超指向权重建议学完[第 5 章 §5.4](05_beamforming.md#sec-5-4) 后回做 |

<a id="e02-01"></a>

#### E02-01：同一段录音为什么有两种帧数？

对 $8\ \mathrm{kHz}$、$1\ \mathrm{s}$ 的信号，取窗长 $256$ 点、帧移 $64$ 点，分别使用 `center=False` 和 `center=True`。再对其中同一个 $256$ 点窗做 $256$ 点与 $512$ 点实 FFT。哪些输出数量改变，哪些物理信息没有增加？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-01">
<summary>查看思路提示与独立解答（卷三 · E02-01）</summary>

- **思考切入点**：分别按不补端点与两端各补半窗（$N_w/2=128$ 点）代入分帧数公式核算帧数差异，再对比帧内补零至 $512$ 点只加密频率采样点而不缩窄窗主瓣宽度的物理本质。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-01](../solutions/exercises/ch02.md#e02-01)
</details>

<a id="e02-02"></a>

#### E02-02：用复数协方差检查通道顺序。

各路功率为 $2$，麦 1 相位超前麦 2 为 $30^\circ$。构造两帧 $\vec x$ 和 $-\vec x$，使样本均值为零，计算二阶矩、特征值和交换通道后的非对角相位。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-02">
<summary>查看思路提示与独立解答（卷三 · E02-02）</summary>

- **思考切入点**：按“麦 1 超前麦 2 $30^\circ$”写出两通道相量 $\vec x=\sqrt{2}[1,e^{-\mathrm{j}30^\circ}]^\top$，计算零均值两帧的平均外积 $\frac{1}{2}(\vec x\vec x^H+(-\vec x)(-\vec x)^H)$、特征值，再置换两通道检查非对角元素共轭反号规律。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-02](../solutions/exercises/ch02.md#e02-02)
</details>

<a id="e02-03"></a>

#### E02-03：窗重叠足够，为什么首点仍可能无法恢复？

用固定种子 `20260922` 从均值为零的高斯分布抽取 $8\ \mathrm{kHz}$、$1\ \mathrm{s}$ 的样本，周期 Hann 窗长 $256$ 点、帧移 $64$ 点，完成 STFT/iSTFT 往返。比较居中与不居中两种边界处理。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-03">
<summary>查看思路提示与独立解答（卷三 · E02-03）</summary>

- **思考切入点**：检查周期 Hann 窗首点 $g[0]=0$ 在 `center=False` 下叠加得到的分母窗平方和 $D_g[0]$ 是否归零（违反 NOLA 条件），再看 `center=True` 两端补半窗如何让边界点被后续帧覆盖。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-03](../solutions/exercises/ch02.md#e02-03)
</details>

<a id="e02-04"></a>

#### E02-04：掩码总和非零，协方差就可逆吗？

固定频点 $k$，两通道的三帧快拍为 $[1,0]^\top$、$[0,1]^\top$、$[1,1]^\top$。按 $\sum_\ell q_\ell\vec x_\ell\vec x_\ell^H/\sum_\ell q_\ell$（其中 $\vec x_\ell=\vec x[k,\ell]$、$q_\ell=q[k,\ell]$）计算加权二阶矩，分别取掩码 $[1,0,1]$ 和 $[1,0,0]$。再将第一组权重全部乘 $2$，结果是否改变？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-04">
<summary>查看思路提示与独立解答（卷三 · E02-04）</summary>

- **思考切入点**：先按给定掩码把外积加权求和，统计非零权重对应的独立快拍个数以判断矩阵秩，再检验掩码整体乘 $2$ 后分子分母是否抵消。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-04](../solutions/exercises/ch02.md#e02-04)
</details>

<a id="e02-05"></a>

#### E02-05：递归协方差启动时为何偏小？

固定频点 $k$ 与快拍 $\vec x=[1,2]^\top$，从零矩阵开始，使用 $\mathbf S_\ell=0.5\mathbf S_{\ell-1}+0.5\vec x\vec x^H$（其中 $\ell$ 为 STFT 帧指标）。计算前三步（$\ell=1,2,3$）的矩阵 $\mathbf S_\ell$ 和累计权重 $b_\ell$，再按累计权重归一化。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-05">
<summary>查看思路提示与独立解答（卷三 · E02-05）</summary>

- **思考切入点**：先从 $\mathbf S_0=\mathbf 0$ 与 $b_0=0$ 逐帧递推前三步（$\ell=1,2,3$）的 $\mathbf S_\ell$ 和累计权重 $b_\ell$，再比较未归一化 $\mathbf S_\ell$ 与归一化 $\mathbf S_\ell/b_\ell$ 相对真值 $\vec x\vec x^H$ 的偏差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-05](../solutions/exercises/ch02.md#e02-05)
</details>

<a id="e02-06"></a>

#### E02-06：掩码很小，是否意味着没有数据？

沿用 [E02-04](#e02-04) 的固定频点 $k$ 三帧快拍 $[1,0]^\top$、$[0,1]^\top$、$[1,1]^\top$，把正比例缩放推广到跨数量级的未归一化软掩码：令三帧权重为 $[q_1,q_2,q_3]=c\,[1,0,1]$（记 $q_\ell=q[k,\ell]$），分别取 $c\in\{10^{-4},1,10^4\}$ 验证归一化加权二阶矩与无失真 MVDR 权重的不变性。进一步说明：当未归一化软掩码整体非常小（或非常大）时，直接累加为何容易产生数值误差？应如何区分“权重整体很小”与“全零空帧”？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-06">
<summary>查看思路提示与独立解答（卷三 · E02-06）</summary>

- **思考切入点**：先代入缩放系数 $c$ 检验归一化协方差与 MVDR 权重的比例不变性，再分析浮点下溢区应如何按峰值重标定并与全零空帧区分。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-06](../solutions/exercises/ch02.md#e02-06)
</details>

<a id="e02-07"></a>

#### E02-07：同一个遗忘因子，为什么换帧移后响应变慢？

固定频点 $k$，每次帧更新采用 $\mathbf S_\ell=\alpha\mathbf S_{\ell-1}+(1-\alpha)\mathbf Q_\ell$（$\ell$ 为帧下标，$\mathbf Q_\ell=\vec x[k,\ell]\vec x[k,\ell]^H$）。取 $\alpha=0.98$，比较更新间隔 $\Delta t_{\mathrm{upd}}=8\ \mathrm{ms}$ 与 $16\ \mathrm{ms}$ 时，旧状态衰减至 $1/e$ 的时间常数 $\tau_{\mathrm{ema}}$；若要求两者均有 $\tau_{\mathrm{ema}}=0.4\ \mathrm{s}$，各需取多大的 $\alpha$？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-07">
<summary>查看思路提示与独立解答（卷三 · E02-07）</summary>

- **思考切入点**：先令离散衰减 $\alpha^{\Delta\ell}=1/e$ 关联物理时长 $\Delta\ell\,\Delta t_{\mathrm{upd}}$ 写出时间常数 $\tau_{\mathrm{ema}}=-\Delta t_{\mathrm{upd}}/\ln\alpha$，再分别代入两种帧移反解所需遗忘因子 $\alpha$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-07](../solutions/exercises/ch02.md#e02-07)
</details>

<a id="e02-08"></a>

#### E02-08：为什么单边频谱模方之和不等于信号功率？

取四个实样本 $x=[1,0,-1,0]$，不加窗、不减均值。使用 NumPy 默认的未归一化正向 DFT，得到 `rfft(x)=[0, 2, 0]`。求原四个样本的均方值；再把 FFT 补零到八点，检查均方值是否改变。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-08">
<summary>查看思路提示与独立解答（卷三 · E02-08）</summary>

- **思考切入点**：先按帕塞瓦尔定理计入未归一化 DFT 的 $1/N^2$ 尺度因子与内部正负频点成对权重 $2$（直流与奈奎斯特仅计 $1$ 次），再核对补零至 8 点后原 4 点能量是否不变。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-08](../solutions/exercises/ch02.md#e02-08)
</details>

<a id="e02-09"></a>

#### E02-09：相位误差很小，能否忽略幅度差？

三个全向麦克风位于 $x=[-0.1,0,0.1]\ \mathrm{m}$，以中心麦为参考。声速 $343\ \mathrm{m/s}$、频率 $1\ \mathrm{kHz}$；声源距中心分别为 $0.2\ \mathrm{m}$ 和 $2\ \mathrm{m}$，并分别位于正横 $0^\circ$ 与正端射 $90^\circ$。比较真实球面导向与等幅平面导向。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-09">
<summary>查看思路提示与独立解答（卷三 · E02-09）</summary>

- **思考切入点**：先算出声源到三麦的精确距离 $r_m$ 并对比球面波幅度比 $r/r_m$ 与相对平面波的相位差，特别关注端射 $90^\circ$ 时相位误差为零但幅度差最大的现象。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-09](../solutions/exercises/ch02.md#e02-09)
</details>

<a id="e02-10"></a>

#### E02-10：球面平均与水平圆周平均为何得到不同 DI？

取 4 元半波长均匀线阵，正横指向，等权 $w_m=1/4$。令 $u$ 为入射方向在阵列轴上的方向余弦，归一化响应为 $B(u)=\tfrac14\sum_{i=0}^{3}e^{\mathrm{j}\pi iu}$（采用 0 起点求和索引 $i=m-1$），目标响应 $B(0)=1$。请分别计算三维球面各向同性声场与二维水平圆周各向同性声场下的平均功率响应与指向性指数（DI），与 $\mathrm{WNG}_{\mathrm{dB}}$ 对照，并解释两者数值不同的几何原因。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-10">
<summary>查看思路提示与独立解答（卷三 · E02-10）</summary>

- **思考切入点**：先比较三维球面均匀积分测度 $\mathrm{d}u$ 与二维水平圆周测度 $\mathrm{d}\theta$ 在端射区 $u\to\pm 1$ 处的权重差异，再分别对 $|B(u)|^2$ 积分求平均功率与 DI。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-10](../solutions/exercises/ch02.md#e02-10)
</details>

<a id="e02-11"></a>

#### E02-11：相同的混响时间，直达混响比可以不同吗？

使用同一个数学合成声源和明确分开的 RIR 分量。直达抽头在 $12\ \mathrm{ms}$；随机反射尾从直达后 $20\ \mathrm{ms}$ 开始。反射尾使用同一固定高斯序列，乘幅度包络 $\exp[-3\ln(10)t/T_{60}]$，再按目标能量归一化。比较三组名义参数：$(T_{60},\mathrm{DRR})=(0.2\ \mathrm{s},0\ \mathrm{dB})$、$(0.6\ \mathrm{s},0\ \mathrm{dB})$、$(0.6\ \mathrm{s},6\ \mathrm{dB})$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-11">
<summary>查看思路提示与独立解答（卷三 · E02-11）</summary>

- **思考切入点**：把直达能量与反射尾总能量比值（DRR）和晚期尾音衰减斜率（Schroeder 曲线决定的 $T_{60}$）分开核算，观察调大 DRR 如何只平移初始落差而不改尾音斜率。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-11](../solutions/exercises/ch02.md#e02-11)
</details>

<a id="e02-12"></a>

#### E02-12：四点 STFT 如何乘窗、变换和恢复？

取一帧 $x=[1,2,3,4]$，周期 Hann 窗 $g=[0,1/2,1,1/2]$，FFT 长度为 $4$，正向不归一化。求加窗帧与单边复谱，再检查帧移 $2$ 的重叠合成。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-12">
<summary>查看思路提示与独立解答（卷三 · E02-12）</summary>

- **思考切入点**：先逐点相乘得到加窗帧并手算 $4$ 点 DFT 单边复谱（核查直流与奈奎斯特项为纯实数），再验证帧移 $H=2$ 下相邻窗平方和与 WOLA 重构。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-12](../solutions/exercises/ch02.md#e02-12)
</details>

<a id="e02-13"></a>

#### E02-13：一条反射怎样改变六个输出样本？

取声源数字序列 $u=[1,2,0,-1]$，离散 RIR 为 $h=[1,0,0.5]$，边界外输入为零。它包含单位直达抽头和延迟两点、幅度为 $0.5$ 的反射。求完整卷积；不要裁掉尾部。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-13">
<summary>查看思路提示与独立解答（卷三 · E02-13）</summary>

- **思考切入点**：先按线性时不变叠加写出直达序列 $u[n]$ 与滞后两拍、半幅反射 $0.5\,u[n-2]$，再在完整支撑区间 $n=0,\dots,5$ 上逐点相加。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-13](../solutions/exercises/ch02.md#e02-13)
</details>

<a id="e02-14"></a>

#### E02-14：FFT 补零后，逐帧乘法（MTF）就等于完整卷积吗？

取声源 $u=[1,2,3,4]$、滤波器 $h=[1,0,1/2]$，边界外信号为零。它们的完整线性卷积长度为 $4+3-1=6$。为比较同一段输出，将源尾部补两个零，保留六点 $[1,2,3,4,0,0]$。

分析窗和合成窗都用四点周期 Hann 窗 $g=[0,1/2,1,1/2]$，帧移两点，帧起点取 $-2,0,2,4$（负起点表示 `center=True` 在序列左端补零延拓）。分别计算：完整时域线性卷积、每帧四点 FFT 乘以滤波器频响后的循环卷积、每帧补零到八点后的帧内线性卷积；后两者只截取每帧前四点按式(2-9)加权重叠合成。

配套试听（随仓合成 PCM，按顺序对听）：

- [未滤波 STFT 往返](../codes/chapters/ch02/stft_audio/stft_roundtrip.wav)
- [完整时域卷积](../codes/chapters/ch02/stft_audio/full_convolution.wav)
- [逐帧乘法近似](../codes/chapters/ch02/stft_audio/framewise_mtf.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch02/stft_audio/MANIFEST.json)。


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-14">
<summary>查看思路提示与独立解答（卷三 · E02-14）</summary>

- **思考切入点**：分别核算完整 $6$ 点线性卷积、每帧 $4$ 点 DFT 相乘引发的循环卷绕误差，以及补零至 $8$ 点虽消除卷绕却因截窗丢弃跨帧拖尾而留下的 WOLA 偏差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-14](../solutions/exercises/ch02.md#e02-14)
</details>

<a id="e02-15"></a>

#### E02-15：噪声为空间白噪声，为何仍看不到源特征值？

取固定频点上的两麦模型 $\vec x=\vec a s+\vec v$，其中导向矢量 $\vec a=[1,1]^\top$。设三个实随机变量 $s,\xi_1,\xi_2$ 相互独立，各自以 $1/2$ 概率等可能取 $-1$ 或 $+1$（零均值、单位方差）。将两路噪声构造为

$$\begin{aligned}
v_1&=-\frac{s}{2}+\frac{\xi_1}{2}+\frac{\xi_2}{\sqrt{2}},\\
v_2&=-\frac{s}{2}+\frac{\xi_1}{2}-\frac{\xi_2}{\sqrt{2}}.
\end{aligned}$$

求噪声二阶矩 $\mathbf R_{vv}$、源—噪声互相关 $\mathbf C_{sv}$ 与混合观测二阶矩 $\mathbf R_{xx}$，并与遗漏交叉项的结果对比。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-15">
<summary>查看思路提示与独立解答（卷三 · E02-15）</summary>

- **思考切入点**：利用 $s,\xi_1,\xi_2$ 零均值独立单位方差直接展开 $\mathbf R_{vv}=\mathbb{E}[\vec v\vec v^H]$ 与互相关项 $\mathbb{E}[s\vec v^H]$，再代入 $\mathbf R_{xx}=\vec a\vec a^H\mathbb{E}[s^2]+\vec a\mathbb{E}[s\vec v^H]+\mathbb{E}[\vec v s]\vec a^H+\mathbf R_{vv}$ 观察交叉项如何抵消秩一源分量。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-15](../solutions/exercises/ch02.md#e02-15)
</details>

<a id="e02-16"></a>

#### E02-16：Hann 窗校正幅度和校正功率，为什么不能用同一个因子？

取八点周期 Hann 窗，正向 DFT 不归一化。比较两种输入：单位幅度、恰在内部频点 $k_0=2$ 的余弦，以及八点各自取 $\pm1$ 的全部 $256$ 种等权序列。分别计算窗的相干增益、功率因子和等效噪声带宽，再检查纯音幅度与噪声平均功率应该怎样归一化。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-16">
<summary>查看思路提示与独立解答（卷三 · E02-16）</summary>

- **思考切入点**：先分别累加 8 点周期 Hann 窗的一阶和 $\sum g[q]$（决定相干纯音幅度）与平方和 $\sum g^2[q]$（决定独立白噪功率），再比较两者的归一化因子与 ENBW。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-16](../solutions/exercises/ch02.md#e02-16)
</details>

<a id="e02-17"></a>

#### E02-17：已知测试信号，怎样反推未知的路径？

E02-13 和 E02-14 已知脉冲响应 $h$ 求输出 $x$；本题反过来模拟房间声学测量（已知激励系统辨识；第 7 章 MINT 则是已知多条路径反求声源，未知量恰好对调）：

1. 给定两抽头测试激励 $u=[1,1/2]$ 与真实三抽头路径 $h=[1,0,1/2]$（完整线性卷积输出 $x=[1,1/2,1/2,1/4]$），请计算 4 点 DFT 下的无正则逐频除法结果，再推导加入吉洪诺夫（Tikhonov）正则参数 $\varepsilon=1/4$ 后的 4 点循环空间反卷积解与已知三抽头有限支撑约束下的时域正则解，说明为何两者不同；
2. 若激励换成在奈奎斯特频点存在零点的 $u=[1,1]$（输出 $[1,1,1/2,1/2]$），对比 4 点逐频直接相除与三抽头时域卷积矩阵反演的可辨识性；
3. 结合 $16\ \mathrm{kHz}$ 指数正弦扫频（ESS）配套音频，分析反卷积中保留完整混响尾、后加测量噪声与 16 位 PCM 量化的误差机理。

配套试听（随仓合成 PCM，按顺序对听）：

- [扫频激励](../codes/chapters/ch02/sweep_audio/sweep_source.wav)
- [完整响应](../codes/chapters/ch02/sweep_audio/sweep_complete.wav)
- [加噪响应](../codes/chapters/ch02/sweep_audio/sweep_noisy.wav)
- [截尾响应](../codes/chapters/ch02/sweep_audio/sweep_cut.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch02/sweep_audio/MANIFEST.json)。


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-17">
<summary>查看思路提示与独立解答（卷三 · E02-17）</summary>

- **思考切入点**：先对比 4 点频域逐点除法（隐含循环卷积）与 $4\times 3$ 时域 Toeplitz 卷积矩阵正则求解的结构差异，再检验 $u=[1,1]$ 在奈奎斯特频点归零对两种反演的影响。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-17](../solutions/exercises/ch02.md#e02-17)
</details>

<a id="e02-18"></a>

#### E02-18：每帧都能逆变换，为何仍不是一致的 STFT？

E02-12 检查了单帧 DC 与 Nyquist 必须为实数。本题让每一帧的实谱端点都完全合法，进一步检验**相邻重叠帧是否对共享的时域采样点提出了自相矛盾的要求**。取四点矩形窗 $g=[1,1,1,1]$、帧移 $H=2$、`center=True`，原序列长度保留 $4$ 点，边界外补零（起点为 $-2,0,2$ 的三帧在保留区间上满足 $D_g[n]\equiv 2$）。现人为指定三帧的单边复谱 $Y_\ell[k]$（$k=0,1,2$）：

| 帧起点 | 指定的单边谱 $[Y_\ell[0],Y_\ell[1],Y_\ell[2]]$ | 单帧逆实 FFT 还原出的四点序列 |
|---:|---|---|
| $-2$ | $[0,0,0]$ | $[0,0,0,0]$ |
| $0$ | $[0,2,0]$ | $[1,0,-1,0]$ |
| $2$ | $[0,0,0]$ | $[0,0,0,0]$ |

请指出帧间冲突发生在哪些采样点，用式(2-9)算出 WOLA 合成波形 $\widehat x$ 与重新 STFT 分析得到的一致谱 $P(Y)$，并验证原谱能量与投影分量及冲突残差满足勾股定理。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-18">
<summary>查看思路提示与独立解答（卷三 · E02-18）</summary>

- **思考切入点**：先把三帧局部时域序列按起点 $-2,0,2$ 对齐到全局下标 $0..3$ 标出冲突样本，再用式(2-9) WOLA 合成 $\widehat x$ 并重新分析得一致谱 $P(Y)$，最后核验原谱能量与投影及残差的勾股关系。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-18](../solutions/exercises/ch02.md#e02-18)
</details>

<a id="e02-19"></a>

#### E02-19：球面弥散场与柱面弥散场的相干零点差多少？

> **跨章提示**：本题第 1～2 问直接衔接 §2.6.7 与[第 0 章 §0.5.4](00_math-foundations.md#sec-0-5-4)、[附录 C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)；第 3 问涉及超指向闭式权重，初次学习可先做前两问，学完[第 5 章 §5.4](05_beamforming.md#sec-5-4) 后再回来完成第 3 问。

取间距 $d=4\ \mathrm{cm}=0.04\ \mathrm{m}$ 的两只理想全向麦克风，声速 $c=343\ \mathrm{m/s}$，波数 $\kappa=2\pi f/c$。先分别推导三维球面与二维水平柱面各向同性弥散声场的双麦空间相干函数，并求两者首个过零频率。

再将按三维球面弥散场设计的双麦前端射超指向波束（$\theta_0=+90^\circ$，导向矢量 $[1,e^{\mathrm{j}\kappa d}]^\top$）放入二维柱面弥散场，核算低频极限及 $500\ \mathrm{Hz}$、$3282.0\ \mathrm{Hz}$、$4287.5\ \mathrm{Hz}$ 的预测与真实噪声功率及指向性指数，代码见[弥散场与分数时延核心模块](../codes/chapters/ch02/core/diffuse_and_fractional.py)。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-19">
<summary>查看思路提示与独立解答（卷三 · E02-19）</summary>

- **思考切入点**：分别对照三维球面相干 $\operatorname{sinc}(2d/\lambda)$ 与二维柱面相干 $J_0(\kappa d)$ 的首个零点，再将三维端射超指向权重代入两种相干矩阵计算 $\vec w^H\mathbf\Gamma\vec w$ 与 DI 落差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-19](../solutions/exercises/ch02.md#e02-19)
</details>

<a id="e02-20"></a>

#### E02-20：半采样线性插值为什么会毁掉高频波束与零陷？

在 $f_s=16\ \mathrm{kHz}$ 采样下，设双通道时域对齐时通道 1 需整数延迟 $M_0$ 个采样点，通道 2 需延迟 $M_0+0.5$ 个采样点。若对通道 2 采用相邻两点半采样线性插值 $y[n]=\frac12 x[n]+\frac12 x[n-1]$：

1. 用四点序列手算它在直流、$4\ \mathrm{kHz}$（$f_s/4$）与 $8\ \mathrm{kHz}$（Nyquist）处的幅频响应；
2. 计算两通道等权延迟求和（DSB）的目标增益损失，以及两麦相减阻塞矩阵时的零陷残差；
3. 改用因果直流归一化 $8$ 抽头汉明加窗 sinc 分数时延 FIR（中心延迟 $D=3.5$ 点，通道 1 同步延迟 $3$ 点对齐群延迟），对比 $1,4,6,8\ \mathrm{kHz}$ 下的修复效果与偶对称滤波器在 Nyquist 处的结构边界。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch02.md#e02-20">
<summary>查看思路提示与独立解答（卷三 · E02-20）</summary>

- **思考切入点**：先写出两点线性插值滤波器的离散频响 $H_\alpha(e^{\mathrm{j}\Omega_{\mathrm{d}}})$，再代入目标频点核查幅度滚降与相位误差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch02.md#e02-20](../solutions/exercises/ch02.md#e02-20)
</details>

---

> 📄 本篇信息：配图 12 张 ｜ [回首页](00_overview.md)
