# 数值核验陷阱与前沿专题源码手册（第 0、12～15 章）

🌐 **简体中文** ｜ [English](../research_en/06_frontier_and_verification.md)

本手册集中收录教程两端最容易引发跨库偏差的工程契约：第一部分梳理**第 0 章与附录 A** 的底层数值核验陷阱（复共轭、厄米强制、`rfft` 能量缩放、对数域防下溢、条件数与角卷绕），第二至五部分完整覆盖**第 12～15 章四篇前沿扩展专题**的上游源码接口、坐标与流式缓存规范及实跑审计边界。

> **适用范围与复现提示**：本手册采用与[研究手册入口](README.md)一致的四级证据徽章（`[已实跑核验]`、`[源码静态核查]`、`[原理与文献索引]`、`[外部数据与硬件]`）。全部上游项目的完整固定提交号与许可清单见 [SOURCES.lock.json](../SOURCES.lock.json) 与 [THIRD_PARTY.md](../THIRD_PARTY.md)；第 13 章工业设备网络协议的完整部署细节同时衔接[工业部署手册 §5](03_industrial_deployment.md#distributed-network-deployment)。

## 本篇导航与章节映射

| 分部 | 对应正文 | 核心覆盖对象与核验重点 |
|---|---|---|
| [第一部分 · 第 0 章数值核验陷阱](#ch00-verification) | 第 0 章、附录 A | 厄米对称强制、跨库时间相位符号、`rfft` 端点缩放、对数防下溢、Cholesky/Woodbury 条件数与角卷绕 |
| [第二部分 · 第 12 章声学成像](#ch12-imaging) | 第 12 章（扩展专题Ⅰ） | `Acoular` 21 项限定契约实跑、Chardon `damas.py` 9 项契约、风洞频带与校准接口边界 |
| [第三部分 · 第 13 章分布式阵列](#ch13-distributed) | 第 13 章（扩展专题Ⅱ） | `WOLA_DANSE1.m` 时序契约、`TI-DANSE`/`GEVD-DANSE`/`DASF`、`paderwasn` DWACD、RTP/RFC 7273/Dante |
| [第四部分 · 第 14 章空间与可穿戴阵列](#ch14-wearable) | 第 14 章（扩展专题Ⅲ） | `ACN/SN3D/FuMa` 坐标映射、`spharpy`/`sofar`/`spaudiopy`/`sc-wind-noise-generator` 与 `StreamGTCRN` 三组流式缓存 |
| [第五部分 · 第 15 章条件目标提取与日志](#ch15-tse) | 第 15 章（扩展专题Ⅳ） | 线索接口、流式引擎与日志评分契约：`wesep`、`SpeakerBeam`、`DiCoW` v1、`GSS` 与 `MeetEval` |

---

<a id="ch00-verification"></a>

## 第一部分 · 第 0 章：数值核验与工程约定陷阱

对应[第 0 章](../../../../chapters/00_math-foundations.md)与[附录 A §16.3.4](../../../../chapters/16_appendix-symbols-math.md#sec-16-3-4)。将阵列公式写成代码时，大多数“方向反了”“能量差一倍”或“矩阵突然非正定”的问题，都源于科学计算库的隐含默认行为。本部分逐一拆解五类高频陷阱，并指向本仓库可一键复算的纯 NumPy 校验入口：

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --list
.venv/bin/python -m codes.chapters.appendix_a.appendix_a_experiments
```

### 1.1 厄米对称性强制与特征求解默认行为

`[已实跑核验]` 空间协方差矩阵 $\mathbf R$ 在理论上满足厄米对称 $\mathbf R = \mathbf R^H$ 且半正定 $\mathbf R \succeq \mathbf 0$，但在有限精度迭代或索引写错时极易产生非对称偏差。

- **`np.linalg.eigh` 只读取半三角**：`np.linalg.eigh(A, UPLO='L')` 默认仅读取下三角，并直接忽略主对角线虚部；即便上三角填有明显错误数值也不会报错。调用 `eigh` 前应按矩阵尺度核查厄米误差 $\|\hat{\mathbf R} - \hat{\mathbf R}^H\|_F / \max(\|\hat{\mathbf R}\|_F, 1)$，再检验最小特征值符号，见 [E16-13](../../../../chapters/16_appendix-symbols-math.md#e16-13)。
- **Woodbury 与 RLS 递推后的数值漂移**：在线 WPE（第 7 章）与自适应波束反复执行秩一求逆更新后，舍入误差会累积反厄米分量，最终导致 Cholesky 分解失败。工程实现应在每帧或固定周期执行显式厄米化 $\mathbf P \leftarrow \frac{1}{2}(\mathbf P + \mathbf P^H)$，见 [E00-08](../../../../chapters/00_math-foundations.md#e00-08)。
- **未中心化二阶矩与样本协方差**：[E16-02](../../../../chapters/16_appendix-symbols-math.md#e16-02) 表明，按同一分母 $L$ 计算时，未中心化二阶矩与中心化样本协方差恒差样本均值外积 $\bar{\vec x}\bar{\vec x}^H$；仅当当前样本均值恰好为零时两者才相等。

### 1.2 复共轭、傅里叶符号与跨库约定桥接表

`[已实跑核验]` 不同领域与工具库对时间谐波因子（$e^{+\mathrm j\omega t}$ 还是 $e^{-\mathrm j\omega t}$）、互相关共轭位置以及矩阵展平次序各有传统。若未在适配层显式对齐，定位峰会整体镜像翻转，或 Khatri–Rao 协同阵字典完全失效。

| 工具库 / 标准 | 时域延迟 $\tau$ 的频域相位 | 远场导向矢量相位（$\vec u$ 指源） | 互相关共轭与展平次序 | 常见对接陷阱 |
|---|---|---|---|---|
| **本书约定** | $e^{-\mathrm j 2\pi f\tau}$ | $e^{+\mathrm j 2\pi f(\vec r_m - \vec r_1)^\top \vec u / c}$ | $R_{12}[q] = \sum x_1[n]x_2^*[n-q]$；列优先 `order='F'` | 水平角 $\theta$ 自 $+y$ 朝 $+x$ 顺时针，`atan2(x, y)` |
| **NumPy / SciPy** | `fft` 用 $e^{-\mathrm j 2\pi kn/N}$ | 由调用者构造 | `scipy.signal.correlate` 对第二路取共轭；`ravel()` 默认行优先 `'C'` | 对复厄米阵误用默认 `ravel()` 会颠倒非对角共轭项 |
| **MATLAB** | `fft` 用 $e^{-\mathrm j 2\pi kn/N}$ | 依工具箱而定 | `xcorr` 对第二路取共轭；`A(:)` 天然列优先 | `A'` 是共轭转置，`A.'` 才是纯转置 |
| **`doatools`** | $e^{-\mathrm j 2\pi f\tau}$ | 线阵默认 $e^{+\mathrm j \pi m \sin\theta}$（宽侧为 $0^\circ$） | `utils/math.py::vec` 列优先 | 与本书远场 ULA 符号同向，但须核对 `d0` 间距单位 |
| **`pyroomacoustics`** | `ModeVector` 采用 `exp(+j*omega*dist/c)` | 相对相位与本书符号**相反** | 阵元坐标形状为 `D × M` | 近场 `ModeVector` 省略 $1/r$ 衰减且相位反号 |
| **`Acoular`** | $e^{-\mathrm j 2\pi f r/c}/r$ | 含参考距离比 $(r_{\mathrm{ref}}/r_m) e^{-\mathrm j k(r_m - r_{\mathrm{ref}})}$ | CSM 为 $\mathbb E[\vec x\vec x^H]$ | `transfer` 是传播响应，`steer_vector` 已含波束权归一化 |
| **`SAF` / `spharpy` / `spaudiopy`** | 时频核 $e^{-\mathrm j 2\pi ft}$ | 球谐多用余纬角 $\vartheta = 90^\circ - \phi_{\mathrm{el}}$ 与逆时针方位 | 实球谐默认 ACN 序 | 刚性球 Hankel 种类随时间因子翻转；仰角与余纬角混用致南北颠倒 |

### 1.3 `rfft` Parseval 能量缩放与端点权重

`[已实跑核验]` 实信号采用单边快速傅里叶变换 `np.fft.rfft` 仅保留非负频率 $k = 0, \ldots, \lfloor N/2\rfloor$。按 Parseval 定理在单边谱域计算时域总能量或均方功率时，必须区分端点与内部频点：

$$
\sum_{n=0}^{N-1} \lvert x[n]\rvert^2
= \frac{1}{N}\left(
\lvert X[0]\rvert^2
+ 2\sum_{k=1}^{\lceil N/2\rceil - 1} \lvert X[k]\rvert^2
+ \mathbb{I}_{N\text{ 为偶}}\,\lvert X[N/2]\rvert^2
\right).
$$

- **偶长与奇长区别**：偶数长 $N$ 的直流（$k=0$）与 Nyquist（$k=N/2$）各只出现一次，权重为 $1$，内部正频点共轭成对，权重为 $2$；奇数长 $N$ 没有 Nyquist 频点，除直流外全部保留频点权重均为 $2$。
- **补零与统计长度**：将长度 $L$ 的有限序列补零至 $N > L$ 做 FFT 时，频域平方和除以 $N$ 得到的是原信号总能量；求样本均方功率仍须除以原有效长度 $L$ 而非 $N$，详见 [E02-08](../../../../chapters/02_basics-signal-model.md#e02-08) 与 [E16-06](../../../../chapters/16_appendix-symbols-math.md#e16-06)。
- **频点映射**：双边 `np.fft.fftfreq` 把偶数长 Nyquist 点标为 $-f_s/2$，单边 `np.fft.rfftfreq` 标为 $+f_s/2$；手写分数延迟相移时不可将双边高半区下标直接代入正频率。

### 1.4 对数域防下溢与尺度不变性

`[已实跑核验]` 理论上与整体幅度尺度无关的统计准则，若直接按线性乘积实现，在宽动态范围输入下极易发生浮点下溢或上溢：

- **掩码协方差归一化**：计算 $\hat{\mathbf R} = \sum_\ell m_\ell \vec x_\ell \vec x_\ell^H / \sum_\ell m_\ell$ 前，先用 $m_{\max} = \max_\ell m_\ell$ 对全部掩码做缩放 $\tilde m_\ell = m_\ell / m_{\max}$。在 [E02-06](../../../../chapters/02_basics-signal-model.md#e02-06) 中，这一步保证了跨 $10^{-4}, 1, 10^4$ 等共同尺度缩放下的精确不变性，并清晰拒绝全零掩码。
- **MDL 几何均值与算术均值比**：`doatools` 原生 `ld_stat` 直接累乘小特征值，在极小尺度下会下溢归零导致对数返回 $+\infty$。正确写法是先平移至对数域，计算均值对数与对数均值之差，彻底消除乘积下溢，见 [E04-05](../../../../chapters/04_doa-estimation.md#e04-05)。
- **粒子滤波权重归一化**：多帧似然连乘后原始浮点权重常下溢显示为 `0.0`，应全程维护对数权重并通过 $\log w_i - \operatorname{logsumexp}(\log \vec w)$ 归一化，严格区分浮点显示下溢与数学零概率，见 [E09-12](../../../../chapters/09_source-tracking.md#e09-12)。

### 1.5 Cholesky、Woodbury 条件数、圆周角卷绕与手算自检表

`[已实跑核验]` 线性求解与几何角度运算还需守住四条底层数值护栏：

1. **避免显式正规方程平方条件数**：求解最小二乘 $\min_{\vec x}\|\mathbf A\vec x - \vec b\|_2$ 时，显式构造 $\mathbf A^H\mathbf A$ 会把条件数从 $\kappa_2(\mathbf A)$ 平方放大至 $\kappa_2(\mathbf A)^2$。当 $\kappa_2(\mathbf A) \gtrsim 10^8$ 时双精度弱方向易受损，应直接使用 QR 或 SVD（`lstsq`）。同时注意行数 $m \le p$ 或秩亏时 `np.linalg.lstsq` 返回的 `residuals` 字段为空数组，不要误判为零残差（见 [E16-11](../../../../chapters/16_appendix-symbols-math.md#e16-11)）。
2. **区分对角加载量纲与伪逆极限**：绝对加载 $\mathbf R + \varepsilon\mathbf I$ 随输入缩放改变相对正则强度，迹相对加载 $\mathbf R + \alpha_{\mathrm{dl}}\bar\sigma^2\mathbf I$ 保持缩放不变，静音帧须配正地板（见 [E16-09](../../../../chapters/16_appendix-symbols-math.md#e16-09)）。当 $\mathbf R$ 奇异且目标导向在零空间有投影时，机械用 Moore–Penrose 伪逆 $\mathbf R^+$ 替代求逆会得到与 $\varepsilon \to 0^+$ 真 MVDR 极限不同的次优解（见 [E16-05](../../../../chapters/16_appendix-symbols-math.md#e16-05)）。
3. **Cholesky 预白化须同步作用于设计与观测**：对相关噪声 $\mathbf C = \mathbf L\mathbf L^H$ 构造白化矩阵 $\mathbf W = \mathbf L^{-1}$ 时，必须同时左乘导向字典与观测矩阵；遗漏字典白化会引入定向偏峰（见 [E04-11](../../../../chapters/04_doa-estimation.md#e04-11)、[E16-15](../../../../chapters/16_appendix-symbols-math.md#e16-15)）。
4. **圆周角度卷绕与 `atan2` 四象限反解**：计算方位新息（如 $179^\circ$ 与 $-179^\circ$）必须调用最短圆周角差 $\operatorname{wrap}(\Delta\theta) = ((\Delta\theta + \pi)\bmod 2\pi) - \pi$；坐标反解方位须用双参数四象限 `atan2`，并按坐标系核对参数次序（本书为 `atan2(x, y)`，常规极坐标为 `atan2(y, x)`）。

接入新库或编写自定义数值核时，建议先过一遍以下五项纸笔级最小自检：

| 自检对象 | 极小测试输入 | 预期正确结果 | 常见出错表现 |
|---|---|---|---|
| `eigh` 厄米校验 | 非对称 $\begin{bmatrix}2 & 100 \\ 0 & 1\end{bmatrix}$ | 先报错或显式提示非厄米 | `eigh` 仅读下三角静默返回 `[1, 2]` |
| 复互相关共轭 | $x_1 = [0, \mathrm j, 0], x_2 = [\mathrm j, 0, 0]$ | $R_{12}[+1] = 1$（实部正峰） | 漏共轭给出 $-1$ 或滞后符号反号 |
| 单边 `rfft` 能量 | 4 点实序列 $x = [1, 2, 3, 4]$ | 权重 `[1, 2, 1]` 加权模方和除以 $4$ 得 $30$ | 端点误乘 $2$ 导致结果偏大 |
| 平移对数 MDL | 特征值 $[9, 4, 1.1, 0.9], N=100$ | 无论整体缩放何尺度均稳定选 $k=2$ | 直接连乘特征值在极小尺度下溢返回 `inf` |
| 奇异协方差 MVDR | $\mathbf R = \operatorname{diag}(0, 1), \vec a = [1, 1]^\top$ | 真加载极限最优权重 $[1, 0]^\top$（零噪） | 伪逆代逆给出可行但非最优的 $[0, 1]^\top$ |

---

<a id="ch12-imaging"></a>

## 第二部分 · 第 12 章：声学成像源码核验（`Acoular` 与作者 `damas.py`）

对应[第 12 章（扩展专题Ⅰ）](../../../../chapters/12_acoustic-imaging.md)与[练习与音频实验](05_exercises_and_audio.md)。声学成像估计的是空间扫描网格上的均方声压贡献（$\mathrm{Pa}^2$）与区域积分声功率，而非语音增强的时域波形，两类任务的输出契约不能混同。

### 2.1 原始方法与文献契约对照

`[原理与文献索引]` 将声学成像算法落实到代码前，先对齐六篇核心原始出处所假设的目标函数与物理前提：

| 原始出处 | 核心模型与计算特征 | 正文采用与对比边界 |
|---|---|---|
| [Brooks & Humphreys (AIAA 2004-2954)](https://ntrs.nasa.gov/api/citations/20080015889/downloads/20080015889.pdf) | 非相干源、扫描脏图与 PSF、非负高斯—赛德尔迭代（外层含前向与反向双遍历） | 保留一般对角除法与单/双向遍历；DAMAS 截断更新不等同于扫描域精确 NNLS |
| [Sijtsma (NLR-TP-2007-345)](https://reports.nlr.nl/server/api/core/bitstreams/813b0521-b37c-4aff-be61-7a8bceaa06d4/content) | §4.6 式(32)–(34) 完整 CSM 分量剥离，与去对角（DR）后需额外迭代分支分开 | 正文推导作者 full-CSM 教学式及剩余矩阵半正定条件；剥离分量不自动等于独立物理源 |
| [Yardibi 等 (JASA 2008)](https://doi.org/10.1121/1.2896754) | 协方差矩阵拟合（CMF）及相干源扩展 CMF-C | 本书小规模拟合仅作目标函数对比，不代表完整 CMF-C 或全部约束求解 |
| [Chardon、Picheral & Ollivier](https://gilleschardon.fr/papers/damascmf.pdf) | 对比 DAMAS 二次型驻点与完整 CSM 残差，阐明等价所需的 Gram 条件 | 严格区分扫描 NNLS、DAMAS 迭代与完整 CSM 拟合三个不同优化目标 |
| [Sarradj (BeBeC-2012-11)](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2012/papers/BeBeC-2012-11.pdf) / [期刊版](https://doi.org/10.1155/2012/292695) | 四种 3D 导向归一化的物理量纲与峰位偏移行为 | 采用显式参考位置的球面传播；单位目标响应不保证多源混叠峰必落真位 |
| [NASA 2017 阵列校准报告](https://ntrs.nasa.gov/api/citations/20170006081/downloads/20170006081.pdf) | 声学相机通道幅相、几何坐标、温度与剪切层流动校准规范 | 工业测量须保存完整校准链；数字合成 WAV 不能证明绝对声压校准 |

### 2.2 `Acoular` 21 项限定契约核心实跑结果

`[已实跑核验]` 固定 [Acoular v26.08](https://github.com/acoular/acoular/tree/13d3d7df74ac1a8135c7ec71da098cbbc03d8652)（BSD-3-Clause）的核心数值核（`fbeamform.py`、`fastFuncs.py`、`spectra.py`）已通过本仓库审计脚本以 AST 提取原方法体、仅去除 JIT 装饰器的方式完成实跑核验。运行以下命令可只读复跑全部成像核验与音频清单校验（结果见[Acoular 契约报告](../../ch12/reports/upstream_imaging_contracts_current.json)）：

```bash
.venv/bin/python -m codes.chapters.ch12.examples.audit_upstream_imaging_contracts
.venv/bin/python -m codes.chapters.ch12.examples.audit_damas_author_contracts
.venv/bin/python -m codes.chapters.ch12.examples.generate_imaging_audio --check
```

21 项限定数值核验中，13 项与独立数学目标完全吻合，8 项定位到原实现与比较目标之间的真实行为差异，另有 1 个依赖 `scikit-learn` 的 CMF 估计器在纯 NumPy 环境下未运行。核心实跑差异汇总如下：

| 核验契约项 | 原实现实跑结果与独立数学对照 | 工程接入与解读限制 |
|---|---|---|
| 完整 CSM 扫描与 DAMAS 初始化 | 两格 PSF 为 $\begin{bmatrix}1 & 0.25 \\ 0.25 & 1\end{bmatrix}$；原 `BeamformerDamas` 用脏图初始化、单向前向 20 轮得 `(1, 0.2)` | 需区分脏图初始化与零初始化、单向遍历与双向遍历 |
| 截断 GS vs 扫描域 NNLS | 对脏图 $\vec b=(1, 0)$，原截断高斯—赛德尔停在 `(1, 0)`（残差 $1/16$）；独立扫描 NNLS 最优为 `(16/17, 0)`（残差 $1/17$） | 二者极小化目标不同，不可因输出非负就将 DAMAS 称为扫描 NNLS |
| 原 `r_diag=False` full CLEAN-SC | 对 $\mathbf C = 2\cdot\mathbf 1_{2\times 2}$、环增益 $0.6$：2 步原输出 $2.1018$（作者 full 式 $1.68$）；20 步原输出 $4.8125$（作者式 $2.0000$） | 原 `r_diag=False` 仍保留去对角分量的内部迭代循环；`r_diag=True` 对称小例则吻合 |
| 对角删除（DR）与负值裁零 | 去对角小例原输出 `(0.9, 0)`，裁零前第二格实际为 `-0.3` | 裁零掩盖了去对角破坏半正定性所产生的负扫描功率 |
| CMF 半三角字典未加 $\sqrt{2}$ 权 | 对 $\vec a=(1, 2)$、$\mathbf R=\operatorname{diag}(1, 10)$，原字典半三角无权最优为 $41/21$，完整 Frobenius 目标最优为 $41/25$ | 原字典拼装非对角实虚部时未乘 $\sqrt{2}$ 权重 |
| CMF 默认 `LinearRegression` 截距 | 源码构造 `LinearRegression(positive=True)` 未显式传 `fit_intercept=False`；含截距解析解为 $87/35$、截距 $-8/5$ | 本机未装 sklearn，该数字为依据官方文档默认值的独立数学预期 |
| 谱估计完整帧数除数 | 128 点余弦原积分 $0.5$；200 点信号实际只消费 1 帧，原除数按总长比 $1.5625$ 计算得 $0.32$ | 评分须按实际消费的完整帧数而非总采样数换算 |
| 单边谱 DC / Nyquist 端点 | 128 点矩形窗单位 DC 与 Nyquist 信号原积分均为 $2$，而时域均方均为 $1$ | 端点误乘内部正频率的 $2$ 倍因子，与第 1.3 节 Parseval 规律一致 |

此外，报告在合法秩一 CSM 上完整走通原 `Base`、`PSF` 与 `DAMAS` 链路（对应 [E12-15](../../../../chapters/12_acoustic-imaging.md#e12-15)）：原结果 `(1, 0)` 的完整 CSM 平方残差为 $28/9$，而扫描 NNLS 点 `(16/17, 0)` 的完整 CSM 残差反升至 $8128/2601$，清晰印证扫描域最优与 CSM 域最优并不重合。

### 2.3 Chardon 作者模块 `damas.py` 契约与工业风洞入口

`[已实跑核验]` Gilles Chardon 的作者模块 [damas.py](https://github.com/gilleschardon/DAMAS/blob/61987952e2237e6b088a169ee891dd96576f2565/damas.py)（GPL-3.0）在隔离进程中完整导入执行了 9 项限定核验（[报告](../../ch12/reports/damas_author_contracts_current.json)）：8 项数值吻合独立期望，1 项全零 CSM 如实保留原模块 `NameError`。在同一合法输入下，四类求解目标给出截然不同的非负解：

| 作者求解目标 | 极小化对象 | 同输入非负解 | 核心使用注意 |
|---|---|---|---|
| 完整 CSM 拟合（CMF） | $\|\mathbf R - \mathbf A\operatorname{diag}(\vec q)\mathbf A^H\|_F^2$ | `(1, 0)` | 保留主对角，直接对齐完整协方差模型 |
| 完整扫描残差（Scan NNLS） | $\|\mathbf P\vec q - \vec b\|_2^2$ | `(16/17, 0)` | 在脏图投影域寻优，不等同于完整 CSM 最优 |
| 去对角 CSM 拟合（DR-CMF） | 仅拟合 $\mathbf R$ 非对角元素 | `(2/3, 0)` | 剔除通道自噪，但观测不再保证半正定 |
| 去对角扫描残差（DR-NNLS） | 匹配去对角扫描图与去对角 PSF | `(16/15, 0)` | 需同步去除 PSF 对应对角项，否则能量偏置 |

重复列测试同时表明，原模块 `unique=True` 仅检验已激活支持上的 Gram 正定性，另一非负解 `(0, 1)` 仍可给出完全相同的观测；作者单源 full CLEAN-SC 两步给出 $1.68$，与显式闭式公式一致。

`[源码静态核查]` 在工业风洞脚本中，Acoular 的两个官方示例存在容易忽略的频带差异。[`example_airfoil_in_open_jet_freq_domain_methods.py`](https://github.com/acoular/acoular/blob/13d3d7df74ac1a8135c7ec71da098cbbc03d8652/examples/wind_tunnel_examples/example_airfoil_in_open_jet_freq_domain_methods.py) 调用 `b.synthetic(cfreq, 3)` 采用 **1/3 倍频程**；[`example_airfoil_in_open_jet_cmf.py`](https://github.com/acoular/acoular/blob/13d3d7df74ac1a8135c7ec71da098cbbc03d8652/examples/wind_tunnel_examples/example_airfoil_in_open_jet_cmf.py) 虽声明了 `num=3`，实际调用却是 `b.synthetic(cfreq, 1)` 采用 **1 倍频程**。

校准与扩展模型也应严格区分：[`calib.py`](https://github.com/acoular/acoular/blob/13d3d7df74ac1a8135c7ec71da098cbbc03d8652/acoular/calib.py) 频域校准需将因子展平为长度 `M*F` 的一维实数组逐行广播；仅设置 `Environment(c=346.04)` 不等于启用了 `GeneralFlowEnvironment` 剪切层修正；移动源时域去多普勒（`tbeamform.py`）与源指向性建模（`BeamformerSODIX`）属于不同观测模型，均不能仅改静态网格坐标来替代。

**第 12 章最小验证清单**：

1. **单极子能量守恒检验**：在自由场网格上放置单位强度孤立单极子，比较常规扫描脏图、DAMAS、CLEAN-SC 与 CMF 的峰值位置与区域积分声功率，确认仅尖锐图像并不等价于准确源强。
2. **去对角负功率与环增益敏感度**：固定同一 CSM，分别切换 `r_diag=True/False` 与 CLEAN-SC 环增益，检查去对角后是否出现负扫描值以及双相干源是否发生能量抵消或合并。
3. **校准与频带对齐**：记录校准 XML 单位（Pa/unit）、实际消费完整帧数、1/3 倍频程与 1 倍频程设置以及环境声速/流场开关。

---

<a id="ch13-distributed"></a>

## 第三部分 · 第 13 章：分布式阵列与多节点协同增强

对应[第 13 章（扩展专题Ⅱ）](../../../../chapters/13_distributed-enhancement.md)、[复现手册 §5.2](04_source_reproduction.md#distributed-reproduction) 与[工业部署手册 §5](03_industrial_deployment.md#distributed-network-deployment)。本部分提炼分布式协同滤波的算法源码契约与同步/带宽边界；完整网络设备协议与工程实施细节请顺读工业部署手册。运行以下命令可只读复核本章源码契约与 17 份合成 WAV 清单：

```bash
.venv/bin/python -m codes.chapters.ch13.examples.audit_upstream_distributed_contracts
.venv/bin/python -m codes.chapters.ch13.examples.generate_distributed_audio --check
```

### 3.1 DANSE 与 `WOLA_DANSE1.m` 静态控制流契约

`[源码静态核查]` 阅读 Bertrand & Moonen 的经典两篇论文 [Part I (TSP 2010)](https://homes.esat.kuleuven.be/~abertran/reports/09-65.pdf) 与 [Part II (TSP 2010)](https://homes.esat.kuleuven.be/~abertran/reports/09-178.pdf) 时，首先注意两套文献的符号映射：

| 物理含义 | Bertrand & Moonen (2010) | 本书第 13 章 | 满维收敛等价条件 |
|---|---|---|---|
| 无线节点总数 | $J$ | $U$ | 网络连通 |
| 每节点压缩广播维数 | $K$ | $Q$ | 须满足 $Q \ge S$ |
| 共同潜在目标声源维数 | $Q$ | $S$ | 节点目标变换 $\mathbf B_u$ 满秩 |

顺序轮转收敛依赖精确满秩统计与满秩节点目标变换 $\mathbf B_u$；同时更新的 $rS$-DANSE$^+$ 收敛定理要求递减步长 $\alpha_i \to 0$ 且 $\sum \alpha_i = \infty$，固定混合系数 $0.5$ 或 $0.7$ 不满足该定理条件；异步参数更新仍以底层采样时钟同步为前提。

审读作者固定 MATLAB 实现 [`WOLA_DANSE1.m` v1.4](https://github.com/AlexanderBertrandLab/Old_Code/blob/a24b73fcd2dc028659535d07bb08068b06108616/WOLA_DANSE1.m) 可总结出五项接入必查契约。该文件头保留三条再分发条款（`LicenseRef-Bertrand-DANSE-3-Conditions`），不可简标为 BSD-3-Clause；详细逐行核查见[静态契约报告](../../ch13/reports/upstream_distributed_contracts_current.json)：

1. **无默认采样率与论文配置差异**：`fs` 必须显式传入，默认 FFT 长度按 `512*fs/16000` 缩放；默认 `mu=1`、`alpha=0.7` 且开启同时更新模式（而 [IWAENC 2010 论文](https://homes.esat.kuleuven.be/~abertran/reports/IWAENC10.pdf)实验为 $32\ \mathrm{kHz}$、$\mu=5$、$\alpha=0.5$）。更新门限分别累计每类 VAD 等效 $3\ \mathrm{s}$ 帧数。
2. **外部广播生效滞后两帧**：VAD 取每帧首样本；当前帧先用旧 `Wext` 广播，再向旧目标平滑，最后才计算新目标权重，因此更新事件产生的新目标要到第二个后续广播帧才影响网络消息。
3. **顺序 token 的真实作用域**：即便开启顺序 token 模式，各节点的本地内部权重 `Wint` 仍逐帧更新，token 仅限制外部广播目标权重的刷新。
4. **窗函数与尾部处理**：原文件对称 Hann 窗未做逐点 COLA 校正，主循环结束后亦未排空完整分析尾。
5. **矩阵求逆与特征分解**：源码直接调用无加载 `inv`，并用普通 `eig` 取最大特征值后取绝对值，不等同于噪声白化 GEVD 或正半定投影。

### 3.2 拓扑扩展、低秩统计与广义融合框架：`TI-DANSE`、`GEVD-DANSE` 与 `dasf-toolbox`

`[源码静态核查]` / `[原理与文献索引]` 针对广播维度随节点数线性增长、低秩目标估计与一般拓扑融合，各扩展算法改变了不同环节：

| 算法 / 工具库 | 核心机制与改变的计算步骤 | 成立条件、许可与关键边界 |
|---|---|---|
| [TI-DANSE (TSIPN 2017)](https://homes.esat.kuleuven.be/~abertran/reports/15-87.pdf) | 以 $\mathbf P_u = \mathbf W_{uu}\mathbf G_u^{-1}$ 在树上融合求和并减去自身贡献，本地维数恒为 $M_u + Q$ | 需连通树、可逆坐标变换与同样本精确求和；输出最优与参数坐标收敛须分开检查 |
| [GEVD-DANSE (TSP 2016)](https://ftp.esat.kuleuven.be/SISTA/abertran/reports/GEVD_DS_TSP2016.pdf) | 在噪声度量下做广义特征分解，保留指定秩并施加 $1 - 1/\lambda$ 增益 | 保留秩低于真实源维数时收敛至低秩 GEVD 解而非全秩 LMMSE；原 MATLAB 普通 EVD 不是此算法 |
| [TI-GEVD-DANSE (EUSIPCO 2024)](https://ftp.esat.kuleuven.be/sista/pdidier/eusipco2024/eusipco24_pdidier_submission_v1.pdf) | 在树拓扑内结合局部 GEVD 与共同坐标规范化抑制尺度漂移 | 坐标变换须同步作用于协方差与滤波器；注意作者稿式(11)与式(12)差式不一致，本书沿用 2016 原式 |
| [TI-DANSE+ (2025/2026 预印本)](https://arxiv.org/html/2506.02797v2) | 更新根保留各邻居分支部分和以增加局部自由度，跨广播版本重置或变换统计 | 作者批处理仓 `tidanseplus-batch` 存在根 `LICENSE`（MIT）与 `README`（GPL-3.0）声明冲突，须谨慎核对 |
| [`dasf-toolbox` (BSD-3-Clause)](https://github.com/AlexanderBertrandLab/DASF_toolbox) | 广义分布式自适应信号融合框架：`DASF(problem, data_retriever, network_graph)` | 在 `dasftoolbox/optimization_problems/` 下将 `MMSEProblem`、`GEVDProblem`、`LCMVProblem` 统一抽象至任意连通或树图 |

广播系数更新会直接改变接收端压缩统计量的坐标系。若仅是已知可逆坐标变换，可按 [E13-18](../../../../chapters/13_distributed-enhancement.md#e13-18) 同步转换旧协方差与互相关后再继续累计；若压缩方向本身改变并丢弃了未保留子空间，则必须重置统计并等待目标与噪声两类帧重新攒足样本。

### 3.3 时钟漂移估计、网络同步协议与有效负载预算

`[已实跑核验]` / `[源码静态核查]` 跨独立晶振设备协同增强时，采样率偏移（SRO）与网络传输边界必须量化管理：

- **`paderwasn` 与 DWACD 实跑及活动门控**：[paderwasn](https://github.com/fgnt/paderwasn/tree/cd7054fcf72da637e4a5e11f035e8979691faf70/paderwasn/synchronization)（MIT，理论见 [Gburrek 等, ICASSP 2022](https://ris.uni-paderborn.de/download/33807/48990/gburrek_icassp22.pdf)）实现了面向移动说话人的双窗平均互谱漂移估计（DWACD）。本仓库已对其中三个无额外依赖的同步辅助函数执行受限实跑核验，并静态核对 DWACD 四段活动门控切片：每段 $8192$ 点、阈值 $0.75\times 8192 = 6144$（严格大于）。当麦克风延迟段无活动而当前段活动时，原切片索引与延迟单段切片会给出相反的门控真假结论，接入时须严格对齐四段起止索引。
- **SRO 样本与整帧积累尺度**：[SRO-DANSE (IEEE OJSP 2023)](https://arxiv.org/html/2211.02489v2)（作者仓 `p-didier/danse` 无明确代码许可，仅索引）通过跨帧相干相位漂移估计 SRO 并跟踪整数样本滑移。以 $16\ \mathrm{kHz}$、$100\ \mathrm{ppm}$ 晶振差为例，每秒多出 $1.6$ 个样本，仅 $0.625\ \mathrm{s}$ 就积累 $1$ 个整样本偏移；若帧移为 $512$ 点，积累一整帧移需约 $320\ \mathrm{s}$，不要把整帧滑移周期误作可忽略 SRO 的安全窗口。
- **网络时钟协议分层**：[RFC 3550](https://www.rfc-editor.org/rfc/rfc3550.html#section-5.1) 的 RTP 时间戳起点随机，跨流对齐须借助 RTCP 发送报告中的 NTP/RTP 映射，到达间隔抖动不等于 ADC 相对 ppm；[RFC 7273](https://www.rfc-editor.org/rfc/rfc7273.html) 将参考时钟（`ts-refclk`）与媒体时钟（`mediaclk`）明确分离，操作系统墙钟已做 PTP 同步并不自动证明音频 ADC 晶振已锁定同一主钟；[Dante](https://dev.audinate.com/GA/dante-controller/userguide/webhelp/content/clock_synchronization.htm) 硬件主从时钟基于 PTPv1/v2，而虚拟声卡（DVS）仍受限于宿主机时钟。

下表汇总 4 节点系统（$U=4$、每节点广播 $Q=1$ 路、$16\ \mathrm{kHz}$）的纯载荷与封装开销对比，便于早期网络选型（完整推算见 [E13-09](../../../../chapters/13_distributed-enhancement.md#e13-09) 与 [E13-16](../../../../chapters/13_distributed-enhancement.md#e13-16)）：

| 传输形态与拓扑 | 活跃流 / 边数 | 有效载荷速率 | 关键工程预算项 |
|---|---:|---:|---|
| 4 节点时域 PCM16 点对点单播 | $U(U-1) = 12$ | $3.072\ \mathrm{Mbit/s}$ | 随节点数平方增长，无线信道极易拥塞 |
| 4 节点时域 PCM16 真正广播 | $U = 4$ | $1.024\ \mathrm{Mbit/s}$ | 需链路层原生广播/组播支持，不可等同单播 |
| 4 节点树融合（TI-DANSE 定向边） | $2(U-1) = 6$ | $1.536\ \mathrm{Mbit/s}$ | 另需计入 $Q\times Q$ 坐标矩阵更新通信量 |
| 单路 STFT `complex64`（512 FFT / 256 hop） | 1 路 | $1.028\ \mathrm{Mbit/s}$ | $257 \times 8\ \mathrm{B} \times 62.5\ \mathrm{fps}$，为同路 PCM16 的 $4$ 倍 |
| 单路 PCM16 + RTP/UDP/IPv4（10 ms 封包） | 1 路 | $288\ \mathrm{kbit/s}$ | 40 B 协议头相对 320 B 载荷增加 $12.5\%$ 开销 |

**第 13 章最小验证清单**：

1. **广播更新时序与坐标一致检验**：记录每帧的本地 `Wint`、当前广播 `Wext` 与新目标权重，确认更新事件何时生效，并在广播矩阵发生可逆变换时按 E13-18 同步变换累计协方差。
2. **时钟漂移与缺包回退检验**：注入已知 $100\ \mathrm{ppm}$ 重采样漂移与 $800$ 点连续缺口窗，分别统计未补偿与已知速率重采样补偿后的相干性下降与稳窗 MSE，避免把短时间缺包回退误报为稳态收敛。
3. **协议与时钟溯源**：联调跨设备链路时，同时留档 `ts-refclk`、`mediaclk`、RTCP 映射偏移与实测封包吞吐量。

---

<a id="ch14-wearable"></a>

## 第四部分 · 第 14 章：空间声场与可穿戴阵列源码契约

对应[第 14 章（扩展专题Ⅲ）](../../../../chapters/14_spatial-wearable-arrays.md)与[练习与音频实验](05_exercises_and_audio.md#wearable-exercises-audio)。可穿戴耳机与智能眼镜同时面临微孔径几何、头部衍射、耳道闭塞与湍流风噪，工程上须严格区分**空间声场采集重放**与**佩戴者自语音清晰度增强**两套目标。运行 `.venv/bin/python -m codes.chapters.ch14.examples.generate_wearable_audio --check` 可只读核验本章全部 6 份合成音频清单。

### 4.1 球谐坐标、通道排列与归一化对照

`[源码静态核查]` 跨库拼接球谐编码、旋转与双耳解码时，四项底层约定一旦错位就会导致声像倒置或高阶增益偏差：

| 约定维度 | AmbiX（现代主流） | FuMa（传统 B-Format） | 跨库转换必须核对的陷阱 |
|---|---|---|---|
| **通道排列** | ACN：$\mathrm{ACN} = n^2 + n + m$（一阶为 `W, Y, Z, X`） | `W, X, Y, Z`; `R, S, T, U, V`; `...` | **FuMa 仅定义至 3 阶**（0–15 通道），$N_{\mathrm{sh}} \ge 4$ 不可用 FuMa |
| **归一化** | SN3D（施密特半归一）或 N3D（全归一） | `maxN`（$W$ 通道额外带 $1/\sqrt{2}$ 因子） | `spharpy` `spherical_harmonic_basis` 默认 **`N3D`** 而非 `SN3D` |
| **俯仰 / 极角** | SOFA 常用俯仰角 $\delta \in [-90^\circ, 90^\circ]$ | 球谐函数公式常取余纬角 $\vartheta = 90^\circ - \delta \in [0, \pi]$ | `spaudiopy` `sph.sh_matrix(N_sph, azi, zen)` 接收**余纬角 `zen`** |
| **Condon–Shortley 相位** | 实球谐通常消去 $(-1)^m$ | 复球谐含 $(-1)^m$ | 混用实/复球谐旋转矩阵前须统一 `condon_shortley` 开关 |

以最常见的一阶全景声（FOA，$N_{\mathrm{sh}}=1$）为例，ACN/SN3D、ACN/N3D 与 FuMa/maxN 之间的四通道映射与缩放因子如下：

| 球谐阶次 $(n, m)$ | 物理空间基 | ACN 下标 | FuMa 下标 | SN3D $\to$ N3D 系数 | SN3D $\to$ FuMa (`maxN`) 系数 |
|---|---|---:|---:|---:|---:|
| $(0, 0)$ | 全向声压 $W$ | `0` | `0` (`W`) | $1$ | $1/\sqrt{2} \approx 0.7071$ |
| $(1, -1)$ | 左向偶极 $Y$ | `1` | `2` (`Y`) | $\sqrt{3}$ | $1$ |
| $(1, 0)$ | 上向偶极 $Z$ | `2` | `3` (`Z`) | $\sqrt{3}$ | $1$ |
| $(1, +1)$ | 前向偶极 $X$ | `3` | `1` (`X`) | $\sqrt{3}$ | $1$ |

本仓库为第 14 章提供四个纯 NumPy 教学核，承载 `E14-01`～`E14-16` 与六份 16 kHz 数学合成 WAV 的解析/浮点/PCM16 对照：

- [`spatial_parametric.py`](../../ch14/core/spatial_parametric.py)：四面体 A-format 到 FOA（ACN/SN3D 与 FuMa）编码、开球径向零陷正则化、$\mathrm{SO}(3)$ 旋转与 DirAC 有功声强/扩散度分解。
- [`binaural_matching.py`](../../ch14/core/binaural_matching.py)：BSM-LS、高频幅度最小二乘 BSM-MagLS 与带参考通道混合的耳间相干性恢复。
- [`wearable_fusion.py`](../../ch14/core/wearable_fusion.py)：Corcos 湍流风噪相干模型、气导外麦与耳内闭塞麦克风分频跨模态融合，以及 TWS 通透模式延迟梳状滤波。
- [`ambisonic_sofa_rendering.py`](../../ch14/core/ambisonic_sofa_rendering.py)：FOA max-$\vec r_E$ 阶数加权扬声器解码、AES69/SOFA `SimpleFreeFieldHRIR` 坐标变换与头动到声像延迟预算。

### 4.2 五个锁定 MIT 上游库的接口与流式缓存契约

`[源码静态核查]` 以下五个 MIT 许可仓库已在本地取得固定提交的纯文本源码选集（均未拉取二进制权重/语料或运行推理），逐文件审读其核心 API 与流式状态契约如下：

| 上游仓库（MIT） | 核查的核心文件与入口函数 | 关键坐标、格式或流式状态契约 | 使用与复现边界 |
|---|---|---|---|
| [spharpy](https://github.com/pyfar/spharpy/tree/e5202db197ddd84733e051bf4f21e45da4da2fa5) | `spherical.py` 球谐基与归一化、`transforms/rotations.py`、`beamforming/beamforming.py` | `acn_to_nm`/`nm_to_fuma`/`renormalize` 支持五种归一与 `ACN/FuMa` 互转；`FuMa` 强制断言 `n_max <= 3`；`spherical_harmonic_basis` 默认 `normalization="N3D"`、`condon_shortley='auto'` | 依赖 `pyfar` 坐标对象，未安装运行 |
| [sofar](https://github.com/pyfar/sofar/tree/2de8a680db9219ad25aa4bb813d16f98d1a9ebac) | `sofa.py::Sofa`、`io.py`、`utils.py` | `Sofa("SimpleFreeFieldHRIR", verify='auto')` 对 $\ge 1.0$ 稳定规范自动校验维度 `(M, R, N)`、`ListenerView`/`ListenerUp` 与只读属性；`upgrade_convention()` 显式升级旧规范 | 仅审读协议与校验逻辑，未下载二进制 SOFA 数据集 |
| [spaudiopy](https://github.com/chris-hld/spaudiopy/tree/a75c282a2ba3fc24b0b2aea27ac20c149ffc709a) | `sph.py`（`sh_matrix`、`sht`、`max_rE_weights`）、`decoder.py`（`LoudspeakerSetup`、`allrad`/`allrad2`）、`parsa.py`（`sh_beamformer_from_pattern`、`pseudo_intensity`） | 全库使用弧度制 `(azi, zen)`（余纬角）；`sh_beamformer_from_pattern` 支持 `'cardioid'`、`'hypercardioid'`、`'max_re'`；`LoudspeakerSetup` 构建凸包验证听者居中后再算 AllRAD | 仅审读纯 Python 源码，未加载二进制 HRIR 资产 |
| [sc-wind-noise-generator](https://github.com/audiolabs/SC-Wind-Noise-Generator/tree/ff9e74c40329c11d6437a01e1c9b164ac228c944) | `sc_wind_noise_generator.py::WindNoiseGenerator`、`generate_example.py` | 默认 `fs=48000`、`duration=5`、`gustiness=3`；通过长时风速剖面 + GARCH 短时方差（128 点 Hann 窗、64 点帧移）调制白噪并经 2048 抽头滤波，峰值归一至 `0.95` | **仅生成单通道风噪**，不包含多麦阵元间的 Corcos 湍流空间相干性 |
| [gtcrn](https://github.com/Xiaobin-Rong/gtcrn/tree/502ebfab64da7c4a9af78dcb9c6ceef1ebb01c73) | `gtcrn.py::GTCRN`、`stream/gtcrn_stream.py::StreamGTCRN`、`stream/modules/convolution.py` | 512 点 FFT、256 点帧移（16 ms at 16 kHz）、33 维 ERB 子带压缩；提供与离线版逐帧等价的 ONNX 流式推理入口，显式维护三组跨帧状态缓存 | 不含预训练权重，未执行 PyTorch 或 ONNX Runtime 推理 |

**`StreamGTCRN` 端侧流式缓存张量契约**。端侧部署轻量级神经降噪器时，最易出错的是跨帧缓存的切片偏移与重置边界。审读 `stream/gtcrn_stream.py`（第 250–381 行）确认，单帧步进 `StreamGTCRN.forward(spec, conv_cache, tra_cache, inter_cache)` 要求外部调用者持久保存并回传三组张量：

| 缓存名称 | 固定张量形状（$B=1$） | 内部层切片归属与物理含义 |
|---|---|---|
| `conv_cache` | `(2, B, 16, 16, 33)` | 轴 0 为 `[encoder, decoder]`；时间历史长 $16 = 8(k_T - 1)$，按扩张率 $d_T \in \{1, 2, 5\}$ 切分为 `:2`、`2:6`、`6:16` 三段供因果空洞 `StreamGTConvBlock` 使用 |
| `tra_cache` | `(2, 3, 1, B, 16)` | 轴 0 为 `[encoder, decoder]`，轴 1 对应 3 个 `StreamTRA` 时间循环注意力模块的单层 GRU 隐状态 |
| `inter_cache` | `(2, 1, B*33, 16)` | 对应两级 `DPGRNN` 沿时间轴跨帧建模的 GRU 隐状态（33 个 ERB 频带并行保留） |

### 4.3 可穿戴前端最小验证与通透延迟预算

1. **坐标与旋转等价检验**：向 `spharpy` 或 `spaudiopy` 球谐矩阵输入 $+x, +y, +z$ 三个轴向单位向量，核对 ACN 四分量 `[W, Y, Z, X]` 正负号，再执行绕 $z$ 轴 $+90^\circ$ 旋转验证输出与声源逆转一致。
2. **BSM-MagLS 与通透梳状延迟预算**：在高频段分别检查 BSM-LS 相位强制导致的幅度凹坑与 BSM-MagLS 释放相位后的耳间相干性。通透模式实测须把 ADC、DMA、DSP 算法与 DAC 硬件总延迟合并为 $\tau_{\mathrm{proc}}$，对照首个耳道梳状凹口频率 $f_1 = 1/(2\tau_{\mathrm{proc}})$：

| 端到端通透处理延迟 $\tau_{\mathrm{proc}}$ | 首梳状相消凹口频率 $f_1 = 1/(2\tau_{\mathrm{proc}})$ | 语音频带听感影响 |
|---:|---:|---|
| $0.25\ \mathrm{ms}$ | $2000\ \mathrm{Hz}$ | 位于中高频段，仍需结合耳塞密封度评估 |
| $0.50\ \mathrm{ms}$ | $1000\ \mathrm{Hz}$ | 落入元音核心共振峰区，易感染色 |
| $1.00\ \mathrm{ms}$ | $500\ \mathrm{Hz}$ | 语音频带出现多道密集凹口，金属管感明显 |
| $2.00\ \mathrm{ms}$ | $250\ \mathrm{Hz}$ | 严重影响佩戴者自语音自然度，通常超通透预算 |

3. **端侧流式等价性**：移植 `StreamGTCRN` 时，固定随机输入先对比离线 `GTCRN` 与逐帧 `StreamGTCRN` 的最大逐点误差，并单独验证静音重置与异常清零缓存路径。

---

<a id="ch15-tse"></a>

## 第五部分 · 第 15 章：条件目标提取（TSE）与多通道说话人日志

对应[第 15 章（扩展专题Ⅳ）](../../../../chapters/15_target-extraction-diarization.md)、[语音分离手册](02_aec_wpe_separation.md)与[练习与音频实验](05_exercises_and_audio.md#tse-exercises-audio)。盲分离输出匿名槽位，而条件目标提取（TSE）与目标说话人语音活动检测（TS-VAD）依赖声纹、空间方向、距离或唇动线索锚定身份，工程核验重点转向**线索格式对齐、目标沉默期退化、跨模态帧率同步与多说话人评分口径**。运行 `.venv/bin/python -m codes.chapters.ch15.examples.generate_tse_audio --check` 可只读核验本章全部 6 份合成音频清单。

### 5.1 本书五个本地纯 NumPy 数值核与验证维度

`[已实跑核验]` 本仓库用五个纯 NumPy 教学核（承载 `E15-01`～`E15-15` 与六份 16 kHz 数学合成 WAV）拆解第 15 章的核心失效边界：

- [`conditional_tse.py`](../../ch15/core/conditional_tse.py)：验证特征线性调制（FiLM）、标准零均值 SI-SDR 在零目标下的奇异性、目标存在/沉默双态能量地板损失以及单人零重叠擦音旁路门限。
- [`distance_bubble.py`](../../ch15/core/distance_bubble.py)：计算菲涅耳区球面波导向矢量与同向近场目标/远场干扰的 LCMV 距离气泡权重，量化微孔径低频 WNG 按 $d^4$ 陡降的物理极限。
- [`diarization_tsvad.py`](../../ch15/core/diarization_tsvad.py)：推导重叠会议中单标签聚类对 DER 的理论漏检下界，联合声纹余弦与空间先验更新 TS-VAD 后验并构造排他性软门控 GSS 波束形成器。
- [`av_alignment.py`](../../ch15/core/av_alignment.py)：对齐异步音视频帧率（如 $25/30\ \mathrm{fps}$ 对比 $100\ \mathrm{fps}$ 音频帧）与快门曝光窗口，核验唇部遮挡时的置信度软门控声学回退。
- [`eend_enrollment_robustness.py`](../../ch15/core/eend_enrollment_robustness.py)：量化固定输出槽位上限对多人重叠的 DER 下界、EEND-EDA 吸引子存在性门控以及串音污染注册片段的排他池化净化。

### 5.2 四类上游架构：线索格式、流式引擎与日志评分契约

`[源码静态核查]` 逐文件审读本地已取得的固定提交源码选集（均未下载预训练权重、LibriMix/AMI 语料或执行 PyTorch/C++ 推理），四类代表性工程仓库的接口契约对比如下：

| 上游仓库与许可 | 核查的核心文件与入口 | 线索格式、流式引擎或评分契约 | 关键工程陷阱与许可边界 |
|---|---|---|---|
| [wesep](https://github.com/wenet-e2e/wesep/tree/c2437a64d314baa3b7a49421d0030c608adf5a32)（Apache-2.0） | `examples/spatial/mc_librimix/local/build_spatial_cues.py`、`examples/audio/librimix/local/build_audio_cues.py`、`runtime/separate/separate_engine.h` | 空间线索导出为 `{mix}__{spk}.npy`，内含 **弧度制** `azimuth`、`elevation` 与 `distance`（`float32`），索引于 `spatial.json`；音频线索通过 `samples.jsonl` 生成 `spk2utt` | C++ TorchScript 引擎 `SeparateEngine::ForwardFunc`（16 kHz、80 维特征）签名固定接收 `mix_wav` 与 `spk1_emb`/`spk2_emb` **两个**注册指针，不支持动态任意人数 |
| [SpeakerBeam](https://github.com/BUTSpeechFIT/speakerbeam)（`LicenseRef-BUT-NTT-Evaluation`） | `src/models/td_speakerbeam.py`（`TimeDomainSpeakerBeam`、`TDConvNetInformed`）、`src/models/adapt_layers.py`（`ConcatAdaptLayer`、`MulAddAdaptLayer`） | 基于 `asteroid` `TDConvNet`，通过 `make_adapt_layer` 注入注册嵌入：`ConcatAdaptLayer` 做通道拼接投影，`MulAddAdaptLayer` 实现 FiLM 式乘加调制 | 仅限评估与研究许可（不可商用再分发）；推理需同步核查目标沉默时的输出能量地板 |
| [DiCoW v1](https://github.com/BUTSpeechFIT/DiCoW/tree/e9326bd536bf632e823357438b210102903ba620) & [TS-ASR-Whisper v1](https://github.com/BUTSpeechFIT/TS-ASR-Whisper/tree/0ea6679d44405f5ff39188030123524686c198e9)（源码 Apache-2.0） | `amplifiers.py::TargetSpeakerAmplifier`、`modeling_dicow.py`、`example.py` vs `app.py`、`src/models/whisper_ctc.py` | 用四类逐帧 **STNO** 掩码（静音/目标/非目标/重叠）经四组独立仿射/对角层调制 Whisper 编码状态；`modeling_dicow.py` 随 30 s 滑窗切片 `vad_mask` | `example.py` 加载 `DiCoW_v1`，同提交 `app.py` 却加载 `DiCoW_v2`；多层资产许可必须分开核对（见下表） |
| [GSS](https://github.com/desh2608/gss) & [MeetEval](https://github.com/fgnt/meeteval)（MIT） | `gss/core/activity.py`、`gss/cacgmm/cacgmm.py`、`gss/beamformer/souden_mvdr.py`；`meeteval/der/api.py`、`meeteval/wer/api.py` | GSS 用外部日志活动掩码约束 cACGMM 跨频排列再驱动 Souden MVDR；MeetEval 统一提供 DER 与多说话人 WER 评测接口 | DER 必须固定 `collar`、`regions` 与 `uem`；`tcpwer` 依赖时间容差与默认文本规范化，口径不同不可横比 |

**DiCoW / 日志链路多层资产许可分离表**（代码开源不代表权重与自动分段器同许可）：

| 资产层 | 具体对象 | 许可与访问条件 |
|---|---|---|
| 训练与推理源码 | `DiCoW` v1 / `TS-ASR-Whisper` v1 仓库代码 | Apache-2.0 |
| DiCoW 模型权重 | `BUT-FIT/DiCoW_v1`、`BUT-FIT/DiCoW_v2` 模型卡 | CC BY 4.0 |
| 自动分段依赖 | `pyannote/speaker-diarization-3.1` 与 `segmentation-3.0` | MIT，但需在 Hugging Face 显式接受门控访问条款并提供令牌 |
| 后续替代分段器 | 后续演示采用的 `DiariZen` 权重 | CC BY-NC 4.0（非商用限制，非固定 v1 路径必需） |

**MeetEval 评分接口与口径对照表**（来自 `meeteval/der/api.py` 与 `meeteval/wer/api.py`，全书多人 WER 规范定义统一见[第 10 章 §10.5 式 (10-21)](../../../../chapters/10_engineering-practice.md#sec-10-5)）：

| 指标 | MeetEval 入口函数 | 必须对齐的输入与超参 | 适用诊断问题 |
|---|---|---|---|
| **DER** | `md_eval_22` / `dscore` | `collar`（如 `0` vs `0.25 s`）、`regions`（`all` vs `nooverlap`）、`uem` | 评估漏检、虚警与说话人混淆时长占比 |
| **cpWER** | `cpwer` | 按说话人拼接全句文本与统一 `normalizer`（默认 `lower,rm(.?!,)`） | 联合评估转写准确度与跨整场会议的说话人归属 |
| **tcpWER** | `tcpwer(collar=...)` | 除文本外还需词/段级时间戳与时间容差 `collar`（CHiME-8 核心指标） | 防止跨时段错位文本侥幸匹配，联合约束时序与归属 |
| **ORC-WER** | `orcwer` / `tcorcwer` | 参考话段流与最优多流分配（不惩罚说话人标签一致性） | 剥离说话人聚类错误，单独诊断纯分离与 ASR 内容损失 |

### 5.3 条件目标提取与多通道日志最小防错流程

将 TSE、近场距离气泡或日志条件化转写接入会议系统时，建议按以下四步执行受控诊断，再进入真实语料评估：

1. **目标沉默与错误线索对照**：在双人混合音频上输入**第三位未发声说话人**的注册嵌入（或全零目标活动掩码），检查 TSE 是否输出静音而非泄出旁人语音，同时核查是否避开了零目标 SI-SDR 除零发散；对 DiCoW 类模型还须检验空目标段是否产生 ASR 幻觉文本。
2. **身份交换与时间戳偏移敏感度**：固定同一混合音频，将输入 STNO 日志掩码的“目标/非目标”通道互换，或整体平移 $\pm 0.25\ \mathrm{s}$，分别记录输出目标词错率与非目标串入率，定位系统瓶颈究竟在日志前端还是提取/识别后端。
3. **近场距离气泡孔径与 WNG 自检**：构造正横同向、距离分别为 $0.3\ \mathrm{m}$ 与 $2.5\ \mathrm{m}$ 的双源，扫描低频 $250\text{～}1000\ \mathrm{Hz}$ 的 LCMV 白噪声增益；若 WNG 跌破硬件底噪预算，应启用对角加载或改由多模态线索辅助，避免盲目依赖微孔径曲率差。
4. **锁定统一评测口径**：在任何跨系统对比报告中，必须并列写明 `meeteval` 版本、`collar` 秒数、`regions` 选项、是否评估重叠段、文本规范化规则以及说话人参考通道来源，避免因评分脚本参数漂移制造虚假增益。
