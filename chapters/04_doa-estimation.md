🌐 **简体中文** ｜ [English](../chapters_en/04_doa-estimation.md)

> 第 4 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 3 章](03_array-geometry.md) ｜ 下一篇：[第 5 章](05_beamforming.md)

---

## 4. 声源定位（波达方向，Direction of Arrival，DOA）

声源定位在工程上先要区分“找方向”和“定坐标”两件事。波达方向（Direction of Arrival，DOA）只给出声源相对阵列的角度，远场平面波模型就能支撑；完整的空间位置还包含声源到阵列的距离，通常依赖近场球面波曲率或多组分布式基线交会。

本章从双麦克风互相关时差切入，逐步推到多麦网格扫描、几何方程解算与近场失配、自适应空间谱、子空间分解与源数估计，再过渡到稀疏重构、学习式定位与理论精度下界。

第一次读本章，可以先在[§4.2](#sec-4-2)用图 12 核对三个量：哪支麦先收到、两路差多少采样间隔、换算出的方向在哪一侧。接着读[§4.3](#sec-4-3)，看多对麦克风如何一起挑选位置。需要区分同时说话的声源时，再读[§4.6](#sec-4-6)的子空间方法和源数估计。

| 缩写 | 中文与英文全称 | 本章中的作用 |
|---|---|---|
| TDOA | 到达时间差，Time Difference of Arrival | 同一个声源到达两只麦克风的相对时间差 |
| GCC / PHAT | 广义互相关，Generalized Cross-Correlation；相位变换，Phase Transform | 在频域对互谱加权再作逆变换，从峰值提取时差 |
| SRP | 可控响应功率，Steered Response Power | 按候选几何位置汇总多组麦克风对的互相关响应 |
| ULA / UCA | 均匀线阵，Uniform Linear Array；均匀圆阵，Uniform Circular Array | 两类基准几何阵列模型 |
| MUSIC | 多重信号分类，Multiple Signal Classification | 检验候选导向矢量与观测噪声子空间的正交性 |
| ESPRIT | 旋转不变子空间估计，Estimation of Signal Parameters via Rotational Invariance Techniques | 利用平移或相位模式不变性闭式求解多个声源方向 |
| MVDR | 最小方差无失真响应，Minimum Variance Distortionless Response | 约束候选方向增益为 1 并最小化阵列总输出功率 |
| DRR / RIR | 直达混响比，Direct-to-Reverberant Ratio；房间脉冲响应，Room Impulse Response | 分别描述直达声与反射声的能量比，以及房间声学传播响应 |
| DFT / IDFT | 离散傅里叶变换，Discrete Fourier Transform；逆离散傅里叶变换，Inverse DFT | FFT（Fast Fourier Transform）与 IFFT 是快速计算它们的算法 |
| STFT | 短时傅里叶变换，Short-Time Fourier Transform | 把时域多通道波形切分为逐频点、逐时间帧的复数相量观测 |

本章统一把列向量记为带箭头的 $\vec a,\vec w,\vec x$，矩阵记为大写正粗体 $\mathbf A,\mathbf I$，空间协方差矩阵采用双下标 $\mathbf R_{xx},\mathbf R_{ss},\mathbf R_{nn}$；有限快拍的样本估计加帽记作 $\hat{\mathbf R}_{xx}$，以区别于标量互相关函数 $R_{x_1x_2}(\tau)$ 与整数滞后相关序列 $R[l]$。

此外，矩阵的复共轭转置记为 $^H$，实转置记为 $^\top$，虚数单位记为正体 $\mathrm{j}$，数学期望记为 $\mathbb{E}[\cdot]$；$M$ 表示麦克风通道数，$K$ 表示声源数；全章特征值默认按**降序** $\lambda_1\ge\lambda_2\ge\cdots\ge\lambda_M$ 排列。涉及快拍统计、厄米矩阵特征分解和复向量求导时，可随时对照[第 0 章数学基础](00_math-foundations.md#sec-0-6)与[附录 A 的数学工具](16_appendix-symbols-math.md)。

<a name="sec-4-1"></a>

### 4.1 总览：四大类思路

```
声源定位算法
├── 两阶段法：先从一对或多对麦克风估计到达时差，再按几何关系解位置（§4.2、§4.4）
│     └── 例：GCC-PHAT 估时差，再用多麦对几何方程与近场模型解算
├── 空间扫描：逐一检查候选方向或位置，取响应最大的点（§4.3、§4.5）
│     └── 例：SRP-PHAT、Bartlett、Capon
├── 子空间法：比较候选方向与观测数据中信号、噪声子空间的关系（§4.6）
│     └── 例：MUSIC、root-MUSIC、ESPRIT、宽带聚焦与 AIC/MDL 源数估计
└── 稀疏与学习方法：利用少数活动方向或带方向标签的数据（§4.7）
      └── 例：LASSO/SBL、原子范数、神经 SELD；需要检查先验或训练条件
```

为了在进入公式前先建立对“空间谱”的视觉直觉，图 11 在同一个双源窄带场景中并排画出 Bartlett、Capon 与 MUSIC 三种代表谱。场景设两个真源位于 $-20^\circ$ 和 $30^\circ$，相隔 $50^\circ$；阵列为 $M=8$ 元半波长间距均匀线阵，单阵元总信号功率相对白噪声功率的输入信噪比为 $20\ \mathrm{dB}$，以 $400$ 个独立快拍估计样本协方差 $\hat{\mathbf R}_{xx}$。

其中 Capon 施加了微小的**对角加载**（在样本协方差矩阵主对角线上加上一丁点等效白噪声底，防止有限快拍下求逆失稳，详见 §4.5）：本图采用无量纲相对对角加载 $\alpha_{\mathrm{dl}}=10^{-6}$，即令 $\varepsilon_{\mathrm{rel}}=\alpha_{\mathrm{dl}}\operatorname{tr}(\hat{\mathbf R}_{xx})/M$，以 $\hat{\mathbf R}_{xx}+\varepsilon_{\mathrm{rel}}\mathbf I$ 参与线性求解；MUSIC 则直接传入真实源数 $K=2$。

图 11 刻意采用 $50^\circ$ 大角间隔、自由场无混响与高信噪比，目的只是看清三类谱的典型几何轮廓。进入真实混响房间或两个声源靠得很近时，谱峰展宽与融合会显著加剧；近距双源的分辨成功率测试将在 [§4.8.1](#sec-4-8-1) 用重复抽样实验单独检验。

![图11 DOA 空间谱估计对比](../figures/fig11_doa_spectrum.png)

读图 11 时，先分清上下两个子图的纵轴物理含义，不要跨子图比较峰值的绝对高度：

- **图 11(a) 波束扫描类空间谱**：横轴为候选方位角（$-90^\circ$～$90^\circ$），纵轴为按各自最大值归一化后的输出功率（单位 dB），两条竖向灰虚线与顶部倒三角标出 $-20^\circ$ 与 $30^\circ$ 真源方位。蓝色实线 Bartlett 谱是常规延迟求和波束在各方向的平均输出功率，受 $8$ 元线阵孔径限制，两个主瓣较宽，在两峰之间及外侧留下约 $-12$～$-18\ \mathrm{dB}$ 的旁瓣起伏。红色虚线 Capon/MVDR 谱在保持候选方向单位增益的同时自适应压低其余方向泄漏，主峰明显收窄，非声源方向的背景也压低到约 $-26\ \mathrm{dB}$。
- **图 11(b) MUSIC 伪谱**：纵轴画的是候选导向矢量向噪声子空间投影能量倒数的对数，同样按自身峰值归一到 $0\ \mathrm{dB}$。绿色实线在 $-20^\circ$ 与 $30^\circ$ 处形成极细的针状尖峰，这是因为理想模型下真实导向矢量与噪声子空间正交，投影残差分母趋近于零。

把两张子图对照起来看：无加载时，Capon 纵轴度量候选方向滤波后的物理输出功率（单位 dB；带加载分数还包含正则代价，详见 §4.5）；而 MUSIC 伪谱峰高只反映正交吻合程度，不反映物理声源功率强弱。

工程中也不宜单靠数谱峰个数来确定声源数：强旁瓣、相干反射或少快拍扰动都可能制造假峰，或把双峰融成单峰。MUSIC 与 ESPRIT 在定位前都需要先估计独立信号维数 $K<M$，[§4.6.5](#sec-4-6-5) 将系统推导特征值间隙、AIC 与 MDL 源数估计准则；而双通道互相关时延估计则不需要预设源数。下面先从最基础的两只麦克风讲起。

<a name="sec-4-2"></a>

### 4.2 GCC-PHAT：“对齐两段录音，找最吻合的错位”

#### 时延符号与时频两种计算

推导时延前，先把几何坐标和正负号钉牢。本章沿用[第 2 章 §2.1～§2.3](02_basics-signal-model.md#sec-2-1) 的全书约定：双麦沿 $x$ 轴放置，麦克风 1 位于原点 $x=0$，麦克风 2 位于正向 $x=d>0$。正文推导采用 $1$ 起点编号 $m=1,\dots,M$，线阵坐标为 $(m-1)d$，与第 3 章及代码练习中的 $0$ 起点编号 $m'=0,\dots,M-1$ 通过平移 $m'=m-1$ 一一对应。

以垂直于连线的正横方向（broadside，$+y$ 轴）为 $0^\circ$，朝麦克风 2（$+x$ 侧）偏转为正角 $\theta>0$。记 $\vec u$ 为从阵列指向声源的单位方向向量，则平面波沿 $-\vec u$ 方向传播，到达第 $i$ 只与第 $j$ 只麦克风的时间差定义为 $\tau_{ij}=t_i-t_j$。

在傅里叶前向核 $e^{-\mathrm{j}2\pi ft}$ 下，以麦克风 1 为参考的相对传播时延与窄带导向矢量第 $m$ 分量分别为

$$\begin{aligned}
\tau_{m1}&=-\frac{(\vec r_m-\vec r_1)^\top\vec u}{c},\\
a_m(f,\theta)&=e^{-\mathrm{j}2\pi f\tau_{m1}}
=e^{+\mathrm{j}2\pi f(\vec r_m-\vec r_1)^\top\vec u/c}.
\end{aligned}$$

当声源位于正角一侧（$\theta>0$）时，声波先到达靠右的麦克风 2、后到达靠左的麦克风 1，因此 $t_1>t_2$，对应 $\tau_{21}=t_2-t_1<0$、$\tau_{12}=t_1-t_2>0$。用一句话记牢物理图景：**$\tau_{12}>0$ 表示“声音到麦 1 比到麦 2 晚”**，理想无噪连续波形满足 $x_1(t)=x_2(t-\tau_{12})$。

怎样从两段录音里找出这个错位量？最直观的做法是把第二路离散序列 $x_2[n]$ 左右平移整数个采样点 $l$，每挪一格就和第一路 $x_1[n]$ 逐点相乘再累加，看停在哪一格时两条波形咬合得最紧：

$$\begin{aligned}
R[l]&=\sum_n x_1[n]x_2[n-l],\\
\hat\tau_{12}&=\frac{\arg\max_l R[l]}{f_s}.
\end{aligned}\tag{4-1}$$

式(4-1)中，整数滞后 $l$ 的单位是采样点，除以采样率 $f_s$ 后换算为秒。当 $x_2[n-l]$ 把先到的 $x_2$ 往右推迟 $l>0$ 格并恰好与晚到的 $x_1[n]$ 对齐时，$R[l]$ 在正滞后 $l>0$ 处达到最大，与 $\tau_{12}>0$ 的定义完全吻合。

与[第 0 章 §0.2](00_math-foundations.md#sec-0-2)及[附录 A](16_appendix-symbols-math.md)保持一致，若输入为复数基带序列，时域互相关的第二项须取复共轭 $x_2^*[n-l]$。需要注意复相关结果本身是复数：例如 $x_1=[0,\mathrm{j}]$、$x_2=[1,0]$ 在 $l=+1$ 处的复相关值为 $\mathrm{j}$，直接取实部会把真峰抹成 $0$。两路实音频且通道极性一致时，可按式(4-1)搜索有符号实相关最大值；若两路之间有未知的恒定相位差，可按模长 $|R[l]|$ 选峰。

直接在时域对长度为 $N$ 的两段序列遍历全部滞后，需要 $O(N^2)$ 次乘加运算。借助傅里叶变换的相关定理，时域滑动乘加等价于频域逐频点计算互功率谱 $X_1(f)X_2^*(f)$（先对第二路频谱取共轭，再与第一路相乘）后做一次逆变换；再在互谱前乘上频域加权函数 $\Phi(f)$，就得到广义互相关（GCC）框架：

$$\begin{aligned}
G_\Phi(f)&=\Phi(f)X_1(f)X_2^*(f),\\
R_{x_1x_2}(\tau)&=\int_{-\infty}^{\infty}G_\Phi(f)
e^{+\mathrm{j}2\pi f\tau}\,\mathrm{d}f,\\
\hat\tau_{12}&=\arg\max_\tau R_{x_1x_2}(\tau).
\end{aligned}\tag{4-2}$$

式(4-2)写成连续频率积分是为了看清对称性：当实信号频谱与实偶权重 $\Phi(f)=\Phi(-f)$ 满足共轭对称 $G_\Phi(-f)=G_\Phi^*(f)$ 时，正负频率虚部精确对消，逆变换给出实值互相关曲线 $R_{x_1x_2}(\tau)$。

为什么相位里恰好装着时延？把理想纯延迟关系 $x_1(t)=x_2(t-\tau_0)$ 变换到频域，有 $X_1(f)=X_2(f)e^{-\mathrm{j}2\pi f\tau_0}$，代入互谱得

$$X_1(f)X_2^*(f)=|X_2(f)|^2\,e^{-\mathrm{j}2\pi f\tau_0}.$$

可以看到，互谱相位 $\angle\{X_1(f)X_2^*(f)\}=-2\pi f\tau_0$ 是一条过原点的直线，对频率 $f$ 的斜率恰为 $-2\pi\tau_0$。例如当 $\tau_0=58.3\ \mu\mathrm{s}$ 时，$1\ \mathrm{kHz}$ 与 $2\ \mathrm{kHz}$ 处的互谱相位分别约为 $-0.366\ \mathrm{rad}$ 与 $-0.733\ \mathrm{rad}$。当式(4-2)的逆变换扫描到 $\tau=\tau_0$ 时，核因子 $e^{+\mathrm{j}2\pi f\tau_0}$ 把这条负斜率相位全部扳平为 $0\ \mathrm{rad}$，所有频点同相叠加打出主峰。

真实语音的能量集中在低频共振峰处：普通互相关（$\Phi(f)=1$）保留了声源自身的功率谱包络 $|X_2(f)|^2$，逆变换后给出平移的源自相关函数 $R_{x_2x_2}(\tau-\tau_0)$，会把相关主峰拉宽。**相位变换（PHAT）**取 $\Phi(f)=1/|X_1(f)X_2^*(f)|$，把带内 $[-B,B]$ 的互谱幅度拉平为单位模长 $e^{-\mathrm{j}2\pi f\tau_0}$，让每个有效频点平等投票（下式采用归一化 $\operatorname{sinc}(u)=\frac{\sin(\pi u)}{\pi u}$）：

$$\begin{aligned}
R^{\mathrm{CC}}_{x_1x_2}(\tau)
&=\mathcal F^{-1}\!\big\{|X_2(f)|^2 e^{-\mathrm{j}2\pi f\tau_0}\big\}\\
&=R_{x_2x_2}(\tau-\tau_0),\\
R^{\mathrm{PHAT}}_{x_1x_2}(\tau)
&=\int_{-B}^{B} e^{+\mathrm{j}2\pi f(\tau-\tau_0)}\,\mathrm{d}f\\
&=2B\operatorname{sinc}\!\big(2B(\tau-\tau_0)\big)
\xrightarrow{B\to\infty}\delta(\tau-\tau_0).
\end{aligned}$$

在上述单径模型中，带宽越宽，PHAT 的主峰越窄。理想 PHAT 将语音和噪声的非零单帧互谱同样归一到单位模长，即 $Q=V_1V_2^*/|V_1V_2^*|$。即使总体噪声互谱为零，逐帧归一化之后的平均复权重也可能非零。例如取 $V_2=e^{\mathrm{j}\Theta}$，$\Theta$ 在 $[0,2\pi)$ 均匀分布，$V_1$ 以 $3/4$ 的概率取 $V_2$、以 $1/4$ 的概率取 $-3V_2$，且选择独立于 $\Theta$。两路均为零均值，$\mathbb E[V_1V_2^*]=0$，但 $\mathbb E[Q]=1/2$。若跨通道相干的干扰占优，PHAT 也可能在干扰时延形成主峰。分母门限或频带筛选可限制弱频点的影响。

**离散 `ifft` 的补零与正负滞后索引**。$N_{\mathrm{fft}}$ 点 DFT/IDFT 计算的是同周期的圆周互相关。对长度分别为 $N_1$ 和 $N_2$ 的有限序列做普通互相关，取 $N_{\mathrm{fft}}\ge N_1+N_2-1$ 可防止正负滞后回绕重叠。工程上通常取不小于该值的 $2$ 的整数次幂，计算量为 $O(N_{\mathrm{fft}}\log N_{\mathrm{fft}})$。

实信号的单边谱使用 `rfft`，频率由 `np.fft.rfftfreq(Nfft, 1/fs)` 给出。双边谱使用 `fft`，频率用 `np.fft.fftfreq(Nfft, 1/fs)`。偶数长度的奈奎斯特频点在两种接口中分别标记为 $+f_s/2$ 和 $-f_s/2$，对应同一个离散频点。单边谱用 `c = np.fft.irfft(G, n=Nfft)`，完整双边谱用 `c = np.fft.ifft(G)`。实输入且加权保留共轭对称时，可取 `.real` 去掉舍入产生的虚部。复数输入须保留复数。所得数组的正负滞后分布在两端：

- **非负滞后在数组头部**：下标 $m=0,1,\ldots,N_1-1$ 直接对应整数滞后 $l=0,+1,\ldots,+(N_1-1)$（麦 1 晚到或同时到达）；
- **负滞后卷绕在数组尾部**：负整数滞后 $l=-(N_2-1),\ldots,-2,-1$（麦 1 比麦 2 早到）在模 $N_{\mathrm{fft}}$ 下落在数组末尾 $m=N_{\mathrm{fft}}-(N_2-1),\ldots,N_{\mathrm{fft}}-1$；
- **重排与孔径裁剪**：把尾部切片 `c[Nfft - (N2 - 1):]` 拼到头部切片 `c[:N1]` 之前。第 2 路只有一个样本时，尾部切片为空。得到的轴按 $l=-(N_2-1),\ldots,+(N_1-1)$ 排列。用于双麦定位时，再把候选滞后限制在物理区间 $|l|/f_s\le d/c$。

对 $\Phi(f)=1$ 的普通互相关，上述重排覆盖线性相关的全部非零区间，补零后的结果与式(4-1)只差浮点舍入误差。PHAT 的归一化会改变这一性质。本书 `gcc_phat` 在同一个滞后区间内搜峰，但加权后的周期序列可能在区间之外仍有非零值，增加 $N_{\mathrm{fft}}$ 也会改变保留滞后的取值。

例如 $x_1=[1,1]$、$x_2=[1]$ 的普通互相关在滞后 $0,1$ 均为 $1$，保留非零互谱的相位并把零值置零后，取 $N_{\mathrm{fft}}=2$ 得 $[0.5,0.5]$，取 $N_{\mathrm{fft}}=4$ 则在同一滞后处得到约 $[0.6036,0.6036]$。对比 PHAT 实现时，记清 FFT 长度、加权规则和峰值搜索区间。

![图28 时域滑动乘加等于频域共轭乘加IFFT](../figures/fig28_gcc_two_ways.png)

图 28 用 $\Phi(f)=1$ 的未加权互相关把“补零 + 频域共轭乘 + 尾部重排”完整演练了一遍：

- **图 28(a) 输入信号**：横轴为采样点 $n$（展示前 $36$ 点），两条序列全长均为 $N_1=N_2=128$ 点；蓝色圆点线 $x_2[n]$ 先到达，红色方块线 $x_1[n]$ 在开头补 $4$ 个零，实现严格晚到 $4$ 个采样点。
- **图 28(b) 时域直接求和**：横轴换算为毫秒滞后（$16\ \mathrm{kHz}$ 下 $4$ 点对应 $+0.25\ \mathrm{ms}$），纵轴为归一化互相关值；蓝色针状图按式(4-1)逐点乘加，红色虚线标出 $+4$ 点处的峰值 $1.0$。
- **图 28(c) 零填充互谱幅度**：线性互相关最短需要 $128+128-1=255$ 点，因此取 $N_{\mathrm{fft}}=256$ 点补零 FFT，画出单边频率 $0$～$4\ \mathrm{kHz}$ 上的归一化互谱模 $|X_1[k]X_2^*[k]|$。
- **图 28(d) FFT 逆变换重排结果**：对 $256$ 点互谱执行 `ifft` 并把负滞后尾部移到左侧后，红色实线在 `lag = 4` 处准确命中黑色三角峰值；右下角绿框标出它与图(b)时域直接求和的最大绝对差仅为 $3.55\times 10^{-15}$，属于双精度舍入误差量级。

#### 8 点脉冲手算：时域与频域结果一致

为了亲手验证共轭位置和正负号完全一致，下面用一组 $N=8$ 点的极简单脉冲序列同时走一遍时域式(4-1)和频域 DFT/IDFT，全程统一用整数滞后记号 $R[l]$。

**输入与口径**：取序列长度 $N=8$（采样下标 $n=0,1,\ldots,7$），令

- $x_1=[0,0,3,0,0,0,0,0]$，非零脉冲 $3$ 落在 $n=2$，表示麦 1 比麦 2 晚到 $2$ 个采样点；
- $x_2=[2,0,0,0,0,0,0,0]$，非零脉冲 $2$ 落在 $n=0$。

线性互相关按式(4-1)定义为 $R[l]=\sum_{n=0}^{7}x_1[n]x_2[n-l]$，下标越界处按 $0$ 处理。一般而言，两段长度 $8$ 的序列做完整线性互相关需补零至 $8+8-1=15$ 点以上；但在本例考察的 $l=0,1,2$ 三点处，非零项读取的下标 $2-l\in\{2,1,0\}$ 全部落在 $0\ldots 7$ 内部，没有发生边界卷绕，因此 $8$ 点 DFT/IDFT 在这三点处与线性互相关精确相等。

**第一步：时域逐点代入**。因为 $x_1[n]$ 只在 $n=2$ 处取非零值 $3$，求和号退化为单项 $R[l]=3\,x_2[2-l]$：

| 试探滞后 $l$（采样点） | 读取的 $x_2$ 下标 $2-l$ | 代入乘积 | 互相关值 $R[l]$ |
|---:|---:|---|---:|
| $0$ | $2$ | $3\times 0$ | $0$ |
| $1$ | $1$ | $3\times 0$ | $0$ |
| $2$ | $0$ | $3\times 2$ | $6$ |

最大值出现在 $\hat l=+2$（$R[2]=6$），正确指示 $x_1$ 比 $x_2$ 晚到 $2$ 个采样点。

**第二步：频域 DFT 共轭相乘再作 IDFT**。记 $8$ 点旋转因子 $W_8=e^{-\mathrm{j}2\pi/8}$，DFT 为 $X[k]=\sum_{n=0}^{7}x[n]W_8^{kn}$（$k=0,\ldots,7$）。$x_2[n]$ 只有 $n=0$ 项非零，所以 $X_2[k]=2$ 对所有频点恒为常数 $2$；$x_1[n]$ 只有 $n=2$ 项非零，因此 $X_1[k]=3W_8^{2k}=3e^{-\mathrm{j}\pi k/2}$。把 $8$ 个频点逐项排开：

$$\begin{aligned}
X_1&=[3,-3\mathrm{j},-3,3\mathrm{j},
3,-3\mathrm{j},-3,3\mathrm{j}],\\
X_2^*&=[2,2,2,2,2,2,2,2],\\
G[k]&=X_1[k]X_2^*[k]\\
&=[6,-6\mathrm{j},-6,6\mathrm{j},
6,-6\mathrm{j},-6,6\mathrm{j}].
\end{aligned}$$

接着记逆变换核 $E_l[k]=e^{+\mathrm{j}2\pi kl/8}$，按 $8$ 点 IDFT 公式 $r[l]=\frac{1}{8}\sum_{k=0}^{7}G[k]E_l[k]$ 逐个检验 $l=0,1,2$：

1. $l=0$ 时，$8$ 项之和 $(6-6\mathrm{j}-6+6\mathrm{j})\times 2=0$，正负实部与虚部成对抵消，故 $r[0]=0=R[0]$；
2. $l=1$ 时，乘积 $G[k]E_1[k]=6e^{-\mathrm{j}\pi k/2}e^{+\mathrm{j}\pi k/4}=6(e^{-\mathrm{j}\pi/4})^k$，$k=0,\ldots,7$ 恰好绕单位圆走完一整圈等比级数，和为零，故 $r[1]=0=R[1]$；
3. $l=2$ 时，乘积 $G[k]E_2[k]=6e^{-\mathrm{j}\pi k/2}e^{+\mathrm{j}\pi k/2}=6$，逆变换核把每个频点的延迟相位全部抵消，$8$ 个实数 $6$ 同相相加得 $r[2]=48/8=6=R[2]$。

**最终结果与边界说明**：时域滑动与频域逆变换在 $l=0,1,2$ 处给出完全一致的 $0,0,6$，峰值位置同为 $\hat l=+2$。若在本例上继续施加理想 PHAT 归一化，由于单脉冲互谱模 $|G[k]|=6$ 在全部频点本来就平坦，归一化只把 $l=2$ 处的峰值从 $6$ 缩放到 $1$，其余格点仍为 $0$。只有当声源频谱高低起伏较大（例如低频重、高频弱的语音）时，PHAT 拉平谱包络、锐化相关主峰的作用才会显现出来。

#### 频谱加权、弱频点保护与通道极性

在广义互相关式(4-2)中，更换频域权重 $\Phi(f)$ 就衍生出不同的经典时延估计器。读表前先认清三个频域二阶统计量：**自功率谱** $G_{11}(f)=\mathbb{E}[|X_1(f)|^2]$、$G_{22}(f)=\mathbb{E}[|X_2(f)|^2]$ 分别刻画两通道各自在频点 $f$ 的平均功率，**互功率谱** $G_{12}(f)=\mathbb{E}[X_1(f)X_2^*(f)]$ 刻画跨通道复相关性（加帽 $\hat G_{ij}$ 表示多帧样本估计）。

将互谱模方除以两自谱之积，便得到无量纲的**模平方相干度** $|\gamma_{12}(f)|^2=|G_{12}(f)|^2/[G_{11}(f)G_{22}(f)]\in[0,1]$：在两路功率均为正的频点，无噪单源的总体相干度为 $1$，互谱为零的纯噪声总体相干度为 $0$。有限帧估计会波动；源与噪声、噪声通道之间的两类相关性见[第 2 章 §2.5.2](02_basics-signal-model.md#sec-2-5-2)。下表对比五种经典权重的统计动机与工程取舍，系统推导见 [Knapp 与 Carter, *IEEE TASSP*, 1976](https://doi.org/10.1109/TASSP.1976.1162830)：

| 加权名称 | 频域权重 $\Phi(f)$ | 设计动机与适用边界 |
|---|---|---|
| 普通互相关（CC） | $1$ | 不改频谱幅度；在平稳加性白噪声且源谱平坦时稳健，但源谱集中在窄带或共振峰时主峰明显展宽 |
| Roth 处理器 | $1/(\hat G_{11}(f)+\varepsilon)$ | 用通道 1 平滑自功率谱做逆滤波；在 $G_{12}=X_1X_2^*$ 约定下无噪且忽略地板时得 $G_{12}/G_{11}=H_{21}^*$，逆变换为通道 1 到 2 响应的共轭时反形式 |
| 平滑相干变换（SCOT） | $1/\sqrt{\hat G_{11}(f)\hat G_{22}(f)}$ | 用两路平滑自功率谱的几何均值作对称白化；需写明 $\hat G_{11},\hat G_{22}$ 采用帧间递推还是 Welch 平均 |
| **相位变换（PHAT）** | $1/(\lvert X_1(f)X_2^*(f)\rvert+\varepsilon)$ | 压低互谱幅度起伏，保留各频点的互谱相位；低信噪比弱频点相位不可靠，需配下限保护 |
| 最大似然加权（ML / Hannan–Thomson） | $\dfrac{\lvert\gamma_{12}(f)\rvert^2}{\lvert G_{12}(f)\rvert\,(1-\lvert\gamma_{12}(f)\rvert^2)}$ | 在平稳零均值高斯信号与互不相关高斯噪声模型下渐近达到宽带 CRLB；强混响相干多径下模型前提不再成立 |

对照表中最大似然加权（ML）与 PHAT，可以看到一层清晰的代数联系：$\Phi_{\mathrm{ML}}(f)$ 恰好等于 PHAT 权重 $1/|G_{12}(f)|$ 乘以逐频信噪比置信因子 $|\gamma_{12}(f)|^2 / (1-|\gamma_{12}(f)|^2)$。

用两个频点即可感受这个因子的作用：设两频点互谱幅值同为 $|G_{12}|=1$，干净频点 1 的相干度 $|\gamma_{12}|^2=0.9$，高噪频点 2 的相干度 $|\gamma_{12}|^2=0.1$。PHAT 给两频点同投 $1$ 票；而 ML 权重给频点 1 投 $0.9/0.1=9$ 票、给频点 2 仅投 $0.1/0.9\approx 0.111$ 票，投票权重相差 $81$ 倍，从而自动压低弱频点噪声。此外，若仅将单帧瞬时谱代入 SCOT 而不跨帧平滑，分母 $\sqrt{|X_1|^2|X_2|^2}$ 与 $|X_1X_2^*|$ 代数恒等，SCOT 只有在多帧统计平均下才与逐帧 PHAT 区分开。

**Hannan–Thomson 最大似然权重的分步推导** [★★ 进阶推导，初读可先跳过看结论]。采用 Knapp–Carter 含噪双通道模型：

$$x_1(t)=s(t-\tau)+v_1(t),\qquad x_2(t)=\alpha s(t)+v_2(t)\quad(\alpha>0),$$

其中 $s,v_1,v_2$ 为互不相关的平稳零均值高斯过程，且两路噪声功率谱严格为正，从而活动频点满足 $0<|\gamma_{12}(f)|^2<1$。在频域复高斯模型 $[X_1(f),X_2(f)]^\top\sim\mathcal{CN}(\vec 0,\mathbf S(f;\tau))$ 下，令 $G_{12}^0(f)=|G_{12}(f)|=\alpha G_{ss}(f)$，谱密度矩阵及其行列式分别为

$$\begin{aligned}
\mathbf S(f;\tau)&=\begin{bmatrix}G_{11}&G_{12}^0e^{-\mathrm{j}2\pi f\tau}\\G_{12}^0e^{+\mathrm{j}2\pi f\tau}&G_{22}\end{bmatrix},\\
\det\mathbf S(f;\tau)&=G_{11}G_{22}-(G_{12}^0)^2\\
&=G_{11}G_{22}\big(1-|\gamma_{12}(f)|^2\big)>0.
\end{aligned}$$

行列式 $\det\mathbf S(f;\tau)$ 与时延 $\tau$ 无关，且严格大于零保证了矩阵可逆；若无噪声，则 $|\gamma_{12}|\equiv 1$ 使 $\det\mathbf S\equiv 0$ 退化奇异。按 $2\times 2$ 矩阵求逆公式写出全部四个元素：

$$\begin{aligned}
\mathbf S^{-1}(f;\tau)
&=\frac{1}{G_{11}G_{22}(1-|\gamma_{12}|^2)}\\
&\quad\times\begin{bmatrix}G_{22}&-G_{12}^0e^{-\mathrm{j}2\pi f\tau}\\-G_{12}^0e^{+\mathrm{j}2\pi f\tau}&G_{11}\end{bmatrix}.
\end{aligned}$$

注意右上角非对角元系数的化简：把 $|\gamma_{12}|^2=(G_{12}^0)^2/(G_{11}G_{22})$ 代入，可得

$$\begin{aligned}
&\frac{G_{12}^0}{G_{11}G_{22}(1-|\gamma_{12}|^2)}\\
&\qquad=\frac{|\gamma_{12}|^2}{G_{12}^0(1-|\gamma_{12}|^2)}=\Phi_{\mathrm{ML}}(f).
\end{aligned}$$

如何把逐频复高斯密度汇总成整段宽带似然？由[第 0 章 §0.5.1](00_math-foundations.md#sec-0-5-1)知，单个频点向量 $\vec X_k\sim\mathcal{CN}(\vec 0,\mathbf S_k)$ 的负对数似然为 $\ln\det(\pi\mathbf S_k)+\vec X_k^H\mathbf S_k^{-1}\vec X_k=\ln\det(\pi\mathbf S_k)+\operatorname{tr}(\mathbf S_k^{-1}\hat{\mathbf S}_k)$，其中 $\hat{\mathbf S}(f)=\begin{bmatrix}\hat G_{11}&\hat G_{12}\\\hat G_{12}^*&\hat G_{22}\end{bmatrix}$ 为样本谱密度矩阵。

在观测时长 $T$、带宽 $B$ 上，各正频点间隔 $\Delta f=1/T$ 且大时长下近似统计独立（Whittle 近似），因此把各正频点求和转为黎曼积分得到 $\sum_k(\cdot)=T\sum_k(\cdot)\,\Delta f\approx T\int_0^B(\cdot)\,\mathrm{d}f$。将 $\mathbf S^{-1}$ 与 $\hat{\mathbf S}$ 相乘取迹：$\ln\det(\pi\mathbf S)$ 与两个对角项均不含 $\tau$，合并为常数；两个互为共轭的非对角乘积相加给出实部的两倍，于是对数似然中依赖 $\tau$ 的部分为

$$\begin{aligned}
\ell(\tau)&=-T\int_0^B\operatorname{tr}\!\big(\mathbf S^{-1}(f;\tau)\hat{\mathbf S}(f)\big)\,\mathrm{d}f\\
&=\mathrm{const}+T\int_0^B\Phi_{\mathrm{ML}}(f)\Big(\hat G_{12}(f)e^{+\mathrm{j}2\pi f\tau}\\
&\qquad\qquad+\hat G_{12}^*(f)e^{-\mathrm{j}2\pi f\tau}\Big)\,\mathrm{d}f\\
&=\mathrm{const}+2T\int_0^B\Phi_{\mathrm{ML}}(f)\\
&\qquad\qquad\times\operatorname{Re}\!\big\{\hat G_{12}(f)e^{+\mathrm{j}2\pi f\tau}\big\}\,\mathrm{d}f.
\end{aligned}$$

由实信号频谱共轭对称性，上式右端恰等于双边积分 $T\int_{-B}^{B}\Phi_{\mathrm{ML}}(f)\hat G_{12}(f)e^{+\mathrm{j}2\pi f\tau}\,\mathrm{d}f$，因此最大化对数似然等价于在式(4-2)中取 $\Phi_{\mathrm{ML}}(f)$。检验两个极限：纯噪声频点 $|\gamma_{12}|^2\to 0$ 时 $\Phi_{\mathrm{ML}}\to 0$（自动屏蔽）；对 $\ell(\tau)$ 求二阶导也将直接给出 §4.8.2 式(4-31) 的宽带 CRLB。不过在强混响相干多径下，反射声与直达声相关，违背独立噪声前提，ML 加权的渐近最优性不再成立。

在多帧 PHAT 实现中，还需区分**归一化次序**与**弱频点分母保护口径**：

- **PHAT 归一化与跨帧平均不可交换**：因为除以 $|G|$ 是非线性操作，“先逐帧 PHAT 归一化再跨帧平均”与“先跨帧平均互谱再做 PHAT”会给出不同结果。例如两帧实互谱为 $G_1=+1$、$G_2=-9$ 时，先逐帧 PHAT 得 $+1$ 与 $-1$、跨帧平均为 $0$（等权对消）；先平均互谱得 $-4$ 再归一化则输出 $-1$（由高能量帧主导）。
- **三种分母小量保护规则的差异**：设当前麦对最大互谱幅值为 $g_{\max}=\max|G|$、相对门限 $\delta=\varepsilon g_{\max}$，常见三种分母保护规则为

$$\begin{aligned}
Q_{\mathrm{add}}&=\frac{G}{|G|+\delta},\\
Q_{\mathrm{floor}}&=\frac{G}{\max(|G|,\delta)},\\
Q_{\mathrm{gate}}&=
\begin{cases}
G/|G|,&|G|>\delta,\\
0,&|G|\le\delta.
\end{cases}
\end{aligned}\tag{4-3}$$

取 $g_{\max}=1$、$\delta=0.01$ 在四个典型幅值 $g=|G|$ 上对比输出模长：

| 互谱幅值 $g=\lvert G\rvert$ | 加常数 $\lvert Q_{\mathrm{add}}\rvert$ | 设下限 $\lvert Q_{\mathrm{floor}}\rvert$ | 硬门限置零 $\lvert Q_{\mathrm{gate}}\rvert$ |
|---:|---:|---:|---:|
| $1$ | $0.990099$ | $1$ | $1$ |
| $0.01$ | $0.5$ | $1$ | $0$ |
| $0.001$ | $0.090909$ | $0.1$ | $0$ |
| $0$ | $0$ | $0$ | $0$ |

看第二行 $g=0.01=\delta$ 最能分清三者特点：加常数压半为 $0.5$，设下限仍保留单位模 $1$，硬门限则直接置零。此外，工程现场很隐蔽的一类故障是**通道极性接反**：采用上述相对门限 $\delta=\varepsilon g_{\max}$ 时，对任一通道乘以正增益不改变互谱相位与正峰位置；但单路乘以 $-1$ 会使有符号实相关曲线上下翻转、原正峰变负谷。排查异常时应先检查通道极性与全零静音输入（教学接口 `gcc_phat` 会对全零输入直接抛出异常，不静默返回 $0^\circ$）。

#### 从时延峰到角度：插值、四麦亚采样对齐与图 12 模型

拿到双麦时延估计 $\hat\tau_{12}$ 后，在平面波假设与前半平面（$\theta\in[-90^\circ,90^\circ]$）内，由路程差关系 $c\tau_{12}=d\sin\theta$ 反解方位角：

$$\hat\theta=\arcsin\!\left(\frac{c\hat\tau_{12}}{d}\right).\tag{4-4}$$

调用反正弦前应先核查**物理可见域（visible region）**：三维空间中的平面波恒满足 $|\sin\theta|\le 1$，因此时差绝对值不会超过端射渡越时间 $|\tau_{12}|\le\tau_{\max}=d/c$。若全局滞后轴峰值落在 $|c\hat\tau_{12}/d|>1$ 的不可见域，则该峰与已设阵元距离和同步直达声模型不相容。有可能是反射、噪声或跨源错配导致选错峰，也可能是通道时钟不同步。可以标记该帧并核查原因，或预先把搜索窗限制在 $|\tau|\le d/c$；直接把越界值映成端射角会误把异常峰当作定位结果。

若外部文献以阵轴夹角计角，式(4-4)将 $\arcsin$ 换为 $\arccos$。还要记得，即便峰值落在可见域内，单基线在三维空间仍存在绕基线轴旋转的混淆锥与水平前后镜像，需要靠多条不共线基线收紧，详见[§3.1 几何可辨识性](03_array-geometry.md#sec-3-1)。

在工程系统中实现式(4-4)时，**整数采样格点过粗**与**通道相位失配**是两道主要精度瓶颈。在 $f_s=16\ \mathrm{kHz}$ 下，单采样周期 $T_s=62.5\ \mu\mathrm{s}$；对 $d=4\ \mathrm{cm}$ 小间距，滞后从 $0$ 格跳到 $1$ 格，角度就从 $0^\circ$ 跳到 $\arcsin(cT_s/d)\approx 32.4^\circ$。亚采样细化常用两条闭式路径：

1. **三点抛物线局部插值**：在离散相关序列的内部整数峰 $l^*$ 及其左右紧邻格点 $R[l^*-1], R[l^*], R[l^*+1]$ 上拟合二次抛物线顶点，给出亚采样偏移量 $\Delta l$；
2. **频域 $Q$ 倍补零实周期三角插值**：对偶数 $N$ 点实序列的单边互谱 $H_k$（$k=0,\ldots,N/2$），直流 $k=0$ 与旧奈奎斯特频点 $k=N/2$ 在双边谱中各出现一次，而内部正负共轭对 $k=1,\ldots,N/2-1$ 成对出现。

以原采样周期为单位的连续三角插值曲线 $g(t)$ 与三点抛物线偏移式分别为

$$\begin{aligned}
\Delta l&=\frac{R[l^*-1]-R[l^*+1]}{D_R},\\
D_R&=2\big(R[l^*-1]-2R[l^*]+R[l^*+1]\big),\\
Ng(t)&=H_0+H_{N/2}\cos(\pi t)\\
&\quad+2\sum_{k=1}^{N/2-1}\operatorname{Re}\!\big\{H_k e^{+\mathrm{j}2\pi kt/N}\big\}.
\end{aligned}\tag{4-5}$$

若式(4-5)中的三点曲率分母 $D_R=0$，二次拟合没有可用的抛物线顶点，跳过插值并保留整数滞后 $l^*$。

用单边 `irfft` 实现 $Q$ 倍补零插值时，仅在原长度 $N$ 为偶数且 $Q>1$ 时才将旧奈奎斯特系数折半 $H_{N/2}\leftarrow\tfrac{1}{2}H_{N/2}$。此时原奈奎斯特点变成内部正频点，`irfft` 会自动添上共轭负频伙伴。把逆变换输出整体乘以 $Q$，抵消 `irfft` 除以 $QN$ 造成的幅度缩小。

以 $N=8$ 全 $1$ 单边谱 $H=[1,1,1,1,1]$ 做 $Q=2$ 倍补零（理论半格点 $g(0.5)\approx 0.628417437$）检验三组做法：

| 补零做法 | $t=0$（零滞后） | $t=1$（原第 $1$ 格点） | $t=2$（原第 $2$ 格点） |
|---|---:|---:|---:|
| 直接补零调 $16$ 点 `irfft`（不拆半、不乘 $2$） | $0.5625$ | $-0.0625$ | $+0.0625$ |
| 只乘倍数 $2$、漏将旧奈奎斯特点折半 | $1.1250$ | $-0.1250$ | $+0.1250$ |
| **旧奈奎斯特点折半并乘倍数 $2$** | **$1.0000$** | **$0.0000$** | **$0.0000$** |

只有第三行在全部 $16$ 个半格点上与式(4-5)达到 $10^{-16}$ 浮点一致，严格保持原整数格点取值。通道间未标定的相位响应差也会改变相关峰的形状或位置，其中随频率线性变化的相位差对应一个附加群时延，详见 [§10.2](10_engineering-practice.md#sec-10-2)。

![图12 GCC-PHAT 原理](../figures/fig12_gcc_phat.png)

窄屏设备可[打开图 12 原图](../figures/fig12_gcc_phat.png)，依次查看波形、相关峰和角度示意。

结合图 12 复算“波形错位 → 16 倍频域插值搜峰 → 角度反算”的完整数字链。仿真采用 $4096$ 点带限随机源（$300$～$6000\ \mathrm{Hz}$），在频域精确施加分数延迟并叠加标准差 $0.05$ 的高斯白噪，再以 $8192$ 点 FFT 配 $Q=16$ 倍补零插值提取峰值：

- **图 12(a) 两路信号放大窗口**：截取 $2.0$～$2.5\ \mathrm{ms}$ 窗口，设定 $d=4\ \mathrm{cm}$、真源 $\theta=30^\circ$，理论时差 $\tau_0=d\sin 30^\circ/c=0.02/343\approx 58.309\ \mu\mathrm{s}$（折合 $16\ \mathrm{kHz}$ 下约 $0.933$ 个采样点）。蓝色圆点线（麦 2）先到，红色方块线（麦 1）向右平移约 $58\ \mu\mathrm{s}$ 后到。
- **图 12(b) 16 倍细化网格上的 GCC-PHAT 曲线**：竖向灰点线标出原始整数采样格点（间距 $62.5\ \mu\mathrm{s}$），绿点划线框出可见域上限 $\pm d/c\approx\pm 116.6\ \mu\mathrm{s}$。整数搜峰只能落到 $1$ 格（$62.5\ \mu\mathrm{s}\Rightarrow 32.4^\circ$）；$16$ 倍三角插值把步长细化至 $\Delta\tau=62.5/16=3.90625\ \mu\mathrm{s}$，红三角峰值落在第 $15$ 个细网格 $\hat\tau_{12}=15\Delta\tau=58.59375\ \mu\mathrm{s}$（图简标 $58.6\ \mu\mathrm{s}$，合 $0.9375$ 点），紧贴 $58.3\ \mu\mathrm{s}$ 真值竖线。
- **图 12(c) 平面波几何示意与角度反算**：将 $\tau_{\mathrm{est}}=58.59375\ \mu\mathrm{s}$ 代入式(4-4)得 $\hat\theta=\arcsin(343\,\tau_{\mathrm{est}}/0.04)\approx 30.16^\circ$，相对 $30^\circ$ 真值仅偏高约 $0.16^\circ$。

**四麦亚采样时差对照**：把上述分数延迟推广到多通道阵列。以四元均匀线阵 $x=0,0.04,0.08,0.12\ \mathrm{m}$、远场 $\theta=30^\circ$、$c=343\ \mathrm{m/s}$、$f_s=16\ \mathrm{kHz}$ 为例，相邻阵元时差恰同为 $58.309\ \mu\mathrm{s}$（$0.932945$ 点）。若要把先到的麦 2～4 因果推迟至与最晚的麦 1 同相对齐，各通道到达时差与所需补偿延迟如下：

| 麦克风 $m$ | 相对麦 $1$ 的到达时差 $\tau_{m1}$（$\mu\mathrm{s}$） | 对齐到麦 $1$ 所需因果延迟（采样点） |
|---:|---:|---:|
| $1$ | $0$ | $0$ |
| $2$ | $-58.309$ | $0.932945$ |
| $3$ | $-116.618$ | $1.865889$ |
| $4$ | $-174.927$ | $2.798834$ |

若直接等权平均而不做亚采样对齐，高频谐波会因跨通道相位错开而相消；章末练习 [E04-07](#e04-07) 给出了 $2298\ \mathrm{Hz}$ 谐波 $-4.32\ \mathrm{dB}$ 相量损耗手算及四段合成 WAV 的稳态均方误差对照。

#### 混响实验：$T_{60}$ 与 DRR 的联合作用

进入真实房间后，壁面反射会在直达声后叠加一连串延迟衰减副本，抬高 GCC-PHAT 背景起伏甚至长出更高的假峰。单报混响时间 $T_{60}$ 而不报直达混响比（DRR）无法判断定位趋势。

图 13 用两因素拆解实验独立检验 $T_{60}$ 与 DRR 的联合作用：在 $16\ \mathrm{kHz}$ 采样率下，固定每路直达脉冲能量为 $1$（真实时差 $\tau_{12}=-9$ 点，即 $-0.5625\ \mathrm{ms}$），为两通道独立生成长度 $1.1T_{60}$ 的指数衰减随机反射尾，将反射尾总能量精确归一化到目标 $\mathrm{DRR}\in\{+6,\,0,\,-6\}\ \mathrm{dB}$，并遍历 $T_{60}\in\{0.1,\,0.4,\,0.8\}\ \mathrm{s}$ 共 $9$ 组条件。

每组条件按固定随机种子重复 $150$ 次试验，完整卷积后截取 $1024$ 点（$64\ \mathrm{ms}$）观测帧且无传感器白噪声，互谱分母按式(4-3)加常数规则加入 $10^{-10}$ 防止除零；估计峰落在 $-9\pm 1$ 点内判为成功，逐次记录见 [`figure13_gcc_reverb.json`](../codes/chapters/ch04/reports/figure13_gcc_reverb.json)：

| 目标 DRR | $T_{60}=0.1\ \mathrm{s}$ | $T_{60}=0.4\ \mathrm{s}$ | $T_{60}=0.8\ \mathrm{s}$ |
|---|---:|---:|---:|
| $+6\ \mathrm{dB}$ | $150$ | $150$ | $150$ |
| $0\ \mathrm{dB}$ | $149$ | $148$ | $150$ |
| $-6\ \mathrm{dB}$ | $50$ | $57$ | $68$ |

表末行揭示了**固定 DRR 下的能量摊薄效应**：当反射尾总能量锁在直达声的约 $4$ 倍（$\mathrm{DRR}=-6\ \mathrm{dB}$）时，$T_{60}=0.1\ \mathrm{s}$ 把这 $4$ 倍能量全部挤压在直达声身后极短区间内，单根早期反射抽头幅值很高、容易打出高于直达声的伪峰；而 $T_{60}=0.8\ \mathrm{s}$ 把同等总能量摊薄到 $8$ 倍长的衰减轴上，单滞后点反射幅值变矮，不易盖过直达峰。

不过在同一物理房间内，说话人远离阵列时直达声按距离平方衰减而混响场近乎均匀，DRR 随距离急剧恶化，因此**汇报混响定位指标时需同时给出 $T_{60}$ 与 $\mathrm{DRR}$（或声源距离）**。

工程上对抗低 DRR 混响主要有三项措施：优先抓取音节起始瞬态帧（onset）；在多帧滑窗上做直方图投票或送入第 9 章卡尔曼门控追踪器；或利用扩散场空间相干先验盲估**相干扩散比（CDR）**压低混响主导频点权重，详见 [§4.6.4](#sec-4-6-4) 与 [E04-23](#e04-23)。

![图13 GCC-PHAT 随 T60 与 DRR 的联合作用](../figures/fig13_gcc_reverb.png)

逐一读图 13 的三个子图：

- **图 13(a) $\mathrm{DRR}=0\ \mathrm{dB}$ 单帧相关曲线**（采用独立示例种子 `seed=7`）：横轴为时延（$-4$～$4\ \mathrm{ms}$），黑虚线标出真峰 $-0.5625\ \mathrm{ms}$。绿实线（$T_{60}=0.1\ \mathrm{s}$）在 $0$～$0.5\ \mathrm{ms}$ 处冒出接近 $0.4$ 的强早反射旁峰，红点线（$T_{60}=0.8\ \mathrm{s}$）则把反射能量摊平为更均匀的低幅起伏。
- **图 13(b) $150$ 次命中率与 $95\%$ Wilson 置信区间**：$\mathrm{DRR}=+6\ \mathrm{dB}$ 与 $0\ \mathrm{dB}$ 始终贴近 $100\%$，而 $\mathrm{DRR}=-6\ \mathrm{dB}$ 仅在 $33\%$～$45\%$ 之间，在三种衰减时间下均明显偏低。
- **图 13(c) 峰值对比度统计**：纵轴为 $\max g/(\operatorname{median}|g|+10^{-12})$，实心标记与阴影带为 $150$ 次中位数与四分位区间（IQR），三条曲线按 $\mathrm{DRR}=+6,0,-6\ \mathrm{dB}$ 清晰分层。

#### 基于时频稀疏性的双麦多说话人定位（WDO / DUET）

每帧只取一个全局相关峰的双麦 GCC-PHAT，难以表示同一帧中的多个说话人。时频表示提供了另一种线索。**窗不相交正交性（W-Disjoint Orthogonality，WDO）**的理想条件是各声源的时频支撑互不重叠。在部分语音和分析窗组合下，一个说话人的主要能量落在其他说话人较弱的时频格，形成可用的近似（[Yılmaz 与 Rickard，§III](https://personal.math.ubc.ca/~oyilmaz/preprints/duet_YR.pdf#page=4)）。

利用这一稀疏性，**DUET（Degenerate Unmixing Estimation Technique）**由 [Yılmaz 与 Rickard（*IEEE TSP*, 2004）](https://doi.org/10.1109/TSP.2004.828896)提出：在每个活跃时频格直接计算两麦复谱比 $X_2(k,\ell)/X_1(k,\ell)=\hat a(k,\ell)e^{-\mathrm{j}2\pi f_k\hat\delta(k,\ell)}$，进而提取瞬时相对衰减 $\hat\alpha(k,\ell)=\hat a-\hat a^{-1}$ 与相对时延

$$\hat\delta(k,\ell)=-\frac{1}{2\pi f_k}\arg\!\left(\frac{X_2(k,\ell)}{X_1(k,\ell)}\right)\quad(f_k>0).$$

注意此处 $\hat\delta=\tau_{21}=-\tau_{12}$，且需要阵元间距小于最短半波长以防相位卷绕。随后以时频能量 $|X_1 X_2|^p f_k^q$ 为权重在二维 $(\alpha,\delta)$ 平面上累加平滑直方图。

若各源的相对衰减与时延组合可区分，且各自有足够多的占优时频格，直方图可以形成多个峰团。具有相同衰减和时延的两个声源会落入同一簇。强混响也可能让单源占优的格子减少，使峰团变宽或重叠。

> 单对麦克风在低 DRR 或多声源下容易被单个反射假峰带偏。第 4.3 节引入 SRP-PHAT，把所有麦克风对的整条相关响应投射到空间网格上联合投票。

<a name="sec-4-3"></a>

### 4.3 SRP-PHAT：跨麦对累积空间响应

双麦 GCC-PHAT 只看一对通道，一旦某面墙的反射盖过直达峰就会报错。可控响应功率（SRP）换了一个视角：对空间网格中的每一个候选位置 $\vec r$，先按几何关系算出第 $(i,j)$ 对麦克风的预测时差 $\tau_{ij}(\vec r)$，再去读取各麦对在该预测时延处的 GCC-PHAT 值并累加，取总分最高的位置作为声源估计：

$$\hat{\vec p}=\arg\max_{\vec r}\sum_{i<j}
R^{\mathrm{PHAT}}_{x_ix_j}\!\big(\tau_{ij}(\vec r)\big).\tag{4-6}$$

式中近场预测到达时差为 $\tau_{ij}(\vec r)=(d_i(\vec r)-d_j(\vec r))/c$，其中 $d_m(\vec r)=\|\vec r_m-\vec r\|$ 表示候选点 $\vec r$ 到麦克风 $m$ 的距离。固定一对麦克风的非退化距离差时，平面上满足同一 $\tau_{ij}$ 的点组成下文 §4.4 要讲的双曲线。

为什么式(4-6)明明是在对不同麦克风对 $i<j$ 求互相关之和，名字却叫“可控响应**功率**”？把频域延迟求和波束形成器的输出功率展开就能直接看清两者的等价关系。设第 $m$ 路频谱经单位模白化后记为 $\tilde X_m(f)=X_m(f)/|X_m(f)|$，将波束转向候选位置 $\vec r$，其时延补偿因子为 $e^{+\mathrm{j}2\pi ft_m(\vec r)}$，且满足 $t_i(\vec r)-t_j(\vec r)=\tau_{ij}(\vec r)$。把输出功率 $|Y(f,\vec r)|^2$ 拆成 $M$ 个对角自乘项与 $M(M-1)$ 个非对角交叉项：

$$\begin{aligned}
|Y(f,\vec r)|^2
&=\left|\sum_{m=1}^M\tilde X_m(f)
e^{+\mathrm{j}2\pi ft_m(\vec r)}\right|^2\\
&=\sum_{m=1}^M|\tilde X_m(f)|^2
+2\sum_{1\le i<j\le M}\operatorname{Re}\!\Bigl\{\\
&\qquad\tilde X_i(f)\tilde X_j^*(f)
e^{+\mathrm{j}2\pi f\tau_{ij}(\vec r)}\Bigr\}.
\end{aligned}$$

右边第一项 $\sum_{m=1}^M|\tilde X_m(f)|^2$ 不含候选坐标 $\vec r$，只是整张响应图的常数底；减掉它并沿频率积分，剩下的第二项恰好是各麦对 $R^{\mathrm{PHAT}}_{x_ix_j}(\tau_{ij}(\vec r))$ 之和的 $2$ 倍，系统推导见 [DiBiase（Brown University 博士论文, 2000）](https://www.glat.info/ma/av16.3/2000-DiBiaseThesis.pdf)。去掉对角自功率项既省算力，又消除了不含方向信息的通道自噪声基底。

#### 几何预测、离散实现与加速算法家族

当候选点 $\vec r$ 落在真实声源处时，全部 $B=M(M-1)/2$ 个麦克风对在各自预测时差处同时读到直达主峰、同相累加胜出；在错误位置，即便个别麦对碰巧踩中反射旁峰，其余麦对时差也对不上。这种“保留整条相关曲线、到空间网格再联合投票”的策略，正是 SRP-PHAT 在混响下比两阶段硬挑峰更稳健的原因；多峰提取后送入追踪器的接口约定见[§9.4](09_source-tracking.md#sec-9-4)。

本书教学接口 [`doa.py::srp_phat`](../codes/chapters/ch04/core/doa.py) 实现远场方位角扫描，直接在传入的 $F$ 个非负频点与 $L$ 个 STFT 帧上按交叉项求和，远场预测到达时差由平面波投影给出 $\tau_{ij}(\theta)=-(\vec r_i-\vec r_j)^\top\vec u(\theta)/c$。记 $G_{ij}(k,\ell)=X_i(k,\ell)X_j^*(k,\ell)$：

$$\begin{aligned}
g_{ij}&=\max_{k,\ell}|G_{ij}(k,\ell)|,\\
Q&=\begin{cases}
G/|G|,&|G|>\varepsilon g_{ij},\\
0,&\text{其余频点帧},
\end{cases}\\
\overline Q_{ij}(k)&=\frac1L\sum_{\ell=1}^L Q_{ij}(k,\ell),\\
\tau_{ij}(\theta)&=-\frac{(\vec r_i-\vec r_j)^\top\vec u(\theta)}{c},\\
v_{ij}(k,\theta)&=e^{+\mathrm{j}2\pi f_k\tau_{ij}(\theta)},\\
C_{ij}(\theta)&=\frac1F\sum_{k=1}^F
\operatorname{Re}\{\overline Q_{ij}v_{ij}\},\\
S(\theta)&=\frac1B\sum_{i<j}C_{ij}(\theta).
\end{aligned}\tag{4-7}$$

对照波束功率展开式，留意三处实现口径：第一，式(4-7)先逐帧做硬门限 PHAT 归一化，再沿帧平均；第二，直接在给定单边频点上等权平均，未给内部正频点乘 $2$；第三，分母固定为 $L,F,B$，被门限置零的弱项仍计入分母，调用方需核验谱峰显著度，而不应盲信平坦数组上的 `argmax`。

**SRP-PHAT 的三类经典加速思路**。朴素全网格扫描复杂度高达 $O(N_{\mathrm{grid}}B)$（查表）或 $O(N_{\mathrm{grid}}BF)$（逐频直接求和），在三维房间或大阵元数下开销很大。现代工程主要采用三条加速路线：

1. **分层体积分支定界（H-SRP / Volumetric SRP）**：把搜索空间逐级划分为由粗到细的立体网格单元（voxel），在每个粗单元内按各麦对时差上下界 $[\tau_{ij,\min},\tau_{ij,\max}]$ 计算该单元可达的 SRP 得分上界，将上界低于当前最优候选的整个体素安全剪枝，再细化存活单元，可将搜索点数压缩一到两个数量级且不漏掉全局最优。
2. **奇异值分解低秩投影加速（SVD-PHAT）**：由 [Grondin 与 Glass（*ICASSP*, 2019）](https://doi.org/10.1109/ICASSP.2019.8683253)提出。该方法把全部 $N_{\mathrm{grid}}$ 个候选位置、$B$ 对麦克风与 $F$ 个频点的复相位查找表排成大矩阵 $\mathbf W\in\mathbb C^{N_{\mathrm{grid}}\times BF}$。由于邻近候选点与相邻频点的相位高度相关，$\mathbf W$ 的有效数值秩 $K_{\mathrm{svd}}\ll\min(N_{\mathrm{grid}},BF)$。

    离线做截断 SVD 分解 $\mathbf W\approx\mathbf U\mathbf S\mathbf V^H$ 后，在线阶段先把当前帧白化互谱长向量 $\vec y\in\mathbb C^{BF}$ 投影到低维空间 $\vec z=\mathbf V^H\vec y$（开销 $O(K_{\mathrm{svd}}BF)$），再与 $\mathbf D=\mathbf U\mathbf S$ 的各行 $\vec d_q^\top$ 求实内积。

    若对 $\vec d_q^*$ 与 $\vec z$ 分别归一化，可用 $k$-d 树做欧氏最近邻搜索来降低 $O(K_{\mathrm{svd}}N_{\mathrm{grid}})$ 的行扫描开销；但仅当各候选行范数近似相同时才近似等价于原低秩 SRP 排序，且在线投影本身仍随 $BF$ 线性增长。

3. **平行等距麦对互谱合并（SMP-PHAT）**：见 [Grondin 等（2022）](https://arxiv.org/html/2203.14409v1)。对均匀线阵、矩形平面阵、立方体阵等规则几何，大量不同麦对共享完全相同的位移矢量 $\vec r_i-\vec r_j$ 与远场预测时差 $\tau_{ij}(\theta)$。SMP-PHAT 先在频域把共享同一位移矢量的平行麦对白化互谱直接相加合并，再统一做 IFFT 查表累加，显著减少冗余逆变换与查表次数。

#### 算例 4-1：SRP-PHAT 的六麦对累积

**输入与口径**：平面 $4$ 麦矩形阵位于 $\vec r_1=(0,0)$、$\vec r_2=(0.04,0)$、$\vec r_3=(0,0.03)$、$\vec r_4=(0.04,0.03)\ \mathrm{m}$，即 $4\ \mathrm{cm}\times 3\ \mathrm{cm}$ 矩形；真实点声源位于 $\vec p=(2.0,1.5)\ \mathrm{m}$。取声速 $c=343\ \mathrm{m/s}$、采样率 $f_s=16\ \mathrm{kHz}$，单采样周期对应路程 $c/f_s=0.0214375\ \mathrm{m}$。

为隔离波形噪声，本例给各麦对相关曲线设定理想归一化 $\operatorname{sinc}$ 峰模型：偏离真实时差 $\Delta\delta$ 个采样点时，相关取值为 $\sin(\pi\Delta\delta)/(\pi\Delta\delta)$（$\Delta\delta=0$ 时取 $1$）。

**第一步：由真源坐标算出各麦距离与真实时差**。按勾股定理 $d_i=\|\vec p-\vec r_i\|$ 算出四麦距离：

| 麦克风 $i$ | 距离算式 | $d_i\ (\mathrm{m})$ |
|---:|---|---:|
| $1$ | $\sqrt{2^2+1.5^2}=\sqrt{6.25}$ | $2.500000$ |
| $2$ | $\sqrt{1.96^2+1.5^2}=\sqrt{6.0916}$ | $2.468117$ |
| $3$ | $\sqrt{2^2+1.47^2}=\sqrt{6.1609}$ | $2.482116$ |
| $4$ | $\sqrt{1.96^2+1.47^2}=\sqrt{6.0025}$ | $2.450000$ |

将麦对 $(i,j)$ 的真实时差折算为采样点数 $\delta_{ij}=(d_i-d_j)/0.0214375$：例如 $\delta_{12}=(2.500000-2.468117)/0.0214375\approx +1.4873$ 点。

**第二步：对比候选点 A $(2.0,1.5)\ \mathrm{m}$（真源）与候选点 B $(0.5,0.5)\ \mathrm{m}$（近似同方向的近距错位点）**。点 B 到四麦距离依次约为 $0.707107, 0.679412, 0.686222, 0.657647\ \mathrm{m}$，六对时差错位 $\Delta\delta_{ij}=\delta_{ij}(\vec r_B)-\delta_{ij}$ 与得分汇总如下：

| 麦对 $(i,j)$ | 真值（即 A 的预测） | B 的预测 | B 的错位 $\Delta\delta_{ij}$ | B 的 $\operatorname{sinc}$ 得分 |
|---|---:|---:|---:|---:|
| $(1,2)$ | $+1.4873$ | $+1.2919$ | $-0.1954$ | $0.9384$ |
| $(1,3)$ | $+0.8342$ | $+0.9742$ | $+0.1400$ | $0.9681$ |
| $(1,4)$ | $+2.3324$ | $+2.3071$ | $-0.0252$ | $0.9990$ |
| $(2,3)$ | $-0.6530$ | $-0.3177$ | $+0.3354$ | $0.8250$ |
| $(2,4)$ | $+0.8451$ | $+1.0152$ | $+0.1701$ | $0.9531$ |
| $(3,4)$ | $+1.4981$ | $+1.3329$ | $-0.1652$ | $0.9557$ |

**最终结果与失效边界**：候选点 A 六对满分得 $6.0000$；候选点 B 未舍入累加得 $5.6392$。尽管 B 与真源相距近两米，但因方位角接近且阵列对角孔径仅 $5\ \mathrm{cm}$，得分仍高达峰值的 $94\%$。另一象限候选点 $(-1.0,1.5)\ \mathrm{m}$ 六对贡献约 $0.12,0.83,0.10,0.05,0.86,0.12$，总分骤降至 $2.08$。可见厘米级小阵列对径向距离不敏感，且非常依赖亚采样插值。

![图14 SRP-PHAT 过程](../figures/fig14_srp_grid.png)

要让距离维度也收窄成清晰交点，需要拉大阵列孔径。图 14 展示了一个米级分布式四麦定位算例：四只麦克风布置在 $(0,0),(4,0),(0,3),(4,3)\ \mathrm{m}$，真源位于 $(5.5,3.8)\ \mathrm{m}$，声速 $c=343\ \mathrm{m/s}$，每麦对采用标准差 $\sigma_\tau=1/6000\ \mathrm{s}\approx 166.7\ \mu\mathrm{s}$ 的高斯相关峰模型：

- **图 14(a) 候选点几何示意**：四蓝点标出 $4\ \mathrm{m}\times 3\ \mathrm{m}$ 麦克风，红五角星为真源，绿方框为稀疏示意网格上的候选点 $\vec r$，四条橙色点线示意按距离差计算预测时延 $\tau_{ij}(\vec r)$。
- **图 14(b) $90\times 68$ 网格累积分数热力图**：在 $x\in[-0.5,7.0]\ \mathrm{m}$、$y\in[-0.5,5.2]\ \mathrm{m}$ 加密网格上计算六对高斯相关均值，色标 $0$～$1$ 代表归一化相关均值而非物理声强。六条等时差双曲线亮带在右上角交会，白色圆圈真源 $(5.500,3.800)\ \mathrm{m}$ 附近突起唯一高亮峰。红色五角星标出的离散网格最高分点落在 $(5.5674,3.8388)\ \mathrm{m}$，距真源约 $0.0778\ \mathrm{m}$——它最大化的是六麦对时差高斯得分，并不一定等于欧氏距离离真源最近的格点，[E04-12](#e04-12) 将专门复算两者的差别。

**网格量化误差的边界**：步长 $\Delta$ 并非误差的“下限”——真源若恰落格点则量化误差为 $0$。在一维均匀网格 $\{0^\circ,2^\circ,4^\circ\}$（$\Delta=2^\circ$）上，真值取 $2^\circ,2.5^\circ,3^\circ$ 时最近格点误差依次为 $0^\circ,0.5^\circ,1^\circ$，理想最近格点最大量化偏差上界为 $\Delta/2$；而混响选错旁峰时实际误差可远超 $\Delta/2$。

**从实录估出一个能交给波束的角度**。取 [LOCATA 开发集](https://zenodo.org/records/3630471)任务 2 第 1 条 DICIT 阵列实录，依据语音活动标签选取扬声器 A 单独发声时段中的 $[2.59,2.82)\ \mathrm{s}$，并用 [LOCATA 发版说明](https://www.locata.lms.tf.fau.de/files/2020/01/Documentation_LOCATA_final_release_V1.pdf)表 1 的 15 个标称阵元坐标预测时差。

每个分析窗取 $1024$ 点、帧移 $512$ 点，在完整落入该时段的 $20$ 帧上，使用 $375$～$3000\ \mathrm{Hz}$ 频点对阵列前方 $-90^\circ$ 到 $+90^\circ$ 逐度扫描。角度从阵列自身 $+y$ 朝 $+x$ 为正，最高分落在 $+34^\circ$；对照动捕记录换算到阵列坐标系的参考方位为 $+33.64^\circ$（动捕数据仅作对照，搜索范围与单讲时段已给定）。

把估出的 $+34^\circ$ 交给[第 5 章 §5.4 的实录对照](05_beamforming.md#sec-5-4)，再用同一录音里另一段 A 单讲和一段 B 单讲来评分。这里估出的是水平方位，后续实验还将对比按方位算时差与按实测距离算时差的波束表现。

> 如果各麦对的直达 TDOA 已可靠提取并归属同一声源，也可改走第 4.4 节的两阶段几何代数解算。

<a name="sec-4-4"></a>

### 4.4 两阶段法的几何解算

一对麦克风测得时差 $\tau_{ij}$ 乘声速 $c$ 即有符号距离差 $c\tau_{ij}$，在二维平面对应双曲线的一支，在三维空间对应双曲面的一叶；零时差退化为中垂线，端射极限退化为射线。以麦克风 $1$ 为公共参考，其余 $M-1$ 只麦克风相对参考麦的距离差组成非线性几何方程组：

$$\begin{aligned}
d_i(\vec p)&=\|\vec p-\vec r_i\|,\\
d_i(\vec p)-d_1(\vec p)&=c\tau_{i1},\\
i&=2,\ldots,M.
\end{aligned}\tag{4-8}$$

关于为什么 $M(M-1)/2$ 个麦对中只有 $M-1$ 个独立自由度，见 [E04-10](#e04-10)。式(4-8)共有 $M-1$ 个独立方程：一般近场二维定位至少需 $3$ 只不共线麦克风，三维至少需 $4$ 只（共面仍留上下镜像）。而下文的 Chan 两步闭式法将参考距离 $R_1=\|\vec p-\vec r_1\|$ 增广为第一阶段独立未知数，故二维至少需 $4$ 麦、三维至少需 $5$ 麦且几何矩阵列满秩。

#### 算例 4-2：TDOA 几何解算数值例——两个时延怎么变成一个方向

**输入与口径**：三只麦克风共面布置在 $z=0$ 水平面上成直角 L 形：$\vec r_1=(0,0,0)$，$\vec r_2=(0.04,0,0)\ \mathrm{m}$，$\vec r_3=(0,0.04,0)\ \mathrm{m}$（$d=4\ \mathrm{cm}$），$c=343\ \mathrm{m/s}$。观测得相对麦 $1$ 的时差 $\tau_{21}=+0.0583\ \mathrm{ms}$、$\tau_{31}=+0.0825\ \mathrm{ms}$。求三维入射方向 $(\theta,\phi_{\mathrm{el}})$ 并说明平面镜像歧义。

**第一步：折算有符号路程差**。$c\tau_{21}=343\times 0.0583\times 10^{-3}=0.0199969\ \mathrm{m}\approx 2.00\ \mathrm{cm}$，$c\tau_{31}=343\times 0.0825\times 10^{-3}=0.0282975\ \mathrm{m}\approx 2.83\ \mathrm{cm}$。

**第二步：求水平面方向余弦**。远场满足 $c\tau_{i1}=-(\vec r_i-\vec r_1)^\top\vec u$，即 $c\tau_{21}=-du_x$、$c\tau_{31}=-du_y$：

$$\begin{aligned}
u_x&=-\frac{0.0199969}{0.04}=-0.4999225,\\
u_y&=-\frac{0.0282975}{0.04}=-0.7074375.
\end{aligned}$$

$u_x,u_y$ 是三维单位方向向量的坐标投影余弦，不能分别代入一维双麦反正弦公式。

**第三步：可见域检验与竖直分量 $u_z$**。检查单位圆盘条件 $u_x^2+u_y^2\approx 0.2499225+0.5004678=0.7503903\le 1$，与物理模型相容，解得

$$u_z=\pm\sqrt{1-0.7503903}\approx\pm 0.499610.$$

若噪声导致 $u_x^2+u_y^2>1$，说明观测已掉出三维可见域，不能直接对负数开方。正负号即 $z=0$ 共面阵的上下半球镜像模糊；桌面阵列已知声源位于上半空间时取 $u_z=+0.499610$。

**第四步：换算方位角 $\theta$ 与俯仰角 $\phi_{\mathrm{el}}$**。按本书坐标系，三维单位方向向量的三个分量为 $u_x=\cos\phi_{\mathrm{el}}\sin\theta$、$u_y=\cos\phi_{\mathrm{el}}\cos\theta$、$u_z=\sin\phi_{\mathrm{el}}$，代入得

$$\begin{aligned}
\theta&=\operatorname{atan2}(u_x,u_y)\\
&=\operatorname{atan2}(-0.4999225,-0.7074375)\approx -144.75^\circ,\\
\phi_{\mathrm{el}}&=\arcsin(u_z)=\arcsin(0.499610)\approx 29.97^\circ.
\end{aligned}$$

若外部软件自 $+x$ 逆时针量角，则 $\varphi=\operatorname{atan2}(u_y,u_x)\approx -125.25^\circ$，满足 $\theta\equiv 90^\circ-\varphi\pmod{360^\circ}$。题设四位小数时差源于参考方向 $\vec u_{\mathrm{ref}}=(-0.5,-\sqrt{2}/2,+0.5)^\top$（精确角 $-144.74^\circ,30^\circ$）舍入至 $0.1\ \mu\mathrm{s}$ 档位，仅此读数舍入便引起约 $0.02^\circ$～$0.03^\circ$ 偏差。

**第五步：回代自检与近场曲率误差**。将解出的 $\vec u$ 代回 $c\tau_{i1}=-\vec u\cdot\vec r_i$，可精确还原 $+0.0583\ \mathrm{ms}$ 与 $+0.0825\ \mathrm{ms}$。

若将声源沿 $\vec u_{\mathrm{ref}}$ 置于近场 $L=2\ \mathrm{m}$ 处，按式(4-8)球面距离差算得 $\tau_{21}\approx 0.059175\ \mathrm{ms}$、$\tau_{31}\approx 0.083036\ \mathrm{ms}$，仅比远场值偏大 $1.49\%$ 和 $0.70\%$；移至 $L=10\ \mathrm{m}$ 时进一步缩至 $0.30\%$ 与 $0.14\%$，印证厘米级小阵在中远距可安全采用平面波模型。

#### Chan 两步闭式加权法与局部迭代

**路线 1：Chan 两步闭式加权最小二乘**。双曲线方程组式(4-8)因为含有根号 $\|\vec p-\vec r_i\|$ 而是非线性的，直接求解并不容易。[Chan 与 Ho（*IEEE TSP*, 1994）](https://doi.org/10.1109/78.301830)的核心巧思分两步：第一阶段暂时把参考距离 $R_1=\|\vec p-\vec r_1\|$ 当成额外未知数，平方消去非线性项 $\|\vec p\|^2$ 化为线性加权最小二乘；第二阶段再把 $R_1^2=\|\vec p-\vec r_1\|^2$ 这条几何约束补回来做一次线性精修。

先用一组极简二维数字把代数恒等式算活：取参考麦 $\vec r_1=(0,0)$、第二麦 $\vec r_2=(1,0)$、真源 $\vec p=(0,1)$。此时 $R_1=1$、$d_2=\sqrt{2}$、有符号路程差 $b_2=d_2-R_1=\sqrt{2}-1$。下面看平方消去 $\|\vec p\|^2$ 的完整三步推导。

记 $b_i=c\tau_{i1}$（$i=2,\ldots,M$），把式(4-8)移项写为 $\|\vec p-\vec r_i\|=b_i+R_1$，两边同时平方并展开：

$$\begin{aligned}
\|\vec p\|^2-2\vec r_i^\top\vec p+\|\vec r_i\|^2&=b_i^2+2b_iR_1+R_1^2.
\end{aligned}$$

再把 $R_1^2=\|\vec p-\vec r_1\|^2=\|\vec p\|^2-2\vec r_1^\top\vec p+\|\vec r_1\|^2$ 代入右端，两边公共的 $\|\vec p\|^2$ 恰好精确消去，整理移项并同除以 $2$ 得

$$\begin{aligned}
&(\vec r_1-\vec r_i)^\top\vec p-b_iR_1\\
&\qquad=\tfrac12\big(b_i^2+\|\vec r_1\|^2-\|\vec r_i\|^2\big)=h_i.
\end{aligned}$$

拿刚才的玩具例验算：左端为 $(-1,0)\cdot(0,1)-(\sqrt{2}-1)\cdot 1=1-\sqrt{2}$；右端为 $\tfrac12\big((\sqrt{2}-1)^2+0-1\big)=\tfrac12(3-2\sqrt{2}-1)=1-\sqrt{2}$，严丝合缝。

记增广未知向量 $\vec\xi_1=[\vec p^\top,R_1]^\top$（不用 $\vec\theta$ 以免与方位角碰撞），$(M-1)\times(D+1)$ 设计矩阵的第 $i-1$ 行为 $\mathbf G_{i-1,:}=[(\vec r_1-\vec r_i)^\top,-b_i]$，方程即写成线性形式 $\mathbf G\vec\xi_1=\vec h$。连同第二阶段平方约束修正，两阶段完整加权最小二乘方程为

$$\begin{aligned}
(\vec r_1-\vec r_i)^\top\vec p-b_iR_1&=h_i,\\
h_i&=\tfrac12(b_i^2+\|\vec r_1\|^2-\|\vec r_i\|^2),\\
\hat{\vec\xi}_1&=(\mathbf G^\top\boldsymbol\Psi^{-1}\mathbf G)^{-1}\mathbf G^\top\boldsymbol\Psi^{-1}\vec h,\\
\boldsymbol\Psi&=c^2\mathbf B\mathbf Q\mathbf B,\\
\mathbf G_2\begin{bmatrix}\delta_x^2\\\delta_y^2\end{bmatrix}&\approx\vec y_2,\\
\boldsymbol\Psi'&=4\mathbf B'\operatorname{Cov}(\hat{\vec\xi}_1)\mathbf B'.
\end{aligned}\tag{4-9}$$

下面把式(4-9)两个阶段的误差传播与权重构造逐步拆开：

1. **第一阶段加权阵 $\boldsymbol\Psi$ 与麦数门槛**：二维未知向量 $\vec\xi_1=[p_x,p_y,R_1]^\top$ 有 $3$ 个分量，因此二维至少需 $M\ge 4$ 麦（三维至少需 $M\ge 5$ 麦）。设含噪路程差为 $b_i=b_i^0+c\,\delta\tau_i$，其中 $\delta\tau_i$ 是 TDOA 测量误差，真值满足 $b_i^0+R_1^0=d_i^0$ 及 $(\vec r_1-\vec r_i)^\top\vec p^0-b_i^0R_1^0=\tfrac12((b_i^0)^2+\|\vec r_1\|^2-\|\vec r_i\|^2)$。代入第一阶段方程残差 $\psi_i=h_i-\mathbf G_{i-1,:}\vec\xi_1^0$，消去真值恒等项后展开：

    $$\begin{aligned}
    \psi_i&=\tfrac12\big(b_i^2-(b_i^0)^2\big)+(b_i-b_i^0)R_1^0\\
    &=c(b_i^0+R_1^0)\delta\tau_i+\tfrac{1}{2}c^2(\delta\tau_i)^2\\
    &=c\,d_i^0\,\delta\tau_i+\tfrac{1}{2}c^2(\delta\tau_i)^2\approx c\,d_i^0\,\delta\tau_i.
    \end{aligned}$$

    写为向量即 $\vec\psi\approx c\mathbf B\,\delta\vec\tau$，其中 $\mathbf Q=\mathbb{E}[\delta\vec\tau\,\delta\vec\tau^\top]$ 为 $M-1$ 维 TDOA 测量误差协方差，对角阵 $\mathbf B=\operatorname{diag}(d_2^0,\ldots,d_M^0)$ 由各麦真实距离构成。由此计算残差协方差得到 $\boldsymbol\Psi=\mathbb{E}[\vec\psi\vec\psi^\top]\approx c^2\mathbf B\mathbf Q\mathbf B$，量纲为 $\mathrm{m}^4$，与 $h_i^2$ 一致。

    由于初始时不知 $d_i^0$，工程上先以 $\boldsymbol\Psi\approx\mathbf Q$ 求出初估 $\hat{\vec\xi}_1^{(0)}$，据此算出初估距离拼成 $\hat{\mathbf B}$，再用 $\hat{\boldsymbol\Psi}=c^2\hat{\mathbf B}\mathbf Q\hat{\mathbf B}$ 精化一次，同时得到协方差估计 $\operatorname{Cov}(\hat{\vec\xi}_1)\approx(\mathbf G^\top\hat{\boldsymbol\Psi}^{-1}\mathbf G)^{-1}$。

2. **第二阶段二次约束与开方失效边界**：第一阶段把 $R_1$ 与 $\vec p$ 当作独立自由变量，有噪解通常不再满足 $R_1^2=\|\vec p-\vec r_1\|^2$。记相对坐标 $\vec\delta=\vec p-\vec r_1=[\delta_x,\delta_y]^\top$，把第一阶段分量平方拼成新观测 $\vec y_2=[(\hat\delta_x^{(1)})^2,\,(\hat\delta_y^{(1)})^2,\,(\hat R_1^{(1)})^2]^\top$。记第一阶段估计误差为 $\vec e_1=[e_x,e_y,e_R]^\top$，逐项展开平方差：

    $$\begin{aligned}
    \mathbf G_2&=\begin{bmatrix}1&0\\0&1\\1&1\end{bmatrix}\in\mathbb R^{3\times 2},\\
    (\hat\delta_k^{(1)})^2-(\delta_k^0)^2&=2\delta_k^0 e_k+e_k^2\approx 2\delta_k^0 e_k,\\
    (\hat R_1^{(1)})^2-(R_1^0)^2&=2R_1^0 e_R+e_R^2\\
    &\approx 2R_1^0 e_R.
    \end{aligned}$$

    记对角误差传播阵 $\mathbf B'=\operatorname{diag}(\hat\delta_x^{(1)},\hat\delta_y^{(1)},\hat R_1^{(1)})$，第二阶段残差满足 $\vec\psi'\approx 2\mathbf B'\vec e_1$，取外积期望便带出系数 $2^2=4$，得到 $\boldsymbol\Psi'=4\mathbf B'\operatorname{Cov}(\hat{\vec\xi}_1)\mathbf B'$。

    按 $\boldsymbol\Psi'$ 求 WLS 解 $[\widehat{\delta_x^2},\widehat{\delta_y^2}]^\top$，开平方后沿用第一阶段符号恢复象限并加回 $\vec r_1$，小噪声下可逼近近场定位 CRLB。

    不过 Chan 第二阶段存在两类明确的**工程失效边界**：一是声源贴近参考坐标轴使 $\hat\delta_x^{(1)}\to 0$ 或 $\hat\delta_y^{(1)}\to 0$ 时，$\mathbf B'$ 与 $\boldsymbol\Psi'$ 趋于奇异，且二次误差项 $e_k^2$ 不再可忽略；二是强噪声或近轴条件下 WLS 解可能给出负值 $\widehat{\delta_k^2}<0$，导致实数开方失败。遇到这两类情形时，应对 $\boldsymbol\Psi'$ 做正则化或伪逆处理，或直接保留第一阶段解并改用下文 Levenberg–Marquardt 迭代精修。

**路线 2：泰勒级数局部线性化（Gauss–Newton / Levenberg–Marquardt 迭代）**。当仅满足最低几何麦数（如二维 $3$ 麦）或已有粗网格初值 $\vec p$ 时，记实测距离差 $\vec z=[c\tau_{21},\ldots,c\tau_{M1}]^\top$、预测值 $h_{i-1}(\vec p)=d_i(\vec p)-d_1(\vec p)$、残差 $\boldsymbol\varepsilon=\vec z-\vec h(\vec p)$（实测减预测）。

在当前位置做一阶泰勒展开 $\vec h(\vec p+\Delta\vec p)\approx\vec h(\vec p)+\mathbf J\Delta\vec p$，最小化残差平方和得到 Gauss–Newton 正规方程；为防止初值偏远或矩阵病态时一步跳飞，加入阻尼因子 $\mu\ge 0$ 构成 Levenberg–Marquardt（LM）更新：

$$\begin{aligned}
(\mathbf J^\top\mathbf J+\mu\mathbf I)\,\Delta\vec p&=\mathbf J^\top\boldsymbol\varepsilon,\\
\vec p_{\mathrm{new}}&=\vec p+\Delta\vec p.
\end{aligned}\tag{4-10}$$

当 $\mu=0$ 时式(4-10)退化为无阻尼 Gauss–Newton；若把残差反过来定义为 $\vec h-\vec z$，更新式需同步改减号。对距离 $d_i(\vec p)=\|\vec p-\vec r_i\|_2$（$\vec p\ne\vec r_i$）求坐标偏导，得到从麦克风 $i$ 指向 $\vec p$ 的**单位视线向量** $\vec v_i(\vec p)$，两项相减形成 $(M-1)\times D$ 维雅可比矩阵的第 $i-1$ 行：

$$\begin{aligned}
\vec v_i(\vec p)&=\frac{\vec p-\vec r_i}{\|\vec p-\vec r_i\|},\\
\mathbf J_{i-1,:}&=\vec v_i^\top(\vec p)-\vec v_1^\top(\vec p).
\end{aligned}\tag{4-11}$$

远场下各视线向量趋于平行，$\mathbf J$ 在径向距离方向退化趋零。数值实现优先对 $\mathbf J$ 做 QR 或 SVD 求解；由于所有距离差共用参考麦 $t_1$ 使各行误差天生相关，已知误差协方差 $\mathbf C$ 时升级为广义最小二乘（GLS）可降低总体定位方差（完整一步手算与 Gauss–Markov 对照见 [E04-14](#e04-14)），强野点则配合 RANSAC 或 Huber 稳健损失剔除。

#### 几何误差放大（GDOP）与局部有效范围

同样 $10\ \mu\mathrm{s}$ 的时延抖动，在正横与端射引起的角度误差相差悬殊，这一现象称为**几何精度因子（Geometric Dilution of Precision，GDOP）**。对双麦远场模型 $\tau=(d/c)\sin\theta$ 两边微分得 $\mathrm{d}\tau=(d\cos\theta/c)\,\mathrm{d}\theta$，即 $\mathrm{d}\theta=\frac{c}{d\cos\theta}\mathrm{d}\tau$。当 $\cos\theta$ 不接近零且 $\sigma_\tau$ 较小时，一阶误差传播给出

$$\operatorname{var}(\hat\theta)\approx\left(\frac{c}{d\cos\theta}\right)^2\sigma_\tau^2.\tag{4-12}$$

式(4-12)显露出两根清晰的物理杠杆：

- **孔径杠杆 $1/d$**：在 $d=4\ \mathrm{cm}$ 正横处（$\theta=0^\circ$），$\sigma_\tau=10\ \mu\mathrm{s}$ 对应约 $4.9^\circ$ 角度标准差；孔径扩大一倍，标准差即减半。
- **方位余弦杠杆 $1/|\cos\theta|$**：偏至 $\theta=60^\circ$ 时 $\cos 60^\circ=0.5$，角度标准差加倍、方差变为 $4$ 倍；当 $\theta\to\pm 90^\circ$ 接近端射时，一阶线性化失效，应回到式(4-4)与可见域直接评估。

在三维水平平面阵（如桌面圆阵、矩形阵）中，俯仰方向还存在严峻的**垂直精度衰减（VDOP）**。由 $u_z=\sin\phi_{\mathrm{el}}=\sqrt{1-u_x^2-u_y^2}$ 微分得 $\mathrm{d}\phi_{\mathrm{el}}=-(u_x\mathrm{d}u_x+u_y\mathrm{d}u_y)/(\sin\phi_{\mathrm{el}}\cos\phi_{\mathrm{el}})$。

当声源贴近阵列所在水平面（$\phi_{\mathrm{el}}\to 0^\circ$）时，$\sin\phi_{\mathrm{el}}\to 0$ 使俯仰角误差放大趋于无穷。因此纯平面阵列适合稳定测量水平方位角，若要准确估计贴近地平面的俯仰角，必须在竖直方向拉出物理高度差。

![图94：TDOA 双曲线交汇与远场几何精度稀释（GDOP）示意](../figures/fig94_tdoa_hyperbolas_gdop.png)

读图 94 可以把两阶段定位的几何精度规律一次看清：

- **图 94(a) 近场双曲线交汇**：两对正交基线的等时差双曲线在近场声源处以较大夹角相交，同时锁定方位与距离；远离阵列后，双曲线逐渐贴近虚线所示的远场渐近射线。
- **图 94(b) 固定时延误差 $\pm\Delta\tau$ 下的近/远场不确定区**：近场绿色误差块因交角大而在径向与切向都很紧致；移至远场后，两族双曲线近乎平行，红色不确定区沿径向距离方向剧烈拉长。

顺着图 94(b) 等宽时延容差带的几何逻辑，也容易看清式(4-12)的方位误差放大：随着声源从正横转向端射，双曲线渐近线对应的方位开口按 $1/|\cos\theta|$ 展宽，相同 $\pm\Delta\tau$ 换算出的角度不确定度随之迅速放大。

#### 近场模型失配：角度相同，距离仍会改变导向矢量

前面算例 4-2 第五步验证了小孔径阵列在 $2\ \mathrm{m}$ 外可以安全采用平面波模型。反过来，当说话人凑近到桌面阵列几十厘米以内时，若算法仍沿用远场平面波假设，会产生多大失配？

取 $M=3$ 元均匀线阵，横坐标 $x_1=-5\ \mathrm{cm},x_2=0,x_3=+5\ \mathrm{cm}$（$y=0$）；点声源位于距中心麦 $r=20\ \mathrm{cm}$、方位角 $\theta=30^\circ$ 处，坐标为 $(0.10000,0.17321)\ \mathrm{m}$。声源到三麦的真实球面距离约为 $[0.22913,0.20000,0.18028]\ \mathrm{m}$，相对中心麦的真实路程差为 $\boldsymbol\delta_{\mathrm{sph}}=[+29.13,\ 0,\ -19.72]\ \mathrm{mm}$。

如果误套远场公式 $-x_m\sin 30^\circ$，模型会预测对称的 $[+25.00,\ 0,\ -25.00]\ \mathrm{mm}$，三通道误差达到 $+4.13,0,+5.28\ \mathrm{mm}$。其均方根路程失配为 $\sqrt{(4.13^2+0+5.28^2)/3}\approx 3.87\ \mathrm{mm}$，折合 $11.3\ \mu\mathrm{s}$ 时延失配；在 $4\ \mathrm{kHz}$ 处相当于约 $16.2^\circ$ 的均方根相位失配。

**锚点算法：角度 × 距离球面扫描**。沿用上述三麦阵（$c=343\ \mathrm{m/s}$，仅检验几何时差），对每个极坐标候选 $(r,\theta)$ 算出平面坐标 $\vec p(r,\theta)=(r\sin\theta,r\cos\theta)$、球面距离差 $\delta_m=d_m-d_2$ 及与实测 $\delta_m^{\mathrm{obs}}$ 的三通道 TDOA 均方根失配。因中心参考麦 $m=2$ 恒为零的项一并计入，故分母为 $3$：

$$\begin{aligned}
e_m&=\frac{\delta_m-\delta_m^{\mathrm{obs}}}{c},\qquad
J=\sqrt{\frac13\sum_{m=1}^3e_m^2}.
\end{aligned}\tag{4-13}$$

代入真值 $(0.20\ \mathrm{m},30^\circ)$ 产生的观测 $\boldsymbol\delta^{\mathrm{obs}}=[+29.13,0,-19.72]\ \mathrm{mm}$（相对时延 $[+84.9,0,-57.5]\ \mu\mathrm{s}$），在九宫格上算出 $J$，宽带近场最大似然定位详见 [Chen、Hudson 与 Yao（*IEEE TSP*, 2002）](https://doi.org/10.1109/TSP.2002.800420)：

| 候选距离 $r$ | $\theta=20^\circ$ | $\theta=30^\circ$ | $\theta=40^\circ$ |
|---:|---:|---:|---:|
| $0.20\ \mathrm{m}$ | $18.6\ \mu\mathrm{s}$ | **$0.0\ \mu\mathrm{s}$** | $17.1\ \mu\mathrm{s}$ |
| $0.50\ \mathrm{m}$ | $18.6\ \mu\mathrm{s}$ | $6.8\ \mu\mathrm{s}$ | $19.7\ \mu\mathrm{s}$ |
| $2.00\ \mathrm{m}$ | $20.1\ \mu\mathrm{s}$ | $10.2\ \mu\mathrm{s}$ | $21.1\ \mu\mathrm{s}$ |

**结果与不可观测边界**：九宫格在 $(0.20\ \mathrm{m},30^\circ)$ 唯一归零，但在同方向 $30^\circ$ 上从 $0.20\ \mathrm{m}$ 到 $0.50\ \mathrm{m}$ 失配跳了 $6.8\ \mu\mathrm{s}$，而从 $0.50\ \mathrm{m}$ 拉远到 $2.00\ \mathrm{m}$ 只再增 $3.4\ \mu\mathrm{s}$。这是因为时差对距离的偏导按 $O(1/r^2)$ 迅速衰减：一旦距离远超阵列孔径，代价谷底退化为平坦长槽，此时系统应如实报告“距离不可观测、仅输出可靠 DOA”。

**逆距离 $\rho = 1/r$ 统一近场与远场参数化**。上述 $O(1/r^2)$ 灵敏度衰减还带来一个数值问题：直接以米制距离 $r\in[r_{\min},\infty)$ 作为优化坐标时，远场极限 $r\to\infty$ 会引起无界截断和雅可比退化。改用**逆距离（波前曲率）** $\rho = 1/r \ge 0$（单位 $\mathrm{m}^{-1}$）就能把近场与远场放进同一套有界坐标里。

以阵列中心 $\vec r_0 = \vec 0$ 为参考、声源方向单位矢量为 $\vec u$，第 $m$ 麦到点声源 $\vec p = \vec u/\rho$ 的精确球面距离为

$$r_m(\theta,\rho) = \frac{1}{\rho}\sqrt{1 - 2\rho(\vec r_m^\top\vec u) + \rho^2\|\vec r_m\|_2^2}.$$

扣除中心距离 $r_0 = 1/\rho$，分子分母同乘 $1+\sqrt{1-2\rho(\vec r_m^\top\vec u)+\rho^2\|\vec r_m\|_2^2}$ 作分子有理化，再按 $\rho$ 泰勒展开，得到相对路程差：

$$\begin{aligned}
\Delta r_m(\theta,\rho)
&= r_m - r_0 \\
&= \bigl[-2(\vec r_m^\top\vec u) + \rho\|\vec r_m\|_2^2\bigr]\\
&\quad\times\Bigl(1 + \sqrt{1 - 2\rho(\vec r_m^\top\vec u) + \rho^2\|\vec r_m\|_2^2}\Bigr)^{-1} \\
&= -\vec r_m^\top\vec u
  + \frac{\rho}{2}\Bigl(\|\vec r_m\|_2^2 - (\vec r_m^\top\vec u)^2\Bigr) \\
&\quad + O\bigl(\rho^2\|\vec r_m\|_2^3\bigr).
\end{aligned}$$

分子有理化彻底消除了 $r_m-r_0$ 在远场的 $1/\rho$ 大数相消，对全部 $\rho \ge 0$ 精确成立。令 $\rho=0$ 时，它平滑退化为远场平面波路程差 $-\vec r_m^\top\vec u$；关于 $\rho$ 的偏导在远场边界 $\rho=0$ 处保持有限常数 $\frac{1}{2}\bigl(\|\vec r_m\|_2^2 - (\vec r_m^\top\vec u)^2\bigr)$，不存在 $r\to\infty$ 奇异性（线阵端射时垂直孔径为零，该导数退化为零，波前曲率信息消失）。

因此，只需在紧致有界区域 $(\theta,\rho)\in[-\pi/2,\pi/2]\times[0,\rho_{\max}]$（$\rho_{\max}=1/r_{\min}$）内执行二维网格搜索或 Gauss–Newton 迭代，就能无缝覆盖远场（$\rho=0$）与近场（$\rho>0$），并将本章远场 DOA 自然衔接到[第 12 章近场声学成像](12_acoustic-imaging.md#sec-12-2)与[第 15 章声学距离气泡](15_target-extraction-diarization.md#sec-15-3)。

沿用上文 $3$ 麦线阵，取 $x_m\in\{-5,0,+5\}\ \mathrm{cm}$、$c=343\ \mathrm{m/s}$ 与 $f=4\ \mathrm{kHz}$，核验近场曲率相位。在 $\theta=30^\circ$ 下，$\rho=0$ 对应远场路程差 $[+25.00,0,-25.00]\ \mathrm{mm}$，曲率相位为 $0^\circ$。

当声源移至 $r=0.50\ \mathrm{m}$（$\rho=2.0\ \mathrm{m}^{-1}$）时，精确路程差变为 $[+26.78,0,-23.03]\ \mathrm{mm}$，相对远场的曲率增量为 $[+1.78,0,+1.97]\ \mathrm{mm}$，与二次近似项 $\frac{1}{2}\rho x_m^2\cos^2 30^\circ=+1.875\ \mathrm{mm}$ 十分接近。

这一增量在 $4\ \mathrm{kHz}$ 产生 $[+7.48^\circ,0^\circ,+8.27^\circ]$ 的曲率相位，均方根为 $6.44^\circ$；正横 $\theta=0^\circ$ 下，两外侧麦各产生 $+2.49\ \mathrm{mm}$ 路程增量与 $+10.47^\circ$ 曲率相位。

> 两阶段几何法要求先把各麦对 TDOA 归属同一声源；多说话人同时发声时跨麦对配对容易组合爆炸。第 4.5 节回到频域空间协方差矩阵，用波束扫描在一张角度谱上同时观察多个候选源。

<a name="sec-4-5"></a>

### 4.5 波束扫描类：Bartlett 与 Capon

波束扫描类方法直接在固定窄带频点 $f_k$ 上，用 $L$ 个时间帧快拍 $\vec x_\ell=\vec x(f_k,\ell)$ 构造 $M\times M$ 样本空间协方差矩阵 $\hat{\mathbf R}_{xx}=\frac{1}{L}\sum_{\ell=1}^{L}\vec x_\ell\vec x_\ell^H$，再依次把滤波器转向每个候选方向 $\theta$，记录输出功率谱（下文省略固定频点参数 $f_k$）。

**常规波束扫描（Bartlett 空间谱）**。对每个候选方向用匹配导向矢量权重做延迟求和，未归一化形式取 $\vec w=\vec a(\theta)$：

$$P_B(\theta)=\vec a^H(\theta)\hat{\mathbf R}_{xx}\vec a(\theta).\tag{4-14}$$

不同实现可能采用不同缩放约定：采用**单位范数**权重 $\vec w=\vec a(\theta)/\sqrt M$ 以保持白噪声功率不变时，谱值除以 $M$；采用**单位增益**权重 $\vec w=\vec a(\theta)/M$ 使 $\vec w^H\vec a(\theta)=1$ 时，输出功率谱除以 $M^2$。当各方向满足等模长 $\|\vec a(\theta)\|_2=\sqrt M$ 时，这些常数因子不改变峰位。

对照 §4.3 展开式可见，把 $\hat{\mathbf R}_{xx}$ 换成 PHAT 白化互谱矩阵并扣掉对角项，Bartlett 扫描就过渡到了单频 SRP-PHAT。由于权重只对齐当前方向而不主动压制其他方向干扰，Bartlett 分辨力受限于常规主瓣宽度。

**自适应最小方差扫描（Capon / MVDR 空间谱）**。[Capon（1969，式(18)）](https://epsc.wustl.edu/~ggeuler/reading/cam_noise_biblio/capon_1969-ieee-high-resolution_frequency-wavenumber_spectrum_analysis.pdf)在扫描每个方向 $\theta$ 时，临时求解满足无失真约束 $\vec w^H\vec a(\theta)=1$ 且最小化总输出功率 $\vec w^H\hat{\mathbf R}_{xx}\vec w$ 的最优复权重：

$$\min_{\vec w\in\mathbb C^M}\;\vec w^H\hat{\mathbf R}_{xx}\vec w,\qquad \text{s.t.}\;\vec w^H\vec a(\theta)=1.$$

不需要任何复数求导，仅用厄米正定平方根 $\hat{\mathbf R}_{xx}^{1/2}$（[第 0 章 §0.2.5](00_math-foundations.md#sec-0-2-5)）与柯西—施瓦茨不等式（[第 0 章 §0.2.5](00_math-foundations.md#sec-0-2-5)）就能证明全局最优解。假定 $\hat{\mathbf R}_{xx}\succ\mathbf 0$，把无失真约束中插进一对互逆因子 $\hat{\mathbf R}_{xx}^{1/2}\hat{\mathbf R}_{xx}^{-1/2}=\mathbf I_M$：

$$\begin{aligned}
1&=\big|\vec w^H\vec a(\theta)\big|^2\\
&=\Big|\big(\hat{\mathbf R}_{xx}^{1/2}\vec w\big)^H
\big(\hat{\mathbf R}_{xx}^{-1/2}\vec a(\theta)\big)\Big|^2\\
&\le\big(\vec w^H\hat{\mathbf R}_{xx}\vec w\big)
\big(\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)\big).
\end{aligned}$$

记正实标量 $q(\theta)=\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)>0$，两边同除 $q(\theta)$ 便得输出功率的严格下界 $\vec w^H\hat{\mathbf R}_{xx}\vec w\ge 1/q(\theta)$。柯西—施瓦茨不等式取等号当且仅当两向量复共线，即 $\hat{\mathbf R}_{xx}^{1/2}\vec w_o=\lambda\hat{\mathbf R}_{xx}^{-1/2}\vec a(\theta)\iff\vec w_o=\lambda\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)$。

代入无失真约束 $\vec w_o^H\vec a(\theta)=1$ 解出 $\lambda=1/q(\theta)$，从而得到唯一全局最优权重与对应的最小输出功率（等价的 Wirtinger 拉格朗日推导见[第 0 章 §0.4.2](00_math-foundations.md#sec-0-4-2)与[第 5 章 §5.4](05_beamforming.md#sec-5-4)）：

$$\begin{aligned}
\vec w_o&=\frac{\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)}{\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)},\\
\vec w_o^H\hat{\mathbf R}_{xx}\vec w_o&=\frac{1}{q(\theta)}.
\end{aligned}$$

由此得到 Capon 空间谱：

$$P_C(\theta)=\frac{1}{\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)}.\tag{4-15}$$

扫描角偏离真源时，优化器动用剩余自由度在真源方向压低响应，使 $P_C(\theta)$ 显著下降；扫到真源时，无失真约束迫使滤波器放行真源从而打出尖峰。

当快拍数 $L<M$ 时，$\hat{\mathbf R}_{xx}$ 奇异不可逆，实际实现需施加对角加载并用线性方程组求解代替显式求逆。汇报对角加载参数时应区分带功率量纲的**绝对加载** $\hat{\mathbf R}_{xx}+\varepsilon\mathbf I$ 与尺度不变的无量纲**相对加载** $\hat{\mathbf R}_{xx}+\alpha_{\mathrm{dl}}\frac{\operatorname{tr}(\hat{\mathbf R}_{xx})}{M}\mathbf I$。

还需留意加载分数与实际输出功率的区别。记加载后矩阵为 $\mathbf R_{\mathrm{dl}}=\hat{\mathbf R}_{xx}+\varepsilon\mathbf I$，对应权重为 $\vec w_\varepsilon=\mathbf R_{\mathrm{dl}}^{-1}\vec a/(\vec a^H\mathbf R_{\mathrm{dl}}^{-1}\vec a)$。

加载 Capon 分数 $1/(\vec a^H\mathbf R_{\mathrm{dl}}^{-1}\vec a)=\vec w_\varepsilon^H\mathbf R_{\mathrm{dl}}\vec w_\varepsilon$ 等于实际输出功率 $\vec w_\varepsilon^H\hat{\mathbf R}_{xx}\vec w_\varepsilon$ 加上正则项 $\varepsilon\|\vec w_\varepsilon\|_2^2$。

例如取 $\hat{\mathbf R}_{xx}=\operatorname{diag}(1,9)$、$\vec a=[1,1]^\top$、$\varepsilon=5$ 时，加载分数为 $4.2$，而实际输出功率为 $1.3$，汇报结果时应写明使用哪一个量。

#### 算例 4-3：Bartlett 与 Capon——同一个 $\hat{\mathbf{R}}_{xx}$，两种读法

**输入与口径**：取 $M=2$ 半波距线阵（$\vec a(\theta)=[1,e^{+\mathrm{j}\pi\sin\theta}]^\top$），单源位于 $\theta=0^\circ$（功率 $1$），每通道独立白噪声方差 $\sigma^2=0.25$（输入信噪比 $6.02\ \mathrm{dB}$）。理想总体协方差为 $\hat{\mathbf R}_{xx}=\vec a_0\vec a_0^H+0.25\mathbf I=\begin{bmatrix}1.25&1\\1&1.25\end{bmatrix}$。

**计算 Bartlett 谱（式 4-14）**：在 $\theta=0^\circ$（$\vec a_0=[1,1]^\top$）处得 $P_B(0^\circ)=\mathbf{4.5}$；在 $\theta=30^\circ$（$\vec a_{30}=[1,+\mathrm{j}]^\top$）处得 $P_B(30^\circ)=1.25+1.25=\mathbf{2.5}$，峰谷比仅 $4.5/2.5=1.8$（$2.55\ \mathrm{dB}$）。

**计算 Capon 谱（式 4-15）**：矩阵行列式 $\det\hat{\mathbf R}_{xx}=1.25^2-1=0.5625$，逆矩阵为 $\hat{\mathbf R}_{xx}^{-1}=\frac{1}{0.5625}\begin{bmatrix}1.25&-1\\-1&1.25\end{bmatrix}$。

- $\theta=0^\circ$：$q(0^\circ)=0.5/0.5625=8/9\implies P_C(0^\circ)=\mathbf{1.125}$（信号功率 $1$ 加两麦平均白噪 $0.125$）；
- $\theta=30^\circ$：$q(30^\circ)=2.5/0.5625=40/9\implies P_C(30^\circ)=9/40=\mathbf{0.225}$。

Capon 把峰谷比拉大到 $1.125/0.225=\mathbf{5.0}$（$6.99\ \mathrm{dB}$）。此时 $30^\circ$ 处的最优权重 $\vec w_{\mathrm{opt}}=[0.5-0.4\mathrm{j},\,-0.4+0.5\mathrm{j}]^\top$ 在 $0^\circ$ 真源方向将复响应压低至 $0.1-0.1\mathrm{j}$（功率增益 $0.02$），在压低 $0^\circ$ 泄漏与控制白噪声放大之间取得总功率最小折中。

> 如果已知或可估计源数 $K$，能否剥离噪声底、直接利用信号与噪声子空间的几何正交性？第 4.6 节系统展开子空间类算法与源数估计。

<a name="sec-4-6"></a>

### 4.6 子空间类：MUSIC、ESPRIT、宽带聚焦与源数估计

子空间类方法把 $M$ 维接收空间正交切分为 $K$ 维**信号子空间**与 $M-K$ 维**噪声子空间**；所需的复内积空间、正交投影与 SVD 预备见[第 0 章 §0.3](00_math-foundations.md#sec-0-3)。

> **本节阅读优先级**
>
> - **初读必看**：[§4.6.1](#sec-4-6-1)（MUSIC 与相干多径空间平滑）、紧随其后的 **root-MUSIC** 小节以及 [§4.6.5](#sec-4-6-5)（AIC 与 MDL 源数估计），掌握子空间定位的核心机理与源数前提。
> - **工程与研究按需选读**：[§4.6.2](#sec-4-6-2)（ESPRIT 与圆阵相位模式）、[§4.6.3](#sec-4-6-3)（宽带相干子空间聚焦）与 [§4.6.4](#sec-4-6-4)（强混响直达路径筛选），首遍通读可先略览，遇到圆阵或强混响问题时再细读推导。

<a name="sec-4-6-1"></a>

#### 4.6.1 MUSIC 与相干多径空间平滑（FBSS）

**MUSIC（多重信号分类）思想三步**，原始文献见 [Schmidt（*IEEE TAP*, 1986）](https://doi.org/10.1109/TAP.1986.1143830)：

1. 对 $M\times M$ 样本协方差 $\hat{\mathbf R}_{xx}$ 做厄米特征分解并按特征值**降序**排列：前 $K$ 个特征向量张成**信号子空间** $\mathbf E_s\in\mathbb C^{M\times K}$，后 $M-K$ 个特征向量张成**噪声子空间** $\mathbf E_n\in\mathbb C^{M\times(M-K)}$（要求 $K<M$）；
2. 在理想流形与白噪前提下，每个真实导向矢量严格落在信号子空间内、与噪声子空间正交；
3. 遍历候选方向 $\theta$，以噪声子空间投影能量的倒数定义伪谱：

    $$P_{\mathrm{MU}}(\theta)=\frac{1}{\|\mathbf E_n^H\vec a(\theta)\|_2^2}.\tag{4-16}$$

**正交性成立的三步证明**。先把窄带观测模型 $\vec x=\mathbf A\vec s+\vec v$ 中的每个符号钉牢：流形矩阵 $\mathbf A=[\vec a(\theta_1),\dots,\vec a(\theta_K)]\in\mathbb C^{M\times K}$ 汇总 $K$ 个真源的导向矢量。

源复幅度向量记为 $\vec s=[s_1,\dots,s_K]^\top\in\mathbb C^K$，其协方差为 $\mathbf R_{ss}=\mathbb E[\vec s\vec s^H]\in\mathbb C^{K\times K}$；零均值加性噪声 $\vec v\in\mathbb C^M$ 的协方差记为 $\mathbf R_{nn}=\mathbb E[\vec v\vec v^H]$。

**第一步：展开总体协方差矩阵**。当零均值声源与噪声互不相关（$\mathbb E[\vec s\vec v^H]=\mathbf 0$），且背景为等方差空间白噪声 $\mathbf R_{nn}=\sigma^2\mathbf I_M$ 时，把外积期望逐项展开：

$$\begin{aligned}
\mathbf R_{xx}
&=\mathbb E\big[(\mathbf A\vec s+\vec v)(\mathbf A\vec s+\vec v)^H\big]\\
&=\mathbf A\mathbb E[\vec s\vec s^H]\mathbf A^H+\mathbb E[\vec v\vec v^H]\\
&\quad+\mathbf A\underbrace{\mathbb E[\vec s\vec v^H]}_{\mathbf 0}
+\underbrace{\mathbb E[\vec v\vec s^H]}_{\mathbf 0}\mathbf A^H\\
&=\mathbf A\mathbf R_{ss}\mathbf A^H+\sigma^2\mathbf I_M.
\end{aligned}\tag{4-17}$$

**第二步：白噪声平移特征值而不改变特征向量**。记无噪信号协方差为 $\mathbf R_s=\mathbf A\mathbf R_{ss}\mathbf A^H$。当 $K<M$、$\mathbf A$ 列满秩且各源非完全相干（$\mathbf R_{ss}\succ\mathbf 0$ 严格正定）时，$\mathbf R_s$ 为秩 $K$ 的厄米半正定阵，其降序特征值满足 $\mu_1\ge\cdots\ge\mu_K>0$ 与 $\mu_{K+1}=\cdots=\mu_M=0$。

对 $\mathbf R_s$ 的任意一对特征值与特征向量 $\mathbf R_s\vec u_i=\mu_i\vec u_i$，叠加 $\sigma^2\mathbf I_M$ 后有

$$\mathbf R_{xx}\vec u_i=(\mathbf R_s+\sigma^2\mathbf I_M)\vec u_i=(\mu_i+\sigma^2)\vec u_i.$$

这说明 $\mathbf R_{xx}$ 与 $\mathbf R_s$ 共用完全相同的标准正交特征向量：前 $K$ 个特征值 $\lambda_i=\mu_i+\sigma^2>\sigma^2$ 对应信号子空间 $\mathbf E_s$，后 $M-K$ 个特征值全等于 $\sigma^2$、对应噪声子空间 $\mathbf E_n$。

**第三步：由 $\mathbf R_{ss}\succ\mathbf 0$ 推出正交性**。任取噪声子空间中的特征向量 $\vec e$，它满足 $\mathbf R_{xx}\vec e=\sigma^2\vec e$。代入式(4-17)消去两边的 $\sigma^2\vec e$，再左乘 $\vec e^H$ 改写为二次型：

$$\begin{aligned}
(\mathbf A\mathbf R_{ss}\mathbf A^H+\sigma^2\mathbf I_M)\vec e=\sigma^2\vec e
&\;\Longrightarrow\;\mathbf A\mathbf R_{ss}\mathbf A^H\vec e=\vec 0,\\
(\mathbf A^H\vec e)^H\mathbf R_{ss}(\mathbf A^H\vec e)&=0.
\end{aligned}$$

由于 $\mathbf R_{ss}\succ\mathbf 0$ 严格正定，二次型 $\vec z^H\mathbf R_{ss}\vec z=0$ 当且仅当 $\vec z=\vec 0$，因此必有 $\mathbf A^H\vec e=\vec 0$。这一步也精准指明了**相干源失效的代数根源**：一旦两源完全相干导致 $\mathbf R_{ss}$ 奇异降秩，便存在非零向量使二次型归零，从而不再能推出 $\mathbf A^H\vec e=\vec 0$。

把全部 $M-K$ 列噪声特征向量拼成 $\mathbf E_n$，便有 $\mathbf E_n^H\mathbf A=\mathbf 0$，即每个真源都满足 $\mathbf E_n^H\vec a(\theta_k)=\vec 0$。利用噪声投影矩阵 $\mathbf E_n\mathbf E_n^H$ 把式(4-16)分母写开：

$$\|\mathbf E_n^H\vec a(\theta)\|_2^2=\vec a^H(\theta)(\mathbf E_n\mathbf E_n^H)\vec a(\theta),$$

当候选角命中真源时分母归零、伪谱打出尖峰，偏离真源则保持严格正值。若背景存在空间有色噪声 $\mathbf R_{nn}\ne\sigma^2\mathbf I_M$，须左乘白化阵 $\mathbf W=\mathbf R_{nn}^{-1/2}$ **同步变换**观测协方差与全部候选导向矢量，详见 [E04-11](#e04-11)。

![图95：MUSIC 子空间正交性与相干多径空间平滑机理](../figures/fig95_music_subspace_smoothing.png)

读图 95 把握两个核心几何图像：一方面，在理想白噪声与非相干多源下，真实导向矢量完全躺在信号子空间 $\operatorname{span}(\mathbf E_s)$ 内，向噪声子空间 $\operatorname{span}(\mathbf E_n)$ 的投影为零，从而在式(4-16)打出尖锐峰值，偏离方向则出现非零投影残差；另一方面，当直达声与反射声完全相干时，两路导向矢量锁合成一维合成向量，信号子空间秩发生坍缩，须借下方介绍的子阵空间平滑打破相位锁定、重新撑开满秩信号子空间。

**算例 4-4：MUSIC 最小可算例——逐项验证正交性**

**输入与口径**：$M=3$ 半波距线阵，记 $\zeta=e^{+\mathrm{j}\pi\sin\theta}$、$\vec a(\theta)=[1,\zeta,\zeta^2]^\top$，单源位于 $\theta=0^\circ$（功率 $1$、无噪 $\sigma^2=0$）。

1. **总体协方差**：$\vec a(0^\circ)=[1,1,1]^\top$，观测协方差为全 $1$ 矩阵 $\mathbf R_{xx}(0^\circ)=\vec 1\vec 1^\top$。注意第 2～4 步扫描不同候选角时，**观测矩阵始终固定为这张 $\mathbf R_{xx}(0^\circ)$**，只更换候选导向 $\vec a(\theta)$。
2. **特征值与噪声基**：全 $1$ 矩阵秩为 $1$、迹为 $3$，故降序特征值为 $\lambda_1=3,\ \lambda_2=\lambda_3=0$。取满足分量和为零的标准正交噪声基 $\vec e_2=\frac{1}{\sqrt 2}[1,-1,0]^\top$、$\vec e_3=\frac{1}{\sqrt 6}[1,1,-2]^\top$（$\mathbf E_n=[\vec e_2,\vec e_3]$）。
3. **检验真源 $0^\circ$**：$\vec a^H(0^\circ)\vec e_2=0$、$\vec a^H(0^\circ)\vec e_3=0$，分母精确为零，伪谱趋于无穷大。
4. **对照偏离方向 $30^\circ$**：$\vec a_{30}=[1,+\mathrm{j},-1]^\top$，算得 $\vec a_{30}^H\vec e_2=(1+\mathrm{j})/\sqrt 2$（模方 $1$）、$\vec a_{30}^H\vec e_3=(3-\mathrm{j})/\sqrt 6$（模方 $5/3$），分母为 $8/3$，故 $P_{\mathrm{MU}}(30^\circ)=3/8=0.375$。

**相干多径降秩与前后向空间平滑（FSS / FBSS）**。若房间反射声是直达声的复比例延迟副本 $S_2(f)=q(f)S_1(f)$，在归一化直达声功率 $\mathbb E[|S_1(f)|^2]=1$ 下，源协方差 $\mathbf R_{ss}=\begin{bmatrix}1&q^*\\q&|q|^2\end{bmatrix}$ 的行列式为 $|q|^2-|q|^2=0$、秩塌缩为 $1$。此时两方向被锁成单一合成向量，普通 MUSIC 会彻底失灵（[E04-20](#e04-20) 给出了双麦相干反射在 $14.48^\circ$ 打出假峰的反例）。

怎样打破这种相位锁定？直觉上，如果把一条均匀线阵拆成若干个相互平移的重叠短子阵，同一个波前每次向右挪一格，**不同入射角乘上的相位旋转步进各不相同**；把各子阵协方差平均起来，就能把锁死的相干交叉项错开、重新撑出满秩信号子空间。

先看极简 $4$ 麦例子（完整手算见 [E04-04](#e04-04)）：两个同相完全相干源分别在 $\mp 30^\circ$ 时，全阵合成向量为 $\vec v=[2,0,-2,0]^\top$（秩 $1$）；切出前 $3$ 麦 $\vec u_1=[2,0,-2]^\top$ 与后 $3$ 麦 $\vec u_2=[0,-2,0]^\top$，两向量恰好正交，平均协方差 $\frac{1}{2}(\vec u_1\vec u_1^H+\vec u_2\vec u_2^H)$ 的特征值立即恢复为 $[4,2,0]$（秩 $2$）。

将这一机制写成一般代数形式，即 [Shan、Wax 与 Kailath（*IEEE TASSP*, 1985）](https://doi.org/10.1109/TASSP.1985.1164649) 的**前向空间平滑（FSS）**：把 $M$ 元均匀线阵切为 $L$ 个重叠 $P$ 元子阵（$P=M-L+1$），记各源相邻阵元相位步进 $\psi_k=\frac{2\pi d}{\lambda}\sin\theta_k$，组成酉对角阵 $\mathbf D=\operatorname{diag}(e^{+\mathrm{j}\psi_1},\ldots,e^{+\mathrm{j}\psi_K})$（满足 $\mathbf D^H=\mathbf D^{-1}$）。

由于第 $l$ 个子阵相对首子阵整体右移 $l-1$ 格，每个阵元导向均乘上 $e^{+\mathrm{j}(l-1)\psi_k}$，故子阵流形满足 $\mathbf A^{(l)}=\mathbf A_P\mathbf D^{l-1}$（$l=1,\ldots,L$）。利用 $(\mathbf D^{l-1})^H=\mathbf D^{-(l-1)}$ 对 $L$ 个子阵协方差取平均：

$$\begin{aligned}
\mathbf R_{\mathrm f}
&=\frac{1}{L}\sum_{l=1}^{L}\mathbf R_{xx}^{(l)}\\
&=\mathbf A_P\overline{\mathbf R}_{ss}\mathbf A_P^H+\sigma^2\mathbf I_P,\\
\overline{\mathbf R}_{ss}
&=\frac{1}{L}\sum_{l=1}^{L}\mathbf D^{l-1}\mathbf R_{ss}\mathbf D^{-(l-1)}.
\end{aligned}$$

当全部 $K$ 个源完全相干（$\mathbf R_{ss}=\vec c\vec c^H$，$c_k\ne 0$）时，定义 $L\times K$ 范德蒙德矩阵 $[\mathbf V_L]_{l,k}=(e^{+\mathrm{j}\psi_k})^{l-1}$（$l=1,\ldots,L$），将各子阵相干幅度列拼成 $\mathbf C_{\mathrm f}$，即可把平滑源协方差写成 Gram 形式：

$$\begin{aligned}
\mathbf C_{\mathrm f}
&=[\vec c,\,\mathbf D\vec c,\,\ldots,\,\mathbf D^{L-1}\vec c]
=\operatorname{diag}(\vec c)\mathbf V_L^\top,\\
\overline{\mathbf R}_{ss}
&=\frac{1}{L}\mathbf C_{\mathrm f}\mathbf C_{\mathrm f}^H.
\end{aligned}$$

只要子阵数 $L\ge K$ 且各源无空间混叠（$e^{+\mathrm{j}\psi_k}$ 互异），$L\times K$ 范德蒙德阵 $\mathbf V_L$ 列满秩，就能将源协方差恢复为满秩 $K$。

再结合保留至少一维噪声子空间的条件 $P>K$，联立 $M=P+L-1\ge (K+1)+K-1=2K$ 可知，前向平滑至少需要 $M\ge 2K$ 只麦克风，至多分辨 $\lfloor M/2\rfloor$ 个完全相干源，有效孔径缩至 $(P-1)d$。

利用均匀线阵的中心对称性，[Pillai 与 Kwon（*IEEE TASSP*, 1989）](https://doi.org/10.1109/29.17496) 提出**前后向空间平滑（FBSS）**。引入反对角全 $1$ 的 $P\times P$ 实对称交换阵 $\mathbf J$（满足 $\mathbf J^H=\mathbf J$ 与 $\mathbf J^2=\mathbf I_P$）：把导向矢量共轭后倒序排列，其第 $p$ 项（$p=1,\dots,P$）满足 $e^{-\mathrm{j}(P-p)\psi}=e^{-\mathrm{j}(P-1)\psi}e^{+\mathrm{j}(p-1)\psi}$。

因此流形精确满足 $\mathbf J\vec a_P^*(\theta)=e^{-\mathrm{j}(P-1)\psi}\vec a_P(\theta)$，写为矩阵即 $\mathbf J\mathbf A_P^*=\mathbf A_P\mathbf D^{-(P-1)}$。将前向平滑矩阵与其共轭倒序副本平均：

$$\mathbf R_{\mathrm{fb}}=\frac{1}{2}\big(\mathbf R_{\mathrm f}+\mathbf J\mathbf R_{\mathrm f}^*\mathbf J\big).\tag{4-18}$$

利用 $(\mathbf A_P\overline{\mathbf R}_{ss}\mathbf A_P^H)^*=\mathbf A_P^*\overline{\mathbf R}_{ss}^*(\mathbf A_P^*)^H$、$\mathbf J^H=\mathbf J$、$\mathbf J\mathbf A_P^*=\mathbf A_P\mathbf D^{-(P-1)}$ 及 $\mathbf D^*=\mathbf D^{-1}$ 逐步展开共轭倒序项（指数合并为 $-(P-1)-(l-1)=-(P+l-2)$）：

$$\begin{aligned}
\mathbf J\mathbf R_{\mathrm f}^*\mathbf J
&=(\mathbf J\mathbf A_P^*)\overline{\mathbf R}_{ss}^*(\mathbf J\mathbf A_P^*)^H\\
&\quad+\sigma^2\mathbf J\mathbf I_P\mathbf J\\
&=\mathbf A_P\!\Bigl(\frac{1}{L}\sum_{l=1}^{L}\mathbf D^{-(P+l-2)}\\
&\qquad\times\mathbf R_{ss}^*\mathbf D^{+(P+l-2)}\Bigr)\!\mathbf A_P^H
+\sigma^2\mathbf I_P.
\end{aligned}$$

这等价于在 $\mathbf C_{\mathrm f}$ 旁再拼入 $L$ 列共轭倒序向量 $\mathbf D^{-(P+l-2)}\vec c^*$，记为 $\mathbf C_{\mathrm b}$。恢复 $K$ 维信号子空间须满足 $\mathbf A_P$ 列满秩、$\operatorname{rank}[\mathbf C_{\mathrm f},\mathbf C_{\mathrm b}]=K$ 与 $P\ge K+1$。列数条件 $2L\ge K$ 是必要条件；在一般非简并相位下，最少阵元数可从 FSS 的 $2K$ 降至 **$M\ge\lceil 3K/2\rceil$**，容量升至 **$\lfloor 2M/3\rfloor$**。

但需要留意退化边界：空间平滑依赖规则平移对称阵列并会付出孔径代价，且 FBSS 在特定相干相位下仍可能掉秩。例如 $K=3,L=2,P=4$ 且 $\vec c=\mathbf D^{-(P+L-2)/2}\vec 1$ 时，后向两列恰为前向两列的倒序，拼接秩至多为 $2$；$K=2$ 的简并相位反例同样见 [E04-04](#e04-04)。

#### root-MUSIC：均匀线阵多项式求根

对于均匀线阵，**root-MUSIC 多项式求根**可以把角度网格扫描改写为复平面上的代数多项式求根（Z 平面单位圆几何见[附录 C §18.2 图 117(a)](18_appendix-advanced-math.md#sec-18-2)）。令复变量 $z=e^{+\mathrm{j}\frac{2\pi d}{\lambda}\sin\theta}$，导向矢量为 $\vec a(z)=[1,z,\ldots,z^{M-1}]^\top$，记噪声正交投影阵 $\mathbf Q=\mathbf E_n\mathbf E_n^H$。

下面分五步把单位圆上的 MUSIC 分母转化为可解析求根的多项式：

**步骤 1：单位圆解析延拓**。当 $z$ 落在单位圆 $|z|=1$ 上时，恒有 $z^*=1/z=z^{-1}$，因此共轭转置 $\vec a^H(z)=[1,z^*,\ldots,(z^*)^{M-1}]$ 与解析行向量 $\vec a^\top(z^{-1})=[1,z^{-1},\ldots,z^{-(M-1)}]$ 完全一致。

用 $\vec a^\top(z^{-1})$ 替换 $\vec a^H(z)$，便把分母延拓为定义在非零复平面上的有理函数 $f(z)=\vec a^\top(z^{-1})\mathbf Q\vec a(z)=\sum_{m,n}Q_{mn}z^{n-m}$。沿各条对角线合并同幂次并通乘 $z^{M-1}$ 消去负幂，得到 $2(M-1)$ 次多项式：

$$\begin{aligned}
c_r&=\sum_{n-m=r}Q_{mn}\quad\big(-(M-1)\le r\le M-1\big),\\
p(z)&=z^{M-1}f(z)=z^{M-1}\sum_{r=-(M-1)}^{M-1}c_r z^r=0.
\end{aligned}\tag{4-19}$$

**步骤 2：系数共轭对称性**。因为噪声投影阵 $\mathbf Q=\mathbf E_n\mathbf E_n^H$ 满足厄米性 $Q_{mn}=Q_{nm}^*$，交换求和指标 $(m,n)$ 直接证得系数共轭对称：

$$\begin{aligned}
c_{-r}&=\sum_{n-m=-r}Q_{mn}=\sum_{m-n=r}Q_{nm}^*\\
&=\left(\sum_{n'-m'=r}Q_{m'n'}\right)^*=c_r^*.
\end{aligned}$$

**步骤 3：共轭倒数镜像根证明与极坐标几何**。对任意非零复数 $z_0$，把 $1/z_0^*$ 代入 $f(z)$ 并取复共轭，再利用 $c_r^*=c_{-r}$ 与换元 $q=-r$：

$$\begin{aligned}
&\bigl(f(1/z_0^*)\bigr)^*\\
&\qquad=\left(\sum_{r=-(M-1)}^{M-1}c_r(z_0^*)^{-r}\right)^*\\
&\qquad=\sum_{r=-(M-1)}^{M-1}c_r^*z_0^{-r}\\
&\qquad=\sum_{r=-(M-1)}^{M-1}c_{-r}z_0^{-r}\\
&\qquad=\sum_{q=-(M-1)}^{M-1}c_qz_0^q=f(z_0).
\end{aligned}$$

因此 $f(z_0)=0\iff f(1/z_0^*)=0$：所有不在单位圆上的根必成共轭倒数对出现。用极坐标写成 $z_0=\rho e^{\mathrm{j}\phi}$ 后，它的配对根为 $1/z_0^*=\rho^{-1}e^{\mathrm{j}\phi}$——两者拥有**完全相同的辐角 $\phi$**、**互为倒数的半径**（$(\rho,\phi)\leftrightarrow(\rho^{-1},\phi)$），沿同一射线对称跨立在单位圆内外。

**步骤 4：无噪真源为何是单位圆上的二重根**。沿单位圆取 $z=e^{\mathrm{j}\psi}$，函数 $f(e^{\mathrm{j}\psi})=\|\mathbf E_n^H\vec a(e^{\mathrm{j}\psi})\|_2^2\ge 0$ 是光滑的非负实函数。在无噪真源 $z_0=e^{\mathrm{j}\psi_k}$ 处它触及全局最小值 $0$，函数值与切向一阶导数必须同时为零：

$$\begin{aligned}
f(z_0)&=0,\\
\left.\frac{\mathrm{d}}{\mathrm{d}\psi}f(e^{\mathrm{j}\psi})\right|_{\psi_k}
&=\mathrm{j}z_0f'(z_0)=0\\
&\Longrightarrow\;f'(z_0)=0.
\end{aligned}$$

因此每个无噪真源都是位于 $|z|=1$ 上的**二重根**；加入有限快拍噪声后，该二重根沿同一射线裂成紧贴单位圆内外的一对镜像根 $(\rho e^{\mathrm{j}\phi},\rho^{-1}e^{\mathrm{j}\phi})$。

**步骤 5：角度反算与三麦极简核验**。对每对共轭倒数根保留单位圆内的代表根，再选取最接近单位圆的 $K$ 对；无噪时圆上的二重根对应一个方向。对于闭角域 $[-90^\circ,90^\circ]$，$d<\lambda/2$ 时可从辐角主值 $\arg z_k\in(-\pi,\pi]$ 唯一反算方位角。若 $d=\lambda/2$，两个端射方向都给出 $z=-1$，此时用 $(-90^\circ,90^\circ]$ 表示可区分的角度，两端射共用 $+90^\circ$ 这一代表值：

$$\hat\theta_k=\arcsin\!\left(\frac{\lambda}{2\pi d}\arg z_k\right).$$

拿算例 4-4 的 $M=3$ 半波距单源（$0^\circ$）检验（详细推导见 [E04-19](#e04-19)）：由 $\mathbf Q=\mathbf I_3-\frac{1}{3}\vec 1\vec 1^\top$ 算得 $c_0=2,c_{\pm 1}=-2/3,c_{\pm 2}=-1/3$，四次多项式精确分解为 $p(z)=-\frac{1}{3}(z-1)^2(z^2+4z+1)$。它的四个根一目了然：单位圆上的二重根 $z_{1,2}=1$（$\arg z_1=0\Rightarrow\hat\theta=0^\circ$）代表真源，而互为倒数的实根 $z_{3,4}=-2\pm\sqrt 3$（约 $-0.268$ 与 $-3.732$）远离单位圆，是噪声自由度衍生的废根。

> **宽带非相干叠加（NormMUSIC 与分母聚合）**：语音跨越多频点时，简单的非相干推广是先对各频点伪谱除以各自峰值归一再平均（如 `NormMUSIC`），但纯噪声平坦频点归一后仍会引入满幅底噪。另一种更稳健的做法是直接对噪声投影分母做跨频聚合 $P_{\mathrm{incoh}}(\theta)=\big[\sum_f\|\mathbf E_n^H(f)\vec a(f,\theta)\|_2^2\big]^{-1}$，不人为抬高高噪频点权重，工程上均宜配合高信噪比频点筛选。

**阅读跳转提示**：若按本节首部“初读必看”路线学习，读完 MUSIC、空间平滑与 root-MUSIC 后，可先直跳 [§4.6.5 声源个数估计（AIC 与 MDL）](#sec-4-6-5) 补齐源数 $K$ 的判定准则；§4.6.2～§4.6.4 的进阶专题可在工程需要时回头细读。

<a name="sec-4-6-2"></a>

#### 4.6.2 旋转不变子空间法（LS/TLS-ESPRIT 与 UCA-ESPRIT） [★★ 进阶]

如果阵列具备**平移不变子阵结构**（例如均匀线阵的前 $P$ 只麦克风与平移 $\Delta d$ 后的后 $P$ 只麦克风），[Roy 与 Kailath（*IEEE TASSP*, 1989）](https://doi.org/10.1109/29.32276) 提出的 ESPRIT 无需扫描网格，直接由一个 $K\times K$ 矩阵的特征值闭式反演所有方向。

核心物理直觉很干净：把子阵沿轴平移 $\Delta d$ 后，第 $k$ 个声源的导向矢量仅仅整体乘上一个单位模复相位旋转因子 $\zeta_k=e^{+\mathrm{j}\psi_k}$（其中实相移 $\psi_k=2\pi\Delta d\sin\theta_k/\lambda$）。尽管特征分解把 $K$ 个声源的导向矢量通过某个未知可逆矩阵 $\mathbf T$ 混合在一起，但这些复旋转因子并没有丢失，而是藏在两个子阵信号子空间之间的相似变换矩阵特征值里。

先用三麦单源玩具例把这一过程算活：半波长间距下 $30^\circ$ 真源导向矢量为 $\vec a=[1,\mathrm{j},-1]^\top$。取前两行 $\vec e_1=[1,\mathrm{j}]^\top$ 与后两行 $\vec e_2=[\mathrm{j},-1]^\top$，直接看出 $\vec e_2=\mathrm{j}\,\vec e_1$，旋转因子 $\Psi=\zeta_1=\mathrm{j}$ 的辐角为 $+\pi/2$，代入 $\arcsin((\pi/2)/\pi)$ 即精确解得 $30^\circ$，一步未扫网格。

下面给出多源一般推导。实现前提是从**同一个全阵协方差 $\hat{\mathbf R}_{xx}$** 提取统一信号子空间 $\mathbf E_s\in\mathbb C^{M\times K}$，再用选行矩阵 $\mathbf J_1,\mathbf J_2\in\mathbb R^{P\times M}$ 截出两个子块，不能对两子阵各自独立做特征分解。

在满秩白噪假设下，$\mathbf E_s$ 的 $K$ 列标准正交特征向量与 $\mathbf A$ 的 $K$ 列导向矢量**张成同一个 $K$ 维信号子空间**。因此两组基之间必存在唯一可逆换基矩阵 $\mathbf T\in\mathbb C^{K\times K}$ 使 $\mathbf E_s=\mathbf A\mathbf T$；同时平移不变性给出 $\mathbf A_2=\mathbf A_1\mathbf D$，其中 $\mathbf D=\operatorname{diag}(\zeta_1,\ldots,\zeta_K)$。

只要子阵流形自身满足列满秩 $\operatorname{rank}(\mathbf A_1)=K$（仅全阵 $\mathbf A$ 满列秩并不足够），就能由 $\mathbf E_{s1}=\mathbf A_1\mathbf T$ 解出 $\mathbf A_1=\mathbf E_{s1}\mathbf T^{-1}$，代回 $\mathbf E_{s2}=\mathbf A_1\mathbf D\mathbf T$ 消去 $\mathbf A_1$，得到旋转不变方程与角度反演式：

$$\begin{aligned}
\mathbf E_{s1}&=\mathbf J_1\mathbf E_s=\mathbf A_1\mathbf T,\qquad
\mathbf E_{s2}=\mathbf J_2\mathbf E_s=\mathbf A_1\mathbf D\mathbf T,\\
\mathbf E_{s2}&=\mathbf E_{s1}\boldsymbol\Psi,\qquad
\boldsymbol\Psi=\mathbf T^{-1}\mathbf D\mathbf T.
\end{aligned}\tag{4-20}$$

$$\begin{aligned}
u_k&=\frac{\lambda\arg\hat\zeta_k}{2\pi\Delta d},\qquad
\theta_k=\arcsin(u_k).
\end{aligned}\tag{4-21}$$

为什么未知换基阵 $\mathbf T$ 完全不改变特征值？记第 $k$ 个标准单位列向量为 $\vec e_k\in\mathbb R^K$（满足 $\mathbf D\vec e_k=\zeta_k\vec e_k$），对非零向量 $\mathbf T^{-1}\vec e_k$ 左乘 $\boldsymbol\Psi=\mathbf T^{-1}\mathbf D\mathbf T$：

$$\begin{aligned}
\boldsymbol\Psi(\mathbf T^{-1}\vec e_k)
&=(\mathbf T^{-1}\mathbf D\mathbf T)(\mathbf T^{-1}\vec e_k)\\
&=\mathbf T^{-1}(\mathbf D\vec e_k)\\
&=\mathbf T^{-1}(\zeta_k\vec e_k)
=\zeta_k(\mathbf T^{-1}\vec e_k).
\end{aligned}$$

因此 $\boldsymbol\Psi$ 与 $\mathbf D$ 共享完全相同的 $K$ 个复特征值 $\zeta_1,\ldots,\zeta_K$（即便在非正交基下 $\boldsymbol\Psi$ 一般不是酉矩阵，见 [E04-13](#e04-13)）。反演时，主值支 $\arg\hat\zeta_k\in(-\pi,\pi]$ 在 $\Delta d<\lambda/2$ 时可区分闭角域中的两个端射方向；在 $\Delta d=\lambda/2$ 时两端射共享相位 $\pi$；不要对 $\arg\hat\zeta_k$ 取绝对值，否则左右正负角会混为一谈；若两子阵次序对调，旋转相位变共轭，式(4-21)右端添负号即可。

**最小二乘（LS）与总体最小二乘（TLS）ESPRIT**。有限快拍有噪时，$\mathbf E_{s1}$ 与 $\mathbf E_{s2}$ 均含扰动。LS-ESPRIT 把扰动全部归到 $\mathbf E_{s2}$，最小化 $\|\mathbf E_{s2}-\mathbf E_{s1}\boldsymbol\Psi\|_F^2$，闭式解为伪逆乘积 $\mathbf E_{s1}^{+}\mathbf E_{s2}$。

**TLS-ESPRIT** 则对称地兼顾两子块扰动。观察无噪模型 $\mathbf E_{s2}=\mathbf E_{s1}\boldsymbol\Psi$：把它改写为齐次形式 $[\mathbf E_{s1},\,\mathbf E_{s2}]\begin{bmatrix}\boldsymbol\Psi\\-\mathbf I_K\end{bmatrix}=\mathbf 0$，说明横向拼接矩阵 $\mathbf E=[\mathbf E_{s1},\,\mathbf E_{s2}]\in\mathbb C^{P\times 2K}$ 秩恰为 $K$。

有噪时对 $\mathbf E$ 做奇异值分解 $[\mathbf E_{s1},\,\mathbf E_{s2}]=\mathbf U\boldsymbol\Sigma\mathbf V^H$，等价于对 $2K\times 2K$ 矩阵 $\mathbf E^H\mathbf E$ 做特征分解。由 Eckart–Young–Mirsky 定理（见[附录 C §18.3.1](18_appendix-advanced-math.md#sec-18-3-1)），保留前 $K$ 阶奇异三元组得到的最佳秩 $K$ 逼近 $[\hat{\mathbf E}_{s1},\,\hat{\mathbf E}_{s2}]$ 使总 Frobenius 扰动最小。

它的精确 $K$ 维右零空间由右奇异矩阵分块 $\mathbf V=\begin{bmatrix}\mathbf V_{11}&\mathbf V_{12}\\\mathbf V_{21}&\mathbf V_{22}\end{bmatrix}$ 的后 $K$ 列张成，即 $\hat{\mathbf E}_{s1}\mathbf V_{12}+\hat{\mathbf E}_{s2}\mathbf V_{22}=\mathbf 0$。当 $\mathbf V_{22}$ 可逆时右乘 $\mathbf V_{22}^{-1}$ 便得到：

$$\begin{aligned}
\widehat{\boldsymbol\Psi}_{\mathrm{LS}}&=\mathbf E_{s1}^{+}\mathbf E_{s2},\\
\widehat{\boldsymbol\Psi}_{\mathrm{TLS}}&=-\mathbf V_{12}\mathbf V_{22}^{-1}.
\end{aligned}\tag{4-22}$$

编程截取重叠子阵（如 `E_s[:-1]` 与 `E_s[1:]`）时，若后续要对行做原地加权缩放，应先显式复制子块数组，避免共享内存导致原地修改污染另一子阵。ESPRIT 的失效边界包括子阵分别分解、$\operatorname{rank}(\mathbf A_1)<K$、未平滑的相干多径以及 $\Delta d>\lambda/2$ 引发的主值折叠。

**均匀圆阵相位模式 ESPRIT（UCA-ESPRIT）**。考虑半径为 $r$ 的 $M$ 元开放均匀圆阵，设阵元极角 $\gamma_m=2\pi m/M$、水平面数学极角 $\varphi=\pi/2-\theta$、波数 $\kappa=2\pi f/c$。它的导向分量 $a_m(\varphi)=e^{+\mathrm{j}\kappa r\cos(\varphi-\gamma_m)}$ 在阵元域并无平移不变性。

解决思路是把圆周上的空间信号做一次离散傅里叶变换（转入**相位模式波束空间**），再把与频率相关的贝塞尔径向增益除掉，使入射角 $\varphi$ 变成按模式阶数 $n$ 均匀步进的范德蒙德序列 $e^{-\mathrm{j}n\varphi}$。例如取一阶三模式 $n\in\{-1,0,+1\}$ 时，均衡后的模式导向向量近似为 $[e^{+\mathrm{j}\varphi},1,e^{-\mathrm{j}\varphi}]^\top$，相邻两行之间恰好相差固定旋转因子 $e^{-\mathrm{j}\varphi}$，与三元均匀线阵完全同构。

下面写出从雅可比—安格尔（Jacobi–Anger）级数到相位模式的完整展开。将平面波按柱贝塞尔函数展开为 $a_m(\varphi)=\sum_{\ell=-\infty}^{\infty}\mathrm{j}^\ell J_\ell(\kappa r)e^{\mathrm{j}\ell(\gamma_m-\varphi)}$，代入离散圆谐波变换行向量 $f_{n,m}=\frac{1}{M}e^{-\mathrm{j}n\gamma_m}$：

$$\begin{aligned}
b_n(\varphi)
&=\frac{1}{M}\sum_{m=0}^{M-1}e^{-\mathrm{j}n\gamma_m}a_m(\varphi)\\
&=\sum_{\ell=-\infty}^{\infty}\mathrm{j}^\ell J_\ell(\kappa r)e^{-\mathrm{j}\ell\varphi}\\
&\quad\times\left(\frac{1}{M}\sum_{m=0}^{M-1}e^{\mathrm{j}(\ell-n)\frac{2\pi m}{M}}\right).
\end{aligned}$$

利用单位根离散正交性：括号内求和仅在 $\ell=n+qM$（$q\in\mathbb Z$）时等于 $1$，其余阶数全为 $0$。拆出 $q=0$ 主项与 $q\ne 0$ 混叠残项，并在避开柱贝塞尔零点 $J_n(\kappa r)=0$ 时乘以径向均衡权 $w_n=1/[\mathrm{j}^n J_n(\kappa r)]$（记 $\mathbf B_{\mathrm{pm}}=\mathbf W_r\mathbf F_h$），便得到相位模式平移关系：

$$\begin{aligned}
b_n(\varphi)
&=\frac{1}{M}\sum_{m=0}^{M-1}e^{-\mathrm{j}n\gamma_m}a_m(\varphi)\\
&=\mathrm{j}^n J_n(\kappa r)e^{-\mathrm{j}n\varphi}+\epsilon_n(\varphi),\\
\epsilon_n(\varphi)
&=\sum_{q\ne 0}\mathrm{j}^{n+qM}J_{n+qM}(\kappa r)e^{-\mathrm{j}(n+qM)\varphi},\\
\tilde{\vec a}(\varphi)
&=\mathbf B_{\mathrm{pm}}\vec a(\varphi)\\
&\approx\big[e^{+\mathrm{j}N_m\varphi},\ldots,1,\ldots,e^{-\mathrm{j}N_m\varphi}\big]^\top,\\
\tilde{\vec a}_2(\varphi)
&\approx e^{-\mathrm{j}\varphi}\tilde{\vec a}_1(\varphi).
\end{aligned}\tag{4-23}$$

因为柱贝塞尔函数 $|J_\ell(\kappa r)|$ 在阶数 $|\ell|>\kappa r$ 后迅速衰减（见[附录 C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)），取模式阶 $|n|\le N_m$ 时，经验条件 $M>2\kappa r+2$ 可将首阶圆周折叠混叠 $|J_{n\pm M}(\kappa r)|$ 压至极低。

不过径向均衡矩阵 $\mathbf B_{\mathrm{pm}}$ 不是酉变换：即便阵元噪声为白噪声 $\sigma^2\mathbf I$，模式域噪声协方差也会变为 $\sigma^2\mathbf B_{\mathrm{pm}}\mathbf B_{\mathrm{pm}}^H$。对等角采样且互异的模式，该噪声协方差为对角阵 $\sigma^2\operatorname{diag}(|w_n|^2)/M$，各模式方差不再相等。

因此应先按该噪声模型白化后提取信号子空间，再撤销白化回到原模式坐标，才能套用式(4-23)的平移关系（若阵元噪声本身有色，还须代入对应噪声协方差）。即便在无噪理想算例中，有限阵元圆阵仍会保留高阶圆周混叠误差。

这里展示的是水平面 1D 径向均衡相位模式 ESPRIT；[Mathews 与 Zoltowski（*IEEE TSP*, 1994）](https://doi.org/10.1109/78.317861) 原文面向未知俯仰角的二维定位，借柱贝塞尔递推恒等式在实值波束空间构造封闭方程，避开了未知俯仰角下 $J_n(\kappa r\sin\vartheta)$ 无法直接求逆的问题。开放圆阵的硬失效边界在于 $J_n(\kappa r)=0$ 处的奇异零频，商用智能音箱常借助刚性圆柱或球壳散射消除这些零点（数值验证与 $M=8$ 对照 $M=4$ 混叠见 [E04-22](#e04-22)）。

<a name="sec-4-6-3"></a>

#### 4.6.3 宽带相干子空间聚焦（CSSM / RSS / WAVES / TOPS） [★★ 进阶]

语音跨越数千赫兹带宽，同一入射角在不同频点 $f_j$ 对应不同导向矢量。**相干信号子空间方法（CSSM）**由 [Wang 与 Kaveh（*IEEE TASSP*, 1985）](https://doi.org/10.1109/TASSP.1985.1164667)提出：选定参考频率 $f_0$，用 $M\times M$ 聚焦矩阵 $\mathbf T_j$ 将各频点流形对齐至 $\mathbf T_j\mathbf A_j\approx\mathbf A_0$ 后再跨频平均协方差。记聚焦流形 $\widetilde{\mathbf A}_j=\mathbf T_j\mathbf A_j$，跨 $J$ 个频点等权平均后的总协方差与噪声协方差为

$$\begin{aligned}
\mathbf R_{xx,s,f}&=\frac{1}{J}\sum_{j=1}^J\widetilde{\mathbf A}_j\mathbf R_{ss,j}\widetilde{\mathbf A}_j^H,\\
\mathbf R_{nn,f}&=\frac{1}{J}\sum_{j=1}^J\sigma_j^2\mathbf T_j\mathbf T_j^H,\\
\mathbf R_{xx,f}&=\mathbf R_{xx,s,f}+\mathbf R_{nn,f}.
\end{aligned}\tag{4-24}$$

**为何聚焦矩阵优先选用酉矩阵（RSS 正交 Procrustes 构造）？** 看式(4-24)第二行：若 $\mathbf T_j$ 非酉（$\mathbf T_j\mathbf T_j^H\ne\mathbf I_M$），原本各向同性的空间白噪声会被拉扯成有色噪声，甚至在纯噪声方向放大出超过真实信号的最大特征值。图 48 直观展示了这一现象，两麦两频精确手算与白化阵 $\mathbf W$ 构造见 [E04-17](#e04-17)：

![图48 非酉聚焦后的信号与噪声特征值](../figures/fig48_focus_noise.png)

图 48 以双麦双频等权聚焦为例：取 $\mathbf T_1=\mathbf I_2$ 与非酉聚焦阵 $\mathbf T_2=\begin{bmatrix}2&-1\\-1&2\end{bmatrix}$，两者都严格保持正横目标导向 $\vec a=[1,1]^\top$ 不变，却将聚焦后总协方差与噪声协方差变为 $\mathbf R_{xx,f}=\begin{bmatrix}4&-1\\-1&4\end{bmatrix}$ 与 $\mathbf R_{nn,f}=\begin{bmatrix}3&-2\\-2&3\end{bmatrix}$。读图 48 时对比左右两幅柱状图：

- **图 48(a) 未白化的非酉聚焦**：虽精确保持了目标轴 $\vec a/\sqrt 2$ 的导向矢量（噪声功率 $1$、信号加噪声总功率 $3$），却在正交纯噪声轴 $\vec q/\sqrt 2$ 上将噪声功率放大到 $5$（高于目标轴总功率 $3$），导致普通特征分解把纯噪声轴误判为信号主方向；
- **图 48(b) 联合白化校正**：按聚焦噪声协方差 $\mathbf R_{nn,f}$ 同步白化后，两轴噪声底重新拉平为 $1$，目标轴总功率恢复为最高柱 $3$、正交噪声轴回落为 $1$，主特征方向顺利归位。

从源头保持噪声白度的办法是强制酉约束 $\mathbf T_j\mathbf T_j^H=\mathbf I_M$，即 [Hung 与 Kaveh（*IEEE TASSP*, 1988）](https://doi.org/10.1109/29.1655) 的**旋转信号子空间（RSS）聚焦**。先由粗扫选定初始聚焦角流形 $\mathbf A_j,\mathbf A_0$，在酉约束下展开 Frobenius 误差：

$$\begin{aligned}
\|\mathbf A_0-\mathbf T_j\mathbf A_j\|_F^2
&=\|\mathbf A_0\|_F^2+\|\mathbf A_j\|_F^2\\
&\quad-2\operatorname{Re}\operatorname{tr}(\mathbf T_j\mathbf A_j\mathbf A_0^H),
\end{aligned}$$

故最小化误差等价于最大化 $\operatorname{Re}\operatorname{tr}(\mathbf T_j\mathbf A_j\mathbf A_0^H)$。对交叉阵做奇异值分解 $\mathbf A(f_j)\mathbf A^H(f_0)=\mathbf U\boldsymbol\Sigma\mathbf V^H$，记酉矩阵 $\mathbf Z=\mathbf V^H\mathbf T_j\mathbf U$（其对角元满足 $\operatorname{Re}(Z_{ii})\le|Z_{ii}|\le 1$），利用迹的循环不变性展开：

$$\begin{aligned}
\operatorname{Re}\operatorname{tr}(\mathbf T_j\mathbf U\boldsymbol\Sigma\mathbf V^H)
&=\operatorname{Re}\operatorname{tr}\!\big((\mathbf V^H\mathbf T_j\mathbf U)\boldsymbol\Sigma\big)\\
&=\sum_{i=1}^{M}\sigma_i\operatorname{Re}(Z_{ii})
\le\sum_{i=1}^{M}\sigma_i.
\end{aligned}$$

等号在 $\mathbf Z=\mathbf V^H\mathbf T_j\mathbf U=\mathbf I_M$ 处取到，左乘 $\mathbf V$、右乘 $\mathbf U^H$ 得到最优酉聚焦矩阵 $\mathbf T_j=\mathbf V\mathbf U^H$；注意这里乘积次序是 $\mathbf V\mathbf U^H$ 而非 $\mathbf U\mathbf V^H$。验算 $\mathbf T_j\mathbf T_j^H=\mathbf V\mathbf U^H\mathbf U\mathbf V^H=\mathbf I_M$，白噪声协方差保持单位阵不变。

宽带聚焦后，**跨频平均可以削弱路径之间的相干性**。例如直达声与单条反射在各单频都完全相干，但固定路径时差 $\Delta\tau$ 会使相对相位 $e^{-\mathrm{j}2\pi f_j\Delta\tau}$ 随频率变化。若两条路径的导向矢量线性独立，且所选频点的路径复比例不同，聚焦后的平均可恢复秩 $2$。相干交叉项完全抵消还需要合适的相位和权重，图 49 就选取了抵消的例子（[E04-18](#e04-18)）。

![图49 相干源的两频导向与酉聚焦](../figures/fig49_coherent_frequency_rank.png)

读图 49 抓住秩从 $1$ 恢复到 $2$ 的前后反差：

- **图 49(a) 未聚焦状态**：$1\ \mathrm{kHz}$ 单频（蓝柱）、$3\ \mathrm{kHz}$ 单频（橙柱）与未聚焦直接跨频平均（绿柱）均只有一个非零大特征值 $8$，矩阵秩卡死在 $1$；
- **图 49(b) 酉置换聚焦后**：对 $3\ \mathrm{kHz}$ 通道施加已知酉置换对齐至 $1\ \mathrm{kHz}$ 流形后再跨频平均，恢复出两个等高的非零特征值 $4,4$ 与两个零特征值，重建了二维信号子空间与二维噪声子空间。

路径复比例若在各频点都相同，平均后仍为秩 $1$。例如频点取 $1$ 与 $3\ \mathrm{kHz}$，两路相对时差为 $0.5\ \mathrm{ms}$ 且幅度比恒定时，相位差跨频恰好转一整圈。可另选频点，或在阵列几何支持时考虑空间平滑。

围绕宽带子空间聚合，还有两条经典演进路线：

- **WAVES（加权信号子空间平均）**：由 [Di Claudio 与 Parisi（*IEEE TSP*, 2001）](https://doi.org/10.1109/78.950774)提出，将聚焦后的各频点信号子空间按信噪比权重加权拼接后再做总 SVD，抑制低信噪比频点的拖累。
- **TOPS（投影子空间正交性检验）**：由 [Yoon、Kaplan 与 McClellan（*IEEE TSP*, 2006）](https://doi.org/10.1109/TSP.2006.872581)提出，无需粗扫聚焦初值。它的直觉是“按候选方向把参考频点的信号子空间搬移到其他频点，再检验是否同时与各频点噪声子空间正交”。

    先用单源 $K=1$ 看清结构：参考频点信号子空间只含一列 $\vec e_s(f_0)=\vec a(f_0,\theta_1)/\sqrt M$。在导向约定 $a_m(f,\theta)=e^{-\mathrm{j}2\pi f\tau_{m1}(\theta)}$ 下，频移 $\Delta f_j=f_j-f_0$ 满足 $a_m(f_j,\theta)=e^{-\mathrm{j}2\pi\Delta f_j\tau_{m1}(\theta)}a_m(f_0,\theta)$。

    由此构造对角频率变换阵：

    $$\begin{aligned}
    \boldsymbol\Phi(\Delta f_j,\theta)
    &=\operatorname{diag}\!\Bigl(e^{-\mathrm{j}2\pi\Delta f_j\tau_{11}(\theta)},\\
    &\qquad\ldots,\,e^{-\mathrm{j}2\pi\Delta f_j\tau_{M1}(\theta)}\Bigr).
    \end{aligned}$$

    当候选角 $\theta=\theta_1$ 时，$\boldsymbol\Phi(\Delta f_j,\theta)\vec e_s(f_0)$ 与 $\vec a(f_j,\theta_1)/\sqrt M$ 一致，因此与各频点的噪声子空间 $\mathbf E_n(f_j)$ 正交。

    推广到一般 $K\ge 1$ 源：将参考信号子空间 $\mathbf E_s(f_0)\in\mathbb C^{M\times K}$ 搬移至各频点得 $\mathbf U_j(\theta)=\boldsymbol\Phi(\Delta f_j,\theta)\mathbf E_s(f_0)$，横向拼成 $K\times(J-1)(M-K)$ 维正交检验阵 $\mathbf D(\theta)$：

    $$\begin{aligned}
    \mathbf D(\theta)
    &=\Bigl[\mathbf U_1^H(\theta)\mathbf E_n(f_1),\\
    &\qquad\ldots,\,\mathbf U_{J-1}^H(\theta)\mathbf E_n(f_{J-1})\Bigr],\\
    P_{\mathrm{TOPS}}(\theta)&=\frac{1}{\sigma_{\min}\big(\mathbf D(\theta)\big)}.
    \end{aligned}\tag{4-25}$$

    为什么命中任一真源 $\theta_k$ 时 $\sigma_{\min}(\mathbf D(\theta_k))$ 会归零？因为 $\mathbf E_s(f_0)=\mathbf A(f_0)\mathbf T$ 中存在与频点 $j$ 无关的非零向量 $\vec v_k=\mathbf T^{-1}\vec e_k\in\mathbb C^K$，满足 $\mathbf E_s(f_0)\vec v_k=\vec a(f_0,\theta_k)$。

    两边左乘 $\boldsymbol\Phi(\Delta f_j,\theta_k)$ 后，对所有 $j=1,\ldots,J-1$ 同步成立 $\mathbf U_j(\theta_k)\vec v_k=\vec a(f_j,\theta_k)$，继而 $\vec v_k^H\mathbf U_j^H(\theta_k)\mathbf E_n(f_j)=\vec 0^\top$，于是 $\vec v_k^H\mathbf D(\theta_k)=\vec 0^\top$ 使 $\mathbf D(\theta_k)$ 行秩下降、最小奇异值趋零。

    $(J-1)(M-K)\ge K$ 是 $\mathbf D(\theta)$ 有可能达到满行秩的维度条件。实际还须检查非真源方向是否退化。

    例如取 $M=2$、$K=1$、$f_0=1\ \mathrm{kHz}$、$f_1=3\ \mathrm{kHz}$、$d=0.1715\ \mathrm m$ 和 $c=343\ \mathrm{m/s}$。真角 $-30^\circ$ 与候选 $+30^\circ$ 的频移相位相差 $2\pi$，两者给出相同的 $\boldsymbol\Phi$，因此 $1\times1$ 的 $\mathbf D(\theta)$ 在两个角都为零。

    实现时可按式(4-25)横向拼接，或纵向堆叠其共轭转置。选频与阵列几何决定这些歧义，实际效果也受源数估计和频点信噪比影响。原论文式 (37)～(38) 另给出用于减轻有限快拍子空间估计误差的投影，其阵元间距要求小于参与处理的最高频率对应的半波长。

<a name="sec-4-6-4"></a>

#### 4.6.4 强混响直达路径筛选（DPD / DP-RTF / CDR） [★★ 进阶]

与“把塌缩的秩撑回来”不同，强混响下另一条高效思路是利用语音时频稀疏性，**先筛出直达声占主导的干净时频格再定位**。开始前先澄清一个常见误区：**单频秩为 $1$ 或双麦相干度等于 $1$，并不代表只含直达声。**

当直达声 $\vec a$ 与单条强反射 $\beta\vec b$ 来自同一个声源 $S$ 时，单频合成接收向量 $(\vec a+\beta\vec b)S$ 的外积照样严格秩 $1$、通道相干模照样为 $1$，但主特征向量指向的是干涉后的合成方向而非直达方向（完整数值反例见 [E04-20](#e04-20)）。因此可靠的直达筛选必须引入跨频率、跨时间帧或扩散场相干先验：

1. **直达占优检验（DPD）**：[Nadiri 与 Rafaely（*IEEE/ACM TASLP*, 2014）](https://doi.org/10.1109/TASLP.2014.2337846) 在球面阵列球谐波域（空间方向与频率解耦）做局部“时间帧 × 邻近频点”平滑，计算局部相关矩阵最大与次大奇异值之比。单个方向路径占优时跨频平均保持近似秩 $1$（奇异值比高），多条可区分路径叠加则抬升次大奇异值。注意单条强反射本身也能通过这一检验，高比值只提供主导路径候选，不能单独证明其为物理直达声。[Rafaely 与 Alhaiany（*Signal Processing* 143:42–47, 2018）](https://doi.org/10.1016/j.sigpro.2017.08.010) 进一步提出基于声场方向性的快速 DPD，免去跨频平滑与 SVD 从而降低算力。
2. **直达路径相对传递函数（DP-RTF）**：由 [Li、Girin、Horaud 与 Gannot（*IEEE/ACM TASLP*, 2016）](https://www.gipsa-lab.grenoble-inp.fr/~laurent.girin/papers/Li_et_al_TASLP_2016.pdf) 提出。直觉上，房间长冲激响应在单个 STFT 频点上可近似为跨时间帧的短**卷积传递函数（CTF）**：首抽头对应最早到达的直达声，后续抽头对应延迟反射。以两抽头（$Q=2$）为例，两通道观测分别为 $x_p=a_0s_p+a_1s_{p-1}$ 与 $y_p=b_0s_p+b_1s_{p-1}$。

    利用两通道卷积交换律 $(a*y)_p=(b*x)_p$ 精确消去未知源序列 $s_p$，展开得到 $a_0y_p+a_1y_{p-1}=b_0x_p+b_1x_{p-1}$。两边同除以 $a_0\ne 0$ 并移项，便得到只含观测量的线性回归（注意取实转置 $\vec z_p^\top\vec g$ 而非共轭转置）：

    $$\begin{aligned}
    \vec z_p&=[x_p,\,x_{p-1},\,y_{p-1}]^\top,\\
    \vec g&=[b_0/a_0,\,b_1/a_0,\,-a_1/a_0]^\top,\\
    y_p&=\vec z_p^\top\vec g.
    \end{aligned}\tag{4-26}$$

    解出 $\vec g$ 的首分量 $g_0=b_0/a_0$ 即可剥离延迟反射抽头、提取直达相对传递比。该方法要求直达声与首条强反射相对分析窗长度可分，且观测设计矩阵具备持续激励与满列秩（五帧手算消元与恒幅纯音秩退化反例见 [E04-21](#e04-21)）。

3. **双麦盲相干扩散比加权（$\mathrm{CDR}_{\mathrm{nodir}}$）**：由 [Schwarz 与 Kellermann（*IEEE/ACM TASLP* 23(6):1006–1018, 2015, 式(25)）](https://doi.org/10.1109/TASLP.2015.2418571) 提出。物理直觉很巧：三维各向同性扩散混响场的双麦空间相干度仅由阵元间距决定，为已知实函数 $\Gamma_n(f)=\operatorname{sinc}(2fd/c)$（归一化定义 $\sin(\pi x)/(\pi x)$）；而未知方向平面波直达声的相干度恒为单位模复数 $\Gamma_s=e^{\mathrm{j}\phi_s}$。只要用 $|\Gamma_s|^2=1$ 消去未知角度相位 $\phi_s$，就能完全不知道声源方向而直接解出直达混响能量比 $\gamma$。

    先假设相干分量和扩散分量互不相关，且各分量在两支麦克风的功率分别相等。将总互谱和自谱分别写为两分量之和，令 $\gamma$ 为该频点的相干功率与扩散功率之比，得到混合复相干 $\Gamma_x=(\gamma\Gamma_s+\Gamma_n)/(\gamma+1)$，令 $u=1/\gamma>0$，移项解出 $\Gamma_s=\Gamma_x+u(\Gamma_x-\Gamma_n)$。两边取模平方并利用 $\Gamma_n\in\mathbb R$ 展开：

    $$\begin{aligned}
    1&=|\Gamma_x|^2+2u\big(|\Gamma_x|^2-\Gamma_n\operatorname{Re}\{\Gamma_x\}\big)\\
    &\quad+u^2|\Gamma_x-\Gamma_n|^2,
    \end{aligned}$$

    即二次方程 $au^2+2bu+c_0=0$。当 $\Gamma_x\ne\Gamma_n$ 且 $|\Gamma_x|<1$ 时，$a>0$、$c_0<0$，两根异号，唯一正根为 $u=(-b+\sqrt{b^2-ac_0})/a$。取倒数 $\gamma=1/u$ 并对分母有理化，得到下面的闭式解。有限 CDR 的可靠性权重为 $w_{\mathrm{CDR}}=\hat\gamma/(\hat\gamma+1)$。

    $$\begin{aligned}
    a&=|\Gamma_x-\Gamma_n|^2,\\
    b&=|\Gamma_x|^2-\Gamma_n\operatorname{Re}\{\Gamma_x\},\\
    c_0&=|\Gamma_x|^2-1,\\
    \widehat{\mathrm{CDR}}_{\mathrm{nodir}}&=\frac{b+\sqrt{b^2-ac_0}}{1-|\Gamma_x|^2}.
    \end{aligned}\tag{4-27}$$

    带一组有理数验算：设 $\Gamma_n=1/2,\Gamma_s=\mathrm{j},\gamma=2$，观测复相干为 $\Gamma_x=\frac{1}{6}+\frac{2}{3}\mathrm{j}$，代入式(4-27)精确还原 $\widehat{\mathrm{CDR}}_{\mathrm{nodir}}=2$ 与 $w_{\mathrm{CDR}}=2/3$（完整计算与边界检验见 [E04-23](#e04-23)）。

    边界直接用混合模型判断。在 $|\Gamma_n|<1$ 下，若 $\Gamma_x=\Gamma_n$，则为纯扩散，CDR 和权重均为 $0$。若 $|\Gamma_x|=1$，则为纯相干，CDR 趋于无穷，权重的极限为 $1$。

    双麦在直流处没有传播相位差，$\Gamma_s=\Gamma_n=1$，任意混合比例都得到相同的相干值。低频时两者也可能太接近，容易受误差影响。教学实现 `cdr_nodir` 用 $\epsilon$ 拒绝 $|\Gamma_n|\ge 1-\epsilon$ 的输入。

<a name="sec-4-6-5"></a>

#### 4.6.5 声源个数估计（AIC 与 MDL 信息准则）

上文 MUSIC、ESPRIT 与 TOPS 都以已知独立源数 $K<M$ 为前提：估少 $K$ 会把真实信号特征向量误划入噪声子空间、破坏正交性；估多 $K$ 则让纯噪声混入信号子空间催生假峰（且 ESPRIT 须满足 $K\le P\le M-1$）。最直观的**特征值间隙（eigen-gap）**法通过观察样本协方差降序特征值 $\hat\lambda_1\ge\cdots\ge\hat\lambda_M$ 寻找信号与平坦噪声底 $\sigma^2$ 的跳变台阶，但低信噪比或少快拍下尾部噪声特征值随机散开，手工阈值极易摇摆。

为免去手工阈值，[Wax 与 Kailath（*ICASSP*, 1984）](https://doi.org/10.1109/ICASSP.1984.1172389) 及 [*IEEE TASSP* 33(2):387–392, 1985](https://doi.org/10.1109/TASSP.1985.1164557)（两篇论文的公式编号略有不同）在零均值圆对称复高斯独立快拍（$N\ge M$ 保证样本特征值严格为正）、空间白噪声 $\mathbf R_{nn}=\sigma^2\mathbf I$（$\sigma^2>0$）假设下，推导出赤池信息准则（AIC）与最小描述长度（MDL）闭式评分。

**第一步：尾部算术/几何均值与最大似然失配项**。对候选源数 $k\in\{0,1,\ldots,M-1\}$，将末尾 $M-k$ 个较小特征值归入白噪声尾部，定义尾部算术均值 $a_k$ 与几何均值 $g_k$：

$$\begin{aligned}
a_k&=\frac{1}{M-k}\sum_{i=k+1}^{M}\hat\lambda_i,\\
g_k&=\left(\prod_{i=k+1}^{M}\hat\lambda_i\right)^{1/(M-k)}.
\end{aligned}\tag{4-28}$$

给定 $N$ 个独立同分布圆对称复高斯快拍 $\vec x_1,\ldots,\vec x_N\sim\mathcal{CN}(\vec 0,\mathbf R_k)$，其样本协方差为 $\hat{\mathbf R}_{xx}=\frac{1}{N}\sum_{n=1}^N\vec x_n\vec x_n^H$。由[第 0 章 §0.5.1](00_math-foundations.md#sec-0-5-1)并利用迹循环律 $\vec x_n^H\mathbf R_k^{-1}\vec x_n=\operatorname{tr}(\mathbf R_k^{-1}\vec x_n\vec x_n^H)$，联合负对数似然化为

$$\begin{aligned}
-\ln p(\vec x_1,\ldots,\vec x_N;\mathbf R_k)
&=NM\ln\pi+N\ln\det\mathbf R_k\\
&\quad+\sum_{n=1}^N\operatorname{tr}\!\big(\mathbf R_k^{-1}\vec x_n\vec x_n^H\big)\\
&=NM\ln\pi+N\Big[\ln\det\mathbf R_k
+\operatorname{tr}\!\big(\mathbf R_k^{-1}\hat{\mathbf R}_{xx}\big)\Big].
\end{aligned}$$

将候选模型写为谱分解 $\mathbf R_k=\mathbf U\boldsymbol\Lambda_k\mathbf U^H$，其降序特征值为 $\lambda_1\ge\cdots\ge\lambda_k\ge\sigma^2=\cdots=\sigma^2$。由于 $\ln\det\mathbf R_k$ 与特征基 $\mathbf U$ 无关，最小化迹项 $\operatorname{tr}(\mathbf R_k^{-1}\hat{\mathbf R}_{xx})$ 要求把模型特征向量与样本降序特征向量逐一对齐，从而将最大的倒数 $1/\sigma^2$ 配给最小的尾部特征值 $\hat\lambda_{k+1},\ldots,\hat\lambda_M$。

特征基对齐后，前 $k$ 项拆成彼此独立的标量函数 $\ln\lambda_i+\hat\lambda_i/\lambda_i$；对其求导并令 $1/\lambda_i-\hat\lambda_i/\lambda_i^2=0$，得出前 $k$ 个特征值的最大似然解恰为 $\lambda_i=\hat\lambda_i$（且自动满足 $\hat\lambda_k\ge a_k$），舍去常数 $NM\ln\pi$ 后目标化为

$$\begin{aligned}
&N\!\Bigl[\sum_{i=1}^k(\ln\hat\lambda_i+1)+(M-k)\ln\sigma^2\\
&\qquad+\frac{1}{\sigma^2}\sum_{i=k+1}^M\hat\lambda_i\Bigr].
\end{aligned}$$

对 $\sigma^2$ 求偏导并令其为零，有 $\frac{M-k}{\sigma^2}-\frac{1}{\sigma^4}\sum_{i=k+1}^M\hat\lambda_i=0$，解得最大似然噪声方差 $\hat\sigma^2=a_k$。将 $\hat\sigma^2=a_k$ 代回迹项：

$$\begin{aligned}
\operatorname{tr}(\mathbf R_k^{-1}\hat{\mathbf R}_{xx})
&=\sum_{i=1}^k\frac{\hat\lambda_i}{\hat\lambda_i}\\
&\quad+\sum_{i=k+1}^M\frac{\hat\lambda_i}{a_k}\\
&=k+(M-k)=M.
\end{aligned}$$

代回后并注意到式(4-28)中 $\sum_{i=k+1}^M\ln\hat\lambda_i=(M-k)\ln g_k$，扣除与 $k$ 无关的公共常数 $N(M+\sum_{i=1}^M\ln\hat\lambda_i)$，负对数似然残差精确化为：

$$\begin{aligned}
F_k&=N\!\left[(M-k)\ln a_k-\sum_{i=k+1}^M\ln\hat\lambda_i\right]\\
&=N(M-k)(\ln a_k-\ln g_k)
=N(M-k)\ln\!\left(\frac{a_k}{g_k}\right)\ge 0.
\end{aligned}$$

由算术—几何均值不等式（见[第 0 章 §0.1.2](00_math-foundations.md#sec-0-1-2)），$a_k\ge g_k>0$ 恒成立，当且仅当尾部特征值全相等时取等号 $F_k=0$；特别在 $k=M-1$ 处，尾部仅剩 $1$ 项故 $F_{M-1}\equiv 0$，如果不加复杂度惩罚，纯最大似然必然把所有自由度都归为信号而严重过拟合。

**第二步：逐项拆清实自由参数计数 $\nu_k=k(2M-k)+1$**。候选阶数 $k$ 的谱分解模型 $\mathbf R_k=\sigma^2\mathbf I_M+\sum_{i=1}^k(\lambda_i-\sigma^2)\vec u_i\vec u_i^H$ 的独立实自由度由五笔账构成：

1. **特征值与噪声底（$k+1$）**：$k$ 个实信号特征值加 $1$ 个公共噪声方差 $\sigma^2$；
2. **复特征向量原始分量（$2Mk$）**：$k$ 列 $M$ 维复向量各含实部与虚部；
3. **单位模长约束（$-k$）**：每列 $\|\vec u_i\|_2^2=1$ 扣去 $1$ 个实自由度；
4. **两两复正交约束（$-k(k-1)$）**：$\binom{k}{2}$ 对不同列满足 $\vec u_i^H\vec u_m=0$，每对锁死实部与虚部 $2$ 个实约束；
5. **单列全局相位不可观测性（$-k$）**：外积 $(e^{\mathrm{j}\phi_i}\vec u_i)(e^{\mathrm{j}\phi_i}\vec u_i)^H=\vec u_i\vec u_i^H$ 对 $k$ 个单列相位角完全不变。

五笔账合拢得 $\nu_k=(k+1)+2Mk-k-k(k-1)-k=k(2M-k)+1$。取 $M=4$ 核对随 $k$ 变化的部分 $k(2M-k)=k(8-k)$：$k=0,1,2,3$ 依次给出 $0,7,12,15$；加上共享的 $+1$ 即 $1,8,13,16$，到 $k=3$ 恰好占满 $4\times 4$ 厄米矩阵的全部 $M^2=16$ 个实自由度。

舍去各候选共同的常数项后，得到复高斯 AIC 与 MDL 评分公式（全部取自然对数 $\ln$；实值高斯模型系数不同，不可直接混套）：

$$\begin{aligned}
F_k&=N(M-k)\ln\!\left(\frac{a_k}{g_k}\right),\\
\mathrm{AIC}(k)&=2F_k+2k(2M-k),\\
\mathrm{MDL}(k)&=F_k+\frac{k(2M-k)}{2}\ln N,\\
\hat K&=\underset{0\le k<M}{\arg\min}\;\mathrm{Score}(k).
\end{aligned}\tag{4-29}$$

将 MDL 乘以 $2$ 换算到与 AIC 相同的两倍负对数似然标尺 $2F_k+k(2M-k)\ln N$，即可看清两者的取舍：当 $N\ge 8$ 时 $\ln N>2$，MDL 惩罚更重且大样本下严格相合；AIC 惩罚较轻，小样本或弱源下更不易漏检，但大样本下仍有固定非零过估概率。

**算例 4-5：手算验证 MDL 与 AIC 的决策分歧**

设 $M=4$、$N=100$，先在样本特征值 $[9,\,4,\,1.1,\,0.9]$ 上手算 MDL。以 $k=1$ 为例，尾部 $[4,1.1,0.9]$ 得 $a_1=2$、$g_1=3.96^{1/3}\approx 1.582092$，$F_1=300\ln(a_1/g_1)\approx 70.319752$，MDL 惩罚 $\frac{1}{2}\times 7\ln 100\approx 16.118096$，总分 $86.437847$。四行结果（未舍入中间量算完后保留六位小数）为：

| 候选 $k$ | 算术均值 $a_k$ | 几何均值 $g_k$ | 似然拟合项 $F_k$ | MDL 惩罚项 | $\mathrm{MDL}(k)$ 总分 |
|---:|---:|---:|---:|---:|---:|
| $0$ | $3.750000$ | $2.443343$ | $171.355476$ | $0.000000$ | $171.355476$ |
| $1$ | $2.000000$ | $1.582092$ | $70.319752$ | $16.118096$ | $86.437847$ |
| $2$ | $1.000000$ | $0.994987$ | $1.005034$ | $27.631021$ | **$28.636055$** |
| $3$ | $0.900000$ | $0.900000$ | $0.000000$ | $34.538776$ | $34.538776$ |

从 $k=1$ 到 $k=2$ 时，拟合失配骤降 $69.31$，远超惩罚增量 $11.51$；从 $k=2$ 到 $k=3$ 时，拟合仅降 $1.01$，抵不过惩罚增量 $6.91$，故锁定 $\hat K_{\mathrm{MDL}}=2$。若固定这组特征值而仅把公式参数改为 $N=4$，总分变为 $6.854219,7.664820,8.357968,10.397208$，MDL 会转而选 $0$。

再把末尾两特征值微拉开为 $[9,\,4,\,1.2,\,0.8]$（$N=100$），同场对照式(4-29)的 AIC 与 MDL：

| 候选 $k$ | 共同失配量 $F_k$ | AIC 惩罚 | $\mathrm{AIC}(k)$ 总分 | MDL 惩罚 | $\mathrm{MDL}(k)$ 总分 |
|---:|---:|---:|---:|---:|---:|
| $0$ | $174.432642$ | $0$ | $348.865283$ | $0.000000$ | $174.432642$ |
| $1$ | $73.396918$ | $14$ | $160.793835$ | $16.118096$ | $89.515013$ |
| $2$ | $4.082199$ | $24$ | $32.164399$ | $27.631021$ | **$31.713221$** |
| $3$ | $0.000000$ | $30$ | **$30.000000$** | $34.538776$ | $34.538776$ |

从 $k=2$ 到 $k=3$，AIC 拟合下降 $2F_2\approx 8.16$ 大于惩罚增量 $6$，选出 $\hat K_{\mathrm{AIC}}=3$；MDL 拟合下降 $4.08$ 仍低于惩罚增量 $6.91$，稳稳守在 $\hat K_{\mathrm{MDL}}=2$。由于两者标尺差一个系数 $2$，不应拿 AIC 的 $30.0$ 与 MDL 的 $31.71$ 跨准则比大小。

此外，空间有色噪声、强相干降秩（须与空间平滑联合设定源数上界 $K_{\max}$）以及高重叠 STFT 帧相关性都会打破独立白噪假设，详细重复抽样检验见章末练习 [E04-05](#e04-05) 与 [E04-06](#e04-06)。

> 从 GCC、SRP 到波束扫描和子空间法，以上路线都依赖明确的物理传播方程或二阶统计几何。面对极少快拍稀疏先验或强混响复杂声场，第 4.7 节展开稀疏重构与学习式定位。

<a name="sec-4-7"></a>

### 4.7 稀疏重构与学习式定位

前面几类方法都将声源定位建立在逐点扫描响应或分解多快拍样本协方差之上。当快拍数极少、甚至只有一个频域快拍时，可以引入“空间中同时发声的方向只有极少数”的**稀疏先验**；当房间强混响与复杂非平稳噪声难以用解析传播方程完整刻画时，则可借助带方向标签的数据训练**深度定位网络**。本节依次介绍这两条现代路线与工程实现注意事项（近场球面波前曲率模型失配与逆距离参数化已在 §4.4 展开）。

#### 过完备字典与 $\ell_1$ 稀疏重构（LASSO、L1-SVD 与 OMP）

把感兴趣的角度可见域离散化为 $N_g=N_{\mathrm{grid}}\gg M$ 个密集候选方向 $\{\theta_1,\ldots,\theta_{N_g}\}$，拼成过完备流形字典矩阵 $\boldsymbol\Phi=[\vec a(\theta_1),\ldots,\vec a(\theta_{N_g})]\in\mathbb C^{M\times N_g}$。在含噪单快拍模型 $\vec y=\boldsymbol\Phi\vec s+\vec v$ 下，将组合难解的 $\|\vec s\|_0\le K$ 约束松弛为凸 $\ell_1$ 正则化（复数 LASSO）：

$$\begin{aligned}
\hat{\vec s}&=\arg\min_{\vec s\in\mathbb C^{N_g}}\;
\frac{1}{2}\|\vec y-\boldsymbol\Phi\vec s\|_2^2+\mu\|\vec s\|_1,\\
\|\vec s\|_1&=\sum_{g=1}^{N_g}|s_g|.
\end{aligned}$$

为什么把 $\ell_0$ 换成凸的 $\ell_1$ 依然能压出零分量？几何上，$\ell_1$ 等值面是一个**带尖角的菱形（高维正轴体）**，尖角正指在各坐标轴上；二次数据拟合椭圆向外扩张时，大概率先撞到坐标轴上的尖角而非光滑侧边，自然把非声源格点压成精确零（复平面软阈值死区见[附录 C §18.4.3](18_appendix-advanced-math.md#sec-18-4-3)）。

阅读稀疏定位文献时，不宜把所有稀疏方法都贴上“单快拍、免源数”的统一标签。例如经典的 [L1-SVD（Malioutov 等, *IEEE TSP*, 2005）](https://doi.org/10.1109/TSP.2005.850882) 先对多快拍数据矩阵做 SVD 压缩至低维子空间，再用 $\ell_{2,1}$ 行联合稀疏范数求解：

$$\begin{aligned}
\|\mathbf S\|_{2,1}
&=\sum_{g=1}^{N_g}\|\mathbf S_{g,:}\|_2\\
&=\sum_{g=1}^{N_g}\sqrt{\sum_{\ell=1}^{L}|S_{g,\ell}|^2},
\end{aligned}$$

它先把同一角度行在各快拍上的幅度按 $\ell_2$ 汇总（鼓励各快拍共用同一活动方向），再沿角度维按 $\ell_1$ 求和（把非声源整行压零），兼顾了多快拍增益与稀疏支撑选择。

如果算力紧张、不想调用迭代凸求解器，最轻量的贪心稀疏基线是**正交匹配追踪（OMP）**：从初始残差 $\vec r=\vec y$ 出发，每一步挑出与当前残差内积模最大的字典列 $g^*=\arg\max_g|\vec a_g^H\vec r|$ 加入支撑集 $\mathcal S$，在已选原子上做一次最小二乘投影更新残差 $\vec r=\vec y-\boldsymbol\Phi_{\mathcal S}\hat{\vec s}_{\mathcal S}$，循环至选满 $K$ 个方向或残差低于噪声底。OMP 速度极快，但双源靠近时一旦前期选偏便无法回溯，而 $\ell_1$ 与 SBL 能全局联合权衡。

#### 稀疏贝叶斯学习（SBL） [★★ 进阶]

LASSO 需要手工调整全局正则系数 $\mu$；[Gerstoft 等（*IEEE SPL*, 2016）](https://doi.org/10.1109/LSP.2016.2598550) 将稀疏贝叶斯学习（SBL）引入阵列 DOA，其直觉是给每个候选网格方向 $g$ 分配各自独立的先验方差超参数 $\gamma_g\ge 0$——没有真实声源的方向会在迭代中自动把 $\gamma_g$ 压向零并自我剪枝。

用单网格原子 $\vec a_1$（$\|\vec a_1\|_2^2=M$）看一眼机理：含噪观测沿 $\vec a_1$ 的边缘方差为 $\sigma^2+M\gamma_1$，当实测投影功率低于噪声底时，最大边缘似然就会把 $\gamma_1$ 压为零。

在一般 $N_g$ 格点上，令对角先验方差阵 $\boldsymbol\Gamma_{\mathrm{sbl}}=\operatorname{diag}(\gamma_1,\ldots,\gamma_{N_g})$、$\vec s\sim\mathcal{CN}(\vec 0,\boldsymbol\Gamma_{\mathrm{sbl}})$ 且与白噪 $\vec v\sim\mathcal{CN}(\vec 0,\sigma^2\mathbf I_M)$ 独立。

对隐变量 $\vec s$ 做边缘化积分 $p(\vec x;\boldsymbol\gamma)=\int p(\vec x|\vec s)p(\vec s;\boldsymbol\gamma)\,\mathrm{d}\vec s$ 后，观测服从零均值复高斯分布 $\vec x\sim\mathcal{CN}(\vec 0,\boldsymbol\Sigma_x)$，其边缘观测协方差为

$$\begin{aligned}
\boldsymbol\Sigma_x
&=\sigma^2\mathbf I_M+\boldsymbol\Phi\boldsymbol\Gamma_{\mathrm{sbl}}\boldsymbol\Phi^H\\
&=\sigma^2\mathbf I_M+\sum_{g=1}^{N_g}\gamma_g\vec a_g\vec a_g^H.
\end{aligned}$$

写出边缘对数似然 $\mathcal L(\boldsymbol\gamma)=-\ln\det\boldsymbol\Sigma_x-\operatorname{tr}(\boldsymbol\Sigma_x^{-1}\hat{\mathbf R}_{xx})$，并调用两条矩阵微商恒等式：

$$\begin{aligned}
\frac{\partial\ln\det\boldsymbol\Sigma_x}{\partial\gamma_g}
&=\operatorname{tr}\!\big(\boldsymbol\Sigma_x^{-1}\vec a_g\vec a_g^H\big)\\
&=\vec a_g^H\boldsymbol\Sigma_x^{-1}\vec a_g,\\
\frac{\partial\boldsymbol\Sigma_x^{-1}}{\partial\gamma_g}
&=-\boldsymbol\Sigma_x^{-1}\vec a_g\vec a_g^H\boldsymbol\Sigma_x^{-1}.
\end{aligned}$$

将两式代入并令 $\partial\mathcal L/\partial\gamma_g=0$，得到驻点条件：

$$\begin{aligned}
&-\vec a_g^H\boldsymbol\Sigma_x^{-1}\vec a_g\\
&\qquad+\vec a_g^H\boldsymbol\Sigma_x^{-1}\hat{\mathbf R}_{xx}\boldsymbol\Sigma_x^{-1}\vec a_g=0.
\end{aligned}$$

代入多快拍样本协方差 $\hat{\mathbf R}_{xx}=\frac{1}{L}\mathbf X\mathbf X^H$，左端第二项化为 $\|\vec a_g^H\boldsymbol\Sigma_x^{-1}\mathbf X\|_2^2/L$。在驻点处分子与分母恰好相等（比值为 $1$），分子非负且分母为正。Gerstoft 等在式 (21) 中引入旧方差与新方差之比的平方，得到以下 SBL1 更新：

$$\begin{aligned}
\gamma_g^{\mathrm{new}}
&=\gamma_g\left[
\frac{\bigl\|\vec a_g^H\boldsymbol\Sigma_x^{-1}\mathbf X\bigr\|_2^2/L}
     {\vec a_g^H\boldsymbol\Sigma_x^{-1}\vec a_g}
\right]^{1/2}.
\end{aligned}$$

分子度量白化后观测向该格点的投影功率。当前方差为正时，比值大于 $1$ 会使它在这一步增大，介于 $0$ 和 $1$ 之间会使它减小，等于 $1$ 时保持原值。比值为零才会在一步内把方差置零。这一步没有 LASSO 的正则系数 $\mu$。

论文式 (27) 另从选出的 $K$ 个候选方向估计噪声方差，因而该噪声估计步骤需要给定源数。

所有离散字典方法（LASSO、L1-SVD、SBL）仍共同面临**网格失配（off-grid mismatch）**：真实声源落在相邻格点之间时，能量会向左右格点分裂并渗出旁瓣，定量复算见 [E04-24](#e04-24)。

#### 无网格连续参数方法：FRIDA 与原子范数最小化（ANM） [★★★ 进阶按需]

为从根源消除离散角度网格量化误差，无网格（gridless）方法直接在连续角度域恢复参数：

- **FRIDA（有限新息率波达方向估计）**：见 [Pan 等（*ICASSP*, 2017）](https://doi.org/10.1109/ICASSP.2017.7952744) 与[扩展稿](https://dokmanic.ece.illinois.edu/assets/pdf/Pan2016tv.pdf)。在二维远场互不相关点源模型下，该方法借助贝塞尔展开将任意已知平面阵的跨通道协方差映射为均匀采样的复指数和，再用零化滤波器直接反解连续水平方位角。
- **原子范数最小化（ANM）**：见 [Tang 等（*IEEE TIT*, 2013）](https://doi.org/10.1109/TIT.2013.2277451) 与 [Yang 与 Xie（*IEEE TSP*, 2015）](https://doi.org/10.1109/TSP.2015.2420541)。它的几何直觉是把连续角度上的全部导向矢量纳入无穷维原子库 $\mathcal A=\{\vec a(\theta):\theta\in[-90^\circ,90^\circ]\}$，定义连续版 $\ell_1$ 范数——**原子范数**为合成 $\vec x$ 所需复幅度绝对值之和的下确界：

$$\begin{aligned}
\|\vec x\|_{\mathcal A}
&=\inf\!\Bigl\{\sum_k |c_k|:\;\vec x=\sum_k c_k\vec a(\theta_k),\\
&\qquad\quad\theta_k\in[-90^\circ,90^\circ]\Bigr\}.
\end{aligned}$$

以下取完整观测的 $M$ 元均匀线阵、间距 $d=\lambda/2$。当 $\theta$ 扫过可见半空间，相邻阵元相移 $\psi=2\pi(d/\lambda)\sin\theta$ 扫过 $[-\pi,\pi]$，相位因子恰好覆盖整个单位圆，两端射对应同一原子。若 $d<\lambda/2$，物理可见角只覆盖一段圆弧，要保持该角域需加入[频带约束](https://arxiv.org/abs/1605.02431)。在整圆条件下，以 $\vec y$ 记含噪观测、$\vec x$ 记去噪信号，Carathéodory–Vandermonde 分解将 $\min_{\vec x}\frac{1}{2}\|\vec y-\vec x\|_2^2+\mu\|\vec x\|_{\mathcal A}$ 转化为有限维半定规划（SDP）：

$$\begin{aligned}
\min_{t\ge 0,\,\vec u,\,\vec x\in\mathbb C^M}\;
&\frac{\mu}{2}\!\left(t+\frac{1}{M}\operatorname{tr}\big(\mathcal T(\vec u)\big)\right)\\
&+\frac{1}{2}\|\vec y-\vec x\|_2^2,\\
\text{s.t.}\quad
&\begin{bmatrix}\mathcal T(\vec u)&\vec x\\\vec x^H&t\end{bmatrix}\succeq\mathbf 0.
\end{aligned}$$

式中 $\mathcal T(\vec u)$ 是由首列 $\vec u=[u_0,\ldots,u_{M-1}]^\top$ 生成的 $M\times M$ **厄米托普利茨（Toeplitz）矩阵**——每条平行于主对角线的斜线元素全同，满足 $[\mathcal T(\vec u)]_{mn}=u_{m-n}$（约定 $u_{-r}=u_r^*$，主对角 $u_0\in\mathbb R$）。

记 $\mathbf T=\mathcal T(\vec u)$。上式的分块矩阵半正定，当且仅当 $\mathbf T\succeq\mathbf 0$、$\vec x$ 属于 $\mathbf T$ 的列空间，且 $\vec x^H\mathbf T^{+}\vec x\le t$。

若 $\mathbf T$ 奇异，伪逆会滤去零空间分量，因此还须单独检查 $\mathbf T\mathbf T^+\vec x=\vec x$。例如 $\mathbf T=[0]$、$\vec x=[1]$、$t=0$ 满足伪逆不等式，但分块矩阵有特征值 $-1$。在上述完整约束下，$\frac{1}{2}(t+\operatorname{tr}(\mathbf T)/M)$ 的最小值为 $\|\vec x\|_{\mathcal A}$。

若只观测阵元子集 $\Omega$，则保留完整 ULA 上的潜在向量 $\vec x$，把数据项改写为 $\frac12\|\vec y_\Omega-\mathbf P_\Omega\vec x\|_2^2$（$\mathbf P_\Omega$ 选择观测行），不把短观测向量直接与全长 $\vec x$ 相减。求得最优 $\mathcal T(\vec u^*)$ 后，做 Vandermonde 分解或运行 root-MUSIC / ESPRIT 即可读出连续角度。

原子范数的工程边界在于 SDP 内点法开销随阵元数 $M$ 快速增长，且结构上依赖均匀线阵或可嵌入托普利茨结构的阵列。

> **无网格凸恢复的分离度充分条件**：在无噪、连续复指数模型下，记圆周空间频率距离 $d_{\mathbb T}(u_i,u_j)=\min_{k\in\mathbb Z}|u_i-u_j-k|$，$\Delta u_{\min}$ 为不同源的最小圆周距离。对称频谱截断阶为 $f_c$、样本数 $M=2f_c+1$ 时，[Candès 与 Fernandez-Granda（*CPAM*, 2014）](https://doi.org/10.1002/cpa.21455) 在 $f_c\ge128$ 及 $\Delta u_{\min}\ge2/f_c=4/(M-1)$ 下证明了任意复相位源的精确凸恢复；[Fernandez-Granda（*Information and Inference*, 2016）](https://doi.org/10.1093/imaiai/iaw005) 在 $f_c\ge1000$ 下收紧至 $1.26/f_c=2.52/(M-1)$。这些是给定模型中的理论保证条件，并不构成所有有限阵列的物理分辨硬界。

#### 学习式定位与神经 SELD 演进

面对强混响与非平稳干扰，数据驱动定位用带方向标签的多通道语音训练神经网络，直接学习从声学特征到声源方向的映射。读懂一个学习式定位模型，需要把**前端输入特征**、**网络骨干与输出张量**以及**跨房间/跨阵列泛化前提**拆开核对，详细架构与复现边界见[空间处理研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md)：

| 代表路线 / 里程碑 | 输入特征构造 | 网络与输出形态 | 使用前须核查的边界 |
|---|---|---|---|
| 多麦对 GCC 分类（[Xiao 等, 2015](https://doi.org/10.1109/ICASSP.2015.7178484)；[Zhao–Ritz, 2021](https://www.apsipa.org/proceedings/2021/pdfs/0000974.pdf)） | 多麦对 GCC-PHAT 向量或二维特征图 | MLP / CNN 离散角度分类分数 | 类别步长限制分辨率；阵列几何变化需重训 |
| 多通道相位图 CNN（[Chakrabarty–Habets, 2019](https://www.audiolabs-erlangen.de/resources/aps-w23/papers/sap_Chakrabarty2019.pdf)） | 多通道 STFT 相位谱图 | 离散方位后验概率 | 原论文选峰给定活动源数，不自动估计源数 |
| **SELDnet**（[Adavanne 等, *IEEE JSTSP*, 2019](https://doi.org/10.1109/JSTSP.2018.2885636)） | 多通道频谱幅度与相位（或 FOA 声强矢量） | CRNN 双分支并行输出事件检测（SED）与笛卡尔 DOA | 奠基型端到端 SELD 基线；早年双分支难以解耦同类重叠源 |
| **SALSA / SALSA-Lite**（[Nguyen 等, *IEEE/ACM TASLP*, 2022](https://doi.org/10.1109/TASLP.2022.3173054)；[Nguyen 等, *ICASSP*, 2022](https://doi.org/10.1109/ICASSP43922.2022.9746132)） | 对数线性频谱 + 频点对齐的主特征向量 / 归一化 IPD | 与语谱图逐像素对齐的多通道空谱张量输入 CNN/Conformer | 保留物理频率—空间对应关系；高频超半波长混叠段需配合截断 |
| **CST-former**（[Shul 与 Choi, *ICASSP*, 2024](https://doi.org/10.1109/ICASSP48485.2024.10447181)） | FOA 谱 + 声强矢量 / 麦阵 SALSA-Lite 特征 | 通道—频率—时间三轴解耦自注意力 Transformer | 强混响多源重叠性能优异；算力与训练数据需求高于轻量 CRNN |
| **Cross3D / Neural-SRP**（[Díaz-Guerra 等, *TASLP*, 2021](https://doi.org/10.1109/TASLP.2020.3040031)；[Grinstein 等, *IEEE OJSP*, 2024](https://doi.org/10.1109/OJSP.2023.3340057)） | SRP-PHAT 三维空间图或成对神经特征映射至任意候选位置 | 因果 3D CNN 追踪或几何无关的神经 SRP 空间评分 | 衔接经典任意几何 SRP（§4.3）与神经定位；跨阵泛化仍须核验标定与混响覆盖 |
| **icoDOA**（[Díaz-Guerra 等, *TASLP*, 2023](https://doi.org/10.1109/TASLP.2022.3224282)） | 采样到正二十面体球面网格的 SRP-PHAT 响应图 | 球面卷积 + soft-argmax 连续三维方向 | 宜与同网格 SRP 直接取峰对照；60 种离散旋转对称仍属有限群近似 |
| **IPDnet**（[Wang 等, *TASLP*, 2024](https://doi.org/10.1109/TASLP.2024.3507560)） | 多通道 STFT 复谱 | 估计干净直达声通道间相位差（IPD），再几何反解 | 须核对麦克风对排列顺序与跨阵列泛化条件 |
| **ACCDOA / mACCDOA**（[Shimada 等, *ICASSP*, 2021](https://doi.org/10.1109/ICASSP39728.2021.9413609)；[Shimada 等, *ICASSP*, 2022](https://doi.org/10.1109/ICASSP43922.2022.9746384)） | 多通道空谱特征（常配 FOA 声强矢量或 SALSA-Lite） | 活动强度与方向耦合的三维矢量（多轨配 ADPIT） | 模长是活动分数而非物理距离，也需校准后才可作概率；单轨无法容纳同类双源 |

这条演进脉络背后有两条清晰的物理主线。

第一条主线是**输入特征从原始复谱走向物理对齐的空谱表示**。对于一阶全景声（FOA，四面体阵编码为 $W,X,Y,Z$ 四通道，见[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)），**伪声强矢量（pseudo-intensity vector）**定义为 $\vec I(k,\ell)\propto\operatorname{Re}\!\big\{W^*(k,\ell)[X(k,\ell),Y(k,\ell),Z(k,\ell)]^\top\big\}$，与对数梅尔谱逐格对齐。

在单一主导平面波下，它沿 $+\vec u_s$ 指向声源，与沿 $-\vec u_s$ 传播的物理有功声强 $\frac{1}{2}\operatorname{Re}\{p\vec v^*\}$ 反向；多源叠加时则可能抵消，例如等幅同相对向两波合成 $[2,0,0,0]$ 后矢量为零。

对于一般开放麦克风阵，**SALSA** 及其轻量版 **SALSA-Lite** 把归一化主特征向量或频率归一化相位差 $\arg(X_m X_1^*)/(2\pi f_k)$ 直接叠加到线性频谱通道上，使卷积核与 **CST-former** 的三轴注意力同步捕捉谐波结构与方向线索。

第二条主线是**输出表示从双分支解耦走向统一几何与语义声图**。单轨 ACCDOA 用矢量模长给出活动分数、方向编码为矢量指向：例如外部自 $+x$ 逆时针计角输出 `(0.433, 0.25)` 对应方位 $\operatorname{atan2}(0.25,0.433)\approx 30^\circ$，换算本书自 $+y$ 顺时针计角为 $60^\circ$，其模长 $0.5$ 若低于活动阈值 $0.6$ 则判为未检出。需要注意该模长未经校准不能直接当作活动概率：若某事件恒活跃但在两个相反方向等概率出现，回归条件均值矢量可为零，而真实活动概率仍为 $1$。

多轨 **multi-ACCDOA** 配合辅助复制置换不变训练（ADPIT，见 [Shimada 等, *ICASSP*, 2022](https://doi.org/10.1109/ICASSP43922.2022.9746384) 与 [DCASE2022 官方基线](https://github.com/sharathadavanne/seld-dcase2022)）解决了同类同帧多源碰撞，但单帧槽位编号仍需经第 9 章追踪器关联才能形成跨时间持久轨迹。

**不同届 DCASE Task 3 的输出格式不可混用**。DCASE 国际挑战赛的 SELD 评测逐年演进，复用基线代码前需核对具体届次与通道定义：

- **2023 Task 3**：[STARSS23](https://dcase.community/challenge2023/task-sound-event-localization-and-detection-evaluated-in-real-spatial-sound-scenes) 虽附带距离元数据，正式评测只评方向；
- **2024 Task 3**：首次将[声源距离估计](https://dcase.community/challenge2024/task-audio-and-audiovisual-sound-event-localization-and-detection-with-source-distance-estimation)并入联合指标；
- **2025 Task 3**：转向[常规视频中的双声道立体声音频](https://dcase.community/challenge2025/task-stereo-sound-event-localization-and-detection-in-regular-video-content)，仅评水平扇区方位与距离；输出层第三分量改为米制距离而非竖直方向余弦 $z$，不宜沿用旧三维单位归一化；
- **2026 Task 3**：扩展为[语义声学成像（Semantic Acoustic Imaging）](https://dcase.community/challenge2026/task-semantic-acoustic-imaging-for-sound-event-localization-and-detection-from-spatial-audio-and-audiovisual-scenes)，以 $32$ 通道球阵派生球面能量掩码作训练参考，评测仅输入 $4$ 通道四面体阵（或 FOA）输出逐帧类别、置信度与稠密空间能量掩码。顺应这一任务，**SAID**（见 [2026 年预印本](https://arxiv.org/html/2609.31492v1)）将四通道频谱幅度与相位正余弦投射到方向特征网格，由固定容量（如 $16$ 个）槽位并行解码二维空间能量掩码、活跃度与事件类别；实现细节见[空间研究手册 SAID 专题](../codes/chapters/ch00/research/01_spatial_and_tracking.md#said-semantic-imaging)，与物理声学成像的区别见[第 12 章 §12.1](12_acoustic-imaging.md#sec-12-1)。

至于单靠音频估计**距离**的物理线索，主要依赖三条：一是近场球面波前曲率引起的精细时差变化（模型失配与逆距离 $\rho=1/r$ 参数化见 [§4.4](#sec-4-4)）；二是直达混响比 DRR（同房间内与距离负相关，但受房型与指向性调制）；三是绝对声压级（强依赖说话人发声响度，单独使用不可靠）。所有学习式定位器对比都应锁定相同训练房间、信噪比、混响时间与阵列几何。

#### 可执行基线与工程实现注意事项

本书原创纯 NumPy 基线位于 [`doa.py`](../codes/chapters/ch04/core/doa.py) 与 [`uca_cdr.py`](../codes/chapters/ch04/core/uca_cdr.py)，涵盖 `gcc_phat`、`srp_phat`、`bartlett_spectrum`、`capon_spectrum`、`music_spectrum`、`esprit_ula`、`aic_source_count`、`mdl_source_count` 以及圆阵相位模式与 CDR 核；导向矢量统一由 [`geometry.py`](../codes/chapters/ch03/core/geometry.py) 生成，端到端基线见 [`ch02_05_baselines.py`](../codes/chapters/ch00/cross_chapter/ch02_05_baselines.py)。

工程落地或对接外部开源库（如 `pyroomacoustics`、`doatools`、ODAS 等）时，建议先过四道核对关：

1. **张量轴序与角度零点**：本书阵元坐标排成 `(通道, 空间维)`、STFT 排成 `(通道, 频点, 帧)`、方位角自 $+y$ 顺时针朝 $+x$；不少外部库采用 `(空间维, 通道)` 坐标或自 $+x$ 逆时针计角，接入前建议先用已知解析解的小算例核验；
2. **数值求解与退化保护**：Capon/MVDR 应采用线性方程组求解代替显式求逆，遇奇异或病态协方差时主动加大相对对角加载或平滑回退至 SRP-PHAT / Bartlett，避免向下游输出 `NaN`；MUSIC 使用 `eigh` 允许无噪秩亏输入，但能否分解成功并不自动保证源数 $K$ 或白噪前提成立；
3. **有效频带与环境声速**：固定记录采样率、通道接线序、随温度变化的环境声速、工作频带、网格步长与峰值显著度门限；
4. **外部库版本与接口核对**：复用外部开源定位实现前应核对其版本与几何约定，常见开源定位库的接口差异与复现说明见[空间处理研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md)。

<a name="sec-4-8"></a>

### 4.8 定位算法总对比与分辨率边界

学完全部四大家族后，下表从输入输出、源数先验、模型条件、典型失效模式与主导计算量五个维度作横向对照：

| 方法 | 主要输入与输出 | 是否预先给源数 | 主要模型条件 | 典型失败模式 | 主要计算项 |
|---|---|---|---|---|---|
| GCC-PHAT | 一对通道 → 一个主 TDOA | 否 | 同一主导源、带宽足够、通道同步 | 多源峰难配对；混响或低 SNR 选错峰 | FFT：$O(N\log N)$ |
| SRP-PHAT | 多麦对 GCC → 角度/位置响应图 | 找多个峰时需峰选择规则 | 几何与声速已知；搜索区覆盖真值 | 网格误差、宽峰、多径假峰 | 查表 $O(N_{\mathrm{grid}}M^2)$；H-SRP/SVD-PHAT/SMP-PHAT 可大幅加速 |
| Bartlett | 协方差 → 常规空间谱 | 否；找多峰需规则 | 导向模型已知 | 主瓣宽、旁瓣或失配形成假峰 | 建协方差 $O(TM^2)$ + 扫描 $O(N_{\mathrm{grid}}M^2)$ |
| Capon | 协方差与导向矢量 → 自适应空间谱 | 否；找多峰需规则 | 加载后协方差可稳定求解、流形准确 | 少快拍、病态矩阵、相干多径、流形失配 | 分解 $O(M^3)$ + 扫描 $O(N_{\mathrm{grid}}M^2)$ |
| MUSIC/root-MUSIC | 噪声子空间 → 伪谱/多项式根 | 是 | $K<M$、源协方差满秩、白噪或已白化 | 源数错误、相干源、有限快拍、标定误差 | 特征分解 $O(M^3)$，MUSIC 另需扫描 |
| ESPRIT（ULA/UCA） | 平移/模式子阵信号子空间 → 参数 | 是 | 平移不变子阵或圆阵模式均衡成立 | 子阵几何失配、相干源、空间混叠、贝塞尔零点 | 特征/SVD 分解 $O(M^3)$ |
| 稀疏/连续参数法 | 字典或连续模型 → 少量 DOA | 取决于正则与实现 | 稀疏源、阵列模型准确、满足分离度界 | 网格失配、凸优化/SDP 开销、低 SNR 锁偏 | 随求解器、网格与迭代次数变化 |
| 学习型方法（SELD） | 多通道空谱特征 → DOA/距离/事件 | 取决于输出格式 | 训练数据覆盖目标阵列、房间和源数 | 训练—测试域失配、置信度失准 | 绑定具体骨干模型、硬件与批大小 |

**演进脉络与工程选型顺序**。纵向来看，GCC 到 SRP 从单对硬挑峰进化为多对空间联合投票；Bartlett 到 Capon 加入自适应无失真约束压低旁瓣；MUSIC 与 ESPRIT 剥离噪声底实现超分辨并借旋转不变免去扫描；稀疏与学习方法则引入空间稀疏先验或大规模混响数据先验。

工程选型第一步先查**物理可观测性**（孔径、GDOP/VDOP、空间混叠上限与亚采样精度）；第二步在无标注训练数据、嵌入式算力受限时，优先以粗到细或加速 **SRP-PHAT** 作稳健基线；当阵元幅相标定可靠、快拍充足时，可计算 Capon 谱，其扫描过程无需预设源数。若采用 MUSIC 或 ESPRIT，还须给定或估计独立信号维数 $K$；引入深度定位网络则须在同口径跨房间验证集上确证优于解析基线。

**在线定位置信度与丢轨判据**。向第 9 章追踪器或第 5 章波束器输出角度时，工程常组合三项诊断量：第一，**峰值显著度（峰背比）**，例如 $\max g/(\operatorname{median}|g|+10^{-12})$，同时留意单径强镜面反射也能打出高峰背比；第二，**帧间圆周一致性**，跨 $\pm 180^\circ$ 接缝按圆周最短角差计算；第三，**波束能量与 VAD 门控**，静音段冻结角度更新，连续缺测超限后通知追踪器释轨重捕获，参见第 9 章图 39 与图 72。

<a name="sec-4-8-1"></a>

#### 4.8.1 双源分辨率：先规定成功，再重复抽样

章首图 11 只画了相隔 $50^\circ$ 的单次样本谱。下面用可复算的蒙特卡洛重复抽样试验定量检验近距双源分离边界：采用 $M=8$ 元半波距 ULA，两个互不相关的单位功率圆对称复高斯窄带源对称放置在 $\pm\Delta\theta/2$（$\Delta\theta\in\{50^\circ,15^\circ,8^\circ\}$），无混响且无通道失配。

对比两组观测条件：高信噪比充足快拍组（$20\ \mathrm{dB}$、$400$ 快拍，每通道噪声方差 $0.02$）与低信噪比少快拍组（$0\ \mathrm{dB}$、$64$ 快拍，噪声方差 $2$）。每组使用固定随机种子、同输入配对重复 $200$ 次独立试验（随机种子配置见配套脚本 [`doa_resolution_trials.py`](../codes/chapters/ch04/doa_resolution_trials.py)）。

三条空间谱在 $[-60^\circ,60^\circ]$ 的 $0.5^\circ$ 网格上求值，按统一规则挑出间距不小于 $3^\circ$ 的最高两个局部峰，仅当**两角绝对误差同时不超过 $3^\circ$** 时记成功（峰不足、超差或数值异常均保留在 $200$ 次分母中）：

| 配置 | 方法 | $50^\circ$：成功/200 | $15^\circ$：成功/200 | $8^\circ$：成功/200 |
|---|---|---:|---:|---:|
| 20 dB、400 快拍 | Bartlett | 200 | 200 | 0 |
| 20 dB、400 快拍 | Capon（$\alpha_{\mathrm{dl}}=10^{-6}$） | 200 | 200 | 200 |
| 20 dB、400 快拍 | MUSIC，$K=2$ | 200 | 200 | 200 |
| 0 dB、64 快拍 | Bartlett | 200 | 197 | 0 |
| 0 dB、64 快拍 | Capon（$\alpha_{\mathrm{dl}}=10^{-6}$） | 200 | 200 | 0 |
| 0 dB、64 快拍 | MUSIC，$K=2$ | 200 | 200 | 99 |

在 $20\ \mathrm{dB}$、$400$ 快拍下，当间距收窄至 $8^\circ$（小于 $8$ 元线阵约 $14^\circ$ 的常规主瓣宽度）时，Bartlett 全部 $200$ 次（$0\%$，$95\%$ Wilson 区间 $[0,1.9\%]$）主瓣融合失败，而 Capon 与已知 $K=2$ 的 MUSIC 实现 $200/200$（$[98.1\%,100\%]$）全中。

一旦退到 $0\ \mathrm{dB}$、$64$ 快拍，$8^\circ$ 下 Capon 跌至 $0/200$（$199$ 次位置超差、$1$ 次单峰融合），Bartlett 在 $15^\circ$ 出现 $3$ 次超差（$197/200$），即便给定精确源数 $K=2$ 的 MUSIC 也仅成功 $99/200$（$49.5\%$，区间 $[42.6\%,56.4\%]$）。离开信噪比、快拍数与源数先验空谈“超分辨”没有工程意义，单因素改参复算见 [E04-08](#e04-08)。

<a name="sec-4-8-2"></a>

#### 4.8.2 理论精度下界：窄带 ULA 与宽带 Knapp–Carter CRLB

前面用重复抽样测出了具体算法的经验表现。从理论上看，给定麦克风几何、信噪比和观测时长，任何局部无偏估计器的误差方差最少还有多大？这一统计标尺就是**克拉美–罗下界（Cramér–Rao Lower Bound，CRLB）**。本小节把窄带多麦阵列 CRLB 与宽带双通道时延 CRLB 放在一起对照推导，圆对称复高斯与费希尔信息基础见[第 0 章 §0.5](00_math-foundations.md#sec-0-5)。

**一、窄带均匀线阵的单源 CRLB 推导**。写具体公式前先明确信号与噪声模型（完整多源矩阵推导见 [Stoica 与 Nehorai, *IEEE TASSP*, 1989](https://doi.org/10.1109/29.17564)）：考察**单声源、窄带远场、确定性未知源波形**模型——共有 $L_{\mathrm{snap}}$ 个统计独立快拍，每帧复幅度 $s_\ell$ 视为未知确定性干扰参数（避免把幅度起伏冒充方向信息）。

阵列为间距 $d$ 的 $M$ 元均匀线阵，加性噪声为各阵元方差同为 $\sigma^2$ 的圆对称复高斯白噪声；单阵元线性信噪比定义为 $\mathrm{SNR}=\frac{1}{L_{\mathrm{snap}}\sigma^2}\sum_{\ell=1}^{L_{\mathrm{snap}}}|s_\ell|^2$。

为什么未知源复幅度会让角度信息投影到正交补空间？先看单快拍（$L_{\mathrm{snap}}=1$）的精确推导：设观测均值为 $\vec\mu(\theta,s_R,s_I)=(s_R+\mathrm{j}s_I)\vec a(\theta)$（记 $s=s_R+\mathrm{j}s_I$），噪声为已知方差的圆对称复高斯白噪 $\mathcal{CN}(\vec 0,\sigma^2\mathbf I_M)$。

对实参数 $\boldsymbol\eta=[\theta,s_R,s_I]^\top$，均值偏导分别为 $\vec g_\theta=s\vec a'$、$\vec g_R=\vec a$、$\vec g_I=\mathrm{j}\vec a$。

代入 Slepian–Bangs 公式 $[\mathbf J_1]_{pq}=\frac{2}{\sigma^2}\operatorname{Re}\{\vec g_p^H\vec g_q\}$（因子 $2$ 来自复高斯实虚两路独立信息），结合 $\|\vec a\|_2^2=M$ 与 $\operatorname{Re}\{\vec a^H(\mathrm{j}\vec a)\}=0$，记 $c=s\,\vec a^H\vec a'$，得到 $3\times 3$ 分块费希尔信息矩阵：

$$\mathbf J_1=\frac{2}{\sigma^2}\begin{bmatrix}
|s|^2\|\vec a'\|_2^2 & \operatorname{Re}(c) & \operatorname{Im}(c)\\
\operatorname{Re}(c) & M & 0\\
\operatorname{Im}(c) & 0 & M
\end{bmatrix}.$$

对右下角的 $2\times 2$ 干扰参数块 $\frac{2M}{\sigma^2}\mathbf I_2$ 做**分块 Schur 补消元**（见[附录 C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2) 与[第 0 章 §0.5.2](00_math-foundations.md#sec-0-5-2)），并利用 $(\operatorname{Re}c)^2+(\operatorname{Im}c)^2=|s|^2|\vec a^H\vec a'|^2$，单快拍有效角度费希尔信息为

$$\begin{aligned}
J_{\theta,1}
&=\frac{2|s|^2}{\sigma^2}\!\left(\|\vec a'\|_2^2
-\frac{|\vec a^H\vec a'|^2}{M}\right)\\
&=\frac{2|s|^2}{\sigma^2}\|\vec a'_\perp\|_2^2,
\end{aligned}$$

其中 $\vec a'_\perp=\bigl(\mathbf I_M-\frac{\vec a\vec a^H}{M}\bigr)\vec a'$ 正是导向导数 $\vec a'$ 在 $\vec a$ 正交补空间上的投影（沿 $\vec a$ 方向的微扰完全被未知复幅度 $s$ 吸收）。推广到 $L_{\mathrm{snap}}$ 个统计独立快拍，各帧干扰参数互不耦合，总有效信息直接逐帧相加得

$$\begin{aligned}
J_\theta
&=\sum_{\ell=1}^{L_{\mathrm{snap}}}J_{\theta,\ell}\\
&=\frac{2}{\sigma^2}\!\left(\sum_{\ell=1}^{L_{\mathrm{snap}}}|s_\ell|^2\right)
\|\vec a'_\perp\|_2^2\\
&=2L_{\mathrm{snap}}\,\mathrm{SNR}\,\|\vec a'_\perp\|_2^2.
\end{aligned}$$

对均匀线阵 $x_m=md$（$m=0,1,\dots,M-1$），记 $\mathbf D_m=\operatorname{diag}(0,1,\dots,M-1)$、质心序号 $\bar m=(M-1)/2$ 与相邻相位梯度 $\eta(\theta)=\frac{2\pi d}{\lambda}\cos\theta$。对 $a_m(\theta)=e^{+\mathrm{j}\frac{2\pi d}{\lambda}m\sin\theta}$ 逐分量求导并展开正交投影：

$$\begin{aligned}
\vec a'(\theta)&=\mathrm{j}\eta(\theta)\mathbf D_m\vec a(\theta),\\
\frac{\vec a^H\vec a'}{M}&=\mathrm{j}\eta(\theta)\frac{1}{M}\sum_{m=0}^{M-1}m=\mathrm{j}\eta(\theta)\bar m,\\
\vec a'_\perp&=\left(\mathbf I-\frac{\vec a\vec a^H}{M}\right)\vec a'=\mathrm{j}\eta(\theta)(\mathbf D_m-\bar m\mathbf I)\vec a(\theta),\\
\|\vec a'_\perp\|_2^2&=\eta^2(\theta)\sum_{m=0}^{M-1}(m-\bar m)^2\\
&=\eta^2(\theta)\frac{M(M^2-1)}{12}.
\end{aligned}$$

将 $\|\vec a'_\perp\|_2^2$ 代入 $J_\theta=2L_{\mathrm{snap}}\,\mathrm{SNR}\,\|\vec a'_\perp\|_2^2$ 并取倒数，便得到方位角 $\theta$（以弧度计）的无偏估计方差下界：

$$\begin{aligned}
\eta(\theta)&=\frac{2\pi d}{\lambda}\cos\theta,\\
G_\theta&=M(M^2-1)\eta^2(\theta),\\
\mathrm{CRLB}(\theta)&=\frac{6}{L_{\mathrm{snap}}\,\mathrm{SNR}\,G_\theta}.
\end{aligned}\tag{4-30}$$

量纲与极限自检：$\eta(\theta)$ 为无量纲弧度导数，故 $\mathrm{CRLB}(\theta)$ 的量纲为 $\mathrm{rad}^2$；快拍数 $L_{\mathrm{snap}}\to\infty$ 或 $\mathrm{SNR}\to\infty$ 时方差下界趋于零。进一步拆解式(4-30)的四条物理规律：

1. **端射退化（$\cos\theta\to 0$）**：$\eta(\theta)=\frac{2\pi d}{\lambda}\cos\theta$ 是相邻两麦相位差随角度变化的一阶灵敏度；当声源转向端射（$\theta\to\pm 90^\circ$）时 $\eta(\theta)\to 0$，导致 $\mathrm{CRLB}(\theta)\to\infty$，与式(4-12)的 GDOP 规律一致。
2. **固定间距 $1/M^3$ 与固定孔径 $1/M$ 的区别**：$M(M^2-1)$ 源于中心化阵元序号平方和 $\frac{M(M^2-1)}{12}$（无论阵元从 $0$ 还是 $1$ 编号，去中心后完全相同）。若**固定阵元间距 $d$** 往外扩充阵元（物理孔径同步变大），$M(M^2-1)d^2\sim M^3d^2$，方差按 $1/M^3$ 迅速下降；若**固定总物理孔径 $D=(M-1)d$** 在内部加密阵元，代入 $d=D/(M-1)$ 得 $M(M^2-1)d^2=\frac{M(M+1)}{M-1}D^2\sim MD^2$，方差只按 $1/M$ 线性改善，不可在固定外壳尺寸下误报 $M^3$ 收益。
3. **确定性源与随机源在低信噪比下的差异**：式(4-30)对应确定性（条件）未知源模型。若改将源信号建模为零均值圆对称复高斯随机过程，即非条件模型，详见 [Stoica 与 Nehorai（*IEEE TASSP*, 1990）](https://doi.org/10.1109/29.60109) 与 Van Trees（*Optimum Array Processing*, 2002, §8.4）：单源均匀线阵的精确 CRLB 会在式(4-30)基础上乘以因子 $\bigl(1+\frac{1}{M\cdot\mathrm{SNR}}\bigr)$。高输出信噪比区（$M\cdot\mathrm{SNR}\gg 1$）两者近乎重合，极低信噪比区（$M\cdot\mathrm{SNR}\ll 1$）随机源方差下界则转为按 $1/\mathrm{SNR}^2$ 迅速恶化。
4. **局部曲率与全局空间混叠的区别**：CRLB 只刻画真值附近对数似然函数的局部曲率，无法检验全局混叠。例如 $4$ 麦线阵取 $d=\lambda$ 时，$\theta=+30^\circ$ 与 $\theta=-30^\circ$ 具有完全相同的导向矢量 $[1,-1,1,-1]^\top$；代入 $L_{\mathrm{snap}}=100$、$\mathrm{SNR}=10$ 到式(4-30)仍会算出很小的局部标准差下界 $\approx 0.105^\circ$，但任何算法都无法在 $[-90^\circ,90^\circ]$ 内区分这两个方向。引用 CRLB 前应先确认搜索角域内导向流形单值可辨识。

**算例 4-6：复算窄带 ULA 的 CRLB 五个因子与观测预算对比**

**输入与设定**：$M=6$ 麦均匀线阵，相邻间距 $d=1.4\ \mathrm{cm}=0.014\ \mathrm{m}$（物理跨度 $7.0\ \mathrm{cm}$），声速 $c=343\ \mathrm{m/s}$，频率 $f=1\ \mathrm{kHz}$（波长 $\lambda=0.343\ \mathrm{m}$）。基准条件取正横 $\theta=0^\circ$（$\cos 0^\circ=1$）、独立快拍数 $L_{\mathrm{snap}}=100$、单阵元 $\mathrm{SNR}=10\ \mathrm{dB}$；另比较 $0\ \mathrm{dB}$、$20\ \mathrm{dB}$、$1000$ 快拍及偏角 $60^\circ$ 四种变体。

**逐步代入**：$10\ \mathrm{dB}$ 对应线性比值 $\mathrm{SNR}=10$，式(4-30)分母的五个乘积因子依次为：

- **独立快拍数**：$L_{\mathrm{snap}}=100$；
- **线性信噪比**：$\mathrm{SNR}=10$；
- **阵元位置方差项**：$M(M^2-1)=6\times 35=210$；
- **电尺寸平方项**：$(2\pi d/\lambda)^2=(0.028\pi/0.343)^2\approx 0.06577$；
- **方向投影项**：$\cos^2 0^\circ=1$。

五项相乘得 $L_{\mathrm{snap}}\,\mathrm{SNR}\,G_\theta\approx 1.381\times 10^4$，代入式(4-30)：

$$\begin{aligned}
\mathrm{CRLB}(0^\circ)
&\approx\frac{6}{100\times 10\times 210\times 0.06577}\\
&\approx 4.344\times 10^{-4}\ \mathrm{rad}^2.
\end{aligned}$$

**观测预算横向对比**（对方差开平方并乘 $180/\pi$ 换算为角度标准差下界）：

| 观测条件 | 方差下界 $\mathrm{CRLB}$（$\mathrm{rad}^2$） | 标准差下界（°） | 物理缩放关系 |
|---|---:|---:|---|
| $100$ 快拍、$10\ \mathrm{dB}$、$0^\circ$（基准） | $4.344\times 10^{-4}$ | $1.19$ | 基准条件 |
| $100$ 快拍、$0\ \mathrm{dB}$、$0^\circ$ | $4.344\times 10^{-3}$ | $3.78$ | SNR 降 $10\ \mathrm{dB}$，标准差扩大 $\sqrt{10}$ 倍 |
| $100$ 快拍、$20\ \mathrm{dB}$、$0^\circ$ | $4.344\times 10^{-5}$ | $0.38$ | SNR 升 $10\ \mathrm{dB}$，标准差缩为 $1/\sqrt{10}$ |
| $1000$ 快拍、$10\ \mathrm{dB}$、$0^\circ$ | $4.344\times 10^{-5}$ | $0.38$ | 独立快拍增 $10$ 倍，与升 $10\ \mathrm{dB}$ 代数等价 |
| $100$ 快拍、$10\ \mathrm{dB}$、$60^\circ$ | $1.738\times 10^{-3}$ | $2.39$ | $\cos^2 60^\circ=1/4$，方差增 $4$ 倍、标准差翻倍 |

**物理说明与边界**：提高 $10\ \mathrm{dB}$ 信噪比与扩大 $10$ 倍独立快拍数在代数上等价，但攒够 $10$ 倍平稳快拍需要更长观测窗口，移动声源可能早已换位；真实房间里重叠帧相关性会减少有效独立快拍数，早期反射与通道相位失配还会引入此式未计入的系统偏差。

**二、宽带双通道的 Knapp–Carter CRLB**。承接 §4.2 导出的双通道平稳高斯宽带随机源模型与 Whittle 对数似然 $\ell(\tau)=\mathrm{const}+2T\int_0^B\Phi_{\mathrm{ML}}(f)\operatorname{Re}\{\hat G_{12}(f)e^{+\mathrm{j}2\pi f\tau}\}\,\mathrm{d}f$：对 $\tau$ 求二次导会把指数因子中的 $\mathrm{j}2\pi f$ 拉出两次，得到 $(\mathrm{j}2\pi f)^2=-4\pi^2 f^2$。

继续采用 Whittle 的渐近频域模型，在真值 $\tau=\tau_0$ 处有 $\mathbb{E}[\hat G_{12}(f)e^{+\mathrm{j}2\pi f\tau_0}]=|G_{12}(f)|$。有限窗的互谱估计可以有偏。例如两通道共用单位功率白信号且相差一个采样点时，长度 $N$ 的矩形窗只有 $N-1$ 对同源样本，归一化互谱的期望等于总体值乘以 $(N-1)/N$。在渐近似然上取负二阶导的期望并约去 $\Phi_{\mathrm{ML}}(f)$ 分母中的 $|G_{12}(f)|$，得到宽带 Fisher 信息：

$$\begin{aligned}
\mathcal I(\tau_0)
&=-\mathbb{E}\!\left[\left.\frac{\partial^2\ell}{\partial\tau^2}\right|_{\tau_0}\right]\\
&=8\pi^2 T\int_0^B f^2\,
\frac{|\gamma_{12}(f)|^2}{1-|\gamma_{12}(f)|^2}\,\mathrm{d}f.
\end{aligned}$$

取其倒数便得到任意局部无偏时延估计器的 Knapp–Carter 宽带 CRLB：

$$\begin{aligned}
\sigma_\tau^2
&\ge\Biggl[8\pi^2 T\int_0^B f^2\\
&\qquad\times\frac{|\gamma_{12}(f)|^2}{1-|\gamma_{12}(f)|^2}\,\mathrm{d}f\Biggr]^{-1}.
\end{aligned}\tag{4-31}$$

对比式(4-30)与式(4-31)可以清楚地看出：窄带 ULA 下界随频率平方 $(2\pi f d/c)^2$ 缩放，而宽带双通道下界则按带内频率平方加权（有效均方根带宽平方）与相干信噪比因子 $|\gamma_{12}(f)|^2/(1-|\gamma_{12}(f)|^2)$ 对所有频点积分，再经式(4-12)的几何雅可比映射为角度方差下界。引用 CRLB 时需核对“单通道已知波形”与“双通道未知随机源”的假设差异；单通道已知波形局部 Fisher 信息的完整手算见 [E04-15](#e04-15)。

<a name="sec-4-9"></a>

### 4.9 本章练习

本节按 `E04-01`～`E04-24` 原有编号汇集全章全部 24 道可复算练习。为方便按由浅入深的顺序自测，下表将全部练习原地分为两档（编号与锚点保持不变）：

| 层次 | 建议练习编号 | 覆盖核心主题 |
|---|---|---|
| **基础与核心练习** | `E04-01`～`E04-12`、`E04-14`～`E04-16`、`E04-19`～`E04-21` | GCC-PHAT 符号与亚采样对齐、SRP 格点与几何/GLS、MUSIC/root-MUSIC/ESPRIT 机理、AIC/MDL、双源分辨边界、局部 CRLB 与 DP-RTF |
| **★ 进阶与前沿延伸练习** | `E04-13`、`E04-17`、`E04-18`、`E04-22`、`E04-23`、`E04-24` | ESPRIT 换基不变性、宽带酉/非酉聚焦、圆阵相位模式与贝塞尔零频（衔接[附录 C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)）、盲 CDR 扩散场筛选、$\ell_1$ 离网格失配与 SELD $F_{20^\circ}$ 耦合 |

> **适用范围与复现提示**：本章合成 WAV 用于核验时延符号、亚采样对齐与协方差秩变化，通用试听口径见[15 分钟入门指南](00a_quickstart.md)。复算入口：`E04-01`～`E04-07` 与 `E04-09` 见 [`exercises_spatial.py`](../codes/chapters/ch00/cross_chapter/exercises_spatial.py)，`E04-08` 见 [`doa_resolution_trials.py`](../codes/chapters/ch04/doa_resolution_trials.py)，`E04-10`～`E04-11` 见 [`spatial_precision_exercises.py`](../codes/chapters/ch00/cross_chapter/spatial_precision_exercises.py) 与 [`spatial_model_exercises.py`](../codes/chapters/ch00/cross_chapter/spatial_model_exercises.py)，`E04-12`～`E04-24` 运行 [`chapter04_experiments.py`](../codes/chapters/ch04/chapter04_experiments.py)。

<a id="e04-01"></a>

#### E04-01：交换两段录音，延迟应怎样变化？

在 $f_s=16\ \mathrm{kHz}$ 下构造两路信号，使麦克风 $1$ 比麦克风 $2$ 晚到 $3$ 个采样点（采用前补零平移而非圆周循环移位）。分别对单脉冲输入和固定种子宽带随机序列运行 `gcc_phat`，再将两通道次序对调重算一次；同时检验全零静音输入会触发什么行为，并核查 $d=4\ \mathrm{cm}$ 下的物理可见域。

**参考答案**：麦 $1$ 晚到 $3$ 点对应 $\tau_{12}=+3/16000=+187.5\ \mu\mathrm{s}$，对调通道后变为 $-187.5\ \mu\mathrm{s}$（即 $+3$ 点与 $-3$ 点），单脉冲与宽带随机输入给出相同峰值位置。全零静音输入无有效互谱能量，`gcc_phat` 直接抛出异常拒绝，避免把搜索起点误报为有效方向。

物理可见域检查：$187.5\ \mu\mathrm{s}$ 的传播路程差为 $343\times 187.5\times 10^{-6}\approx 6.43\ \mathrm{cm}$；若双麦间距仅 $4\ \mathrm{cm}$，已超出 $|c\tau_{12}/d|\le 1$，无法反解实数平面波角度。含噪对齐对照另见[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md#41-延迟对齐与等权平均主清单-5-wav关联-e01-01e01-05e04-01) §4.1。

<a id="e04-02"></a>

#### E04-02：两个声源为什么可能只产生一个大特征值？

取四元半波长间距均匀线阵（$d=\lambda/2$），两个声源分别位于 $-30^\circ$ 与 $+30^\circ$，单源功率均为 $1$ 且无传感器噪声。分别写出两源互不相关（$\mathbf R_{ss}=\mathbf I_2$）与完全同相相干（$\mathbf R_{ss}=\vec 1\vec 1^\top$）时的 $4\times 4$ 总体协方差矩阵 $\mathbf R_{xx}$，并求各自的降序特征值。

**参考答案**：半波长间距下，$\mp 30^\circ$ 的两列导向矢量为 $\vec a_1=[1,-\mathrm{j},-1,+\mathrm{j}]^\top$ 与 $\vec a_2=[1,+\mathrm{j},-1,-\mathrm{j}]^\top$，各自模平方均为 $4$ 且互相正交（$\vec a_1^H\vec a_2=0$）。

两源互不相关时，$\mathbf R_{xx}=\mathbf A\mathbf A^H$ 的两个正交方向各自撑起特征值 $4$，降序特征值为 $[4,4,0,0]$（秩为 $2$）。完全同相相干时，接收合并为单一合成向量 $(\vec a_1+\vec a_2)s=[2,0,-2,0]^\top s$，协方差外积范数平方集中到一维，降序特征值变为 $[8,0,0,0]$——物理声源仍是 $2$ 个，但二阶统计矩阵秩已塌缩为 $1$。

<a id="e04-03"></a>

#### E04-03：MUSIC 能消除由间距造成的歧义吗？

将四元均匀线阵的间距扩大为一整波长 $d=\lambda$，比较 $-30^\circ$ 与 $+30^\circ$ 两个方向的导向矢量；在真实单源的秩 $1$ 总体协方差上叠加 $0.1\mathbf I_4$ 白噪声后，分别计算这两个候选方向上的 MUSIC 伪谱值。

**参考答案**：当 $d=\lambda$ 时，相邻阵元相位差为 $2\pi\sin(\pm 30^\circ)=\pm\pi$，而 $e^{-\mathrm{j}\pi}=e^{+\mathrm{j}\pi}=-1$，因此 $-30^\circ$ 与 $+30^\circ$ 具有**完全相同的导向矢量** $[1,-1,1,-1]^\top$。两方向向噪声子空间的投影严格相等（均为 $0$；代码以 $10^{-15}$ 截断分母防除零，两处伪谱同达约 $10^{15}$）。这说明超分辨谱估计只能改善统计分辨力，无法消除阵列几何本身的空间混叠；消歧必须靠缩减阵元间距、融合多频点信息或改用非均匀阵。

<a id="e04-04"></a>

#### E04-04：空间平滑怎样恢复两维信号子空间？

沿用 E04-02 完全同相相干双源的无噪接收条件，从四麦线阵上截取麦 $\{1,2,3\}$ 与麦 $\{2,3,4\}$ 两个重叠三元子阵（$L=2,P=3$），计算前向空间平滑矩阵 $\mathbf R_{\mathrm{sm}}$ 及其特征值并对比孔径代价；再检验式(4-18)的**前后向空间平滑（FBSS）**在不拆分子阵（$L=1,P=4$）时能否直接恢复秩 $2$。

**参考答案**：由 E04-02 知全阵合成向量为 $\vec v=[2,0,-2,0]^\top$，两三元子阵向量为 $\vec u_1=[2,0,-2]^\top$ 与 $\vec u_2=[0,-2,0]^\top$。等权平均得

$$\begin{aligned}
\mathbf R_{\mathrm{sm}}&=\frac{1}{2}\big(\vec u_1\vec u_1^H+\vec u_2\vec u_2^H\big)\\
&=\begin{bmatrix}2&0&-2\\0&2&0\\-2&0&2\end{bmatrix}.
\end{aligned}$$

分别以正交向量 $[1,0,-1]^\top,[0,1,0]^\top,[1,0,1]^\top$ 右乘校验，得到降序特征值 $[4,2,0]$，成功从秩 $1$ 恢复出两维信号子空间与一维噪声子空间，代价是有效孔径从全阵的 $3d$ 缩减为 $2d$。

改用式(4-18)的 FBSS 且不拆子阵（$L=1,P=4$）时，反向共轭向量 $\mathbf J\vec v^*=[0,-2,0,2]^\top$ 与 $\vec v$ 恰好正交，故 $\mathbf R_{\mathrm{fb}}=\frac{1}{2}(\vec v\vec v^H+(\mathbf J\vec v^*)(\mathbf J\vec v^*)^H)$ 直接给出降序特征值 $[4,4,0,0]$，在恢复满秩 $2$ 的同时保住了完整 $3d$ 孔径。不过若两源相对相位恰为 $\pi/2$ 使 $\mathbf J\vec v^*$ 与 $\vec v$ 共线，则仍需辅以子阵平移。

<a id="e04-05"></a>

#### E04-05：复算 MDL，并检验哪些输入不成立

复算 §4.6.5 算例 4-5（$M=4,N=100$，特征值 $[9,4,1.1,0.9]$）的四行 MDL 评分，再口算特征值全等于 $[1,1,1,1]$ 时的输出 $\hat K$。若把原特征值整体乘以任意极小正比例常数 $c>0$（例如 $c=10^{-6}$），所选源数是否会改变？若最小特征值恰好等于 $0$，能否随意加上一个小常数当作原 MDL 结果？

**参考答案**：原特征值四行 MDL 评分依次为 $171.355476, 86.437847, \mathbf{28.636055}, 34.538776$，选 $\hat K=2$；全为 $1$ 时所有候选拟合项均为 $0$，惩罚最小的 $\hat K=0$ 胜出。

任意正比例缩放因子 $c>0$ 会在比值 $a_k/g_k$ 中精确约去，因此整体缩放不改变理论评分与源数选择；[`doa.py::mdl_source_count`](../codes/chapters/ch04/core/doa.py) 在对数域采用最大值平移法计算 $\ln a_k-\ln g_k$，可避免极小幅值下的连乘下溢。含零或负特征值的秩亏输入违反 $\sigma^2>0$ 模型前提，函数直接报错拒绝，不会静默加对角加载篡改特征谱。

<a id="e04-06"></a>

#### E04-06：真正减少快拍后，MDL 会怎样变化？

取四麦半波长均匀线阵，参数为 $f=1000\ \mathrm{Hz}$、$c=343\ \mathrm{m/s}$、$d=0.1715\ \mathrm{m}$，两个窄带声源位于 $-30^\circ$ 与 $+30^\circ$。对比七种统计条件：白噪声条件固定每通道方差为 $1$，独立双源每源功率 $p\in\{1,0.1\}$；完全相干双源令两源共用同一单位功率序列；无源有色噪声取四通道噪声协方差 $\operatorname{diag}(9,4,1,1)$。

每次由零均值圆对称复高斯快拍计算 $\hat{\mathbf R}_{xx}=\frac{1}{N}\mathbf X\mathbf X^H$ 送入 `mdl_source_count`，各重复 $200$ 次（脚本见 [`mdl_repeated_trials.py`](../codes/chapters/ch04/examples/mdl_repeated_trials.py)），核对总体特征值并解释四类失效机制。

**参考答案**：在 $\pm 30^\circ$ 半波距四麦阵上，两导向矢量范数平方均为 $4$ 且正交，故独立双源总体特征值为 $[1+4p,1+4p,1,1]$；完全相干同相叠加后信号秩塌缩为 $1$、范数平方集中为 $8$，总体特征值变为 $[9,1,1,1]$。$200$ 次重复抽样结果（附双侧 $95\%$ Wilson 区间）如下：

| 条件 | $N$ | 总体协方差特征值（降序） | 200 次中输出 $[0,1,2,3]$ 的次数 | 与物理源数相符的比例；95% 区间 |
|---|---:|---|---|---|
| 独立双源，$p=1$ | $100$ | $[5,5,1,1]$ | $[0,0,200,0]$ | 100.0%；[98.1%, 100.0%] |
| 独立双源，$p=1$ | $16$ | $[5,5,1,1]$ | $[4,19,163,14]$ | 81.5%；[75.5%, 86.3%] |
| 独立双源，$p=0.1$ | $100$ | $[1.4,1.4,1,1]$ | $[199,1,0,0]$ | 0.0%；[0.0%, 1.9%] |
| 独立双源，$p=0.1$ | $16$ | $[1.4,1.4,1,1]$ | $[192,7,1,0]$ | 0.5%；[0.1%, 2.8%] |
| 完全相干双源，$p=1$ | $100$ | $[9,1,1,1]$ | $[0,199,1,0]$ | 0.5%；[0.1%, 2.8%] |
| 无源、空间白噪声 | $100$ | $[1,1,1,1]$ | $[200,0,0,0]$ | 100.0%；[98.1%, 100.0%] |
| 无源、空间有色噪声 | $100$ | $[9,4,1,1]$ | $[0,0,200,0]$ | 0.0%；[0.0%, 1.9%] |

对照计数可见四类机理：① 快拍从 $100$ 减到 $16$，特征值随机涨落引发 $23$ 次漏检与 $14$ 次过检；② 低功率 $p=0.1$ 时似然下降量抵不过 $\ln N$ 惩罚，几乎全判为 $0$；③ 完全相干双源真实子空间秩就是 $1$，MDL 忠实检出 $1$（$199/200$）；④ 无源有色噪声打破平坦尾部假设，$200$ 次全被误判为 $2$ 个声源。

<a id="e04-07"></a>

#### E04-07：算出四麦亚采样时差并区分理想相量与实际 WAV

沿用 §4.2 四麦均匀线阵，坐标 $x=0,0.04,0.08,0.12\ \mathrm{m}$，设 $\theta=30^\circ$、$c=343\ \mathrm{m/s}$、$f_s=16\ \mathrm{kHz}$（相邻时差 $58.309\ \mu\mathrm{s}$ 即 $0.932945$ 点）。考察第六次谐波频点 $f=6\times 383=2298\ \mathrm{Hz}$ 的理想无噪单音：若四麦不做对齐直接等权平均，合成幅度衰减了多少分贝？

最后读取下方四段合成 WAV，在稳态窗口 $20$～$1980\ \mathrm{ms}$（切片 `320:31680`）内计算未对齐平均与分数延迟对齐平均相对无噪参考的逐样本均方误差（MSE）。

- [无噪麦 1 参考](../codes/chapters/ch04/audio/fractional_reference.wav) ｜ [四通道阵列原始输入](../codes/chapters/ch04/audio/fractional_array.wav) ｜ [未经对齐的四麦平均](../codes/chapters/ch04/audio/fractional_unaligned.wav) ｜ [按已知几何延迟对齐后的四麦平均](../codes/chapters/ch04/audio/fractional_aligned.wav)

**参考答案**：在 $f=2298\ \mathrm{Hz}$ 处，相邻阵元相位差 $\Delta\psi=2\pi f\Delta\tau\approx 0.84191\ \mathrm{rad}$。未经对齐直接等权平均的复相量模长为 $\frac{1}{4}|\sum_{m=0}^3 e^{\mathrm{j}m\Delta\psi}|\approx 0.607893$，幅度损失 $20\log_{10}(0.607893)\approx -4.32345\ \mathrm{dB}$；精确对齐后恢复为 $1$（$0\ \mathrm{dB}$）。

在稳态切片（$31360$ 点，按 16 位整型 WAV 除以 $32768$ 归一，不拟合增益或时移）上相对无噪参考算得：未对齐平均 MSE 为 $0.004222704806$，几何分数延迟对齐后降至 $0.000082220157$，误差功率下降超过一个数量级。其中残差包含宽带成分、线性插值频响损耗、白噪声与量化误差，详见[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md#71-四麦分数采样对齐与纯音宽带相位消歧主清单-6-wav关联-e04-07e04-16) §7.1。

**用估计方向做延迟求和**。假设只知道阵列坐标，不知道声源方向。把四麦输入送入 §4.3 的 SRP-PHAT，在样本区间 `[320,16000)` 内取完整的 256 点 Hann 窗（帧移 64 点），按 $1^\circ$ 间隔扫描 $-90^\circ$ 到 $+90^\circ$，只累加 375～3000 Hz 频点。把谱峰角度代回 §4.2 传播公式：若第 $m$ 路相对麦 1 的到达时差为 $\hat\tau_m$，在线性插值后取 $x_m[n+f_s\hat\tau_m]$ 再等权平均（$\hat\tau_m<0$ 表示该路先到，应取该路较早样本）。

用后半段 `[16320,31680)` 的 15360 点计算波形均方误差，干净参考仅在评分时使用。实际扫描取到 242 帧，峰值在 $+30^\circ$，第四路相对第一路早到约 2.799 点。四种输出与同一干净参考对比如下：

| 输出 | 均方误差 |
|---|---:|
| 用估计角 $+30^\circ$ 对齐后平均 | $8.13\times10^{-5}$ |
| 只用麦 1 | $4.01\times10^{-4}$ |
| 四麦直接平均 | $4.30\times10^{-3}$ |
| 把估计角写反为 $-30^\circ$ 再对齐 | $9.55\times10^{-3}$ |

在仓库根目录运行下列命令查看 `E04-07` → `scan_then_align`，[第 5 章 §5.2](05_beamforming.md#sec-5-2) 将从频域推导同样的补时差与等权相加：

    .venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_spatial

<a id="e04-08"></a>

#### E04-08：双源分辨率独立复算与单因素改参

先手算 §4.8.1 中 $20\ \mathrm{dB}$ 配置下的单麦噪声方差及 $99/200$ 对应的成功率百分比，再运行 [`doa_resolution_trials.py`](../codes/chapters/ch04/doa_resolution_trials.py)，分别传入 `--snapshots 400 --snr-db 20` 与 `--snapshots 64 --snr-db 0` 复核 §4.8.1 表中计数。随后做单因素对照——固定 $0\ \mathrm{dB}$ 将快拍由 $64$ 提到 $400$，或固定 $64$ 快拍将信噪比提到 $20\ \mathrm{dB}$——观察 $8^\circ$ 下 Capon 与 MUSIC 恢复的主导因素。

**参考答案**：两单位功率独立源总功率为 $1+1=2$，$20\ \mathrm{dB}$ 对应线性比 $100$，故单麦噪声方差为 $2/100=0.02$。$99/200$ 对应观察成功率 $49.5\%$（保留 $101$ 次失败在分母中），双侧 $95\%$ Wilson 区间约为 $42.6\%$～$56.4\%$。每次仅变动快拍数或信噪比中的一个参数，才能把 $8^\circ$ 分辨率恢复准确归因于样本协方差方差缩小还是信号—噪声特征值间隙拉大。

<a id="e04-09"></a>

#### E04-09：用两行子阵手算 ESPRIT 最小二乘解

给定三麦半波距线阵（$d=\lambda/2$）上的单源理想信号子空间向量 $\vec e=[1,\mathrm{j},-1]^\top$，截取 $\vec e_1=[e_1,e_2]^\top$、$\vec e_2=[e_2,e_3]^\top$；随后模拟有限快拍扰动，仅把第三项改为 $-0.9+0.1\mathrm{j}$。分别手算两种情形下的 $\vec e_1^H\vec e_1$、$\vec e_1^H\vec e_2$、最小二乘标量算子 $\hat\Psi$（单源下即唯一特征值 $\hat\zeta_1=\hat\Psi$）、残差范数 $\|\vec e_2-\vec e_1\hat\Psi\|_2$ 以及反演方位角。

**参考答案**：两种情形下 $\vec e_1=[1,\mathrm{j}]^\top$，分母均为 $\vec e_1^H\vec e_1=2$。

- **无扰动理想向量**：$\vec e_1^H\vec e_2=\mathrm{j}+(-\mathrm{j})(-1)=2\mathrm{j}$，得 $\hat\zeta_1=\hat\Psi=+\mathrm{j}$，残差为零，由式(4-21)得 $\hat\theta=\arcsin((\pi/2)/\pi)=30^\circ$；
- **第三分量扰动后**：$\vec e_1^H\vec e_2=\mathrm{j}-\mathrm{j}(-0.9+0.1\mathrm{j})=0.1+1.9\mathrm{j}$，故 $\hat\zeta_1=\hat\Psi=0.05+0.95\mathrm{j}$。残差 $\vec r=\vec e_2-\vec e_1\hat\Psi=[-0.05+0.05\mathrm{j},\,0.05+0.05\mathrm{j}]^\top$，二范数为 $\sqrt{4\times 0.0025}=0.1$；辐角 $\operatorname{atan2}(0.95,0.05)\approx 86.987^\circ$，反演方位角 $\arcsin(86.987^\circ/180^\circ)\approx 28.90^\circ$。

扰动后 $|\hat\zeta_1|=|\hat\Psi|\ne 1$；若交换两子阵改解 $\vec e_2^+\vec e_1$，分母变为 $\vec e_2^H\vec e_2=1.82$，不再等于原 $\hat\Psi$ 共轭，但辐角正好反号，反演式同步添负号即可。

<a id="e04-10"></a>

#### E04-10：麦对更多，就有同样多的独立时差吗？

三只麦克风观测同一次点声源发声事件（$\tau_{ij}=t_i-t_j$），三对独立搜峰测得 $\vec z=[\hat\tau_{12},\hat\tau_{23},\hat\tau_{31}]^\top=[30,20,-40]^\top\ \mu\mathrm{s}$。检验闭合条件并求最小二乘闭合投影；再设三路到达时间测量误差独立零均值、标准差均为 $10\ \mu\mathrm{s}$，推导以麦 $1$ 为公共参考时两组参考时差误差的相关系数。

**参考答案**：同源真实时差绕三角形一周恒满足 $(t_1-t_2)+(t_2-t_3)+(t_3-t_1)=0$，而实测和为 $30+20-40=+10\ \mu\mathrm{s}\ne 0$，存在 $10\ \mu\mathrm{s}$ 闭合残差。要求修正量满足 $d_1+d_2+d_3=-10\ \mu\mathrm{s}$ 且平方和最小，由柯西—施瓦茨不等式得三项均摊 $d_1=d_2=d_3=-10/3\ \mu\mathrm{s}$，投影结果为 $[26.6667,\,16.6667,\,-43.3333]^\top\ \mu\mathrm{s}$。

以麦 $1$ 为公共参考作差得 $e_{21}=e_2-e_1$、$e_{31}=e_3-e_1$：方差均为 $\operatorname{var}(e_{21})=200\ \mu\mathrm{s}^2$，互协方差 $\mathbb{E}[e_{21}e_{31}]=\mathbb{E}[e_1^2]=100\ \mu\mathrm{s}^2$，相关系数达到 $100/200=0.5$。一般地，$M$ 只麦克风虽有 $M(M-1)/2$ 对，但同源独立时差自由度仅 $M-1$ 个，详见 [Velasco 等（2015, §IV）](https://publications.idiap.ch/downloads/papers/2015/Velasco_IEEE_2015.pdf)。

<a id="e04-11"></a>

#### E04-11：已知有色噪声时，只把协方差白化够不够？

在三元半波距 ULA（$a_m(\theta)=e^{+\mathrm{j}\pi m\sin\theta}$，$m=0,1,2$）上设 $0^\circ$ 目标（$\vec a=[1,1,1]^\top$，功率 $1$）叠加已知有色噪声 $\mathbf R_{nn}=\mathbf I_3+9\vec b\vec b^H$，其中 $\vec b=[1,\mathrm{j},-1]^\top$ 为 $30^\circ$ 强干扰（功率 $9$），总协方差 $\mathbf R_{xx}=\vec a\vec a^H+\mathbf R_{nn}$，固定 $K=1$。

手写厄米白化阵 $\mathbf W$，并在 $[-80^\circ,80^\circ]$（步长 $0.1^\circ$）上对比普通 MUSIC、只白化协方差漏改导向、以及协方差与导向同步白化三条链的峰值方向。

**参考答案**：$\mathbf R_{nn}$ 沿 $\vec b$ 特征值为 $1+9\times 3=28$，叠加目标后 $\mathbf R_{xx}$ 降序特征值约为 $[28.369317,\,3.630683,\,1]$，普通 MUSIC 主轴被 $30^\circ$ 强干扰主导。构造厄米白化阵 $\mathbf W=\mathbf R_{nn}^{-1/2}=\mathbf I_3+(1/\sqrt{28}-1)\vec b\vec b^H/3$（记 $q=(1-1/\sqrt{28})/3\approx 0.270339$）并同步变换协方差与候选导向：

$$\begin{aligned}
\mathbf W\mathbf R_{nn}\mathbf W^H&=\mathbf I_3,\\
\mathbf R'_{xx}&=\mathbf W\mathbf R_{xx}\mathbf W^H=(\mathbf W\vec a)(\mathbf W\vec a)^H+\mathbf I_3,\\
\vec a'(\theta)&=\mathbf W\vec a(\theta),\\
P'(\theta)&=\frac{1}{\|\mathbf E_n'^H\vec a'(\theta)\|_2^2}.
\end{aligned}\tag{4-32}$$

白化后目标方向变为 $\mathbf W\vec a=[1+\mathrm{j}q,\,1-q,\,1-\mathrm{j}q]^\top$，模方 $75/28$，$\mathbf R'_{xx}$ 降序特征值为 $[103/28\approx 3.678571,\,1,\,1]$，不再是原 $[1,1,1]^\top$。三条处理链对比：

| 处理链 | 特征分解矩阵 | 搜索代入导向 | 全局峰值方向 | 峰值未截断分母 |
|---|---|---|---:|---:|
| 链 1：普通 MUSIC（误用白噪假设） | $\mathbf R_{xx}$ | $\vec a(\theta)$ | $29.1^\circ$ | 约 $0.001054$ |
| 链 2：只白化协方差、漏改导向 | $\mathbf R'_{xx}$ | $\vec a(\theta)$ | $-4.8^\circ$ | 约 $0.070026$ |
| 链 3：协方差与导向同步白化 | $\mathbf R'_{xx}$ | $\mathbf W\vec a(\theta)$ | **$0.0^\circ$** | 理论 $0$（浮点 $<10^{-24}$） |

只白化协方差却拿未变形的旧尺子 $\vec a(\theta)$ 去量会产生 $-4.8^\circ$ 系统偏差，唯有同步左乘 $\mathbf W$ 才能准确归零（工程中 $\mathbf R_{nn}$ 需从纯噪声段估计）。

<a id="e04-12"></a>

#### E04-12：直接空间求和与“最近格点”是同一个目标吗？

分两段复算：① 远场双麦间距 $d=0.08575\ \mathrm{m}$、声速 $c=343\ \mathrm{m/s}$，真源在 $30^\circ$（$\tau_{12}=125\ \mu\mathrm{s}$），在 $f_1=1000\ \mathrm{Hz}$ 与 $f_2=2000\ \mathrm{Hz}$ 上手算式(4-7)对候选角 $\{-30^\circ,0^\circ,30^\circ\}$ 的平均得分。

② 在图 14 的近场四麦均匀网格上对比 SRP 最高分格点与欧氏最近格点：四麦坐标为 $(0,0),(4,0),(0,3),(4,3)\ \mathrm{m}$，真源在 $(5.5,3.8)\ \mathrm{m}$，$90\times 68$ 网格覆盖 $x\in[-0.5,7.0]\ \mathrm{m}$、$y\in[-0.5,5.2]\ \mathrm{m}$，高斯峰宽 $\sigma_\tau=1/6000\ \mathrm{s}$。

**参考答案**：① 远场两频点单位模互谱补偿实部平均得：

| 候选方向 | 时延差 $\tau(\theta)-\tau_{12}$ | $1000\ \mathrm{Hz}$ 实部 | $2000\ \mathrm{Hz}$ 实部 | 式(4-7)平均得分 |
|---|---:|---:|---:|---:|
| $-30^\circ$ | $-250\ \mu\mathrm{s}$ | $\cos(-\pi/2)=0$ | $\cos(-\pi)=-1$ | $-0.5$ |
| $0^\circ$ | $-125\ \mu\mathrm{s}$ | $\cos(-\pi/4)=\sqrt2/2$ | $\cos(-\pi/2)=0$ | $\sqrt2/4\approx 0.353553$ |
| $30^\circ$ | $0\ \mu\mathrm{s}$ | $1$ | $1$ | **$1.0$** |

② 图 14 近场网格中，真源不在离散格点上：**SRP 最高分格点**位于 $(5.56741573,\,3.83880597)\ \mathrm{m}$（得分 $0.981787$，距真源 $0.07779\ \mathrm{m}$），而**欧氏最近格点**位于左侧 $(5.48314607,\,3.83880597)\ \mathrm{m}$（距真源仅 $0.04231\ \mathrm{m}$，得分却跌至 $0.918963$）。因为几何雅可比在径向不敏感而在切向敏感，沿径向外移引起的时差残差远小于横向微偏，“时差最吻合格点”与“欧氏最近格点”是两个不同的优化目标。

<a id="e04-13"></a>

#### E04-13：换一套子空间基，ESPRIT 方向为什么仍可不变？

取四元半波距 ULA，双源位于 $\mp 30^\circ$，移位对角阵 $\mathbf D=\operatorname{diag}(-\mathrm{j},+\mathrm{j})$，用非正交可逆阵 $\mathbf T=\begin{bmatrix}1&1\\0&1\end{bmatrix}$ 构造混合基 $\mathbf E_s=\mathbf A\mathbf T$。手算式(4-20)算子 $\boldsymbol\Psi$ 及其特征值；解释为何两子阵不能各自独立作特征分解；并计算间距扩大为 $d=\lambda$、真源在 $40^\circ$ 时 ESPRIT 主值反解的混叠角。

**参考答案**：$\mathbf T^{-1}=\begin{bmatrix}1&-1\\0&1\end{bmatrix}$，相似变换给出上三角非酉算子

$$\boldsymbol\Psi=\mathbf T^{-1}\mathbf D\mathbf T=\begin{bmatrix}-\mathrm{j}&-2\mathrm{j}\\0&+\mathrm{j}\end{bmatrix}.$$

虽非酉阵，对角特征值仍精确为 $-\mathrm{j},+\mathrm{j}$，代入式(4-21)精确还原 $-30^\circ,+30^\circ$。若第二子阵单独乘额外相位 $\mathrm{j}$（两块不再共享同一 $\mathbf T$），$+30^\circ$ 移位因子被篡改为 $\mathrm{j}^2=-1$，角度错跳至 $\pm 90^\circ$。

而当 $d=\lambda$、真源在 $40^\circ$ 时，相邻真实相位 $2\pi\sin 40^\circ>\pi$ 发生主值折叠，式(4-21)落入混叠角 $\theta_{\mathrm{principal}}=\arcsin(\sin 40^\circ-1)\approx -20.929098^\circ$——此类几何混叠无法靠条件数发现，应在可见域设计阶段规避。

<a id="e04-14"></a>

#### E04-14：正方形四麦阵的 Gauss–Newton 更新与相关 TDOA 的 GLS 比较

四麦排成边长 $1\ \mathrm{m}$ 的正方形 $(0,0),(1,0),(0,1),(1,1)\ \mathrm{m}$，以麦 $1$ 为参考，从中心初值 $\vec p_0=(0.5,0.5)\ \mathrm{m}$ 出发：

1. **无噪非线性一步精修**：设真实声源在 $(0.4,0.7)\ \mathrm{m}$，按式(4-10)～式(4-11)手算一步无阻尼等权 Gauss–Newton 更新并回代检验非线性残差；
2. **相关误差下的 LS vs GLS**：现将真源与初值同置于 $(0.5,0.5)\ \mathrm{m}$，四麦独立距离测量误差标准差同为 $\sigma=0.01\ \mathrm{m}$，以麦 $1$ 为公共参考构成相关误差协方差 $\mathbf C=\sigma^2(\mathbf I_3+\vec 1\vec 1^\top)$。对实测残差 $\vec z=[0.02,-0.01,0.03]^\top\ \mathrm{m}$，对比等权 LS 与广义最小二乘（GLS）的一步更新及总体误差协方差。

**参考答案**：在中心 $\vec p_0=(0.5,0.5)\ \mathrm{m}$ 处，四麦单位视线向量为 $[\pm 1,\pm 1]^\top/\sqrt 2$，按式(4-11)拼出共用雅可比矩阵 $\mathbf J=-\sqrt 2\begin{bmatrix}1&0\\0&1\\1&1\end{bmatrix}$，正规阵 $\mathbf J^\top\mathbf J=\begin{bmatrix}4&2\\2&4\end{bmatrix}$。

1. **Gauss–Newton 一步更新**：真源距离差观测 $\vec z\approx[0.11572867,-0.30622577,-0.13540538]^\top\ \mathrm{m}$（初始残差范数 $0.35426257\ \mathrm{m}$），解得 $\Delta\vec p=(\mathbf J^\top\mathbf J)^{-1}\mathbf J^\top\vec z\approx[-0.09481777,\,0.20354908]^\top\ \mathrm{m}$，更新位置 $\vec p_1\approx(0.40518223,0.70354908)\ \mathrm{m}$，回代原根号方程后非线性残差降至 $0.01392751\ \mathrm{m}$。
2. **相关误差 GLS 与 Gauss–Markov 最优性**：因 $\mathbf C^{-1}=\sigma^{-2}(\mathbf I_3-\tfrac{1}{4}\vec 1\vec 1^\top)$，记信息阵 $\mathbf H=\mathbf J^\top\mathbf C^{-1}\mathbf J$，GLS 闭式解与总体协方差为

$$\begin{aligned}
\mathbf G&=\mathbf H^{-1}\mathbf J^\top\mathbf C^{-1}\\
&=\frac{1}{\sqrt 2}\begin{bmatrix}-1/2&1/2&-1/2\\1/2&-1/2&-1/2\end{bmatrix},\\
\widehat{\Delta\vec p}_{\mathrm{GLS}}&=\mathbf G\vec z,\qquad
\mathbf V_{\mathrm{GLS}}=\mathbf H^{-1}=\frac{\sigma^2}{2}\mathbf I_2.
\end{aligned}\tag{4-33}$$

对比等权增益矩阵

$$\begin{aligned}
\mathbf L&=(\mathbf J^\top\mathbf J)^{-1}\mathbf J^\top\\
&=\frac{1}{\sqrt 2}\begin{bmatrix}-2/3&1/3&-1/3\\1/3&-2/3&-1/3\end{bmatrix}
\end{aligned}$$

代入 $\vec z$ 的结果：

| 估计器 | $\Delta p_x\ (\mathrm{m})$ | $\Delta p_y\ (\mathrm{m})$ | 更新后坐标 $(\mathrm{m})$ | 本次误差平方 $(\mathrm{m}^2)$ |
|---|---:|---:|---|---:|
| 等权 LS | $-0.018856181$ | $+0.002357023$ | $(0.481143819,\,0.502357023)$ | $0.000361111$ |
| 加权 GLS | $-0.021213203$ | $0.000000000$ | $(0.478786797,\,0.500000000)$ | $0.000450000$ |

虽然在此单个样本上 GLS 误差平方略高于 LS，但总体协方差之差满足

$$\operatorname{Cov}_{\mathrm{LS}}-\operatorname{Cov}_{\mathrm{GLS}}
=\frac{\sigma^2}{18}\begin{bmatrix}1&1\\1&1\end{bmatrix}\succeq\mathbf 0,$$

证实在长期统计平均下 GLS 方差严格更小——不能凭单次样本成败否定 Gauss–Markov 统计最优性。

<a id="e04-15"></a>

#### E04-15：指定完整模型后，怎样算一个局部时延 CRLB？

单通道接收 $8$ 点实序列（$n=0,\ldots,7$，$f_s=8000\ \mathrm{Hz}$）：已知余弦 $s[n;\tau]=\cos[2\pi f_0(n/f_s-\tau)]$（$f_0=1000\ \mathrm{Hz}$）叠加独立同分布实高斯白噪 $\epsilon[n]\sim\mathcal N(0,0.01)$。在 $\tau_0=0$ 邻域推导 Fisher 信息与局部标准差下界，并说明它与全局整周期模糊的区别。

**参考答案**：对数似然 $\ell(\tau)=-\frac{1}{2\sigma^2}\sum_{n=0}^7(y[n]-s[n;\tau])^2$，求导取平方期望得 Fisher 信息与局部 CRLB：

$$\begin{aligned}
\mathcal I(\tau)&=\frac{1}{\sigma^2}\sum_{n=0}^7\big(s'[n;\tau]\big)^2,\\
\operatorname{var}(\hat\tau)&\ge\mathcal I(\tau)^{-1}.
\end{aligned}\tag{4-34}$$

在 $\tau_0=0$ 处 $s'[n;0]=2\pi(1000)\sin(\pi n/4)$，因 $\sum_{n=0}^7\sin^2(\pi n/4)=4$，代入得 $\mathcal I(0)=4(2000\pi)^2/0.01\approx 1.579136704\times 10^{10}\ \mathrm{s}^{-2}$，局部方差下界约 $6.332574\times 10^{-11}\ \mathrm{s}^2$，局部标准差下界约 $7.957747\ \mu\mathrm{s}$。须区分局部与全局：$1000\ \mathrm{Hz}$ 余弦每隔 $1\ \mathrm{ms}$ 严格重复，CRLB 仅刻画真值峰底的局部似然曲率，无法消除相隔整周期的全局多峰模糊。

<a id="e04-16"></a>

#### E04-16：纯音的两个相同延迟候选，宽带能否区分？

双麦间距 $d=0.20\ \mathrm{m}$，$c=343\ \mathrm{m/s}$，$f_s=16\ \mathrm{kHz}$（可见域上限 $\pm 9.329446$ 点）。真值时差为 $l=+2$ 点（$+125\ \mu\mathrm{s}\leftrightarrow +12.378863^\circ$），另取同样落在可见域内的候选 $l=-6$ 点（$-40.025240^\circ$）。在稳态整周期切片 `8192:9216`（$1024$ 点，不加窗）上对比两段合成双声道音频的活动频点 PHAT 得分：

- [纯 2 kHz 双通道](../codes/chapters/ch04/audio/doa_ambiguity_tone.wav)（仅 $k=128$ 活动） ｜ [宽带多正弦双通道](../codes/chapters/ch04/audio/doa_ambiguity_broadband.wav)（$k=20\ldots 384$ 共 $365$ 频点活动）

**参考答案**：$16\ \mathrm{kHz}$ 下 $2\ \mathrm{kHz}$ 纯音每周期恰占 $8$ 点，候选 $l=-6$ 与真值 $l=+2$ 相差一整周期（相位差 $2\pi$），因此纯音单频 PHAT 得分在两处均为满分 $1$。

宽带多正弦在真值 $l=+2$ 处全部 $365$ 频点同相投出 $+1$，而在错位 $8$ 点的 $l=-6$ 处各频点按 $\cos(2\pi k/128)$ 正负相消，浮点与 16 位 WAV 读回均一致降至 $-0.044266776$，消除了单频周期歧义。详见[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md#71-四麦分数采样对齐与纯音宽带相位消歧主清单-6-wav关联-e04-07e04-16) §7.1。

<a id="e04-17"></a>

#### E04-17：导向精确对齐，聚焦后的噪声就仍是白的吗？

复算 §4.6.3 图 48 背后的精确 $2\times 2$ 算例：两麦正横单源在两频点导向同为 $\vec a=[1,1]^\top$，单频协方差均为 $\mathbf R_{xx}=\vec a\vec a^H+\mathbf I_2=\begin{bmatrix}2&1\\1&2\end{bmatrix}$。

取 $\mathbf T_1=\mathbf I_2$ 与非酉聚焦阵 $\mathbf T_2=\begin{bmatrix}2&-1\\-1&2\end{bmatrix}$，验证 $\mathbf T_2\vec a=\vec a$，手算式(4-24)跨频平均后的总协方差 $\mathbf R_{xx,f}$、噪声协方差 $\mathbf R_{nn,f}$ 及主特征轴，并构造白化矩阵 $\mathbf W$ 恢复正确排序。

**参考答案**：直接检验 $\mathbf T_2\vec a=[1,1]^\top=\vec a$（信号导向完全不变），但对正交方向 $\vec q=[1,-1]^\top$ 有 $\mathbf T_2\vec q=3\vec q$（噪声功率放大 $9$ 倍）。代入式(4-24)得

$$\begin{aligned}
\mathbf R_{nn,f}&=\frac{1}{2}(\mathbf I_2+\mathbf T_2\mathbf T_2^H)=\begin{bmatrix}3&-2\\-2&3\end{bmatrix},\\
\mathbf R_{xx,f}&=\vec a\vec a^H+\mathbf R_{nn,f}=\begin{bmatrix}4&-1\\-1&4\end{bmatrix}.
\end{aligned}$$

验证 $\mathbf R_{xx,f}\vec q=5\vec q$ 而 $\mathbf R_{xx,f}\vec a=3\vec a$：最大特征值 $5$ 来自被非酉变换放大的正交纯噪声轴，直接运行 MUSIC 会将信号与噪声主轴颠倒。

令正交投影阵 $\mathbf P_a=\vec a\vec a^H/2$、$\mathbf P_q=\vec q\vec q^H/2$，取同步白化阵 $\mathbf W=\mathbf P_a+\frac{1}{\sqrt 5}\mathbf P_q$，检验得 $\mathbf W\mathbf R_{nn,f}\mathbf W^H=\mathbf I_2$、$\mathbf W\mathbf R_{xx,f}\mathbf W^H=\vec a\vec a^H+\mathbf I_2$，降序特征值恢复为 $[3,1]$（沿 $\vec a,\vec q$），与图 48 完全一致。

<a id="e04-18"></a>

#### E04-18：两个完全相干源，酉聚焦后跨频平均能恢复两维吗？

复算 §4.6.3 图 49 背后的四麦双频模型：设 $d=0.1715\ \mathrm{m}$、$c=343\ \mathrm{m/s}$、$f_s=16\ \mathrm{kHz}$，相干双源位于 $\mp 30^\circ$，源 $2$ 相对源 $1$ 严格推迟 $4$ 点（$0.25\ \mathrm{ms}$），工作频点为 $f_1=1\ \mathrm{kHz}$ 与 $f_3=3\ \mathrm{kHz}$。手算未聚焦与经行置换酉阵 $\mathbf P$（行序 `[0,3,2,1]`）聚焦后跨频平均的相量协方差特征值，并核对配套稳态合成 WAV（评分窗 `2400:29600`）的浮点与 16 位 WAV 读回结果。

- [源 1 参考](../codes/chapters/ch04/focus_audio/focus_reference.wav) ｜ [源 2 延迟副本](../codes/chapters/ch04/focus_audio/focus_delayed_source.wav) ｜ [原始四通道阵列](../codes/chapters/ch04/focus_audio/focus_array.wav) ｜ [已知分量酉聚焦四通道](../codes/chapters/ch04/focus_audio/focus_known_focused.wav)

**参考答案**：$4$ 点延迟在 $1\ \mathrm{kHz}$ 与 $3\ \mathrm{kHz}$ 的复比例分别为 $q_1=-\mathrm{j}$ 与 $q_3=+\mathrm{j}$。记 $1\ \mathrm{kHz}$ 导向 $\vec a_-=[1,-\mathrm{j},-1,+\mathrm{j}]^\top$、$\vec a_+=\vec a_-^*$，在 $3\ \mathrm{kHz}$ 两方向导向恰互换，故接收相量满足 $\vec v_1=\vec a_--\mathrm{j}\vec a_+$、$\vec v_3=\vec a_++\mathrm{j}\vec a_-=+\mathrm{j}\vec v_1$。

未聚焦直接跨频平均时两外积相同，降序特征值仍为 $[8,0,0,0]$（秩 $1$）。施加酉置换 $\mathbf P$ 使 $\mathbf P\vec a_\pm=\vec a_\mp$，得聚焦后相量 $\vec v_3'=\mathbf P\vec v_3=\vec a_-+\mathrm{j}\vec a_+$（与 $\vec v_1$ 正交），跨频平均把非对角相干项精确抵消：

$$\begin{aligned}
\overline{\mathbf R}_{ss}&=\tfrac12(\mathbf R_{ss,1}+\mathbf R_{ss,3})=\mathbf I_2,\\
\mathbf R_{xx,\mathrm{avg}}&=\tfrac12\big(\vec v_1\vec v_1^H+\vec v_3'(\vec v_3')^H\big)\\
&=\mathbf A_1\mathbf A_1^H,
\end{aligned}\tag{4-35}$$

降序特征值恢复为 $[4,4,0,0]$（秩 $2$）。稳态窗（$27200$ 点）最小二乘相量投影核验如下，完整参数见[独立清单](../codes/chapters/ch04/focus_audio/MANIFEST.json)：

| 音频文件与取点方式 | 浮点波形正特征值 | 16 位 WAV 读回正特征值 | 数值秩 |
|---|---|---|---:|
| 原始四通道，稳态双频跨频平均 | $8.000000000$ | $8.000267686$ | $1$ |
| 已知分量酉聚焦四通道，同一稳态窗 | $4.000000000,\ 4.000000000$ | $4.000133843,\ 4.000283980$ | $2$ |

<a id="e04-19"></a>

#### E04-19：三麦 root-MUSIC 多项式里，哪些根代表真实方向？

沿用算例 4-4 的三元半波距线阵，真源位于 $0^\circ$，无噪投影阵 $\mathbf Q=\mathbf I_3-\frac{1}{3}\vec 1\vec 1^\top$，记 $z=e^{+\mathrm{j}\pi\sin\theta}$。按式(4-19)写出四次 root-MUSIC 多项式 $p(z)$、解析求全部四个根，并辨别真实声源根与噪声废根。

**参考答案**：对角线求和得 $c_0=2$、$c_{\pm 1}=-2/3$、$c_{\pm 2}=-1/3$，通乘 $z^2$ 因式分解得

$$p(z)=\sum_{r=-2}^2 c_r z^{r+2}=-\frac{1}{3}(z-1)^2(z^2+4z+1).\tag{4-36}$$

四个根为单位圆上的二重根 $z_{1,2}=1$ 及互为倒数的实根 $z_{3,4}=-2\pm\sqrt 3$（约 $-0.267949$ 与 $-3.732051$）。已知 $K=1$，选取单位圆内 $|z|\le 1$ 最贴近单位圆的 $z=1\Rightarrow\hat\theta=\arcsin(0/\pi)=0^\circ$；而圆内另一实根 $-2+\sqrt 3\approx -0.268$ 远离单位圆，属 $M-K=2$ 维噪声自由度衍生的多余代数根，不可误判为第二个声源（浮点求根器在精确二重根处会出现约 $10^{-8}$ 级微分裂，宜结合回代残差检验）。

<a id="e04-20"></a>

#### E04-20：相干系数为 1，MUSIC 峰为什么仍偏离直达？

单发声源沿 $0^\circ$ 直达（$\vec a=[1,1]^\top$）与 $30^\circ$ 镜面反射（$\vec b=[1,\mathrm{j}]^\top$）等幅同相到达双麦半波距阵（$f=4\ \mathrm{kHz}$，$d=0.042875\ \mathrm{m}$），合成流形 $\vec v=\vec a+\vec b=[2,1+\mathrm{j}]^\top$。求无噪协方差秩、通道相干模、叠加 $0.1\mathbf I_2$ 虚拟白噪对照后的特征值比以及单源 MUSIC 全局假峰角度，并核对配套合成 WAV（清单见 [`MANIFEST.json`](../codes/chapters/ch04/reflection_audio/MANIFEST.json)）：

- [公共源参考](../codes/chapters/ch04/reflection_audio/reflection_reference.wav) ｜ [仅直达两麦](../codes/chapters/ch04/reflection_audio/reflection_direct.wav) ｜ [已知反射分量](../codes/chapters/ch04/reflection_audio/reflection_component.wav) ｜ [直达与反射叠加](../codes/chapters/ch04/reflection_audio/reflection_mixed.wav)

**参考答案**：无噪协方差 $\mathbf R_{xx,0}=\vec v\vec v^H=\begin{bmatrix}4&2-2\mathrm{j}\\2+2\mathrm{j}&2\end{bmatrix}$ 严格秩 $1$（降序特征值 $[6,0]$），双通道相干系数模 $\gamma_{12}=\sqrt 8/\sqrt 8=1$；加 $0.1\mathbf I_2$ 虚拟白噪对照后 $\mathbf R_{xx}$ 降序特征值为 $[6.1,\,0.1]$，特征值比高达 $61$。记候选相位 $\psi=\pi\sin\theta$，单源 MUSIC 噪声投影阵 $\mathbf Q=\mathbf I_2-\vec v\vec v^H/6$ 给出投影分母与伪谱峰值：

$$\begin{aligned}
E(\psi)&=\vec a^H(\theta)\mathbf Q\vec a(\theta)=1-\tfrac{2\sqrt 2}{3}\cos(\psi-\pi/4),\\
E_{\min}&=1-\tfrac{2\sqrt 2}{3}\approx 0.057191,\qquad
P_{\max}=9+6\sqrt 2\approx 17.485281.
\end{aligned}\tag{4-37}$$

极小值落在 $\psi=\pi/4\Rightarrow\hat\theta=\arcsin(1/4)\approx 14.477512^\circ$（伪谱值 $17.49$），而真实 $0^\circ$ 与 $30^\circ$ 处伪谱值均仅为 $3.0$。因双径干涉使通道幅度比变为 $1/\sqrt 2\ne 1$、偏离等幅单平面波流形，峰值有限且明显偏离直达方向。这证实单频下“秩为 $1$、相干为 $1$”并不能排除强早期反射（同时注意区分秩为 $1$ 的单频复相量协方差与秩为 $2$ 的实余弦时域二阶矩）。

<a id="e04-21"></a>

#### E04-21：首 CTF 系数比怎样从交叉关系中求出？

固定单个 STFT 频点，设两条两抽头帧域 CTF 为 $[a_0,a_1]=[1,1/2]$、$[b_0,b_1]=[1+\mathrm{j},1/4-\mathrm{j}/2]$，未知源帧在 $p=0,1,2,3$ 取 $[1,0,0,1]$（其余为 $0$）。由卷积观测 $x_p,y_p$ 按式(4-26)在 $p=1,2,3$ 拼出 $3\times 3$ 方程消元解出首抽头比 $g_0=b_0/a_0$，与调制角频率 $\omega=\pi/2\ \mathrm{rad/\text{帧}}$ 下的整段响应比 $B(\omega)/A(\omega)$ 对照，并检验恒幅稳态复指数源 $s_p=e^{+\mathrm{j}\omega p}$ 下的设计矩阵秩。

**参考答案**：保留完整尾帧 $p=4$，算出五帧观测：$x=[1,1/2,0,1,1/2]$，$y=[1+\mathrm{j},1/4-\mathrm{j}/2,0,1+\mathrm{j},1/4-\mathrm{j}/2]$。取 $p=1,2,3$ 拼出满秩回归系统（$\det\mathbf Z=-1/4-\mathrm{j}\ne 0$，条件数约 $3.340248$）：

$$\begin{aligned}
\mathbf Z&=\begin{bmatrix}\tfrac12&1&1+\mathrm{j}\\0&\tfrac12&\tfrac14-\tfrac12\mathrm{j}\\1&0&0\end{bmatrix},\\
\vec y&=\begin{bmatrix}\tfrac14-\tfrac12\mathrm{j}\\0\\1+\mathrm{j}\end{bmatrix},\qquad
\mathbf Z\vec g=\vec y.
\end{aligned}\tag{4-38}$$

由第 $3$ 行直接解出首抽头比 $g_0=1+\mathrm{j}$（相位精确 $45^\circ$），回代解得 $g_2=-1/2$、$g_1=1/4-\mathrm{j}/2$，干净剥离了反射抽头。对照整段两抽头频率响应比 $B(\pi/2)/A(\pi/2)=[(1+\mathrm{j})+(1/4-\mathrm{j}/2)(-\mathrm{j})]/[1-\mathrm{j}/2]=0.1+0.8\mathrm{j}$，相位已拉偏至 $82.875^\circ$。

若源信号退化为无包络起伏的恒幅稳态复指数 $s_p=e^{+\mathrm{j}\omega p}$，相邻帧成比例，无论取多少帧设计矩阵秩恒为 $1$ 而不可解——这说明稳态单一复指数缺少持续激励，可解的本质条件是设计矩阵满列秩，而非幅度包络必须起伏。

<a id="e04-22"></a>

#### E04-22：圆阵相位模式变换怎样导出范德蒙德 ESPRIT？

考察半径 $r=0.04\ \mathrm{m}$ 的开放均匀圆阵（$c=343\ \mathrm{m/s}$），取 $\kappa r=1.0$（$f\approx 1364.75\ \mathrm{Hz}$）、单源 $\theta=30^\circ$（$\varphi=60^\circ$）的无噪总体协方差。利用式(4-23)对一阶模式 $n\in\{-1,0,+1\}$ 算出径向均衡权 $w_0,w_{\pm 1}$，对比 $M=8$ 与 $M=4$ 跑闭式相位模式 ESPRIT 的方位偏差，并求该开放圆阵前两个柱贝塞尔奇异零频。

**参考答案**：由幂级数算得 $J_0(1)\approx 0.765198$、$J_1(1)\approx 0.440051$，故 $w_0=1/J_0(1)\approx 1.306852$。对于 $n=\pm 1$，利用柱贝塞尔负阶对称 $J_{-1}(x)=-J_1(x)$ 与 $\mathrm{j}^{-1}=-\mathrm{j}$，两负号抵消，故 $w_{-1}=w_{+1}=1/(\mathrm{j}J_1(1))\approx -2.272466\mathrm{j}$。

核对首阶圆周折叠混叠 $|J_7(1)|\approx 1.50\times 10^{-6}$ 与 $|J_3(1)|\approx 1.956\times 10^{-2}$：

| 圆阵阵元数 $M$ | $n=+1$ 主耦合阶 $n-M$ | 首混叠比 $\lvert J_{n-M}/J_1\rvert$ | 模式变换输出 $\hat\theta$ | 绝对偏差 $\lvert\hat\theta-30^\circ\rvert$ |
|---:|---:|---:|---:|---:|
| $8$ | $-7$ | $3.41\times 10^{-6}$ | $29.999830^\circ$ | $1.70\times 10^{-4}\,^\circ$ |
| $4$ | $-3$ | $4.45\times 10^{-2}$ | $32.184900^\circ$ | **$2.184900^\circ$** |

$M=8>2\kappa r+2$ 时误差不足万分之二度；减为 $M=4$ 时 $\ell=-3$ 阶混叠即便在无噪总体协方差上也造成 $+2.18^\circ$ 确定性偏置。开放圆阵前两个贝塞尔零点 $z_{0,1}\approx 2.404826$ 与 $z_{1,1}\approx 3.831706$ 对应奇异频点 $f_{0,1}\approx 3281.99\ \mathrm{Hz}$ 与 $f_{1,1}\approx 5229.33\ \mathrm{Hz}$，须改用刚性障板或避频工作，纯 NumPy 核见 [`uca_cdr.py`](../codes/chapters/ch04/core/uca_cdr.py)。

<a id="e04-23"></a>

#### E04-23：双麦盲相干扩散比怎样闭式筛除混响频点？

在 §4.6.4 的双麦盲相干扩散比模型下（文献见 [Schwarz 与 Kellermann, *IEEE/ACM TASLP*, 2015, 式(25)](https://doi.org/10.1109/TASLP.2015.2418571)）：由 $\Gamma_x=(\gamma\Gamma_s+\Gamma_n)/(\gamma+1)$ 出发引入 $u=1/\gamma$ 并利用 $|\Gamma_s|^2=1$ 推导式(4-27)；随后在已知实扩散相干 $\Gamma_n=1/2$、直达相干 $\Gamma_s=\mathrm{j}$（真值 $\gamma=2$）上全有理数手算核验，并检验纯混响、高相干（$\Gamma_x=0.999\mathrm{j}$）与直流极限（$\Gamma_n=1$）三条边界。

**参考答案**：移项得 $\Gamma_s=\Gamma_x+u(\Gamma_x-\Gamma_n)$，两边取模平方并利用 $\Gamma_n\in\mathbb R$ 整理为二次方程 $au^2+2bu+c_0=0$（系数见式 4-27）。在 $\Gamma_x\ne\Gamma_n$ 且 $|\Gamma_x|<1$ 时，$a>0$、$c_0<0$，判别式 $b^2-ac_0>b^2$，唯一正根为 $u=(-b+\sqrt{b^2-ac_0})/a$。取倒数并将分母有理化，得到式(4-27)。

代入 $\Gamma_n=1/2,\Gamma_s=\mathrm{j},\gamma=2$：观测复相干 $\Gamma_x=(2\mathrm{j}+1/2)/3=\frac{1}{6}+\frac{2}{3}\mathrm{j}$，故 $|\Gamma_x|^2=17/36$、$\Gamma_x-\Gamma_n=-\frac{1}{3}+\frac{2}{3}\mathrm{j}$，算得

$$\begin{aligned}
a&=\frac{20}{36},\qquad b=\frac{14}{36},\qquad c_0=-\frac{19}{36},\\
\sqrt{b^2-ac_0}&=\frac{24}{36},\\
\widehat{\mathrm{CDR}}_{\mathrm{nodir}}&=\frac{14+24}{19}=\mathbf{2},
\end{aligned}$$

对应可靠性权重 $w_{\mathrm{CDR}}=2/3$。再检查三个边界。

1. 纯混响 $\Gamma_x=\Gamma_n=1/2$ 时 $a=b=0,c_0=-3/4$，方程没有有限 $u$，由混合模型得到 $\widehat{\mathrm{CDR}}=0,w_{\mathrm{CDR}}=0$。
2. 强直达 $\Gamma_x=0.999\mathrm{j}$ 时输出 $\widehat{\mathrm{CDR}}\approx 999.125$；若升到 $|\Gamma_x|=1$ 且 $|\Gamma_n|<1$，则为纯相干，CDR 趋于无穷，权重趋于 $1$。
3. 直流处 $\Gamma_n=\Gamma_s=1$，不论入射方向均无法识别混合比例。`cdr_nodir` 对 $|\Gamma_n|\ge 1-\epsilon$ 报错。

<a id="e04-24"></a>

#### E04-24：$\ell_1$ 稀疏定位的离网格基底失配与 SELD 位置相关 $F_{20^\circ}$ 耦合

针对 §4.7 的两项现代定位边界完成可复算验证，代码入口为 [`chapter04_experiments.py`](../codes/chapters/ch04/chapter04_experiments.py) 中的 `exercise_04_24`：

1. **离网格基底失配（Off-Grid Basis Mismatch）**：取 $M=8$ 元半波长均匀线阵（$d=\lambda/2$），构建 $5^\circ$ 步长粗糙角度字典 $\mathcal G=\{-60^\circ,-55^\circ,\ldots,+60^\circ\}$，共 $N_g=25$ 列单位范数导向矢量 $\vec\phi(\theta)=\frac{1}{\sqrt{8}}[1,e^{\mathrm{j}\pi\sin\theta},\ldots,e^{\mathrm{j}7\pi\sin\theta}]^\top$。

    对无噪单源分别置于**在格点** $\theta_{\mathrm{on}}=10.0^\circ$ 与**离格点** $\theta_{\mathrm{off}}=12.5^\circ$（恰在 $10^\circ$ 与 $15^\circ$ 中点），按[附录 C §18.4.3](18_appendix-advanced-math.md#sec-18-4-3) 的复数近端软阈值迭代（ISTA）求解复 LASSO $\min_{\vec s\in\mathbb C^{25}}\frac{1}{2}\|\vec y-\boldsymbol\Phi\vec s\|_2^2+\mu\|\vec s\|_1$，取 $\mu=0.02$、步长 $\alpha=1/\|\boldsymbol\Phi\|_2^2$，从零初值迭代 $1500$ 步。

    比较三项指标：(a) 恢复支撑稀疏度（以 $|s_g|>10^{-6}$ 计）；(b) 峰值权重与相邻 $10^\circ/15^\circ$ 格点间的能量分裂；(c) 相对拟合残差 $\|\vec y-\boldsymbol\Phi\vec s\|_2/\|\vec y\|_2$ 与虚假旁瓣泄漏。

2. **SELD 位置相关 $F_{20^\circ}$ 耦合**：设共有 $N_{\mathrm{ref}}=4$ 个真实声学事件，系统预测的全部 $4$ 个事件类别均与真值一致，在标准 DCASE SELD 空间门限 $T_{\mathrm{DOA}}=20^\circ$ 下四者的 DOA 误差为 $[5^\circ,12^\circ,19^\circ,24^\circ]$。

    按位置相关事件检测口径，类别匹配但角误差超过 $20^\circ$ 时同时记为 $1$ 次漏检 $\mathrm{FN}_{20^\circ}$ 与 $1$ 次虚警 $\mathrm{FP}_{20^\circ}$。计算位置相关 $F_{20^\circ}=\frac{2\,\mathrm{TP}_{20^\circ}}{2\,\mathrm{TP}_{20^\circ}+\mathrm{FP}_{20^\circ}+\mathrm{FN}_{20^\circ}}$、类别相关定位召回率 $LR_{\mathrm{CD}}$ 与平均定位误差 $LE_{\mathrm{CD}}$，再对比当第 $4$ 个事件角误差由 $24^\circ$ 改善至 $18^\circ$ 时各项指标的跳变。

**参考答案**：

1. **在格点与离格点 ISTA 精确对照**：字典谱范数平方 $L=\|\boldsymbol\Phi\|_2^2\approx 4.112507$，步长 $\alpha\approx 0.243161$；$1500$ 步迭代后两组解的 KKT 活动集与非活动集违约均低于 $10^{-15}$，达到严格全局最优：

| 真实声源角度 | 支撑原子数 | 峰值方向与权重 | $10^\circ / 15^\circ$ 能量占比 | 虚假旁瓣原子（方向与权重） | $\lVert\vec s\rVert_1$ | 相对残差 $\lVert\vec y-\boldsymbol\Phi\vec s\rVert_2/\lVert\vec y\rVert_2$ |
|---|---:|---:|---:|---|---:|---:|
| 在格点 $10.0^\circ$ | $1$ | $10^\circ$：$0.980000$（$100.00\%$） | $100.00\%$ / $0.00\%$ | 无（$0$ 个，$0.00\%$） | $0.980000$ | $0.020000$ |
| 离格点 $12.5^\circ$ | $4$ | $15^\circ$：$0.515831$（$50.90\%$） | $49.06\%$ / $50.90\%$ | $-5^\circ$（$0.010330$）、$+30^\circ$（$0.010922$） | $1.043479$ | $0.034898$ |

在格点时，$\vec y=\vec\phi(10^\circ)$ 与字典单列精确对齐，满足 KKT 条件的解析解为唯一非零原子 $s_{10^\circ}=1-\mu=0.980000$、相对残差恰好等于 $\mu=0.020000$ 且零旁瓣泄漏。

落到离格点 $12.5^\circ$ 后，支撑稀疏度由 $1$ 膨胀至 $4$：主能量分裂到相邻 $10^\circ$（$|s|=0.506397$，占 $\|\vec s\|_2^2$ 的 $49.06\%$）与 $15^\circ$（$|s|=0.515831$，占 $50.90\%$）。因为 $\sin\theta$ 是上凸函数，空间频率上 $12.5^\circ$ 略近于 $15^\circ$（相关系数 $0.954101>0.953217$），峰值权重几乎腰斩。

同时，$-5^\circ$ 与 $+30^\circ$ 渗出 $2$ 个虚假旁瓣原子（合计占 $\ell_1$ 权重的 $2.04\%$、$\ell_2^2$ 能量的 $0.0432\%$），相对残差攀升至 $0.034898$（在格点的 $1.745$ 倍），$\|\vec s\|_1$ 膨胀至 $1.043479>1$。这也定量解释了 §4.7 引入无网格连续参数方法（FRIDA / 原子范数）的必要性。

2. **SELD 空间门限耦合**：改进前，误差 $[5^\circ,12^\circ,19^\circ,24^\circ]$ 中有 $3$ 个满足 $\le 20^\circ$，第 $4$ 个因 $24^\circ>20^\circ$ 同时记作 $1$ 个漏检与 $1$ 个虚警，故 $\mathrm{TP}_{20^\circ}=3,\mathrm{FP}_{20^\circ}=1,\mathrm{FN}_{20^\circ}=1$，得

$$\begin{aligned}
F_{20^\circ} &= \frac{2\times 3}{2\times 3+1+1}=\frac{6}{8}=75.0\%,\qquad
LR_{\mathrm{CD}}=\frac{4}{4}=100.0\%,\\
LE_{\mathrm{CD}} &= \frac{5^\circ+12^\circ+19^\circ+24^\circ}{4}=15.0^\circ.
\end{aligned}$$

当仅将第 $4$ 个事件角误差由 $24^\circ$ 修正 $6^\circ$ 至 $18^\circ$ 后，全部 $4$ 个事件落入门限内，统计计数变为 $\mathrm{TP}_{20^\circ}=4,\mathrm{FP}_{20^\circ}=0,\mathrm{FN}_{20^\circ}=0$。

平均角误差 $LE_{\mathrm{CD}}$ 仅微降 $1.5^\circ$ 至 $13.5^\circ$、$LR_{\mathrm{CD}}$ 保持 $100.0\%$，而位置相关 $F_{20^\circ}$ 却骤升 $+25.0$ 个百分点至 $100.0\%$——可见空间硬门限耦合会使单事件越界同时扣减精确率与召回率，评测 SELD 模型时须将 $F_{20^\circ}$ 与 $LE_{\mathrm{CD}},LR_{\mathrm{CD}}$ 联合解读。

---

> 📄 本篇信息：配图 9 张 ｜ [回首页](00_overview.md)
