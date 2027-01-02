🌐 **简体中文** ｜ [English](../chapters_en/04_doa-estimation.md)

> 第 4 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 3 章](03_array-geometry.md) ｜ 下一篇：[第 5 章](05_beamforming.md) · 数学预备：[第 0 章关卡 2A](00_math-foundations.md#sec-0-3)

---

## 4. 声源定位（波达方向，Direction of Arrival，DOA）

> **章首导航**
> - **按基础直跳**：**零基础读者**可先花 30 秒听诊下方 **G04-DOA 真实多麦定位案例** 并查看图 192 选型地图与时钟指针直觉，再沿双轨表的 **第一轨核心主干** 顺读；**语音 / DSP 工程师**可直跳 [§4.2 多帧递归 GCC-PHAT 与 ML 相干保护](#sec-4-2)、[§4.3 SRP-PHAT 加速家族](#sec-4-3)、[§4.6.1 相干多径 FBSS 证明](#sec-4-6-1) 与 [§4.7 现代神经 DOA、3D SELD 与 SAID](#sec-4-7)。
> - **三档参考耗时**：速览 **35 分钟**（听完 G04-DOA 真录并掌握经典与神经选型）｜ 精读 **120 分钟**（吃透经典推导与现代 SELD / IPDnet2 / SAID 张量流）｜ 动手 **160 分钟**（跑通 `toy04` / `toy05 --mode real`、`doa-lab.html` 与核心习题）。
> - **跨章接力棒**：承接[第 3 章](03_array-geometry.md)的阵列坐标与流形底座；本章贯通双麦时差、多麦投票、两阶段闭式几何、自适应扫描、子空间超分辨、稀疏无网格压缩感知，直至 2026 年语义声学成像（SAID）的完整体系；下一站[第 5 章](05_beamforming.md)把本章估出的方向送入波束形成器提取目标语音，[第 9 章](09_source-tracking.md)把单帧定位连成连续动态轨迹，[第 12 章](12_acoustic-imaging.md)进一步拓展至工业高通道声学成像。

### 章首导航：学完收获、真实物理听诊台与 30 秒直觉钩子

**① 本章目标与双轨阅读节奏**：声源定位首先要分清“找方向”和“定坐标”两件事。**波达方向（Direction of Arrival，DOA）**只需角度，远场平面波模型即可支撑；完整三维坐标还含距离，通常依赖近场球面曲率、多组分布式基线交会，或靠房间直达混响比（DRR）由深度模型联合反演。读完本章，你将能亲手写出防卷绕与防爆的多帧 GCC-PHAT 定位器、掌握 SRP-PHAT 四大加速算法与球面插值/Chan–Ho 几何闭式解、看穿 Capon 与 MUSIC/ESPRIT 的超分辨与相干平滑机理、理解稀疏贝叶斯学习与无网格原子范数优化，并系统掌握现代神经 DOA、距离感知 3D SELD 与语义声学成像 SAID 的张量流、训练配方、流式因果缓存与实测工程边界。

| 阅读轨道 | 对应小节 | 本遍学习目标 |
|---|---|---|
| **第一轨 · 核心主干（首遍顺读）** | `§4.1` → `§4.2`（GCC-PHAT 削峰与亚采样）→ `§4.3`（SRP-PHAT 投票与加速）→ `§4.4`（TDOA 几何与 GDOP）→ `§4.5`（Bartlett/Capon）→ `§4.6.1`（MUSIC 与 FBSS）→ `§4.6.5`（AIC/MDL/SORTE）→ `§4.7`（神经特征与主流架构）→ `§4.8` | 吃透经典物理定位主线与现代神经 SELD/SSL 核心范式，建立实测场景选型能力 |
| **第二轨 · `[★★ 进阶选读]`（按需细读）** | `§4.2`（WDO/DUET）、`§4.4`（SX/Chan–Ho WLS/LM）、`§4.6.2`（TLS/UCA-ESPRIT）、`§4.6.3`（CSSM/RSS/WAVES/TOPS）、`§4.6.4`（DPD/DP-RTF/CDR）、`§4.7`（$\ell_1$-SVD/SBL/FRIDA/ANM 与 3D/Stereo/SAID 细节） | 深入无跳步代数推导、抗混响直达筛选、无网格连续恢复与 2024–2026 前沿架构（部分定理长证明衔接[进阶深度手册](../deep-dives/doa-bf-advanced.md#sec-2-1)） |

**② 核心符号与缩写速查（遵循全书 `N1–N10` 统一约定）**：本章列向量记 $\vec a,\vec w,\vec x$，流形矩阵统一记 $\mathbf A\in\mathbb C^{M\times K}$，空间协方差记 $\mathbf R_{xx},\mathbf R_{ss},\mathbf R_{nn}$；有限快拍估计加帽 $\hat{\mathbf R}_{xx}$，以区别于标量互相关 $R_{x_1x_2}(\tau)$ 与整数滞后序列 $R[l]$。麦克风数记 $M$（默认 1-based，$m=1,\dots,M$），声源数统一记 $K$，STFT 下标统一记 $[k,\ell]$（频点 $k$ 在前、时间帧 $\ell$ 在后），特征值默认降序 $\lambda_1\ge\cdots\ge\lambda_M$，绝对/相对对角加载分别记 $\varepsilon$ 与 $\alpha_{\mathrm{dl}}$。神经张量统一记批大小 $B$、通道数 $C$、帧数 $T$、有效单边频点数 $F$ 与最大轨数 $N$。

| 缩写 | 全称与本章作用 | 缩写 | 全称与本章作用 |
|---|---|---|---|
| **TDOA** | 到达时间差（Time Difference of Arrival）：同源声波到达两麦的时间差 | **MUSIC / ESPRIT** | 噪声子空间正交谱峰法 / 平移不变旋转子空间闭式测角法 |
| **GCC-PHAT** | 广义互相关相位变换：频域幅值白化后再逆变换求时差 | **FBSS** | 前后向空间平滑：恢复相干多径协方差秩，容量达 $\lfloor 2M/3\rfloor$ |
| **SRP-PHAT** | 可控响应功率：把多组麦对的 GCC-PHAT 投到空间网格联合投票 | **SELD / ACCDOA** | 声事件定位检测 / 活动耦合笛卡尔 DOA 统一矢量表示 |
| **DP-IPD / SALSA** | 直达路径通道间相位差 / 空间线索增强对数语谱特征 | **SAID** | 语义声学成像检测器：从低通道音频超分预测稠密 3D 辐射图 |

**③ 首屏真实物理多麦定位主听诊台（G04-DOA · 零合成、零 Oracle）**：在推导公式前，先用真实物理多麦实录听清声源定位在现实房间里面对的四类核心挑战——单源混响、双源同时重叠、3D 一阶球谐声景（FOA）与真实室内强反射移动。下方四段 16 kHz 实录均取自公开多麦物理语料（零代码造声、零真值作弊），全部盲测结果与波形语谱图直接对应[真实音频听诊室数据署名与许可](../assets/real_audio_clinic_v3/NOTICE.txt)：

| 真实物理样本（G04-DOA · 同组共增益） | 物理语料与许可 | 盲法实测读数（零 Oracle） | 听诊重点与对应波形语谱图 |
|---|---|---|---|
| 1. [LOCATA Task 1 单源室内真录（3.23 s）](../assets/real_audio_clinic_v3/audio/g04doa_locata_t1_single.wav) | LOCATA DICIT 4ch（ODC-By-1.0） | 盲 SRP-PHAT **`50.0°`** ｜ 盲 FBSS-MUSIC **`45.0°`** | 真实会议室单源直达声伴房间反射，RMS `-21.98 dBFS`；对比宽带投票与窄带子空间在混响下的 5° 口径差异 |
| 2. [LOCATA Task 2 双源同时发声（4.20 s）](../assets/real_audio_clinic_v3/audio/g04doa_locata_t2_dual.wav) | LOCATA DICIT 4ch（ODC-By-1.0） | 盲 FBSS-MUSIC 双峰 **`[-17.0°, -26.0°]`** | 两台物理扬声器同时播音且角距贴近，RMS `-18.74 dBFS`；单峰 GCC-PHAT 难拆分，需多麦子空间超分辨 |
| 3. [STARSS23 FOA 4ch 3D 声景（4.20 s）](../assets/real_audio_clinic_v3/audio/g04doa_starss23_foa_3d.wav) | STARSS23 FOA（MIT） | 盲声强矢量 **`az = -159.37°, el = 78.33°`** | 虚拟心形立体声监听 4 通道一阶 Ambisonics 真实多事件 3D 声场，仰角信息藏在 $Z$ 分量与声强矢量中 |
| 4. [RealMAN 真实室内中文移动多麦（3.45 s）](../assets/real_audio_clinic_v3/audio/g04doa_realman_indoor.wav) | RealMAN OfficeRoom3（CC-BY-4.0） | 盲 SRP-PHAT **`2.0°`** ｜ 盲 FBSS-MUSIC **`2.0°`** | 真实室内强反射普通话录音，RMS `-26.15 dBFS`；经前后向空间平滑后，两类方法在直达主峰上偏差 `0.0°` |

![G04-DOA 样本 1：LOCATA Task 1 单源室内真录波形与语谱图](../assets/real_audio_clinic_v3/plots/g04doa_locata_t1_single.webp)

![G04-DOA 样本 2：LOCATA Task 2 双源同时发声波形与语谱图](../assets/real_audio_clinic_v3/plots/g04doa_locata_t2_dual.webp)

![G04-DOA 样本 3：STARSS23 4 通道 FOA 3D 声景波形与语谱图](../assets/real_audio_clinic_v3/plots/g04doa_starss23_foa_3d.webp)

![G04-DOA 样本 4：RealMAN 真实室内中文移动多麦波形与语谱图](../assets/real_audio_clinic_v3/plots/g04doa_realman_indoor.webp)

**④ 首屏 30 秒直觉钩子与动手沙盒**：为什么普通互相关满屏宽峰，GCC-PHAT 却一针见血？在客厅对着音箱说话时，人声能量高度集中在低频元音共振峰。直接做普通时域互相关，低频慢波会把相关峰撑成跨越十几个采样点的“宽馒头”；墙面早期反射一来，馒头峰立刻歪斜甚至长出满屏假峰。**GCC-PHAT** 在频域把每个频点的互谱幅值拉平为单位长度 $1$，只留相位投票，瞬间把宽馒头削成 1 点宽的细针直扎真实时差。

正式进入公式前，先看懂全章经典算法选型地图（图 192），并打开[DOA 声源定位与空间谱交互沙盒](../assets/readme/lab/doa-lab.html)拖动声源角度，或直接以真实音频模式运行本章两个纯 NumPy 微玩具——[微玩具 Toy 04（GCC-PHAT 细针与死频段反例）](../micro_toys/toy04_gcc_phat_vs_cc.py)与[微玩具 Toy 05（4 麦相干 MUSIC 与空间平滑）](../micro_toys/toy05_music_spatial_smooth.py)：

```bash
# 用真实语音切片一键体验 GCC-PHAT 细针（峰噪比 51.9 vs 普通 CC 3.8）与 2 行空间平滑复活双峰
python micro_toys/toy04_gcc_phat_vs_cc.py --mode real
python micro_toys/toy05_music_spatial_smooth.py --mode real
```

![图192：DOA 声源定位算法一键选型决策树](../figures/fig192_doa_algorithm_decision_tree.png)

> **怎么读图 192**：顺着“麦克风数 → 核心瓶颈”两步即可锁定经典基线。只有 2 麦且算力受限时走最左支路 **GCC-PHAT**；多麦（$M\ge 4$）面对强混响宽带人声优先选 **SRP-PHAT**；有强旁向干扰需压旁瓣时选 **Capon**；高信噪比近距双源超分辨再动用 **MUSIC**（任意几何，相干多径配 FBSS）或 **ESPRIT**（规则平移子阵、免扫描）。若同时需要多类声事件识别、3D 盲测距或强非平稳重叠追踪，则衔接 [§4.7 现代神经 DOA、3D SELD 与 SAID](#sec-4-7)。

> **适用范围与复现提示**：本章既有合成 WAV 仅用于习题中的精确浮点相量与秩变化复核，真实物理听诊统一以 G04-DOA 主听诊台为准；通用试听口径见[15 分钟入门指南](00a_quickstart.md)，详细复现入口汇总于[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

<a name="sec-4-1"></a>

### 4.1 总览：从经典物理定位到现代神经 3D 感知

声源定位算法按信息利用层次与建模范式，演进为一条清晰的五级技术光谱：

```text
声源定位与空间感知技术全景（经典物理 55% + 现代神经/SELD/SAID 45%）
├── 1. 两阶段时差几何（§4.2、§4.4）
│     ├── 时延估计：GCC 族（CC/PHAT/SCOT/Roth/HT/ML）+ 亚采样插值
│     └── 几何解算：球面插值 SX / Chan-Ho 两步 WLS / LM 阻尼 / GDOP
├── 2. 空间扫描与功率谱（§4.3、§4.5）
│     ├── 宽带投票：SRP-PHAT + GEMV / SRC / H-SRP / SVD-PHAT / SMP
│     └── 协方差扫描：Bartlett (CBF) 与 Capon (MVDR) 自适应零陷谱
├── 3. 子空间超分辨与抗混响（§4.6）
│     ├── 窄带超分：MUSIC / root-MUSIC / FBSS / TLS & UCA-ESPRIT
│     ├── 宽带聚焦：ISM 非相干平均 vs CSSM/RSS 酉聚焦 / WAVES / TOPS
│     └── 直达与源数：DPD / 抗噪 DP-RTF / 盲 CDR 与 AIC/MDL/SORTE
├── 4. 稀疏重构与无网格压缩感知（§4.7 前半）
│     └── LASSO / L1-SVD / SBL（含噪声方差更新）/ FRIDA / ANM (SDP)
└── 5. 现代神经 DOA、3D SELD 与 SAID（§4.7 后半，覆盖至 2026-12-25）
      ├── 物理特征：STFT / GCC-PHAT / FOA IV / SALSA-Lite / DP-IPD
      ├── 输出契约：SELDnet → ACCDOA → Multi-ACCDOA+ADPIT → 辐射图
      └── 旗舰架构：EINV2 / CST-former / IPDnet2 / Cross3D / Neural-SRP
                   / USTC 3D-SELD / SELD-Mamba / Stereo-SELD / SAID
```

在进入数学细节前，先看清经典“空间谱”的物理形态。图 11 在同一窄带双源场景中并排画出 Bartlett、Capon 与 MUSIC 三条曲线：两个真源位于 $-20^\circ$ 与 $+30^\circ$（间隔 $50^\circ$），$M=8$ 元半波长均匀线阵、输入信噪比 $20\ \mathrm{dB}$、$400$ 帧独立快拍；Capon 施加了极小相对对角加载稳定求逆，MUSIC 传入真实源数 $K=2$。

![图11 DOA 空间谱估计对比](../figures/fig11_doa_spectrum.png)

读图 11 时，先区分上下两图的纵轴物理含义：

- **图 11(a) 波束扫描空间谱（物理输出功率，单位 dB）**：蓝实线 Bartlett 是常规延迟求和在各扫描方向的平均输出功率，主瓣较宽且留有约 $-12$～$-18\ \mathrm{dB}$ 旁瓣；红虚线 Capon 在扫到每个方向时自适应压低其余方向泄漏，主峰明显收窄，背景压低至约 $-26\ \mathrm{dB}$。
- **图 11(b) MUSIC 伪谱（正交残差倒数，单位 dB）**：绿实线在 $-20^\circ$ 与 $+30^\circ$ 打出极细针状尖峰。MUSIC 峰高只反映候选导向与噪声子空间的**正交吻合度**，不代表声源真实物理功率，也不可跨子图直接比较绝对高度。

工程中不宜仅靠数谱峰个数来判断声源数：旁瓣、相干反射与少快拍扰动都可能催生假峰或令双峰融合。MUSIC 与 ESPRIT 需要先估计源数 $K<M$（见 [§4.6.5](#sec-4-6-5)），而双麦互相关时延估计则无需预设源数。下面先从两只麦克风出发，把时差估计讲透，再顺次推进至多麦投票、几何解算、自适应扫描、子空间超分辨与现代神经感知。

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

理想纯延迟 $x_1(t)=x_2(t-\tau_0)$ 的互谱为 $X_1(f)X_2^*(f)=|X_2(f)|^2 e^{-\mathrm{j}2\pi f\tau_0}$，全部时延信息都藏在过原点的线性相位斜率 $-2\pi\tau_0$ 里。普通互相关（$\Phi(f)=1$）保留了声源功率谱包络 $|X_2(f)|^2$，逆变换后退化为平移的源自相关 $R_{x_2x_2}(\tau-\tau_0)$。而 **PHAT（相位变换）** 取 $\Phi(f)=1/|X_1(f)X_2^*(f)|$，把有效带宽 $[-B,B]$ 内每个频点的互谱拉平为单位模长 $e^{-\mathrm{j}2\pi f\tau_0}$，逆变换化为锐利的 $2B\operatorname{sinc}(2B(\tau-\tau_0))$。

**“时钟指针”大白话直觉**：把 $10$ 个不同频率的互谱分量想成表盘上的 $10$ 根时钟指针，长度代表该频点能量，朝向代表相位。在真实语音中，低频元音共振峰那 $2$ 根指针极长，高频那 $8$ 根极短。即便扫描时延 $\tau$ 偏离真值 $\tau_0$ 达到 $0.2\ \mathrm{ms}$，低频长指针也只转了一小格，复合矢量模长仍剩 **61%**（实部投影仍达 **35.9%**），把相关峰摊成一只胖馒头（图 193(a)）。PHAT 把 $10$ 根指针全部拉成相同的单位长度 $1$：对准真值 $\tau=\tau_0$ 时，逆变换核 $e^{+\mathrm{j}2\pi f\tau_0}$ 把 10 根指针拨到同方向叠加；一旦偏开 $0.2\ \mathrm{ms}$，高频指针转得比低频快几倍，10 根等长指针均匀散成圆扇，复模长与实部投影一并抵消至 **0%**（图 193(b)），只在真值处立出一根细针。

**2 频点冲突口算例（30 秒手算看穿 55% vs 归零）**：设声源仅含两个频点：$f_1=1\ \mathrm{kHz}$（低频元音，互谱权重 $10$）与 $f_2=4\ \mathrm{kHz}$（高频辅音，互谱权重 $1$），真实时延 $\tau_0=0$。考察偏离真峰仅 $\Delta\tau=125\ \mu\mathrm{s}$（$0.125\ \mathrm{ms}$）时的归一化互相关值：

1. **算出两根指针的偏转角**：低频 $1\ \mathrm{kHz}$ 转了 $1/8$ 圈，$2\pi\times 1\ \mathrm{kHz}\times 125\ \mu\mathrm{s}=\pi/4$（$45^\circ$），实部投影 $\cos(\pi/4)\approx 0.707$；高频 $4\ \mathrm{kHz}$ 转了半圈，$2\pi\times 4\ \mathrm{kHz}\times 125\ \mu\mathrm{s}=\pi$（$180^\circ$），实部投影 $\cos(\pi)=-1$。
2. **普通互相关 CC（权重 $10:1$）**：按能量加权平均，

$$R_{\mathrm{CC}}(125\ \mu\mathrm{s})=\frac{10\times 0.707+1\times(-1)}{10+1}=\frac{6.07}{11}\approx \mathbf{0.552}\quad(\text{仍剩 }55\%\text{ 宽馒头}).$$

3. **GCC-PHAT 白化（权重拉平为 $1:1$）**：平等投票，

$$R_{\mathrm{PHAT}}(125\ \mu\mathrm{s})=\frac{1\times 0.707+1\times(-1)}{1+1}=\frac{-0.293}{2}\approx \mathbf{-0.146}\quad(\text{已跌穿归零}).$$

仅仅偏移 $125\ \mu\mathrm{s}$（$16\ \mathrm{kHz}$ 下只有 2 个采样点），普通 CC 被低频能量主导仍停在 $55\%$ 半山腰，而 PHAT 已跌穿零线。PHAT 的失效边界同样明确：若某个频段没有语音、全是纯背景噪声（噪声死频段），直接除以 $|G|$ 会把随机噪声相位也拉长成满格单位向量，淹没真实语音峰，因此工程实现须配合语音频带掩码与自适应分母地板保护。

![图193：GCC-PHAT 时钟指针白化削峰机制与双频/十频对比](../figures/fig193_gcc_phat_clock_phasors.png)

> **怎么读图 193**：上方表盘定格偏移 $\Delta\tau=0.2\ \mathrm{ms}$ 处的 10 频指针——(a) 普通 CC 中 2 根红色低频长箭主导总和，复模长仍剩 61%（对应图 193(d) 实部投影 35.9%）；(b) PHAT 白化后 10 根等长蓝箭均匀散开，模长与实部投影均精确抵消至 0%。下方两图画出滞后曲线——(c) 对应双频口算例，标出 0.5 半高线；(d) 10 频宽带下，红虚线宽馒头被绿实线削成细针。

**核心微代码与真实音频对比验证**：下面 10 行纯 NumPy 代码封装了补零、共轭互谱、PHAT 白化、带通掩码与正负滞后提取；完整实验见[微玩具 Toy 04（GCC-PHAT 细针与死频段反例）](../micro_toys/toy04_gcc_phat_vs_cc.py)。在真实语音切片（`--mode real`，叠加 `+5` 点早期反射）上实测，全带 GCC-PHAT 锁定真滞后 `+3` 点时半高宽仅 `1` 格、峰噪比达 `51.9`，而普通互相关 CC 半高宽拉宽至 `9` 格、峰噪比仅 `3.8`。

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
# 运行基线与真实音频模式，并手动触发去掉 PHAT / 噪声死频段放大两个典型故障
python micro_toys/toy04_gcc_phat_vs_cc.py --mode real
python micro_toys/toy04_gcc_phat_vs_cc.py --break no_phat
python micro_toys/toy04_gcc_phat_vs_cc.py --break noisy_deadband
python micro_toys/toy04_gcc_phat_vs_cc.py --student
```

#### 频谱加权、多帧递归平滑与跨帧 ML 相干保护

更换式(4-2)中的频域权重 $\Phi(f)$ 就衍生出六种经典 GCC 时延估计器（系统推导见 [Knapp & Carter, *IEEE TASSP*, 1976](https://doi.org/10.1109/TASSP.1976.1162830)）。其中自谱 $G_{ii}=\mathbb E[|X_i|^2]$、互谱 $G_{12}=\mathbb E[X_1X_2^*]$，**模平方相干度** $|\gamma_{12}(f)|^2=|G_{12}|^2/(G_{11}G_{22})\in[0,1]$ 度量通道间线性相关强弱：

| 加权名称 | 频域权重 $\Phi(f)$ | 设计动机与适用边界 |
|---|---|---|
| 普通互相关（CC） | $1$ | 源谱平坦时稳健；人声共振峰集中时主峰被拉成宽馒头 |
| Roth | $1/(\hat G_{11}+\varepsilon)$ | 抑制通道 1 强窄带噪声频段；单边白化不对称 |
| SCOT（平滑相干变换） | $1/\sqrt{\hat G_{11}\hat G_{22}+\varepsilon}$ | 对称预白化两通道自谱；若仅用单帧不平滑则退化为 PHAT |
| **相位变换（PHAT）** | $1/(\lvert X_1X_2^*\rvert+\varepsilon)$ | 拉平幅值起伏、最抗人声共振峰与中等混响；极低 SNR 须加自适应地板 |
| **Hannan–Thomson / 最大似然（HT / ML）** | $\dfrac{\lvert\gamma_{12}(f)\rvert^2}{\lvert G_{12}(f)\rvert\,(1-\lvert\gamma_{12}(f)\rvert^2)}$ | 等价于 PHAT 乘逐频 SNR 置信因子；平稳独立高斯噪下渐近达 CRLB，强相干多径下退化 |

ML 加权的物理含义直观：给高相干干净频点（如 $|\gamma_{12}|^2=0.9$）投 $9$ 票，给高噪频点（$|\gamma_{12}|^2=0.1$）仅投 $0.11$ 票，自动压制纯噪声死频段（完整复高斯 Whittle 似然推导见[进阶深度手册](../deep-dives/doa-bf-advanced.md#sec-4-2)）。

**多帧流式递归平滑与单帧 ML 相干爆炸警示**：在流式定位中，单帧互谱方差大，必须引入语音活跃门控 $g_{\mathrm{vad}}[\ell]\in[0,1]$ 与指数遗忘系数 $\alpha\in[0.7,0.95]$：

$$\begin{aligned}
\hat G_{12}[k,\ell]&=\alpha\,\hat G_{12}[k,\ell-1]+(1-\alpha)\,g_{\mathrm{vad}}[\ell]\,X_1[k,\ell]X_2^*[k,\ell],\\
\hat G_{ii}[k,\ell]&=\alpha\,\hat G_{ii}[k,\ell-1]+(1-\alpha)\,g_{\mathrm{vad}}[\ell]\,|X_i[k,\ell]|^2\qquad(i\in\{1,2\}).
\end{aligned}$$

工业系统（如 ESP-SR 与 ODAS）在此严格遵守**静音冻结原则**：当 $g_{\mathrm{vad}}[\ell]=0$ 时冻结统计并保持上一有效角或输出空检测，防止背景白噪随机峰送入下游追踪器。实现跨帧 ML 加权时，还需警惕**单帧相干度恒等于 1 的数值爆炸陷阱**：如果未做跨帧平滑就直接拿单帧谱计算，则 $|\hat G_{12}|^2=|X_1X_2^*|^2\equiv|X_1|^2|X_2|^2=\hat G_{11}\hat G_{22}$，导致 $|\hat\gamma_{12}|^2\equiv 1$、分母 $1-|\hat\gamma_{12}|^2\equiv 0$ 直接溢出为 `Inf/NaN`。因此 ML 权重必须经过 $L\ge 5$～$15$ 帧 Welch 或递归平滑，并将 $|\hat\gamma_{12}|^2$ 钳位在 $[0, 0.99]$ 之内。

另外，多帧 PHAT 的逐帧归一化与跨帧平均不可交换（先归一化再平均令弱帧与强帧平权，先平均互谱再归一化由高能量帧主导）；对最大互谱幅值 $g_{\max}=\max|G|$ 与相对门限 $\delta=\varepsilon g_{\max}$，三种分母保护规则各具行为特征：

$$\begin{aligned}
\tilde G_{\mathrm{PHAT,add}}&=\frac{G}{|G|+\delta},&
\tilde G_{\mathrm{PHAT,floor}}&=\frac{G}{\max(|G|,\delta)},\\
\tilde G_{\mathrm{PHAT,gate}}&=
\begin{cases}
G/|G|,&|G|>\delta,\\
0,&\text{其余格点}.
\end{cases}
\end{aligned}\tag{4-3}$$

当 $|G|=\delta$ 时，加常数把模长压半至 $0.5$，设下限保留 $1$，硬门限则置零。排查硬件时还应核查**通道极性**：反相乘 $-1$ 会让实相关主峰倒扣成深谷；全零静音输入则应显式拦截，避免静默输出 $0^\circ$。

```text
多帧流式 GCC-PHAT / ML 定位数据流（单帧输入 -> 亚采样 DOA）
+-------------------+   +------------------+   +---------------------------+
| 双麦 STFT 当前帧  |-->| VAD 静音冻结门控 |-->| 递归平滑 G12, G11, G22    |
| X1, X2: (F,)      |   | g_vad ∈ [0, 1]   |   | (F,), 遗忘因子 α ≈ 0.85   |
+-------------------+   +------------------+   +-------------+-------------+
                                                             |
                                                             v
+-------------------+   +------------------+   +---------------------------+
| 可见域 [-τmax,    |<--| 补零 IFFT (×U)   |<--| 频域加权 + 语音频带掩码   |
| +τmax] 寻峰与反算 |   | Nyquist 频点折半 |   | PHAT: |G|+β·P_floor       |
| τ_hat -> θ_hat    |   | Z[N/2]=0.5Re(G)  |   | ML: 钳位 |γ|^2 <= 0.99    |
+-------------------+   +------------------+   +---------------------------+
```

```python
# 多帧流式 GCC-PHAT / ML 完整可执行伪代码（含自适应地板、ML 相干保护与 Nyquist 折半补零）
def gcc_stream_step(X1, X2, state, mode="phat", alpha=0.85, upsample=16,
                    fs=16000, d_mic=0.06, c=343.0, vad_prob=1.0,
                    band_hz=(300.0, 3500.0), beta_floor=1e-3, gamma2_max=0.99):
    F = len(X1)
    N = (F - 1) * 2
    w_upd = (1.0 - alpha) * vad_prob
    state["G12"] = (1.0 - w_upd) * state["G12"] + w_upd * (X1 * np.conj(X2))
    state["G11"] = (1.0 - w_upd) * state["G11"] + w_upd * (np.abs(X1) ** 2)
    state["G22"] = (1.0 - w_upd) * state["G22"] + w_upd * (np.abs(X2) ** 2)

    G12, G11, G22 = state["G12"], state["G11"], state["G22"]
    mag = np.abs(G12)
    p_floor = beta_floor * float(np.mean(mag)) + 1e-12
    if mode == "phat":
        G_w = G12 / (mag + p_floor)
    elif mode == "ml":
        gamma2 = np.clip((mag ** 2) / (G11 * G22 + 1e-12), 0.0, gamma2_max)
        G_w = G12 * (gamma2 / ((mag + p_floor) * (1.0 - gamma2)))
    elif mode == "scot":
        G_w = G12 / (np.sqrt(G11 * G22) + p_floor)
    else:
        G_w = G12.copy()

    freqs = np.fft.rfftfreq(N, 1.0 / fs)
    G_w = np.where((freqs >= band_hz[0]) & (freqs <= band_hz[1]), G_w, 0.0)

    # 精确频域补零数组拼接：偶数 N 时旧 Nyquist 点必须折半以保持能量与实值对称
    N_u = N * upsample
    Z = np.zeros(N_u // 2 + 1, dtype=np.complex128)
    Z[: N // 2] = G_w[: N // 2]
    Z[N // 2] = 0.5 * np.real(G_w[N // 2])
    cc = np.fft.irfft(Z, n=N_u) * upsample

    max_shift = int(np.ceil((d_mic / c) * fs * upsample))
    cc_win = np.concatenate([cc[-max_shift:], cc[: max_shift + 1]])
    peak_idx = int(np.argmax(cc_win)) - max_shift
    tau_sec = peak_idx / (fs * upsample)
    sin_th = float(np.clip(tau_sec * c / d_mic, -1.0, 1.0))
    return tau_sec, float(np.rad2deg(np.arcsin(sin_th))), cc_win
```

#### 从时延峰到角度：亚采样插值与图 12 复算

在远场前半平面（$\theta\in[-90^\circ,90^\circ]$）内，由路程差 $c\tau_{12}=d\sin\theta$ 反解方位角：

$$\hat\theta=\arcsin\!\left(\frac{c\hat\tau_{12}}{d}\right).\tag{4-4}$$

调用反正弦前须检验**物理可见域** $|\tau_{12}|\le d/c$：落出可见域的峰值与直达声模型不相容（多由反射、野点或时钟不同步引起），应预先把搜索窗限制在 $|\tau|\le d/c$ 或标记异常，不要强行截断成端射角 $\pm 90^\circ$。同时记住单基线天生存在前后镜像与三维混淆锥，需多条不共线基线消歧（见[§3.1](03_array-geometry.md#sec-3-1)）。

在 $f_s=16\ \mathrm{kHz}$、$d=4\ \mathrm{cm}$ 下，单个采样周期 $T_s=62.5\ \mu\mathrm{s}$ 对应高达 $32.4^\circ$ 的角度跳变，必须用**亚采样细化**补足分辨率。工程常用两条闭式路径：① 在整数峰 $l^*$ 及其左右紧邻点上做**三点抛物线插值**（曲率分母 $D_R=0$ 时跳过插值）；② 对偶数 $N$ 点单边互谱 $H_k$ 做 **$U_{\mathrm{zp}}$ 倍频域补零三角（Sinc）插值**。当 $U_{\mathrm{zp}}>1$ 且 $N$ 为偶数时，将旧奈奎斯特项折半 $H_{N/2}\leftarrow\tfrac{1}{2}H_{N/2}$ 并整体乘 $U_{\mathrm{zp}}$，方能严格保持原整数格点取值：

$$\begin{aligned}
\Delta l&=\frac{R[l^*-1]-R[l^*+1]}{D_R},\\
D_R&=2\big(R[l^*-1]-2R[l^*]+R[l^*+1]\big),\\
Ng(t)&=H_0+H_{N/2}\cos(\pi t)\\
&\quad+2\sum_{k=1}^{N/2-1}\operatorname{Re}\!\big\{H_k e^{+\mathrm{j}2\pi kt/N}\big\}.
\end{aligned}\tag{4-5}$$

![图12 GCC-PHAT 原理](../figures/fig12_gcc_phat.png)

在 $d=4\ \mathrm{cm}$、真源 $\theta=30^\circ$、$f_s=16\ \mathrm{kHz}$ 下，结合图 12 核对“波形错位 → 16 倍插值搜峰 → 角度反算”的数字链：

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

- **图 13(a) 固定 $T_{60}=0.4\ \mathrm{s}$ 的单帧曲线对比**：黑虚线标出直达真峰 $-0.56\ \mathrm{ms}$。高 DRR（$+6\ \mathrm{dB}$，绿实线）主峰尖锐、背景低平；中 DRR（$0\ \mathrm{dB}$，蓝虚线）旁峰抬头；低 DRR（$-6\ \mathrm{dB}$，红点线）在 $0$～$0.2\ \mathrm{ms}$ 处抬出近 $0.6$ 的多径伪峰，随时与真峰竞争。
- **图 13(b) 150 次命中率（95% Wilson 区间）**：$\mathrm{DRR}=+6$ 与 $0\ \mathrm{dB}$ 全程贴近 $100\%$；$\mathrm{DRR}=-6\ \mathrm{dB}$ 骤降至 $33\%$～$45\%$。在固定低 DRR 时，$T_{60}=0.8\ \mathrm{s}$ 略高于 $0.1\ \mathrm{s}$，因为同等反射总能量被更长的混响尾巴摊薄到 $64\ \mathrm{ms}$ 分析窗外，单根早期反射抽头变矮。但在同一真实房间内拉远距离时 DRR 会急剧恶化，因此汇报混响定位指标须同时给出 $T_{60}$ 与 DRR。
- **图 13(c) 峰对比度中位数与四分位带**：纵轴 $\max g/\operatorname{median}|g|$ 按 $\mathrm{DRR}=+6,0,-6\ \mathrm{dB}$ 清晰分为三层。工程抗低 DRR 主要靠抓音节起振帧（onset）、跨帧追踪（第 9 章）与后文 §4.6.4 的直达筛选。

**延伸一瞥 [★★ 进阶选读]：双麦时频稀疏定位（WDO / DUET）**。每帧只挑一个全局峰的双麦 GCC-PHAT 难容多说话人。若各人语音在时频平面近似互不重叠（窗不相交正交性 WDO），**DUET**（[Yılmaz & Rickard, *IEEE TSP*, 2004](https://doi.org/10.1109/TSP.2004.828896)）可在每个活跃时频格计算复谱比 $X_2[k,\ell]/X_1[k,\ell]$ 提取瞬时衰减与时延，在二维直方图上聚出多个说话人峰团；强混响会削弱单源占优格比例，使峰团展宽。

> 单对麦克风在低 DRR 下容易被一面墙的强反射骗走。第 4.3 节用多麦对联合投票的 SRP-PHAT 把稳健性拉高一个台阶；若多麦直达时差已可靠检出并希望免网格直接求 2D/3D 坐标，则可直接衔接到第 4.4 节两阶段几何闭式解。

<a name="sec-4-3"></a>

### 4.3 SRP-PHAT：跨麦对累积空间响应与加速家族

**可控响应功率（Steered Response Power，SRP）**换了一个稳健思路：不再让每对麦克风各自硬挑一个峰，而是对空间网格中每个候选位置 $\vec r$，先算出第 $(i,j)$ 对麦克风的几何预测时差 $\tau_{ij}(\vec r)=(d_i(\vec r)-d_j(\vec r))/c$，再读取全部麦对在该预测时差上的 GCC-PHAT 得分累加投票：

$$\hat{\vec p}=\arg\max_{\vec r}\sum_{i<j}
R^{\mathrm{PHAT}}_{x_ix_j}\!\big(\tau_{ij}(\vec r)\big).\tag{4-6}$$

把 $M$ 路白化频谱经超前补偿 $e^{+\mathrm{j}2\pi f t_m(\vec r)}$ 后求和取模方：$\bigl|\sum_m \tilde X_m e^{+\mathrm{j}2\pi f t_m}\bigr|^2=\sum_m|\tilde X_m|^2+2\sum_{i<j}\operatorname{Re}\{\tilde X_i\tilde X_j^* e^{+\mathrm{j}2\pi f(t_i-t_j)}\}$。对角自功率和与候选位置 $\vec r$ 无关，扣掉这个常数底后，全部交叉项沿频率积分恰好就是各麦对 GCC-PHAT 之和的 $2$ 倍（[DiBiase, 2000](https://www.glat.info/ma/av16.3/2000-DiBiaseThesis.pdf)）。

**客厅 6 对投票直觉**：4 麦矩形阵共 $B=6$ 对，说话人在 $0^\circ$、玻璃墙强反射在 $+45^\circ$。即使麦对 $(1,2)$ 被反射骗走（$0^\circ$ 得 $0.70$、$+45^\circ$ 得 $0.85$），其余 5 对朝向各异，反射落点分散（$+45^\circ$ 平均只投 $0.25$），但在真方向 $0^\circ$ 同步投出 $0.75$。6 对总分对比：真方向 $0^\circ$ 得 **$4.45$**，假反射 $+45^\circ$ 仅得 **$2.10$**，多麦投票稳稳救回真方向。

#### 离散实现与四大加速家族（GEMV / SRC / H-SRP / SVD-PHAT / SMP-PHAT）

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

将平滑后的 PHAT 互谱展平为向量 $\bar{\vec g}\in\mathbb C^{BF}$，离线预计算相移转向矩阵 $\mathbf W\in\mathbb C^{N_{\mathrm{grid}}\times BF}$（元素 $W_{g,(p,k)}=e^{+\mathrm{j}2\pi f_k\tau_p(\vec q_g)}$），即可把在线全网格扫描化为单次复矩阵向量乘（**GEMV**）：$\vec P_{\mathrm{SRP}}=2\operatorname{Re}\{\mathbf W\bar{\vec g}\}$。朴素全网格复杂度为 $O(N_{\mathrm{grid}}BF)$，三维大网格开销巨大，工业与学术界发展出四条经典加速路径：

1. **粗-细网格与随机区域收缩（SRC，Do & Silverman, 2007）**：先在全搜索域均匀或随机撒 $J_0$ 个点求 SRP 得分，保留最高的 $N_{\mathrm{top}}$ 个点构造紧凑子包围盒，迭代收缩直至盒边小于目标分辨率；无需预存巨型查表，但强多径下存在一定概率漏掉窄主峰。
2. **H-SRP 层次八叉树分支定界（精准无损剪枝）**：对任一体素 $V$，其内部各麦对时差落入闭区间 $[\tau_p^{\min}(V),\tau_p^{\max}(V)]$（由体素 8 个角点估算并外扩 1 个安全格），由此构造严格数学上界：

$$U(V)=\sum_{p=1}^{B}\max_{\tau\in[\tau_p^{\min}(V),\,\tau_p^{\max}(V)]} R_p^{\mathrm{PHAT}}(\tau)\ge\max_{\vec q\in V} P_{\mathrm{SRP}}(\vec q).$$

用最大堆每次弹出 $U(V)$ 最大的体素八分（3D）或四分（2D 球面），直到堆顶体素小于分辨率门限；这是非贪婪的精确全局寻峰，通常降低计算量 $10$～$50$ 倍。
3. **SVD-PHAT 截断低秩投影**（[Grondin & Glass, *ICASSP*, 2019](https://doi.org/10.1109/ICASSP.2019.8683253)）：物理阵列孔径有限使 $\mathbf W$ 高度低秩。离线做截断 SVD $\mathbf W\approx\mathbf U_r\boldsymbol\Sigma_r\mathbf V_r^H$（保留 $99\%$ 能量时典型 $r=30$～$100\ll BF$），在线两步完成 $\vec z=\boldsymbol\Sigma_r\mathbf V_r^H\bar{\vec g}$ 与 $\vec P_{\mathrm{SVD}}=2\operatorname{Re}\{\mathbf U_r\vec z\}$，复杂度从 $O(N_{\mathrm{grid}}BF)$ 骤降至 $O(r(BF+N_{\mathrm{grid}}))$。例如 15 麦 DICIT（$B=105, N_{\mathrm{grid}}=2562, F=256$）取 $r=60$，复乘次数从 $6.88\times 10^7$ 降至 $1.77\times 10^6$（约 $39\times$ 提速），测角偏差小于 $0.2^\circ$。
4. **SMP-PHAT 共享基线合并**（[Grondin 等, 2022](https://arxiv.org/html/2203.14409v1)）：规则面阵或圆阵中大量麦对共享相同或反向物理基线 $\vec b_{ij}=\vec r_i-\vec r_j$（反向基线对互谱取共轭即可对齐）。例如 $4\times 4$ 面阵有 $120$ 对麦，但唯一基线仅 $24$ 组；先在频域合并同基线 PHAT 互谱，再仅做 $B_{\mathrm{uniq}}\ll B$ 次共享 IFFT 与查表累加，计算量直降约 $5\times$。注意 SMP-PHAT 依赖远场平面波平移不变性，近场球面波不可直接合并同基线。

```text
SRP-PHAT 四大加速路线与张量流对比
                    平滑 PHAT 互谱 g_bar: (B*F,)
       +-----------------+-----------------+-----------------+
       v                 v                 v                 v
 [基础 GEMV]       [SVD-PHAT]        [H-SRP 八叉树]    [SMP-PHAT]
 Re(W @ g_bar)     z = Σ_r V_r^H g   B 路 IFFT 得 R_p  同/反基线合并
 O(N_grid*B*F)     Re(U_r @ z)       队列按 U(V) 剪枝  B_uniq 次 IFFT
 大网格最慢        提速 15~100x      精确全局寻峰      远场提速 ~5x
```

```python
# SVD-PHAT 离线/在线 + SMP-PHAT（含 ARM64 负浮点索引防护）+ H-SRP 分支定界伪代码
def svd_phat_build(W_mat, energy_ratio=0.99):
    U, s, Vh = np.linalg.svd(W_mat, full_matrices=False)
    r = int(np.searchsorted(np.cumsum(s ** 2) / np.sum(s ** 2), energy_ratio) + 1)
    return U[:, :r], (s[:r, None] * Vh[:r, :])

def svd_phat_infer(g_bar, U_r, SVh_r):
    return 2.0 * np.real(U_r @ (SVh_r @ g_bar))

def smp_phat_srp(X_stft, mic_pos, grid_dirs, fs, n_fft, c=343.0, eps=1e-10):
    """X_stft: (F, M); mic_pos: (M, 3); grid_dirs: (N_grid, 3) 单位远场方向"""
    F, M = X_stft.shape
    groups = {}
    for i in range(M):
        for j in range(i + 1, M):
            b = mic_pos[i] - mic_pos[j]
            kp, kn = tuple(np.round(b, 4)), tuple(np.round(-b, 4))
            if kp in groups:
                groups[kp].append((i, j, +1))
            elif kn in groups:
                groups[kn].append((i, j, -1))
            else:
                groups[kp] = [(i, j, +1)]
    center = n_fft // 2
    P_srp = np.zeros(len(grid_dirs), dtype=np.float64)
    for b_key, plist in groups.items():
        G_sum = np.zeros(F, dtype=np.complex128)
        for i, j, sgn in plist:
            G_ij = X_stft[:, i] * np.conj(X_stft[:, j])
            G_p = G_ij / np.maximum(np.abs(G_ij), eps)
            G_sum += G_p if sgn > 0 else np.conj(G_p)
        cc = np.roll(np.fft.irfft(G_sum, n=n_fft), center)
        taus = -(grid_dirs @ np.array(b_key)) * (fs / c)
        # 跨平台防炸保护：先转有符号 int32 再加偏置，避免 ARM64 负浮点直转无符号归零
        idx = np.clip(np.rint(taus).astype(np.int32) + np.int32(center), 0, n_fft - 1)
        P_srp += cc[idx]
    return P_srp
```

**工程暗雷提醒**：在 C/C++ 或嵌入式 ARM64 端移植查表索引时，不要直接将负数浮点延迟强制转换为 `unsigned int`。ARM64 指令 `fcvtzu` 会把负值直接钳位为 `0`，而 x86 上则会发生无符号回绕，造成难以排查的跨平台偏角；正确做法是先四舍五入为有符号 `int32_t`，加上数组中心偏置后再做边界裁剪。

#### 算例 4-1：SRP-PHAT 的六麦对累积与孔径边界

**设定**：$4\ \mathrm{cm}\times 3\ \mathrm{cm}$ 矩形 4 麦阵，真源在 $\vec p=(2.0,1.5)\ \mathrm{m}$，$f_s=16\ \mathrm{kHz}$、$c=343\ \mathrm{m/s}$（单点对应 $2.14\ \mathrm{cm}$），各麦对采用理想 $\operatorname{sinc}(\Delta\delta)$ 峰模型。比较三个候选点：

- **真源 A $(2.0,1.5)\ \mathrm{m}$**：六麦对零错位，满分 **$6.00$**；
- **近距同向点 B $(0.5,0.5)\ \mathrm{m}$**：距真源近 $2\ \mathrm{m}$，但因方位接近且阵孔径仅 $5\ \mathrm{cm}$，六对时差错位都在 $0.03$～$0.34$ 点以内，总分仍高达 **$5.64$**（峰值的 $94\%$）；
- **另一象限点 C $(-1.0,1.5)\ \mathrm{m}$**：方位完全错位，总分骤降至 **$2.08$**。

可见厘米级小阵对**角度敏锐、对径向距离迟钝**。要同时锁死坐标距离，必须拉大阵列孔径。

![图14 SRP-PHAT 过程](../figures/fig14_srp_grid.png)

> **怎么读图 14**：将四麦拉开成 $4\ \mathrm{m}\times 3\ \mathrm{m}$ 房间级分布式阵，(a) 显示真源 $(5.5,3.8)\ \mathrm{m}$ 与候选网格；(b) 在 $90\times 68$ 网格上累加六对高斯相关，六条等时差双曲线在右上角交汇成唯一高亮峰，离散最高分格点 $(5.57,3.84)\ \mathrm{m}$ 距真源仅 $0.08\ \mathrm{m}$。网格步长 $\Delta$ 的最大理想量化误差上界为 $\Delta/2$，最高分格点与欧氏最近格点的细微差异见 [E04-12](#e04-12)。

**真实多麦实录对照**：在公开 **LOCATA 开发集**任务 2 第 1 条 15 麦 DICIT 实录的扬声器 A 单讲段 $[2.59,2.82)\ \mathrm{s}$ 上，用式(4-7)在 $375$～$3000\ \mathrm{Hz}$ 对 $-90^\circ$～$+90^\circ$ 逐度扫描，SRP-PHAT 精准检出 **$+34^\circ$**，与动捕真值 **$+33.64^\circ$** 仅差 $0.36^\circ$（送入下游波束的真实对比见[第 5 章实录交棒节](05_beamforming.md#locata-estimated-steering)）。而在章首 G04-DOA 主听诊台的 **RealMAN 室内移动 4 麦**上，盲 SRP-PHAT 同样与 FBSS-MUSIC 一致锁定 **`2.0°`**。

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

#### 两阶段闭式解与非线性精修：球面插值 SX、Chan–Ho WLS 与 LM 增益比阻尼 [★★ 进阶选读]

求解非线性双曲线方程组式(4-8)有三条经典路径，逐步从简洁闭式解走向渐近达到 CRLB 的最优精修。以麦 1 为坐标原点（平移坐标令 $\vec r_1=\vec 0$、参考距离 $R_1=\|\vec p\|_2$，记距离差 $b_i=c\tau_{i1}=R_i-R_1$）：

1. **球面插值法（Spherical Interpolation，SX，Smith & Abel, 1987）**：对 $R_i^2=(R_1+b_i)^2$ 展开并消去 $\|\vec p\|^2=R_1^2$，得线性伪方程 $\vec r_i^\top\vec p+b_i R_1=\tfrac{1}{2}(\|\vec r_i\|^2-b_i^2)$。写成矩阵形式 $\mathbf S\vec p=\vec\delta-R_1\vec b$（其中 $\mathbf S\in\mathbb R^{(M-1)\times D}$ 各行为 $\vec r_i^\top$、$\delta_i=\tfrac{1}{2}(\|\vec r_i\|^2-b_i^2)$）。SX 的巧思在于先假定 $R_1$ 已知，用加权最小二乘（加权阵 $\mathbf W$）解出 $\vec p$ 关于 $R_1$ 的线性表达式：

$$\vec p(R_1)=\mathbf S_{\mathbf W}^{+}(\vec\delta-R_1\vec b),\qquad
\mathbf S_{\mathbf W}^{+}=(\mathbf S^\top\mathbf W\mathbf S)^{-1}\mathbf S^\top\mathbf W.$$

再将 $\vec p(R_1)$ 代回原式残差并用正交投影阵 $\mathbf P_{\mathbf S}^{\perp}=\mathbf I-\mathbf S\mathbf S_{\mathbf W}^{+}$ 消去 $\vec p$，最小化 $\|\mathbf P_{\mathbf S}^{\perp}(\vec\delta-R_1\vec b)\|_{\mathbf W}^2$ 闭式求得标量 $\hat R_1$，最后回代得 $\hat{\vec p}_{\mathrm{SX}}$：

$$\hat R_1=\frac{\vec b^\top\mathbf P_{\mathbf S}^{\perp\top}\mathbf W\mathbf P_{\mathbf S}^{\perp}\vec\delta}{\vec b^\top\mathbf P_{\mathbf S}^{\perp\top}\mathbf W\mathbf P_{\mathbf S}^{\perp}\vec b},\qquad
\hat{\vec p}_{\mathrm{SX}}=\mathbf S_{\mathbf W}^{+}(\vec\delta-\hat R_1\vec b).$$

SX 无需迭代、不会发散，适合为精细算法提供初值；但由于未显式利用 $R_1^2=\|\vec p\|^2$ 的二次等式约束，在中等噪声下方差高于 Chan–Ho 与迭代精修。

2. **Chan–Ho 两步闭式加权最小二乘**（[Chan & Ho, *IEEE TSP*, 1994](https://doi.org/10.1109/78.301830)）：在一般坐标（不必令 $\vec r_1=\vec 0$）下将 $\vec\xi_1=[\vec p^\top,R_1]^\top$ 当作增广未知向量（二维至少 4 麦、三维至少 5 麦）。记 $K_i=\|\vec r_i\|^2$、TDOA 测距误差协方差 $\mathbf Q\in\mathbb R^{(M-1)\times(M-1)}$（共用麦 1 引起非对角相关 $0.5\sigma_r^2$）：
   - **阶段 1a（初解）**：令距离缩放阵 $\mathbf B=\mathbf I_{M-1}$，解 $\hat{\vec\xi}_1^{(0)}=(\mathbf G^\top\mathbf Q^{-1}\mathbf G)^{-1}\mathbf G^\top\mathbf Q^{-1}\vec h$；
   - **阶段 1b（加权精估）**：由 $\hat{\vec\xi}_1^{(0)}$ 算各麦近似距离 $\hat R_i=\|\hat{\vec p}^{(0)}-\vec r_i\|_2$ 构造 $\mathbf B=\operatorname{diag}(\hat R_2,\dots,\hat R_M)$ 与权阵 $\mathbf W_{\mathrm{Chan}}=c^2\mathbf B\mathbf Q\mathbf B$，重算 WLS 得 $\hat{\vec\xi}_1$ 与协方差 $\operatorname{Cov}(\hat{\vec\xi}_1)=(\mathbf G^\top\mathbf W_{\mathrm{Chan}}^{-1}\mathbf G)^{-1}$；
   - **阶段 2（二次约束与象限恢复）**：补回勾股关系 $R_1^2=\|\vec p-\vec r_1\|^2$，以 $\vec\xi_2=[(x-x_1)^2,(y-y_1)^2]^\top$ 为未知数、构造 $\mathbf G_2=\begin{bmatrix}1&0\\0&1\\1&1\end{bmatrix}$ 与 $\mathbf B'=\operatorname{diag}(\hat x-x_1,\hat y-y_1,\hat R_1)$ 解第二阶段 WLS，开方前对负值截断至 $0$，并按阶段 1 坐标差符号恢复象限：

$$\begin{aligned}
(\vec r_1-\vec r_i)^\top\vec p-b_iR_1&=h_i,\qquad
h_i=\tfrac12\big(b_i^2+\|\vec r_1\|^2-\|\vec r_i\|^2\big)\quad(b_i=c\tau_{i1}),\\
\hat{\vec\xi}_1&=(\mathbf G^\top\mathbf W_{\mathrm{Chan}}^{-1}\mathbf G)^{-1}\mathbf G^\top\mathbf W_{\mathrm{Chan}}^{-1}\vec h,\qquad
\mathbf W_{\mathrm{Chan}}=c^2\mathbf B\mathbf Q\mathbf B,\\
\mathbf G_2\begin{bmatrix}\delta_x^2\\\delta_y^2\end{bmatrix}&\approx\vec y_2,\qquad
\mathbf W'_{\mathrm{Chan}}=4\mathbf B'\operatorname{Cov}(\hat{\vec\xi}_1)\mathbf B'.
\end{aligned}\tag{4-9}$$

Chan–Ho 的两处失效边界：声源贴近参考坐标轴使 $\hat x-x_1\approx 0$ 时 $\mathbf B'$ 趋于奇异；强噪声下第二阶段可能解出负平方导致实数开方失败，此时退回阶段 1 解改走下方迭代精修。

3. **Gauss–Newton / Levenberg–Marquardt（LM）增益比阻尼迭代**：记实测距离差 $\vec z=[c\tau_{21},\dots,c\tau_{M1}]^\top$、预测值 $h_{i-1}(\vec p)=d_i(\vec p)-d_1(\vec p)$ 与残差 $\vec e_{\mathrm{res}}=\vec z-\vec h(\vec p)$。对残差一阶展开并加入阻尼 $\mu\ge 0$ 防初值跳飞（记雅可比 $\mathbf J$）：

$$\begin{aligned}
(\mathbf J^\top\mathbf J+\mu\mathbf I)\,\Delta\vec p&=\mathbf J^\top\vec e_{\mathrm{res}},\\
\vec p_{\mathrm{new}}&=\vec p+\Delta\vec p,
\end{aligned}\tag{4-10}$$

其中雅可比矩阵每行恰为两支麦克风的单位视线向量之差：

$$\vec v_i(\vec p)=\frac{\vec p-\vec r_i}{\|\vec p-\vec r_i\|},\qquad
\mathbf J_{i-1,:}=\vec v_i^\top(\vec p)-\vec v_1^\top(\vec p).\tag{4-11}$$

引入逆误差协方差 $\mathbf Q^{-1}$ 即可升级为广义最小二乘（GLS，手算对照见 [E04-14](#e04-14)）：目标函数 $F(\vec p)=\frac{1}{2}\vec e_{\mathrm{res}}^\top\mathbf Q^{-1}\vec e_{\mathrm{res}}$，正规方程为 $(\mathbf J^\top\mathbf Q^{-1}\mathbf J+\mu\mathbf I)\Delta\vec p=\mathbf J^\top\mathbf Q^{-1}\vec e_{\mathrm{res}}$。每步计算**实际下降与线性模型预测下降的增益比** $\rho_{\mathrm{LM}}=\frac{F(\vec p)-F(\vec p+\Delta\vec p)}{\frac{1}{2}\Delta\vec p^\top(\mu\Delta\vec p+\mathbf J^\top\mathbf Q^{-1}\vec e_{\mathrm{res}})}$：当 $\rho_{\mathrm{LM}}>0$ 时接受步进并按 Nielsen 律平滑缩小阻尼 $\mu\leftarrow\mu\max(1/3,1-(2\rho_{\mathrm{LM}}-1)^3)$；否则拒绝步进并加倍阻尼 $\mu$ 向最速下降退化。

```text
两阶段 TDOA 几何解算完整流水线（Chan-Ho WLS 初值 -> LM 增益比精修）
+-------------------+   +------------------+   +---------------------------+
| M-1 距离差 r_{i1} |-->| 阶段 1a (B = I)  |-->| 阶段 1b (B = diag(R_hat)) |
| 协方差 Q:(M-1,M-1)|   | 粗坐标 p^(0)     |   | 精估 ξ1_hat & Cov(ξ1)     |
+-------------------+   +------------------+   +-------------+-------------+
                                                             |
                                                             v
+-------------------+   +------------------+   +---------------------------+
| 最终高精度坐标    |<--| LM-GLS 阻尼迭代  |<--| 阶段 2: G2 ξ2 = h2        |
| p_hat (2D/3D)     |   | 按增益比 ρ_LM    |   | 负值截断 + 阶段 1 符号    |
| (逼近 CRLB 下界)  |   | 自适应缩放阻尼 μ |   | 恢复象限得 Chan 闭式初值  |
+-------------------+   +------------------+   +---------------------------+
```

```python
# Chan-Ho 两步 WLS + 象限恢复 + LM 增益比阻尼（GLS）可执行伪代码
def chan_wls_and_lm(mic_xy, r_diff, Q, run_lm=True, max_iter=30):
    M = mic_xy.shape[0]
    x1, y1 = mic_xy[0]
    K_vec = np.sum(mic_xy ** 2, axis=1)
    G1 = -np.column_stack([mic_xy[1:, 0] - x1, mic_xy[1:, 1] - y1, r_diff])
    h1 = 0.5 * (r_diff ** 2 - K_vec[1:] + K_vec[0])

    Q_inv = np.linalg.inv(Q + 1e-12 * np.eye(M - 1))
    xi0 = np.linalg.solve(G1.T @ Q_inv @ G1 + 1e-10 * np.eye(3), G1.T @ Q_inv @ h1)
    R_hat = np.maximum(np.linalg.norm(mic_xy[1:] - xi0[:2], axis=1), 1e-3)

    B1 = np.diag(R_hat)
    Psi1_inv = np.linalg.inv(B1 @ Q @ B1 + 1e-12 * np.eye(M - 1))
    Cov_xi1 = np.linalg.inv(G1.T @ Psi1_inv @ G1 + 1e-10 * np.eye(3))
    xi1 = Cov_xi1 @ (G1.T @ Psi1_inv @ h1)

    G2 = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
    dx1, dy1, r1_est = xi1[0] - x1, xi1[1] - y1, xi1[2]
    h2 = np.array([dx1 ** 2, dy1 ** 2, r1_est ** 2])
    B2 = np.diag([dx1, dy1, r1_est])
    Psi2_inv = np.linalg.inv(4.0 * (B2 @ Cov_xi1 @ B2) + 1e-10 * np.eye(3))
    xi2 = np.linalg.solve(G2.T @ Psi2_inv @ G2 + 1e-10 * np.eye(2), G2.T @ Psi2_inv @ h2)
    p = np.array([
        x1 + (1.0 if dx1 >= 0 else -1.0) * np.sqrt(max(xi2[0], 0.0)),
        y1 + (1.0 if dy1 >= 0 else -1.0) * np.sqrt(max(xi2[1], 0.0)),
    ], dtype=np.float64)
    if not run_lm:
        return p

    def res_jac(pos):
        d = np.maximum(np.linalg.norm(pos - mic_xy, axis=1), 1e-6)
        e_res = r_diff - (d[1:] - d[0])
        u = (pos - mic_xy) / d[:, None]
        return e_res, (u[1:] - u[0])

    e_res, J = res_jac(p)
    F_cur = 0.5 * float(e_res @ Q_inv @ e_res)
    H, g = J.T @ Q_inv @ J, J.T @ Q_inv @ e_res
    mu, nu = 1e-3 * float(np.max(np.diag(H))) + 1e-8, 2.0
    for _ in range(max_iter):
        if np.linalg.norm(g, ord=np.inf) < 1e-9:
            break
        dp = np.linalg.solve(H + mu * np.eye(2), g)
        if np.linalg.norm(dp) < 1e-8 * (np.linalg.norm(p) + 1e-8):
            break
        p_try = p + dp
        e_try, J_try = res_jac(p_try)
        F_try = 0.5 * float(e_try @ Q_inv @ e_try)
        pred = 0.5 * float(dp @ (mu * dp + g))
        rho = (F_cur - F_try) / max(pred, 1e-15)
        if rho > 0.0:
            p, e_res, J, F_cur = p_try, e_try, J_try, F_try
            H, g = J.T @ Q_inv @ J, J.T @ Q_inv @ e_res
            mu *= max(1.0 / 3.0, 1.0 - (2.0 * rho - 1.0) ** 3)
            nu = 2.0
        else:
            mu *= nu
            nu *= 2.0
    return p
```

在边长 $1\ \mathrm{m}$ 的 4 麦桌阵定位 $2.5\ \mathrm{m}$ 近场源（测距标准差 $1\ \mathrm{cm}$）时，Chan 两步 WLS 无迭代误差约 $3.2\ \mathrm{cm}$，经 4 步 LM 精修逼近 CRLB（$2.8\ \mathrm{cm}$）。

![图227：GCC-PHAT、抛物线插值与两阶段 WLS / Nielsen GLS-LM 3D 定位流程](../figures/fig227_gcc_two_stage_wls_lm_flow.png)

> **怎么读图 227**：流程从 VAD 门控 GCC-PHAT 与亚采样插值出发，先由球面插值 SX 或 Chan–Ho 两步 WLS 给出无迭代 3D 初值，再经 Nielsen 增益比阻尼 GLS-LM 迭代闭环约 4 步收敛逼近 CRLB。底栏提示端射 GDOP 与平面阵零仰角 VDOP 误差边界，多人同讲须转向后续空间谱与子空间方法。

#### 几何误差放大（GDOP）与近场逆距离参数化

同样 $10\ \mu\mathrm{s}$ 的时延抖动，在正横与端射造成的角度误差天差地别。对 $\tau=(d/c)\sin\theta$ 微分可得**几何精度衰减因子（GDOP）**一阶误差传播：

$$\operatorname{var}(\hat\theta)\approx\left(\frac{c}{d\cos\theta}\right)^2\sigma_\tau^2.\tag{4-12}$$

式(4-12)握着两根杠杆：**孔径 $1/d$**（间距翻倍、误差减半）与**方位余弦 $1/|\cos\theta|$**（偏至 $60^\circ$ 时误差翻倍，逼近 $\pm 90^\circ$ 端射区急剧发散）。同样地，纯水平平面阵在贴近地平面（$\phi_{\mathrm{el}}\to 0^\circ$）处存在剧烈的**垂直精度衰减（VDOP）**，准确测俯仰必须在竖直方向拉出高度差。

![图94：TDOA 双曲线交汇与远场几何精度稀释（GDOP）示意](../figures/fig94_tdoa_hyperbolas_gdop.png)

> **怎么读图 94**：(a) 近场两条双曲线以大夹角相交，同时锁死角度与距离；(b) 同等时延容差下，近场绿块紧致，移至远场后双曲线近乎平行，红块沿径向剧烈拉长。

当说话人凑近到桌面阵几十厘米以内时，若仍套远场平面波模型会产生显著相位失配。在 $3$ 麦阵（$-5,0,+5\ \mathrm{cm}$）距中心 $r=20\ \mathrm{cm}$、$30^\circ$ 处，球面路程差与远场预测相差约 $4$～$5\ \mathrm{mm}$（$4\ \mathrm{kHz}$ 下达 $16^\circ$ 均方根相偏）。可在极坐标网格上以三麦 TDOA 均方根失配寻优：

$$e_m=\frac{\delta_m-\delta_m^{\mathrm{obs}}}{c},\qquad
J_{\mathrm{nf}}=\sqrt{\frac13\sum_{m=1}^3e_m^2}.\tag{4-13}$$

但时差对距离 $r$ 的灵敏度按 $O(1/r^2)$ 衰减，直接以 $r\in[r_{\min},\infty)$ 优化在远场会遭遇无界截断与梯度归零。工程上把变量换成**波前曲率（逆距离）** $\rho=1/r\ge 0$（单位 $\mathrm{m}^{-1}$）：远场平面波对应有界端点 $\rho=0$，贴麦 $20\ \mathrm{cm}$ 对应 $\rho=5\ \mathrm{m}^{-1}$。分子有理化展开表明相对路程差为 $\Delta r_m(\theta,\rho)=-\vec r_m^\top\vec u+\frac{\rho}{2}r_{m,\perp}^2+O(\rho^2)$（$r_{m,\perp}$ 为阵元到视线的垂直距离），在紧致区域 $(\theta,\rho)\in[-\pi/2,\pi/2]\times[0,\rho_{\max}]$ 内可无缝统一远场与近场（衔接[第 12 章 §12.2](12_acoustic-imaging.md#sec-12-2) 与[第 15 章 §15.3](15_target-extraction-diarization.md#sec-15-3)）。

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

**常规波束扫描（Bartlett / CBF 空间谱）**：把延迟求和权重 $\vec w=\vec a(\theta)$ 依次扫过每个候选方向 $\theta$，记录 $L$ 帧平均输出功率（下文省略固定频点 $k$）：

$$P_B(\theta)=\vec a^H(\theta)\hat{\mathbf R}_{xx}\vec a(\theta).\tag{4-14}$$

由于权重只管对齐当前扫描方向、不管别处是否存在大嗓门干扰，强干扰的旁瓣会顺着 Bartlett 宽主瓣溢出来，直接把邻近弱目标吞没；其角分辨率严格受限于孔径瑞利限 $\Delta\theta_{\mathrm{Rayleigh}}\approx 0.886\,\lambda/(D\cos\theta)$。

**自适应最小方差扫描（Capon / MVDR 空间谱）**：[Capon（1969）](https://epsc.wustl.edu/~ggeuler/reading/cam_noise_biblio/capon_1969-ieee-high-resolution_frequency-wavenumber_spectrum_analysis.pdf) 的思路是**“边扫边捂住干扰嘴”**。每扫到一个候选角 $\theta$，都临时求解一次约束最小总输出功率问题 $\min_{\vec w}\vec w^H\hat{\mathbf R}_{xx}\vec w\ \text{s.t.}\ \vec w^H\vec a(\theta)=1$，得到闭式权重 $\vec w_o(\theta)=\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)/(\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta))$，并将所得最小输出功率记作该方向的空间谱值：

$$P_C(\theta)=\frac{1}{\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)}.\tag{4-15}$$

关于该闭式解的完整 Wirtinger 梯度推导、配方法全局最优证明与噪声白化几何，统一安排在[第 5 章 §5.3](05_beamforming.md#sec-5-3)。Capon 的分辨极限随输入信干噪比（SINR）连续伸缩：对两等功率不相关源，瑞利限内只要满足输入信噪比高于阈值（约与 $(\Delta\theta/\Delta\theta_{\mathrm{Rayleigh}})^{-4}$ 成反比）且快拍数 $L\ge 2M$，Capon 就能把双峰劈开；一旦信噪比走低或发生相干多径，Capon 会同时压低目标与反射导致峰高剧烈塌陷。

![图194：Bartlett vs Capon 空间谱与扫描瞬时零陷透视](../figures/fig194_capon_scan_and_mute.png)

> **怎么读图 194**：8 麦半波长线阵同时面对 $-10^\circ$ 弱目标（$0\ \mathrm{dB}$）与 $+15^\circ$ 强干扰（$+15\ \mathrm{dB}$）。(a) 空间谱中，灰虚线 Bartlett 被 $+15^\circ$ 强干扰旁瓣彻底淹没，完全看不出 $-10^\circ$ 弱目标；蓝实线 Capon 清晰捞出 $-10^\circ$ 尖峰。(b) 瞄准 $-10^\circ$ 瞬间的波束方向图：绿实线 Capon 顺手在 $+15^\circ$ 强干扰处砸出 **$-73.5\ \mathrm{dB}$** 深零陷，捂死干扰后再量 $-10^\circ$ 功率，弱目标立刻浮现。

快拍数 $L<M$ 时 $\hat{\mathbf R}_{xx}$ 奇异不可逆，实际实现须施加对角加载并用 Cholesky/线性方程组求解代替显式求逆：可采用带功率量纲的**绝对加载** $\hat{\mathbf R}_{xx}+\varepsilon\mathbf I$，或尺度不变的**相对加载** $\mathbf R_{\mathrm{dl}}=\hat{\mathbf R}_{xx}+\alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\hat{\mathbf R}_{xx})}{M}\mathbf I$。需注意带加载分数 $1/(\vec a^H\mathbf R_{\mathrm{dl}}^{-1}\vec a)=\vec w_\varepsilon^H\hat{\mathbf R}_{xx}\vec w_\varepsilon+\varepsilon\|\vec w_\varepsilon\|_2^2$ 额外包含了正则惩罚项，汇报时须标明口径。

```text
Bartlett 与 Capon 批量空间谱计算流（单频点，免显式求逆）
X: (M, L) -> R_hat = (X @ X^H)/L (M, M) -> 厄米化 + 相对对角加载 R_dl
  ├── Bartlett: V = R_hat @ A_grid -> P_B = Re(sum(A* · V, axis=0))
  └── Capon:    解 R_dl @ U = A_grid -> P_C = 1 / Re(sum(A* · U, axis=0))
```

```python
# Bartlett 与对角加载 Capon 批量空间谱伪代码（使用 solve 替代显式 inv）
def bartlett_and_capon_spectrum(R_hat, A_grid, alpha_dl=1e-3):
    M = R_hat.shape[0]
    R_h = 0.5 * (R_hat + R_hat.conj().T)
    P_B = np.real(np.sum(A_grid.conj() * (R_h @ A_grid), axis=0))
    dl = alpha_dl * (float(np.real(np.trace(R_h))) / M + 1e-12)
    R_dl = R_h + dl * np.eye(M, dtype=np.complex128)
    U = np.linalg.solve(R_dl, A_grid)
    denom = np.maximum(np.real(np.sum(A_grid.conj() * U, axis=0)), 1e-12)
    P_C = 1.0 / denom
    return P_B, P_C
```

#### 算例 4-3：Bartlett 与 Capon——同一个 $\hat{\mathbf R}_{xx}$，两种读法

**设定**：$M=2$ 半波距线阵，单源在 $0^\circ$（功率 $1$），单麦白噪 $\sigma^2=0.25$，理想协方差 $\hat{\mathbf R}_{xx}=\begin{bmatrix}1.25&1\\1&1.25\end{bmatrix}$，行列式 $0.5625$，逆阵 $\hat{\mathbf R}_{xx}^{-1}=\frac{1}{0.5625}\begin{bmatrix}1.25&-1\\-1&1.25\end{bmatrix}$。比较 $0^\circ$（$\vec a_0=[1,1]^\top$）与 $30^\circ$（$\vec a_{30}=[1,+\mathrm{j}]^\top$）：

- **Bartlett（式 4-14）**：$P_B(0^\circ)=4.5$，$P_B(30^\circ)=2.5$，峰谷比仅 **$1.8$**（$2.55\ \mathrm{dB}$）；
- **Capon（式 4-15）**：$q(0^\circ)=8/9\Rightarrow P_C(0^\circ)=1.125$，$q(30^\circ)=40/9\Rightarrow P_C(30^\circ)=0.225$，峰谷比拉大至 **$5.0$**（$6.99\ \mathrm{dB}$）。扫到 $30^\circ$ 时 Capon 自动把 $0^\circ$ 真源泄漏压低至原功率的 $2\%$，从而把非声源背景大幅压平。

> Capon 仍受限于信噪比与矩阵逆的动态范围。若已知或可估计声源数 $K<M$，第 4.6 节直接把信号地板与噪声铅垂线彻底切开，进入子空间超分辨。

<a name="sec-4-6"></a>

### 4.6 子空间类：MUSIC、ESPRIT、宽带聚焦、直达筛选与源数估计

子空间类方法将 $M$ 维观测空间正交拆为 $K$ 维信号子空间与 $M-K$ 维噪声子空间。初读建议主攻 **§4.6.1（MUSIC 与空间平滑）** 和 **§4.6.5（AIC/MDL/SORTE 源数估计）**，其余标 `[★★ 进阶选读]` 的小节可先读主干结论、按需深挖。

<a name="sec-4-6-1"></a>

#### 4.6.1 MUSIC 与相干多径空间平滑（FBSS）

**三维房间几何直觉**：设 $M=3$ 只麦克风收到 $K=2$ 个不相关声源。两个真实导向矢量在房间地板上撑出整个二维平面（**信号子空间** $\mathbf E_s$），垂直于地板直指天花板的那根铅垂线则是剩下的一维**噪声子空间** $\mathbf E_n$。扫描候选方向 $\theta$，就像手里拿一根固定长度的木棍 $\vec a(\theta)$ 绕圈摆动并量它在铅垂线上的**影子长度** $\|\mathbf E_n^H\vec a(\theta)\|_2$：木棍一旦贴平地板（命中真源），铅垂影子瞬间缩为 $0$，取平方倒数立刻在真源方向捅出一根针状尖峰（[Schmidt, *IEEE TAP*, 1986](https://doi.org/10.1109/TAP.1986.1143830)）：

$$P_{\mathrm{MU}}(\theta)=\frac{1}{\|\mathbf E_n^H\vec a(\theta)\|_2^2}.\tag{4-16}$$

**三步正交性证明**：在窄带模型 $\vec x=\mathbf A\vec s+\vec v$ 下（声源与白噪声 $\mathbf R_{vv}=\sigma^2\mathbf I_M$ 不相关），总体协方差展开为

$$\mathbf R_{xx}=\mathbf A\mathbf R_{ss}\mathbf A^H+\sigma^2\mathbf I_M.\tag{4-17}$$

当 $K<M$、流形 $\mathbf A$ 列满秩且**源协方差严格正定（$\mathbf R_{ss}\succ\mathbf 0$，各源非完全相干）**时，$\mathbf A\mathbf R_{ss}\mathbf A^H$ 秩恰为 $K$。叠加 $\sigma^2\mathbf I_M$ 只把全部特征值平移 $+\sigma^2$、不改特征向量：前 $K$ 个大特征值 $\lambda_i>\sigma^2$ 对应 $\mathbf E_s$，后 $M-K$ 个等于 $\sigma^2$ 的特征值对应 $\mathbf E_n$。对任一噪声特征向量 $\vec e$ 代入 $\mathbf R_{xx}\vec e=\sigma^2\vec e$ 消去白噪并左乘 $\vec e^H$，得 $(\mathbf A^H\vec e)^H\mathbf R_{ss}(\mathbf A^H\vec e)=0$。因 $\mathbf R_{ss}\succ\mathbf 0$，必有 $\mathbf A^H\vec e=\vec 0$，即每个真源导向矢量与 $\mathbf E_n$ 严格正交（图 95 左半）。若有色噪声 $\mathbf R_{nn}\ne\sigma^2\mathbf I_M$，须左乘白化阵 $\mathbf R_{nn}^{-1/2}$ 同步变换协方差与全部候选导向（见 [E04-11](#e04-11)）。

![图95：MUSIC 子空间正交性与相干多径空间平滑机理](../figures/fig95_music_subspace_smoothing.png)

**算例 4-4（3 麦极简验算）**：$M=3$ 半波距阵，单源在 $0^\circ$（$\vec a_0=[1,1,1]^\top$，无噪），则 $\mathbf R_{xx}=\vec 1\vec 1^\top$（特征值 $3,0,0$），标准正交噪声基取 $\vec e_2=\frac{1}{\sqrt 2}[1,-1,0]^\top$、$\vec e_3=\frac{1}{\sqrt 6}[1,1,-2]^\top$。代入真源 $0^\circ$ 投影全为零、伪谱趋于无穷；代入偏离角 $30^\circ$（$\vec a_{30}=[1,+\mathrm{j},-1]^\top$）投影模方和为 $1+5/3=8/3$，伪谱跌至 $0.375$。

#### 灵魂直觉：相干多径合体坍缩与 2 行空间平滑救场

回到证明最后一步：一旦墙壁反射声是直达声的锁定相干副本（$S_2=q S_1$），$\mathbf R_{ss}$ 的秩瞬间从 $2$ 塌缩成 $1$。原本撑起二维信号地板的两个独立声源，在 4 麦眼中死死焊成了单列合成向量，二维地板塌成一根一维直线，噪声铅垂线趁机膨胀，普通 MUSIC 双峰彻底崩盘。

**“两张脸识别合体源” 4 麦口算例**：取 $M=4$ 半波长均匀线阵，$-30^\circ$ 直达声与 $+30^\circ$ 反射声等幅同相完全相干。按全书统一正指数导向约定，两者的导向矢量分别为 $\vec a(-30^\circ)=[1,-\mathrm{j},-1,+\mathrm{j}]^\top$ 与 $\vec a(+30^\circ)=[1,+\mathrm{j},-1,-\mathrm{j}]^\top$。

1. **4 麦全阵看到的是一根秩 1 直线**：两束波死锁相加，四麦观测永远卡在同一个合成矢量上，$\vec v=\vec a(-30^\circ)+\vec a(+30^\circ)=[2,\,0,\,-2,\,0]^\top$。无论攒多少帧快拍，无噪协方差 $\vec v\vec v^H$ 只有 1 个非零特征值（秩 1），普通 MUSIC 无法同时认出 $-30^\circ$ 与 $+30^\circ$。
2. **空间平滑把 4 麦切成两把重叠 3 麦子阵（$P=3, L=2$）**：前 3 麦子阵（麦 1～3）看到 $\vec u_1=[2,\,0,\,-2]^\top$，后 3 麦子阵（麦 2～4）看到 $\vec u_2=[0,\,-2,\,0]^\top$。
3. **心算内积验证垂直**：$\vec u_1^\top\vec u_2 = 2\times 0 + 0\times(-2) + (-2)\times 0 = \mathbf{0}$。因为 $-30^\circ$ 与 $+30^\circ$ 两束波经过相邻阵元时相位旋转方向相反（顺转 $90^\circ$ vs 逆转 $90^\circ$），子阵向右移一格后合体向量相位重排。将两子阵 $3\times 3$ 协方差平均 $\mathbf R_{\mathrm f}=\frac{1}{2}(\mathbf R_{1:3}+\mathbf R_{2:4})$，特征值由 $[8,0,0,0]$ 恢复为 $[4,2,0]$，$-30^\circ$ 与 $+30^\circ$ 双峰原地复活。

![图195：空间平滑“两张脸拆穿合体怪兽”机理与 MUSIC 双峰复活](../figures/fig195_music_spatial_smoothing_monster.png)

> **怎么读图 195**：(a) 4 麦合体锁成秩 1 向量 $[2,0,-2,0]^\top$，蓝框与绿框分别切出前 3 麦与后 3 麦重叠子阵；(b) 两张子阵向量严格垂直 $90^\circ$（$\vec u_1^\top\vec u_2=0$），把信号秩从 1 撑回 2；(c) 实算 MUSIC 伪谱对照：红虚线未平滑在 $\pm 30^\circ$ 崩盘，绿实线经 2 行前向空间平滑后精准复活 $\pm 30^\circ$ 双峰。

**前后向空间平滑（FBSS）将容量从 $\lfloor M/2\rfloor$ 提至 $\lfloor 2M/3\rfloor$ 的代数证明**：将 $M$ 元 ULA 划分为 $L=M-P+1$ 个长度为 $P$ 的重叠子阵，前向平滑协方差 $\mathbf R_{\mathrm f}=\frac{1}{L}\sum_{l=1}^L\mathbf R_l$；利用 ULA 中心厄米对称性引入反对角全 1 交换阵 $\mathbf J_P$，构造**前后向空间平滑（FBSS，[Pillai & Kwon, *IEEE TASSP*, 1989](https://doi.org/10.1109/29.17496)）**：

$$\mathbf R_{\mathrm{fb}}=\frac{1}{2}\big(\mathbf R_{\mathrm f}+\mathbf J_P\mathbf R_{\mathrm f}^*\mathbf J_P\big).\tag{4-18}$$

把 $K$ 个完全相干源的等效信号协方差展开为 $\tilde{\mathbf S}_{\mathrm{fb}}=\frac{1}{2L}\mathbf H_{\mathrm{fb}}\mathbf H_{\mathrm{fb}}^H$，其中 $\mathbf D=\operatorname{diag}(e^{+\mathrm{j}\phi_1},\dots,e^{+\mathrm{j}\phi_K})$ 各对角元互异，矩阵

$$\mathbf H_{\mathrm{fb}}=\bigl[\,\vec s,\ \mathbf D\vec s,\ \dots,\ \mathbf D^{L-1}\vec s,\ \mathbf D^{-(M-1)}\vec s^*,\ \dots,\ \mathbf D^{-(P-1)}\vec s^*\,\bigr]\in\mathbb C^{K\times 2L}.$$

纯前向平滑（FSS）仅含前 $L$ 列范德蒙德向量，满行秩需 $L\ge K$，联立至少留 1 维噪声子空间 $P\ge K+1$ 得 $M=P+L-1\ge 2K\Rightarrow K_{\max}^{\mathrm{FSS}}=\lfloor M/2\rfloor$。而 FBSS 的 $\mathbf H_{\mathrm{fb}}$ 拥有 **$2L$ 列**，一般相位下满行秩仅需 $2L\ge K$（即 $L\ge\lceil K/2\rceil$），联立 $P\ge K+1$ 得 $M=P+L-1\ge\frac{3}{2}K$，即 $K_{\max}^{\mathrm{FBSS}}=\lfloor 2M/3\rfloor$（最优子阵折中取 $P=M-\lceil K/2\rceil+1$，注意特定简并相位下仍可能掉秩，见 [E04-04](#e04-04)）。在 6 麦半波 ULA 上分辨 4 个完全相干多径源时，FSS 最多仅支持 3 源，而 FBSS 取 $P=5, L=2$ 后 $2L=4\ge K$ 且 $P>4$，完整解开全部 4 个相干源。

**12 行自包含 MUSIC + 2 行空间平滑微代码（注意 `eigh` 升序切片）**：调用 `np.linalg.eigh` 时特征值按从小到大升序返回，噪声子空间位于前段 `evecs[:, :P - K]`；若误写成 `evecs[:, K:]`，会在真源方向砸出深坑。完整实验见[微玩具 Toy 05（4 麦相干 MUSIC 与空间平滑）](../micro_toys/toy05_music_spatial_smooth.py)，在真实语音切片（`--mode real`，2 kHz STFT）上，未平滑时次大特征值塌缩至 `0.001`，2 行平滑后特征值复活为 `[0.001, 1.614, 4.728]` 并精准锁定 `-20.0°` 与 `+25.0°`。

```python
import numpy as np

def music_fss_db(R, K=2, smooth=True, grid_deg=np.linspace(-90, 90, 361)):
    # 1. 2 行前向空间平滑：4 麦切前/后 3 麦重叠子阵平均，复活秩 2
    Rm = 0.5 * (R[:3, :3] + R[1:4, 1:4]) if smooth else R
    P = Rm.shape[0]
    # 2. eigh 按升序返回：前 P-K 列才是噪声子空间
    _, evecs = np.linalg.eigh(Rm)
    En = evecs[:, : P - K]
    # 3. 批量计算所有扫描角到噪声子空间的投影能量并取倒数
    A = np.exp(+1j * np.pi * np.arange(P)[:, None] * np.sin(np.deg2rad(grid_deg)))
    denom = np.real(np.sum(A.conj() * ((En @ En.conj().T) @ A), axis=0))
    spec = 1.0 / np.maximum(denom, 1e-12)
    return 10.0 * np.log10(spec / spec.max())
```

```bash
# 真实 WAV 模式与经典故障触发（相干坍缩 / eigh 切片写反）
python micro_toys/toy05_music_spatial_smooth.py --mode real
python micro_toys/toy05_music_spatial_smooth.py --break coherent_sources
python micro_toys/toy05_music_spatial_smooth.py --break wrong_order
python micro_toys/toy05_music_spatial_smooth.py --student
```

#### root-MUSIC：均匀线阵伴随矩阵多项式求根

对均匀线阵，**root-MUSIC** 用复平面多项式求根代替角度网格扫描。按全书正指数导向约定令 $z=e^{+\mathrm{j}\frac{2\pi d}{\lambda}\sin\theta}$、$\vec a(z)=[1,z,\dots,z^{M-1}]^\top$，记噪声投影阵 $\mathbf Q=\mathbf E_n\mathbf E_n^H$。在单位圆 $|z|=1$ 上 $z^*=z^{-1}$，把 $\vec a^H(z)\mathbf Q\vec a(z)=0$ 延拓并通乘 $z^{M-1}$，得 $2(M-1)$ 次多项式（系数按斜对角线求和）：

$$\begin{aligned}
c_r&=\sum_{n-m=r}Q_{mn}\quad\big(-(M-1)\le r\le M-1\big),\\
p(z)&=z^{M-1}\sum_{r=-(M-1)}^{M-1}c_r z^r=0.
\end{aligned}\tag{4-19}$$

由 $\mathbf Q$ 厄米对称可得 $c_{-r}=c_r^*$，因此所有非圆上根必沿同一射线成**共轭倒数对** $(z_0,1/z_0^*)$ 跨立单位圆内外；无噪真源是单位圆上的二重根，加噪后裂成紧贴单位圆内外的一对镜像根。求解时构造 $(2P-2)\times(2P-2)$ **伴随矩阵**求特征值得到全部根，滤除 $|z|\ge 1$ 仅留圆内根，按 $|1-|z_i||$ 从小到大选前 $K$ 个根，由 $\hat\theta_k=\arcsin\bigl(\frac{\lambda}{2\pi d}\arg z_k\bigr)$ 免网格读出连续角度（三麦精确因式分解 $p(z)=-\frac{1}{3}(z-1)^2(z^2+4z+1)$ 见 [E04-19](#e04-19)）。

```text
FBSS + root-MUSIC 免网格求根数据流（仅限等距 ULA）
R_hat (M,M) -> 切 L=M-P+1 重叠子阵 -> FBSS: 0.5*(R_f + J R_f* J) (P,P)
  -> EVD 取噪声投影 Q = E_n E_n^H (P,P) -> 2P-1 条对角求和得多项式系数 c_r
  -> (2P-2)×(2P-2) 伴随矩阵求根 -> 滤 |z|<1 选最贴单位圆 K 根 -> 反算 θ_k
```

```python
# FBSS + root-MUSIC 伴随矩阵求根完整伪代码（含前导零剥离保护）
def fbss_root_music(R_hat, K, d, f_hz, P=None, c=343.0):
    M = R_hat.shape[0]
    P = (M - int(np.ceil(K / 2.0)) + 1) if P is None else P
    L = M - P + 1
    R_f = sum(R_hat[l : l + P, l : l + P] for l in range(L)) / L
    J_P = np.fliplr(np.eye(P))
    R_fb = 0.5 * (R_f + J_P @ np.conj(R_f) @ J_P)
    R_fb = 0.5 * (R_fb + R_fb.conj().T)
    _, evecs = np.linalg.eigh(R_fb)
    En = evecs[:, : P - K]
    Q = En @ En.conj().T
    coeffs = np.array([np.sum(np.diag(Q, k=r)) for r in range(P - 1, -P, -1)])
    nz = np.where(np.abs(coeffs) > 1e-14 * np.max(np.abs(coeffs)))[0]
    roots_all = np.roots(coeffs[nz[0] : nz[-1] + 1])
    inside = roots_all[np.abs(roots_all) < 1.0 - 1e-12]
    z_sel = inside[np.argsort(np.abs(1.0 - np.abs(inside)))[:K]]
    sin_th = np.clip(np.angle(z_sel) * c / (2.0 * np.pi * f_hz * d), -1.0, 1.0)
    return np.sort(np.rad2deg(np.arcsin(sin_th)))
```

> 语音跨多频点时，最轻量的非相干宽带叠加是直接聚合噪声投影分母 $P_{\mathrm{incoh}}(\theta)=[\sum_f\|\mathbf E_n^H(f)\vec a(f,\theta)\|_2^2]^{-1}$。初读完成本节后，可直接跳读 [§4.6.5 源数估计](#sec-4-6-5)；§4.6.2～§4.6.4 可按需选读。

<a name="sec-4-6-2"></a>

#### 4.6.2 旋转不变子空间法（LS/TLS-ESPRIT 与 UCA-ESPRIT） [★★ 进阶选读]

当阵列存在平移距离为 $\Delta d$ 的一对相同子阵（如均匀线阵的前 $P$ 麦与后 $P$ 麦），**ESPRIT**（[Roy & Kailath, *IEEE TASSP*, 1989](https://doi.org/10.1109/29.32276)）直接把空间物理平移转化为复平面相位旋转 $\zeta_k=e^{+\mathrm{j}2\pi\Delta d\sin\theta_k/\lambda}$，免网格扫峰、闭式求全部角度。

三麦单源玩具例直观展示原理：半波长阵 $30^\circ$ 真源导向 $\vec a=[1,\mathrm{j},-1]^\top$，前两行 $\vec e_1=[1,\mathrm{j}]^\top$、后两行 $\vec e_2=[\mathrm{j},-1]^\top=\mathrm{j}\vec e_1$，旋转因子 $\Psi=\mathrm{j}$ 的辐角 $+\pi/2$ 立即反演出 $30^\circ$。一般多源须从**同一全阵协方差**提取信号子空间 $\mathbf E_s=\mathbf A\mathbf T$，再用选行矩阵 $\mathbf J_1,\mathbf J_2$ 切出两子块（不可分别分解两子阵，否则换基阵不同会破坏相似性，见 [E04-13](#e04-13)）：

$$\begin{aligned}
\mathbf E_{s1}&=\mathbf J_1\mathbf E_s=\mathbf A_1\mathbf T,\qquad
\mathbf E_{s2}=\mathbf J_2\mathbf E_s=\mathbf A_1\mathbf D\mathbf T,\\
\mathbf E_{s2}&=\mathbf E_{s1}\boldsymbol\Psi,\qquad
\boldsymbol\Psi=\mathbf T^{-1}\mathbf D\mathbf T.
\end{aligned}\tag{4-20}$$

$$u_k=\frac{\lambda\arg\hat\zeta_k}{2\pi\Delta d},\qquad
\theta_k=\arcsin(u_k).\tag{4-21}$$

由于相似变换 $\mathbf T^{-1}\mathbf D\mathbf T$ 保持特征值不变，$\boldsymbol\Psi$ 的 $K$ 个特征值恰为 $\zeta_1,\dots,\zeta_K$。最小二乘（LS）只假定 $\mathbf E_{s2}$ 含噪、在低 SNR 下有向 $0^\circ$ 收缩的系统偏差；**总体最小二乘（TLS-ESPRIT）**对两子块误差对称建最小扰动 $\min\|\Delta\mathbf E_{s1}\|_F^2+\|\Delta\mathbf E_{s2}\|_F^2\ \text{s.t.}\ (\mathbf E_{s1}+\Delta\mathbf E_{s1})\boldsymbol\Psi=\mathbf E_{s2}+\Delta\mathbf E_{s2}$：构造增广矩阵 $\mathbf C=[\mathbf E_{s1},\mathbf E_{s2}]\in\mathbb C^{P\times 2K}$ 并作 SVD $\mathbf C=\mathbf U\boldsymbol\Sigma\mathbf V^H$，将右奇异阵 $\mathbf V\in\mathbb C^{2K\times 2K}$ 均分为四个 $K\times K$ 子块 $\mathbf V_{11},\mathbf V_{12},\mathbf V_{21},\mathbf V_{22}$。后 $K$ 列张成近似零空间 $\mathbf E_{s1}\mathbf V_{12}+\mathbf E_{s2}\mathbf V_{22}\approx\mathbf 0$，从而给出闭式解（有噪时仅取特征值辐角反算 DOA）：

$$\widehat{\boldsymbol\Psi}_{\mathrm{LS}}=\mathbf E_{s1}^{+}\mathbf E_{s2},\qquad
\widehat{\boldsymbol\Psi}_{\mathrm{TLS}}=-\mathbf V_{12}\mathbf V_{22}^{-1}.\tag{4-22}$$

```text
TLS-ESPRIT 增广 SVD 四分块闭式数据流
R_hat (M,M) -> EVD 取主信号子空间 E_s (M,K) -> 切子阵 E_s1, E_s2 (M-1,K)
  -> 拼接增广阵 C = [E_s1, E_s2] (M-1,2K) -> SVD 右奇异阵 V 四分块 (各 K×K)
  -> Ψ_TLS = -V12 @ inv(V22) (V22 病态回退 LS) -> 求特征值辐角 -> DOA θ_k
```

```python
# TLS-ESPRIT 完整伪代码（含 V22 病态自动回退与拷贝保护，避开共享视图坑）
def tls_esprit_ula(R_hat, K, d, f_hz, c=343.0):
    M = R_hat.shape[0]
    _, evecs = np.linalg.eigh(0.5 * (R_hat + R_hat.conj().T))
    E_s = evecs[:, M - K :]
    E1, E2 = E_s[:-1, :].copy(), E_s[1:, :].copy()
    _, _, Vh = np.linalg.svd(np.hstack([E1, E2]), full_matrices=False)
    V = Vh.conj().T
    V12, V22 = V[:K, K:], V[K:, K:]
    if np.linalg.cond(V22) > 1e8:
        Psi = np.linalg.lstsq(E1, E2, rcond=None)[0]
    else:
        Psi = -V12 @ np.linalg.inv(V22)
    sin_th = np.clip(np.angle(np.linalg.eigvals(Psi)) * c / (2.0 * np.pi * f_hz * d), -1.0, 1.0)
    return np.sort(np.rad2deg(np.arcsin(sin_th)))
```

在 8 麦半波 ULA、$0^\circ$ 与 $8^\circ$ 双源、SNR $=0\ \mathrm{dB}$、$100$ 帧条件下，LS-ESPRIT 平均 RMSE 为 $1.42^\circ$，TLS-ESPRIT 降至 $0.91^\circ$，速度比 $0.1^\circ$ 网格 MUSIC 快约 $30\times$。

![图141 root-MUSIC 单位圆求根与 ESPRIT 双子阵平移不变性](../figures/fig141_root_music_esprit_geometry.png)

> **怎么读图 141**：左图展示 root-MUSIC 在复平面上的 8 麦求根结果——两颗绿星信号根贴近单位圆 $|z|=1$，上半圆对应 $+34.0^\circ$、下半圆对应 $-26.0^\circ$，圆外各配共轭倒数伙伴，红圈杂散根远离单位圆；右图把 6 麦线阵切为阵元 1～5 与 2～6 两个平移 $\Delta$ 的重叠子阵，遵循式(4-19)/(4-20)正指数导向约定 $\phi_k=e^{+\mathrm{j}\kappa\Delta\sin\theta_k}$，由 $\mathbf U_{S2}=\mathbf U_{S1}\boldsymbol\Psi$ 特征值直出 DOA。

**均匀圆阵相位模式 ESPRIT（UCA-ESPRIT）**：半径为 $r$、极角 $\gamma_m=2\pi m/M$ 的开放均匀圆阵（0-based 索引、数学极角 $\varphi=\pi/2-\theta$）在阵元域没有平移不变性。对圆周做离散傅里叶变换并按柱贝塞尔函数做径向均衡 $w_n=1/[\mathrm{j}^n J_n(\kappa r)]$（矩阵 $\mathbf B_{\mathrm{pm}}$）后，模式域导向化为等步进范德蒙德向量，恢复旋转不变性（[Mathews & Zoltowski, *IEEE TSP*, 1994](https://doi.org/10.1109/78.317861)）：

$$\begin{aligned}
b_n(\varphi)&=\frac{1}{M}\sum_{m=0}^{M-1}e^{-\mathrm{j}n\gamma_m}a_m(\varphi)
=\mathrm{j}^n J_n(\kappa r)e^{-\mathrm{j}n\varphi}+\varepsilon_n(\varphi),\\
\tilde{\vec a}(\varphi)&=\mathbf B_{\mathrm{pm}}\vec a(\varphi)
\approx\big[e^{+\mathrm{j}N_m\varphi},\ldots,1,\ldots,e^{-\mathrm{j}N_m\varphi}\big]^\top,\\
\tilde{\vec a}_2(\varphi)&\approx e^{-\mathrm{j}\varphi}\tilde{\vec a}_1(\varphi).
\end{aligned}\tag{4-23}$$

因径向均衡非酉变换，分解前须先按模式噪声协方差 $\mathbf W_n=\mathbf B_{\mathrm{pm}}\mathbf B_{\mathrm{pm}}^H$ 白化、提取子空间后再反白化，并注意开放圆阵在 $J_n(\kappa r)=0$ 处存在奇异零频（复算与 $M=8$ 对照 $M=4$ 混叠见 [E04-22](#e04-22)）。

<a name="sec-4-6-3"></a>

#### 4.6.3 宽带相干子空间聚焦（ISM / CSSM / RSS / WAVES / TOPS） [★★ 进阶选读]

宽带语音横跨 $J$ 个频点 $f_1,\dots,f_J$，各频点导向“刻度尺”不同，无法直接相加协方差。处理宽带信号有四条经典子空间路线：

1. **ISM（非相干信号子空间平均）**：在每个频点独立跑 MUSIC 后将分母跨频求和或几何平均；实现最轻，但无法把跨频快拍合到同一协方差里，遇到全频相干多径时每一频点都各自秩塌缩而全线失效。
2. **CSSM / RSS（相干旋转信号子空间聚焦）**：[Wang & Kaveh（1985）](https://doi.org/10.1109/TASSP.1985.1164667) 先由粗扫给出初始方向集 $\hat\Theta^{(0)}$，用聚焦矩阵 $\mathbf T_j$ 将各频点流形对齐至参考频点 $f_0$ 再跨频平均，既攒足快拍又靠跨频相位差解开相干反射（式 4-24）。[Hung & Kaveh（1988）](https://doi.org/10.1109/29.1655) 的 **RSS** 进一步施加酉约束 $\mathbf T_j^H\mathbf T_j=\mathbf I_M$ 以免着色白噪声：对交叉阵做 SVD $\mathbf A(f_j,\hat\Theta^{(0)})\mathbf A^H(f_0,\hat\Theta^{(0)})=\mathbf U_j\boldsymbol\Sigma_j\mathbf V_j^H$，最优酉聚焦阵闭式解为 $\mathbf T_j^{\mathrm{RSS}}=\mathbf V_j\mathbf U_j^H$（可做 2 轮“聚焦 → 精估 → 再聚焦”消除初值偏差）。
3. **WAVES（加权平均信号子空间，Di Claudio & Parisi, 2001）**：不直接平均协方差，而是先在各频点提取 $K$ 维信号子空间 $\mathbf E_s(f_j)$ 与信噪比加权对角阵 $\mathbf P_j=\operatorname{diag}\!\bigl((\lambda_{j,k}-\hat\sigma_j^2)/\sqrt{\lambda_{j,k}\hat\sigma_j^2}\bigr)$，经 RSS 酉聚焦后横向拼接为宽带矩阵 $\mathbf Z=[\mathbf T_1\mathbf E_s(f_1)\mathbf P_1,\dots,\mathbf T_J\mathbf E_s(f_J)\mathbf P_J]\in\mathbb C^{M\times JK}$，对 $\mathbf Z$ 做一次总 SVD 取后 $M-K$ 左奇异向量作宽带噪声子空间；它对跨频噪声功率不均与聚焦初值误差比 CSSM 更稳健。
4. **TOPS（测试信号子空间正交性，[Yoon 等, 2006](https://doi.org/10.1109/TSP.2006.872581) — 免初值粗扫）**：取能量最高参考频点 $f_0$ 的信号子空间 $\mathbf F_0=\mathbf E_s(f_0)$，按频差相移阵 $\boldsymbol\Phi(\Delta f_j,\theta)=\operatorname{diag}(\vec a(f_j-f_0,\theta))$ 将其平移至各频点 $\mathbf U_j(\theta)=\boldsymbol\Phi(\Delta f_j,\theta)\mathbf F_0$。为消除其余非目标列在有噪条件下催生的假峰，必须左乘**正交补去偏投影阵** $\mathbf P_j(\theta)=\mathbf I_M-\frac{1}{M}\vec a(f_j,\theta)\vec a^H(f_j,\theta)$ 得到 $\mathbf U_j'(\theta)=\mathbf P_j(\theta)\mathbf U_j(\theta)$，再与各频噪声子空间拼接检验最小奇异值降秩（式 4-25）。完整定理证明收归[进阶深度手册：宽带子空间聚焦](../deep-dives/doa-bf-advanced.md#sec-2-1)：

$$\begin{aligned}
\mathbf R_{xx,f}&=\frac{1}{J}\sum_{j=1}^J \mathbf T_j\mathbf R_{xx}(f_j)\mathbf T_j^H
=\frac{1}{J}\sum_{j=1}^J\widetilde{\mathbf A}_j\mathbf R_{ss,j}\widetilde{\mathbf A}_j^H
+\frac{1}{J}\sum_{j=1}^J\sigma_j^2\mathbf T_j\mathbf T_j^H.
\end{aligned}\tag{4-24}$$

$$\begin{aligned}
\mathbf D(\theta)&=\Bigl[\mathbf U_1'^H(\theta)\mathbf E_n(f_1),\,\ldots,\,\mathbf U_{J-1}'^H(\theta)\mathbf E_n(f_{J-1})\Bigr],\\
P_{\mathrm{TOPS}}(\theta)&=\frac{1}{\sigma_{\min}\big(\mathbf D(\theta)\big)}.
\end{aligned}\tag{4-25}$$

```text
TOPS 免初值宽带定位（含关键去偏投影 P_j）维度流
R(f_j) (J,M,M) -> EVD: f0 取 F0 (M,K); 其余 f_j 取 W_j=E_n(f_j) (M,M-K)
  -> 遍历候选角 θ: 频差平移 U_j = diag(a(f_j-f0, θ)) @ F0 (M,K)
  -> 去偏投影 U_j' = (I - a(f_j,θ) a(f_j,θ)^H / M) @ U_j (M,K)
  -> 横拼 D(θ) = [U_1'^H W_1, ..., U_{J-1}'^H W_{J-1}] (K, (J-1)(M-K))
  -> P_TOPS(θ) = 1 / (σ_min(D(θ)) + eps)
```

```python
# TOPS 宽带定位完整伪代码（必须传精确物理频率 freqs_hz，防子带下标错位偏角）
def tops_wideband_doa(R_list, freqs_hz, steer_fn, K, theta_grid):
    J, M, _ = R_list.shape
    ref_idx = int(np.argmax([np.real(np.trace(R_list[j])) for j in range(J)]))
    f0 = freqs_hz[ref_idx]
    _, v0 = np.linalg.eigh(0.5 * (R_list[ref_idx] + R_list[ref_idx].conj().T))
    F0 = v0[:, M - K :]
    other = [j for j in range(J) if j != ref_idx]
    W_list = [np.linalg.eigh(0.5 * (R_list[j] + R_list[j].conj().T))[1][:, : M - K] for j in other]

    spec = np.zeros(len(theta_grid), dtype=np.float64)
    I_M = np.eye(M, dtype=np.complex128)
    for ti, th in enumerate(theta_grid):
        blocks = []
        for idx_o, j in enumerate(other):
            a_df = steer_fn(freqs_hz[j] - f0, th)
            a_fj = steer_fn(freqs_hz[j], th)
            U_j = a_df[:, None] * F0
            U_p = (I_M - np.outer(a_fj, np.conj(a_fj)) / float(M)) @ U_j
            blocks.append(U_p.conj().T @ W_list[idx_o])
        s_vals = np.linalg.svd(np.hstack(blocks), compute_uv=False)
        spec[ti] = 1.0 / max(float(s_vals[-1]), 1e-12)
    return spec
```

注意 TOPS 失效边界：它在低 SNR（$<0\ \mathrm{dB}$）或全频完全相干源下因各单频信号子空间秩亏而退化，此时应改用 RSS-CSSM 或 WAVES；实现中应直接按真实物理频率数组算 $\Delta f_j=f_j-f_0$，避免把 FFT 槽号与切片下标混用。

![图48 非酉聚焦后的信号与噪声特征值](../figures/fig48_focus_noise.png)

![图49 相干源的两频导向与酉聚焦](../figures/fig49_coherent_frequency_rank.png)

> **怎么读图 48 与图 49**：图 48 揭示非酉聚焦的危险——未白化时正交纯噪声轴功率被拉升至 $5$、盖过目标轴 $3$，须经联合白化或改用酉聚焦把目标轴拉回第一（[E04-17](#e04-17)）。图 49 展示双频相干去相干：(a) $1\ \mathrm{kHz}$（蓝）与 $3\ \mathrm{kHz}$（橙斜纹）单频协方差均只有单个大特征值 $8.0$（秩 1）；(b) 未聚焦跨频平均仍卡死在秩 1（$\lambda_1=8.0$）；(c) 经酉聚焦对齐 $3\ \mathrm{kHz}$ 阵元后，双频源比正交（$-\mathrm{j}$ vs $+\mathrm{j}$），跨频平均恢复出 $\lambda_1=\lambda_2=4$ 的满秩二维信号子空间（[E04-18](#e04-18)）。

<a name="sec-4-6-4"></a>

#### 4.6.4 强混响直达路径筛选（DPD / 抗噪跨段 DP-RTF / 盲 CDR） [★★ 进阶选读]

面对强混响（$T_{60}>0.5\ \mathrm{s}$），绝大多数 STFT 时频格被多方向晚期反射占据，仅音节起振（onset）瞬间由单一直达平面波主导。需要牢记：单频秩 1 不等于纯直达声，直达声与单条强镜面反射相干叠加仍为秩 1（反例见 [E04-20](#e04-20)）。三大直达筛选工具从不同物理维度剔除混响格，完整证明收归[进阶深度手册：强混响直达路径筛选](../deep-dives/doa-bf-advanced.md#sec-2-3)：

1. **直达占优检验（DPD-Test，[Nadiri & Rafaely, 2014](https://doi.org/10.1109/TASLP.2014.2337846)）**：在球谐域（或任意 $M$ 麦空域）对目标时频格 $(k,\ell)$ 的局部邻域 $J_f\times J_t$（典型 $3$ 频点 $\times 5$ 帧）计算局部平滑协方差 $\bar{\mathbf R}[k,\ell]=\frac{1}{J_f J_t}\sum_{\delta k,\delta\ell}\vec x[k+\delta k,\ell+\delta\ell]\vec x^H[k+\delta k,\ell+\delta\ell]$，仅保留最大与次大奇异值比满足 $\sigma_1/(\sigma_2+\varepsilon)\ge\mathrm{TH}_{\mathrm{DPD}}$（典型 $4$～$10$）的近似秩 1 起振格，再用其主特征向量 $\vec v_1[k,\ell]$ 做单源 MUSIC 或方向直方图投票（图 142(a)）。
2. **抗噪跨段直达相对传递函数（DP-RTF，[Li 等, 2016](https://www.gipsa-lab.grenoble-inp.fr/~laurent.girin/papers/Li_et_al_TASLP_2016.pdf)）**：两通道帧域 CTF 满足交叉关系，无噪两抽头 $Q=2$ 下可直接按式(4-26)由线性回归首分量 $b_0/a_0$ 提取直达比（[E04-21](#e04-21)）：

$$\vec z_p=[x_p,\,x_{p-1},\,y_{p-1}]^\top,\qquad
\vec g=[b_0/a_0,\,b_1/a_0,\,-a_1/a_0]^\top,\qquad
y_p=\vec z_p^\top\vec g.\tag{4-26}$$

在有平稳加性噪声时，直接时频回归会因噪声自相关产生偏置。抗噪跨段法利用语音高度非平稳而背景噪声近似平稳的特性，将时间轴切为 $D\ge 2Q$ 段，计算各段互谱与滞后自谱并引入未知噪声常数项 $c_n$ 构成超定方程 $\hat\Phi_{m,1}[k,d]=\sum_{q=0}^{Q-1}A_m[k,q]\hat\Phi_{1,1}^{(q)}[k,d]+c_n$，解得 $q=0$ 抽头即为抗噪直达 DP-RTF（若语音缺乏非平稳起伏使矩阵条件数过高则跳过该频点）。
3. **双麦盲相干扩散比（$\mathrm{CDR}_{\mathrm{nodir}}$，[Schwarz & Kellermann, 2015](https://doi.org/10.1109/TASLP.2015.2418571)）**：借助已知球面扩散相干 $\Gamma_n(f)=\operatorname{sinc}(2fd/c)$ 与单位模直达相干 $|\Gamma_s|=1$ 消去未知角度，闭式估出直达混响比与软权重 $w_{\mathrm{CDR}}=\widehat{\mathrm{CDR}}/(\widehat{\mathrm{CDR}}+1)\in[0,1]$ 嵌入 GCC/SRP-PHAT（[E04-23](#e04-23)）：

$$\begin{aligned}
a&=|\Gamma_x-\Gamma_n|^2,\qquad
b=|\Gamma_x|^2-\Gamma_n\operatorname{Re}\{\Gamma_x\},\qquad
c_0=|\Gamma_x|^2-1,\\
\widehat{\mathrm{CDR}}_{\mathrm{nodir}}&=\frac{b+\sqrt{b^2-ac_0}}{1-|\Gamma_x|^2}.
\end{aligned}\tag{4-27}$$

**工程三道防 NaN 保护**：① 钳位递归复相干模长 $|\hat\Gamma_x|\le 0.9999$，防分母归零；② 判别式 $\Delta_{\mathrm{CDR}}=b^2-ac_0$ 硬截断至非负，防开方出错；③ 剔除 $|\Gamma_n|>0.98$ 的极低频不可辨识带并钳位输出上限。在强混响走廊（$T_{60}=1.2\ \mathrm{s}$）中，CDR 软权重把晚期混响帧压低至 $<0.1$、保留起振帧 $>0.8$，常能将 SRP-PHAT 定位误差从二十余度拉回 $3^\circ$ 量级；但遇到极强近距镜面一次反射（高相干非弥散）时仍需配合 DPD 频域平滑或起振先到检测。

```python
# DPD 局部奇异值比直达筛选 + 盲 CDR 三道防 NaN 软权重伪代码
def dpd_direct_mask(X_f_m_t, J_f=3, J_t=5, th_dpd=6.0, eps=1e-12):
    F, M, T = X_f_m_t.shape
    hf, ht = J_f // 2, J_t // 2
    mask = np.zeros((F, T), dtype=bool)
    for k in range(hf, F - hf):
        for l in range(ht, T - ht):
            patch = X_f_m_t[k - hf : k + hf + 1, :, l - ht : l + ht + 1]
            P_mat = patch.transpose(1, 0, 2).reshape(M, -1)
            R_loc = (P_mat @ P_mat.conj().T) / P_mat.shape[1]
            ev = np.linalg.eigvalsh(0.5 * (R_loc + R_loc.conj().T))
            if ev[-1] / (max(float(ev[-2]), 0.0) + eps) >= th_dpd:
                mask[k, l] = True
    return mask

def cdr_blind_weight_safe(X1, X2, freqs_hz, d_mic, alpha=0.68, c=343.0, cdr_max=100.0):
    F, T = X1.shape
    gn = np.sinc(2.0 * freqs_hz * d_mic / c)
    G12 = np.zeros(F, dtype=np.complex128)
    G11 = np.zeros(F, dtype=np.float64)
    G22 = np.zeros(F, dtype=np.float64)
    w_cdr = np.zeros((F, T), dtype=np.float64)
    for l in range(T):
        G12 = alpha * G12 + (1.0 - alpha) * (X1[:, l] * np.conj(X2[:, l]))
        G11 = alpha * G11 + (1.0 - alpha) * (np.abs(X1[:, l]) ** 2)
        G22 = alpha * G22 + (1.0 - alpha) * (np.abs(X2[:, l]) ** 2)
        Gx = G12 / np.sqrt(np.maximum(G11 * G22, 1e-18))
        mag = np.abs(Gx)
        Gx = Gx * np.where(mag > 0.9999, 0.9999 / np.maximum(mag, 1e-12), 1.0)
        re_g, abs2_g = np.real(Gx), np.abs(Gx) ** 2
        b = abs2_g - gn * re_g
        disc = np.maximum(b ** 2 - (np.abs(Gx - gn) ** 2) * (abs2_g - 1.0), 0.0)
        cdr = (b + np.sqrt(disc)) / np.maximum(1.0 - abs2_g, 1e-8)
        cdr = np.where(np.abs(gn) > 0.98, 0.0, np.clip(cdr, 0.0, cdr_max))
        w_cdr[:, l] = cdr / (1.0 + cdr)
    return w_cdr
```

<a name="sec-4-6-5"></a>

#### 4.6.5 声源个数估计（AIC、MDL 与 SORTE 特征间隙法）

MUSIC、ESPRIT 与 TOPS 都要求先知道独立源数 $K<M$。手工设特征值间隙阈值在低信噪比下极易摇摆，[Wax & Kailath（*IEEE TASSP*, 1985）](https://doi.org/10.1109/TASSP.1985.1164557) 在 $N\ge M$ 独立复高斯快拍与白噪声假设下给出免阈值的 **AIC / MDL** 信息准则。

**核心直觉——拿算术均值除以几何均值量“尾巴平不平”**：对候选源数 $k\in\{0,\dots,M-1\}$，把末尾 $M-k$ 个较小特征值归为白噪尾部，算出算术均值 $a_k$ 与几何均值 $g_k$：

$$a_k=\frac{1}{M-k}\sum_{i=k+1}^{M}\hat\lambda_i,\qquad
g_k=\left(\prod_{i=k+1}^{M}\hat\lambda_i\right)^{1/(M-k)}.\tag{4-28}$$

白噪声在所有噪声方向功率相等，理想尾巴齐平。由均值不等式 $a_k/g_k\ge 1$ 恒成立，当且仅当尾巴全等时取等号 $a_k/g_k=1$（$\ln(a_k/g_k)=0$）。心算对照：纯平尾巴 $[1,1]$ 得 $a/g=1$；若漏切一个信号变成 $[9,1]$，算术均值 $5$、几何均值 $3$，$a/g=5/3\approx 1.67$ 立刻报警。计入 $k$ 维复子空间与特征值的实自由参数 $\nu_k=k(2M-k)+1$（去掉常数 $+1$），便导出复高斯 AIC 与 MDL 评分：

$$\begin{aligned}
F_k&=N(M-k)\ln\!\left(\frac{a_k}{g_k}\right),\\
\mathrm{AIC}(k)&=2F_k+2k(2M-k),\qquad
\mathrm{MDL}(k)=F_k+\frac{k(2M-k)}{2}\ln N,\\
\hat K&=\underset{0\le k<M}{\arg\min}\;\mathrm{Score}(k).
\end{aligned}\tag{4-29}$$

把 MDL 乘 2 换到与 AIC 相同的两倍负对数似然标尺（$2F_k+k(2M-k)\ln N$）即可看清分工：$N\ge 8$ 时 $\ln N>2$，**MDL 惩罚更重且大样本严格相合**（选对真源数概率趋于 $100\%$）；**AIC 惩罚较轻**，弱源小样本下不易漏检，但大样本下仍有固定过估概率。

**SORTE（二阶特征值间隙方差比，He 等, 2010）——免快拍数 $N$ 与白噪先验的补充法**：在重叠 STFT 或未知等效独立快拍数 $N$ 时，AIC/MDL 对 $N$ 较敏感。**SORTE** 直接对降序特征值做一阶差分 $\nabla\lambda_i=\lambda_i-\lambda_{i+1}$（$i=1,\dots,M-1$），定义尾段 $p\in\{1,\dots,M-2\}$ 差分的方差 $\sigma_p^2=\frac{1}{M-p}\sum_{i=p}^{M-1}(\nabla\lambda_i-\bar\nabla_p)^2$，通过相邻两段方差之比寻找信号与噪声台阶的分界：

$$\mathrm{SORTE}(k)=
\begin{cases}
\sigma_{k+1}^2/\sigma_k^2,&\sigma_k^2>0,\\
+\infty,&\sigma_k^2=0,
\end{cases}\qquad
\hat K_{\mathrm{SORTE}}=\underset{1\le k\le M-3}{\arg\min}\;\mathrm{SORTE}(k).$$

当 $k$ 恰跨过真实信号与平坦噪声底的分界时，包含巨大信号间隙的 $\sigma_k^2$ 远大于纯噪声微小波动的 $\sigma_{k+1}^2$，使比值骤降到全局谷底；注意 SORTE 至少需要 $M\ge 4$ 且无法区分 $K=0$（纯噪声须先靠 VAD 或球形检验拦截）。

**算例 4-5（MDL 与 AIC 决策分歧速算）**：设 $M=4, N=100$。对样本特征值 $[9,4,1.1,0.9]$，MDL 四行总分依次为 $171.4,\,86.4,\,\mathbf{28.6},\,34.5$，在 $k=2$ 处清晰触底。若把噪声底微拉开为 $[9,4,1.2,0.8]$，拟合下降 $F_2\approx 4.08$：此时 MDL（惩罚增 $6.91$）稳守 $\hat K_{\mathrm{MDL}}=2$（$31.71<34.54$），而 AIC（两倍拟合降 $8.16>$ 惩罚增 $6$）会过估为 $\hat K_{\mathrm{AIC}}=3$（$30.0<32.16$）。注意两者标尺差 2 倍，不可跨准则直接比数字大小；有色噪声、相干降秩与重叠帧相关性对 MDL 的影响见 [E04-05](#e04-05) 与 [E04-06](#e04-06)。

![图142 强混响直达检验（DPD）与 AIC/MDL 源数拐点](../figures/fig142_dpd_reverb_aic_mdl.png)

> **怎么读图 142**：(a) 强混响时频格的 DPD 直达主导测试——绿框标出局部奇异值比 $\sigma_1/\sigma_2\ge 4.5$ 的直达起振格（保留用于 DOA），浅色格为多反射混响尾音（剔除）；(b) 上图为 8 麦样本协方差降序特征值谱，红虚线切开 2 个高信号柱与 6 个平坦噪声底；下图同标尺对比 `AIC(k)/2`（橙虚线）与 `MDL(k)`（蓝实线），二者在真实源数 $\hat K=2$ 处精准触底形成拐点。

![图228：SRP-PHAT 四路加速与宽带子空间 MUSIC/ESPRIT 聚焦流程](../figures/fig228_srp_accel_and_subspace_flow.png)

> **怎么读图 228**：上路串联 §4.3 的 SRP-PHAT 空间投票及 SRC、H-SRP、SVD-PHAT 与 SMP-PHAT 四条加速路径，免源数先验且抗混响稳健。下路串联 §4.6 的 DPD/盲 CDR 直达筛选、FBSS 去相干与源数估计，以及 root-MUSIC、TLS-ESPRIT 与 RSS/TOPS 宽带聚焦，用于突破瑞利限分离近邻多源。

<a name="sec-4-7"></a>

### 4.7 稀疏重构、无网格定位与现代神经 DOA / 3D SELD / SAID

当可用快拍数极少（甚至单快拍）或存在强烈相干多径时，统计协方差估计会急剧退化，此时可引入**空间稀疏与无网格连续压缩感知**；当房间强混响、多源同类重叠、3D 盲测距与语义事件识别交织在一起，超出了解析传播模型的刻画能力时，现代系统则转向**物理特征对齐与深度神经定位（SSL / 3D SELD / SAID）**。下表先串起全章三代演进脉络：

| 演进代际 | 代表算法与模型 | 解决的核心痛点 | 关键数学或架构改动 | 核心依赖前提 |
|---|---|---|---|---|
| **第一代：经典解析（§4.2～§4.6）** | GCC/SRP-PHAT、SX/Chan–Ho、Capon、MUSIC、ESPRIT | 在解析传播模型下快速定位单源或多源方向 | 相位白化、多对投票、双曲线闭式、自适应零陷或子空间正交分解 | 几何与声速标定准；子空间类需充足快拍、源数 $K$ 与白噪 |
| **第二代：稀疏与无网格（§4.7 前）** | LASSO、$\ell_1$-SVD、OMP、SBL、FRIDA、ANM | 极少快拍（含单快拍）、强相干源与消除网格量化劈裂 | $\ell_{2,1}$ 凸松弛、EM 超参数自动剪枝、零化滤波或托普利茨 SDP | 空间稀疏先验；离散字典怕离网格失配，ANM 受 SDP 算力限制 |
| **第三代：现代神经 DOA / 3D SELD / SAID（§4.7 后）** | SELDnet、EINV2、SALSA-Lite、Multi-ACCDOA+ADPIT、CST-former、IPDnet2、Cross3D、Neural-SRP、SELD-Mamba、SAID | 强混响非平稳场景下的多类重叠检测、3D 盲测距、任意阵列迁移与语义声学成像 | 物理对齐空谱特征（FOA IV / NIPD / DP-IPD）+ 深度时空/状态空间骨干 + 统一多轨或辐射图头 | 训练分布覆盖目标混响与阵型（非物理直达输出头换阵需重训或微调） |

#### 稀疏重构与无网格连续压缩感知（$\ell_1$-SVD / SBL / FRIDA / ANM） [★★ 进阶选读]

在细密角度字典 $\mathbf A_{\mathcal G}=[\vec a(\theta_1),\dots,\vec a(\theta_{N_g})]\in\mathbb C^{M\times N_g}$（$N_g\gg M$，各列单位范数归一化）上，多快拍观测写作 $\mathbf Y=\mathbf A_{\mathcal G}\mathbf S+\mathbf N\in\mathbb C^{M\times T}$。真实声源仅占少数列，故 $\mathbf S$ 具有**行联合稀疏性**。四条代表路线逐步从固定网格走向连续无网格：

1. **$\ell_1$-SVD（多快拍奇异值压缩凸松弛，[Malioutov 等, 2005](https://doi.org/10.1109/TSP.2005.850882)）**：直接对 $T$ 帧矩阵做 $\ell_{2,1}$ 优化计算量过大。先对观测阵作 SVD $\mathbf Y=\mathbf U\boldsymbol\Sigma\mathbf V^H$，用前 $K$ 列降维阵 $\mathbf D_K=[\mathbf I_K,\mathbf 0]^\top\in\mathbb R^{T\times K}$ 压为仅含 $K$ 列的信号子空间代表矩阵 $\mathbf Y_{\mathrm{SV}}=\mathbf Y\mathbf V\mathbf D_K\in\mathbb C^{M\times K}$，再求解二阶锥规划（SOCP）：

$$\min_{\mathbf S_{\mathrm{SV}}\in\mathbb C^{N_g\times K}}\;\frac{1}{2}\left\|\mathbf Y_{\mathrm{SV}}-\mathbf A_{\mathcal G}\mathbf S_{\mathrm{SV}}\right\|_F^2+\lambda\sum_{g=1}^{N_g}\left\|\mathbf S_{\mathrm{SV}}[g,:]\right\|_2.\tag{4-30}$$

正则系数可按噪声标准差 $\sigma$ 与上分位点设为 $\lambda\approx\sigma\sqrt{2K\ln N_g}$；相比贪心正交匹配追踪（OMP，快但错选原子难回溯），凸优化能全局联合恢复相干源，但对 $\lambda$ 的选取依然敏感。

2. **稀疏贝叶斯学习（SBL，[Gerstoft 等, 2016](https://doi.org/10.1109/LSP.2016.2598550) — 含噪声方差 $\sigma^2$ 同步更新）**：为每个网格方向赋予独立零均值复高斯先验 $s_{g,\ell}\sim\mathcal{CN}(0,\gamma_g)$，令 $\boldsymbol\Gamma=\operatorname{diag}(\vec\gamma)$，边缘观测协方差为 $\boldsymbol\Sigma_y=\sigma^2\mathbf I_M+\mathbf A_{\mathcal G}\boldsymbol\Gamma\mathbf A_{\mathcal G}^H\in\mathbb C^{M\times M}$。最大化边缘对数似然（等价于 Type-II 最大似然 / EM 迭代）导出自动相关性确定（ARD）不动点交替更新，其中每轮只需对 $M\times M$ 矩阵求逆，且天然免疫相干多径与免调全局 $\lambda$：

$$\begin{aligned}
\gamma_g^{\mathrm{new}}&=\gamma_g\cdot\frac{\vec a_g^H\boldsymbol\Sigma_y^{-1}\hat{\mathbf R}_{xx}\boldsymbol\Sigma_y^{-1}\vec a_g}{\vec a_g^H\boldsymbol\Sigma_y^{-1}\vec a_g},\\
\sigma^{2,\mathrm{new}}&=\frac{\operatorname{tr}\!\left(\left(\mathbf I_M-\mathbf A_{\mathcal M}\mathbf A_{\mathcal M}^{+}\right)\hat{\mathbf R}_{xx}\right)}{M-K}.
\end{aligned}\tag{4-31}$$

式(4-31)第二行是 SBL 稳定收敛的核心：每轮从当前 $\gamma_g$ 中提取前 $K$ 个峰值支撑 $\mathbf A_{\mathcal M}\in\mathbb C^{M\times K}$，通过正交补投影同步更新噪声方差 $\sigma^2$（若 $K$ 未知，可用有效自由度 $M-\sum_g(1-\Sigma_{S,gg}/\gamma_g)$ 替代分母），避免简化版固定 $\sigma^2$ 造成的严重过拟合或虚警杂峰。

```text
SBL（含噪声方差同步更新）与 FRIDA（任意阵无网格）流程对照
[SBL 交替迭代]
  初值 γ=1, σ^2=0.1*tr(R)/M --> Σ_y = σ^2 I + A diag(γ) A^H (M×M 求逆)
    --> 向量化不动点更新 γ_g --> 提活跃支撑 A_M 同步更新 σ^2 --> 收敛寻峰
[FRIDA 任意阵无网格]
  vec(R_hat) --(线性映射 G)--> 均匀角域傅里叶系数 b
    --> 交替投影更新零化滤波 c（使 T(b)c=0）--> 多项式求根得连续 DOA
```

```python
# SBL 稀疏贝叶斯定位可执行伪代码（向量化更新 γ + 同步更新噪声方差 σ^2）
def sbl_doa_with_noise_update(R_hat, A_dict, K, max_iter=100, tol=1e-4):
    M, N_g = A_dict.shape
    R_h = 0.5 * (R_hat + R_hat.conj().T)
    tr_avg = float(np.real(np.trace(R_h))) / M
    gamma = np.ones(N_g, dtype=np.float64)
    sigma2 = max(0.1 * tr_avg, 1e-6)
    I_M = np.eye(M, dtype=np.complex128)

    for _ in range(max_iter):
        Sigma_y = sigma2 * I_M + (A_dict * gamma[None, :]) @ A_dict.conj().T
        Sigma_y = 0.5 * (Sigma_y + Sigma_y.conj().T)
        Sigma_inv = np.linalg.inv(Sigma_y + 1e-10 * I_M)
        W = Sigma_inv @ A_dict
        num = np.real(np.sum(np.conj(W) * (R_h @ W), axis=0))
        den = np.maximum(np.real(np.sum(np.conj(A_dict) * W, axis=0)), 1e-12)
        gamma_new = np.maximum(gamma * (num / den), 1e-12)

        # 选取当前前 K 个局部峰构成活跃支撑 A_M，闭式更新噪声方差 σ^2
        peaks = [i for i in range(1, N_g - 1) if gamma_new[i] > gamma_new[i - 1] and gamma_new[i] >= gamma_new[i + 1]]
        peak_idx = sorted(peaks, key=lambda i: gamma_new[i], reverse=True)[:K] or list(np.argsort(gamma_new)[-K:])
        A_M = A_dict[:, peak_idx]
        P_orth = I_M - A_M @ np.linalg.pinv(A_M)
        sig_est = float(np.real(np.trace(P_orth @ R_h))) / max(M - len(peak_idx), 1)
        sigma2 = float(np.clip(sig_est, 1e-8 * tr_avg, tr_avg))
        if np.linalg.norm(gamma_new - gamma) / (np.linalg.norm(gamma) + 1e-12) < tol:
            gamma = gamma_new
            break
        gamma = gamma_new
    return gamma, sigma2
```

3. **离网格基底失配（Off-Grid Basis Mismatch）玩具例**：所有离散字典法都面临网格定量误差。对 $M=8$ 元半波 ULA 与 $5^\circ$ 粗糙字典（复算见 [E04-24](#e04-24)），真源落在格点 $10.0^\circ$ 时复 LASSO 精准收束为唯一非零原子；一旦移至格点中点 $12.5^\circ$，能量立刻劈裂为 $10^\circ$（$49.1\%$）与 $15^\circ$（$50.9\%$），同时向周边渗出虚假旁瓣、相对拟合残差跃升 $1.75$ 倍。在少快拍 $T=5$ 帧、相干双源 $-5^\circ$ 与 $+3^\circ$ 场景下，MUSIC 与 Capon 粘连成单峰，SBL 约 30 步迭代（耗时毫秒级）即可劈开双源，但网格步长仍是分辨率地板。

4. **无网格连续压缩感知：FRIDA 与原子范数最小化（ANM）**：
   - **FRIDA**（[Pan 等, 2017](https://doi.org/10.1109/ICASSP.2017.7952744)）适用于任意平面阵列：先通过线性算子 $\mathbf G$ 把向量化协方差 $\operatorname{vec}(\hat{\mathbf R}_{xx})$ 映射到均匀角域傅里叶级数系数 $\vec b$，再利用 $K$ 个点源频谱满足 $K$ 阶零化滤波器 $\mathbf T(\vec b)\vec c=\vec 0$ 的性质，交替投影更新 $\vec b$ 与 $\vec c$ 后求零化多项式根，在连续角域直接读出 DOA（极低 SNR $<0\ \mathrm{dB}$ 时交替投影易陷局部极小）。
   - **原子范数最小化（ANM，[Tang 等, 2013](https://doi.org/10.1109/TIT.2013.2277451)）**针对 ULA 在连续单位圆上定义原子范数 $\|\vec x\|_{\mathcal A}=\inf\{\sum_k|c_k|:\vec x=\sum_k c_k\vec a(\theta_k)\}$。由 **Carathéodory–Vandermonde 定理**（任意半正定托普利茨阵必可唯一分解为不超过 $M-1$ 个连续频率的范德蒙德正权重之和），无限维连续优化严格等价于有限维托普利茨半定规划（SDP）：

$$\min_{\vec u\in\mathbb C^M,\,t\in\mathbb R,\,\vec x\in\mathbb C^M}\;\frac{1}{2M}\operatorname{tr}\!\big(\mathcal T(\vec u)\big)+\frac{1}{2}t+\frac{1}{2\mu}\|\vec y-\vec x\|_2^2
\qquad\text{s.t.}\qquad
\begin{bmatrix}\mathcal T(\vec u) & \vec x \\ \vec x^H & t\end{bmatrix}\succeq\mathbf 0.\tag{4-32}$$

正则系数理论取 $\mu\approx\sigma\sqrt{M\ln M}$。求得最优托普利茨阵 $\mathcal T(\vec u^*)$ 后，对其执行 root-MUSIC 或 Vandermonde 分解即可单快拍无网格恢复连续角度与幅度；代价是标准内点法 SDP 复杂度为 $O(M^{3.5})$，实时场景需改用 ADMM 求解。SBL 完整 EM 推导与 ANM 分离度定理证明收归[进阶深度手册：稀疏与无网格恢复](../deep-dives/doa-bf-advanced.md#sec-3-1)。

![图143 稀疏网格泄漏 vs 无网格定位与神经 SELD（ACCDOA）](../figures/fig143_sparse_gridless_seld_accdoa.png)

> **怎么读图 143**：左半对照离散字典离网格声源的能量劈裂、旁瓣泄漏与无网格连续恢复的精准落点；右半展示神经 SELD 的 ACCDOA 统一矢量表示——方向指明 3D DOA、模长越过门限即判声事件活跃。

#### 现代神经 DOA、3D SELD 与语义声学成像 SAID（2019–2026）

当真实场景同时包含强混响、非平稳环境噪、多个同类声源重叠、3D 盲测距以及声学事件类别识别时，传统手工规则面临组合爆炸。2019 年至 2026 年底，基于深度学习的声源定位（SSL）与声事件定位检测（SELD）完成了四代范式跃迁：从早期分头网络（SELDnet），走向物理特征对齐（SALSA-Lite / DP-IPD）与统一多轨输出（Multi-ACCDOA + ADPIT），再到通道-频谱-时间三轴解耦（CST-former）、任意阵列高效在线定位（IPDnet2）、线性复杂度状态空间 3D 测距（SELD-Mamba）与 2026 年的**语义声学成像（SAID）**。下面按“声学特征与目标编码 → 代表旗舰架构张量流、训练配方与流式缓存 → 实测榜单”逐层拆透。

##### 声学特征与目标编码演进：复数 STFT / FOA IV / SALSA-Lite 与 Multi-ACCDOA + ADPIT

决定神经定位上限的第一道关口不是骨干有多深，而是**输入特征是否保持时频与空间坐标严格对齐**，以及**输出表示能否优雅拆解同类多源重叠**。

1. **四大主流输入特征对比**：
   - **原始复数 STFT 实虚部** `[B, 2M, F, T]`：零信息损失，保留完整幅相，适合全带-窄带交替网络（FN-SSL / IPDnet / SpatialNet），但对 2D CNN 而言相位随频率线性卷绕、跨频不易直接池化。
   - **Log-Mel + GCC-PHAT 拼接**（MIC 阵经典基线，`[B, M + M(M-1)/2, T, F_mel]`）：痛点在于 Log-Mel 纵轴是梅尔频率、GCC-PHAT 纵轴是时间滞后 $\tau$，两者纵坐标物理量完全错位，2D CNN 的 $3\times 3$ 卷积核无法在同像素位置融合声谱语义与空间方位。
   - **FOA 声强矢量（Active Intensity Vector，IV）**：4 通道一阶 Ambisonics（$W,X,Y,Z$，采用 ACN/SN3D 约定）可直接算出各时频格的有功声强方向 $\vec I[k,\ell]=\operatorname{Re}\{W^*[k,\ell]\cdot[X[k,\ell],Y[k,\ell],Z[k,\ell]]^\top\}$ 并归一化，与 4 通道 Log-Mel 拼接为 7 通道张量 `[B, 7, T, F_mel]`，坐标严格对齐。章首 G04-DOA 样本 3 正是利用该物理量盲估出 STARSS23 的 `az=-159.37°, el=78.33°`。
   - **SALSA 与 SALSA-Lite**：由 Nguyen 等提出（TASLP 2022 `arXiv:2110.00275`；ICASSP `arXiv:2111.08192`），为普通开放式麦克风阵（MIC）彻底解决 Log-Mel 与 GCC-PHAT 的纵轴错位。SALSA 在每个 $(t,f)$ 邻域求局部协方差主特征向量再对通道 1 归一；**SALSA-Lite** 省去特征分解、提速约 **30 倍**，直接计算**频率归一化通道间相位差（NIPD）**并与 $M$ 通道对数线性幅度谱拼成 `[B, 2M-1, T, F]`（4 麦时为 `[B, 7, T, F]`）：

$$\boldsymbol\Lambda[k,\ell]=-\frac{c}{2\pi f_k}\arg\!\Bigl(X_1^*[k,\ell]\cdot\vec X_{2:M}[k,\ell]\Bigr)\in\mathbb R^{M-1},\qquad
\boldsymbol\Lambda[k,\ell]\leftarrow\vec 0\quad\bigl(f_k>f_{\mathrm{alias}}=\tfrac{c}{2d_{\max}}\bigr).\tag{4-33}$$

式(4-33)的物理巧思极深：因为 $\arg(X_1^* X_m)\approx -2\pi f_k \Delta d_{m1}/c$，除以 $2\pi f_k$ 再乘 $-c$ 后，频率 $f_k$ 被彻底消掉。同一方向声源在所有无混叠谐波频点上呈现出完全相同的常数物理路程差 $\Delta d_{m1}$，2D CNN 只需沿频率轴扫一眼就能把属于同一声源的谐波聚在一起；同时对高于空间混叠截止频率 $f_{\mathrm{alias}}=c/(2d_{\max})$ 的频点显式置零，防止相位卷绕污染特征。SALSA-Lite 逐帧独立计算、零跨帧特征分解延迟，在普通 CPU 上毫秒级完成提取，但大孔径阵列可用无混叠频带会变窄，强混响低 SNR 下单格互谱也不如 SALSA 局部协方差平滑稳健。

```python
# SALSA-Lite 特征提取可执行伪代码（24 kHz 典型配置：n_fft=512, hop=300, F=192）
def extract_salsa_lite(X_stft, freqs_hz, d_max, c=343.0, eps=1e-8):
    """
    X_stft: complex64 (M, T, F_full), freqs_hz: (F_full,)
    返回: feat float32 (2*M - 1, T, F_keep) —— 对数幅度谱 + 混叠截断 NIPD
    """
    f_alias = c / (2.0 * d_max)
    # 剔除直流 0 Hz 与过高无语音段（典型保留 50 Hz ~ 9 kHz 对应 192~200 频点）
    keep = (freqs_hz >= 50.0) & (freqs_hz <= 9000.0)
    X = X_stft[:, :, keep]                              # (M, T, F)
    f_k = freqs_hz[keep]                                # (F,)
    log_mag = np.log(np.abs(X) + eps)                   # (M, T, F)
    # 以通道 1 为参考算互谱相位并除以 2πf_k 乘 (-c) 消去频率依赖
    cross = np.conj(X[0:1]) * X[1:]                     # (M-1, T, F)
    nipd = (-c / (2.0 * np.pi * f_k[None, None, :])) * np.angle(cross)
    # 空间混叠硬掩码：高于 f_alias 的相位发生 2π 卷绕，必须显式置零防污染
    nipd = np.where(f_k[None, None, :] > f_alias, 0.0, nipd)
    return np.concatenate([log_mag, nipd], axis=0)      # (2M-1, T, F)
```

2. **输出范式三代演进：SELDnet → ACCDOA → Multi-ACCDOA + ADPIT**：
   - **早期分头基线 SELDnet**（Adavanne 等, *IEEE JSTSP* 2019 `arXiv:1807.00129`）：3 层 2D CNN（仅沿频率轴 MaxPool 保留时间帧率 $T$）接 2 层双向 GRU（隐维 128），后端分裂为 SED 分类头 `[B, T, C]`（BCE 损失）与 DOA 笛卡尔坐标头 `[B, T, 3C]`（仅活跃帧掩码 MSE 损失），$\mathcal L=\mathcal L_{\mathrm{BCE}}+\beta\mathcal L_{\mathrm{MSE}}$。其三大硬伤在于：SED 追求空间平移不变、DOA 追求空间敏感，硬共享特征梯度互相掣肘；权重 $\beta$（常需 $50$～$1000$）极难调参；每类仅配 1 个 3D 向量，遇到同类双源重叠（如两名男声同讲）会坍缩到两方向中点的假位置。
   - **单轨统一表示 ACCDOA**（Shimada 等, Sony, ICASSP 2021 `arXiv:2010.15306`）：把事件活跃度 $a_c\in\{0,1\}$ 与单位方向向量 $\vec R_c\in\mathbb S^2$ 合成为单一三维矢量 $\vec P_c=a_c\vec R_c\in\mathbb R^3$。单一 MSE 损失同时训练检测与定位，彻底取消 $\beta$ 调参；推理时模长 $\|\hat{\vec P}_c\|_2>\tau_{\mathrm{act}}$（典型 $0.5$）即判活跃、归一化向量即方向（注意模长既不是物理距离，未经校准也不是严格概率）。
   - **多轨解耦 Multi-ACCDOA + ADPIT**（Shimada 等, Sony, ICASSP 2022 `arXiv:2110.07124`）：为每个类别分配 $N=3$ 条独立输出轨 `[B, T, N, C, 3]`（DCASE 2024 3D 距离版扩展为 `[B, T, N, C, 4]` 增加距离 $d$），彻底解决同类多源重叠。若某帧某类只有 1 个真源、其余 2 轨为空，普通排列不变训练（PIT）易让网络把能量散到空轨触发虚警。**ADPIT（辅助复制排列不变训练）**把活跃真值**复制填满空闲辅助轨**，使所有合法排列 $\pi\in\mathcal P$ 均无空白歧义（$N=3$ 时 1 源对应 3 种、2 源 6 种、3 源 6 种全排列并行算张量 MSE 取最小）：

$$\mathcal L_{\mathrm{ADPIT}}=\frac{1}{TCN}\sum_{\ell=1}^{T}\sum_{c=1}^{C}\min_{\pi\in\mathcal P}\sum_{n=1}^{N}\left\|\hat{\vec y}_{c,n}[\ell]-\vec y_{c,\pi(n)}[\ell]\right\|_2^2.\tag{4-34}$$

推理阶段执行两步极轻量的**轨统一后处理（Track Unification）**（自身零额外延迟、零状态缓存）：先滤出所有 $\|\hat{\vec y}_{c,n}[\ell]\|_2>\tau_{\mathrm{act}}$（官方基线 $0.5$）的活跃轨，再把同类活跃多轨中夹角小于 $15^\circ$ 的重复预测求平均合并。

![图266：SALSA-Lite 特征与 SELDnet 到 Multi-ACCDOA/ADPIT 演进架构](../figures/fig266_seldnet_multi_accdoa_salsa_arch.png)

> **怎么读图 266**：(a) SALSA-Lite 用混叠截断 NIPD 与对数幅度谱实现逐像素时频对齐，省去逐格特征分解；(b) 后端从 SELDnet 分头回归演进为 Multi-ACCDOA 三轨矢量与 ADPIT 辅助复制训练，消除 $\beta$ 调参与同类重叠坍缩。本图基于 Adavanne 等（2019）、Nguyen 等（2022）与 Shimada 等（2022）独立重绘。

```text
Multi-ACCDOA + ADPIT 训练匹配与推理后处理流程
骨干特征 [B, T, D] (10 Hz) --> Linear 投影头 --> ŷ: [B, T, N=3, C, 3]
  ├── [训练期 ADPIT] 1 活跃源 R1 辅助复制填满空轨（3/6/6 种排列）
  │     并行算各排列 MSE 取 min_π 反传（消除空轨能量泄漏与虚警）
  └── [推理期 Track Unification]
        1) 模长门限: ||ŷ_{c,n}||_2 > 0.5 判活跃
        2) 同类去重: 若同类两活跃轨夹角 < 15° 则求均值合并为单一源
```

```python
# Multi-ACCDOA + ADPIT 损失（N=3 轨）与推理期轨统一后处理伪代码
def adpit_loss_3tracks(y_hat, y_targets_3):
    """
    y_hat:       (B, T, 3, C, 3) 预测 3 轨 ACCDOA 矢量
    y_targets_3: (B, T, 3, C, 3) 已按规则辅助复制的真值目标：
      - 0 活跃源: (0, 0, 0)
      - 1 活跃源 R1: 构造 3 组辅助复制 (R1, R1, R1) 对应不同主槽
      - 2 活跃源 R1, R2: 构造 6 组排列复制 (R1, R2, R1/R2)
      - 3 活跃源 R1, R2, R3: 枚举全部 3!=6 种排列
    """
    perms = [(0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)]
    losses = []
    for p in perms:
        y_perm = y_targets_3[:, :, list(p), :, :]
        # 沿轨维(2)与坐标维(4)求平方误差，保留 (B, T, C) 逐帧逐类选最小排列
        mse_p = np.mean((y_hat - y_perm) ** 2, axis=(2, 4))
        losses.append(mse_p)
    best_per_tc = np.min(np.stack(losses, axis=0), axis=0)  # (B, T, C)
    return float(np.mean(best_per_tc))

def multi_accdoa_unify(y_hat_frame, tau_act=0.5, merge_deg=15.0):
    """单帧推理后处理: y_hat_frame (N=3, C, 3) -> 活跃事件列表 [(c, unit_vec)]"""
    N, C, _ = y_hat_frame.shape
    cos_thr = np.cos(np.deg2rad(merge_deg))
    detections = []
    for c in range(C):
        vecs = []
        for n in range(N):
            v = y_hat_frame[n, c]
            norm_v = float(np.linalg.norm(v))
            if norm_v > tau_act:
                vecs.append(v / norm_v)
        # 若同类多轨夹角小于 merge_deg，合并为平均单位方向向量
        merged = []
        for v in vecs:
            hit = False
            for idx, m in enumerate(merged):
                if float(np.dot(v, m)) > cos_thr:
                    avg = m + v
                    merged[idx] = avg / max(float(np.linalg.norm(avg)), 1e-8)
                    hit = True
                    break
            if not hit:
                merged.append(v)
        for m in merged:
            detections.append((c, m))
    return detections
```

**空间数据增强基石——ACS（Audio Channel Swapping）8 组物理等效旋转**：真实 3D SELD 标注采集成本极高（STARSS23 仅数小时真录），直接训练深层 Transformer 极易过拟合房间朝向。**ACS**（Wang 等, ICASSP 2021 `arXiv:2101.02919`）利用 4 通道 FOA 球谐对称性或正四面体 MIC 阵的几何对称群，对输入音频通道做符号翻转与置换（无需重算 RIR），并同步对真值笛卡尔标签 $(x,y,z)$ 施加精确对应的 8 组旋转/镜像变换（$0^\circ,\pm 90^\circ,180^\circ$ 方位旋转 $\times$ 上下镜像，FOA 只需翻转 $X,Y,Z$ 符号或互换 $X\leftrightarrow Y$），把空间训练样本物理无损扩增 **8 倍**，几乎成为 EINV2、SALSA、CST-former 与 SELD-Mamba 的共同标配。

![图229：SELD Multi-ACCDOA + ADPIT 训练与流式推理完整流程](../figures/fig229_seld_multi_accdoa_train_infer_flow.png)

> **怎么读图 229**：训练期在入口叠加 ACS 8 组物理等效旋转，经 SALSA-Lite 前端、时空骨干与 Multi-ACCDOA 三轨头输出后，以 ADPIT 最小排列 MSE 反传。推理期关闭增强并执行模长门限与 $15^\circ$ 轨统一合并，自身零额外状态缓存即可输出 3D 方位、距离与事件类别。

##### EINV2：事件无关双分支软参数共享（Cross-Stitch）与帧级 PIT

**EINV2**（Cao 等, Univ. of Surrey, ICASSP 2021 `arXiv:2010.13092`）直击 SELDnet“硬共享梯度打架”与“同类重叠盲区”两大痛点：架构拆为纯频谱语义支路（SED 输入多通道 Log-Mel `[B, 4, T, F]`）与空谱联合支路（DOA 输入 Log-Mel + FOA IV 7ch 或 MIC GCC-PHAT 10ch），在每级并行 2D CNN 块之间插入可学习 $2\times 2$ **Cross-Stitch 跨缝矩阵**，让网络自主决定浅层与深层各共享多少特征；后端通过多头自注意力（MHSA）或 Conformer 解码出与类别无关的 $N$ 条轨迹（SED `[B, T, N, C]` 与 DOA `[B, T, N, 3]`），以**帧级 PIT** 联合训练。

```text
EINV2 双分支软参数共享（Cross-Stitch）张量流
SED 支路: Log-Mel [B, 4, T, F] -------+--> [并行双流 2D CNN 编码器]
DOA 支路: Log-Mel+IV/GCC [B,C_in,T,F]-+    每级插入 2×2 Cross-Stitch:
                                           F̃_SED = α11·F_SED + α12·F_DOA
                                           F̃_DOA = α21·F_SED + α22·F_DOA
  --> 时间下采样对齐 10 Hz 标签帧率 --> [MHSA / Conformer 轨解码器]
  ├── SED 轨头: [B, T, N, C]  (BCE)  \__ 帧级枚举 N! 排列取 min 反传
  └── DOA 轨头: [B, T, N, 3]  (MSE)  /   (典型 N=2 或 3 轨)
```

- **训练与算力边界**：采样率 `24 kHz`，切片长 `4 s` 或 `5 s`，搭配 ACS 8 组空间通道旋转与 SpecAugment，采用 Adam/AdamW 优化。帧级 PIT 损失在每帧枚举 $N!$ 种轨迹排列取最小联合代价：

$$\mathcal L_{\mathrm{EINV2}}[\ell]=\min_{\pi\in\mathcal P_N}\sum_{n=1}^{N}\Bigl[\mathcal L_{\mathrm{BCE}}\bigl(\hat{\vec y}^{\mathrm{SED}}_{\ell,n},\vec y^{\mathrm{SED}}_{\ell,\pi(n)}\bigr)+\beta\,\mathcal L_{\mathrm{MSE}}\bigl(\hat{\vec y}^{\mathrm{DOA}}_{\ell,n},\vec y^{\mathrm{DOA}}_{\ell,\pi(n)}\bigr)\Bigr].$$

其主要局限在于帧级 PIT 缺乏跨帧身份连续性约束（轨迹易在帧间跳变），仍需人工调节双分支权重 $\beta$；且在 2024 年扩展为三分支 Conformer-EINV2（含距离头，`arXiv:2408.05057` Table 1）时，参数飙升至 **`127.93M`**、算力高达 **`34.36 G MACs/s`**，难以直接端侧部署。

##### CST-former：通道-频谱-时间三轴解耦自注意力

传统 Conformer 把通道维与频率维直接展平拼接，丢掉了通道间的显式相位/声强拓扑。**CST-former**（Shul & Choi, KAIST, ICASSP 2024 `arXiv:2312.12821`，MIT 许可）提出在保留局部 $(t,f)$ 邻域的前提下，依次沿**通道轴（CA）**、**频谱轴（SA）**与**时间轴（TA）**解耦施加自注意力，在 STARSS22/STARSS23 上显著超越同级 ResNet-Conformer。

```text
CST-former 三轴解耦自注意力完整张量流（24 kHz, 5 s 切片, 10 Hz 标签）
输入: Log-Mel(64)+FOA IV (7ch) 或 SALSA-Lite -> [B, C_in, T=250, F=64]
  │   (STFT 窗 40 ms / 960 点, 帧移 20 ms / 480 点)
  v
[3× 2D CNN 前端] (每块 64 通道, 频时池化) --> [B, M_c=64, T'=50, F'=8]
  v
[2× CST 编码器块] (每块串联五步):
  1. LPU    (Depth-wise Conv 注入局部时频位置归纳偏置)
  2. CA+ULE (展开局部邻域 ULE 打包 (t,f) 为通道向量 -> 通道自注意力)
  3. SA     (沿频率轴 F'=8 的 8 头 MHSA, 聚合谐波与跨频空间一致性)
  4. TA     (沿时间轴 T'=50 的 8 头 MHSA, 建模事件起止与运动轨迹)
  5. IRFFN  (倒残差前馈, 扩展比 4, 内嵌 Depth-wise Conv)
  v
[Linear 投影头] --> Multi-ACCDOA 输出: [B, T'=50, N=3, C=13, 3]
```

下表列出 CST-former 逐层精确张量维度变换，便于对照开源实现（`yusunnny/CST-former`）核对轴序重排：

| 处理阶段 | 输入形状 | 关键算子与重排逻辑 | 输出形状 |
|---|---|---|---|
| 特征前端 | `[B, 4, 120000]`（5 s @ 24 kHz） | STFT（960/480）→ 64 维 Log-Mel + FOA IV | `[B, 7, 250, 64]` |
| 3× 2D CNN 编码器 | `[B, 7, 250, 64]` | Conv2d(`3×3`, 64ch) + BN + ReLU + 频/时 MaxPool（总降采 $5\times 8$） | `[B, 64, 50, 8]` |
| LPU + CA（含 ULE） | `[B, 64, 50, 8]` | 局部滑窗展开 $k_t\times k_f$，沿通道轴 $M_c=64$ 执行 MHSA | `[B, 64, 50, 8]` |
| SA（频谱注意力） | `[B·50, 8, 64]` | 沿频率轴 $F'=8$ 做 8 头 MHSA，打通跨频谐波关联 | `[B·50, 8, 64]` |
| TA（时间注意力） | `[B·8, 50, 64]` | 沿时间轴 $T'=50$ 做 8 头 MHSA + IRFFN（隐藏扩至 $4\times$） | `[B, 50, 512]` |
| Multi-ACCDOA 头 | `[B, 50, 512]` | 线性投影为 3 轨 × 13 类 × 3D 坐标 | `[B, 50, 3, 13, 3]` |

![图267：CST-former 通道-频谱-时间三轴解耦注意力架构](../figures/fig267_cst_former_triaxis_arch.png)

> **怎么读图 267**：(a) 展示 24 kHz 5 s 切片经 2D CNN 降至 10 Hz 再到 Multi-ACCDOA 3 轨的整网张量流；(b) 展开单个 CST 块内部的 LPU、CA+ULE、SA、TA 与 IRFFN 逐层重排路径。本图基于 Shul & Choi（2024）独立重绘。

- **训练配方与增强**：数据集为 STARSS22 / STARSS23 加合成空间场景预训练/混训；增强采用 ACS 8 组空间旋转、随机频移与 SpecAugment；损失为 Multi-ACCDOA + ADPIT MSE；优化器 Adam，三阶段学习率调度（线性 Warmup + 余弦衰减，峰值学习率 `1e-3`），Batch Size `32`，总计 `500 Epochs`。
- **流式因果改造与边界**：CA 与 SA 仅在单帧或局部邻域作用、天然低延迟；流式化的唯一瓶颈在 TA 的 `5 s` 整段全双向注意力（块延迟 `5000 ms`）。实时部署须将 LPU/IRFFN 改为时间因果深度卷积，并将 TA 替换为因果滑窗自注意力，维护定长 `K, V` 滑窗缓存：以滑窗 $W=20$ 帧（$2\ \mathrm{s}$）估算，单层 `K, V` 缓存 `[2, 8, 20, 64]` 在 FP32 下仅占约 `80 KiB`。此外，CST-former 强绑定固定通道数（4ch FOA 或 4ch MIC），无法零样本迁移至任意新阵列几何。

##### FN-SSL、IPDnet 与 IPDnet2：全带-窄带交错与物理 DP-IPD 跨阵列通用标杆

端到端黑盒直接回归角度有一个致命弱点：**换一副麦克风间距或阵型就全盘失效**。西湖大学团队（Wang, Yang & Li）提出的 **FN-SSL**（INTERSPEECH 2023 `arXiv:2305.19610`）→ **IPDnet**（*IEEE/ACM TASLP* 2024 `arXiv:2405.07021`）→ **IPDnet2**（2025-09 `arXiv:2509.21900`，仓库 `Audio-WestlakeU/FN-SSL`）走通了“**神经净化物理量 + 经典几何查表**”的跨阵列通用范式：网络不直接猜角度，而是从混响含噪多麦 STFT 中回归干净的**多轨直达路径通道间相位差（DP-IPD）**，后端再与任意当前物理阵列的理论导向相位做内积寻峰。

```text
FN-SSL / IPDnet / IPDnet2 跨阵列通用在线定位张量流（16 kHz, 32/16 ms）
任意 M 麦音频 -> STFT(512, 移256, F=257) -> 归一化实虚部 [B, 2M, F, T]
  ├── [FN-SSL / IPDnet]: 交替堆叠全带 BiLSTM (沿 F) + 因果 LSTM (沿 T)
  │     (每频点独立循环，算力高企约 54.4 GFLOPs/s)
  └── [IPDnet2 高效骨干 (2025)]:
        1. 频时池化 (FT-Pooling): 压缩 (F, T) -> 低分辨 (F', T')
        2. 8 层 oSpatialNet 块 (Cross-band 跨带 + Narrow-band 因果块)
           三档规模: Tiny (H=48) / Small (H=96) / Large (H=256)
        3. 逆频率恢复模块 -> 恢复全频分辨率 F
  v
输出多轨直达 DP-IPD: [B, K, 2*N_pairs, F, T] (cosΔφ, sinΔφ; 无源置 0)
  v
[物理几何内积匹配 (神经净化版 SRP)]: 与当前阵列导向内积寻峰 -> DOA
```

记第 $n$ 条轨在麦对 $p=(i,j)$、频点 $k$、帧 $\ell$ 预测出的直达复相位向量为 $\hat{\vec\zeta}_{n,p}[k,\ell]=[\hat c_{n,p},\hat s_{n,p}]^\top$，与候选方向 $\theta$ 的理论单位相位 $\vec\zeta_p^{\mathrm{theo}}[k,\theta]=[\cos(2\pi f_k\tau_p(\theta)),-\sin(2\pi f_k\tau_p(\theta))]^\top$ 做宽带内积，便得神经净化版空间匹配谱：

$$S_{\mathrm{DP\text{-}IPD}}^{(n)}(\theta,\ell)=\frac{1}{N_{\mathrm{pairs}}F}\sum_{p=1}^{N_{\mathrm{pairs}}}\sum_{k=1}^{F}\hat{\vec\zeta}_{n,p}^\top[k,\ell]\,\vec\zeta_p^{\mathrm{theo}}[k,\theta].\tag{4-35}$$

```python
# IPDnet / IPDnet2 后端通用几何内积解码与流式单帧匹配伪代码
def decode_dp_ipd_to_doa(dp_ipd_frame, mic_pos, pair_list, freqs_hz,
                         grid_dirs, c=343.0, act_thr=0.35):
    """
    dp_ipd_frame: float32 (K, N_pairs, 2, F) —— 单帧预测的多轨 (cosΔφ, sinΔφ)
    mic_pos: (M, 3); grid_dirs: (N_grid, 3) 单位候选方向向量
    返回: 每条活跃轨的最佳方向索引与匹配置信度
    """
    K, N_p, _, F = dp_ipd_frame.shape
    N_g = grid_dirs.shape[0]
    # 离线可预计算当前物理阵列的理论单位相位表: (N_grid, N_pairs, 2, F)
    theo = np.empty((N_g, N_p, 2, F), dtype=np.float32)
    for p_idx, (i, j) in enumerate(pair_list):
        b_ij = mic_pos[i] - mic_pos[j]                  # (3,)
        tau = -(grid_dirs @ b_ij) / c                   # (N_grid,) 正指数约定
        phi = 2.0 * np.pi * tau[:, None] * freqs_hz[None, :]
        theo[:, p_idx, 0, :] = np.cos(phi)
        theo[:, p_idx, 1, :] = -np.sin(phi)

    results = []
    for k in range(K):
        # 神经净化版 SRP: 跨麦对、跨实虚、跨频点求平均内积
        score = np.tensordot(theo, dp_ipd_frame[k], axes=([1, 2, 3], [0, 1, 2])) / (N_p * F)
        best_g = int(np.argmax(score))
        peak = float(score[best_g])
        if peak >= act_thr:                             # 非活跃轨预测全零，得分自然低于门限
            results.append((k, best_g, peak))
    return results
```

- **训练流水线与损失**：采用 LibriSpeech 干声 + `gpuRIR` 随机房间混响 + Noise92/扩散噪 + **随机麦克风间距与阵型**动态仿真训练；多轨 DP-IPD 回归采用 **MSE + 多源排列不变训练（PIT）**，活跃源回归单位圆上真实直达相位、非活跃轨回归零向量（天然兼具源数检测能力）。
- **原生因果流式缓存与 98% 算力削减**：窄带层采用单向因果 LSTM 或 oSpatialNet 因果卷积/状态空间核，STFT 帧移 `16 ms`（窗长 `32 ms`，零未来前瞻）。原 IPDnet 逐频窄带循环耗费 **`54.4 GFLOPs/s`**；**IPDnet2-Small（$H=96$）**凭借频时池化将算力砍掉 **$>98\%$**（降至约 **`< 1.1 GFLOPs/s`** 级，边缘 CPU 可实时运行）同时精度匹敌原 IPDnet，而 **IPDnet2-Large（$H=256$）**在 **LOCATA**（零样本泛化）与 **RealMAN**（32 麦 228 h 真实室内静态/移动录音，CC-BY-4.0）上刷新多任务 SSL 基准纪录。显式因果状态缓存为 8 层 oSpatialNet 的窄带隐状态与短因果卷积缓冲，随压缩频点数 $F'$ 与 $H$ 线性缩放（以 $F'=64, H=96$、8 层单向隐态估算，FP32 缓存仅数 MB 量级）。其边界在于后端几何匹配仍依赖精确已知的麦克风相对坐标；若遭遇未知严重机身衍射遮挡（如异形机器人头罩），自由场理论相位与实测流形失配仍会引入系统偏角。

![图268：IPDnet2 因果流式架构与零样本 DP-IPD 几何字典推理及算力对比](../figures/fig268_ipdnet_ipdnet2_streaming_arch.png)

> **怎么读图 268**：(a) IPDnet2 在 `16 ms` 零前瞻流式框内经频时池化与因果 oSpatialNet 预测多轨直达 DP-IPD，再与任意标定阵列导向字典内积寻峰实现零样本跨阵迁移；(b) 对比原 IPDnet 与 IPDnet2 各档算力，展现超过 98% 的计算压缩。本图基于 Wang 等（2024/2025）独立重绘。

##### Cross3D 与 Neural-SRP：经典 SRP 的两条因果神经化路线

另一种极具工程亲和力的思路，是保留经典 SRP 的空间映射直觉，把“去伪峰、抗混响、跨麦对聚合”交给轻量因果网络。

```text
路线 A: Cross3D (固定阵列 · 因果 3D 时空滤波, 2021)
  经典 SRP-PHAT 球面功率谱序列 [B, 1, T, N_el, N_az]
    --> 全因果 3D CNN (沿时间维单向因果卷积, 滤除旁瓣/混响假峰)
    --> 单位 3D 方向向量 [B, T, 3]  (缓存: 3D Conv 时间滑动窗)

路线 B: Neural-SRP (任意分布式阵 · 置换不变跨对聚合, 2024)
  对任意麦对 (i, j):
    双通道相位特征 [B, 2, T, F] -> 共享 2D CNN -> 频率平均 -> 因果 RNN
    -> 拼接几何元数据 φ_{i,j} (两麦 3D 坐标 + 候选空间格点坐标)
  --> 跨 N_pairs 对求均值/求和 (置换不变聚合, 与经典 SRP 严格同构)
  --> MLP --> 2D/3D 空间位置概率热图 [B, T, H_grid, W_grid]
```

- **Cross3D** 由 Díaz-Guerra 等提出（TASLP 2021 `arXiv:2006.09006`），开源实现见 `DavidDiazGuerra/Cross3D`，在 `gpuRIR` 仿真训练后零样本迁移至 LOCATA 真实录音表现稳健，但强绑定固定阵型且默认单源追踪。
- **Neural-SRP**由 Grinstein 等提出（2024 `arXiv:2403.09455`，仓库 `egrinstein/neural_srp`），用几何元数据拼接加置换不变均值聚合解放任意分布式无线节点拓扑（直接衔接[第 13 章](13_distributed-enhancement.md)），采用预测空间概率热图与高斯目标热图间的 MSE 或交叉熵监督。两条路线均原生支持因果在线推理；Neural-SRP 的计算量随有效麦对数 $N_{\mathrm{pairs}}=M(M-1)/2$ 线性增长，大规模分布式网络中需按邻域子集选取麦对，且高并发多说话人强重叠下仍受限于单热图多峰歧义。

##### 2024–2026 距离感知 3D SELD 与消费级立体声 SELD：USTC NERC-SLIP、SELD-Mamba 与 DCASE 2025 Stereo

2024 年起，DCASE Task 3（基于带厘米级距离真值的 STARSS23，距离 $0.05$–$7.5\ \mathrm{m}$）将定位从 2D 球面方向推进至**含盲测距的 3D 空间定位（3D SELD）**；2025 年进一步推出面向手机与相机的**消费级 2 通道立体声 + $100^\circ$ 常规视频 SELD**（Shimada 等, `arXiv:2507.12042`）。这一阶段的三大突破均直指物理本质：

1. **盲距估计的梯度失衡机理与两阶段/三分支解耦**：方向线索藏在通道间相位/声强矢量中，而距离线索藏在直达混响比（DRR）与高频空气/房间能量衰减中；更关键的是，单位方向向量值域有界于 $[-1,1]$，而距离 $d\in[0.05,7.5]\ \mathrm{m}$ 误差尺度大得多（未加权时实测 $\mathcal L_{\mathrm{SED}}/\mathcal L_{\mathrm{SDE}}\approx 10$），直接硬塞进单分支 Multi-ACCDDOA 头会拉垮检测分 $F_{20^\circ}$。
   - **USTC NERC-SLIP（DCASE 2024 Task 3 Track A 第 1 名）**：Dong、Wang、Du 等（ICASSP 2025 `arXiv:2501.10755`）采用带 SE 通道注意力的 ResNet-Conformer 三分支联合建模（SED / DOA / SDE），系统对比距离 MSE 与相对距离 **MSPE（均方百分比误差）**，证实 MSE + 权重 `[1, 1]` 使检测 $F_1$ 综合最优，MSPE + 权重 `[0.1, 2]` 使相对距离误差 RDE 最优（但检测权重过小会引发梯度消失）。训练配方：Adam，三阶段学习率（峰值 `0.001`），Batch Size `32`，总计 `360k` 步（独立 SED-SDE 子模型 `100k` 步）。
   - **SELD-Mamba**：Mu 等（2024 `arXiv:2408.05057`）保留三分支跨缝软参数共享拓扑，将二次复杂度的 Conformer 全部替换为线性复杂度的双向选择性状态空间块（**BMamba**），并实施**两阶段解耦训练**——基础权重 $(\lambda_1,\lambda_2,\lambda_3)=(25,5,1)$，**Stage-1 置 $\lambda_3=0$** 先让检测与测角稳定收敛，**Stage-2 开启 $\lambda_3=3$** 精调 3D 距离。实测对比（`arXiv:2408.05057` Table 1）：参数量从 Conformer-EINV2 的 **`127.93M`** 降至 **`75.14M`**，计算量从 **`34.36 G MACs/s`** 骤降至 **`6.35 G MACs/s`**（提速 **`5.4×`**），在 STARSS23 上将综合 **SELDscore 优化至 `0.381`**；将 BMamba 改为单向 Causal Mamba 后，每层仅保留固定维度 $O(1)$ 状态空间隐状态与短因果卷积缓存，免去随序列膨胀的 KV-Cache。盲距估计的物理边界在于强依赖房间混响 DRR 统计先验，跨未知 $T_{60}$ 房间或室外自由场时 RDE 迅速漂移（近场准、远场漂）。

2. **DCASE 2025 消费级立体声 SELD（Stereo-SELD）**：由 STARSS23 的 4 通道 FOA 与 $360^\circ$ 全景视频转换为 **2 通道 Mid/Side 立体声**与 **$100^\circ$ 水平视场角常规 16:9 视频**（10 fps），输出扩展为“类别 + 折叠至前半球的左右方位 + 距离 + 画内/画外（Onscreen/Offscreen）二分类”。由于双麦立体声天然存在前后镜像与上下模糊，训练引入物理严格等效的**左右声道翻转镜像增强（Left-Right Channel Swapping）**——交换立体声左右轨的同时水平镜像翻转视频并取反方位角。DCASE 2025 官方纯音频基线为 $F_{20^\circ/1}=22.8\%$、$\mathrm{DOAE}=24.5^\circ$；纯音频轻量路线 **BiMamba-PSELDnet**（Gao 等, `arXiv:2506.13455` / `arXiv:2507.09570`）以预训练 PSELDnet + 非对称卷积 + BiMamba 显著超越 Conformer 基线；音视频多模态路线 **CLAP + OWL-ViT Cross-Modal Conformer**（Berghi & Jackson, `arXiv:2509.06598`，Track B 第 2 名）将预训练音频语义嵌入（CLAP）与开放词汇视觉检测（OWL-ViT）融合并配人体关键点后处理，借视觉画面大幅打破双麦前后模糊与画外干扰歧义。

```text
3D SELD (SELD-Mamba) 与 Stereo-SELD 2025 (音视频融合) 架构对比
[SELD-Mamba (4ch FOA -> 3D 类+角+距)]
  Log-Mel+IV [B,7,T,F] -> 3 路 CNN + Cross-Stitch -> 双向 BMamba 骨干
    ├── SED [B,T,N,C]  \  两阶段解耦训练: Stage-1 (λ3=0) 稳检测/测角
    ├── DOA [B,T,N,3]  |-- Stage-2 (λ3=3) 精调距离 -> 5.4x 算力加速
    └── SDE [B,T,N,1]  /  (75.14M / 6.35 G MACs/s, SELDscore=0.381)

[DCASE 2025 Stereo-SELD Track B (2ch 立体声 + 100° 常规视频)]
  音频端: 2ch Mid/Side 空间特征 + CLAP 语义嵌入 --+
  视觉端: 10fps 16:9 画面 + OWL-ViT 开放检测   --+-> Cross-Modal Conformer
    --> Stereo Multi-ACCDOA (类 + 折叠方位 + 距离 + 画内/画外二分类)
    --> 增强: 左右声道互换 + 视频水平镜像 + 方位取反（物理严格等效）
```

##### 2026 语义声学成像范式：SAID 与 STAIRS26 稠密辐射定位

传统 DOA 与 Multi-ACCDOA 均把声源理想化为“无体积几何点”，无法刻画乐器、多人聚谈区或机械面源的空间延展分布。2026 年 DCASE Task 3 正式升级为[语义声学成像](https://dcase.community/challenge2026/task-semantic-acoustic-imaging-for-sound-event-localization-and-detection-from-spatial-audio-and-audiovisual-scenes)，以 4 通道低通道空间音频预测 32 麦 Eigenmike 级别的 $360^\circ\times 180^\circ$（$1^\circ/\text{pixel}$）稠密语义声学辐射图。对应基准数据集 **STAIRS26**（Zenodo `10.5281/zenodo.18171005`）由 32 麦近端梯度下降构造辐射真值。

DCASE 2026 Task 3 Track A 第 1 名工作 **SAID** 由 Wang、Liang、Cao 与 Kong 提出（[arXiv:2609.31492v1](https://arxiv.org/html/2609.31492v1)，仓库 `IN03X/SAID`，详见[空间处理研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md#said-semantic-imaging)），采用两阶段物理-语义解耦架构：

```text
SAID（2026 语义声学成像）两阶段张量流（4ch -> 32 麦级全景辐射图）
输入: 4 通道低通道空间音频 (对齐 10 FPS 时间步, 源自 STAIRS26 子集)
  v
[Stage 1: Audio2Sph] (在线合成场景无类标预训练: 高分辨声场自监督反演)
  --> 球面方向有序全景特征张量: [B, C_sph, T_10fps, H_el, W_az]
  v
[Stage 2: Sph2Imaging] (在 STAIRS26 32 麦近端梯度真值图上端到端微调)
  --> 输出 10 FPS × 360°×180° 多类别稠密全景语义声学辐射图:
        ① 13 类声事件语义类别   ② 空间多边形延展掩码 (突破点源假设)
        ③ 像素级标准化声学辐射强度 ∈ [0.0, 1.0]
```

- **实测榜单与物理边界**：在 DCASE 2026 Task 3 Track A 官方评估集上，SAID 取得 **Macro mAP = `0.1080`**、**Macro Pearson $r$ = `0.3962`** 夺得第 1 名，正式打通了第 4 章 SELD 与[第 12 章声学成像](12_acoustic-imaging.md)的边界。需要客观认识其物理与工程边界：用 4 麦输入去超分辨重建 32 麦空间辐射图属于高度欠定反问题，当多个近邻声源夹角小于 4 麦瑞利限或遇到强墙壁镜面反射时，像素级精度仍处早期爬坡阶段（`0.1080` 恰反映出任务本身的高难度）；同时逐帧解码 $360\times 180$ 多类别全景图显存与计算量远高于点坐标回归，目前主要面向服务器端或高算力 GPU 准实时场景。

##### 现代神经 DOA / SELD 横向实测榜单与流式部署账本

下表集中汇总全部代表性神经模型的输入/输出张量契约、参数与算力、因果流式状态缓存与核心适用边界（详细补充对比亦见[进阶深度手册](../deep-dives/doa-bf-advanced.md#sec-3-3)）：

| 旗舰模型（年份） | 输入张量与物理特征 | 输出契约 | 参数量 / 算力参考 | 原生流式因果与状态缓存 | 实测基准与核心边界 |
|---|---|---|---|---|---|
| **SELDnet** (2019) | STFT 幅相 `[B,2M,T,F]` | SED `[B,T,C]` + DOA `[B,T,3C]` | `~0.5–1M` | 改单向 GRU 可流式（`h_gru` 约 `1 KiB` + 3 层因果 Conv 缓冲） | 开山基线；同类重叠坍缩、双支梯度打架 |
| **EINV2** (2021/2024) | 双流 Log-Mel + IV/GCC | 轨级 SED/DOA (+SDE) | 2024 三分支 Conformer 达 `127.93M` / `34.36 G MACs/s` | 离线整段 MHSA/Conformer；需换单向序列核流式化 | 跨缝软共享解开梯度冲突；帧级 PIT 缺跨帧连贯 |
| **SALSA-Lite** (2022) | 线性对数谱 + NIPD `[B,2M-1,T,F]` | 通用特征底座（配 ResNet/Conformer） | 特征提速 `~30×`（vs SALSA） | 特征逐帧独立、零额外延迟与缓存 | MIC 阵强对齐标杆；$f>f_{\mathrm{alias}}$ 须置零截断 |
| **Multi-ACCDOA + ADPIT** (2022–2025) | 适配任意骨干 `[B,T,D]` | `[B,T,N=3,C,3]`（3D 为 `4`） | 纯输出头、零额外计算 | 零延迟、零状态缓存（单帧模长门限 + $15^\circ$ 合并） | DCASE 2022–2025 标准范式；单头直塞 3D 距离易拉垮 $F_{20^\circ}$ |
| **CST-former** (2024) | Log-Mel+IV / SALSA-Lite `[B,C_in,250,64]` | Multi-ACCDOA `[B,50,3,13,3]` | 中等（随头数/块数配置） | CA/SA 低延迟；TA `5 s` 双向需改因果滑窗 KV-Cache | STARSS22/23 显著超 Conformer；绑定固定通道数 |
| **FN-SSL / IPDnet / IPDnet2** (2023–2025) | 归一化 STFT `[B,2M,F,T]` | 多轨 DP-IPD `[B,K,2N_p,F,T]` + 经典几何内积 | IPDnet `54.4 GFLOPs/s` → **IPDnet2-Small `< 1.1 GFLOPs/s`** (`<2%`) | **原生流式**（窗 `32 ms`/移 `16 ms`）；8 层 oSpatialNet 因果态 | **LOCATA & RealMAN SOTA**；跨任意阵型零样本通用，依赖已知精确坐标 |
| **Cross3D / Neural-SRP** (2021/2024) | SRP 球面谱 / 成对相位+坐标 | 单位方向 `[B,T,3]` / 空间热图 | 轻量 CNN/RNN（Neural-SRP 随 $N_{\mathrm{pairs}}$ 线性增） | **原生因果**（3D Conv 滑动窗 / 成对因果 RNN 隐状态） | Cross3D 强抗混响但限固定单源；Neural-SRP 适配任意分布式阵 |
| **USTC NERC-SLIP & SELD-Mamba** (2024–2025) | FOA Log-Mel+IV / SALSA | 三分支 SED + DOA + 距离 SDE | SELD-Mamba **`75.14M` / `6.35 G MACs/s`**（`5.4×` 加速） | BMamba 改单向 Mamba 后为 $O(1)$ 状态空间缓存 | DCASE 2024 第 1 名 / SELDscore `0.381`；盲测距跨未知 $T_{60}$ 易漂移 |
| **Stereo-SELD 2025** (`BiMamba-PSELDnet` / `CLAP+OWL-ViT`) | 2ch 立体声 + $100^\circ$ 视频 | 类 + 折叠方位 + 距离 + 画内/画外 | 视视觉/音频预训练底座 | 视觉 `10 fps` 可逐帧；BiMamba/CLAP 需改单向轻量版 | 官方基线 $F_{20^\circ/1}=22.8\%, \mathrm{DOAE}=24.5^\circ$；纯双麦难解画外前后模糊 |
| **SAID** (2026) | 4 通道空间音频（10 FPS） | $360^\circ\times 180^\circ$ 稠密多类辐射图 | 服务器级 GPU 编解码 | 10 FPS 块级准实时；高分辨像素解码显存高 | **DCASE 2026 Track A 第 1 名**（STAIRS26 Macro mAP `0.1080`, $r=0.3962$） |

#### 多角度真实案例对比与工程选型决策树

离开具体硬件形态、声学环境与算力预算空谈“经典 vs 神经谁更强”往往会得出错误结论。结合章首 **G04-DOA** 四段真实物理多麦实录与工业终端实测，下表从四个典型多角度场景正面剖析经典 DSP 与现代神经模型的真实边界：

| 真实工业场景与对应锚点 | 核心物理瓶颈 | 经典物理 DSP 实测表现 | 现代神经模型实测表现 | 选型裁决与关键折中 |
|---|---|---|---|---|
| **场景 1：小间距 2–4 麦会议条 / 智能音箱**（$d=3$–$5\ \mathrm{cm}$，低频混响） | 低频波长远大于孔径，空间分辨粗；端射 GDOP 恶化；MCU 算力受限（$<50\ \mathrm{MFLOPs/s}$） | 多帧递归 GCC-PHAT（语音频带 `300–3500 Hz` + 自适应地板）或 4 麦 SRP-PHAT 在 `LOCATA T1` 上毫秒级出角（`50.0°`），零训练、不挑房间 | 固定通道端到端 SELD 换壳即退化；**IPDnet2-Tiny/Small** 若有 NPU/轻 CPU 可用，否则算力吃紧 | **首选多帧 GCC/SRP-PHAT + CDR 软加权**；有 NPU 且需多源抗强混响再上 **IPDnet2-Small** |
| **场景 2：FOA / Eigenmike 3D 球阵**（`G04-DOA` 样本 3 `STARSS23` & `STAIRS26`） | 3D 全空间方位+仰角+距离，且多事件同类重叠并发 | 声强矢量 IV 可极速盲估单主能量方向（如 `az=-159.37°, el=78.33°`），球谐 DPD+MUSIC 能分多源但无语义识别与盲测距 | **CST-former / SELD-Mamba** 原生输出多轨 3D 类+角+距；**SAID** 更能由 4 麦超分预测 32 麦级稠密辐射图 | **纯物理测角选声强矢量 + DPD-MUSIC**；需要“听懂是什么 + 在哪 + 多远”必选 **Multi-ACCDOA 神经 SELD / SAID** |
| **场景 3：强反射走廊与真实室内移动**（`G04-DOA` 样本 4 `RealMAN OfficeRoom3`） | 墙面强一次反射（相干多径）+ 高 $T_{60}$ 晚期混响尾；直达混响比低 | 普通 MUSIC 秩塌缩崩溃；**FBSS-MUSIC** 与宽带 **SRP-PHAT** 双双恢复稳锁 `2.0°`（偏差 `0.0°`），但极低 DRR（$-6\ \mathrm{dB}$）下仍有反射错峰 | **IPDnet / IPDnet2** 利用全带-窄带上下文直接剥离反射回归直达 DP-IPD，移动定位 MAE 显著低于经典 SRP-PHAT | **单源低算力用 SRP-PHAT + CDR/FBSS**；移动强反射高精度优先 **IPDnet2**（须确保坐标标定准确防 Sim-to-Real 偏角） |
| **场景 4：多说话人强重叠会议**（`G04-DOA` 样本 2 `LOCATA T2` & `STARSS23`） | 近角距双源/三源同时开口，单峰互相关彻底失效，源数时变 | **FBSS-MUSIC** 在高 SNR 下能劈开 `[-17.0°, -26.0°]` 紧邻双峰，但强依赖源数估计（AIC/MDL/SORTE）且低 SNR 掉峰 | **Multi-ACCDOA + ADPIT** 与多轨 **IPDnet2** 无需外部硬切源数 $K$，抗低 SNR 重叠显著占优，但训练外极端阵型易退化 | **已知固定阵 + 算力充裕选多轨神经定位**；未知多源且要求极低延迟零训练选 **FBSS-MUSIC / SBL + 后端追踪（第 9 章）** |

```text
工程选型总决策树（算力 / 硬件形态 / 任务需求 -> 唯一推荐路径）
起点：明确任务需求与硬件算力预算
 ├── 单/双源纯方向 + MCU/DSP 算力受限 (< 50 MFLOPs/s)
 │     ├── M = 2  --> 多帧递归 GCC-PHAT (带通+相对地板+16x 补零+冻结)
 │     └── M >= 4 --> SRP-PHAT (大网格配 SVD/SMP-PHAT + CDR 软权重)
 ├── 高 SNR 近距多源超分辨、零训练成本、不需事件语义识别
 │     ├── 规则等距 ULA/UCA --> FBSS + root-MUSIC 或 TLS/UCA-ESPRIT
 │     └── 极少快拍 / 任意阵 --> SBL (含 σ^2 同步更新) 或 FRIDA/ANM
 └── 强混响抗反射 / 跨阵高精度 / 3D 盲距 / 语义定位 (CPU/NPU/GPU)
       ├── 任意自定义阵 + 实时流式 --> IPDnet2 (DP-IPD + 几何匹配)
       ├── 分布式异步无线节点     --> Neural-SRP (成对特征+坐标聚合)
       ├── 标准 4ch FOA 3D 事件   --> CST-former / SELD-Mamba (ADPIT)
       └── 4 麦超分稠密语义成像   --> SAID (Audio2Sph + Sph2Imaging)
```

**经典 DSP 与神经模型三大真实边界核对**：第一是**算力与延迟**——经典 GCC/SRP-PHAT 仅需亚毫秒级 CPU/DSP 运算，IPDnet2-Small 已压至 `< 1.1 GFLOPs/s`（`16 ms` 帧移流式），而大型 3D-SELD Conformer 或 SAID 仍需数十 G MACs/s 或 GPU 算力；第二是**换阵型 Sim-to-Real 退化**——端到端角度回归网络一旦更换麦克风间距或外壳衍射结构，性能会骤降，采用物理可迁移表示（DP-IPD、SALSA-Lite 截断、Neural-SRP 坐标输入）并用真实实录微调是守住泛化性的关键；第三是**多源并发与源数敏感度**——子空间法在 $K$ 估错 1 个时可能整体塌陷，多轨 ADPIT 与 DP-IPD 虽放宽了源数硬约束，但受最大预设轨数 $N$（通常 $2$～$3$）封顶。

**工程上线四道核对关**：落地定位模块或对接开源库（如 `pyroomacoustics`、`doatools`、ODAS、`FN-SSL` 等；接口差异见[空间处理研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md)）时，建议依次核验四关：① **轴序与角度零点**：核对坐标 `(通道, 空间维)`、STFT `(通道, 频点, 帧)` 及自 $+y$ 顺时针计角约定；② **病态保护**：Capon 遇少快拍或高条件数时加大相对加载或回退 SRP-PHAT，ML/CDR 严格钳位防 `NaN`；③ **物理常量同步**：固定记录采样率、通道接线序、环境声速与有效语音频带；④ **跨阵跨房泛化验收**：引入神经 DOA/SELD 须在与训练集完全隔离的真实房间录音上同口径对比解析基线，确认净收益后再上线。

<a name="sec-4-8"></a>

### 4.8 定位算法总对比与分辨率边界

下表横向总结全章九类定位方法的输入输出、源数先验、核心前提与典型失效模式：

| 方法 | 输入与输出 | 需预设源数 | 核心前提 | 典型失效模式 | 主导计算 |
|---|---|---|---|---|---|
| GCC-PHAT / ML | 双通道 → 单主 TDOA | 否 | 单主导源、足够带宽、同步 | 多源难配对、低 DRR 错峰、死频段放大、单帧 ML 除零 | $O(N\log N)$ |
| 两阶段几何（SX/Chan/LM） | $M-1$ 路 TDOA → 2D/3D 坐标 | 否（单源） | 直达时差准确无野点 | 多源难配对、远场 GDOP 径向发散、坐标轴奇异 | $O(M)$（闭式/数步迭代） |
| SRP-PHAT（及加速族） | 多麦对 → 空间响应图 | 多峰需规则 | 几何与声速准 | 网格误差、强多径假峰；SMP 限远场 | $O(N_{\mathrm{grid}}BF)$（SVD 可降数十倍） |
| Bartlett | 协方差 → 常规空间谱 | 否 | 导向模型准 | 主瓣宽（瑞利限）、强干扰旁瓣吞弱源 | $O(TM^2+N_{\mathrm{grid}}M^2)$ |
| Capon | 协方差 → 自适应谱 | 否 | 加载可逆、流形准 | 少快拍病态、相干多径、流形失配 | $O(M^3+N_{\mathrm{grid}}M^2)$ |
| MUSIC / root-MUSIC | 噪声子空间 → 伪谱/根 | **是** | $K<M$、源满秩、白噪 | 源数错、相干源塌缩（须 FBSS）、标定误差 | $O(M^3)$（+ 扫描/求根） |
| LS/TLS/UCA-ESPRIT | 平移/模式子阵 → 参数 | **是** | 平移子阵或模式均衡白化 | 几何失配、相干源、混叠、贝塞尔零点 | $O(M^3)$ |
| 稀疏 / 无网格（SBL/ANM） | 字典或 SDP → 少数 DOA | 视正则 | 空间稀疏、满足分离度 | 离网格失配（离散字典）、SDP 开销（ANM） | 视求解器 |
| 神经 DOA / 3D SELD / SAID | 空谱特征 → DP-IPD / 3D 轨 / 辐射图 | 设最大轨数 | 训练域覆盖混响与拓扑（或用物理 DP-IPD） | 换阵 Sim-to-Real 退化、盲距跨 $T_{60}$ 漂移、置信度未校准 | 约 `1`–`35 G MACs/s` |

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

**克拉美–罗下界（CRLB）**给出给定阵列几何、信噪比和观测时长下，任何局部无偏估计器都越不过的方差地板。以下列出窄带 $M$ 元均匀线阵确定性单源模型（[Stoica & Nehorai, 1989](https://doi.org/10.1109/29.17564)）与宽带双通道平稳高斯随机源模型（Knapp–Carter）的闭式下界（完整的分块 Schur 补消元与 Whittle 对数似然二阶导证明详见[进阶深度手册：CRLB 完整证明](../deep-dives/doa-bf-advanced.md#sec-4-1)）：

$$\begin{aligned}
\eta(\theta)&=\frac{2\pi d}{\lambda}\cos\theta,\qquad
G_\theta=M(M^2-1)\eta^2(\theta),\\
\mathrm{CRLB}(\theta)&=\frac{6}{L_{\mathrm{snap}}\,\mathrm{SNR}\,G_\theta}\quad(\mathrm{rad}^2).
\end{aligned}\tag{4-36}$$

$$\sigma_\tau^2\ge\left[8\pi^2 T\int_0^B f^2\,
\frac{|\gamma_{12}(f)|^2}{1-|\gamma_{12}(f)|^2}\,\mathrm{d}f\right]^{-1}\quad(\mathrm{s}^2).\tag{4-37}$$

牢记式(4-36)与式(4-37)揭示的四条物理规律：

1. **端射退化**：$\theta\to\pm 90^\circ$ 时 $\cos\theta\to 0$，标准差下界按 $(\cos\theta)^{-1}$ 急剧恶化；
2. **固定间距 $1/M^3$ vs 固定孔径 $1/M$**：固定间距 $d$ 外扩阵元（孔径同步变大），方差按 $1/M^3$ 骤降；固定外壳总孔径 $D=(M-1)d$ 仅内部加密阵元，方差只按 $1/M$ 线性改善；
3. **随机源低 SNR 修正**：随机高斯源模型在式(4-36)上多乘因子 $(1+\frac{1}{M\cdot\mathrm{SNR}})$，极低信噪比下转为 $1/\mathrm{SNR}^2$ 恶化；
4. **局部曲率盲区**：CRLB 只刻画真值邻域局部曲率，不检查 $d>\lambda/2$ 引发的全局空间混叠（单通道已知波形局部 Fisher 信息手算见 [E04-15](#e04-15)）。

**算例 4-6（6 麦桌面阵 CRLB 速算）**：设 $M=6, d=1.4\ \mathrm{cm}, f=1\ \mathrm{kHz}, c=343\ \mathrm{m/s}$；在基准条件 $L_{\mathrm{snap}}=100, \mathrm{SNR}=10\ \mathrm{dB}, \theta=0^\circ$ 下，五因子相乘得 $100\times 10\times 210\times 0.0658\times 1\approx 1.38\times 10^4$，方差下界 $4.34\times 10^{-4}\ \mathrm{rad}^2$，对应角度标准差下界 **$1.19^\circ$**。由此缩放：信噪比降 $10\ \mathrm{dB}$ 时升至 $3.78^\circ$，升 $10\ \mathrm{dB}$ 或快拍增 $10$ 倍时缩至 $0.38^\circ$，偏角转至 $60^\circ$ 则因 $\cos 60^\circ=0.5$ 使标准差翻倍至 $2.39^\circ$。

![图144 双源分辨阈值曲线与窄带 ULA / 宽带 CRLB](../figures/fig144_resolution_threshold_crlb.png)

> **怎么读图 144**：(a) 双源分辨门限（最小可分辨角间距 vs SNR）——两条水平虚线为 $M=4$（$30.0^\circ$）与 $M=8$（$14.5^\circ$）的瑞利限，两条实线为 $L=100$ 快拍 MUSIC 门限，高信噪比下大幅突破瑞利限进入超分辨区，低信噪比下陡升崩溃；(b) $M=8, d=4\ \mathrm{cm}$ 随来波角 $\theta$ 变化的 CRLB 角度标准差——对比窄带 $1.5\ \mathrm{kHz}$ 在 `0 dB`（红虚线）、`10 dB`（蓝实线）与宽带 $1$～$4\ \mathrm{kHz}$ 8 频点 `10 dB`（绿点划线），清晰印证 $(\cos\theta)^{-1}$ 端射恶化区与宽带多频累加 Fisher 信息的精度跃升。

> **本章小结与跨章接力棒**：本章从 G04-DOA 真实物理多麦听诊出发，贯通了“GCC-PHAT/ML 时差 → SRP-PHAT 加速投票与 SX/Chan–Ho/LM 几何解算 → Bartlett/Capon 自适应扫描 → MUSIC/root-MUSIC/ESPRIT 子空间超分辨、宽带聚焦、直达筛选与 AIC/MDL/SORTE 源数估计 → $\ell_1$-SVD/SBL/FRIDA/ANM 稀疏无网格恢复 → SALSA-Lite、Multi-ACCDOA+ADPIT、EINV2、CST-former、IPDnet2、SELD-Mamba 与 SAID 现代神经 3D 空间感知”，并用重复抽样与 CRLB 标定了分辨与精度地板。带着本章估出的声源方向（及其不可避免的几度抖动），下一章[第 5 章（波束形成）](05_beamforming.md)将聚焦如何定向提取目标语音并抵御失配自消，[第 9 章（声源追踪）](09_source-tracking.md)则把单帧定位连成稳健的动态轨迹。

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

> 📄 本篇信息：编号配图 17 张 + 真实音频听诊波形语谱图 4 张 ｜ [回首页](00_overview.md)
