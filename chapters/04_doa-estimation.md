🌐 **简体中文** ｜ [English](../chapters_en/04_doa-estimation.md)

> 第 4 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 3 章](03_array-geometry.md) ｜ 下一篇：[第 5 章](05_beamforming.md) · 数学预备：[第 0 章关卡 2A](00_math-foundations.md#sec-0-3)

---

## 4. 声源定位（波达方向，Direction of Arrival，DOA）

> **章首导航**
> - **按基础直跳**：**零基础读者**请先花 30 秒看下方图 192 选型地图与时钟指针直觉，再沿下方双轨表的 **第一轨核心主干** 顺读；**语音 / DSP 邻域工程师**可直跳 [§4.2 GCC-PHAT 死频段与混响 DRR](#sec-4-2)、[§4.6.1 相干多径空间平滑](#sec-4-6-1) 与 [§4.8 双源分辨边界与 CRLB](#sec-4-8)。
> - **三档参考耗时**：速览 **25 分钟**（看图 192 + 掌握 GCC/SRP-PHAT、Capon 与 MUSIC 选型逻辑）｜ 精读 **85 分钟**（手算双频 PHAT、两张脸空间平滑与 AIC/MDL 算例）｜ 动手 **120 分钟**（跑通 Toy 04/05 与核心习题）。
> - **跨章接力棒**：承接[第 3 章](03_array-geometry.md)的阵列坐标与流形底座；本章打通两麦时差、多麦投票、自适应扫描与子空间超分辨四大家族，并标定 CRLB 精度下界；下一站[第 5 章](05_beamforming.md)将把本章估出的方向送入波束形成器提取目标语音，[第 9 章](09_source-tracking.md)则把单帧角度连成连续轨迹。

### 章首导航：学完收获、前置地图与 30 秒直觉钩子

**① 本章目标与双轨阅读节奏**：声源定位首先要分清“找方向”和“定坐标”两件事。**波达方向（Direction of Arrival，DOA）**只需角度，远场平面波模型即可支撑；完整三维坐标还含距离，通常依赖近场球面曲率或多组分布式基线交会。读完本章，你将能亲手写出防卷绕的双麦 GCC-PHAT 定位器、用多麦 SRP-PHAT 抗击房间早反射、读懂 Capon 自适应扫描与 MUSIC 子空间正交机理、靠 2 行空间平滑拆穿相干多径合体，并会用 AIC/MDL 与 CRLB 评估定位上限。

| 阅读轨道 | 对应小节 | 本遍学习目标 |
|---|---|---|
| **第一轨 · 核心主干（首遍顺读）** | `§4.1` → `§4.2`（GCC-PHAT 削峰与亚采样）→ `§4.3` → `§4.4` → `§4.5` → `§4.6.1`（MUSIC 与空间平滑）→ `§4.6.5`（AIC/MDL）→ `§4.8` | 掌握时差符号与 PHAT 削峰、多麦 SRP 投票、几何解算与 GDOP、Capon/MUSIC 主线、源数估计与分辨极限 |
| **第二轨 · `[★★ 进阶选读]`（按需细读）** | `§4.2`（WDO/DUET）、`§4.6.2`（ESPRIT/UCA）、`§4.6.3`（宽带聚焦）、`§4.6.4`（DPD/DP-RTF/CDR）、`§4.7`（稀疏与神经 SELD） | 深入平移不变免扫描、宽带酉聚焦、强混响直达筛选、无网格恢复与神经 SELD 演进（完整推导见[进阶深度手册](../deep-dives/doa-bf-advanced.md#sec-2-1)） |

**② 核心符号与缩写速查（遵循全书 `N1–N10` 统一约定）**：本章列向量记 $\vec a,\vec w,\vec x$，流形矩阵统一记 $\mathbf A\in\mathbb C^{M\times K}$，空间协方差记 $\mathbf R_{xx},\mathbf R_{ss},\mathbf R_{nn}$；有限快拍估计加帽 $\hat{\mathbf R}_{xx}$，以区别于标量互相关 $R_{x_1x_2}(\tau)$ 与整数滞后序列 $R[l]$。

此外，麦克风数记 $M$（默认 1-based，$m=1,\dots,M$），声源数统一记 $K$，STFT 下标统一记 $[k,\ell]$（频点 $k$ 在前、帧 $\ell$ 在后），特征值默认降序 $\lambda_1\ge\cdots\ge\lambda_M$，绝对/相对对角加载分别记 $\varepsilon$ 与 $\alpha_{\mathrm{dl}}$。

| 缩写 | 全称与本章作用 | 缩写 | 全称与本章作用 |
|---|---|---|---|
| **TDOA** | 到达时间差（Time Difference of Arrival）：同源声波到达两麦的时间差 | **MUSIC** | 多重信号分类（Multiple Signal Classification）：用噪声子空间正交性造尖峰 |
| **GCC-PHAT** | 广义互相关相位变换：频域幅值白化后再逆变换求时差 | **ESPRIT** | 旋转不变子空间法：借平移不变子阵闭式求解多源方向，免网格扫描 |
| **SRP-PHAT** | 可控响应功率：把多组麦对的 GCC-PHAT 投到空间网格联合投票 | **DRR / RIR** | 直达混响比与房间脉冲响应，刻画房间反射对定位的影响 |

**③ 首屏 30 秒直觉钩子——为什么普通互相关满屏宽峰，GCC-PHAT 却一针见血？** 想象你在客厅对着音箱说“打开台灯”。人声能量高度集中在低频元音共振峰，若直接对两路录音做普通时域互相关，低频慢波会把相关主峰撑成一只跨越十几个采样点的“宽馒头”；客厅玻璃墙再来一记早期反射，馒头峰立刻歪斜甚至长出满屏假峰。**GCC-PHAT** 只多做了一步极轻量的动作——在频域把每个频点的互谱幅度统统压成单位长度 $1$，只留相位投票。瞬间，宽馒头被削成一根 1 点宽的细针，直扎真实时差！

在进入公式前，先看懂全章五大经典算法的选型地图（图 192），并打开[DOA 声源定位与空间谱交互沙盒](../assets/readme/lab/doa-lab.html)拖动声源角度，或直接运行本章第一个[微玩具 Toy 04（GCC-PHAT 细针与死频段反例）](../micro_toys/toy04_gcc_phat_vs_cc.py)亲眼感受普通互相关与 PHAT 的悬殊反差。

![图192：DOA 声源定位算法一键选型决策树](../figures/fig192_doa_algorithm_decision_tree.png)

> **怎么读图 192**：顺着“麦克风数 → 核心瓶颈”两步即可锁定基线方案。只有 2 麦且算力受限时直走最左支路 **GCC-PHAT**；多麦（$M\ge 4$）面对强混响宽带人声优先选 **SRP-PHAT**；有强旁向干扰需实时压旁瓣时选 **Capon**；高信噪比近距双源超分辨再动用 **MUSIC**（任意几何，相干多径须配空间平滑）或 **ESPRIT**（需规则平移子阵、免扫描）。

> **适用范围与复现提示**：本章合成 WAV 用于核验时延符号、亚采样对齐与协方差秩变化，通用试听口径见[15 分钟入门指南](00a_quickstart.md)，详细复现入口汇总于[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

<a name="sec-4-1"></a>

### 4.1 总览：四大类思路

声源定位算法按信息利用层次可分为四大家族：

```
声源定位算法
├── 两阶段法：先估麦对到达时差，再按几何方程解算方向或坐标（§4.2、§4.4）
│     └── 例：GCC-PHAT + 双曲线几何 / Chan / LM 迭代与近场逆距离参数化
├── 空间扫描：逐一扫描候选方向或格点，取响应最大者（§4.3、§4.5）
│     └── 例：SRP-PHAT、Bartlett、Capon
├── 子空间法：把观测空间拆为信号与噪声子空间，利用正交或旋转不变性（§4.6）
│     └── 例：MUSIC、root-MUSIC、ESPRIT、宽带聚焦、直达筛选与 AIC/MDL 源数估计
└── 稀疏与学习方法：利用少数活动方向先验或大规模混响数据（§4.7）
      └── 例：LASSO/SBL、无网格 FRIDA/ANM、神经 SELD
```

为了在推导前先看清“空间谱”长什么样，图 11 在同一窄带双源场景中并排画出 Bartlett、Capon 与 MUSIC 三条代表曲线。场景设两个真源位于 $-20^\circ$ 与 $+30^\circ$（间隔 $50^\circ$），$M=8$ 元半波长均匀线阵、输入信噪比 $20\ \mathrm{dB}$、$400$ 帧独立快拍；Capon 施加了极小相对对角加载以稳定求逆，MUSIC 传入真实源数 $K=2$。

![图11 DOA 空间谱估计对比](../figures/fig11_doa_spectrum.png)

读图 11 时，先区分上下两图的纵轴物理含义：

- **图 11(a) 波束扫描空间谱（物理输出功率，单位 dB）**：蓝实线 Bartlett 是常规延迟求和在各扫描方向的平均输出功率，主瓣较宽且留有约 $-12$～$-18\ \mathrm{dB}$ 旁瓣；红虚线 Capon 在扫到每个方向时自适应压低其余方向泄漏，主峰明显收窄，背景压低至约 $-26\ \mathrm{dB}$。
- **图 11(b) MUSIC 伪谱（正交残差倒数，单位 dB）**：绿实线在 $-20^\circ$ 与 $+30^\circ$ 打出极细针状尖峰。MUSIC 峰高只反映候选导向与噪声子空间的**正交吻合度**，不代表声源真实物理功率，也不可跨子图直接比较绝对高度。

工程中不宜仅靠数谱峰个数来判断声源数：旁瓣、相干反射与少快拍扰动都可能催生假峰或令双峰融合。MUSIC 与 ESPRIT 需要先估计源数 $K<M$（见 [§4.6.5](#sec-4-6-5)），而双麦互相关时延估计则无需预设源数。下面从最基础的两只麦克风开始。

<a name="sec-4-2"></a>

### 4.2 GCC-PHAT：“对齐两段录音，找最吻合的错位”

#### 时延符号与时频两种计算

沿用[第 2 章 §2.1～§2.3](02_basics-signal-model.md#sec-2-1) 全书统一坐标约定：双麦沿 $x$ 轴放置，麦 1 在原点 $x=0$，麦 2 在 $x=d>0$；正横 $+y$ 轴为 $0^\circ$，朝麦 2（$+x$ 侧）顺时针偏转为正角 $\theta>0$。记 $\vec u$ 为从阵列指向声源的单位方向向量，平面波沿 $-\vec u$ 传播，到达时刻差定义为 $\tau_{ij}=t_i-t_j$。

在傅里叶前向核 $e^{-\mathrm{j}2\pi ft}$ 下，以麦 1 为参考的相对时延与窄带导向矢量第 $m$ 分量为

$$\tau_{m1}=-\frac{(\vec r_m-\vec r_1)^\top\vec u}{c},\qquad
a_m(f,\theta)=e^{-\mathrm{j}2\pi f\tau_{m1}}
=e^{+\mathrm{j}2\pi f(\vec r_m-\vec r_1)^\top\vec u/c}.$$

当声源位于右侧正角（$\theta>0$）时，声波先到麦 2、后到麦 1，因此 $t_1>t_2$，即 $\tau_{12}=t_1-t_2>0$。记住一句物理口诀：**$\tau_{12}>0$ 代表“声音到麦 1 比到麦 2 晚”**，理想波形满足 $x_1(t)=x_2(t-\tau_{12})$。

要在离散采样中找这个错位量，最直接的办法是把 $x_2[n]$ 逐格平移 $l$ 个采样点，与 $x_1[n]$ 逐点相乘累加，寻找咬合最紧的滞后（复基带输入须对第二项取共轭 $x_2^*[n-l]$）：

$$\begin{aligned}
R[l]&=\sum_n x_1[n]x_2[n-l],\\
\hat\tau_{12}&=\frac{\arg\max_l R[l]}{f_s}.
\end{aligned}\tag{4-1}$$

当 $x_2[n-l]$ 把先到的 $x_2$ 向右推迟 $l>0$ 格正好对齐晚到的 $x_1[n]$ 时，$R[l]$ 在正滞后处取最大，与 $\tau_{12}>0$ 严丝合缝。直接时域滑动需 $O(N^2)$ 运算；利用傅里叶相关定理，在频域计算互功率谱 $X_1(f)X_2^*(f)$（共轭加在参考通道 $X_2$ 上，写反会使所有估计角度左右翻号）并乘实偶频域权重 $\Phi(f)$ 后做逆变换，就得到 $O(N_{\mathrm{fft}}\log N_{\mathrm{fft}})$ 复杂度的**广义互相关（GCC）**框架：

$$\begin{aligned}
G_\Phi(f)&=\Phi(f)X_1(f)X_2^*(f),\\
R_{x_1x_2}(\tau)&=\int_{-\infty}^{\infty}G_\Phi(f)
e^{+\mathrm{j}2\pi f\tau}\,\mathrm{d}f,\\
\hat\tau_{12}&=\arg\max_\tau R_{x_1x_2}(\tau).
\end{aligned}\tag{4-2}$$

离散 FFT 实现线性互相关有两条必须守住的工程规则：一是两段长度 $N_1,N_2$ 的序列须补零至 $N_{\mathrm{fft}}\ge N_1+N_2-1$，防止圆周卷绕污染滞后轴；二是逆变换结果中非负滞后落在数组头部，负滞后卷绕在数组尾部，须把尾部切片拼到头部左侧重排，再裁剪到物理可见域 $|\tau|\le d/c$ 内搜峰。图 28 用未加权互相关（$\Phi(f)=1$）完整核验了时域滑动与补零 FFT 逆变换的一致性。

![图28 时域滑动乘加等于频域共轭乘加IFFT](../figures/fig28_gcc_two_ways.png)

> **怎么读图 28**：(a) 两路 128 点序列中 $x_1$ 比 $x_2$ 严格晚到 4 点（$16\ \mathrm{kHz}$ 下为 $+0.25\ \mathrm{ms}$）；(b) 按式(4-1)直接时域乘加在 $+0.25\ \mathrm{ms}$ 命中峰值 1.0；(c) 补零至 $N_{\mathrm{fft}}=256$ 计算互谱幅度；(d) 逆变换并把负滞后尾部重排到左侧后，精确命中 `+4` 点，与时域直接求和达到双精度浮点一致。

#### 灵魂直觉：GCC-PHAT 为什么能把宽馒头削成细针？

理想纯延迟 $x_1(t)=x_2(t-\tau_0)$ 的互谱为 $X_1(f)X_2^*(f)=|X_2(f)|^2 e^{-\mathrm{j}2\pi f\tau_0}$，全部时延信息都藏在过原点的线性相位斜率 $-2\pi\tau_0$ 里。普通互相关（$\Phi(f)=1$）保留了声源功率谱包络 $|X_2(f)|^2$，逆变换后退化为平移的源自相关 $R_{x_2x_2}(\tau-\tau_0)$。

而 **PHAT（相位变换）** 取 $\Phi(f)=1/|X_1(f)X_2^*(f)|$，把有效带宽 $[-B,B]$ 内每个频点的互谱拉平为单位模长 $e^{-\mathrm{j}2\pi f\tau_0}$，逆变换化为锐利的 $2B\operatorname{sinc}(2B(\tau-\tau_0))$。

**“时钟指针”大白话直觉**：把 $10$ 个不同频率的互谱分量想成表盘上的 $10$ 根时钟指针，长度代表该频点能量，朝向代表相位。在真实语音中，低频元音共振峰那 $2$ 根指针长到逆天，高频那 $8$ 根短得几乎看不见。即便扫描时延 $\tau$ 偏离真值 $\tau_0$ 达到 $0.2\ \mathrm{ms}$，低频长指针也只转了一小格，复合矢量模长仍剩 **61%**（决定实值互相关曲线的实部投影仍达 **35.9%**），把相关峰摊成一只胖馒头（图 193(a)）。

PHAT 只干了一件事——把 $10$ 根指针**全拉成一样的单位长度 $1$**。对准真值 $\tau=\tau_0$ 时，逆变换核 $e^{+\mathrm{j}2\pi f\tau_0}$ 把 10 根指针齐刷刷拨到 3 点钟方向同相叠加；一旦偏开 $0.2\ \mathrm{ms}$，高频指针转得比低频快好几倍，10 根等长指针立刻均匀散成一把圆扇，头尾相接使复模长与实部投影一并抵消至 **0%**（图 193(b)），于是只在真值处立出一根细针！

**2 频点冲突口算例（30 秒手算看穿 55% vs 归零）**：用两根频率悬殊的指针就能亲手把“宽馒头 vs 细针”算出来。设声源仅含两个频点：$f_1=1\ \mathrm{kHz}$（低频元音，互谱权重 $10$）与 $f_2=4\ \mathrm{kHz}$（高频辅音，互谱权重 $1$），真实时延 $\tau_0=0$。考察偏离真峰仅 $\Delta\tau=125\ \mu\mathrm{s}$（$0.125\ \mathrm{ms}$）时的归一化互相关值：

1. **算出两根指针的偏转角**：
    - 低频 $1\ \mathrm{kHz}$ 仅转了 $1/8$ 圈：$2\pi\times 1\ \mathrm{kHz}\times 125\ \mu\mathrm{s}=\pi/4$（$45^\circ$），实部投影 $\cos(\pi/4)=\frac{\sqrt 2}{2}\approx 0.707$；
    - 高频 $4\ \mathrm{kHz}$ 已经转了整整半圈：$2\pi\times 4\ \mathrm{kHz}\times 125\ \mu\mathrm{s}=\pi$（$180^\circ$），实部投影 $\cos(\pi)=-1$。
2. **普通互相关 CC（权重 $10:1$）**：两频点按能量加权平均，

$$R_{\mathrm{CC}}(125\ \mu\mathrm{s})=\frac{10\times 0.707+1\times(-1)}{10+1}=\frac{6.07}{11}\approx \mathbf{0.552}\quad(\text{仍剩 }55\%\text{ 宽馒头}).$$

3. **GCC-PHAT 白化（权重拉平为 $1:1$）**：去掉能量霸权后平等投票，

$$R_{\mathrm{PHAT}}(125\ \mu\mathrm{s})=\frac{1\times 0.707+1\times(-1)}{1+1}=\frac{-0.293}{2}\approx \mathbf{-0.146}\quad(\text{已直接跌穿归零}).$$

仅仅偏移 $125\ \mu\mathrm{s}$（$16\ \mathrm{kHz}$ 下只有 2 个采样点），普通 CC 被低频巨箭绑架仍高挂在 $55\%$ 半山腰，而 PHAT 早已一头栽穿零线！不过 PHAT 也有一把清晰的**反例死穴**：如果某个频段根本没有语音、全是纯背景噪声（噪声死频段），盲目除以 $|G|$ 会把纯噪声的随机相位也强行拉长成单位长度 $1$ 的满格指针，瞬间淹没真语音峰。因此实际工程必须配合有效语音频带掩码或分母小量保护。

![图193：GCC-PHAT 时钟指针白化削峰机制与双频/十频对比](../figures/fig193_gcc_phat_clock_phasors.png)

> **怎么读图 193**：上方两张表盘在偏移 $\Delta\tau=0.2\ \mathrm{ms}$ 处定格 10 频指针——(a) 普通 CC 中 2 根红色低频巨箭绑架总和，复合矢量模长仍剩 61%（对应图 193(d) 实值互相关曲线在同偏移处的实部投影为 35.9%）；(b) PHAT 白化后 10 根等长蓝色指针均匀散开，复模长与实部投影均精确相消至 0%。下方两图画出滞后曲线——(c) 正对应上面的 1 kHz(10)+4 kHz(1) 双频口算例，清晰标出 0.5 半高线；(d) 10 频宽带下，红虚线宽馒头被绿实线削成一根细针。

**10 行核心微代码与互动微玩具**：下面这 10 行纯 NumPy 代码封装了补零、共轭互谱、PHAT 白化、可选带通掩码与正负滞后提取全部精华，完整可运行实验见[微玩具 Toy 04（GCC-PHAT 细针与死频段反例）](../micro_toys/toy04_gcc_phat_vs_cc.py)：

```python
import numpy as np

def gcc_tdoa(x1, x2, fs=16000, max_lag=25, use_phat=True, band_hz=None):
    nfft = 2 * len(x1)
    G = np.fft.rfft(x1, n=nfft) * np.fft.rfft(x2, n=nfft).conj()
    if use_phat:
        G = G / np.maximum(np.abs(G), 1e-12)
    if band_hz is not None:
        f = np.fft.rfftfreq(nfft, 1.0 / fs)
        G = G * ((f >= band_hz[0]) & (f <= band_hz[1]))
    cc = np.fft.irfft(G, n=nfft)
    lags = np.arange(-max_lag, max_lag + 1)
    return lags, np.array([cc[k % nfft] for k in lags])
```

```bash
# 试跑基线对比，再亲手触发两个经典故障：去掉 PHAT 变宽馒头 / 噪声死频段放大崩溃
python micro_toys/toy04_gcc_phat_vs_cc.py
python micro_toys/toy04_gcc_phat_vs_cc.py --break no_phat
python micro_toys/toy04_gcc_phat_vs_cc.py --break noisy_deadband
python micro_toys/toy04_gcc_phat_vs_cc.py --student
```

#### 频谱加权、弱频点保护与通道极性

更换式(4-2)中的频域权重 $\Phi(f)$ 就衍生出五种经典时延估计器（系统推导见 [Knapp & Carter, *IEEE TASSP*, 1976](https://doi.org/10.1109/TASSP.1976.1162830)）。其中自谱 $G_{ii}=\mathbb E[|X_i|^2]$、互谱 $G_{12}=\mathbb E[X_1X_2^*]$，**模平方相干度** $|\gamma_{12}(f)|^2=|G_{12}|^2/(G_{11}G_{22})\in[0,1]$ 度量通道间线性相关强弱：

| 加权名称 | 频域权重 $\Phi(f)$ | 设计动机与适用边界 |
|---|---|---|
| 普通互相关（CC） | $1$ | 源谱平坦时稳健；人声共振峰集中时主峰被拉成宽馒头 |
| Roth / SCOT | $1/(\hat G_{11}+\varepsilon)$ 或 $1/\sqrt{\hat G_{11}\hat G_{22}}$ | 用跨帧平滑自谱做对称白化；单帧不平滑时 SCOT 退化为 PHAT |
| **相位变换（PHAT）** | $1/(\lvert X_1X_2^*\rvert+\varepsilon)$ | 拉平幅值起伏、最抗人声共振峰与中等混响；弱频点须加保护 |
| **最大似然（ML）** | $\dfrac{\lvert\gamma_{12}(f)\rvert^2}{\lvert G_{12}(f)\rvert\,(1-\lvert\gamma_{12}(f)\rvert^2)}$ | 等于 PHAT 乘逐频信噪比置信因子；平稳独立高斯噪下渐近达 CRLB，强混响相干多径下失效 |

ML 加权与 PHAT 的关系极直观：它给干净频点（如 $|\gamma_{12}|^2=0.9$）投 $9$ 票、给高噪频点（$|\gamma_{12}|^2=0.1$）仅投 $0.11$ 票，自动屏蔽纯噪声死频段（完整复高斯 Whittle 似然推导见[进阶深度手册](../deep-dives/doa-bf-advanced.md#sec-4-2)）。

多帧实现 PHAT 需守住两条细节：第一，**逐帧归一化与跨帧平均不可交换**（先归一化再平均令弱帧与强帧平权，先平均互谱再归一化由高能量帧主导）；第二，对最大互谱幅值 $g_{\max}=\max|G|$ 与相对门限 $\delta=\varepsilon g_{\max}$，三种分母保护规则行为各异：

$$\begin{aligned}
\tilde G_{\mathrm{PHAT,add}}&=\frac{G}{|G|+\delta},&
\tilde G_{\mathrm{PHAT,floor}}&=\frac{G}{\max(|G|,\delta)},\\
\tilde G_{\mathrm{PHAT,gate}}&=
\begin{cases}
G/|G|,&|G|>\delta,\\
0,&|G|\le\delta.
\end{cases}
\end{aligned}\tag{4-3}$$

当 $|G|=\delta$ 时，加常数把模长压半至 $0.5$，设下限仍保留 $1$，硬门限则置零。此外排查硬件异常时须先核查**通道极性**：任一通道乘正增益不改峰位，但反相乘 $-1$ 会让有符号实相关峰倒扣成深谷；全零静音输入则应显式拦截，避免静默输出 $0^\circ$。

#### 从时延峰到角度：亚采样插值与图 12 复算

在远场前半平面（$\theta\in[-90^\circ,90^\circ]$）内，由路程差 $c\tau_{12}=d\sin\theta$ 反解方位角：

$$\hat\theta=\arcsin\!\left(\frac{c\hat\tau_{12}}{d}\right).\tag{4-4}$$

调用反正弦前必须检验**物理可见域** $|\tau_{12}|\le d/c$：落出可见域的峰值与直达声模型不相容（多由反射、野点或时钟不同步引起），应预先把搜索窗限制在 $|\tau|\le d/c$ 或标记异常，而不要强行截断成端射角 $\pm 90^\circ$。同时记住单基线天生存在前后镜像与三维混淆锥，需多条不共线基线消歧（见[§3.1](03_array-geometry.md#sec-3-1)）。

在 $f_s=16\ \mathrm{kHz}$、$d=4\ \mathrm{cm}$ 下，单个采样周期 $T_s=62.5\ \mu\mathrm{s}$ 对应高达 $32.4^\circ$ 的角度跳变，因此必须用**亚采样细化**补足分辨率。

工程常用两条闭式路径：① 在整数峰 $l^*$ 及其左右紧邻点上做**三点抛物线插值**（曲率分母 $D_R=0$ 时跳过插值）；② 对偶数 $N$ 点单边互谱 $H_k$ 做 **$U_{\mathrm{zp}}$ 倍频域补零三角插值**。若 $U_{\mathrm{zp}}>1$ 且 $N$ 为偶数，须将旧奈奎斯特项折半 $H_{N/2}\leftarrow\tfrac{1}{2}H_{N/2}$ 并整体乘 $U_{\mathrm{zp}}$，方能严格保持原整数格点取值：

$$\begin{aligned}
\Delta l&=\frac{R[l^*-1]-R[l^*+1]}{D_R},\\
D_R&=2\big(R[l^*-1]-2R[l^*]+R[l^*+1]\big),\\
Ng(t)&=H_0+H_{N/2}\cos(\pi t)\\
&\quad+2\sum_{k=1}^{N/2-1}\operatorname{Re}\!\big\{H_k e^{+\mathrm{j}2\pi kt/N}\big\}.
\end{aligned}\tag{4-5}$$

![图12 GCC-PHAT 原理](../figures/fig12_gcc_phat.png)

在 $d=4\ \mathrm{cm}$、真源 $\theta=30^\circ$、$f_s=16\ \mathrm{kHz}$ 的设定下，结合图 12 核对“波形错位 → 16 倍插值搜峰 → 角度反算”的完整数字链：

- **(a) 两路波形**：麦 2（蓝）先到，麦 1（红）滞后 $\tau_0=d\sin 30^\circ/c\approx 58.3\ \mu\mathrm{s}$（约 $0.933$ 采样点）；
- **(b) 16 倍细化 GCC-PHAT**：整数格点间距 $62.5\ \mu\mathrm{s}$（直取 1 格会错报 $32.4^\circ$）；16 倍三角插值将步长细化至 $3.91\ \mu\mathrm{s}$，在第 15 个细格点锁定 $\hat\tau_{12}=58.6\ \mu\mathrm{s}$，紧贴 $58.3\ \mu\mathrm{s}$ 真值竖线（绿点划线为可见域 $\pm 116.6\ \mu\mathrm{s}$）；
- **(c) 角度反算**：代入式(4-4)得 $\hat\theta\approx 30.16^\circ$，误差仅 $0.16^\circ$。

把上述分数延迟推广到四元线阵（$x=0,4,8,12\ \mathrm{cm}$，$\theta=30^\circ$），相对麦 1 的到达时差依次为 $0,\,-58.3,\,-116.6,\,-174.9\ \mu\mathrm{s}$（对齐麦 1 所需因果延迟为 $0,\,0.933,\,1.866,\,2.799$ 采样点）。未做亚采样对齐直接相加会显著损伤高频谐波，定量相量损耗与 4 段合成 WAV 对照见练习 [E04-07](#e04-07)。

#### 混响实验：$T_{60}$ 与 DRR 的联合作用

进入真实房间后，单报混响时间 $T_{60}$ 而漏报直达混响比（DRR）无法预测定位成败。图 13 在 $16\ \mathrm{kHz}$、真时差 $-9$ 点（$-0.56\ \mathrm{ms}$）、$64\ \mathrm{ms}$ 观测窗下，独立交叉测试 $\mathrm{DRR}\in\{+6,\,0,\,-6\}\ \mathrm{dB}$ 与 $T_{60}\in\{0.1,\,0.4,\,0.8\}\ \mathrm{s}$（每组重复 150 次，落入 $-9\pm 1$ 点判成功）：

| 目标 DRR | $T_{60}=0.1\ \mathrm{s}$ | $T_{60}=0.4\ \mathrm{s}$ | $T_{60}=0.8\ \mathrm{s}$ |
|---|---:|---:|---:|
| $+6\ \mathrm{dB}$ | $150/150$ | $150/150$ | $150/150$ |
| $0\ \mathrm{dB}$ | $149/150$ | $148/150$ | $150/150$ |
| $-6\ \mathrm{dB}$ | $50/150$ | $57/150$ | $68/150$ |

![图13 GCC-PHAT 随 T60 与 DRR 的联合作用](../figures/fig13_gcc_reverb.png)

逐一核对图 13 的三幅子图：

- **图 13(a) 固定 $T_{60}=0.4\ \mathrm{s}$ 的单帧曲线对比**：黑虚线标出直达真峰 $-0.56\ \mathrm{ms}$。高 DRR（$+6\ \mathrm{dB}$，绿实线）主峰尖锐、背景低平；中 DRR（$0\ \mathrm{dB}$，蓝虚线）旁峰开始抬头；低 DRR（$-6\ \mathrm{dB}$，红点线）在 $0$～$0.2\ \mathrm{ms}$ 处抬出近 $0.6$ 的多径伪峰，随时与真峰竞争。
- **图 13(b) 150 次命中率（95% Wilson 区间）**：$\mathrm{DRR}=+6$ 与 $0\ \mathrm{dB}$ 全程贴近 $100\%$；$\mathrm{DRR}=-6\ \mathrm{dB}$ 骤降至 $33\%$～$45\%$。有趣的是，在固定低 DRR 时，$T_{60}=0.8\ \mathrm{s}$ 反而略高于 $0.1\ \mathrm{s}$——因为同等反射总能量被更长的混响尾巴摊薄到 $64\ \mathrm{ms}$ 分析窗外，单根早期反射抽头变矮了。但在同一真实房间内拉远距离时 DRR 会随距离急剧恶化，因此**汇报混响指标时必须同时报 $T_{60}$ 与 DRR**。
- **图 13(c) 峰对比度中位数与四分位带**：纵轴 $\max g/\operatorname{median}|g|$ 按 $\mathrm{DRR}=+6,0,-6\ \mathrm{dB}$ 清晰分为三层。工程抗低 DRR 主要靠抓音节起振帧（onset）、跨帧追踪（第 9 章）与后文 §4.6.4 的直达筛选。

**延伸一瞥 [★★ 进阶选读]：双麦时频稀疏定位（WDO / DUET）**。每帧只挑一个全局峰的双麦 GCC-PHAT 难容多说话人。若各人语音在时频平面近似互不重叠（窗不相交正交性 WDO），**DUET**（[Yılmaz & Rickard, *IEEE TSP*, 2004](https://doi.org/10.1109/TSP.2004.828896)）可在每个活跃时频格计算复谱比 $X_2[k,\ell]/X_1[k,\ell]$ 提取瞬时衰减与时延，在二维直方图上聚出多个说话人峰团；强混响会削弱单源占优格比例，使峰团展宽。

> 单对麦克风在低 DRR 下容易被一面墙的强反射骗走。第 4.3 节用多麦对联合投票的 SRP-PHAT 把稳健性拉高一个台阶。

<a name="sec-4-3"></a>

### 4.3 SRP-PHAT：跨麦对累积空间响应

**可控响应功率（Steered Response Power，SRP）**换了一个稳健思路：不再让每对麦克风各自硬挑一个峰，而是对空间网格中每个候选位置 $\vec r$，先算出第 $(i,j)$ 对麦克风的几何预测时差 $\tau_{ij}(\vec r)=(d_i(\vec r)-d_j(\vec r))/c$，再读取全部麦对在该预测时差上的 GCC-PHAT 得分累加投票：

$$\hat{\vec p}=\arg\max_{\vec r}\sum_{i<j}
R^{\mathrm{PHAT}}_{x_ix_j}\!\big(\tau_{ij}(\vec r)\big).\tag{4-6}$$

为什么把各麦对的互相关加起来，名字却叫“可控响应**功率**”？把两路白化频谱经超前补偿 $e^{+\mathrm{j}2\pi f t_m(\vec r)}$ 后求和取模方：$|a+b|^2=(|a|^2+|b|^2)+2\operatorname{Re}\{ab^*\}$。对角自功率和 $\sum_m|\tilde X_m|^2$ 是与位置 $\vec r$ 无关的常数底，扣掉它后剩下的全部交叉项沿频率积分，恰好就是各麦对 GCC-PHAT 之和的 $2$ 倍（[DiBiase, 2000](https://www.glat.info/ma/av16.3/2000-DiBiaseThesis.pdf)）。

**客厅 6 对投票直觉**：4 麦矩形阵共 $B=6$ 对，说话人在 $0^\circ$、玻璃墙强反射在 $+45^\circ$。即使麦对 $(1,2)$ 被反射骗走（$0^\circ$ 得 $0.70$、$+45^\circ$ 得 $0.85$），其余 5 对朝向各异，反射落点分散（$+45^\circ$ 平均只投 $0.25$），但在真方向 $0^\circ$ 同步投出 $0.75$。6 对总分对比：真方向 $0^\circ$ 得 **$4.45$**，假反射 $+45^\circ$ 仅得 **$2.10$**，多麦投票稳稳救回真方向。

#### 离散实现、加速家族与算例 4-1

面向远场方位角扫描，预测时差为 $\tau_{ij}(\theta)=-(\vec r_i-\vec r_j)^\top\vec u(\theta)/c$；记无序麦对数 $B=M(M-1)/2$、单帧互谱 $G_{ij}[k,\ell]=X_i[k,\ell]X_j^*[k,\ell]$，离散 SRP-PHAT 得分按式(4-7)计算：

$$\begin{aligned}
g_{ij}&=\max_{k,\ell}|G_{ij}[k,\ell]|,\qquad
\tilde G_{\mathrm{PHAT},ij}[k,\ell]=
\begin{cases}
G_{ij}/|G_{ij}|,&|G_{ij}|>\varepsilon g_{ij},\\
0,&\text{其余格点},
\end{cases}\\
\overline G_{\mathrm{PHAT},ij}[k]&=\frac1L\sum_{\ell=1}^L \tilde G_{\mathrm{PHAT},ij}[k,\ell],\qquad
v_{ij}[k,\theta]=e^{+\mathrm{j}2\pi f_k\tau_{ij}(\theta)},\\
S(\theta)&=\frac{1}{BF}\sum_{i<j}\sum_{k=1}^F
\operatorname{Re}\!\big\{\overline G_{\mathrm{PHAT},ij}[k]\,v_{ij}[k,\theta]\big\}.
\end{aligned}\tag{4-7}$$

朴素全网格扫描复杂度为 $O(N_{\mathrm{grid}}B)$，三维大网格下开销可观。工程有三条经典加速路线：① **H-SRP 分层体积分支定界**，由粗到细按体素内时差上下界剪枝低分区域；② **SVD-PHAT**（[Grondin & Glass, *ICASSP*, 2019](https://doi.org/10.1109/ICASSP.2019.8683253)），对离线相位查表阵做截断 SVD 降维投影；③ **SMP-PHAT**（[Grondin 等, 2022](https://arxiv.org/html/2203.14409v1)），对规则阵先合并平行等距麦对的互谱再统一查表。

#### 算例 4-1：SRP-PHAT 的六麦对累积与孔径边界

**设定**：$4\ \mathrm{cm}\times 3\ \mathrm{cm}$ 矩形 4 麦阵，真源在 $\vec p=(2.0,1.5)\ \mathrm{m}$，$f_s=16\ \mathrm{kHz}$、$c=343\ \mathrm{m/s}$（单点对应 $2.14\ \mathrm{cm}$），各麦对采用理想 $\operatorname{sinc}(\Delta\delta)$ 峰模型。比较三个候选点：

- **真源 A $(2.0,1.5)\ \mathrm{m}$**：六麦对零错位，满分 **$6.00$**；
- **近距同向点 B $(0.5,0.5)\ \mathrm{m}$**：距真源近 $2\ \mathrm{m}$，但因方位接近且阵孔径仅 $5\ \mathrm{cm}$，六对时差错位都在 $0.03$～$0.34$ 点以内，总分仍高达 **$5.64$**（峰值的 $94\%$）；
- **另一象限点 C $(-1.0,1.5)\ \mathrm{m}$**：方位完全错位，总分骤降至 **$2.08$**。

可见厘米级小阵对**角度敏锐、对径向距离迟钝**。要同时锁死坐标距离，必须拉大阵列孔径。

![图14 SRP-PHAT 过程](../figures/fig14_srp_grid.png)

> **怎么读图 14**：将四麦拉开成 $4\ \mathrm{m}\times 3\ \mathrm{m}$ 房间级分布式阵，(a) 显示真源 $(5.5,3.8)\ \mathrm{m}$ 与候选网格；(b) 在 $90\times 68$ 网格上累加六对高斯相关，六条等时差双曲线在右上角交汇成唯一高亮峰，离散最高分格点 $(5.57,3.84)\ \mathrm{m}$ 距真源仅 $0.08\ \mathrm{m}$。网格步长 $\Delta$ 的最大理想量化误差上界为 $\Delta/2$，最高分格点与欧氏最近格点的细微差异见 [E04-12](#e04-12)。

**实录验证与交棒第 5 章**：在公开 **LOCATA 开发集**（任务 2 第 1 条 15 麦 DICIT 阵列实录）的扬声器 A 单讲段 $[2.59,2.82)\ \mathrm{s}$ 上，用式(4-7)在 $375$～$3000\ \mathrm{Hz}$ 对 $-90^\circ$～$+90^\circ$ 逐度扫描，SRP-PHAT 精准检出 **$+34^\circ$**，与动捕真值 **$+33.64^\circ$** 仅差 $0.36^\circ$。将这个估出的 $+34^\circ$ 交给下游波束形成器的真实听诊与功率对比，将在第 5 章[“把实录估出的方向交给波束”一节](05_beamforming.md#locata-estimated-steering)完整展开。

> 如果多麦对的直达时差已可靠提取且属于同一声源，也可以不扫网格，直接进第 4.4 节解几何方程。

<a name="sec-4-4"></a>

### 4.4 两阶段法的几何解算

一对麦克风测得的距离差 $c\tau_{i1}$ 在平面上是一支双曲线、在三维空间是一叶双曲面。以麦 1 为公共参考，其余 $M-1$ 麦组成非线性几何方程组：

$$d_i(\vec p)=\|\vec p-\vec r_i\|,\qquad
d_i(\vec p)-d_1(\vec p)=c\tau_{i1}\quad(i=2,\ldots,M).\tag{4-8}$$

$M(M-1)/2$ 个麦对中只有 $M-1$ 个独立时差自由度（见 [E04-10](#e04-10)）：一般二维近场定位至少需 3 只不共线麦，三维至少需 4 只（共面仍留上下镜像）。

#### 算例 4-2：直角三麦 TDOA 反演三维方向

**输入**：$z=0$ 平面直角 L 形三麦 $\vec r_1=(0,0,0)$、$\vec r_2=(4,0,0)\ \mathrm{cm}$、$\vec r_3=(0,4,0)\ \mathrm{cm}$，$c=343\ \mathrm{m/s}$，测得 $\tau_{21}=+58.3\ \mu\mathrm{s}$、$\tau_{31}=+82.5\ \mu\mathrm{s}$。

1. **路程差与方向余弦**：$c\tau_{21}\approx 2.00\ \mathrm{cm}$、$c\tau_{31}\approx 2.83\ \mathrm{cm}$。由远场投影 $c\tau_{i1}=-(\vec r_i-\vec r_1)^\top\vec u$ 得 $u_x\approx -0.500$、$u_y\approx -0.707$（注意这是三维单位向量分量，不可各自套一维双麦 $\arcsin$）。
2. **可见域检验与竖直分量**：检查 $u_x^2+u_y^2\approx 0.750\le 1$ 落入单位圆盘内，解得 $u_z=\pm\sqrt{1-0.750}\approx\pm 0.500$（正负号即平面阵上下半球镜像，桌面阵取上半空间 $+0.500$）。
3. **换算方位角与俯仰角**：$\theta=\operatorname{atan2}(u_x,u_y)\approx -144.7^\circ$，$\phi_{\mathrm{el}}=\arcsin(u_z)\approx 30.0^\circ$。将声源置于 $2\ \mathrm{m}$ 处核验球面距离差，与远场偏差不到 $1.5\%$，印证厘米级小阵在中远距可安全采用远场模型。

#### Chan 闭式加权法与 Gauss–Newton / LM 迭代 [★★ 进阶选读]

求解非线性方程组式(4-8)有两条经典工程路径：

1. **Chan 两步闭式加权最小二乘**（[Chan & Ho, *IEEE TSP*, 1994](https://doi.org/10.1109/78.301830)）：第一阶段暂时把参考距离 $R_1=\|\vec p-\vec r_1\|$ 当成增广未知数（因此二维至少需 $4$ 麦、三维需 $5$ 麦），对式(4-8)平方消去 $\|\vec p\|^2$ 化为线性加权方程 $\mathbf G\vec\xi_1=\vec h$；第二阶段再把勾股约束 $R_1^2=\|\vec p-\vec r_1\|^2$ 补回来做一次线性精修：

$$\begin{aligned}
(\vec r_1-\vec r_i)^\top\vec p-b_iR_1&=h_i,\qquad
h_i=\tfrac12\big(b_i^2+\|\vec r_1\|^2-\|\vec r_i\|^2\big)\quad(b_i=c\tau_{i1}),\\
\hat{\vec\xi}_1&=(\mathbf G^\top\mathbf W_{\mathrm{Chan}}^{-1}\mathbf G)^{-1}\mathbf G^\top\mathbf W_{\mathrm{Chan}}^{-1}\vec h,\qquad
\mathbf W_{\mathrm{Chan}}=c^2\mathbf B\mathbf Q\mathbf B,\\
\mathbf G_2\begin{bmatrix}\delta_x^2\\\delta_y^2\end{bmatrix}&\approx\vec y_2,\qquad
\mathbf W'_{\mathrm{Chan}}=4\mathbf B'\operatorname{Cov}(\hat{\vec\xi}_1)\mathbf B'.
\end{aligned}\tag{4-9}$$

其中 $\mathbf B=\operatorname{diag}(d_2,\dots,d_M)$、$\mathbf Q$ 为 TDOA 误差协方差。注意两条工程失效边界：声源贴近参考坐标轴时 $\mathbf B'$ 趋于奇异；强噪声下第二阶段可能解出负平方导致实数开方失败，此时应退回第一阶段解并改走下方迭代精修。

2. **Gauss–Newton / Levenberg–Marquardt（LM）局部迭代**：记实测距离差 $\vec z=[c\tau_{21},\dots,c\tau_{M1}]^\top$、预测值 $h_{i-1}(\vec p)=d_i(\vec p)-d_1(\vec p)$ 与残差 $\vec e_{\mathrm{res}}=\vec z-\vec h(\vec p)$。对残差一阶展开并加入阻尼 $\mu\ge 0$ 防初值跳飞：

$$\begin{aligned}
(\mathbf J^\top\mathbf J+\mu\mathbf I)\,\Delta\vec p&=\mathbf J^\top\vec e_{\mathrm{res}},\\
\vec p_{\mathrm{new}}&=\vec p+\Delta\vec p,
\end{aligned}\tag{4-10}$$

其中雅可比矩阵每行恰为两支麦克风的单位视线向量之差：

$$\vec v_i(\vec p)=\frac{\vec p-\vec r_i}{\|\vec p-\vec r_i\|},\qquad
\mathbf J_{i-1,:}=\vec v_i^\top(\vec p)-\vec v_1^\top(\vec p).\tag{4-11}$$

因为全部距离差共用参考麦 $t_1$ 使误差天然相关，已知误差协方差时改用广义最小二乘（GLS）可进一步压低方差（手算对照见 [E04-14](#e04-14)）。

#### 几何误差放大（GDOP）与近场逆距离参数化

同样 $10\ \mu\mathrm{s}$ 的时延抖动，在正横与端射造成的角度误差天差地别。对 $\tau=(d/c)\sin\theta$ 微分可得**几何精度因子（GDOP）**一阶误差传播：

$$\operatorname{var}(\hat\theta)\approx\left(\frac{c}{d\cos\theta}\right)^2\sigma_\tau^2.\tag{4-12}$$

式(4-12)握着两根杠杆：**孔径 $1/d$**（间距翻倍、误差减半）与**方位余弦 $1/|\cos\theta|$**（偏至 $60^\circ$ 时误差翻倍，逼近 $\pm 90^\circ$ 端射区急剧发散）。同样地，纯水平平面阵在贴近地平面（$\phi_{\mathrm{el}}\to 0^\circ$）处存在剧烈的**垂直精度衰减（VDOP）**，准确测俯仰必须在竖直方向拉出高度差。

![图94：TDOA 双曲线交汇与远场几何精度稀释（GDOP）示意](../figures/fig94_tdoa_hyperbolas_gdop.png)

> **怎么读图 94**：(a) 近场两条双曲线以大夹角相交，同时锁死角度与距离；(b) 同等时延容差下，近场绿块紧致，移至远场后双曲线近乎平行，红块沿径向剧烈拉长。

当说话人凑近到桌面阵几十厘米以内时，若仍套远场平面波模型会产生显著相位失配。在 $3$ 麦阵（$-5,0,+5\ \mathrm{cm}$）距中心 $r=20\ \mathrm{cm}$、$30^\circ$ 处，球面路程差与远场预测相差约 $4$～$5\ \mathrm{mm}$（$4\ \mathrm{kHz}$ 下达 $16^\circ$ 均方根相偏）。可在极坐标网格上以三麦 TDOA 均方根失配寻优：

$$e_m=\frac{\delta_m-\delta_m^{\mathrm{obs}}}{c},\qquad
J_{\mathrm{nf}}=\sqrt{\frac13\sum_{m=1}^3e_m^2}.\tag{4-13}$$

但时差对距离 $r$ 的灵敏度按 $O(1/r^2)$ 衰减，直接以 $r\in[r_{\min},\infty)$ 优化在远场会遭遇无界截断与梯度归零。工程上把变量换成**波前曲率（逆距离）** $\rho=1/r\ge 0$（单位 $\mathrm{m}^{-1}$）：远场平面波对应有界端点 $\rho=0$，贴麦 $20\ \mathrm{cm}$ 对应 $\rho=5\ \mathrm{m}^{-1}$。

分子有理化展开表明相对路程差为 $\Delta r_m(\theta,\rho)=-\vec r_m^\top\vec u+\frac{\rho}{2}r_{m,\perp}^2+O(\rho^2)$（$r_{m,\perp}$ 为阵元到视线的垂直距离），在紧致区域 $(\theta,\rho)\in[-\pi/2,\pi/2]\times[0,\rho_{\max}]$ 内可无缝统一远场与近场（衔接[第 12 章 §12.2](12_acoustic-imaging.md#sec-12-2) 与[第 15 章 §15.3](15_target-extraction-diarization.md#sec-15-3)）。

> 两阶段几何法在多人同时发声时很难把各麦对的多个 TDOA 峰正确配对。第 4.5 节转入频域空间协方差矩阵，用一张角度谱同时定位多个声源。

<a name="sec-4-5"></a>

### 4.5 波束扫描类：Bartlett 与 Capon

> **随读微卡片：为什么从这里起要构造空间协方差 $\hat{\mathbf R}_{xx}$？**
>
> 单帧频域观测 $\vec x[k,\ell]\in\mathbb C^M$ 只是一瞬间的快照，随机噪声上下抖动很大。把 $L$ 帧外积求平均得到 $M\times M$ 厄米矩阵 $\hat{\mathbf R}_{xx}=\frac{1}{L}\sum_{\ell=1}^{L}\vec x[k,\ell]\vec x^H[k,\ell]$，相当于把全部麦对之间的功率与互相关装进同一张账本：
>
> - 对角元记录各麦自身功率，非对角元记录通道间稳定的相位关系；
> - 对 $\hat{\mathbf R}_{xx}$ 做特征分解，等于在 $M$ 维空间里找出能量最大的 $K$ 个正交主轴（张成**信号地板**），与剩下的 $M-K$ 个低能量白噪轴（张成垂直于地板的**噪声铅垂线**）。
> - §4.5 的 Bartlett/Capon 直接在 $\hat{\mathbf R}_{xx}$ 上做波束功率扫描，§4.6 的 MUSIC/ESPRIT 则直接拿信号地板与噪声铅垂线做几何超分辨（数学证明见[第 0 章 §0.3](00_math-foundations.md#sec-0-3)）。

**常规波束扫描（Bartlett 空间谱）**：把延迟求和权重 $\vec w=\vec a(\theta)$ 依次扫过每个候选方向 $\theta$，记录 $L$ 帧平均输出功率（下文省略固定频点 $k$）：

$$P_B(\theta)=\vec a^H(\theta)\hat{\mathbf R}_{xx}\vec a(\theta).\tag{4-14}$$

由于权重只管对齐当前扫描方向、不管别处有没有大嗓门干扰，强干扰的旁瓣会顺着 Bartlett 宽主瓣溢出来，直接把邻近弱目标吞没。

**自适应最小方差扫描（Capon 空间谱）**：[Capon（1969）](https://epsc.wustl.edu/~ggeuler/reading/cam_noise_biblio/capon_1969-ieee-high-resolution_frequency-wavenumber_spectrum_analysis.pdf) 的想法极其犀利——**“边扫边捂住干扰嘴”**。每扫到一个候选角 $\theta$，它都临时求解一次约束最小总输出功率波束（保证当前方向增益为 1，同时动用其余自由度压低全空间总功率），把所得最小输出功率记作该方向的空间谱值：

$$P_C(\theta)=\frac{1}{\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)}.\tag{4-15}$$

式(4-15)的底层正是下一章波束形成的绝对主角——含目标总观测协方差下的最小方差无失真权重 $\vec w_o(\theta)=\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)/(\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta))$，关于该闭式解的完整 Wirtinger 梯度推导、配方法全局最优证明与噪声白化几何，统一安排在[第 5 章 §5.3](05_beamforming.md#sec-5-3)，本章直接聚焦它在定位中的扫描机理。

![图194：Bartlett vs Capon 空间谱与扫描瞬时零陷透视](../figures/fig194_capon_scan_and_mute.png)

> **怎么读图 194**：8 麦半波长线阵同时面对 $-10^\circ$ 弱目标（$0\ \mathrm{dB}$）与 $+15^\circ$ 强干扰（$+15\ \mathrm{dB}$）。(a) 空间谱中，灰虚线 Bartlett 被 $+15^\circ$ 强干扰的旁瓣彻底淹没，完全看不出 $-10^\circ$ 弱目标；蓝实线 Capon 却清晰捞出 $-10^\circ$ 尖峰。(b) 掀开引擎盖看瞄准 $-10^\circ$ 那一瞬间的波束方向图：绿实线 Capon 顺手在 $+15^\circ$ 强干扰处砸出 **$-73.5\ \mathrm{dB}$** 深零陷，把干扰嘴捂死后再量 $-10^\circ$ 的功率，弱目标立刻浮现！

快拍数 $L<M$ 时 $\hat{\mathbf R}_{xx}$ 奇异不可逆，实际实现须施加对角加载并用线性方程组求解代替显式求逆：可采用带功率量纲的**绝对加载** $\hat{\mathbf R}_{xx}+\varepsilon\mathbf I$，或尺度不变的**相对加载** $\hat{\mathbf R}_{xx}+\alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\hat{\mathbf R}_{xx})}{M}\mathbf I$。

需注意带加载分数 $1/(\vec a^H\mathbf R_{\mathrm{dl}}^{-1}\vec a)=\vec w_\varepsilon^H\hat{\mathbf R}_{xx}\vec w_\varepsilon+\varepsilon\|\vec w_\varepsilon\|_2^2$ 额外包含了正则惩罚项，汇报时须标明口径。

#### 算例 4-3：Bartlett 与 Capon——同一个 $\hat{\mathbf R}_{xx}$，两种读法

**设定**：$M=2$ 半波距线阵，单源在 $0^\circ$（功率 $1$），单麦白噪 $\sigma^2=0.25$，理想协方差 $\hat{\mathbf R}_{xx}=\begin{bmatrix}1.25&1\\1&1.25\end{bmatrix}$，行列式 $0.5625$，逆阵 $\hat{\mathbf R}_{xx}^{-1}=\frac{1}{0.5625}\begin{bmatrix}1.25&-1\\-1&1.25\end{bmatrix}$。比较 $0^\circ$（$\vec a_0=[1,1]^\top$）与 $30^\circ$（$\vec a_{30}=[1,+\mathrm{j}]^\top$）：

- **Bartlett（式 4-14）**：$P_B(0^\circ)=4.5$，$P_B(30^\circ)=2.5$，峰谷比仅 **$1.8$**（$2.55\ \mathrm{dB}$）；
- **Capon（式 4-15）**：$q(0^\circ)=8/9\Rightarrow P_C(0^\circ)=1.125$，$q(30^\circ)=40/9\Rightarrow P_C(30^\circ)=0.225$，峰谷比拉大至 **$5.0$**（$6.99\ \mathrm{dB}$）。扫到 $30^\circ$ 时 Capon 自动把 $0^\circ$ 真源泄漏压低至原功率的 $2\%$，从而把非声源背景大幅压平。

> Capon 仍受限于信噪比与矩阵逆的动态范围。若已知或可估计声源数 $K<M$，第 4.6 节直接把信号地板与噪声铅垂线彻底切开，进入子空间超分辨。

<a name="sec-4-6"></a>

### 4.6 子空间类：MUSIC、ESPRIT、宽带聚焦与源数估计

子空间类方法将 $M$ 维观测空间正交拆为 $K$ 维信号子空间与 $M-K$ 维噪声子空间。初读建议主攻 **§4.6.1（MUSIC 与空间平滑）** 和 **§4.6.5（AIC/MDL 源数估计）**，其余标 `[★★ 进阶选读]` 的小节可先读主干结论、按需深挖。

<a name="sec-4-6-1"></a>

#### 4.6.1 MUSIC 与相干多径空间平滑（FBSS）

**三维房间几何直觉**：设 $M=3$ 只麦克风收到 $K=2$ 个不相关声源。两个真实导向矢量在房间地板上撑出整个二维平面（**信号子空间** $\mathbf E_s$），垂直于地板直指天花板的那根铅垂线则是剩下的一维**噪声子空间** $\mathbf E_n$。扫描候选方向 $\theta$，就像手里拿一根固定长度的木棍 $\vec a(\theta)$ 绕圈摆动并量它在铅垂线上的**影子长度** $\|\mathbf E_n^H\vec a(\theta)\|_2$：木棍一旦贴平地板（命中真源），铅垂影子瞬间缩为 $0$，取平方倒数立刻在真源方向捅出一根针状尖峰（[Schmidt, *IEEE TAP*, 1986](https://doi.org/10.1109/TAP.1986.1143830)）：

$$P_{\mathrm{MU}}(\theta)=\frac{1}{\|\mathbf E_n^H\vec a(\theta)\|_2^2}.\tag{4-16}$$

**三步正交性证明**：在窄带模型 $\vec x=\mathbf A\vec s+\vec v$ 下（声源与白噪声 $\mathbf R_{vv}=\sigma^2\mathbf I_M$ 不相关），总体协方差展开为

$$\mathbf R_{xx}=\mathbf A\mathbf R_{ss}\mathbf A^H+\sigma^2\mathbf I_M.\tag{4-17}$$

当 $K<M$、流形 $\mathbf A$ 列满秩且**源协方差严格正定（$\mathbf R_{ss}\succ\mathbf 0$，各源非完全相干）**时，$\mathbf A\mathbf R_{ss}\mathbf A^H$ 秩恰为 $K$。叠加 $\sigma^2\mathbf I_M$ 只把全部特征值平移 $+\sigma^2$、不改特征向量：前 $K$ 个大特征值 $\lambda_i>\sigma^2$ 对应 $\mathbf E_s$，后 $M-K$ 个等于 $\sigma^2$ 的特征值对应 $\mathbf E_n$。

对任一噪声特征向量 $\vec e$ 代入 $\mathbf R_{xx}\vec e=\sigma^2\vec e$ 消去白噪并左乘 $\vec e^H$，得 $(\mathbf A^H\vec e)^H\mathbf R_{ss}(\mathbf A^H\vec e)=0$。因 $\mathbf R_{ss}\succ\mathbf 0$，必有 $\mathbf A^H\vec e=\vec 0$，即每个真源导向矢量与 $\mathbf E_n$ 严格正交（图 95 左半）。若有色噪声 $\mathbf R_{nn}\ne\sigma^2\mathbf I_M$，须左乘白化阵 $\mathbf R_{nn}^{-1/2}$ 同步变换协方差与全部候选导向（见 [E04-11](#e04-11)）。

![图95：MUSIC 子空间正交性与相干多径空间平滑机理](../figures/fig95_music_subspace_smoothing.png)

**算例 4-4（3 麦极简验算）**：$M=3$ 半波距阵，单源在 $0^\circ$（$\vec a_0=[1,1,1]^\top$，无噪），则 $\mathbf R_{xx}=\vec 1\vec 1^\top$（特征值 $3,0,0$），标准正交噪声基取 $\vec e_2=\frac{1}{\sqrt 2}[1,-1,0]^\top$、$\vec e_3=\frac{1}{\sqrt 6}[1,1,-2]^\top$。代入真源 $0^\circ$ 投影全为零、伪谱趋于无穷；代入偏离角 $30^\circ$（$\vec a_{30}=[1,+\mathrm{j},-1]^\top$）投影模方和为 $1+5/3=8/3$，伪谱跌至 $0.375$。

#### 灵魂直觉：相干多径合体坍缩与 2 行空间平滑救场

回到证明最后一步：一旦墙壁反射声是直达声的锁定相干副本（$S_2=q S_1$），$\mathbf R_{ss}$ 的秩瞬间从 $2$ 塌缩成 $1$！原本撑起二维信号地板的两个独立声源，在 4 麦眼中死死焊成了一只**“合体怪兽”**（单列合成向量），二维地板塌成一根一维死棍，噪声铅垂线趁机膨胀，普通 MUSIC 双峰彻底崩盘。

**“两张脸拆穿合体怪兽” 4 麦口算例**：取 $M=4$ 半波长均匀线阵，$-30^\circ$ 直达声与 $+30^\circ$ 反射声等幅同相完全相干。按全书统一正指数导向约定，两者的导向矢量分别为 $\vec a(-30^\circ)=[1,-\mathrm{j},-1,+\mathrm{j}]^\top$ 与 $\vec a(+30^\circ)=[1,+\mathrm{j},-1,-\mathrm{j}]^\top$。

1. **4 麦全阵看到的是一根秩 1 死棍**：两束波死锁相加，四麦观测永远卡在同一个合成矢量上，

$$\vec v=\vec a(-30^\circ)+\vec a(+30^\circ)=[2,\,0,\,-2,\,0]^\top.$$

无论攒多少帧快拍，无噪协方差 $\vec v\vec v^H$ 永远只有 1 个非零特征值（秩 1），普通 MUSIC 绝无可能同时认出 $-30^\circ$ 与 $+30^\circ$！

2. **空间平滑把 4 麦切成两把重叠 3 麦子阵（$P=3, L=2$）**：
    - **前 3 麦子阵（麦 1～3）看到的“第一张脸”**：$\vec u_1=[2,\,0,\,-2]^\top$；
    - **后 3 麦子阵（麦 2～4）看到的“第二张脸”**：$\vec u_2=[0,\,-2,\,0]^\top$。
3. **一眼心算内积——两张脸竟然垂直 $90^\circ$！**

$$\vec u_1^\top\vec u_2 = 2\times 0 + 0\times(-2) + (-2)\times 0 = \mathbf{0}!$$

为什么向右挪一格就暴露了马脚？因为 $-30^\circ$ 与 $+30^\circ$ 两束波经过相邻阵元时相位旋转方向相反（一个顺转 $90^\circ$、一个逆转 $90^\circ$），焊死的合体怪兽一走位，两张子阵快照立刻露馅！将两子阵 $3\times 3$ 协方差平均 $\mathbf R_{\mathrm f}=\frac{1}{2}(\mathbf R_{1:3}+\mathbf R_{2:4})$，两个正交向量瞬间把秩 1 死棍重新撑成二维信号地板（特征值由 $[8,0,0,0]$ 复活为 $[4,2,0]$），$-30^\circ$ 与 $+30^\circ$ 双峰原地满血复活！

![图195：空间平滑“两张脸拆穿合体怪兽”机理与 MUSIC 双峰复活](../figures/fig195_music_spatial_smoothing_monster.png)

> **怎么读图 195**：(a) 4 麦合体锁成秩 1 死棍 $[2,0,-2,0]^\top$，蓝框与绿框分别切出前 3 麦与后 3 麦重叠子阵；(b) 两张子阵向量严格垂直 $90^\circ$（$\vec u_1^\top\vec u_2=0$），立刻把信号秩从 1 撑回 2；(c) 实算 MUSIC 伪谱对照：红虚线未平滑在 $\pm 30^\circ$ 彻底崩盘，绿实线经 2 行前向空间平滑后精准复活 $\pm 30^\circ$ 双峰！

**前后向空间平滑（FBSS）与阵元容量**：一般均匀线阵切出 $L$ 个 $P$ 元重叠子阵（$M=P+L-1$），前向平滑需 $L\ge K$ 与 $P>K$，最少要 $M\ge 2K$ 支麦（容量 $\lfloor M/2\rfloor$）。利用线阵中心对称性引入反对角全 1 交换阵 $\mathbf J$，将前向平滑阵与其共轭倒序平均构成**前后向空间平滑（FBSS，[Pillai & Kwon, *IEEE TASSP*, 1989](https://doi.org/10.1109/29.17496)）**：

$$\mathbf R_{\mathrm{fb}}=\frac{1}{2}\big(\mathbf R_{\mathrm f}+\mathbf J\mathbf R_{\mathrm f}^*\mathbf J\big).\tag{4-18}$$

一般相位下 FBSS 可把最少阵元要求降至 $M\ge\lceil 3K/2\rceil$（容量升至 $\lfloor 2M/3\rfloor$），但需付出子阵孔径缩小的代价，且特定简并相位下仍可能掉秩（见 [E04-04](#e04-04)）。

**12 行自包含 MUSIC + 2 行空间平滑微代码（牢记 `eigh` 升序陷阱！）**：调用 `np.linalg.eigh` 时特征值按**从小到大升序**返回，因此噪声子空间一定在**前段** `evecs[:, :P - K]`——若误按降序切片写成 `evecs[:, K:]`，会把信号特征向量当成噪声，反手在真实声源方向砸出深坑！完整可运行对比见[微玩具 Toy 05（4 麦相干 MUSIC 与空间平滑）](../micro_toys/toy05_music_spatial_smooth.py)：

```python
import numpy as np

def music_fss_db(R, K=2, smooth=True, grid_deg=np.linspace(-90, 90, 361)):
    # 1. 2 行前向空间平滑：4 麦切前/后 3 麦重叠子阵平均，复活秩 2
    Rm = 0.5 * (R[:3, :3] + R[1:4, 1:4]) if smooth else R
    P = Rm.shape[0]
    # 2. eigh 按升序返回：前 P-K 列才是噪声子空间！（切错方向会反向挖坑）
    _, evecs = np.linalg.eigh(Rm)
    En = evecs[:, : P - K]
    # 3. 批量计算所有扫描角到噪声子空间的投影能量并取倒数
    A = np.exp(+1j * np.pi * np.arange(P)[:, None] * np.sin(np.deg2rad(grid_deg)))
    denom = np.real(np.sum(A.conj() * ((En @ En.conj().T) @ A), axis=0))
    spec = 1.0 / np.maximum(denom, 1e-12)
    return 10.0 * np.log10(spec / spec.max())
```

```bash
# 运行基线看 2 行平滑复活 (-20°, +25°)，再亲手触发相干坍缩与 eigh 切片写反故障
python micro_toys/toy05_music_spatial_smooth.py
python micro_toys/toy05_music_spatial_smooth.py --break coherent_sources
python micro_toys/toy05_music_spatial_smooth.py --break wrong_order
python micro_toys/toy05_music_spatial_smooth.py --student
```

#### root-MUSIC：均匀线阵多项式求根

对均匀线阵，**root-MUSIC** 用复平面多项式求根代替角度网格扫描。按全书正指数导向约定令 $z=e^{+\mathrm{j}\frac{2\pi d}{\lambda}\sin\theta}$、$\vec a(z)=[1,z,\dots,z^{M-1}]^\top$，记噪声投影阵 $\mathbf Q=\mathbf E_n\mathbf E_n^H$。在单位圆 $|z|=1$ 上 $z^*=z^{-1}$，把 $\vec a^H(z)\mathbf Q\vec a(z)=0$ 延拓并通乘 $z^{M-1}$，得 $2(M-1)$ 次多项式（系数按斜对角线求和）：

$$\begin{aligned}
c_r&=\sum_{n-m=r}Q_{mn}\quad\big(-(M-1)\le r\le M-1\big),\\
p(z)&=z^{M-1}\sum_{r=-(M-1)}^{M-1}c_r z^r=0.
\end{aligned}\tag{4-19}$$

由 $\mathbf Q$ 厄米对称可得 $c_{-r}=c_r^*$，因此所有非圆上根必沿同一射线成**共轭倒数对** $(z_0,1/z_0^*)$ 跨立单位圆内外；无噪真源是单位圆上的二重根，加噪后裂成紧贴单位圆内外的一对镜像根。取圆内最靠近 $|z|=1$ 的 $K$ 个根，由 $\hat\theta_k=\arcsin\bigl(\frac{\lambda}{2\pi d}\arg z_k\bigr)$ 即免网格读出连续角度（三麦精确因式分解 $p(z)=-\frac{1}{3}(z-1)^2(z^2+4z+1)$ 见 [E04-19](#e04-19)）。

> 语音跨多频点时，最轻量的非相干宽带叠加是直接聚合噪声投影分母 $P_{\mathrm{incoh}}(\theta)=[\sum_f\|\mathbf E_n^H(f)\vec a(f,\theta)\|_2^2]^{-1}$，不人为抬高高噪频点权重。初读完成本节后，可直接跳读 [§4.6.5 源数估计](#sec-4-6-5)；§4.6.2～§4.6.4 可按需选读。

<a name="sec-4-6-2"></a>

#### 4.6.2 旋转不变子空间法（LS/TLS-ESPRIT 与 UCA-ESPRIT） [★★ 进阶选读]

当阵列存在平移距离为 $\Delta d$ 的一对相同子阵（如均匀线阵的前 $P$ 麦与后 $P$ 麦），**ESPRIT**（[Roy & Kailath, *IEEE TASSP*, 1989](https://doi.org/10.1109/29.32276)）直接把空间物理平移转化为复平面相位旋转 $\zeta_k=e^{+\mathrm{j}2\pi\Delta d\sin\theta_k/\lambda}$，免网格扫峰、一步特征分解求全部角度。

三麦单源玩具例一眼看透：半波长阵 $30^\circ$ 真源导向 $\vec a=[1,\mathrm{j},-1]^\top$，前两行 $\vec e_1=[1,\mathrm{j}]^\top$、后两行 $\vec e_2=[\mathrm{j},-1]^\top=\mathrm{j}\vec e_1$，旋转因子 $\Psi=\mathrm{j}$ 的辐角 $+\pi/2$ 立即反演出 $30^\circ$。一般多源须从**同一全阵协方差**提取信号子空间 $\mathbf E_s=\mathbf A\mathbf T$，再用选行矩阵 $\mathbf J_1,\mathbf J_2$ 切出两子块（不可分别分解两子阵，否则换基阵不同会破坏相似性，见 [E04-13](#e04-13)）：

$$\begin{aligned}
\mathbf E_{s1}&=\mathbf J_1\mathbf E_s=\mathbf A_1\mathbf T,\qquad
\mathbf E_{s2}=\mathbf J_2\mathbf E_s=\mathbf A_1\mathbf D\mathbf T,\\
\mathbf E_{s2}&=\mathbf E_{s1}\boldsymbol\Psi,\qquad
\boldsymbol\Psi=\mathbf T^{-1}\mathbf D\mathbf T.
\end{aligned}\tag{4-20}$$

$$u_k=\frac{\lambda\arg\hat\zeta_k}{2\pi\Delta d},\qquad
\theta_k=\arcsin(u_k).\tag{4-21}$$

由于相似变换 $\mathbf T^{-1}\mathbf D\mathbf T$ 严格保持特征值不变，$\boldsymbol\Psi$ 的 $K$ 个特征值恰为 $\zeta_1,\dots,\zeta_K$。有噪有限快拍下，最小二乘（LS）与同时兼顾两子块扰动的总体最小二乘（TLS，对 $[\mathbf E_{s1},\mathbf E_{s2}]$ 作 SVD 分块 $\mathbf V$）给出：

$$\widehat{\boldsymbol\Psi}_{\mathrm{LS}}=\mathbf E_{s1}^{+}\mathbf E_{s2},\qquad
\widehat{\boldsymbol\Psi}_{\mathrm{TLS}}=-\mathbf V_{12}\mathbf V_{22}^{-1}.\tag{4-22}$$

![图141 root-MUSIC 单位圆求根与 ESPRIT 双子阵平移不变性](../figures/fig141_root_music_esprit_geometry.png)

> **怎么读图 141**：左图展示 root-MUSIC 在复平面上的 8 麦求根结果——两颗绿星信号根贴近单位圆 $|z|=1$，其中上半圆对应 $+34.0^\circ$、下半圆对应 $-26.0^\circ$，圆外各配一颗共轭倒数伙伴，红圈杂散根则远离单位圆；右图把 6 麦线阵切为阵元 1～5 与 2～6 两个平移 $\Delta$ 的重叠子阵，遵循式(4-19)/(4-20)的正指数导向约定 $\phi_k=e^{+\mathrm{j}\kappa\Delta\sin\theta_k}$，经旋转不变方程 $\mathbf U_{S2}=\mathbf U_{S1}\boldsymbol\Psi$ 求特征值直出 DOA。

**均匀圆阵相位模式 ESPRIT（UCA-ESPRIT）**：考虑半径为 $r$、极角 $\gamma_m=2\pi m/M$ 的开放均匀圆阵，采用 $0$-based 索引与数学极角 $\varphi=\pi/2-\theta$。它在阵元域没有平移不变性。

对圆周做离散傅里叶变换并按柱贝塞尔函数做径向均衡 $w_n=1/[\mathrm{j}^n J_n(\kappa r)]$（矩阵 $\mathbf B_{\mathrm{pm}}$）后，模式域导向化为等步进范德蒙德向量，恢复旋转不变性（[Mathews & Zoltowski, *IEEE TSP*, 1994](https://doi.org/10.1109/78.317861)）：

$$\begin{aligned}
b_n(\varphi)&=\frac{1}{M}\sum_{m=0}^{M-1}e^{-\mathrm{j}n\gamma_m}a_m(\varphi)
=\mathrm{j}^n J_n(\kappa r)e^{-\mathrm{j}n\varphi}+\varepsilon_n(\varphi),\\
\tilde{\vec a}(\varphi)&=\mathbf B_{\mathrm{pm}}\vec a(\varphi)
\approx\big[e^{+\mathrm{j}N_m\varphi},\ldots,1,\ldots,e^{-\mathrm{j}N_m\varphi}\big]^\top,\\
\tilde{\vec a}_2(\varphi)&\approx e^{-\mathrm{j}\varphi}\tilde{\vec a}_1(\varphi).
\end{aligned}\tag{4-23}$$

因径向均衡非酉变换，分解前须先按模式噪声协方差 $\mathbf W_n=\mathbf B_{\mathrm{pm}}\mathbf B_{\mathrm{pm}}^H$ 白化、提取子空间后再反白化，并注意开放圆阵在 $J_n(\kappa r)=0$ 处存在奇异零频（复算与 $M=8$ 对照 $M=4$ 混叠见 [E04-22](#e04-22)）。

<a name="sec-4-6-3"></a>

#### 4.6.3 宽带相干子空间聚焦（CSSM / RSS / WAVES / TOPS） [★★ 进阶选读]

同一方向在不同频点对应不同的导向“刻度尺”，直接相加各频点协方差会把空间峰冲糊。**相干信号子空间方法（CSSM，[Wang & Kaveh, 1985](https://doi.org/10.1109/TASSP.1985.1164667)）**先用聚焦矩阵 $\mathbf T_j$ 将各频点流形旋转对齐至参考频点 $f_0$ 再跨频平均，既攒足快拍又借跨频相位变化解开相干反射；**RSS**（[Hung & Kaveh, 1988](https://doi.org/10.1109/29.1655)）进一步强制酉约束 $\mathbf T_j\mathbf T_j^H=\mathbf I_M$（由 SVD 得最优解 $\mathbf T_j=\mathbf V\mathbf U^H$），避免非酉聚焦着色噪声（图 48、图 49）。

另一路线 **TOPS**（[Yoon 等, 2006](https://doi.org/10.1109/TSP.2006.872581)）免去粗扫聚焦初值，直接把参考信号子空间按频移阵 $\boldsymbol\Phi(\Delta f_j,\theta)$ 搬移到各频点检验正交降秩。RSS 酉聚焦正交 Procrustes 证明、WAVES 与 TOPS 降秩完整推导见[进阶深度手册：宽带子空间聚焦](../deep-dives/doa-bf-advanced.md#sec-2-1)：

$$\begin{aligned}
\mathbf R_{xx,f}&=\frac{1}{J}\sum_{j=1}^J \mathbf T_j\mathbf R_{xx}(f_j)\mathbf T_j^H
=\frac{1}{J}\sum_{j=1}^J\widetilde{\mathbf A}_j\mathbf R_{ss,j}\widetilde{\mathbf A}_j^H
+\frac{1}{J}\sum_{j=1}^J\sigma_j^2\mathbf T_j\mathbf T_j^H.
\end{aligned}\tag{4-24}$$

$$\begin{aligned}
\mathbf D(\theta)&=\Bigl[\mathbf U_1^H(\theta)\mathbf E_n(f_1),\,\ldots,\,\mathbf U_{J-1}^H(\theta)\mathbf E_n(f_{J-1})\Bigr],\\
P_{\mathrm{TOPS}}(\theta)&=\frac{1}{\sigma_{\min}\big(\mathbf D(\theta)\big)}.
\end{aligned}\tag{4-25}$$

![图48 非酉聚焦后的信号与噪声特征值](../figures/fig48_focus_noise.png)

![图49 相干源的两频导向与酉聚焦](../figures/fig49_coherent_frequency_rank.png)

> **怎么读图 48 与图 49**：图 48 揭示非酉聚焦的危险——未白化时正交纯噪声轴功率被拉升至 $5$、盖过目标轴 $3$，须经联合白化或改用酉聚焦才能把目标轴拉回第一（[E04-17](#e04-17)）。图 49 用三幅子图展示双频相干去相干：(a) $1\ \mathrm{kHz}$（蓝）与 $3\ \mathrm{kHz}$（橙斜纹）单频协方差均只有单个大特征值 $8.0$（秩 1）；(b) 未聚焦直接跨频平均仍卡死在秩 1（$\lambda_1=8.0$）；(c) 经酉聚焦对齐 $3\ \mathrm{kHz}$ 阵元后，双频源比正交（$-\mathrm{j}$ vs $+\mathrm{j}$），跨频平均立刻恢复出 $\lambda_1=\lambda_2=4$ 的满秩二维信号子空间（[E04-18](#e04-18)）。

<a name="sec-4-6-4"></a>

#### 4.6.4 强混响直达路径筛选（DPD / DP-RTF / CDR） [★★ 进阶选读]

面对强混响，另一条思路是先筛出直达声主导的干净时频格再定位（牢记单频秩为 1 或相干度为 1 不代表只有直达声——直达与单条强反射相干叠加仍秩 1，反例见 [E04-20](#e04-20)）。三条代表筛选工具的完整推导均收归[进阶深度手册：强混响直达路径筛选](../deep-dives/doa-bf-advanced.md#sec-2-3)，此处汇总核心方程与适用条件：

1. **直达占优检验（DPD，[Nadiri & Rafaely, 2014](https://doi.org/10.1109/TASLP.2014.2337846)）**：在球谐域做局部“时间 × 邻频”平滑，以最大与次大奇异值比 $\sigma_1/\sigma_2$ 筛出单径起振格（见下方图 142(a)）。
2. **直达相对传递函数（DP-RTF，[Li 等, 2016](https://www.gipsa-lab.grenoble-inp.fr/~laurent.girin/papers/Li_et_al_TASLP_2016.pdf)）**：利用两通道帧域卷积传递函数（CTF）交换律消去未知源序列，在两抽头 $Q=2$ 下由线性回归首分量 $b_0/a_0$ 提取直达比（[E04-21](#e04-21)）：

$$\vec z_p=[x_p,\,x_{p-1},\,y_{p-1}]^\top,\qquad
\vec g=[b_0/a_0,\,b_1/a_0,\,-a_1/a_0]^\top,\qquad
y_p=\vec z_p^\top\vec g.\tag{4-26}$$

3. **双麦盲相干扩散比（$\mathrm{CDR}_{\mathrm{nodir}}$，[Schwarz & Kellermann, 2015](https://doi.org/10.1109/TASLP.2015.2418571)）**：借助已知扩散相干 $\Gamma_n(f)=\operatorname{sinc}(2fd/c)$ 与单位模直达相干 $|\Gamma_s|=1$ 消去未知角度，闭式估出直达混响比与权重 $w_{\mathrm{CDR}}=\hat\gamma/(\hat\gamma+1)$（直流处 $|\Gamma_n|\ge 1-\varepsilon_{\mathrm{cdr}}$ 不可辨识，[E04-23](#e04-23)）：

$$\begin{aligned}
a&=|\Gamma_x-\Gamma_n|^2,\qquad
b=|\Gamma_x|^2-\Gamma_n\operatorname{Re}\{\Gamma_x\},\qquad
c_0=|\Gamma_x|^2-1,\\
\widehat{\mathrm{CDR}}_{\mathrm{nodir}}&=\frac{b+\sqrt{b^2-ac_0}}{1-|\Gamma_x|^2}.
\end{aligned}\tag{4-27}$$

<a name="sec-4-6-5"></a>

#### 4.6.5 声源个数估计（AIC 与 MDL 信息准则）

MUSIC、ESPRIT 与 TOPS 都要求先知道独立源数 $K<M$。手工设特征值间隙阈值在低信噪比下极易摇摆，[Wax & Kailath（*IEEE TASSP*, 1985）](https://doi.org/10.1109/TASSP.1985.1164557) 在 $N\ge M$ 独立复高斯快拍与白噪声假设下给出免阈值的 **AIC / MDL** 信息准则。

**核心直觉——拿算术均值除以几何均值量“尾巴平不平”**：对候选源数 $k\in\{0,\dots,M-1\}$，把末尾 $M-k$ 个较小特征值归为白噪尾部，算出算术均值 $a_k$ 与几何均值 $g_k$：

$$a_k=\frac{1}{M-k}\sum_{i=k+1}^{M}\hat\lambda_i,\qquad
g_k=\left(\prod_{i=k+1}^{M}\hat\lambda_i\right)^{1/(M-k)}.\tag{4-28}$$

白噪声在所有噪声方向功率相等，理想尾巴是一排齐平的柱子。由均值不等式，$a_k/g_k\ge 1$ 恒成立，**当且仅当尾巴全等时取等号 $a_k/g_k=1$（$\ln(a_k/g_k)=0$）**。一秒心算：纯平尾巴 $[1,1]$ 得 $a/g=1$；若漏切一个信号变成 $[9,1]$，算术均值 $5$、几何均值 $3$，$a/g=5/3\approx 1.67$ 立刻报警！再计入 $k$ 维复子空间与特征值的实自由参数账单 $\nu_k=k(2M-k)+1$（去掉常数 $+1$），便导出复高斯 AIC 与 MDL 评分：

$$\begin{aligned}
F_k&=N(M-k)\ln\!\left(\frac{a_k}{g_k}\right),\\
\mathrm{AIC}(k)&=2F_k+2k(2M-k),\qquad
\mathrm{MDL}(k)=F_k+\frac{k(2M-k)}{2}\ln N,\\
\hat K&=\underset{0\le k<M}{\arg\min}\;\mathrm{Score}(k).
\end{aligned}\tag{4-29}$$

把 MDL 乘 2 换到与 AIC 相同的两倍负对数似然标尺（$2F_k+k(2M-k)\ln N$）即可看清分工：$N\ge 8$ 时 $\ln N>2$，**MDL 惩罚更重且大样本严格相合**（选对真源数概率趋于 $100\%$）；**AIC 惩罚较轻**，弱源小样本下不易漏检，但大样本下仍有固定过估概率。

**算例 4-5（MDL 与 AIC 决策分歧速算）**：设 $M=4, N=100$。对样本特征值 $[9,4,1.1,0.9]$，MDL 四行总分依次为 $171.4,\,86.4,\,\mathbf{28.6},\,34.5$，在 $k=2$ 处清晰触底。

若把噪声底微拉开为 $[9,4,1.2,0.8]$，拟合下降 $F_2\approx 4.08$：此时 MDL（惩罚增 $6.91$）稳守 $\hat K_{\mathrm{MDL}}=2$（$31.71<34.54$），而 AIC（两倍拟合降 $8.16>$ 惩罚增 $6$）会过估为 $\hat K_{\mathrm{AIC}}=3$（$30.0<32.16$）。注意两者标尺差 2 倍，不可跨准则直接比数字大小；有色噪声、相干降秩与重叠帧相关性对 MDL 的影响见 [E04-05](#e04-05) 与 [E04-06](#e04-06)。

![图142 强混响直达检验（DPD）与 AIC/MDL 源数拐点](../figures/fig142_dpd_reverb_aic_mdl.png)

> **怎么读图 142**：(a) 强混响时频格的 DPD 直达主导测试——绿框标出局部奇异值比 $\sigma_1/\sigma_2\ge 4.5$ 的直达起振格（保留用于 DOA），浅色格为多反射混响尾音（剔除）；(b) 上图为 8 麦样本协方差降序特征值谱，红虚线切开 2 个高信号柱与 6 个平坦噪声底；下图同标尺对比 `AIC(k)/2`（橙虚线）与 `MDL(k)`（蓝实线），二者在真实源数 $\hat K=2$ 处精准触底形成拐点。

<a name="sec-4-7"></a>

### 4.7 稀疏重构与学习式定位

当快拍极少（甚至单快拍）时可引入**空间稀疏先验**；当强混响难以用解析方程刻画时则转向**数据驱动深度定位网络**。先用三代演进总表串起全章技术脉络：

| 演进代际 | 代表算法 | 解决的核心痛点 | 关键数学/结构改动 | 核心依赖前提 |
|---|---|---|---|---|
| **第一代：经典解析（§4.2～§4.6）** | GCC/SRP-PHAT、Capon、MUSIC、ESPRIT | 在解析传播模型下快速找单源或多源方向 | 相位白化、多对投票、自适应零陷或子空间正交分解 | 几何标定准；子空间类需充足快拍、源数 $K$ 与白噪 |
| **第二代：稀疏与无网格（§4.7 前）** | LASSO、L1-SVD、OMP、SBL、FRIDA、ANM | 极少快拍（含单快拍）与消除网格量化劈裂 | $\ell_1/\ell_{2,1}$ 凸松弛、自动相关性剪枝或托普利茨 SDP | 空间稀疏先验；离散字典怕离网格失配，ANM 受 SDP 算力约束 |
| **第三代：神经 SELD（§4.7 后）** | SELDnet、SALSA-Lite、CST-former、Neural-SRP、ACCDOA、SAID | 强混响非平稳场景下“定位 + 识别 + 测距”联合输出 | 物理对齐空谱特征（FOA 声强 / 归一化 IPD）+ 深度骨干 | 训练数据覆盖目标几何与混响，跨阵跨房须重验泛化 |

#### 稀疏与无网格定位精要 [★★ 进阶选读]

在密集角度字典 $\boldsymbol\Phi\in\mathbb C^{M\times N_g}$（$N_g\gg M$）上，复数 **LASSO** 通过 $\ell_1$ 菱形尖角将非声源格点压零（ISTA 软阈值求解）；**L1-SVD**（[Malioutov 等, 2005](https://doi.org/10.1109/TSP.2005.850882)）先 SVD 压缩多快拍再用 $\ell_{2,1}$ 行联合稀疏范数；**OMP** 贪心选原子最快但难回溯；**稀疏贝叶斯学习（SBL，[Gerstoft 等, 2016](https://doi.org/10.1109/LSP.2016.2598550)）**给每格赋独立先验方差自动剪枝，免调全局正则系数。

然而所有离散字典方法都躲不开**离网格基底失配**：8 元 ULA 配 $5^\circ$ 字典时，真源落格点 $10.0^\circ$ 精准收束为唯一原子；移至格间 $12.5^\circ$ 后，能量立刻劈成 $10^\circ$（$49.1\%$）与 $15^\circ$（$50.9\%$）并渗出假旁瓣、残差跃升 $1.75$ 倍（复算见 [E04-24](#e04-24)）。

**无网格方法**则在连续角度域直接恢复：**FRIDA**（[Pan 等, 2017](https://doi.org/10.1109/ICASSP.2017.7952744)）借贝塞尔映射与零化滤波器反解任意平面阵；**原子范数最小化（ANM，[Tang 等, 2013](https://doi.org/10.1109/TIT.2013.2277451)）**借 Carathéodory–Vandermonde 分解化为托普利茨半定规划（SDP），但计算量随 $M$ 增长较快。SBL 迭代推导、ANM 的 SDP 方程及 Candès 分离度定理完整证明见[进阶深度手册：稀疏与无网格恢复](../deep-dives/doa-bf-advanced.md#sec-3-1)。

#### 学习式定位与神经 SELD 演进

神经声音事件定位与检测（SELD）沿着两条主线演进。第一条主线是**前端特征物理对齐**：从原始复谱走向 FOA 伪声强矢量与 **SALSA / SALSA-Lite** 频点对齐 IPD，并配合 **CST-former** 三轴注意力或 **Neural-SRP / IPDnet**。

第二条主线是**输出表示统一**：单轨 **ACCDOA** 用矢量指向编码 DOA、用模长编码活动分，多轨 **mACCDOA + ADPIT** 则用于解耦同类重叠源；注意模长既不是物理距离，未经校准也不是概率。

复用开源基线时务必核对 **DCASE Task 3 历届输出契约**：2023（STARSS23）只评方向；2024 首次并入声源距离；2025 转向常规视频立体声并把第三分量改为米制距离；2026 升级为[语义声学成像](https://dcase.community/challenge2026/task-semantic-acoustic-imaging-for-sound-event-localization-and-detection-from-spatial-audio-and-audiovisual-scenes)，以 4 通道输入预测稠密空间能量掩码，代表工作如 **SAID**（[arXiv:2609.31492v1](https://arxiv.org/html/2609.31492v1)，DCASE 2026 Workshop 录用），详见[空间处理研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md#said-semantic-imaging)。详细模型对比表同收归[进阶深度手册](../deep-dives/doa-bf-advanced.md#sec-3-3)。

![图143 稀疏网格泄漏 vs 无网格定位与神经 SELD（ACCDOA）](../figures/fig143_sparse_gridless_seld_accdoa.png)

> **怎么读图 143**：左半对照离散字典离网格声源的能量劈裂与假旁瓣泄漏，以及无网格连续恢复的精准落点；右半展示 ACCDOA 统一矢量表示——方向指明方位、模长越过门限即判活跃。

#### 工程上线四道核对关

落地定位模块或对接开源库（如 `pyroomacoustics`、`doatools`、ODAS 等；接口差异见[空间处理研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md)）时，建议先过四关：① **轴序与角度零点**：核对坐标 `(通道, 空间维)`、STFT `(通道, 频点, 帧)` 及自 $+y$ 顺时针计角约定；② **病态保护**：Capon 遇少快拍或高条件数时加大相对加载或平滑回退 SRP-PHAT，不输出 `NaN`；③ **物理常量同步**：固定记录采样率、通道接线序、环境声速与有效语音频带；④ **跨阵泛化验证**：引入神经 SELD 须在同口径跨房间验证集上确证优于解析基线。

<a name="sec-4-8"></a>

### 4.8 定位算法总对比与分辨率边界

下表横向总结全章八类定位方法的输入输出、源数先验、核心前提与典型失效模式：

| 方法 | 输入与输出 | 需预设源数 | 核心前提 | 典型失效模式 | 主导计算 |
|---|---|---|---|---|---|
| GCC-PHAT | 双通道 → 单主 TDOA | 否 | 单主导源、足够带宽、同步 | 多源难配对、低 DRR 错峰、死频段放大 | $O(N\log N)$ |
| SRP-PHAT | 多麦对 → 空间响应图 | 多峰需规则 | 几何与声速准 | 网格误差、强多径假峰 | $O(N_{\mathrm{grid}}M^2)$（可加速） |
| Bartlett | 协方差 → 常规空间谱 | 否 | 导向模型准 | 主瓣宽、强干扰旁瓣吞弱源 | $O(TM^2+N_{\mathrm{grid}}M^2)$ |
| Capon | 协方差 → 自适应谱 | 否 | 加载可逆、流形准 | 少快拍病态、相干多径、流形失配 | $O(M^3+N_{\mathrm{grid}}M^2)$ |
| MUSIC / root-MUSIC | 噪声子空间 → 伪谱/根 | **是** | $K<M$、源满秩、白噪 | 源数错、相干源塌缩、标定误差 | $O(M^3)$（+ 扫描） |
| ESPRIT | 平移/模式子阵 → 参数 | **是** | 平移子阵或模式均衡 | 几何失配、相干源、混叠、贝塞尔零点 | $O(M^3)$ |
| 稀疏 / 无网格 | 字典或 SDP → 少数 DOA | 视正则 | 空间稀疏、满足分离度 | 离网格失配、SDP 开销 | 视求解器 |
| 神经 SELD | 空谱特征 → DOA/事件/掩码 | 视输出头 | 训练域覆盖几何与混响 | 域外失配、置信度未校准 | 视骨干与硬件 |

向第 9 章追踪器或第 5 章波束形成器输出角度时，应同时附带**峰背比显著度**、**圆周帧间一致性**与 **VAD 静音冻结门控**。定位角度哪怕只偏几度，到了下一章含目标自适应波束里都可能引发超过 $20\ \mathrm{dB}$ 的剧烈目标自消——下面先用重复抽样与 CRLB 标定定位的物理精度地板，再在[第 5 章](05_beamforming.md)系统解决波束形成与抗失配问题。

<a name="sec-4-8-1"></a>

#### 4.8.1 双源分辨率：先规定成功，再重复抽样

为量化近距双源分离边界，在 $M=8$ 元半波距 ULA 上放置 $\pm\Delta\theta/2$ 两个不相关窄带源（无混响），每组同输入配对重复 $200$ 次独立试验，要求同时检出两峰且两角绝对误差均不超过 $3^\circ$ 才记成功（复算见 [E04-08](#e04-08)）：

| 观测条件 | 算法 | $\Delta\theta=50^\circ$ | $\Delta\theta=15^\circ$ | $\Delta\theta=8^\circ$（窄于 $14^\circ$ 主瓣） |
|---|---|---:|---:|---:|
| $20\ \mathrm{dB}$、$400$ 快拍 | Bartlett | $200/200$ | $200/200$ | $0/200$ |
| $20\ \mathrm{dB}$、$400$ 快拍 | Capon（$\alpha_{\mathrm{dl}}=10^{-6}$） | $200/200$ | $200/200$ | **$200/200$** |
| $20\ \mathrm{dB}$、$400$ 快拍 | MUSIC（$K=2$） | $200/200$ | $200/200$ | **$200/200$** |
| $0\ \mathrm{dB}$、$64$ 快拍 | Bartlett | $200/200$ | $197/200$ | $0/200$ |
| $0\ \mathrm{dB}$、$64$ 快拍 | Capon（$\alpha_{\mathrm{dl}}=10^{-6}$） | $200/200$ | $200/200$ | $0/200$ |
| $0\ \mathrm{dB}$、$64$ 快拍 | MUSIC（$K=2$） | $200/200$ | $200/200$ | **$99/200$** |

高信噪比充足快拍下，Capon 与 MUSIC 均能突破瑞利主瓣实现 $8^\circ$ 超分辨；一旦退到 $0\ \mathrm{dB}$、$64$ 快拍，Capon 彻底失守、给定精确源数的 MUSIC 也跌至 $49.5\%$。离开信噪比、快拍数与源数先验空谈“超分辨”没有工程意义。

<a name="sec-4-8-2"></a>

#### 4.8.2 理论精度下界：窄带 ULA 与宽带 Knapp–Carter CRLB

**克拉美–罗下界（CRLB）**给出给定阵列几何、信噪比和观测时长下，任何局部无偏估计器都越不过的方差地板。以下直接列出窄带 $M$ 元均匀线阵确定性单源模型（[Stoica & Nehorai, 1989](https://doi.org/10.1109/29.17564)）与宽带双通道平稳高斯随机源模型（Knapp–Carter）的闭式下界（完整的分块 Schur 补消元与 Whittle 对数似然二阶导证明详见[进阶深度手册：CRLB 完整证明](../deep-dives/doa-bf-advanced.md#sec-4-1)）：

$$\begin{aligned}
\eta(\theta)&=\frac{2\pi d}{\lambda}\cos\theta,\qquad
G_\theta=M(M^2-1)\eta^2(\theta),\\
\mathrm{CRLB}(\theta)&=\frac{6}{L_{\mathrm{snap}}\,\mathrm{SNR}\,G_\theta}\quad(\mathrm{rad}^2).
\end{aligned}\tag{4-30}$$

$$\sigma_\tau^2\ge\left[8\pi^2 T\int_0^B f^2\,
\frac{|\gamma_{12}(f)|^2}{1-|\gamma_{12}(f)|^2}\,\mathrm{d}f\right]^{-1}\quad(\mathrm{s}^2).\tag{4-31}$$

牢记式(4-30)与式(4-31)揭示的四条物理规律：

1. **端射退化**：$\theta\to\pm 90^\circ$ 时 $\cos\theta\to 0$，标准差下界按 $(\cos\theta)^{-1}$ 急剧恶化；
2. **固定间距 $1/M^3$ vs 固定孔径 $1/M$**：固定间距 $d$ 外扩阵元（孔径同步变大），方差按 $1/M^3$ 骤降；固定外壳总孔径 $D=(M-1)d$ 仅内部加密阵元，方差只按 $1/M$ 线性改善；
3. **随机源低 SNR 修正**：随机高斯源模型在式(4-30)上多乘因子 $(1+\frac{1}{M\cdot\mathrm{SNR}})$，极低信噪比下转为 $1/\mathrm{SNR}^2$ 恶化；
4. **局部曲率盲区**：CRLB 只刻画真值邻域局部曲率，不检查 $d>\lambda/2$ 引发的全局空间混叠（单通道已知波形局部 Fisher 信息手算见 [E04-15](#e04-15)）。

**算例 4-6（6 麦桌面阵 CRLB 速算）**：设 $M=6, d=1.4\ \mathrm{cm}, f=1\ \mathrm{kHz}, c=343\ \mathrm{m/s}$；在基准条件 $L_{\mathrm{snap}}=100, \mathrm{SNR}=10\ \mathrm{dB}, \theta=0^\circ$ 下，五因子相乘得 $100\times 10\times 210\times 0.0658\times 1\approx 1.38\times 10^4$，方差下界 $4.34\times 10^{-4}\ \mathrm{rad}^2$，对应角度标准差下界 **$1.19^\circ$**。

由此一键缩放：信噪比降 $10\ \mathrm{dB}$ 时升至 $3.78^\circ$，升 $10\ \mathrm{dB}$ 或快拍增 $10$ 倍时缩至 $0.38^\circ$，偏角转至 $60^\circ$ 则因 $\cos 60^\circ=0.5$ 使标准差翻倍至 $2.39^\circ$。

![图144 双源分辨阈值曲线与窄带 ULA / 宽带 CRLB](../figures/fig144_resolution_threshold_crlb.png)

> **怎么读图 144**：(a) 双源分辨门限（最小可分辨角间距 vs SNR）——两条水平虚线为 $M=4$（$30.0^\circ$）与 $M=8$（$14.5^\circ$）的瑞利限，两条实线为 $L=100$ 快拍 MUSIC 门限，高信噪比下大幅突破瑞利限进入超分辨区，低信噪比下陡升崩溃；(b) $M=8, d=4\ \mathrm{cm}$ 随来波角 $\theta$ 变化的 CRLB 角度标准差——对比窄带 $1.5\ \mathrm{kHz}$ 在 `0 dB`（红虚线）、`10 dB`（蓝实线）与宽带 $1$～$4\ \mathrm{kHz}$ 8 频点 `10 dB`（绿点划线），清晰印证 $(\cos\theta)^{-1}$ 端射恶化区与宽带多频累加 Fisher 信息的精度跃升。

> **本章小结与跨章接力棒**：本章沿“双麦 GCC-PHAT 时差 → 多麦 SRP-PHAT 投票与几何解算 → Bartlett/Capon 自适应扫描 → MUSIC/ESPRIT 子空间超分辨与 AIC/MDL 源数估计 → 稀疏与神经 SELD”打通了声源定位全景，并用重复抽样与 CRLB 标定了分辨与精度地板。带着本章估出的声源方向（以及它不可避免的几度抖动），下一章[第 5 章（波束形成）](05_beamforming.md)将聚焦如何定向捞出目标语音并抵御失配自消，[第 9 章（声源追踪）](09_source-tracking.md)则进一步把单帧定位连成稳健的动态轨迹。

<a name="sec-4-9"></a>

### 4.9 本章练习

本节按 `E04-01`～`E04-24` 原有编号汇集全章全部 24 道可复算练习。为方便按由浅入深的顺序自测，下表将全部练习原地分为两档（编号与锚点保持不变）：

| 层次 | 建议练习编号 | 覆盖核心主题 |
|---|---|---|
| **基础与核心练习** | `E04-01`～`E04-12`、`E04-14`～`E04-16`、`E04-19`～`E04-21` | GCC-PHAT 符号与亚采样对齐、SRP 格点与几何/GLS、MUSIC/root-MUSIC/ESPRIT 机理、AIC/MDL、双源分辨边界、局部 CRLB 与 DP-RTF |
| **★ 进阶与前沿延伸练习** | `E04-13`、`E04-17`、`E04-18`、`E04-22`、`E04-23`、`E04-24` | ESPRIT 换基不变性、宽带酉/非酉聚焦、圆阵相位模式与贝塞尔零频（衔接[附录 C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)）、盲 CDR 扩散场筛选、$\ell_1$ 离网格失配与 SELD $F_{20^\circ}$ 耦合 |

<a id="e04-01"></a>

#### E04-01：交换两段录音，延迟应怎样变化？

在 $f_s=16\ \mathrm{kHz}$ 下构造两路信号，使麦克风 $1$ 比麦克风 $2$ 晚到 $3$ 个采样点（采用前补零平移而非圆周循环移位）。分别对单脉冲输入和固定种子宽带随机序列运行 `gcc_phat`，再将两通道次序对调重算一次；同时检验全零静音输入会触发什么行为，并核查 $d=4\ \mathrm{cm}$ 下的物理可见域。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-01">
<summary>查看思路提示与独立解答（卷三 · E04-01）</summary>

- **思考切入点**：先依据互谱共轭约定 $X_1(f)X_2^*(f)$ 判断交换两通道后相位斜率与峰值滞后的符号翻转，再核对全零静音输入下的分母保护以及 $d=4\ \mathrm{cm}$ 对应的最大物理延迟采样数。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-01](../solutions/exercises/ch04.md#e04-01)
</details>

<a id="e04-02"></a>

#### E04-02：两个声源为什么可能只产生一个大特征值？

取四元半波长间距均匀线阵（$d=\lambda/2$），两个声源分别位于 $-30^\circ$ 与 $+30^\circ$，单源功率均为 $1$ 且无传感器噪声。分别写出两源互不相关（$\mathbf R_{ss}=\mathbf I_2$）与完全同相相干（$\mathbf R_{ss}=\vec 1\vec 1^\top$）时的 $4\times 4$ 总体协方差矩阵 $\mathbf R_{xx}$，并求各自的降序特征值。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-02">
<summary>查看思路提示与独立解答（卷三 · E04-02）</summary>

- **思考切入点**：先写出 $\pm 30^\circ$ 两支导向矢量拼成的流形矩阵 $\mathbf A$，再分别代入 $\mathbf R_{xx}=\mathbf A\mathbf R_{ss}\mathbf A^H$ 比较 $\mathbf R_{ss}=\mathbf I_2$ 的满秩分解与 $\mathbf R_{ss}=\vec 1\vec 1^\top$ 时合并为单列外积 $\vec v\vec v^H$ 的降秩机制。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-02](../solutions/exercises/ch04.md#e04-02)
</details>

<a id="e04-03"></a>

#### E04-03：MUSIC 能消除由间距造成的歧义吗？

将四元均匀线阵的间距扩大为一整波长 $d=\lambda$，比较 $-30^\circ$ 与 $+30^\circ$ 两个方向的导向矢量；在真实单源的秩 $1$ 总体协方差上叠加 $0.1\mathbf I_4$ 白噪声后，分别计算这两个候选方向上的 MUSIC 伪谱值。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-03">
<summary>查看思路提示与独立解答（卷三 · E04-03）</summary>

- **思考切入点**：先计算 $d=\lambda$ 时相邻阵元在 $-30^\circ$ 与 $+30^\circ$ 处的相位步进 $2\pi(d/\lambda)\sin\theta$，观察两支导向矢量在空间混叠下为何完全重合，再据此判断噪声子空间正交投影能否把两方向分开。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-03](../solutions/exercises/ch04.md#e04-03)
</details>

<a id="e04-04"></a>

#### E04-04：空间平滑怎样恢复两维信号子空间？

沿用 E04-02 完全同相相干双源的无噪接收条件，从四麦线阵上截取麦 $\{1,2,3\}$ 与麦 $\{2,3,4\}$ 两个重叠三元子阵（$L=2,P=3$），计算前向空间平滑矩阵 $\mathbf R_{\mathrm{sm}}$ 及其特征值并对比孔径代价；再检验式(4-18)的**前后向空间平滑（FBSS）**在不拆分子阵（$L=1,P=4$）时能否直接恢复秩 $2$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-04">
<summary>查看思路提示与独立解答（卷三 · E04-04）</summary>

- **思考切入点**：先从四麦合体矢量 $\vec v$ 中截出前 $3$ 麦与后 $3$ 麦两个子阵向量求内积并平均其外积，再对整阵 $L=1$ 检验交换共轭 $\mathbf J\vec v^*$ 与原矢量 $\vec v$ 是否线性相关，判断仅做前后向平均能否解除退化。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-04](../solutions/exercises/ch04.md#e04-04)
</details>

<a id="e04-05"></a>

#### E04-05：复算 MDL，并检验哪些输入不成立

复算 §4.6.5 算例 4-5（$M=4,N=100$，特征值 $[9,4,1.1,0.9]$）的四行 MDL 评分，再口算特征值全等于 $[1,1,1,1]$ 时的输出 $\hat K$。若把原特征值整体乘以任意极小正比例常数 $c>0$（例如 $c=10^{-6}$），所选源数是否会改变？若最小特征值恰好等于 $0$，能否随意加上一个小常数当作原 MDL 结果？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-05">
<summary>查看思路提示与独立解答（卷三 · E04-05）</summary>

- **思考切入点**：先按式(4-29)用尾特征值的几何平均与算术平均之比逐一计算四个候选源数的 MDL 代价，再检验等比例缩放 $c>0$ 在比值中如何消去以及零特征值进入对数后为何破坏原准则。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-05](../solutions/exercises/ch04.md#e04-05)
</details>

<a id="e04-06"></a>

#### E04-06：真正减少快拍后，MDL 会怎样变化？

取四麦半波长均匀线阵，参数为 $f=1000\ \mathrm{Hz}$、$c=343\ \mathrm{m/s}$、$d=0.1715\ \mathrm{m}$，两个窄带声源位于 $-30^\circ$ 与 $+30^\circ$。对比七种统计条件：白噪声条件固定每通道方差为 $1$，独立双源每源功率 $p\in\{1,0.1\}$；完全相干双源令两源共用同一单位功率序列；无源有色噪声取四通道噪声协方差 $\operatorname{diag}(9,4,1,1)$。

每次由零均值圆对称复高斯快拍计算 $\hat{\mathbf R}_{xx}=\frac{1}{N}\mathbf X\mathbf X^H$ 送入 `mdl_source_count`，各重复 $200$ 次（见[MDL 重复抽样脚本](../codes/chapters/ch04/examples/mdl_repeated_trials.py)），核对总体特征值并解释四类失效机制。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-06">
<summary>查看思路提示与独立解答（卷三 · E04-06）</summary>

- **思考切入点**：先写出七种工况各自的总体协方差特征值，再对照式(4-29)中快拍数 $N$ 对拟合适配项 $F_k$ 与复杂度惩罚项 $\frac{1}{2}k(2M-k)\ln N$ 的不同缩放规律，逐一辨析少快拍、弱源、相干降秩与有色噪声四类失效机理。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-06](../solutions/exercises/ch04.md#e04-06)
</details>

<a id="e04-07"></a>

#### E04-07：算出四麦亚采样时差并区分理想相量与实际 WAV

沿用 §4.2 四麦均匀线阵，坐标 $x=0,0.04,0.08,0.12\ \mathrm{m}$，设 $\theta=30^\circ$、$c=343\ \mathrm{m/s}$、$f_s=16\ \mathrm{kHz}$（相邻时差 $58.309\ \mu\mathrm{s}$ 即 $0.932945$ 点）。考察第六次谐波频点 $f=6\times 383=2298\ \mathrm{Hz}$ 的理想无噪单音：若四麦不做对齐直接等权平均，合成幅度衰减了多少分贝？

最后读取下方四段合成 WAV，在稳态窗口 $20$～$1980\ \mathrm{ms}$（切片 `320:31680`）内计算未对齐平均与分数延迟对齐平均相对无噪参考的逐样本均方误差（MSE）。

- [无噪麦 1 参考](../codes/chapters/ch04/audio/fractional_reference.wav) ｜ [四通道阵列原始输入](../codes/chapters/ch04/audio/fractional_array.wav) ｜ [未经对齐的四麦平均](../codes/chapters/ch04/audio/fractional_unaligned.wav) ｜ [按已知几何延迟对齐后的四麦平均](../codes/chapters/ch04/audio/fractional_aligned.wav)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-07">
<summary>查看思路提示与独立解答（卷三 · E04-07）</summary>

- **思考切入点**：先把相邻几何时差换算为 $f=2298\ \mathrm{Hz}$ 下的相邻相位差 $\Delta\phi=2\pi f\Delta\tau$，再套用四麦等权相量和公式算出理想幅值衰减；实测 WAV 时注意先取稳态切片并区分未对齐相消与有限阶分数延迟滤波残差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-07](../solutions/exercises/ch04.md#e04-07)
</details>

<a id="e04-08"></a>

#### E04-08：双源分辨率独立复算与单因素改参

先手算 §4.8.1 中 $20\ \mathrm{dB}$ 配置下的单麦噪声方差及 $99/200$ 对应的成功率百分比，再运行[双源分辨率重复抽样脚本](../codes/chapters/ch04/doa_resolution_trials.py)，分别传入 `--snapshots 400 --snr-db 20` 与 `--snapshots 64 --snr-db 0` 复核 §4.8.1 表中计数。随后做单因素对照——固定 $0\ \mathrm{dB}$ 将快拍由 $64$ 提到 $400$，或固定 $64$ 快拍将信噪比提到 $20\ \mathrm{dB}$——观察 $8^\circ$ 下 Capon 与 MUSIC 恢复的主导因素。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-08">
<summary>查看思路提示与独立解答（卷三 · E04-08）</summary>

- **思考切入点**：先按信号功率与信噪比换算单麦白噪声方差 $\sigma_n^2=10^{-\mathrm{SNR}/10}$，再固定其他条件分别改变快拍数 $N$ 或信噪比，对比协方差采样起伏与信号噪比对 $8^\circ$ 双峰可分辨性的主导作用。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-08](../solutions/exercises/ch04.md#e04-08)
</details>

<a id="e04-09"></a>

#### E04-09：用两行子阵手算 ESPRIT 最小二乘解

给定三麦半波距线阵（$d=\lambda/2$）上的单源理想信号子空间向量 $\vec e=[1,\mathrm{j},-1]^\top$，截取 $\vec e_1=[e_1,e_2]^\top$、$\vec e_2=[e_2,e_3]^\top$；随后模拟有限快拍扰动，仅把第三项改为 $-0.9+0.1\mathrm{j}$。分别手算两种情形下的 $\vec e_1^H\vec e_1$、$\vec e_1^H\vec e_2$、最小二乘标量算子 $\hat\Psi$（单源下即唯一特征值 $\hat\zeta_1=\hat\Psi$）、残差范数 $\|\vec e_2-\vec e_1\hat\Psi\|_2$ 以及反演方位角。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-09">
<summary>查看思路提示与独立解答（卷三 · E04-09）</summary>

- **思考切入点**：先由重叠子阵切片 $\vec e_1,\vec e_2$ 直接写出标量最小二乘比值 $\hat\Psi=(\vec e_1^H\vec e_1)^{-1}(\vec e_1^H\vec e_2)$，再对比无噪与微扰情形下的残差范数，并由 $\arg(\hat\Psi)=\pi\sin\hat\theta$ 反解方位角。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-09](../solutions/exercises/ch04.md#e04-09)
</details>

<a id="e04-10"></a>

#### E04-10：麦对更多，就有同样多的独立时差吗？

三只麦克风观测同一次点声源发声事件（$\tau_{ij}=t_i-t_j$），三对独立搜峰测得 $\vec z=[\hat\tau_{12},\hat\tau_{23},\hat\tau_{31}]^\top=[30,20,-40]^\top\ \mu\mathrm{s}$。检验闭合条件并求最小二乘闭合投影；再设三路到达时间测量误差独立零均值、标准差均为 $10\ \mu\mathrm{s}$，推导以麦 $1$ 为公共参考时两组参考时差误差的相关系数。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-10">
<summary>查看思路提示与独立解答（卷三 · E04-10）</summary>

- **思考切入点**：先检验环路闭合恒等式 $\tau_{12}+\tau_{23}+\tau_{31}=0$，用拉格朗日乘子把闭合偏差均匀分摊到三对时差；算相关系数时把两参考时差写成公共误差项 $e_1$ 与独立项 $e_2,e_3$ 之差，再由协方差与方差比值推导。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-10](../solutions/exercises/ch04.md#e04-10)
</details>

<a id="e04-11"></a>

#### E04-11：已知有色噪声时，只把协方差白化够不够？

在三元半波距 ULA（$a_m(\theta)=e^{+\mathrm{j}\pi m\sin\theta}$，$m=0,1,2$）上设 $0^\circ$ 目标（$\vec a=[1,1,1]^\top$，功率 $1$）叠加已知有色噪声 $\mathbf R_{nn}=\mathbf I_3+9\vec b\vec b^H$，其中 $\vec b=[1,\mathrm{j},-1]^\top$ 为 $30^\circ$ 强干扰（功率 $9$），总协方差 $\mathbf R_{xx}=\vec a\vec a^H+\mathbf R_{nn}$，固定 $K=1$。

手写厄米白化阵 $\mathbf W$，并在 $[-80^\circ,80^\circ]$（步长 $0.1^\circ$）上对比普通 MUSIC、只白化协方差漏改导向、以及协方差与导向同步白化三条链的峰值方向。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-11">
<summary>查看思路提示与独立解答（卷三 · E04-11）</summary>

- **思考切入点**：先利用特征分解构造满足 $\mathbf W\mathbf R_{nn}\mathbf W^H=\mathbf I_3$ 的厄米白化阵 $\mathbf W=\mathbf R_{nn}^{-1/2}$，再检验若仅把协方差变为 $\mathbf W\mathbf R_{xx}\mathbf W^H$ 却沿用原始未白化导向 $\vec a(\theta)$ 时，噪声子空间与候选导向的正交关系为何被破坏。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-11](../solutions/exercises/ch04.md#e04-11)
</details>

<a id="e04-12"></a>

#### E04-12：直接空间求和与“最近格点”是同一个目标吗？

分两段复算：① 远场双麦间距 $d=0.08575\ \mathrm{m}$、声速 $c=343\ \mathrm{m/s}$，真源在 $30^\circ$（$\tau_{12}=125\ \mu\mathrm{s}$），在 $f_1=1000\ \mathrm{Hz}$ 与 $f_2=2000\ \mathrm{Hz}$ 上手算式(4-7)对候选角 $\{-30^\circ,0^\circ,30^\circ\}$ 的平均得分。

② 在图 14 的近场四麦均匀网格上对比 SRP 最高分格点与欧氏最近格点：四麦坐标为 $(0,0),(4,0),(0,3),(4,3)\ \mathrm{m}$，真源在 $(5.5,3.8)\ \mathrm{m}$，$90\times 68$ 网格覆盖 $x\in[-0.5,7.0]\ \mathrm{m}$、$y\in[-0.5,5.2]\ \mathrm{m}$，高斯峰宽 $\sigma_\tau=1/6000\ \mathrm{s}$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-12">
<summary>查看思路提示与独立解答（卷三 · E04-12）</summary>

- **思考切入点**：第一部分先把候选角换算为预测时差 $\tau_{12}(\theta)$ 并代入式(4-7)对两频点相位对齐度求平均；第二部分对比“欧氏距离最近”与“六对非线性双曲线时差失配总和最小”在各向异性 GDOP 下的差异。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-12](../solutions/exercises/ch04.md#e04-12)
</details>

<a id="e04-13"></a>

#### E04-13：换一套子空间基，ESPRIT 方向为什么仍可不变？

取四元半波距 ULA，双源位于 $\mp 30^\circ$，移位对角阵 $\mathbf D=\operatorname{diag}(-\mathrm{j},+\mathrm{j})$，用非正交可逆阵 $\mathbf T=\begin{bmatrix}1&1\\0&1\end{bmatrix}$ 构造混合基 $\mathbf E_s=\mathbf A\mathbf T$。手算式(4-20)算子 $\boldsymbol\Psi$ 及其特征值；解释为何两子阵不能各自独立作特征分解；并计算间距扩大为 $d=\lambda$、真源在 $40^\circ$ 时 ESPRIT 主值反解的混叠角。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-13">
<summary>查看思路提示与独立解答（卷三 · E04-13）</summary>

- **思考切入点**：先将 $\mathbf E_{s2}=\mathbf A_1\mathbf D\mathbf T=\mathbf E_{s1}(\mathbf T^{-1}\mathbf D\mathbf T)$ 代入式(4-20)说明相似变换保持特征值不变，并指出两子阵独立分解会丢失共享换基阵 $\mathbf T$；最后用相位主值区间 $(-\pi,\pi]$ 反算 $d=\lambda$ 的卷绕角。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-13](../solutions/exercises/ch04.md#e04-13)
</details>

<a id="e04-14"></a>

#### E04-14：正方形四麦阵的 Gauss–Newton 更新与相关 TDOA 的 GLS 比较

四麦排成边长 $1\ \mathrm{m}$ 的正方形 $(0,0),(1,0),(0,1),(1,1)\ \mathrm{m}$，以麦 $1$ 为参考，从中心初值 $\vec p_0=(0.5,0.5)\ \mathrm{m}$ 出发：

1. **无噪非线性一步精修**：设真实声源在 $(0.4,0.7)\ \mathrm{m}$，按式(4-10)～式(4-11)手算一步无阻尼等权 Gauss–Newton 更新并回代检验非线性残差；
2. **相关误差下的 LS vs GLS**：现将真源与初值同置于 $(0.5,0.5)\ \mathrm{m}$，四麦独立距离测量误差标准差同为 $\sigma=0.01\ \mathrm{m}$，以麦 $1$ 为公共参考构成相关误差协方差 $\mathbf C=\sigma^2(\mathbf I_3+\vec 1\vec 1^\top)$。对实测残差 $\vec z=[0.02,-0.01,0.03]^\top\ \mathrm{m}$，对比等权 LS 与广义最小二乘（GLS）的一步更新及总体误差协方差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-14">
<summary>查看思路提示与独立解答（卷三 · E04-14）</summary>

- **思考切入点**：第一部分先由初值 $(0.5,0.5)\ \mathrm{m}$ 算出四支麦的单位视线向量 $\vec v_i$ 拼出雅可比 $\mathbf J$，再按式(4-10)解正规方程并回代核验残差；第二部分在正规方程中插入逆协方差加权阵 $\mathbf C^{-1}$，用 Sherman–Morrison 公式求逆并与等权 LS 对比方差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-14](../solutions/exercises/ch04.md#e04-14)
</details>

<a id="e04-15"></a>

#### E04-15：指定完整模型后，怎样算一个局部时延 CRLB？

单通道接收 $8$ 点实序列（$n=0,\ldots,7$，$f_s=8000\ \mathrm{Hz}$）：已知余弦 $s[n;\tau]=\cos[2\pi f_0(n/f_s-\tau)]$（$f_0=1000\ \mathrm{Hz}$）叠加独立同分布实高斯白噪 $\varepsilon[n]\sim\mathcal N(0,0.01)$。在 $\tau_0=0$ 邻域推导 Fisher 信息与局部标准差下界，并说明它与全局整周期模糊的区别。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-15">
<summary>查看思路提示与独立解答（卷三 · E04-15）</summary>

- **思考切入点**：先对已知实余弦模型 $s[n;\tau]$ 关于 $\tau$ 求导并在 $\tau_0=0$ 处计算导数平方和，代入高斯白噪 Fisher 信息公式 $I(\tau)=\sigma^{-2}\sum_n(\partial s[n;\tau]/\partial\tau)^2$，再说明周期余弦在平移整数周期 $1/f_0$ 时似然完全等价。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-15](../solutions/exercises/ch04.md#e04-15)
</details>

<a id="e04-16"></a>

#### E04-16：纯音的两个相同延迟候选，宽带能否区分？

双麦间距 $d=0.20\ \mathrm{m}$，$c=343\ \mathrm{m/s}$，$f_s=16\ \mathrm{kHz}$（可见域上限 $\pm 9.329446$ 点）。真值时差为 $l=+2$ 点（$+125\ \mu\mathrm{s}\leftrightarrow +12.378863^\circ$），另取同样落在可见域内的候选 $l=-6$ 点（$-40.025240^\circ$）。在稳态整周期切片 `8192:9216`（$1024$ 点，不加窗）上对比两段合成双声道音频的活动频点 PHAT 得分：

- [纯 2 kHz 双通道](../codes/chapters/ch04/audio/doa_ambiguity_tone.wav)（仅 $k=128$ 活动） ｜ [宽带多正弦双通道](../codes/chapters/ch04/audio/doa_ambiguity_broadband.wav)（$k=20\ldots 384$ 共 $365$ 频点活动）

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-16">
<summary>查看思路提示与独立解答（卷三 · E04-16）</summary>

- **思考切入点**：先检验两候选滞后之差 $\Delta l=8$ 点在 $f=2\ \mathrm{kHz}$ 下恰好对应整数个周期（相位差 $2\pi$），再考察宽带多频点将不同频率的相位对齐度叠加后，为何仅真实时差在全频带同相而假滞后相互抵消。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-16](../solutions/exercises/ch04.md#e04-16)
</details>

<a id="e04-17"></a>

#### E04-17：导向精确对齐，聚焦后的噪声就仍是白的吗？

复算 §4.6.3 图 48 背后的精确 $2\times 2$ 算例：两麦正横单源在两频点导向同为 $\vec a=[1,1]^\top$，单频协方差均为 $\mathbf R_{xx}=\vec a\vec a^H+\mathbf I_2=\begin{bmatrix}2&1\\1&2\end{bmatrix}$。

取 $\mathbf T_1=\mathbf I_2$ 与非酉聚焦阵 $\mathbf T_2=\begin{bmatrix}2&-1\\-1&2\end{bmatrix}$，验证 $\mathbf T_2\vec a=\vec a$，手算式(4-24)跨频平均后的总协方差 $\mathbf R_{xx,f}$、噪声协方差 $\mathbf R_{nn,f}$ 及主特征轴，并构造白化矩阵 $\mathbf W$ 恢复正确排序。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-17">
<summary>查看思路提示与独立解答（卷三 · E04-17）</summary>

- **思考切入点**：先直接代入式(4-24)分别计算聚焦后的信号项 $\mathbf R_{ss,f}$ 与噪声项 $\mathbf R_{nn,f}=\frac{1}{2}(\mathbf I_2+\mathbf T_2\mathbf T_2^H)$，检验非酉变换如何沿正交轴拉大噪声特征值，再用 $\mathbf R_{nn,f}^{-1/2}$ 同步白化总协方差与目标导向。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-17](../solutions/exercises/ch04.md#e04-17)
</details>

<a id="e04-18"></a>

#### E04-18：两个完全相干源，酉聚焦后跨频平均能恢复两维吗？

复算 §4.6.3 图 49 背后的四麦双频模型：设 $d=0.1715\ \mathrm{m}$、$c=343\ \mathrm{m/s}$、$f_s=16\ \mathrm{kHz}$，相干双源位于 $\mp 30^\circ$，源 $2$ 相对源 $1$ 严格推迟 $4$ 点（$0.25\ \mathrm{ms}$），工作频点为 $f_1=1\ \mathrm{kHz}$ 与 $f_3=3\ \mathrm{kHz}$。手算未聚焦与经行置换酉阵 $\mathbf P$（行序 `[0,3,2,1]`）聚焦后跨频平均的相量协方差特征值，并核对配套稳态合成 WAV（评分窗 `2400:29600`）的浮点与 16 位 WAV 读回结果。

- [源 1 参考](../codes/chapters/ch04/focus_audio/focus_reference.wav) ｜ [源 2 延迟副本](../codes/chapters/ch04/focus_audio/focus_delayed_source.wav) ｜ [原始四通道阵列](../codes/chapters/ch04/focus_audio/focus_array.wav) ｜ [已知分量酉聚焦四通道](../codes/chapters/ch04/focus_audio/focus_known_focused.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch04/focus_audio/MANIFEST.json)。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-18">
<summary>查看思路提示与独立解答（卷三 · E04-18）</summary>

- **思考切入点**：先算出 $4$ 点相对延迟在 $f_1=1\ \mathrm{kHz}$ 与 $f_3=3\ \mathrm{kHz}$ 上引入的不同源间相位差，再检验行置换酉阵 $\mathbf P$ 把 $f_3$ 导向精准对齐至 $f_1$ 后，跨频平均的相干源协方差为何从秩 $1$ 恢复为秩 $2$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-18](../solutions/exercises/ch04.md#e04-18)
</details>

<a id="e04-19"></a>

#### E04-19：三麦 root-MUSIC 多项式里，哪些根代表真实方向？

沿用算例 4-4 的三元半波距线阵，真源位于 $0^\circ$，无噪投影阵 $\mathbf Q=\mathbf I_3-\frac{1}{3}\vec 1\vec 1^\top$，记 $z=e^{+\mathrm{j}\pi\sin\theta}$。按式(4-19)写出四次 root-MUSIC 多项式 $p(z)$、解析求全部四个根，并辨别真实声源根与噪声废根。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-19">
<summary>查看思路提示与独立解答（卷三 · E04-19）</summary>

- **思考切入点**：先把 $\mathbf Q$ 各条对角线的元素求和写成关于 $z$ 与 $z^{-1}$ 的共轭对称多项式并乘以 $z^2$ 化为四次式，再分解出单位圆上的重根与互为倒数共轭对的噪根，据此筛出真实方位根。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-19](../solutions/exercises/ch04.md#e04-19)
</details>

<a id="e04-20"></a>

#### E04-20：相干系数为 1，MUSIC 峰为什么仍偏离直达？

单发声源沿 $0^\circ$ 直达（$\vec a=[1,1]^\top$）与 $30^\circ$ 镜面反射（$\vec b=[1,\mathrm{j}]^\top$）等幅同相到达双麦半波距阵（$f=4\ \mathrm{kHz}$，$d=0.042875\ \mathrm{m}$），合成流形 $\vec v=\vec a+\vec b=[2,1+\mathrm{j}]^\top$。求无噪协方差秩、通道相干模、叠加 $0.1\mathbf I_2$ 虚拟白噪对照后的特征值比以及单源 MUSIC 全局假峰角度，并核对配套合成 WAV（参数见[反射实验音频清单](../codes/chapters/ch04/reflection_audio/MANIFEST.json)）：

- [公共源参考](../codes/chapters/ch04/reflection_audio/reflection_reference.wav) ｜ [仅直达两麦](../codes/chapters/ch04/reflection_audio/reflection_direct.wav) ｜ [已知反射分量](../codes/chapters/ch04/reflection_audio/reflection_component.wav) ｜ [直达与反射叠加](../codes/chapters/ch04/reflection_audio/reflection_mixed.wav)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-20">
<summary>查看思路提示与独立解答（卷三 · E04-20）</summary>

- **思考切入点**：先由单列合成流形 $\vec v=[2,1+\mathrm{j}]^\top$ 求出通道互谱相干模与无噪秩，再找出与 $\vec v$ 正交的唯一噪声特征向量，并令候选导向的相位差匹配 $\arg(v_2/v_1)$ 来定位单源 MUSIC 假峰角。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-20](../solutions/exercises/ch04.md#e04-20)
</details>

<a id="e04-21"></a>

#### E04-21：首 CTF 系数比怎样从交叉关系中求出？

固定单个 STFT 频点，设两条两抽头帧域 CTF 为 $[a_0,a_1]=[1,1/2]$、$[b_0,b_1]=[1+\mathrm{j},1/4-\mathrm{j}/2]$，未知源帧在 $p=0,1,2,3$ 取 $[1,0,0,1]$（其余为 $0$）。由卷积观测 $x_p,y_p$ 按式(4-26)在 $p=1,2,3$ 拼出 $3\times 3$ 方程消元解出首抽头比 $g_0=b_0/a_0$，与调制角频率 $\omega=\pi/2\ \mathrm{rad/\text{帧}}$ 下的整段响应比 $B(\omega)/A(\omega)$ 对照，并检验恒幅稳态复指数源 $s_p=e^{+\mathrm{j}\omega p}$ 下的设计矩阵秩。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-21">
<summary>查看思路提示与独立解答（卷三 · E04-21）</summary>

- **思考切入点**：先按卷积关系算出 $p=0,1,2,3$ 时刻的两路观测值 $x_p,y_p$，把 $p=1,2,3$ 代入式(4-26)组成线性方程组消元求 $\vec g$；讨论恒幅复指数源时，检验 $x_{p-1}$ 与 $x_p$ 是否仅差常数相位因子，从而判断回归矩阵的列相关性。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-21](../solutions/exercises/ch04.md#e04-21)
</details>

<a id="e04-22"></a>

#### E04-22：圆阵相位模式变换怎样导出范德蒙德 ESPRIT？

考察半径 $r=0.04\ \mathrm{m}$ 的开放均匀圆阵（$c=343\ \mathrm{m/s}$），取 $\kappa r=1.0$（$f\approx 1364.75\ \mathrm{Hz}$）、单源 $\theta=30^\circ$（$\varphi=60^\circ$）的无噪总体协方差。利用式(4-23)对一阶模式 $n\in\{-1,0,+1\}$ 算出径向均衡权 $w_0,w_{\pm 1}$，对比 $M=8$ 与 $M=4$ 跑闭式相位模式 ESPRIT 的方位偏差，并求该开放圆阵前两个柱贝塞尔奇异零频。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-22">
<summary>查看思路提示与独立解答（卷三 · E04-22）</summary>

- **思考切入点**：先按式(4-23)对一阶圆阵模式求出径向均衡权 $w_n=1/(\mathrm j^n J_n(\kappa r))$，对比 $M=8$ 与 $M=4$ 离散采样下的高阶模式空间混叠误差，再由 $J_0(\kappa r)=0$ 与 $J_1(\kappa r)=0$ 的首个正零点反算奇异频率。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-22](../solutions/exercises/ch04.md#e04-22)
</details>

<a id="e04-23"></a>

#### E04-23：双麦盲相干扩散比怎样闭式筛除混响频点？

在 §4.6.4 的双麦盲相干扩散比模型下（文献见 [Schwarz 与 Kellermann, *IEEE/ACM TASLP*, 2015, 式(25)](https://doi.org/10.1109/TASLP.2015.2418571)）：由 $\Gamma_x=(\gamma\Gamma_s+\Gamma_n)/(\gamma+1)$ 出发引入 $u=1/\gamma$ 并利用 $|\Gamma_s|^2=1$ 推导式(4-27)；随后在已知实扩散相干 $\Gamma_n=1/2$、直达相干 $\Gamma_s=\mathrm{j}$（真值 $\gamma=2$）上全有理数手算核验，并检验纯混响、高相干（$\Gamma_x=0.999\mathrm{j}$）与直流极限（$\Gamma_n=1$）三条边界。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-23">
<summary>查看思路提示与独立解答（卷三 · E04-23）</summary>

- **思考切入点**：先将 $\Gamma_s=(1+u)\Gamma_x-u\Gamma_n$ 两边取模平方并令 $|\Gamma_s|^2=1$ 消去未知方向，化出关于 $u=1/\gamma$ 的一元二次方程选取物理正根，再代入纯扩散、高相干与 $\Gamma_n=1$ 核验分母奇点。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-23](../solutions/exercises/ch04.md#e04-23)
</details>

<a id="e04-24"></a>

#### E04-24：$\ell_1$ 稀疏定位的离网格基底失配与 SELD 位置相关 $F_{20^\circ}$ 耦合

针对 §4.7 的两项现代定位边界完成可复算验证，代码入口为[第 4 章实验套件](../codes/chapters/ch04/chapter04_experiments.py)中的 `exercise_04_24`：

1. **离网格基底失配（Off-Grid Basis Mismatch）**：取 $M=8$ 元半波长均匀线阵（$d=\lambda/2$），构建 $5^\circ$ 步长粗糙角度字典 $\mathcal G=\{-60^\circ,-55^\circ,\ldots,+60^\circ\}$，共 $N_g=25$ 列单位范数导向矢量 $\vec\phi(\theta)=\frac{1}{\sqrt{8}}[1,e^{\mathrm{j}\pi\sin\theta},\ldots,e^{\mathrm{j}7\pi\sin\theta}]^\top$。

    对无噪单源分别置于**在格点** $\theta_{\mathrm{on}}=10.0^\circ$ 与**离格点** $\theta_{\mathrm{off}}=12.5^\circ$（恰在 $10^\circ$ 与 $15^\circ$ 中点），按[附录 C §18.4.3](18_appendix-advanced-math.md#sec-18-4-3) 的复数近端软阈值迭代（ISTA）求解复 LASSO $\min_{\vec s\in\mathbb C^{25}}\frac{1}{2}\|\vec y-\boldsymbol\Phi\vec s\|_2^2+\mu\|\vec s\|_1$，取 $\mu=0.02$、步长 $\alpha=1/\|\boldsymbol\Phi\|_2^2$，从零初值迭代 $1500$ 步。

    比较三项指标：(a) 恢复支撑稀疏度（以 $|s_g|>10^{-6}$ 计）；(b) 峰值权重与相邻 $10^\circ/15^\circ$ 格点间的能量分裂；(c) 相对拟合残差 $\|\vec y-\boldsymbol\Phi\vec s\|_2/\|\vec y\|_2$ 与虚假旁瓣泄漏。

2. **SELD 位置相关 $F_{20^\circ}$ 耦合**：设共有 $N_{\mathrm{ref}}=4$ 个真实声学事件，系统预测的全部 $4$ 个事件类别均与真值一致，在标准 DCASE SELD 空间门限 $T_{\mathrm{DOA}}=20^\circ$ 下四者的 DOA 误差为 $[5^\circ,12^\circ,19^\circ,24^\circ]$。

    按位置相关事件检测口径，类别匹配但角误差超过 $20^\circ$ 时同时记为 $1$ 次漏检 $\mathrm{FN}_{20^\circ}$ 与 $1$ 次虚警 $\mathrm{FP}_{20^\circ}$。计算位置相关 $F_{20^\circ}=\frac{2\,\mathrm{TP}_{20^\circ}}{2\,\mathrm{TP}_{20^\circ}+\mathrm{FP}_{20^\circ}+\mathrm{FN}_{20^\circ}}$、类别相关定位召回率 $LR_{\mathrm{CD}}$ 与平均定位误差 $LE_{\mathrm{CD}}$，再对比当第 $4$ 个事件角误差由 $24^\circ$ 改善至 $18^\circ$ 时各项指标的跳变。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch04.md#e04-24">
<summary>查看思路提示与独立解答（卷三 · E04-24）</summary>

- **思考切入点**：第一部分核查离格点导向 $\vec\phi(12.5^\circ)$ 无法由单个 $5^\circ$ 字典原子精确表示时，复 ISTA 软阈值如何将能量分裂至相邻 $10^\circ/15^\circ$ 原子并泄漏旁瓣；第二部分按 $20^\circ$ 门限把超界预测同时计入 $\mathrm{FP}_{20^\circ}$ 与 $\mathrm{FN}_{20^\circ}$ 核对指标跳变。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch04.md#e04-24](../solutions/exercises/ch04.md#e04-24)
</details>

---

> 📄 本篇信息：配图 17 张 ｜ [回首页](00_overview.md)
