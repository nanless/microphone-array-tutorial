🌐 **简体中文** ｜ [English](../chapters_en/12_acoustic-imaging.md)

> **第 12 章 · 扩展专题Ⅰ（声学成像）** ｜ [导读首页](00_overview.md) ｜ 上一篇：[第 11 章](11_selection-guide.md) ｜ 下一篇：[第 13 章](13_distributed-enhancement.md) ｜ 按需速查：[附录 A 符号表](16_appendix-symbols-math.md#sec-16-1) · [统一数学工具箱](../deep-dives/math-toolbox.md#card-m07)

---

## 第 12 章：声学成像与噪声源诊断

> **章首导航**
> - **按基础直跳分流**：**初次接触声学相机的读者**先看下方风洞引例与图 109，再沿第一轨顺读 `§12.1`～`§12.11`（标 `[★★ 进阶选读]` 的推导首遍可跳过）；**具备波束形成与矩阵基础的工程师**可直跳 [§12.6](#sec-12-6)（近场对角去零精确补偿）、[§12.7](#sec-12-7)（DAMAS 与 CMF 等价性）、[§12.8](#sec-12-8)（CLEAN-SC 与 DR 内层不动点）及 [§12.11](#sec-12-11)（NAH 近场声全息与选型总表）。
> - **三档参考耗时**：速览 **20 分钟**（通读图 109、图 163、图 217 与选型总表）｜ 精读 **60 分钟**（完成双麦两格手算与反卷积主线）｜ 动手 **100 分钟**（运行 `chapter12_exercises` 复算全部 18 题并试听对照音频）。
> - **跨章接力棒**：本章承接[第 4 章](04_doa-estimation.md)空间谱与[第 5 章](05_beamforming.md)扫描权重，将多麦阵列从提取语音波形拓展为量化辐射功率的声学热像仪；本章系统拆解互谱矩阵、对角去零、DAMAS/CMF/CLEAN-SC 反卷积与近场声全息；下一站[第 13 章](13_distributed-enhancement.md)将把同一套空间协方差思想延伸至无线受限带宽的多节点分布式协同增强。

把一辆实车推进汽车风洞，以 $120\,\mathrm{km/h}$ 气流吹过车身，车舱里响起尖锐呼啸。单看一支麦克风的频谱，只能知道 $2$～$4\,\mathrm{kHz}$ 能量偏高，却分不清吵声究竟来自后视镜外壳、A 柱缝隙还是门框密封条。本章把麦克风阵列从语音增强的“长焦定向话筒”切换为工业诊断的“**声学红外热像仪**”——用同步多麦通道间的幅相差异，把看不见的声音画成带物理量纲的**噪声源功率分布图**，并讲透如何去掉胖主瓣、假旁瓣与通道自噪声，甚至在近场抓出突破半波长极限的亚波长细节。

| 阅读轨道 | 对应小节 | 本遍学习目标与时间建议 |
|---|---|---|
| **第一轨 · 核心主干（约 60 分钟）** | `§12.1` → `§12.2` → `§12.3` → `§12.4` → `§12.5` → `§12.6` → `§12.7`（矩阵字典）→ `§12.8` → `§12.9` → `§12.10` → `§12.11`（校准、风洞、NAH 与选型总表） | 建立“互谱矩阵 CSM → 常规脏图与 PSF → 对角去零 DR → DAMAS / CMF / CLEAN-SC 反卷积 → NAH 近场声全息”完整主线，掌握物理量纲与工程排障 |
| **第二轨 · `[★★ 进阶选读]`（首遍可跳过）** | `§12.3`（Welch 窗能量与单边谱）、`§12.4`（Sarradj 三维导向四式）、`§12.5`（矩阵分裂收敛与 NNLS）、`§12.7`（DAMAS 与 CMF 等价性及 $\ell_1$ 预算）、`§12.8`（半正定性与 DR CLEAN-SC 不动点）、`§12.9`（轴向景深标度律）、`§12.11`（函数波束与 14 类高阶方法） | 深入理解数学等价性、三维深度拉偏、对角去零内层不动点迭代与大规模实时加速边界 |

| 核心缩写 / 符号 | 含义与全书 `N1–N10` 统一约定 | 本章角色 |
|---|---|---|
| CSM（$\mathbf R,\hat{\mathbf R}$） | 互谱矩阵（Cross-Spectral Matrix，$\mathbb{C}^{M\times M}$） | 汇集同一频点各麦自功率与跨通道互功率的二阶统计矩阵 |
| PSF（$\mathbf P$） | 点扩散函数（Point Spread Function，$\mathbb{R}^{J\times J}$） | 单位点源经阵列扫描在全部 $J$ 个候选格点留下的空间响应 |
| DR（$\mathbf R_{\mathrm{trim}}$） | 对角去零（Diagonal Removal，文献亦称对角删除） | 将 CSM 主对角置零以剥离独立通道自噪声，并同步补偿扫描与 PSF |
| DAMAS / NNLS | 非负投影 Gauss–Seidel 反卷积 / 非负最小二乘 | 求解 $\vec b = \mathbf P\vec q$（$\vec q\ge \vec 0$），剥除胖主瓣与虚假旁瓣 |
| CMF / CLEAN-SC | 协方差矩阵拟合 / 空间相干剥离算法 | 直接拟合观测 CSM，或从实测 CSM 逐轮剥离与主峰相干的秩一成分 |
| NAH | 近场声全息（Nearfield Acoustic Holography） | 在 $z < \lambda/2$ 极近距捕获倏逝波，突破半波长瑞利衍射极限 |
| $\vec x[k,\ell],\vec v_\ell,\mathbf R_{vv},\mathbf R_{nn},\kappa$ | 频点 $k$、帧 $\ell$ 观测向量；通道加性底噪与底噪/总噪声协方差；波数 $\kappa = 2\pi f/c$ | 严格遵循 `N2`/`N5`/`N7`，避免与频点下标 $k$ 混淆 |

> **适用范围与复现提示**：本章配套纯 NumPy 算法核位于[声学成像核心模块](../codes/chapters/ch12/core/imaging.py)与[函数波束形成核心模块](../codes/chapters/ch12/core/functional_beamforming.py)，在仓库根目录运行 `.venv/bin/python -m codes.chapters.ch12.chapter12_exercises` 可复算全部 18 道练习；配套 $24\,\mathrm{kHz}$ 确定性双音对比音频用于核验相位编码与相干失配（非风洞实录）。开源接口细节见[前沿方法与接口核验手册](../codes/chapters/ch00/research/06_frontier_and_verification.md)，矩阵向量化与凸优化证明可随时反查[统一数学工具箱](../deep-dives/math-toolbox.md#card-m07)。

<a name="sec-12-1"></a>

### 12.1 从“声音在哪里”到“哪个区域贡献了多少声音”

#### 30 秒看清声学成像与语音增强的区别

[第 4 章](04_doa-estimation.md)的声源定位回答“声源在哪个方向”，[第 5 章](05_beamforming.md)的波束形成像一支“长焦定向话筒”，实时提取目标方向的可听语音波形。本章的声学成像（Acoustic Imaging）则像一台做长曝光拍照的**声学红外热像仪**：形成互谱矩阵 $\hat{\mathbf R}$ 时，各路瞬时波形与绝对相位已在多帧平方平均中被抹平，只留下各麦克风之间的能量与相对相位统计；热力图上每个像素代表的是该区域贡献了多少**均方声压功率**（好比标出每只发声“灯泡”的瓦数），而不是一段可回放的语音。

| 任务 | 主要输出 | 验证时需要什么 |
|---|---|---|
| DOA / 声源定位（第 4 章） | 方向角或三维空间坐标 | 几何位置真值与角度/距离误差统计 |
| 波束形成语音增强（第 5 章） | 时域波形或短时复数频谱 | 干净参考语音、目标失真度与残留噪声口径 |
| 本章的噪声源成像 | 空间源强分布与区域积分量 | 声传播模型、物理量纲、统计假设与积分区域边界 |
| 语义声学成像 | 声事件类别及其空间分布区域 | 类别真值标签、空间区域标注与检测/分割协议 |

物理声学成像本身不带“轴承”或“风扇”等语义标签；把热力图叠在光学照片上只是几何坐标配准。图 109 先把“螺旋阵采集 → 互谱矩阵 CSM → 常规脏图 → DAMAS / CLEAN-SC 反卷积”整条视觉链路一次画清。

![图109：声学相机扫描面几何与反卷积成像链路](../figures/fig109_acoustic_camera_pipeline.png)

读图 109 抓住两个核心画面。图中以 $\mathbf C$ 示意互谱矩阵、以 $\vec r_j$ 示意聚焦格点，分别对应正文公式中的 $\mathbf R$ 与 $\vec p_j$：

- **子图 (a) 扫描面几何**：左侧 $z=0$ 平面上是螺旋传声器阵，右侧距离 $z_0$ 处是划分成网格的待测焦平面。同一声源到达各支麦克风的路程不同，聚焦某个格点时，阵列按几何程差补齐各路幅相。
- **子图 (b) 反卷积成像链路**：同步录音先聚合成互谱矩阵（可选做对角去零 DR），经常规延迟求和（DAS）扫出含宽主瓣与虚假旁瓣的“脏图” $\vec b = \mathbf P\vec q$；随后分为两条反卷积支路——**DAMAS** 结合理论点扩散矩阵 $\mathbf P$ 做非负反演，**CLEAN-SC** 跳过理论 $\mathbf P$、直接从实测 CSM 中逐轮剥离空间相干成分，最终还原干净的源强图 $\vec q$。

<a name="sec-12-2"></a>

### 12.2 先给每个候选源一个传播模型

#### 单频多源线性叠加模型

固定单个工作频点 $f_k$，把第 $\ell$ 个快拍内 $M$ 支麦克风的 STFT 复系数排成列向量 $\vec x[k,\ell]\in\mathbb{C}^{M\times 1}$（单频推导中简记为 $\vec x_\ell$）。在待测区域划分 $J$ 个候选格点：设第 $j$ 格在第 $\ell$ 快拍的源复系数为 $s_{j,\ell}$，该格到 $M$ 支麦克风的无量纲传播向量为 $\vec a_j\in\mathbb{C}^{M\times 1}$。叠加传感器加性底噪 $\vec v_\ell\in\mathbb{C}^{M\times 1}$ 后，阵列观测满足线性叠加：

$$\begin{aligned}
\vec x_\ell&=\sum_{j=1}^{J}\vec a_j s_{j,\ell}+\vec v_\ell\\
&=\mathbf A\vec s_\ell+\vec v_\ell,\\
\mathbf A&=[\vec a_1,\ldots,\vec a_J].
\end{aligned}\tag{12-1}$$

其中空白格点满足 $s_{j,\ell}=0$。待测机械设备常位于阵列近场，声波不仅有到达时间差，还有不可忽略的 $1/r$ 球面波幅度衰减差。在静止均匀自由场、无遮挡的各向同性单极子（像一只均匀胀缩的小气球向四周发射球面波）假设下，记第 $m$ 麦坐标 $\vec r_m$、第 $j$ 格坐标 $\vec p_j$、公共参考点 $\vec r_0$（常取阵心），源点到麦与到参考点的距离分别为 $r_{mj}=\|\vec p_j-\vec r_m\|_2$、$r_{0j}=\|\vec p_j-\vec r_0\|_2$，波数 $\kappa=2\pi f/c$，则相对参考点的无量纲传播向量为：

$$\begin{gathered}
\Delta r_{mj}=r_{mj}-r_{0j},\\
a_{mj}(f)=\frac{r_{0j}}{r_{mj}}e^{-\mathrm{j}\kappa\Delta r_{mj}},\\
\kappa=\frac{2\pi f}{c}.
\end{gathered}\tag{12-2}$$

为何分子是参考距 $r_{0j}$、分母才是麦距 $r_{mj}$？因为源在参考点与第 $m$ 麦产生的复声压满足 $s_j = \frac{C_j}{r_{0j}}e^{-\mathrm{j}\kappa r_{0j}}$ 与 $x_{mj} = \frac{C_j}{r_{mj}}e^{-\mathrm{j}\kappa r_{mj}}$，两式相除消去未知强度常数 $C_j$，由此得到 $x_{mj}/s_j = \frac{r_{0j}}{r_{mj}}e^{-\mathrm{j}\kappa(r_{mj}-r_{0j})}$。

这一定义等价于把待求 $s_j$ 规定为“**第 $j$ 格声源独自在公共参考点 $\vec r_0$ 处贡献的复声压**”。因此后续求出的均方源强 $q_j=\mathbb{E}[|s_j|^2]$ 直接带有参考点均方声压量纲 $\mathrm{Pa}^2$（详见 [Sarradj 2012](https://doi.org/10.1155/2012/292695)）。

**30 秒近场幅相口算**：取 $c=343\,\mathrm{m/s}$、$f=857.5\,\mathrm{Hz}$（波长 $\lambda=0.40\,\mathrm{m}$、$\kappa=5\pi\,\mathrm{rad/m}$），参考距 $r_{0j}=0.50\,\mathrm{m}$。较近的麦 1 距源 $r_{1j}=0.40\,\mathrm{m}$（$\Delta r_{1j}=-0.10\,\mathrm{m}$），较远的麦 2 距源 $r_{2j}=0.60\,\mathrm{m}$（$\Delta r_{2j}=+0.10\,\mathrm{m}$），代入式(12-2)可得：

$$a_{1j}=\frac{0.50}{0.40}e^{+\mathrm{j}\pi/2}=+1.25\,\mathrm{j},\qquad a_{2j}=\frac{0.50}{0.60}e^{-\mathrm{j}\pi/2}\approx -0.833\,\mathrm{j}.$$

白话解读：麦 1 比参考点近 $1/4$ 波长，波前早到 $90^\circ$（$+\mathrm{j}$）且声压放大至 $1.25$ 倍；麦 2 远 $1/4$ 波长，波前晚到 $90^\circ$（$-\mathrm{j}$）且声压缩至 $0.833$ 倍。在全书前向傅里叶核 $e^{-\mathrm{j}2\pi ft}$ 下，晚到达对应负相位；[第 5 章](05_beamforming.md)远场正角公式之所以现正指数，是因为迎波阵元更早收到波前（$\Delta r_{mj}=-d\sin\theta<0$），负负得正，近远场符号完全统一。移动公共参考点 $\vec r_0 \to \vec r_1$ 时，物理录音 $\vec a_j s_j$ 不变，传播向量与源强互为倒数缩放（见 [E12-12](#e12-12)）。

<a name="sec-12-3"></a>

### 12.3 从同步录音形成互谱矩阵

#### 一次外积保存了什么

声学成像不在单帧波形上求解，而是跨 $L$ 个时间快拍累积二阶统计量——**互谱矩阵（CSM）**：

$$\begin{aligned}
\mathbf R&=\mathbb{E}[\vec x\vec x^H],\\
\hat{\mathbf R}&=\frac{1}{L}\sum_{\ell=1}^L\vec x_\ell\vec x_\ell^H.
\end{aligned}\tag{12-3}$$

把双麦单快拍外积展开为 $\begin{pmatrix}|x_{1,\ell}|^2 & x_{1,\ell}x_{2,\ell}^*\\ x_{2,\ell}x_{1,\ell}^* & |x_{2,\ell}|^2\end{pmatrix}$，就能把 CSM 看作一张记录所有麦克风两两配合的“关系表”：主对角格子记录每支麦自己的功率，非对角格子互为共轭，模长是幅度积、辐角精确保存通道间相位差 $\angle x_{1,\ell}-\angle x_{2,\ell}$。

对任意复权重 $\vec v$，二次型 $\vec v^H\hat{\mathbf R}\vec v = \frac{1}{L}\sum_\ell |\vec v^H\vec x_\ell|^2 \ge 0$ 恒非负。这说明完整 CSM 必为**厄米半正定矩阵（$\hat{\mathbf R}\succeq 0$）**，保证朝任何方向扫描都不会算出负功率。

用单频正弦构造校验算例时，切记区分**峰值复幅度 $\vec z_\ell$** 与**均方复系数 $\vec s_\ell=\vec z_\ell/\sqrt{2}$**：对于 $(0, f_s/2)$ 内部实正弦，余弦平方整周期均值为 $1/2$，需在外积前除以 $2$ 才与时域均方功率一致（直流 $f=0$ 与 Nyquist $f=f_s/2$ 不除 $2$，见 [E12-01](#e12-01)）：

$$\begin{aligned}
\mathbf R_{\mathrm{tone}}
&=\frac{1}{2L}\sum_{\ell=1}^{L}\vec z_\ell\vec z_\ell^H\\
&=\frac{1}{L}\sum_{\ell=1}^{L}\vec s_\ell\vec s_\ell^H.
\end{aligned}\tag{12-4}$$

![图163：互谱矩阵 Welch 分段外积平均流程与对角自噪/非对角相位解剖](../figures/fig163_csm_welch_diagonal_anatomy.png)

读图 163 一眼看透 Welch 分段外积平均与 $8\times 8$ CSM 的物理结构：

- **子图 (a) Welch 分段外积平均**：$M$ 路时域录音按 $50\%$ 重叠分帧加窗做 FFT，对频域快拍 $\vec x[k,\ell]$ 求外积并跨 $L$ 帧平均，压低随机交叉项，分解出“$\sum_s q_s\vec a_s\vec a_s^H$（信号空间项）+ $\sigma_v^2\mathbf I$（独立自噪项）”。
- **子图 (b) $8\times 8$ 厄米互谱矩阵对称解剖**：各通道互不相关的电子与湍流自噪声全部堆在**红色主对角线（$m=n$）**上（后续 §12.6 对角去零 DR 将其置零）；蓝色非对角区域严格满足厄米共轭对称 $|\hat R_{mn}|=|\hat R_{nm}|$（如图中 $(3,6)$ 与 $(6,3)$ 同为 $1.3$，$(5,8)$ 与 $(8,5)$ 同为 $1.1$），完整承载全部阵元空间相位差。

#### Welch 单边谱与非相干源假设 `[★★ 进阶选读]`

宽带录音对每帧 $N$ 点加实窗 $v[n]$（窗能量 $U=\sum_{n=0}^{N-1}v[n]^2$）做未归一化 FFT 得 $\vec X[k,\ell]$，在单边频格 $0\le k\le \lfloor N/2\rfloor$ 上定义单边互功率谱密度 $\mathbf S[k]$（单位 $\mathrm{Pa}^2/\mathrm{Hz}$）与单频格均方功率矩阵 $\mathbf R_{\mathrm{bin}}[k]$（单位 $\mathrm{Pa}^2$）：

$$\begin{aligned}
\hat{\mathbf R}_X[k]
&=\frac{1}{L}\sum_{\ell=1}^{L}\vec X[k,\ell]\vec X[k,\ell]^H,\\
\mathbf S[k]&=\frac{\varepsilon_k}{f_s U}\hat{\mathbf R}_X[k],\\
\mathbf R_{\mathrm{bin}}[k]&=\mathbf S[k]\Delta f,\qquad
\Delta f=\frac{f_s}{N}.
\end{aligned}\tag{12-5}$$

式中单边折叠因子 $\varepsilon_k$ 在内部正频点（$1\le k < N/2$）取 $2$ 以合拢对称负频能量，在直流（$k=0$）和偶数 $N$ 的 Nyquist 端点（$k=N/2$）取 $1$（核验见 [E12-11](#e12-11)）。由离散 Parseval 定理，对全部单边频格对角元求和，精确还原时域**窗平方加权均方值**，采用 $50\%$～$75\%$ 重叠可避免非平稳瞬态落入窗端零值死区。

把式(12-1)代入总体二阶矩，在源与底噪二阶正交（$\mathbb{E}[\vec s\vec v^H]=\mathbf 0$）时得 $\mathbf R = \mathbf A\mathbf R_{ss}\mathbf A^H + \mathbf R_{nn}$。标准 DAMAS 与基础 CMF 进一步引入**非相干源假设**：不同格点的声源互不相干（$j\ne h$ 时 $\mathbb{E}[s_j s_h^*]=0$），使源协方差退化为实非负对角阵 $\mathbf R_{ss}=\operatorname{diag}(q_1,\ldots,q_J)$，观测 CSM 分解为各格秩一模板的非负线性叠加：

$$\begin{aligned}
\mathbf R&=\sum_{j=1}^{J}q_j\vec a_j\vec a_j^H+\mathbf R_{nn},\\
q_j&=\mathbb{E}[|s_j|^2]\ge 0.
\end{aligned}\tag{12-6}$$

这里务必避开一个常见直觉误区：**时域正交不等于频域不相干**。同频余弦与正弦波整周期实内积为零，但其单频复互谱为纯虚非零值（$100\%$ 相干），硬套非相干反演会解出负源强（见 [E12-03](#e12-03)）。

<a name="sec-12-4"></a>

### 12.4 扫描图为什么出现主瓣和旁瓣

#### 扫描二次型与点扩散函数（PSF）

像探照灯一样逐格扫描候选点 $i=1,\ldots,J$：用空间权重 $\vec w_i$ 计算输出 $y_i=\vec w_i^H\vec x$，其均方功率即常规扫描二次型：

$$\begin{aligned}
b_i&=\mathbb{E}[|y_i|^2]
=\vec w_i^H\mathbb{E}[\vec x\vec x^H]\vec w_i
=\vec w_i^H\mathbf R\vec w_i.
\end{aligned}\tag{12-7}$$

为让扫描读数直接对齐参考点均方声压尺度，本章默认采用**单位匹配响应权重**（在等幅远场退化为 $\vec a_i/M$）：

$$\begin{aligned}
\vec w_i&=\frac{\vec a_i}{\vec a_i^H\vec a_i},\\
\vec w_i^H\vec a_i&=1.
\end{aligned}\tag{12-8}$$

把非相干多源模型式(12-6)代入式(12-7)，即可得到扫描图 $\vec b$ 与真实源强 $\vec q$ 之间的线性卷积关系：

$$\begin{aligned}
b_i&=\sum_{j=1}^J q_j|\vec w_i^H\vec a_j|^2+b_{n,i},\\
P_{ij}&=|\vec w_i^H\vec a_j|^2,\qquad
b_{n,i}=\vec w_i^H\mathbf R_{nn}\vec w_i,\\
\vec b&=\mathbf P\vec q+\vec b_n.
\end{aligned}\tag{12-9}$$

看清下标分工：$P_{ij}=|\vec w_i^H\vec a_j|^2$ 的第 $2$ 下标 $j$ 是**真源所在列**，第 $1$ 下标 $i$ 是**扫描观察行**。仅在第 $j$ 格放一个单位点源时，它在整张网格上留下的模糊光斑正是 $\mathbf P$ 的第 $j$ 列——即**点扩散函数（PSF）**。因为有限孔径下不同格点的传播向量无法处处正交，点源能量会向四周溢出，形成有限宽度的**主瓣**与远处的**旁瓣**；近场下 PSF 随源位置变化，因此式(12-9)是稠密线性方程，不能直接套用二维 FFT 循环反卷积。

#### 贯穿全章的双麦两格锚点手算

设定双麦（$M=2$）、两格（$J=2$）锚点算例：

$$\begin{aligned}
\vec a_1&=\begin{pmatrix}1\\1\end{pmatrix},\qquad
\vec a_2=\begin{pmatrix}1\\e^{-\mathrm{j}2\pi/3}\end{pmatrix},\\
\vec w_i&=\frac{\vec a_i}{2}\quad(i=1,2),\qquad
\vec q=\begin{pmatrix}1\\1/4\end{pmatrix}.
\end{aligned}\tag{12-10}$$

代入 $e^{-\mathrm{j}2\pi/3}=-1/2-\mathrm{j}\sqrt{3}/2$，得复内积 $\vec w_1^H\vec a_2=\frac{1}{4}-\mathrm{j}\frac{\sqrt{3}}{4}$，逐元素取模平方得跨格旁瓣串扰 $P_{12}=P_{21}=(1/4)^2+(\sqrt{3}/4)^2=1/4$。在无噪条件下：

$$\begin{aligned}
\mathbf P&=\begin{pmatrix}1&1/4\\1/4&1\end{pmatrix},\\
\vec b&=\mathbf P\vec q
=\begin{pmatrix}1 + \frac{1}{4}\times\frac{1}{4}\\
\frac{1}{4}\times 1 + \frac{1}{4}\end{pmatrix}
=\begin{pmatrix}17/16\\1/2\end{pmatrix}.
\end{aligned}\tag{12-11}$$

结果一眼揭示“脏图”为何失真：真值原本是 $[1, 0.25]^\top$，扫描读数却成了 $[1.0625, 0.50]^\top$——弱源格被强源旁瓣垫高了整整一倍！若直接把扫描两格相加得 $1.5625$，比真实总源强 $1.25$ 多算了 $25\%$ 的重复串扰账。图 62 将两格手算与二维 $441$ 格近场圆阵扫描并排对照。

![图62：声学成像的点扩散响应与二维常规扫描图](../figures/fig62_imaging_psf.png)

读图 62 的四个子图：(a) 为半径 $0.2\,\mathrm{m}$ 的 $8$ 麦圆环阵与 $z=0.6\,\mathrm{m}$ 处的 $21\times 21$ 扫描面（红星标出左侧强源 $1.0$ 与右侧弱源 $0.25$）；(b) 展示式(12-11)的 $2\times 2$ PSF 矩阵；(c) 在 $4\,\mathrm{kHz}$ 下仅点亮左强源，其弧形旁瓣在右侧弱源位置垫起约 $0.255$ 底色；(d) 同时点亮双源后，强源旁瓣斜坡把右侧弱源局部峰（黄叉）向外推偏了一个网格步长（$30\,\mathrm{mm}$，见 [E12-05](#e12-05)）。图 164 进一步对比了传播与阵元失配对脏图和反演的破坏。

![图164：传播与阵元失配对常规扫描主瓣与非负反演源强的影响](../figures/fig164_imaging_model_mismatch.png)

读图 164：(a) 沿 $z=35\,\mathrm{cm}$ 扫描面横向切线对比，误用远场平面波（红虚线）或叠加 $\pm 12\,\mathrm{mm}$ 阵元位置误差（橙点划线）都会令主瓣下坠偏位；(b) 两格非负反演在 $22^\circ$ 相位失配下歪曲为 $[0.88, 0.45]$，在完全相干源下整体高估为 $[1.20, 0.45]$（详见 §12.9）。

#### 未知深度三维扫描：Sarradj 四类导向权重 `[★★ 进阶选读]`

把扫描面扩到未知深度 $z$ 的三维空间时，因球面波向量范数 $\|\vec a_i\|_2$ 在浅处更小，式(12-8)的权重范数 $\|\vec w_i\|_2=1/\|\vec a_i\|_2$ 在浅处越放越大，会把真源峰位拉向靠近阵列的浅深度侧。[Sarradj 2012](https://doi.org/10.1155/2012/292695) 对比了四类经典导向权重（Acoular `steer_type` 命名）：

| 约定与 Acoular 名称 | 导向权重表达式 | 无噪单源 3D 峰位 | 真源位源强读数 | 远场退化（$\lvert a_{mi}\rvert=1$） |
|---|---|---|---|---|
| Formulation I（`classic`） | $w_{mi}^{\mathrm{I}} = \frac{1}{M}e^{-\mathrm{j}\kappa\Delta r_{mi}}$ | **无偏**（等幅加权，WNG 次于 IV） | 有偏 | $\vec a_i/M$ |
| Formulation II（`inverse`） | $w_{mi}^{\mathrm{II}} = \frac{1}{M}\frac{r_{mi}}{r_{0i}}e^{-\mathrm{j}\kappa\Delta r_{mi}}$ | 有偏 | 无偏（$\vec w_i^H\vec a_i=1$） | $\vec a_i/M$ |
| Formulation III（`true level`，式(12-8)） | $\vec w_i^{\mathrm{III}} = \vec a_i/\|\vec a_i\|_2^2$ | 有偏 | **无偏且 WNG 最优** | $\vec a_i/M$ |
| Formulation IV（`true location`） | $\vec w_i^{\mathrm{IV}} = \vec a_i/(\sqrt{M}\|\vec a_i\|_2)$ | **无偏**（固定范数 $1/\sqrt{M}$） | 有偏（$\frac{\|\vec a_j\|_2^2}{M}q_j$） | $\vec a_i/M$ |

可见不存在同时保证三维未知深度“峰位无偏”与“源强无偏”的固定常规权重。工程上对平坦机械面常先用激光测距或 CAD 锁定二维发声面，再用式(12-8)兼顾定位与定量。

<a name="sec-12-5"></a>

### 12.5 从 PSF 方程学习 DAMAS 与 NNLS

#### 为什么不能直接求 $\mathbf P^{-1}\vec b$

实际成像中网格数 $J$ 常达数百上千，而 $M$ 支麦克风的互谱矩阵最多提供 $M^2$ 个实自由度，因此 $\mathbf P$ 既严重秩亏又高度病态。无约束直接求逆会剧烈放大统计涨落，算出物理上荒谬的**负声源功率**互相正负抵消去硬凑脏图。既然独立源均方功率 $q_j\ge 0$ 物理非负，[Brooks 与 Humphreys 2004](https://ntrs.nasa.gov/api/citations/20040073464/downloads/20040073464.pdf) 提出 **DAMAS** 算法：从全零初值 $\vec q^{(0)}=\vec 0$ 起步，按格逐一扣除其余格点泄漏的旁瓣、除以自响应 $P_{ii}$ 并将负值截断归零：

$$\begin{aligned}
t_i&=b_i-\sum_{j\ne i}P_{ij}\tilde q_j,\\
q_i&\leftarrow\max\left\{0,\frac{t_i}{P_{ii}}\right\}.
\end{aligned}\tag{12-12}$$

其中 $\tilde q_j$ 总是取当前已算出的最新值（就地更新，即投影 Gauss–Seidel 迭代）。为消除网格遍历顺序偏置，原论文规定**完整一轮 DAMAS 包含前向（$1\to J$）与反向（$J\to 1$）两次单向遍历**。

将式(12-11)两格算例代入式(12-12)手算三次前向遍历，其中 $P_{11}=P_{22}=1,\; P_{12}=P_{21}=1/4$ 且 $\vec b=[17/16,\,1/2]^\top$，可以清楚看见旁瓣如何逐轮消退：

| 前向单向遍历次数 | $q_1$（真值 $1.00$） | $q_2$（真值 $0.25$） |
|---|---:|---:|
| 1 | $17/16 = 1.0625$ | $15/64 = 0.2344$ |
| 2 | $257/256 = 1.0039$ | $255/1024 = 0.2490$ |
| 3 | $4097/4096 \approx 1.0002$ | $4095/16384 \approx 0.2499$ |

仅 3 轮就已精确到万分之三以内。为什么邻格靠得很近时 DAMAS 会变慢？记误差 $e_i^{(t)} = q_i^{(t)} - q_i^\star$，在两格正象限内点无截断时，第 $2$ 格误差经 $P_{12}/P_{11}$ 传给第 $1$ 格、再经 $P_{21}/P_{22}$ 弹回第 $2$ 格，满足一步递推 $e_2^{(t+1)} = \rho_{\mathrm{GS}}\,e_2^{(t)}$，其中收敛收缩因子为两列归一化相关度 $\rho_{12}=|\vec a_1^H\vec a_2|^2/(\|\vec a_1\|_2^2\|\vec a_2\|_2^2)$ 的平方：

$$\rho_{\mathrm{GS}} = \frac{P_{12}P_{21}}{P_{11}P_{22}} = \rho_{12}^2.$$

在两格锚点例中 $\rho_{12}=1/4$，每轮误差直缩 $1/16$；但若两格靠得极近使 $\rho_{12}=0.99$，每轮仅收缩 $0.9801$，就需要数百轮才收敛（见 [E12-02](#e12-02)）。

#### 扫描域 NNLS 与 KKT 条件 `[★★ 进阶选读]`

当观测含噪或离网格使 $\mathbf P\vec q=\vec b$ 无精确非负解时，**扫描域非负最小二乘（NNLS）**显式最小化整张脏图的平方残差：

$$\min_{\vec q\ge 0}\;\frac{1}{2}\|\mathbf P\vec q-\vec b\|_2^2.\tag{12-13}$$

记梯度 $\vec u = \mathbf P^\top(\mathbf P\vec q - \vec b)$。正如开口向上的抛物线撞上 $q_i\ge 0$ 左墙，内点最优点（$q_i>0$）切线必水平（$u_i=0$），边界锁死点（$q_i=0$）向右斜率必非负（$u_i\ge 0$），合写为 KKT 一阶充要条件（详证见[数学工具箱 M-15](../deep-dives/math-toolbox.md#card-m15)）：

$$\begin{gathered}
\vec q\ge 0,\qquad \vec u\ge 0,\\
q_i u_i=0\quad\text{对每个 }i=1,\ldots,J.
\end{gathered}\tag{12-14}$$

需要注意，DAMAS 固定点并不等同于扫描域 NNLS 最优解：取 $\vec b=[1,0]^\top$，DAMAS 停在 $[1,0]^\top$（扫描残差 $1/16$），而扫描域 NNLS 略微调小 $q_1$ 停在 $[16/17,0]^\top$（扫描残差 $1/17$）；§12.7 将揭示 DAMAS 真正对应的凸目标。图 165 先把 DAMAS 从脏图逐轮收敛与下一节对角去零（DR）的负旁瓣并排展示。

![图165：DAMAS 非负反卷积收敛过程与对角去零产生负旁瓣的物理机制](../figures/fig165_damas_convergence_dr_lobes.png)

读图 165 对照两类核心机理：

- **子图 (a) DAMAS 非负反卷积迭代收敛**：灰色虚线为 **DAS 脏图（输入观测）**，呈现胖主瓣与旁瓣；跑至 **DAMAS 10 轮**（橙点划线）主峰已大幅收窄；跑至 **DAMAS 200 轮**（绿实线）旁瓣清零，双峰精准命中蓝点标出的真实源强。
- **子图 (b) 对角去零（DR）负旁瓣成因**：蓝虚线为含自噪底的完整 CSM 扫描，处处非负；红实线做对角去零后矩阵失去半正定性，抬升主峰对比度的同时，旁瓣区二次型跌破零线（淡红阴影区）。

<a name="sec-12-6"></a>

### 12.6 对角去零：少一种污染，也少一部分目标

#### 为什么对角去零能清走风洞自噪声

风洞中高速气流掠过麦克风保护网会产生强烈局部湍流自噪声。只要阵元间距大于湍流相关尺度，各麦自噪声彼此独立，$\mathbf R_{vv}=\operatorname{diag}(\sigma_1^2,\ldots,\sigma_M^2)$ 全部落在 CSM 主对角线上，非对角互谱干净无污。工程上因此普遍采用**对角去零（Diagonal Removal，DR，文献亦称对角删除）**，将观测 CSM 主对角直接清零：

$$\begin{gathered}
\mathbf D_R=\operatorname{diag}(R_{11},\ldots,R_{MM}),\\
\mathbf R_{\mathrm{trim}}=\mathbf R-\mathbf D_R.
\end{gathered}\tag{12-15}$$

**30 秒 $3\times 3$ CSM 对角去零口算例**：假设 $M=3$ 支等幅麦克风对准正前方单位源 $\vec a=[1,1,1]^\top$（真源强 $q=1$），且每支麦叠有强独立自噪声 $\sigma_v^2=2$。

1. **完整 CSM（9 格全算）**：$\mathbf R = \vec a\vec a^H + 2\mathbf I_3 = \begin{pmatrix}3&1&1\\1&3&1\\1&1&3\end{pmatrix}$。用等权权重 $\vec w=[1/3,\,1/3,\,1/3]^\top$ 扫描，相当于把 $9$ 个格子全部加起来除以 $9$：
   $$b_{\mathrm{full}} = \frac{3\times 3 + 6\times 1}{9} = \frac{15}{9} = 1.67,$$
   底噪把读数虚抬了 $+0.67$（$+67\%$）。
2. **主对角置零（9 格挖 3 格剩 6 格）**：把 $3$ 个红色对角格清零得 $\mathbf R_{\mathrm{trim}} = \begin{pmatrix}0&1&1\\1&0&1\\1&1&0\end{pmatrix}$，自噪声整块消失，但目标自身的 $3$ 个对角自功率格也一起被挖走，未补偿扫描缩水为 $b_{\mathrm{DR,raw}} = 6/9 = 2/3$。
3. **补回缺失比例**：$9$ 个格里留了 $6$ 个，乘回补偿因子 $\gamma = 9/6 = 3/2 = M/(M-1)$，立刻精准还原 $b_{\mathrm{DR}} = \frac{3}{2}\times\frac{2}{3} = 1.00 = q$！

#### 为什么会出现负扫描值与非等幅精确补偿因子

挖掉主对角正能量后，$\mathbf R_{\mathrm{trim}}$ 迹为零、必含负特征值（不再半正定）。用 $2\times 2$ 矩阵 $\mathbf R_{\mathrm{trim}}=\begin{pmatrix}0&1/2\\1/2&0\end{pmatrix}$ 配反相权重 $\vec w=[1/2,-1/2]^\top$ 即可心算：$b = \vec w^H\mathbf R_{\mathrm{trim}}\vec w = -1/4 < 0$。负值仅代表跨通道互相关在该方向反相抵消，并非存在“负声能”；绘制 dB 热力图时可截断到色标下限，但送入去对角反演前必须保留有符号原始值。

同时，PSF 必须同步扣掉各通道自功率项：$P_{\mathrm{DR,raw},ij} = |\vec w_i^H\vec a_j|^2 - \sum_{m=1}^M |w_{mi}|^2|a_{mj}|^2$（跨格耦合弱于自功率减项时即现负旁瓣）。令真源格补偿后自响应 $P_{\mathrm{DR},ii} = \gamma_i P_{\mathrm{DR,raw},ii} = 1$，就解出适用于近场不等幅阵列的精确格点补偿因子：

$$\gamma_i=
\frac{(\vec a_i^H\vec a_i)^2}
{(\vec a_i^H\vec a_i)^2-\sum_{m=1}^{M}|a_{mi}|^4}.
\tag{12-16}$$

等幅远场下式(12-16)精确退化为 $M/(M-1)$；但一旦近场通道幅度不等——如双麦 $\vec a=[1,2]^\top$（见 [E12-06](#e12-06) 与图 64(b)）——主对角能量占比高达 $(1^4+2^4)/(1^2+2^2)^2 = 17/25 = 68\%$，直接 DR 后读数暴跌至 $0.32$，硬套远场双麦因子 $2$ 只能拉回 $0.64$（仍低估 $36\%$），必须乘精确因子 $\gamma = 25/(25-17) = 25/8$ 才精确恢复 $1.00$。注意：对角去零无法消除跨通道相关的背景噪声（如大尺度湍流或混响），且 DR 扫描图必须与 DR PSF 成对配套。

<a name="sec-12-7"></a>

### 12.7 保留互谱矩阵：直接拟合源统计模型

#### 从矩阵元素构造字典与 $\sqrt{2}$ 实向量化

常规扫描把 $M\times M$ 复互谱压缩成了 $J$ 个实标量，也可以绕开扫描投影，直接用各格秩一模板 $\mathbf T_j = \vec a_j\vec a_j^H$ 拟合观测 $\hat{\mathbf R}$ 的全部元素——这就是**协方差矩阵拟合（CMF）**。把矩阵按列拉直记为 $\operatorname{vec}(\cdot)$，利用列向 Khatri–Rao 积 $\diamond$（详见[数学工具箱 M-07](../deep-dives/math-toolbox.md#card-m07)），矩阵域非负最小二乘写为：

$$\begin{aligned}
\vec c&=\operatorname{vec}(\hat{\mathbf R}),\\
\vec h_j&=\operatorname{vec}(\vec a_j\vec a_j^H)=\vec a_j^*\otimes\vec a_j,\\
\mathbf H&=[\vec h_1,\ldots,\vec h_J]=\mathbf A^*\diamond\mathbf A,\\
\min_{\vec q\ge 0}\;&\|\mathbf H\vec q-\vec c\|_2^2.
\end{aligned}\tag{12-17}$$

大白话速译：`vec` 就是把矩阵竖着按列抄成一长条；$\vec a_j^*\otimes\vec a_j$ 只是单格模板 $\vec a_j\vec a_j^H$ 拉直后的简写；$\mathbf H$ 是把 $J$ 格模板条并排拼成的大表；目标 $\|\mathbf H\vec q-\vec c\|_2^2$ 就是残差矩阵 $\mathbf E=\sum_j q_j\vec a_j\vec a_j^H-\hat{\mathbf R}$ 所有格子模平方之和 $\|\mathbf E\|_F^2$。

要送入只吃实数的 NNLS 求解器，利用厄米矩阵上下三角共轭对称（$|E_{nm}|^2=|E_{mn}|^2$）合并同类项：

$$\begin{aligned}
\|\mathbf E\|_F^2&=\sum_{m=1}^{M}E_{mm}^2
+2\sum_{1\le m<n\le M}(\operatorname{Re} E_{mn})^2\\
&\quad+2\sum_{1\le m<n\le M}(\operatorname{Im} E_{mn})^2.
\end{aligned}\tag{12-18}$$

因此实列向量须由 $M$ 个实对角元、以及**均乘以 $\sqrt{2}$** 的 $\frac{M(M-1)}{2}$ 个上三角实部与虚部拼成（共 $M^2$ 维）。漏乘 $\sqrt{2}$ 会使跨通道相位互谱权重减半，调用通用回归时还须关闭常数截距项（见 [E12-10](#e12-10) 与图 64(c)）。

#### DAMAS 固定点与完整 CSM 拟合的等价性 `[★★★ 专题深化]`

[Chardon 等 2021](https://gilleschardon.fr/papers/damascmf.pdf) 证明：在**完整 CSM** 与**式(12-8)匹配权重**下，未松弛 DAMAS 迭代的每一步恰是在对完整 CSM 目标 $F(\vec q)=\|\mathbf E_q\|_F^2$ 做单坐标下降！记模板 Gram 矩阵 $G_{ij}=\operatorname{tr}(\mathbf T_i^H\mathbf T_j)=|\vec a_i^H\vec a_j|^2$、一次项 $\beta_i=\vec a_i^H\hat{\mathbf R}\vec a_i$ 与正定对角行尺度阵 $\Lambda_{a,ii}=(\vec a_i^H\vec a_i)^2>0$，由迹循环律直接可得：

$$\begin{aligned}
G_{ij}&=|\vec a_i^H\vec a_j|^2,\qquad
\beta_i=\vec a_i^H\hat{\mathbf R}\vec a_i,\\
\Lambda_{a,ii}&=(\vec a_i^H\vec a_i)^2>0,\\
\mathbf G&=\boldsymbol\Lambda_a\mathbf P,\qquad
\vec\beta=\boldsymbol\Lambda_a\vec b.
\end{aligned}\tag{12-19}$$

由此把完整 CSM 平方残差展开为凸二次函数：

$$\begin{aligned}
F(\vec q)&=\|\mathbf E_q\|_F^2\\
&=\vec q^\top\mathbf G\vec q-2\vec\beta^\top\vec q
+\|\hat{\mathbf R}\|_F^2.
\end{aligned}\tag{12-20}$$

单坐标求极小值时，分子分母同约正尺度 $\Lambda_{a,ii}$：

$$\begin{aligned}
q_i&\leftarrow\max(0,r_i^G/G_{ii})
=\max\bigl(0,(\Lambda_{a,ii}r_i^P)/(\Lambda_{a,ii}P_{ii})\bigr)\\
&=\max(0,r_i^P/P_{ii}).
\end{aligned}\tag{12-21}$$

这与 DAMAS 式(12-12)逐字一致！而扫描域 NNLS 的海森矩阵是 $\mathbf P^\top\mathbf P\ne\mathbf G$，所以两类目标并不相同。沿用式(12-10)字典并取离网格观测 $\mathbf R=\vec v\vec v^H$（$\vec v=\sqrt{4/3}[1,e^{\mathrm{j}\pi/3}]^\top$）：

$$\begin{gathered}
\mathbf G=\begin{pmatrix}4&1\\1&4\end{pmatrix},\qquad
\vec b=\begin{pmatrix}1\\0\end{pmatrix},\\
\vec\beta=\boldsymbol\Lambda_a\vec b=[4,\;0]^\top,\qquad
\|\mathbf R\|_F^2=\frac{64}{9}.
\end{gathered}\tag{12-22}$$

两个凸二次目标在非负象限显式为：

$$\begin{aligned}
F(q_1,q_2)&=4q_1^2+2q_1q_2+4q_2^2-8q_1+\frac{64}{9},\\
S(q_1,q_2)&=\left(q_1+\frac{q_2}{4}-1\right)^2+\left(\frac{q_1}{4}+q_2\right)^2.
\end{aligned}\tag{12-23}$$

在边界 $q_2=0$ 上，$F$ 在 $[1,0]^\top$（DAMAS 固定点）取最小 $28/9\approx 3.111$，而 $S$ 在 $[16/17,0]^\top$ 取最小 $1/17\approx 0.0588$（去对角分支同样有各自不同的边界解，详算见 [E12-15](#e12-15)）。图 75 直观画出两族旋转椭圆等值线与 $q_2=0$ 边界的不同切点。

![图75 两种成像目标的非负等值线与不同最小点](../figures/fig75_imaging_objectives.png)

实际应用中，[Yardibi 等 2008](https://doi.org/10.1121/1.2896754) 在 CMF 中加入单位范数归一化字典 $\tilde{\mathbf A}$、未知白噪声底 $\sigma^2\mathbf I$ 与总能量 $\ell_1$ 预算上限 $\Lambda$（抑制 $J\gg M^2$ 时的伪峰，白噪声分离边界见 [E12-14](#e12-14)）：

$$\begin{aligned}
\mathbf M_d
&=\tilde{\mathbf A}\operatorname{diag}(\vec d)\tilde{\mathbf A}^H
+\sigma^2\mathbf I,\\
\min_{\vec d,\sigma^2}\;&\|\hat{\mathbf R}-\mathbf M_d\|_F^2,\\
\text{s.t.}\;&d_j\ge 0,\;\sigma^2\ge 0,\;\sum_{j=1}^J d_j\le\Lambda.
\end{aligned}\tag{12-24}$$

<a name="sec-12-8"></a>

### 12.8 CLEAN-SC 如何逐次扣除相干成分

#### “剥洋葱去脏点”与完整 CSM 四步剥离

DAMAS 与扫描域 NNLS 强依赖理论自由场 PSF 矩阵 $\mathbf P$；现场一旦存在轻微折射或通道幅相偏差，实测旁瓣就偏离理论 $\mathbf P$，扣不干净的残渣会被误判成新声源。[Sijtsma 2007](https://reports.nlr.nl/server/api/core/bitstreams/813b0521-b37c-4aff-be61-7a8bceaa06d4/content) 提出的 **CLEAN-SC** 换了一套极聪明的“**剥洋葱**”思路（可视化过程同步见 §12.11 图 217(b)）：不靠纸面 PSF 去猜旁瓣，而是直接从当前残差互谱矩阵 $\mathbf D$（初值 $\mathbf D^{(0)}=\hat{\mathbf R}$）中提取与最强峰 $p$ **空间相干的真实通道向量 $\vec h$**，把最强源连同它在实测通道里造出的整套旁瓣一起剥掉！

单轮完整 CSM CLEAN-SC 只需四行公式（循环增益 $0<\phi\le 1$，工程常取 $0.5$～$0.6$，并在干净图峰位 $p$ 累加 $\phi B$）：

$$\begin{aligned}
B&=\vec w_p^H\mathbf D\vec w_p,\\
\vec h&=\frac{\mathbf D\vec w_p}{B},\\
\mathbf G_{\mathrm{sc}}&=B\vec h\vec h^H,\\
\mathbf D_{\mathrm{next}}&=\mathbf D-\phi\mathbf G_{\mathrm{sc}}.
\end{aligned}\tag{12-25}$$

为什么 $\vec h=\mathbf D\vec w_p/B$ 能直接抓出主导源的真实传播向量？因为 $\mathbf D\vec w_p = \mathbb{E}[\vec x y_p^*]$ 正是各麦信号与峰值波束输出 $y_p=\vec w_p^H\vec x$ 的互相关向量：当其他方向被波束压低时，$\mathbf D\vec w_p\approx q_p\vec g_p$、$B\approx q_p$，相除便忠实复原了带实测微扰的真实通道结构 $\vec g_p$。

**10 行纯 NumPy 核心微代码（CSM → 可选对角去零 → DAS 脏图 → CLEAN-SC 剥离）**：把前四节全部核心算法浓缩进 10 行可读代码，复制即跑（默认按式(12-10)双源运行，输出脏图 `[1.0625, 0.5000]` 与两轮剥离净图）：

```python
import numpy as np

def imaging_core(X, A, n_iter=2, phi=1.0, use_dr=False):
    # X: (M, L) 单频多帧 STFT 观测; A: (M, J) 候选格传播字典
    R = (X @ X.conj().T) / X.shape[1]                          # 1. Welch 互谱矩阵 CSM
    W = A / np.sum(np.abs(A) ** 2, axis=0, keepdims=True)      # 2. 单位匹配权重 w_i = a_i / ||a_i||^2
    if use_dr:                                                 # 3. 可选对角去零 + 精确补偿 (式12-16)
        R = R - np.diag(np.diag(R))
        norm2 = np.sum(np.abs(A) ** 2, axis=0)
        gamma = (norm2 ** 2) / (norm2 ** 2 - np.sum(np.abs(A) ** 4, axis=0))
        return np.real(np.einsum("mi,mn,ni->i", W.conj(), R, W)) * gamma, None
    dirty = np.real(np.einsum("mi,mn,ni->i", W.conj(), R, W))  # 4. DAS 脏图 b_i = w_i^H R w_i
    D, clean = R.copy(), np.zeros(A.shape[1])                  # 5. 完整 CSM CLEAN-SC 逐轮剥洋葱
    for _ in range(n_iter):
        b = np.real(np.einsum("mi,mn,ni->i", W.conj(), D, W))
        p = int(np.argmax(b)); B = b[p]
        if B <= 0: break
        h = (D @ W[:, p]) / B
        D -= phi * B * np.outer(h, h.conj()); clean[p] += phi * B
    return dirty, clean
```

在式(12-10)非相干双源例中，$\mathbf R=\begin{pmatrix}5/4 & 7/8+\mathrm{j}\sqrt{3}/8\\ 7/8-\mathrm{j}\sqrt{3}/8 & 5/4\end{pmatrix}$。首轮锁定第 $1$ 格峰值 $B=17/16$，提取相干向量 $\vec h=[1+\mathrm{j}\sqrt{3}/17,\; 1-\mathrm{j}\sqrt{3}/17]^\top$。

取 $\phi=1$ 扣除后，残差 $\mathbf D_{\mathrm{next}}=\frac{3}{17}\begin{pmatrix}1&-1\\-1&1\end{pmatrix}$ 特征值为 $0$ 与 $6/17\ge 0$。注意 $\vec h$ 带上了微小虚部 $\pm\mathrm{j}\sqrt{3}/17$，原因是第 $2$ 源串入波束 $1$ 的 $1/16$ 功率略微拉偏了首轮相干向量（第二轮剥离见 [E12-09](#e12-09)）。

#### 半正定性与删对角 CLEAN-SC 分支 `[★★ 进阶选读]`

只要当前 $\mathbf D\succeq 0$，记单位向量 $\vec u=\mathbf D^{1/2}\vec w_p/\sqrt{B}$，则完整 CSM 剥离满足正交投影分解，保证每轮残差永远半正定：

$$\begin{aligned}
\mathbf G_{\mathrm{sc}}&=\mathbf D^{1/2}\vec u\vec u^H\mathbf D^{1/2},\\
\mathbf D-\mathbf G_{\mathrm{sc}}
&=\mathbf D^{1/2}(\mathbf I-\vec u\vec u^H)\mathbf D^{1/2}\succeq 0.
\end{aligned}\tag{12-26}$$

但若先做了对角去零，**不宜把 $\mathbf D_{\mathrm{trim}}$ 直接代入式(12-25)**。主对角清零丢失了主导源自身通道自功率，须用补偿后权重 $\vec w_{\mathrm{DR},p}=\sqrt{\gamma_p}\,\vec w_p$ 与对角阵 $\mathbf D_{\vec h}=\operatorname{diag}(|h_1|^2,\ldots,|h_M|^2)$ 运行 Sijtsma 的内层不动点迭代补回自功率，再扣除无对角相干矩阵 $\mathbf G_{\mathrm{sc,DR}}=B(\vec h\vec h^H-\mathbf D_{\vec h})$：

$$\vec h=
\frac{\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}/B+\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}
{\sqrt{1+\vec w_{\mathrm{DR},p}^H\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}}.
\tag{12-27}$$

对角去零后矩阵不定，DR CLEAN-SC 不再享有式(12-26)的半正定保证，一旦剩余最大峰 $B\le 0$ 必须停机。

<a name="damas-联合反演与-clean-sc-相干剥离直观对比"></a>

#### 直观对比：DAMAS 联合反演与 CLEAN-SC 相干剥离

图 110 基于 $12$ 麦线阵直观对比扫描域 NNLS 与 CLEAN-SC，场景设为 $4\,\mathrm{kHz}$、$z=1.2\,\mathrm{m}$，含强源 $0\,\mathrm{dB}$ 与弱源 $-11\,\mathrm{dB}$：常规 DAS 蓝线受强源旁瓣拖偏把弱源峰推偏一格；子图 (a) 扫描域 NNLS 红竖线精确复原 $0\,\mathrm{dB}$ 与 $-11\,\mathrm{dB}$；子图 (b) CLEAN-SC 首轮剥掉强峰后，橙色残差中旁瓣大幅塌陷、弱源立刻浮现。

![图110：同一双源场景中的扫描域 NNLS 与 CLEAN-SC 相干剥离](../figures/fig110_damas_vs_cleansc.png)

<a name="sec-12-9"></a>

### 12.9 哪些条件改变后，漂亮的图会误导

热力图看起来“干净锐利”绝不等于物理真值准确。现场最常见的四类误导源分别是：**源间相干、字典整体不可辨识、离网格与轴向失焦、坏道与快拍不足**。

1. **相干双源（零扫描残差仍可错解）**：沿用式(12-10)几何，令两源发出完全正相干信号 $\vec s=\alpha[1,1/2]^\top$（$\mathbb{E}[|\alpha|^2]=1$）。边际功率虽仍为 $[1,\,0.25]^\top$，但源间干涉打破了式(12-6)非相干假设（记 $\zeta=9+\mathrm{j}3\sqrt{3}$）：

$$\begin{gathered}
\zeta=9+\mathrm{j}3\sqrt{3},\qquad
\mathbf R_{\mathrm{coh}}=\frac{1}{8}
\begin{pmatrix}
18 & \zeta\\
\zeta^* & 6
\end{pmatrix},\\
b_i=\vec w_i^H\mathbf R_{\mathrm{coh}}\vec w_i,\qquad
\vec b=\begin{pmatrix}21/16\\3/4\end{pmatrix}.
\end{gathered}\tag{12-28}$$

若照搬非相干 PSF 方程 $\mathbf P\vec q=\vec b$，解出全正的 $\vec q_{\mathrm{wrong}}=[1.20, 0.45]^\top$ 且扫描残差**精确为零**，但两源均被严重高估；回头检验完整 CSM 相对残差高达 $0.387$（约 $0.39$），立刻暴露相干失配（见 [E12-04](#e12-04)）。同理，刚性壁面强反射声会被 CLEAN-SC 与直达声合并成一个向量一次剥走。

2. **不重复字典列也可能整体不可辨识**：双麦面对单位圆上东西南北四个候选列 $\vec a_j=[1,z_j]^\top$（$z_j\in\{1,\mathrm{j},-1,-\mathrm{j}\}$）时，点亮水平一对 $\{1,-1\}$ 与垂直一对 $\{\mathrm{j},-\mathrm{j}\}$ 生成完全相同的 $2\mathbf I_2$，连 $\ell_1$ 稀疏也无法分辨（见 [E12-16](#e12-16)）。远场等幅 $M$ 麦 ULA 的 CSM 模板最多张成 $2M-1$ 个实维度（去对角后 $2M-2$），远小于 $M^2$，这正是工业阵列普遍采用非规则二维螺旋阵的原因。

3. **离网格分摊与三维轴向景深 `[★★ 进阶选读]`**：声源落在格点间隙会把能量摊到邻格，视野外强源会在边界堆出伪源。对直径 $D$ 的连续填充圆盘，声源横向移动引发线性相位差，轴向失焦仅引发弱得多的二次球面波前曲率差（菲涅耳 $\operatorname{sinc}^2$ 剖面），导致横向瑞利尺度与轴向 $-3\,\mathrm{dB}$ 景深遵循截然不同的标度律：

$$\Delta x \approx 1.22\,\frac{\lambda z}{D},\qquad \Delta z \approx 7.1\,\lambda\left(\frac{z}{D}\right)^2.$$

轴向与横向之比 $\Delta z/\Delta x\approx 5.8(z/D)$ 随距离线性恶化；单圈圆环阵甚至因全部阵元半径相同而对轴上不同深度完全简并（需加中心麦或大张角多视角阵打破）。

4. **坏道与有限快拍**：坏道必须从波形、字典、权重与 CSM 中同步剔除并按有效阵元重新归一，切忌只清零波形而保留原阵元总数分母。

![图63 声学成像模型检查：遍历方向、源互相干、残差与完整CSM剥离](../figures/fig63_imaging_model_checks.png)

读图 63 逐项验明上述诊断（对应 [E12-02](#e12-02)、[E12-04](#e12-04)、[E12-09](#e12-09)）：

- **子图 (a) DAMAS 单向 vs 双向扫描收敛速率**：对数纵轴追踪最大源强误差。每轮包含正反两次遍历的双向扫描（橙虚线）比单向扫描（蓝实线）收敛**约快 2 倍**。在 $J=2$ 特例下，单向与双向每轮均按 $1/16$ 收缩，双向因首轮多更新一次 $q_1$ 保持恒定领先；$J\ge 3$ 时每轮有效更新数接近两倍，公平比较收敛应按实际更新次数对齐。
- **子图 (b) 相干源套用非相干模型时的系统偏差**：实相干系数 $\gamma_{\mathrm{coh}}\in[-1,1]$（区别于式(12-16)的对角去零补偿因子 $\gamma_i$）仅在 $\gamma_{\mathrm{coh}}=0$ 穿过真值 $[1.00,\,0.25]$，正相干高估、负相干低估。
- **子图 (c) 完全相干（$\gamma_{\mathrm{coh}}=1$）下的源强高估**：扫描残差为零却错估为 $[1.20,\,0.45]$，而完整 CSM 相对残差 $0.39$ 直接敲响警钟。
- **子图 (d) CLEAN-SC 迭代剥离与能量守恒**：单源真值 $2.00$（$\phi=0.6$），剩余扫描功率指数衰减，累计剥离功率平滑逼近真值 $2.00$。

<a name="sec-12-10"></a>

### 12.10 地图求和、频带积分和物理单位

完成单频反演后，定量汇报必须守住四条量纲底线（演练见 [E12-08](#e12-08)、[E12-13](#e12-13)）：

1. **点源量直接求和，不乘格面积**：本章 $q_j$ 为每格点源在参考点的均方声压（$\mathrm{Pa}^2$），不相干区域 $\mathcal G$ 的总贡献直接线性相加（只有连续面源密度 $\mathrm{Pa}^2/\mathrm{m}^2$ 才乘网格面积 $\Delta A_j$）：

$$Q_{\mathcal G}=\sum_{j\in\mathcal G}q_j.\tag{12-29}$$

2. **先线性求和，最后再取声压级 dB**：校准至 $\mathrm{Pa}$ 后，声压级（SPL）为

$$\begin{aligned}
L_p&=10\log_{10}\frac{Q}{p_{\mathrm{ref}}^2},\\
p_{\mathrm{ref}}&=20\,\mu\mathrm{Pa}.
\end{aligned}\tag{12-30}$$

例如 $1.00\,\mathrm{Pa}^2$（$93.98\,\mathrm{dB\ SPL}$）与不相干 $0.25\,\mathrm{Pa}^2$（$87.96\,\mathrm{dB\ SPL}$）合成 $1.25\,\mathrm{Pa}^2$（$94.95\,\mathrm{dB\ SPL}$），绝不可把两个分贝数直接平均或相加。

3. **频带积分区分单格功率与功率谱密度**：合并频带 $\mathcal B$ 时，单频格均方功率 $q_j[k]$ 直接求和，功率谱密度 $S_{q,j}[k]$ 须乘频格带宽 $\Delta f_k$（加 A 计权时在线性求和前乘 $|W(f_k)|^2$）：

$$\begin{aligned}
Q_{\mathcal G,\mathcal B}
&=\sum_{k\in\mathcal B}\sum_{j\in\mathcal G}q_j[k]\\
&=\sum_{k\in\mathcal B}\sum_{j\in\mathcal G}S_{q,j}[k]\Delta f_k.
\end{aligned}\tag{12-31}$$

4. **从 $\mathrm{Pa}^2$ 到声功率 $\mathrm{W}$ 需要自由场全向模型**：仅在理想自由场、全向向外球面波条件下才可由参考距 $r$ 与特性阻抗 $\rho c$ 近似换算：

$$W=4\pi r^2\frac{q}{\rho c}.\tag{12-32}$$

反射、遮挡、指向性与气流均会破坏式(12-32)，工程报告默认保留参考点均方声压或标定声压级更可靠。

<a name="sec-12-11"></a>

### 12.11 工业测量、近场声全息（NAH）与先进方法选型

#### Part A：通道标定、风洞气流、旋转机械与声学相机配准

1. **通道幅相校准矩阵 $\mathbf K(f)$**：原始数字向量 $\vec d$ 经复数灵敏度与相位频响校准矩阵 $\mathbf K$ 映射至物理声压 $\vec x$，在统计窗内 $\mathbf K$ 恒定时可直接左右夹乘 CSM（中途发生极性翻转或量程切换必须先逐快拍修正再平均）：

$$\begin{aligned}
\vec x&=\mathbf K\vec d,\\
\mathbf R_{xx}&=\mathbf K\mathbf R_{dd}\mathbf K^H.
\end{aligned}\tag{12-33}$$

![图64 声学成像的通道增益、对角补偿、CSM目标与区域汇总口径](../figures/fig64_imaging_calibration.png)

读图 64 可依次排查四道工程定量陷阱（对应 [E12-07](#e12-07)、[E12-06](#e12-06)、[E12-10](#e12-10)、[E12-08](#e12-08)）：(a) 未校准第 2 路增益 $g$ 令扫描功率按 $((1+g)/2)^2$ 二次漂移，经式(12-33)校准后稳恒为 $1.00$；(b) 非等幅阵列 $\vec a=[1,2]^\top$ 下，直接对角去零（DR）跌至 $0.32$（$-68\%$），盲套远场因子 $2$ 仅回至 $0.64$（$-36\%$），乘式(12-16)精确权重补偿 $25/8$ 才还原 $1.00$。

继续看图 64 后两幅子图：(c) 完整 Frobenius 拟合得基准 $1.64$，半三角漏乘 $\sqrt{2}$ 偏高 $+19\%$ 至 $1.95$，误加截距项跳高 $+52\%$ 至 $2.49$；(d) 正确线性求和取 dB 为 $+0.97\,\mathrm{dB}$，直接累加脏图虚高至 $+1.94\,\mathrm{dB}$，错误平均两源 dB 则偏至 $-3.01\,\mathrm{dB}$。

2. **风洞对流格林函数与剪切层折射**：背景气流沿 $+x$ 以马赫数 $M_a<1$ 流动（$\beta=\sqrt{1-M_a^2}$），源到第 $m$ 麦位移 $\Delta\vec r_{mj}=(\Delta x,\Delta y,\Delta z)^\top$，对流有效传播距离与时间为：

$$\begin{aligned}
r_{c,mj} &= \frac{1}{\beta^2}\!\left(
  -M_a\Delta x + \sqrt{\Delta x^2 + \beta^2(\Delta y^2 + \Delta z^2)}
\right), \\
\tau_{mj} &= \frac{r_{c,mj}}{c}.
\end{aligned}\tag{12-34}$$

在 $M_a=0.2$ 下，顺风有效距离缩为 $L/1.2$、逆风拉长至 $L/0.8$（耗时长 $50\%$），不修正会把汽车后视镜噪声向下游拉偏约 $0.2\,\mathrm{m}$；开口喷流风洞还需叠加 **Amiet（1978）** 薄剪切层折射费马最短时间修正。对高速旋转的风机叶片，**ROSI（Sijtsma 等 2001）**在随叶片旋转系按滞后方程做非均匀重采样去多普勒化，避免静态平均把叶尖热点抹成模糊光环：

$$t_r = t_e + \frac{\|\vec r_m - \vec p_s(t_e)\|_2}{c}.\tag{12-35}$$

3. **螺旋阵列、光学配准视差与超声检漏**：商用声学相机普遍采用 **Underbrink 对数螺旋阵**或黄金角螺旋阵打散规则网格的周期栅瓣。连续填充圆盘的横向瑞利尺度与针孔相机齐次像素投影分别为：

$$\Delta x \approx 1.22\,\frac{\lambda z}{D} = 1.22\,\frac{c\,z}{f D},\tag{12-36}$$

$$\tilde{\vec u}_{\mathrm{px}} \propto \mathbf K_{\mathrm{cam}}\,[\mathbf R_{\mathrm{cam}} \mid \vec t_{\mathrm{cam}}]\,\tilde{\vec p}_j.\tag{12-37}$$

若镜头相对阵心偏置基线 $b_{\mathrm{cam}}$ 且扫描面深度 $\hat z$ 设错，光学叠加斑点会产生视差偏移 $\Delta x_{\mathrm{par}} = b_{\mathrm{cam}}|1 - z/\hat z|$，现场应优先选用阵心同轴镜头并配合激光测距。

对于 $20$～$100\,\mathrm{kHz}$ 工业压缩空气检漏与高压局部放电相机，亚厘米短波长赋予紧凑孔径极高分辨力，但需在式(12-2)中补入大气声吸收因子 $10^{-\alpha_{\mathrm{air}}(f)r_{mj}/20}$（$40$～$100\,\mathrm{kHz}$ 可达 $1$～$3\,\mathrm{dB/m}$），并借助非规则阵与宽带平均压制栅瓣。图 166 将上述四大现场物理机制收在一张全景图中。

![图166：工业声学成像物理全景：黄金角螺旋阵、风洞剪切层折射、光学视差与函数波束形成](../figures/fig166_spiral_shear_parallax_funcbf.png)

#### Part B：函数波束形成、近场声全息（NAH）与方法选型

**1. 函数波束形成（Functional Beamforming，FB，`[★★ 进阶选读]`）**：实时监控常希望免迭代压低旁瓣。[Dougherty 2014](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2014/papers/BeBeC-2014-01.pdf) 对完整半正定 $\mathbf R=\sum_m\lambda_m\vec u_m\vec u_m^H$ 取**特征值 $1/\nu$ 次幂**（$\nu\ge 1$，非逐元素开方），以单位导向 $\tilde{\vec a}_i=\vec a_i/\|\vec a_i\|_2$ 扫描后再取 $\nu$ 次幂还原尺度：

$$\begin{aligned}
\mathbf R^{1/\nu}
&=\sum_{m=1}^{M}\lambda_m^{1/\nu}\vec u_m\vec u_m^H,\\
\tilde{\vec a}_i&=\frac{\vec a_i}{\|\vec a_i\|_2},\qquad
b_{\mathrm{FB},i}(\nu)=\frac{1}{\|\vec a_i\|_2^2}
\bigl(\tilde{\vec a}_i^H\mathbf R^{1/\nu}\tilde{\vec a}_i\bigr)^\nu.
\end{aligned}\tag{12-38}$$

对孤立无噪单源，真源格保持 $b_{\mathrm{FB},1}(\nu)=q_1$，等范数旁瓣按 $P_{i1}^\nu$ 指数下压——例如 $-6\,\mathrm{dB}$ 旁瓣在 $\nu=4$ 时压至 $-24\,\mathrm{dB}$（见图 166(d) 与 [E12-17](#e12-17)）。但 FB 有三条适用边界：① **不支持对角去零**（负特征值令实分数幂失效）；② **破坏多源线性叠加与区域积分守恒**；③ **按 $\eta^\nu$ 指数低估离网格弱源**，如 $\eta=0.8$、$\nu=8$ 时仅剩 $16.8\%$、低估 $-7.75\,\mathrm{dB}$（见 [E12-18](#e12-18)）。

**2. 近场声全息（NAH）：突破半波长衍射极限的倏逝波反演**
前文所有相控阵波束与反卷积方法（DAS / DAMAS / CMF / CLEAN-SC）都在距发声体数个波长以外“远观”：两处发声细节若靠得比半波长 $\lambda/2$ 更近，其远场波前几乎重合，常规阵列根本分不开。想给 $500\,\mathrm{Hz}$（$\lambda\approx 0.69\,\mathrm{m}$）的汽车钣金或扬声器振膜拍出厘米级“振动指纹”，必须切入**近场声全息（NAH）**，即 Nearfield Acoustic Holography（Maynard 等 1985；Williams 1999）。

- **倏逝波指数衰减物理**：将源面（$z=0$）声压做二维空间傅里叶变换，拆成横向波数 $(k_x,k_y)$ 的空间条纹波（细节越细，$k_\parallel=\sqrt{k_x^2+k_y^2}$ 越大）。由自由场亥姆霍兹方程 $k_x^2+k_y^2+k_z^2=\kappa^2$，法向波数 $k_z$ 分裂为两类波——**辐射传播波**（$k_\parallel<\kappa$，粗轮廓）的 $k_z$ 为实数，传向远场不衰减；**近场倏逝波**（$k_\parallel>\kappa$，亚波长细节）的 $k_z=-\mathrm{j}\sqrt{k_\parallel^2-\kappa^2}$ 为纯虚数，声压沿法向按实指数急剧衰减：

$$P(k_x, k_y, z) = P(k_x, k_y, 0)\,\exp\!\left(-z\sqrt{k_x^2 + k_y^2 - \kappa^2}\right),\qquad \sqrt{k_x^2+k_y^2} > \kappa.\tag{12-39}$$

- **测距必须 $z < \lambda/2$ 的近场黄金判据**：代入式(12-39)口算对数衰减：在 $z=\lambda/2$ 时，刚跨过辐射圆的倏逝波（$|k_x|=1.15\kappa$）已衰减 **$-15.5\,\mathrm{dB}$**，高细节倏逝波（$|k_x|=1.6\kappa$，对应 $0.31\lambda$ 尺度）更暴跌 **$-34.1\,\mathrm{dB}$**，退过 $0.8\lambda$ 即跌穿 $-55\,\mathrm{dB}$ 淹没于底噪（远场失明）。因此 NAH 须把阵面紧贴发声体 **$z < \lambda/2$（工程常取 $0.05\lambda$～$0.25\lambda$）** 抢录倏逝波。
- **空间傅里叶反演直觉与正则化**：① 对全息面声压 $p(x,y,z_h)$ 做二维空间 FFT 得 $P(k_x,k_y,z_h)$；② 在 $k$-空间乘逆传播算子 $e^{+\gamma_z z_h}$（$\gamma_z=\sqrt{k_\parallel^2-\kappa^2}$）将衰减倏逝波拉回表面，并由欧拉方程算出法向振速；③ 做二维逆 FFT 重建亚波长源面。因 $e^{+\gamma_z z_h}$ 会把高频测量噪声同样指数放大，必须在 $k$-空间施加低通窗或 Tikhonov 正则截断超高空间频带。
- **三大物理失效边界**：① 测距 $z\ge\lambda/2$ 致倏逝波溺于底噪、退回半波长极限；② 阵元间距大于半个最小细节波长引发空间混叠；③ 阵面小于发声体边界在二维 FFT 中激起截断泄漏（可外扩阵面或改用 SONAH / 等效源法 ESM）。

![图217：声学成像双核：NAH 近场倏逝波衰减与 CLEAN-SC 剥洋葱去脏点](../figures/fig217_nah_evanescent_and_clean_onion.png)

读图 217 一次抓住全章两套“化糊为清”的物理内核：

- **子图 (a) NAH 近场声全息：倏逝波指数衰减**：蓝实线传播波（$|k_x|<\kappa$）幅值恒 $0\,\mathrm{dB}$ 不衰；橙点划线（$1.15\kappa$）与红点线（高细节 $1.6\kappa$）沿距离呈指数陡降，越过红虚线 $z=\lambda/2$ 即跌入亚波长细节淹没的远场失明区，直观钉牢 $z<\lambda/2$ 黄金区。
- **子图 (b) DAMAS / CLEAN-SC“剥洋葱去脏点”三步法**：① **脏声图（DAS）** 出现胖主瓣与满地假旁瓣；② **剥去最强源整套 PSF** 后旁瓣瞬间清空，右侧 $+26^\circ$ 弱源干净现形；③ **剥洋葱收敛**输出零旁瓣净图，准确还原双源方位与强弱。

**3. 七大主干方法选型总表与 14 类前沿扩展速查**

| 主干方法 | 数学/物理机制 | 依赖理论 PSF | 支持对角去零 | 区域功率守恒 | 适用场景与核心短板 |
|---|---|---|---|---|---|
| 常规 DAS（§12.4） | 逐格二次型 $\vec w_i^H\hat{\mathbf R}\vec w_i$ | 否 | 支持（配式(12-16)） | 否（旁瓣重复计账） | 极快稳健、实时初筛；主瓣宽、旁瓣高 |
| DAMAS（§12.5） | 非负投影 GS（完整 CSM 等价 CMF） | 是 | 支持（配 DR PSF） | 匹配非相干时守恒 | 去旁瓣干净、量纲严密；密网格慢、怕失配 |
| 扫描域 NNLS（§12.5） | $\min_{\vec q\ge 0}\|\mathbf P\vec q-\vec b\|_2^2$ | 是 | 支持（留负扫描值） | 匹配时近似守恒 | 扫描残差最优；压缩 CSM 失相位，解异于 DAMAS |
| CMF（§12.7） | 矩阵域 $\|\sum q_j\vec a_j\vec a_j^H-\hat{\mathbf R}\|_F^2$ | 否 | 支持（同步去对角） | 无预算基础版守恒 | 保留完整相位、易加噪声与稀疏列；大网格开销高 |
| CLEAN-SC（§12.8） | 从实测 CSM 逐轮剥离峰值相干秩一成分 | 否 | 支持（式(12-27)不动点） | 孤立源近似守恒 | 远快于 DAMAS、抗轻度失配；强反射会被并剥 |
| 函数波束 FB（§12.11） | 完整 $\mathbf R^{1/\nu}$ 扫描后取 $\nu$ 次幂 | 否 | **不支持** | 否（非线性开方） | 免迭代猛压旁瓣；按 $\eta^\nu$ 低估离网格弱源 |
| 近场声全息 NAH（§12.11） | $z<\lambda/2$ 抓倏逝波 + $k$-空间逆传播 | 否（全息传播子） | 视参考传声器定 | 重建表面声压与振速 | 唯一突破 $\lambda/2$ 衍射极限；需极近密阵与正则 |

进阶场景按失配维度查表（基准评测见 [Merino-Martínez 等 2019](https://doi.org/10.1007/s13272-019-00383-4)）：**提速实时**选 DAMAS2 / FFT-NNLS / FFT-RL（平移近似提速 $10^2$～$10^3$ 倍）、OBF 正交波束或神经声学成像；**相干反射与近源串扰**选 DAMAS-C / CMF-C、HR-CLEAN-SC 或时域 TIDY；**指向性、旋转与三维全景**选 SODIX、ROSI、Amiet 流场修正、SH-CBF 刚性球全景（球谐推导见[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)）或 NAH / SONAH；**消除离网格分摊与调参**选原子范数无网格 ANM（SDP）或稀疏贝叶斯学习 SBL。

**开源库（如 [Acoular](https://github.com/acoular/acoular)）联调三项必查**：① 核对互谱共轭方向、单边折叠因子 $\varepsilon_k$ 与带宽 $\Delta f$、对角去零 `r_diag` 及 Sarradj 导向约定；② 核对 CLEAN-SC 是完整 CSM 式(12-25)还是删对角式(12-27)，以及 CMF 上三角是否乘 $\sqrt{2}$ 且关闭截距；③ 留意有效集 NNLS 的 `unique=True` 仅保证当前非零支撑正定，不排除全字典多解（[E12-16](#e12-16)）。

<a name="sec-12-12"></a>

### 12.12 本书代码与音频怎样使用

- **纯 NumPy 算法核与练习复算**：核心实现位于[声学成像核心模块](../codes/chapters/ch12/core/imaging.py)与[函数波束形成核心模块](../codes/chapters/ch12/core/functional_beamforming.py)，在仓库根目录运行 `.venv/bin/python -m codes.chapters.ch12.chapter12_exercises` 可复算全部 18 道练习（`E12-01`～`E12-18`）。
- **确定性双音对比音频**（$24\,\mathrm{kHz}$，用于检验跨块相位编码与同频相干失配，非风洞实录）：[第一源](../codes/chapters/ch12/imaging_audio/source_1.wav) ｜ [第二源：相位编码](../codes/chapters/ch12/imaging_audio/source_2_phase_code.wav) ｜ [第二源：相干对照](../codes/chapters/ch12/imaging_audio/source_2_coherent.wav) ｜ [双通道：相位编码](../codes/chapters/ch12/imaging_audio/array_phase_code.wav) ｜ [双通道：相干对照](../codes/chapters/ch12/imaging_audio/array_coherent.wav)。详细合成参数与开源接口比对归档于[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)及[前沿方法与接口核验手册](../codes/chapters/ch00/research/06_frontier_and_verification.md)。

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch12/imaging_audio/MANIFEST.json)。

<a name="sec-12-13"></a>

### 12.13 练习与逐步答案

下面 18 道练习与本章练习入口中的稳定题号（`E12-01`～`E12-18`）一一对应。除特别说明外，小规模矩阵均采用精确有理数或根式输入，复数内积与外积统一使用共轭转置 $^H$。建议先按分级导引表选做：

| 分级 | 建议题号 | 覆盖核心主题 |
|---|---|---|
| **基础巩固与核心推导** | [E12-01](#e12-01)～[E12-13](#e12-13) | 峰/均方换算、DAMAS 遍历与收敛、相干失配、离网格与 441 格、DR 补偿、增益校准、区域/频带/声压级、CLEAN-SC 剥离、$\sqrt{2}$ 实向量化、窗能量与参考点守恒 |
| **★ 进阶与跨章延伸** | [E12-14](#e12-14)～[E12-18](#e12-18) | 白噪声联合拟合、DAMAS/CMF/NNLS 双目标与去对角验证、四列几何不可辨识、函数波束形成单源保峰、$2 \times 2$ 矩阵平方根与离网格弱源低估 |

<a id="e12-01"></a>

#### E12-01：复幅度平方为什么还要除以2

**题干。** 实正弦序列为 $x[n] = 0.2\cos(2\pi n / 12)$，在整数周期稳定窗内计算其时域均方功率。若直接用峰值复幅度形成外积，数值会偏大多少倍？把两支麦克风的信号幅度同时翻倍后，CSM 如何变化？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-01">
<summary>查看思路提示与独立解答（卷三 · E12-01）</summary>

- **思考切入点**：将实余弦波的整周期均方值与峰值复相量模平方 $|z|^2$ 做比对，再观察通道幅度翻倍如何按平方律缩放互谱矩阵 CSM。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-01](../solutions/exercises/ch12.md#e12-01)
</details>

<a id="e12-02"></a>

#### E12-02：一次双向迭代与一次前向遍历相同吗

**题干。** 从全零初值求解式(12-11)，对比单向遍历与原论文双向迭代前两轮的中间值，并分析在 $J = 2$ 下图 63(a) 对数误差曲线为何严格平行。若把 $\mathbf P$ 与 $\vec b$ 同乘 $2$ 但漏除 $P_{ii}$，后果如何？最后将非对角耦合改为 $0.99$，解释收敛变慢的原因。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-02">
<summary>查看思路提示与独立解答（卷三 · E12-02）</summary>

- **思考切入点**：从全零初值对式(12-11)逐步写出单向与双向 Gauss–Seidel 的前两轮迭代值，检查 $J=2$ 时误差比随步数衰减的公比，以及漏除对角元 $P_{ii}$ 与强耦合 $0.99$ 对迭代矩阵谱半径的影响。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-02](../solutions/exercises/ch12.md#e12-02)
</details>

<a id="e12-03"></a>

#### E12-03：时间正交能保证同频谱不相干吗

**题干。** 同频率的余弦波 $\cos(\Omega_{\mathrm{d}} n)$ 与正弦波 $\sin(\Omega_{\mathrm{d}} n)$ 在整周期内时域实内积为零，这能否保证它们在该频点的复互谱为零？再结合 $20$ 块相位编码音频，说明“跨快拍平均互谱抵消”与“单快拍内部同频相干”的区别。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-03">
<summary>查看思路提示与独立解答（卷三 · E12-03）</summary>

- **思考切入点**：在单个 DFT 频点分别写出 $\cos(\Omega_{\mathrm{d}} n)$ 与 $\sin(\Omega_{\mathrm{d}} n)$ 的复相量并计算其单快拍共轭乘积，再对比 $20$ 块相位编码音频在跨快拍平均时为何能把复互谱抵消为零。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-03](../solutions/exercises/ch12.md#e12-03)
</details>

<a id="e12-04"></a>

#### E12-04：扫描残差为零是否证明源功率正确

**题干。** 针对式(12-28)的完全正相干双源观测，手算非相干 PSF 方程的解，对比扫描域残差与完整 CSM Frobenius 残差；若在实验中连续改变源间相干系数，应同步记录什么参数？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-04">
<summary>查看思路提示与独立解答（卷三 · E12-04）</summary>

- **思考切入点**：对式(12-28)的相干双源观测直接求解 $\mathbf P\vec q=\vec b$ 得到零扫描残差解，再把该解重构出的非相干模型矩阵与完整 CSM 做 Frobenius 差值比较。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-04](../solutions/exercises/ch12.md#e12-04)
</details>

<a id="e12-05"></a>

#### E12-05：重复列、离网格与二维441格基准对照

**题干。** （1）若 $2 \times 2$ 的 $\mathbf P$ 四个元素全为 $1$、$\vec b = [1.25, 1.25]^\top$，写出三组不同的非负精确解；（2）令单个单位真实源落在两格之间的 $[1, e^{-\mathrm{j}\pi/3}]^\top$，仍用两格字典反演，检查总功率与 CSM 残差；（3）复核图 62 二维 $441$ 格算例的峰位偏移与全图数值总和。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-05">
<summary>查看思路提示与独立解答（卷三 · E12-05）</summary>

- **思考切入点**：先查验 $\mathbf P=\vec 1\vec 1^\top$ 的秩为何导致非负解不唯一，再将离网格导向矢量投影到两格 PSF 上比较区域功率总和与 CSM 残差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-05](../solutions/exercises/ch12.md#e12-05)
</details>

<a id="e12-06"></a>

#### E12-06：删对角后PSF还能照旧使用吗

**题干。** 将 §12.8 非相干双源观测 CSM 主对角置零并乘两麦远场因子 $2$，求删对角扫描值、配套新 PSF 矩阵及删对角 CSM 特征值；再用近场不等幅向量 $[1, 2]^\top$ 检验常数补偿因子是否仍准确。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-06">
<summary>查看思路提示与独立解答（卷三 · E12-06）</summary>

- **思考切入点**：将 $\mathbf R$ 主对角置零并乘补偿系数 $2$ 后，对原矩阵与各点源外积矩阵同步去对角推导一致的新 PSF 矩阵 $\mathbf P_{\mathrm{DR}}$，再代入不等幅向量 $[1,2]^\top$ 检验常数因子是否失效。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-06](../solutions/exercises/ch12.md#e12-06)
</details>

<a id="e12-07"></a>

#### E12-07：增益校准怎样改变扫描绝对值

**题干。** 目标源到达两麦真实复系数为 $[1, 1]^\top$，但第 $2$ 通道混入未标定幅度增益 $g \in \{0.5, 1, 2\}$。先用等权波束 $[1/2, 1/2]^\top$ 算未校准扫描值，再用 $\mathbf K = \operatorname{diag}(1, 1/g)$ 按式(12-33)校准 CSM 后重算。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-07">
<summary>查看思路提示与独立解答（卷三 · E12-07）</summary>

- **思考切入点**：先用未标定观测 $\vec y=[1,g]^\top$ 形成失真 CSM 并代入等权波束 $[1/2,1/2]^\top$ 算扫描值，再按式(12-33)左乘右乘校准矩阵 $\mathbf K=\operatorname{diag}(1,1/g)$ 验证输出恢复。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-07](../solutions/exercises/ch12.md#e12-07)
</details>

<a id="e12-08"></a>

#### E12-08：区域总量、dB与实际PCM读回

**题干。** 对两格锚点例，以共同数字参考功率 $1$ 为基准，比较真实源功率总和与常规扫描总和的相对分贝值（$\mathrm{dB\ re}\ 1$），检验“各自转分贝后求平均”是否等于总分贝；结合配套音频核对解析值与读回值。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-08">
<summary>查看思路提示与独立解答（卷三 · E12-08）</summary>

- **思考切入点**：先在线性功率域求和后再按 $10\log_{10}(\cdot)$ 换算为 $\mathrm{dB\ re}\ 1$，与“先转分贝再算术平均”的结果对比，并核对 16 位 PCM 读回功率与解析值的微小差异。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-08](../solutions/exercises/ch12.md#e12-08)
</details>

<a id="e12-09"></a>

#### E12-09：完整CSM的CLEAN-SC逐步剥离

**题干。** （1）设单源完整观测 $\mathbf R = 2\,\vec 1\vec 1^\top$、权重 $\vec w = \vec 1 / 2$、循环增益 $\phi = 0.6$，手算前 $3$ 轮及第 $20$ 轮的累计剥离功率与剩余峰值；（2）对 §12.8 非相干双源取 $\phi = 1$ 连跑两轮，检验残差归零时干净图累计值是否等于真实源强 $[1, 1/4]^\top$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-09">
<summary>查看思路提示与独立解答（卷三 · E12-09）</summary>

- **思考切入点**：第一问按每轮保留因子 $(1-\phi)$ 递推单源剩余峰值与累计剥离功率；第二问在非相干双源上先算第 1 轮相干分量外积剥离后的残差矩阵 $\mathbf D_1$，再检查第 2 轮累计值是否等于真实源强 $[1,1/4]^\top$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-09](../solutions/exercises/ch12.md#e12-09)
</details>

<a id="e12-10"></a>

#### E12-10：完整Frobenius、半三角与截距

**题干。** 已知单源传播列 $\vec a = [1, 2]^\top$，观测 $\mathbf R = \operatorname{diag}(1, 10)$。用 $q\vec a\vec a^H$ 拟合，对比完整 Frobenius 目标与上三角漏乘 $\sqrt{2}$ 的未加权目标；若再多加一列全 $1$ 常数截距项，能否代表物理白噪声？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-10">
<summary>查看思路提示与独立解答（卷三 · E12-10）</summary>

- **思考切入点**：将 $\|\mathbf R-q\vec a\vec a^H\|_F^2$ 逐元素展开，看清严格上三角非对角项为何必须乘 $\sqrt{2}$ 权重，再检验全 $1$ 截距列能否与单位矩阵向量化 $\operatorname{vec}(\mathbf I)$ 对齐。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-10](../solutions/exercises/ch12.md#e12-10)
</details>

<a id="e12-11"></a>

#### E12-11：窗能量、PSD与端点因子

**题干。** 取采样率 $f_s = 24000\,\mathrm{Hz}$、FFT 长度 $N = 24$，输入单频正弦 $x[n] = 0.2\cos(2\pi \cdot 2n / 24)$。分别用矩形窗与周期 Hann 窗按式(12-5)计算单边谱各频格的单频格均方功率；再对直流常值 $0.2$ 与 Nyquist 交替序列 $0.2(-1)^n$ 核对端点因子 $\varepsilon_k$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-11">
<summary>查看思路提示与独立解答（卷三 · E12-11）</summary>

- **思考切入点**：先分别计算矩形窗与周期 Hann 窗的窗能量 $U=\sum_n v[n]^2$，再用 Parseval 关系核对单边谱内点与直流/Nyquist 端点折叠因子 $\varepsilon_k$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-11](../solutions/exercises/ch12.md#e12-11)
</details>

<a id="e12-12"></a>

#### E12-12：参考点变化后，CSM为什么不变

**题干。** 沿用 [E12-05](#e12-05) 二维平面算例中的两处点源 $(\mp 0.15, 0, 0.6)\,\mathrm{m}$，把公共参考位置从 $(0, 0, 0)$ 移到 $(0, 0, 0.2)\,\mathrm{m}$。计算新参考点下的均方源量 $\vec q'$，并证明阵列观测 CSM 保持不变。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-12">
<summary>查看思路提示与独立解答（卷三 · E12-12）</summary>

- **思考切入点**：用新旧参考距离之比 $r'_{0j}/r_{0j}$ 表示传播列比值 $a'_{mj}/a_{mj}$，验证将均方源量反比例缩放后 $\vec a_j s_j$ 与阵列观测 CSM 严格不变。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-12](../solutions/exercises/ch12.md#e12-12)
</details>

<a id="e12-13"></a>

#### E12-13：频带宽度与格面积属于哪个量

**题干。** （1）两个相邻频格的源功率谱密度为 $0.01$ 和 $0.02$（数字幅度平方/$\mathrm{Hz}$），带宽分别为 $100\,\mathrm{Hz}$ 和 $200\,\mathrm{Hz}$，求合成频带均方功率；（2）两格面积均为 $0.04\,\mathrm{m}^2$、格值 $1$ 和 $0.25$，分别计算“每格点源量”与“面源密度”下的区域总量，并说明一格四等分时的转换规则。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-13">
<summary>查看思路提示与独立解答（卷三 · E12-13）</summary>

- **思考切入点**：紧盯物理量纲区分：功率谱密度（$\mathrm{Pa}^2/\mathrm{Hz}$）须乘频带宽度 $\Delta f$，面源密度（$\mathrm{Pa}^2/\mathrm{m}^2$）须乘格面积 $\Delta A_j$，而离散每格点源量 $q_j$ 不应再乘面积。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-13](../solutions/exercises/ch12.md#e12-13)
</details>

<a id="e12-14"></a>

#### E12-14：已知白噪声模型能否分开源与噪声

**题干。** 已知单源传播列 $\vec a = [1, 2]^\top$，观测 CSM 主对角为 $2.5, 8.5$、非对角均为 $4$，按模型 $q\vec a\vec a^H + \sigma^2\mathbf I$ 联合估计 $q$ 与 $\sigma^2$：写出实字典列、Gram 矩阵与解；若退化为单支麦克风（$a = 1, R = 2.5$），还能分开两者吗？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-14">
<summary>查看思路提示与独立解答（卷三 · E12-14）</summary>

- **思考切入点**：把实对称模型 $q\vec a\vec a^H+\sigma^2\mathbf I$ 按上三角（非对角加 $\sqrt{2}$ 权重）排成两列实字典并求 $2\times 2$ Gram 矩阵；再对照单麦标量方程 $q+\sigma^2=2.5$ 判断自由度是否足够。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-14](../solutions/exercises/ch12.md#e12-14)
</details>

<a id="e12-15"></a>

#### E12-15：同一个扫描图，两个不同的最小化目标

**题干。** 沿用式(12-10)～(12-11)的字典与 $\mathbf P$，观测取 $\mathbf R = \vec v\vec v^H$（$\vec v = \sqrt{4/3}[1, e^{\mathrm{j}\pi/3}]^\top$）。对照正文 §12.7 式(12-19)～(12-23)与图 75，逐项核验无约束逆、DAMAS / 完整 CSM 拟合与扫描域 NNLS 的 KKT 条件，并完成一致去对角投影与不等范数传播列的延伸证明。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-15">
<summary>查看思路提示与独立解答（卷三 · E12-15）</summary>

- **思考切入点**：对观测 $\mathbf R=\vec v\vec v^H$ 分别写出扫描域目标 $\|\mathbf P\vec q-\vec b\|_2^2$ 与完整 CSM 目标 $\|\mathbf R-\sum_j q_j\vec a_j\vec a_j^H\|_F^2$ 的一阶梯度，逐项核验式(12-19)～(12-23)的 KKT 条件与去对角延伸。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-15](../solutions/exercises/ch12.md#e12-15)
</details>

<a id="e12-16"></a>

#### E12-16：四个不同的传播列为什么仍分不清

**题干。** 设传感器噪声为零，双麦阵列有四个相位不同的候选列 $\vec a_j = [1, z_j]^\top$（$z_j = 1, \mathrm{j}, -1, -\mathrm{j}$）。证明互不重叠的两源分布 $[1, 0, 1, 0]^\top$ 与 $[0, 1, 0, 1]^\top$ 生成同一完整 CSM；求扫描向量 $\vec b$、实字典秩与通解族，并讨论加入未知白噪声后的变化。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-16">
<summary>查看思路提示与独立解答（卷三 · E12-16）</summary>

- **思考切入点**：显式写出四个秩一外积 $\vec a_j\vec a_j^H$ 并在 4 维实厄米矩阵空间中比对各元素，结合 $2\times 2$ 厄米矩阵空间的实维数上限分析字典秩与零空间。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-16](../solutions/exercises/ch12.md#e12-16)
</details>

<a id="e12-17"></a>

#### E12-17：函数波束形成为何能保住单源峰值并按指数压低旁瓣

**题干。** 对完整半正定矩阵 $\mathbf R \succeq 0$ 与阶数 $\nu \ge 1$，沿用 §12.11 式(12-38)的函数波束形成定义。（1）对无噪单源 $\mathbf R = q_1\vec a_1\vec a_1^H$（$q_1 > 0$）推导 $b_{\mathrm{FB},i}(\nu)$，证明真源格恒有 $b_{\mathrm{FB},1}(\nu) = q_1$，并在等范数下化简为 $q_1 P_{i1}^\nu$；（2）在两格基准（$q_1 = 1, q_2 = 0, P_{21} = 1/4$）手算 $\nu = 1, 2, 4$，并说明为何不能代入去对角矩阵。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-17">
<summary>查看思路提示与独立解答（卷三 · E12-17）</summary>

- **思考切入点**：先将秩一矩阵 $\mathbf R=q_1\vec a_1\vec a_1^H$ 写成特征分解形式以求其分数次幂 $\mathbf R^{1/\nu}$，代入式(12-38)化简 $b_{\mathrm{FB},i}(\nu)$；再指出去对角矩阵出现负特征值后为何无法定义实数分数次幂。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-17](../solutions/exercises/ch12.md#e12-17)
</details>

<a id="e12-18"></a>

#### E12-18：二阶矩阵平方根手算、积分功率不守恒与弱源低估机理

**题干。** （1）在非相干双源基准（$\vec q = [1, 1/4]^\top$）上用二阶 Cayley–Hamilton 平方根公式手算 $\mathbf R^{1/2}$ 与 $\vec b_{\mathrm{FB}}(2)$；（2）检验两格之和及除以单源 PSF 列和是否仍等于 $1.25$；（3）在三麦双源算例中，强源 $q_1 = 1$ 在格上，正交弱源 $q_2 = 1/4$ 的离网格匹配度 $\eta = 4/5$，手算 $\nu = 1, 2, 8$ 的弱源读数并解释机理。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch12.md#e12-18">
<summary>查看思路提示与独立解答（卷三 · E12-18）</summary>

- **思考切入点**：利用 $2\times 2$ 矩阵的迹与行列式公式求 $\mathbf R^{1/2}$，直接代入式(12-38)计算 $\vec b_{\mathrm{FB}}(2)$ 并检验区域总和；第三问先算离网格匹配度 $\eta$ 对 $\mathbf R^{1/\nu}$ 投影的幂次缩放，再分析高阶 $\nu$ 为何不成比例压低弱源。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch12.md#e12-18](../solutions/exercises/ch12.md#e12-18)
</details>

<a name="sec-12-14"></a>

### 12.14 原始资料与继续阅读

以下文献支撑本章的声传播模型、反演算法推导与工程测量规范：

- Brooks, T. F. 与 Humphreys, W. M.，*A Deconvolution Approach for the Mapping of Acoustic Sources (DAMAS) Determined from Phased Microphone Arrays*，AIAA 2004-2954：式(18)～(24)给出标准与去对角 DAMAS 迭代，第 10～13 页讨论离网格分摊、扫描边界与镜面反射影响；见 [NASA 会议版 PDF](https://ntrs.nasa.gov/api/citations/20040073464/downloads/20040073464.pdf) 及期刊版 *Journal of Sound and Vibration* 294, 2006，[DOI](https://doi.org/10.1016/j.jsv.2005.12.046)。
- Chardon, G.、Picheral, J. 与 Ollivier, F.，*Theoretical analysis of the DAMAS algorithm and efficient implementation of the Covariance Matrix Fitting method for large-scale problems*，*Journal of Sound and Vibration* 508, 116208，2021：§3.1～3.5 定理 1～3 与式(15)～(18)证明完整/去对角 CSM 非负 Frobenius 拟合与 DAMAS 固定点的等价条件，并区分扫描域 NNLS 目标（[DOI](https://doi.org/10.1016/j.jsv.2021.116208)；[作者公开预印本](https://gilleschardon.fr/papers/damascmf.pdf)）。
- Sijtsma, P.，*CLEAN Based on Spatial Source Coherence*，NLR-TP-2007-345，2007：式(24)～(30)与 §4.3～4.6 推导基于空间相干结构的 CLEAN-SC 剥离及删对角内层迭代（[NLR 技术报告全文](https://reports.nlr.nl/server/api/core/bitstreams/813b0521-b37c-4aff-be61-7a8bceaa06d4/content)）。
- Yardibi, T. 等，*Sparsity constrained deconvolution approaches for acoustic source mapping*，*J. Acoust. Soc. Am.* 123(5)，2008：建立带对角噪声与稀疏预算约束的 CMF 及相关源 CMF-C 模型（[DOI](https://doi.org/10.1121/1.2896754)）。
- Sarradj, E.，*Three-Dimensional Acoustic Source Mapping with Different Beamforming Steering Vector Formulations*，*Advances in Acoustics and Vibration*，2012：§2～§3 对比四类导向权重归一化在二维固定平面与三维深度扫描中的峰位与幅值特性（[DOI](https://doi.org/10.1155/2012/292695)）。
- Sarradj, E.，*A fast signal subspace approach for the determination of absolute levels from phased microphone array measurements*，*Journal of Sound and Vibration* 329(9), 1553–1569，2010：提出基于互谱特征分解的正交波束形成（OBF）以快速定位并恢复绝对声源级。
- Amiet, R. K.，*Refraction of sound by a shear layer*，*Journal of Sound and Vibration* 58(4), 467–482，1978：建立开口喷流风洞薄涡片剪切层的声波折射角度、传播时间与幅值修正模型。
- Underbrink, J. R.，*Aeroacoustic Phased Array Testing in Low Speed Wind Tunnels*，载于 Mueller, T. J. 编 *Aeroacoustic Measurements*，Springer，2002，第 98～217 页：系统阐述多臂对数螺旋声学相机阵列（Underbrink 螺旋阵）设计、最大旁瓣级压制与风洞标定。
- Sijtsma, P.、Oerlemans, S. 与 Holthusen, H.，*Location of Rotating Sources by Phased Array Measurements*，AIAA 2001-2167（NLR-TP-2001-135），2001：提出基于滞后发射时间重采样的旋转声源去多普勒成像方法（ROSI）。
- Dougherty, R. P.，*Extensions of DAMAS and Benefits and Limitations of Deconvolution in Beamforming*，AIAA 2005-2961，2005：提出基于近似平移不变 PSF 与二维 FFT 卷积加速的 DAMAS2/DAMAS3 算法。
- Ehrenfried, K. 与 Koop, L.，*Comparison of Iterative Deconvolution Algorithms for the Mapping of Acoustic Sources*，*AIAA Journal* 45(7), 1584–1595，2007：系统引入并对比基于二维 FFT 移位不变近似的 FFT-NNLS 与 Richardson–Lucy（FFT-RL）快速反卷积方法。
- Merino-Martínez, R. 等，*A review of acoustic imaging methods using phased microphone arrays*，*CEAS Aeronautical Journal* 10(1), 197–230，2019：系统综述常规波束、Sarradj 四类导向约定、DAMAS/DAMAS2/FFT-NNLS、CLEAN-SC、HR-CLEAN-SC、CMF 与函数波束形成，并汇总阵列基准数据集 B1–B12（[DOI](https://doi.org/10.1007/s13272-019-00383-4)）。
- Dougherty, R. P. 与 Podboy, G. G.，*Improved Phased Array Imaging of a Model Jet*，AIAA 2009-3186，2009：提出面向宽带非平稳喷流噪声的时域互相关反卷积算法 TIDY。
- Humphreys, W. M. 等，*Evaluation of Methods for In-Situ Calibration of Field-Deployable Microphone Phased Arrays*，AIAA 2017-4176：§II～IV 区分实验室台架基准标定与外场原位声源漂移监测（[NASA 报告全文](https://ntrs.nasa.gov/api/citations/20170006081/downloads/20170006081.pdf)）。
- Dougherty, R. P.，*Functional Beamforming*，BeBeC-2014-01，2014：提出对完整半正定互谱矩阵取分数幂 $\mathbf R^{1/\nu}$ 后扫描并还原 $\nu$ 次幂的非迭代旁瓣抑制方法，分析单源保峰特性与多源弱源低估边界（[BeBeC 会议论文](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2014/papers/BeBeC-2014-01.pdf)）。
- Sijtsma, P. 与 Snellen, M.，*High resolution CLEAN-SC*，BeBeC-2016-S1：§2.5 给出主瓣内源标记点选择与位置回扫更新策略（[BeBeC 会议论文](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2016/papers/BeBeC-2016-S1.pdf)）。
- Funke, S.、Dougherty, R. P. 与 Michel, U.，*SODIX in comparison with various deconvolution methods*，BeBeC-2014-11：式(6)～(10)建立指向性源参数拟合与空间/方向平滑正则化（[DLR 公开论文](https://elib.dlr.de/94587/1/BeBeC-2014-11_Funke_SODIX.pdf)）。
- Maynard, J. D.、Williams, E. G. 与 Lee, Y.，*Nearfield acoustic holography: I. Theory of generalized holography and the development of NAH*，*J. Acoust. Soc. Am.* 78(4)，1985：§III 阐述近场行进波、倏逝波逆传播与测量噪声放大机理（[DOI](https://doi.org/10.1121/1.392911)）；系统专著见 Williams, E. G.，*Fourier Acoustics: Sound Radiation and Nearfield Acoustical Holography*，Academic Press，1999。
- 开源实现与接口比对：Python 声学成像库 [Acoular 官方仓库](https://github.com/acoular/acoular)及[前沿方法与接口核验手册（第 12 章声学成像源码核验）](../codes/chapters/ch00/research/06_frontier_and_verification.md#ch12-imaging)。

> **章尾接力棒**：完成同步有线相控阵的噪声源成像后，若声学传感器分散在多台无线设备上、面临空口带宽上限与独立晶振漂移，请继续进入[第 13 章：分布式麦克风协同增强](13_distributed-enhancement.md)。

---

> 📄 本篇信息：配图 11 张 ｜ [回首页](00_overview.md)
