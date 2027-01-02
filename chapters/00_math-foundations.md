🌐 **简体中文** ｜ [English](../chapters_en/00_math-foundations.md)

> 第 0 章 · 前篇：[15 分钟两麦动手营](00a_quickstart.md) ｜ 后篇：[第 1 章 问题定义](01_problem-definition.md) ｜ [统一数学急救工具箱](../deep-dives/math-toolbox.md#card-m01) ｜ [附录 C 进阶数学工具箱](18_appendix-advanced-math.md)

---

## 0. 按需数学热身与全书数学工具索引

> **本章不是第 1 章的拦路墙！** 零基础读者可直接跳过本章进入[第 1 章](01_problem-definition.md)，文中遇到陌生数学概念时会由页内直觉说明与微玩具即时补齐。本章仅作**按需热身速览**与**全书数学工具索引**，所有长推导与完整证明独立收纳于[统一数学急救工具箱](../deep-dives/math-toolbox.md#card-m01)（`M-01`～`M-18`）与[附录 C](18_appendix-advanced-math.md)。

| 热身直觉卡 | 位置与配图 | 一句话解决什么困惑 | 完整证明直达 |
|---|---|---|---|
| **热身卡 1：分贝与噪声平均** | [§0.1](#sec-0-1)（图 129） | 幅值翻倍 `+6 dB`、功率翻倍 `+3 dB`，多麦净赚 `10log10(M)` | [第 1 章](01_problem-definition.md) |
| **热身卡 2：复相量与共轭内积** | [§0.2.2](#sec-0-2-2)、[§0.2.5](#sec-0-2-5) | 时延如何转为指针旋转，波束内积为何漏不得共轭 `w^H a` | [M-01](../deep-dives/math-toolbox.md#card-m01) |
| **热身卡 3：STFT 与 COLA** | [§0.2.3](#sec-0-2-3)、[§0.2.4](#sec-0-2-4)（图 84） | 不补零 FFT 为何尾部折返，开方汉宁窗如何无损拼回语音 | [M-05](../deep-dives/math-toolbox.md#card-m05) · [M-14](../deep-dives/math-toolbox.md#card-m14) |
| **热身卡 4：预白化与空间相干** | [§0.3.2](#sec-0-3-2)（图 131）、[§0.5.4](#sec-0-5-4)（图 133） | 怎样把倾斜噪声椭圆压成单位圆，低频弥散为何限制 DSB | [M-02](../deep-dives/math-toolbox.md#card-m02) · [M-12](../deep-dives/math-toolbox.md#card-m12) |

全书统一符号总表与中英术语词典集中收录在[附录 A](16_appendix-symbols-math.md#sec-16-1)。

---

<a name="sec-0-1"></a>

### 0.1 热身卡 1：三维方向角、分贝与多麦噪声平均（对应第 1 章）

<a name="sec-0-1-1"></a>

#### 0.1.1 三维空间坐标与默认方向角

本书第 2～13 章统一采用右手笛卡尔系 $(x, y, z)$：一维线阵沿 $x$ 轴摆放，$+y$ 轴指向正前方（正横 $0^\circ$），$+z$ 轴垂直向上。水平方位角 $\theta_{\mathrm{book}}$ 从 $+y$ 轴向 $+x$ 轴**顺时针**为正，俯仰角 $\phi_{\mathrm{el}} \in [-90^\circ, +90^\circ]$ 离水平面向上为正。指向声源的单位向量与由坐标反解角度的四象限公式为：

$$
\vec u = \begin{bmatrix}\cos\phi_{\mathrm{el}}\sin\theta_{\mathrm{book}}\\ \cos\phi_{\mathrm{el}}\cos\theta_{\mathrm{book}}\\ \sin\phi_{\mathrm{el}}\end{bmatrix},\qquad
\theta_{\mathrm{book}} = \operatorname{atan2}(x, y),\qquad
\phi_{\mathrm{el}} = \arcsin\!\left(\frac{z}{r}\right). \tag{0-1}
$$

写代码只需避开一个坑：本书以 $+y$ 为正横 $0^\circ$，反解水平角要写 `atan2(x, y)`，例如右侧 $(1, 0)$ 得 `+90°`、正前方 $(0, 1)$ 得 `0°`。四套国际标准坐标系（AmbiX/SOFA/球谐）换算与 $\mathrm{SO}(3)$ 旋转见[急救卡 M-13](../deep-dives/math-toolbox.md#card-m13)与[附录 C §18.1](18_appendix-advanced-math.md#sec-18-1)。

<a name="sec-0-1-2"></a>

#### 0.1.2 分贝（dB）双刻度与 `+3 / +6 dB` 口算卡

分贝始终定义在**功率（能量、方差）之比**上。只有当比较对象处于相同参考阻抗、满足功率正比于幅值平方（$P \propto |A|^2$）时，把平方指数 $2$ 提到对数外，系数 $10$ 才变成 $20$：

$$
\Delta L_{\mathrm{dB}} = 10\log_{10}\!\left(\frac{P_2}{P_1}\right) = 20\log_{10}\!\left(\frac{|A_2|}{|A_1|}\right). \tag{0-2}
$$

对 $M$ 支间距足够、底噪互不相关的麦克风，若目标人声已精确对齐再求和（或等权平均），$M$ 路同相人声的**幅值**叠加放大 $M$ 倍（功率增至 $M^2$ 倍，即 $+20\log_{10} M\ \mathrm{dB}$），而 $M$ 路互不相关白噪声的**功率**只叠加为 $M$ 倍（即 $+10\log_{10} M\ \mathrm{dB}$）。两者相减，净信噪比增益为：

$$
G_{\mathrm{SNR}}(M) = 20\log_{10} M - 10\log_{10} M = 10\log_{10} M\ \mathrm{dB}. \tag{0-3}
$$

**口算速记**：功率翻倍约 `+3.0 dB`、幅值翻倍约 `+6.0 dB`；功率 10 倍为 `+10 dB`、幅值 10 倍为 `+20 dB`。因此麦数每翻一倍，理想白噪下净 SNR 就稳增 `+3.01 dB`（4 麦 `+6.0 dB`、8 麦 `+9.0 dB`、16 麦 `+12.0 dB`）。图 129 左右两子图直观对照这两条刻度与增益差（[原图](../figures/fig129_db_scale_noise_averaging.png)）：

![图129：分贝功率与幅度双刻度对照及多麦同相叠加增益](../figures/fig129_db_scale_noise_averaging.png)

左图 `(a)` 标出 `2×` 与 `10×` 处功率和幅度的两倍斜率差；右图 `(b)` 中同相目标 $20\log_{10} M$（蓝线）与独立白噪 $10\log_{10} M$（红虚线）的竖直落差正是净 SNR 增益。定点 SQNR 动态范围留在[第 10 章 §10.3](10_engineering-practice.md#sec-10-3)展开。

---

<a name="sec-0-2"></a>

### 0.2 热身卡 2 与热身卡 3：复相量、STFT 与共轭内积（对应第 2～3 章）

<a name="sec-0-2-1"></a>

#### 0.2.1 近远场分界一句话直觉

当声源离孔径为 $D$ 的中心对称阵列足够远，球面波从阵心到最远边缘阵元的弯曲程差 $\Delta r \approx \frac{(D/2)^2}{2r} = \frac{D^2}{8r}$ 不超过十六分之一波长（$\Delta r \le \lambda/16$，对应相位差 $\le \pi/8 = 22.5^\circ$）时，可把球面波安全地当成平行推进的平面波，这个工程分界称为**夫琅禾费远场距离**：

$$
r_{\mathrm{F}} = \frac{2D^2}{\lambda} = \frac{2D^2 f}{c}. \tag{0-4}
$$

口算一例：桌面音箱 $D = 0.10\ \mathrm{m}$ 对 $3.43\ \mathrm{kHz}$（$\lambda = 0.10\ \mathrm{m}$）声波，$r_{\mathrm{F}} = 0.20\ \mathrm{m}$，人在 $1\ \mathrm{m}$ 外已在远场；而 $1\ \mathrm{m}$ 声学相机的远场界高达 $20\ \mathrm{m}$。二阶菲涅耳展开见[第 2 章 §2.2](02_basics-signal-model.md#sec-2-2)与[M-12](../deep-dives/math-toolbox.md#card-m12)。

<a name="sec-0-2-2"></a>

#### 0.2.2 热身卡 2（上）：复相量旋转与纯时延负相位

把余弦波看作单位圆上旋转指针的实轴投影，时延就变为复指数乘法（$\omega = 2\pi f$）：

$$
e^{\mathrm{j}\phi} = \cos\phi + \mathrm{j}\sin\phi,\qquad
\cos\bigl(\omega(t - \tau)\bigr) = \operatorname{Re}\!\left\{e^{-\mathrm{j}\omega\tau}\,e^{\mathrm{j}\omega t}\right\}. \tag{0-5}
$$

记住一条约定：**晚到 $\tau > 0$，指针少转 $\omega\tau$，频域乘负相位 $e^{-\mathrm{j}\omega\tau}$**。例如 $1000\ \mathrm{Hz}$ 纯音晚到 $250\ \mu\mathrm{s}$（四分之一周期）乘 $-\mathrm{j}$，晚到 $500\ \mu\mathrm{s}$（半周期）乘 $-1$ 与原波反相抵消。

<a name="sec-0-2-3"></a>

#### 0.2.3 热身卡 3（上）：DFT 能量守恒与补零线性卷积

离散傅里叶变换遵循**帕塞瓦尔能量守恒定律**（时域总能量等于频域总能量除以 $N$）：

$$
\sum_{n=0}^{N-1} |x[n]|^2 = \frac{1}{N}\sum_{k=0}^{N-1} |X[k]|^2. \tag{0-6}
$$

写频域卷积时，直接做 $N$ 点 FFT 相乘算出的是首尾卷绕的**循环卷积**；要等价于线性卷积，须先在末尾补零至 $N_{\mathrm{pad}} \ge L_x + L_h - 1$。详见[M-05](../deep-dives/math-toolbox.md#card-m05)。

<a name="sec-0-2-4"></a>

#### 0.2.4 热身卡 3（下）：STFT 滑窗分帧与 COLA 无损重建

语音按窗长 $N$、帧移 $H$ 切帧做 DFT，记为 $X_m[k, \ell]$。逆变换叠回时域要无损重建，分析窗 $w_a$ 与合成窗 $w_s$ 的重叠乘积和须为常数，即 **COLA 条件**：

$$
g[n] = \sum_{\ell} w_s[n - \ell H]\,w_a[n - \ell H] = C > 0. \tag{0-7}
$$

对 $50\%$ 重叠，$w_a$ 用周期汉宁窗配矩形合成（OLA）或双端开方汉宁窗（WOLA）分母恒为 `1.0`；双端完整汉宁窗在 $50\%$ 重叠会剧烈起伏，须提至 $75\%$ 重叠才恒为 `1.5`。图 84 三幅子图一次看清这三条规律（[原图](../figures/fig84_complex_phasor_fourier.png)）：

![图84：时延线性相位斜率、补零线性卷积与 COLA 重叠相加重建](../figures/fig84_complex_phasor_fourier.png)

- **`(a)` 纯时延相位斜率**：$f_s = 16\ \mathrm{kHz}$ 下 $1/2/4$ 点时延对应解缠绕相位直线 $\phi(f) = -2\pi f\tau_0$，时延越大斜率越陡。
- **`(b)` 循环卷积与补零卷积**：未补零 $N = 4$ 循环卷积（红三角）把尾部 `y[4] = 0.5` 折回 $n = 0$；补零 $N_{\mathrm{pad}} = 8$（绿方）与 6 点线性卷积真值（蓝圆）逐点重合。
- **`(c)` STFT 合成窗分母（$N = 32$）**：$50\%$ 汉宁 OLA 与开方汉宁 WOLA 恒为 `1.0`；$50\%$ 平方汉宁在 `0.50`～`1.00` 波动；$75\%$ 平方汉宁拉平为 `1.5`。

<a name="sec-0-2-5"></a>

#### 0.2.5 热身卡 2（下）：复共轭内积 $\vec w^H\vec a$ 与厄米矩阵直觉

把各麦频域复相量排成列向量，核心运算是**共轭内积**与**厄米协方差谱分解**（$\mathbf R^H = \mathbf R$）：

$$
\vec w^H \vec a = \sum_{m=1}^{M} w_m^*\, a_m,\qquad
\mathbf R = \mathbf U \boldsymbol\Lambda \mathbf U^H = \sum_{m=1}^{M} \lambda_m \vec u_m \vec u_m^H. \tag{0-8}
$$

**为何漏不得共轭 $^H$？** 拿 2 麦口算一例：设 $\vec a = [1, \mathrm{j}]^\top$、匹配权重 $\vec w = \frac{1}{2}\vec a$：

- 写 $\vec w^H\vec a = \frac{1}{2}(1 + (-\mathrm{j})\mathrm{j}) = \mathbf{1}$，相位抵消清零，目标 $100\%$ 无损通过；
- 漏共轭写 $\vec w^\top\vec a = \frac{1}{2}(1 + \mathrm{j}^2) = \mathbf{0}$，相位加倍反相，人声当场自消成静音。

这正是[第 2 章](02_basics-signal-model.md)与[微玩具 02（导向矢量共轭内积）](../micro_toys/toy02_steering_conjugate.py)的共轭铁律。完整谱分解证明见[M-01](../deep-dives/math-toolbox.md#card-m01)。

---

<a name="sec-0-3"></a>

### 0.3 热身卡 4（上）与矩阵工具索引（对应第 3～5 章）

<a name="sec-0-3-1"></a>

#### 0.3.1 最小二乘、正交投影与广义逆（索引）

最小二乘把观测垂直投影到信号子空间使残差正交，支撑[第 4 章](04_doa-estimation.md)子空间定位与[第 8 章](08_speech-separation.md) SI-SDR 度量；完整公式与口算例见[M-02](../deep-dives/math-toolbox.md#card-m02)。

<a name="sec-0-3-2"></a>

#### 0.3.2 特征值几何与对称预白化 $\mathbf R^{-1/2}$（配图 131）

房间相关噪声在通道空间里是一团倾斜椭圆云：$\mathbf R = \mathbf U\boldsymbol\Lambda\mathbf U^H$ 的特征向量 $\vec u_m$ 指明主轴，半轴长为 $\sqrt{\lambda_m}$。左乘**对称预白化矩阵**可将其压成各向同性单位圆：

$$
\tilde{\vec x} = \mathbf R^{-1/2}\vec x = \boldsymbol\Lambda^{-1/2}\mathbf U^H \vec x,\qquad
\tilde{\mathbf R} = \mathbb{E}[\tilde{\vec x}\tilde{\vec x}^H] = \mathbf I. \tag{0-9}
$$

![图131：厄米协方差椭圆与对称预白化三步几何流](../figures/fig131_hermitian_whitening_geometry.png)

图 131 展示谱预白化两步动作：先乘 $\mathbf U^H$ 将 `01 倾斜椭圆噪声云` 旋转为 `02 主轴对齐`，再乘 $\boldsymbol\Lambda^{-1/2}$ 缩放为 `03 各向同性圆`（$\tilde{\mathbf R} = \mathbf I$），目标矢量同步变为 $\mathbf R^{-1/2}\vec a$。工程上也常用下三角 Cholesky 分解 $\mathbf R = \mathbf L\mathbf L^H$ 构造三角白化 $\mathbf L^{-1}\vec x$（仅差一个酉旋转），步算见[M-02](../deep-dives/math-toolbox.md#card-m02)。

<a name="sec-0-3-3"></a>

#### 0.3.3 奇异值分解（SVD）、条件数与 Tikhonov 正则化（索引）

小孔径低频协方差易病态，对角加载 $\mathbf R + \varepsilon\mathbf I$（绝对）或 $\mathbf R + \alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\mathbf R)}{M}\mathbf I$（相对）可托住小奇异值防止底噪放大；证明见[M-03](../deep-dives/math-toolbox.md#card-m03)与[第 3、5 章](05_beamforming.md)。

<a name="sec-0-3-4"></a>

#### 0.3.4 Woodbury 矩阵求逆恒等式（索引）

逐帧秩一更新协方差时，Woodbury / Sherman–Morrison 引理可将每帧求逆从 $O(M^3)$ 降至 $O(M^2)$；公式与舒尔补见[M-04](../deep-dives/math-toolbox.md#card-m04)及[第 6、7 章](06_aec.md)。

<a name="sec-0-3-5"></a>

#### 0.3.5 Toeplitz、循环矩阵与离散傅里叶对角化（索引）

循环矩阵可被 DFT 矩阵一次性对角化，这是 PBFDAF 将时域卷积转为频域逐点乘法的代数根基；完整证明与 Vandermonde 定理见[M-05](../deep-dives/math-toolbox.md#card-m05)及[第 3、6 章](06_aec.md)。

<a name="sec-0-3-6"></a>

#### 0.3.6 瑞利商与广义特征值分解（GEV）（索引）

最大化输出信干噪比等价于求解 $\mathbf R_{ss}\vec w = \lambda\mathbf R_{nn}\vec w$，几何上即先做预白化再对准目标主方向；合同联合对角化与语音泄漏分析见[M-06](../deep-dives/math-toolbox.md#card-m06)及[第 5、13 章](05_beamforming.md)。

---

<a name="sec-0-4"></a>

### 0.4 复微积分与约束优化索引（对应第 4～6 章）

<a name="sec-0-4-1"></a>

#### 0.4.1 复数 Wirtinger 微分与最速下降（索引）

对实值目标（如 $\vec w^H\mathbf R\vec w$）将 $\vec w$ 与 $\vec w^*$ 视作形式独立变量，令 $\nabla_{\vec w^*} J = \vec 0$ 求驻点，且 $-\nabla_{\vec w^*} J$ 为最速下降方向；法则见[M-08](../deep-dives/math-toolbox.md#card-m08)及[第 5、6、8 章](05_beamforming.md)。

<a name="sec-0-4-2"></a>

#### 0.4.2 复拉格朗日乘子、MVDR/LCMV 与 Frost 投影（索引）

线性失真约束下最小化噪声功率可解出 MVDR/LCMV 闭式解，Frost 算法把梯度投影至约束零空间在线更新；完整推导归入[第 5 章 §5.3、§5.5–§5.6](05_beamforming.md#sec-5-3)与[M-08](../deep-dives/math-toolbox.md#card-m08)。

<a name="sec-0-4-3"></a>

#### 0.4.3 高斯–牛顿与 Levenberg–Marquardt 迭代（索引）

近场双曲线定位等非线性最小二乘用局部线性化与 LM 阻尼在牛顿步和梯度步间平滑切换；步长与信任域见[M-09](../deep-dives/math-toolbox.md#card-m09)及[第 4 章](04_doa-estimation.md)。

---

<a name="sec-0-5"></a>

### 0.5 复统计、滤波索引与热身卡 4（下）：弥散场空间相干（对应第 7～11 章）

<a name="sec-0-5-1"></a>

#### 0.5.1 贝叶斯推断、复高斯分布与协方差估计（索引）

STFT 交流频点近似圆对称复高斯（伪协方差为零），而直流与奈奎斯特实频点非圆对称；判据与对数几率融合见[M-10](../deep-dives/math-toolbox.md#card-m10)及[第 7、15 章](07_wpe-dereverberation.md)。

<a name="sec-0-5-2"></a>

#### 0.5.2 Fisher 信息与克拉美–罗下界（CRLB）（索引）

CRLB 给出无偏估计方差的物理下界，用于检验 DOA/TDOA 估计是否逼近极限（辅以 AIC/MDL 估源数）；完整推导见[M-10](../deep-dives/math-toolbox.md#card-m10)及[第 4 章](04_doa-estimation.md)。

<a name="sec-0-5-3"></a>

#### 0.5.3 维纳滤波（Wiener–Hopf）与卡尔曼滤波（索引）

多通道维纳滤波可分解为“MVDR 波束 + 标量维纳后滤”，动态追踪卡尔曼滤波须用对称 Joseph 形式保正定；完整推导归入[第 5、6、9 章](09_source-tracking.md)与[M-11](../deep-dives/math-toolbox.md#card-m11)。

<a name="sec-0-5-4"></a>

#### 0.5.4 热身卡 4（下）：三维弥散场空间相干直觉（配图 133）

房间混响与环境噪声常从四面八方均匀涌来（各向同性弥散场），两麦间距 $d \ll \lambda$ 时低频噪声几乎同相。三维球面弥散场下，相距 $d$ 的两麦空间相干系数为：

$$
\Gamma_{\mathrm{3D}}(f) = \frac{\sin(2\pi f d / c)}{2\pi f d / c} = \operatorname{sinc}\!\left(\frac{2fd}{c}\right). \tag{0-10}
$$

在 Python 中 `np.sinc(u)` 已自带 $\pi$，直接写 `np.sinc(2 * f * d / c)`，不要多乘 `np.pi`。对照图 133 左右两子图（[原图](../figures/fig133_diffuse_coherence_sinc_j0.png)）：

![图133：三维球面 sinc 与二维圆柱 J0 弥散场空间相干对比](../figures/fig133_diffuse_coherence_sinc_j0.png)

- **`(a)` 空间相干（$d = 4\ \mathrm{cm}$）**：低频趋近 `1.0`（DSB 受限）；3D 球面 $\operatorname{sinc}$ 在 $2d/\lambda = 1$（$4.29\ \mathrm{kHz}$）首零过零，2D 圆柱 $J_0$ 首零提前至 $3.28\ \mathrm{kHz}$。
- **`(b)` 时延分布**：空间相干是时延概率密度 $p(\tau)$ 的傅里叶变换——3D 均匀盒对应 $\operatorname{sinc}$，2D 端射加重呈 U 形对应 $J_0$。证明见[M-12](../deep-dives/math-toolbox.md#card-m12)、[M-16](../deep-dives/math-toolbox.md#card-m16)；球谐专题见[第 14 章](14_spatial-wearable-arrays.md)与[附录 C §18.6](18_appendix-advanced-math.md#sec-18-6)。

---

<a name="sec-0-6"></a>

### 0.6 全书数学检索表与十六道基础练习

<a name="sec-0-6-1"></a>

#### 0.6.1 第 1～15 章与附录 A、B 数学依赖速查表

读后续章节遇到具体推导时，按下表直接定位到本章热身卡、[统一数学急救工具箱](../deep-dives/math-toolbox.md#card-m01)（`M-01`～`M-18`）或[附录 C](18_appendix-advanced-math.md)：

| 正文章节 | 核心算法主题 | 热身卡与急救工具箱直达（`M-01`～`M-18`） |
|---|---|---|
| [第 1 章](01_problem-definition.md) | 多麦增益、分贝与双耳线索 | [§0.1](#sec-0-1) 式(0-1)～式(0-3)；[M-01](../deep-dives/math-toolbox.md#card-m01)、[M-12](../deep-dives/math-toolbox.md#card-m12) |
| [第 2 章](02_basics-signal-model.md) | 导向矢量、STFT 与扩散着色 | [§0.2](#sec-0-2) 式(0-4)～式(0-8)；[§0.5.4](#sec-0-5-4) 式(0-10)；[M-01](../deep-dives/math-toolbox.md#card-m01)、[M-12](../deep-dives/math-toolbox.md#card-m12)、[M-14](../deep-dives/math-toolbox.md#card-m14) |
| [第 3 章](03_array-geometry.md) | 孔径、栅瓣与稀疏协同阵 | [§0.1.1](#sec-0-1-1)、[§0.2.2](#sec-0-2-2)；[M-03](../deep-dives/math-toolbox.md#card-m03)、[M-05](../deep-dives/math-toolbox.md#card-m05)、[M-07](../deep-dives/math-toolbox.md#card-m07)；[附录 C §18.3](18_appendix-advanced-math.md#sec-18-3) |
| [第 4 章](04_doa-estimation.md) | GCC/SRP、LM、MUSIC 与 CRLB | [§0.2.3](#sec-0-2-3)、[§0.3](#sec-0-3)；[M-02](../deep-dives/math-toolbox.md#card-m02)、[M-03](../deep-dives/math-toolbox.md#card-m03)、[M-09](../deep-dives/math-toolbox.md#card-m09)、[M-10](../deep-dives/math-toolbox.md#card-m10)、[M-16](../deep-dives/math-toolbox.md#card-m16) |
| [第 5 章](05_beamforming.md) | DSB、MVDR/LCMV、GSC 与球谐 | [§0.2.5](#sec-0-2-5)、[§0.3.2](#sec-0-3-2) 式(0-9)；[M-01](../deep-dives/math-toolbox.md#card-m01)、[M-06](../deep-dives/math-toolbox.md#card-m06)、[M-08](../deep-dives/math-toolbox.md#card-m08)、[M-11](../deep-dives/math-toolbox.md#card-m11)、[M-15](../deep-dives/math-toolbox.md#card-m15)、[M-16](../deep-dives/math-toolbox.md#card-m16) |
| [第 6 章](06_aec.md) | NLMS、PBFDAF、RLS 与 PBFDKF | [§0.2.3](#sec-0-2-3)；[M-04](../deep-dives/math-toolbox.md#card-m04)、[M-05](../deep-dives/math-toolbox.md#card-m05)、[M-08](../deep-dives/math-toolbox.md#card-m08)、[M-11](../deep-dives/math-toolbox.md#card-m11)、[M-14](../deep-dives/math-toolbox.md#card-m14) |
| [第 7 章](07_wpe-dereverberation.md) | 离线/在线 WPE 与 MINT | [M-04](../deep-dives/math-toolbox.md#card-m04)、[M-10](../deep-dives/math-toolbox.md#card-m10)、[M-11](../deep-dives/math-toolbox.md#card-m11)、[M-14](../deep-dives/math-toolbox.md#card-m14)、[M-15](../deep-dives/math-toolbox.md#card-m15) |
| [第 8 章](08_speech-separation.md) | AuxIVA、ILRMA、GSS 与 SI-SDR | [M-02](../deep-dives/math-toolbox.md#card-m02)、[M-08](../deep-dives/math-toolbox.md#card-m08)、[M-15](../deep-dives/math-toolbox.md#card-m15)、[M-17](../deep-dives/math-toolbox.md#card-m17)；[附录 C §18.5](18_appendix-advanced-math.md#sec-18-5) |
| [第 9 章](09_source-tracking.md) | 卡尔曼、PF、PHD 与关联门控 | [M-11](../deep-dives/math-toolbox.md#card-m11)、[M-13](../deep-dives/math-toolbox.md#card-m13)、[M-17](../deep-dives/math-toolbox.md#card-m17)、[M-18](../deep-dives/math-toolbox.md#card-m18) |
| [第 10 章](10_engineering-practice.md) | SRO、定点动态范围、WOLA 与 RTF | [§0.1.2](#sec-0-1-2)、[§0.2.4](#sec-0-2-4) 式(0-7)；[M-03](../deep-dives/math-toolbox.md#card-m03)、[M-14](../deep-dives/math-toolbox.md#card-m14) |
| [第 11 章](11_selection-guide.md) | 帕累托选型与统计置信验收 | [§0.2.1](#sec-0-2-1) 式(0-4)；[M-03](../deep-dives/math-toolbox.md#card-m03)、[M-15](../deep-dives/math-toolbox.md#card-m15)、[M-18](../deep-dives/math-toolbox.md#card-m18) |
| [第 12 章](12_acoustic-imaging.md) | 声学相机、DAMAS/NNLS 与 ANM | [M-07](../deep-dives/math-toolbox.md#card-m07)、[M-15](../deep-dives/math-toolbox.md#card-m15)；[附录 C §18.3–§18.4](18_appendix-advanced-math.md#sec-18-3) |
| [第 13 章](13_distributed-enhancement.md) | 分布式 DANSE、GEV 压缩与收敛 | [M-02](../deep-dives/math-toolbox.md#card-m02)、[M-06](../deep-dives/math-toolbox.md#card-m06)、[M-11](../deep-dives/math-toolbox.md#card-m11)、[M-18](../deep-dives/math-toolbox.md#card-m18) |
| [第 14 章](14_spatial-wearable-arrays.md) | FOA/HOA、头追旋转与 MagLS | [M-13](../deep-dives/math-toolbox.md#card-m13)、[M-15](../deep-dives/math-toolbox.md#card-m15)、[M-16](../deep-dives/math-toolbox.md#card-m16)；[附录 C §18.1、§18.6](18_appendix-advanced-math.md#sec-18-1) |
| [第 15 章](15_target-extraction-diarization.md) | 条件提取、距离气泡与 DER | [§0.2.1](#sec-0-2-1)；[M-02](../deep-dives/math-toolbox.md#card-m02)、[M-10](../deep-dives/math-toolbox.md#card-m10)、[M-17](../deep-dives/math-toolbox.md#card-m17) |
| [附录 A](16_appendix-symbols-math.md) / [B](17_appendix-guide.md) | 符号词典、有符号频轴与排障 | [§0.2.3](#sec-0-2-3)、[§0.3.3](#sec-0-3-3)；[M-03](../deep-dives/math-toolbox.md#card-m03)、[M-11](../deep-dives/math-toolbox.md#card-m11) |

<a name="sec-0-6-2"></a>

#### 0.6.2 经典数学与声学信号处理参考资料

支撑本章热身卡、[统一数学急救工具箱](../deep-dives/math-toolbox.md#card-m01)与[附录 C](18_appendix-advanced-math.md)的核心参考专著与原始文献包括：

- **矩阵分析与数值计算**：Horn & Johnson, *Matrix Analysis*（第 2 版，Cambridge, 2012）；Golub & Van Loan, *Matrix Computations*（第 4 版，Johns Hopkins, 2013）。
- **时频信号与复微积分**：Oppenheim & Schafer, *Discrete-Time Signal Processing*（第 3 版，Pearson, 2009）；Griffin & Lim, *IEEE TASSP* 32(2), 1984；Brandwood, *IEE Proc. F* 130(1), 1983（Wirtinger 复梯度阵列应用）。
- **复统计、估计与追踪**：Schreier & Scharf, *Statistical Signal Processing of Complex-Valued Data*（Cambridge, 2010）；Kay, *Fundamentals of Statistical Signal Processing: Estimation Theory*（Prentice Hall, 1993）；Bucy & Joseph, *Filtering for Stochastic Processes*（1968）。
- **空间声场与优化**：Williams, *Fourier Acoustics*（Academic Press, 1999）；Rafaely, *Fundamentals of Spherical Array Processing*（Springer, 2015）；Hunter & Lange, *A Tutorial on MM Algorithms*（2004）。

<a name="sec-0-6-3"></a>

#### 0.6.3 十六道可运行数学基础练习导览

以下十六道练习（`E00-01`～`E00-16`）无需在学第 1 章前做完，建议读到对应声学章节时挑题复算，或运行纯 NumPy CLI 核对结果（完整独立解答收录于卷三 [`solutions/exercises/ch00.md`](../solutions/exercises/ch00.md#e00-01)）：

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --list
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --exercise E00-11 --json
```

快速按章选做：第 1～2 章选 [E00-01](#e00-01)、[E00-03](#e00-03)～[E00-05](#e00-05)；第 3～7 章选 [E00-06](#e00-06)～[E00-09](#e00-09)、[E00-11](#e00-11)、[E00-13](#e00-13)～[E00-14](#e00-14)；标有 `[★★★ 专题深化]` 的 5 题（[E00-02](#e00-02)、[E00-10](#e00-10)、[E00-12](#e00-12)、[E00-15](#e00-15)、[E00-16](#e00-16)）配套[附录 C](18_appendix-advanced-math.md)按需选做。

<a id="e00-01"></a>

#### E00-01：球面/AES69 坐标变换、空间方向余弦与二阶菲涅耳球面波程差近似

**题目。** *初学分流提示：首遍学习第 1～2 章时，只需完成第（1）问里的本书坐标 $\vec p$、空间张角 $\gamma$ 与第（2）问全部菲涅耳计算；球谐与 AES69/SOFA 四系换算依赖[附录 C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1)，留待学习第 5、14 章时再回来补做即可。*

（1）给定本书平面阵坐标系方向 $\theta_{\mathrm{book}} = 30^\circ$、俯仰角 $\phi_{\mathrm{el}} = 45^\circ$、距离 $r = 1.5\ \mathrm{m}$，求对应的球谐逆时针方位角 $\alpha$、余纬角 $\vartheta$ 与 AES69/SOFA 球面坐标 $(\phi_{\mathrm{SOFA}}, \delta_{\mathrm{SOFA}})$。

再求本书三维笛卡尔坐标 $\vec p$ 与 AmbiX/SOFA 局部笛卡尔坐标 $\vec p_{\mathrm{AmbiX}}$，并用球面余弦定理求其与第二方向 $(\theta_2, \phi_{\mathrm{el},2}) = (-60^\circ, 0^\circ)$ 的空间张角 $\gamma$。

（2）在声速 $c = 343\ \mathrm{m/s}$、频率 $f = 3430\ \mathrm{Hz}$、线阵孔径 $D = 0.20\ \mathrm{m}$ 下，计算夫琅禾费远场边界 $r_{\mathrm{F}}$，并对比近场声源 $r = 0.50\ \mathrm{m}$、偏角 $\theta = 30^\circ$ 到右侧阵元 $x_m = +0.10\ \mathrm{m}$ 的精确程差、一阶平面波近似误差与二阶菲涅耳近似相位误差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-01">
<summary>查看思路提示与独立解答（卷三 · E00-01）</summary>

- **思考切入点**：先写出球坐标与笛卡尔方向余弦的映射，再用二阶泰勒展开比较球面波程差与远场平面波近似。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-01](../solutions/exercises/ch00.md#e00-01)
</details>

<a id="e00-02"></a>

#### E00-02：三维正交旋转矩阵 $\mathrm{SO}(3)$ 复合、逆变换保范性与刚体坐标映射 [★★★ 专题深化]

`[★★★ 专题深化]` 配套 [附录 C §18.1](18_appendix-advanced-math.md#sec-18-1)（支撑第 9、14 章刚体姿态变换；详见[附录 C §18.1.2](18_appendix-advanced-math.md#sec-18-1-2)）。

**题目。** 构造 [附录 C §18.1.2](18_appendix-advanced-math.md#sec-18-1-2) 式(18-2)基元旋转矩阵 $\mathbf R_z(90^\circ)$ 与 $\mathbf R_y(90^\circ)$：（1）显式计算复合矩阵 $\mathbf R_{zy} = \mathbf R_z(90^\circ)\mathbf R_y(90^\circ)$ 与 $\mathbf R_{yz} = \mathbf R_y(90^\circ)\mathbf R_z(90^\circ)$，比较两者对基向量 $\vec e_x = [1, 0, 0]^\top$ 的映射结果并求交换子 Frobenius 范数 $\|\mathbf R_{zy} - \mathbf R_{yz}\|_F$。

（2）对向量 $\vec v = [1, 2, 2]^\top$ 验证旋转保范性与转置逆还原 $\mathbf R_{zy}^\top(\mathbf R_{zy}\vec v) = \vec v$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-02">
<summary>查看思路提示与独立解答（卷三 · E00-02）</summary>

- **思考切入点**：先验证旋转矩阵的正交性与行列式条件，再检验不同顺序矩阵相乘是否可交换。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-02](../solutions/exercises/ch00.md#e00-02)
</details>

<a id="e00-03"></a>

#### E00-03：复相量合成、微秒级时延相位斜率与幅值/功率分贝换算

**题目。** （1）在 $f_0 = 1000\ \mathrm{Hz}$ 下计算直达单位相量与滞后 $\tau_q = 250\ \mu\mathrm{s}$ 及 $\tau_d = 500\ \mu\mathrm{s}$ 两路相量的合成模长与相位；（2）已知纯时延通道在 $\{500, 1500, 2500\}\ \mathrm{Hz}$ 处的解缠绕相位为 $\{-\pi/8, -3\pi/8, -5\pi/8\}\ \mathrm{rad}$，检验线性关系并反推群延迟 $\tau_0$；（3）核算 $M = 4$ 元阵列同相目标增益、不相关白噪声增益与净信噪比增益，并在分母能量相等时对比两帧功率比 $\{1, 99\}$ 的逐帧分贝均值与总能量分贝值。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-03">
<summary>查看思路提示与独立解答（卷三 · E00-03）</summary>

- **思考切入点**：先用欧拉公式把实信号映射为复相量，再区分幅度比 $20\log_{10}$ 与功率比 $10\log_{10}$ 的换算。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-03](../solutions/exercises/ch00.md#e00-03)
</details>

<a id="e00-04"></a>

#### E00-04：DFT 酉性帕塞瓦尔能量守恒、循环卷积混叠与补零线性卷积精确等价

**题目。** 给定 $x = [1, 2, -1, 0]^\top$ 与 $h = [1, 0.5, -0.5]^\top$：（1）求 $4$ 点 DFT $X[k]$ 并验证共轭对称性与式(0-6)帕塞瓦尔恒等式；（2）逐点手算 $6$ 点线性卷积真值，对比未补零 $N = 4$ 循环卷积的缠绕误差与补零 $N_{\mathrm{pad}} = 8$ FFT 卷积的最大绝对误差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-04">
<summary>查看思路提示与独立解答（卷三 · E00-04）</summary>

- **思考切入点**：先按式(0-6)写出标准 DFT 下的时频能量关系（含 $1/N$ 因子），再对比未补零循环卷绕与补零线性卷积的支撑长度。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-04](../solutions/exercises/ch00.md#e00-04)
</details>

<a id="e00-05"></a>

#### E00-05：汉宁窗与开方汉宁分析—合成窗的 COLA 重叠相加完美重建检验

**题目。** 对窗长 $N = 8$ 的周期型汉宁窗 $w_{\mathrm{Hann}}[r] = \frac{1}{2}\bigl(1 - \cos\frac{2\pi r}{8}\bigr)$（$r = 0, \ldots, 7$），使用 $32$ 点双音测试序列 $x[n] = \cos\!\left(\frac{2\pi\cdot 3n}{32}\right) + 0.5\sin\!\left(\frac{2\pi\cdot 7n}{32}\right)$（$n = 0, 1, \ldots, 31$）。

对比以下四种配置的稳定内部窗分母包络与重建最大绝对误差：（1）$50\%$ 重叠汉宁分析 + 矩形合成 OLA；（2）$50\%$ 重叠双端开方汉宁 WOLA；（3）未归一的 $50\%$ 重叠双端完整汉宁窗；（4）分母归一后的 $75\%$ 重叠双端完整汉宁窗。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-05">
<summary>查看思路提示与独立解答（卷三 · E00-05）</summary>

- **思考切入点**：先在单帧移周期内累加所有重叠窗函数（或分析—合成窗乘积），检验其和是否为常数。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-05](../solutions/exercises/ch00.md#e00-05)
</details>

<a id="e00-06"></a>

#### E00-06：复列空间正交投影算子 $\mathbf P_{\mathcal R(\mathbf A)}$、幂等厄米性与四基本子空间正交分解

**题目。** 给定满列秩复矩阵 $\mathbf A$ 与向量 $\vec b = [1, 0, \mathrm{j}]^\top$：

$$\mathbf A = \begin{bmatrix}1 & 0\\ \mathrm{j} & 1\\ 0 & -\mathrm{j}\end{bmatrix}.$$

求列空间投影矩阵 $\mathbf P_{\mathcal R(\mathbf A)}$、左零空间单位基向量 $\vec u_n \in \mathcal N(\mathbf A^H)$、正交分解 $\vec b = \vec b_\parallel + \vec b_\perp$，并核验幂等性、正交内积与勾股范数等式。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-06">
<summary>查看思路提示与独立解答（卷三 · E00-06）</summary>

- **思考切入点**：先由最小二乘正规方程构造列空间投影矩阵，再检验幂等性、厄米性与残差正交性。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-06](../solutions/exercises/ch00.md#e00-06)
</details>

<a id="e00-07"></a>

#### E00-07：奇异值分解二范数条件数、病态逆噪声放大与 Tikhonov 对角加载正则化

**题目。** 设 $\mathbf G = \mathbf U\operatorname{diag}(10.0, 0.01)$，右奇异阵 $\mathbf V = \mathbf I_2$，左奇异阵为：

$$\mathbf U = [\vec u_1, \vec u_2] = \frac{1}{\sqrt{2}}\begin{bmatrix}1 & 1\\ 1 & -1\end{bmatrix}.$$

取真值 $\vec x_{\mathrm{true}} = [1, 0]^\top$，观测混入沿弱左奇异向量的微扰 $\Delta\vec y = 0.10\vec u_2$（相对微扰 $1\%$）。求条件数 $\kappa_2(\mathbf G)$、无正则直接逆解误差，以及 Tikhonov 加载 $\varepsilon = 0.10$ 后的解与误差缩减倍数。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-07">
<summary>查看思路提示与独立解答（卷三 · E00-07）</summary>

- **思考切入点**：先由矩阵奇异值比值衡量病态程度，再观察对角加载如何抬升小奇异值并压低噪声放大。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-07](../solutions/exercises/ch00.md#e00-07)
</details>

<a id="e00-08"></a>

#### E00-08：Sherman–Morrison–Woodbury 矩阵求逆引理、秩一协方差递推与分块 Schur 补行列式

**题目。** *初学分流提示：首遍只需完成第（1）问的秩一 Woodbury 求逆与干扰零陷压缩比；第（2）问的分块 Schur 补行列式依赖[附录 C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2)，可留待进阶选读时再做。*

设 $\mathbf R = \mathbf I_3 + 2\vec u\vec u^H$，其中 $\vec u = [1, \mathrm{j}, -1]^\top$：（1）显式写出 $\mathbf R$，用[数学急救卡 M-04](../deep-dives/math-toolbox.md#card-m04)的秩一 Woodbury 公式手算逆矩阵 $\mathbf R^{-1}$ 及对干扰方向的模长压缩比 $\|\mathbf R^{-1}\vec u\|_2 / \|\vec u\|_2$。

（2）将 $\mathbf R$ 按左上 $2\times 2$ 子块 $\mathbf A_{11}$ 与右下标量 $a_{22}$ 分块，求 Schur 补 $S$ 并验证 [附录 C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2) 式(18-5)行列式恒等式 $\det\mathbf R = \det(\mathbf A_{11})\cdot S = 1 + 2\|\vec u\|_2^2$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-08">
<summary>查看思路提示与独立解答（卷三 · E00-08）</summary>

- **思考切入点**：先套用 Sherman–Morrison 秩一求逆公式对比直接求逆，再按分块矩阵消元写出 Schur 补。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-08](../solutions/exercises/ch00.md#e00-08)
</details>

<a id="e00-09"></a>

#### E00-09：厄米矩阵瑞利商极值、广义特征值问题（GEV）与白化合同联合对角化

**题目。** 给定目标秩一协方差 $\mathbf R_{ss} = \vec a\vec a^H$（$\vec a = [1, \mathrm{j}]^\top$）与对称相关噪声协方差：

$$\mathbf R_{nn} = \begin{bmatrix}2 & 1\\ 1 & 2\end{bmatrix}.$$

逐步手算 Cholesky 因子 $\mathbf L$、白化目标向量 $\mathbf L^{-1}\vec a$、广义特征值与联合对角化矩阵 $\boldsymbol{\Phi}$，并对比 GEV 最优信干噪比与未白化匹配滤波 $\vec w = \vec a$ 的增益。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-09">
<summary>查看思路提示与独立解答（卷三 · E00-09）</summary>

- **思考切入点**：先用噪声协方差 $\mathbf R_{nn}$ 的 Cholesky 因子 $\mathbf L$ 做预白化，将广义特征值问题化为白化目标向量 $\mathbf L^{-1}\vec a$ 上的标准厄米特征问题。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-09](../solutions/exercises/ch00.md#e00-09)
</details>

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

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-10">
<summary>查看思路提示与独立解答（卷三 · E00-10）</summary>

- **思考切入点**：先按列展开 $\operatorname{vec}(\mathbf A\mathbf X\mathbf B)$ 核对维度，再把对角协方差写成按列 Khatri–Rao 积的形式。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-10](../solutions/exercises/ch00.md#e00-10)
</details>

<a id="e00-11"></a>

#### E00-11：Wirtinger 共轭偏导数验证与复线性等式约束拉格朗日乘子法闭式求解 MVDR/LCMV

**题目。** 在三元阵列协方差 $\mathbf R = \mathbf I_3 + 2\vec a_{\mathrm{int}}\vec a_{\mathrm{int}}^H$ 下，设 $\vec a_{\mathrm{tar}} = [1, 1, 1]^\top$、$\vec a_{\mathrm{int}} = [1, \mathrm{j}, -1]^\top$。

（1）在测试点 $\vec w_0 = [0.4-\mathrm{j}0.2,\ -0.3+\mathrm{j}0.5,\ 0.2+\mathrm{j}0.1]^\top$ 与复微扰方向 $\delta\vec w = [0.3+\mathrm{j}0.4,\ -0.2+\mathrm{j}0.1,\ 0.5-\mathrm{j}0.3]^\top$ 处，用中心有限差分（步长 $\varepsilon = 10^{-6}$）验证[数学急救卡 M-08](../deep-dives/math-toolbox.md#card-m08)的 Wirtinger 共轭梯度 $\nabla_{\vec w^*}(\vec w^H\mathbf R\vec w) = \mathbf R\vec w$ 及方向导数。

（2）逐步手算单约束 MVDR 权重，以及取 $\mathbf C = [\vec a_{\mathrm{tar}}, \vec a_{\mathrm{int}}]$、$\vec f = [1, 0]^\top$ 时的双约束硬零陷 LCMV 权重，对比两者输出功率。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-11">
<summary>查看思路提示与独立解答（卷三 · E00-11）</summary>

- **思考切入点**：先沿微扰方向 $\delta\vec w$ 用中心有限差分核验方向导数 $2\operatorname{Re}\{\delta\vec w^H\nabla_{\vec w^*}J\}$，再令拉格朗日函数对 $\vec w^*$ 的共轭梯度为零。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-11](../solutions/exercises/ch00.md#e00-11)
</details>

<a id="e00-12"></a>

#### E00-12：非负最小二乘（NNLS）KKT 互补松弛条件检验与主化—最小化（MM）替代上界单调下降 [★★★ 专题深化]

`[★★★ 专题深化]` 配套 [附录 C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2) 与 [§18.4.4](18_appendix-advanced-math.md#sec-18-4-4)（支撑第 7、8、12 章非负与代理优化）。

**题目。** （1）给定矩阵 $\mathbf P$ 与右端 $\vec b = [1.0, -0.2]^\top$，对比无约束最小二乘解、朴素负值截断解 $\max(\vec q_{\mathrm{LS}}, \vec 0)$ 与真实 NNLS 解的目标值及式(18-9) KKT 条件；同时（2）给定观测矩阵 $\mathbf A$ 与由稀疏真值 $\vec x_{\mathrm{sp}} = [1.5, 0, -0.8]^\top$ 生成的无噪观测 $\vec y = \mathbf A\vec x_{\mathrm{sp}} = [1.74, -0.10]^\top$：

$$\begin{aligned}
\mathbf P &= \begin{bmatrix}1.0 & 0.5\\ 0.5 & 1.0\end{bmatrix},\\
\mathbf A &= \begin{bmatrix}1.0 & 0.6 & -0.3\\ 0.2 & 1.0 & 0.5\end{bmatrix}.
\end{aligned}$$

在第（2）问中，对目标 $J(\vec x) = \frac{1}{2}\|\mathbf A\vec x - \vec y\|_2^2 + 0.05\sum_{i=1}^3\sqrt{\lvert x_i\rvert^2 + 10^{-4}}$（$\delta = 10^{-2}$）从 $\vec x^{(0)} = \vec 0$ 出发手算第 $1$ 步 IRLS 迭代，并检验 $25$ 步 MM 迭代的替代上界性与单调下降性。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-12">
<summary>查看思路提示与独立解答（卷三 · E00-12）</summary>

- **思考切入点**：先对照非负约束检验互补松弛条件，再构造在当前点相切且全局居上的替代目标函数。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-12](../solutions/exercises/ch00.md#e00-12)
</details>

<a id="e00-13"></a>

#### E00-13：圆对称复高斯（Proper vs Improper）伪协方差判据、实频点例外与标量时延 CRLB

**题目。** （1）计算 $(\sigma_u^2, \sigma_v^2, \rho) = (0.5, 0.5, 0)$ 与 $(0.8, 0.2, 0.5)$ 两组零均值复随机变量的方差 $R_{zz}$ 与伪协方差 $C_{zz}$；（2）求单位方差实白噪声 $8$ 点酉 DFT 各频点的理论方差与伪协方差；（3）在 $f = 1000\ \mathrm{Hz}$、$\mathrm{SNR} = 10$、快拍数 $L = 25$ 下，写出联合 $2\times 2$ Fisher 信息矩阵并计算已知源初相与未知源初相下的双麦时延 CRLB 标准差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-13">
<summary>查看思路提示与独立解答（卷三 · E00-13）</summary>

- **思考切入点**：先分别计算方差 $\mathbb{E}[zz^*]$ 与伪协方差 $\mathbb{E}[zz]$ 以区分圆对称与实频点例外，再用分块舒尔补求 $2\times 2$ Fisher 信息矩阵的逆。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-13](../solutions/exercises/ch00.md#e00-13)
</details>

<a id="e00-14"></a>

#### E00-14：LMMSE 维纳—霍夫正交原理验证与线性高斯卡尔曼预测—新息—Joseph 协方差更新

**题目。** （1）设 $\vec x = \vec a s + \vec n$，其中 $\phi_s = 2.0$、$\vec a = [1, 1]^\top$，噪声协方差 $\mathbf R_{nn}$ 见下式；求维纳权重 $\vec w_{\mathrm{W}}$、最小均方误差 $\mathrm{MMSE}$，验证正交残差 $\mathbb{E}[e\vec x^H] = \vec 0^\top$ 及[数学急救卡 M-11](../deep-dives/math-toolbox.md#card-m11)的 MVDR 串联标量维纳后置恒等式：

$$\mathbf R_{nn} = \begin{bmatrix}1.0 & 0.5\\ 0.5 & 1.0\end{bmatrix},\qquad
\mathbf F = \begin{bmatrix}1 & 1\\ 0 & 1\end{bmatrix}.$$

（2）对匀速转移阵 $\mathbf F$、$\mathbf H = [1, 0]$、$\mathbf Q = \operatorname{diag}(0, 1)$、$R = 3.0$、初值 $\hat{\vec s}_{0|0} = [10, 2]^\top$、$\mathbf P_{0|0} = \operatorname{diag}(4, 1)$ 与观测 $z_1 = 13.5$，逐步手算单步卡尔曼预测、增益、后验状态与 Joseph 协方差矩阵。

再检验当增益偏离为 $\tilde{\mathbf K} = [0.75, 0.20]^\top$ 时，简写式 $(\mathbf I - \tilde{\mathbf K}\mathbf H)\mathbf P_{1|0}$ 的非对称畸变及其与真实 Joseph 协方差的 Frobenius 偏差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-14">
<summary>查看思路提示与独立解答（卷三 · E00-14）</summary>

- **思考切入点**：先用 Woodbury 引理把维纳权重拆成 MVDR 波束与标量增益之积，再在偏离增益 $\tilde{\mathbf K}$ 处对比简写协方差更新与 Joseph 形式的对称性。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-14](../solutions/exercises/ch00.md#e00-14)
</details>

<a id="e00-15"></a>

#### E00-15：置换不变代价矩阵、贪心局部指派次优反例与匈牙利二分图全局最优指派 [★★★ 专题深化]

`[★★★ 专题深化]` 配套 [附录 C §18.5.3](18_appendix-advanced-math.md#sec-18-5-3)（支撑第 8、9、15 章多说话人置换与数据关联）。

**题目。** 给定 $3\times 3$ 代价矩阵 $\mathbf C$（统一采用 1-based 数学行列编号 $1, 2, 3$）：

$$\mathbf C = \begin{bmatrix}1 & 2 & 9\\ 2 & 9 & 9\\ 9 & 3 & 4\end{bmatrix}.$$

分别计算局部最小贪心指派与匈牙利全局最优指派的映射关系和总代价，逐步构造线性规划对偶势向量 $(\vec u, \vec v)$ 验证式(18-15)零对偶间隙，并检验按行列同步重排 $[3, 1, 2]$（对应 0-based `[2, 0, 1]`）下的置换不变性。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-15">
<summary>查看思路提示与独立解答（卷三 · E00-15）</summary>

- **思考切入点**：先列出全部合法排列的代价总和，再对比局部贪心选择与全局最小权二分图匹配的差异。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-15](../solutions/exercises/ch00.md#e00-15)
</details>

<a id="e00-16"></a>

#### E00-16：柱/球贝塞尔函数递推、奇次 Legendre 多项式区间正交解耦与球谐函数加法定理检验 [★★★ 专题深化]

**题目。** 配套[附录 C §18.6](18_appendix-advanced-math.md#sec-18-6)（支撑 §5.8 与第 14 章球谐空间音频），依次完成三项数值检验：

1. 计算 $x = 2.0$ 处的 $J_0(2), J_1(2), J_2(2)$ 验证三项递推式(18-17)，并在 $\kappa r = 1.8,\ \alpha - \alpha_s = 0.65\ \mathrm{rad}$ 处检验截断阶数 $\lvert m\rvert \le 18$ 的式(18-18) Jacobi–Anger 展开精度；
2. 在开球首个零陷频率 $\kappa R = \pi$ 处由 $j_0'(x), y_0'(x)$ 核验球贝塞尔朗斯基恒等式，对比开球与刚性球零阶径向模态幅值 $\lvert b_0(\pi)\rvert$；
3. 用 $5$ 点高斯—勒让德求积检验 $0$～$3$ 阶 Legendre 多项式在 $[-1, 1]$ 上的正交性及 $P_3(-0.6) + P_3(0.6) = 0$，并在 $(\vartheta_1, \alpha_1) = (0.70, 0.45)\ \mathrm{rad}$ 与 $(\vartheta_2, \alpha_2) = (1.25, -0.85)\ \mathrm{rad}$ 上检验 $0$～$3$ 阶复球谐加法定理式(18-21)。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch00.md#e00-16">
<summary>查看思路提示与独立解答（卷三 · E00-16）</summary>

- **思考切入点**：先利用递推关系与区间正交性化简积分项，再代入球谐函数加法定理核验夹角依赖。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch00.md#e00-16](../solutions/exercises/ch00.md#e00-16)
</details>

> 📄 本篇信息：配图 4 张（图 84、图 129、图 131、图 133） ｜ [回导读](00_overview.md) ｜ [下一篇：第 1 章 问题定义](01_problem-definition.md) ｜ [统一数学急救工具箱](../deep-dives/math-toolbox.md#card-m01)
