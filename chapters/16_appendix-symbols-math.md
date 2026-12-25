🌐 **简体中文** ｜ [English](../chapters_en/16_appendix-symbols-math.md)

> **附录 A（第 16 章）· 符号、术语与数值速查** ｜ [首页导读](00_overview.md) ｜ 上一篇：[第 15 章](15_target-extraction-diarization.md) ｜ 下一篇：[附录 B 路径与练习](17_appendix-guide.md)

---

## 第 16 章 · 附录 A：符号、术语与数学基础

本附录与[第 0 章](00_math-foundations.md)、[附录 B](17_appendix-guide.md)和[附录 C](18_appendix-advanced-math.md)分工协同：第 0 章（关卡 1A～2）与附录 C（关卡 3）提供系统数学推导与定理验证练习（`E00-01`～`E00-16`）；本附录作为全书唯一的**全局符号基准与跨章消歧规范（`N1–N7`）、代码张量维序表、中英术语词典和四张高频速查卡**；附录 B 则承接学习路径、领域地图、故障排查与综合实战。

阅读正文时若遇到陌生的记号或概念，可先查 §16.1～§16.3 对齐约定；需要完整定理证明时再按[第 0 章 §0.6](00_math-foundations.md#sec-0-6)跳转。§16.4 配有 15 道复算练习（`E16-01`～`E16-15`），专门检验频点索引、复共轭符号、数值库陷阱与量化读回边界。

> **适用范围与复现提示**：本附录的练习与合成音频仅用于复核离散信号处理和数值线性代数的边界性质，均可通过纯 NumPy 教学脚本离线复算，包括 `exercises_engineering`、`spatial_model_exercises` 与 `appendix_a_experiments`；配套音频的只读校验与详细参数见 [§16.4](#sec-16-4) 及[练习与音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

<a name="sec-16-1"></a>

### 16.1 符号表

本书的排版约定与 §2.3 保持一致：**斜体表示标量，头顶箭头表示列向量，加粗大写表示矩阵**；上标 $^H$ 表示共轭转置（厄米转置），上标 $^\top$ 表示普通转置，顶帽 $\hat{\ }$ 表示估计量。按照语音信号处理惯例，带频点自变量的大写斜体字母 $X(f)$、$X(f_k,\ell)$ 或 $X_m[k,\ell]$ 表示单个时频格点上的复数**标量**。

为方便初次翻阅公式的读者速查，全书高频出现的**顶饰、上下标运算与矩阵关系符**含义如下：波浪线 $\tilde{\ }$ 表示经变换、白化或归一化的变量（如白化导向 $\tilde{\vec a}$、归一化互谱 $\tilde G_{\mathrm{PHAT}}$），上横线 $\bar{\ }$ 表示算术均值或时间平均（如平均吸声系数 $\bar\alpha$、样本均值 $\bar{\vec x}$）；上标 $(\cdot)^*$ 表示逐元素复共轭（不转置），$(\cdot)^+$ 表示 Moore–Penrose 伪逆，下标 $(\cdot)_+$ 表示将标量负部或厄米矩阵负特征值截断归零（即向非负实轴或半正定锥投影）；矩阵关系符 $\mathbf A\succ\mathbf 0$ 与 $\mathbf A\succeq\mathbf 0$ 分别表示厄米正定与半正定；范数 $\|\vec x\|_2=\sqrt{\vec x^H\vec x}$ 表示向量欧氏二范数，$\|\mathbf A\|_F=\sqrt{\operatorname{tr}(\mathbf A^H\mathbf A)}$ 表示矩阵全部元素模平方和开根的 Frobenius 范数，$\|\mathbf A\|_2$ 则表示矩阵最大奇异值谱范数。

本书统一采用前向傅里叶核 $e^{-\mathrm{j}2\pi ft}$，其中 $\mathrm{j}=\sqrt{-1}$ 为虚数单位。阵列几何默认参考系为：麦 1 位于原点 $x=0$，麦 2 位于 $+x$ 半轴；正横方向（$+y$ 轴）记为 $0^\circ$，正方位角朝麦 2 顺时针旋转度量；单位向量 $\vec{u}$ 从阵列参考点指向声源，声波传播方向为 $-\vec{u}$。

球谐域公式常改用从 $+x$ 轴逆时针起算的方位角 $\alpha$ 和从 $+z$ 轴向下起算的极角 $\vartheta$。与本书方位角 $\theta$、俯仰角 $\phi_{\mathrm{el}}$ 对接时，先按 $\alpha=\pi/2-\theta$（按 $2\pi$ 周期折叠）和 $\vartheta=\pi/2-\phi_{\mathrm{el}}$ 换算，再代入球谐基函数或开源库接口，详见[§5.8](05_beamforming.md#sec-5-8)。

国际标准 AmbiX 与一阶全景声（FOA）采用 $+x$ 朝正前方、$+y$ 朝正左方、$+z$ 朝正上方的三维右手系，水平方位角从 $+x$ 逆时针转向 $+y$、俯仰角朝 $+z$ 为正。它与上段平面阵列坐标系之间的基底换算对照见[专题Ⅲ §14.2](14_spatial-wearable-arrays.md#sec-14-2)。

为避免跨章阅读时发生记号碰撞，全书统一执行以下七项符号消歧规范（`N1–N7`）：

| 规范 | 跨章统一约定 | 适用范围与特别说明 |
|---|---|---|
| **N1 阵元索引** | 全书默认 1-based（$m=1,\ldots,M$，麦 1 为参考原点） | 仅几何级数、DFT、均匀圆阵及第 3 章坐标、格点与协同阵采用 0-based（$m=0,\ldots,M-1$），并在所在公式前显式声明 |
| **N2 噪声与协方差** | 时域传感器噪声恒记 $v_m[n]$；协方差区分底噪 $\mathbf R_{vv}$ 与总干扰加噪声 $\mathbf R_{nn}$ | 避免与采样下标 $n$ 碰撞；第 5 章源/噪通用类别下标统一记 $c\in\{s,n\}$（$\hat{\mathbf R}_{cc}$） |
| **N3 乘积算符** | $\odot$ 全局唯一表示 Hadamard 逐元素积；$\diamond$ 全局唯一表示按列 Khatri–Rao 积 | $\otimes$ 表示 Kronecker 积；协方差向量化统一写为 $(\mathbf A^*\diamond\mathbf A)\vec q$（[§18.3.3](18_appendix-advanced-math.md#sec-18-3-3)、[§12.7](12_acoustic-imaging.md#sec-12-7)） |
| **N4 残余噪声谱** | 残余噪声功率谱估计统一记 $\hat{\lambda}_d$ | 适用于波束输出端（[§5.7](05_beamforming.md#sec-5-7)、图 51）。[§5.4](05_beamforming.md#sec-5-4) 的输入空间白噪声方差记 $\sigma_n^2$ |
| **N5 STFT 与张量** | 数学公式默认频点在前、帧在后，统一写作 $[k,\ell]$ 或 $(k,\ell)$ | 全书通用记号（含第 5 章与第 15 章）采用频点在前、帧在后；各章代码的数组维序与转换约定见下表 |
| **N6 对角加载** | 绝对加载统一记 $\varepsilon$（$\mathbf R+\varepsilon\mathbf I$），第 7 章 MINT 正则逆记 $\varepsilon_{\mathrm{MINT}}$；相对加载统一记 $\alpha_{\mathrm{dl}}$（$\mathbf R+\alpha_{\mathrm{dl}}\bar\sigma^2\mathbf I$） | 前者与协方差同量纲，后者无量纲；与裸 $\alpha$（如吸声系数、球谐方位角）明确区分 |
| **N7 角频率与相干** | 模拟角频率记 $\omega=2\pi f$（$\mathrm{rad/s}$）；数字角频率记 $\Omega_{\mathrm{d}}=2\pi f/f_s$（$\mathrm{rad/sample}$） | 双耳噪声幅度平方相干度统一记 $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}$（§5.1、§14.7） |

**字母与算符复用**（与 §2.3 一致）：由于阵列、自适应滤波与多目标追踪分属不同传统，少数基础字母会跨章复用。例如波数记 $\kappa=2\pi f/c$，§6.6 用 $\kappa\in[-1,1]$ 记 IPNLMS 混合系数，第 7 章用 $k$ 记 WPE 滞后帧号；$D$ 可记孔径或 PHD 强度；$\lambda$ 可记波长、遗忘因子、时变方差或特征值；$K$ 可记声源数或预测阶数；$\varepsilon$ 可记绝对对角加载或 SRO。乘积算符则按规范 N3 唯一区分 $\odot$ 与 $\diamond$。具体含义以所在公式的定义为准。

本表区分 STFT 网格时，默认 $k$ 是频点索引、$\ell$ 是帧索引，$n$ 是离散采样索引，$t$ 是连续时间。各章沿用各自领域的经典记号时会另行声明下标；跨章对照公式或衔接代码实现时，请先按下表对齐每条坐标轴的物理意义与张量维序：

| STFT 与阵列张量记号 | 数学下标顺序 | 代码张量维序 | 适用范围与转换约定 |
|---|---|---|---|
| $X_m[k,\ell]$、$X(f_k,\ell)$、$\vec{x}(k,\ell)$ | （频点 $k$，帧 $\ell$） | `(C, F, T)`（全书默认 STFT 接口） | 全书主记号，覆盖第 0、2～5、15 章；第 15 章 STFT 统一记 $[k,\ell]$，说话人索引记 $c$ 或 $s$ 以区别频点 $k$ |
| $X_m(f,t)$、$\vec x_f(t)$、$\vec{x}_{ft}$ | （频点 $f$，帧 $t$） | `(F, C, T)`（经 `swapaxes(0, 1)` 转换） | 第 8 章盲源分离与掩码波束（频点在前、帧在后） |
| $X(n,f)$ | （帧 $n$，离散频点 $f$） | `(F, C, T)`（经 `swapaxes(0, 1)` 转换） | 第 7 章 WPE 与附录 B 速查（公式中帧在前、频点在后） |
| 导向矢量 $\vec a(f_k,\theta)$ / 权重 $\vec w(f_k)$ | 单频列向量 $\in\mathbb{C}^M$ | `(F, C)` | 多频波束形成与 DOA 扫描代码接口 |
| 空间协方差矩阵 $\mathbf R_{xx}(f_k)$ | 单频厄米方阵 $\in\mathbb{C}^{M\times M}$ | `(F, C, C)` | 样本协方差、MVDR、MUSIC 与声学成像 CSM |

实信号的**单边谱**取 $0\leq k\leq\lfloor N/2\rfloor$，对应非负物理频率 $f_k=kf_s/N$（Hz）。若保存完整的 $N$ 点 DFT，后半段索引对应负频率：偶数 $N$ 下的 $k>N/2$ 或奇数 $N$ 下的 $k>(N-1)/2$ 应换算为 $(k-N)f_s/N$。偶数 $N$ 的奈奎斯特格点 $k=N/2$ 对实信号自共轭，单边谱中常记为 $+f_s/2$；不要把完整 DFT 末尾格点误读成接近 $+f_s$ 的新高频分量，逐格复算见 [E16-06](#e16-06)。

若需要为**完整双边频谱**的每一个离散格点赋予唯一的有符号代表频率，本书采用与 NumPy 的 `fftfreq` 函数一致的排列规则：

$$f_k^{\mathrm{full}}=
\begin{cases}
kf_s/N,&0\leq k<\lceil N/2\rceil,\\
(k-N)f_s/N,&\lceil N/2\rceil\leq k<N.
\end{cases}\tag{16-1}$$

偶数 $N$ 的奈奎斯特格点在式(16-1)双边约定下记为 $-f_s/2$，而在实信号单边谱中记为 $+f_s/2$。由于 $e^{-\mathrm{j}\pi n}=e^{+\mathrm{j}\pi n}=(-1)^n$ 在所有整数采样时刻 $n$ 取值相同，两者指代同一个离散频点，而非两次独立观测。具体下标映射见 [NumPy `fftfreq` 文档](https://numpy.org/doc/stable/reference/generated/numpy.fft.fftfreq.html)与 [`rfftfreq` 文档](https://numpy.org/doc/stable/reference/generated/numpy.fft.rfftfreq.html)（NumPy 2.5，2026-09-28 核实）。

下表按六个高频知识场景分组列出全书符号，并标注常见代码数组维度（shape）与跨章易混提示，便于检索对照。

**（一）声学传播、几何与坐标系**

| 符号 | 含义、常见代码 shape 与易混提示 |
|---|---|
| $M$, $d$, $D$ | 麦克风数量、相邻阵元间距、阵列总孔径（标量）；索引默认 1-based（$m=1,\ldots,M$），DFT 与第 3 章协同阵等局部用 0-based（规范 N1）；注意区分孔径 $D$ 与 PHD 强度函数 $D(\vec x)$ |
| $c$, $\lambda$, $f$, $f_k$ | 声速（常取 $343\ \mathrm{m/s}$）、波长、连续物理频率（Hz）、单边 DFT 第 $k$ 频点非负频率 $f_k=kf_s/N$；双边负频率按式(16-1)换算，代码 `rfftfreq` 输出 shape `(F,)` |
| $\omega$, $\Omega_{\mathrm{d}}$ | 连续模拟角频率 $\omega=2\pi f$（$\mathrm{rad/s}$）与离散数字角频率 $\Omega_{\mathrm{d}}=2\pi f/f_s$（$\mathrm{rad/sample}$，规范 N7）；数字滤波与 Z 变换中注意无量纲弧度口径 |
| $\kappa=2\pi f/c$ | 波数（$\mathrm{rad/m}$），使空间相位 $\kappa d$ 无量纲并与频点索引 $k$ 区分；§6.6 IPNLMS 混合系数 $\kappa\in[-1,1]$、条件数 $\kappa_2(\mathbf{A})$ 与集中度 $\kappa_{\mathrm{vMF}}$ 为局部独立记号 |
| $\theta$, $\theta_0$ | 从正横方向（$+y$）顺时针起算的声源方位角与波束指向角（标量，弧度或度）；端射方向为 $\pm90^\circ$；易混提示：球谐与 AmbiX 方位角从 $+x$ 逆时针起算 |
| $\vec{u}(\theta)$ | 从阵列参考点指向声源的单位向量，代码 shape `(3,)` 或 `(2,)`；声波传播方向为 $-\vec{u}$，符号反写会导致 DOA 镜像翻转 |
| $\phi_{\mathrm{el}}$, $\vec{u}(\theta,\phi_{\mathrm{el}})$（三维方向） | 俯仰角从水平面朝 $+z$ 为正，范围 $[-90^\circ,90^\circ]$；方位角仍从 $+y$ 朝 $+x$ 为正。天顶与天底处方位角无唯一定义，球面积分微元因子按弧度写为 $\cos\phi_{\mathrm{el}}$（E09-20） |
| $\vec{r}_m$, $\vec{p}$ | 第 $m$ 个麦克风的三维位置向量（全阵坐标 shape `(M, 3)`）与近场声源位置向量（shape `(3,)`） |
| $\tau_{ij}$，TDOA | $\tau_{ij}=t_i-t_j$，到达时间差（TDOA）；远场平面波下相对麦 1 的时差为 $\tau_{m1}=-(\vec{r}_m-\vec{r}_1)^\top\vec{u}/c$，代码 shape `(M,)` 或成对矩阵 `(M, M)` |
| $V$, $A$, $S$, $\bar{\alpha}$ | 房间体积（$\mathrm{m}^3$）、等效吸声面积（$\mathrm{m}^2$）、内表面总面积（$\mathrm{m}^2$）与平均吸声系数（§2.4）；注意区分表面积 $S$ 与分布式目标维数 $S$ |
| $Q_{\mathrm{dir}}$（第 2 章声源指向性） | 声源辐射指向因子（全向源 $Q_{\mathrm{dir}}=1$），用于临界距离 $d_c\approx 0.057\sqrt{Q_{\mathrm{dir}}V/T_{60}}$（§2.4）；带下标 $\mathrm{dir}$ 以区别于分布式广播维数 $Q$ 与卡尔曼过程噪声协方差 $\mathbf Q$ |
| $T_{60}$，DRR，$d_c$，$C_{50}$ | 混响时间（s）、直达混响比（DRR，dB）、临界距离（m）与语音清晰度指数 $C_{50}$：前 $50\ \mathrm{ms}$ 直达与早期反射能量相对 $50\ \mathrm{ms}$ 后晚期混响能量的分贝比 |
| $\mathrm{SO}(3)$, $\mathbf{R}_{\mathrm{WA}}$（三维姿态） | 三维特殊正交旋转群 $\mathrm{SO}(3)=\{\mathbf{R}\in\mathbb{R}^{3\times 3}:\mathbf{R}^\top\mathbf{R}=\mathbf{I},\ \det\mathbf{R}=+1\}$（[§18.1](18_appendix-advanced-math.md#sec-18-1)）；$\mathbf{R}_{\mathrm{WA}}$（shape `(3, 3)`）将局部阵列方向转至世界系，逆等于转置 $\mathbf{R}_{\mathrm{WA}}^\top$，与空间协方差区分 |
| $\mathbf{q}$, $\circ_{\mathrm{H}}$, $[\vec{v}]_\times$（四元数与乘积） | 描述三维无死锁姿态的单位四元数 $\mathbf{q}=[q_w,\vec{q}_v^\top]^\top$（shape `(4,)`），满足 $\|\mathbf{q}\|_2=1$ 且双覆盖 $\mathbf{q}\sim-\mathbf{q}$；$\circ_{\mathrm{H}}$ 为全书统一的 Hamilton 乘积（区别于 Kronecker 积 $\otimes$），$[\vec{v}]_\times$ 为反对称叉积矩阵（shape `(3, 3)`，[§18.1](18_appendix-advanced-math.md#sec-18-1)、[§16.3.2](#sec-16-3-2)） |

**（二）时频变换、线性代数与阵列统计模型**

| 符号 | 含义、常见代码 shape 与易混提示 |
|---|---|
| $f_s$, $N$, $N_w$, $H$ | 采样率（Hz）、DFT/FFT 点数 $N$、STFT 分析窗长 $N_w$（$N\geq N_w$；不补零时默认 $N=N_w$，见 §2.5 式(2-5)）与帧移 $H$（相邻两帧起点采样间隔） |
| $t$, $n$, $k$, $\ell$, $L$, $L_{\mathrm{snap}}$ | 连续时间、离散采样索引、频点索引、帧索引与快拍数；第 2 章式(2-6)、式(2-7)用 $L$，CRLB 用 $L_{\mathrm{snap}}$ 以区分滤波器抽头长 $L$，第 8 章局部亦用 $T$ 记帧数 |
| $z^{-1}$, $H(z)$（Z 域算子） | 离散时间单位采样延迟算子 $z^{-1}$ 与线性时不变系统传递函数 $H(z)=\sum_n h[n]z^{-n}$；令 $z=e^{\mathrm{j}\Omega_{\mathrm{d}}}$ 退化为离散时间傅里叶频响（[§18.2](18_appendix-advanced-math.md#sec-18-2)、[§7.6](07_wpe-dereverberation.md#sec-7-6)） |
| $v_m[n]$, $\vec{v}(f_k,\ell)$ | 第 $m$ 个麦克风的时域加性传感器噪声（shape `(M, T_s)`）与频域多通道噪声列向量（shape `(C, F, T)`，规范 N2）；总干扰加噪声向量在频域记为 $\vec{n}$ |
| $\mathbf{R}_{xx}$, $\hat{\mathbf{R}}_{xx}$，$\mathbf{R}_{vv}$, $\mathbf{R}_{nn}$, $\mathbf{R}_{ss}$, $\hat{\mathbf{R}}_{cc}$ | 总体与样本观测空间协方差矩阵（简记 $\mathbf{R},\hat{\mathbf{R}}$，代码 shape `(F, C, C)`，§2.5）；规范 N2 区分底噪 $\mathbf{R}_{vv}$、总干扰加噪声 $\mathbf{R}_{nn}$ 与目标 $\mathbf{R}_{ss}$；第 5 章源/噪通用类别记 $\hat{\mathbf{R}}_{cc}$，$c\in\{s,n\}$；注意与卡尔曼观测噪声协方差 $\mathbf R$ 区分 |
| $\mathbf{\Gamma}$, $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}$ | 三维球面各向同性弥散噪声场空间相干矩阵（shape `(F, C, C)`，二维水平面模型见 §5.1）及双耳噪声幅度平方相干度 $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}$（规范 N7，§5.1、§14.7） |
| $\sigma^2$ | 噪声方差，零均值时等于平均功率；通道互不相关且同功率时空间噪声协方差为 $\sigma^2\mathbf{I}$ |
| $\mathbf{P}_{\mathcal{R}(\mathbf{A})}$, $\mathbf{P}_{\mathcal{R}(\mathbf{A})}^\perp$（子空间投影） | 列满秩矩阵 $\mathbf{A}$ 列空间的正交投影矩阵 $\mathbf{A}(\mathbf{A}^H\mathbf{A})^{-1}\mathbf{A}^H$ 及其正交补 $\mathbf{I}-\mathbf{P}_{\mathcal{R}(\mathbf{A})}$（shape `(M, M)`），均幂等且厄米对称（[§0.3.1](00_math-foundations.md#sec-0-3-1)） |
| $\mathbf{U}, \boldsymbol{\Sigma}, \mathbf{V}, \sigma_i$（奇异值分解） | 矩阵 $\mathbf{A}=\mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^H$ 的左、右奇异向量酉矩阵与降序非负奇异值 $\sigma_1\ge\sigma_2\ge\cdots\ge 0$（[§0.3.3](00_math-foundations.md#sec-0-3-3)）；注意 `np.linalg.svd` 返回的是 $\mathbf V^H$ 而非 $\mathbf V$ |
| $\mathbf{A}^+$（Moore–Penrose 伪逆） | 全书统一的矩阵伪逆记号（区别于部分文献的 $^\dagger$）；满列秩时 $\mathbf{A}^+=(\mathbf{A}^H\mathbf{A})^{-1}\mathbf{A}^H$，一般由 SVD 构造 $\mathbf{V}\boldsymbol{\Sigma}^+\mathbf{U}^H$（[§0.3.3](00_math-foundations.md#sec-0-3-3)、[§16.3.3](#sec-16-3-3)、[E16-05](#e16-05)）；易混：奇异协方差下不可机械替代 MVDR 逆矩阵 |
| $\kappa_2(\mathbf{A})$（二范数条件数） | 满秩矩阵的最大与最小奇异值之比 $\sigma_{\max}(\mathbf{A})/\sigma_{\min}(\mathbf{A})\ge 1$，衡量线性求逆敏感度；秩亏方阵普通条件数为无穷，仅取非零奇异值之比衡量有效子空间条件数（[§0.3.3](00_math-foundations.md#sec-0-3-3)、[§16.3.3](#sec-16-3-3)） |
| $\partial/\partial\vec{w}^*$, $\partial/\partial z^*$（Wirtinger 算子） | 面向实值代价函数的复共轭偏导算子：形式上固定 $\vec{w}$ 仅对 $\vec{w}^*$ 求导，令 $\partial J/\partial\vec{w}^*=\vec{0}$ 等价于实部与虚部梯度同时为零（[§0.4.1](00_math-foundations.md#sec-0-4-1)、§16.3.2） |
| $\mathcal{CN}(\vec{\mu},\mathbf{R})$（正则复高斯） | 均值 $\vec{\mu}$、协方差 $\mathbf{R}$ 且伪协方差 $\mathbb{E}[(\vec{z}-\vec{\mu})(\vec{z}-\vec{\mu})^\top]=\mathbf{0}$ 的复高斯分布；实信号 DFT 的直流与偶数长奈奎斯特频点属实数例外（[§0.5.1](00_math-foundations.md#sec-0-5-1)、[§16.3.2](#sec-16-3-2)） |
| $\otimes$, $\odot$, $\diamond$, $\operatorname{vec}(\cdot)$ | 规范 N3 唯一分工：$\otimes$ 为 Kronecker 积；$\odot$ 唯一表示同维或广播 Hadamard 逐元素积（§5、§6、§8、[§14.5～§14.6](14_spatial-wearable-arrays.md#sec-14-5)、[§15.2](15_target-extraction-diarization.md#sec-15-2)）；$\diamond$ 唯一表示按列 Khatri–Rao 积，满足 $(\mathbf B\diamond\mathbf A)\vec q$（[§18.3.3](18_appendix-advanced-math.md#sec-18-3-3)、§3.3、[§12.7](12_acoustic-imaging.md#sec-12-7)）；$\operatorname{vec}(\cdot)$ 按列优先拉直（NumPy 须显式 `order='F'`） |

**（三）声源定位（DOA）、波束形成与声学成像**

| 符号 | 含义、常见代码 shape 与易混提示 |
|---|---|
| $\Phi(f)$ | 在 §4.2 中表示广义互相关（GCC）频域加权函数（shape `(F,)`）；在 §5.7 中表示信号或噪声功率谱密度，按所在章节区分 |
| $\tilde{G}_{\mathrm{PHAT}}$（第 4 章 PHAT 归一化互谱） | 经幅度归一化（含分母小量保护）的单位模长互功率谱 $\tilde G_{\mathrm{PHAT}}=G_{12}/(|G_{12}|+\delta)$（shape `(F,)`，§4.2）；区别于未归一化互谱 $G_{12}$ 与跨节点样本互谱 $\hat G_{12}$ |
| $U_{\mathrm{zp}}$（第 4 章频域补零倍率） | GCC-PHAT 逆变换做子采样时延插值时的频域补零过采样倍数（正整数标量，§4.2；偶数 $N$ 且 $U_{\mathrm{zp}}>1$ 时旧奈奎斯特频点须折半）；带下标 $\mathrm{zp}$ 以区别于分布式节点总数 $U$ |
| $\mathbf{W}_{\mathrm{Chan}}$（第 4 章 Chan 定位权阵） | Chan 闭式双曲线近场定位的两步加权最小二乘误差协方差权阵（shape `(M-1, M-1)`，§4.4）；带下标 $\mathrm{Chan}$ 以区别于解混矩阵 $\mathbf W_f$ 与白化矩阵 $\mathbf W$ |
| $\mathbf{E}_n$, $\mathbf{E}_s$, $\boldsymbol{\Psi}$（第 4 章子空间） | 噪声子空间基（shape `(M, M-K)`）、信号子空间基（shape `(M, K)`）与 ESPRIT 连接平移不变双子阵的旋转不变算子 $\boldsymbol{\Psi}$（shape `(K, K)`，§4.6） |
| $\psi$ | 相邻两麦经指向相位补偿后的残余空间相位差（§2.6、§5.2）；E09-20 局部用 $\psi$ 记绕 $+z$ 轴偏航角，[专题Ⅲ §14.4](14_spatial-wearable-arrays.md#sec-14-4) 式(14-12) 另用 $\psi\in[0,1]$ 表示声场扩散度 |
| $\vec{a}(\theta)$, $\vec{w}$ | 阵列导向矢量与窄带复数波束权重向量（单频 shape `(M,)`，多频 `(F, C)`）；输出定义为 $y=\vec w^H\vec x$，代码须对 $\vec w$ 取共轭 |
| WNG，DI，HPBW，SLL | 白噪声增益（WNG，dB）、指向性指数（DI，dB）、半功率波束宽度（HPBW，deg）与旁瓣电平（SLL，dB）；汇报 DI 时须标明 3D 球面还是 2D 水平面弥散场口径 |
| $\mathbf{C}$, $\vec{f}$ | LCMV 波束线性约束矩阵（shape `(M, K_c)`）与期望响应向量（shape `(K_c,)`），满足 $\mathbf{C}^H\vec{w}=\vec{f}$（§5.5）；易混：若指定响应 $g_k=\vec w^H\vec c_k$，填入 $\vec f$ 时须取共轭 $f_k=g_k^*$ |
| $\vec{e}_r$ | 参考麦克风选择向量（shape `(M,)`）：第 $r$ 分量为 $1$、其余为 $0$，用于 MWF 与 SDW-MWF 指定参考通道（[§5.5.1](05_beamforming.md#sec-5-5-1)） |
| $\mathbf{B}$ | 广义旁瓣相消器（GSC）的阻塞矩阵（shape `(M, M-1)`），满足正交阻塞条件 $\mathbf{B}^H\vec{a}(\theta_0)=\vec{0}$（§5.6）；与第 8 章 NMF 谱基模板 $\mathbf T_n$ 区分 |
| $\hat{\lambda}_d$ | 残余噪声功率谱密度估计（规范 N4，单通道 shape `(F, T)`，见第 5 章后置滤波与图 51） |
| $\mu_{\mathrm{SDW}}$ | 语音失真加权多通道维纳滤波（SDW-MWF）的失真—降噪折中系数（[§5.5.1](05_beamforming.md#sec-5-5-1)）；与 NLMS 步长 $\mu_{\mathrm{NLMS}}$ 无关 |
| $\varepsilon$, $\varepsilon_{\mathrm{MINT}}$（绝对加载与 MINT 正则） | 规范 N6 规定的绝对对角加载 $\mathbf{R}+\varepsilon\mathbf{I}$（与 $\mathbf{R}$ 同量纲，覆盖第 5/14 章协方差求逆与 BSM 岭正则）；第 7 章 MINT 受限正则逆记 $\varepsilon_{\mathrm{MINT}}=\sigma^2/P_s$（[§5.4](05_beamforming.md#sec-5-4)、[§7.6](07_wpe-dereverberation.md#sec-7-6)、[E16-09](#e16-09)） |
| $\alpha_{\mathrm{dl}}$（相对对角加载） | 规范 N6 规定的无量纲迹相对对角加载 $\mathbf{R}+\alpha_{\mathrm{dl}}\bar{\sigma}^2\mathbf{I}$，其中 $\bar{\sigma}^2=\operatorname{tr}(\mathbf{R})/M$（[E16-09](#e16-09) 局部亦记 $\eta$）；整体缩放时保持条件数与权重不变，静音帧须配正底限（[§5.4](05_beamforming.md#sec-5-4)、[§16.3.3](#sec-16-3-3)） |
| $\delta$（权重二范数平方上界） | 目标响应为 1 时，约束 $\|\vec{w}\|_2^2\le\delta=1/G_{\min}$ 保证线性白噪声增益不低于 $G_{\min}$；在岭正则式(16-3)与本附录算例中局部记惩罚参数（[§5.4](05_beamforming.md#sec-5-4)、[§16.3.3](#sec-16-3-3)） |
| $\epsilon$（导向误差球半径） | 最坏情况稳健波束（SOCP）中真实与名义导向偏差的欧氏球半径 $\|\vec{e}\|_2\le\epsilon$，与绝对加载 $\varepsilon$ 明确区分（[§5.4.1](05_beamforming.md#sec-5-4-1)） |
| RTF | 波束建模中指相对传递函数（Relative Transfer Function，shape `(F, C)`）；系统评测中指实时因子（Real-Time Factor），即处理耗时除以新推进音频帧移时长 $H/f_s$（不重复计入重叠样本，第 10 章单帧比值另记 `frame_service_rtf`） |
| $\mathbf{A}$, $\mathbf{P}$, $\vec{q}$, $\vec{b}$（专题Ⅰ声学成像） | 传播字典（shape `(M, N_grid)`）、点扩散函数（PSF）矩阵（shape `(N_grid, N_grid)`）、候选源均方强度向量与脏图向量（shape `(N_grid,)`）；$P_{ij}=\lvert\vec{w}_i^H\vec{a}_j\rvert^2$，注意与卡尔曼协方差 $\mathbf{P}$ 区分（§12.4） |
| CSM、$\mathbf{R}$、$p_{\mathrm{ref}}$、$\nu$（专题Ⅰ声学成像） | 互谱矩阵（CSM，shape `(F, M, M)`）与空气参考声压 $p_{\mathrm{ref}}=20\ \mu\mathrm{Pa}$；未经传声器灵敏度校准的数字幅值不可标为 $\mathrm{Pa}^2$ 或 dB SPL（§12.3）；$\nu\ge 1$ 为函数波束形成阶数（Acoular 参数记为 `gamma`，[§12.11](12_acoustic-imaging.md#sec-12-11)） |

**（四）回声消除（AEC）、去混响（WPE）与实时系统**

| 符号 | 含义、常见代码 shape 与易混提示 |
|---|---|
| $x[n], d[n], y[n], \hat{y}[n], e[n]$，$h[n], \hat{\vec{w}}, \lambda$，$E_y, E_e$，ERLE，SER | AEC 远端播放参考、麦克风拾音、**真实回声**、**线性估计回声**与残差（时域 shape `(T_s,)`），真实路径与滤波器抽头（shape `(L_h,)`）、RLS 遗忘因子（$0<\lambda\leq 1$），及同窗纯回声能量 $E_y$、残余回声能量 $E_e$、ERLE 与 SER（§6.1、§6.6、§6.9） |
| $\mu_{\mathrm{NLMS}}$, $\varepsilon_{\mathrm{NLMS}}$ | 归一化最小均方（NLMS）步长（理想无噪单步收缩条件 $0<\mu_{\mathrm{NLMS}}<2$）与分母正定保护常数（与输入能量同量纲，防静音除零，§6.1）；区别于 SDW-MWF 的 $\mu_{\mathrm{SDW}}$ |
| $G(k,f)$, $\lambda_{nf}$, $\Delta$, $K$ | WPE 线性预测系数（代码 shape `(F, M*K, M)`）、早期语音时变方差 $\lambda_{nf}=\lambda(n,f)$（shape `(F, T)`，与第 7 章 `(n,f)` 帧前频后下标对齐）、保护延迟帧数 $\Delta$ 与预测阶数 $K$；第 7 章局部用 $k$ 记滞后帧号、$f$ 记离散频点索引（§7.1） |
| $L_{\mathrm{e2e}}, L_p$（第 10 章延迟） | 有向数据依赖图的关键路径端到端延迟 $L_{\mathrm{e2e}}=\max_p L_p$，单条路径 $L_p$ 为前瞻、缓冲、计算、调度与解码五项延迟之和（§10.1 式(10-2)） |
| $L_{\Sigma\Delta}$（第 10 章 PDM 阶数） | 数字 PDM 麦克风内部 $\Sigma\Delta$ 噪声整形调制器的阶数；单级 CIC 阶数可从 $N\ge L_{\Sigma\Delta}+1$ 起试算，并以带内折叠噪声和通带滚降预算定型（[§10.2](10_engineering-practice.md#sec-10-2)） |

**（五）语音分离、目标提取、日志与声源追踪**

| 符号 | 含义、常见代码 shape 与易混提示 |
|---|---|
| $N_{\mathrm{tar}}$（第 8 章 OverIVA） | 单独提取的目标声源数；满足 $N_{\mathrm{tar}}<M$，区别于式(8-1)的全部物理声源数 $N$，其余背景通道吸收混合干扰 |
| $\mathbf{W}_f$, $\pi$（第 8 章分离） | 第 $f$ 频点盲源分离解混矩阵 $\mathbf{W}_f$（多频 shape `(F, N, M)`），满足 $\hat{\vec{s}}_{ft}=\mathbf{W}_f\vec{x}_{ft}$，以及对齐输出声道归属的源排列映射 $\pi$（§8.1、§8.3）；区别于 Chan 定位权阵 $\mathbf W_{\mathrm{Chan}}$ |
| $\mathbf{T}_n$, $\mathbf{H}_n$（第 8 章 ILRMA / NMF） | 第 $n$ 位说话人的非负谱基模板矩阵 $\mathbf{T}_n\in\mathbb{R}_+^{F\times K}$ 与时间激活矩阵 $\mathbf{H}_n\in\mathbb{R}_+^{K\times T}$，合成预测功率谱 $\mathbf\Lambda_n=\mathbf T_n\mathbf H_n$（§8.3）；部分文献将谱基记为 $\mathbf B_n$，全书统一用 $\mathbf T_n$ 以避开 GSC 阻塞矩阵 $\mathbf B$ |
| $\mathrm{SI\text{-}SDR}$, $\mathrm{CI\text{-}SDR}$ | 尺度不变信号失真比（标量正交投影，§8.5、§10.5）与卷积不变信号失真比（短因果 FIR 托普利茨子空间正交投影，容忍良性短线性滤波，§8.5） |
| $\mathrm{cpWER}, \mathrm{tcpWER}, \mathrm{ORC\text{-}WER}, \mathrm{sa\text{-}WER}$ | 多说话人会议转写的四类词错率：拼接最小排列词错率（cpWER）、时间约束最小排列词错率（tcpWER）、最优参考组合词错率（ORC-WER）与说话人归属词错率（sa-WER；§10.5、§11.2、§15.7） |
| $\mathcal{C}, \vec{e}, \vec{\gamma}, \vec{\beta}$；$\mathcal{L}_{\mathrm{dual}}$，$\tau_{\mathrm{floor}}$（专题Ⅳ） | 目标先验线索、条件嵌入向量（shape `(D_emb,)`）与 FiLM 缩放/偏置向量；兼顾发声段负 SI-SDR 与沉默段相对能量地板的双态损失（[§15.2](15_target-extraction-diarization.md#sec-15-2)） |
| $r_F=2D^2/\lambda$，$\phi(r), \phi_1$，$\vec{w}_{\mathrm{bubble}}$（专题Ⅳ） | 夫琅禾费远场边界 $r_F=2D^2/\lambda$、球面波曲率相位滞后 $\phi(r)=-\frac{2\pi}{\lambda}(\sqrt{r^2+d^2}-r)$（目标距离 $r_1$ 处记 $\phi_1=\phi(r_1)$），以及三麦正侧向距离气泡二阶空间差分权重（shape `(3,)`，[§15.3](15_target-extraction-diarization.md#sec-15-3)） |
| $\mathrm{DER}$，$E_{\mathrm{miss}}$，$E_{\mathrm{FA}}$，$E_{\mathrm{conf}}$（专题Ⅳ） | 说话人日志误差率及逐帧漏检、虚警、混淆人数误差；虚警较高时合法 $\mathrm{DER}$ 可大于 $100\%$（[§15.4](15_target-extraction-diarization.md#sec-15-4)） |
| $\gamma_{c,\ell}$，$m_{c,\ell}^{\mathrm{tar}}$，$m_{c,\ell}^{\mathrm{int}}$；$\Delta t_{\mathrm{av}}, \alpha_\ell$（专题Ⅳ） | 第 $c$ 位说话人在第 $\ell$ 帧的 TS-VAD 活动边缘后验与帧级目标独讲、目标静默权重（shape `(S, T)`，[§15.5](15_target-extraction-diarization.md#sec-15-5)），单写帧级日志时文献亦用 $k, t$，与 STFT $[k,\ell]$ 同现时改记 $c, \ell$ 或 $s, \ell$；视听管线正滞后与逐帧视觉置信度门控权重（[§15.6](15_target-extraction-diarization.md#sec-15-6)） |
| $\mathbf{P}$, $\mathbf{K}$, $\mathbf{Q}$, $\mathbf{R}$, $\mathbf{F}$, $\mathbf{H}$ | 卡尔曼滤波六大核心矩阵：状态估计误差协方差 $\mathbf{P}$、卡尔曼增益 $\mathbf{K}$、过程噪声协方差 $\mathbf{Q}$、观测噪声协方差 $\mathbf{R}$、状态转移矩阵 $\mathbf{F}$ 与观测矩阵 $\mathbf{H}$（§9.2）；按状态维 $d_x$ 与观测维 $d_z$ 对应 shape `(d_x, d_x)`、`(d_x, d_z)` 与 `(d_z, d_z)`，注意区分 $\mathbf R$ 与阵列空间协方差 $\mathbf R_{xx}$ |
| $\vec{\nu}_t$, $\mathbf{S}_t$, $N_{\mathrm{eff}}$（第 9 章追踪） | 卡尔曼滤波第 $t$ 帧的新息向量（观测减预测，shape `(d_z,)`）与新息协方差矩阵（shape `(d_z, d_z)`），以及粒子滤波有效粒子数 $N_{\mathrm{eff}}=1/\sum_i (w_t^{(i)})^2$（§9.2） |
| $\mu_j$, $c_j$, $L_j$（第 9 章 IMM） | 交互式多模型（IMM）的模式后验概率、混合后模式先验概率与条件观测似然密度；按角度计的标量似然密度 $L_j$ 量纲为 $\mathrm{deg}^{-1}$，漏检帧不产生新的 $L_j$（E09-18） |
| $\kappa_{\mathrm{vMF}}$, $\vec{\mu}_{\mathrm{vMF}}$, $A(\kappa)$（球面概率） | von Mises–Fisher（vMF）方向分布的无量纲集中度、单位均值方向向量（shape `(3,)`）与期望模长函数（E09-20 局部简记 $k,\vec{m}$）；均匀分布时均值方向无定义，注意与 IMM $\mu_j$、PHD $\kappa_t(\vec{z})$ 区分 |
| PHD / RFS | 概率假设密度（Probability Hypothesis Density，PHD）与随机有限集（Random Finite Set，RFS，§9.3） |

**（六）分布式阵列、空间声场与可穿戴阵列**

| 符号 | 含义、常见代码 shape 与易混提示 |
|---|---|
| $U, u$（专题Ⅱ分布式） | 分布式声学传感器网络的节点总数与节点索引；节点 $u$ 配备 $M_u$ 个本地麦克风，全网总麦数 $M=\sum_{u=1}^U M_u$；区别于补零倍率 $U_{\mathrm{zp}}$ |
| $S, Q$（专题Ⅱ分布式） | 潜在共同目标信号维数与每节点向邻居广播的压缩信号维数；经典 DANSE 收敛定理常要求 $Q=S$，与房间声源指向因子 $Q_{\mathrm{dir}}$ 区分 |
| $z_u, \vec{z}_u, \vec{z}_{-u}, \mathbf{F}_u, \mathbf{P}_u$（专题Ⅱ DANSE） | 节点 $u$ 的本地压缩广播信号：单路 $Q=1$ 时为标量 $z_u=\vec{f}_u^H\vec{x}_u$，一般 $Q$ 维时为 $\vec{z}_u=\mathbf{F}_u^H\vec{x}_u$（压缩矩阵 $\mathbf{F}_u$ shape `(M_u, Q)`）；$\vec{z}_{-u}$ 拼接其余 $U-1$ 个远端节点广播；$\mathbf{P}_u=\mathbf{F}_u\mathbf{G}_u^{-1}$ 为树形 TI-DANSE 归一化发送矩阵（[§13.5](13_distributed-enhancement.md#sec-13-5)、[§13.9](13_distributed-enhancement.md#sec-13-9)、[§13.11](13_distributed-enhancement.md#sec-13-11)） |
| $\mathbf{T}_u, \vec{h}_u, \vec{f}_u, \vec{g}_u$（专题Ⅱ DANSE） | $\mathbf{T}_u^H$ 将全网观测映射为节点 $u$ 可获取的本地加邻居压缩观测；$\vec{h}_u=[\vec{f}_u^\top,\vec{g}_u^\top]^\top$ 为接收组合权重（单源 shape `(M_u + (U-1)*Q,)`），$\vec{f}_u$ 作用于本地麦克风、$\vec{g}_u$ 作用于邻居广播 |
| $\varepsilon, f_d, \hat{G}_{12}$（SRO 与跨节点互谱） | 异步设备相对采样率偏移 $\varepsilon=(f_d-f_s)/f_s$（常以 ppm 计），实际采样率 $f_d=f_s(1+\varepsilon)$、累积漂移 $\Delta t(T)\approx\varepsilon T$；跨节点样本互功率谱统一记 $\hat G_{12}$（shape `(F,)`），以区别弥散相干矩阵 $\mathbf\Gamma$ 与对角加载 $\varepsilon$（§10.2、§13.15） |
| $W, X, Y, Z$，$\vec{b}_{\mathrm{WXYZ}}$，$\vec{b}_{\mathrm{ACN}}$，$\phi_0$（专题Ⅲ FOA） | 一阶全景声（FOA）在 SN3D 归一化下的零阶全向与三个一阶偶极通道，以及直观序 $[W,X,Y,Z]^\top$ 与标准 ACN 序 $[W,Y,Z,X]^\top$（shape `(4, T_s)` 或 `(4, F, T)`）；$\phi_0$ 为正四面体阵列参考相移角（[§14.2](14_spatial-wearable-arrays.md#sec-14-2)） |
| $l$, $m$（球谐阶次与度数） | 球谐函数 $Y_{l,m}$ 与球贝塞尔/汉克尔函数 $j_l,y_l,h_l^{(2)}$ 的全局统一阶次 $l\ge 0$ 与度数 $-l\le m\le l$；第 14 章将 HOA 最高阶数记为 $N$（共 $(N+1)^2$ 通道），并将 $L$ 保留给扬声器数量，单节推导或第 5 章亦记最高阶为 $L$（共 $(L+1)^2$ 模态）；统一用 $l$ 记球谐阶次，与离散采样下标 $n$ 明确区分（[§18.6.2](18_appendix-advanced-math.md#sec-18-6-2)、[§5.8](05_beamforming.md#sec-5-8)、[§14.2](14_spatial-wearable-arrays.md#sec-14-2)） |
| $J_n, j_l, y_l, h_l^{(2)}, P_l^m, Y_{l,m}$ | $n$ 阶第一类柱贝塞尔函数 $J_n$，$l$ 阶球贝塞尔函数 $j_l,y_l$、第二类球汉克尔函数 $h_l^{(2)}=j_l-\mathrm{j}y_l$、连带勒让德函数 $P_l^m$ 与球谐函数 $Y_{l,m}$（[§18.6](18_appendix-advanced-math.md#sec-18-6)、[§5.8](05_beamforming.md#sec-5-8)、[§14.2](14_spatial-wearable-arrays.md#sec-14-2)）；归一化换算 $Y_{l,m}^{\mathrm{N3D}}=\sqrt{2l+1}\,Y_{l,m}^{\mathrm{SN3D}}=\sqrt{4\pi}\,Y_{l,m}^{\mathrm{ortho}}$，故第 14 章径向权重 $b_l(\kappa R)$ 与标准正交基约定的 $4\pi\mathrm{j}^l j_l(\kappa R)$ 差因子 $4\pi$ |
| $b_l(\kappa R)$，$\lambda_{\mathrm{reg}}$（专题Ⅲ球阵模态） | 半径 $R$ 球面阵列在 SN3D 口径下的第 $l$ 阶径向模态权重（shape `(N+1, F)`，第 14 章将 HOA 最高阶数记为 $N$ 并将 $L$ 保留给扬声器数量，单节推导或第 5 章亦记最高阶为 $L$）；开球全向阵在 $\kappa R=\pi$ 处出现 $b_0^{\mathrm{open}}(\pi)=0$ 零陷，刚性球由 $h_l^{(2)\prime}(\kappa R)$ 消除正实轴零点；$\lambda_{\mathrm{reg}}$ 为 Tikhonov 径向均衡正则参数，代码记 $\beta$（[§14.2](14_spatial-wearable-arrays.md#sec-14-2)） |
| $\vec{n}_{\mathrm{src}}, \vec{u}$；$\vec{I}_a, \vec{I}_r$，$E, \psi$；$\vec{r}_E$（专题Ⅲ DirAC / HOA） | 声源入射方向单位向量 $\vec{n}_{\mathrm{src}}$、三维声学质点振速相量 $\vec{u}$（shape `(3,)`），以及有功/无功声强、声能密度与扩散度；平均能量满足 $0<\bar E<\infty$ 时，$\psi=1-\|\bar{\vec I}_a\|_2/(c\bar E)\in[0,1]$；$\vec{r}_E$ 为 Gerzon 能量矢量，用于 HOA $\max\text{-}r_E$ 解码加权（[§14.4](14_spatial-wearable-arrays.md#sec-14-4)） |
| $\mathbf{H}, \vec{p}_e, \vec{\phi}$；$\mathrm{IC}, \beta$（专题Ⅲ BSM / 双耳） | 可穿戴阵列 $Q$ 方向流形矩阵（shape `(M, Q)`）、目标耳 HRTF 向量（shape `(Q,)`）与 MagLS 辅助自由相位向量，满足 $\mathbf{H}^H\vec{w}_e$ 拟合 $\vec{p}_e^*$，岭正则用规范 N6 记号 $\varepsilon$（[§14.5](14_spatial-wearable-arrays.md#sec-14-5)～[§14.6](14_spatial-wearable-arrays.md#sec-14-6)）；双耳相干度与参考麦混合系数 $\beta\in[0,1]$（[§14.7](14_spatial-wearable-arrays.md#sec-14-7)） |
| $U_c, \gamma_{\mathrm{wind}}(f)$；$H_{\mathrm{occ}}(f)$；$\tau_{\mathrm{proc}}$（专题Ⅲ穿戴） | Corcos 湍流风噪对流速度与空间相干度（[§14.8](14_spatial-wearable-arrays.md#sec-14-8)）；耳道闭塞内麦相对外麦的自语音传递函数（[§14.9](14_spatial-wearable-arrays.md#sec-14-9)）；主动通透端到端处理延迟（[§14.10](14_spatial-wearable-arrays.md#sec-14-10)） |

表中残余相位 $\psi$ 的“残余”二字是相对于波束指向角 $\theta_0$ 而言的：当平面波从方位 $\theta$ 入射时，等间距线阵先按目标方向 $\theta_0$ 施加补偿时延，补偿后相邻两麦之间剩余的相位差为

$$\psi=\frac{2\pi d}{\lambda}(\sin\theta-\sin\theta_0).$$

式中 $d/\lambda$ 与正弦差均无量纲，因此 $\psi$ 的单位是弧度（rad）。当 $\theta=\theta_0$ 时 $\psi=0$，各通道同相叠加形成主瓣峰值；当 $\theta$ 偏离 $\theta_0$ 时，$\psi$ 的变化直接决定主瓣宽度、零陷位置与旁瓣高度（§5.2）。

在三维球面各向同性弥散噪声场模型下，第 $i,j$ 个麦克风在频率 $f$ 处的空间相干系数为

$$\begin{gathered}
[\mathbf{\Gamma}]_{ij}=\operatorname{sinc}(2fd_{ij}/c),\\
\operatorname{sinc}(x)=\frac{\sin(\pi x)}{\pi x}.
\end{gathered}$$

其中 $d_{ij}=\|\vec{r}_i-\vec{r}_j\|_2$ 为两麦间距，$f$ 为物理频率（Hz），$c$ 为声速；当 $i=j$ 或 $f=0$ 时按连续极限取 $[\mathbf{\Gamma}]_{ij}=1$。该公式依赖噪声从三维球面均匀入射；若噪声仅在二维水平面内各向同性入射，相干系数变为零阶柱贝塞尔函数 $J_0(2\pi fd_{ij}/c)$，两类模型不可混用（§5.1）。

**符号快验示例**：设 $M=6$ 元阵列满足理想等幅目标导向 $|\vec{a}|=[1,\ldots,1]^\top$，各通道传感器底噪独立同功率，求等权延迟求和波束（DSB）在无失真约束 $\vec{w}^H\vec{a}=1$ 下的白噪声增益（WNG），并检验二阶对角协方差矩阵 $\operatorname{diag}(4,1)$ 的特征值与特征向量。

等权 DSB 权重为 $\vec{w}=\vec{a}/M$，其范数平方 $\|\vec{w}\|_2^2=M\cdot(1/M)^2=1/M$，因此线性白噪声增益 $\mathrm{WNG}=1/\|\vec{w}\|_2^2=6$，折合分贝 $10\log_{10}6\approx 7.78\ \mathrm{dB}$。对于 $\operatorname{diag}(4,1)$，非对角元为零，特征方程 $(4-\lambda)(1-\lambda)=0$ 给出特征值 $4$ 和 $1$，对应标准正交特征向量 $[1,0]^\top$ 与 $[0,1]^\top$；它们张成观测空间的正交主轴，一般并不直接对应物理空间的声源方向。

<a name="sec-16-2"></a>

### 16.2 术语词典

下表按七个知识模块梳理正文中反复出现的核心术语、物理含义与使用边界，保持“一词一条”以便检索和网页悬浮释义抽取。

#### 信号与数学基础

| 术语 | 解释 |
|---|---|
| STFT（短时傅里叶变换） | 将连续长波形按固定帧移切分为重叠短帧，加窗后逐帧计算 DFT，得到时间—频率二维复数谱。窗长与帧移需在频率分辨率、语音短时平稳性与系统延迟之间折中；在满足窄带近似条件时，可把时域宽带卷积拆解为逐频点复数乘加（§2.5） |
| COLA（常数重叠相加） | 把长音频切块加窗处理再拼回去时，要求相邻窗重叠相加的总权重处处平齐为同一常数，免得还原后的声音忽大忽小。数学上要求分析窗与合成窗平移乘积之和在平稳段恒为非零常数，即 $\sum_\ell w_{\mathrm{syn}}[n-\ell H]w_{\mathrm{ana}}[n-\ell H]=C$，从而在不作逐点归一化的重叠相加中以常增益重建未改谱信号；若按该和逐点归一化，则只需处处非零（[§0.2.4](00_math-foundations.md#sec-0-2-4)、§2.5） |
| WOLA（加权重叠相加） | 在 STFT 分析端与合成端各施加窗函数（如成对平方根汉宁窗）的重叠相加框架，用来压制频域修改引发的块边界不连续与时域混叠（[§0.2.4](00_math-foundations.md#sec-0-2-4)、§2.5） |
| OLA（重叠相加法，Overlap-Add） | 分块 FFT 线性卷积方法：将长输入切分为不重叠短块，逐块补零至 $N\ge B+L_h-1$ 做频域乘积后，把相邻块重叠的 $L_h-1$ 点输出尾部累加拼接（[E16-07](#e16-07)） |
| OLSave（重叠保留法，Overlap-Save） | 分块 FFT 线性卷积方法：每块拼接上一块末尾 $L_h-1$ 点历史输入做循环卷积，丢弃每块最前面受混叠污染的 $L_h-1$ 点，直接拼接剩余 $B$ 点有效输出；本书缩写为 `OLSave`，以区别于普通最小二乘 `OLS`（§6.2、§16.3.4） |
| 快拍（snapshot） | 某一帧、某一频点上，$M$ 个麦克风的复数频谱分量按通道顺序排成的 $M$ 维列向量，相当于阵列在该时频格点拍下的一帧空间采样（§2.5） |
| 空间协方差矩阵 $\mathbf{R}_{xx}$, $\hat{\mathbf{R}}_{xx}$ | 阵列处理中常把观测总体二阶矩 $\mathbf{R}_{xx}=\mathbb{E}[\vec{x}\vec{x}^H]$ 与快拍外积平均 $\hat{\mathbf{R}}_{xx}=\frac{1}{L}\sum_\ell \vec{x}_\ell\vec{x}_\ell^H$ 统称为空间协方差矩阵，无歧义时简记为 $\mathbf{R},\hat{\mathbf{R}}$，加性噪声另记 $\mathbf{R}_{vv}$ 或 $\mathbf{R}_{nn}$。未先减样本均值时，$\hat{\mathbf{R}}_{xx}$ 严格上是未中心化样本二阶矩，仅当本批样本均值恰好为零向量才与同分母中心化协方差相等，定义见式(2-6)、式(2-7) |
| 特征分解与子空间（Eigendecomposition / Subspaces） | 将厄米矩阵分解为实特征值与正交特征向量。要把前 $K$ 个大特征值对应的特征向量解释为 $K$ 维信号子空间，需同时满足源协方差满秩、导向矩阵满列秩、源数 $K<M$、空间白噪声、源与噪声互二阶矩为零以及流形模型准确；其余对应噪声底的特征向量张成噪声子空间（图 6d、§4.6） |
| 超定方程组 | 方程条数多于未知数个数的线性方程组；独立约束数由系数矩阵的秩决定。当右端观测向量恰好落在系数矩阵列空间内时存在精确解，不相容时则通过最小二乘寻找残差范数最小的近似解。在 TDOA 定位中，多组麦克风对的时差往往共享同一个参考到达时刻，方程条数增加并不代表独立几何约束等量增加（§4.4） |
| 双曲线定位 | 在二维平面中，一对麦克风测得的非退化到达距离差对应以这两只麦克风为焦点的双曲线的一支；在三维空间中则对应双叶双曲面的一叶。联立多组独立基线求交即可定位近场声源，但在共线或端射退化几何下可能不存在唯一交点（§4.4） |
| 瑞利分辨率限（Rayleigh Resolution Limit） | 常规延迟求和波束的主瓣角宽量级受限于 $\lambda/D$（孔径越小或频率越低，主瓣越宽），限制了非自适应波束区分近距离双源的能力（§2.6） |
| 超分辨（Super-Resolution） | 子空间类方法（如 MUSIC、ESPRIT）在流形准确、信噪比与快拍数充足且声源非完全相干时，能够分辨角间距小于瑞利限 $\lambda/D$ 的多个声源（§4.6） |
| 波束图（beampattern） | 波束形成器固定权重后对空间各入射方向平面波的复响应模值（或功率增益）随角度变化的曲线，用于直观读取主瓣宽度、旁瓣高度与干扰零陷位置（图 7a） |
| 自由度（DOF） | 优化问题中可独立调节的参数维数。窄带 $M$ 麦波束权重拥有 $M$ 个复自由度；每施加一条**线性独立的复数等式约束**消耗 $1$ 个复自由度，冗余约束不额外消耗自由度，相互矛盾的约束则导致可行集为空（§5.5）。稀疏阵借助差分协同阵可在二阶统计域扩展虚拟阵元数，但虚拟滞后不能等同于真实的物理麦克风通道（§3.3） |
| FIR 滤波器（有限长冲激响应滤波器） | 当前时刻输出等于最近若干采样时刻输入的有限加权和，其脉冲响应在有限个抽头之后恒为零，天然满足 BIBO 稳定（有界输入必得有界输出，不会算到发散）且易实现线性相位，是宽带时域波束、自适应 AEC 与多相滤波的基础结构（§5.1、§6.1） |
| 抽头（tap） | 有限长冲激响应（FIR）滤波器的单个乘加系数。“128 抽头滤波器”代表共有 128 个脉冲响应系数，对应 $z^{-1}$ 多项式的最高阶数为 127 阶，查阅文献与代码接口时应留意“长度”与“阶数”相差 1 的惯例（§6.1） |
| 优先效应（precedence effect） | 当直达声与短延迟早期反射声从不同方向先后到达双耳且声学特征相近时，人类听觉系统对声源方位的感知主要由先到达的直达声主导；这并不意味着反射声的能量或音色影响被完全忽略。[第 1 章](01_problem-definition.md)双耳线索与机器阵列对照小节给出了现象定义与 Wallach 等（1949）的实验出处，§2.4 讨论了房间脉冲响应建模 |
| 拉格朗日乘子法 | 求解等式约束极值问题的经典解析方法：通过引入拉格朗日乘子将线性约束并入目标函数，构造实值拉格朗日函数并对复权重共轭求驻点，即可导出 MVDR 与 LCMV 的闭式解（[§0.4.2](00_math-foundations.md#sec-0-4-2)、§5.4、§16.3.2） |
| GCC-PHAT 频谱相位加权 | 在每个非零互谱频点将互功率谱 $G_{12}(f)$ 除以其模值 $\lvert G_{12}(f)\rvert$，使各频点幅值归一为 $1$、仅保留相位差信息，零模值频点需加正则分母或跳过。该操作均衡的是单对通道的**频域幅度谱形状**，并不能将多通道间的空间相关噪声白化；详见 §4.2 及 [Knapp 与 Carter, 1976 广义互相关论文](https://doi.org/10.1109/TASSP.1976.1162830) |
| 空间噪声白化（spatial noise whitening） | 在固定频点已知厄米正定噪声协方差 $\mathbf{R}_{nn}$ 时，左乘白化矩阵 $\mathbf{W}$ 使变换后噪声协方差满足 $\mathbf{W}\mathbf{R}_{nn}\mathbf{W}^H=\mathbf{I}$；同时须把目标导向矢量同步变换为 $\mathbf{W}\vec{a}$。它消除通道间的噪声相关性与功率差异，不要与 GCC-PHAT 的逐频标量归一化混淆（[E16-04](#e16-04)） |
| sinc 函数 | 本书统一采用归一化定义 $\operatorname{sinc}(x)=\sin(\pi x)/(\pi x)$。三维球面各向同性弥散场的两麦空间相干系数服从该形式；二维水平面各向同性场则对应零阶贝塞尔函数 $J_0(2\pi fd/c)$（§5.1）。部分数学文献将未归一化的 $\sin x/x$ 记作 $\operatorname{sinc}(x)$，代入公式前需先核对因子 $\pi$ |
| SNR（信噪比） | 目标信号功率与噪声功率的比值，常取 $10\log_{10}$ 换算为 dB；阵列处理后的输出 SNR 减去参考通道输入 SNR 即为阵列 SNR 增益。在回声消除（AEC）中常另用信回比（SER）衡量近端语音与远端回声的功率比，汇报时须写明参考取点与统计时段（§5.1、§6.1） |
| dB（分贝） | 物理量相对参考值比值的对数标度：功率或能量之比乘 $10\log_{10}$，声压或电压等幅度之比乘 $20\log_{10}$。两种算式仅在分子与分母满足相同的“功率正比于幅度平方”阻抗比例关系时才给出完全一致的分贝值（[§0.1.2](00_math-foundations.md#sec-0-1-2)、§16.3.1） |
| FFT（快速傅里叶变换） | 离散傅里叶变换（DFT）的分治快速算法，将长度为 $N$ 的时域帧映射为 $N$ 个离散频点的复数谱，计算复杂度由 $O(N^2)$ 降至 $O(N\log N)$；STFT 即对滑动加窗帧连续执行 FFT（§2.5） |
| DNN（深度神经网络） | 由多层线性变换与非线性激活函数复合而成的参数化模型，通过大规模带标注或自监督音频数据训练权重。在阵列前端中常用于预测时频掩码、声源方向后验分布或直接映射增强频谱（§4.7、§5.9） |
| 远场（Far Field） | 声源距离远大于阵列孔径的声学区，波前近似为平面波，导向矢量仅取决于入射角度、各通道幅度近似相等；常以夫琅禾费距离 $2D^2/\lambda$ 与 $r\gg D$ 联合校验（§2.2） |
| 近场（Near Field） | 声源靠近阵列、球面波前曲率与 $1/r$ 扩散幅度差均不可忽略的声学区；导向矢量依赖精确三维坐标而非单一入射角，可借曲率构造声学距离气泡（§2.2、§15.3） |

#### 房间声学

| 术语 | 解释 |
|---|---|
| RIR（房间脉冲响应） | 在声源位置、麦克风位置固定且声学传播满足线性时不变假设时，从声源发出单位冲激到麦克风接收到的完整时域响应序列（含直达声、早期反射与晚期混响）；干声源与 RIR 做线性卷积即可合成麦克风接收信号（§2.4） |
| $T_{60}$ | 混响时间，定义为稳态声源停止发声后室内声能密度衰减 $60\ \mathrm{dB}$ 所需的时间（秒），其数值随房间体积、墙面吸声材料与测量频带而变化 |
| 直达混响比（Direct-to-Reverberant Ratio，DRR） | RIR 中直达声部分能量与全部反射混响部分能量之比，dB 读数大于 $0\ \mathrm{dB}$ 表示直达声占优，小于 $0\ \mathrm{dB}$ 表示混响能量超过直达声 |
| $C_{50}$（语音清晰度指数） | 脉冲响应中前 $50\ \mathrm{ms}$（直达声加有益早期反射）能量与 $50\ \mathrm{ms}$ 之后晚期混响能量之比的分贝值，常与空间协方差主特征值一起用于远场会议多通道识别的通道质量筛选（§2.4、§17.3） |
| 临界距离 $d_c$ | 在给定声源指向性与稳态扩散混响场假设下，直达声能量与混响声能量恰好相等（即 $\mathrm{DRR}=0\ \mathrm{dB}$）的收发距离；赛宾（Sabine）近似下常写为 $d_c\approx0.057\sqrt{Q_{\mathrm{dir}}V/T_{60}}$，其中 $Q_{\mathrm{dir}}$ 为声源指向因子，仅当全向声源 $Q_{\mathrm{dir}}=1$ 时才退化为 $0.057\sqrt{V/T_{60}}$（§2.4） |
| 镜像法（Image-Source Method） | 将刚性或部分吸声墙面的镜面反射等效为墙体背面虚拟镜像声源辐射叠加的几何声学仿真方法（Allen & Berkley，1979），也是 `pyroomacoustics` 规则房间仿真的基础内核 |
| 弥散噪声场（diffuse noise field） | 声能从空间各方向均匀随机入射、不存在单一主传播方向的理想统计声场模型。房间晚期混响尾音常近似为球面弥散场，但麦克风防风罩表面的局部湍流风噪空间相关性极短，不服从声学弥散场相干规律 |

#### 自适应滤波、增强与分离

| 术语 | 解释 |
|---|---|
| LMS（最小均方算法） | Least Mean Squares，用瞬时误差梯度更新滤波权重的最简自适应算法，单步复杂度 $O(L)$，但在语音等有色激励下收敛较慢且稳定步长受输入功率制约（[§5.6](05_beamforming.md#sec-5-6)、[§6.1](06_aec.md#sec-6-1)） |
| NLMS（归一化最小均方算法） | Normalized LMS，用当前输入帧能量 $\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{NLMS}}$ 对步长做动态归一化，使步长选择摆脱输入电平剧烈波动的影响，是实时 AEC 与 GSC 旁瓣相消的基础内核（[§5.6](05_beamforming.md#sec-5-6)、[§6.1](06_aec.md#sec-6-1)） |
| RLS（递归最小二乘算法） | Recursive Least Squares，利用遗忘因子 $\lambda$ 与输入相关矩阵的递推求逆对有色激励做去相关更新，通常收敛快于 NLMS，但单步复杂度与数值稳定性维护开销更高（[§6.6](06_aec.md#sec-6-6)） |
| FDKF（频域卡尔曼滤波） | Frequency-Domain Kalman Filter，在分区频域自适应滤波框架内以状态空间模型动态调节各频点步长，天然融合双讲鲁棒性与路径变化后的快速重收敛（[§6.6](06_aec.md#sec-6-6)） |
| APA（仿射投影算法） | Affine Projection Algorithm，利用最近 $K$ 个时域样本观测（投影阶数 $K$，与 PBFDAF 分块数 $P$ 区分）构成仿射子空间投影，在有色语音激励下比单步 NLMS 显著加快去相关收敛（[§6.6](06_aec.md#sec-6-6)） |
| WPD（加权功率最小化无失真响应） | 将多通道 WPE 晚期混响预测与空间无失真波束放入同一联合二次目标的统一卷积波束器；在固定目标导向与共同方差权重下，可等价拆解为 MIMO-WPE 级联加权 MPDR（[§7.6](07_wpe-dereverberation.md#sec-7-6)、[E07-07](07_wpe-dereverberation.md#e07-07)） |
| MINT（多通道逆滤波定理） | 单支麦克风常因房间回声的零点落在单位圆外而无法稳定反推出干声，但多支麦克风的房间路径只要没有所有通道共同踩中的“盲点”，就能用多路有限长滤波器把声波拼回无拖尾的干脉冲。严格说，将各路有限长房间响应写成延迟变量 $q=z^{-1}$ 的多项式：当各路整体互素（包括 $q=0$ 在内均无共同根）时，存在能精确还原单位脉冲目标的多通道因果 FIR 逆滤波器；可改用延迟目标保留公共纯延迟。出现近似公共零点或路径微动时，逆滤波可能放大底噪，可引入正则系数 $\varepsilon_{\mathrm{MINT}}$ 折中（[§7.6](07_wpe-dereverberation.md#sec-7-6)、[E07-16](07_wpe-dereverberation.md#e07-16)） |
| 音乐噪声（musical noise） | 传统谱减或过激实数掩码在噪声功率估计波动时留下的随机孤立窄带谱峰，逆变换回时域后听感类似零星闪烁的水滴或金属泛音（§5.7） |
| BSS（盲源分离） | Blind Source Separation，在未知混合信道与源信号先验条件下，从多通道混合观测中恢复各独立声源的方法族，涵盖 ICA、IVA、AuxIVA、ILRMA 与 MNMF 等经典与神经算法（[§8.1](08_speech-separation.md#sec-8-1)～[§8.3](08_speech-separation.md#sec-8-3)） |
| ICA（独立成分分析） | Independent Component Analysis，利用源信号的非高斯统计独立性逐频点估计解混矩阵 $\mathbf{W}_f$；频域逐频独立求解会留下跨频排列歧义，须另配排列对齐步骤（§8.3） |
| IVA（独立向量分析） | Independent Vector Analysis，将同一声源在全部频点的复分量捆绑为球面联合分布向量统一优化，从源概率模型层面协同抑制频点间的排列错位（§8.3） |
| NMF（非负矩阵分解） | 将非负幅度谱或功率谱矩阵近似分解为低秩谱字典基矩阵 $\mathbf T_n$ 与时间激活矩阵 $\mathbf H_n$ 的乘积；单通道 NMF 本身不包含空间相位信息，不直接给出多通道解混滤波器（[§8.3](08_speech-separation.md#sec-8-3)） |
| AuxIVA | 基于辅助函数（Majorization-Minimization）无步长迭代求解的独立向量分析算法；输出各分离通道的复数谱后，仍需利用投影回推（projection back）恢复参考麦物理尺度（[§8.3](08_speech-separation.md#sec-8-3)） |
| ILRMA | 独立低秩矩阵分析；将正定线性解混模型（AuxIVA）与各声源的 NMF 低秩功率谱模型统一在同一负对数似然代价下交替更新（[§8.3](08_speech-separation.md#sec-8-3)） |
| MNMF | 多通道非负矩阵分解；为每个声源同时拟合 NMF 时频功率谱与满秩空间协方差矩阵，再通过多通道维纳滤波重构各源声像。需要注意，模型能写出欠定混合表达式并不代表所有源在有限数据下都具备参数可辨识性（[§8.3](08_speech-separation.md#sec-8-3)） |
| FastMNMF | 经典 MNMF 在每个频点都要对多路大空间矩阵反复求逆、算力沉重，FastMNMF 假设各声源的空间矩阵能在同一套坐标系下同时化为对角阵，从而把矩阵求逆化简为轻快的标量除法来大幅提速。严格定义中，它约束每个频点各声源空间协方差由同一个非奇异变换矩阵联合对角化；优化该对角化矩阵时不可漏掉似然函数中的对数行列式雅可比（Jacobian）项（[§8.3](08_speech-separation.md#sec-8-3)及 E08-18～E08-19） |
| cACGMM | 先去掉每帧录音的音量大小、只留各麦克风之间的方向比例，再按这些方向向量把每个时频格点分派给最像的那位说话人，从而输出软掩码。其统计全称为复角中心高斯混合模型，对单位范数归一化后的多通道复方向向量建立混合分布，利用 EM 算法输出各声源的时频归属后验概率；方向归一化步骤本身会隐去原始声压绝对功率尺度（[§8.4.2](08_speech-separation.md#sec-8-4-2)） |
| CSS（连续语音分离） | 将长流式音频切分为带重叠的滑动时间窗，逐窗独立分离后对齐相邻窗的输出通道排列 $\pi$ 并拼接输出；工程实现需同时协调重叠区的说话人身份对齐、幅度尺度与相位连续性（[§8.6](08_speech-separation.md#sec-8-6)） |
| TSE（目标说话人提取） | Target Speaker Extraction，以注册声纹、空间方向/近场距离或视觉口型为先验条件，在多人混叠语音中仅提取指定目标说话人语音的前端任务（[§8.6](08_speech-separation.md#sec-8-6)、[专题Ⅳ §15.1](15_target-extraction-diarization.md#sec-15-1)） |
| FiLM（特征级线性调制） | Feature-wise Linear Modulation，将条件嵌入向量映射为逐通道仿射缩放 $\vec{\gamma}$ 与偏置 $\vec{\beta}$，通过 $\vec{\gamma}\odot\mathbf H+\vec{\beta}$ 把目标先验注入分离或提取主干网络（[专题Ⅳ §15.2](15_target-extraction-diarization.md#sec-15-2)） |
| TAC（变换—平均—拼接） | Transform-Average-Concatenate，面向阵列无关/可变通道数前端的基础跨通道交互模块：各通道经共享变换后做置换不变的跨通道算术平均，再拼回各自特征形成置换等变输出；变长批补零时须配套有效通道掩码（[§17.3](17_appendix-guide.md#sec-17-3)及 [E17-09](17_appendix-guide.md#e17-09)） |
| PIT（排列不变训练） | 监督分离网络的训练准则：在计算单句损失时遍历输出通道的全部排列 $\pi$，选取与真值参考源误差最小的一组排列回传梯度；单窗 PIT 本身不自动维持跨窗长录音的说话人通道固定（§8.1） |
| CI-SDR（卷积不变信号失真比） | 普通 SI-SDR 只要语音整体延迟一两个点或经过轻微音色均衡就会判成大失真，CI-SDR 允许对参考干声做极短的线性滤波对齐再打分，只惩罚真正听得到的残留串音与失真。数学上它将 SI-SDR 的单标量投影扩展为短因果 FIR 托普利茨子空间正交投影，容忍良性分数延迟与短线性均衡，广泛用于多通道与混响语音分离评测（[§8.5](08_speech-separation.md#sec-8-5)） |
| DANSE | 分布式自适应节点特定信号估计；网络中各节点仅向邻居广播线性压缩后的低维本地信号并迭代更新接收组合权重 $\vec{h}_u$。算法的参数迭代异步与硬件晶振的采样时钟异步属于两类不同机制，需分别处理（[专题Ⅱ](13_distributed-enhancement.md)） |
| GEVD | 就像先戴上一副把背景噪声拉平的眼镜，再去寻找最亮的目标方向，在噪声协方差的标尺下把混合信号拆成互不干扰的主成分。其全称为广义特征值分解，在噪声协方差度量下联合对角化混合协方差与噪声协方差；GEVD-MWF 利用主广义特征向量做低秩目标协方差重构以提升维纳滤波稳健性，其优化准则不同于直接最大化输出信噪比的 GEV 波束（[专题Ⅱ §13.12](13_distributed-enhancement.md#sec-13-12)） |
| 说话人日志（Speaker Diarization） | 工程文献亦称说话人分割聚类，回答长录音中“谁在什么时段说话”的任务；硬单标签聚类在重叠对话中存在理论误差下界（[专题Ⅳ §15.4](15_target-extraction-diarization.md#sec-15-4)） |
| DER（说话人日志误差率） | Diarization Error Rate，累加漏检、虚警与混淆时长，再除以参考说话人总时长（须大于零）；虚警较高时合法 DER 可大于 $100\%$（[专题Ⅳ §15.4](15_target-extraction-diarization.md#sec-15-4)） |
| EEND（端到端神经日志） | End-to-End Neural Diarization（含动态吸引子 EEND-EDA），将说话人日志建模为多标签逐帧二分类，直接突破单标签聚类在重叠说话段的误差下界（[专题Ⅳ §15.4](15_target-extraction-diarization.md#sec-15-4)） |
| TS-VAD（目标说话人语音活动检测） | Target-Speaker Voice Activity Detection，以声纹嵌入与空谱特征并行输出多说话人逐帧重叠活动后验，常作为会议 GSS 波束形成的上游活动边界来源（[专题Ⅳ §15.5](15_target-extraction-diarization.md#sec-15-5)） |
| SOT（序列化输出训练） | Serialized Output Training，在单路端到端识别解码序列中以特殊切换符串行输出多位重叠说话人的转写文本，跳过显式多路音频分离（[专题Ⅳ §15.7](15_target-extraction-diarization.md#sec-15-7)） |
| DiCoW（日志条件化 Whisper） | Diarization-Conditioned Whisper，将逐帧说话人日志活动掩码注入 Whisper 编码特征，实现面向指定目标说话人的端到端多通道条件转写（[专题Ⅳ §15.7](15_target-extraction-diarization.md#sec-15-7)） |

#### 波束形成与阵列度量

| 术语 | 解释 |
|---|---|
| 导向矢量 $\vec{a}(\theta)$ | 在给定频率与声源方向（或近场坐标）下，各麦克风通道相对参考点的复数传递响应列向量；理想远场全向同增益阵列中仅含传播相位差，近场球面波或带障板实测流形则同时包含通道间幅度差与相位差（§2.3） |
| ULA（均匀线阵） | Uniform Linear Array，将麦克风等间距排在一条直线上，几何推导直观，但存在绕阵列轴旋转对称的锥面模糊与端射角分辨率退化（[§3.1](03_array-geometry.md#sec-3-1)） |
| UCA（均匀圆阵） | Uniform Circular Array，将麦克风等角距排在圆周上，提供 $360^\circ$ 近似均衡的水平方位覆盖，常用于智能音箱与会议全向麦（[§3.2](03_array-geometry.md#sec-3-2)） |
| 转向（steering） | 按候选方向的导向矢量补偿各麦克风通道的传播时延或相位差，使波束主瓣对准指定空间方向 |
| 主瓣与旁瓣（Mainlobe / Sidelobe） | 波束方向图中包含目标指向的中心高增益波瓣为主瓣，主瓣以外的次级局部峰值为旁瓣；窗口加权常以展宽主瓣换取更低旁瓣电平（图 7a、§5.2） |
| 空间零陷（Spatial Null） | 波束方向图上响应幅度趋近于零的空间抑制凹槽；自适应波束（如 MVDR、LCMV）主动将零陷对准点干扰方向以压低输出干扰功率（图 7a、§5.4） |
| 栅瓣（grating lobe） | 阵元间距过大违背空间奈奎斯特采样条件时产生的空间混叠旁瓣；均匀线阵在高频或大转向角下会出现与主瓣等高的栅瓣，造成真实方向与混叠方向无法由空间滤波区分（§2.6、图 7b） |
| 白噪声增益（White Noise Gain，WNG） | 波束形成器输出端信噪比相对单通道输入端信噪比在空间独立同功率白噪声假设下的比值；满足无失真约束 $\vec{w}^H\vec{a}=1$ 且等幅理想导向时，等权 DSB 取得最大白噪声增益 $10\log_{10}M\ \mathrm{dB}$（§2.6） |
| 指向性指数（Directivity Index，DI） | 波束形成器在目标方向的功率响应与各向同性弥散噪声场平均功率响应之比的分贝值，需注明采用三维球面还是二维水平面弥散场口径（§2.6） |
| HPBW（半功率波束宽度） | Half-Power Beamwidth，主瓣峰值两侧下降 $3\ \mathrm{dB}$（功率减半）交点之间的角度跨度；若扫描角域内主瓣一侧未跌破 $-3\ \mathrm{dB}$，应如实标注未闭合（§2.6、§5.2） |
| SLL（旁瓣电平） | Side-Lobe Level，最高旁瓣峰值相对主瓣峰值的分贝差；若扫描角域内不存在局部次峰，应如实标注无旁瓣（§2.6、§5.2） |
| CRLB / CRB（克拉美－罗下界） | 给参数估计器画出的“物理精度天花板”，告诉你给定麦克风数量、快拍时长和信噪比后，任何不带偏置的算法能把角度测多准，再怎么调参也越不过这条线。严格定义是在指定观测概率分布与正则可微条件下，任何无偏参数估计器的协方差矩阵所能达到的理论下界；一旦改变噪声统计假设、未知干扰参数化方式或允许有偏估计，下界本身也会随之改变（[§2.6.6](02_basics-signal-model.md#sec-2-6-6)、[§4.8.2](04_doa-estimation.md#sec-4-8-2)） |
| DSB（延迟求和波束形成器） | 最基础的数据无关空间滤波器：先补偿各麦克风相对目标方向的传播时延或相位差，再等权或加窗求和。它在空间白噪声下取得最大白噪声增益，对流形失配最稳健，但主瓣较宽、无法主动对点干扰打深零陷（[§5.2](05_beamforming.md#sec-5-2)） |
| MVDR（最小方差无失真响应） | 在目标方向线性无失真约束 $\vec{w}^H\vec{a}=1$ 下最小化输出噪声（或干扰加噪声）方差的自适应波束形成器；混响环境中常将自由场导向矢量替换为目标早期相对传递函数（§5.4） |
| MPDR（最小功率无失真响应） | 在无失真约束 $\vec{w}^H\vec{a}=1$ 下直接最小化总观测功率 $\vec{w}^H\mathbf{R}_{xx}\vec{w}$ 的自适应波束形成器。当目标为秩一、目标与干扰加噪声不相关、$\mathbf R_{nn}\succ\mathbf 0$ 且导向精确时，与 MVDR 等价。真实与名义导向不共线时，目标成分可能引发自相消，对角加载可缓解这一问题（[§5.4](05_beamforming.md#sec-5-4)、[E05-08](05_beamforming.md#e05-08)） |
| LCMV（线性约束最小方差波束形成器） | Linearly Constrained Minimum Variance，在多组线性等式约束 $\mathbf C^H\vec w=\vec f$（如目标保真并同时向已知干扰方向强置零陷）下最小化输出噪声方差的自适应波束；注意共轭口径 $f_k=g_k^*$ 与每条独立约束消耗 $1$ 个复自由度（[§5.5](05_beamforming.md#sec-5-5)、[§16.3.2](#sec-16-3-2)） |
| GSC（广义旁瓣相消器） | Generalized Sidelobe Canceller，将线性约束波束等价拆解为固定无失真支路与阻塞矩阵 $\mathbf B$（满足 $\mathbf B^H\vec a(\theta_0)=\vec 0$）引导的自适应旁瓣相消支路，便于用无约束自适应滤波在线实现，导向失配时须配合目标泄漏门控（[§5.6](05_beamforming.md#sec-5-6)） |
| MWF（多通道维纳滤波） | Multichannel Wiener Filter，以最小化输出与指定参考通道 $r$ 目标语音声像 $s_r=\vec{e}_r^H\vec{s}$ 之间的均方误差为准则；单点源秩一模型下等价于无失真 MVDR 级联单通道维纳后滤（[§5.5.1](05_beamforming.md#sec-5-5-1)） |
| SDW-MWF（语音失真加权多通道维纳滤波） | Speech Distortion Weighted MWF（式(5-13)），引入权衡系数 $\mu_{\mathrm{SDW}}>0$ 连续调节降噪深度与语音失真；$\mathbf{R}_{nn}$ 严格正定足以保证 $\mu\to\infty$ 时权重归零，详见[§5.5.1](05_beamforming.md#sec-5-5-1)、[E05-11](05_beamforming.md#e05-11)与[E16-08](#e16-08) |
| 相对传递函数（RTF） | 各麦克风通道的目标声学传递函数除以参考麦克风通道传递函数所得的复数比值；取决于估计窗口长度，RTF 可涵盖直达声与部分早期反射，比理想自由场平面波导向更贴合真实房间声像（§5.4） |
| 对角加载（diagonal loading） | 在协方差矩阵求逆前向主对角线加上正数项，以压低条件数并增强对导向失配的稳健性。规范 N6 将绝对加载记为 $\mathbf{R}+\varepsilon\mathbf{I}$（与协方差同量纲），相对加载记为 $\mathbf{R}+\alpha_{\mathrm{dl}}\bar{\sigma}^2\mathbf{I}$，其中 $\alpha_{\mathrm{dl}}$ 无量纲、$\bar{\sigma}^2=\operatorname{tr}(\mathbf{R})/M$，整体缩放时条件数与权重不变（§5.4、§16.3.3） |
| 相干源（coherent sources） | 在同一频点上，多个声源信号互为确定性复常数倍（如直达声与强镜面反射），导致源协方差矩阵发生秩亏损，直接破坏标准 MUSIC 对信号子空间维数的满秩前提；满足均匀线阵几何与阵元数条件时可通过空间平滑恢复秩（§4.6） |
| 空间平滑（spatial smoothing） | 第 4 章将均匀线阵划分为若干重叠子阵并对子阵二阶协方差求平均，以牺牲有效孔径换取相干源去相关（矩阵元素量纲为观测幅度平方）；第 3 章差分协同阵空间平滑则对虚拟滞后信号再构造外积矩阵（元素量纲为观测幅度四次方），两者的输入统计量与物理假设不可混用（[§4.6](04_doa-estimation.md#sec-4-6)、[§3.3](03_array-geometry.md#sec-3-3)） |
| 差分协同阵（difference coarray） | 把物理麦克风两两之间的相对距离差全都收集起来排成一排，就能在二阶相关统计域拼出一条比真实麦数更长的“虚拟阵列”，用来分辨更多声源。严格定义是由物理阵元坐标两两作差生成的全部有符号空间滞后集合；在声源互不相关、准平稳且各通道增益一致的假设下，可利用二阶互相关向量重排构造更高维的虚拟均匀线阵协方差，但不能把正负对称滞后跨度误算为物理孔径翻倍（§3.3） |
| GEV 波束形成器 | 直接最大化输出端目标与噪声广义瑞利商（即输出信噪比）的波束形成器，求解广义特征值问题得到主特征向量，常配合盲尺度后滤波（如 BAN）作为神经掩码后端（§5.9） |
| BAN（盲解析归一化） | 接在 GEV 最大信噪比波束后的实标量后滤波因子，用于消去特征向量的任意缩放并盲恢复阵列均方根幅频增益；它只校正幅度而不校正逐频任意相位，跨频相位跳变仍会引起波形畸变（[§5.9](05_beamforming.md#sec-5-9)、图 68） |
| GSS（导引源分离） | 会议语音分离框架（§8.4）。说话人活动区间限制 cACGMM 混合分量的活跃范围，帮助对应各频点的分量身份。用估计掩码加权计算目标和干扰协方差，供波束形成使用。[专题Ⅳ §15.5](15_target-extraction-diarization.md#sec-15-5) 的帧级简化在给定观测特征后假设各说话人活动条件独立，再用 TS-VAD 边缘后验的乘积估计目标独讲权重 $m_{c,\ell}^{\mathrm{tar}}$ |
| WDO（W-不重叠正交性） | 两人同时讲话时，在细分的短时频谱网格上，大多数小格子几乎只被其中一人的声音占领，就像两幅画大多落在不同像素上，可以按格子贴标签分开。数学上假设多个语音源在短时傅里叶时频平面上的高能量支撑集几乎互不重叠，该条件严格强于内积正交，例如 $[1,1]$ 与 $[1,-1]$ 内积为零但坐标同时非零；强混响与密集叠讲会削弱该近似，详见 §8.6 及 [Yılmaz 与 Rickard, 2004 原始论文](https://doi.org/10.1109/TSP.2004.828896) |
| FOA / HOA（一阶与高阶全景声 / Ambisonics） | 全景声用球谐基函数展开三维局部声场：一阶全景声（FOA）含零阶全向声压 $W$ 与三个一阶正交偶极分量 $X,Y,Z$（ACN 序 $[W,Y,Z,X]$），高阶全景声（HOA）扩展至更高阶数以提升空间分辨率——第 14 章将 HOA 最高阶数记为 $N$（共 $(N+1)^2$ 通道），并将 $L$ 保留给扬声器数量，单节推导或第 5 章亦记最高阶为 $L$（[专题Ⅲ §14.2](14_spatial-wearable-arrays.md#sec-14-2)） |
| DirAC（定向音频编码） | 把四周传来的声场按每个小频段拆成两笔账——有明确来向的直达声和四面八方涌来的弥散混响声，分别按方向和扩散度重放出来。具体做法是由 FOA 声压与质点振速估计瞬时有功声强、总声能密度、波达方向和扩散度 $\psi\in[0,1]$，分别合成直达成分与弥散环境成分（[专题Ⅲ §14.4](14_spatial-wearable-arrays.md#sec-14-4)） |
| BSM（双耳信号匹配） | Binaural Signal Matching，直接用非规则可穿戴微阵列（如智能眼镜）的线性复权重逼近目标耳 HRTF 向量 $\mathbf H^H\vec w_e\approx\vec p_e^*$（[专题Ⅲ §14.5](14_spatial-wearable-arrays.md#sec-14-5)） |
| MagLS（幅度最小二乘） | Magnitude Least-Squares，在可穿戴阵列高频空间相位缠绕导致普通线性拟合出现幅度凹坑时，放开绝对相位约束并通过交替相位投影优先保证各方向幅度响应平滑（[专题Ⅲ §14.6](14_spatial-wearable-arrays.md#sec-14-6)） |
| IC（双耳相干度） | Interaural Coherence，衡量左右耳输出背景声场互相关的归一化模长；双耳 MVDR 易将背景压至 $\mathrm{IC}\approx 1$ 引发头中坍缩，可通过参考麦混合系数 $\beta$ 恢复自然空间包围感（[专题Ⅲ §14.7](14_spatial-wearable-arrays.md#sec-14-7)） |
| 声学距离气泡（Acoustic Distance Bubble） | 在夫琅禾费远场边界 $r_F=2D^2/\lambda$ 内利用球面波前曲率差异，对远场同向平面波施加零陷而保留近处目标的二阶空间差分滤波器；微孔径低频段需防范白噪声增益按 $d^4$ 陡降（[专题Ⅳ §15.3](15_target-extraction-diarization.md#sec-15-3)） |

#### 声学成像与空间分析

| 术语 | 解释 |
|---|---|
| CSM（互谱矩阵） | Cross-Spectral Matrix，即声学成像中在固定频带对多通道复频谱快拍求外积平均得到的厄米矩阵 $\hat{\mathbf{R}}$；工程中常剥离主对角线（DR）以压制非相关风噪与自噪声，但对角剥离可能破坏矩阵半正定性（[§12.3](12_acoustic-imaging.md#sec-12-3)） |
| PSF（点扩散函数） | Point Spread Function，单位强度的孤立点源经过固定扫描波束后在全部候选格点上形成的空间功率响应矩阵 $P_{ij}=\lvert\vec{w}_i^H\vec{a}_j\rvert^2$，决定了常规波束脏图的主瓣展宽与旁瓣串扰结构（[§12.4](12_acoustic-imaging.md#sec-12-4)） |
| DAMAS（声源映射反卷积方法） | Deconvolution Approach for the Mapping of Acoustic Sources，通过非负高斯—赛德尔迭代求解线性非负系统 $\mathbf{P}\vec{q}\approx\vec{b}$（$\vec{q}\ge\vec{0}$），从脏图 $\vec{b}$ 中剥离 PSF 旁瓣以估计不相关源均方强度分布（[§12.5](12_acoustic-imaging.md#sec-12-5)） |
| CLEAN-SC（基于空间源相干性的洁净反卷积） | 从当前脏图主峰出发，直接利用实测 CSM 与主峰波束的**实测空间相干结构**迭代剥离主峰及其相干旁瓣，比依赖理想自由场 PSF 的方法更能容忍一定程度的流形误差，但仍受限于空间分辨率与相干双源抵消（[§12.8](12_acoustic-imaging.md#sec-12-8)） |
| CMF（协方差矩阵拟合） | Covariance Matrix Fitting，跳过脏图投影，直接最小化 $\|\hat{\mathbf{R}}-\mathbf{A}\operatorname{diag}(\vec{q})\mathbf{A}^H\|_F^2$ 反演非负声源功率 $\vec{q}\ge\vec{0}$；借助 Khatri–Rao 字典等价写为 $\|\operatorname{vec}(\hat{\mathbf{R}})-(\mathbf{A}^*\diamond\mathbf{A})\vec{q}\|_2^2$（[§12.7](12_acoustic-imaging.md#sec-12-7)） |
| NNLS（非负最小二乘） | Non-Negative Least Squares，在约束 $\vec{q}\ge\vec{0}$ 下最小化二次误差 $\|\mathbf{H}\vec{q}-\vec{y}\|_2^2$；其最优解满足 KKT 互补松弛条件，保证反演声功率非负，是 DAMAS、CMF 与多类谱分解的核心凸优化子问题（[§18.4.2](18_appendix-advanced-math.md#sec-18-4-2)、[§12.5](12_acoustic-imaging.md#sec-12-5)） |

#### 定位与追踪

| 术语 | 解释 |
|---|---|
| 到达时间差（Time Difference of Arrival，TDOA） | 本书定义为 $\tau_{ij}=t_i-t_j$，即同一声波波前到达第 $i$ 个与第 $j$ 个麦克风的带符号时间差，是远场测角与近场双曲线定位的基础观测量（§2.1） |
| DOA（波达方向） | 声源相对阵列参考系的入射角度（一维方位角或二维方位—俯仰角）。紧凑消费级阵列的两麦 TDOA 通常在几十至几百微秒量级；远场平面波假设下可结合阵元间距与声速将 TDOA 反解为入射角（§4.1、§4.4） |
| IPD（通道间相位差） | Inter-channel Phase Difference，两麦克风在同一时频格点复谱的相位角之差 $\angle(X_i X_j^*)$，常以正余弦特征（$\cos\mathrm{IPD}, \sin\mathrm{IPD}$）输入神经分离、多通道 TS-VAD 或 VarArray 前端以避免相位卷绕跳变（§4.2、§8.6、§15.5） |
| ITD（双耳时间差） | Interaural Time Difference，本书定义为左耳到达时间减右耳到达时间（$t_{\mathrm{L}}-t_{\mathrm{R}}$，右侧声源为正）；低频细结构相位主要提供 ITD，高频调幅包络也可提供包络 ITD（[第 1 章 §1.2](01_problem-definition.md#sec-1-2)） |
| ILD（双耳声级差） | Interaural Level Difference，本书定义为右耳声级减左耳声级（$L_{\mathrm{R}}-L_{\mathrm{L}}$，右侧声源为正）；主要由高频头影衍射产生，近场低频声源也会因距离平方反比呈现显著 ILD（[第 1 章 §1.2](01_problem-definition.md#sec-1-2)） |
| HRTF（头相关传递函数） | 头部、耳廓与躯干对不同空间方向入射声波产生的频域滤波响应；耳廓造成的方向性谱陷是人类判断俯仰角与消解前后镜像模糊的关键声学线索之一（见[第 1 章](01_problem-definition.md)头相关传递函数小节） |
| 鸡尾酒会效应 | 人类听觉系统在多人交谈与强背景噪声环境中将注意力聚焦于单一说话人的感知能力；对应的阵列信号处理任务涵盖定向波束形成、盲源分离与目标说话人提取（[第 1 章](01_problem-definition.md)、§8.1） |
| GCC-PHAT | 采用相位变换加权的广义互相关时延估计：先将非零互功率谱逐频点除以其模值，再做逆傅里叶变换并在物理可行的最大时差范围内搜索主峰。强混响反射、低信噪比、强周期谐波或零互谱频点都可能引起多峰竞争与偏峰（§4.2、[E16-12](#e16-12)） |
| SRP-PHAT（可控响应功率） | 在候选方向或三维空间网格上遍历累积所有麦克风对的 GCC-PHAT 值，寻找全局能量极值点的稳健定位基线方法（§4.3） |
| Capon（最小方差空间谱） | 逐候选方向计算自适应最小方差输出功率 $1/(\vec a^H\hat{\mathbf R}^{-1}\vec a)$ 的高分辨空间谱估计方法，无需预先指定声源个数，但要求协方差可逆或施加对角加载（§4.5） |
| MUSIC（多重信号分类） | Multiple Signal Classification，利用目标导向矢量与噪声子空间正交性构造伪谱尖峰的超分辨定位算法；要求已知声源数 $K<M$、源协方差满秩（相干源须先空间平滑）且流形准确（§4.6） |
| ESPRIT（基于旋转不变性的参数估计） | Estimation of Signal Parameters via Rotational Invariance Techniques，利用平移不变双子阵信号子空间之间的旋转算子 $\boldsymbol\Psi$ 直接代数求特征值出角，无需密集网格搜索，但强依赖阵列平移不变几何（§4.6） |
| SELD（声事件定位与检测） | Sound Event Localization and Detection，联合输出空间中活跃声事件的类别标签与三维方向/距离的多任务感知框架（DCASE 基准主任务，§17.2） |
| ACCDOA（活动耦合笛卡尔方向向量） | Activity-Coupled Cartesian DOA，将某类声事件的发声活动概率编码为三维单位方向向量的模长，把 SELD 分类检测与方向回归统一到单一输出分支（§4.7、§17.2） |
| GDOP（几何精度因子） | 刻画空间几何布局对测时误差放大倍数的指标。阵列有效孔径偏小、基线近似共线或声源处于端射低灵敏度区时，微小的 TDOA 抖动会被显著放大为较大的坐标或角度误差（§4.4） |
| VAD（语音活动检测） | 逐帧判别当前信号中是否存在人声活动，常用于门控 DOA 输出以及决定何时更新噪声或目标协方差矩阵 |
| 时频掩码（Time-Frequency Mask） | 定义在 STFT 时频网格上的归属度或增益系数。既可以取 $[0,1]$ 区间内的实值权重去加权累加目标与噪声外积协方差，也可以直接逐格点乘在频谱上做时频滤波（复数掩码还能同时修正频谱相位）；工程实现须明确取值范围与作用对象（§5.9、§8.1、§8.4） |
| 新息（innovation） | 卡尔曼滤波在时刻 $t$ 实际接收到的观测量减去由一步预测状态推算出的预测观测量所得的残差 $\vec{\nu}_t$，代表新观测带来的增量信息，乘以卡尔曼增益后修正状态估计（§9.2） |
| EKF（扩展卡尔曼滤波） | Extended Kalman Filter，在当前状态估计点用一阶雅可比矩阵对非线性状态转移或观测方程做局部泰勒线性化，强非线性下易引入截断偏差（§9.2） |
| UKF（无迹卡尔曼滤波） | Unscented Kalman Filter，通过确定性采样的 Sigma 点直接穿过非线性函数传递均值与协方差，通常比 EKF 降低截断误差，但仍需维护协方差正定性（§9.2） |
| JPDA（联合概率数据关联） | Joint Probabilistic Data Association，在多目标追踪中按合法观测—航迹配对的边缘后验概率软加权更新各条航迹，适合固定数目邻近目标抗杂波（§9.3） |
| MHT（多假设跟踪） | Multiple Hypothesis Tracking，跨多帧维护并剪枝观测关联假设树，延迟硬判决以利用后续帧信息解决航迹交叉与虚警歧义（§9.3） |
| LMB（标签多伯努利滤波） | 给房间里每位候选说话人都配一张带编号的“身份档案卡”，每帧同步更新他此刻还在不在场以及大概在哪个方向，免去事后再费力连线拼轨迹。在随机有限集框架内，它直接为每个目标维护带身份标签的存在概率与空间密度，原生输出连续航迹身份（§9.3） |
| TBD（检测前追踪） | Track-Before-Detect，跳过高门限硬检测，直接利用连续空间谱或似然面在低信噪比下跨帧累积微弱声源航迹（§9.3） |
| 锥面模糊（cone of confusion） | 一维均匀线阵只能感知波传播向量在阵列轴上的投影余弦，同一组时延对应绕阵列轴旋转一周的圆锥面；二维平面阵的上下半空间对称性则表现为关于阵列平面的法向镜像歧义，两类几何模糊机制不同（§3.1） |
| 重采样（粒子滤波） | 当有效粒子数 $N_{\mathrm{eff}}$ 过低、少数粒子垄断权重时，按归一化权重分布有放回地随机抽取新粒子集并将权重重置为 $1/N_p$；高权重粒子被多次复制的概率更大，但这是随机抽样而非硬阈值截断（[§9.2.4 算例 9-2](09_source-tracking.md#sec-9-2-4)） |
| PHD（概率假设密度）滤波 | 说话人数随时增减时不再给每个人硬编序号，而是在空间里画一张随时间更新的“人群热力图”，哪块区域画得越浓、面积积分越大，就说明里面期望藏着几位说话人。严格来说，它在随机有限集（RFS）框架下直接递推多目标点过程的一阶矩强度函数 $D(\vec{x})$，在任意空间区域上的积分等于该区域内期望存在的目标个数；工程上常从强度峰值或高斯混合分量提取目标航迹，但局部峰的数量本身并不恒等于真实人数（§9.3） |
| OSPA（最优子模式分配距离） | 多目标追踪的综合扣分尺，既扣“定位角度偏了多少度”，又扣“漏跟一人或多报假人”的人数账，一张成绩单同时看准不准和全不全。其严格定义是统一衡量多目标定位偏差与目标基数（漏检或虚警人数）错误的综合度量指标（§9.3.3、§10.5） |

#### 系统与硬件

| 术语 | 解释 |
|---|---|
| AEC（声学回声消除） | 以设备端已知的扬声器播放参考信号 $x[n]$ 为输入，通过自适应滤波器在线辨识扬声器到麦克风的声学回声路径并从拾音信号 $d[n]$ 中减去估计回声 $\hat{y}[n]$（§6.1） |
| DTD（双讲检测） | 实时判别远端扬声器播放与近端说话人发声是否同时发生，用于在双讲期间冻结或收紧线性自适应滤波器的更新步长，防止近端语音冲毁已收敛的回声滤波器权重（[§6.4](06_aec.md#sec-6-4)） |
| ERLE（回声返回损失增强） | 同一评估窗口内线性或整链处理前后的纯回声功率衰减分贝数；实录测试通常在远端单讲静音近端段统计。双讲期间若无法分离纯回声与近端语音真值，不要把混合输入与混合残差的总功率比误报为 ERLE（[§6.9](06_aec.md#sec-6-9)） |
| WPE（加权预测误差去混响） | 在 STFT 域跳过早期反射保护延迟 $\Delta$，用过去多帧观测线性预测并减去晚期混响拖尾，同时交替更新目标早期语音的时变方差 $\lambda_{nf}$（§7.1） |
| SI-SDR（尺度不变信号失真比） | Scale-Invariant Signal-to-Distortion Ratio，将估计信号向目标干声做标量正交投影后计算信号与残差能量分贝比，消除了全局幅值缩放的影响，但对时间偏移和线性滤波敏感（§8.5、§10.5） |
| STOI（短时客观可懂度） | Short-Time Objective Intelligibility，在约 $384\ \mathrm{ms}$ 短时窗口内比较干净与增强语音倍频带包络相关性，输出 $[0,1]$ 区间可懂度代理分（§10.5） |
| PESQ（感知语音质量客观评估） | Perceptual Evaluation of Speech Quality，ITU-T P.862 侵入式信号级听感质量预测模型（现行替代标准为 P.863 / POLQA），属于客观代理模型而非真人主观打分（§10.5） |
| WER（词错误率） | Word Error Rate，语音识别输出相对参考转写的替换、删除与插入词数之和除以参考总词数，是远场语音前端面向识别任务的端到端核心指标（§10.5） |
| cpWER（拼接最小排列词错率） | Concatenated Minimum-Permutation WER，将每位说话人的全部话段拼接成单流，遍历说话人排列取最小 WER，兼顾识别准确度与跨句身份归属（§10.5、§15.7） |
| tcpWER（时间约束最小排列词错率） | Time-Constrained Minimum-Permutation WER，在 cpWER 基础上叠加时间戳重叠容差窗口约束，防止跨长时段错位拼词，为 CHiME-8 核心评测口径（§10.5、§15.7） |
| ORC-WER（最优参考组合词错率） | Optimal Reference Combination WER，在已知参考话段前提下寻找各话段分配到输出流的最优组合，用于独立评估纯内容分离质量而不惩罚跨句串轨（§11.2、§15.7） |
| sa-WER（说话人归属词错率） | Speaker-Attributed WER，直接按已知参考说话人身份逐人对齐转写并计分，适用于已绑定说话人注册身份的目标提取系统（§15.7） |
| SDR / SIR / SAR（BSS Eval 分解指标） | BSS Eval 工具包的信号失真比、信号干扰比与信号伪影比三项分解；原始 `bss_eval_sources` 允许对真值参考做短 FIR 滤波对齐，汇报时应注明软件版本并与尺度不变的 SI-SDR 区分（§10.5） |
| SRO（采样率偏移） | Sampling Rate Offset，跨独立晶振设备间的实际采样率相对偏差 $\varepsilon=(f_d-f_s)/f_s$（常以 ppm 计），会随时间引起线性增长的时延漂移与频域相位旋转，破坏跨设备互谱相干性与波束零陷，须通过硬件主时钟同步或连续分数延迟重采样消除（§10.2、§13.15） |
| AGC（自动增益控制） | Automatic Gain Control，根据语音活动段电平动态调节输出增益以稳定响度并防止数字削波；须配置静音段防抬噪门限与峰值限幅保护，避免把未锁定的时变 AGC 插在依赖线性时不变假设的 AEC 或波束形成之前（[§10.1](10_engineering-practice.md#sec-10-1)、[§10.3.4](10_engineering-practice.md#sec-10-3-4)） |
| Q1.15（16 位有符号定点格式） | 嵌入式音频 DSP 常用的 16 位有符号定点表示：含 1 位符号位与 15 位二进制小数位，以整数 $X\in[-32768,32767]$ 表示实数 $x=X/2^{15}\in[-1,\,1-2^{-15}]$。单次乘积带 30 位小数，需宽位累加后舍入饱和，强弱并存时还须防范平方下溢（[§10.4.1](10_engineering-practice.md#sec-10-4-1)、[E10-05](10_engineering-practice.md#e10-05)） |
| MEMS 麦克风 | 采用微机电系统（Micro-Electro-Mechanical Systems）硅振膜工艺封装的微型驻极或电容麦克风，具有体积小、回流焊一致性高等特点，广泛用于消费电子与车载麦克风阵列 |
| PDM（脉冲密度调制） | Pulse Density Modulation，以高过采样率（常为 $1$～$3.072\ \mathrm{MHz}$）单比特流编码声压的数字麦克风接口，经片上 CIC 与半带抽取滤成多比特 PCM；单数据线可通过双沿复用两支麦（§10.2） |
| I2S（集成电路内置音频总线） | Inter-IC Sound，由位时钟、帧左右时钟与数据线组成的两声道同步串行 PCM 音频接口，多麦阵列常扩展为多数据线或升级至 TDM 总线（§10.2） |
| TDM（时分复用音频总线） | Time-Division Multiplexing，在单帧同步周期内按时隙串行复用多路（如 $4/8/16$ 路）PCM 麦克风通道的数字总线，须确保全阵列锁定于同一主时钟域（§10.2） |
| dBA | 经过 IEC 标准 A 计权滤波器（模拟人耳对低频不敏感的等响特性）加权后的声压级读数，查阅底噪手册时不可与线性未计权的 dB SPL 直接混比 |
| AOP（声学过载点） | 在芯片手册规定的供电电压与测试频率（常为 $1\ \mathrm{kHz}$）下，麦克风输出总谐波失真（THD）达到指定阈值（如 $10\%$）时的最大输入声压级（§10.2） |
| 孔径（aperture） | 阵列几何外轮廓的最大物理跨度 $D$。常规波束形成的主瓣宽度与 $\lambda/D$ 成正比（具体比例系数随阵型、转向角与窗权变化），但它并不能单独决定子空间或非线性算法的最终测角精度（[§3.1](03_array-geometry.md#sec-3-1)、[§2.6](02_basics-signal-model.md#sec-2-6)） |
| 阵列流形（array manifold） | 固定频率下遍历全部候选空间方向（或位置）所构成的导向矢量集合，代表阵列的完整空间复响应特征；理想几何流形见 §2.3，带壳体衍射的消声室实测标定流形见 §3.4 与 §10.2 |
| AFE（音频前端） | Audio Front End，部署在硬件麦克风采集与后端语音识别、通话编码或声学事件检测之间的信号处理流水线，典型链路串联 AEC、WPE 去混响、波束形成、后置降噪与自动增益控制（§10.1） |
| 双讲（double-talk） | 远端播放声与近端人声同时进入麦克风的工作状态。此时残差 $e[n]$ 中混有强近端语音，不再纯粹反映回声路径拟合误差，若不加控制地全速更新自适应滤波器会导致权重发散并损伤近端音质（[§6.4](06_aec.md#sec-6-4)） |
| MOS（平均意见分） | Mean Opinion Score，按国际标准（如 ITU-T P.800 / P.808）组织受试者试听并在规定量表上打分所得的算术平均主观音质评价；无参考神经网络 MOS 预测器仅在其训练分布内提供近似参考（§10.5） |
| CHiME | 远场多通道语音识别、分离与增强领域的代表性国际公开评测挑战赛系列，各届次的任务设定、阵列配置与官方基线详见附录 B §17.2 |
| KWS（关键词唤醒） | Keyword Spotting，实时监听预定义唤醒词的轻量级识别模块；低功耗待机态与设备外放播放态下的音频取点位置、算力功耗预算及误唤醒验收策略见[§10.3.3](10_engineering-practice.md#sec-10-3-3)、[§10.4.2](10_engineering-practice.md#sec-10-4-2)、[§10.7](10_engineering-practice.md#sec-10-7) |
| BOM（物料清单） | Bill of Materials，量产硬件所需的全部元器件型号与用量清单；BOM 成本需按目标量产阶梯采购价核算，外壳开模、产线声学校准工时与软件授权费需另列计入总工程成本（§11.1） |
| HATS（人工头与躯干模拟器） | Head and Torso Simulator，具备标准声学阻抗耳模拟器、耳廓与躯干衍射结构的电声测量假人；内置测量传声器安装于耳模拟器规定的参考平面以等效鼓膜参考点声压，结构规范与耳模拟器耦合要求分别见 [ITU-T P.58（03/2023，§§3.1.3～3.1.5、9.2）](https://www.itu.int/rec/T-REC-P.58/en) 与 [ITU-T P.57（06/2021）](https://www.itu.int/rec/T-REC-P.57/en)（2026-09-28 核实） |
| NLP / RES（非线性残余抑制） | Non-Linear Processing / Residual Echo Suppression，串联在 AEC 线性自适应滤波器之后的频域增益或神经掩码抑制模块，用于压低微型扬声器谐波失真、机壳振动及路径突变留下的残余回声；抑制深度与双讲保真度的工作点折中见[§6.5](06_aec.md#sec-6-5)，系统级架构见[§6.8](06_aec.md#sec-6-8)（注意 NLP 与自然语言处理同缩写，按上下文区分） |
| PBFDAF | 分区块频域自适应滤波：将长回声脉冲响应切分为若干等长短块，结合重叠保留法（`OLSave`）用 FFT 高效完成块卷积与梯度计算，在低块延迟下兼顾长混响回声尾覆盖与实时算力开销（§6.2） |
| IPNLMS | 改进比例归一化最小均方算法：按当前滤波器各抽头幅值大小按比例分配更新步长，加速稀疏回声路径收敛。原文献常用 $\alpha$ 记比例混合因子，本书第 6 章改记为 $\kappa\in[-1,1]$：取 $\kappa=-1$ 且匹配 $\varepsilon_{\mathrm{NLMS}}=L\delta_{\mathrm{IPNLMS}}$ 时退化为标准 NLMS，取 $\kappa=1$ 为纯比例端点（全零初值会停滞），取 $\kappa=0$ 则均衡兼顾均匀底与稀疏大抽头（§6.6） |
| CNG（舒适噪声生成） | Comfort Noise Generation，当后置降噪或 AEC 非线性抑制将静音段压至极低电平时，人为注入频谱包络匹配的低电平平稳底噪，消除通道开闭切换带来的“忽断忽通”突兀听感（[§6.5](06_aec.md#sec-6-5)） |
| pAEC（个性化回声消除） | 结合注册用户的声纹嵌入向量，在消除远端回声的同时压制房间内非目标旁人干扰的联合神经前端；声纹注册与本地隐私合规要求见[§6.5](06_aec.md#sec-6-5) |
| barge-in（语音打断） | 智能音箱或车载主机正在大音量播报语音合成（TTS）或音乐时，近端用户直接开口说出唤醒词或指令的交互工况；要求 AEC 在高回声电平下完整保留近端语音起始音节供 VAD 与 KWS 检出（§6.5） |
| TCLw（加权终端耦合损耗） | 衡量免提通信终端扬声器至麦克风全链路回声衰减能力的核心认证指标；具体合格门限、测试激励信号与收敛预热时长须严格对照目标市场适用的通信标准条款（[§6.9](06_aec.md#sec-6-9)） |
| OE（耳道闭塞效应） | Occlusion Effect，封闭耳道使佩戴者骨导自语音在耳内低频显著增强而免疫外部湍流风噪，可借助耳内麦与外麦跨模态融合提取清晰自语音（[专题Ⅲ §14.9](14_spatial-wearable-arrays.md#sec-14-9)） |
| 主动通透（Hear-Through） | 将耳机外麦拾取的环境声实时均衡并重放至耳道内，使佩戴者保持环境感知；端到端处理延迟须压至百微秒级，以免与被动漏声叠加产生语音频带梳状滤波（[专题Ⅲ §14.10](14_spatial-wearable-arrays.md#sec-14-10)） |

<a name="sec-16-3"></a>

### 16.3 常用数学与数值速查卡

本节专管纯数学恒等式、复共轭规范与数值库接口陷阱，将正文高频调用的参考电平、复矩阵与 Wirtinger 恒等式、正则化参数边界以及 NumPy / SciPy / Acoular / BSM 防坑要点浓缩为四张速查卡；各声学任务（传播、DOA、波束、AEC、WPE、追踪）的领域公式速查见[附录 B §17.5](17_appendix-guide.md#sec-17-5)，完整证明与基础算例集中于[第 0 章](00_math-foundations.md)（[§0.1](00_math-foundations.md#sec-0-1)～[§0.5](00_math-foundations.md#sec-0-5)）与[附录 C](18_appendix-advanced-math.md)（[§18.1](18_appendix-advanced-math.md#sec-18-1)～[§18.6](18_appendix-advanced-math.md#sec-18-6)）。

<a name="sec-16-3-1"></a>

#### 16.3.1 分贝与声学量纲速查卡

本书统一采用前向傅里叶核 $e^{-\mathrm{j}2\pi ft}$：时域延迟 $x(t-\tau)$ 对应频域相移 $e^{-\mathrm{j}2\pi f\tau}$，远场平面波导向分量为 $a_m=e^{-\mathrm{j}2\pi f\tau_{m1}}=e^{+\mathrm{j}2\pi f(\vec r_m-\vec r_1)^\top\vec u/c}$（推导见[§0.2.2](00_math-foundations.md#sec-0-2-2)、§2.3）。同一阻抗下，功率比用 $10\log_{10}(P_2/P_1)$，幅度/声压比用 $20\log_{10}(|A_2|/|A_1|)$，常用分贝刻度速算与均值陷阱详见[第 0 章 §0.1.2](00_math-foundations.md#sec-0-1-2)。

带参考基准的工程分贝单位必须显式标注，不可直接跨标度相减或混比：

| 参考标度 | 定义基准 | 工程使用要点 |
|---|---|---|
| **$\mathrm{dB\ SPL}$** | 空气参考有效声压 $p_{\mathrm{ref}}=20\ \mu\mathrm{Pa}$ | 对应 $20\log_{10}(p_{\mathrm{rms}}/p_{\mathrm{ref}})$；数字幅值未经灵敏度校准不可标为 dB SPL |
| **$\mathrm{dBFS}$** | 数字满量程峰值（PCM16 有符号满幅 $32768$） | 恒满足 $\le 0\ \mathrm{dBFS}$；用于衡量 ADC 削波余量与定点动态范围 |
| **$\mathrm{dBA}$** | 在 dB SPL 上叠加 IEC A 计权滤波器 | 模拟人耳低频不敏感特性；查芯片底噪手册时不要与线性未计权 dB SPL 直接混比 |

<a name="sec-16-3-2"></a>

#### 16.3.2 复矩阵与 Wirtinger 恒等式速查卡

| 类别 | 核心恒等式 / 闭式解 | 成立前提与完整推导入口 |
|---|---|---|
| 复内积与样本二阶矩 | $\|\vec x\|_2^2=\vec x^H\vec x$<br>$\hat{\mathbf R}_{xx}=\frac{1}{L}\sum_{\ell=1}^L\vec x_\ell\vec x_\ell^H=\hat{\mathbf C}_L+\bar{\vec x}\bar{\vec x}^H$ | 复向量模方必取共轭；仅当样本均值 $\bar{\vec x}=\vec 0$ 时 $\hat{\mathbf R}_{xx}=\hat{\mathbf C}_L$（推导见[§0.2.5](00_math-foundations.md#sec-0-2-5)、[§0.5.1](00_math-foundations.md#sec-0-5-1)） |
| 圆对称复高斯例外 | 零均值复高斯 proper 且圆对称 $\Longleftrightarrow$ 伪协方差 $\mathbb{E}[\vec z\vec z^\top]=\mathbf 0$ | 实信号 DFT 的直流（$k=0$）与偶数长 Nyquist（$k=N/2$）恒实，方差非零时伪协方差非零（推导见[§0.5.1](00_math-foundations.md#sec-0-5-1)、§7.2） |
| Wirtinger 三大法则 | $\frac{\partial(\vec w^H\vec a)}{\partial\vec w^*}=\vec a$，$\frac{\partial(\vec a^H\vec w)}{\partial\vec w^*}=\vec 0$，$\frac{\partial(\vec w^H\mathbf R\vec w)}{\partial\vec w^*}=\mathbf R\vec w$ | 要求 $\mathbf R=\mathbf R^H$；拉格朗日约束项写为 $2\operatorname{Re}\{\lambda^*(\vec w^H\vec a-1)\}$（推导见[§0.4.1](00_math-foundations.md#sec-0-4-1)） |
| 正交投影与 OLS / GLS | $\mathbf P_{\mathcal R(\mathbf A)}=\mathbf A(\mathbf A^H\mathbf A)^{-1}\mathbf A^H$<br>$\hat{\vec x}_{\mathrm{WLS}}=(\mathbf A^H\mathbf C^{-1}\mathbf A)^{-1}\mathbf A^H\mathbf C^{-1}\vec b$ | $\mathbf A$ 满列秩、$\mathbf C=\mathbf L\mathbf L^H\succ\mathbf 0$；白化 $\mathbf W=\mathbf L^{-1}$ 须同步左乘 $\mathbf A$ 与 $\vec b$（推导见[§0.3.1](00_math-foundations.md#sec-0-3-1)、[§0.5.3](00_math-foundations.md#sec-0-5-3)、[E16-15](#e16-15)） |
| MVDR / LCMV 闭式解 | $\vec w_{\mathrm{MVDR}}=\frac{\mathbf R^{-1}\vec a}{\vec a^H\mathbf R^{-1}\vec a}$<br>$\vec w_{\mathrm{LCMV}}=\mathbf R^{-1}\mathbf C(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f$ | $\mathbf R\succ\mathbf 0$、$\mathbf C$ 满列秩；$\mathbf C^H\vec w=\vec f$ 中指定响应 $g_k=\vec w^H\vec c_k$ 须取共轭 $f_k=g_k^*$（推导见[§0.4.2](00_math-foundations.md#sec-0-4-2)、§5.4～§5.5） |
| Woodbury / Sherman–Morrison | $(\mathbf A+\mathbf U\mathbf C\mathbf V)^{-1}=\mathbf A^{-1}-\mathbf A^{-1}\mathbf U$<br>$\cdot(\mathbf C^{-1}+\mathbf V\mathbf A^{-1}\mathbf U)^{-1}\mathbf V\mathbf A^{-1}$<br>秩一 $(\mathbf A+\vec u\vec v^H)^{-1}=\mathbf A^{-1}-\frac{\mathbf A^{-1}\vec u\vec v^H\mathbf A^{-1}}{1+\vec v^H\mathbf A^{-1}\vec u}$ | 前提：$\mathbf A\in\mathbb C^{M\times M}$、$\mathbf C\in\mathbb C^{K\times K}$ 与 $\mathbf C^{-1}+\mathbf V\mathbf A^{-1}\mathbf U$ 均可逆，秩一式需 $1+\vec v^H\mathbf A^{-1}\vec u\ne 0$；在线协方差递推求逆由 $O(M^3)$ 降至 $O(M^2)$，有限精度下定期对称化 $\frac{1}{2}(\mathbf P+\mathbf P^H)$（[§0.3.4](00_math-foundations.md#sec-0-3-4)） |
| 列优先 $\operatorname{vec}$ / Kronecker / Khatri–Rao | $(\mathbf B_1\otimes\mathbf A_1)(\mathbf B_2\otimes\mathbf A_2)=(\mathbf B_1\mathbf B_2)\otimes(\mathbf A_1\mathbf A_2)$<br>$\operatorname{vec}(\mathbf A\mathbf X\mathbf B^\top)=(\mathbf B\otimes\mathbf A)\operatorname{vec}(\mathbf X)$<br>$\operatorname{vec}(\mathbf A\operatorname{diag}(\vec q)\mathbf A^H)=(\mathbf A^*\diamond\mathbf A)\vec q$ | 统一差分共阵（§3.3）、可分离平面阵（§5.5）与 CMF 成像（§12.7）；左因子保留共轭 $\mathbf A^*$（推导见[§18.3.3](18_appendix-advanced-math.md#sec-18-3-3)） |
| 单位四元数与 SLERP | $\mathbf R(\mathbf q)=(q_w^2-\lVert\vec q_v\rVert_2^2)\mathbf I_3+2\vec q_v\vec q_v^\top+2q_w[\vec q_v]_\times$<br>$\mathbf R(\mathbf q_2\circ_{\mathrm H}\mathbf q_1)=\mathbf R(\mathbf q_2)\mathbf R(\mathbf q_1)$<br>$\operatorname{SLERP}=\frac{\sin((1-t)\Omega)}{\sin\Omega}\mathbf q_0+\frac{\sin(t\Omega)}{\sin\Omega}\mathbf q_1$ | $\mathbf q=[q_w,\vec q_v^\top]^\top$ 满足单位范数 $\lVert\mathbf q\rVert_2=1$、双覆盖 $\mathbf q\sim-\mathbf q$；$\circ_{\mathrm H}$ 为 Hamilton 乘积，$[\vec q_v]_\times$ 为反对称叉积阵，$t\in[0,1]$，$\cos\Omega=\mathbf q_0^\top\mathbf q_1\ge 0$ 取最短弧，近重合时用归一化线性插值（[§18.1.3](18_appendix-advanced-math.md#sec-18-1-3)、§9.2.3、§14.3） |
| 多相分解与 Noble 恒等式 | $H(z)=\sum_{p=0}^{D-1}z^{-p}E_p(z^D)$<br>$E(z^D)\!\to\!(\downarrow D)\equiv(\downarrow D)\!\to\!E(z)$<br>$(\uparrow U)\!\to\!E(z^U)\equiv E(z)\!\to\!(\uparrow U)$ | 将符合结构的滤波移至低率侧，抽取 $D$ 时卷积乘加率降至 $1/D$（推导见[§18.2.4](18_appendix-advanced-math.md#sec-18-2-4)、§6.6.1、§10.2） |
| Schur 补 LMI 与 SDP | $\vec x^H\mathbf A\vec x\le t\;(\mathbf A\succ\mathbf 0)\Longleftrightarrow\begin{bmatrix}\mathbf A^{-1} & \vec x \\ \vec x^H & t\end{bmatrix}\succeq\mathbf 0$ | 将凸二次/SOCP 约束转为线性矩阵不等式，支撑稳健波束与无网格 ANM（推导见[§18.3.2](18_appendix-advanced-math.md#sec-18-3-2)、[§18.4.3](18_appendix-advanced-math.md#sec-18-4-3)、§5.4、§12.11） |

对有限长补零复数序列，本书离散互相关统一采用第二路取共轭的定义（推导见[§0.2.3](00_math-foundations.md#sec-0-2-3)，与 `scipy.signal.correlate` 一致），交换输入满足 $R_{21}[q]=R_{12}^*[-q]$；若第 1 路相对晚到 $q>0$ 点，模长主峰落在正滞后 $q$ 处（复算见 [E16-12](#e16-12)）：

$$R_{12}[q]=\sum_{n\in\mathbb{Z}}x_1[n]x_2^*[n-q].\tag{16-2}$$

<a name="sec-16-3-3"></a>

#### 16.3.3 正则化、伪逆与条件数量纲速查卡

在最小二乘 $\min_{\vec x}\|\mathbf A\vec x-\vec b\|_2^2$（薄奇异值分解 $\mathbf A=\sum_i \sigma_i\vec u_i\vec v_i^H$）与协方差求逆中，不同正则化算子的滤波因子与参数量纲各不相同（完整推导见[§0.3.3](00_math-foundations.md#sec-0-3-3)）：

$$\begin{aligned}
\hat{\vec x}_{\mathrm{TSVD}}
&=\sum_{\sigma_i>\rho\sigma_{\max}}\frac{\vec u_i^H\vec b}{\sigma_i}\vec v_i,\\
(\mathbf A^H\mathbf A+\delta\mathbf I)\hat{\vec x}_\delta
&=\mathbf A^H\vec b
\;\Longleftrightarrow\;
\hat{\vec x}_\delta=\sum_i\frac{\sigma_i}{\sigma_i^2+\delta}(\vec u_i^H\vec b)\vec v_i.
\end{aligned}\tag{16-3}$$

| 算子 / 策略 | 参数量纲 | 弱方向处理机理 | 典型失效边界与练习入口 |
|---|---|---|---|
| 绝对对角加载 $\mathbf R+\varepsilon\mathbf I$（MINT 记 $\varepsilon_{\mathrm{MINT}}$） | 与 $\mathbf R$ 同量纲（规范 N6） | 全部特征值平移 $+\varepsilon$ | 输入整体缩放时相对正则强度改变（[E16-09](#e16-09)） |
| 迹相对加载 $\mathbf{R}+\alpha_{\mathrm{dl}}\bar{\sigma}^2\mathbf{I}$ | 无量纲（$\bar{\sigma}^2=\operatorname{tr}\mathbf{R}/M$） | 加载量随平均通道功率同比缩放 | 缩放保持权重与 $\kappa_2$ 不变；静音帧 $\operatorname{tr}\mathbf{R}=0$ 时须配正底限（[E16-09](#e16-09)） |
| 截断 SVD（TSVD / `lstsq(rcond=ρ)`） | 相对阈值 $\rho$ 无量纲 | $\sigma_i\le\rho\sigma_{\max}$ 硬置零，滤波因子阶跃跳变 | 不要把无量纲 `rcond` 当作加性岭参数 $\delta$（[E16-11](#e16-11)） |
| 岭正则（Ridge / 零阶 Tikhonov） | $\delta$ 与 $\mathbf A^H\mathbf A$ 同量纲 | 平滑软收缩因子 $\sigma_i^2/(\sigma_i^2+\delta)$ | 弱方向连续压低而非清零，残差满足 $\mathbf A^H\hat{\vec r}_\delta=-\delta\hat{\vec x}_\delta$（[E16-11](#e16-11)） |
| Moore–Penrose 伪逆 $\mathbf R^+$ 代逆 | 依赖秩截断门限 | 直接抹除 $\mathbf R$ 的零空间方向 | 奇异 $\mathbf R$ 下若目标导向在零空间有非零投影，伪逆解与 $\varepsilon\to 0^+$ 真 MVDR 极限相悖（[E16-05](#e16-05)） |
| 显式正规方程 $\mathbf A^H\mathbf A$ vs QR / SVD | — | 满列秩时显式相乘令条件数平方放大至 $\kappa_2(\mathbf A)^2$ | $\kappa_2(\mathbf A)\gtrsim10^8$ 时 `float64` 正规方程弱方向易受舍入影响，宜直接用 QR/SVD（[§0.3.3](00_math-foundations.md#sec-0-3-3)） |
| 总体最小二乘（TLS） | $[\mathbf A,\vec b]$ 同尺度 | 对增广阵 $[\mathbf A,\vec b]$ 做 SVD 取末右奇异向量<br>$\hat{\vec x}_{\mathrm{TLS}}=-\vec v_{1:n,n+1}/v_{n+1,n+1}$ | 需满足 $\sigma_n(\mathbf A)>\sigma_{n+1}([\mathbf A,\vec b])$，临近退化时放大噪声；支撑 TLS-ESPRIT（[§18.3.1](18_appendix-advanced-math.md#sec-18-3-1)、§4.6） |
| Weyl 与 Davis–Kahan 微扰界 | $\lVert\mathbf E\rVert_2$ 与间隙 $\Delta_{\mathrm{gap}}$ 同功率量纲 | $\lvert\lambda_i(\hat{\mathbf R})-\lambda_i(\mathbf R)\rvert\le\lVert\mathbf E\rVert_2$；<br>$\lVert\sin\Theta(\hat{\mathbf U}_s,\mathbf U_s)\rVert_2\le\lVert\mathbf E\rVert_2/\Delta_{\mathrm{gap}}$ | $\Delta_{\mathrm{gap}}=\lambda_K(\mathbf R)-\lambda_{K+1}(\hat{\mathbf R})>0$；当 $\lVert\mathbf E\rVert_2$ 逼近 $\Delta_{\mathrm{gap}}$ 时上界变宽，实际偏转仍看扰动方向（[§18.3.1](18_appendix-advanced-math.md#sec-18-3-1)、§4.6） |

<a name="sec-16-3-4"></a>

#### 16.3.4 NumPy / SciPy 数值陷阱速查卡

图 177 把多通道 STFT 三维张量的轴序切换与阵列代码里最容易悄悄算错的四类数值陷阱汇成一页视觉对照，建议在编写或移植多通道脚本前先核对一遍：

![图177 多通道 STFT 张量轴序与 NumPy / SciPy 数值实现速查](../figures/fig177_stft_tensor_numpy_traps.png)

读图时可先看左面板 (a)：上方蓝色叠层 `(C, F, T)` 把每支麦克风的 `F×T` 语谱图沿通道轴叠放，适合做单通道滤波或可视化；经 `np.transpose(X, (1, 2, 0))` 转成下方绿色叠层 `(F, T, C)` 后，每个时频格点直接取出 `C` 维空间快拍 $\vec x[k,\ell]$。逐频批量解线性方程的模块（如 WPE 与分离）则常经 `np.swapaxes(X, 0, 1)` 排为 `(F, C, T)`，跨模块交接前应先断言通道数与频点数。

右面板 (b) 逐一列出四张红错绿对速查卡：卡片 01 提醒复矩阵共轭转置用 `A.conj().T` 而非漏共轭的 `A.T`；卡片 02 提醒 `rfft` 单边谱求能量时仅直流与偶长奈奎斯特格点乘 $1$、其余频点乘 $2$——因为实信号完整双边 DFT 满足共轭对称 $X[N-k]=X^*[k]$，正负对称频点能量相等，省去负半轴后须给每个有镜像的内部频点补乘 $2$，而直流与偶长奈奎斯特自共轭且唯一故只计 $1$ 次；卡片 03 对比固定绝对加载与随通道均功缩放的迹相对加载；卡片 04 区分默认减均值并除 $L-1$ 的 `np.cov` 与阵列常用的未中心化样本二阶矩 `(X @ X.conj().T) / L`。

**全书共轭与第三方库（NumPy / SciPy / Acoular / BSM）防坑速查表**：

| 常见接口 / 库与约定 | 默认隐含行为与典型陷阱 | 正确工程校验做法 | 对应章节或练习 |
|---|---|---|---|
| 全书复权重与共轭极性（`A.T` vs `A.conj().T`） | NumPy 的 `.T` 不取共轭，直接套入复导向矢量或 LCMV 会反转相位；LCMV 约束 $\mathbf C^H\vec w=\vec f$ 若把期望响应 $g_k=\vec w^H\vec c_k$ 不取共轭直接填入，复相位目标会被镜像翻转 | 复矩阵厄米转置一律用 `A.conj().T`；波束输出 $y=\vec w^H\vec x$ 对权重取共轭；LCMV 令 $f_k=g_k^*$ 并用最小 $2\times 2$ 复算例核对输出相位 | [§16.3.2](#sec-16-3-2)、[E16-10](#e16-10) |
| `np.fft.fftfreq` vs `rfftfreq` | 完整双边 DFT 后半区对应负频率（末格 $k=N-1$ 为 $-f_s/N$）；偶数 $N$ 的 Nyquist 格点双边记 $-f_s/2$、单边记 $+f_s/2$；实信号因共轭对称 $X[N-k]=X^*[k]$ 使 `rfft` 省去重复负半轴 | 按式(16-1)对齐正负频率，不要把末尾下标当高于 $f_s/2$ 的正频率；单边谱求帕塞瓦尔总能量时，自共轭且唯一的 DC 与偶长 Nyquist 乘 $1$，其余各带负频镜像的内部频点乘 $2$ | [E16-06](#e16-06) |
| STFT 轴序 `(C, F, T)` / `(F, C, T)` / `(F, T, C)` | 本教程默认 STFT 接口输出 `(C, F, T)`，WPE 与分离接口常期望 `(F, C, T)`，逐格快拍视图则为 `(F, T, C)`；混传会静默把通道维当频率维 | 跨模块传递时显式调用 `np.swapaxes(X, 0, 1)` 或 `np.transpose(X, (1, 2, 0))`，并断言各轴与物理麦数、频点数一致 | [§16.1](#sec-16-1)、图 177 |
| `np.cov(X)` vs 样本二阶矩 | `np.cov(X)` 默认沿样本轴先减样本均值并以 $L-1$ 为分母，与阵列处理常用的未中心化二阶矩 $\frac{1}{L}\mathbf X\mathbf X^H$ 不同；少快拍减均值还会令秩受限于 $\min(M,L-1)$ | 按模型决定是否去均值；未中心化二阶矩显式计算 `(X @ X.conj().T) / L`，并对照样本均值 $\bar{\vec x}$ 核验两者差值 $\bar{\vec x}\bar{\vec x}^H$ | [E16-02](#e16-02)、图 177 |
| `np.linalg.eigh(A)`<br>`UPLO='L'` 或 `UPLO='U'` | 仅读取 `UPLO` 选定的半三角（默认下三角），并把主对角线虚部视为零，不报错即返回有限特征值 | 先按矩阵尺度与容差核验厄米对称误差 $\|\hat{\mathbf R}-\hat{\mathbf R}^H\|_F$，再求谱并判断半正定性 | [E16-13](#e16-13) |
| `np.linalg.lstsq(A, b, rcond=...)` | 行数 $m\le p$ 或数值不满秩时，返回的 `residuals` 字段恒为空数组 `[]`，即使真实残差非零 | 不要把 `residuals == []` 误判为零误差；始终显式复算 $\|\mathbf A\hat{\vec x}-\vec b\|_2$，并区分无量纲 `rcond` 与岭参数 $\delta$ | [E16-11](#e16-11) |
| `scipy.special.logsumexp(x, axis=...)` | 直接对有限对数分数求指数再相加，例如 $\log(e^{1000}+e^{999})$，中间结果会溢出 | 沿候选项维度用 $m+\log\sum_i e^{x_i-m}$，其中 $m=\max_i x_i$（上例约得 $1000.3133$）；含屏蔽项时先检查每组至少保留一个有限分数 | [第 8 章 §8.4](08_speech-separation.md#sec-8-4) |
| `R.ravel()` vs `R.ravel(order='F')` | NumPy 默认按行（C 序）展平，对复厄米矩阵会颠倒非对角共轭项，破坏 Roth 引理与 Khatri–Rao 字典 | 所有 $\operatorname{vec}(\cdot)$ 运算显式传 `order='F'`，并在 $\mathbf A^*\diamond\mathbf A$ 中保留左因子共轭 | [§18.3.3](18_appendix-advanced-math.md#sec-18-3-3) |
| `scipy.signal.correlate(x1, x2)` | 按式(16-2)对第二路取复共轭；手写复相关漏掉共轭会让对齐主峰因实虚部抵消而归零 | 用一对错位复脉冲校验滞后正负与共轭位置；交换输入满足 $R_{21}[q]=R_{12}^*[-q]$ | [E16-12](#e16-12) |
| 分块 FFT 卷积与 Cholesky 白化 | 对 $B$ 个新样本与 $L_h$ 抽头做重叠相加时，$N<B+L_h-1$ 会发生循环混叠，漏加尾部会丢失跨块响应；只白化观测 $\vec b$ 而漏变 $\mathbf A$ 会静默衰减目标 | 重叠相加（OLA）对各块补零并累加输出尾部；重叠保留（OLSave）读取 $L_h-1$ 点历史，丢弃每块循环卷积最前面的 $L_h-1$ 点再拼接有效输出；Cholesky 白化 $\mathbf W=\mathbf L^{-1}$ 须**同步左乘** $\mathbf A$ 与 $\vec b$ | [E16-01](#e16-01)、[E16-07](#e16-07)、[E16-15](#e16-15) |
| Acoular 声学成像接口约定 | 四类 `steer_type`（`true level`、`true location`、`classic`、`inverse`）的导向归一化口径不同；`BeamformerFunctional`（阶数 `gamma` 对应 $\nu$）的分数幂 $\mathbf R^{1/\nu}$ 遇对角删除（DR）产生的负特征值会失效 | 按目标选对 `steer_type`，未经传声器灵敏度校准不把数字幅值标为 $\mathrm{Pa}^2$ 或 dB SPL；函数波束保持 `r_diag=False` 并在前向核 $e^{-\mathrm{j}\omega t}$ 下对齐 CSM 共轭方向 | [§12.3](12_acoustic-imaging.md#sec-12-3)、[§12.11](12_acoustic-imaging.md#sec-12-11) |
| BSM / MagLS 与球谐库（AmbiX / `SOFA` / `sph_harm_y`） | AmbiX 与 `SOFA` 方位角从 $+x$ 逆时针起算（与本书平面阵 $+y$ 顺时针相反），通道序为 ACN `[W,Y,Z,X]` 而非 `[W,X,Y,Z]`；SciPy 新接口 `sph_harm_y(n, m, theta, phi)` 依次接收全书阶次 $l$（SciPy 称 degree `n`）、次数 $m$（SciPy 称 order `m`）、余纬角 `theta`、方位角 `phi`（旧版 `sph_harm(m, n, theta, phi)` 已弃用且把阶次/次数与方位/极角顺序均写反）；球谐归一化在 N3D、SN3D 与正交基间差因子 $\sqrt{2l+1}$ 与 $\sqrt{4\pi}$；BSM 线性方程 $\mathbf H^H\vec w_e\approx\vec p_e^*$ 右端须取共轭 | 入库前先按 $\alpha=\pi/2-\theta$、$\vartheta=\pi/2-\phi_{\mathrm{el}}$ 换算角度，调用 `sph_harm_y` 核验 `(n, m, theta, phi)` 顺序、ACN 序与球谐归一化；BSM 高频出现幅度凹坑时切换 MagLS 释放绝对相位，岭加载遵循规范 N6（$\varepsilon/\alpha_{\mathrm{dl}}$） | [§14.2](14_spatial-wearable-arrays.md#sec-14-2)、[§14.5～§14.6](14_spatial-wearable-arrays.md#sec-14-5) |

<a name="sec-16-4"></a>

### 16.4 计算练习

本节 15 道练习与[第 0 章 §0.6.3](00_math-foundations.md#sec-0-6-3) 互补分工：`E00-01`～`E00-16` 侧重数学定理分步验证与基础计算，而本节 `E16-01`～`E16-15` 专门检验**工程数值陷阱、科学计算库默认行为与合成音频反例**。建议先在纸上推完短序列或小矩阵，再运行下表入口核对结果：

| 难度层级 | 练习编号 | 核心主题 | 复算脚本入口 |
|---|---|---|---|
| **基础巩固**（频点、卷积、统计与库接口） | [E16-01](#e16-01)、[E16-02](#e16-02)、[E16-03](#e16-03)、[E16-04](#e16-04) | FFT 补零、二阶矩减均值、零残差秩亏、PHAT 与空间白化 | `codes.chapters.ch00.cross_chapter.exercises_engineering` |
| **基础巩固**（DFT、分块与复共轭陷阱） | [E16-06](#e16-06)、[E16-07](#e16-07)、[E16-10](#e16-10)、[E16-12](#e16-12)、[E16-13](#e16-13) | 双边/单边频轴、分块卷积尾部、复 LS 正交、复相关共轭、`eigh` 校验 | `codes.chapters.appendix_a.appendix_a_experiments` |
| **核心推导与边界反例** | [E16-05](#e16-05) | 奇异协方差下伪逆与 MVDR 加载极限反例 | `codes.chapters.ch00.cross_chapter.spatial_model_exercises` |
| **核心推导与边界反例** | [E16-08](#e16-08)、[E16-09](#e16-09)、[E16-11](#e16-11)、[E16-14](#e16-14)、[E16-15](#e16-15) | SDW-MWF 极限、加载缩放不变性、TSVD vs 岭正则、对角/相关 GLS 与白化 | `codes.chapters.appendix_a.appendix_a_experiments` |

在仓库根目录执行以下命令即可一键复算三组练习（`appendix_a_experiments` 会自动只读校验 E16-07 与 E16-14 的配套音频清单）：

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_engineering
.venv/bin/python -m codes.chapters.ch00.cross_chapter.spatial_model_exercises
.venv/bin/python -m codes.chapters.appendix_a.appendix_a_experiments
```

<a id="e16-01"></a>

#### E16-01：FFT 乘法为什么需要补零

给定两条从下标 $0$ 起算的短序列 $x=[1,2]$、$h=[1,0.5]$，先逐点手算完整线性卷积，再对比直接采用 FFT 长度 $N=2$ 与补零至 $N=3$ 后频域相乘逆变换的结果。

**参考答案**：按离散卷积定义 $y[n]=\sum_k h[k]x[n-k]$ 逐点代入：$y[0]=1\times1=1$，$y[1]=1\times0.5+2\times1=2.5$，$y[2]=2\times0.5=1$，完整线性卷积长度为 $2+2-1=3$ 点，即 $[1,2.5,1]$。

若直接取 $N=2$，频域相乘再做 2 点逆变换给出的是 2 点循环卷积：原本落在 $n=2$ 的尾项 $1$ 按周期 $2$ 折叠加回 $n=0$，输出变成 $[1+1,2.5]=[2,2.5]$，首样本出现混叠。

只有把两段序列先补零到长度 $N\geq 3$，频域乘积才与有限长线性卷积严格一致（FFT 长度在数学上不必局限于 $2$ 的整次幂，合数长度只影响蝶形运算速度）。处理长连续音频流时，除单块补足零外，还须借助重叠相加法或重叠保留法衔接跨块拖尾，详见 [E16-07](#e16-07)。

<a id="e16-02"></a>

#### E16-02：未中心化二阶矩为什么不总等于协方差

在固定频点观测到两路麦克风的两个快拍（$L=2$）：$\vec{x}_1=[1,\mathrm{j}]^\top$、$\vec{x}_2=[1,-\mathrm{j}]^\top$。均以快拍数 $L=2$ 为分母（不采用 $L-1$ 无偏分母），分别计算未中心化样本二阶矩 $\hat{\mathbf{R}}$ 与先减去样本均值后的中心化样本协方差 $\hat{\mathbf{C}}_2$，并说明一般 $L$ 帧快拍减去样本均值对矩阵秩的上界约束。

**参考答案**：逐步代入计算两帧外积，注意第二项须取共轭转置：

$$\begin{aligned}
\vec x_1\vec x_1^H&=\begin{bmatrix}
1&-\mathrm{j}\\\mathrm{j}&1
\end{bmatrix},\\
\vec x_2\vec x_2^H&=\begin{bmatrix}
1&\mathrm{j}\\-\mathrm{j}&1
\end{bmatrix}.
\end{aligned}$$

将两外积相加除以 $2$，非对角虚部正负抵消，得未中心化二阶矩 $\hat{\mathbf{R}}=\mathbf{I}$（满秩，秩为 $2$）。再算样本均值 $\bar{\vec x}=(\vec x_1+\vec x_2)/2=[1,0]^\top$，减去均值后两帧残差为 $[0,\mathrm{j}]^\top$ 与 $[0,-\mathrm{j}]^\top$，外积平均给出中心化协方差 $\hat{\mathbf{C}}_2=\operatorname{diag}(0,1)$（秩降为 $1$），满足精确秩一差 $\hat{\mathbf{R}}-\hat{\mathbf{C}}_2=\bar{\vec x}\bar{\vec x}^H$。

第一路信号在两帧里恒为 $1$，具备非零功率却无围绕均值的起伏，因此减均值操作直接抹去了该分量并降低矩阵秩。一般地，$L$ 个中心化残差之和恒为零，至多张成 $L-1$ 维子空间，故中心化样本协方差的秩恒不超过 $\min(M, L-1)$。

例如 $L=2$ 帧中心化后秩必 $\le 1$，不要把有限快拍减均值引发的代数降秩误判为空间中只剩一个物理声源。同时留意共轭细节：第二路能量来自 $\mathrm{j}\cdot\mathrm{j}^*=1$，误用普通转置会算出 $\mathrm{j}^2=-1$ 这一非物理负功率。

<a id="e16-03"></a>

#### E16-03：零残差是否意味着参数唯一

给定秩亏损线性方程组的系数矩阵与右端观测向量：

$$\mathbf{A}=\begin{bmatrix}1&1\\2&2\end{bmatrix},\qquad
\vec{b}=\begin{bmatrix}2\\4\end{bmatrix}.$$

写出复数域内满足 $\mathbf{A}\vec{x}=\vec{b}$ 的通解，求出其中二范数最小的解，并指出 `numpy.linalg.lstsq` 报告的有效秩。

**参考答案**：第二行恰为第一行的 $2$ 倍，两条方程等价于单一约束 $x_1+x_2=2$，复数域通解为 $\vec{x}(t)=[t,2-t]^\top$（$t\in\mathbb{C}$）。计算复向量二范数平方时须对每项取模平方，例如 $t=\mathrm{j}$ 时平方范数为 $|\mathrm{j}|^2+|2-\mathrm{j}|^2=6$，而不带共轭的 $t^2+(2-t)^2$ 会错成复数 $2-4\mathrm{j}$。

利用 $|2-t|^2=(2-t)(2-t^*)=4-2(t+t^*)+|t|^2$ 与 $t+t^*=2\operatorname{Re}t$，逐步展开并配方：

$$\begin{aligned}
\left\|\begin{bmatrix}t\\2-t\end{bmatrix}\right\|_2^2
&=|t|^2+|2-t|^2\\
&=|t|^2+\bigl(4-4\operatorname{Re}t+|t|^2\bigr)\\
&=2|t|^2-4\operatorname{Re}t+4\\
&=2\bigl(|t|^2-2\operatorname{Re}t+1\bigr)+2\\
&=2|t-1|^2+2.
\end{aligned}$$

由于 $|t-1|^2\geq 0$ 且仅在 $t=1$ 时取零，最小范数解唯一确定为 $\hat{\vec{x}}_{\min}=[1,1]^\top$，矩阵秩为 $1$。进一步核对奇异值：$\mathbf{A}^H\mathbf{A}=\begin{bmatrix}5&5\\5&5\end{bmatrix}$ 的迹为 $10$、行列式为 $0$，故特征值为 $10$ 与 $0$、精确奇异值为 $\sqrt{10}$ 与 $0$；双精度浮点 SVD 算出的 $10^{-16}$ 尾数经 `rcond` 截断后正确判秩为 $1$。

由此可见，“残差为零”只表明观测落在 $\mathbf{A}$ 的列空间内，并不保证参数可唯一辨识。即使沿同一行向量 $[1,1]$ 重复测量一百次，设计矩阵的秩仍为 $1$；唯有补充线性无关的新观测方向（如 $[1,-1]$），才能从数据本身解开参数耦合。

<a id="e16-04"></a>

#### E16-04：频谱相位加权能使空间噪声白化吗？

在固定频点上，设两通道零均值噪声的空间协方差矩阵为 $\mathbf{R}_{nn}=\operatorname{diag}(4,1)$（两通道量纲一致）。试构造一个对角空间白化矩阵 $\mathbf{W}$ 使白化后噪声协方差变为单位阵；若原坐标系下的目标导向矢量为 $\vec{a}=[1,1]^\top$，白化后应改用哪个导向矢量？再判断对两麦互功率谱做 GCC-PHAT 相位加权能否替代这一空间白化操作。

**参考答案**：第一通道噪声方差是第二通道的 $4$ 倍（标准差为 $2$ 倍），将第一通道幅度乘以 $1/2$、第二通道乘以 $1$ 即可拉平噪声功率：

$$\mathbf{W}=\begin{bmatrix}1/2&0\\0&1\end{bmatrix},\qquad
\mathbf{W}\mathbf{R}_{nn}\mathbf{W}^H
=\begin{bmatrix}(1/2)^2\!\times4&0\\0&1^2\!\times1\end{bmatrix}
=\mathbf{I},\qquad
\mathbf{W}\vec{a}=\begin{bmatrix}1/2\\1\end{bmatrix}.$$

拉平噪声特征值的同时，目标在两通道的相对幅度比也变为 $\tilde{\vec{a}}=\mathbf{W}\vec{a}=[1/2,1]^\top$。若对观测左乘 $\mathbf{W}$ 却沿用旧导向 $[1,1]^\top$，会引入人为模型失配；第 4 章 E04-11 已演示过，漏变导向矢量会使谱峰从 $0^\circ$ 真值偏至 $-4.8^\circ$，同步变换后才回到 $0^\circ$。

再看 GCC-PHAT 运算 $G_{12}(f)/|G_{12}(f)|$：它作用在**单一频点上一对通道的标量互功率谱**上。只要 $G_{12}(f)\neq 0$，除以其模值只把该复标量归一化到单位圆（例如 $X_1=2,X_2=1$ 的互谱为 $2$，归一化后变为 $1$），并未对快拍施加通道增益矩阵 $\mathbf{W}$。

更何况本题两路噪声互不相关，理论纯噪声互谱 $G_{n_1 n_2}(f)=0$，更无法反推出通道方差比 $4:1$。因此，GCC-PHAT 均衡的是宽带激励的**频域幅度谱起伏**，不要与消除通道间噪声差异的**空间噪声白化**混为一谈（复算见[跨章工程练习脚本](../codes/chapters/ch00/cross_chapter/exercises_engineering.py)中的 `E16-04`）。

<a id="e16-05"></a>

#### E16-05：奇异协方差中，把逆换成伪逆是否总能得到 MVDR？

考察下面这组半正定奇异协方差输入下的 MVDR 优化问题：

$$\mathbf{R}=\begin{bmatrix}0&0\\0&1\end{bmatrix},\qquad
\vec{a}=\begin{bmatrix}1\\1\end{bmatrix},\qquad
\min_{\vec{w}\,:\,\vec{w}^H\vec{a}=1}\ \vec{w}^H\mathbf{R}\vec{w}.$$

在该理想模型中，第一通道噪声功率为 $0$、第二通道为 $1$，目标在两通道的导向响应均为 $1$。此时 $\mathbf{R}$ 奇异，不再满足第 5 章式(5-9)的可逆前提。试分别求原约束真解、机械替换为 Moore–Penrose 伪逆的结果及正对角加载 $\varepsilon\to 0^+$ 的极限，并说明伪逆何时有效。

**参考答案**：

**第一步：直接求原约束真解。** 设 $\vec{w}=[w_1,w_2]^\top$，约束为 $w_1^*+w_2^*=1$，输出噪声功率为 $\vec{w}^H\mathbf{R}\vec{w}=|w_2|^2\geq 0$。取 $w_2=0,w_1=1$ 既满足约束又达到下界 $0$，因此唯一最优解是全靠无噪第一通道拾音的 $\vec{w}_*=[1,0]^\top$，最小噪声功率为 $0$。

**第二步：检验机械替换为 Moore–Penrose 伪逆。** 对角阵 $\mathbf{R}$ 的伪逆为 $\mathbf{R}^+=\operatorname{diag}(0,1)$。直接把式(5-9)中的 $\mathbf{R}^{-1}$ 换成 $\mathbf{R}^+$，算出

$$\vec{w}_+=\frac{\mathbf{R}^+\vec{a}}{\vec{a}^H\mathbf{R}^+\vec{a}}
=\begin{bmatrix}0\\1\end{bmatrix}.$$

此时分母为 $1$，代码既不报错也不出 `NaN`，且 $\vec{w}_+^H\vec{a}=1$ 成立，但原声场输出噪声功率却高达 $|1|^2=1$。原因在于 $\mathbf{R}^+$ 直接清零了零特征值对应的零空间方向，而恰恰是这个零噪声通道能以零代价承载目标信号。

**第三步：对照正对角加载 $\varepsilon\to 0^+$ 极限。** 按规范 N6 引入绝对加载 $\varepsilon>0$（部分文献亦记 $\delta$），加载矩阵 $\mathbf R_\varepsilon=\mathbf R+\varepsilon\mathbf I=\operatorname{diag}(\varepsilon,1+\varepsilon)$ 严格正定，代入式(5-9)得

$$\begin{aligned}
\vec{w}_\varepsilon
&=\frac{[1/\varepsilon,\ 1/(1+\varepsilon)]^\top}{1/\varepsilon+1/(1+\varepsilon)}\\
&=\frac{1}{1+2\varepsilon}\begin{bmatrix}1+\varepsilon\\\varepsilon\end{bmatrix}.
\end{aligned}$$

将各组权重统一代回原始噪声协方差 $\mathbf R$ 计算真实输出噪声功率 $\vec w_\varepsilon^H\mathbf R\vec w_\varepsilon=\varepsilon^2/(1+2\varepsilon)^2$，结果对照如下：

| 方法或加载量 | 第一权重 | 第二权重 | 原声场输出噪声功率 |
|---|---:|---:|---:|
| 机械替换为伪逆 | 0.000000 | 1.000000 | 1.000000 |
| $\varepsilon=1$ | 0.666667 | 0.333333 | 0.111111 |
| $\varepsilon=0.1$ | 0.916667 | 0.083333 | 0.006944 |
| $\varepsilon=0.01$ | 0.990196 | 0.009804 | 0.000096 |
| 直接解原约束问题 | 1.000000 | 0.000000 | 0.000000 |

顺着上表从上往下读：每行两权重之和均为 $1$，随正加载 $\varepsilon$ 从 $1$ 降至 $0.01$，权重平滑向第一通道集中，在 $\varepsilon\to 0^+$ 时连续收敛到真解 $[1,0]^\top$，与首行伪逆解 $[0,1]^\top$ 截然相反。

**何时伪逆才恰好有效？** 若固定 $\mathbf{R}=\operatorname{diag}(0,1)$ 而把目标导向改为 $\vec{a}=[0,1]^\top$（完全落在 $\mathbf{R}$ 的值域内），无失真约束强制 $w_2=1$、输出噪声功率恒为 $1$，此时归一化伪逆解 $[0,1]^\top$ 才成为最优解之一。

一般地，设 $\vec{a}_0$ 为目标导向在 $\mathbf{R}$ 零空间上的正交投影：只要 $\vec{a}_0\neq\vec{0}$，取 $\vec{a}_0/\|\vec{a}_0\|_2^2$ 即可零噪声通过目标；唯有 $\vec{a}_0=\vec{0}$ 时归一化伪逆才给出最优解。真实硬件麦克风均含热底噪，工程上应按底噪量级施加对角加载（复算见[空间模型练习脚本](../codes/chapters/ch00/cross_chapter/spatial_model_exercises.py)中的 `E16-05`）。

<a id="e16-06"></a>

#### E16-06：完整 FFT 的末格是接近采样率的正频率吗？

设 DFT 点数 $N=8$、采样率 $f_s=8\ \mathrm{kHz}$（前向 DFT 不乘 $1/N$，逆 DFT 乘 $1/N$）。列出完整双边 DFT 从 $k=0$ 到 $k=7$ 的有符号代表频率与实信号单边 FFT 保留的非负频率，再求余弦序列 $x[n]=\cos(2\pi n/8)$ 与交变序列 $z[n]=(-1)^n$（$n=0,\ldots,7$）的非零频谱位置与帕塞瓦尔（Parseval）能量。

**参考答案**：

**频率网格核对。** 频率分辨率间隔为 $f_s/N=1\ \mathrm{kHz}$。按式(16-1)的双边 `fftfreq` 规则，$k=0,\ldots,7$ 依次对应 $[0,1,2,3,-4,-3,-2,-1]\ \mathrm{kHz}$；按实信号单边 `rfftfreq` 规则，$k=0,\ldots,4$ 依次对应 $[0,1,2,3,4]\ \mathrm{kHz}$。

因此，末格 $k=7$ 的有符号物理频率是 $-1\ \mathrm{kHz}$：在整数采样时刻 $e^{+\mathrm{j}2\pi(7)n/8}=e^{-\mathrm{j}2\pi n/8}$ 相差整数倍采样率，两者等价，不要把 $k=7$ 误当成 $7\ \mathrm{kHz}$ 的高频分量。同理，$k=4$ 在双边谱记 $-4\ \mathrm{kHz}$、在单边谱记 $+4\ \mathrm{kHz}$，指代同一个奈奎斯特格点。

**复谱与能量核对。** 由欧拉公式把 $\cos(2\pi n/8)$ 拆为 $0.5(e^{+\mathrm{j}\pi n/4}+e^{-\mathrm{j}\pi n/4})$，8 点完整 DFT 仅在 $X[1]=X[7]=8/2=4$ 处非零；构造导向矢量时，$k=1$ 代入 $+1\ \mathrm{kHz}$，$k=7$ 代入 $-1\ \mathrm{kHz}$。交变序列 $(-1)^n=e^{\pm\mathrm{j}\pi n}$ 仅在奈奎斯特格点 $Z[4]=8$ 处非零。

按 Parseval 定理 $\sum_{n=0}^7|x[n]|^2=\frac{1}{8}\sum_{k=0}^7|X[k]|^2$ 验算总能量：余弦序列由 $k=1$ 与 $k=7$ 各贡献 $4^2/8=2$，合计 $4$；交变序列的奈奎斯特格点只存在一份 $8^2/8=8$。因此用单边谱算能量或逆变换时，内部频点（$1\leq k\leq N/2-1$）需计入负频共轭的双倍能量，而直流（$k=0$）与偶数长奈奎斯特（$k=N/2$）只计一次且虚部为零。

![图43 完整八点 DFT 的有符号频率与实谱单边频率](../figures/fig43_fft_frequencies.png)

对照图 43 的两个子图可以直观记住这一映射：横轴均为索引 $k$，纵轴为物理频率（kHz）。子图 (a) 展示完整 8 点 `fftfreq` 排列，$k=0$～$3$ 升至 $+3\ \mathrm{kHz}$，在 $k=4$ 处跳至 $-4\ \mathrm{kHz}$ 后回升到 $k=7$ 的 $-1\ \mathrm{kHz}$；子图 (b) 展示实信号 `rfftfreq` 单边排列，仅保留 $k=0$～$4$ 并将 $k=4$ 标为 $+4\ \mathrm{kHz}$。两幅图均在 $k=4$ 处用紫色空心菱形标出奈奎斯特格点（复算见[附录 A 配套实验脚本](../codes/chapters/appendix_a/appendix_a_experiments.py)）。

<a id="e16-07"></a>

#### E16-07：连续信号分块后，尾部能直接丢弃吗？

设离散输入序列为 $x=[1,2,3,4]$、两抽头因果 FIR 滤波器为 $h=[1,0.5]$，按每块新输入 $B=2$ 点分块流式处理。先求整段完整线性卷积，再对比正确的重叠相加法（Overlap-Add）与“每块直接做 2 点 FFT 乘积并拼接输出”的错误做法。

**参考答案**：整段直接做线性卷积的结果为 $[1,2.5,4,5.5,2]$（总长 $4+2-1=5$ 点）。若按块长 $B=2$ 切分，每块与长度 $L_h=2$ 的滤波器做线性卷积都会产生 $B+L_h-1=3$ 点输出，因此单块 FFT 长度至少取 $3$，且跨块重叠点必须累加，如下表所示：

| 输入块 | 本块长度 3 的线性卷积 | 放回全局时间轴 |
|---|---|---|
| $[1,2]$，从 $n=0$ 起 | $[1,2.5,1]$ | 放在 $n=0,1,2$ |
| $[3,4]$，从 $n=2$ 起 | $[3,5.5,2]$ | 放在 $n=2,3,4$ |

观察全局时刻 $n=2$：第一块的尾项 $1$ 与第二块的首项 $3$ 落在同一采样点，相加得 $1+3=4$，整段还原为 $[1,2.5,4,5.5,2]$。

对照两种常见失误：第一种不补零直接做 2 点循环卷积，两块算出 $[2,2.5]$ 与 $[5,5.5]$，拼接为 $[2,2.5,5,5.5]$，尾项绕回污染块首且 $n=4$ 丢失；第二种虽补零算出 3 点线性卷积却直接截断第 3 点，拼接成 $[1,2.5,3,5.5]$，漏加了上一块拖尾且同样丢失 $n=4$。可见“单块补足零”与“跨块累加拖尾”缺一不可。

![图44 分块线性卷积的重叠尾部与错误循环绕回](../figures/fig44_fft_block_boundary.png)

图 44 在 $16\ \mathrm{kHz}$ 脉冲音频上直观对比两种做法：横轴为时间（竖直虚线标出第一块右边界 $n=512$ 即 $32\ \mathrm{ms}$），纵轴为归一化波形幅度。两子图共用块长 $B=512$、稀疏 121 抽头滤波器（$h[0]=1, h[120]=0.6$）与位于 $n=500$（$31.25\ \mathrm{ms}$）的干脉冲。

子图 (a) 展示正确的重叠相加线性卷积：主脉冲落在 $n=500$，延迟 $120$ 点的衰减副脉冲平滑跨过块边界出现在下一块的 $n=620$（$38.75\ \mathrm{ms}$）。子图 (b) 展示未补零的 512 点循环卷积：超出块长的副脉冲按模 $512$ 折回至 $620-512=108$（$6.75\ \mathrm{ms}$），在主脉冲之前凭空造出“超前伪脉冲”。

下面三段配套[数学合成音频](../codes/chapters/ch00/research/05_exercises_and_audio.md)均为 $16\ \mathrm{kHz}$、$2\ \mathrm{s}$ 单声道，共同导出增益 $1$，含 $10$ 记幅度 $0.3$ 的脉冲，便于听辨正确拖尾与循环绕回的差异（试听前请调低音量）：

- [干脉冲](../codes/chapters/appendix_a/audio/math_block_dry.wav)
- [正确线性 FIR](../codes/chapters/appendix_a/audio/math_block_linear.wav)
- [错误逐块循环](../codes/chapters/appendix_a/audio/math_block_circular.wav)

实验脚本只读核验清单后读回 PCM16 样值：主脉冲量化值为 $9830/32768\approx 0.299988$，正确文件 $n=620$ 处的副脉冲与错误文件折回至 $n=108$ 处的伪脉冲均为 $5898/32768\approx 0.179993$（错误文件在真实延迟 $n=620$ 处读数为 $0$）。

<a id="e16-08"></a>

#### E16-08：SDW-MWF 的噪声权重趋大时一定归零吗？

固定目标协方差 $\mathbf{R}_{ss}=\operatorname{diag}(1,0)$ 与参考向量 $\vec{e}_r=[1,0]^\top$。分别考察奇异噪声协方差 $\mathbf{R}_{nn}=\operatorname{diag}(0,1)$ 与正定噪声协方差 $\mathbf{R}_{nn}=\mathbf{I}$，记 $\mathbf M_\mu=\mathbf R_{ss}+\mu\mathbf R_{nn}$，代入式(5-13) $\vec w_\mu=\mathbf M_\mu^{-1}\mathbf R_{ss}\vec e_r$，求 $\mu=1,10,10^6$ 时的权重及 $\mu\to\infty$ 极限。

**参考答案**：

**情形一：噪声协方差含零空间（$\mathbf{R}_{nn}=\operatorname{diag}(0,1)$）。** 对任意有限 $\mu>0$，总矩阵 $\mathbf M_\mu=\operatorname{diag}(1,\mu)$ 严格可逆。右端向量 $\mathbf{R}_{ss}\vec{e}_r=[1,0]^\top$ 左乘 $\mathbf M_\mu^{-1}=\operatorname{diag}(1,1/\mu)$ 后，无论 $\mu$ 取 $1$、$10$ 还是 $10^6$，权重恒为 $\vec{w}_\mu=[1,0]^\top$，极限仍为 $[1,0]^\top$。第一通道恰好位于噪声零空间内，调大 $\mu$ 对零噪声通道毫无约束力。

**情形二：噪声协方差严格正定（$\mathbf{R}_{nn}=\mathbf{I}$）。** 此时 $\mathbf M_\mu=\operatorname{diag}(1+\mu,\mu)$，解得 $\vec{w}_\mu=[1/(1+\mu),0]^\top$。当 $\mu=1,10,10^6$ 时，第一权重依次衰减为 $0.5$、约 $0.090909$ 与约 $9.99999\times10^{-7}$，随 $\mu\to\infty$ 严格归零。

严格正定的噪声协方差足以保证大噪声权重极限归零。每个有限 $\mu>0$ 下的总矩阵可逆，仍可能像情形一那样保留零噪声方向的目标分量（两种情形可用[附录 A 配套实验脚本](../codes/chapters/appendix_a/appendix_a_experiments.py)复算）。对特定目标，即使 $\mathbf R_{nn}$ 奇异，权重也可能归零。例如取 $\mathbf R_{ss}=\mathbf I$、$\mathbf R_{nn}=\operatorname{diag}(1,0)$，参考仍为第一通道，则 $\vec w_\mu=[1/(1+\mu),0]^\top\to\vec 0$。

<a id="e16-09"></a>

#### E16-09：绝对与相对对角加载在整体缩放后有何不同？

设两麦阵列（$M=2$）在某频点的空间协方差为 $\mathbf{R}=\operatorname{diag}(4,1)$，目标导向矢量为 $\vec{a}=[1,1]^\top$。按规范 N6 分别采用绝对加载 $\varepsilon=1$（亦记 $\delta=1$）与相对加载 $\alpha_{\mathrm{dl}}=0.4$（亦记 $\eta=0.4$），按第 5 章式(5-9)求 MVDR 权重与加载后矩阵的二范数条件数；随后将输入整体放大使协方差变为 $10\mathbf{R}=\operatorname{diag}(40,10)$，保持参数不变重新核算。

**参考答案**：

**第一步：初始协方差下的加载量与权重。** 初始通道平均功率为 $\bar{\sigma}^2=\operatorname{tr}(\mathbf{R})/M=(4+1)/2=2.5$，相对加载项 $\alpha_{\mathrm{dl}}\bar{\sigma}^2=0.4\times 2.5=1$，数值上与绝对加载 $\varepsilon=1$ 重合，均给出加载矩阵 $\mathbf{D}=\operatorname{diag}(5,2)$。

对任意正二阶对角阵 $\mathbf{D}=\operatorname{diag}(d_1,d_2)$，代入式(5-9)有 $\mathbf{D}^{-1}\vec{a}=[1/d_1,1/d_2]^\top$，归一化分母为 $(d_1+d_2)/(d_1 d_2)$，化简得 $\vec{w}=[d_2/(d_1+d_2),\ d_1/(d_1+d_2)]^\top$。代入 $d_1=5,d_2=2$ 得初始权重 $[2/7,5/7]^\top$，条件数 $\kappa_2(\mathbf{D})=5/2=2.5$。

**第二步：协方差整体乘 $10$ 后的分化。** 缩放后 $10\mathbf{R}=\operatorname{diag}(40,10)$ 的平均功率变为 $25$：固定绝对加载 $\varepsilon=1$ 只加常数 $1$，得 $\operatorname{diag}(41,11)$；固定无量纲相对加载 $\alpha_{\mathrm{dl}}=0.4$ 加载量同比放大为 $10$，得 $\operatorname{diag}(50,20)$：

| 情况 | 加载矩阵 $\mathbf{D}$ | MVDR 权重 $\vec{w}$ | $\kappa_2(\mathbf{D})$ |
|---|---|---|---:|
| 初始，两种参数 | $\operatorname{diag}(5,2)$ | $[2/7,5/7]^\top$ | $2.5$ |
| $10\mathbf{R}$，绝对 $\varepsilon=1$ | $\operatorname{diag}(41,11)$ | $[11/52,41/52]^\top$ | $41/11\approx3.7273$ |
| $10\mathbf{R}$，相对 $\alpha_{\mathrm{dl}}=0.4$ | $\operatorname{diag}(50,20)$ | $[2/7,5/7]^\top$ | $2.5$ |

对比第二、三行：当电平放大使 $\mathbf{R}$ 整体乘 $10$ 时，相对加载矩阵整体放大 $10$ 倍，公因子在式(5-9)分子分母约去，权重 $[2/7,5/7]^\top$ 与条件数 $2.5$ 完全不变；而固定绝对加载被大能量稀释，条件数升至约 $3.7273$，权重偏至 $[11/52,41/52]^\top$。

工程选型上，已完成声压标定、需锚定传感器热底噪的硬件宜用同量纲绝对加载；面对说话人音量大幅起伏的未标定流式音频，则常选无量纲相对加载并配微小正底限，防止静音帧 $\mathbf{R}=\mathbf{0}$ 时失效。

<a id="e16-10"></a>

#### E16-10：复数最小二乘残差正交于谁？

给定单列复设计矩阵 $\mathbf{A}=[1,\mathrm{j}]^\top$ 与观测向量 $\vec{b}=[1,1]^\top$，未知参数 $x\in\mathbb{C}$ 为复标量。记残差向量为 $\vec{r}=\mathbf{A}x-\vec{b}$，求普通最小二乘解 $\hat{x}$、残差二范数平方 $\|\hat{\vec{r}}\|_2^2$ 及内积 $\mathbf{A}^H\hat{\vec{r}}$；并检验若把共轭转置 $\mathbf{A}^H$ 误写为普通转置 $\mathbf{A}^\top$ 会发生什么。

**参考答案**：先取共轭转置 $\mathbf{A}^H=[1,-\mathrm{j}]$，算得正规方程左端 $\mathbf{A}^H\mathbf{A}=1+(-\mathrm{j})\mathrm{j}=2$、右端 $\mathbf{A}^H\vec{b}=1-\mathrm{j}$，解出 $\hat{x}=(1-\mathrm{j})/2$。代回拟合值 $\mathbf A\hat x=0.5[1-\mathrm{j},1+\mathrm{j}]^\top$，减去 $\vec b=[1,1]^\top$ 得最优残差与平方范数：

$$\begin{gathered}
\hat{\vec r}=\frac{1}{2}\begin{bmatrix}
-1-\mathrm{j}\\-1+\mathrm{j}
\end{bmatrix},\\
\|\hat{\vec r}\|_2^2=\frac{1}{2}+\frac{1}{2}=1.
\end{gathered}$$

验算复欧氏内积 $\mathbf A^H\hat{\vec r}$：首项 $(-1-\mathrm{j})/2$ 加次项 $(-\mathrm{j})(-1+\mathrm{j})/2=(1+\mathrm{j})/2$，实部与虚部同时抵消为 $0$，残差与设计列严格正交。若代码误用普通转置 $\mathbf{A}^\top$，分母算出 $\mathbf{A}^\top\mathbf{A}=1^2+\mathrm{j}^2=0$，满列秩向量反而触发除零异常（复算见[附录 A 配套实验脚本](../codes/chapters/appendix_a/appendix_a_experiments.py)中的 `E16-10`）。

<a id="e16-11"></a>

#### E16-11：数值判秩截断与 ridge 是否是同一种操作？

给定病态对角矩阵 $\mathbf{A}=\operatorname{diag}(1,10^{-8})$ 与右端观测 $\vec{b}=[1,10^{-8}]^\top$（数学精确解为 $[1,1]^\top$）。先分别传入显式阈值 `rcond=1e-10` 与 `rcond=1e-6` 调用 `numpy.linalg.lstsq`，记录数值秩与真实残差；再按式(16-3)计算 $\delta=10^{-16}$ 时的岭正则（Ridge）解析解并对比。

**参考答案**：

**第一步：对比两种 `rcond` 门限下的硬截断。** $\mathbf{A}$ 的奇异值为 $\sigma_1=1$ 与 $\sigma_2=10^{-8}$。设 `rcond=1e-10` 时两奇异值均保留，判秩为 $2$，返回精确解 $[1,1]^\top$ 且残差为零；设 `rcond=1e-6` 时 $\sigma_2<10^{-6}$ 被硬置零，判秩降为 $1$，返回截断解 $[1,0]^\top$，真实残差为 $[0,-10^{-8}]^\top$（二范数 $10^{-8}$）。

注意接口行为：因行数 $m=2$ 不大于列数 $p=2$，两次调用返回的 `residuals` 字段均为空数组，即便第二次存在 $10^{-8}$ 的真实残差也不例外。工程代码须显式计算 $\|\mathbf{A}\hat{\vec{x}}-\vec{b}\|_2$。

**第二步：对比 $\delta=10^{-16}$ 的 Ridge 软收缩。** 代入式(16-3)的两条解耦方程 $(1+\delta)x_1=1$ 与 $(10^{-16}+\delta)x_2=10^{-16}$，精确解为 $\hat{\vec{x}}_\delta=[1/(1+10^{-16}),\ 1/2]^\top$（双精度浮点下首项舍入为 $1.0$）。

在弱方向上恰有 $\delta=\sigma_2^2=10^{-16}$，软收缩因子 $\frac{\sigma_2^2}{\sigma_2^2+\delta}=\frac{1}{2}$ 将第二分量平滑减半，而非像 TSVD 那样直接清零，其残差满足 $\mathbf A^H\hat{\vec r}_\delta=-\delta\hat{\vec x}_\delta$。无量纲比值 `rcond` 与同量纲惩罚系数 $\delta$ 求解的是不同的数学问题。

<a id="e16-12"></a>

#### E16-12：复相关漏共轭会把真正的延迟峰抵消吗？

设同起点（$n=0$）的两段复数短序列为 $x_2=[1,\mathrm{j},0]$、$x_1=[0,1,\mathrm{j}]$（区间外为零，第 1 路严格等于第 2 路延迟 $1$ 个采样点）。按式(16-2)逐点计算 $q=-2,-1,0,1,2$ 处的正确复互相关 $R_{12}[q]$ 与交换顺序后的 $R_{21}[q]$，再观察若漏掉第二路复共轭会发生什么。

**参考答案**：按式(16-2) $R_{12}[q]=\sum_n x_1[n]x_2^*[n-q]$ 逐点代入：$q=-2,-1$ 无重叠非零项为 $0$；$q=0$ 仅有 $n=1$ 处的 $1\times\mathrm{j}^*=-\mathrm{j}$；$q=1$ 两点对齐给出 $1\times 1^*+\mathrm{j}\times\mathrm{j}^*=2$；$q=2$ 仅有 $n=2$ 处的 $\mathrm{j}\times 1^*=\mathrm{j}$。

五个滞后点依次为 $[0,0,-\mathrm{j},2,\mathrm{j}]$，模长主峰落在真实延迟 $q=+1$。作下标代换 $m=n-q$ 可证 $R_{21}[q]=R_{12}^*[-q]$，交换输入后五点变为 $[-\mathrm{j},2,\mathrm{j},0,0]$，主峰移至 $q=-1$ 且伴随复共轭翻转。

若漏掉共轭号、误算成 $\sum_n x_1[n]x_2[n-q]$，在真实对齐点 $q=1$ 处两项乘积变成 $1\times 1+\mathrm{j}\times\mathrm{j}=1-1=0$，五点塌缩为 $[0,0,\mathrm{j},0,\mathrm{j}]$，真正的对齐主峰因实虚部抵消而彻底归零。

<a id="e16-13"></a>

#### E16-13：eigh 返回有限特征值能证明输入是协方差吗？

向 NumPy 的厄米特征分解函数 `numpy.linalg.eigh` 分别传入二阶上三角非对称实矩阵 $\mathbf A$（首行 $[1,100]$、次行 $[0,2]$，先后指定 `UPLO='L'` 与 `UPLO='U'`）以及对角线带虚部的二阶对角阵 $\mathbf D$（对角元为 $1+5\mathrm{j}$ 与 $2-3\mathrm{j}$）。读取返回的特征值对角阵 $\boldsymbol\Lambda$ 与特征向量矩阵 $\mathbf E$，直接用**原始输入矩阵**核算特征方程残差 $\|\mathbf A\mathbf E-\mathbf E\boldsymbol\Lambda\|_F$。

**参考答案**：对 $\mathbf{A}$ 指定默认下三角 `UPLO='L'` 时，`eigh` 无视上三角的 $100$，把它当成 $\operatorname{diag}(1,2)$ 返回特征值 $(1,2)$ 与 $\mathbf{E}=\mathbf{I}$，代回原矩阵检验得 $\|\mathbf A-\operatorname{diag}(1,2)\|_F=100$。

改用上三角 `UPLO='U'` 时，`eigh` 把左下角镜像补成 $100$，解特征方程 $(1-\lambda)(2-\lambda)-10000=0$ 返回 $1.5\pm\sqrt{10000.25}$（约 $-98.50125$ 与 $101.50125$），因酉阵右乘保持 Frobenius 范数，相对原输入 $\mathbf A$ 的残差仍高达 $100$。对复对角阵 $\mathbf D$，`eigh` 抹去对角线虚部返回 $(1,2)$，残差范数为 $\sqrt{5^2+(-3)^2}=\sqrt{34}\approx 5.831$。

按 [NumPy `eigh` 官方文档](https://numpy.org/doc/stable/reference/generated/numpy.linalg.eigh.html)，`eigh` 仅读取 `UPLO` 选定的三角并忽略主对角线虚部。对估计互谱矩阵求分解前，应先按尺度与容差核验 $\|\hat{\mathbf{R}}-\hat{\mathbf{R}}^H\|_F$，再求谱并检验半正定性。

<a id="e16-14"></a>

#### E16-14：已知对角噪声协方差怎样改变最小二乘与双通道音频输出？

（1）**单快拍解析对角加权模型**：本题承接[第 1 章 E01-03](01_problem-definition.md#e01-03)，推广到矩阵 GLS 正交性与音频实算验证。在线性模型 $\vec{b}=\mathbf{A}x_*+\vec{n}$ 中，设 $\mathbf{A}=[1,1]^\top$、零均值噪声已知对角协方差 $\mathbf{C}=\operatorname{diag}(1,4)$。在单次读数 $\vec{b}=[0,2]^\top$ 上对比 OLS 与 WLS/GLS 估计值及残差正交性，并用配方证明权重 $(4/5,1/5)$ 在全体无偏线性估计中方差最小。

（2）**双通道合成音频实算验证**：构造共享同一目标源的双通道观测 $x_1[n]=s[n]+n_1[n]$、$x_2[n]=s[n]+n_2[n]$，采样率 $16000\ \mathrm{Hz}$、总长 $32000$ 点（$2.0\ \mathrm{s}$），两端斜坡包络 $e[n]=\min(1,n/640,(31999-n)/640)$：

$$\begin{aligned}
s[n]&=0.2e[n]\cos(2\pi\cdot 700n/16000),\\
n_1[n]&=0.03e[n]\cos(2\pi\cdot 3500n/16000),\\
n_2[n]&=0.06e[n]\cos(2\pi\cdot 4000n/16000).
\end{aligned}$$

在稳定内窗 $\mathcal{W}=\{1600,\ldots,30399\}$（长 $N_{\mathcal{W}}=28800$ 点即 $1.8\ \mathrm{s}$）内，对比 OLS $(1/2,1/2)$、GLS $(4/5,1/5)$ 与反权 $(1/5,4/5)$ 的解析均方误差与导出 PCM16 实际读回误差。

**参考答案**：

**第一步：解析 WLS 正交度量与 Gauss–Markov 最小方差证明。** 对 $\vec{b}=[0,2]^\top$，OLS 等权平均给出 $\hat{x}_{\mathrm{OLS}}=1$。在 WLS 中代入 $\mathbf{C}^{-1}=\operatorname{diag}(1,1/4)$，先分别算出标量分母与分子：

$$\begin{aligned}
\mathbf{A}^H\mathbf{C}^{-1}\mathbf{A}
&=[1,1]\begin{bmatrix}1&0\\0&1/4\end{bmatrix}\begin{bmatrix}1\\1\end{bmatrix}
=1+\frac{1}{4}=\frac{5}{4},\\
\mathbf{A}^H\mathbf{C}^{-1}\vec{b}
&=1\cdot 0+\frac{1}{4}\cdot 2=\frac{1}{2},
\end{aligned}$$

两式相除得 $\hat{x}_{\mathrm{WLS}}=(1/2)/(5/4)=2/5$；对一般观测 $\vec{b}=[b_1,b_2]^\top$ 则为 $\hat{x}_{\mathrm{WLS}}=\frac{4}{5}(b_1+\frac{1}{4}b_2)=\frac{4}{5}b_1+\frac{1}{5}b_2$，向更安静的第一通道倾斜。

此时 WLS 残差为 $\hat{\vec r}_{\mathrm{WLS}}=\mathbf{A}\hat{x}_{\mathrm{WLS}}-\vec{b}=[2/5,-8/5]^\top$，在加权内积下有 $\mathbf{A}^H\mathbf{C}^{-1}\hat{\vec r}_{\mathrm{WLS}}=\frac{2}{5}-\frac{2}{5}=0$，加权代价为 $\frac{4}{25}+\frac{16}{25}=\frac{4}{5}$；而在普通欧氏内积下为 $-6/5$。相比之下，OLS 残差 $[1,-1]^\top$ 的加权代价更高，为 $1+\frac{1}{4}=\frac{5}{4}$。

任意无偏复线性估计可写为 $\hat{x}(t)=t b_1+(1-t)b_2$（$t\in\mathbb{C}$）。利用 $|1-t|^2=1-2\operatorname{Re}t+|t|^2$ 展开其总体方差并提取公因子 $5$ 完成配方：

$$\begin{aligned}
V(t)&=|t|^2\cdot 1+|1-t|^2\cdot 4\\
&=|t|^2+4\bigl(1-2\operatorname{Re}t+|t|^2\bigr)\\
&=5|t|^2-8\operatorname{Re}t+4\\
&=5\!\left(|t|^2-\frac{8}{5}\operatorname{Re}t+\frac{16}{25}\right)+\left(4-\frac{16}{5}\right)\\
&=5\!\left|t-\frac{4}{5}\right|^2+\frac{4}{5}.
\end{aligned}$$

因平方项非负且仅在 $t=4/5$ 时为零，WLS 权重 $(4/5,1/5)$ 唯一取得最小总体方差 $4/5$，而 OLS（$t=1/2$）的方差为 $5/4$。

**第二步：双通道稳态窗解析误差与 PCM16 读回对照。** 在 $N_{\mathcal{W}}=28800$ 点稳态内窗中，$700$、$3500$ 与 $4000\ \mathrm{Hz}$ 恰含整数个周期且两两离散正交：目标功率 $P_s=0.2^2/2=0.02$，两路干扰功率分别为 $P_{n_1}=0.03^2/2=0.00045$ 与 $P_{n_2}=0.06^2/2=0.0018$（功率比 $1:4$）。在线性组合 $y[n]=w_1 x_1[n]+w_2 x_2[n]$（$w_1+w_2=1$）下，定义窗口 MSE 与无量纲 NMSE：

$$\begin{aligned}
\mathrm{MSE}_{\mathcal{W}}
&=\frac{1}{N_{\mathcal{W}}}\sum_{n\in\mathcal{W}}|y[n]-s[n]|^2,\\
\mathrm{NMSE}_{\mathcal{W}}
&=\frac{\sum_{n\in\mathcal{W}}|y[n]-s[n]|^2}
{\sum_{n\in\mathcal{W}}|s[n]|^2}.
\end{aligned}\tag{16-4}$$

因目标相减抵消且两干扰频正交，解析 MSE 精确等于 $w_1^2 P_{n_1}+w_2^2 P_{n_2}$。五段 $16\ \mathrm{kHz}$ 合成音频（共同导出增益 $1$，完整参数与整数误差账本见[独立清单](../codes/chapters/appendix_a/weighted_audio/MANIFEST.json)）的解析与读回对照如下：

| 权重方案 | 误差均方逐项分解 | 解析 MSE | 实际 PCM MSE | 解析 NMSE | 实际 PCM NMSE |
|---|---|---:|---:|---:|---:|
| OLS $(1/2,1/2)$ | $0.25(0.00045)+0.25(0.0018)$ | $5.6250\times 10^{-4}$ | $5.6250\times 10^{-4}$ | 0.028125 | 0.028125 |
| GLS $(4/5,1/5)$ | $0.64(0.00045)+0.04(0.0018)$ | $3.6000\times 10^{-4}$ | $3.5997\times 10^{-4}$ | 0.018000 | 0.017998 |
| 反权 $(1/5,4/5)$ | $0.04(0.00045)+0.64(0.0018)$ | $1.1700\times 10^{-3}$ | $1.1700\times 10^{-3}$ | 0.058500 | 0.058497 |

GLS 把高噪第 2 路的平方权重压低至 $0.04$，使 NMSE 从 OLS 的 $0.028125$ 降至 $0.018000$；反权把大权重压在高噪通道上，NMSE 恶化到 $0.058500$。这说明降噪收益源于**权重与真实噪声协方差匹配**，而非“不等权”本身；PCM16 读回的极微尾数差异来自 16 位定点舍入，不改变三者排序。

![图60 不等噪声方差通道下的线性加权对比（OLS vs GLS）](../figures/fig60_weighted_noise.png)

图 60 将解析计算与实际 PCM16 读回误差并排呈现：左子图 (a) 展示三种无失真方案的通道权重分配（每组两柱之和均为 $1$）；右子图 (b) 以绿色柱绘制稳态解析均方误差 $\mathrm{MSE}\times 10^{-4}$（依次为 $5.63$、$3.60$、$11.7$），叠加的白色菱形标记实际 PCM 读回值，两者高度重合。因参考干声功率 $P_s=0.02=1/50$，绝对 MSE 恰为 NMSE 的 $1/50$。五段试听音频如下（双通道输入左为 $x_1$、右为 $x_2$，试听前请调低音量）：

- [目标参考](../codes/chapters/appendix_a/weighted_audio/weighted_target.wav)
- [双通道输入](../codes/chapters/appendix_a/weighted_audio/weighted_array.wav)
- [OLS 输出](../codes/chapters/appendix_a/weighted_audio/weighted_ols.wav)
- [GLS 输出](../codes/chapters/appendix_a/weighted_audio/weighted_gls.wav)
- [反权输出](../codes/chapters/appendix_a/weighted_audio/weighted_reversed.wav)

复算与只读资产校验分别运行 `appendix_a_experiments` 与 `.venv/bin/python -m codes.chapters.appendix_a.examples.generate_weighted_audio --check`，核心合成逻辑见[加权噪声合成核心模块](../codes/chapters/appendix_a/core/weighted_audio.py)。遇到通道间噪声相关的场景，则转入下一题的矩阵白化框架。

<a id="e16-15"></a>

#### E16-15：相关噪声为什么会产生负权重，白化后还须改变什么？

设两通道观测共享同一个未知确定性标量 $x_*$，线性模型为 $\vec{b}=\vec{a}x_*+\vec{n}$，其中 $\mathbf{A}=\vec{a}=[1,1]^\top$，零均值噪声 $\vec{n}$ 的真实空间协方差矩阵已知为

$$\mathbf{C}=\begin{bmatrix}1&3/2\\3/2&4\end{bmatrix}.$$

两通道噪声相关系数高达 $(3/2)/\sqrt{1\times 4}=3/4$；顺序主子式 $1>0$ 且行列式 $4-9/4=7/4>0$，故 $\mathbf{C}$ 严格正定并存在可逆 Cholesky 分解（无需高斯分布假设）。求线性无偏估计 $\hat{x}=\vec{h}^H\vec{b}$ 的最小方差权重，与 OLS 及对角加权对比；再用显式 Cholesky 白化复算，并检验漏变设计矩阵造成的偏差。

**参考答案**：

**第一步：保留非对角相关项，手算完整 GLS 权重。** 无偏条件要求 $\vec{h}^H\vec{a}=1$。记 $q_c=\vec a^H\mathbf C^{-1}\vec a$，由 §16.3.2 的 GLS 闭式解知最优权重为 $\vec h=\mathbf C^{-1}\vec a/q_c$。先由二阶伴随公式写出逆矩阵：

$$\mathbf{C}^{-1}=\frac{4}{7}
\begin{bmatrix}4&-3/2\\-3/2&1\end{bmatrix}.\tag{16-5}$$

右乘 $\vec{a}=[1,1]^\top$ 得 $\mathbf{C}^{-1}\vec{a}=[10/7,-2/7]^\top$，归一化分母 $\vec{a}^H\mathbf{C}^{-1}\vec{a}=10/7-2/7=8/7$，两者相除得到最优权重 $\vec{h}=[5/4,-1/4]^\top$。第二通道权重取负值 $-1/4$，而两权重之和 $5/4-1/4=1$ 依然保持目标无失真通过。

为何负权重反而能降噪？按线性最小均方投影把 $n_2$ 投影到 $n_1$ 上，投影系数为 $\frac{\mathbb{E}[n_2 n_1^*]}{\mathbb{E}[|n_1|^2]}=\frac{C_{21}}{C_{11}}=\frac{3/2}{1}=\frac{3}{2}$，从而将第二路噪声正交分解为 $n_2=(3/2)n_1+\xi$，其中残差 $\xi=n_2-(3/2)n_1$ 满足 $\mathbb{E}[\xi n_1^*]=C_{21}-\frac{3}{2}C_{11}=0$、残差功率 $\mathbb{E}[|\xi|^2]=4-9/4=7/4$。代入输出噪声得 $(5/4)n_1-(1/4)n_2=(7/8)n_1-(1/4)\xi$，部分共模相关噪声被相减抵消，总功率仅剩 $(7/8)^2(1)+(1/4)^2(7/4)=7/8$。这表明线性滤波权重可取负值或大于 $1$，不能套用 $[0,1]$ 掩码直觉。

**第二步：在同一真实协方差 $\mathbf{C}$ 下横向核算方差。** 对任意无偏权重 $\vec{h}$，误差为 $\vec{h}^H\vec{n}$，真实总体方差必须统一用完整 $\vec{h}^H\mathbf{C}\vec{h}$ 评估：

| 方案 | 原观测的有效权重 | 目标响应 | 真实误差方差 |
|---|---|---:|---:|
| OLS | $[1/2,1/2]^\top$ | 1 | $2$ |
| 只使用对角方差 | $[4/5,1/5]^\top$ | 1 | $32/25=1.28$ |
| 完整协方差 GLS | $[5/4,-1/4]^\top$ | 1 | $7/8=0.875$ |

逐行核对第四列二次型：OLS 为 $0.25(1)+0.25(4)+2(0.25)(1.5)=2$；只看对角方差为 $(16+4+12)/25=1.28$；完整 GLS 虽使自身功率和升至 $29/16$，但异号权重带来负交叉功率 $-15/16$，总方差降至 $14/16=0.875$。

**第三步：复数域配方证明全局唯一最优。** 令 $\vec{h}=[t,1-t]^\top$（$t\in\mathbb{C}$），代入真实误差方差 $V(t)=|t|^2+4|1-t|^2+3\operatorname{Re}\{t^*(1-t)\}$。将第二项展开为 $4(1-2\operatorname{Re}t+|t|^2)$，并利用 $\operatorname{Re}(t^*)=\operatorname{Re}t$ 把第三项化为 $3(\operatorname{Re}t-|t|^2)$，再合并同类项并提取公因子 $2$ 配方：

$$\begin{aligned}
V(t)&=|t|^2+4\bigl(1-2\operatorname{Re}t+|t|^2\bigr)+3\bigl(\operatorname{Re}t-|t|^2\bigr)\\
&=2|t|^2-5\operatorname{Re}t+4\\
&=2\!\left(|t|^2-\frac{5}{2}\operatorname{Re}t+\frac{25}{16}\right)+\left(4-\frac{25}{8}\right)\\
&=2\!\left|t-\frac{5}{4}\right|^2+\frac{7}{8}.
\end{aligned}\tag{16-6}$$

由于 $2|t-5/4|^2\geq 0$ 且仅在 $t=5/4$ 时取零，$[5/4,-1/4]^\top$ 唯一达到全体复线性无偏估计器的最低方差 $7/8$。

**第四步：用 Cholesky 白化路线复算。** 设下三角因子 $\mathbf{L}=\begin{bmatrix}l_{11}&0\\l_{21}&l_{22}\end{bmatrix}$（$l_{11},l_{22}>0$），由 $\mathbf{L}\mathbf{L}^H=\mathbf{C}$ 逐元求解：左上角 $l_{11}^2=1$ 得 $l_{11}=1$，左下角 $l_{21}l_{11}=3/2$ 得 $l_{21}=3/2$，右下角 $l_{21}^2+l_{22}^2=4$ 得 $l_{22}=\sqrt{4-9/4}=\sqrt{7}/2$。

再对二阶下三角阵 $\mathbf{L}$（$\det\mathbf{L}=\sqrt{7}/2$）求逆，得到白化矩阵 $\mathbf{W}=\mathbf{L}^{-1}$：

$$\begin{aligned}
\mathbf{L}&=\begin{bmatrix}1&0\\3/2&\sqrt{7}/2\end{bmatrix},\\
\mathbf W&=\frac{2}{\sqrt{7}}\begin{bmatrix}
\sqrt{7}/2&0\\-3/2&1
\end{bmatrix}
=\frac{1}{\sqrt{7}}\begin{bmatrix}
\sqrt{7}&0\\-3&2
\end{bmatrix}.
\end{aligned}\tag{16-7}$$

下三角阵 $\mathbf{W}$ 虽非厄米阵，但满足 $\mathbf{W}\mathbf{C}\mathbf{W}^H=\mathbf{I}$。将设计列与观测同步左乘 $\mathbf{W}$ 得白化模型 $\vec{b}'=\vec{a}'x_*+\vec{n}'$，其中 $\mathbb{E}[\vec{n}'\vec{n}'^H]=\mathbf{I}$（与 [LAPACK 广义线性模型文档](https://netlib.org/lapack/lug/node28.html)一致），白化设计列为 $\vec{a}'=\mathbf{W}\vec{a}=\frac{1}{\sqrt{7}}[\sqrt{7},\,-3+2]^\top=[1,\,-1/\sqrt{7}]^\top$。

在白化空间解普通最小二乘：算得 $\vec{a}'^H\vec{a}'=1+1/7=8/7$，白化权重 $\vec h'=\vec a'/(8/7)=[7/8,\,-\sqrt{7}/8]^\top$。再由 $\mathbf{W}^H$ 折算回原坐标：

$$\mathbf{W}^H\vec{h}'
=\frac{1}{\sqrt{7}}\begin{bmatrix}\sqrt{7}&-3\\0&2\end{bmatrix}
\begin{bmatrix}7/8\\-\sqrt{7}/8\end{bmatrix}
=\begin{bmatrix}7/8+3/8\\-2/8\end{bmatrix}
=\begin{bmatrix}5/4\\-1/4\end{bmatrix},$$

与第一步的直接 GLS 解完全一致。

**第五步：检验“只白化观测、漏变设计矩阵”的有偏衰减。** 若把观测换成 $\mathbf{W}\vec{b}$ 却沿用旧设计列 $[1,1]^\top$ 做等权平均 $\vec{h}'_{\mathrm{wrong}}=[1/2,1/2]^\top$，折算回原坐标的权重 $\vec h_{\mathrm{wrong}}=\mathbf W^H[1/2,1/2]^\top=[(1-3/\sqrt{7})/2,\ 1/\sqrt{7}]^\top$，真实目标响应跌落为

$$\begin{aligned}
H_{\mathrm{wrong}}&=\vec{h}_{\mathrm{wrong}}^H\vec{a},\\
&=\frac{1-1/\sqrt{7}}{2},\\
&\approx0.3110177635.
\end{aligned}\tag{16-8}$$

此时程序无任何报错，噪声确实被白化，但目标幅度被静默衰减近七成。代入单次读数 $\vec{b}=[0,2]^\top$，OLS、对角加权与完整 GLS 分别输出 $1$、$2/5$ 与 $-1/2$（$-1/2$ 为带噪参数估计值），而漏变设计列的错误链路给出 $2/\sqrt{7}\approx 0.7559$。

完整复算见[附录 A 配套实验脚本](../codes/chapters/appendix_a/appendix_a_experiments.py)中的 `correlated_gls_demo()`。实测阵列中若协方差或通道增益存在误差，过大的正负相消权重会放大失配，这正是第 5 章需配合对角加载约束白噪声增益的物理原因。

---

> 📄 本篇信息：配图 4 张（图43、图44、图60、图177） ｜ [回首页](00_overview.md)
