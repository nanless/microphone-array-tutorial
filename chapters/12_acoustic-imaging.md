🌐 **简体中文** ｜ [English](../chapters_en/12_acoustic-imaging.md)

> **第 12 章 · 扩展专题Ⅰ（声学成像）** ｜ [导读首页](00_overview.md) ｜ 上一篇：[第 11 章](11_selection-guide.md) ｜ 下一篇：[第 13 章](13_distributed-enhancement.md) ｜ 按需速查：[附录 A 符号表](16_appendix-symbols-math.md#sec-16-1) · [统一数学工具箱](../deep-dives/math-toolbox.md#card-m07)

---

## 第 12 章：声学成像与噪声源诊断

> **章首导航**
> - **按基础直跳分流**：**初次接触声学相机的读者**先试听下方真实物理听诊台（G13）并浏览风洞引例与图 109，再沿第一轨顺读 `§12.1`～`§12.11`（标 `[★★ 进阶选读]` 的推导首遍可跳过）；**具备波束形成与矩阵基础的工程师**可直跳 [§12.5](#sec-12-5)（DAMAS 与 2D-FFT 快速反卷积）、[§12.6](#sec-12-6)（近场对角去零精确补偿）、[§12.8](#sec-12-8)（CLEAN-SC 内层不动点与 HR-CLEAN-SC）及 [§12.11](#sec-12-11)（ROSI 去多普勒、超声外差、NAH/SONAH/ESM 与神经语义成像）。
> - **三档参考耗时**：速览 **25 分钟**（试听 G13 并通读图 109、图 163、图 217 与选型总表）｜ 精读 **75 分钟**（完成双麦两格手算、反卷积与特种物理主线）｜ 动手 **120 分钟**（运行 `toy13` 与 `chapter12_exercises` 复算全部 18 题）。
> - **跨章接力棒**：本章承接[第 4 章](04_doa-estimation.md)空间谱与[第 5 章](05_beamforming.md)扫描权重，将多麦阵列从提取语音波形拓展为量化辐射功率的声学热像仪；本章系统拆解互谱矩阵、对角去零、DAMAS/DAMAS2/CMF/CLEAN-SC/HR-CLEAN-SC 反卷积、ROSI 旋转去多普勒、Hilbert-SSB 超声外差、NAH/SONAH/ESM 与神经语义成像；下一站[第 13 章](13_distributed-enhancement.md)将把同一套空间协方差思想延伸至无线受限带宽的多节点分布式协同增强。

把一辆实车推进汽车风洞，以 $120\,\mathrm{km/h}$ 气流吹过车身，车舱里响起尖锐呼啸。单看一支麦克风的频谱，只能知道 $2$～$4\,\mathrm{kHz}$ 能量偏高，却分不清吵声究竟来自后视镜外壳、A 柱缝隙还是门框密封条。本章把麦克风阵列从语音增强的“长焦定向话筒”切换为工业诊断的“**声学红外热像仪**”——用同步多麦通道间的幅相差异，把看不见的声音画成带物理量纲的**噪声源功率分布图**，并讲透如何去掉胖主瓣、假旁瓣与通道自噪声，甚至在近场抓出突破半波长极限的亚波长细节。

**真实物理声学成像与超声外差主听诊台（G13 · 零合成、零 Oracle）**

在展开矩阵方程前，先调低耳机音量，依次试听真实物理声学成像听诊组 **G13**（零合成、零真值先验）。三段 `16 kHz`、`3.19 s` 音轨均源自 [Pyramic 48 通道 MEMS 声学成像阵列语料](https://doi.org/10.5281/zenodo.1209563)（`fq_sample1_spkr1_angle14`，CC-BY-4.0，EPFL LCAV），采用共同导出增益 `12.38`；完整溯源与指标见[听诊室 v3 实测指标清单](../assets/real_audio_clinic_v3/MANIFEST.json)与[数据溯源说明](../assets/real_audio_clinic_v3/NOTICE.txt)：

| 实录样本（点击试听） | 实测关键指标与参数 | 听感与物理对照 |
|---|---|---|
| 1. [参考单麦原录（48 麦未聚焦）](../assets/real_audio_clinic_v3/audio/g13_imaging_single_mic_raw.wav) | RMS `-36.35 dBFS`；峰值 `-15.87 dBFS`；总通道数 `48` | 单通道全向直录，房间反射与背景底噪将高频目标线索淹没 |
| 2. [16 通道对角去零 CSM 盲空间聚焦](../assets/real_audio_clinic_v3/audio/g13_imaging_blind_focus.wav) | `1–6.5 kHz` 相对单麦增益 **`+11.22 dB`**；RMS `-25.83 dBFS` | 在频域对角去零互谱矩阵上盲提取主导空间模态，精准聚焦主声源并压低非相干自噪 |
| 3. [聚焦后高频段 Hilbert-SSB 外差（`-2800 Hz`）](../assets/real_audio_clinic_v3/audio/g13_imaging_hilbert_ssb.wav) | 下变频 `-2800 Hz`（`3.2–7.2 kHz` → `0.4–4.4 kHz`）；RMS `-27.77 dBFS` | 解析信号单边带无混叠移频，将高频声学特征清晰搬入人耳最敏锐的听觉中心区 |

![G13-1 多麦声学相机参考单麦原录波形与语谱图](../assets/real_audio_clinic_v3/plots/g13_imaging_single_mic_raw.webp)

![G13-2 16 通道对角去零 CSM 盲空间聚焦波形与语谱图](../assets/real_audio_clinic_v3/plots/g13_imaging_blind_focus.webp)

![G13-3 聚焦后高频段 Hilbert-SSB 单边带外差下变频波形与语谱图](../assets/real_audio_clinic_v3/plots/g13_imaging_hilbert_ssb.webp)

配套纯 NumPy 微玩具可直接加载真实 8 通道 Pyramic 实录切片，实测 64 麦 Vogel 黄金角螺旋阵、对角去零（DR）与 CLEAN-SC 剥离（可追加 `--break no_dr` 或 `--break wrong_golden_angle` 观察故障退化）：

```bash
.venv/bin/python micro_toys/toy13_acoustic_imaging_clean_sc.py --real-wav ch12_pyramic_8ch.wav
```

默认参数实跑结果：阵列 PSF 峰旁瓣比（PSLR）`+21.32 dB`、去对角弱源峰底对比度 `+108.21 dB`、CLEAN-SC 弱源功率估值 `0.0810`（真值 `0.08`）、动态范围 `+90.07 dB`。

| 阅读轨道 | 对应小节 | 本遍学习目标与时间建议 |
|---|---|---|
| **第一轨 · 核心主干（约 75 分钟）** | `§12.1` → `§12.2` → `§12.3` → `§12.4` → `§12.5` → `§12.6` → `§12.7`（矩阵字典）→ `§12.8` → `§12.9` → `§12.10` → `§12.11`（工业标定、螺旋阵、ROSI、Hilbert-SSB、NAH 与选型总表） | 建立“互谱矩阵 CSM → 常规脏图与 PSF → 对角去零 DR → DAMAS / DAMAS2 / CMF / CLEAN-SC / HR-CLEAN-SC 反卷积 → ROSI 旋转与超声外差 → NAH / SONAH / ESM”完整主线，掌握物理量纲与工程排障 |
| **第二轨 · `[★★ 进阶选读]`（首遍可跳过）** | `§12.4`（Sarradj 三维导向四式）、`§12.5`（扫描域 NNLS 与 KKT）、`§12.7`（DAMAS 与 CMF 等价性及 $\ell_1$ 预算）、`§12.8`（半正定性与 DR CLEAN-SC 不动点）、`§12.9`（轴向景深标度律）、`§12.11`（函数波束、SBL、神经声学成像与 DCASE 2026 SAID） | 深入理解数学等价性、三维深度拉偏、对角去零内层不动点迭代、曲面全息正则化与 2024–2026 神经语义成像前沿 |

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

#### Welch 单边谱与非相干源假设

宽带录音对每帧 $N$ 点加实窗 $v[n]$（窗能量 $U=\sum_{n=0}^{N-1}v[n]^2$）做未归一化 FFT 得 $\vec X[k,\ell]$，在单边频格 $0\le k\le \lfloor N/2\rfloor$ 上定义单边互功率谱密度 $\mathbf S[k]$（单位 $\mathrm{Pa}^2/\mathrm{Hz}$）与单频格均方功率矩阵 $\mathbf R_{\mathrm{bin}}[k]$（单位 $\mathrm{Pa}^2$）：

$$\begin{aligned}
\hat{\mathbf R}_X[k]
&=\frac{1}{L}\sum_{\ell=1}^{L}\vec X[k,\ell]\vec X[k,\ell]^H,\\
\mathbf S[k]&=\frac{\varepsilon_k}{f_s U}\hat{\mathbf R}_X[k],\\
\mathbf R_{\mathrm{bin}}[k]&=\mathbf S[k]\Delta f,\qquad
\Delta f=\frac{f_s}{N}.
\end{aligned}\tag{12-5}$$

式中单边折叠因子 $\varepsilon_k$ 在内部正频点（$1\le k < N/2$）取 $2$ 以合拢对称负频能量，在直流（$k=0$）和偶数 $N$ 的 Nyquist 端点（$k=N/2$）取 $1$（核验见 [E12-11](#e12-11)）。由离散 Parseval 定理，对全部单边频格对角元求和，精确还原时域**窗平方加权均方值**，采用 $50\%$～$75\%$ 重叠可避免非平稳瞬态落入窗端零值死区。

##### 单边 CSM 的 Parseval 能量精确校准与双口径换算

工程核算声压级时，必须区分**单频格均方功率矩阵**与**互功率谱密度**两套量纲：

- **均方声压 CSM（$\mathrm{Pa}^2$）**：将 $\Delta f=f_s/N$ 代入式(12-5)，系数化为 $\frac{\varepsilon_k}{L N U}$，对所有单边频格 $0\le k\le \lfloor N/2\rfloor$ 求和即可得到时域均方声压 $\sum_k R_{\mathrm{bin},mm}[k] = \hat P_{\mathrm{rms},m}^2$。若代码误将直流或 Nyquist 端点同样乘以 $2$，端点功率会直接翻倍，导致宽带总能量偏高。
- **互功率谱密度 PSD（$\mathrm{Pa}^2/\mathrm{Hz}$）**：系数为 $\frac{\varepsilon_k}{L f_s U}$，在跨频带积分时必须再乘频率步长 $\Delta f$ 才可还原 $\mathrm{Pa}^2$。
- **实测能量闭合精度**：采用 $50\%$ 重叠周期 Hann 窗并严格遵循端点因子 $\varepsilon_k$，单边 CSM 全频对角求和与时域均方功率之间的 Parseval 闭合偏差可控制在约 $0.0019\,\mathrm{dB}$ 以内（残余仅来自有限窗边截断与 16 位 PCM 读回舍入，参见[E12-08](#e12-08)与[E12-11](#e12-11)）。

把式(12-1)代入总体二阶矩，在源与底噪二阶正交（$\mathbb{E}[\vec s\vec v^H]=\mathbf 0$）时得 $\mathbf R = \mathbf A\mathbf R_{ss}\mathbf A^H + \mathbf R_{nn}$。标准 DAMAS 与基础 CMF 进一步引入**非相干源假设**：不同格点的声源互不相干（$j\ne h$ 时 $\mathbb{E}[s_j s_h^*]=0$），使源协方差退化为实非负对角阵 $\mathbf R_{ss}=\operatorname{diag}(q_1,\ldots,q_J)$，观测 CSM 分解为各格秩一模板的非负线性叠加：

$$\begin{aligned}
\mathbf R&=\sum_{j=1}^{J}q_j\vec a_j\vec a_j^H+\mathbf R_{nn},\\
q_j&=\mathbb{E}[|s_j|^2]\ge 0.
\end{aligned}\tag{12-6}$$

这里需要注意一个常见直觉误区：**时域正交不等于频域不相干**。同频余弦与正弦波整周期实内积为零，但其单频复互谱为纯虚非零值（$100\%$ 相干），硬套非相干反演会解出负源强（见 [E12-03](#e12-03)）。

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

需要注意，DAMAS 固定点并不等同于扫描域 NNLS 最优解：取 $\vec b=[1,0]^\top$，DAMAS 停在 $[1,0]^\top$（扫描残差 $1/16$），而扫描域 NNLS 略微调小 $q_1$ 停在 $[16/17,0]^\top$（扫描残差 $1/17$）；§12.7 将揭示 DAMAS 真正对应的凸目标。图 165 将 DAMAS 逐轮收敛与下一节 §12.6 将正式推导的对角去零（DR）负旁瓣现象并排展示。

![图165：DAMAS 非负反卷积收敛过程与对角去零产生负旁瓣的物理机制](../figures/fig165_damas_convergence_dr_lobes.png)

读图 165 对照两类核心机理：

- **子图 (a) DAMAS 非负反卷积迭代收敛**：灰色虚线为 **DAS 脏图（输入观测）**，呈现胖主瓣与旁瓣；跑至 **DAMAS 10 轮**（橙点划线）主峰已大幅收窄；跑至 **DAMAS 200 轮**（绿实线）旁瓣清零，双峰精准命中蓝点标出的真实源强。
- **子图 (b) 对角去零（DR）负旁瓣成因（详推见 §12.6）**：蓝虚线为含自噪底的完整 CSM 扫描，处处非负；红实线将 CSM 主对角清零后矩阵失去半正定性，抬升主峰对比度的同时，旁瓣区二次型跌破零线（淡红阴影区）。

##### 快速移不变反卷积：DAMAS2 与 FFT-NNLS（$O(J\log J)$ 加速）

- **物理直觉与计算瓶颈**：在 $64\times 64$ 网格（$J=4096$）上，稠密矩阵 $\mathbf P\in\mathbb R^{J\times J}$ 含 $1.68\times 10^7$ 个浮点数（FP64 占 $134\,\mathrm{MB}$），每轮 DAMAS 耗 $O(J^2)$ 乘加，500 轮需数十秒。当扫描平面距阵列较远（$z\gg D$）且视场半角较小时，点扩散函数近似满足**空间平移不变性** $P(\vec p_i,\vec p_j)\approx \tilde P(\vec p_i-\vec p_j)$：只需算一次网格中心参考核 $\tilde{\mathbf P}$，矩阵-向量乘 $\mathbf P\vec q$ 就退化为二维线性卷积，零填充至 $(2N_y)\times(2N_x)$ 后经 2D-FFT 在 $O(J\log J)$ 内完成。
- **零跳步迭代公式**：Dougherty (2005) 提出的 **DAMAS2** 在二维网格 $\mathbf Q^{(t)}\in\mathbb R_+^{N_y\times N_x}$ 上引入阻尼因子 $\alpha = \sum_{u,v}\tilde P(u,v)$ 以保证频域迭代收缩稳定，按式下更新脏图 $\mathbf B$：

$$\mathbf Q^{(t+1)}=\max\!\left(\mathbf 0,\;\mathbf Q^{(t)}+\frac{1}{\alpha}\Big(\mathbf B-\mathcal F_{2\mathrm D}^{-1}\big\{\mathcal F_{2\mathrm D}\{\tilde{\mathbf P}\}\odot\mathcal F_{2\mathrm D}\{\mathbf Q^{(t)}\}\big\}\Big)\right),\qquad \alpha=\sum_{u,v}\tilde P(u,v).$$

在此基础上，Ehrenfried 与 Koop (2007) 提出的 **FFT-NNLS** 同样用 2D-FFT 计算精确扫描残差梯度 $\nabla\mathcal J(\mathbf Q)=\tilde{\mathbf P}_{\mathrm{flip}}*(\tilde{\mathbf P}*\mathbf Q-\mathbf B)$（$\tilde{\mathbf P}_{\mathrm{flip}}$ 为参考核空间翻转），再结合非负投影共轭梯度或精确线搜索求解 $\min_{\mathbf Q\ge 0}\|\tilde{\mathbf P}*\mathbf Q-\mathbf B\|_F^2$，收敛速度比 DAMAS2 再快 $3$～$10$ 倍。
- **极简手算与可运行伪代码**：设中心 $3\times 3$ 归一化 PSF 中心值为 $1.0$、四邻域各 $0.25$（总和 $\alpha=2.0$），脏图中心为 $1.0$。从 $\mathbf Q^{(0)}=\mathbf 0$ 起步，首步更新中心值 $Q^{(1)}=0 + (1.0-0)/2.0 = 0.50$；阻尼系数 $\alpha$ 避免全步长加回引发相邻像素高频振荡。完整纯 NumPy 实现如下：

```python
def damas2_fft(B_map, psf_center, n_iter=200):
    Ny, Nx = B_map.shape
    Py, Px = 2 * Ny, 2 * Nx
    psf_pad = np.zeros((Py, Px), dtype=np.float64)
    psf_pad[:Ny, :Nx] = psf_center
    psf_pad = np.roll(np.roll(psf_pad, -(Ny // 2), axis=0), -(Nx // 2), axis=1)
    H_psf = np.fft.rfft2(psf_pad)
    alpha = max(float(np.sum(psf_center)), 1e-12)
    Q = np.zeros((Ny, Nx), dtype=np.float64)
    for _ in range(n_iter):
        Q_pad = np.zeros((Py, Px), dtype=np.float64)
        Q_pad[:Ny, :Nx] = Q
        conv = np.fft.irfft2(H_psf * np.fft.rfft2(Q_pad), s=(Py, Px))[:Ny, :Nx]
        Q = np.maximum(0.0, Q + (B_map - conv) / alpha)
    return Q
```

- **失效边界**：当边缘入射角超过 $25^\circ$～$30^\circ$ 或测距 $z/D < 1.5$ 进入近场时，实测 PSF 在视场边缘明显拉宽并发生透视畸变，移不变假设破裂，会引发边缘源定位漂移与声压级低估，此时应退回标准 DAMAS、分块 PSF 或下一节的 CLEAN-SC。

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

等幅远场下式(12-16)精确退化为 $M/(M-1)$；但一旦近场通道幅度不等——如双麦 $\vec a=[1,2]^\top$（见 [E12-06](#e12-06) 与图 64(b)）——主对角能量占比高达 $(1^4+2^4)/(1^2+2^2)^2 = 17/25 = 68\%$，直接 DR 后读数暴跌至 $0.32$，硬套远场双麦因子 $2$ 只能拉回 $0.64$（仍低估 $36\%$），必须乘精确因子 $\gamma = 25/(25-17) = 25/8$ 才精确恢复 $1.00$。配合 §12.3 的单边 Parseval 归一化与式(12-16)精确补偿，单极子参考点声压级可保持无偏。注意：对角去零无法消除跨通道相关的背景噪声（如大尺度湍流或混响），且 DR 扫描图必须与 DR PSF（或在 §12.7 去对角 CMF、§12.8 DR CLEAN-SC 中同步置零对角）成对配套。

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

**纯 NumPy 完整核心微代码（CSM → 可选 DR → DAS 脏图 → 完整 / DR 双分支 CLEAN-SC）**：下方代码完整覆盖完整 CSM 闭式剥离与去对角 DR 内层不动点迭代（含阻尼松弛与残差 Frobenius 范数单调停机，默认按式(12-10)双源运行）：

```python
import numpy as np

def imaging_core(X, A, n_iter=10, phi=0.8, use_dr=False):
    # X: (M, L) 单频多帧 STFT 观测; A: (M, J) 候选格传播字典
    R = (X @ X.conj().T) / X.shape[1]                          # 1. Welch 互谱矩阵 CSM
    a2 = np.abs(A) ** 2
    norm2 = np.sum(a2, axis=0)
    W = A / norm2[None, :]                                     # 2. 单位匹配权重 w_i = a_i / ||a_i||^2
    if use_dr:                                                 # 3. 对角去零与精确补偿因子 (式12-16)
        D = R - np.diag(np.diag(R))
        gamma = (norm2 ** 2) / np.maximum(norm2 ** 2 - np.sum(a2 ** 2, axis=0), 1e-18)
    else:
        D = R.copy()
        gamma = np.ones(A.shape[1], dtype=np.float64)
    dirty = np.real(np.einsum("mi,mn,ni->i", W.conj(), D, W)) * gamma
    clean = np.zeros(A.shape[1], dtype=np.float64)
    prev_fro = float(np.linalg.norm(D, "fro"))
    for _ in range(n_iter):                                    # 4. CLEAN-SC 逐轮相干剥离
        b = np.real(np.einsum("mi,mn,ni->i", W.conj(), D, W)) * gamma
        p = int(np.argmax(b)); B = float(b[p])
        if B <= 1e-12:
            break
        w_p = W[:, p]
        if not use_dr:
            h = (D @ w_p) / B                                  # 完整 CSM 闭式列向量 (式12-25)
            strip = phi * B * np.outer(h, h.conj())
        else:
            w_dr = np.sqrt(gamma[p]) * w_p
            Dw = (D @ w_dr) / B
            h = A[:, p] / np.sqrt(norm2[p])
            for _inner in range(30):                           # DR 内层不动点迭代 (式12-27)
                h_d = np.abs(h) ** 2
                den = np.sqrt(max(1.0 + float(np.real(np.sum((np.abs(w_dr) ** 2) * h_d))), 1e-18))
                h_new = (Dw + h_d * w_dr) / den
                if np.linalg.norm(h_new - h) < 1e-6 * max(np.linalg.norm(h), 1e-12):
                    h = h_new; break
                h = 0.5 * h + 0.5 * h_new
            strip = phi * B * (np.outer(h, h.conj()) - np.diag(np.abs(h) ** 2))
        D_next = D - strip
        cur_fro = float(np.linalg.norm(D_next, "fro"))
        if cur_fro >= prev_fro:
            break
        D, prev_fro = D_next, cur_fro
        clean[p] += phi * B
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

但若先做了对角去零，**不宜把 $\mathbf D_{\mathrm{trim}}$ 直接代入式(12-25)**。因为主对角清零挖掉了主导源自身通道自功率，待剥离的去对角秩一矩阵为 $\mathbf G_{\mathrm{sc,DR}}=B(\vec h\vec h^H-\mathbf D_{\vec h})$（其中 $\mathbf D_{\vec h}=\operatorname{diag}(|h_1|^2,\ldots,|h_M|^2)$）。记吸收了式(12-16)补偿因子的权重 $\vec w_{\mathrm{DR},p}=\sqrt{\gamma_p}\,\vec w_p$，令剥离矩阵与 $\vec w_{\mathrm{DR},p}$ 的乘积匹配残差列响应：

$$B(\vec h\vec h^H - \mathbf D_{\vec h})\vec w_{\mathrm{DR},p} = \mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}.$$

令标量 $\mu_p = \vec h^H\vec w_{\mathrm{DR},p}$，移项得 $\mu_p\vec h = \mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}/B + \mathbf D_{\vec h}\vec w_{\mathrm{DR},p}$。两边左乘 $\vec w_{\mathrm{DR},p}^H$ 并代入主峰条件 $\vec w_{\mathrm{DR},p}^H\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p} = B$，可得 $|\mu_p|^2 = 1 + \vec w_{\mathrm{DR},p}^H\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}$。取正实根固定相位基准，即推出 Sijtsma 的内层不动点迭代式：

$$\vec h=
\frac{\mathbf D_{\mathrm{trim}}\vec w_{\mathrm{DR},p}/B+\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}
{\sqrt{1+\vec w_{\mathrm{DR},p}^H\mathbf D_{\vec h}\vec w_{\mathrm{DR},p}}}.
\tag{12-27}$$

工程实现通常仅需 $5$～$20$ 次内层迭代即可收敛（辅以 $0.5$ 阻尼防振荡）。因对角去零后矩阵不定，DR CLEAN-SC 不再享有式(12-26)的半正定保证，须监控残差矩阵 Frobenius 范数并在 $B\le 0$ 或残差回升时立即停机。

##### 超瑞利重定位：HR-CLEAN-SC 突破瑞利极限

- **物理瓶颈**：当两个非相干声源间距小于瑞利分辨率（$\Delta x < 1.22\lambda z/D$）时，常规脏图将两峰融成单个宽峰，峰顶 $p$ 落在两源中点。标准 CLEAN-SC 会把全部剥离锚定在错误中点，将两源能量混作一团。
- **主瓣内偏心重定位机制**：[Sijtsma 与 Snellen (2016)](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2016/papers/BeBeC-2016-S1.pdf) 与 [Luesutthiviboon 等 (2019)](https://doi.org/10.1177/1475472X19852938) 提出的 **HR-CLEAN-SC** 不再盲信脏图主峰 $p$，而是在当前主瓣 $-3\,\mathrm{dB}$ 候选格点集 $\mathcal M_k=\{j : b_j^{(k)}\ge \beta_{\mathrm{hr}} b_p^{(k)}\}$（典型 $\beta_{\mathrm{hr}}=0.5$）内回扫：对每个偏心试探格点 $j\in\mathcal M_k$，沿用其对应导向约束构造相干剥离分量 $\hat p_j\vec h_j\vec h_j^H$（DR 下取非对角部分），选取使残差矩阵 Frobenius 范数最小的重定位格点：

$$j^* = \arg\min_{j\in\mathcal M_k}\;\left\|\mathbf D^{(k-1)} - \hat p_j\big[\vec h_j\vec h_j^H\big]_{\mathrm{eff}}\right\|_F^2.$$

在间距仅 $0.6\times$ 瑞利宽度的双源测试（如 MIRACLE 64 麦螺旋阵）中，首轮重定位准确锚定偏心强源并剥除其真实相干旁瓣，次轮残差脏图中被遮挡的第二源随即显现为独立尖峰。
- **失效边界**：HR-CLEAN-SC 依赖低最高旁瓣级阵列且要求 $\mathrm{SNR}\ge 10\,\mathrm{dB}$；若信噪比过低，主瓣内残差寻优易受噪声涨落牵引而跳偏，且面对完全相干双源仍会将其并剥。

##### 四大反卷积与高分辨引擎数据流总览

```text
实测互谱矩阵 R_hat (单边 Parseval 归一化 + 可选对角去零 DR)
  ├──► [DAMAS / CMF]      理论 PSF 奇偶交替非负迭代 (等价无惩罚 CMF)
  ├──► [DAMAS2 / FFT]     近轴移不变 2D-FFT 卷积加速 O(J log J)
  ├──► [CLEAN-SC]         实测 CSM 相干列剥离 (DR 内层不动点抗失配)
  │      └──► [HR-CLEAN]  主瓣 -3 dB 候选集偏心重定位, 突破瑞利极限
  └──► [FB / OBF]         单次特征分解: R^{1/nu} 压旁瓣 / 主模态定位
```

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

##### 通道幅相标定与风洞对流格林函数

1. **通道幅相校准矩阵 $\mathbf K(f)$**：原始数字向量 $\vec d$ 经复数灵敏度与相位频响校准矩阵 $\mathbf K$ 映射至物理声压 $\vec x$，在统计窗内 $\mathbf K$ 恒定时可直接左右夹乘 CSM（中途发生极性翻转或量程切换须先逐快拍修正再平均）：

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

在 $M_a=0.2$ 下，顺风有效距离缩为 $L/1.2$、逆风拉长至 $L/0.8$（耗时长 $50\%$），不修正会把汽车后视镜噪声向下游拉偏约 $0.2\,\mathrm{m}$；开口喷流风洞还需叠加 **Amiet（1978）** 薄剪切层折射费马最短时间修正。

##### 旋转声源去多普勒（ROSI）与虚拟旋转阵（VRA）

- **物理直觉与多普勒畸变**：高速旋转的风机叶片或螺旋桨相对静止麦克风不断改变传播距离 $r_m(t)$，声波被周期性压缩或拉伸形成**多普勒频移**；若直接做静态频域 CSM 平均，单个缺陷叶尖的热点会被抹成整圈模糊光环。
- **ROSI 滞后发射时间非均匀重采样推导**：[Sijtsma、Oerlemans 与 Holthusen (2001)](https://doi.org/10.2514/6.2001-2167) 在随叶片旋转坐标系中追踪候选格点轨迹 $\vec p_s(t_e)$（由转速编码器脉冲插值求得转角 $\theta(t_e)$）。无来流时，发射时刻 $t_e$ 的声波抵达第 $m$ 麦的接收时刻满足滞后方程：

$$t_r = t_e + \frac{\|\vec r_m - \vec p_s(t_e)\|_2}{c}.\tag{12-35}$$

在弱均匀来流（$\vec M_0=\vec U/c,\;\|\vec M_0\|_2\ll 1$）下，记传播向量 $\vec d_m(t_e)=\vec r_m-\vec p_s(t_e)$、对流有效距离 $R_m(t_e)=\sqrt{(\vec M_0\cdot\vec d_m)^2+(1-\|\vec M_0\|_2^2)\|\vec d_m\|_2^2}$ 及径向运动马赫数 $M_{r,m}(t_e)=\frac{\dot{\vec p}_s(t_e)\cdot\vec d_m(t_e)}{c\,\|\vec d_m(t_e)\|_2}$。在非均匀接收时刻 $t_r^{(m)}(t_e)$ 上对实测声压 $p_m(t)$ 做三次样条或加窗 Sinc 插值，时间轴自动伸缩消除多普勒频移，再补偿球面扩散与运动单极子多普勒幅值因子，并执行时域去对角功率积分：

$$\hat s_m(\vec p_s, t_e) = 4\pi R_m(t_e)\bigl(1 - M_{r,m}(t_e)\bigr)^2\, p_m\!\bigl(t_r^{(m)}(t_e)\bigr),$$

$$b_{\mathrm{ROSI}}(\vec p_s) = \frac{1}{T}\int_0^T\!\left[\left|\frac{1}{M}\sum_{m=1}^{M} w_m\hat s_m(\vec p_s,t_e)\right|^2 - \frac{1}{M^2}\sum_{m=1}^{M}|w_m\hat s_m(\vec p_s,t_e)|^2\right]\mathrm dt_e.$$

- **VRA 虚拟旋转阵互补方案**：ROSI 需对每个格点重复时域插值，算力大且难直接接入频域 DAMAS / CLEAN-SC。采用等角对称环形阵时，[Herold 与 Sarradj (2015)](https://doi.org/10.3397/1/376348) 提出的 **VRA（Virtual Rotating Array）** 在每一采样时刻 $t_n$ 沿圆周对静止阵声压做周期插值旋转 $\theta(t_n)$：

$$\tilde p_m(t_n) = \sum_{l=1}^{M} K_{\mathrm{circ}}\!\bigl(\phi_m + \theta(t_n) - \phi_l\bigr)\,p_l(t_n).$$

叶片在虚拟随转坐标系中立即变成绝对静止声源，可直接计算稳态 CSM 并无缝接入 CLEAN-SC 与 HR-CLEAN-SC（对应 [FAN-01 轴流风机真机基准](https://doi.org/10.5281/zenodo.15113105) 与 [Array Benchmark `b11`](https://doi.org/10.14279/depositonce-8460)）。
- **极简手算例与 ROSI 核心伪代码**：设轴流风机转速 $1800\,\mathrm{rpm}$（$\Omega=60\pi\,\mathrm{rad/s}$）、叶尖半径 $0.35\,\mathrm{m}$，则叶尖切向线速度为 $v_t=\Omega R\approx 66.0\,\mathrm{m/s}$、径向峰值马赫数 $M_r\approx 0.192$。当叶尖正迎向或背离阵列时，多普勒频移系数 $1/(1\mp M_r)$ 分别达到 $+23.8\%$ 与 $-16.1\%$，幅值放大因子 $(1\mp M_r)^{-2}$ 差异达 $2.18$ 倍，不经去多普勒重采样根本无法在单一频带聚焦叶尖。纯 NumPy 重采样骨架如下：

```python
def rosi_grid_power(p_mics, fs, r_mics, p_rot_fn, t_e, c=343.0):
    # p_mics: (M, N_t) 静止阵录音; p_rot_fn(t_e): (N_e, 3) 旋转格点轨迹
    M, N_t = p_mics.shape
    t_grid = np.arange(N_t) / fs
    p_s = p_rot_fn(t_e)                                        # (N_e, 3)
    v_s = np.gradient(p_s, t_e, axis=0)                        # 格点瞬时速度
    s_rec = np.zeros((M, len(t_e)), dtype=np.float64)
    for m in range(M):
        d_vec = r_mics[m][None, :] - p_s                       # (N_e, 3)
        dist = np.linalg.norm(d_vec, axis=1)
        m_r = np.sum(v_s * d_vec, axis=1) / np.maximum(c * dist, 1e-12)
        t_r = t_e + dist / c
        p_interp = np.interp(t_r, t_grid, p_mics[m], left=0.0, right=0.0)
        s_rec[m] = 4.0 * np.pi * dist * ((1.0 - m_r) ** 2) * p_interp
    sum_sq = np.mean(s_rec, axis=0) ** 2
    diag_sq = np.mean(s_rec ** 2, axis=0) / M
    return float(np.mean(sum_sq - diag_sq))
```

- **失效边界**：当叶尖径向速度逼近声速（$M_{r,m}\to 1$）时多普勒因子出现奇异性；转速编码器抖动会导致虚拟随转坐标系相位失锁；VRA 要求周向对称环阵，且阵元数过少时高阶旋转模态会发生圆周空间混叠。

![图254：声学成像四大反卷积引擎与 ROSI 旋转声源去多普勒总流程](../figures/fig254_imaging_deconv_and_rosi_flow.png)

图 254 将静态风洞声场的四类频域反卷积与函数波束支路，与旋转机械声源的 ROSI 时域重采样支路并排对照。两条链路分别对应稳态互谱反演与随动坐标系去多普勒重构，避免直接对高速叶片做静态 CSM 平均引发环状伪影。

##### Vogel 黄金角螺旋布阵与光学配准视差

在 $40\,\mathrm{kHz}$ 超声频段空气波长仅 $\lambda=8.58\,\mathrm{mm}$；若按规则 $8\times 8$ 矩形阵排布 $20\,\mathrm{cm}$ 孔径，阵元间距 $d\approx 28\,\mathrm{mm}>3\lambda$，空间谱会布满与主瓣等高的周期栅瓣。工业声学相机普遍采用**非冗余螺旋阵**打散共阵向量差集，包括 **Underbrink 多臂对数螺旋阵**（$N_a$ 条臂、等面积环带半径 $r_n=\sqrt{r_0^2+\frac{2n-1}{2N_m}(r_{\max}^2-r_0^2)}$ 与极角 $\theta_{a,n}=\frac{2\pi(a-1)}{N_a}+\frac{\ln(r_n/r_0)}{\tan\nu}$）与 **Vogel 黄金角向日葵螺旋阵**（Acoular 与 MIRACLE 标准）：

$$r_m = R_{\max}\left(\frac{m}{M}\right)^{H/2},\qquad \theta_m = \pi m(3 - \sqrt{5}) \approx m\cdot 137.508^\circ,\qquad m=1,\ldots,M.$$

其中 $H=1$ 为等面积排布，$H>1$ 向阵心加密压制高频旁瓣，$H<1$ 向外圈偏置收窄低频主瓣。例如在 $64$ 麦 $R_{\max}=0.25\,\mathrm{m}$ 阵列上（对应章首 `toy13`），将黄金角替换为周期 $4$ 辐条排布会使峰旁瓣比暴跌逾 $4\,\mathrm{dB}$。连续填充圆盘的横向瑞利尺度与针孔相机齐次像素投影分别为：

$$\Delta x \approx 1.22\,\frac{\lambda z}{D} = 1.22\,\frac{c\,z}{f D},\tag{12-36}$$

$$\tilde{\vec u}_{\mathrm{px}} \propto \mathbf K_{\mathrm{cam}}\,[\mathbf R_{\mathrm{cam}} \mid \vec t_{\mathrm{cam}}]\,\tilde{\vec p}_j.\tag{12-37}$$

若镜头相对阵心偏置基线 $b_{\mathrm{cam}}$ 且扫描面深度 $\hat z$ 设错，光学叠加斑点会产生视差偏移 $\Delta x_{\mathrm{par}} = b_{\mathrm{cam}}|1 - z/\hat z|$，现场应优先选用阵心同轴镜头并配合激光测距。图 166 将螺旋阵、剪切层折射、光学视差与函数波束收在一张全景图中。

![图166：工业声学成像物理全景：黄金角螺旋阵、风洞剪切层折射、光学视差与函数波束形成](../figures/fig166_spiral_shear_parallax_funcbf.png)

##### 40 kHz 超声检漏与 Hilbert-SSB 单边带外差听诊

- **物理直觉与 DSB 混频陷阱**：工厂压缩空气微漏能量集中于 $35$～$45\,\mathrm{kHz}$，高压局放产生带 $100/120\,\mathrm{Hz}$ 工频包络的 $30$～$80\,\mathrm{kHz}$ 脉冲串；此频段须在式(12-2)中补入大气声吸收因子 $10^{-\alpha_{\mathrm{air}}(f)r_{mj}/20}$（$40$～$100\,\mathrm{kHz}$ 达 $1$～$3\,\mathrm{dB/m}$）。波束聚焦热点得到单路高速流 $y_{\mathrm{bf}}[n]$（$f_s\ge 192\,\mathrm{kHz}$）并带通至 $[f_L,f_H]$ 得 $y_{\mathrm{bp}}[n]$ 后，若直接乘实余弦 $2\cos(2\pi f_{\mathrm{lo}}t)$（**DSB 双边带外差**），其频谱分裂为上下两份平移拷贝：

$$Y_{\mathrm{dsb}}(f) = Y_{\mathrm{bp}}(f - f_{\mathrm{lo}}) + Y_{\mathrm{bp}}(f + f_{\mathrm{lo}}).$$

当本振落在通带中央（例如 $f_{\mathrm{lo}}=40\,\mathrm{kHz}$）时，可听 $2\,\mathrm{kHz}$ 处同时叠入原始上边带 $+42\,\mathrm{kHz}$ 与负频移来的下边带共轭 $Y_{\mathrm{bp}}^* (+38\,\mathrm{kHz})$，造成镜像混叠并毁坏局放周期包络。
- **Hilbert-SSB 解析信号无混叠推导**：先经希尔伯特变换 $\mathcal H\{\cdot\}$ 构造只含正频率的**解析信号** $z(t)$，再令本振低于通带下沿（$f_{\mathrm{lo}} < f_L$）乘复指数 $e^{-\mathrm j 2\pi f_{\mathrm{lo}}t}$ 取实部：

$$z(t) = y_{\mathrm{bp}}(t) + \mathrm{j}\mathcal H\{y_{\mathrm{bp}}(t)\},\qquad y_{\mathrm{ssb}}(t) = \operatorname{Re}\!\left\{z(t)\,e^{-\mathrm{j}2\pi f_{\mathrm{lo}}t}\right\}.$$

由于 $Z(f)$ 在负频区恒为零，整个正频带 $[f_L,f_H]$ 完整无折叠地平移至可听区 $[f_L-f_{\mathrm{lo}},\,f_H-f_{\mathrm{lo}}]$。
- **工业 40 kHz 手算例与 G13 听诊回扣**：设压电/气漏窄带聚焦流覆盖 $[38.5,\,42.5]\,\mathrm{kHz}$（中心 $40.0\,\mathrm{kHz}$），选取 $f_{\mathrm{lo}}=38.0\,\mathrm{kHz}$：主频 $40.0\,\mathrm{kHz}$ 精准搬移至 **$2.0\,\mathrm{kHz}$**，整段无折叠落入人耳最敏感的 $[0.5,\,4.5]\,\mathrm{kHz}$ 可听带，经 $5\,\mathrm{kHz}$ 低通抽取至 $24\,\mathrm{kHz}$ 即可清晰分辨气漏嘶声与 $100\,\mathrm{Hz}$ 局放节律（对应 [Wang 等 2025](https://doi.org/10.3390/s25103190) 实测 1 m 处检出 $24\,\mathrm{mL/min}$ 微漏、定位误差 $0.68\,\mathrm{cm}$）。同一原理在章首真实听诊 **G13-3** 中将 Pyramic 聚焦的 $3.2$～$7.2\,\mathrm{kHz}$ 频段以 $f_{\mathrm{lo}}=2.8\,\mathrm{kHz}$ 无混叠下移至 $0.4$～$4.4\,\mathrm{kHz}$。
- **块级纯 NumPy 伪代码与工业硬件全链路框图**：

```python
def ultrasonic_hilbert_ssb(y_bf, fs=192000.0, f_low=38500.0, f_high=42500.0,
                           f_lo=38000.0, fs_out=24000.0):
    N = len(y_bf)
    Y = np.fft.fft(y_bf)
    freqs = np.fft.fftfreq(N, d=1.0 / fs)
    Z = np.zeros_like(Y)
    mask = (freqs >= f_low) & (freqs <= f_high)
    Z[mask] = 2.0 * Y[mask]                                    # 仅留正频带 = 带通 + Hilbert 解析信号
    z_t = np.fft.ifft(Z)
    t = np.arange(N, dtype=np.float64) / fs
    y_ssb = np.real(z_t * np.exp(-1j * 2.0 * np.pi * f_lo * t))
    return y_ssb[::int(round(fs / fs_out))]                    # 实时流式版须改重叠保留与抗混叠低通
```

```text
64-128 麦螺旋阵 (Vogel/Underbrink, 低偏斜星型 PDM 时钟 < 5 ns)
  │
  ▼  [SoC-FPGA PL 硬件逻辑: 并行抽取 fs=192-250 kHz + STFT + CSM]
  ├──► [PS 热力图支路]  去对角 DR → CLEAN-SC / FB → 透视投影 25-60 fps
  └──► [超声听诊支路]  热点波束聚焦 y_bf → 带通 [38.5, 42.5] kHz
         ──► Hilbert 解析信号 z(t) → 乘 exp(-j2π f_lo t) 去镜像混叠
         ──► 取实部 + 抗混叠抽取至 24/48 kHz ──► 耳机无折叠可听化
```

- **失效边界**：整段 FFT 在流式监听中会产生块边爆音，工程须改用重叠保留（Overlap-Save）分块 FFT 或奇数阶线性相位 FIR 希尔伯特滤波器（直通支路补齐 $(L_{\mathrm{hilb}}-1)/2$ 采样群延迟）；车间强变频器电磁干扰若串入未屏蔽 PDM 时钟线会在声图正中央造出共模假亮斑，且 IP67 防油膜沾污会在 $40\,\mathrm{kHz}$ 引入 $3$～$8\,\mathrm{dB}$ 衰减，需开机超声参考源原位自检。

![图255：40 kHz 超声检漏与 Hilbert-SSB 单边带外差下变频听诊流程](../figures/fig255_ultrasonic_hilbert_ssb_flow.png)

图 255 对比了常规实本振双边带混频与希尔伯特解析单边带下变频在 $40\,\mathrm{kHz}$ 超声听诊中的频谱差异。实混频会将 $36\,\mathrm{kHz}$ 邻频干扰与 $40\,\mathrm{kHz}$ 目标同时折入 $2\,\mathrm{kHz}$，而 Hilbert-SSB 仅平移正频解析信号并滤除镜像混叠。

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

##### 近场声全息正则化与曲面拓展：Veronesi–Maynard 窗、SONAH 与等效源法（ESM）

- **欧拉法向振速重建与 $k$-空间低通正则化**：在全书前向时间傅里叶核 $e^{-\mathrm j\omega t}$（逆变换时谐因子 $e^{+\mathrm j\omega t}$）下，线性欧拉方程 $\mathrm j\omega\rho_0 v_z = -\partial p/\partial z$ 对沿 $+z$ 传播的角谱 $P(z)\propto e^{-\mathrm j k_z z}$ 给出表面声压与法向振速联合逆传播公式；为遏制倏逝区 $e^{+\sqrt{k_\parallel^2-\kappa^2}\Delta z}$ 对热噪声的指数放大，施加 Veronesi–Maynard $k$-空间指数低通窗 $W_k(k_\parallel)$（截止波数 $k_c$ 由测量动态范围定出 $\sqrt{k_c^2-\kappa^2}\Delta z \approx \ln(\mathrm{SNR}_{\mathrm{amp}})$）：

$$\begin{aligned}
\hat P(k_x,k_y,z_s) &= W_k(k_\parallel)\,e^{+\mathrm j k_z \Delta z}\,P(k_x,k_y,z_h),\qquad
\hat V_z(k_x,k_y,z_s) = \frac{k_z}{\rho_0 c\,\kappa}\,\hat P(k_x,k_y,z_s),\\
W_k(k_\parallel) &= \begin{cases}
1 - \frac{1}{2}e^{-(1 - k_\parallel/k_c)/\alpha_k}, & k_\parallel \le k_c,\\
\frac{1}{2}e^{(1 - k_\parallel/k_c)/\alpha_k}, & k_\parallel > k_c.
\end{cases}
\end{aligned}\tag{12-40}$$

- **克服有限孔径卷绕（SONAH）与任意三维曲面（ESM）**：传统 2D-FFT NAH 要求测量孔径比声源大至少 $2$ 倍，否则周期延拓引发边缘截断伪影。**统计最优近场声全息（SONAH）**直接在空间域用包含传播波与倏逝波的基本波矩阵 $\mathbf A_h$（全息面）与 $\mathbf A_s$（重建面）求解 Tikhonov 逆问题：

$$\hat{\vec p}_s = \mathbf A_s\mathbf A_h^H\!\left(\mathbf A_h\mathbf A_h^H + \varepsilon_{\mathrm{dl}}\mathbf I\right)^{-1}\vec p_h.\tag{12-41}$$

正则参数 $\varepsilon_{\mathrm{dl}}$ 可由广义交叉验证（GCV）或 **Morozov 偏差原则**（令数据残差能量匹配测量噪底 $\|\mathbf A_h\hat{\vec c}-\vec p_h\|_2^2 \approx M\sigma_v^2$）自动定出。面对发动机缸体、弧形机壳等非平面辐射体，**等效源法（ESM）**在真实表面内侧回缩距离 $\delta_{\mathrm{ret}}\approx(0.5$～$1.5)d$ 处布置 $N_{\mathrm{eq}}$ 个虚拟单极子等效源 $\vec q_{\mathrm{eq}}$，按自由场格林矩阵 $\mathbf G_h$ 反演等效源强后正演任意曲面声压、法向振速与表面有功声强：

$$\hat{\vec q}_{\mathrm{eq}} = \left(\mathbf G_h^H\mathbf G_h + \varepsilon_{\mathrm{dl}}\mathbf I\right)^{-1}\mathbf G_h^H\vec p_h,\qquad \hat{\vec p}_s = \mathbf G_s\hat{\vec q}_{\mathrm{eq}},\qquad \vec I_n = \frac{1}{2}\operatorname{Re}\!\left(\hat{\vec p}_s\odot\hat{\vec v}_n^*\right).\tag{12-42}$$

- **可运行纯 NumPy 2D-FFT NAH 正则反演微代码**：

```python
def nah_backprop_2d(p_holo, dx, dy, dz, f_hz, kc_ratio=1.6, alpha_k=0.2, c=343.0, rho0=1.21):
    # p_holo: (Ny, Nx) 全息面复声压; dz > 0 为测量面到源面距离
    Ny, Nx = p_holo.shape
    kappa = 2.0 * np.pi * f_hz / c
    kx = 2.0 * np.pi * np.fft.fftfreq(Nx, d=dx)
    ky = 2.0 * np.pi * np.fft.fftfreq(Ny, d=dy)
    KX, KY = np.meshgrid(kx, ky)
    kr = np.hypot(KX, KY)
    kz = np.where(kr <= kappa, np.sqrt(np.maximum(kappa**2 - kr**2, 0.0)),
                  -1j * np.sqrt(np.maximum(kr**2 - kappa**2, 0.0)))
    kc = kc_ratio * kappa
    Wk = np.where(kr <= kc, 1.0 - 0.5 * np.exp(-(1.0 - kr / kc) / alpha_k),
                  0.5 * np.exp((1.0 - kr / kc) / alpha_k))
    P_h = np.fft.fft2(p_holo)
    P_s = Wk * np.exp(1j * kz * dz) * P_h
    V_s = (kz / (rho0 * c * kappa)) * P_s
    return np.fft.ifft2(P_s), np.fft.ifft2(V_s)
```

- **失效边界**：ESM 回缩距离 $\delta_{\mathrm{ret}}$ 过小导致格林矩阵奇异、过大则条件数剧增；若测距 $\Delta z\ge\lambda/2$，无论 NAH、SONAH 还是 ESM 均因倏逝波淹没于热噪而退回半波长衍射极限。

##### 2024–2026 前沿：稀疏贝叶斯（SBL）、神经声学成像与 DCASE 2026 语义成像（SAID）

1. **稀疏贝叶斯学习（SBL）**：经典 CMF 需人工设定 $\ell_1$ 总能量预算 $\Lambda$（式(12-24)）。**SBL** 为每格源复系数赋予零均值独立高斯先验 $s_{j,\ell}\sim\mathcal{CN}(0,\gamma_j)$，将网格方差向量 $\vec\gamma=[\gamma_1,\ldots,\gamma_J]^\top\ge \vec 0$ 视为超参数；在观测协方差模型 $\boldsymbol\Sigma_x(\vec\gamma)=\mathbf A\operatorname{diag}(\vec\gamma)\mathbf A^H+\sigma_v^2\mathbf I$ 下最大化跨 $L$ 快拍的对数边缘似然（II 型最大似然证据）：

$$\max_{\vec\gamma\ge\vec 0,\;\sigma_v^2>0}\; -L\left(\ln\det\boldsymbol\Sigma_x(\vec\gamma) + \operatorname{tr}\!\bigl(\boldsymbol\Sigma_x(\vec\gamma)^{-1}\hat{\mathbf R}\bigr)\right).\tag{12-43}$$

对数行列式项充当自适应奥卡姆剃刀，迭代过程中自动把冗余格点的 $\gamma_j$ 压至零，免人工调稀疏阈值并天然给出源强后验不确定性；其主要代价为矩阵求逆开销随 $M$ 呈 $O(M^3)$ 增长。

2. **神经声学成像四大演进路线**：物理反卷积迭代耗时且受限于离散网格与理想自由场假设，近年形成按物理约束递减的四类神经成像方案：

| 前沿模型与出处 | 核心机制 | 关键优势 | 工业部署红线与失效边界 |
|---|---|---|---|
| **DAMAS-FISTA-Net**（[Liang 等 2023](https://arxiv.org/abs/2306.10772)，`arXiv:2306.10772`） | 把 500～5000 步物理反演展开为 8～15 层可微网络，保留精确物理 PSF $\mathbf P$ 与可学习近端 CNN | 参数极小（数万至数十万）、毫秒级推理；换阵仅替换输入 $\mathbf P$ 即可零重训泛化 | 与标准 DAMAS 同源，强剪切层折射或散射失配时不如 CLEAN-SC 稳健 |
| **Grid-Free Transformer**（[Kujawski & Sarradj 2022](https://doi.org/10.1121/10.0015005) / BeBeC 2024）与 **PCA+Hungarian**（[Wu 等 2025](https://doi.org/10.1121/10.0036694)） | 将 CSM 逐通道切分为 Token，借 DETR 集合查询与匈牙利匹配直接输出连续坐标 $(x_k,y_k)$ 与绝对 $\mathrm{Pa}^2$ 源强；[AcouPipe](https://doi.org/10.1007/s11042-023-16947-w) 在线动态仿真训练 | 彻底消除离散网格分摊误差；单次前向满足 25～60 fps 实时刷新 | 纯单极子自由场合成训练面临 Sim-to-Real 域偏移；固定查询槽位易在连续分布线源处饱和 |
| **条件扩散成像**（[Jia 等 2026](https://doi.org/10.1121/10.0042815)）与 **阵型无关 MPNN/GNN**（Zaid, Kujawski & Sarradj, *Forum Acusticum* 2026） | 扩散模型以脏图/CSM 为条件迭代去噪并量化像素方差；MPNN 将无量纲波数-位移 $\kappa(\vec r_m-\vec r_n)$ 编入图边特征 | 扩散模型克服 MSE 均值模糊；MPNN 实现频率与阵型双不变，坏损 10% 阵元仍可直接推理 | 扩散存在假漏点幻觉与绝对声压级漂移风险（工业计量验收仍需物理校准）；完全图边数 $O(M^2)$ 随通道数膨胀 |
| **语义声学成像 SAID**（[Wang 等 2026](https://arxiv.org/abs/2609.31492)，`arXiv:2609.31492`，DCASE 2026 冠军） | `Audio2Sph + Sph2Imaging` 两阶段架构：4 麦空间音频经无类标声场自监督预训练，再于 [STAIRS26](https://doi.org/10.5281/zenodo.18171005)（32 麦 Eigenmike 近端梯度真值图）微调 | 从 4 麦超分辨重建 10 FPS $360^\circ\times 180^\circ$ 语义辐射热图（13 类事件 + 多边形掩码），正式打通第 4 章 SELD 与声学成像 | 4 麦到 32 麦属严重欠定反问题，DCASE 2026 Task 3 Track A 官方评估 Macro mAP `0.1080`、Macro Pearson $r$ `0.3962`，强混响下仍处早期爬坡期 |

![图285：DAMAS-FISTA-Net 物理展开反卷积与 DCASE 2026 冠军 SAID 语义成像架构](../figures/fig285_damas_fistanet_and_said_arch.png)

图 285 对比了神经声学成像的两条代表性路线，基于 Liang 等（2023，`arXiv:2306.10772`）与 Wang 等（2026，`arXiv:2609.31492`）对应论文独立重绘。子图 (a) 保留精确物理 PSF 并将反卷积展开为 8–15 层近端网络；子图 (b) 经 `Audio2Sph` 与 `Sph2Imaging` 输出 10 FPS 全景语义热图。

下方纯文本架构图概括了 DCASE 2026 **SAID**（代码库 [IN03X/SAID](https://github.com/IN03X/SAID)）的两阶段张量流：

```text
输入: 4 通道低通道空间音频 (对齐 10 FPS 时间步, 源自 STAIRS26 子集)
  │
  ▼  [Stage 1: Audio2Sph 球面声场编码器]
     无类标自监督预训练: 映射为球面全景特征 [B, C_sph, T, H_el, W_az]
  │
  ▼  [Stage 2: Sph2Imaging 语义成像解码器]
     STAIRS26 32 麦 Eigenmike 近端梯度真值微调 (1 deg/pixel)
  │
  ▼  输出: 10 FPS × 360°×180° 稠密语义辐射图 (13 类事件 + 多边形掩码)
```

![图294：DCASE 2026 Task 3 冠军 SAID 语义声学成像官方总架构原图](../figures/fig294_paper_said_architecture.png)

图 294 展示了 SAID 官方两阶段完整架构：子图 (a) `Audio2Sph` 经 ConvNeXt 与球面交叉注意力提取全景特征，子图 (b) `Sph2Imaging` 融合多尺度可变形注意力、PaSST 语义特征与 9 层掩码解码器输出标注热图。原图署名：SAID Authors, `arXiv:2609.31492`, CC BY 4.0。

##### 工业权威开源基准矩阵：MIRACLE 64 麦与 BTU/DLR/NASA Array Benchmark（B1–B12）

评估声学成像算法在真实散射、风洞剪切层与旋转叶片下的定量精度，建议优先采用以下公开基准而非单一无噪合成点源：

| 权威基准与入口 | 阵列与声学条件 | 核心验证任务与关键指标 |
|---|---|---|
| **MIRACLE**（[DepositOnce 20106](https://doi.org/10.14279/depositonce-20106)；[论文](https://doi.org/10.1186/s13636-024-00352-8)） | 64 麦 Vogel 黄金角螺旋阵，含消声室与刚性反射板实测冲激响应（`856,128` 条） | 近距双源超分辨（HR-CLEAN-SC）、刚性壁面镜面反射假源审计与神经成像 Sim-to-Real 黄金验证座 |
| **Array Benchmark B1–B12**（[综述](https://doi.org/10.1007/s13272-019-00383-4)；[b11 档案](https://doi.org/10.14279/depositonce-8460)） | 涵盖 `B1`（平面多源/线源）、`B7`（多非相干源）、`B8`（开口射流剪切层）、`B11`（64 麦旋转声源）等合成气动基准，及真实风洞 `DLR1`、`NASA2`、`ONERA1` | 系统横向基准定位误差（mm）、区域积分 SPL 误差（dB）、动态范围与去对角 DR 敏感性 |
| **FAN-01 Axial Fan**（[Zenodo 15113105](https://doi.org/10.5281/zenodo.15113105)，BSD-3-Clause） | 64 麦环形阵实测真实轴流风扇旋转叶片与转速编码器信号 | 静止单麦周期多普勒糊环 vs ROSI / VRA-M 精准锁定叶片气动热点 |
| **Pyramic 48-ch**（[Zenodo 1209563](https://doi.org/10.5281/zenodo.1209563)，CC-BY-4.0） | 48 麦立体 MEMS 真实多源宽带声场实录（本章 G13 主听诊台母带） | 真实多麦 DR CSM 空间聚焦增益（实测 `+11.22 dB`）与 Hilbert-SSB 单边带外差听诊 |
| **STAIRS26**（[Zenodo 18171005](https://doi.org/10.5281/zenodo.18171005)） | 32 麦 Eigenmike 经近端梯度下降构造 $360\times 180$ 全景语义辐射真值图 | DCASE 2026 Task 3 语义声学成像（SAID）跨通道超分辨与区域检测基准 |

**3. 七大主干方法选型总表与前沿扩展速查**

| 主干方法 | 数学/物理机制 | 依赖理论 PSF | 支持对角去零 | 区域功率守恒 | 适用场景与核心短板 |
|---|---|---|---|---|---|
| 常规 DAS（§12.4） | 逐格二次型 $\vec w_i^H\hat{\mathbf R}\vec w_i$ | 否 | 支持（配式(12-16)） | 否（旁瓣重复计账） | 极快稳健、实时初筛；主瓣宽、旁瓣高 |
| DAMAS / DAMAS2（§12.5） | 非负投影 GS / 移不变 2D-FFT 卷积 | 是 | 支持（配 DR PSF） | 匹配非相干时守恒 | 去旁瓣干净、量纲严密；标准版慢，DAMAS2 惧大视场近场 |
| 扫描域 NNLS / FFT-NNLS（§12.5） | $\min_{\vec q\ge 0}\|\mathbf P\vec q-\vec b\|_2^2$ | 是 | 支持（留负扫描值） | 匹配时近似守恒 | 扫描残差最优；压缩 CSM 失相位，解异于 DAMAS |
| CMF / SBL（§12.7 / §12.11） | 矩阵域 Frobenius 拟合 / 贝叶斯证据最大化 | 否 | 支持（同步去对角） | 无预算基础版守恒 | 保留完整相位、易加噪声与稀疏列；大网格或高 $M$ 开销高 |
| CLEAN-SC / HR-CLEAN-SC（§12.8） | 从实测 CSM 逐轮剥离峰值相干秩一成分（含主瓣重定位） | 否 | 支持（式(12-27)不动点） | 孤立源近似守恒 | 远快于 DAMAS、抗轻度失配、HR 破瑞利极限；强反射会被并剥 |
| 函数波束 FB（§12.11） | 完整 $\mathbf R^{1/\nu}$ 扫描后取 $\nu$ 次幂 | 否 | **不支持** | 否（非线性开方） | 免迭代猛压旁瓣；按 $\eta^\nu$ 低估离网格弱源 |
| NAH / SONAH / ESM（§12.11） | $z<\lambda/2$ 抓倏逝波 + 正则逆传播 / 空间基本波 / 曲面等效源 | 否（全息传播子） | 视参考传声器定 | 重建表面声压、振速与声强 | 唯一突破 $\lambda/2$ 衍射极限；需极近密阵与精细正则 |

**开源库（如 [Acoular](https://github.com/acoular/acoular)）联调三项必查**：① 核对互谱共轭方向、单边折叠因子 $\varepsilon_k$ 与带宽 $\Delta f$、对角去零 `r_diag` 及 Sarradj 导向约定；② 核对 CLEAN-SC 是完整 CSM 式(12-25)还是删对角式(12-27)，以及 CMF 上三角是否乘 $\sqrt{2}$ 且关闭截距；③ 留意有效集 NNLS 的 `unique=True` 仅保证当前非零支撑正定，不排除全字典多解（[E12-16](#e12-16)）。

<a name="sec-12-12"></a>

### 12.12 本书代码、微玩具与音频怎样使用

- **纯 NumPy 算法核与练习复算**：核心实现位于[声学成像核心模块](../codes/chapters/ch12/core/imaging.py)与[函数波束形成核心模块](../codes/chapters/ch12/core/functional_beamforming.py)，在仓库根目录运行 `.venv/bin/python -m codes.chapters.ch12.chapter12_exercises` 可复算全部 18 道练习（`E12-01`～`E12-18`）。
- **纯 NumPy 声学成像微玩具（Toy 13）**：运行 `.venv/bin/python micro_toys/toy13_acoustic_imaging_clean_sc.py --real-wav ch12_pyramic_8ch.wav` 可直接在真实 Pyramic 多通道录音切片上对比 64 麦 Vogel 黄金角螺旋阵、对角去零（`--break no_dr`）、周期辐条栅瓣故障（`--break wrong_golden_angle`）与 CLEAN-SC 剥离；支持 `--student` 挖空练习与 `--verify` 自动验收。
- **真实物理声学成像主听诊台（G13，3 WAV + 3 WebP）**：位于章首，采自 Pyramic 48 麦物理真录（[参考单麦原录](../assets/real_audio_clinic_v3/audio/g13_imaging_single_mic_raw.wav) ｜ [16 通道 DR CSM 盲空间聚焦](../assets/real_audio_clinic_v3/audio/g13_imaging_blind_focus.wav) ｜ [聚焦后高频段 Hilbert-SSB 外差](../assets/real_audio_clinic_v3/audio/g13_imaging_hilbert_ssb.wav)），完整元数据见[听诊室 v3 实测指标清单](../assets/real_audio_clinic_v3/MANIFEST.json)。
- **确定性双音算法校验音频**（$24\,\mathrm{kHz}$，专用于检验跨块相位编码、Parseval 能量与同频相干失配，与 G13 物理听诊台分工明确）：[第一源](../codes/chapters/ch12/imaging_audio/source_1.wav) ｜ [第二源：相位编码](../codes/chapters/ch12/imaging_audio/source_2_phase_code.wav) ｜ [第二源：相干对照](../codes/chapters/ch12/imaging_audio/source_2_coherent.wav) ｜ [双通道：相位编码](../codes/chapters/ch12/imaging_audio/array_phase_code.wav) ｜ [双通道：相干对照](../codes/chapters/ch12/imaging_audio/array_coherent.wav)。详细合成参数与开源接口比对归档于[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)及[前沿方法与接口核验手册](../codes/chapters/ch00/research/06_frontier_and_verification.md)。

各校验音频文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch12/imaging_audio/MANIFEST.json)。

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
- Sijtsma, P.、Oerlemans, S. 与 Holthusen, H.，*Location of Rotating Sources by Phased Array Measurements*，AIAA 2001-2167（NLR-TP-2001-135），2001：提出基于滞后发射时间重采样的旋转声源去多普勒成像方法 ROSI（[DOI](https://doi.org/10.2514/6.2001-2167)）。
- Herold, G. 与 Sarradj, E.，*Microphone array method for the characterization of rotating sound sources in axial fans*，*Noise Control Engineering Journal* 63(6), 546–551，2015：提出虚拟旋转阵（VRA）周向插值法，将旋转声源转化为稳态频域 CSM（[DOI](https://doi.org/10.3397/1/376348)）。
- Dougherty, R. P.，*Extensions of DAMAS and Benefits and Limitations of Deconvolution in Beamforming*，AIAA 2005-2961，2005：提出基于近似平移不变 PSF 与二维 FFT 卷积加速的 DAMAS2/DAMAS3 算法。
- Ehrenfried, K. 与 Koop, L.，*Comparison of Iterative Deconvolution Algorithms for the Mapping of Acoustic Sources*，*AIAA Journal* 45(7), 1584–1595，2007：系统引入并对比基于二维 FFT 移位不变近似的 FFT-NNLS 与 Richardson–Lucy（FFT-RL）快速反卷积方法。
- Merino-Martínez, R. 等，*A review of acoustic imaging methods using phased microphone arrays*，*CEAS Aeronautical Journal* 10(1), 197–230，2019：系统综述常规波束、Sarradj 四类导向约定、DAMAS/DAMAS2/FFT-NNLS、CLEAN-SC、HR-CLEAN-SC、CMF 与函数波束形成，并汇总阵列基准数据集 B1–B12（[DOI](https://doi.org/10.1007/s13272-019-00383-4)；`b11` 旋转基准档案 [DOI](https://doi.org/10.14279/depositonce-8460)）。
- Dougherty, R. P. 与 Podboy, G. G.，*Improved Phased Array Imaging of a Model Jet*，AIAA 2009-3186，2009：提出面向宽带非平稳喷流噪声的时域互相关反卷积算法 TIDY。
- Humphreys, W. M. 等，*Evaluation of Methods for In-Situ Calibration of Field-Deployable Microphone Phased Arrays*，AIAA 2017-4176：§II～IV 区分实验室台架基准标定与外场原位声源漂移监测（[NASA 报告全文](https://ntrs.nasa.gov/api/citations/20170006081/downloads/20170006081.pdf)）。
- Dougherty, R. P.，*Functional Beamforming*，BeBeC-2014-01，2014：提出对完整半正定互谱矩阵取分数幂 $\mathbf R^{1/\nu}$ 后扫描并还原 $\nu$ 次幂的非迭代旁瓣抑制方法，分析单源保峰特性与多源弱源低估边界（[BeBeC 会议论文](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2014/papers/BeBeC-2014-01.pdf)）。
- Sijtsma, P. 与 Snellen, M.，*High resolution CLEAN-SC*，BeBeC-2016-S1：§2.5 给出主瓣内源标记点选择与位置回扫更新策略（[BeBeC 会议论文](https://www.bebec.eu/fileadmin/bebec/downloads/bebec-2016/papers/BeBeC-2016-S1.pdf)）；后续突破瑞利极限验证见 Luesutthiviboon, N. 等，*Enhanced HR-CLEAN-SC for resolving multiple closely spaced sound sources*，*Int. J. Aeroacoustics* 18(4–5), 392–413，2019（[DOI](https://doi.org/10.1177/1475472X19852938)）。
- Funke, S.、Dougherty, R. P. 与 Michel, U.，*SODIX in comparison with various deconvolution methods*，BeBeC-2014-11：式(6)～(10)建立指向性源参数拟合与空间/方向平滑正则化（[DLR 公开论文](https://elib.dlr.de/94587/1/BeBeC-2014-11_Funke_SODIX.pdf)）。
- Maynard, J. D.、Williams, E. G. 与 Lee, Y.，*Nearfield acoustic holography: I. Theory of generalized holography and the development of NAH*，*J. Acoust. Soc. Am.* 78(4)，1985：§III 阐述近场行进波、倏逝波逆传播与测量噪声放大机理（[DOI](https://doi.org/10.1121/1.392911)）；系统专著见 Williams, E. G.，*Fourier Acoustics: Sound Radiation and Nearfield Acoustical Holography*，Academic Press，1999；SONAH 与 ESM 经典体系见 Hald, J. (2009) 与 Koopmann, G. H. 等 (1989)。
- Wang, Y. 等，工业 MEMS 阵列 40 kHz 超声微漏 Hilbert-SSB 成像与外差听诊研究，*Sensors* 25(10), 3190，2025（[DOI](https://doi.org/10.3390/s25103190)）。
- Liang, H. 等，*Learning an Interpretable End-to-End Network for Real-Time Acoustic Beamforming*（DAMAS-FISTA-Net），2023（[arXiv:2306.10772](https://arxiv.org/abs/2306.10772)）。
- Kujawski, A. 与 Sarradj, E.，*Fast grid-free strength mapping of multiple sound sources from microphone array data using a Transformer architecture*，*J. Acoust. Soc. Am.* 152(5), 2543–2556，2022（[DOI](https://doi.org/10.1121/10.0015005)）；在线仿真框架 AcouPipe 见 *Multimedia Tools and Applications*，2023（[DOI](https://doi.org/10.1007/s11042-023-16947-w)）；MIRACLE 64 麦螺旋阵实测基准见 *EURASIP J. Audio, Speech, and Music Processing*，2024（[论文 DOI](https://doi.org/10.1186/s13636-024-00352-8)；[数据 DOI](https://doi.org/10.14279/depositonce-20106)）。
- Wu, Z. 等，基于 CSM 特征向量与匈牙利匹配的阵型与频率无关非相干多源成像，*J. Acoust. Soc. Am.*，2025（[DOI](https://doi.org/10.1121/10.0036694)）；条件扩散高分辨声学成像见 Jia, H. 等，*J. Acoust. Soc. Am.* 159, 1917–1929，2026（[DOI](https://doi.org/10.1121/10.0042815)）；阵型无关消息传递图网络 MPNN 见 Zaid, S.、Kujawski, A. 与 Sarradj, E.，*Forum Acusticum* 2026, pp. 865–870。
- Wang, R.、Liang, Z.、Cao, Y. 与 Kong, Q.，*SAID: Semantic Acoustic Imaging Detector for Sound Event Localization and Detection*，DCASE 2026 Task 3 Track A 第 1 名，2026（[arXiv:2609.31492](https://arxiv.org/abs/2609.31492)；[官方代码仓](https://github.com/IN03X/SAID)；真值语料 STAIRS26 见 [Zenodo 18171005](https://doi.org/10.5281/zenodo.18171005)）。
- 真实物理多麦开源语料与工程实现：[Pyramic 48 麦语料](https://doi.org/10.5281/zenodo.1209563)（EPFL LCAV，CC-BY-4.0）、[FAN-01 旋转风机基准](https://doi.org/10.5281/zenodo.15113105)（BSD-3-Clause）、Python 声学成像库 [Acoular 官方仓库](https://github.com/acoular/acoular)及[前沿方法与接口核验手册（第 12 章声学成像源码核验）](../codes/chapters/ch00/research/06_frontier_and_verification.md#ch12-imaging)。

> **章尾接力棒**：完成同步有线相控阵的噪声源成像后，若声学传感器分散在多台无线设备上、面临空口带宽上限与独立晶振漂移，请继续进入[第 13 章：分布式麦克风协同增强](13_distributed-enhancement.md)。

---

> 📄 本篇信息：编号配图 11 张 + 真实音频听诊波形语谱图 3 张 ｜ [回首页](00_overview.md)
