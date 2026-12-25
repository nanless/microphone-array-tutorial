🌐 **简体中文** ｜ [English](../chapters_en/12_acoustic-imaging.md)

> **第 12 章 · 扩展专题Ⅰ（声学成像）** ｜ [首页导读](00_overview.md) ｜ 上一篇：[第 11 章](11_selection-guide.md) ｜ 下一篇：[第 13 章](13_distributed-enhancement.md) ｜ 按需速查：[附录 A 符号表](16_appendix-symbols-math.md) · [附录 C 进阶数学](18_appendix-advanced-math.md)

---

## 第 12 章：声学成像与噪声源诊断

> **双轨阅读提示**：本章默认无标小节为核心主干，串联“传播模型 → 互谱矩阵 → 常规扫描与 PSF → DAMAS/CMF/CLEAN-SC 反卷积 → 工业现场与量纲”。标有 `[★★ 进阶选读]` 或 `[★★★ 专题深化]` 的小节承接 Parseval 推导、Sarradj 三维不等式、矩阵分裂、痕循环等价、删对角内层迭代、菲涅耳积分与 14 类高阶方法分组，首遍可跳过，按需回读。

<a name="sec-12-1"></a>

### 12.1 从“声音在哪里”到“哪个区域贡献了多少声音”

#### 一张噪声地图回答什么

把一辆实车推进汽车风洞，以 $120\,\mathrm{km/h}$ 的来流吹过车身，车舱里能听见刺耳的呼啸声。单看车外一支麦克风的频谱，只能知道 $2$～$4\,\mathrm{kHz}$ 能量偏高，却分不清噪音究竟来自后视镜外壳、A 柱缝隙还是门框密封条。

运行中的工业设备往往同时辐射轴承摩擦声、冷却风扇气动噪声和壳体结构振动声。换用麦克风阵列同步采集后，不同空间位置的声源到各支麦克风的传播距离各不相同，各通道信号之间因此保留了与几何位置一一对应的幅度比和相位差。

声学成像（Acoustic Imaging）正是利用这组空间幅相差异，在候选网格上反推各位置的声源贡献，并绘制成直观的空间能量分布图。工程上常用这张“噪声地图”确定优先降噪部位、量化降噪改进前后的区域辐射变化，或排查弱声源是否被强声源旁瓣掩盖。

读图时要始终结合背后的声传播模型。图上的高亮斑点可能是真实的物理发声部位，也可能是刚性壁面的镜面反射虚源、落在网格间隙中的声源向邻近格点的能量分摊、扫描深度设错引起的投影偏移，或通道幅相失配诱发的虚假旁瓣。单凭热力图斑点是否尖锐，不足以判断位置和源强是否准确。

#### 与定位、增强和语义成像的区别

[第 4 章](04_doa-estimation.md)的波达方向估计（Direction of Arrival，DOA）关注“声源在哪个角度或坐标”；[第 5 章](05_beamforming.md)的波束形成提取目标方向的复数频谱，重建可听的增强波形。如果把第 5 章的语音增强比作拿一支“长焦定向话筒”对准目标做实时录音，那么本章的声学成像更像用一台“声学红外热像仪”做长曝光拍照。

形成互谱矩阵 $\hat{\mathbf R}$ 时，各路信号的瞬时波形与绝对相位已在多帧平方平均中被抹平，只留下通道间的能量与相对相位统计；最终热力图上每个像素代表的是该处相当于多少“灯泡瓦数”（空间功率贡献），而不再是可以放出来听的语音波形。本章利用形式相近的空间权重处理通道间二阶统计量，定量估计各候选格点的声源功率分布：

| 任务 | 主要输出 | 验证时需要什么 |
|---|---|---|
| DOA / 声源定位 | 方向角或三维空间坐标 | 几何位置真值与角度/距离误差统计 |
| 波束形成语音增强 | 时域波形或短时复数频谱 | 干净参考信号、目标失真度与残留噪声口径 |
| 本章的噪声源成像 | 空间源强分布与区域积分量 | 声传播模型、物理量纲、统计假设与积分区域边界 |
| 语义声学成像 | 声事件类别及其空间分布区域 | 类别真值标签、空间区域标注与检测/分割评分协议 |

物理声学成像只依据波动方程反演空间源强，输出本身不带“风扇”或“轴承”等语义标签。把热力图叠在光学照片上，只完成了声学坐标与像素坐标的几何配准；若要识别故障部件和机理，还需结合转速工况、阶次频谱、结构先验或独立的声事件分类模型。

#### 方法名称与学习顺序

本章围绕互谱矩阵构建、常规波束扫描、对角删除与三类反卷积/拟合算法展开，核心缩写与各自角色如下：

| 缩写 | 英文全称 | 本章中的作用 |
|---|---|---|
| CSM | Cross-Spectral Matrix（互谱矩阵） | 汇集同一频点各麦克风通道自功率谱与互功率谱的二阶统计矩阵 |
| PSF | Point Spread Function（点扩散函数） | 单个单位强度点源经阵列扫描后在整张候选网格上留下的空间响应 |
| DR | Diagonal Removal（对角删除） | 将观测 CSM 主对角线置零以剥离非相干通道自噪声，并同步补偿扫描与 PSF |
| DAMAS | Deconvolution Approach for the Mapping of Acoustic Sources（声源映射反卷积算法） | 建立扫描图与源分布的 PSF 线性方程，用带非负截断的逐坐标迭代恢复源强 |
| CMF | Covariance Matrix Fitting（协方差矩阵拟合） | 绕开波束扫描图，直接用非负源功率字典拟合观测 CSM 的各个元素 |
| CLEAN-SC | CLEAN based on spatial Source Coherence（基于空间源相干性的 CLEAN 算法） | 直接从观测 CSM 中提取与当前峰值空间相干的秩一成分并逐轮剥离 |
| NNLS | Non-Negative Least Squares（非负最小二乘） | 在源强非负约束下最小化扫描域或矩阵域平方残差的凸优化框架 |

全章沿着清晰的信号处理链条推进：先为候选网格建立球面波传播向量，再由多通道同步录音估计互谱矩阵（CSM）；接着计算常规波束扫描二次型并看清点扩散函数（PSF）为何产生主瓣与旁瓣，再引入非负反演（DAMAS/NNLS）、对角删除（DR）、直接矩阵拟合（CMF）与相干成分剥离（CLEAN-SC）。图 109 先从几何与流程两面把整条成像链路画清楚。

![图109：声学相机扫描面几何与反卷积成像链路](../figures/fig109_acoustic_camera_pipeline.png)

读图 109 可以先抓住两个直观要点。图中以 $\mathbf C$ 示意互谱矩阵、以 $\vec r_j$ 示意聚焦格点，分别对应本章公式里的 $\mathbf R$ 与 $\vec p_j$：

- **子图 (a) 扫描面几何**：左侧 $z = 0$ 平面上是螺旋传声器阵，右侧距离 $z_0$ 处是划分成网格的焦平面。声源到各支麦克风的传播距离不等，聚焦到某个格点时，阵列据此补齐各路相位与衰减差。
- **子图 (b) 反卷积成像链路**：同步录音先聚合成互谱矩阵（可选做对角删除 DR），经常规延迟求和（Delay-and-Sum，DAS）扫出含宽主瓣与旁瓣的“脏图” $\vec b = \mathbf P\vec q$；随后反卷积分为两条支路——**DAMAS** 结合脏图与由引导向量算出的理论点扩散矩阵 $\mathbf P$ 做非负反演，**CLEAN-SC** 则跳过理论 $\mathbf P$，直接依据脏图峰值从观测 CSM 中逐轮剥离空间相干成分，最终输出去旁瓣的清晰源强图 $\vec q$。输出表达的是空间能量分布，而非时域增强语音波形。

#### 先修内容与本篇的量

多通道时延与复指数相位约定见[第 2 章 §2.3](02_basics-signal-model.md#sec-2-3)，阵列孔径、差分共阵与通道校准见[第 3 章](03_array-geometry.md)，匹配波束权重见[第 5 章 §5.1](05_beamforming.md#sec-5-1)，矩阵向量化、NNLS 凸优化与球谐/贝塞尔函数可按需查阅[附录 C](18_appendix-advanced-math.md)与[附录 A §16.3](16_appendix-symbols-math.md#sec-16-3)。

全章沿用全书记号：列向量加箭头（如 $\vec x$），矩阵用大写正粗体（如 $\mathbf R$），实转置记为 $^\top$，复共轭转置记为 $^H$。通道数记为 $M$，候选网格点数记为 $J$，平均快拍数记为 $L$；采样下标为 $n$，频点下标为 $k$，快拍下标为 $\ell$。为避免与频点下标 $k$ 混淆，空间波数统一记作 $\kappa = 2\pi f / c$（单位：$\mathrm{rad/m}$）。

在矩阵记号上，传播矩阵记作 $\mathbf A \in \mathbb{C}^{M \times J}$，点扩散函数矩阵记作 $\mathbf P \in \mathbb{R}^{J \times J}$，观测互谱矩阵记作 $\mathbf R \in \mathbb{C}^{M \times M}$。需要注意，[第 9 章](09_source-tracking.md)卡尔曼滤波中的 $\mathbf P$ 表示状态误差协方差，而本章的 $\mathbf P$ 专指 PSF 矩阵。

<a name="sec-12-2"></a>

### 12.2 先给每个候选源一个传播模型

#### 同一频点的多源观测

先固定单个工作频点 $f_k$，把第 $\ell$ 个快拍内 $M$ 支麦克风的频域复系数排成列向量 $\vec x_\ell \in \mathbb{C}^{M \times 1}$。在待测区域划分 $J$ 个候选格点：设第 $j$ 格在第 $\ell$ 快拍的源复系数为标量 $s_{j,\ell}$，该格到 $M$ 支麦克风的传播向量为 $\vec a_j \in \mathbb{C}^{M \times 1}$。由线性叠加原理，阵列接收向量是全部格点贡献与通道加性噪声 $\vec n_\ell \in \mathbb{C}^{M \times 1}$ 之和：

$$\begin{aligned}
\vec x_\ell&=\sum_{j=1}^{J}\vec a_j s_{j,\ell}+\vec n_\ell\\
&=\mathbf A\vec s_\ell+\vec n_\ell,\\
\mathbf A&=[\vec a_1,\ldots,\vec a_J].
\end{aligned}\tag{12-1}$$

式中 $\vec s_\ell = [s_{1,\ell},\ldots,s_{J,\ell}]^\top \in \mathbb{C}^{J \times 1}$ 汇集所有格点的源系数，没有物理声源的空白格点令 $s_{j,\ell} = 0$。用有限离散格点近似连续辐射表面属于空间离散化建模；真实声源落在网格间隙中引发的“离网格”失配将在 §12.9 剖析。

为使推导简洁，后文单频分析均省去频点下标 $f_k$：未特别注明的 $\vec a_j$、权重 $\vec w_i$、互谱矩阵 $\mathbf R$ 与源功率 $q_j$ 默认同处一频点。跨频点求解后如何按物理量纲汇总为倍频程或宽带总声级，将在 §12.10 展开。

#### 距离衰减与相位的正负

待测设备通常位于阵列近场，同一声源到达各支麦克风不仅有相位差，还有不可忽略的球面波距离衰减差。先假定静止均匀自由场、无遮挡，且声源为各向同性单极子点源——可以把它想象成一只在空气中均匀鼓起又收缩的小气球，向四面八方发出强弱完全一致的球面波。

记第 $m$ 支麦克风坐标为 $\vec r_m$，第 $j$ 格坐标为 $\vec p_j$，公共参考点为 $\vec r_0$（常选阵列几何中心）。源点到第 $m$ 麦的距离为 $r_{mj} = \|\vec p_j - \vec r_m\|$，到参考点的距离为 $r_{0j} = \|\vec p_j - \vec r_0\|$，相对路程差 $\Delta r_{mj} = r_{mj} - r_{0j}$（单位均为 $\mathrm{m}$）。相对于参考点的无量纲传播向量第 $m$ 分量为：

$$\begin{gathered}
\Delta r_{mj}=r_{mj}-r_{0j},\\
a_{mj}(f)=\frac{r_{0j}}{r_{mj}}e^{-\mathrm{j}\kappa\Delta r_{mj}},\\
\kappa=\frac{2\pi f}{c}.
\end{gathered}\tag{12-2}$$

初见幅度项 $\frac{r_{0j}}{r_{mj}}$ 时，读者常会问“为何分子是参考距 $r_{0j}$、分母才是麦克风距 $r_{mj}$”。由自由场球面波声压与距离成反比（$\propto 1/r$）出发，设源端比例常数为 $C_j$，则该源独自在参考点 $\vec r_0$ 与第 $m$ 支麦克风处产生的复声压分别为：

$$\begin{aligned}
s_j &= \frac{C_j}{r_{0j}}e^{-\mathrm{j}\kappa r_{0j}},\\
x_{mj} &= \frac{C_j}{r_{mj}}e^{-\mathrm{j}\kappa r_{mj}},\\
\frac{x_{mj}}{s_j} &= \frac{r_{0j}}{r_{mj}}e^{-\mathrm{j}\kappa(r_{mj}-r_{0j})} = a_{mj}(f).
\end{aligned}$$

把两式相除消去未知常数 $C_j$，就得到 $x_{mj} = a_{mj}(f)s_j$。物理上，这相当于把待求的 $s_j$ 定义为“该源独自在参考点 $\vec r_0$ 处贡献的复声压”：麦克风比参考点更远时（$r_{mj} > r_{0j}$），幅度比 $\frac{r_{0j}}{r_{mj}} < 1$；更近时大于 $1$；位于参考点自身时恰好为 $1$（参见 [Sarradj 2012，§2 式(1)～(4)](https://doi.org/10.1155/2012/292695)）。式(12-2)要求 $r_{mj} > 0$，暂未计入遮挡、反射、非单极子指向性及风洞气流。

代入一组近场两麦数字，就能摸清式(12-2)的幅相数值：取 $c = 343\,\mathrm{m/s}$、$f = 857.5\,\mathrm{Hz}$，对应波长 $\lambda = 0.40\,\mathrm{m}$、波数 $\kappa = 5\pi\,\mathrm{rad/m}$。

设声源到参考点距离 $r_{0j} = 0.50\,\mathrm{m}$，到较近的麦 $1$ 距离 $r_{1j} = 0.40\,\mathrm{m}$（$\Delta r_{1j} = -0.10\,\mathrm{m}$），到较远的麦 $2$ 距离 $r_{2j} = 0.60\,\mathrm{m}$（$\Delta r_{2j} = +0.10\,\mathrm{m}$）。直接代入式(12-2)得：

$$\begin{aligned}
a_{1j}&=\frac{0.50}{0.40}e^{-\mathrm{j}5\pi(-0.10)}=1.25\,e^{+\mathrm{j}\pi/2}=+1.25\,\mathrm{j},\\
a_{2j}&=\frac{0.50}{0.60}e^{-\mathrm{j}5\pi(+0.10)}=\frac{5}{6}e^{-\mathrm{j}\pi/2}\approx -0.833\,\mathrm{j}.
\end{aligned}$$

把这两个复数翻成物理白话就一目了然：麦 $1$ 比参考点近 $1/4$ 波长，波前**早到**四分之一周期（超前 $90^\circ$，对应乘 $+\mathrm{j}$），且离声源更近所以声压放大为参考点的 $1.25$ 倍；麦 $2$ 比参考点远 $1/4$ 波长，波前**晚到**四分之一周期（滞后 $90^\circ$，对应乘 $-\mathrm{j}$），声压衰减为参考点的 $5/6 \approx 0.833$ 倍。

再核对指数正负号：全书前向傅里叶变换采用核 $e^{-\mathrm{j}2\pi f t}$，因此晚到达（正时延 $\tau = \Delta r_{mj}/c > 0$）对应负相位因子 $e^{-\mathrm{j}2\pi f\tau} = e^{-\mathrm{j}\kappa\Delta r_{mj}}$。

[第 5 章](05_beamforming.md)远场公式在正入射角出现正指数，是因为迎向来波的阵元更早收到波前，路程差 $\Delta r_{mj} = -d\sin\theta < 0$ 代入 $-\kappa\Delta r_{mj}$ 后**负负得正**，化作 $e^{-\mathrm{j}\kappa(-d\sin\theta)} = e^{+\mathrm{j}\kappa d\sin\theta}$，近远场两套符号完全统一。

在本章贯穿始终的双麦两格手算锚点例中，我们设第 $2$ 源到达麦 $2$ 比麦 $1$ **晚**，相位因子为 $e^{-\mathrm{j}2\pi/3}$。如果在代码里误对传播向量取共轭，虽然模平方 PSF 看似不变，但互谱非对角虚部会整体反号，对接真实录音快速傅里叶变换（Fast Fourier Transform，FFT）互谱时会把左右方向颠倒。因此传播公式、合成延迟与互谱共轭方向须保持同一套约定。

#### 参考位置规定了源量的尺度

公共参考点 $\vec r_0$ 不必落在实体麦克风上。工程中常取阵列中心作参考点，以便站在阵列视角公平比较设备各处的声压贡献；但要注意，扫描面边缘与中心到阵列中心的距离 $r_{0j}$ 并不相等。由于式(12-2)的 $\vec a_j$ 已吸收无量纲距离比，反演得到的 $s_j$ 直接继承参考点处的声压量纲，均方源强 $q_j$ 的单位为参考点均方声压 $\mathrm{Pa}^2$。

将参考位置从 $\vec r_0$ 移到 $\vec r_1$ 时，各麦克风实际录到的物理声压 $\vec a_j s_j$ 不会因记账基准变化而改变。当新传播向量 $\vec a'_j$ 随参考距缩放时，对应源强真值 $s'_j$ 必按倒数反向缩放，使乘积 $\vec a'_j s'_j = \vec a_j s_j$ 保持不变。[E12-12](#e12-12) 将用三维坐标逐步复算这一守恒律。

文献与商用软件中还常见源面体积速度、单位欧氏范数列（$\|\tilde{\vec a}_j\|_2 = 1$）或折算至距各源 $1\,\mathrm{m}$ 处的自由场声压等口径。这些定义在数学上均合法，但横向对比不同论文或设备的“源功率”前，需要先确认列归一化口径并完成显式尺度换算。

<a name="sec-12-3"></a>

### 12.3 从同步录音形成互谱矩阵

#### 一次外积包含什么

声学成像不在单个快拍的瞬时波形上求解源位置，而是先在频域累积多通道二阶统计量——互谱矩阵（Cross-Spectral Matrix，CSM）。设单频复观测向量 $\vec x$ 的尺度已固定，按声学成像惯例将其总体二阶矩矩阵简记为 $\mathbf R$（即前文各章的 $\mathbf R_{xx}$），与 $L$ 个快拍的样本平均估计 $\hat{\mathbf R}$ 分别为：

$$\begin{aligned}
\mathbf R&=\mathbb{E}[\vec x\vec x^H],\\
\hat{\mathbf R}&=\frac{1}{L}\sum_{\ell=1}^L\vec x_\ell\vec x_\ell^H.
\end{aligned}\tag{12-3}$$

写出双通道（$M = 2$）单个快拍外积 $\vec x_\ell\vec x_\ell^H$ 的四个元素，就能看清它保存了什么信息：

$$\vec x_\ell\vec x_\ell^H=
\begin{pmatrix}
|x_{1,\ell}|^2 & x_{1,\ell}x_{2,\ell}^*\\
x_{2,\ell}x_{1,\ell}^* & |x_{2,\ell}|^2
\end{pmatrix}.$$

主对角元 $|x_{1,\ell}|^2$、$|x_{2,\ell}|^2$ 是实非负的各通道自功率，不含绝对相位；非对角元 $x_{1,\ell}x_{2,\ell}^*$ 与 $x_{2,\ell}x_{1,\ell}^*$ 互为共轭，模长等于幅度乘积，辐角精确保存通道间相位差 $\angle x_{1,\ell} - \angle x_{2,\ell}$。可以把 $M \times M$ 的互谱矩阵看作一张记录所有麦克风两两配合情况的“关系表”：主对角格子记每支麦自己的响度，非对角格子记两支麦的响度乘积与步调快慢（相位差）。若把共轭转置 $^H$ 误写成普通转置 $^\top$，相位差就会错变为相位和，空间定位信息随之丢失。

再检查样本互谱矩阵 $\hat{\mathbf R}$ 的半正定性：任取 $M$ 维复向量 $\vec v$ 构造二次型，把求和号提出来可得：

$$\begin{aligned}
\vec v^H\vec x_\ell\vec x_\ell^H\vec v&=|\vec v^H\vec x_\ell|^2,\\
\vec v^H\hat{\mathbf R}\vec v
&=\frac{1}{L}\sum_{\ell=1}^{L}|\vec v^H\vec x_\ell|^2\ge 0.
\end{aligned}$$

每一项都是复内积的模平方，因此只要保留完整对角与非对角元素，$\hat{\mathbf R}$ 必为 Hermitian（厄米，即共轭对称，后文简称厄米）半正定矩阵（$\hat{\mathbf R} \succeq 0$）。从物理上看，“半正定”意味着无论把波束探照灯指向空间哪个方向，用任意权重 $\vec v$ 算出来的输出功率永远 $\ge 0$，绝不会凭空算出负能量。这一性质由外积平方和直接保证，并不要求样本均值恰好为零；式(12-3)定义的是未中心化二阶矩，中心化协方差还需减去 $\bar{\vec x}\bar{\vec x}^H$（见[附录 A E16-02](16_appendix-symbols-math.md#e16-02)）。

#### 峰值复幅度与均方复系数

用正弦波构造校验算例时，常见失误是漏掉“峰值幅度”与“均方根（Root Mean Square，RMS）幅度”之间的因子 $2$。考虑频率严格位于 $(0, f_s/2)$ 内部的实正弦序列：设数字角频率 $\Omega_{\mathrm{d}} = 2\pi f / f_s \in (0,\pi)$、峰值复幅度为 $z$，复指数为 $\xi[n] = z e^{\mathrm{j}\Omega_{\mathrm{d}} n}$，实正弦取其实部 $x[n] = \operatorname{Re}\{\xi[n]\}$。

由于余弦平方在整周期上的平均值为 $1/2$，实正弦的时域均方功率等于 $|z|^2 / 2$。为让式(12-3)的对角元直接等于时域均方功率，可定义均方复系数 $\vec s_\ell = \vec z_\ell / \sqrt{2}$，等价地在外积上除以 $2$：

$$\begin{aligned}
\mathbf R_{\mathrm{tone}}
&=\frac{1}{2L}\sum_{\ell=1}^{L}\vec z_\ell\vec z_\ell^H\\
&=\frac{1}{L}\sum_{\ell=1}^{L}\vec s_\ell\vec s_\ell^H.
\end{aligned}\tag{12-4}$$

需要注意，除以 $2$ 只适用于 $(0, f_s/2)$ 内部的实正弦分量。对于直流常值 $x[n] = A$（$f = 0$）和偶数帧长下的 Nyquist 交替序列 $x[n] = A(-1)^n$（$f = f_s/2$），每个采样点的平方都等于 $A^2$，均方功率就是 $A^2$ 本身，不再除以 $2$。在本章配套音频中，两源峰值幅度为 $0.2$ 和 $0.1$，按式(12-4)折算的单源均方功率为 $0.02$ 和 $0.005$。

#### FFT窗、频率间隔和单边谱 [★★ 进阶选读]

处理宽带录音时，通常对每帧 $N$ 点加实分析窗 $v[n]$（$n = 0,\ldots,N-1$）后做未归一化 FFT，输出记为 $\vec X_\ell[k]$，窗能量因子记为 $U = \sum_{n=0}^{N-1} v[n]^2$。图 163 先把 Welch 分段外积平均到 $8 \times 8$ 互谱矩阵的物理结构画清楚。

![图163：互谱矩阵 Welch 分段外积平均流程与对角自噪/非对角相位解剖](../figures/fig163_csm_welch_diagonal_anatomy.png)

读图 163 可以先抓住互谱矩阵（CSM）的核心分工：

- **子图 (a) Welch 分段外积平均**：$M$ 路时域录音按 $50\%$ 重叠分帧加窗做 FFT，每帧形成外积快拍 $\vec x_k\vec x_k^H$ 后跨 $K$ 帧统计平均，既压低随机交叉项，也把信号自然分解为“主对角自噪声 + 非对角空间相位差”。
- **子图 (b) $8 \times 8$ 互谱矩阵解剖**：通道独立自噪声只累加在红色主对角线（$m = n$，后续 §12.6 对角删除将其置零），而全部阵元间的相位差完整保存在蓝色非对角块（$m \ne n$）中。

利用实信号负频率的共轭对称性，在单边频格 $0 \le k \le \lfloor N/2 \rfloor$ 上定义单边互功率谱密度（Cross-Power Spectral Density，CPSD）$\mathbf S[k]$ 与单频格均方功率矩阵 $\mathbf R_{\mathrm{bin}}[k]$：

$$\begin{aligned}
\hat{\mathbf R}_X[k]
&=\frac{1}{L}\sum_{\ell=1}^{L}\vec X_\ell[k]\vec X_\ell[k]^H,\\
\mathbf S[k]&=\frac{\epsilon_k}{f_s U}\hat{\mathbf R}_X[k],\\
\mathbf R_{\mathrm{bin}}[k]&=\mathbf S[k]\Delta f,\qquad
\Delta f=\frac{f_s}{N}.
\end{aligned}\tag{12-5}$$

把式(12-5)的三个因子逐项拆读，就能看清频谱量纲为何严格守恒：

- **原始频格平均 $\hat{\mathbf R}_X[k]$**：对 $L$ 帧未归一化 $N$ 点 FFT 向量求外积平均，尚未扣除分析窗与帧长放大因子。
- **密度换算因子 $\dfrac{\epsilon_k}{f_s U}$**：分母 $U$ 消去分析窗能量缩放，$1/f_s$ 将离散能量化为每赫兹功率谱密度（Power Spectral Density，PSD）；分子单边折叠因子 $\epsilon_k$ 在内部正频点（$1 \le k < N/2$）取 $2$ 以合拢对称负频能量，在直流（$k = 0$）和偶数 $N$ 的 Nyquist 端点（$k = N/2$）取 $1$。
- **单频格功率 $\mathbf R_{\mathrm{bin}}[k] = \mathbf S[k]\Delta f$**：乘以频格宽度 $\Delta f = f_s / N$ 后，分子分母的 $f_s$ 恰好抵消，直接给出 $\mathbf R_{\mathrm{bin}}[k] = \frac{\epsilon_k}{NU}\hat{\mathbf R}_X[k]$。完成声压标定后，$\mathbf S[k]$ 量纲为 $\mathrm{Pa}^2/\mathrm{Hz}$，$\mathbf R_{\mathrm{bin}}[k]$ 量纲为 $\mathrm{Pa}^2$；未标定数字音频则对应数字满量程幅度平方。

要从内部正频格 $k_0$ 读取实正弦的峰值，设 $V[k]$ 是实窗 $v[n]$ 的 FFT，窗系数和为 $S_1=V[0]$。对 $x[n]=A\cos(2\pi k_0n/N+\phi)$，加窗后有 $X[k_0]=\frac{A}{2}(e^{\mathrm{j}\phi}S_1+e^{-\mathrm{j}\phi}V[2k_0])$。

当 $S_1\ne0$ 且 $V[2k_0]=0$ 时，$2|X[k_0]|/|S_1|$ 精确给出 $A$。当 $|V[2k_0]|\ll |S_1|$ 时，负频率谱线在该格的贡献很小，可近似使用此式。直流和偶数帧长的 Nyquist 格上，正负频率分量落在同一格。此时 $|X[k_0]|/|S_1|$ 读出的是采样序列的幅度 $|A\cos\phi|$。例如 Nyquist 处相位 $\phi=\pi/2$ 的余弦采样全为零，无法从中恢复 $A$。另见 [E02-16](02_basics-signal-model.md#e02-16)。

式(12-5)中的功率谱密度和单频格功率用窗平方和 $U$ 归一化。非矩形窗会把谱线能量摊到几格。由下式可见，所有频格求和精确还原的是加窗平方后的加权均方值。[E12-11](#e12-11) 中的正弦算例满足这个值与未加窗均方值相等。

对任意通道 $m$，将全部单边频格对角元求和，由离散 Parseval 定理可得：

$$\begin{aligned}
\sum_{k=0}^{\lfloor N/2\rfloor}[\mathbf R_{\mathrm{bin}}[k]]_{mm}
&=\frac{1}{LU}\sum_{\ell=1}^{L}E_{m,\ell},\\
E_{m,\ell}&=\sum_{n=0}^{N-1}v[n]^2|x_{m,\ell}[n]|^2.
\end{aligned}$$

等式右边是时域信号的**窗平方加权均方值**。采用矩形窗（$v[n] = 1, U = N$）时，它退化为普通样本均方功率；对非平稳瞬态改用锥形窗时，两者可能不同。

用 $N = 4$ 的周期 Hann 窗 $v = [0, 1/2, 1, 1/2]$（$U = 3/2$）就能算清这一差别：单位冲激落在第 $0$ 点（$x = [1, 0, 0, 0]$）或窗中心第 $2$ 点（$x = [0, 0, 1, 0]$），两者的普通帧均方功率都是 $1/4$。按式(12-5)对单边谱求和，前者为 $0$，后者为 $1 / (3/2) = 2/3$。前者归零是因为冲激落入窗端零值死区，这也是非平稳信号需采用 $50\%$～$75\%$ 帧重叠的原因。

对不同通道 $m \ne m'$，单边互谱非对角元保留正频率复相位，虚部通常非零。若想由单边谱还原实信号的零时延互相关，只需对全频带单边互谱之和取实部，因为正负频率虚部在双边求和时恰好抵消。

#### 非相干源假设发生在哪一步

把式(12-1)的多源观测模型 $\vec x = \mathbf A\vec s + \vec n$ 代入总体二阶矩 $\mathbf R = \mathbb{E}[\vec x\vec x^H]$，展开后会出现源噪交叉项 $\mathbf A\mathbb{E}[\vec s\vec n^H]$ 与 $\mathbb{E}[\vec n\vec s^H]\mathbf A^H$。当源与噪声满足二阶正交条件 $\mathbb{E}[\vec s\vec n^H] = \mathbf 0$（例如零均值且统计不相关）时，交叉项消去，得到：

$$\mathbf R - \mathbf R_{nn} = \mathbf A\mathbf R_{ss}\mathbf A^H,$$

其中 $\mathbf R_{ss} = \mathbb{E}[\vec s\vec s^H] \in \mathbb{C}^{J \times J}$ 是空间源互谱矩阵，$\mathbf R_{nn} = \mathbb{E}[\vec n\vec n^H]$ 是噪声协方差矩阵。注意若两者均值均非零，仅中心化协方差为零还不足以让未中心化交叉二阶矩消去。

标准 DAMAS 和本章的协方差矩阵拟合（CMF）都采用独立源功率叠加模型。这个模型假定不同位置的声源彼此**互不相干（incoherent）**，即对任意 $j \ne h$ 有 $R_{ss,jh} = \mathbb{E}[s_j s_h^*] = 0$。此时，$\mathbf R_{ss} = \operatorname{diag}(q_1,\ldots,q_J)$ 是实非负对角阵，观测 CSM 可分解为各格点秩一模板的非负线性叠加与噪声项。

$$\begin{aligned}
\mathbf R&=\sum_{j=1}^{J}q_j\vec a_j\vec a_j^H+\mathbf R_{nn},\\
q_j&=\mathbb{E}[|s_j|^2]\ge 0.
\end{aligned}\tag{12-6}$$

当不同发声体由同一转轴激励，或直达声经刚性壁面反射形成强相干镜像源时，把双源（$J = 2$）的 $\mathbf A\mathbf R_{ss}\mathbf A^H$ 显式展开就能看到多出的两项复干涉矩阵：

$$\mathbf A\mathbf R_{ss}\mathbf A^H = q_1\vec a_1\vec a_1^H + q_2\vec a_2\vec a_2^H + \underbrace{R_{ss,12}\vec a_1\vec a_2^H + R_{ss,12}^*\vec a_2\vec a_1^H}_{\text{源间复干涉项 (相干时非零)}}.$$

这些复干涉项会在空间产生相长或相消，一般无法用非负独立点源功率之和表示；常规扫描的二次型仍可计算，并包含这些干涉项（见 [§12.9](#sec-12-9) 的相干双源算例）。

这里还要避开一个常见直觉误区：**时域正交不等于频域互不相干**。例如同频余弦波与正弦波 $\cos(\Omega_{\mathrm{d}} n)$、$\sin(\Omega_{\mathrm{d}} n)$ 在整周期内实内积为零，但其单频复系数（如 $s_1 = 1,\; s_2 = -\mathrm{j}/2$）的复互谱 $s_1 s_2^* = +\mathrm{j}/2$ 仍为纯虚非零值（$100\%$ 相干）；把它们硬套进非相干反演甚至会解出负源功率 $q_2 \approx -0.0964$（完整手算见 [E12-03](#e12-03)）。

此外还要区分“总体统计不相干”与“有限快拍样本互谱为零”。即使两个随机源严格独立，有限快拍样本互谱仍会围绕零点随机涨落，且高度重叠的短时傅里叶变换（Short-Time Fourier Transform，STFT）帧并非独立快拍。反之，在合成验证音频中用跨块交替相位让 $20$ 块样本互谱精确抵消，属于剥离变量的确定性正交编码，不作为随机独立的证据（对比见 [E12-03](#e12-03)）。

<a name="sec-12-4"></a>

### 12.4 扫描图为什么出现主瓣和旁瓣

#### 从复数输出到扫描二次型

有了观测互谱矩阵 $\mathbf R$，我们像探照灯一样逐格扫描候选点 $i = 1,\ldots,J$。用针对第 $i$ 格的空间滤波权重 $\vec w_i \in \mathbb{C}^{M \times 1}$ 对观测做共轭内积，得到波束输出 $y_i = \vec w_i^H\vec x$，再求其均方功率 $b_i$：

$$\begin{aligned}
b_i&=\mathbb{E}[|y_i|^2]\\
&=\mathbb{E}[(\vec w_i^H\vec x)(\vec x^H\vec w_i)]\\
&=\vec w_i^H\mathbb{E}[\vec x\vec x^H]\vec w_i\\
&=\vec w_i^H\mathbf R\vec w_i.
\end{aligned}\tag{12-7}$$

矩阵乘法 $(1 \times M)(M \times M)(M \times 1)$ 给出一个标量。互谱矩阵 $\mathbf R$ 为厄米矩阵时，二次型 $b_i$ 等于自己的共轭，因此是实数。若虚部相对于矩阵和权重的尺度明显超出舍入误差，先检查互谱的共轭对称性和权重的共轭方向。完整互谱矩阵还具有半正定性，像一层“非负保护”保证任意方向输出功率均 $b_i\ge 0$；§12.6 的对角删除保留厄米性，却人为挖掉主对角正能量、打破了这层保护，矩阵变为不定，扫描值才会掉到零以下。

为让扫描输出直接对齐参考点源强尺度，本章默认采用**单位匹配响应权重**（当第 $i$ 格单独存在单位源强且无噪时，扫描输出恰好为 $1$）：

$$\begin{aligned}
\vec w_i&=\frac{\vec a_i}{\vec a_i^H\vec a_i},\\
\vec w_i^H\vec a_i&=\frac{\vec a_i^H\vec a_i}{\vec a_i^H\vec a_i}=1.
\end{aligned}\tag{12-8}$$

借助这条归一性质，若空间中仅第 $i$ 格存在功率为 $q_i$ 的无噪单源（$\mathbf R = q_i\vec a_i\vec a_i^H$），扫描第 $i$ 格精确读出 $b_i = q_i|\vec w_i^H\vec a_i|^2 = q_i$。在等幅远场平面波模型（$|a_{mi}| = 1$）下，$\vec a_i^H\vec a_i = M$，式(12-8)退化为第 5 章的延迟求和权重 $\vec a_i / M$。

若背景叠加空间白噪声 $\mathbf R_{nn} = \sigma^2\mathbf I$，它在第 $i$ 格扫描值上附加的底噪偏置为 $\sigma^2\|\vec w_i\|_2^2 = \sigma^2 / (\vec a_i^H\vec a_i)$，例如等幅双麦时为 $\sigma^2 / 2$。

#### 一个单位源的整张图是PSF

为什么空间中只有两个离散点声源，常规波束扫描图却是大片光斑并带有虚假旁瓣？把非相干多源互谱矩阵式(12-6)代入扫描二次型式(12-7)，结构立刻清楚：

$$\begin{aligned}
b_i&=\vec w_i^H\mathbf R\vec w_i\\
&=\sum_{j=1}^J q_j(\vec w_i^H\vec a_j)(\vec a_j^H\vec w_i)+b_{n,i}\\
&=\sum_{j=1}^J q_j|\vec w_i^H\vec a_j|^2+b_{n,i},\\
P_{ij}&=|\vec w_i^H\vec a_j|^2,\qquad
b_{n,i}=\vec w_i^H\mathbf R_{nn}\vec w_i,\\
\vec b&=\mathbf P\vec q+\vec b_n.
\end{aligned}\tag{12-9}$$

观察耦合系数 $P_{ij} = |\vec w_i^H\vec a_j|^2$ 的两个下标：第 $2$ 个下标 $j$ 是**真实声源所在列号**，第 $1$ 个下标 $i$ 是**波束观察的扫描行号**。若仅在第 $j$ 格放置单位功率无噪点源（$q_j = 1$），它在全部 $J$ 个格点留下的图像正是矩阵 $\mathbf P$ 的**第 $j$ 列**——即第 $j$ 格的点扩散函数（Point Spread Function，PSF）。

反过来横向看第 $i$ 行，$b_i = \sum_{j=1}^J P_{ij} q_j + b_{n,i}$ 刻画了第 $i$ 个扫描点的读数如何被全场真实声源的泄漏能量叠加抬高。

在式(12-8)的匹配权重与完整 CSM 下，主对角元恒为 $P_{ii} = 1$ 且处处 $P_{ij} \ge 0$。受限于阵列孔径与阵元数，不同格点的传播向量无法处处正交，因此 $P_{ij}$ 在源点附近形成有限宽度的**主瓣**，在远处长出**旁瓣**。在近场或大张角平面上，PSF 形状随源位置 $j$ 变化，式(12-9)是一般稠密线性系统，不能直接套用二维 FFT 循环反卷积。

#### 两个格点的完整手算

为了把抽象矩阵符号踩实，我们建立一个贯穿本章各节的锚点手算算例：**输入与口径**取双麦克风（$M = 2$）、两个候选格点（$J = 2$），无量纲传播向量、匹配权重与非相干真实源均方功率分别为：

$$\begin{aligned}
\vec a_1&=\begin{pmatrix}1\\1\end{pmatrix},\qquad
\vec a_2=\begin{pmatrix}1\\e^{-\mathrm{j}2\pi/3}\end{pmatrix},\\
\vec w_i&=\frac{\vec a_i}{2}\quad(i=1,2),\qquad
\vec q=\begin{pmatrix}1\\1/4\end{pmatrix}.
\end{aligned}\tag{12-10}$$

**逐步代入与中间数字**：先求复数空间响应矩阵 $\mathbf W^H\mathbf A$，其中 $\mathbf W = [\vec w_1, \vec w_2] = \mathbf A / 2$。

代入 $e^{-\mathrm{j}2\pi/3} = -1/2 - \mathrm{j}\sqrt{3}/2$，算出共轭内积 $\vec w_1^H\vec a_2 = \frac{1}{2}(1 + e^{-\mathrm{j}2\pi/3}) = \frac{1}{4} - \mathrm{j}\frac{\sqrt{3}}{4}$，同理 $\vec w_2^H\vec a_1 = (\vec w_1^H\vec a_2)^* = \frac{1}{4} + \mathrm{j}\frac{\sqrt{3}}{4}$：

$$\mathbf W^H\mathbf A =
\begin{pmatrix}
1 & 1/4 - \mathrm{j}\sqrt{3}/4 \\
1/4 + \mathrm{j}\sqrt{3}/4 & 1
\end{pmatrix}.$$

对 $\mathbf W^H\mathbf A$ 的**每个元素分别取模平方**（逐元素 Hadamard 模平方，不是矩阵乘法平方），得非对角耦合系数 $P_{12} = P_{21} = (1/4)^2 + (\sqrt{3}/4)^2 = 1/16 + 3/16 = 1/4$。在无传感器噪声（$\vec b_n = \vec 0$）条件下，**最终结果**为：

$$\begin{aligned}
\mathbf P&=\begin{pmatrix}1&1/4\\1/4&1\end{pmatrix},\\
\vec b&=\mathbf P\vec q
=\begin{pmatrix}1\times 1 + \frac{1}{4}\times\frac{1}{4}\\
\frac{1}{4}\times 1 + 1\times\frac{1}{4}\end{pmatrix}
=\begin{pmatrix}17/16\\1/2\end{pmatrix}.
\end{aligned}\tag{12-11}$$

**这个算例能说明什么**：对比真值 $\vec q = [1, 0.25]^\top$ 与扫描读数 $\vec b = [17/16, 1/2]^\top = [1.0625, 0.5]^\top$，第 $1$ 格虚高了 $1/16$（来自第 $2$ 源泄漏），第 $2$ 格则因强源泄漏 $\frac{1}{4}\times 1 = 0.25$ 刚好等于自身功率而直接翻倍。

若把扫描两格数值直接相加，得到 $25/16 = 1.5625$，比真实总源量 $1.25$ 多出 $25\%$——多出的 $5/16$ 纯粹源于波束空间重叠造成的重复计账。

**适用边界**：该两麦两格模型假设两源互不相干、精确落在网格交点且无传播模型失配，专门用于清晰检验非相干反演代数。

![图62：声学成像的点扩散响应与二维常规扫描图](../figures/fig62_imaging_psf.png)

图 62 将两格手算与一个二维近场平面算例并列呈现，帮我们一次看清真实源分布、单源 PSF 与常规扫描图三者的关系（所有量按共同参考源强归一化）：

- **子图 (a) 阵列与源面几何**：蓝色圆点为 $z = 0$ 平面上半径 $0.2\,\mathrm{m}$ 的 $8$ 麦均匀圆环阵，原点黑色十字为公共参考点；虚线框为 $z = 0.6\,\mathrm{m}$ 处的 $21 \times 21 = 441$ 格扫描面（步长 $0.03\,\mathrm{m}$），红星标出左侧强源 $(-0.15, 0, 0.6)\,\mathrm{m}$（源量 $1.0$）和右侧弱源 $(0.15, 0, 0.6)\,\mathrm{m}$（源量 $0.25$）。
- **子图 (b) 两格 PSF 耦合矩阵**：式(12-11)的 $2 \times 2$ 矩阵热力块（列号为真源格 $j$，行号为扫描格 $i$），主对角线为 $1.00$，非对角跨格旁瓣串扰为 $0.25$。
- **子图 (c) 单强源二维 PSF**：$4\,\mathrm{kHz}$（$c = 343\,\mathrm{m/s}$）下仅点亮左侧强源时 $441$ 格的归一化响应。左十字处精确为 $1$，但有限圆阵在右侧白色十字（弱源位置）垫起了约 $0.255$ 的弧形旁瓣底色。
- **子图 (d) 双源常规扫描图**：同时点亮强源与弱源后，强源旁瓣斜坡叠在弱源主瓣上，将右侧局部峰（黄色叉号）向右推偏了一个步长（$30\,\mathrm{mm}$，移至 $x = 0.18\,\mathrm{m}$），表明即便声源精确在网格上，常规扫描局部峰也未必对准弱源真值（见 [E12-05](#e12-05)）。

如果观测中再叠入传播模型误差或源间相干，常规扫描和非负反演会如何退化？图 164 把模型失配的影响单独展开对比。

![图164：传播与阵元失配对常规扫描主瓣与非负反演源强的影响](../figures/fig164_imaging_model_mismatch.png)

读图 164 可以把三类现场失配的后果一眼看穿：

- **子图 (a) 传播与阵元失配对常规扫描的影响**：沿 $z = 35\,\mathrm{cm}$ 扫描面横向切线对比同一近场观测——蓝色实线采用匹配的近场球面波模型，主峰稳稳命中真实源；红虚线改用远场平面波近似，或橙点划线叠加 $\pm 12\,\mathrm{mm}$ 阵元位置误差时，主瓣峰值明显下坠且峰位发生偏移。
- **子图 (b) 两格非负反演的源强偏差**：真值为强源 $1.00$、弱源 $0.25$。模型匹配时非负反演精确复原 $[1.00, 0.25]$；引入 $22^\circ$ 相位失配后强源被压低至 $0.88$、弱源虚高至 $0.45$；两源完全相干时则整体高估为 $[1.20, 0.45]$（对应 §12.9 与 [E12-04](#e12-04)）。

#### 匹配点单位响应不保证三维峰位 [★★ 进阶选读]

在图 62 的固定二维扫描面上，式(12-8)在真实源位置 $\vec p_j$ 处同时做到了相位对齐与单位增益。如果把网格扩展到未知深度的三维空间，三维扫描的最大值是否必然落在 $\vec p_j$？在近场球面波模型下，答案是否定的。

在参考点 $\vec r_0$ 置于阵心的归一化模型式(12-2)下，改变纵向扫描深度 $z$ 会同时改变相位与幅度比 $r_{0i}/r_{mi}$。考察位于 $z = 0$ 平面、阵元径向偏心距为 $\rho_m = \|\vec r_m - \vec r_0\|_2$ 的平面阵扫描轴上点 $(0, 0, z)$：此时 $|a_{mi}|^2 = z^2 / (z^2 + \rho_m^2)$，欧氏范数平方对深度的导数为：

$$\frac{\mathrm{d}}{\mathrm{d}z}\|\vec a_i\|_2^2
=\sum_{m=1}^{M}\frac{2z\rho_m^2}{(z^2+\rho_m^2)^2}>0.$$

随深度 $z$ 增大，$\|\vec a_i\|_2$ 单调增至 $\sqrt{M}$；向靠近阵列的浅处扫描（$z$ 减小）时，$\|\vec a_i\|_2$ 单调缩小。这好比在探照灯扫向近处时悄悄拧大了“放大器旋钮”：Formulation III 的权重范数 $\|\vec w_i^{\mathrm{III}}\|_2 = 1/\|\vec a_i\|_2$（以及 Formulation II 中的 $r_{mi}/r_{0i}$）在浅深度越放越大，哪怕真源还在深处，浅处读数也会被旋钮抬成假高峰，把三维扫描主峰**拉向离阵列更近的浅深度侧**。

反之，Formulation IV 把每个格点的权重范数锁死在同一常数 $1/\sqrt{M}$（锁住放大器旋钮不动），让相位对齐度单独决胜负，峰位自然无偏，代价是真源处的绝对读数需要额外换算。若采用未作 $r_{0i}$ 归一化的自由场格林函数 $1/r_{mi}$，范数随深度增大而减小，峰位则会偏向更深处。

Sarradj 在三维声源映射中系统比较了四类经典导向权重（见 [Sarradj 2012，§2.1～2.5 与表 1](https://doi.org/10.1155/2012/292695) 及 Acoular 的 `steer_type` 命名），并按信噪比（Signal-to-Noise Ratio，SNR）与白噪声增益（White Noise Gain，WNG）权衡定位与源强精度：

| 约定与 Acoular 名称 | 导向权重精确表达式 | 无噪单源 3D 峰位 | 真源位源强读数 | 远场等幅退化（$\lvert a_{mi}\rvert=1$） |
|---|---|---|---|---|
| Formulation I（`classic`） | $w_{mi}^{\mathrm{I}} = \dfrac{1}{M}\dfrac{a_{mi}}{\lvert a_{mi}\rvert}$<br>$= \dfrac{1}{M}e^{-\mathrm{j}\kappa\Delta r_{mi}}$ | **无偏**（等幅加权，SNR 次优于 IV） | 有偏（等于 $\frac{q_j}{M^2}(\sum_m \frac{r_{0j}}{r_{mj}})^2$） | $\vec a_i / M$ |
| Formulation II（`inverse`） | $w_{mi}^{\mathrm{II}} = \dfrac{1}{M}\dfrac{1}{a_{mi}^*}$<br>$= \dfrac{1}{M}\dfrac{r_{mi}}{r_{0i}}e^{-\mathrm{j}\kappa\Delta r_{mi}}$ | 有偏 | 无偏（$\vec w_i^H\vec a_i=1$） | $\vec a_i / M$ |
| Formulation III（`true level`，式(12-8)） | $\vec w_i^{\mathrm{III}} = \dfrac{\vec a_i}{\|\vec a_i\|_2^2}$ | 有偏 | 无偏（且 WNG 最优） | $\vec a_i / M$ |
| Formulation IV（`true location`） | $\vec w_i^{\mathrm{IV}} = \dfrac{\vec a_i}{\sqrt{M}\|\vec a_i\|_2}$ | **无偏**（$1/r$ 匹配，SNR 优于 I） | 有偏（等于 $\frac{\|\vec a_j\|_2^2}{M}q_j$） | $\vec a_i / M$ |

对无噪单源 $\mathbf R = q_j\vec a_j\vec a_j^H$，Formulation I 与 Formulation IV 都在真值位置达到各自的理想上界（导向等价的模糊点也可能同取极大）。先看 Formulation I，由三角不等式可得：

$$\begin{aligned}
b_i^{\mathrm{I}}
&=\frac{q_j}{M^2}\left|\sum_{m=1}^{M}\frac{r_{0j}}{r_{mj}}
e^{\mathrm{j}\kappa(\Delta r_{mi}-\Delta r_{mj})}\right|^2\\
&\le\frac{q_j}{M^2}\left(\sum_{m=1}^{M}\frac{r_{0j}}{r_{mj}}\right)^2.
\end{aligned}$$

因正幅值 $r_{0j}/r_{mj}$ 与扫描格 $i$ 无关，全部通道相位对齐时即严格取等号（去对角后同理）。Formulation I 相对 IV 的不足在于未按 $1/r$ 幅度匹配加权，因而在空间白噪声下的 SNR 与 WNG 偏低，而非无噪定位有偏。

再看 Formulation IV 分母中的 $\sqrt{M}$ 因子：它使每个扫描点的权重范数恒为 $\|\vec w_i^{\mathrm{IV}}\|_2 = 1/\sqrt{M}$。由 Cauchy–Schwarz 不等式可得：

$$b_i^{\mathrm{IV}} = \frac{q_j}{M}\frac{|\vec a_i^H\vec a_j|^2}{\|\vec a_i\|_2^2} \le \frac{\|\vec a_j\|_2^2}{M}q_j,$$

在 $\vec a_i$ 与 $\vec a_j$ 共线时严格取极大值。进入远场后（$|a_{mi}|=1,\ \|\vec a_i\|_2 = \sqrt{M}$），因子 $1/\sqrt{M}$ 使 $\vec w_i^{\mathrm{IV}}$ 精确回到 $\vec a_i / M$ 且输出恢复为 $q_j$；若漏写 $1/\sqrt{M}$ 直接取单位范数，远场功率会虚高 $M$ 倍。可见，没有任何固定常规波束权重能在未知深度三维扫描中同时保证“峰位无偏”与“源强无偏”。

工程上对表面较平坦的设备成像时，通常先用激光测距或计算机辅助设计（CAD）图纸把扫描网格固定在已知二维发声面上，此时采用式(12-8)能兼顾横向定位与源强尺度。若要扫描未知深度的三维体网格，则需额外评估深度拉偏与权重放大效应。

<a name="sec-12-5"></a>

### 12.5 从PSF方程学习DAMAS与NNLS

#### 为什么需要非负反演

算出点扩散函数矩阵 $\mathbf P$ 和常规扫描图 $\vec b$ 后，下一步是逆向求解真实网格源功率 $\vec q$。将无噪线性模型 $\mathbf P\vec q = \vec b$ 的第 $i$ 行拆成自响应与跨格串扰两项：

$$\begin{aligned}
P_{ii}q_i+\sum_{j\ne i}P_{ij}q_j&=b_i,\\
q_i&=\frac{b_i-\sum_{j\ne i}P_{ij}q_j}{P_{ii}}.
\end{aligned}$$

在式(12-11)这样良态的 $2 \times 2$ 算例中，直接求逆 $\mathbf P^{-1}\vec b$ 就能精确还原 $[1, 1/4]^\top$。到了实际成像中，直接求逆会撞上两重困难。

第一，候选网格数 $J$ 常达数百上千（如图 62 中 $J = 441$），而 $M$ 支麦克风的互谱矩阵最多提供 $M^2$ 个实线性独立自由度；当 $J \gg M^2$ 时，$\mathbf P$ 严重秩亏，线性解无穷多。

第二，细密网格相邻列的传播向量高度接近，矩阵高度病态。微小统计涨落或几何误差经无约束求逆会被剧烈放大，在相邻格点上产生正负交替振荡，算出物理上不存在的**负声源功率**去硬凑扫描图。

回看式(12-6)，独立源均方功率 $q_j = \mathbb{E}[|s_j|^2]$ 在物理上必非负。Brooks 与 Humphreys 提出的 DAMAS 算法正是用上述逐行移项配合**非负截断**，抑制振荡并剥离旁瓣（对应 [Brooks 与 Humphreys 2004，式(18)、(23)、(24)](https://ntrs.nasa.gov/api/citations/20040073464/downloads/20040073464.pdf)）。

#### 原DAMAS一轮包含两个更新方向

DAMAS 从全零初值 $\vec q^{(0)} = \vec 0$ 起步，按网格索引做逐坐标迭代。在从 $i = 1$ 到 $J$ 的一次前向单向遍历（sweep）中，更新第 $i$ 格时，其余格点取当前最新可用值 $\tilde q_j$：编号在前的格点（$j < i$）用本轮刚算出的新值，编号在后的格点（$j > i$）暂用旧值：

$$\tilde q_j=
\begin{cases}
q_j^{\mathrm{new}},&j<i,\\
q_j^{\mathrm{old}},&j>i.
\end{cases}$$

先把其余格点泄漏到第 $i$ 格的贡献从 $b_i$ 中扣掉，得到净余量 $t_i$；再除以自响应 $P_{ii}$，并将负值截断为零：

$$\begin{aligned}
t_i&=b_i-\sum_{j\ne i}P_{ij}\tilde q_j,\\
q_i&\leftarrow\max\left\{0,\frac{t_i}{P_{ii}}\right\}.
\end{aligned}\tag{12-12}$$

这种“每算出一个新分量就立刻投入下一步”的就地更新，在数值代数上称为投影 Gauss–Seidel（GS）迭代。

阅读开源实现时需留意遍历方向约定。为消除网格编号顺序带来的方向偏置，原论文定义**完整一轮 DAMAS 迭代包含正向（$1 \to J$）与反向（$J \to 1$）两次单向遍历**；反向遍历时 $j > i$ 为刚更新的新值，$j < i$ 保留前向结束时的值。仅跑 $1 \to J$ 的单程更新应称为“一次前向遍历”，本书数值核对两者分别支持与记录。

#### 三次前向遍历的中间数

把式(12-11)的两格算例代入式(12-12)，这里 $P_{11} = P_{22} = 1$、$P_{12} = P_{21} = 1/4$ 且 $\vec b = [17/16, 1/2]^\top$，手算前三次前向遍历，直观观察旁瓣串扰如何逐轮削减：

- **第 1 次前向遍历**：初值 $q_1^{(0)} = q_2^{(0)} = 0$。先算第 $1$ 格得 $q_1^{(1)} = 17/16$；立刻代入第 $2$ 格扣串扰得 $t_2 = 1/2 - \frac{1}{4}\times\frac{17}{16} = 15/64 > 0$，故 $q_2^{(1)} = 15/64$。
- **第 2 次前向遍历**：用 $q_2^{(1)} = 15/64$ 更新第 $1$ 格得 $q_1^{(2)} = 17/16 - \frac{15}{256} = 257/256$；再用 $q_1^{(2)}$ 更新第 $2$ 格得 $q_2^{(2)} = 1/2 - \frac{257}{1024} = 255/1024$。
- **第 3 次前向遍历**：同理得 $q_1^{(3)} = 17/16 - \frac{255}{4096} = 4097/4096$，$q_2^{(3)} = 1/2 - \frac{4097}{16384} = 4095/16384$。

| 前向单向遍历次数 | $q_1$ | $q_2$ |
|---|---:|---:|
| 1 | $17/16 = 1.0625$ | $15/64 = 0.234375$ |
| 2 | $257/256 = 1.00390625$ | $255/1024 = 0.2490234375$ |
| 3 | $4097/4096 \approx 1.00024414$ | $4095/16384 \approx 0.24993896$ |

仅经三次前向遍历，估计值就已逼近真值 $[1, 0.25]^\top$ 到万分之三以内。为什么两格模型收敛极快，而紧邻格点会让 DAMAS 明显变慢？

**[★★ 进阶选读] 两格误差递推与矩阵分裂收敛机理**：下面用矩阵分裂拆清收敛因子如何由格点相关度决定。先回看式(12-8)的匹配权重 $\vec w_i = \vec a_i / \|\vec a_i\|_2^2$ 与式(12-9)的 PSF 定义 $P_{ij} = |\vec w_i^H\vec a_j|^2$，并引入归一化相关度 $\rho_{12} = \frac{|\vec a_1^H\vec a_2|^2}{\|\vec a_1\|_2^2\|\vec a_2\|_2^2} \in [0, 1]$ 来刻画两个导向向量在 $\mathbb{C}^M$ 中的夹角余弦平方。

从物理上看，Gauss–Seidel 按格轮流扣除邻格串扰：更新第 $1$ 格时，第 $2$ 格残留的误差经旁瓣 $P_{12}$ 倒灌并翻号传给第 $1$ 格；紧接着更新第 $2$ 格，这部分误差又经 $P_{21}$ 弹回第 $2$ 格。两格波束主瓣越重合，每轮弹回来的误差比例就越接近 $1$，收敛随之大幅放缓。

下面把这一过程写成精确误差递推。设真实正源解满足 $P_{11}q_1^\star + P_{12}q_2^\star = b_1$ 与 $P_{21}q_1^\star + P_{22}q_2^\star = b_2$，迭代全程保持在正象限内（未触及截零边界）。记第 $t$ 次前向遍历后的误差为 $\epsilon_i^{(t)} = q_i^{(t)} - q_i^\star$（$i = 1, 2$）。将真方程从式(12-12)的两步更新中减去，得到干净的两行误差递推：

$$\begin{aligned}
\epsilon_1^{(t+1)} &= -\frac{P_{12}}{P_{11}}\,\epsilon_2^{(t)},\\
\epsilon_2^{(t+1)} &= -\frac{P_{21}}{P_{22}}\,\epsilon_1^{(t+1)}
= \frac{P_{12}P_{21}}{P_{11}P_{22}}\,\epsilon_2^{(t)}.
\end{aligned}$$

写成矩阵分裂 $\mathbf P = \mathbf L + \mathbf U$，这里下三角（含主对角）与严格上三角分别为 $\mathbf L = \begin{pmatrix}P_{11} & 0\\ P_{21} & P_{22}\end{pmatrix}$ 与 $\mathbf U = \begin{pmatrix}0 & P_{12}\\ 0 & 0\end{pmatrix}$，于是无约束 $2 \times 2$ 迭代矩阵与唯一非零特征值（每轮收缩因子 $\rho_{\mathrm{GS}}$）为：

$$-\mathbf L^{-1}\mathbf U=
\begin{pmatrix}
0 & -P_{12}/P_{11}\\
0 & P_{12}P_{21}/(P_{11}P_{22})
\end{pmatrix},\qquad
\rho_{\mathrm{GS}} = \frac{P_{12}P_{21}}{P_{11}P_{22}}.$$

再把匹配权重 $P_{11} = P_{22} = 1$、$P_{12} = |\vec a_1^H\vec a_2|^2 / \|\vec a_1\|_2^4$ 与 $P_{21} = |\vec a_1^H\vec a_2|^2 / \|\vec a_2\|_2^4$ 代入 $\rho_{\mathrm{GS}}$。注意近场两列范数不等时 $\mathbf P$ 不对称（$P_{12} \ne P_{21}$），但分子分母中的范数之比在乘积 $P_{12}P_{21}$ 中恰好抵消：

$$\rho_{\mathrm{GS}}
= \frac{|\vec a_1^H\vec a_2|^4}{\|\vec a_1\|_2^4\|\vec a_2\|_2^4}
= \left(\frac{|\vec a_1^H\vec a_2|^2}{\|\vec a_1\|_2^2\|\vec a_2\|_2^2}\right)^2
= \rho_{12}^2.$$

从直觉上看，误差从第 $2$ 格传给第 $1$ 格时乘了一次耦合比 $P_{12}/P_{11}$，紧接着又从第 $1$ 格弹回第 $2$ 格乘了一次 $P_{21}/P_{22}$，“一去一回”连乘两次，恰好得到平方级别的收缩因子 $\rho_{12}^2$。

若改用 §12.7 的秩一模板向量 $\vec h_i = \operatorname{vec}(\vec a_i\vec a_i^H)$，也可等价写成 $\rho_{\mathrm{GS}} = |\vec h_1^H\vec h_2|^2 / (\|\vec h_1\|_2^2\|\vec h_2\|_2^2)$。仅当两列等范数时，才有 $P_{12} = P_{21} = \rho_{12}$，收缩因子才进一步简写为 $P_{12}^2$。

代回式(12-11)的等范数例立刻可以验算：$\rho_{12} = 1/4$，$\rho_{\mathrm{GS}} = (1/4)^2 = 1/16$，误差由 $\epsilon_2^{(0)} = -1/4$ 逐轮缩为 $-1/64$、$-1/1024$ 与 $-1/16384$，与上表逐位吻合。

再检验不等范数近场缩放：将 $\vec a_2$ 放大 $2$ 倍（见 [E12-15](#e12-15)），虽然 $P_{12} = 1$ 且 $P_{21} = 1/16$，用精确乘积仍得 $\rho_{\mathrm{GS}} = 1 \times (1/16) = 1/16$，并不会停滞。反之，若两格极近使 $\rho_{12} = 0.99$，则 $\rho_{\mathrm{GS}} = 0.99^2 = 0.9801$，收敛显著变慢（见 [E12-02](#e12-02)）。

上述线性误差递推适用于两格内点无截断情形；在一般秩亏网格（$J > M^2$）与非负截断下，由 §12.7 将证明的 Chardon 等人（2021）等价定理可知，只要模板 Gram 对角元 $G_{ii} = \|\vec a_i\|_2^4 > 0$，未松弛投影坐标下降每步仍单调降低完整 CSM 二次目标 $F(\vec q)$。工程上应同时监控轮数、步长变化量与残差范数，不把跑满最大轮数当成收敛。

#### 扫描域NNLS改变了目标 [★★ 进阶选读]

在噪声或失配下 $\mathbf P\vec q = \vec b$ 无法精确满足时，另一种自然思路是求解**扫描域非负最小二乘（NNLS）**，显式最小化整张扫描图的平方残差：

$$\min_{\vec q\ge 0}\;\frac{1}{2}\|\mathbf P\vec q-\vec b\|_2^2.
\tag{12-13}$$

记目标梯度为 $\vec u = \mathbf P^\top(\mathbf P\vec q - \vec b)$。无约束时令 $\vec u = \vec 0$；加上非负边界 $\vec q \ge 0$ 后，可以用开口向上的抛物线撞上“$q_i \ge 0$ 左墙”直观理解其 Karush–Kuhn–Tucker（KKT）一阶条件（推导见[附录 C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2)）：

- **情形一（内部最优点，$q_i > 0$）**：保持其余坐标不变，左右微调均可行，故该处切线必水平，即 $u_i = 0$。
- **情形二（边界锁死点，$q_i = 0$）**：只能向右增大 $q_i$；为保证 $q_i = 0$ 是可行谷底，向右走目标不能下降，故斜率必非负，即 $u_i \ge 0$。

合并两类情形，由此写出非负性、梯度非负性与互补松弛条件：

$$\begin{gathered}
\vec q\ge 0,\qquad \vec u\ge 0,\\
q_i u_i=0\quad\text{对每个 }i=1,\ldots,J.
\end{gathered}\tag{12-14}$$

常见误区是以 DAMAS 截断 GS 迭代去等同于求解式(12-13)。用极简反例就能区分：沿用式(12-11)的 $\mathbf P$，但取扫描观测 $\vec b = [1, 0]^\top$。按式(12-12)做 DAMAS 更新，第一步得 $q_1 = 1$、$q_2 = \max(0, -1/4) = 0$，此后永远停在 $[1, 0]^\top$，扫描平方残差为 $1/16 \approx 0.0625$。

而按式(12-14)求解扫描域 NNLS，稍微调小 $q_1$ 虽然在第 $1$ 格付出微小代价，却能明显减轻泄漏到第 $2$ 格的残差，最优解落在 $[16/17, 0]^\top$，扫描平方残差降至 $1/17 \approx 0.0588$。DAMAS 固定点在完整 CSM 下真正对应的凸目标，将在 §12.7 完整展开并配等值线图对照。

图 165 先把 DAMAS 如何从宽糊斑逐轮聚焦出双锐峰，以及下一节对角删除（DR）为何在旁瓣处跌破零线画在一处对照。

![图165：DAMAS 非负反卷积收敛过程与对角删除产生负旁瓣的物理机制](../figures/fig165_damas_convergence_dr_lobes.png)

读图 165 可以直观对比两类关键现象：

- **子图 (a) DAMAS 非负反卷积迭代收敛**：第 $0$ 轮灰色虚线是宽主瓣带旁瓣的常规扫描糊斑；经过 $10$ 轮高斯–赛德尔迭代（橙点划线）主峰明显收窄；跑至 $200$ 轮（绿实线）后旁瓣归零，双峰精准收敛至蓝点标出的真实源强。
- **子图 (b) 对角删除（DR）产生负旁瓣的成因**：蓝虚线为含自噪声底座的完整 CSM 扫描，处处非负；红实线去掉主对角正项后矩阵失去半正定性，主峰抬升对比度的同时，旁瓣区二次型跌破零线（淡红阴影区）。

<a name="sec-12-6"></a>

### 12.6 对角删除：少一种污染，也少一部分目标

#### 对角项包含目标与通道噪声

在风洞试验或高速气流旁测量时，气流掠过麦克风保护网会在各传感器上产生强烈的局部湍流脉动自噪声。当阵元间距大于湍流空间相关尺度时，这类自噪声与前放热噪声在不同通道之间近似不相关。

在无限快拍极限下，不相关通道自噪声的贡献 $\mathbf R_{nn} = \operatorname{diag}(\sigma_1^2,\ldots,\sigma_M^2)$ 全部集中在 CSM 主对角线上，非对角互谱不受污染。工程上因此广泛采用**对角删除（Diagonal Removal，DR）**，直接将观测 CSM 主对角线置零：

$$\begin{gathered}
\mathbf D_R=\operatorname{diag}(R_{11},\ldots,R_{MM}),\\
\mathbf R_{\mathrm{trim}}=\mathbf R-\mathbf D_R.
\end{gathered}\tag{12-15}$$

这里 $\operatorname{diag}(\cdot)$ 作用于方阵时表示提取主对角阵，与由向量构造对角阵的 $\operatorname{diag}(\vec q)$ 按自变量类型区分。

对角删除同时带来代价：主对角元 $R_{mm} = \sum_{j=1}^J q_j|a_{mj}|^2 + \sigma_m^2$ 既含自噪声 $\sigma_m^2$，也含**目标声源自身的通道自功率**。主对角置零在清走自噪声的同时，也丢掉了 $M$ 条对角观测方程。此外，有限快拍下不相关噪声的样本互谱并不严格为零；若大尺度湍流使邻麦风噪跨通道相关，对角删除也无法将其消除。

一旦对观测矩阵执行对角删除，后续的常规扫描、补偿因子与反演 PSF 矩阵都应同步改用删对角算子，不要将删对角扫描图与完整 CSM 的标准 PSF 混配（参见 [Brooks 与 Humphreys 2004，式(17)、(20)、(21)](https://ntrs.nasa.gov/api/citations/20040073464/downloads/20040073464.pdf)，删对角 PSF 的非对角元允许为负）。

#### 为什么会出现负扫描值

初次开启对角删除做波束扫描时，常会看到数组里出现负数，产生“功率怎么会是负的”的疑问。用一个 $2 \times 2$ 玩具算例即可看透：取主对角置零、非对角均为 $1/2$ 的实对称矩阵 $\mathbf R_{\mathrm{trim}}$，代入反相导向权重 $\vec w = [1/2, -1/2]^\top$：

$$\begin{aligned}
\mathbf R_{\mathrm{trim}}&=
\begin{pmatrix}0&1/2\\1/2&0\end{pmatrix},\\
\mathbf R_{\mathrm{trim}}\vec w&=
\begin{pmatrix}-1/4\\1/4\end{pmatrix},\\
b&=\vec w^H\mathbf R_{\mathrm{trim}}\vec w=-\frac{1}{4}<0.
\end{aligned}$$

观察矩阵的迹与特征值：$\operatorname{tr}(\mathbf R_{\mathrm{trim}}) = 0$，两个特征值为 $+1/2$ 与 $-1/2$。**删去主对角正能量后，$\mathbf R_{\mathrm{trim}}$ 不再是半正定矩阵**。它的二次型仅汇集跨通道互相关，负值只表示两路信号在该扫描相位下反相抵消，并不意味着物理空间存在“负声能”。

绘制声压级热力图取对数时，软件会把非正像素截到显示下限；但在送入去对角反演或检验残差前，需要保留截断前的有符号原始值（见 §12.7 去对角对照与 [E12-15](#e12-15)）。

#### 麦数补偿因子有适用条件

结合式(12-7)～(12-9)的常规扫描 $b_i = \vec w_i^H\mathbf R\vec w_i$、PSF 系数 $P_{ij} = |\vec w_i^H\vec a_j|^2$ 与式(12-15)的删对角矩阵 $\mathbf R_{\mathrm{trim}} = \mathbf R - \operatorname{diag}(\mathbf R)$，可以看到对角删除具有鲜明的双面效应。

一方面，不相关通道自噪声 $\mathbf R_{nn} = \operatorname{diag}(\sigma_1^2,\ldots,\sigma_M^2)$ 满足 $\mathbf R_{nn} - \operatorname{diag}(\mathbf R_{nn}) = \mathbf 0$，稳态自噪声底噪被整块清走；另一方面，目标声源在各通道的自功率 $|a_{mj}|^2 q_j$ 也被一并挖走，不仅让真源处的响应缩水，还会把原本处处非负的 PSF 旁瓣向下平移，使弱耦合方向出现负旁瓣。

为此，先写出未补偿与补偿后的**对角删除（DR）扫描功率**：

$$\begin{aligned}
b_{\mathrm{DR,raw},i}
&= \vec w_i^H\bigl(\mathbf R - \operatorname{diag}(\mathbf R)\bigr)\vec w_i\\
&= \vec w_i^H\mathbf R_{\mathrm{trim}}\vec w_i,\\
b_{\mathrm{DR},i} &= \gamma_i\,b_{\mathrm{DR,raw},i},
\end{aligned}$$

其中 $\gamma_i > 0$ 是待求的格点补偿因子。将非相干多源模型 $\mathbf R = \sum_{j=1}^J q_j\vec a_j\vec a_j^H + \operatorname{diag}(\sigma_1^2,\ldots,\sigma_M^2)$ 代入 $b_{\mathrm{DR,raw},i}$，对角自噪声整项归零。

同时，对角阵 $\mathbf D_{a,j} = \operatorname{diag}(|a_{1j}|^2,\ldots,|a_{Mj}|^2)$ 的二次型展开为 $\vec w_i^H\mathbf D_{a,j}\vec w_i = \sum_{m=1}^M w_{mi}^*|a_{mj}|^2 w_{mi} = \sum_{m=1}^M |w_{mi}|^2|a_{mj}|^2$，因此每个单位源模板减去自身主对角后给出：

$$\begin{aligned}
\vec w_i^H\bigl(\vec a_j\vec a_j^H - \mathbf D_{a,j}\bigr)\vec w_i
&= |\vec w_i^H\vec a_j|^2 - \sum_{m=1}^{M}|w_{mi}|^2|a_{mj}|^2.
\end{aligned}$$

先记一条极好记的矩阵数格直觉：**$2$ 麦共 $4$ 格、对角删除挖去 $2$ 格**。等幅 $M = 2$ 支麦克风的 $2 \times 2$ 互谱矩阵共有 $4$ 个格子（$2$ 个主对角自功率格与 $2$ 个非对角互谱格）；挖掉 $2$ 个主对角格后只剩一半能量，因此远场补偿因子恰好是 $4 / 2 = 2$；推广到 $M$ 支等幅麦克风，就是总格数 $M^2$ 除以剩余非对角格数 $M(M - 1)$，即 $M / (M - 1)$。

由此得到配套的**修正对角删除点扩散函数（DR PSF）**：

$$\begin{aligned}
P_{\mathrm{DR,raw},ij}
&= |\vec w_i^H\vec a_j|^2 - \sum_{m=1}^{M}|w_{mi}|^2|a_{mj}|^2,\\
P_{\mathrm{DR},ij} &= \gamma_i\,P_{\mathrm{DR,raw},ij},
\end{aligned}$$

从而保持线性混合关系 $b_{\mathrm{DR},i} = \sum_{j=1}^J P_{\mathrm{DR},ij} q_j$。上式直接说明了负旁瓣的由来：只要跨格波束对齐项 $|\vec w_i^H\vec a_j|^2$ 小于被扣掉的通道自功率项 $\sum_{m=1}^M |w_{mi}|^2|a_{mj}|^2$，$P_{\mathrm{DR},ij}$ 就会严格为负。

令 $j = i$ 并代入式(12-8)的匹配权重 $\vec w_i = \vec a_i / (\vec a_i^H\vec a_i)$，单源在自身格点处的未补偿删对角响应缩水为：

$$\begin{aligned}
P_{\mathrm{DR,raw},ii}
&=\frac{(\vec a_i^H\vec a_i)^2-\sum_{m=1}^{M}|a_{mi}|^4}{(\vec a_i^H\vec a_i)^2}\\
&=1-\frac{\sum_{m=1}^{M}|a_{mi}|^4}{(\vec a_i^H\vec a_i)^2}.
\end{aligned}$$

令补偿后的对角元 $P_{\mathrm{DR},ii} = \gamma_i P_{\mathrm{DR,raw},ii} = 1$，就解出位置相关的精确补偿因子 $\gamma_i$：

$$\gamma_i=
\frac{(\vec a_i^H\vec a_i)^2}
{(\vec a_i^H\vec a_i)^2-\sum_{m=1}^{M}|a_{mi}|^4}.
\tag{12-16}$$

逐项代读式(12-16)的分子与分母：

- **分子 $(\vec a_i^H\vec a_i)^2 = \bigl(\sum_{m=1}^M |a_{mi}|^2\bigr)^2$**：完整 CSM 下匹配滤波收集到的总平方能量（含 $M$ 个对角自功率项与 $M(M-1)$ 个跨通道对）。
- **减项 $\sum_{m=1}^M |a_{mi}|^4$**：主对角置零时被挖掉的 $M$ 个通道自功率平方贡献。
- **分母 $(\vec a_i^H\vec a_i)^2 - \sum_{m=1}^M |a_{mi}|^4 = \sum_{m\ne n} |a_{mi}|^2|a_{ni}|^2$**：仅靠跨通道非对角对保留下来的有效目标能量。
- **比值 $\gamma_i$**：总能量与保留能量之比（至少有两麦收到信号时恒满足 $\gamma_i > 1$），乘回它即可将真源响应拉回单位尺度 $1$。

代入两个极限就能直观检验式(12-16)。若只有 $1$ 支麦克风收到非零信号，分母为零，删对角已清光全部观测，任何有限因子都无法复原。在远场等幅情形（$|a_{mi}| = c_0 > 0, M > 1$）下，$(\vec a_i^H\vec a_i)^2 = M^2 c_0^4$ 且 $\sum_m |a_{mi}|^4 = M c_0^4$，式(12-16)退化为常见的常数因子 $\frac{M^2}{M^2 - M} = \frac{M}{M - 1}$。

回验式(12-10)的双麦两格基准：$|w_{mi}| = 1/2$、$|a_{mj}| = 1$、$\gamma_i = 2$，于是 $\sum_m |w_{m1}|^2|a_{m2}|^2 = 1/2$。因为 $P_{12} = 1/4 < 1/2$，修正 DR PSF 给出 $P_{\mathrm{DR},12} = 2(1/4 - 1/2) = -1/2 < 0$（与 [E12-06](#e12-06) 一致）。

再看近场通道幅度明显不等的例子：取 $\vec a = [1, 2]^\top$，匹配权重为 $\vec w = \vec a / 5 = [1/5, 2/5]^\top$。完整 CSM 响应为 $1$；删去对角元 $1$ 和 $4$ 后，仅余两个非对角元 $2$，二次型跌至 $2 \times \frac{1}{5} \times \frac{2}{5} \times 2 = 8/25 = 0.32$。套用远场双麦因子 $2$ 仅恢复到 $0.64$，代入式(12-16)算出精确因子 $\gamma = 25 / (25 - 17) = 25/8$，才将单源响应精确拉回 $1$（见图 64(b)）。

失效边界也同样明确：对角删除无法清除跨通道相关的背景噪声（如大尺度湍流或墙面混响），且有限快拍下的非对角噪声涨落仍会保留；进入反演时须将 $b_{\mathrm{DR},i}$ 与 $P_{\mathrm{DR},ij}$ 成对配套，不能混用完整 CSM 的标准 PSF。

<a name="sec-12-7"></a>

### 12.7 保留互谱矩阵：直接拟合源统计模型

#### 从矩阵元素构造字典

回顾 §12.4～§12.5，常规扫描与 DAMAS 都先把 $M \times M$ 的复数互谱矩阵压缩成 $J$ 个实标量 $b_i = \vec w_i^H\hat{\mathbf R}\vec w_i$。既然式(12-6)已经给出源功率 $q_j$ 与互谱矩阵的线性关系 $\mathbf R \approx \sum_{j=1}^J q_j\vec a_j\vec a_j^H$，也可以绕开扫描投影，直接用候选源秩一模板拟合观测矩阵 $\hat{\mathbf R}$ 的全部元素——这就是**协方差矩阵拟合（Covariance Matrix Fitting，CMF）**。

记 $\operatorname{vec}(\cdot)$ 表示按列优先把 $M \times M$ 矩阵拉直为 $M^2 \times 1$ 列向量，由列向 Khatri–Rao 积 $\diamond$ 的恒等式 $\operatorname{vec}(\mathbf A\operatorname{diag}(\vec q)\mathbf A^H) = (\mathbf A^* \diamond \mathbf A)\vec q$（推导与维度核对见[附录 C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3)），可把各格点的单位源模板 $\mathbf T_j = \vec a_j\vec a_j^H$ 拼成矩阵域非负最小二乘问题：

$$\begin{aligned}
\vec c&=\operatorname{vec}(\hat{\mathbf R}),\\
\vec h_j&=\operatorname{vec}(\vec a_j\vec a_j^H)=\vec a_j^*\otimes\vec a_j,\\
\mathbf H&=[\vec h_1,\ldots,\vec h_J]=\mathbf A^*\diamond\mathbf A,\\
\min_{\vec q\ge 0}\;&\|\mathbf H\vec q-\vec c\|_2^2.
\end{aligned}\tag{12-17}$$

若初次见到 $\operatorname{vec}$、$\otimes$ 与 $\diamond$ 觉得抽象，拿一个双麦（$2 \times 2$）矩阵直接按列拉直就全看透了：设观测 $\hat{\mathbf R} = \begin{pmatrix}R_{11} & R_{12}\\ R_{21} & R_{22}\end{pmatrix}$、某格导向列 $\vec a_j = [a_{1j}, a_{2j}]^\top$，则该格模板矩阵为 $\vec a_j\vec a_j^H = \begin{pmatrix}|a_{1j}|^2 & a_{1j}a_{2j}^*\\ a_{2j}a_{1j}^* & |a_{2j}|^2\end{pmatrix}$。

- **`vec(·)` 就是“竖着按列抄成一长条”**：先把第 1 列抄下来，再接上第 2 列，观测变成 $4 \times 1$ 长向量 $\vec c = [R_{11}, R_{21}, R_{12}, R_{22}]^\top$；
- **Kronecker 积 $\vec a_j^*\otimes\vec a_j$ 只是模板拉直的简写**：把 $\vec a_j\vec a_j^H$ 按列抄下，正好是 $\vec h_j = [|a_{1j}|^2,\, a_{2j}a_{1j}^*,\, a_{1j}a_{2j}^*,\, |a_{2j}|^2]^\top = [a_{1j}^*\vec a_j^\top,\, a_{2j}^*\vec a_j^\top]^\top$；
- **Khatri–Rao 积 $\mathbf A^*\diamond\mathbf A$ 就是“按格并排拼大表”**：把全部 $J$ 个格点拉直后的 $4 \times 1$ 模板条 $\vec h_1,\ldots,\vec h_J$ 逐列拼成 $4 \times J$ 的系数矩阵 $\mathbf H$；
- **Frobenius 范数平方 $\|\mathbf E\|_F^2$ 就是“逐格误差平方和”**：把残差矩阵 $\mathbf E = \sum_j q_j\vec a_j\vec a_j^H - \hat{\mathbf R}$ 里 4 个格子的误差模平方全加起来，与拉直后的普通欧氏距离平方 $\|\mathbf H\vec q - \vec c\|_2^2$ 完全是同一笔账。

字典 $\mathbf H \in \mathbb{C}^{M^2 \times J}$ 的每列 $\vec h_j$ 属于 $\mathbb{C}^{M^2}$（与 §12.8 中 $M$ 维的相干通道向量 $\vec h$ 维度不同）。这一基础模型暂未加入噪声方差列、稀疏预算或相关源交叉项。

#### 实向量化为什么有平方根2

常见 NNLS 求解器（如 Lawson–Hanson 有效集法）只接收实数矩阵与实数向量，如何把复数式(12-17)无损改写成实数问题？因为待求 $\vec q \in \mathbb{R}_+^J$ 为实向量，残差矩阵 $\mathbf E$ 恒为厄米矩阵：主对角元 $E_{mm}$ 为实数，下三角元与上三角元共轭，故 $|E_{nm}|^2 = |E_{mn}|^2 = (\operatorname{Re} E_{mn})^2 + (\operatorname{Im} E_{mn})^2$。

按对角线与上下三角合并同类项，把 $M^2$ 个元素的模平方整理为：

$$\begin{aligned}
\|\mathbf E\|_F^2&=\sum_{m=1}^{M}E_{mm}^2
+2\sum_{1\le m<n\le M}(\operatorname{Re} E_{mn})^2\\
&\quad+2\sum_{1\le m<n\le M}(\operatorname{Im} E_{mn})^2.
\end{aligned}\tag{12-18}$$

式(12-18)直接给出紧凑实数字典的构造方式：从每个 $M \times M$ 厄米矩阵中取出 $M$ 个实对角元、$\frac{M(M-1)}{2}$ 个上三角实部（**乘以 $\sqrt{2}$**）以及 $\frac{M(M-1)}{2}$ 个上三角虚部（**同样乘以 $\sqrt{2}$**），拼成长为 $M^2$ 的实列向量。

用 $2 \times 2$ 厄米矩阵 $\mathbf E = \begin{pmatrix}E_{11} & a + \mathrm{j}b \\ a - \mathrm{j}b & E_{22}\end{pmatrix}$ 拉直即可验算：按四个元素求模平方得 $\|\mathbf E\|_F^2 = E_{11}^2 + E_{22}^2 + 2a^2 + 2b^2$。

按上述规则拼出的实列向量为 $\vec e_{\mathbb{R}} = [E_{11},\; E_{22},\; \sqrt{2}a,\; \sqrt{2}b]^\top$，求欧氏范数平方恰好还原 $E_{11}^2 + E_{22}^2 + 2a^2 + 2b^2$，与完整复数 Frobenius 范数严格等价。

实现时应避开两类常见疏漏：一是删去下三角时忘乘 $\sqrt{2}$，导致跨通道相位互谱权重减半（见 [E12-10](#e12-10)）；二是直接取 `np.real()` 丢掉虚部，抹去奇对称相位差而产生镜像伪峰。

#### DAMAS固定点何时对应完整CSM拟合 [★★★ 专题深化]

前文 §12.5 留下一个关键问题：既然 DAMAS 的投影 GS 迭代并不最小化扫描域残差 $S(\vec q) = \|\mathbf P\vec q - \vec b\|_2^2$，它到底在优化哪个凸目标？Chardon 等人（2021）证明，在**完整 CSM** 与**式(12-8)匹配权重**下，未松弛 DAMAS 正是在对完整 CSM Frobenius 目标 $F(\vec q) = \|\mathbf E\|_F^2$ 执行单坐标轮换下降。

背后的几何差异其实十分直接：扫描域 NNLS 把 $M \times M$ 互谱压成 $J$ 个波束读数再求平方差，海森矩阵为 $\mathbf P^\top\mathbf P$；完整 CSM 拟合直接对矩阵所有元素求平方差，海森矩阵是模板 Gram 矩阵 $\mathbf G$。由于匹配权重只是把 $\mathbf G$ 与线性项 $\vec\beta$ 的每一行同乘正标量 $\Lambda_{a,ii} = \|\vec a_i\|_2^4$，单坐标求极小值时这个正因子会分子分母相消，使 DAMAS 一步更新与 CMF 坐标下降完全重合。

下面借助迹的循环性质 $\operatorname{tr}(\mathbf X\mathbf Y) = \operatorname{tr}(\mathbf Y\mathbf X)$、Frobenius 内积 $\langle\mathbf X, \mathbf Y\rangle_F = \operatorname{tr}(\mathbf X^H\mathbf Y)$ 及非负凸二次规划的 KKT 条件（[附录 C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2)）完成逐步推导。

记第 $j$ 格模板为 $\mathbf T_j = \vec a_j\vec a_j^H$。展开 $F(\vec q)$ 时，二次项系数为模板内积 $G_{ij} = \langle\mathbf T_i, \mathbf T_j\rangle_F = \operatorname{tr}(\mathbf T_i^H\mathbf T_j)$，循环移位后缩成标量：

$$\begin{aligned}
G_{ij}&=\operatorname{tr}(\vec a_i\vec a_i^H\vec a_j\vec a_j^H)
=\operatorname{tr}(\vec a_j^H\vec a_i\vec a_i^H\vec a_j)\\
&=(\vec a_j^H\vec a_i)(\vec a_i^H\vec a_j)
=|\vec a_i^H\vec a_j|^2.
\end{aligned}$$

同理，记一次项系数向量为 $\vec\beta \in \mathbb{R}^J$，与式(12-17)的 $M^2$ 维字典列 $\vec h_j$ 及 §12.8 的 $M$ 维相干向量 $\vec h$ 明确区分；其第 $i$ 项为 $\beta_i = \langle\mathbf T_i, \hat{\mathbf R}\rangle_F = \operatorname{tr}(\vec a_i\vec a_i^H\hat{\mathbf R}) = \vec a_i^H\hat{\mathbf R}\vec a_i$。

对照式(12-8)～(12-9)的匹配权重 $\vec w_i = \vec a_i / (\vec a_i^H\vec a_i)$，定义正定对角行尺度阵 $\boldsymbol\Lambda_a \in \mathbb{R}^{J\times J}$（$\Lambda_{a,ii} = (\vec a_i^H\vec a_i)^2 > 0$），提出 $\Lambda_{a,ii}$ 就得到精确的行尺度恒等式：

$$\begin{aligned}
G_{ij}&=|\vec a_i^H\vec a_j|^2,\qquad
\beta_i=\vec a_i^H\hat{\mathbf R}\vec a_i,\\
\Lambda_{a,ii}&=(\vec a_i^H\vec a_i)^2>0,\\
\mathbf G&=\boldsymbol\Lambda_a\mathbf P,\qquad
\vec\beta=\boldsymbol\Lambda_a\vec b.
\end{aligned}\tag{12-19}$$

由此把完整 CSM 平方残差 $F(\vec q) = \|\sum_j q_j\mathbf T_j - \hat{\mathbf R}\|_F^2$ 逐项展开为关于 $\vec q$ 的凸二次函数：

$$\begin{aligned}
F(\vec q)&=\|\mathbf E_q\|_F^2\\
&=\vec q^\top\mathbf G\vec q-2\vec\beta^\top\vec q
+\|\hat{\mathbf R}\|_F^2.
\end{aligned}\tag{12-20}$$

固定其余坐标 $q_{j\ne i}$、对 $q_i \ge 0$ 求单坐标极小值，记净余量 $r_i^G = \beta_i - \sum_{j\ne i} G_{ij} q_j$ 与 $r_i^P = b_i - \sum_{j\ne i} P_{ij} q_j$。代入式(12-19)，分子分母同约正因子 $\Lambda_{a,ii} > 0$：

$$\begin{aligned}
q_i&\leftarrow\max(0,r_i^G/G_{ii})
=\max\bigl(0,(\Lambda_{a,ii}r_i^P)/(\Lambda_{a,ii}P_{ii})\bigr)\\
&=\max(0,r_i^P/P_{ii}).
\end{aligned}\tag{12-21}$$

式(12-21)与未松弛 DAMAS 更新式(12-12)逐字一致。因为 Gram 矩阵 $\mathbf G \succeq 0$，$F(\vec q)$ 为凸二次函数；满足互补条件 $\vec q \ge 0$、$\mathbf G\vec q - \vec\beta \ge 0$ 与 $q_i(\mathbf G\vec q - \vec\beta)_i = 0$ 的收敛固定点即式(12-20)的全局最优解（参见 [Chardon 等 2021，§3.1～3.3 定理 1～3](https://gilleschardon.fr/papers/damascmf.pdf)）。

反观扫描域 NNLS $S(\vec q) = \|\mathbf P\vec q - \vec b\|_2^2$，其海森矩阵为 $\mathbf P^\top\mathbf P \ne \mathbf G$，因此两者是不同的优化问题。

用一个两格离网格算例就能把两个目标的分歧看清：沿用式(12-10)～(12-11)的字典与 $\mathbf P$，由离网格单快拍向量 $\vec v = \sqrt{4/3}[1, e^{\mathrm{j}\pi/3}]^\top$ 构造合法秩一半正定观测 $\mathbf R = \vec v\vec v^H$。

两列范数平方均为 $2$，故 $\boldsymbol\Lambda_a = 4\mathbf I_2$、$|\vec a_1^H\vec a_2|^2 = 1$、$\|\mathbf R\|_F^2 = (\vec v^H\vec v)^2 = 64/9$；直接算出 $\vec w_2^H\vec v = 0$（$b_2 = 0$）与 $b_1 = \frac{1}{3}|1 + e^{\mathrm{j}\pi/3}|^2 = 1$，验证 $\vec b = [1, 0]^\top$ 来自合法半正定 CSM：

$$\begin{gathered}
\mathbf G=\begin{pmatrix}4&1\\1&4\end{pmatrix},\qquad
\vec b=\begin{pmatrix}1\\0\end{pmatrix},\\
\vec\beta=\boldsymbol\Lambda_a\vec b=[4,\;0]^\top,\qquad
\|\mathbf R\|_F^2=\frac{64}{9}.
\end{gathered}\tag{12-22}$$

直接写出非负象限 $(q_1, q_2) \ge 0$ 上两个目标的显式表达式：

$$\begin{aligned}
F(q_1,q_2)&=4q_1^2+2q_1q_2+4q_2^2-8q_1+\frac{64}{9},\\
S(q_1,q_2)&=\left(q_1+\frac{q_2}{4}-1\right)^2+\left(\frac{q_1}{4}+q_2\right)^2.
\end{aligned}\tag{12-23}$$

无约束逆 $\mathbf P^{-1}\vec b = [16/15, -4/15]^\top$ 落入负半平面。在可行域边界 $q_2 = 0$ 上分别求极小值：$F(q_1, 0) = 4(q_1 - 1)^2 + 28/9$ 在 $[1, 0]^\top$ 处取全局最小 $28/9$（此时 $S = 1/16$，与 DAMAS 固定点重合）；$S(q_1, 0) = (q_1 - 1)^2 + q_1^2/16$ 在 $[16/17, 0]^\top$ 处取全局最小 $1/17$（此时 $F = 8128/2601$）。

| 求解方案 | 最优非负源强 $\vec q$ | 扫描平方残差 $S(\vec q)$ | 完整 CSM 平方残差 $F(\vec q)$ |
|---|---|---:|---:|
| DAMAS 固定点 / 完整 CSM 非负拟合 | $[1, 0]^\top$ | $1/16 \approx 0.06250$ | $28/9 \approx 3.11111$ |
| 扫描域 NNLS | $[16/17, 0]^\top$ | $1/17 \approx 0.05882$ | $8128/2601 \approx 3.12495$ |

若改用 §12.6 的一致去对角投影（将模板与观测主对角均置零并乘两麦因子 $2$，保留负扫描值 $-4/3$ 不截零；手算推导见 [E12-15](#e12-15)），两种目标同样给出不同的边界最优解：

| 去对角求解方案 | 最优非负源强 $\vec q$ | 补偿后扫描平方残差 | 去对角 CSM 平方残差 |
|---|---|---:|---:|
| 去对角 CSM 非负拟合 | $[2/3, 0]^\top$ | $1$ | $8/3 \approx 2.66667$ |
| 去对角扫描域 NNLS | $[16/15, 0]^\top$ | $4/5 = 0.8$ | $224/75 \approx 2.98667$ |

两张表的对角比较表明：两种方案在各自声明的标尺上都达到了全局最优，不能跨标尺拿 $0.05882 < 3.11111$ 评判谁更准确；且因真实源落在两格之外，两组边界解都不等于真实物理源强。这一等价性要求 CSM 与模板保留完整对角线、不预先截零负扫描值，且不含噪声列、$\ell_1$ 预算或截距项（无需等范数列假设）。图 75 把式(12-23)的两组等值线并排画出，直观展示海森矩阵旋转如何移动边界相切点。

![图75 两种成像目标的非负等值线与不同最小点](../figures/fig75_imaging_objectives.png)

读图 75（$q_1 \in [0.8, 1.1],\; q_2 \in [0, 0.2]$）可以看到同一输入产生不同最优点的几何根源：

- **子图 (a) 扫描平方残差 $S(q_1, q_2) = \|\mathbf P\vec q - \vec b\|_2^2$**：蓝色椭圆等值线的无约束谷底位于负半平面 $[16/15, -4/15]^\top$，受边界 $q_2 = 0$ 阻挡后相切于蓝色圆点 $(16/17, 0) \approx (0.9412, 0)$，取得最小扫描残差 $1/17 \approx 0.05882$；右侧绿色方点 $(1, 0)$ 处残差略高，为 $1/16 = 0.06250$。
- **子图 (b) 完整 CSM Frobenius 平方残差 $F(q_1, q_2)$**：海森矩阵从 $\mathbf P^\top\mathbf P$ 变为模板 Gram 矩阵 $\mathbf G$ 后，绿色椭圆主轴方向发生旋转，与边界 $q_2 = 0$ 的切点右移到绿色方点 $(1, 0)$（即 DAMAS 固定点），取得最小矩阵残差 $28/9 \approx 3.11111$；蓝色圆点处矩阵残差升至 $8128/2601 \approx 3.12495$。

#### 噪声与源量预算怎样改变拟合目标 [★★ 进阶选读]

实际观测互谱常混有未知功率的空间白噪声 $\sigma^2\mathbf I$，且 $J \gg M^2$，需要稀疏先验抑制伪峰。多支麦克风为何能把声源与白噪声分开？以两麦单源 $\vec a = [1, 2]^\top$ 为例：源模板在实向量化字典中的列 $[1, 4, 2\sqrt{2}, 0]^\top$ 含有非零跨通道互谱，而白噪声列 $[1, 1, 0, 0]^\top$ 的非对角项全为零，两列线性无关，因而能从主对角 $2.5, 8.5$、非对角 $4$ 的观测中精确解出源强 $q = 2$ 与噪声底 $\sigma^2 = 0.5$；一旦退化成单支麦克风，两项混进同一条方程 $q + \sigma^2 = 2.5$，便再也无法拆分（详细手算见 [E12-14](#e12-14)）。

Yardibi 等人在 CMF 中引入了单位范数列归一化、未知对角噪声项与源功率总和 $\ell_1$ 预算约束。记单位范数列字典为 $\tilde{\mathbf A}$、对应源强参数为 $\vec d$（以区分参考点口径的 $\vec q$），联合拟合问题写为：

$$\begin{aligned}
\mathbf M_d
&=\tilde{\mathbf A}\operatorname{diag}(\vec d)\tilde{\mathbf A}^H
+\sigma^2\mathbf I,\\
\min_{\vec d,\sigma^2}\;&\|\hat{\mathbf R}-\mathbf M_d\|_F^2,\\
\text{s.t.}\;&d_j\ge 0,\;\sigma^2\ge 0,\;\sum_{j=1}^J d_j\le\Lambda.
\end{aligned}\tag{12-24}$$

预算上限 $\Lambda \ge 0$ 控制分配给全体格点的总能量（等价于非负 $\ell_1$ 正则化），其尺度与单位范数列 $\tilde{\vec a}_j = \vec a_j / \|\vec a_j\|_2$ 配套；换回参考点均方声压时须逐格除以 $\|\vec a_j\|_2^2$（自适应预算策略见 [Yardibi 等 2008](https://doi.org/10.1121/1.2896754)）。请将基础无预算的式(12-17)与带噪声/预算约束的式(12-24)区分开。

[E12-14](#e12-14) 专门剥离出“单源模板 + 未知白噪声 $\sigma^2\mathbf I$”的最小组合，演示白噪声列如何进入实字典，并用单麦退化说明可辨识性边界。

#### 两种残差需要分别解释

至此我们拥有两把残差尺子：$J$ 维的**扫描域残差** $\mathbf P\vec q - \vec b$，以及 $M \times M$ 维的**互谱矩阵残差** $\sum_{j=1}^J q_j\vec a_j\vec a_j^H - \hat{\mathbf R}$。两者维数、加权方式与保留的相位信息均不同，不宜把它们的原始数值直接比大小。

如 §12.9 即将展示的，相干双源可以让非相干扫描残差精确归零，而完整 CSM 残差会立刻暴露失配；反之，即便 CSM 残差很小，字典列相关、扫描深度错误或快拍不足仍会导致多解或偏移，需要结合几何物理条件综合核查。

<a name="sec-12-8"></a>

### 12.8 CLEAN-SC如何逐次扣除相干成分

#### 峰值与其相干通道结构

DAMAS 与扫描域 NNLS 都把理论自由场 PSF 矩阵 $\mathbf P$ 当作已知真值。经典的**PSF-CLEAN**算法（源于射电天文 Högbom CLEAN）同样在标量脏图 $\vec b$ 上操作：每轮找出最大峰值 $B$ 后，从 $\vec b$ 中减去按比例缩放的理论 PSF 列 $\phi B \mathbf P_{:,p}$。

弱反射、传感器增益或相位误差以及流场折射，都可能使实测旁瓣偏离自由场预测 $\mathbf P_{:,p}$。PSF-CLEAN 扣除预测的旁瓣后，残留的旁瓣可能在下一轮被识别为另一个声源。

**CLEAN-SC** 从实测互谱矩阵 $\mathbf D$ 中估计与峰值 $p$ 空间相干的通道向量 $\vec h$，并减去相应的秩一矩阵。传播模型轻度失配时，这样仍有可能压低实测旁瓣。相干反射或响应与该峰重叠的邻近声源也可能被一并扣除。若几何误差较大，扫描权重 $\vec w_i$ 本身就会影响峰位选择。[Sijtsma 2007，§2.4、§4.6](https://reports.nlr.nl/server/api/core/bitstreams/813b0521-b37c-4aff-be61-7a8bceaa06d4/content)。

先在**完整 CSM**（保留主对角）下写出单轮更新。记当前残差互谱矩阵为 $\mathbf D$（初值 $\mathbf D^{(0)} = \hat{\mathbf R}$），扫全场找到最大峰下标 $p$ 与峰值 $B = \vec w_p^H\mathbf D\vec w_p > 0$，给定无量纲循环增益（loop gain）$0 < \phi \le 1$，并记待剥离的秩一相干矩阵为 $\mathbf G_{\mathrm{sc}}$（与 §12.7 的 $J \times J$ 模板 Gram 矩阵 $\mathbf G$ 区分），单轮剥离仅四步：

$$\begin{aligned}
B&=\vec w_p^H\mathbf D\vec w_p,\\
\vec h&=\frac{\mathbf D\vec w_p}{B},\\
\mathbf G_{\mathrm{sc}}&=B\vec h\vec h^H,\\
\mathbf D_{\mathrm{next}}&=\mathbf D-\phi\mathbf G_{\mathrm{sc}}.
\end{aligned}\tag{12-25}$$

为什么 $\vec h = \mathbf D\vec w_p / B$ 能把主导声源的实际通道向量提取出来？假设 $\mathbf D = q_p\vec g_p\vec g_p^H + \mathbf D_{\mathrm{other}}$，其中 $\vec g_p$ 是包含真实传播微扰的实际导向向量（匹配归一化为 $\vec w_p^H\vec g_p = 1$），$\mathbf D_{\mathrm{other}}$ 来自其余不相干弱源。

用峰值权重 $\vec w_p$ 右乘 $\mathbf D$，本质上是在计算各支麦克风信号 $\vec x$ 与峰值波束输出 $y_p = \vec w_p^H\vec x$ 的互相关向量 $\mathbb{E}[\vec x y_p^*] = \mathbf D\vec w_p$。当波束较好压制其他方向（$\mathbf D_{\mathrm{other}}\vec w_p \approx \vec 0$）时：

$$\begin{aligned}
\mathbf D\vec w_p&\approx q_p\vec g_p(\vec g_p^H\vec w_p)=q_p\vec g_p,\\
B&=\vec w_p^H\mathbf D\vec w_p\approx q_p|\vec w_p^H\vec g_p|^2=q_p.
\end{aligned}$$

两者相除得到 $\vec h = \mathbf D\vec w_p / B \approx \vec g_p$，完整捕获主导源在各通道上的实际幅相结构。随后构造 $\mathbf G_{\mathrm{sc}} = B\vec h\vec h^H$ 并扣除 $\phi\mathbf G_{\mathrm{sc}}$，强源主峰连同它在实测通道中生成的全部相干旁瓣同步消退。工程上常取保守循环增益（如 $\phi = 0.5$ 或 $0.6$）分轮剥离，同时在干净图（clean map）的峰位 $p$ 仅累加实际扣除的份额 $\phi B$。

编写终止条件时，若剩余最大扫描值降至零（或到达相对阈值、最大轮数），应立刻停止，避免除以零峰值 $B$。

#### 为什么完整CSM扣除后仍可半正定 [★★ 进阶选读]

完整 CSM 下的 CLEAN-SC 拥有一条优雅的代数保证：只要当前残差矩阵 $\mathbf D \succeq 0$ 半正定，按式(12-25)剥离秩一相干成分后，即使源间存在串扰，下一轮残差矩阵依然保持半正定，不会扣出负特征值。

证明分三步。首先，由 $\vec w_p^H\vec h = (\vec w_p^H\mathbf D\vec w_p)/B = 1$ 知匹配响应归一。因 $\mathbf D \succeq 0$，它存在唯一厄米半正定平方根 $\mathbf D^{1/2}$；定义辅助向量 $\vec u = \mathbf D^{1/2}\vec w_p / \sqrt{B}$，直接核验其单位范数 $\vec u^H\vec u = (\vec w_p^H\mathbf D\vec w_p)/B = 1$。用 $\mathbf D^{1/2}$ 与 $\vec u$ 重写 $\mathbf G_{\mathrm{sc}}$：

$$\begin{aligned}
\mathbf G_{\mathrm{sc}}&=\frac{(\mathbf D\vec w_p)(\vec w_p^H\mathbf D)}{B}
=\mathbf D^{1/2}\vec u\vec u^H\mathbf D^{1/2},\\
\mathbf D-\mathbf G_{\mathrm{sc}}
&=\mathbf D^{1/2}(\mathbf I-\vec u\vec u^H)\mathbf D^{1/2}\succeq 0.
\end{aligned}\tag{12-26}$$

中间的 $\mathbf I - \vec u\vec u^H$ 是正交投影阵：在 $\vec u$ 方向特征值为 $0$，在其余 $M - 1$ 个正交方向特征值全为 $1$，因此本身半正定，前后夹乘 $\mathbf D^{1/2}$ 后仍半正定。当 $0 < \phi < 1$ 时，$\mathbf I - \phi\vec u\vec u^H$ 在 $\vec u$ 方向保留特征值 $1 - \phi > 0$，同样半正定。不过，该性质只保证统计矩阵合法，并不说明相近双源串扰下的单轮 $\vec h$ 等于孤立真源导向向量。

#### 双源首轮完整计算与干净图

下面用式(12-10)的非相干双源锚点例，手算一轮 $\phi = 1$ 的完整 CSM CLEAN-SC。**输入与口径**：由 $\mathbf R = \vec a_1\vec a_1^H + 0.25\vec a_2\vec a_2^H$ 及 $e^{+\mathrm{j}2\pi/3} = -1/2 + \mathrm{j}\sqrt{3}/2$ 构造双通道 CSM。注意第 $2$ 源在麦 $2$ 延迟到达（相位为负），而 $R_{12} = x_1 x_2^*$ 对第 $2$ 通道取共轭，负负得正，故 $R_{12} = 1 + \frac{1}{4}e^{+\mathrm{j}2\pi/3} = 7/8 + \mathrm{j}\sqrt{3}/8$：

$$\mathbf R=
\begin{pmatrix}
5/4 & 7/8+\mathrm{j}\sqrt{3}/8\\
7/8-\mathrm{j}\sqrt{3}/8 & 5/4
\end{pmatrix}.$$

**逐步代入**：由式(12-11)知 $\vec b = [17/16, 1/2]^\top$，首轮主峰在第 $1$ 格，$B = 17/16$，权重 $\vec w_1 = [1/2, 1/2]^\top$。先算互相关向量 $\mathbf R\vec w_1$：

$$\mathbf R\vec w_1=\frac{1}{2}
\begin{pmatrix}
5/4 + 7/8 + \mathrm{j}\sqrt{3}/8\\
7/8 - \mathrm{j}\sqrt{3}/8 + 5/4
\end{pmatrix}
=\frac{1}{16}
\begin{pmatrix}
17+\mathrm{j}\sqrt{3}\\
17-\mathrm{j}\sqrt{3}
\end{pmatrix}.$$

除以峰值 $B = 17/16$，提取出相干向量 $\vec h$：

$$\vec h=\frac{\mathbf R\vec w_1}{17/16}=\begin{pmatrix}
1+\mathrm{j}\sqrt{3}/17\\
1-\mathrm{j}\sqrt{3}/17
\end{pmatrix}.$$

**结果与边界**：由 $\mathbf G_{\mathrm{sc}} = \frac{17}{16}\vec h\vec h^H$ 算得主对角为 $\frac{17}{16}(1 + 3/289) = 73/68$、右上元为 $\frac{143}{136} + \mathrm{j}\frac{\sqrt{3}}{8}$。取 $\phi = 1$ 扣除后，残差矩阵为：

$$\begin{aligned}
\mathbf D_{\mathrm{next}}&=\mathbf R-\mathbf G_{\mathrm{sc}}\\
&=\frac{3}{17}\begin{pmatrix}1&-1\\-1&1\end{pmatrix},
\end{aligned}$$

特征值为 $0$ 与 $6/17 \ge 0$，印证了式(12-26)。但留意提出来的 $\vec h$：第 $1$ 源真向量为 $[1, 1]^\top$，而 $\vec h$ 带上了虚部 $\pm\mathrm{j}\sqrt{3}/17$，原因是第 $2$ 源泄漏进波束 $1$ 的 $1/16$ 功率把首轮相干向量略微拉偏（第二轮剥离详见 [E12-09](#e12-09)）。

迭代结束后，软件通常把每轮记下的 $\phi B$ 直接标在峰位，或卷积人工设定的窄高斯显示核画成“干净图”，必要时叠回最终残差图。需要注意，显示核宽窄仅是可视化平滑参数，不会提升物理分辨极限；做区域积分时也应说明是否计入未剥离残差。

#### 完整CSM与删对角版本不能换用公式 [★★★ 专题深化]

在风洞高湍流自噪声环境下，常先按 §12.6 执行对角删除（DR）再运行 CLEAN-SC。这里有一处极易出错的分界：**不能把删对角残差矩阵 $\mathbf D_{\mathrm{trim}}$ 直接套入完整 CSM 的式(12-25)**，下面把删对角分支的方程与矩阵剥离式完整推清。

承接 §12.6 式(12-15)的删对角矩阵 $\mathbf D_{\mathrm{trim}} = \mathbf D - \operatorname{diag}(\mathbf D)$ 与式(12-16)的精确补偿因子 $\gamma_p$，先看删对角为何会改变相干提取结构：主对角置零后，右乘权重算出的 $\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}$ 丢失了主导源自身的通道自功率，直接相除会拉偏提取出的相干向量 $\vec h$。

要还原真实相干通道结构，必须把缺失的自功率项 $\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}$ 自洽地补回互相关向量；剥离时也只能扣掉**主对角为零**的相干分量，才能让残差矩阵在每一轮都保持无对角形态。

据此展开推导。记已完成 §12.6 式(12-16)补偿归一化的删对角峰值权重为 $\vec w_{\mathrm{DR},p} = \sqrt{\gamma_p}\,\vec w_p = \sqrt{\gamma_p}\,\vec a_p / \|\vec a_p\|_2^2$，与完整 CSM 权重 $\vec w_p$ 区分；令删对角峰值 $B = \vec w_{\mathrm{DR},p}^H\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p} > 0$。

再记只保留 $\vec h\vec h^H$ 主对角线的对角阵为 $\mathbf D_{\vec h} = \operatorname{diag}(|h_1|^2,\ldots,|h_M|^2)$（与 §12.7 的 CMF 字典 $\mathbf H$ 区分）。

令删对角残差矩阵匹配该相干成分 $\mathbf D_{\mathrm{trim}} \approx B\bigl(\vec h\vec h^H - \mathbf D_{\vec h}\bigr)$，按三步过渡推出耦合不动点方程：

1. **内积共轭移项**：将模型两边同除以 $B$ 并右乘 $\vec w_{\mathrm{DR},p}$，右端展开为 $\vec h(\vec h^H\vec w_{\mathrm{DR},p}) - \mathbf D_{\vec h}\vec w_{\mathrm{DR},p}$；由复内积共轭关系 $\vec h^H\vec w_{\mathrm{DR},p} = (\vec w_{\mathrm{DR},p}^H\vec h)^*$ 移项，得下方第一式。
2. **左乘得模平方**：对第一式两边同左乘 $\vec w_{\mathrm{DR},p}^H$，左端首项由峰值定义化为 $\vec w_{\mathrm{DR},p}^H\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p} / B = 1$，右端化为 $(\vec w_{\mathrm{DR},p}^H\vec h)^*(\vec w_{\mathrm{DR},p}^H\vec h) = |\vec w_{\mathrm{DR},p}^H\vec h|^2$，得下方第二式。
3. **外积不变性定相位规范**：由于剥离矩阵 $B(\vec h\vec h^H - \mathbf D_{\vec h})$ 只依赖外积 $\vec h\vec h^H$，给 $\vec h$ 整体乘上任意单位相移 $e^{\mathrm{j}\theta}$ 时外积 $(e^{\mathrm{j}\theta}\vec h)(e^{\mathrm{j}\theta}\vec h)^H = \vec h\vec h^H$ 保持不变；因此可自由选定全局相位，令标量 $\vec w_{\mathrm{DR},p}^H\vec h$ 取实正平方根。

$$\begin{aligned}
\frac{\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}}{B}+\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}
&=(\vec w_{\mathrm{DR},p}^H\vec h)^*\vec h,\\
1+\vec w_{\mathrm{DR},p}^H\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}
&=|\vec w_{\mathrm{DR},p}^H\vec h|^2.
\end{aligned}$$

将实正相位规范 $\vec w_{\mathrm{DR},p}^H\vec h = \sqrt{1+\vec w_{\mathrm{DR},p}^H\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}$ 回代第一式，得出 Sijtsma 的删对角耦合不动点方程（参见 [Sijtsma 2007，式(24)～(27)](https://reports.nlr.nl/server/api/core/bitstreams/813b0521-b37c-4aff-be61-7a8bceaa06d4/content)）：

$$\vec h=
\frac{\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}/B+\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}
{\sqrt{1+\vec w_{\mathrm{DR},p}^H\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}}.
\tag{12-27}$$

内层不动点迭代收敛出 $\vec h$ 后，构造主对角为零的相干剥离矩阵 $\mathbf G_{\mathrm{sc,DR}}$ 并执行**DR CLEAN-SC 矩阵剥离更新**，同时在干净图峰位 $p$ 累加 $\phi B$：

$$\begin{aligned}
\mathbf G_{\mathrm{sc,DR}}&=B\bigl(\vec h\vec h^H-\mathbf D_{\vec h}\bigr),\\
\mathbf D_{\mathrm{trim,next}}&=\mathbf D_{\mathrm{trim}}-\phi\mathbf G_{\mathrm{sc,DR}}.
\end{aligned}$$

逐项核对物理含义：式(12-27)分子中的 $\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}$ 把对角删除清零的相干自功率补回互相关向量，分母把删对角加权峰值锁定在 $B$；剥离式中的 $\vec h\vec h^H - \mathbf D_{\vec h}$ 保证每轮更新后 $\operatorname{diag}(\mathbf D_{\mathrm{trim,next}}) = \mathbf 0$，不会像误扣完整 $B\vec h\vec h^H$ 那样把主对角扣成负数。

用单源双麦算例验证上式：设 $\vec a_1 = [1, 1]^\top$、源强 $q_1 = 2$，由式(12-16)得 $\gamma_1 = 2$，故删对角权重为 $\vec w_{\mathrm{DR},1} = [1/\sqrt{2}, 1/\sqrt{2}]^\top$。此时删对角观测为 $\mathbf D_{\mathrm{trim}} = \begin{pmatrix}0&2\\2&0\end{pmatrix}$，扫描峰值 $B = \vec w_{\mathrm{DR},1}^H\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},1} = 2$。

将候选向量 $\vec h = [1, 1]^\top$（$\mathbf D_{\vec h} = \mathbf I_2$）代入式(12-27)右侧核验：分子两项相加得 $[\sqrt{2}, \sqrt{2}]^\top$，分母为 $\sqrt{1 + 1} = \sqrt{2}$，商恰好回到 $[1, 1]^\top$。剥离后 $\mathbf G_{\mathrm{sc,DR}} = \begin{pmatrix}0&2\\2&0\end{pmatrix}$，残差 $\mathbf D_{\mathrm{trim,next}} = (1 - \phi)\mathbf D_{\mathrm{trim}}$ 严格保持零对角。

实际求解式(12-27)时并不知道真解，程序从零初值 $\vec h^{(0)} = [0, 0]^\top$ 启动内层不动点迭代，走两轮就能看清自功率如何被逐步补回：

- **第 1 轮内层迭代**：$\mathbf D_{\vec h^{(0)}} = \mathbf 0$，分子仅剩 $\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},1}/B = \frac{1}{\sqrt{2}}[1, 1]^\top$，分母为 $\sqrt{1 + 0} = 1$，得 $\vec h^{(1)} = \frac{1}{\sqrt{2}}[1, 1]^\top \approx [0.707, 0.707]^\top$（恢复了 $50\%$ 自功率）。
- **第 2 轮内层迭代**：$\mathbf D_{\vec h^{(1)}} = \frac{1}{2}\mathbf I_2$，补回项 $\mathbf D_{\vec h^{(1)}}\vec w_{\mathrm{DR},1} = \frac{1}{2\sqrt{2}}[1, 1]^\top$，分子合为 $\frac{3}{2\sqrt{2}}[1, 1]^\top$，分母为 $\sqrt{1 + 1/2} = \sqrt{3/2}$，相除得 $\vec h^{(2)} = \frac{\sqrt{3}}{2}[1, 1]^\top \approx [0.866, 0.866]^\top$（恢复至 $75\%$）；第 $k$ 轮幅值平方按 $1 - 2^{-k}$ 单调逼近 $[1, 1]^\top$。

失效边界需同步留意：删对角矩阵 $\mathbf D_{\mathrm{trim}}$ 本身不定，DR CLEAN-SC 不再享有式(12-26)的半正定保证；当剩余最大峰 $B \le 0$ 时必须立即停机，且调用外部软件前须先核对其运行的是完整 CSM 式(12-25)还是删对角分支式(12-27)（本章 [E12-09](#e12-09) 聚焦完整 CSM 分支）。

<a name="damas-联合反演与-clean-sc-相干剥离直观对比"></a>

#### 扫描域 NNLS 与 CLEAN-SC 相干剥离

图 110 用同一个合成场景比较扫描域非负最小二乘（NNLS）和 CLEAN-SC。左图采用与 §12.5 的 DAMAS 方程相同的点扩散矩阵，求解扫描域残差最小的非负解。阵列为 $12$ 麦一维线阵，频率 $4\,\mathrm{kHz}$，扫描距离 $1.2\,\mathrm{m}$。强源为 $0\,\mathrm{dB}$，弱源为 $-11\,\mathrm{dB}$。延迟求和扫描图中，靠近弱源的局部峰在 $0.275\,\mathrm{m}$，比实际位置 $0.250\,\mathrm{m}$ 向右偏一个网格。

![图110：同一双源场景中的扫描域 NNLS 与 CLEAN-SC 相干剥离](../figures/fig110_damas_vs_cleansc.png)

[查看原尺寸图](../figures/fig110_damas_vs_cleansc.png)

读图 110 可以清晰看到两条反卷积路线的核心差异：

- **子图 (a) 扫描域 NNLS**：红色竖线是对所有格点联合求解 $\min_{\vec q\ge\vec 0}\|\mathbf P\vec q-\vec b\|_2^2$ 得到的源强。对照蓝色延迟求和扫描图，可看到峰位偏移和旁瓣。这个无噪声、真源恰好落在格点上的算例，恢复了实际位置上的 $0\,\mathrm{dB}$ 与 $-11\,\mathrm{dB}$ 两个源强。
- **子图 (b) CLEAN-SC 相干剥离**：第 $1$ 轮从互谱矩阵中扣除与强峰相干的成分。橙色残差中，其他旁瓣减弱，弱源峰更容易辨认。第 $2$ 轮选中弱峰后，得到绿色竖线表示的两次估计。传播模型略有失配时，从实测数据提取相干成分有助于削弱旁瓣。两源靠得很近时，首轮估计仍可能混入另一声源。

<a name="sec-12-9"></a>

### 12.9 哪些条件改变后，漂亮的图会误导

#### 相干双源：零扫描残差仍可错解

不少读者容易以为“只要反演解非负、且代回 $\mathbf P\vec q$ 后扫描残差为零，算出的源功率就一定准确”。用一个完全相干的双源反例就能看清为何这不成立。

**输入与口径**：沿用式(12-10)的双麦两格传播向量 $\vec a_1 = [1, 1]^\top$、$\vec a_2 = [1, e^{-\mathrm{j}2\pi/3}]^\top$，但令两源发出完全相干的同频信号：$\vec s = \alpha[1, 1/2]^\top$，其中公共复随机振幅满足 $\mathbb{E}[|\alpha|^2] = 1$。此时两源各自的边际均方功率仍是 $q_1 = 1$ 和 $q_2 = 1/4$，但源间互谱 $\mathbb{E}[s_1 s_2^*] = 1/2 \ne 0$，不再满足式(12-6)的非相干假设。

**逐步代入**：取 $\alpha = 1$ 时，接收向量 $\vec x = \vec a_1 + \frac{1}{2}\vec a_2 = [3/2,\; 3/4 - \mathrm{j}\sqrt{3}/4]^\top$。求外积 $\mathbf R_{\mathrm{coh}} = \mathbb{E}[\vec x\vec x^H]$ 并代入匹配权重扫描（记辅助复数 $\zeta = 9 + \mathrm{j}3\sqrt{3}$）：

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

非对角元仍共轭对称，而两路自功率因干涉相长与相消变成不等的 $9/4$ 与 $3/4$。

**失效剖析**：若不知两源相干、照搬非相干 PSF 方程 $\mathbf P\vec q = \vec b$，会解出严格非负的 $\vec q_{\mathrm{wrong}} = [6/5, 9/20]^\top = [1.20, 0.45]^\top$，且扫描残差**精确为零**。然而两项数值都偏离真实边际功率 $[1, 0.25]^\top$；代回式(12-6)重构的非相干 CSM 两对角元同为 $33/20 = 1.65$，与观测自功率 $2.25$、$0.75$ 明显不符，完整 CSM 平方残差高达 $27/20 = 1.35$（见 [E12-04](#e12-04)）。

这说明，存在非负点源分布复现扫描图，并不等价于它是现场真实的独立源功率。同理，当刚性壁面反射声与直达声强相干时，CLEAN-SC 会把直达与反射合为一个联合向量 $\vec h$ 抽走，无法单凭一轮峰位拆出多个独立源。

#### 重复字典列与有限孔径

若两个候选格点在当前频率与阵列下有完全相同的传播列（如栅瓣混叠方向或平面阵前后镜像点），在两格间任意分配源功率都不改变 CSM——总功率 $1$ 拆为 $[1, 0]^\top$、$[1/2, 1/2]^\top$ 或 $[0, 1]^\top$ 观测完全等价，非负约束无法打破这种简并。

即便两列不完全重合，只要网格切得远细于孔径决定的瑞利分辨尺度，相邻列就会高度共线、条件数急剧增大。加密热力图像素只细化采样点，不会增加物理孔径信息；网格步长应统筹孔径、频率、列相关性与区域积分稳定性。

#### 不重复的列也可能整体不可辨识

仅仅检查“任意两列不平行”还不够。因为源功率 $q_j$ 线性作用于秩一模板 $\mathbf T_j = \vec a_j\vec a_j^H$，多个互不相同的模板合在一起仍可能**整体线性相关**。

最直观的例子是双麦“十字源”不可辨识：取单位圆上东西南北四个相位的候选列 $\vec a_j = [1, z_j]^\top$（$z_j \in \{1, \mathrm{j}, -1, -\mathrm{j}\}$）。同时点亮水平一对 $\{1, -1\}$ 时，正负互谱恰好抵消，给出完整的 $2\mathbf I_2$；改点垂直一对 $\{\mathrm{j}, -\mathrm{j}\}$ 时，正负虚互谱同样抵消，给出完全一样的 $2\mathbf I_2$——两对互不重叠的双源总功率均为 $2$，连 $\ell_1$ 稀疏约束也无法分辨谁在发声（完整矩阵秩与通解线段推导见 [E12-16](#e12-16)）。

若进一步把未知空间白噪声 $\sigma^2\mathbf I$ 引入模型，观测 $2\mathbf I_2$ 还能被“无声源（$\vec q = \vec 0$）、纯白噪声 $\sigma^2 = 2$”完全解释。扩充噪声模型虽然更贴近实际，也可能带来新的源噪辨识权衡。

维度上，$M \times M$ 厄米矩阵最多张成 $M^2$ 维实空间，$J \le M^2$ 只是模板线性无关的必要条件。对于**远场等幅均匀线阵（Uniform Linear Array，ULA）**，实维数上限更小：设相邻阵元相位差为 $\psi_j$，模板第 $(m, n)$ 项 $e^{\mathrm{j}(m-n)\psi_j}$ 仅依赖滞后 $m - n$。

主对角恒为实数 $1$，正滞后 $1,\ldots,M-1$ 各自最多贡献一个实部与一个虚部，负滞后由共轭确定，因此总实维数上限仅 $1 + 2(M - 1) = 2M - 1$（去对角后为 $2M - 2$）。例如 $8$ 麦 ULA 上限仅 $15$ 与 $14$，远小于 $8^2 = 64$（差分共阵见[第 3 章](03_array-geometry.md)）。近场球面波与二维非规则螺旋阵正是通过打破等间隔冗余来增加独立观测维度。

#### 离网格、源区外与深度错误

真实声源落在格点间隙时，反演常将能量分摊到邻近格点；视野外的强声源则会迫使反演在扫描边界堆起一排伪源（见 [Brooks 与 Humphreys 2004，第 10～13 页](https://ntrs.nasa.gov/api/citations/20040073464/downloads/20040073464.pdf)）。

二维扫描网格假定全部声源落在同一已知深度面。真实源偏离该平面时，距离、幅度比和相位差同时失配，造成偏移或散焦；即便改用三维体网格，单侧平面阵的纵向深度分辨也远弱于横向角度分辨。

**[★★★ 专题深化] 三维体成像的横向分辨与轴向景深标度律（菲涅耳积分）**：对直径为 $D = 2a$ 的连续均匀填充圆盘孔径，为什么横向分辨率随 $z/D$ 线性增长，而轴向景深却按 $(z/D)^2$ 迅速展宽？

核心原因在于相位随位移的阶次不同：声源横向移动 $\Delta x$ 会在孔径两侧引发**线性**相位倾斜（程差 $\propto D\Delta x/z$），阵元相位迅速失配，因此横向瑞利分辨按 $z/D$ 线性变宽；声源沿轴向移动 $\delta z$ 则只改变球面波前曲率，引发弱得多的**二次**相位弯曲（边缘程差 $\propto D^2\delta z/(8z^2)$），需要大得多的纵向偏移才能让孔径积分衰减到一半。

借助近轴二项展开 $\sqrt{z^2+\rho^2} \approx z + \rho^2/(2z)$（[第 0 章 §0.2.1](00_math-foundations.md#sec-0-2-1)）以及横向圆盘 Airy 函数 $2J_1(u)/u$ 与归一化 $\operatorname{sinc}(x) = \sin(\pi x)/(\pi x)$（[第 0 章 §0.5.4](00_math-foundations.md#sec-0-5-4) 与[附录 C §18.6](18_appendix-advanced-math.md#sec-18-6)），可以定量算出轴向剖面。

设真实点源在轴上 $(0, 0, z_0)$，阵列聚焦在轴上 $(0, 0, z)$。在近轴近似下，孔径半径 $\rho \in [0, a]$ 处的残留二次相位差为 $\Delta\phi(\rho) = \frac{\pi\rho^2}{\lambda}\left(\frac{1}{z} - \frac{1}{z_0}\right)$，在圆盘边缘 $\rho = D/2$ 处达到最大轴向二次相位：

$$\Delta\phi_{\max}=\frac{\pi D^2}{4\lambda}\left|\frac{1}{z}-\frac{1}{z_0}\right|.$$

对连续填充圆盘按面积微元 $2\pi\rho\,\mathrm{d}\rho$ 求平均，作换元 $u = (\rho/a)^2 \in [0, 1]$（$\mathrm{d}u = 2\rho\,\mathrm{d}\rho / a^2$）就把二次相位化为关于 $u$ 的线性相位积分：

$$\begin{aligned}
p_{\mathrm{norm}}(z)&=\frac{1}{\pi a^2}\int_0^a
e^{\mathrm{j}\Delta\phi_{\max}(\rho/a)^2}\,2\pi\rho\,\mathrm{d}\rho\\
&=\int_0^1 e^{\mathrm{j}\Delta\phi_{\max}u}\,\mathrm{d}u
=e^{\mathrm{j}\Delta\phi_{\max}/2}\frac{\sin(\Delta\phi_{\max}/2)}{\Delta\phi_{\max}/2}.
\end{aligned}$$

取模平方即给出**轴向菲涅耳（Fresnel）$\operatorname{sinc}^2$ 强度剖面**：

$$I_{\mathrm{axial}}(z)=\left(\frac{\sin(\Delta\phi_{\max}/2)}{\Delta\phi_{\max}/2}\right)^2
=\operatorname{sinc}^2\!\left(\frac{\Delta\phi_{\max}}{2\pi}\right).$$

求半功率点 $I_{\mathrm{axial}} = 1/2$，解方程 $\sin\xi/\xi = 1/\sqrt{2}$ 得 $\xi = \Delta\phi_{\max}/2 \approx 1.3916\,\mathrm{rad}$，即 $\Delta\phi_{\max} \approx 2.7831\,\mathrm{rad}$（第一轴向零点位于 $\Delta\phi_{\max} = 2\pi$）。

在小相对失焦近似 $\left|\frac{1}{z} - \frac{1}{z_0}\right| \approx \frac{|\delta z|}{z^2}$ 下，双侧轴向 $-3\,\mathrm{dB}$ 景深为 $\Delta z = 2|\delta z| \approx \frac{16\times 1.3916}{\pi}\lambda(z/D)^2 \approx 7.09\lambda(z/D)^2$。将其与横向圆盘 Airy 响应 $2J_1(u)/u$ 第一零点（$u \approx 3.8317$）决定的瑞利分辨并列：

$$\Delta x \approx 1.22\,\frac{\lambda z}{D},\qquad \Delta z \approx 7.1\,\lambda\left(\frac{z}{D}\right)^2.$$

两者的物理来源截然不同：系数 $1.22$ 来自**横向圆盘 Airy 衍射图样** $2J_1(u)/u$（连续圆环的横向响应由零阶柱贝塞尔函数 $J_0$ 主导），而系数 $7.1$ 来自填充圆盘的**轴向菲涅耳 $\operatorname{sinc}^2$ 强度剖面**，并非横向 Airy 斑。有限稀疏阵还会带来额外旁瓣，因此两式仅作填充圆盘的尺度参考。

由此可见，轴向与横向尺度之比 $\Delta z / \Delta x \approx 5.8\,(z/D)$ 随工作距离线性增大。代入图 62 的尺度 $D = 0.4\,\mathrm{m}$、$f = 4\,\mathrm{kHz}$（$\lambda \approx 8.58\,\mathrm{cm}$）：在 $z = 0.6\,\mathrm{m}$ 处得横向尺度 $\Delta x \approx 15.7\,\mathrm{cm}$、局部轴向景深 $\Delta z \approx 1.37\,\mathrm{m}$；在 $z = 1.2\,\mathrm{m}$ 处按两倍与四倍增至 $31.4\,\mathrm{cm}$ 与 $5.48\,\mathrm{m}$。

可以看到，$\Delta z$ 已大于工作距离 $z$，说明小相对失焦近似 $|\delta z| \ll z$ 在此工况已超界——实际深度分辨应沿轴向直接计算阵列 PSF 并查看半功率交点（远侧交点有时甚至不存在）。物理结论很清晰：单侧平面阵对轴向深度天生不敏感，需要高精度三维定位时可引入大张角多视角阵列或三维包络阵。

再看**圆环阵轴向深度反例**，它直接呼应了上述径向相位机制：因为单圈圆环全部阵元处于同一半径 $\rho = D/2$，轴上所有阵元经历完全相同的二次相位，缺失内外圈相位差。沿用半径 $0.2\,\mathrm{m}$ 的 $8$ 麦圆环阵（$z = 0$），以圆心为参考点，比较轴上两点 $z = 0.6\,\mathrm{m}$ 与 $z = 0.2\,\mathrm{m}$：单通道模平方分别为 $0.6^2 / (0.6^2 + 0.2^2) = 0.9$ 与 $0.2^2 / (0.2^2 + 0.2^2) = 0.5$。

于是两深度生成的完整 CSM 同为全 $1$ 矩阵的标量倍：深处功率 $q$（生成 $0.9q\,\vec 1\vec 1^\top$）与浅处功率 $1.8q$（生成 $0.5 \times 1.8q\,\vec 1\vec 1^\top$）观测完全一致，在圆周上增设再多麦克风都无法区分。在圆心增设一支麦克风后，中心通道增益恒为 $1$ 而外环增益随深度变化，内外圈幅度比即可打破这两点的轴向简并。

#### 有限快拍、坏道和过度解释

增加独立快拍可降低统计涨落，但工况变动或声源移动会让长时平均混叠不同状态；固定同一份静态 CSM 仅反复调参，也不能替代独立重新采样。

现场出现坏道时，应从原始波形、传播字典、扫描权重与 CSM 中同步剔除故障通道，并按剩余有效阵元重新归一化；不要只把坏道清零而保留原阵元总数分母。

![图63 声学成像模型检查：遍历方向、源互相干、残差与完整CSM剥离](../figures/fig63_imaging_model_checks.png)

图 63 用四个子图检验迭代遍历方向、源间相干失配与 CLEAN-SC 剥离（对应 [E12-02](#e12-02)、[E12-04](#e12-04) 与 [E12-09](#e12-09)）：

- **子图 (a) DAMAS 遍历方向与收敛**：横轴为外层轮数，对数纵轴为最大源强误差。在 $J = 2$ 特例下，前向遍历结束于 $q_2$，反向首步重算边界 $q_2$ 幂等不变后再更新 $q_1$，下一轮前向首步重算 $q_1$ 同样不变；因此双向橙线与单向蓝线**严格平行下降**（每轮均收缩 $1/16$），橙线仅因首轮多更新一次 $q_1$ 保持恒定 $4\times$ 领先。当 $J \ge 3$ 时，每轮双向执行 $2J - 2$ 次有效更新，工作量接近单向两倍，评估收敛速度需对齐实际更新次数。
- **子图 (b) 源间相干系数对反演的拉偏**：固定边际真值 $1.0$（蓝点线）与 $0.25$（红点线），扫实相干系数 $\gamma \in [-1, 1]$；非相干解仅在 $\gamma = 0$ 穿过真值，正相干高估、负相干低估。
- **子图 (c) 零扫描残差下的相干错解**：$\gamma = 1$ 时非相干解 $[1.20, 0.45]$（红柱）偏离真值 $[1.00, 0.25]$（绿柱）；扫描残差虽为零，完整 CSM 相对残差达 $0.3873$，直接暴露相干失配。
- **子图 (d) 完整 CSM 单源 CLEAN-SC 剥离**：真值 $2$（绿点线），$\phi = 0.6$；剩余峰值 $2 \times 0.4^\ell$（橙虚线）指数衰减，干净图累计功率 $2(1 - 0.4^\ell)$（蓝实线）在 $20$ 轮逼近 $2$。四子图各自检验独立机理，纵轴量纲不同。

<a name="sec-12-10"></a>

### 12.10 地图求和、频带积分和物理单位

#### 点源量与面积密度

在本章式(12-1)与式(12-6)口径下，$q_j$ 表示第 $j$ 个离散格点的点源均方声压贡献（单位 $\mathrm{Pa}^2$ 或数字幅度平方），目标区域 $\mathcal G$ 的总贡献直接线性求和：

$$Q_{\mathcal G}=\sum_{j\in\mathcal G}q_j.
\tag{12-29}$$

这里不要再乘网格面积 $\Delta A_j$，否则加密网格会让同一离散点源的区域总和人为缩水。只有当图像定义为连续面源功率密度 $\rho_q(\vec p)$（单位 $\mathrm{Pa}^2/\mathrm{m}^2$）时，才采用面积加权和 $\sum_{j\in\mathcal G}\rho_{q,j}\Delta A_j$，且网格细化时须同步转换（见 [E12-13](#e12-13)）。区域线性相加亦以源间不相干与共享参考点 $\vec r_0$ 为前提。

用一个两源算例区分**“共同参考点声压”与“距各源 $1\,\mathrm{m}$ 处声压”**：两不相干全向源距阵心分别为 $1\,\mathrm{m}$ 和 $2\,\mathrm{m}$，各自在阵心贡献 $0.25\,\mathrm{Pa}^2$，则阵心处的总均方声压为 $0.50\,\mathrm{Pa}^2$。

若逐源折算到“距该源自身 $1\,\mathrm{m}$ 处”，按平方反比律第 $1$ 源仍为 $0.25\,\mathrm{Pa}^2$，第 $2$ 源变为 $0.25 \times (2/1)^2 = 1.00\,\mathrm{Pa}^2$。两者之和 $1.25\,\mathrm{Pa}^2$ 是标准距下的源强排序指标，并非空间某一点的实际声压，量纲仍为 $\mathrm{Pa}^2$ 而非瓦特（$\mathrm{W}$）。

#### 线性总量转成声压级

数据校准到物理声压 $\mathrm{Pa}$、且求得线性总均方声压 $Q > 0$ 后，声压级（Sound Pressure Level，SPL）定义为：

$$\begin{aligned}
L_p&=10\log_{10}\frac{Q}{p_{\mathrm{ref}}^2},\\
p_{\mathrm{ref}}&=20\,\mu\mathrm{Pa}.
\end{aligned}\tag{12-30}$$

合成声压级应先在线性功率域求和、最后再取对数：例如 $1.00\,\mathrm{Pa}^2$（约 $93.98\,\mathrm{dB\ SPL}$）加上不相干的 $0.25\,\mathrm{Pa}^2$（约 $87.96\,\mathrm{dB\ SPL}$）得 $1.25\,\mathrm{Pa}^2$，对应约 $94.95\,\mathrm{dB\ SPL}$，不宜把两个分贝数直接相加或平均。未标定数字音频应注明数字基准相对 $\mathrm{dB}$，且不要把色标显示下限当作实测底噪。

#### 频带积分和频率权重

合并频带 $\mathcal B$ 内多个频点时，若保存的是**单频格均方功率** $q_j[k]$，直接求和；若保存的是功率谱密度 $S_{q,j}[k]$，则先乘频格宽度 $\Delta f_k$：

$$\begin{aligned}
Q_{\mathcal G,\mathcal B}
&=\sum_{k\in\mathcal B}\sum_{j\in\mathcal G}q_j[k]\\
&=\sum_{k\in\mathcal B}\sum_{j\in\mathcal G}S_{q,j}[k]\Delta f_k.
\end{aligned}\tag{12-31}$$

改变 FFT 点数 $N$ 时，两者随 $\Delta f_k = f_s / N$ 的缩放规则不同，严格区分才能保证频带积分不随 $N$ 漂移。若引入幅度计权 $W(f)$（如 A 计权），在线性求和前逐频点乘以 $|W(f_k)|^2$，并与未计权声级分开标注。

#### 从Pa²到W需要额外模型

声功率（单位：$\mathrm{W}$）是法向有功声强在包络面上的面积分，单靠参考点均方声压 $\mathrm{Pa}^2$ 并未直接测得法向声强。仅在**理想自由场、全向向外球面波**假设下，已知参考距 $r$、介质密度 $\rho$ 与声速 $c$ 时，才可由球面声强 $q / (\rho c)$ 乘球面积 $4\pi r^2$ 作近似换算：

$$W=4\pi r^2\frac{q}{\rho c}.
\tag{12-32}$$

壁面反射、遮挡、声源指向性、近场无功分量与气流都会破坏式(12-32)，且各格点到参考点的距离 $r$ 各异，因此本章默认保留清晰的参考声压平方量纲。

<a name="sec-12-11"></a>

### 12.11 工业测量与先进方法的选择

把前文的反演模型搬到真实工业现场时，需要分上下两部分把关：**Part A** 处理通道校准、风洞气流与旋转运动、螺旋声学相机配准及超声检漏等现场物理问题；**Part B** 转向免迭代的函数波束形成、面向特定失配的进阶反演方法以及开源库接口验收。

#### Part A：现场测量物理、通道标定与声学相机硬件

先把声压量值、气流对流、旋转多普勒、光学配准与超声衰减这几道物理关卡理顺，再谈后端算法优化。

#### 通道校准怎样进入CSM

真实阵列的传声器、前放和采集卡在灵敏度与相位频响上均存在个体差异。记原始未标定数字向量为 $\vec d$（数字域互谱矩阵 $\mathbf R_{dd}=\mathbb{E}[\vec d\vec d^H]$），已知复数通道校准矩阵为 $\mathbf K(f)$（含数字到 $\mathrm{Pa}$ 的灵敏度与复频响补偿），校准后的观测与 CSM 变换为：

$$\begin{aligned}
\vec x&=\mathbf K\vec d,\\
\mathbf R_{xx}&=\mathbf K\mathbf R_{dd}\mathbf K^H.
\end{aligned}\tag{12-33}$$

若全部通道幅度误乘 $2$，所有平方量放大 $4$ 倍（声压级虚高约 $6.02\,\mathrm{dB}$），峰位不变但绝对源强全错；若某路接线反相（多出 $180^\circ$ 相移），双麦同相叠加会变成相消抵消，无法靠事后统一加减分贝修复。幅相标定、坐标测绘、采样同步与传感器自检分属不同检查项（见[第 3 章](03_array-geometry.md)）。

式(12-33)中“先平均外积得 $\mathbf R_{dd}$、再统一左右夹乘 $\mathbf K(\cdot)\mathbf K^H$”成立的前提，是统计窗内所有快拍共用同一个恒定 $\mathbf K$。若中途发生量程切换或极性翻转，需在求平均前逐快拍恢复相位，或按切换点分段统计。

双麦两快拍算例可以直观看清顺序影响：设第 $1$ 快拍为 $[1, 1]^\top$，第 $2$ 快拍右路发生已知极性翻转变为 $[1, -1]^\top$。若先平均两快拍外积，两个非对角互谱 $+1$ 与 $-1$ 相消为零，得到 $\mathbf I_2$，事后再乘任何固定校准矩阵都无法找回互谱，等权同相波束扫描只剩一半功率 $1/2$。

反过来，若先按记录把第 $2$ 快拍右路乘 $-1$ 恢复为 $[1, 1]^\top$ 再平均外积，矩阵四元全为 $1$，同相波束扫描准确还原为 $1$。因此现场采集应保留原始快拍流或按校准版本分段累积。

![图64 声学成像的通道增益、对角补偿、CSM目标与区域汇总口径](../figures/fig64_imaging_calibration.png)

图 64 用四个解析子图串联起通道增益校准、近场对角删除补偿、CSM 拟合目标与区域分贝汇总四项准则（对应 [E12-07](#e12-07)、[E12-06](#e12-06)、[E12-10](#e12-10) 与 [E12-08](#e12-08)）：

- **子图 (a) 通道增益对绝对源强的影响**：固定第 $1$ 路增益为 $1$，改变第 $2$ 路增益 $g \in [0.4, 2.2]$。未校准扫描（红实线）按 $((1+g)/2)^2$ 在 $0.49$～$2.56$ 间漂移，按式(12-33)校准后（绿虚线）恒定恢复为 $1.0$。
- **子图 (b) 近场不等幅单源的去对角补偿**：对 $\vec a = [1, 2]^\top$，完整 CSM 响应为 $1$（绿柱），删对角后降至 $0.32$（蓝柱）；远场两麦因子 $2$ 仅达 $0.64$（红柱），乘式(12-16)的精确因子 $25/8$ 才恢复为 $1$（橙柱）。
- **子图 (c) 不同 CSM 拟合代价的最优解差异**：对 $\mathbf R = \operatorname{diag}(1, 10)$ 与 $\vec a = [1, 2]^\top$，完整 Frobenius 拟合得 $1.64$（绿柱），上三角漏乘 $\sqrt{2}$ 偏至 $41/21 \approx 1.952$（蓝柱），混入常数截距项则跳至 $87/35 \approx 2.486$ 并伴随 $-1.6$ 非物理截距（红柱）。
- **子图 (d) 区域汇总的求和与取对数顺序**：在真值 $[1, 0.25]$ 算例中，先线性相加后取对数为 $+0.9691\,\mathrm{dB\ re}\ 1$（绿柱）；直接累加含旁瓣扫描值虚高至 $+1.9382\,\mathrm{dB\ re}\ 1$（蓝柱）；直接平均两源分贝则错成 $-3.0103\,\mathrm{dB\ re}\ 1$（红柱）。

#### 现场校准与运行记录

NASA 外场阵列规程明确区分“部署前后的台架绝对标定”与“现场参考声源漂移监测”：外场扬声器受指向性、大气衰减、温湿度风速及自身漂移影响，原位相对核对仅作辅助，不能替代全通道绝对幅相标定（见 [Humphreys 等 2017，§II～III](https://ntrs.nasa.gov/api/citations/20170006081/downloads/20170006081.pdf)）。

完整的工程成像档案建议留存：通道顺序、阵元三维坐标、参考系与扫描面位姿、采样率、FFT 窗与帧移、声速、积分频带、CSM 物理单位、校准版本、DR 与补偿策略、网格步长、停止条件及积分区域多边形。面对风洞或高速旋转机械时，应先核查传播物理，再讨论反演轮数。

#### 风洞对流传播、剪切层折射与旋转声源去多普勒

航空翼型、起落架与汽车风噪测试是声学成像的核心工业场景，此时静止自由场式(12-2)需要按流场与运动条件修正：

1. **均匀亚声速流的对流格林函数**：设背景气流沿 $+x$ 方向以马赫向量 $\vec M_a = (M_a, 0, 0)^\top$ 运动，其中 $0 \le M_a < 1$，普朗特–格劳厄特因子 $\beta = \sqrt{1 - M_a^2}$ 刻画气流压缩效应（风速越快越小于 $1$）；源点到第 $m$ 麦的位移为 $\Delta\vec r_{mj} = \vec r_m - \vec p_j = (\Delta x, \Delta y, \Delta z)^\top$。球面波一边以声速 $c$ 膨胀、一边随气流以速度 $c\vec M_a$ 平流，传播时间 $\tau_{mj}$ 满足 $\|\Delta\vec r_{mj} - c\tau_{mj}\vec M_a\|_2^2 = c^2\tau_{mj}^2$。记 $r_c = c\tau_{mj}$ 展开整理：

    $$\begin{aligned}
    (\Delta x - M_a r_c)^2 + \Delta y^2 + \Delta z^2 &= r_c^2, \\
    \beta^2 r_c^2 + 2 M_a \Delta x\,r_c - \|\Delta\vec r_{mj}\|_2^2 &= 0.
    \end{aligned}$$

    在亚声速流（$\beta^2 > 0$）下判别式为 $4[\Delta x^2 + \beta^2(\Delta y^2 + \Delta z^2)] > 0$，取唯一正根 $r_{c,mj} > 0$ 得到对流有效传播距离与传播时间：

    $$\begin{aligned}
    r_{c,mj} &= \frac{1}{\beta^2}\!\left(
      -M_a\Delta x + \sqrt{\Delta x^2 + \beta^2(\Delta y^2 + \Delta z^2)}
    \right), \\
    \tau_{mj} &= \frac{r_{c,mj}}{c}.
    \end{aligned}\tag{12-34}$$

    先检验三个极限：正下游（$\Delta x = L > 0$）得 $r_{c,mj} = L/(1+M_a)$（顺风加速）；正上游（$\Delta x = -L < 0$）得 $L/(1-M_a)$（逆风减速）；$M_a = 0$ 时退化为几何距离 $\|\Delta\vec r_{mj}\|_2$。

    口算一组汽车风洞后视镜工况就能记住这个差异：在 $M_a = 0.2$、水平间距 $L = 1.0\,\mathrm{m}$ 下，顺风方向声波以 $1.2c$ 随流前冲，有效距离缩为 $1 / 1.2 \approx 0.833\,\mathrm{m}$；逆风方向以 $0.8c$ 顶风前行，有效距离拉长到 $1 / 0.8 = 1.250\,\mathrm{m}$，传播时间整整比顺风多出 $50\%$。

    以 $M_a = 0.2$、$\Delta z = 1.0\,\mathrm{m}$ 为例，几何等距（$1.1180\,\mathrm{m}$）的上游（$-0.5\,\mathrm{m}$）与下游（$+0.5\,\mathrm{m}$）阵元，有效距离变为 $1.2500\,\mathrm{m}$ 与 $1.0417\,\mathrm{m}$；若误用静止模型，后视镜处正法向发声点会被向下游拉偏约 $+0.21\,\mathrm{m}$。

    此外，自由场对流格林函数的**幅度衰减**与修正距离 $R^*_{mj} = \sqrt{\Delta x^2 + \beta^2(\Delta y^2 + \Delta z^2)}$ 成反比（$\propto 1/R^*_{mj}$），而非 $1/r_{c,mj}$。

2. **开口喷流风洞的 Amiet 剪切层折射修正**：当阵列位于喷流外的静止消声室时，声波先在喷流内对流，再穿透剪切层折射。**Amiet（1978）**将薄剪切层建模为平面涡片，按费马最短时间原理（就像光从空气斜射进水里会拐弯，声波跨过气流边界也走总耗时最短的折线）搜索折射点 $\vec p_{\mathrm{sl}}$ 极小化总传播时间 $\tau_{mj} = \min_{\vec p_{\mathrm{sl}}}[\tau_{\mathrm{in}}(\vec p_j \to \vec p_{\mathrm{sl}}) + \|\vec r_m - \vec p_{\mathrm{sl}}\|_2 / c]$，并同步修正幅度透射系数，消除表观下游偏移。

3. **旋转与运动声源的 ROSI 去多普勒化**：把静态声学相机对准高速旋转的风力机或工业风机时，每片叶片叶尖尾缘的局部气动声源会随叶轮扫过一整圈，静态平均 CSM 会把尖锐的叶尖热点抹成一圈模糊光环，分不清哪一片叶片存在异常。**ROSI（Rotating Source Identifier，Sijtsma 等 2001）**在随叶片固联的旋转系中布点，按滞后方程计算到达第 $m$ 麦的接收时刻 $t_r$：

    $$t_r = t_e + \frac{\|\vec r_m - \vec p_s(t_e)\|_2}{c}.
    \tag{12-35}$$

    随后在原始时域波形上按 $t_r(t_e)$ 做非均匀重采样并补偿瞬时传播距离与多普勒因子，将信号拉平回叶片静止坐标系再成像（强流中可将式(12-35)欧氏距离换为式(12-34)对流距离）。

#### 螺旋声学相机阵列设计与光学叠加配准

商用声学相机与风洞阵列很少采用单圈圆阵或等距矩形网格，而普遍使用 **Underbrink 多臂对数螺旋阵**（Underbrink 2002）或 Vogel 葵花螺旋阵。规则网格含有大量重复阵元矢量差，波长小于两倍最小间距时会激发与主瓣等高的周期**栅瓣**；多臂对数螺旋从中心稀疏过渡到外圈并交错臂角，使二维空间滞后近似非冗余均匀覆盖，从而将栅瓣打散为低背景波纹，在宽频带内压低**最大旁瓣级（Maximum Sidelobe Level，MSL）**。

对直径为 $D$ 的连续均匀填充圆盘，在法向距离 $z$ 与近轴条件下，常规匹配扫描的横向瑞利标度为：

$$\Delta x \approx 1.22\,\frac{\lambda z}{D} = 1.22\,\frac{c\,z}{f D}.
\tag{12-36}$$

以图 62 的 $D = 0.4\,\mathrm{m}$、$z = 0.6\,\mathrm{m}$、$f = 4\,\mathrm{kHz}$ 代入圆盘公式，得横向参考尺度 $\Delta x \approx 15.7\,\mathrm{cm}$。实际稀疏离散阵的分辨与旁瓣仍须按真实 PSF 评估；加密网格只细化采样点，不改变阵列本身的孔径与主瓣宽度。

将声学热力图叠到光学照片上时，通过针孔相机模型把三维扫描点 $\tilde{\vec p}_j = [x_j, y_j, z_j, 1]^\top$ 映射到图像齐次像素坐标 $\tilde{\vec u}_{\mathrm{px}} = [u_j, v_j, 1]^\top$：

$$\tilde{\vec u}_{\mathrm{px}} \propto \mathbf K_{\mathrm{cam}}\,[\mathbf R_{\mathrm{cam}} \mid \vec t_{\mathrm{cam}}]\,\tilde{\vec p}_j,
\tag{12-37}$$

式中 $\mathbf K_{\mathrm{cam}} \in \mathbb{R}^{3\times 3}$ 为相机内参（刻画镜头焦距与图像中心像素），$[\mathbf R_{\mathrm{cam}} \mid \vec t_{\mathrm{cam}}] \in \mathbb{R}^{3\times 4}$ 为阵列到相机的外参刚体变换（刻画阵心与相机之间的旋转和平移位置，共面扫描网格时退化为二维单应性矩阵）。

工程中最隐蔽的叠加误差来自**镜头—阵心偏置与扫描深度误差引发的视差**。设阵心在 $(0, 0, 0)$、镜头偏置在 $(b_{\mathrm{cam}}, 0, 0)$、真实源在 $(0, 0, z)$ 而扫描面误设为 $\zeta = \hat z$。从镜头 $(b_{\mathrm{cam}}, 0, 0)$ 引一条视线穿过重建点 $(0, 0, \hat z)$ 交真实表面 $\zeta = z$ 于横向坐标 $x_{\mathrm{proj}}$，由两个直角三角形相似可得：

$$\frac{x_{\mathrm{proj}} - 0}{\hat z - z} = \frac{b_{\mathrm{cam}} - 0}{\hat z - 0}
\implies \Delta x_{\mathrm{par}} = |x_{\mathrm{proj}}| = b_{\mathrm{cam}}\left|1 - \frac{z}{\hat z}\right|.$$

同理在假设扫描面 $\zeta = \hat z$ 上错位为 $b_{\mathrm{cam}}\lvert\hat z/z - 1\rvert$。例如 $b_{\mathrm{cam}} = 0.15\,\mathrm{m}$、$z = 1.0\,\mathrm{m}$、$\hat z = 1.2\,\mathrm{m}$ 时，斑点会偏离真实故障部件 $2.5\,\mathrm{cm}$（扫描面上 $3.0\,\mathrm{cm}$），容易把轴承异响误判到相邻螺栓。因此现场优先采用阵心同轴镜头并配合激光测距，或直接导入 CAD / 激光雷达（Light Detection and Ranging，LiDAR）三维点云网格。

#### 超声工业检漏与局部放电声学相机

在 $85\,\mathrm{dBA}$ 轰鸣的压缩机车间里，气动管路上一处 $1\,\mathrm{mm}$ 的微孔漏气在可听频段完全被机台低中频噪声淹没，人耳和普通声级计都无从下手。换用覆盖 $20$～$100\,\mathrm{kHz}$ 的手持超声声学相机后，高压气体穿过微孔激出的高频湍流喷射声（以及高压开关柜的电晕局部放电脉冲）立刻在洁净的超声频带中凸显出来。手持超声设备采用宽带微机电系统（Micro-Electro-Mechanical Systems，MEMS）麦克风（典型采样率 $192$～$256\,\mathrm{kHz}$），在 $D \approx 15$～$20\,\mathrm{cm}$ 的紧凑孔径下依托极短波长获得高分辨力。

以 $f = 40\,\mathrm{kHz}$（$\lambda \approx 8.6\,\mathrm{mm}$）、$D = 0.18\,\mathrm{m}$ 为例，圆盘公式式(12-36)在 $z = 1.0\,\mathrm{m}$ 给出约 $5.8\,\mathrm{cm}$ 的横向尺度（同孔径在 $4\,\mathrm{kHz}$ 为 $58\,\mathrm{cm}$）。当测试距离很近（如 $z = 0.15\,\mathrm{m}$）时距径比不再满足近轴假设，应直接按真实阵元坐标和球面波模型计算 PSF。

超声成像需额外处理两项高频物理约束：

- **大气声吸收衰减 $\alpha_{\mathrm{air}}(f)$**：黏滞、热传导与 $\mathrm{O}_2/\mathrm{N}_2$ 分子弛豫（ISO 9613-1）使常温常湿下 $40$～$100\,\mathrm{kHz}$ 衰减可达约 $1$～$3\,\mathrm{dB/m}$ 以上。数米外定量估算泄漏率或源级时，应在式(12-2)球面扩散因子外补乘 $10^{-\alpha_{\mathrm{air}}(f) r_{mj}/20}$（$\alpha_{\mathrm{air}}$ 单位 $\mathrm{dB/m}$）。
- **亚厘米波长的空间混叠**：$40$～$100\,\mathrm{kHz}$ 半波长仅 $1.7$～$4.3\,\mathrm{mm}$，小于 MEMS 封装尺寸，规则网格必出栅瓣。手持超声相机普遍采用 $64$～$128$ 阵元的非规则螺旋阵列打散栅瓣，并配合宽带多频平均（真源位置不动、旁瓣随频率游移）压低伪峰。

图 166 将螺旋阵排布、风洞剪切层折射、光学视差以及下一小节的函数波束压旁瓣收进一张四联全景图，便于现场排障时逐项核对。

![图166：工业声学成像物理全景：黄金角螺旋阵、风洞剪切层折射、光学视差与函数波束形成](../figures/fig166_spiral_shear_parallax_funcbf.png)

读图 166 可以将工业现场最关键的四条物理规律串成一线：

- **子图 (a) $64$ 麦黄金角螺旋阵**：以黄金角 $137.5^\circ$ 排布打破周期对称，避免规则网格的高频等高栅瓣。
- **子图 (b) 风洞剪切层声波折射**：来流 $U_0$ 带偏声波，未经 Amiet 折射校正的直线反推会把真实源误标为下游表观偏移源。
- **子图 (c) 镜头与声学阵视差几何**：镜头基线 $b$ 固定时，近距平面 $z_1$ 的视差角远大于远距平面 $z_2$，近场叠加光学照必须按实测深度 $z$ 标定。
- **子图 (d) 函数波束形成 $\mathbf R^{1/\nu}$ 压低旁瓣**：阶数从 $\nu = 1$（常规扫描蓝虚线）增至 $\nu = 4$ 与 $\nu = 16$（绿实线）后，单源旁瓣急剧下压至 $-50\,\mathrm{dB}$ 以下。

#### Part B：免迭代锐化、进阶反演方法与开源接口验收

确认物理传播模型无误后，再按实时性、相干源、指向性与算力约束挑选进阶方法，并逐项核对开源库接口约定。

#### 函数波束形成：对互谱矩阵开方压低旁瓣 [★★ 进阶选读]

工程现场常希望无需成百上千轮迭代就能实时刷新热力图，同时大幅压低旁瓣。Dougherty 提出的**函数波束形成（Functional Beamforming，FB）**借助谱分解算子实现了这一目标（参见 [Dougherty 2014](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2014/papers/BeBeC-2014-01.pdf)）。

设完整半正定互谱矩阵 $\mathbf R \succeq 0$ 的正交特征分解为 $\mathbf R = \sum_{m=1}^M \lambda_m \vec u_m \vec u_m^H$，其中特征值 $\lambda_m \ge 0$、特征向量标准正交（$\vec u_m^H\vec u_{m'} = \delta_{mm'}$）。

选定阶数 $\nu \ge 1$（Acoular 中记为 `gamma`），先对特征值取 $1/\nu$ 次幂构造矩阵分数幂 $\mathbf R^{1/\nu}$，用单位导向向量 $\tilde{\vec a}_i = \vec a_i / \|\vec a_i\|_2$ 做压缩扫描，最后取 $\nu$ 次幂并除以 $\|\vec a_i\|_2^2$ 还原式(12-8)的参考尺度：

$$\begin{aligned}
\mathbf R^{1/\nu}
&=\sum_{m=1}^{M}\lambda_m^{1/\nu}\vec u_m\vec u_m^H,\\
\tilde{\vec a}_i&=\frac{\vec a_i}{\|\vec a_i\|_2},\qquad
b_{\mathrm{FB},i}(\nu)=\frac{1}{\|\vec a_i\|_2^2}
\bigl(\tilde{\vec a}_i^H\mathbf R^{1/\nu}\tilde{\vec a}_i\bigr)^\nu.
\end{aligned}\tag{12-38}$$

逐项代读式(12-38)的四步作用：

- **分数幂矩阵 $\mathbf R^{1/\nu}$**：注意这是矩阵的“特征值开方”——保持全部正交特征方向 $\vec u_m$ 不变，只把非负特征值 $\lambda_m$ 压缩为 $\lambda_m^{1/\nu}$，**不是**把矩阵里的每个元素逐个直接开 $\nu$ 次方，从而先缩小不同模态之间的动态跨度。
- **单位导向扫描 $\tilde{\vec a}_i^H\mathbf R^{1/\nu}\tilde{\vec a}_i$**：展开为 $\sum_{m=1}^M \lambda_m^{1/\nu}|\tilde{\vec a}_i^H\vec u_m|^2$，每个模态按方向投影权重 $|\tilde{\vec a}_i^H\vec u_m|^2 \in [0, 1]$ 加权。
- **外层 $\nu$ 次幂 $(\cdots)^\nu$**：对下文的单源算例，真源位置的投影权重为 $1$，外层幂将特征值还原为 $(\lambda_1^{1/\nu})^\nu = \lambda_1$。其他导向方向的投影权重取 $\nu$ 次幂后降低。若两个格点的导向矢量成比例，单位化后投影权重都为 $1$，这一操作无法分辨这两个格点。
- **尺度因子 $1/\|\vec a_i\|_2^2$**：把单位导向扫描量纲换回式(12-8)的参考点均方声压尺度（如单源真格处 $\lambda_1 / \|\vec a_1\|_2^2 = q_1$）。

先验证两个直观基准：取 $\nu = 1$ 时，$\mathbf R^{1} = \mathbf R$ 且 $\tilde{\vec a}_i / \|\vec a_i\|_2 = \vec w_i$，式(12-38)退化为式(12-7)常规扫描 $b_{\mathrm{FB},i}(1) = b_i$。

当空间仅有单个无噪点源 $\mathbf R = q_1\vec a_1\vec a_1^H$ 时，唯一非零特征值为 $\lambda_1 = q_1\|\vec a_1\|_2^2$（对应 $\vec u_1 = \tilde{\vec a}_1$）。

在真源格 $i = 1$ 处因 $|\tilde{\vec a}_1^H\tilde{\vec a}_1| = 1$ 恒有 $b_{\mathrm{FB},1}(\nu) = q_1$；在等范数旁瓣格点上，旁瓣系数 $|\tilde{\vec a}_i^H\tilde{\vec a}_1|^2 < 1$ 被压低为原来的 $\nu$ 次幂——例如 $-6\,\mathrm{dB}$ 旁瓣在 $\nu = 2$ 时压至 $-12\,\mathrm{dB}$，$\nu = 4$ 时压至 $-24\,\mathrm{dB}$（详见 [E12-17](#e12-17)）。

应用函数波束形成需留意三条物理边界：

1. **不适用对角删除**：分数幂算子依赖半正定矩阵的非负特征值（$\lambda_m \ge 0$）。按 §12.6 删去主对角线后矩阵出现负特征值，实数分数幂失效，因此 Acoular 的 `BeamformerFunctional` 将 `r_diag` 固定为 `False`。
2. **多源积分功率不守恒**：当 $\nu > 1$ 时矩阵开方不满足加法分配律，$(\mathbf R_1 + \mathbf R_2)^{1/2} \ne \mathbf R_1^{1/2} + \mathbf R_2^{1/2}$。多源 FB 输出既不等于各单源 FB 图之和，也不能靠除以单源 PSF 列和还原总功率（见 [E12-18](#e12-18) 手算）。
3. **离网格弱源会被指数级低估**：一般输出为 $b_{\mathrm{FB},i} = \bigl(\sum_m\lambda_m^{1/\nu}|\vec u_m^H\tilde{\vec a}_i|^2\bigr)^\nu / \|\vec a_i\|_2^2$。设空间存在真实功率为 $q_2$ 的弱源且恰对应某一特征模态 $\lambda_2$，而离散扫描格点的单位导向向量 $\vec v_{\mathrm{s}}$ 与真实弱源单位向量 $\vec v_{\mathrm{t}}$ 存在离网格失配，记离网格能量捕获比为 $\eta = |\vec v_{\mathrm{s}}^H\vec v_{\mathrm{t}}|^2 \in [0, 1]$。当扫描向量与其他信号模态正交且余下 $1 - \eta$ 能量落入零空间时，压缩扫描仅捕获 $\eta\lambda_2^{1/\nu}$，外层取 $\nu$ 次幂后变为 $(\eta\lambda_2^{1/\nu})^\nu = \eta^\nu\lambda_2$，在等范数条件（$\lambda_2=q_2\|\vec a_i\|_2^2$）下再除以 $\|\vec a_i\|_2^2$ 便得到衰减后的弱源读数 $\eta^\nu q_2$；在一般非正交多源场中则须按完整模态投影逐项计算。

下表汇总了 [E12-17](#e12-17)（单源基准 $P_{21} = 1/4$）与 [E12-18](#e12-18)（离网格弱源 $\eta = 0.8$）随阶数 $\nu$ 变化的“压旁瓣收益”与“伤弱源代价”，方便现场选取折中阶数：

| 阶数 $\nu$ | 单源旁瓣级（$P_{21} = 1/4$） | 离网格弱源保留比例 $\eta^\nu$（$\eta = 0.8$） | 离网格弱源低估量（$\mathrm{dB}$） |
|---|---:|---:|---:|
| $1$（常规扫描） | $-6.02\,\mathrm{dB}$ | $0.800$ | $-0.97\,\mathrm{dB}$ |
| $2$（平方根） | $-12.04\,\mathrm{dB}$ | $0.640$ | $-1.94\,\mathrm{dB}$ |
| $4$（四次方根） | $-24.08\,\mathrm{dB}$ | $0.410$ | $-3.88\,\mathrm{dB}$ |
| $8$（高阶锐化） | $-48.16\,\mathrm{dB}$ | $0.168$ | $-7.75\,\mathrm{dB}$ |

**本章六种主干声学成像算法核心数学差别总表。** 截至此处，全章六种主干算法已全部推导完毕。下表从数学目标、是否依赖理论点扩散函数（PSF）、是否支持对角删除（DR）与区域功率守恒性四个维度横向对照，方便立项时直接查表选型：

| 主干算法 | 数学目标与输入域 | 是否依赖理论 PSF | 是否支持 DR | 区域功率守恒性 | 核心优缺点与适用场景 |
|---|---|---|---|---|---|
| 常规 DAS 扫描（§12.4） | 逐格二次型 $b_i = \vec w_i^H\hat{\mathbf R}\vec w_i$（扫描域） | 否（仅用导向权重） | 支持（须配式(12-16)补偿） | 否（主瓣与旁瓣重叠重复计账） | 极快、稳健，适合初筛与实时预览；分辨受瑞利限与高旁瓣制约 |
| DAMAS（§12.5） | 非负投影 Gauss–Seidel 迭代（完整 CSM 下等价最小化 $\|\sum_j q_j\vec a_j\vec a_j^H-\hat{\mathbf R}\|_F^2$） | 是（强依赖理论 $\mathbf P$） | 支持（须同步改用 DR PSF） | 在非相干、在网格与模型匹配时近似守恒 | 旁瓣剥离干净、物理量纲清晰；密网格稠密迭代慢且对传播失配敏感 |
| 扫描域 NNLS（§12.5） | 最小化扫描图残差 $\min_{\vec q\ge 0}\|\mathbf P\vec q-\vec b\|_2^2$（扫描域） | 是（强依赖理论 $\mathbf P$） | 支持（保留有符号负扫描值） | 在模型匹配时近似守恒 | 显式给出最优扫描拟合；压缩 CSM 后丢弃部分相位结构，最优点与 DAMAS 不同 |
| CMF（§12.7） | 最小化矩阵域 $\|\sum_j q_j\vec a_j\vec a_j^H-\hat{\mathbf R}\|_F^2$（可加噪声列与 $\ell_1$ 预算） | 否（直接用导向外积模板字典） | 支持（模板与观测同步去对角） | 无预算基础版在模型匹配时守恒；加 $\ell_1$ 预算时受限 | 直接保留完整互谱信息、易扩展白噪声与稀疏先验；大网格下求解开销高 |
| CLEAN-SC（§12.8） | 从实测 CSM 逐轮提取与峰值空间相干的秩一成分并剥离 | 否（用实测相干向量替代理论 PSF） | 支持（须用式(12-27)不动点内循环） | 孤立非相干源近似守恒；近源首轮串扰会重分配份额 | 速度远快于 DAMAS、对轻度传播失配鲁棒；强相干反射会被并入同一成分剥走 |
| Functional Beamforming（§12.11） | 对完整 $\hat{\mathbf R}\succeq 0$ 取特征值 $1/\nu$ 次幂扫描后再取 $\nu$ 次幂 | 否（仅做一次特征分解与扫描） | 不支持（负特征值令实数分数幂失效） | 否（矩阵开方非线性，破坏多源可加性） | 免迭代按指数 $\nu$ 猛压单源旁瓣、适合实时监测；会按 $\eta^\nu$ 指数低估离网格弱源 |

#### 高级成像方法改变哪一步 [★★★ 专题深化]

当现场超出“静止、非相干、全向单极子、无流自由场”假设或面临大规模网格算力瓶颈时，14 类进阶方法可按四个物理与工程维度分组检索：

**维度一：提速与免迭代锐化（应对大规模网格与实时刷新）**

| 方法 | 改变的模型或计算 | 适用场景与边界 |
|---|---|---|
| DAMAS2 / FFT-NNLS / FFT-RL（快速傅里叶 Richardson–Lucy） | 近似 PSF 空间平移不变，用二维 FFT 卷积与正则迭代替代稠密矩阵乘 | 较原 DAMAS 提速 $10^2$～$10^3$ 倍（Dougherty 2005；Ehrenfried 与 Koop 2007）；大视角近场或三维深度变化下平移不变近似失真 |
| 正交波束形成（Orthogonal Beamforming，OBF） | 对完整 CSM 做特征分解，将各正交特征模态分别扫描并把特征值赋给峰位 | 无需反卷积迭代即可快速恢复绝对源强（Sarradj 2010）；要求各源非相干且强度有区分度 |
| 函数波束形成（FB） | 按式(12-38)对完整半正定 CSM 取特征值 $1/\nu$ 次幂后扫描再还原 $\nu$ 次幂 | 免迭代按指数 $\nu$ 压低单源旁瓣；破坏多源线性叠加与积分守恒，离网格弱源易被低估 |
| 神经声学成像 | 用卷积网络、U-Net 或展开反卷积学习从脏图或 CSM 到高分辨源图的映射 | 单次前向毫秒级实时出图（Ma 与 Liu 2019；Castellini 等 2021）；跨阵列几何泛化弱且不自动保证积分功率守恒 |

**维度二：打破非相干假设与近源串扰（应对反射、同轴激励与瞬态喷流）**

| 方法 | 改变的模型或计算 | 适用场景与边界 |
|---|---|---|
| DAMAS-C / CMF-C（相干源扩展，Correlated） | 将对角独立源功率扩充为包含源间互谱的源协方差矩阵 | 针对镜面反射或同轴激励等相干源（Yardibi 等 2008）；未知数激增，需半正定与稀疏约束 |
| 高分辨率 CLEAN-SC（High-Resolution CLEAN-SC，HR-CLEAN-SC） | 在主瓣内挑选受邻源泄漏更小的源标记点提取 $\vec h$，再回扫更新位置 | 改善相近源的首轮串扰与峰位偏移（Sijtsma 与 Snellen 2016）；若标记点选在响应过弱处易失稳 |
| TIDY（时域类 CLEAN-SC 反卷积） | 在时域基于通道互相关矩阵（Cross-Correlation Matrix，CCM）执行类 CLEAN-SC 相干剥离 | 面向高速喷流、冲击波与非平稳瞬态宽带源（Dougherty 与 Podboy 2009）；算力随滞后窗增长 |

**维度三：突破静态自由场单极子物理（应对流场、旋转、指向性与近场全息）**

| 方法 | 改变的模型或计算 | 适用场景与边界 |
|---|---|---|
| SODIX（互谱矩阵指向性源建模，Source Directivity Modeling in the CSM） | 在固定网格上为每对“声源—麦克风”拟合非负方向辐射幅度 | 诊断显著偏离单极子的指向性声源（Funke 等 2014）；参数达 $J \times M$，可用方向/空间平滑正则化，也存在不加平滑的零正则情形 |
| ROSI 旋转声源成像 | 按式(12-35)滞后发射时刻重采样去多普勒化，在随动坐标系成像 | 适用于风扇、螺旋桨、叶片与通过噪声（Sijtsma 等 2001）；静态平均 CSM 不适用 |
| 流场与剪切层成像 | 按式(12-34)对流距离与 Amiet（1978）折射模型重算传播向量 | 用于风洞流场外阵列测量；未修正时表观源位向下游偏移 |
| 近场声全息（Nearfield Acoustic Holography，NAH） | 在 $z \ll \lambda$ 极近距全息面捕获倏逝波（紧贴表面、随距离指数衰减的非传播近场声波），逆传播重建源面声压与振速 | 突破半波长衍射极限（Maynard 等 1985；Williams 1999）；需亚波长密集采样与波数正则化 |
| 球面谐波常规波束成像（Spherical Harmonic Conventional Beamforming，SH-CBF） | 将刚性球阵投影至球谐（Spherical Harmonic，SH）模态域，经径向散射函数均衡后做 $4\pi$ 全景扫描或反卷积 | 适用于车舱异响（Buzz, Squeak, and Rattle，BSR）与客舱全景成像；受空间混叠 $N \approx \kappa r$ 与低频径向逆噪声放大制约（见[附录 C §18.6](18_appendix-advanced-math.md#sec-18-6)、[第 5 章 §5.8](05_beamforming.md#sec-5-8)、[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)） |

**维度四：打破固定网格与手工正则预算（应对离网格分摊与调参敏感）**

| 方法 | 改变的模型或计算 | 适用场景与边界 |
|---|---|---|
| 原子范数最小化（Atomic Norm Minimization，ANM）无网格成像 | 取消固定网格，借半定规划（Semidefinite Programming，SDP）或连续位置梯度精修联合求坐标与源强 | 消除 §12.9 离网格分摊与基失配（Xenaki 与 Gerstoft 2015；Chardon 2021）；标准 SDP 受阵元数与平移结构制约 |
| 稀疏贝叶斯学习（Sparse Bayesian Learning，SBL） | 为各格点赋予独立先验方差超参数 $\gamma_j$，借边缘似然最大化自动推断稀疏源强与噪声方差 | 相对式(12-24)固定 $\ell_1$ 预算减轻调参负担（Gerstoft 等 2016）；密网格求逆较 CLEAN-SC 慢 |

工程选型可按当前最突出的物理失配对症决策（各方法在标准基准 B1–B12 上的横向评测见 [Merino-Martínez 等 2019](https://doi.org/10.1007/s13272-019-00383-4)）：

- **存在强相干反射或同轴激励**：式(12-17)的标量独立模型会错解（[E12-04](#e12-04)），应切换显式建模源间互谱的 DAMAS-C / CMF-C。
- **两源紧邻导致首轮剥离偏位**：可选 HR-CLEAN-SC，在主瓣内挑受邻源污染更少的标记点提取 $\vec h$ 再回扫定位。
- **显著指向性声源或极近距振动面**：单极子假设失效时考虑 SODIX；若测试距离满足 $z \ll \lambda$ 且阵列覆盖整个辐射面，则进入近场声全息（NAH）而非远距相控阵反卷积范畴。
- **追求毫秒级实时显示与大规模密网格**：优先考虑 CLEAN-SC、OBF、函数波束形成或平移近似下的 DAMAS2 / FFT-NNLS，同时明确是否牺牲了区域积分功率守恒。

#### 开源实现要逐项核对接口

调用开源声学成像库（如 [Acoular](https://github.com/acoular/acoular) 或作者公开的 [DAMAS / CMF 参考代码](https://github.com/gilleschardon/DAMAS)）时，同名类并不保证内部归一化完全一致。联调前建议用小规模解析算例完成三项核验（详细源码接口比对见[空间算法研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md)）：

1. **共轭方向、谱量纲、去对角与流场开关**：确认互谱定义为 $\vec x\vec x^H$ 还是转置、频谱是否已乘 $\epsilon_k$ 与 $\Delta f$、对角删除（`r_diag`）是否默认开启，以及扫描图、PSF 与 Sarradj 导向约定是否配套；涉及风洞或频带汇总时，核查对流/剪切层开关、积分带宽及校准是否含复相位。
2. **CLEAN-SC 分支缩放与 CMF $\sqrt{2}$ 权重/截距**：验证完整 CSM 下单源 CLEAN-SC 收敛至真实源强，未误套删对角缩放；调用通用回归实现 CMF 时，确认上三角实部与虚部均乘 $\sqrt{2}$ 且关闭常数截距（`fit_intercept=False`）。
3. **有效集唯一性标志的范围**：有效集 NNLS 返回的 `unique=True` 通常仅说明当前非零支撑子集的 Gram 矩阵正定，不排除全字典上存在生成同一观测 CSM 的其他非负解（见 [E12-16](#e12-16)）。

<a name="sec-12-12"></a>

### 12.12 本书代码与音频怎样使用

> **配套代码、合成音频与复现入口**：本章纯 NumPy 算法核位于[声学成像核心模块](../codes/chapters/ch12/core/imaging.py)与[函数波束形成核心模块](../codes/chapters/ch12/core/functional_beamforming.py)，在仓库根目录运行 `.venv/bin/python -m codes.chapters.ch12.chapter12_exercises` 可只读复算全部 18 道练习（`E12-01`～`E12-18`）。
>
> 配套 $24\,\mathrm{kHz}$ 确定性双音合成对比音频（检验相位编码与相干失配，非风洞实录），可借 `generate_imaging_audio --check` 只读核验：[第一源](../codes/chapters/ch12/imaging_audio/source_1.wav) ｜ [第二源：相位编码](../codes/chapters/ch12/imaging_audio/source_2_phase_code.wav) ｜ [第二源：相干对照](../codes/chapters/ch12/imaging_audio/source_2_coherent.wav) ｜ [双通道：相位编码](../codes/chapters/ch12/imaging_audio/array_phase_code.wav) ｜ [双通道：相干对照](../codes/chapters/ch12/imaging_audio/array_coherent.wav) ｜ [独立音频清单](../codes/chapters/ch12/imaging_audio/MANIFEST.json)。
>
> 完整合成参数、三层（解析 / 浮点 / PCM）核验口径与开源库接口比对，分别归档于[练习、音频与复现手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)及[前沿方法与接口核验手册](../codes/chapters/ch00/research/06_frontier_and_verification.md)。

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

**参考答案**：将实正弦改写为 $\operatorname{Re}\{0.2 e^{\mathrm{j}2\pi n / 12}\}$，可读出峰值复幅度 $z = 0.2$。余弦平方在整周期内的平均值为 $1/2$，因此时域均方功率为 $0.2^2 / 2 = 0.02$，均方根幅度为 $0.2 / \sqrt{2} \approx 0.14142136$。

直接用峰值复幅度算外积 $z z^*$ 得到 $0.04$，比真实均方功率偏大 $2$ 倍；按式(12-4)取 $z z^* / 2$，或先折算为均方复系数 $s = z / \sqrt{2}$ 再算 $s s^*$，即可准确还原 $0.02$。

当所有通道幅度同步翻倍时，外积左右各乘因子 $2$，整个 CSM 放大为原来的 $4$ 倍（$+6.0206\,\mathrm{dB}$）。除以 $2$ 仅适用于内部非端点正弦，直流与 Nyquist 端点尺度见 [E12-11](#e12-11)，物理 $\mathrm{Pa}$ 校准见 §12.11。

<a id="e12-02"></a>

#### E12-02：一次双向迭代与一次前向遍历相同吗

**题干。** 从全零初值求解式(12-11)，对比单向遍历与原论文双向迭代前两轮的中间值，并分析在 $J = 2$ 下图 63(a) 对数误差曲线为何严格平行。若把 $\mathbf P$ 与 $\vec b$ 同乘 $2$ 但漏除 $P_{ii}$，后果如何？最后将非对角耦合改为 $0.99$，解释收敛变慢的原因。

**参考答案**：单向前向遍历前两轮结果已在 §12.5 算出，为 $[17/16, 15/64]^\top$ 与 $[257/256, 255/1024]^\top$。按原论文双向迭代，第 $1$ 轮先做前向得 $[17/16, 15/64]^\top$，紧接着反向——先重算第 $2$ 格得 $1/2 - \frac{1}{4}\times\frac{17}{16} = 15/64$（边界幂等不变），再用它更新第 $1$ 格得 $17/16 - \frac{1}{4}\times\frac{15}{64} = 257/256$，故第 $1$ 轮结束为 $[257/256, 15/64]^\top$。

双向第 $2$ 轮前向首步重算第 $1$ 格仍为 $257/256$，随后更新第 $2$ 格为 $255/1024$；反向首步第 $2$ 格不变，再把第 $1$ 格推进到 $4097/4096$，结束于 $[4097/4096, 255/1024]^\top$。

可见在 $J = 2$ 特例下，除第 $1$ 轮多出一次有效 $q_1$ 更新带来恒定 $4\times$ 领先（最大误差由 $1/16$ 提前降至 $1/64$）外，此后每轮双向同样只做两次有效交替更新、收缩因子均为 $1/16$，所以图 63(a) 中两条对数误差线严格平行。当 $J \ge 3$ 时每轮双向含 $2J - 2$ 次有效更新，工作量接近单向两倍，实际收敛速度仍取决于矩阵耦合。

将 $\mathbf P$ 与 $\vec b$ 同乘 $2$（$P_{ii} = 2$）时，式(12-12)分子分母因子 $2$ 约消，解不变；若代码省略除以 $P_{ii}$，源强尺度即错乱。

当非对角 PSF 升至 $0.99$ 时，$\mathbf P$ 特征值为 $1.99$ 与 $0.01$，条件数达 $199$，每轮收缩因子恶化为 $0.99^2 = 0.9801$。跑完 $100$ 次前向遍历后估计值约为 $[1.03383325, 0.21650508]^\top$，距真值 $[1, 0.25]^\top$ 仍有明显差距。

<a id="e12-03"></a>

#### E12-03：时间正交能保证同频谱不相干吗

**题干。** 同频率的余弦波 $\cos(\Omega_{\mathrm{d}} n)$ 与正弦波 $\sin(\Omega_{\mathrm{d}} n)$ 在整周期内时域实内积为零，这能否保证它们在该频点的复互谱为零？再结合 $20$ 块相位编码音频，说明“跨快拍平均互谱抵消”与“单快拍内部同频相干”的区别。

**参考答案**：不能。设同频余弦源与正弦源的均方复系数分别为 $s_1 = 1$ 与 $s_2 = -\mathrm{j}/2$，单快拍内源互谱为 $s_1 s_2^* = +\mathrm{j}/2 \ne 0$，模平方相干系数为 $|\mathrm{j}/2|^2 / (1 \times 1/4) = 1$（完全相干）。时域整周期正交只令互谱实部为零，纯虚部 $+\mathrm{j}/2$ 仍会在空间引发显著干涉。

将这对 $90^\circ$ 相位差的源代入双麦两格模型，单块扫描值明显缩水：

$$\begin{aligned}
b_1&=\frac{17}{16}-\frac{\sqrt{3}}{4}\approx 0.62948730,\\
b_2&=\frac{1}{2}-\frac{\sqrt{3}}{4}\approx 0.06698730.
\end{aligned}$$

若盲目用非相干 PSF 矩阵求逆，解出的源功率甚至出现负值：

$$\vec q_{\mathrm{wrong}}=\begin{pmatrix}
1-\sqrt{3}/5\\
1/4-\sqrt{3}/5
\end{pmatrix}\approx\begin{pmatrix}
0.65358984\\
-0.09641016
\end{pmatrix}.$$

把负分量强行截零只会增大残差，无法修正遗漏虚互谱的模型失配。

在配套相位编码音频中，每个单独数据块内部仍是固定相位差的完全相干正弦；$20$ 块平均满足式(12-6)，是因为第 $2$ 源在奇偶块间翻转相位使跨块互谱相消（WAV 读回计算如实保留 16 位量化残余）。

<a id="e12-04"></a>

#### E12-04：扫描残差为零是否证明源功率正确

**题干。** 针对式(12-28)的完全正相干双源观测，手算非相干 PSF 方程的解，对比扫描域残差与完整 CSM Frobenius 残差；若在实验中连续改变源间相干系数，应同步记录什么参数？

**参考答案**：联立 $q_1 + q_2 / 4 = 21/16$ 与 $q_1 / 4 + q_2 = 3/4$，解得 $q_1 = 6/5 = 1.20$、$q_2 = 9/20 = 0.45$。代回原方程精确成立，**扫描域平方残差为零**。

然而将 $\vec q_{\mathrm{wrong}} = [6/5, 9/20]^\top$ 代回式(12-6)重构非相干 CSM，两个主对角元同为 $33/20$，右上互谱元为 $6/5 + \frac{9}{20}e^{+\mathrm{j}2\pi/3} = 39/40 + \mathrm{j}9\sqrt{3}/40$。与式(12-28)的实际观测 $\mathbf R_{\mathrm{coh}}$ 作差，对角误差为 $-3/5$ 与 $+9/10$，右上误差为 $-3/20 - \mathrm{j}3\sqrt{3}/20$。代入式(12-18)得完整 Frobenius 平方残差：

$$\begin{aligned}
\|\mathbf E\|_F^2&=(-0.6)^2+0.9^2+2(9/400+27/400)\\
&=\frac{9}{25}+\frac{81}{100}+\frac{72}{400}=\frac{27}{20}=1.35.
\end{aligned}$$

庞大的矩阵域残差直接暴露了非相干假设失效（两源真实边际功率仍是 $1$ 和 $1/4$）。数值核进一步扫描 $\gamma \in [-1, 1]$（图 63(b)）并核验 `array_coherent.wav` 的读回结果；实验应将真值协方差与相干系数一并存档，以区分参数扫描与随机重复采样。

<a id="e12-05"></a>

#### E12-05：重复列、离网格与二维441格基准对照

**题干。** （1）若 $2 \times 2$ 的 $\mathbf P$ 四个元素全为 $1$、$\vec b = [1.25, 1.25]^\top$，写出三组不同的非负精确解；（2）令单个单位真实源落在两格之间的 $[1, e^{-\mathrm{j}\pi/3}]^\top$，仍用两格字典反演，检查总功率与 CSM 残差；（3）复核图 62 二维 $441$ 格算例的峰位偏移与全图数值总和。

**参考答案**：逐项核验三类空间离散化失配：

1. **重复列多解性**：当 $\mathbf P = \vec 1\vec 1^\top$ 时，满足 $q_1 + q_2 = 1.25$ 且 $q_1, q_2 \ge 0$ 的向量均为精确解，例如 $[1, 0.25]^\top$、$[0.75, 0.5]^\top$ 及前向 DAMAS 停驻解 $[1.25, 0]^\top$。
2. **离网格能量分摊**：真实单源 $\vec a_{\mathrm{true}} = [1, e^{-\mathrm{j}\pi/3}]^\top$（功率 $1$）给出相等扫描值 $b_1 = b_2 = 3/4$。代入式(12-11)反演得 $\vec q = [3/5, 3/5]^\top$：扫描残差为零，但分配功率之和增至 $6/5 = 1.2$（高估 $20\%$），CSM 平方残差为 $0.4$。因真实 CSM 范数平方为 $4$，相对 Frobenius 误差为 $\sqrt{0.1} \approx 0.31622777$。不宜把单源离网格分摊误读为两个并排声源。
3. **二维 $441$ 格基准**：$8$ 麦圆环阵半径 $0.2\,\mathrm{m}$（$z = 0$），$c = 343\,\mathrm{m/s}$，$f = 4\,\mathrm{kHz}$，扫描面在 $z = 0.6\,\mathrm{m}$（$21 \times 21$ 格，步长 $0.03\,\mathrm{m}$）。两非相干点源位于 $(\mp 0.15, 0, 0.6)\,\mathrm{m}$，参考源量 $1$ 与 $0.25$。交叉 PSF 约 $0.25508837$，扫描读数约 $1.06377209$ 与 $0.50508837$；强源旁瓣将弱源局部峰推偏 $0.03\,\mathrm{m}$ 至 $(0.18, 0, 0.6)\,\mathrm{m}$；全部 $441$ 格扫描值直接相加高达 $72.17393775 \gg 1.25$。

<a id="e12-06"></a>

#### E12-06：删对角后PSF还能照旧使用吗

**题干。** 将 §12.8 非相干双源观测 CSM 主对角置零并乘两麦远场因子 $2$，求删对角扫描值、配套新 PSF 矩阵及删对角 CSM 特征值；再用近场不等幅向量 $[1, 2]^\top$ 检验常数补偿因子是否仍准确。

**参考答案**：在式(12-10)与 §12.8 两格基准中，$\|\vec w_i\|_2^2 = 1/2$，观测 CSM 共同主对角元为 $5/4$。删对角后未补偿扫描值统一减去 $\frac{5}{4}\times\frac{1}{2} = 5/8$，变为 $[7/16, -1/8]^\top$；乘因子 $2$ 得删对角扫描图 $\vec b_{\mathrm{DR}} = [7/8, -1/4]^\top$。

每个单位源模板同样删对角再乘 $2$，对应新 PSF 含负非对角元：

$$\mathbf P_{\mathrm{DR}}=2\mathbf P-\vec 1\vec 1^\top
=\begin{pmatrix}1 & -1/2\\-1/2 & 1\end{pmatrix}.$$

核验 $\mathbf P_{\mathrm{DR}}[1, 1/4]^\top = [7/8, -1/4]^\top = \vec b_{\mathrm{DR}}$，而沿用原 $\mathbf P$ 会破坏线性方程。此时删对角观测非对角元模长为 $\sqrt{13}/4$，特征值为 $\pm\sqrt{13}/4 \approx \pm 0.90138782$；反演前不要把负扫描值 $-1/4$ 提前截零。

对近场不等幅单源 $\vec a = [1, 2]^\top$（匹配权重 $[1/5, 2/5]^\top$），删对角二次型为 $8/25 = 0.32$；按式(12-16)需乘精确因子 $\gamma = 25 / (25 - 17) = 25/8$，不能套用常数 $2$。

<a id="e12-07"></a>

#### E12-07：增益校准怎样改变扫描绝对值

**题干。** 目标源到达两麦真实复系数为 $[1, 1]^\top$，但第 $2$ 通道混入未标定幅度增益 $g \in \{0.5, 1, 2\}$。先用等权波束 $[1/2, 1/2]^\top$ 算未校准扫描值，再用 $\mathbf K = \operatorname{diag}(1, 1/g)$ 按式(12-33)校准 CSM 后重算。

**参考答案**：未校准数字观测为 $\vec d = [1, g]^\top$，波束输出幅度为 $(1 + g)/2$，扫描功率为 $(1 + g)^2 / 4$，在 $g = 0.5, 1, 2$ 下依次得 $0.5625$、$1$、$2.25$。

未校准互谱为 $\mathbf R_{dd} = \vec d\vec d^\top$（对角 $1, g^2$，非对角 $g$）。按式(12-33)左右夹乘 $\mathbf K$ 与 $\mathbf K^H$，校准后 $\mathbf R_{xx} = \mathbf K\mathbf R_{dd}\mathbf K^H$ 恢复为全 $1$ 矩阵，三种增益下扫描功率均还原为 $1$（漏掉右乘 $\mathbf K^H$ 会破坏对称性与第 $2$ 路自功率）。硬件设计中亦需留意：后级电路热噪声在乘 $1/g$ 校准时方差会按 $1/g^2$ 同步缩放。

<a id="e12-08"></a>

#### E12-08：区域总量、dB与实际PCM读回

**题干。** 对两格锚点例，以共同数字参考功率 $1$ 为基准，比较真实源功率总和与常规扫描总和的相对分贝值（$\mathrm{dB\ re}\ 1$），检验“各自转分贝后求平均”是否等于总分贝；结合配套音频核对解析值与读回值。

**参考答案**：真实源功率总和 $1 + 0.25 = 1.25$，对应 $10\log_{10}(1.25) \approx +0.96910013\,\mathrm{dB\ re}\ 1$；常规扫描之和 $1.5625$ 对应 $+1.93820026\,\mathrm{dB\ re}\ 1$，因 PSF 重叠虚高约 $0.97\,\mathrm{dB}$。

若分别转分贝（$0$ 与 $-6.02059991\,\mathrm{dB\ re}\ 1$）再求算术平均，得到 $-3.01029996\,\mathrm{dB\ re}\ 1$，它对应几何平均功率 $0.5$，并非总辐射功率。

配套音频峰值 $0.2$ 与 $0.1$ 对应解析功率 $0.02$ 与 $0.005$（真总和 $0.025$，扫描总和 $0.03125$）。练习脚本解码磁盘 16 位 WAV，在 $20$ 个稳定窗提取 $2\,\mathrm{kHz}$ 复幅度并按式(12-4)构 CSM，结果记录于清单 `pcm_measurements` 中。

<a id="e12-09"></a>

#### E12-09：完整CSM的CLEAN-SC逐步剥离

**题干。** （1）设单源完整观测 $\mathbf R = 2\,\vec 1\vec 1^\top$、权重 $\vec w = \vec 1 / 2$、循环增益 $\phi = 0.6$，手算前 $3$ 轮及第 $20$ 轮的累计剥离功率与剩余峰值；（2）对 §12.8 非相干双源取 $\phi = 1$ 连跑两轮，检验残差归零时干净图累计值是否等于真实源强 $[1, 1/4]^\top$。

**参考答案**：按式(12-25)分两步复算：

1. **单源指数收敛**：第 $1$ 轮 $B_1 = 2, \vec h_1 = \vec 1$，记账 $\phi B_1 = 1.2$，残差缩为 $0.4$ 倍；第 $2$ 轮 $B_2 = 0.8$，记账 $0.48$（累计 $1.68$）；第 $3$ 轮 $B_3 = 0.32$，记账 $0.192$（累计 $1.872$）。第 $20$ 轮累计功率达 $2(1 - 0.4^{20}) \approx 1.9999999780$，剩余峰值仅 $2.1990 \times 10^{-8}$。
2. **双源 $\phi = 1$ 两轮归零**：第 $1$ 轮已在 §12.8 算出，第 $1$ 格记 $B_1 = 17/16$，残差为 $\mathbf D_1 = \frac{3}{17}[1,-1]^\top[1,-1]$。第 $2$ 轮扫描第 $1$ 格归零，第 $2$ 格得 $B_2 = \frac{3}{68}|1 - e^{-\mathrm{j}2\pi/3}|^2 = 9/68$；扣除后 $\mathbf D_2 = \mathbf 0$ 精确归零。但干净图累计 $[17/16, 9/68]^\top \approx [1.0625, 0.13235]^\top$ 偏离真值 $[1, 0.25]^\top$；即便按通道平均迹 $\operatorname{tr}(\mathbf G_{\mathrm{sc},1})/2 = 73/68$ 与 $\operatorname{tr}(\mathbf G_{\mathrm{sc},2})/2 = 12/68$ 统计，总和虽守恒为 $1.25$，单源份额仍受首轮串扰重分配。

<a id="e12-10"></a>

#### E12-10：完整Frobenius、半三角与截距

**题干。** 已知单源传播列 $\vec a = [1, 2]^\top$，观测 $\mathbf R = \operatorname{diag}(1, 10)$。用 $q\vec a\vec a^H$ 拟合，对比完整 Frobenius 目标与上三角漏乘 $\sqrt{2}$ 的未加权目标；若再多加一列全 $1$ 常数截距项，能否代表物理白噪声？

**参考答案**：模板 $\vec a\vec a^H$ 对角为 $1, 4$、非对角均为 $2$。按式(12-18)写出完整 Frobenius 平方残差：

$$\begin{aligned}
F(q)&=(q-1)^2+(4q-10)^2+2(2q-0)^2\\
&=25q^2-82q+101.
\end{aligned}$$

令导数 $50q - 82 = 0$，得最优源强 $q^\star = 41/25 = 1.64$（最小残差 $33.76$）。

若漏乘 $\sqrt{2}$，目标变为 $21q^2 - 82q + 101$，最优点偏至 $q = 41/21 \approx 1.95238095$。

再看误开回归默认截距的后果：取未加权四维实向量 $[R_{11}, R_{22}, \operatorname{Re} R_{12}, \operatorname{Im} R_{12}]^\top$，源列为 $[1, 4, 2, 0]^\top$、观测为 $[1, 10, 0, 0]^\top$。添入全 $1$ 截距 $[1, 1, 1, 1]^\top$ 后，二元最小二乘解出 $q = 87/35 \approx 2.48571429$、截距 $-1.6$——它往非对角实虚部强塞了 $-1.6$，并非合法的白噪声列 $[1, 1, 0, 0]^\top$（见 [E12-14](#e12-14)）。

<a id="e12-11"></a>

#### E12-11：窗能量、PSD与端点因子

**题干。** 取采样率 $f_s = 24000\,\mathrm{Hz}$、FFT 长度 $N = 24$，输入单频正弦 $x[n] = 0.2\cos(2\pi \cdot 2n / 24)$。分别用矩形窗与周期 Hann 窗按式(12-5)计算单边谱各频格的单频格均方功率；再对直流常值 $0.2$ 与 Nyquist 交替序列 $0.2(-1)^n$ 核对端点因子 $\epsilon_k$。

**参考答案**：频格宽度为 $\Delta f = 24000 / 24 = 1000\,\mathrm{Hz}$。矩形窗（$v[n] = 1, U = 24$）下正弦落在第 $k = 2$ 格（$2000\,\mathrm{Hz}$），未归一化 FFT 幅值为 $2.4$；代入 $\epsilon_2 = 2$ 与式(12-5)，第 $2$ 格均方功率为 $\frac{2 \times 2.4^2}{24 \times 24} = 0.02$，功率谱密度为 $2 \times 10^{-5}$（数字幅度平方/$\mathrm{Hz}$），其余频格为零。

换用周期 Hann 窗 $v[n] = \frac{1}{2}(1 - \cos(2\pi n / 24))$（$n = 0,\ldots,23$），窗平方和 $U = 24 \times \frac{3}{8} = 9$。由积化和差把加窗信号拆成三根余弦谱线：

$$x_v[n]=0.1\cos\!\left(\frac{2\pi\cdot 2n}{24}\right)
-0.05\cos\!\left(\frac{2\pi n}{24}\right)
-0.05\cos\!\left(\frac{2\pi\cdot 3n}{24}\right).$$

于是正频格 $k = 1, 2, 3$ 的 FFT 模值依次为 $0.6, 1.2, 0.6$。代入式(12-5)（$N U = 216, \epsilon_k = 2$），三格均方功率依次为 $\frac{1}{300}, \frac{1}{75}, \frac{1}{300}$。虽然中心格降到 $1/75 \approx 0.01333$，但相邻三格相加恰为 $\frac{1 + 4 + 1}{300} = 0.02$，总功率严格守恒。

回到矩形窗核对两处端点：直流 $x[n] = 0.2$（$k = 0$）与 Nyquist 序列 $x[n] = 0.2(-1)^n$（$k = 12$）的 FFT 幅值均为 $4.8$。因两处没有负频率伙伴，折叠因子取 $\epsilon_0 = \epsilon_{12} = 1$，单频格均方功率均为 $\frac{1 \times 4.8^2}{576} = 0.04 = 0.2^2$，既不乘 $2$ 也不除 $2$。

<a id="e12-12"></a>

#### E12-12：参考点变化后，CSM为什么不变

**题干。** 沿用 [E12-05](#e12-05) 二维平面算例中的两处点源 $(\mp 0.15, 0, 0.6)\,\mathrm{m}$，把公共参考位置从 $(0, 0, 0)$ 移到 $(0, 0, 0.2)\,\mathrm{m}$。计算新参考点下的均方源量 $\vec q'$，并证明阵列观测 CSM 保持不变。

**参考答案**：两处对称源到原参考点的距离平方为 $r_0^2 = 0.15^2 + 0.6^2 = 0.3825\,\mathrm{m}^2$；移至 $(0, 0, 0.2)\,\mathrm{m}$ 后，新参考距平方为 $r_1^2 = 0.15^2 + 0.4^2 = 0.1825\,\mathrm{m}^2$。按平方反比律，参考均方声压放大倍数为 $r_0^2 / r_1^2 = 153 / 73$：

$$\vec q'=\frac{153}{73}\begin{pmatrix}1\\1/4\end{pmatrix}
=\begin{pmatrix}153/73\\153/292\end{pmatrix}
\approx\begin{pmatrix}2.09589041\\0.52397260\end{pmatrix}.$$

对照式(12-2)，令 $\delta_r = r_1 - r_0$、比例因子 $\eta_0 = (r_1/r_0)e^{\mathrm{j}\kappa\delta_r}$：换参考点后新传播向量为 $\vec a'_j = \eta_0\vec a_j$，新源复系数为 $s'_j = \eta_0^{-1} s_j$，一乘一除刚好消去，因此通道接收声压 $\vec a'_j s'_j = \vec a_j s_j$ 与外积 $q'_j\vec a'_j(\vec a'_j)^H = q_j\vec a_j\vec a_j^H$ 恒等不变。

<a id="e12-13"></a>

#### E12-13：频带宽度与格面积属于哪个量

**题干。** （1）两个相邻频格的源功率谱密度为 $0.01$ 和 $0.02$（数字幅度平方/$\mathrm{Hz}$），带宽分别为 $100\,\mathrm{Hz}$ 和 $200\,\mathrm{Hz}$，求合成频带均方功率；（2）两格面积均为 $0.04\,\mathrm{m}^2$、格值 $1$ 和 $0.25$，分别计算“每格点源量”与“面源密度”下的区域总量，并说明一格四等分时的转换规则。

**参考答案**：按各自积分轴量纲核对：

1. **频带积分**：功率谱密度先乘各自带宽再求和，得 $0.01 \times 100 + 0.02 \times 200 = 5$（数字幅度平方）；不乘带宽直接相加所得 $0.03$ 仍是密度量纲。
2. **空间求和与网格细化**：若 $1$ 与 $0.25$ 是式(12-29)的离散点源量，直接相加得 $1.25$；若为单位面积密度（$/\mathrm{m}^2$），面积加权和为 $(1 + 0.25) \times 0.04 = 0.05$。把面积 $0.04\,\mathrm{m}^2$、面密度 $1$（总贡献 $0.04$）的粗格四等分为 $0.01\,\mathrm{m}^2$ 细格时，面密度保持 $1$ 不变，每个子格的点源量同步缩为 $0.01$，四格相加仍守恒为 $0.04$。

<a id="e12-14"></a>

#### E12-14：已知白噪声模型能否分开源与噪声

**题干。** 已知单源传播列 $\vec a = [1, 2]^\top$，观测 CSM 主对角为 $2.5, 8.5$、非对角均为 $4$，按模型 $q\vec a\vec a^H + \sigma^2\mathbf I$ 联合估计 $q$ 与 $\sigma^2$：写出实字典列、Gram 矩阵与解；若退化为单支麦克风（$a = 1, R = 2.5$），还能分开两者吗？

**参考答案**：按式(12-18)构造四维完整 Frobenius 实向量，分量顺序取 $(1,1)$、$(2,2)$、$\sqrt{2}\operatorname{Re}(1,2)$ 与 $\sqrt{2}\operatorname{Im}(1,2)$。单源模板 $\vec a\vec a^H$ 拉直为 $\vec h_1 = [1, 4, 2\sqrt{2}, 0]^\top$，单位阵 $\mathbf I_2$ 拉直为 $\vec h_2 = [1, 1, 0, 0]^\top$，观测为 $\vec c = [2.5, 8.5, 4\sqrt{2}, 0]^\top$。算出 Gram 矩阵与右侧内积：

$$\begin{aligned}
\mathbf H^\top\mathbf H
&=\begin{pmatrix}1+16+8&1+4\\1+4&1+1\end{pmatrix}
=\begin{pmatrix}25&5\\5&2\end{pmatrix},\\
\mathbf H^\top\vec c
&=\begin{pmatrix}2.5+34+16\\2.5+8.5\end{pmatrix}
=\begin{pmatrix}52.5\\11\end{pmatrix}.
\end{aligned}$$

联立 $25q + 5\sigma^2 = 52.5$ 与 $5q + 2\sigma^2 = 11$，第 $2$ 式乘 $5$ 减第 $1$ 式得 $5\sigma^2 = 2.5 \Rightarrow \sigma^2 = 0.5$，回代得 $q = 2$（代回 $2\vec a\vec a^H + 0.5\mathbf I$ 精确还原观测）。

退化为单麦（$M = 1, a = 1$）时，字典 $[1, 1]$ 秩仅 $1$，单条方程 $q + \sigma^2 = 2.5$ 在非负线段上有无穷多解，无法凭单通道自谱分开两者；最小范数伪逆给出的 $[1.25, 1.25]^\top$ 只是数值约定，不代表 $0\,\mathrm{dB}$ 信噪比。

<a id="e12-15"></a>

#### E12-15：同一个扫描图，两个不同的最小化目标

**题干。** 沿用式(12-10)～(12-11)的字典与 $\mathbf P$，观测取 $\mathbf R = \vec v\vec v^H$（$\vec v = \sqrt{4/3}[1, e^{\mathrm{j}\pi/3}]^\top$）。对照正文 §12.7 式(12-19)～(12-23)与图 75，逐项核验无约束逆、DAMAS / 完整 CSM 拟合与扫描域 NNLS 的 KKT 条件，并完成一致去对角投影与不等范数传播列的延伸证明。

**参考答案**：完整 CSM 二次目标 $F(q_1, q_2)$、扫描域目标 $S(q_1, q_2)$、双方案汇总表与等值线几何参见正文 §12.7 式(12-19)～(12-23) 与图 75。下面逐项核验 KKT 条件并补齐两项延伸计算：

1. **完整 CSM 与扫描域 KKT 核对**：无约束线性逆 $\mathbf P^{-1}\vec b = [16/15, -4/15]^\top$ 因含负元被排除。对完整 CSM 目标 $F$，DAMAS 从零首步即达 $[1, 0]^\top$ 并驻留；该处半梯度 $\mathbf G\vec q - \vec\beta = [0, 1]^\top \ge 0$ 满足互补条件，且 $\mathbf G$ 特征值为 $3, 5 > 0$，故 $[1, 0]^\top$ 是 $F$ 的唯一全局极小点，此时扫描残差为 $[0, 1/4]^\top$（$S = 1/16$）。

    对扫描域目标 $S$，在 $q_2 = 0$ 上令 $2(q_1 - 1) + q_1 / 8 = 0$ 得 $[16/17, 0]^\top$，残差为 $[-1/17, 4/17]^\top$（$S = 1/17$）；半梯度 $\mathbf P^\top(\mathbf P\vec q - \vec b) = [0, 15/68]^\top \ge 0$ 满足式(12-14)，且 $F(16/17, 0) = 4(16/17 - 1)^2 + 28/9 = 8128/2601$。

2. **延伸一（一致去对角投影对照）**：记主对角置零算子为 $\mathcal O(\cdot)$，令 $\mathbf T'_i = \mathcal O(\mathbf T_i)$、$\mathbf R' = \mathcal O(\mathbf R)$，重算 Frobenius 内积 $G'_{ij} = \langle\mathbf T'_i, \mathbf T'_j\rangle_F$ 与 $\beta'_i = \langle\mathbf T'_i, \mathbf R'\rangle_F$ 得：

    $$\begin{gathered}
    \mathbf G'=\begin{pmatrix}2 & -1\\-1 & 2\end{pmatrix},\qquad
    \vec\beta'=\begin{pmatrix}4/3\\-8/3\end{pmatrix}.
    \end{gathered}$$

    按 §12.6 等幅两麦因子 $2$ 补偿后，去对角 PSF 为 $\mathbf G'/2$，有符号去对角扫描为 $\vec\beta'/2 = [2/3, -4/3]^\top$（保留 $-4/3$ 不截零）。沿 $q_2 = 0$ 求导：去对角 CSM 拟合由 $2q_1 - 4/3 = 0$ 得 $[2/3, 0]^\top$（第 $2$ 半梯度 $-2/3 + 8/3 = 2 > 0$，残差 $8/3$）；去对角扫描 NNLS 最小化 $(q_1 - 2/3)^2 + (-q_1/2 + 4/3)^2$，解得 $[16/15, 0]^\top$（第 $2$ 半梯度 $3/5 > 0$，扫描残差 $4/5$），与 §12.7 去对角对照表逐项吻合。

3. **延伸二（不等范数传播列）**：若把字典第 $2$ 列放大 $2$ 倍（范数平方变为 $8$），行尺度阵变为 $\boldsymbol\Lambda_a = \operatorname{diag}(4, 64)$。此时 $\mathbf P$ 的两行变为 $[1, 1]$ 与 $[1/16, 1]$（不再对称），但 $\mathbf G = \boldsymbol\Lambda_a\mathbf P$ 的两行为 $[4, 4]$ 与 $[4, 64]$，依旧严格对称，验证式(12-19)无需等范数假设。

<a id="e12-16"></a>

#### E12-16：四个不同的传播列为什么仍分不清

**题干。** 设传感器噪声为零，双麦阵列有四个相位不同的候选列 $\vec a_j = [1, z_j]^\top$（$z_j = 1, \mathrm{j}, -1, -\mathrm{j}$）。证明互不重叠的两源分布 $[1, 0, 1, 0]^\top$ 与 $[0, 1, 0, 1]^\top$ 生成同一完整 CSM；求扫描向量 $\vec b$、实字典秩与通解族，并讨论加入未知白噪声后的变化。

**参考答案**：写出四个候选列各自的秩一模板 $\mathbf T_j = \vec a_j\vec a_j^H$：$\mathbf T_1, \mathbf T_3$ 非对角为 $+1, -1$，$\mathbf T_2, \mathbf T_4$ 上三角为 $-\mathrm{j}, +\mathrm{j}$。相位差 $\pi$ 的两对模板非对角互谱恰好抵消：

$$\begin{aligned}
\mathbf T_1+\mathbf T_3
&=\begin{pmatrix}1&1\\1&1\end{pmatrix}
+\begin{pmatrix}1&-1\\-1&1\end{pmatrix}=2\mathbf I_2,\\
\mathbf T_2+\mathbf T_4
&=\begin{pmatrix}1&-\mathrm{j}\\\mathrm{j}&1\end{pmatrix}
+\mathbf T_2^\top=2\mathbf I_2.
\end{aligned}\tag{12-39}$$

因此点亮第 $1$、$3$ 格或点亮第 $2$、$4$ 格都生成相同的完整复数 CSM $2\mathbf I_2$。

用匹配权重 $\vec w_i = \vec a_i / 2$ 核对常规扫描与 PSF：相邻列相位差 $\pm\pi/2$ 耦合为 $1/2$，对径列相位差 $\pi$ 耦合为 $0$，得：

$$\mathbf P=\frac{1}{2}\begin{pmatrix}
2 & 1 & 0 & 1\\
1 & 2 & 1 & 0\\
0 & 1 & 2 & 1\\
1 & 0 & 1 & 2
\end{pmatrix},\qquad
\vec b=\begin{pmatrix}1\\1\\1\\1\end{pmatrix}.
\tag{12-40}$$

按式(12-18)构成 $4 \times 4$ 实字典 $\mathbf H$，四列依次为 $[1, 1, \sqrt{2}, 0]^\top$、$[1, 1, 0, -\sqrt{2}]^\top$、$[1, 1, -\sqrt{2}, 0]^\top$ 与 $[1, 1, 0, \sqrt{2}]^\top$。前两行恒等，因此即便 $J = 4 \le M^2$，字典秩仍仅 $3$（$\mathbf P$ 特征值为 $0, 1, 1, 2$）。

两者共享一维零空间 $\vec n = [1, -1, 1, -1]^\top$，生成整条非负等价解线段：

$$\begin{gathered}
\vec q(t)=\frac{1}{2}\begin{pmatrix}1\\1\\1\\1\end{pmatrix}
+t\begin{pmatrix}1\\-1\\1\\-1\end{pmatrix},\\
-\frac{1}{2}\le t\le\frac{1}{2}.
\end{gathered}\tag{12-41}$$

两端点 $t = \mp 1/2$ 分别为 $[0, 1, 0, 1]^\top$ 与 $[1, 0, 1, 0]^\top$，整条线段上源功率总和恒为 $2$，连 $\ell_1$ 稀疏约束也无法区分两个 2-稀疏端点。若再加入未知白噪声 $\sigma^2\mathbf I_2$，观测 $2\mathbf I_2$ 还多出“$\vec q = \vec 0, \sigma^2 = 2$”的纯噪声解释。

<a id="e12-17"></a>

#### E12-17：函数波束形成为何能保住单源峰值并按指数压低旁瓣

**题干。** 对完整半正定矩阵 $\mathbf R \succeq 0$ 与阶数 $\nu \ge 1$，沿用 §12.11 式(12-38)的函数波束形成定义。（1）对无噪单源 $\mathbf R = q_1\vec a_1\vec a_1^H$（$q_1 > 0$）推导 $b_{\mathrm{FB},i}(\nu)$，证明真源格恒有 $b_{\mathrm{FB},1}(\nu) = q_1$，并在等范数下化简为 $q_1 P_{i1}^\nu$；（2）在两格基准（$q_1 = 1, q_2 = 0, P_{21} = 1/4$）手算 $\nu = 1, 2, 4$，并说明为何不能代入去对角矩阵。

**参考答案**：把无噪单源改写为 $\mathbf R = \lambda_1\tilde{\vec a}_1\tilde{\vec a}_1^H$，其唯一非零特征值为 $\lambda_1 = q_1\|\vec a_1\|_2^2$（特征向量 $\vec u_1 = \tilde{\vec a}_1$），其余 $M - 1$ 个特征值为 $0$。因此 $\mathbf R^{1/\nu} = \lambda_1^{1/\nu}\tilde{\vec a}_1\tilde{\vec a}_1^H$，代入 §12.11 式(12-38)展开：

$$\begin{aligned}
\tilde{\vec a}_i^H\mathbf R^{1/\nu}\tilde{\vec a}_i
&=(q_1\|\vec a_1\|_2^2)^{1/\nu}
\bigl|\tilde{\vec a}_i^H\tilde{\vec a}_1\bigr|^2,\\
b_{\mathrm{FB},i}(\nu)&=q_1\frac{\|\vec a_1\|_2^2}{\|\vec a_i\|_2^2}
\bigl|\tilde{\vec a}_i^H\tilde{\vec a}_1\bigr|^{2\nu}.
\end{aligned}\tag{12-42}$$

核对两条推论：第一，在真源格 $i = 1$ 处，$\|\vec a_1\|_2^2 / \|\vec a_1\|_2^2 = 1$ 且 $|\tilde{\vec a}_1^H\tilde{\vec a}_1| = 1$，对一切 $\nu \ge 1$ 恒有 $b_{\mathrm{FB},1}(\nu) = q_1$（即便近场各列范数不等也精确成立）。第二，当 $\|\vec a_i\|_2 = \|\vec a_1\|_2$ 时，单源 PSF 为 $P_{i1} = |\tilde{\vec a}_i^H\tilde{\vec a}_1|^2$，式(12-42)简化为 $b_{\mathrm{FB},i}(\nu) = q_1 P_{i1}^\nu$。

代入两格单源基准（$q_1 = 1, q_2 = 0, P_{21} = 1/4$）：

- $\nu = 1$（常规扫描）：$\vec b_{\mathrm{FB}}(1) = [1, 1/4]^\top$，旁瓣级 $-6.0206\,\mathrm{dB}$；
- $\nu = 2$（平方根）：$\vec b_{\mathrm{FB}}(2) = [1, 1/16]^\top$，旁瓣级 $-12.0412\,\mathrm{dB}$；
- $\nu = 4$（四次方根）：$\vec b_{\mathrm{FB}}(4) = [1, 1/256]^\top$（第 $2$ 格约 $0.003906$），旁瓣级 $-24.0824\,\mathrm{dB}$。

若把单源 CSM 主对角清零，实对称矩阵特征值变为 $+1$ 与 $-1 < 0$，不再半正定，实数分数幂 $(-1)^{1/\nu}$ 无定义，数值核会显式报错拦截。

<a id="e12-18"></a>

#### E12-18：二阶矩阵平方根手算、积分功率不守恒与弱源低估机理

**题干。** （1）在非相干双源基准（$\vec q = [1, 1/4]^\top$）上用二阶 Cayley–Hamilton 平方根公式手算 $\mathbf R^{1/2}$ 与 $\vec b_{\mathrm{FB}}(2)$；（2）检验两格之和及除以单源 PSF 列和是否仍等于 $1.25$；（3）在三麦双源算例中，强源 $q_1 = 1$ 在格上，正交弱源 $q_2 = 1/4$ 的离网格匹配度 $\eta = 4/5$，手算 $\nu = 1, 2, 8$ 的弱源读数并解释机理。

**参考答案**：分三步拆解多源非线性效应：

**第一步：二阶矩阵平方根与双源精确解。** 由 §12.8 已知 $\mathbf R$ 主对角为 $5/4$、$R_{12} = (7 + \mathrm{j}\sqrt{3})/8$，故 $\operatorname{tr}(\mathbf R) = 5/2$，$|R_{12}|^2 = 13/16$，$\det(\mathbf R) = 3/4 > 0$（两特征值为 $(5 \pm \sqrt{13})/4 > 0$）。

对非零二阶厄米半正定矩阵 $\mathbf R$，记 $T_R = \operatorname{tr}(\mathbf R)$、$D_R = \sqrt{\det\mathbf R}$ 与 $\tau_R = T_R + 2D_R$；由二阶 Cayley–Hamilton 恒等式 $\mathbf R^2 = T_R\mathbf R - (\det\mathbf R)\mathbf I_2$ 将下方右式平方，展开后恰好得到 $(\mathbf R + D_R\mathbf I_2)^2 = \tau_R\mathbf R$，故唯一半正定平方根满足下式（零矩阵直接取 $\mathbf 0^{1/2} = \mathbf 0$）：

$$\begin{aligned}
\mathbf R^{1/2}&=\frac{\mathbf R+\sqrt{\det\mathbf R}\,\mathbf I_2}
{\sqrt{\tau_R}},\\
\sqrt{\det\mathbf R}&=\frac{\sqrt{3}}{2},\qquad
\tau_R=\frac{5+2\sqrt{3}}{2}.
\end{aligned}\tag{12-43}$$

因 $\|\vec a_i\|_2^2 = 2$，有 $\tilde{\vec a}_i^H\mathbf R\tilde{\vec a}_i = 2b_i$ 且 $\tilde{\vec a}_i^H\mathbf I_2\tilde{\vec a}_i = 1$。将式(12-43)代入 §12.11 式(12-38)（$\nu = 2$），得到关于 $b_i$ 的闭式关系：

$$\begin{aligned}
\tilde{\vec a}_i^H\mathbf R^{1/2}\tilde{\vec a}_i
&=\frac{2b_i+\sqrt{3}/2}{\sqrt{(5+2\sqrt{3})/2}},\\
b_{\mathrm{FB},i}(2)&=\frac{(4b_i+\sqrt{3})^2}{4(5+2\sqrt{3})}.
\end{aligned}\tag{12-44}$$

代入 $4b_1 = 17/4$ 与 $4b_2 = 2$ 并用 $(5 + 2\sqrt{3})(5 - 2\sqrt{3}) = 13$ 有理化分母：

- 第 $1$ 格：$b_{\mathrm{FB},1}(2) = (869 + 6\sqrt{3})/832 \approx 1.05696190$（常规扫描 $1.0625$，真值 $1.00$）；
- 第 $2$ 格：$b_{\mathrm{FB},2}(2) = (11 + 6\sqrt{3})/52 \approx 0.41139048$（常规扫描 $0.5000$，真值 $0.25$）。

**第二步：积分功率不守恒与算子单调性。** 在 $\nu = 1$ 下，两格和 $25/16$ 除以单源 PSF 列和 $5/4$ 恰还原总功率 $1.25$。在 $\nu = 2$ 下，由于 $(\mathbf R_1 + \mathbf R_2)^{1/2} \ne \mathbf R_1^{1/2} + \mathbf R_2^{1/2}$，两格 FB 之和为 $(1045 + 102\sqrt{3})/832 \approx 1.46835238$，既不等于 $1.25$ 也不等于线性假想和 $85/64 = 1.328125$。

即便除以 $\nu = 2$ 单源 PSF 列和 $17/16$，仍得 $(1045 + 102\sqrt{3})/884 \approx 1.38197871 \ne 1.25$。

顺带指出，Loewner–Heinz 算子单调定理表明：只要半正定矩阵满足 $\mathbf A \succeq \mathbf B \succeq 0$，对任意 $0 \le r \le 1$ 仍保持 $\mathbf A^r \succeq \mathbf B^r$。据此对任意 $\nu \ge 1$，$\mathbf R \succeq q_j\vec a_j\vec a_j^H$ 保持 $1/\nu$ 次幂序，因此若不相干各源均精确在格点上，必有 $b_{\mathrm{FB},j}(\nu) \ge q_j$。

**第三步：多阵元离网格弱源低估机理。** 当 $M > J$ 时，低秩矩阵 $\mathbf R$ 留有 $M - J$ 个**零特征值方向**。取 $M = 3$，强源 $\vec a_1 = [1, 1, 1]^\top$（$q_1 = 1$）在格上，正交弱源 $\vec a_{\mathrm{true},2} = [1, z, z^2]^\top$（$z = e^{-\mathrm{j}2\pi/3}, q_2 = 1/4$），则 $\mathbf R$ 特征值为 $\lambda_1 = 3, \lambda_2 = 3/4, \lambda_3 = 0$。

设扫描格 $2$ 的单位向量 $\vec v_{\mathrm{s}} \perp \vec a_1$，与真实弱源单位向量 $\vec v_{\mathrm{t}}$ 的离网格能量捕获比为 $\eta = |\vec v_{\mathrm{s}}^H\vec v_{\mathrm{t}}|^2 = 4/5 = 0.8$，其余 $1 - \eta = 1/5$ 掉进 $\lambda_3 = 0$ 零空间。代入式(12-38)得压缩二次型 $(3q_2)^{1/\nu}\eta$，还原 $\nu$ 次幂并除以 $3$ 后输出恰为 $b_{\mathrm{FB},\mathrm{scan},2}(\nu) = \eta^\nu q_2$：

- $\nu = 1$（常规扫描）：$0.8 \times 0.25 = 0.2000$（$-0.9691\,\mathrm{dB}$）；
- $\nu = 2$（平方根）：$0.8^2 \times 0.25 = 0.1600$（$-1.9382\,\mathrm{dB}$）；
- $\nu = 8$（高阶锐化）：$0.8^8 \times 0.25 = 0.04194304$（严重低估达 $-7.7528\,\mathrm{dB}$）。

此外，若两源存在相消相干，例如偶极干涉 $\vec x = \vec a_1 - 0.5\,e^{\mathrm{j}\pi/3}\vec a_2$ 令 $\vec a_2^H\vec x = 0$，即便在格上，弱源读数也会跌至 $0 < 0.25$。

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
- 开源实现与接口比对：Python 声学成像库 [Acoular 官方仓库](https://github.com/acoular/acoular)及[空间算法研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md)。

---

> 📄 本篇信息：配图 10 张 ｜ [回首页](00_overview.md)
