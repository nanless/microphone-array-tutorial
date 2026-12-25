🌐 **简体中文** ｜ [English](../chapters_en/14_spatial-wearable-arrays.md)

> **第 14 章 · 扩展专题Ⅲ（空间声场与可穿戴阵列）** ｜ [首页导读](00_overview.md) ｜ 上一篇：[第 13 章](13_distributed-enhancement.md) ｜ 下一篇：[第 15 章](15_target-extraction-diarization.md) ｜ 按需速查：[附录 A 符号表](16_appendix-symbols-math.md) · [附录 C 进阶数学](18_appendix-advanced-math.md)

---

## 第 14 章：空间声场采集、参数化编码与可穿戴阵列

> **双轨阅读提示**：本章默认无标小节为核心主干，沿“四面体 FOA 编码 → 头部追踪旋转与 DirAC → 可穿戴 BSM-MagLS 与双耳参考混合 → 抗风噪气骨融合与微秒通透”四幕推进。标有 `[★★ 进阶选读]` 或 `[★★★ 专题深化]` 的小节收拢了实球谐与 SN3D/ACN 约定、开球/刚性球径向模态、扩散度严格界证明、HOA $\max\text{-}r_E$ 解码、交替相位投影单调证明、HOA/BSM-MagLS 对比与跨模态 MVDR/MMSE 推导，首遍可跳过，按需回读。

<a name="sec-14-1"></a>

### 14.1 从单路增强走向全向空间采集与随身听觉

#### 两端需求如何统一在同一套物理波动方程下

前面各章讨论的桌面圆阵、线性电视阵列与会议吊麦，大多追求同一个单声道目标：把远处目标说话人的语音尽可能干净地提取成一路波形，送给自动语音识别或远端通话对端。在全景声录制、扩展现实（Extended Reality，XR）头显、智能眼镜、真无线立体声（True Wireless Stereo，TWS）耳机与数字助听器中，音频系统面对的任务发生了两个根本转变。

第一个转变是**输出不再是一路抹平方向的单声道信号，而是携带完整三维方向感与环境包围感的声场或双耳声压**。无论是用紧凑的四胶囊四面体麦克风采集三维一阶全景声（First-Order Ambisonics，FOA），还是用智能眼镜框上的微型麦克风合成佩戴者双耳鼓膜处的声学传递响应，系统都需要在保留精确双耳时间差（Interaural Time Difference，ITD）、双耳声级差（Interaural Level Difference，ILD）和环境扩散感的同时完成空间滤波。佩戴者转动头部时，渲染出的虚拟声像还需反方向平滑旋转，让声源稳稳锚定在真实物理世界中。

第二个转变是**可穿戴设备的物理约束与声学干扰形态截然不同**。TWS 耳机单侧外壳长度通常不足 $2\ \mathrm{cm}$，麦克风间距远小于中低频声波波长；人体头部与耳廓的强散射使自由场平面波导向矢量不再适用；户外行走或骑行时的局部湍流风噪在毫米尺度剧烈起伏，极易淹没外露气导麦克风。

同时，开启主动通透模式（Hear-Through）时，哪怕数字处理链路只有 $2\ \mathrm{ms}$ 的端到端延迟，电声重放信号与耳道缝隙被动漏入的直达声叠加后，也会在语音频带内切出周期性梳状陷波。为突破单一气导麦克风的物理局限，现代耳戴式设备普遍在封闭耳道内增设内向反馈麦克风或骨导拾音传感器，通过跨模态统计融合提取佩戴者本人的清晰语音。

| 应用形态 | 典型传感器配置 | 期望输出目标 | 核心物理与工程瓶颈 |
|---|---|---|---|
| 紧凑全景声采集 | 正四面体 $4$ 胶囊球阵 | 正交球谐通道与参数化声场流 | 高频空间混叠、开球径向零陷与多源干涉偏置 |
| 智能眼镜 / 头显拾音 | 镜腿与鼻梁 $4$～$6$ 支非规则微麦 | 双耳匹配信号（BSM）或定向增强流 | 高频相位缠绕引发幅度凹坑、头部遮挡散射 |
| 双耳助听器协同增强 | 左右耳挂各 $2$ 支麦克风加双耳无线链路 | 保留双耳线索的低噪双耳音频 | 单目标波束把背景扩散噪声压成头中单点声像 |
| TWS 通话与通透模式 | 耳外双气导麦 + 耳内闭塞麦 / 骨导传感器 | 抗风噪自语音上行流与自然通透重放 | 湍流风噪空间不相干、骨导高频衰减与漏声梳状滤波 |

上表概括了四类典型系统的硬件边界与任务差异。尽管产品形态各异，它们底层共享同一套声压—质点振速波动关系、受限孔径空间匹配优化与多传感器二阶统计融合准则。本章将沿着“三维声场球谐表示 $\to$ 声强参数化分析 $\to$ 可穿戴双耳匹配与相干度保持 $\to$ 抗风噪跨模态自语音融合与主动通透梳状滤波”的脉络逐层展开。

#### 本章的核心术语与先修路线

本章不再在开头罗列长串缩写，而是把全章内容拆成**四幕递进剧情**，各术语将在首次出场时随物理场景逐一解释：

1. **第一幕（§14.2）：全景声采集与球谐编码**——从正方体隔角挑出四支胶囊组成正四面体，把原始四路拾音加减解耦成一阶全景声（FOA），并看清开球零陷与刚性球散射如何划定工作频带。
2. **第二幕（§14.3～§14.4）：头部追踪旋转、声强分析与扬声器解码**——弄懂为何“头左转 $90^\circ$ 时必须乘转置逆矩阵 $\mathbf R^\top$”，用有功与无功声强区分直达声与混响扩散度（DirAC），再衔接多扬声器高阶全景声（HOA）解码。
3. **第三幕（§14.5～§14.7）：智能眼镜与耳机的双耳匹配（BSM-MagLS）及耳外空间感**——看透高频硬凑相位为何逼出幅值塌陷，用圆周放宽的 MagLS 救回高频响应，并用参考混合 $\beta$ 把坍缩到头颅中央的背景声放回耳外。
4. **第四幕（§14.8～§14.10）：抗风噪气骨融合与微秒级通透模式**——拆解毫米级湍流风噪为何被超指向差分越放越大，借气导与耳内/骨导跨模态接力稳住大风通话，并量化 $2\ \mathrm{ms}$ 通透延迟切出的“铁桶”梳状陷波。

首次阅读本章，建议先打开交互实验页[实时链路与可穿戴通透/头追实验室](../assets/readme/lab/pipeline-lab.html?tab=wearable)，亲手拖动通透延迟滑块与头部偏航角，直接听出 $2\ \mathrm{ms}$ 梳状滤波和逆旋转锁定的差别。先修基础可按需回查[第 1 章 §1.2 双耳线索](01_problem-definition.md#sec-1-2)、[第 2 章 §2.3 平面波模型](02_basics-signal-model.md#sec-2-3)、[第 5 章 §5.4～§5.5 波束形成](05_beamforming.md#sec-5-4)以及[第 0 章 §0.1/§0.4](00_math-foundations.md#sec-0-1)；三维旋转与球谐推导见[附录 C §18.1](18_appendix-advanced-math.md#sec-18-1)与[§18.6](18_appendix-advanced-math.md#sec-18-6)。

全章严格沿用本书前向傅里叶核 $e^{-\mathrm{j}2\pi f t}$ 以及共轭内积滤波器输出 $y = \vec w^H \vec x$。该核对应正频率复相量时间因子 $e^{+\mathrm{j}\omega t}$，其中角频率 $\omega = 2\pi f$，声波波数 $\kappa = \omega / c$。

<a name="sec-14-2"></a>

### 14.2 一阶 Ambisonics（FOA）与正四面体阵列编码

想象把一只透明地球仪罩在麦克风阵心周围，从四面八方涌来的三维声场就像涂在球面上的亮度分布，可以拆成一套标准**“方向花瓣模板”**（球谐基）的叠加——好比把复杂和弦拆成基音与泛音。零阶（$l = 0$）是一只各向均匀的圆球 **$W$**，只记录声场总声压；一阶（$l = 1$）再添上沿前后、左右、上下正交摆放的三组“8 字形”双瓣 **$X, Y, Z$**，专门记录声音往哪边推。这四路合在一起就是**一阶全景声（FOA）**，已足以对整座声场做三维旋转或朝任意方向指麦。

继续往高阶（$l = 2, 3, \ldots, N$）叠加更尖细的多瓣模板，共得 $(N+1)^2$ 路通道，称为**高阶全景声（HOA）**，阶数越高空间分辨越细，但也需要更多胶囊和更谨慎的低频均衡。紧接其后的 `[★★★ 专题深化]` 小节梳理了编程所需的坐标系与幅度归一化换算；首遍阅读只需先看清式(14-1)～(14-2)的 $W/X/Y/Z$ 定义，即可直接跳往正四面体编码，写代码时再回查换算表。

#### 球面角、一阶实球谐基与 SN3D / ACN 通道约定 [★★★ 专题深化]

进入三维空间声场采集前，先对照三种常见的三维坐标系，理清听者局部坐标与前文平面阵列正横（broadside）零点的换算关系（直观三维几何图示见[第 0 章 §0.1 图 88](00_math-foundations.md#sec-0-1)）：

| 坐标系约定 | 坐标轴指向（右手系） | 方位角与俯仰角定义 | 与本章 $\theta$ 的换算关系 |
|---|---|---|---|
| **全景声 / `SOFA` 听者局部系**（本章采用，AmbiX / ISO / AES69） | $+x$ 正前、$+y$ 正左、$+z$ 正上 | $\theta \in (-\pi, \pi]$ 从 $+x$ 向 $+y$ 逆时针为正；俯仰 $\phi \equiv \phi_{\mathrm{el}} \in [-\pi/2, \pi/2]$ 向上为正 | 本章基准角 $\theta$ |
| **平面阵列默认系**（[第 3 章 §3.1](03_array-geometry.md#sec-3-1) / [附录 A §16.1](16_appendix-symbols-math.md#sec-16-1)） | $+y_{\mathrm{book}}$ 正横正前、$+x_{\mathrm{book}}$ 正右、$+z_{\mathrm{book}}$ 正上 | $\theta_{\mathrm{book}}$ 从 $+y_{\mathrm{book}}$ 顺时针度量为正 | $[x, y, z]^\top = [y_{\mathrm{book}}, -x_{\mathrm{book}}, z_{\mathrm{book}}]^\top$，$\theta \equiv -\theta_{\mathrm{book}} \pmod{360^\circ}$ |
| **同基底数学球谐系**（[附录 C §18.1.1 式(18-1)](18_appendix-advanced-math.md#sec-18-1-1) / [第 5 章 §5.8](05_beamforming.md#sec-5-8)） | 沿用平面阵列笛卡尔基底，不旋转坐标轴 | 数学球谐方位角 $\alpha$ 从 $+x_{\mathrm{book}}$ 向 $+y_{\mathrm{book}}$ 逆时针为正 | $\alpha = (90^\circ - \theta_{\mathrm{book}}) \bmod 360^\circ$，与 $\theta$ 相差 $90^\circ$ |

上表中，“物理正前对齐正前”的听者局部方位角 $\theta$ 折叠在 $(-180^\circ, 180^\circ]$ 内。由此写出从阵列中心**指向远场声源**的单位波达方向向量 $\vec n_{\mathrm{src}}$：

$$\vec n_{\mathrm{src}}(\theta,\phi)
=\begin{bmatrix}n_x\\n_y\\n_z\end{bmatrix}
=\begin{bmatrix}
\cos\phi\cos\theta\\
\cos\phi\sin\theta\\
\sin\phi
\end{bmatrix}.
\tag{14-1}$$

观察式(14-1)的四个初等函数：$1$ 不随方向改变，对应球面上零阶（$l = 0$）全向单极子响应；$n_x, n_y, n_z$ 分别沿前后、左右、上下呈正负对称的“8 字形”余弦指向性，对应三个正交的一阶（$l = 1$）偶极子实球谐基函数（低阶实球谐的空间瓣形见[附录 C §18.6.3 图 89](18_appendix-advanced-math.md#sec-18-6-3)）。

在 **SN3D（Schmidt Semi-Normalized 3D，施密特半归一化三维约定）** 幅度刻度下，零阶与一阶基函数的方向峰值均归一化为 $1$。早期的 **FuMa（Furse–Malham 通道与幅度约定）** 曾对零阶 $W$ 额外乘上 $1/\sqrt{2}$，现代工程与开源工具包已普遍统一到 AmbiX 标准，即 **ACN（Ambisonic Channel Number，全景声通道编号）** 通道序配合 SN3D 归一化。

为衔接[附录 C §18.6.3](18_appendix-advanced-math.md#sec-18-6-3)及[第 5 章 §5.8](05_beamforming.md#sec-5-8)的单位球面标准正交基 $Y_{l,m}^{\mathrm{ortho}}$（球面积分归一为 $1$），以及 `spharpy`、`spaudiopy` 等开源库常用的 **N3D（Normalized 3D，球面均方归一）** 与 **SN3D**，三套基函数在任意阶次 $(l, m)$ 下满足精确比例换算：

$$Y_{l,m}^{\mathrm{N3D}}(\Omega)
=\sqrt{2l+1}\,Y_{l,m}^{\mathrm{SN3D}}(\Omega)
=\sqrt{4\pi}\,Y_{l,m}^{\mathrm{ortho}}(\Omega).$$

可以逐项核对一阶偶极基（$l = 1$，$2l + 1 = 3$）的峰值与球面均方值 $\frac{1}{4\pi}\int_{S^2}|\cdot|^2\,\mathrm{d}\Omega$：

- $Y_{1,m}^{\mathrm{SN3D}}$（即式(14-1)中的 $n_y, n_z, n_x$）方向峰值为 $1$，球面均方为 $1/3$；
- 乘以 $\sqrt{3}$ 得到 $Y_{1,m}^{\mathrm{N3D}}$，方向峰值升为 $\sqrt{3}$，球面均方归一为 $1$（球面积分为 $4\pi$）；
- 再除以 $\sqrt{4\pi}$ 得到 $Y_{1,m}^{\mathrm{ortho}}$，方向峰值为 $\sqrt{3/(4\pi)}$，球面积分归一为 $1$。

对零阶 $l = 0$，则有 $Y_{0,0}^{\mathrm{N3D}} = Y_{0,0}^{\mathrm{SN3D}} = 1$，而 $Y_{0,0}^{\mathrm{ortho}} = 1/\sqrt{4\pi}$。若一列原点处复声压相量为 $p \in \mathbb{C}$ 的平面波从方向 $\vec n_{\mathrm{src}}(\theta,\phi)$ 入射，其理想一阶 B-format 四通道信号按直观笛卡尔序 $\vec b_{\mathrm{WXYZ}}$ 与标准 ACN 序 $\vec b_{\mathrm{ACN}}$ 分别写为：

$$\begin{aligned}
\vec b_{\mathrm{WXYZ}}
&=\begin{bmatrix}W & X & Y & Z\end{bmatrix}^\top\\
&=p\begin{bmatrix}1 & n_x & n_y & n_z\end{bmatrix}^\top,\\
\vec b_{\mathrm{ACN}}
&=\begin{bmatrix}W & Y & Z & X\end{bmatrix}^\top\\
&=p\begin{bmatrix}1 & n_y & n_z & n_x\end{bmatrix}^\top.
\end{aligned}\tag{14-2}$$

推导三维几何旋转与声强公式时，采用 $\vec b_{\mathrm{WXYZ}} = [W, X, Y, Z]^\top$ 能让后三维直接对齐笛卡尔坐标 $[x, y, z]^\top$，矩阵分块十分清楚。读写标准全景声文件时，只需对后三路执行固定置换即可切换到 ACN 编号 $[0, 1, 2, 3] \leftrightarrow [W, Y, Z, X]$（配套函数 `reorder_foa` 提供双向转换）。

这里有必要先把实球谐基与前文的复球谐基衔接清楚。在[附录 C §18.6.3 式(18-21)](18_appendix-advanced-math.md#sec-18-6-3) 与[第 5 章 §5.8 式(5-24)](05_beamforming.md#sec-5-8) 中，单位球面上的标准正交复球谐基记作 $Y_l^m(\Omega)$（阶次 $l \ge 0$、次数 $m = -l, \ldots, +l$），满足球面正交性 $\int_{S^2} Y_l^m(\Omega) Y_{l'}^{m'*}(\Omega)\,\mathrm{d}\Omega = \delta_{ll'}\delta_{mm'}$ 以及共轭对称关系 $Y_l^{-m}(\Omega) = (-1)^m Y_l^{m*}(\Omega)$。全书统一以 **$l$** 表示球谐阶次、以 **$m$** 表示次数。

实球谐基与复球谐基的关系，恰如圆周上实傅里叶级数（$\cos m\theta, \sin m\theta$）与复指数（$e^{\pm\mathrm{j}m\theta}$）的关系——两者在同一阶次 $l$ 内张成完全相同的 $(2l+1)$ 维空间，只差一对正负次数之间的酉旋转。而下面的**球谐函数加法定理**，本质上是“球面上的点积”：把同一阶次 $l$ 全部 $2l+1$ 个基函数在两个方向 $\Omega_1, \Omega_2$ 上逐项共轭相乘并求和，所有坐标系朝向信息自动抵消，只留下**两方向夹角 $\gamma$ 的函数**。

按 AmbiX 约定，实球谐基省略 Condon–Shortley 符号因子 $(-1)^m$，使 $l = 1$ 偶极 $Y, Z, X$ 均带正号。此时单位球面标准正交实球谐基 $Y_{l,m}^{\mathrm{ortho}}$ 与复球谐基 $Y_l^m$ 之间的转换桥为：

$$\begin{aligned}
Y_{l,0}^{\mathrm{ortho}} &= Y_l^0,\qquad
Y_{l,m}^{\mathrm{ortho}}
=\frac{Y_l^{-m}+(-1)^m Y_l^m}{\sqrt{2}}\quad(m>0),\\
Y_{l,-m}^{\mathrm{ortho}}
&=\frac{\mathrm{j}\bigl[Y_l^{-m}-(-1)^m Y_l^m\bigr]}{\sqrt{2}}\quad(m>0).
\end{aligned}$$

反向还原复基只需做复线性组合（$m > 0$）：

$$\begin{aligned}
Y_l^{m} &= \frac{(-1)^m}{\sqrt{2}}
\bigl(Y_{l,m}^{\mathrm{ortho}} + \mathrm{j}Y_{l,-m}^{\mathrm{ortho}}\bigr),\\
Y_l^{-m} &= \frac{1}{\sqrt{2}}
\bigl(Y_{l,m}^{\mathrm{ortho}} - \mathrm{j}Y_{l,-m}^{\mathrm{ortho}}\bigr).
\end{aligned}$$

对每对 $\pm m$，映射矩阵 $\mathbf T_m = \frac{1}{\sqrt{2}}\begin{bmatrix}\mathrm{j} & -\mathrm{j}(-1)^m\\ 1 & (-1)^m\end{bmatrix}$ 满足 $\mathbf T_m \mathbf T_m^H = \mathbf I_2$。正因每个阶次 $l$ 内部的实—复转换是酉矩阵，内积求和在实基与复基下严格不变。

记两方向单位向量夹角余弦 $\cos\gamma = \vec u(\Omega_1)^\top \vec u(\Omega_2)$，$P_l$ 为 $l$ 阶勒让德多项式。由此将[附录 C §18.6.3 式(18-21)](18_appendix-advanced-math.md#sec-18-6-3) 的**一般阶次 $l$ 球谐函数加法定理**写为复基与实 SN3D 两种口径：

$$\begin{aligned}
\frac{4\pi}{2l+1}\sum_{m=-l}^{l}
Y_l^m(\Omega_1)\,Y_l^{m*}(\Omega_2)
&= P_l(\cos\gamma),\\
\sum_{m=-l}^{l}
Y_{l,m}^{\mathrm{SN3D}}(\Omega_1)\,Y_{l,m}^{\mathrm{SN3D}}(\Omega_2)
&= P_l(\cos\gamma).
\end{aligned}$$

逐项核对第二式为何不再带前缀因子：由 $Y_{l,m}^{\mathrm{SN3D}} = \sqrt{\frac{4\pi}{2l+1}}\,Y_{l,m}^{\mathrm{ortho}}$，两基相乘正好自带因子 $\frac{4\pi}{2l+1}$，与第一式前缀完全吻合。这意味着在 SN3D 口径下，任意两个方向向量的第 $l$ 阶实球谐内积直接等于 $P_l(\cos\gamma)$。

取一阶 $l = 1$、$\Omega_1$ 在正前 $+x$（$\vec u_1 = [1, 0, 0]^\top$）与 $\Omega_2$ 在水平 $\theta = 60^\circ$（$\vec u_2 = [1/2, \sqrt{3}/2, 0]^\top$），两方向夹角 $\gamma = 60^\circ$，代入 $Y_1^{\pm 1} = \mp\sqrt{\frac{3}{8\pi}}(n_x \pm \mathrm{j}n_y)$ 即可直接核对实—复变换桥：

$$\begin{aligned}
Y_{1,+1}^{\mathrm{ortho}}
&= \frac{Y_1^{-1} - Y_1^{+1}}{\sqrt{2}}
= \sqrt{\frac{3}{4\pi}}\,n_x,\\
Y_{1,-1}^{\mathrm{ortho}}
&= \frac{\mathrm{j}(Y_1^{-1} + Y_1^{+1})}{\sqrt{2}}
= \sqrt{\frac{3}{4\pi}}\,n_y,
\end{aligned}$$

同乘 $\sqrt{4\pi/3}$ 恰好还原正号 $n_x, n_y$。

再核对加法定理：复基求和为 $\frac{4\pi}{3}\cdot\frac{3}{8\pi}(e^{-\mathrm{j}\pi/3} + e^{+\mathrm{j}\pi/3}) = \cos 60^\circ = \frac{1}{2}$；实 SN3D 求和为 $1\cdot\frac{1}{2} + 0\cdot\frac{\sqrt{3}}{2} + 0 = \frac{1}{2} = P_1(\cos 60^\circ)$，完全一致。**失效边界**：调用自带 Condon–Shortley 相位的复球谐库转实基时，若漏乘 $(-1)^m$ 消去奇数 $m$ 的负号，一阶偶极 $X, Y$ 会整体反相，把声场水平翻转 $180^\circ$。

#### 正四面体 A-format 到 B-format 的精确转换矩阵

物理上无法把四个偶极传感器毫无体积地塞进同一个几何点，工程上最经典的紧凑三维采集结构是**正四面体麦克风阵（Tetrahedral Array）**。理解它的几何秘诀只需想象一个正方体：在八个顶点中**隔角挑出四个互不相邻的角**，它们天然撑出一个正四面体。

按行业习惯将四支胶囊的朝向单位向量依次排为前左上 FLU、前右下 FRD、后左下 BLD、后右上 BRU（统称 **A-format** 原始四通道），拼成方向矩阵 $\mathbf U \in \mathbb{R}^{4 \times 3}$：

$$\begin{aligned}
\mathbf U
&=\bigl[\vec u_1,\vec u_2,\vec u_3,\vec u_4\bigr]^\top\\
&=\frac{1}{\sqrt{3}}\begin{bmatrix}
+1 & +1 & +1\\
+1 & -1 & -1\\
-1 & +1 & -1\\
-1 & -1 & +1
\end{bmatrix}.
\end{aligned}\tag{14-3}$$

这种“隔角挑四点”的排法带来极简的**加减解耦**效果（见图 171(a)）：沿 $x, y, z$ 任意一轴看，四支胶囊都恰好是“两正两负”，全加起来时前后左右上下全部抵消，只剩全向声压 $W$；反过来把前两支减后两支时，全向声压与左右上下同时抵消，干干净净分离出前后分量 $X$。代数上这两件事对应 $\vec 1_4^\top \mathbf U = \vec 0^\top$ 与 $\mathbf U^\top \mathbf U = \frac{4}{3}\mathbf I_3$。

先考察低频共点近似下的指向性胶囊模型。设第 $q$ 支胶囊（$q = 1, 2, 3, 4$）为一阶心形族传感器，混合系数为 $\alpha \in (0, 1)$（标准心形取 $\alpha = 1/2$）。对来自 $\vec n_{\mathrm{src}}$、中心声压为 $p$ 的平面波，其响应等于全向项 $(1 - \alpha)p$ 与方向项 $\alpha(\vec u_q^\top\vec n_{\mathrm{src}})p$ 之和，写成向量 $\vec a = [a_1, a_2, a_3, a_4]^\top$ 为：

$$\vec a
=(1-\alpha)p\vec 1_4+\alpha p\mathbf U\vec n_{\mathrm{src}}.
\tag{14-4}$$

怎样从四路 A-format 观测 $\vec a$ 中反解出式(14-2)的 $W = p$ 和 $[X, Y, Z]^\top = p\vec n_{\mathrm{src}}$？利用刚验证的两条正交性质分两步消元：

1. **提取全向声压 $W$**：用 $\vec 1_4^\top$ 左乘 $\vec a$，因 $\vec 1_4^\top \mathbf U = \vec 0^\top$，方向项抵消，剩下 $\vec 1_4^\top \vec a = 4(1 - \alpha)p$。两边同除以 $4(1 - \alpha)$，得到 $W = p = \frac{1}{4(1 - \alpha)}\vec 1_4^\top\vec a$。
2. **提取三轴偶极 $[X, Y, Z]^\top$**：用 $\mathbf U^\top$ 左乘 $\vec a$，因 $\mathbf U^\top \vec 1_4 = \vec 0$，全向项抵消，剩下 $\mathbf U^\top\vec a = \alpha p(\mathbf U^\top\mathbf U)\vec n_{\mathrm{src}} = \frac{4\alpha}{3}p\vec n_{\mathrm{src}}$。两边同乘 $\frac{3}{4\alpha}$，得到 $[X, Y, Z]^\top = p\vec n_{\mathrm{src}} = \frac{3}{4\alpha}\mathbf U^\top\vec a$。

把标量因子 $\frac{3}{4\alpha}$ 乘进 $\mathbf U^\top$，系数化简为 $\frac{3}{4\alpha}\cdot\frac{1}{\sqrt{3}} = \frac{\sqrt{3}}{4\alpha}$。由此得到共点四面体从 A-format 到 SN3D B-format（`WXYZ` 序）的 $4 \times 4$ 实编码矩阵 $\mathbf E_{\mathrm{A}\to\mathrm{B}}$：

$$\begin{aligned}
\vec b_{\mathrm{WXYZ}}
&=\mathbf E_{\mathrm{A}\to\mathrm{B}}\vec a,\\
\mathbf E_{\mathrm{A}\to\mathrm{B}}
&=\begin{bmatrix}
g_W & g_W & g_W & g_W\\
g_1 & g_1 & -g_1 & -g_1\\
g_1 & -g_1 & g_1 & -g_1\\
g_1 & -g_1 & -g_1 & g_1
\end{bmatrix},
\end{aligned}\tag{14-5}$$

其中全向增益为 $g_W = \frac{1}{4(1 - \alpha)}$，偶极增益为 $g_1 = \frac{\sqrt{3}}{4\alpha}$。代入标准心形胶囊 $\alpha = 1/2$，算得 $g_W = \frac{1}{2}$、$g_1 = \frac{\sqrt{3}}{2} \approx 0.866025$。

做一次退化极限自检就能看清这一模型的物理边界：当 $\alpha \to 0$（四支全向麦重合在同一点）时，$g_1 \to \infty$，系统失去空间梯度可观测性；当 $\alpha \to 1$（四支纯 8 字形偶极麦）时，$g_W \to \infty$，四个偶极子相加恒为零，无法恢复全向声压 $W$。

![图171：正四面体一阶 Ambisonics 编码与球面阵列径向均衡机制](../figures/fig171_tetrahedron_foa_open_rigid_eq.png)

读图 171 可把正四面体编码与下文球面径向均衡一并看清：**子图 (a)** 直观画出立方体隔角挑出的 FLU / FRD / BLD / BRU 四个顶点，底部列出 A-format 到 B-format 的四条加减正交解耦式。

**子图 (b)** 横轴为无量纲波数半径 $\kappa R = 2\pi f R / c$：红色虚线暴露出开球零阶在 $\kappa R = \pi$ 处的深零陷；蓝色与紫色实线展示刚性球散射不仅消除零陷，还把低频一阶灵敏度抬高约 $+3.5\ \mathrm{dB}$；绿色实线 Tikhonov 径向均衡（$\lambda_{\mathrm{reg}} = 0.05$）把低频逆增益封顶在 $+20\ \mathrm{dB}$，防止无正则逆滤波（灰点线）把底噪放爆。

#### 开球与刚性球径向模态权重及 $\kappa R = \pi$ 禁频零陷 [★★ 进阶选读]

真实四面体阵列的四支胶囊分布在半径 $R > 0$ 的球面上而非几何同一点。若在半径为 $R$ 的假想透声球面（**开球阵列**，Open Sphere）上布置全向声压麦克风，来自 $\vec n_{\mathrm{src}}$ 的单位平面波 $p(R,\Omega) = e^{+\mathrm{j}\kappa R\,\vec n_{\mathrm{src}}^\top\vec u(\Omega)}$ 可按雅可比—安格尔级数展开为 $\sum_{l=0}^{\infty}(2l+1)\mathrm{j}^l j_l(\kappa R)P_l(\vec n_{\mathrm{src}}^\top\vec u)$。

取零阶和一阶 SN3D 实球谐基（这四个基函数的方向峰值为 $1$），定义连续球面上的**球面均值投影**算子：

$$\tilde{B}_{l,m}(\kappa R)
=\frac{1}{4\pi}\int_{S^2}p(R,\Omega)\,
Y_{l,m}^{\mathrm{SN3D}}(\Omega)\,\mathrm{d}\Omega.$$

初看展开式的一阶项 $3\mathrm{j}\,j_1(\kappa R)(\vec n_{\mathrm{src}}^\top\vec u)$ 带有阶次因子 $2l + 1 = 3$，为什么最终径向模态权重里这个因子 $3$ 消失了？原因在于连续球面方向余弦的各向同性二阶矩积分满足 $\frac{1}{4\pi}\int_{S^2}(\vec n_{\mathrm{src}}^\top\vec u)\vec u\,\mathrm{d}\Omega = \frac{1}{3}\vec n_{\mathrm{src}}$。

投影产生的因子 $1/3$ 与展开式中的 $2l + 1 = 3$ 恰好相乘抵消，使连续球面投影满足 $\tilde{B}_{l,m}(\kappa R) = b_l^{\mathrm{open}}(\kappa R)\,Y_{l,m}^{\mathrm{SN3D}}(\Omega_{\mathrm{src}})$。下列开球径向模态权重采用球面均值归一化，等于[第 5 章 §5.8 式(5-24)](05_beamforming.md#sec-5-8)中的开球权重除以 $4\pi$。$\kappa R=\pi$ 是零阶 $b_0^{\mathrm{open}}$ 的第一个正频率零点，此时一阶 $b_1^{\mathrm{open}}(\pi)=\mathrm{j}/\pi$：

$$\begin{aligned}
b_0^{\mathrm{open}}(\kappa R)
&=j_0(\kappa R)
=\frac{\sin(\kappa R)}{\kappa R},\\
b_1^{\mathrm{open}}(\kappa R)
&=\mathrm{j}\,j_1(\kappa R)\\
&=\mathrm{j}\,\frac{\sin(\kappa R)-\kappa R\cos(\kappa R)}
{(\kappa R)^2}.
\end{aligned}\tag{14-6}$$

将连续积分替换为四胶囊正四面体的离散等权求积 $\frac{1}{4}[\vec 1_4, \mathbf U]^\top\vec p$ 时，需要看清离散网格的混叠边界。一般地，**球面 $t$-design（Spherical $t$-Design）** 指单位球面上的一组等权采样点，其算术平均可精确还原任意次数不超过 $t$ 的球面多项式积分。

尽管式(14-3)满足 $\frac{1}{4}\mathbf U^\top\mathbf U = \frac{1}{3}\mathbf I_3$，四元正四面体仅构成**球面 $2$-design**——只对 $l_1 + l_2 \le 2$ 的球谐乘积求积精确，三阶矩不为零。因此二阶四极子模态（$l = 2$）与一阶偶极基（$l = 1$）在四点网格上并不正交，斜向入射平面波在 $\kappa R < 1$ 时就会向 $X, Y, Z$ 通道产生混叠泄漏。

我们用一个小算例把泄漏直接算出来。取水平面 $\theta = 45^\circ$、$\phi = 0^\circ$ 的单位平面波 $\vec n_{\mathrm{src}} = [1/\sqrt{2}, 1/\sqrt{2}, 0]^\top$，代入式(14-3)算得四胶囊方向投影为 $\mathbf U\vec n_{\mathrm{src}} = [\sqrt{2/3}, 0, 0, -\sqrt{2/3}]^\top$。

记四面体斜向相移 $\phi_0 = \kappa R\sqrt{2/3}$，四胶囊开球声压为 $[e^{+\mathrm{j}\phi_0}, 1, 1, e^{-\mathrm{j}\phi_0}]^\top$。将其代入离散求积 $\frac{1}{4}\mathbf U^\top\vec p$ 并利用欧拉公式化简：

$$\begin{aligned}
X&=\frac{1}{4\sqrt{3}}\bigl(e^{+\mathrm{j}\phi_0}+1-1-e^{-\mathrm{j}\phi_0}\bigr)
=\frac{\mathrm{j}}{2\sqrt{3}}\sin\!\left(\kappa R\sqrt{\tfrac{2}{3}}\right),\\
Z&=\frac{1}{4\sqrt{3}}\bigl(e^{+\mathrm{j}\phi_0}-1-1+e^{-\mathrm{j}\phi_0}\bigr)
=\frac{1}{2\sqrt{3}}\!\left[\cos\!\left(\kappa R\sqrt{\tfrac{2}{3}}\right)-1\right],\\
\frac{|Z|}{|X|}&=\frac{1-\cos\phi_0}{|\sin\phi_0|}
=\left|\tan\!\left(\frac{\phi_0}{2}\right)\right|
=\left|\tan\!\left(\frac{\kappa R}{\sqrt{6}}\right)\right|,\qquad \sin\phi_0 \ne 0.
\end{aligned}$$

当 $X=0$ 时，泄漏比无定义，应分别报告两路幅值。理想的垂直通道 $Z$ 应为零，为何纯水平波反而会漏进垂直通道？几何上一看便知：正四面体的前左 `FLU` 与后右 `BRU` 同处**上半球**（$+z$），而两侧 `FRD`、`BLD` 同处**下半球**（$-z$）。沿 $45^\circ$ 水平掠过的波依次经过 `FLU`（$e^{+\mathrm{j}\phi_0}$）、中间两支（$1$）与 `BRU`（$e^{-\mathrm{j}\phi_0}$），使上半球之和 $2\cos\phi_0$ 小于下半球之和 $2$，上下相减的差值 $2(\cos\phi_0 - 1)$ 无法归零，化作虚假垂直泄漏 $Z$。

实际四点投影在 $\kappa R = 0.5$ 时已出现 $|Z|/|X| \approx 20.70\%$ 的虚假泄漏，到 $\kappa R = 1.0$ 时升至 $43.26\%$。实际商用四面体麦克风常采用心形（而非全向）胶囊，其径向响应结合了单极与径向梯度项，改变了式(14-6)的模态权重，也缓解了开球在 $\kappa R = \pi$ 处的全向零陷。

式(14-6)揭示了球面阵列的两道核心物理边界：开球零阶的第一个正频率零陷（$\kappa R = \pi$）以及低频模态衰减引发的白噪声放大（径向曲线对比见[附录 C §18.6.3 图 89](18_appendix-advanced-math.md#sec-18-6-3)）。下面逐一拆透开球零陷、刚性球散射消零与 Tikhonov 径向均衡三项机制。

先用两行初等积分看清开球零阶为何必然在 $\kappa R = \pi$ 归零：把声波入射方向设为透明球面的北极（夹角余弦 $\vec n_{\mathrm{src}}^\top\vec u = \cos\vartheta$），沿各纬度环把声压 $e^{\mathrm{j}\kappa R\cos\vartheta}$ 按环带面积 $2\pi\sin\vartheta\,\mathrm{d}\vartheta$ 积分并令 $t = \cos\vartheta \in [-1, 1]$：

$$\begin{aligned}
b_0^{\mathrm{open}}(\kappa R)
&=\frac{1}{4\pi}\int_{0}^{\pi}e^{\mathrm{j}\kappa R\cos\vartheta}\,2\pi\sin\vartheta\,\mathrm{d}\vartheta\\
&=\frac{1}{2}\int_{-1}^{1}e^{\mathrm{j}\kappa R t}\,\mathrm{d}t
=\left.\frac{e^{\mathrm{j}\kappa R t}}{2\mathrm{j}\kappa R}\right|_{-1}^{1}
=\frac{\sin(\kappa R)}{\kappa R}.
\end{aligned}$$

这一下就把物理画面算透了：当 $\kappa R = \pi$ 时，**球面直径 $2R$ 恰好等于一整段波长 $\lambda$**，从背波面（$t = -1$）到迎波面（$t = +1$）正好排满一整个正负周期，全向球面积分正负抵消为零；在物理上，这也对应透明球空腔内部形成了边界恰好落在球面上的内腔驻波节点。如果换成实心硬球（刚性球），实心刚体占据了内部空间，声波既穿不过球心也无法形成内腔驻波，只能在硬表面向外绕射散射，把所有本征零陷彻底填平（对照图 171(b)）。

结合[附录 C §18.6.2 式(18-19)](18_appendix-advanced-math.md#sec-18-6-2)，球坐标亥姆霍兹方程的径向解由原点有限的球贝塞尔函数 $j_l(\kappa r)$ 与向外辐射的第二类球汉克尔函数 $h_l^{(2)}(\kappa r) = j_l(\kappa r) - \mathrm{j}y_l(\kappa r)$ 组成。下面分别计算刚性球各阶径向系数，验证为何不再出现零点。

具体来看，在球外区域 $r \ge R$，将单位平面波的第 $(l, m)$ 阶总声压写成入射波与未知散射系数 $c_l$ 的叠加（先采用与[附录 C §18.6.2](18_appendix-advanced-math.md#sec-18-6-2)、[第 5 章 §5.8](05_beamforming.md#sec-5-8) 相同的标准正交 $4\pi$ 口径）：

$$p_{lm}(r)
= 4\pi\mathrm{j}^l\bigl[j_l(\kappa r)
+ c_l\,h_l^{(2)}(\kappa r)\bigr]Y_l^{m*}(\Omega_{\mathrm{src}}).$$

由频域径向欧拉动量方程 $\mathrm{j}\omega\rho_0 u_r = -\partial_r p$，刚性表面法向振速为零对应 **Neumann 边界条件** $\left.\partial_r p_{lm}\right|_{r=R} = 0$。对 $r$ 求导按链式法则提出波数 $\kappa$ 并令括号为零，解出散射系数：

$$\kappa\bigl[j_l'(\kappa R) + c_l\,h_l^{(2)\prime}(\kappa R)\bigr] = 0
\;\;\Longrightarrow\;\;
c_l = -\frac{j_l'(\kappa R)}{h_l^{(2)\prime}(\kappa R)}.$$

把 $c_l$ 代回 $r = R$ 处（简记无量纲宗量 $\xi = \kappa R$）并通分，得到标准正交口径下的刚性球模态权重 $b_l(\kappa R)$：

$$\begin{aligned}
b_l(\xi)
&= 4\pi\mathrm{j}^l\left[j_l(\xi)
-\frac{j_l'(\xi)}{h_l^{(2)\prime}(\xi)}h_l^{(2)}(\xi)\right]\\
&= 4\pi\mathrm{j}^l\,
\frac{j_l(\xi)h_l^{(2)\prime}(\xi)
-j_l'(\xi)h_l^{(2)}(\xi)}{h_l^{(2)\prime}(\xi)}.
\end{aligned}$$

接着将 $h_l^{(2)}(\xi) = j_l(\xi) - \mathrm{j}y_l(\xi)$ 代入分子，并套用球贝塞尔朗斯基（Wronskian）恒等式 $j_l(\xi)y_l'(\xi) - j_l'(\xi)y_l(\xi) = 1/\xi^2$（[附录 C §18.6.2](18_appendix-advanced-math.md#sec-18-6-2)）：

$$\begin{aligned}
j_l(\xi)h_l^{(2)\prime}(\xi) - j_l'(\xi)h_l^{(2)}(\xi)
&= j_l(j_l' - \mathrm{j}y_l') - j_l'(j_l - \mathrm{j}y_l)\\
&= -\mathrm{j}\bigl(j_l y_l' - j_l' y_l\bigr)
= -\frac{\mathrm{j}}{\xi^2}.
\end{aligned}$$

代回分子并化简 $\mathrm{j}^l(-\mathrm{j}) = \mathrm{j}^{l-1}$，再除以 $4\pi$ 换算回本章球面均值归一化口径 $b_l^{\mathrm{rigid}}(\kappa R)$（满足 $b_0^{\mathrm{rigid}}(0) = 1$）：

$$b_l(\kappa R)
=\frac{4\pi\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)},
\qquad
b_l^{\mathrm{rigid}}(\kappa R)
=\frac{\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)}.$$

公式逐项含义十分清晰：分子模长恒定为常数，而分母 $h_l^{(2)\prime}(\xi) = j_l'(\xi) - \mathrm{j}y_l'(\xi)$ 的实部与虚部在正实轴上永不同时为零，因此刚性球彻底消除了所有内部本征零陷。需要留意时间谐波约定：在本书正频率复相量因子 $e^{+\mathrm{j}\omega t}$ 下，向外散射行波对应第二类 $h_l^{(2)}(\kappa r)$；若误套 $e^{-\mathrm{j}\omega t}$ 文献中的第一类 $h_l^{(1)}(\kappa r)$，散射补偿相位将整体共轭反号。

对零阶 $l = 0$，无需特殊函数表就能用初等函数直接算出无零点闭式：将 $j_0(\xi) = \frac{\sin\xi}{\xi}$ 与 $y_0(\xi) = -\frac{\cos\xi}{\xi}$ 合并为 $h_0^{(2)}(\xi) = \frac{\mathrm{j}}{\xi}e^{-\mathrm{j}\xi}$，求导得 $h_0^{(2)\prime}(\xi) = \frac{\xi - \mathrm{j}}{\xi^2}e^{-\mathrm{j}\xi}$，代回得到：

$$b_0^{\mathrm{rigid}}(\kappa R)=\frac{e^{+\mathrm{j}\kappa R}}{1+\mathrm{j}\kappa R},
\qquad
\big|b_0^{\mathrm{rigid}}(\kappa R)\big|=\frac{1}{\sqrt{1+(\kappa R)^2}}>0.$$

无论频率升到多高，零阶模长都严格大于零。检验零陷点 $\kappa R = \pi$：开球此时 $|b_0^{\mathrm{open}}(\pi)| = 0$，而刚性球给出 $|b_0^{\mathrm{rigid}}(\pi)| = 1/\sqrt{1 + \pi^2} \approx 0.3033 > 0$。

再查低频极限 $x = \kappa R \ll 1$ 的一阶偶极：由 $y_1(x) \approx -1/x^2$ 求导得 $y_1'(x) \approx 2/x^3$，忽略 $j_1'(x) \approx 1/3$ 得 $h_1^{(2)\prime}(x) \approx -2\mathrm{j}/x^3$：

$$b_1^{\mathrm{rigid}}(x)
\approx \frac{1}{x^2(-2\mathrm{j}/x^3)}
=\mathrm{j}\frac{x}{2}
=\frac{3}{2}\!\left(\mathrm{j}\frac{x}{3}\right)
\approx \frac{3}{2}\,b_1^{\mathrm{open}}(x).$$

刚性球散射将一阶有效孔径拓宽为开球的 $3/2$ 倍，在低频增加约 $20\log_{10}(3/2) \approx +3.52\ \mathrm{dB}$ 灵敏度（[第 3 章 E03-17](03_array-geometry.md#e03-17) 从时差角度验证了同一因子）。刚性边界消除了各阶径向系数的精确零点。离散采样仍会引起模态混叠，低频 $(\kappa R)^l$ 的滚降也依然存在。

四胶囊一阶全景声阵列提供 $4=(1+1)^2$ 路通道。$\kappa R\approx 1$，即 $f_{\mathrm{alias}}\approx c/(2\pi R)$，可以用来估计高阶模态混叠开始显著的频率尺度。上面的四面体算例在更低的频率已经出现泄漏。[E14-02](#e14-02) 用实际半径核算这一尺度。

要编码 $N$ 阶高阶全景声（HOA），至少需要 $(N+1)^2$ 支球面胶囊，阵元位置也须能区分所保留的模态。可用 $f_{\mathrm{alias}}\approx Nc/(2\pi R)$ 初估，再按实际阵列的采样布局和可接受误差核对高阶泄漏（[Rafaely 等，2007](https://doi.org/10.1109/TSP.2006.888896)）。在低频，第 $l$ 阶模长按 $(\kappa R)^l$ 衰减，无正则逆滤波 $1/b_l(\kappa R)$ 会以每降低一个倍频程约 $6l\ \mathrm{dB}$ 的幅度放大底噪（[第 5 章 §5.8](05_beamforming.md#sec-5-8)）。

正则化径向均衡器用设计参数 $\lambda_{\mathrm{reg}}$ 控制反演强度。模态响应 $|b_l|$ 远大于 $\lambda_{\mathrm{reg}}$ 时，滤波器近似求逆。$|b_l|$ 远小于 $\lambda_{\mathrm{reg}}$ 时，保留的模态响应逐渐降至零。若只给定 $\lambda_{\mathrm{reg}}$，还需测量实际的模态信号和噪声功率才能判断信噪比。

为求其闭式解，最小化单模态恢复误差与噪声放大代价 $|d_l b_l - 1|^2 + \lambda_{\mathrm{reg}}^2 |d_l|^2$，对复权重共轭 $d_l^*$ 求 Wirtinger 偏导令零（[第 0 章 §0.4.1](00_math-foundations.md#sec-0-4-1)）：

$$\bigl(|b_l(\kappa R)|^2 + \lambda_{\mathrm{reg}}^2\bigr)d_l(\kappa R)
- b_l^*(\kappa R) = 0.$$

由此导出 **Tikhonov 径向均衡滤波器**及其保留模态响应 $h_l^{\mathrm{reg}}$（[E14-16](#e14-16) 给出定量复算，代码中记 $\lambda_{\mathrm{reg}}$ 为 $\beta$）：

$$\begin{aligned}
d_l(\kappa R)
&= \frac{b_l^*(\kappa R)}
{|b_l(\kappa R)|^2 + \lambda_{\mathrm{reg}}^2},\\
h_l^{\mathrm{reg}}(\kappa R)
&= d_l(\kappa R)\,b_l(\kappa R)
= \frac{|b_l(\kappa R)|^2}
{|b_l(\kappa R)|^2 + \lambda_{\mathrm{reg}}^2}.
\end{aligned}$$

由均值不等式 $|b_l|^2 + \lambda_{\mathrm{reg}}^2 \ge 2\lambda_{\mathrm{reg}}|b_l|$ 可得严格增益封顶 $|d_l(\kappa R)| \le \frac{1}{2\lambda_{\mathrm{reg}}}$，恰在 $|b_l| = \lambda_{\mathrm{reg}}$ 处取峰。

当 $|b_l| \gg \lambda_{\mathrm{reg}}$ 时，$h_l^{\mathrm{reg}}$ 接近 $1$，该阶模态基本保留。当 $|b_l| \ll \lambda_{\mathrm{reg}}$ 时，$|d_l| \approx |b_l|/\lambda_{\mathrm{reg}}^2$，高阶模态可在低频平滑衰减。$|b_l|=\lambda_{\mathrm{reg}}$ 时，保留的幅度响应恰为 $1/2$。

以商用 $32$ 胶囊刚性球尺度（$R = 4.2\ \mathrm{cm}, c = 343\ \mathrm{m/s}$）为例，设 $\lambda_{\mathrm{reg}} = 0.05$（单模态最大增益封顶 $1/(2\times 0.05) = 10$ 倍，即 $+20.0\ \mathrm{dB}$）。在 $\kappa R = 0.5$（$f \approx 650\ \mathrm{Hz}$）处，对比 $N = 1, 2, 4$ 阶三维平面波分解（PWD）波束的空间分辨率与低频白噪声增益（$\mathrm{WNG}/Q$）：

| 阶数 $N$（通道数） | 最高 3D DI / 主瓣宽（$-3\ \mathrm{dB}$） | 混叠参考频率 $f_{\mathrm{alias}}$ | 低频逆增益斜率 | $\kappa R=0.5$ 无正则 / 正则 $\mathrm{WNG}/Q$ |
|---|---|---|---|---|
| $N=1$（$4$ 通道） | $6.02\ \mathrm{dB}$ / $104.9^\circ$ | $1.30\ \mathrm{kHz}$ | $+6\ \mathrm{dB/oct}$ | $-4.95\ \mathrm{dB}$ / $-4.88\ \mathrm{dB}$ |
| $N=2$（$9$ 通道） | $9.54\ \mathrm{dB}$ / $65.0^\circ$ | $2.60\ \mathrm{kHz}$ | $+12\ \mathrm{dB/oct}$ | $-19.18\ \mathrm{dB}$ / $-12.00\ \mathrm{dB}$ |
| $N=4$（$25$ 通道） | $13.98\ \mathrm{dB}$ / $37.7^\circ$ | $5.20\ \mathrm{kHz}$ | $+24\ \mathrm{dB/oct}$ | $-60.17\ \mathrm{dB}$ / $-12.03\ \mathrm{dB}$ |

上表直观看清了高阶全景声的核心权衡：将阶数从 $N = 1$ 提至 $N = 4$，主瓣从 $104.9^\circ$ 锐化至 $37.7^\circ$、混叠参考频率变为四倍，但 $650\ \mathrm{Hz}$ 处无正则 $\mathrm{WNG}/Q$ 暴跌逾 $55\ \mathrm{dB}$（跌至 $-60.17\ \mathrm{dB}$）。

施加 $\lambda_{\mathrm{reg}} = 0.05$ 后，四阶阵在低频自动回退至一/二阶水平，将 $\mathrm{WNG}/Q$ 稳守在 $-12.03\ \mathrm{dB}$（$Q = 32$ 时净 WNG 约 $+3.0\ \mathrm{dB}$）。**失效边界**：若 $\lambda_{\mathrm{reg}}$ 设得过大，虽可抬高 WNG，却会提前压塌中高频高阶模态响应 $h_l^{\mathrm{reg}}$，浪费多胶囊分辨力（见 [E14-16](#e14-16)）。

<a name="sec-14-3"></a>

### 14.3 三维声场旋转与头部追踪坐标变换

把麦克风阵戴到头上后，只要佩戴者随手转头 $30^\circ$，常规桌面波束形成器就会同时挨上三重打击：第一，指向正前方的固定波束主瓣被头颅整体带偏 $30^\circ$，立刻错失面前说话人；第二，自适应波束按旧姿态学出的噪声协方差 $\mathbf R_{nn}$ 瞬间过时，原本对准干扰源的空间零陷全部打偏，重新收敛前降噪大幅退化；第三，人体头颅与耳廓的非对称散射会随方位改变各麦的幅度流形，无法像自由场线阵那样仅靠调节通道延时就把波束转回原位。这正是全景声球谐旋转与头追坐标变换不可替代的原因。

#### 欧拉角串联旋转矩阵与零阶全向不变性

FOA 之所以成为全景声制作与虚拟现实渲染的工业基石，核心优势在于：**要在三维空间任意旋转整个声场，无需知道房间里有多少个声源，也不必先做声源分离，只需对四通道 B-format 向量做一次 $4 \times 4$ 实正交矩阵乘法。** 原因就在式(14-2)的几何结构里：$W = p$ 是标量，在绕原点的任意旋转下保持不变；而 $[X, Y, Z]^\top = p\vec n_{\mathrm{src}}$ 与三维笛卡尔位置向量具有完全相同的正交旋转变换律。

采用右手系内旋 $Z$-$Y$-$X$ 欧拉角约定（$\mathrm{SO}(3)$ 旋转群与四元数插值详见[附录 C §18.1](18_appendix-advanced-math.md#sec-18-1)）。为避免与 §14.2 胶囊指向性系数 $\alpha$ 及 §14.7 参考混合比例 $\beta$ 混淆，本节将偏航角（Yaw，绕 $+z$ 轴）、俯仰角（Pitch，绕 $+y$ 轴）与翻滚角（Roll，绕 $+x$ 轴）记作 $(\phi_z, \phi_y, \phi_x)$。三个基本轴旋转矩阵为：

$$\begin{aligned}
\mathbf R_z(\phi_z)&=\begin{bmatrix}
\cos\phi_z & -\sin\phi_z & 0\\
\sin\phi_z & \cos\phi_z & 0\\
0 & 0 & 1
\end{bmatrix},\\
\mathbf R_y(\phi_y)&=\begin{bmatrix}
\cos\phi_y & 0 & \sin\phi_y\\
0 & 1 & 0\\
-\sin\phi_y & 0 & \cos\phi_y
\end{bmatrix},\\
\mathbf R_x(\phi_x)&=\begin{bmatrix}
1 & 0 & 0\\
0 & \cos\phi_x & -\sin\phi_x\\
0 & \sin\phi_x & \cos\phi_x
\end{bmatrix}.
\end{aligned}\tag{14-7}$$

将三个旋转阵依次相乘得到复合旋转矩阵 $\mathbf R_{\mathrm{scene}} = \mathbf R_z(\phi_z)\mathbf R_y(\phi_y)\mathbf R_x(\phi_x) \in \mathrm{SO}(3)$，其满足 $\mathbf R_{\mathrm{scene}}^\top = \mathbf R_{\mathrm{scene}}^{-1}$ 与 $\det\mathbf R_{\mathrm{scene}} = +1$。在左上角补上标量 $1$ 保持零阶 $W$ 不变，即构成作用于 $\vec b_{\mathrm{WXYZ}}$ 的 $4 \times 4$ 主动旋转阵：

$$\vec b'_{\mathrm{WXYZ}}
=\begin{bmatrix}
1 & \vec 0^\top\\
\vec 0 & \mathbf R_{\mathrm{scene}}(\phi_z,\phi_y,\phi_x)
\end{bmatrix}\vec b_{\mathrm{WXYZ}}.
\tag{14-8}$$

三维有限角旋转不满足交换律：先偏航 $90^\circ$ 再俯仰 $90^\circ$，与先俯仰 $90^\circ$ 再偏航 $90^\circ$ 得到的最终指向不同。工程联调惯性测量单元（Inertial Measurement Unit，IMU）欧拉角或四元数时，需先核对旋转轴顺序。

将上述旋转推广至 $N$ 阶高阶全景声（HOA）时，各球谐阶次 $l = 0, 1, \ldots, N$ 构成彼此独立的不变子空间，不会发生跨阶串扰。整体变换由 $(N + 1)^2 \times (N + 1)^2$ 的分块对角实正交矩阵执行：

$$\mathbf D_{\mathrm{HOA}} = \operatorname{blkdiag}\bigl(1, \mathbf D^{(1)}, \ldots, \mathbf D^{(N)}\bigr).$$

其中第 $l$ 阶 $(2l+1) \times (2l+1)$ 实 Wigner-D 块 $\mathbf D^{(l)}$ 可通过 Ivanic–Ruedenberg 递推从一阶块 $\mathbf D^{(1)}$ 逐阶构造；在 `WXYZ` 通道序下，一阶块精确退化为式(14-8)中的 $\mathbf D^{(1)} = \mathbf R_{\mathrm{scene}}$。

#### 声场主动旋转与佩戴者头部追踪逆旋转

在 XR 头显与空间音频耳机中，最容易写反的符号是**“把虚拟声源主动转过去”与“佩戴者自己扭了头”之间的转置逆关系**。用客厅看电视的日常画面一秒就能想通：假设正前方 $+x_w$ 处（$\vec n_{\mathrm{world}} = [1, 0, 0]^\top$）摆着一台静止的电视，世界系 FOA 向量为 $[1, 1, 0, 0]^\top$。

当你把头向左偏航转过 $\phi_z = +90^\circ$ 时，鼻尖转到了世界 $+y_w$，你的**右耳正好对准了电视**。站在头部局部坐标系里看，电视相对你跑到正右方 $-y_{\mathrm{head}}$（$\vec n_{\mathrm{head}} = [0, -1, 0]^\top$），也就是顺时针转了 $-90^\circ$。因此当头部姿态相对世界系旋转了 $\mathbf R_{\mathrm{head}} = \mathbf R_{\mathrm{scene}}$ 时，将世界固定声场映射到头部坐标系的矩阵必须是其**逆矩阵（正交转置）** $\mathbf R_{\mathrm{head}}^\top$：

$$\vec b_{\mathrm{head}}
=\begin{bmatrix}
1 & \vec 0^\top\\
\vec 0 & \mathbf R_{\mathrm{scene}}^\top(\phi_z,\phi_y,\phi_x)
\end{bmatrix}\vec b_{\mathrm{world}}.
\tag{14-9}$$

一旦代码漏掉式(14-9)旋转块的转置 $^\top$，就会把电视错映射到头部 $+y_{\mathrm{head}}$（左耳），与正确右耳位置相差 $180^\circ$，头越往左转声音越往左跑（见[E14-03](#e14-03)）。

![图172：Ambisonics 头部追踪稳定渲染：为何必须施加逆旋转矩阵 R^T](../figures/fig172_ambisonic_head_tracking_rt.png)

读图 172 可把这一常见工程漏洞看得一清二楚：**子图 (a)** 展示物理真相（电视在 $+x_w$ 不动，头左转 $+90^\circ$ 后右耳正对电视）；**子图 (b)** 施加正确逆旋转 $\mathbf R^\top$，虚拟声像稳稳锚定在右耳；**子图 (c)** 演示漏写转置误用 $\mathbf R$ 的后果——声像瞬间反跑 $180^\circ$ 跳到左耳。读者可打开[实时链路与可穿戴通透/头追实验室](../assets/readme/lab/pipeline-lab.html?tab=wearable)切换偏航角亲自验证。

把旋转后的声场送入双耳头相关冲激响应（HRIR）卷积渲染前，还需核对两项工程边界：第一，校验 `SOFA`（AES69-2022）测量文件的球面或笛卡尔坐标属性及双耳极性，防止角度被误读为米制坐标或左右耳颠倒；第二，将姿态传感、无线传输与音频缓冲构成的“动作到声音（Motion-to-Sound）”总延迟压在动态感知容限内，否则快速转头时的角度滞后会破坏声像世界锁定感（定量核算见 [E14-15](#e14-15)）。

<a name="sec-14-4"></a>

### 14.4 有功声强、总声能密度与参数化空间音频（DirAC）

#### 欧拉动量方程下的声压—振速相位与方向正负号

只靠四路一阶球谐信号做线性波束解码（如虚拟心形扬声器馈送），空间主瓣较宽，重放时容易出现声像展宽与高频染色。Pulkki（2007）提出的**定向音频编码（Directional Audio Coding，DirAC）**开辟了另一条参数化路径：人耳在同一时刻、同一临界频带内通常只分辨一个主导波达方向外加一层环绕扩散感，因此可以在短时傅里叶变换（STFT）每个时频格点 $(k, \ell)$ 上，直接由原点声压相量 $p \in \mathbb{C}$ 与三维质点振速相量 $\vec u = [u_x, u_y, u_z]^\top \in \mathbb{C}^3$ 算出能量输运方向及无方向混响占比。

本节记号统一约定：$\vec u$ 专指声学质点振速相量（单位 $\mathrm{m/s}$），而声源、胶囊与扬声器的无量纲单位方向向量分别记作 $\vec n_{\mathrm{src}}, \vec u_q, \vec u_\ell$。在线性无黏流体中，牛顿第二定律给出时域欧拉动量方程 $\rho_0 \partial_t \vec u = -\nabla p$（$\rho_0$ 为媒质静态密度）。在逆变换时间因子 $e^{+\mathrm{j}\omega t}$ 下，对时间求导对应乘以 $+\mathrm{j}\omega$，于是频域动量方程为 $+\mathrm{j}\omega\rho_0\vec u = -\nabla p$。

考察一列从声源方向 $\vec n_{\mathrm{src}}$ 入射的平面波，其波前沿 $\vec d_{\mathrm{prop}} = -\vec n_{\mathrm{src}}$ 传播。按照[第 3 章 §3.1 导向矢量相位约定](03_array-geometry.md#sec-3-1)，靠近声源处相位超前，空间相位为 $\varphi = \kappa\vec n_{\mathrm{src}}^\top\vec r$，声压分布为 $p(\vec r) = p_0 e^{\mathrm{j}\varphi}$。

对其求空间梯度得 $\nabla p = +\mathrm{j}\kappa \vec n_{\mathrm{src}} p$，代入频域动量方程得 $+\mathrm{j}\omega\rho_0\vec u = -\mathrm{j}\kappa\vec n_{\mathrm{src}} p$。两边同除以 $\mathrm{j}\omega\rho_0$ 并代入 $\kappa / \omega = 1/c$，得到质点振速与 FOA 偶极分量的对应关系：

$$\begin{aligned}
\vec u
&=-\frac{p}{\rho_0 c}\vec n_{\mathrm{src}}
=+\frac{p}{\rho_0 c}\vec d_{\mathrm{prop}}\\
&=-\frac{1}{\rho_0 c}\begin{bmatrix}X & Y & Z\end{bmatrix}^\top.
\end{aligned}\tag{14-10}$$

式(14-10)厘清了声学文献中最容易混淆的两组正负号：物理质点振速 $\vec u$ 与声压同相时指向**声能流传播方向** $\vec d_{\mathrm{prop}}$，而 FOA 的 $[X, Y, Z]^\top = p\vec n_{\mathrm{src}}$ 指向**声源所在方向** $\vec n_{\mathrm{src}} = -\vec d_{\mathrm{prop}}$。

定义复声强 $\vec I_c = \frac{1}{2}p^*\vec u = \vec I_a + \mathrm{j}\vec I_r$，结合中学波动物理与水流画面就能分开它的实部与虚部。在纯行波中，空气压强 $p$ 与质点振速 $\vec u$ 步调完全同相，乘积 $p^*\vec u$ 为纯实数（$\vec I_r = \vec 0$），对应**时间平均有功声强（Active Intensity）** $\vec I_a$——像稳定向下游奔流的河水，把声能实实在在运往远处。

在纯驻波或近场中，$p$ 与 $\vec u$ 相差 $90^\circ$（好比单摆到达最高点时速度为零），乘积变为纯虚数（$\vec I_a = \vec 0$），对应**无功声强（Reactive Intensity）** $\vec I_r$——像澡盆里来回晃荡的浪花，局部起伏很剧烈却没有任何净水量流到盆外。再将势能密度与动能密度相加，写出**时间平均总声能密度** $E$：

$$\begin{aligned}
\vec I_a&=\frac{1}{2}\operatorname{Re}\{p^*\vec u\},\\
\vec I_r&=\frac{1}{2}\operatorname{Im}\{p^*\vec u\},\\
E&=\frac{|p|^2}{4\rho_0 c^2}+\frac{\rho_0\|\vec u\|_2^2}{4}.
\end{aligned}\tag{14-11}$$

式中的系数 $1/4$ 由两处 $1/2$ 相乘而来：正弦峰值模平方转为时间均方值带来一个 $1/2$，而瞬时势能密度 $\frac{p^2(t)}{2\rho_0 c^2}$ 与瞬时动能密度 $\frac{1}{2}\rho_0\|\vec u(t)\|_2^2$ 本身各带一个物理系数 $1/2$。

用单列自由场行波做一次自检：代入 $\|\vec u\|_2 = |p|/(\rho_0 c)$ 后，势能与动能密度各占 $\frac{|p|^2}{4\rho_0 c^2}$，相加得 $E = \frac{|p|^2}{2\rho_0 c^2}$，而 $\|\vec I_a\|_2 = \frac{|p|^2}{2\rho_0 c} = cE$，说明声能全部以声速 $c$ 向前输运。

记时间平均有功声强为 $\bar{\vec I}_a = \mathbb{E}[\vec I_a]$，只要 $\|\bar{\vec I}_a\|_2 > 0$，指向声源的单位波达方向即为 $\hat{\vec n}_{\mathrm{DOA}} = -\bar{\vec I}_a / \|\bar{\vec I}_a\|_2$。

#### 扩散度 $\psi \in [0, 1]$ 的严格界证明 [★★ 进阶选读]

在房间混响、驻波或多源干涉场中，一部分声能原地来回振荡或相互抵消，净输运速率 $\|\mathbb{E}[\vec I_a]\|_2$ 低于理论上限 $c\,\mathbb{E}[E]$。据此定义无量纲**声场扩散度（Diffuseness）** $\psi$：

$$\psi
=1-\frac{\|\mathbb{E}[\vec I_a]\|_2}{c\,\mathbb{E}[E]}.
\tag{14-12}$$

为什么式(14-12)中的 $\psi$ 对任意复声压、任意三维复振速和任意快拍分布都严格落在 $[0, 1]$ 内？先看单个快拍上的差值 $cE - \|\vec I_a\|_2$。利用实部模长不超过复数乘积模长 $\|\operatorname{Re}\{p^*\vec u\}\|_2 \le |p|\,\|\vec u\|_2$，配方得：

$$\begin{aligned}
cE-\|\vec I_a\|_2
&=\frac{|p|^2}{4\rho_0 c}+\frac{\rho_0 c\|\vec u\|_2^2}{4}
-\frac{1}{2}\|\operatorname{Re}\{p^*\vec u\}\|_2\\
&\ge\frac{|p|^2}{4\rho_0 c}+\frac{\rho_0 c\|\vec u\|_2^2}{4}
-\frac{1}{2}|p|\,\|\vec u\|_2\\
&=\frac{1}{4}\left(\frac{|p|}{\sqrt{\rho_0 c}}
-\sqrt{\rho_0 c}\,\|\vec u\|_2\right)^2\ge 0.
\end{aligned}\tag{14-13}$$

再对多帧快拍取数学期望：由向量范数的凸性（三角 / Jensen 不等式）有 $\|\bar{\vec I}_a\|_2 \le \mathbb{E}[\|\vec I_a\|_2]$，结合式(14-13)的期望不等式 $\mathbb{E}[\|\vec I_a\|_2] \le c\,\mathbb{E}[E]$，串联得 $0 \le \|\bar{\vec I}_a\|_2 \le c\,\mathbb{E}[E]$。只要 $\mathbb{E}[E] > 0$，两边同除以 $c\,\mathbb{E}[E]$ 便证得 $0 \le \psi \le 1$。

从式(14-13)与三角不等式的取等条件可以直接读出两个端点的物理意义：

- 在平均能量有限且大于零时，$\psi = 0$ 的取等条件是：在测点的各个非零能量快拍中，几乎处处有 $\vec u=p\hat{\vec d}/(\rho_0 c)$，其中 $\hat{\vec d}$ 为同一个实单位传播方向。单方向自由场行波满足此条件；多列相干波在单个测点也可能给出相同结果。
- $\psi = 1$ 当且仅当时间平均净有功声强 $\mathbb{E}[\vec I_a] = \vec 0$——既包括各向同性的混响扩散声场，也包括两列等幅反向平面波形成的纯驻波（或声压与振速相差 $90^\circ$ 的纯无功近场）。

例如取 $\rho_0 c = 1$，令两列波沿与 $+x$ 成 $\pm 60^\circ$ 传播，测点声压相量均为 $1$，由式(14-10)得振速 $\vec u_{1,2} = [1/2, \pm\sqrt{3}/2, 0]^\top$。再叠加一列沿 $-x$（$\vec d_{\mathrm{prop},3} = [-1, 0, 0]^\top$）传播、声压为 $-1/2$ 的波，其振速为 $\vec u_3 = (-1/2)[-1, 0, 0]^\top = [+1/2, 0, 0]^\top$。

三波叠加后总声压 $p = 1 + 1 - 1/2 = 3/2$，总振速分量 $u_x = 1/2 + 1/2 + 1/2 = 3/2$、$u_y = \sqrt{3}/2 - \sqrt{3}/2 + 0 = 0$，即 $\vec u = (3/2)\hat{\vec x}$。这里虽有三列波，该测点仍给出 $\psi = 0$。

进一步考察单列稳态平面波与互不相关各向同性扩散场的叠加：设直达波声能密度为 $E_{\mathrm{dir}}$、净有功声强模长为 $c E_{\mathrm{dir}}$；扩散场声能密度为 $E_{\mathrm{diff}}$、平均有功声强为零。

因两场互不相关、交叉项期望为零，总能量密度相加为 $\mathbb{E}[E] = E_{\mathrm{dir}} + E_{\mathrm{diff}}$，净有功声强模长保持 $c E_{\mathrm{dir}}$。定义线性直达扩散声能比 $\mathrm{DDR}_{\mathrm{lin}} = E_{\mathrm{dir}} / E_{\mathrm{diff}}$，代入式(14-12)约去 $c$，得到图 76(c) 的闭式映射：

$$\psi
=1-\frac{c E_{\mathrm{dir}}}{c(E_{\mathrm{dir}}+E_{\mathrm{diff}})}
=\frac{E_{\mathrm{diff}}}{E_{\mathrm{dir}}+E_{\mathrm{diff}}}
=\frac{1}{1+\mathrm{DDR}_{\mathrm{lin}}}.$$

拿到 $(E, \psi, \hat{\vec n}_{\mathrm{DOA}})$ 后，DirAC 解码器在每个时频格点将输入拆成两支：能量占比 $(1 - \psi)E$ 的**直达定向流**按 $\hat{\vec n}_{\mathrm{DOA}}$ 投射到扬声器或对应 HRTF，能量占比 $\psi E$ 的**扩散环境流**经去相关滤波器均匀馈送到四周，兼顾清晰单源定位与自然混响包围感。

这一短时参数化思想已成为国际空间音频标准的核心基础：在 5G 沉浸式语音编解码标准 **3GPP TS 26.253（IVAS）**（2024–2025 年定稿）中，基于 DirAC 演进的**元数据辅助空间音频（MASA）**以 $1$～$2$ 路传输音频搭配低比特率波达方向、扩散度与相干度元数据，支持移动终端实时空间通话；在交互媒体侧，**ISO/IEC 23090-4:2025（MPEG-I 沉浸式音频）**将传统三自由度（3DoF）全景声拓展至含遮挡、衍射与多普勒效应的六自由度（6DoF）渲染。

#### 锚点手算 14-1：单波、同相双波与正交双波的幻象声像与扩散度

为核验相位关系如何改变声强与扩散度，取归一化媒质常数 $\rho_0 = 1$、$c = 1$，逐步手算三种代表性波场（对应函数 `active_intensity_and_diffuseness`）：

1. **单列沿 $+x$ 传播的平面波**：输入 $p = 1$、$\vec u = [1, 0, 0]^\top$。代入式(14-11)得 $\vec I_a = \frac{1}{2}[1, 0, 0]^\top$（模长 $\|\vec I_a\|_2 = 0.5$），总声能密度 $E = \frac{1}{4} + \frac{1}{4} = 0.5$。代入式(14-12)得 $\psi = 1 - \frac{0.5}{0.5} = 0$，识别为无扩散纯行波。

2. **两列等幅正交平面波同相叠加（$\Delta\phi = 0^\circ$）**：第 1 波沿 $+x$ 传播（$p_1 = 1$、$\vec u_1 = [1, 0, 0]^\top$），第 2 波沿 $+y$ 传播且同相（$p_2 = 1$、$\vec u_2 = [0, 1, 0]^\top$）。线性叠加后总声压 $p = 2$，总振速 $\vec u = [1, 1, 0]^\top$（$\|\vec u\|_2^2 = 2$）。逐项代入得：

    $$\begin{aligned}
    \vec I_a&=\frac{1}{2}\operatorname{Re}\{2\times[1,1,0]^\top\}
    =[1,1,0]^\top,\\
    \|\vec I_a\|_2&=\sqrt{2},\qquad
    E=\frac{|2|^2}{4}+\frac{2}{4}=1.5,\\
    \psi&=1-\frac{\sqrt{2}}{1.5}
    =1-\frac{2\sqrt{2}}{3}\approx 0.057191.
    \end{aligned}$$

    能流方向指向 $[1, 1, 0]^\top / \sqrt{2}$，即夹在两波正中间的 **$45^\circ$ 幻象方向（Phantom Direction）**。同时因两波在原点声压相长干涉（$|p|^2 = 4 > 2$），势能密度（$1.0$）超过动能密度（$0.5$），式(14-13)中的平方项非零，使瞬时扩散度呈现 $\psi \approx 0.057191$ 的微小非零值。

3. **两列等幅正交平面波正交相移叠加（$\Delta\phi = 90^\circ$）**：保持第 1 波不变，令第 2 波超前 $90^\circ$，即 $p_2 = \mathrm{j}$、$\vec u_2 = [0, \mathrm{j}, 0]^\top$。叠加后总声压 $p = 1 + \mathrm{j}$（$|p|^2 = 2$），总振速 $\vec u = [1, \mathrm{j}, 0]^\top$（$\|\vec u\|_2^2 = 2$）。展开共轭乘积 $p^*\vec u = (1 - \mathrm{j})[1, \mathrm{j}, 0]^\top = [1 - \mathrm{j},\ 1 + \mathrm{j},\ 0]^\top$：

    $$\begin{aligned}
    \vec I_a&=\frac{1}{2}\operatorname{Re}\{p^*\vec u\}
    =[0.5,0.5,0]^\top,\\
    \vec I_r&=\frac{1}{2}\operatorname{Im}\{p^*\vec u\}
    =[-0.5,+0.5,0]^\top,\\
    \|\vec I_a\|_2&=\frac{1}{\sqrt{2}},\qquad E=0.5+0.5=1.0,\\
    \psi&=1-\frac{1/\sqrt{2}}{1.0}
    =1-\frac{1}{\sqrt{2}}\approx 0.292893.
    \end{aligned}$$

**这个例子说明了什么？** 把两列正交波的相对相位从 $0^\circ$ 改为 $90^\circ$ 后，幻象能流方位角仍指在 $45^\circ$，但一部分耦合能量转化为横向吞吐的无功声强 $\vec I_r = [-0.5, +0.5, 0]^\top$，使扩散度从 $0.057191$ 升至 $0.292893$。若两波跨帧互不相关，长窗统计平均也收敛到 $1 - 1/\sqrt{2} \approx 0.292893$，完整相位曲线见图 76(a)(b)。

**结论在哪些条件下不成立？** 单主方向 DirAC 模型在每个时频格点上只画得出**一支总能流箭头** $\vec I_a$，好比只用一只风向标去概括两股同时涌来的水流。当两股正交水流（沿 $+x$ 与 $+y$）同时汇聚，总箭头只指向两者中间的 $45^\circ$ 幻象方向，实际上那个方向并没有人说话；当两股等强说话声迎面相撞（沿 $+x$ 与 $-x$），相反能流抵消归零（$\mathbb{E}[\vec I_a] = \vec 0$、$\psi = 1$），解码器便会把两路清晰人声错判成纯混响扩散声（见 [E14-05](#e14-05)）。

#### 图 76 解读与参数化空间编码的多源失效边界

![图76：FOA 声强参数化分析：双波干涉、扩散度映射与开球模态边界](../figures/fig76_foa_intensity_diffuseness.png)

读图 76 时，可沿四个子图的横纵轴依次核对双波干涉、混响映射与球阵频带边界：

- **子图 (a) 正交等幅双波的声强模与总声能**：横轴为相对相位差 $\Delta\phi \in [0^\circ, 180^\circ]$，纵轴为归一化媒质（$\rho_0 = 1, c = 1$）下的声能密度与声强模值。蓝色实线 $E(\Delta\phi) = 1 + \frac{1}{2}\cos\Delta\phi$ 与红色虚线 $\|\vec I_a(\Delta\phi)\|_2 = \frac{\sqrt{2}}{2}(1 + \cos\Delta\phi)$ 上标出 $0^\circ$ 与 $90^\circ$ 两组手算锚点；当 $\Delta\phi \to 180^\circ$ 时，原点处于声压波节（$p = 0$），有功声强归零，但质点振速动能仍保留 $E = 0.5$。
- **子图 (b) 相位干涉诱发的瞬时扩散度变化**：横轴为相位差 $\Delta\phi$，纵轴为瞬时扩散度 $\psi \in [0, 1]$。紫色实线从 $0^\circ$ 时的 $0.057$ 平滑升至 $90^\circ$ 时的 $0.293$，并在 $180^\circ$ 处触顶 $1.000$，说明实用 DirAC 编码器需在短时窗内平滑 $\vec I_a$ 与 $E$ 以抑制单帧跳变。
- **子图 (c) 直达扩散声能比（DDR）映射**：横轴为 $\mathrm{DDR} = 10\log_{10}(E_{\mathrm{dir}}/E_{\mathrm{diff}})$（范围 $-15$～$+20\ \mathrm{dB}$），纵轴为统计扩散度 $\psi$。绿色实线绘出 $\psi = 1/(1 + \mathrm{DDR}_{\mathrm{lin}})$，竖向点线标出 $\mathrm{DDR} = 0\ \mathrm{dB}$ 时 $\psi = 0.5$ 的分界点。注意这里的声能比 $\mathrm{DDR}$ 区别于[第 2 章 §2.4.3](02_basics-signal-model.md#sec-2-4-3)按冲激响应早晚时段积分定义的直达混响比 $\mathrm{DRR}$。
- **子图 (d) 开球四面体阵列径向模态幅度**：横轴为无量纲波数孔径积 $\kappa R \in [0.05, 4.5]$，纵轴为开球径向模态幅度增益 $|b_l(\kappa R)|$。蓝色实线 $|b_0(\kappa R)|$ 从直流 $1.0$ 回落并在红色点线 $\kappa R = \pi$ 处跌入零点；橙色虚线 $|b_1(\kappa R)|$ 在低频趋零、在 $\kappa R \approx 2.08$ 处达峰约 $0.436$，随后在 $\kappa R \approx 4.493$（$\tan(\kappa R) = \kappa R$）跌入首个偶极零点，框定了紧凑球阵的有效工作频段。

#### 高阶全景声（HOA）扬声器解码与双频段 $\max\text{-}r_E$ 权重 [★★ 进阶选读]

从上一小节看到，单主方向参数化模型（DirAC）在两个等响说话人同时发声时会坍缩出幻象方向或把声音错判成纯混响。当录音棚、影院或穹顶多扬声器系统需要同时忠实回放多声源与复杂声场、而又不想依赖时变 DOA 判决时，工程上便走向另一条线性路径——**高阶全景声（HOA）多扬声器解码**：用固定矩阵 $\mathbf D$ 把 $K = (N+1)^2$ 路球谐通道直接分配到四周 $L$ 支物理扬声器上（完整理论见 Zotter 与 Frank 2019 年专著）。

设 $L$ 支扬声器位于单位方向 $\{\vec u_\ell\}_{\ell=1}^L$、实馈送增益向量为 $\vec d = [d_1, \ldots, d_L]^\top$，$N$ 阶 HOA 扬声器球谐采样矩阵记为 $\mathbf Y_L \in \mathbb{R}^{L \times K}$。面对从均匀球面到不规则影院的各类排布，工程中形成了四类代表性线性解码矩阵 $\mathbf D \in \mathbb{R}^{L \times K}$：

| 解码器 | 核心公式（N3D 口径） | 适用扬声器布局 | 优势与局限 |
|---|---|---|---|
| **采样解码器（SAD）** | $\mathbf D_{\mathrm{SAD}} = \mathbf Y_L / L$ | 均匀球面 $t$-design（$t \ge 2N$） | 无需矩阵求逆；若用 SN3D 须带阶次列因子（如一阶 $[1,3,3,3]/L$） |
| **模式匹配（MMD）** | $\mathbf D_{\mathrm{MMD}} = \mathbf Y_L(\mathbf Y_L^\top\mathbf Y_L)^{-1}$ | $L \ge K$ 且列满秩的近似规则阵 | 精确还原至 $N$ 阶球谐；缺下半球时条件数恶化，易生反相大增益 |
| **能量保持（EPAD）** | $\mathbf Y_L = \mathbf U\boldsymbol\Sigma\mathbf V^\top \Rightarrow \mathbf D_{\mathrm{EPAD}} \propto \mathbf U\mathbf V^\top$ | $L \ge K$ 的不规则阵（Zotter 等，2012） | 强制列正交，无需反转小奇异值，同幅平面波总馈送能量方向无关 |
| **全向解码（AllRAD）** | $\mathbf D_{\mathrm{AllRAD}} = \mathbf G_{\mathrm{VBAP}}\,\mathbf D_{\mathrm{virt}}$ | 任意不规则影院布局（Zotter & Frank，2012） | 先解码至虚拟均匀 $t$-design，再经矢量幅度声像平移（VBAP）映射物理三角组，底部空洞置虚拟吸声点 |

需要留意两项使用前提：第一，SAD 表格中的 $\mathbf Y_L / L$ 采用球面均方归一的实 N3D 球谐（输入系数须同口径）；若沿用 SN3D，一阶正四面体满足 $\mathbf Y_L^\top\mathbf Y_L / L = \operatorname{diag}(1, 1/3, 1/3, 1/3)$，模式匹配列因子应为 $[1, 3, 3, 3]/L$ 而非裸 $1/L$。第二，EPAD 保留完整 $K$ 维模态要求 $L \ge K$；若 $L < K$，应先选定缩减基并在该子空间内构造解码器。

表中的 **VBAP（Vector Base Amplitude Panning，矢量幅度声像平移）** 将任意虚拟目标方向分解到包围它的最近三支（三维）或两支（二维）物理扬声器上，从而把虚拟规则阵的馈送能量平滑投影到不规则影院扬声器上。

**EPAD 如何保持馈送能量**：由薄奇异值分解 $\mathbf Y_L = \mathbf U\boldsymbol\Sigma\mathbf V^\top$ 知 $\mathbf U^\top\mathbf U = \mathbf V^\top\mathbf V = \mathbf I_K$。令 $\mathbf D_{\mathrm{EPAD}} = c_0\mathbf U\mathbf V^\top$ 舍去 $\boldsymbol\Sigma$，可得列正交解码阵 $\mathbf D_{\mathrm{EPAD}}^\top\mathbf D_{\mathrm{EPAD}} = c_0^2\mathbf I_K$。

对任意方向的单位平面波 N3D 系数 $\vec b$，由 §14.2 加法定理知其总模平方恒为 $\|\vec b\|_2^2 = \sum_{l=0}^N (2l+1)P_l(1) = K$。扬声器馈送增益的平方和为：

$$\begin{aligned}
\|\vec d\|_2^2
&=\|\mathbf D_{\mathrm{EPAD}}\vec b\|_2^2
=\vec b^\top\bigl(c_0^2\mathbf V\mathbf U^\top\mathbf U\mathbf V^\top\bigr)\vec b\\
&=c_0^2\|\vec b\|_2^2
=c_0^2 K,
\end{aligned}$$

这个平方和与入射方向无关，计算也无需反转小奇异值。各扬声器的声场相互作用可忽略、辐射效率相当时，它才近似正比于总声功率。实际重放中的相干叠加还取决于各路声场的相位与传播条件。参见 [Zotter、Pomberger 与 Noisternig，2012，§4 和式(30)–(31)](https://doi.org/10.3813/AAA.918490)。

在实际重放中，Ambisonics 解码器还常按频段对不同阶次施加模态权重（Basic、$\max\text{-}r_E$ 与 in-phase）。在约 $700\ \mathrm{Hz}$ 以下，声波波长大于头宽，各扬声器声压在听者耳畔**相干相加**，人耳靠两耳相位差定位，解码器取全 $1$ 权重（**Basic 解码**）以精确还原 **Gerzon 速度矢量** $\vec r_V = \frac{\sum_\ell d_\ell \vec u_\ell}{\sum_\ell d_\ell}$——此时后方扬声器带的负增益 $d_{\mathrm{rear}} < 0$ 乘上反向向量 $-\vec n_s$ 反而朝前助力。

但在约 $700\ \mathrm{Hz}$ 以上或偏离中心甜区时，多只扬声器声波按**功率非相干叠加**（权重平方 $d_\ell^2 \ge 0$），人耳定位改由 **Gerzon 能量矢量** $\vec r_E$ 主导：Basic 解码原本在正后方的反相负增益一经平方变成正能量 $d_{\mathrm{rear}}^2 > 0$，朝 $-\vec n_s$ 方向把声像生生拽向脑后，引发听感发空与声像漂移。适当衰减高阶权重 $g_l$，便能在主瓣略微展宽的前提下压低反相后瓣、把辐射能量重新聚回目标方向。

设扬声器阵是中心对称的 $D$ 维球面 $3$-design，源方向 $\vec n_s$ 是布局所在空间内的单位向量。二维水平环阵只取水平源方向，三维球阵可取任意三维方向。单位扬声器方向 $\{\vec u_\ell\}_{\ell=1}^L$ 满足一阶与三阶奇次矩归零，即 $\sum_\ell \vec u_\ell = \vec 0$、$\sum_\ell (\vec u_\ell^\top\vec n_s)^2\vec u_\ell = \vec 0$，且二阶各向同性矩为 $\sum_\ell (\vec u_\ell^\top\vec n_s)^2 = L/D$。

据此考察带一阶偶极权重 $g_1 \ge 0$ 的扬声器馈送增益 $d_\ell(\vec n_s) = \frac{1}{L}(1 + D g_1 \vec u_\ell^\top\vec n_s)$（对应 [E14-14](#e14-14) 中的式(14-29)）。用球面 $3$-design 的一至三阶矩展开增益平方和，以及按增益平方加权的方向和：

$$\begin{aligned}
\sum_{\ell=1}^L d_\ell^2
&=\frac{1}{L^2}\sum_{\ell=1}^L\bigl(1
+2D g_1\vec u_\ell^\top\vec n_s
+D^2 g_1^2(\vec u_\ell^\top\vec n_s)^2\bigr)
=\frac{1+D g_1^2}{L},\\
\sum_{\ell=1}^L d_\ell^2\vec u_\ell
&=\frac{1}{L^2}\sum_{\ell=1}^L
2D g_1(\vec u_\ell^\top\vec n_s)\vec u_\ell
=\frac{2g_1}{L}\,\vec n_s.
\end{aligned}$$

两式相除约去 $1/L$，得到 **Gerzon 能量矢量**闭式 $\vec r_E = \frac{\sum_\ell d_\ell^2\vec u_\ell}{\sum_\ell d_\ell^2} = \frac{2g_1}{1 + D g_1^2}\vec n_s$（见式(14-29)）。对模长 $f(g_1) = \frac{2g_1}{1 + D g_1^2}$ 求导并令分子为零，即可求得最大化能量聚焦度 $\|\vec r_E\|_2$ 的最优一阶权重 $g_1^\star$：

$$f'(g_1)
=\frac{2(1+D g_1^2)-2g_1(2D g_1)}{(1+D g_1^2)^2}
=\frac{2(1-D g_1^2)}{(1+D g_1^2)^2}=0
\;\;\Longrightarrow\;\;
g_1^\star=\frac{1}{\sqrt{D}}.$$

因此，二维环阵（$D = 2$）的一阶 $\max\text{-}r_E$ 精确权重为 $g_1^\star = 1/\sqrt{2} \approx 0.7071$，三维球阵（$D = 3$）则为 $g_1^\star = 1/\sqrt{3} \approx 0.5774$，此时能量矢量模长同步达到峰值 $\|\vec r_E\|_{\max} = 1/\sqrt{D}$。推广到任意三维 $N$ 阶 HOA（阶次统一记为 $l = 0, 1, \ldots, N$），三族经典模态权重分别为（$\max\text{-}r_E$ 近似式见 Zotter & Frank，2012）：

$$\begin{aligned}
g_l^{\mathrm{basic}} &= 1,\qquad
g_l^{\max\text{-}r_E}
\approx P_l\!\left(\cos\frac{137.9^\circ}{N+1.51}\right),\\
g_l^{\mathrm{in\text{-}phase}}
&= \frac{N!(N+1)!}{(N-l)!(N+l+1)!},\qquad l=0,1,\ldots,N.
\end{aligned}$$

代入 $N = 1$ 即可逐项验算三维权重：Basic 给出 $g_1 = 1$；$\max\text{-}r_E$ 近似式给出 $g_1 \approx \cos 54.94^\circ \approx 0.5744$，紧贴精确勒让德根 $1/\sqrt{3} \approx 0.5774$；同相（in-phase）公式给出 $g_1 = \frac{1!\cdot 2!}{0!\cdot 3!} = 1/3$。

检验同相权重的正后方增益（$\vec u_\ell = -\vec n_s$）：$1 + 3(1/3)(-1) = 0$，因此所有扬声器馈送增益均非负（二维一阶同相权重为 $g_1 = 1/2$）。下表的半功率主瓣宽度和后方振幅以各自的前向峰值为基准。后方馈送功率的变化采用共同的零阶增益 $1/L$，直接比较两种解码的后方馈送（见 [E14-14](#e14-14)）。

| 模态权重族 | 一阶 3D 权重与主瓣宽度（$-3\ \mathrm{dB}$） | 旁瓣与甜区大小 | 典型适用场景 |
|---|---|---|---|
| **Basic**（全 $1$） | $g_1 = 1.000$；最窄主瓣（$104.9^\circ$） | 较强反相后瓣（$-0.50$）；甜区最小 | $< 700\ \mathrm{Hz}$ 低频速度矢量（$\vec r_V$）段与严格中心点听音 |
| **$\max\text{-}r_E$** | $g_1 = 1/\sqrt{3} \approx 0.577$；主瓣适中（$114.9^\circ$） | 归一化后方振幅 $-0.268$，等零阶增益时后方馈送功率比 Basic 低 $8.73\ \mathrm{dB}$；甜区中等 | $> 700\ \mathrm{Hz}$ 中高频段双频带解码、录音棚与 VR 球阵 |
| **in-phase**（同相） | $g_1 = 1/3 \approx 0.333$；主瓣最宽（$131.1^\circ$） | 零反相负瓣（全阵增益 $\ge 0$）；甜区最宽 | 大型音乐厅、穹顶与多人偏心坐席影院重放 |

实际部署时，需注意不要把二维环阵的 $1/\sqrt{2}$ 权重误套到三维球阵上，否则会放大后向反相串扰；另外，在约 $700\ \mathrm{Hz}$ 处做 Basic 到 $\max\text{-}r_E$ 双频带交越时，须配合相位匹配分频并乘以扩散场能量补偿因子，否则高低频衔接处会出现响度台阶。至于如何将高频幅度放宽思想推广到耳机双耳渲染（HOA-MagLS 与可穿戴传声器域 BSM-MagLS 的对比），我们将在 §14.6 引入双耳幅度最小二乘后再集中展开。

<a name="sec-14-5"></a>

### 14.5 可穿戴非规则小孔径阵列与双耳信号匹配（BSM）

#### 眼镜腿、耳机壳体散射与双耳信号匹配目标函数

进入可穿戴双耳处理前，先划清本节**双耳信号匹配（Binaural Signal Matching，BSM）**与[第 5 章 §5.5](05_beamforming.md#sec-5-5)及[§5.9](05_beamforming.md#sec-5-9)中**双耳 LCMV / MVDR** 的任务边界。双耳 LCMV / MVDR 面向助听器与嘈杂会谈增强，假定已知目标与强干扰方向，利用实时噪声协方差自适应抑噪；BSM 则面向 AR/VR 头显与智能眼镜的全景采集回放，不针对单一说话人打零陷，而是用一组时不变滤波器在整个三维方向网格上逼近佩戴者的自由场双耳 HRTF 流形。

当我们从规则球面麦克风转向智能眼镜、AR 头显或耳戴助听器时，正四面体的球谐正交性随之消失：$M$ 支微型麦克风分散镶嵌在鼻托、前镜框与镜腿上，中间隔着对中高频声波产生强烈遮挡与衍射的人体头颅。

声波遇到人体头颅时究竟是“顺滑绕过去”还是“被挡出声影”，取决于声波波长 $\lambda$ 与头围周长 $2\pi a$ 的比值。类比 §14.2 刚性球散射的无量纲尺度 $\kappa R$ 与[第 1 章 §1.2](01_problem-definition.md#sec-1-2) 的双耳线索，将成人头颅近似为半径 $a \approx 8.75\ \mathrm{cm}$ 的刚性球体（对应 §14.9 图 113(b) 俯视图中的 $a \approx 8.5\ \mathrm{cm}$），引入无量纲波数头径积 $\kappa a = 2\pi a / \lambda$。

当 $\lambda \gg 2\pi a$（$\kappa a \ll 1$）时，长波轻松绕过头颅，近耳与对侧耳声压幅值几乎相等，定位全靠绕行头围的时延差 ITD；当 $\lambda \lesssim 2\pi a$（$\kappa a \gtrsim 1$）时，头颅变成坚硬障板，近耳出现反射增益，对侧耳落入衰减 $10$～$20\ \mathrm{dB}$ 的高频头影区（形成显著 ILD）。令绕射—头影分界条件 $\kappa a = \frac{2\pi f a}{c} = 1$，即可解出头影临界频率：

$$f_{\mathrm{hs}} = \frac{c}{2\pi a}.$$

取声速 $c = 343\ \mathrm{m/s}$ 与成人标准头半径 $a \approx 8.75\ \mathrm{cm}$（头围 $2\pi a \approx 55.0\ \mathrm{cm}$），算得 $f_{\mathrm{hs}} \approx 624\ \mathrm{Hz}$（约 $620\ \mathrm{Hz}$）；若代入图 113(b) 标注的 $a \approx 8.5\ \mathrm{cm}$，则对应约 $642\ \mathrm{Hz}$。

例如在 $200\ \mathrm{Hz}$ 处（$\lambda \approx 1.72\ \mathrm{m}$），$\kappa a \approx 0.32 \ll 1$，声波完整绕过头颅；而在 $4000\ \mathrm{Hz}$ 处（$\lambda \approx 8.6\ \mathrm{cm} \approx a$），$\kappa a \approx 6.4 \gg 1$，头影效应极为显著。

对照下文 §14.9 **图 113(b)** 可以看清：智能眼镜前框上的 $4$ 支蓝色**镜框微麦（$M = 4$）**位于额前弧线上，既不在球心也不在耳道口，侧向入射波到达前框微麦与左耳 `L`（近耳）、右耳 `R`（头影区）时经历截然不同的绕射衰减与延时。**失效边界**：在 $f > f_{\mathrm{hs}} \approx 620\ \mathrm{Hz}$ 的语音中高频段，若直接套用自由场平面波导向矢量而忽略头颅散射，双耳幅度差与相位差都会出现系统性失配。

那么，怎样用非规则机身观测 $\vec x(f) \in \mathbb{C}^{M \times 1}$，线性组合出与佩戴者左耳（$e = \mathrm{L}$）和右耳（$e = \mathrm{R}$）鼓膜入口声压尽量一致的信号 $\hat p_e(f) = \vec w_e^H(f)\vec x(f)$？

**BSM** 给出了一条直接而务实的建模路线：在消声室或边界元仿真中，围绕佩戴者头部选取 $Q$ 个离散方向 $\Omega_1, \ldots, \Omega_Q$。固定频率 $f$（后文暂省 $f$），记第 $q$ 个方向单位源到达机身 $M$ 支麦的流形列向量为 $\vec h(\Omega_q) \in \mathbb{C}^{M \times 1}$，到达目标耳的真实 HRTF 复响应为 $p_e(\Omega_q) \in \mathbb{C}$。将 $Q$ 个方向拼成矩阵 $\mathbf H \in \mathbb{C}^{M \times Q}$ 与目标耳列向量 $\vec p_e \in \mathbb{C}^{Q \times 1}$：

$$\begin{aligned}
\mathbf H&=\bigl[\vec h(\Omega_1),\ldots,\vec h(\Omega_Q)\bigr]
\in\mathbb{C}^{M\times Q},\\
\vec p_e&=\bigl[p_e(\Omega_1),\ldots,p_e(\Omega_Q)\bigr]^\top
\in\mathbb{C}^{Q\times 1}.
\end{aligned}\tag{14-14}$$

核对本书共轭内积约定下的转置共轭关系：对第 $q$ 个方向，合成输出为 $\hat p_e(\Omega_q) = \vec w_e^H \vec h(\Omega_q)$。将全部 $Q$ 个方向排成行向量写作 $\hat{\vec p}_e^\top = \vec w_e^H \mathbf H$，对等式两边同时取共轭转置 $H$（注意乘积顺序翻转且 $(\hat{\vec p}_e^\top)^H = \hat{\vec p}_e^*$），直接化为 **$\mathbf H^H \vec w_e = \hat{\vec p}_e^*$**。

因此，在以列向量 $\vec w_e$ 为未知数的矩阵方程中，$\mathbf H^H \vec w_e$ 逼近的是目标耳响应的**复共轭向量 $\vec p_e^*$**；若漏掉共轭星号，合成相位将整体翻转，使左右耳超前滞后关系反号。

#### 复数最小二乘（BSM-LS）的正规方程推导

引入非负方向求积权重对角阵 $\mathbf W_\Omega = \operatorname{diag}(w_{\Omega,1}, \ldots, w_{\Omega,Q})$（用于补偿球面非均匀网格面积或加权正前方视野）以及遵循全书 N6 规范的绝对对角加载系数 $\varepsilon \ge 0$（抑制自噪声放大，避免与前文波长 $\lambda$ 撞号），构造**复数最小二乘双耳信号匹配（BSM-LS）**代价函数：

$$\begin{aligned}
J_{\mathrm{LS}}(\vec w_e)
&=\bigl(\mathbf H^H\vec w_e-\vec p_e^*\bigr)^H
\mathbf W_\Omega\bigl(\mathbf H^H\vec w_e-\vec p_e^*\bigr)\\
&\quad+\varepsilon\|\vec w_e\|_2^2.
\end{aligned}\tag{14-15}$$

将式(14-15)完全展开为关于 $\vec w_e$ 和 $\vec w_e^H$ 的二次型：

$$\begin{aligned}
J_{\mathrm{LS}}(\vec w_e)
&=\vec w_e^H\bigl(\mathbf H\mathbf W_\Omega\mathbf H^H
+\varepsilon\mathbf I_M\bigr)\vec w_e\\
&\quad-\vec w_e^H\mathbf H\mathbf W_\Omega\vec p_e^*
-\vec p_e^\top\mathbf W_\Omega\mathbf H^H\vec w_e\\
&\quad+\vec p_e^\top\mathbf W_\Omega\vec p_e^*.
\end{aligned}$$

按[第 0 章 §0.4](00_math-foundations.md#sec-0-4)与[附录 A §16.3](16_appendix-symbols-math.md#sec-16-3)的 Wirtinger 复梯度法则，将 $\vec w_e$ 视为常数对共轭向量 $\vec w_e^*$ 求偏导，记加权 Gram 阵为 $\mathbf G = \mathbf H\mathbf W_\Omega\mathbf H^H$、右端向量为 $\vec b_e = \mathbf H\mathbf W_\Omega\vec p_e^*$：

$$\frac{\partial J_{\mathrm{LS}}}{\partial \vec w_e^*}
=(\mathbf G+\varepsilon\mathbf I_M)\vec w_e-\vec b_e=\vec 0.$$

当正规矩阵 $\mathbf A = \mathbf G + \varepsilon\mathbf I_M$ 严格正定时，两边左乘 $\mathbf A^{-1}$ 得到唯一全局最优闭式解：

$$\begin{aligned}
\mathbf A
&=\mathbf G+\varepsilon\mathbf I_M,\\
\vec w_{e,\mathrm{LS}}
&=\mathbf A^{-1}\vec b_e
=\mathbf A^{-1}\mathbf H\mathbf W_\Omega\vec p_e^*.
\end{aligned}\tag{14-16}$$

在约 $1.5\ \mathrm{kHz}$ 以下的中低频段，声波波长大于头宽，HRTF 相位跨方向变化平缓且人耳对低频 ITD 高度敏感，式(14-16)能够同时高精度还原相位差与幅度包络。然而一旦频率跨过 $1.5$～$2\ \mathrm{kHz}$，复数线性拟合就会出现严重的幅度塌陷（见图 173）。

![图173：可穿戴双耳信号匹配：高频相位失配诱发的幅值坍缩与 MagLS 恢复几何](../figures/fig173_wearable_bsm_phase_collapse.png)

读图 173 可提前看穿 §14.5 到 §14.6 的核心转折：**子图 (a)** 展示智能眼镜非规则微麦（镜框蓝点）远离耳道口 $p_{\mathrm{L}}, p_{\mathrm{R}}$，高频入射波经头颅散射在对侧形成 $-10$～$-20\ \mathrm{dB}$ 头影区且跨方向相位急剧缠绕；**子图 (b)** 在复平面中并排对比两种拟合策略——当固定复目标在 $-1$ 而低维阵列只能输出正实轴时，BSM-LS 宁可把幅值压到 $0$（误差 $1$ 远小于输出 $+1$ 时的误差 $4$），而 BSM-MagLS 把目标放宽为整条虚线圆周 $|z| = m_{e,q}$，将输出沿射线投影到圆周 $+1$，一举救回响度。

还需关注目标声学模型自身的个体失配边界。式(14-14)假定目标耳响应 $\vec p_e$ 与佩戴者解剖结构一致；若直接套用 KEMAR 等标准人工头的非个性化 HRTF，水平左右方位虽可借 ITD/ILD 维持大致准确，但 $6$～$12\ \mathrm{kHz}$ 耳廓反射陷波频点会因耳廓形态差异而偏移，在等时差—等声级差的**混淆锥**上诱发**前后混淆**与**俯仰角坍缩**。为此，实用空间音频系统常将动态头部追踪（借转头时的 ITD 动态梯度解歧义）与 3D 耳廓扫描、人体测量近邻筛选或边界元（BEM）个性化建模结合起来。

围绕智能眼镜与随身可穿戴阵列，公开数据集与抗头动算法已形成清晰的工程参照：

| 基准或方法 | 硬件形态 | 解决的核心问题 | 适用与局限 |
|---|---|---|---|
| **EasyCom**（Donley 等，2021） | $6$ 麦 AR 眼镜 + 第一视角视频 + 6DoF 姿态 | 嘈杂餐厅多人交谈的真实视听增强评测 | 贴近真实头动与混响，固定为单套眼镜几何 |
| **Project Aria**（Engel 等，2023） | $7$ 麦第一视角研究眼镜平台 | 多模态空间音频、声源定位与自中心感知 | 面向研究采集与算法基准，功耗高于消费耳机 |
| **子空间混合波束**（Hafezi 等，2023） | 头戴多麦阵列（ICASSP 2023） | 快速转头导致的噪声协方差非平稳失配 | 结合固定字典波束与主成分自适应后滤，兼顾稳健与敏捷 |
| **抗形变可穿戴阵**（Corey & Singer，2019） | 眼镜与胸前/颈挂联动阵列 | 肢体运动引发的阵元相对坐标形变 | 无需严格刚体固定，但需容忍形变带来的孔径误差 |

上述工作共同说明：在头戴与随身平台上，阵元散射流形标定与非平稳头动适配往往比单纯增加麦克风数量更关键。

<a name="sec-14-6"></a>

### 14.6 高频幅度最小二乘（BSM-MagLS）与交替相位投影

#### 为什么高频相位硬匹配会诱发严重幅度梳状凹坑

为什么 BSM-LS 强行拟合复数相位，反而在高频段引起严重的幅度凹陷？根源在于自由度与孔径的悬殊对比：一副智能眼镜通常只有 $M = 4$ 支麦克风，却要拟合 $Q = 72$ 甚至数百个方向的 HRTF。当频率升至 $4\ \mathrm{kHz}$（波长约 $8.6\ \mathrm{cm}$）以上时，机身阵心与耳道口之间几厘米的位移会使目标耳响应 $p_e(\Omega_q)$ 的相位随方位快速旋转缠绕，低维的 $M$ 维阵列流形无法同时跟踪如此密集的高频相位变化。

从复平面几何代价看原因最直观（对照图 173(b)）：设某方向目标响应为 $-1$（模长 $1$、相位 $180^\circ$），而低维阵列在该方向受几何限制只能输出非负实数。如果强行输出幅度正确的 $+1$，反相误差平方高达 $|1 - (-1)|^2 = 4$；反之，如果求解器**干脆“闭嘴”输出 $0$**，复误差平方 $|0 - (-1)|^2 = 1$ 立刻降为四分之一。因此高频硬凑相位会逼着 BSM-LS 宁可输出 $0$ 也不愿反相输出 $+1$，在相位冲突方向挖出深凹陷，听起来高频发空发暗。

心理声学的**双工理论（Duplex Theory）**给出了物理出路：约 $1.5\ \mathrm{kHz}$ 是纯音精细结构 ITD 行为敏感度减弱的常用尺度（并非神经锁相能力的普遍截止频率），更高频段的定位主要依赖头影与耳廓散射决定的**双耳声级差（ILD）与单耳频谱包络幅度** $|p_e(\Omega_q)|$。

用几何语言翻译，**BSM-MagLS（幅度最小二乘双耳信号匹配）**把每个方向的目标从复平面上的“死点” $p_e(\Omega_q)$，**放宽为以原点为中心、半径等于目标响度 $m_{e,q} = |p_e(\Omega_q)|$ 的整圈圆周**（图 173(b) 绿色虚线圆）。

为何放开高频绝对相位反而能救回空间感？因为 $2\ \mathrm{kHz}$ 以上人耳不再盯住载波绝对相位，而是靠左右耳响度比（ILD）判方位、靠耳廓频谱峰谷（$|p_e(f)|$）辨前后与高低；放开相位后，求解器不再把冲突方向压成零，从而把高频 ILD 对比度与耳廓谱空间线索完整救回（Schörkhuber 等，2018；Madmoni 等，2020 / 2025）。

#### 交替相位投影算法与目标函数单调不增证明 [★★ 进阶选读]

引入自由目标相位向量 $\vec\phi$ 后，将式(14-15)中的固定复目标 $\vec p_e^*$ 替换为带可变相位的目标共轭向量 $\vec m_e \odot e^{-\mathrm{j}\vec\phi}$，其中 $\vec m_e = [m_{e,1},\ldots,m_{e,Q}]^\top \ge 0$，$\odot$ 表示逐元素 Hadamard 乘积（见[附录 A §16.1](16_appendix-symbols-math.md#sec-16-1)）。联合优化目标写为：

$$\begin{aligned}
J_{\mathrm{MagLS}}(\vec w_e,\vec\phi)
&=\bigl\|\mathbf W_\Omega^{1/2}\bigl(\mathbf H^H\vec w_e
-\vec m_e\odot e^{-\mathrm{j}\vec\phi}\bigr)\bigr\|_2^2\\
&\quad+\varepsilon\|\vec w_e\|_2^2.
\end{aligned}\tag{14-17}$$

对任意给定的滤波器 $\vec w_e$，展开第 $q$ 项复误差模平方，由反向三角不等式有下界：

$$\begin{aligned}
\bigl|(\mathbf H^H\vec w_e)_q-m_{e,q}e^{-\mathrm{j}\phi_q}\bigr|^2
&=\bigl|\hat p_e(\Omega_q)-m_{e,q}e^{\mathrm{j}\phi_q}\bigr|^2\\
&\ge\bigl(|\hat p_e(\Omega_q)|-m_{e,q}\bigr)^2,
\end{aligned}$$

当目标幅度 $m_{e,q}$ 和合成幅度 $|\hat p_e(\Omega_q)|$ 均为正时，取等号要求两者相位相同，即 $\phi_q=\angle\hat p_e(\Omega_q)$（按 $2\pi$ 同余）。两种幅度中只要有一种为零，误差就与 $\phi_q$ 无关，可以保留上一步的相位。逐方向选取使误差最小的相位后，式(14-17)化为加权幅度均方误差加正则项。

求解这一非凸问题的交替迭代非常直观，可复用式(14-16)的正规矩阵 $\mathbf A=\mathbf G+\varepsilon\mathbf I_M$，在两步之间来回接力：**第一步“锁靶调旋钮”**——暂时钉死圆周上各方向的靶点相位 $\vec\phi^{(t)}$，用闭式线性方程调出最佳滤波器旋钮 $\vec w_e^{(t+1)}$；**第二步“沿射线滑靶点”**——保持滤波器不变，把每个靶点沿当前合成输出的射线方向滑到圆周上最近的位置 $\phi_q^{(t+1)} = \angle\hat p_e^{(t+1)}(\Omega_q)$：

$$\begin{aligned}
\vec w_e^{(t+1)}&=\mathbf A^{-1}\mathbf H\mathbf W_\Omega
\bigl(\vec m_e\odot e^{-\mathrm{j}\vec\phi^{(t)}}\bigr),\\
\phi_q^{(t+1)}
&=\angle\bigl(\vec w_e^{(t+1)H}\vec h(\Omega_q)\bigr),\\
&\quad q=1,\ldots,Q.
\end{aligned}\tag{14-18}$$

若某方向偶遇 $\vec w_e^{(t+1)H}\vec h(\Omega_q) = 0$，则保持上一轮相位 $\phi_q^{(t+1)} = \phi_q^{(t)}$ 不变。记式(14-17)目标简写为 $J(\vec w, \vec\phi)$，我们来分两步验证目标序列 $J^{(t)} = J(\vec w_e^{(t)}, \vec\phi^{(t)})$ 单调不增：

1. **固定相位更新权重步（锁靶调旋钮）**：当 $\vec\phi^{(t)}$ 固定且正规矩阵 $\mathbf A$ 正定时，$J(\vec w_e,\vec\phi^{(t)})$ 是关于 $\vec w_e$ 的严格凸二次函数，式(14-18)第一式给出唯一极小点，因此 $J(\vec w_e^{(t+1)},\vec\phi^{(t)})\le J^{(t)}$。
2. **固定权重投影相位步（沿射线滑靶点）**：在 $\vec w_e^{(t+1)}$ 固定时，正则项 $\varepsilon\|\vec w_e^{(t+1)}\|_2^2$ 不变，$Q$ 个方向彼此解耦；令 $\phi_q^{(t+1)} = \angle\hat p_e^{(t+1)}(\Omega_q)$ 将每个方向的复误差压至最小下界 $(|\hat p| - m)^2$，故 $J^{(t+1)} \le J(\vec w_e^{(t+1)}, \vec\phi^{(t)})$。

合并两步不等式可得 $J^{(t+1)}\le J^{(t)}$。目标非负，因此目标值序列收敛。当 $\varepsilon=0$、$M=Q$ 且 $\mathbf H$ 可逆时，一步权重更新就能拟合给定的目标相位；当 $\varepsilon\to\infty$ 时，正则项使 $\|\vec w_e\|_2\to0$。正规矩阵在迭代期间固定，可以在循环外做一次 Cholesky 分解。配套 NumPy 程序每轮分别对下三角因子及其共轭转置调用通用线性方程求解器；专用三角求解器可直接利用这些因子的结构。

跨频点求解时，可用上一频点的解初始化，在当前频点继续做局部优化。[Schörkhuber 等，2018，式(12)～(15)](https://pub.dega-akustik.de/DAGA_2018/data/articles/000301.pdf#page=3) 还用统一的复相位旋转缩小相邻两格滤波器之差。

一种高效的逐频递推近似从低频复 LS 解起步，用上一频点的合成相位加上预期相位步进 $\Delta_\phi$ 来初始化当前频点（[Hold 等，2023](https://acris.aalto.fi/ws/portalfiles/portal/104923196/DAGA2023_Holdetal_MagLS_Phase_Continuation.pdf#page=3)）：

$$\phi_q(f_k)=\angle\bigl[\vec w_e^H(f_{k-1})\vec h(\Omega_q,f_{k-1})\bigr]+\Delta_\phi,$$

再配合当前目标幅度做一次线性求解。其中相位增量 $\Delta_\phi$ 可置零，也可利用低频零阶通道估出全方向通用增量或按方向分别估计，从而把低频段的自然群延迟顺滑延续到高频。

在动态头部追踪场景中，头追 BSM 按当前姿态逆旋转目标耳响应网格 $p_e(\mathbf R_{\mathrm{head}}^\top \Omega_q)$ 并更新对应权重即可实现世界锁定渲染（Madmoni 等，2025）。无论采用迭代还是递推路线，都不应在相邻频点间任选相互独立的跳变相位：频域随机相位跳变经 IFFT 转为有限长时域 FIR 后，会诱发明显的**非因果前振铃（Pre-ringing）与截断卷绕伪影**，导出时域滤波核前需完成跨频相位连续化与全局群延迟对齐。

#### 锚点手算 14-2：双麦三方向 BSM-LS 正横零陷与 MagLS 一步恢复

我们用一个横置在镜框前方的 $M = 2$ 支麦克风、$Q = 3$ 个方向的精确手算例子，定量对比 BSM-LS 与 BSM-MagLS 的行为（对应函数 `bsm_ls_weights` 与 `bsm_magls_weights`）。本算例沿用 §14.2 的 SOFA / AmbiX 听者局部方位角约定：左侧端射 $+90^\circ$、正前方正横 $0^\circ$、右侧端射 $-90^\circ$，与[第 3 章 §3.1](03_array-geometry.md#sec-3-1) 顺时针方位角反号。

取等权 $\mathbf W_\Omega = \mathbf I_3$、无正则 $\varepsilon = 0$，设阵列传递矩阵 $\mathbf H$ 与目标耳复响应向量 $\vec p_e$（三方向真实幅度全为 $1$，仅正横 $0^\circ$ 因耳位偏移带有相位翻转 $-1$）为：

$$\mathbf H
=\begin{bmatrix}
1 & 1 & 1\\
\mathrm{j} & 1 & -\mathrm{j}
\end{bmatrix},\qquad
\vec p_e
=\begin{bmatrix}1\\-1\\1\end{bmatrix}.
\tag{14-19}$$

**先算 BSM-LS 闭式解。** 计算 Gram 矩阵 $\mathbf H\mathbf H^H$ 及其 $2 \times 2$ 逆矩阵：第 $(1,1)$ 与 $(2,2)$ 元均为 $1 + 1 + 1 = 3$，第 $(1,2)$ 元为 $1(-\mathrm{j}) + 1(1) + 1(+\mathrm{j}) = 1$，行列式为 $3 \times 3 - 1 \times 1 = 8$，故

$$\mathbf H\mathbf H^H
=\begin{bmatrix}3 & 1\\1 & 3\end{bmatrix},\qquad
(\mathbf H\mathbf H^H)^{-1}
=\frac{1}{8}\begin{bmatrix}3 & -1\\-1 & 3\end{bmatrix}.$$

接着算右端项 $\mathbf H\vec p_e^*$：第一行为 $1 - 1 + 1 = 1$，第二行为 $\mathrm{j} - 1 - \mathrm{j} = -1$，故 $\mathbf H\vec p_e^* = [1, -1]^\top$。代入式(14-16)解出 BSM-LS 权重与三方向合成响应向量 $\hat{\vec p}_{\mathrm{LS}}$：

$$\begin{aligned}
\vec w_{\mathrm{LS}}
&=\frac{1}{8}\begin{bmatrix}3 & -1\\-1 & 3\end{bmatrix}
\begin{bmatrix}1\\-1\end{bmatrix}
=\begin{bmatrix}1/2\\-1/2\end{bmatrix},\\
\hat{\vec p}_{\mathrm{LS}}
&=\begin{bmatrix}
(1-\mathrm{j})/2 & 0 & (1+\mathrm{j})/2
\end{bmatrix}^\top,\\
|\hat{\vec p}_{\mathrm{LS}}|
&=\begin{bmatrix}1/\sqrt{2} & 0 & 1/\sqrt{2}\end{bmatrix}^\top.
\end{aligned}$$

对比三方向合成幅度可见：原本三个方向全都是 $0\ \mathrm{dB}$（幅度 $1$）的平坦目标，BSM-LS 不仅使两侧端射功率各衰减一半（$-3.01\ \mathrm{dB}$），更在正前方正横 $0^\circ$（第 $2$ 列 $[1, 1]^\top$）直接相减形成了**幅度严格等于 $0$（$-\infty\ \mathrm{dB}$）的完全相消零陷**。三方向平均幅度均方误差为两侧 $(1/\sqrt{2} - 1)^2$ 与正横 $(0 - 1)^2$ 的算术均值，化简得 $\frac{4 - 2\sqrt{2}}{3} \approx 0.390524$。

**再算 BSM-MagLS 一步迭代。** 取目标幅度 $\vec m_e = |\vec p_e| = [1, 1, 1]^\top$，从零相位初值 $\vec\phi^{(0)} = [0, 0, 0]^\top$ 出发执行式(14-18)第 $1$ 步：右端项变为 $\mathbf H[1, 1, 1]^\top = [3, 1]^\top$，左乘 $(\mathbf H\mathbf H^H)^{-1}$ 得

$$\vec w_{\mathrm{MagLS}}^{(1)}
=\frac{1}{8}\begin{bmatrix}3 & -1\\-1 & 3\end{bmatrix}
\begin{bmatrix}3\\1\end{bmatrix}
=\frac{1}{8}\begin{bmatrix}8\\0\end{bmatrix}
=\begin{bmatrix}1\\0\end{bmatrix}.$$

检验合成响应：$\vec w_{\mathrm{MagLS}}^{(1)H}\mathbf H = [1, 1, 1]$，三方向输出幅度 $|\hat{\vec p}_{\mathrm{MagLS}}^{(1)}| = [1, 1, 1]^\top$（全方向精确 $0\ \mathrm{dB}$），**仅用一步投影便将幅度均方误差降为零（$0.0$）**。

**这个例子说明了什么？** 在高频欠定匹配中，释放人耳不敏感的绝对相位自由度，能够避免阵列为了迁就相位反转而牺牲主方向能量。

**结论在哪些条件下不成立？** 在 $1.5\ \mathrm{kHz}$ 以下低频段若直接套用无相位约束的 MagLS，左右耳独立迭代出不一致的自由相位会破坏关键的低频 ITD，因此完整双耳渲染器普遍采用“低频 BSM-LS + 高频 BSM-MagLS”的频带平滑拼接架构。

#### 球谐域 HOA-MagLS 与传声器域 BSM-MagLS 架构对比 [★★ 进阶选读]

现在我们已经同时掌握了 §14.2～§14.4 的高阶全景声（HOA）和本节的 BSM-MagLS。当耳机双耳渲染需要把高频幅度放宽思想落地时，工程上形成了两条互补路线——**HOA-MagLS**（Schörkhuber 等，2018）与 **BSM-MagLS**（Madmoni 等，2020 / 2025）：

| 对比维度 | **HOA-MagLS（球谐域）** | **BSM-MagLS（传声器域）** |
|---|---|---|
| **处理输入** | 已编码的 $(N+1)^2$ 路球谐流（球面阵列或场景合成） | 非规则机身 $M$ 支传声器原始观测 $\vec x(f)$ |
| **频带交越点** | 可参考阶次尺度 $\frac{N c}{2\pi r_{\mathrm{head}}}$，再核对低频复 LS 与高频 MagLS 的交越处误差 | 可从双耳感知过渡区约 $1.5$～$2\ \mathrm{kHz}$ 试算（低频 BSM-LS、高频 BSM-MagLS） |
| **头部追踪方式** | 直接套用 §14.3 分块对角 Wigner-D 逆旋转矩阵（一阶退化为式(14-9)），计算轻量 | 需在传感器域旋转或重算目标 HRTF 方向网格 $p_e(\mathbf R_{\mathrm{head}}^\top\Omega_q)$ |
| **典型适用平台** | 球面全景声采集、VR 音频引擎与广播母带回放 | 受头部强散射影响的智能眼镜、AR 头显等非规则穿戴阵列 |

前端已经提供 HOA 流时，HOA-MagLS 可用现有阶次改善高频 HRTF 幅度拟合，并继续用 Wigner-D 矩阵实现头部追踪。可恢复的空间细节受输入保留的阶次限制。前端是受头部散射影响的非规则镜框微阵时，BSM-MagLS 直接在传声器域拟合双耳 HRTF。参见 [Schörkhuber 等，2018，式(12)与结果](https://pub.dega-akustik.de/DAGA_2018/data/articles/000301.pdf#page=3)。

<a name="sec-14-7"></a>

### 14.7 双耳波束形成中的空间线索保持与参考混合

#### 从双耳 MVDR 共线坍缩到参考混合与 BSM-MagLS 的定位分工

对于双耳助听器与双耳增强耳机，除了还原目标说话人的方向外，**背景环境噪声听起来在什么位置**同样直接决定佩戴舒适度。在真实房间中，四周漫反射的背景噪声在双耳间的归一化互相关模长——即**耳间相干度（Interaural Coherence，IC；亦称双耳相干度）**——在中高频段通常较低（接近零），人耳据此感知到宽广自然、包围在身体外部的环境声场。

如[第 5 章 §5.5](05_beamforming.md#sec-5-5) 所证，对含左右耳参考位 $r_{\mathrm{L}}, r_{\mathrm{R}}$ 的 $M$ 支双耳可穿戴阵列施加单目标无失真约束 $\vec w_e^H\vec a = a_{r_e}$（$e \in \{\mathrm{L}, \mathrm{R}\}$），得到的**双耳最小方差无失真响应（BMVDR）**闭式解具有严格共线的秩一结构：

$$\vec w_{e,\mathrm{BMVDR}}
=\frac{\mathbf R_{nn}^{-1}\vec a}
{\vec a^H\mathbf R_{nn}^{-1}\vec a}a_{r_e}^*,
\qquad e\in\{\mathrm{L},\mathrm{R}\}.
\tag{14-20}$$

由于左右两耳滤波器仅相差标量复比 $\eta = a_{r_{\mathrm{R}}}^* / a_{r_{\mathrm{L}}}^*$，即 $\vec w_{\mathrm{R},\mathrm{BMVDR}} = \eta\,\vec w_{\mathrm{L},\mathrm{BMVDR}}$。记两耳输出噪声方差为 $\sigma_{\mathrm{L},\mathrm{out}}^2, \sigma_{\mathrm{R},\mathrm{out}}^2$、跨耳互协方差为 $r_{\mathrm{LR}}$，代入下文式(14-22)的耳间相干度定义，直接看出残余噪声在两耳间严格线性相关：

$$\begin{aligned}
r_{\mathrm{LR}}(0)
&=\eta\,\sigma_{\mathrm{L},\mathrm{out}}^2(0),\qquad
\sigma_{\mathrm{R},\mathrm{out}}^2(0)
=|\eta|^2\sigma_{\mathrm{L},\mathrm{out}}^2(0),\\
\mathrm{IC}_{\mathrm{out}}(0)
&=\frac{|\eta|\,\sigma_{\mathrm{L},\mathrm{out}}^2(0)}
{\sqrt{\sigma_{\mathrm{L},\mathrm{out}}^2(0)\cdot
|\eta|^2\sigma_{\mathrm{L},\mathrm{out}}^2(0)}}=1.
\end{aligned}$$

无论背景噪声协方差 $\mathbf R_{nn}$ 如何扩散，耳间相干度都被锁死在 $\mathrm{IC}_{\mathrm{out}} \equiv 1$——这就是[第 5 章 §5.5](05_beamforming.md#sec-5-5) 的 $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}} \equiv 1$“头中坍缩”现象。物理原因很直白：$\mathrm{IC} = 1$ 意味着左右耳听到的残余噪声波形除了固定增益和单一时延外完全相同，就像戴双声道耳机播放同一轨单声道录音——大脑再也听不出两耳间的随机空间差异，只能把原本环绕四周的背景声压扁成头颅内部的一个点。

设想坐在咖啡馆里戴着双耳助听器聊天：原本从左右四周柔和环绕的杯碟声和交谈声，经过纯 BMVDR 后突然被一股脑拽进头颅正中央，和面前说话人挤成一团，听久了极易产生压抑与定向迷失。给滤波输出留出一道小比例“原声缝隙”（参考混合 $\beta$），就能让残余背景声重新松弛地退回耳外空间，同时锁住说话人原有的方位线索（见图 174）。

![图174：双耳 MVDR 空间坍缩机理与参考混合因子 β 的包围感—降噪权衡](../figures/fig174_binaural_mvdr_collapse_beta.png)

读图 174 可把这一空间感—降噪权衡一眼看清：**子图 (a)** 上方标出纯 BMVDR（$\beta = 0$）下两耳权重共线导致目标与残余噪声挤进头中单点，下方展示混入 $\beta = 0.25$ 参考信号后背景声场重新回到耳外；**子图 (b)** 在多麦双耳算例上画出输出耳间相干度（蓝实线）与单耳 SNR 增益（橙虚线）随 $\beta$ 的折中曲线——在推荐工作点 $\beta = 0.25$ 处，相干度已降至 $0.74$ 而单耳降噪增益仅付出 $0.82\ \mathrm{dB}$ 代价。

**真实人声双耳听诊室（G11 第 1 组：建议佩戴耳机试听）**：下面两段 $16\ \mathrm{kHz}$、$3.6\ \mathrm{s}$、共用导出增益的立体声样本，基于真实朗读语音与 SADIE II KU100 人工头实测 HRIR 合成，可一耳朵听出“头中坍缩”与“退回耳外”的强烈差别：

| 立体声试听样本（需戴耳机） | 处理方式 | 实测残余噪声相干度 | 听感要点 |
|---|---|---|---|
| 1. [双耳 BMVDR 头中坍缩](../assets/real_audio_clinic/audio/g11_bmvdr_collapse.wav) | 纯 BMVDR（$\beta = 0$） | **$0.943$** | 左右耳残余环境噪声高度同相，整个背景缩成头颅中央一团 |
| 2. [BMVDR + 参考混合 $\beta=0.25$](../assets/real_audio_clinic/audio/g11_bmvdr_mix_beta025.wav) | 混入 $25\%$ 原始双耳参考 | **$0.618$** | 降噪量几乎无损，环境声立刻舒展回到自然耳外空间 |

与上节 BSM-MagLS 用时不变滤波器在全方向网格逼近 HRTF 包络不同，助听器自适应降噪既要保留高降噪量，又要恢复宽松的扩散背景感。除[第 5 章 §5.5](05_beamforming.md#sec-5-5) 针对点状干扰的 BLCMV 外，处理漫反射背景噪声最经典且算力极低的工程手段便是下面推导的**参考麦克风混合法**。

#### 参考麦克风混合系数 $\beta$ 的耳间相干度与信噪比解析折中

**参考麦克风混合法（BMVDR with Reference Mixing）**引入实混合比例 $\beta \in [0, 1]$，将 $(1 - \beta)$ 倍的 BMVDR 滤波输出与 $\beta$ 倍未滤波的左右耳原始参考麦克风观测（单位抽选向量记作 $\vec e_{r_{\mathrm{L}}}, \vec e_{r_{\mathrm{R}}}$）做凸组合：

$$\begin{aligned}
\tilde{\vec w}_{\mathrm{L}}(\beta)
&=(1-\beta)\vec w_{\mathrm{L},\mathrm{BMVDR}}
+\beta\vec e_{r_{\mathrm{L}}},\\
\tilde{\vec w}_{\mathrm{R}}(\beta)
&=(1-\beta)\vec w_{\mathrm{R},\mathrm{BMVDR}}
+\beta\vec e_{r_{\mathrm{R}}}.
\end{aligned}\tag{14-21}$$

先核验目标保真度：因为 $\vec w_{e,\mathrm{BMVDR}}^H \vec a = a_{r_e}$ 且原始参考麦满足 $\vec e_{r_e}^H \vec a = a_{r_e}$，对任意 $\beta \in [0, 1]$ 都有：

$$\tilde{\vec w}_e^H(\beta)\vec a=(1-\beta)a_{r_e}+\beta a_{r_e}=a_{r_e}.$$

因此，**目标声源的双耳时间差与双耳声级差在任何混合比例下都严格无失真保留**。同时只要 $\beta > 0$，$\vec e_{r_{\mathrm{L}}}$ 与 $\vec e_{r_{\mathrm{R}}}$ 线性无关，打破了共线秩一锁死。

记单耳输出噪声方差为 $\sigma_{e,\mathrm{out}}^2(\beta)$（$e \in \{\mathrm{L}, \mathrm{R}\}$），跨耳噪声互协方差为 $r_{\mathrm{LR}}(\beta)$，定义归一化互相关模长为输出耳间相干度 $\mathrm{IC}_{\mathrm{out}}(\beta) \in [0, 1]$。注意此处取未平方模长，其平方即[第 5 章 §5.5](05_beamforming.md#sec-5-5) 定义的模平方耳间相干度 $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}} = \mathrm{IC}_{\mathrm{out}}^2$：

$$\begin{aligned}
\sigma_{e,\mathrm{out}}^2(\beta)
&=\tilde{\vec w}_e^H(\beta)\,\mathbf R_{nn}\,
\tilde{\vec w}_e(\beta),\\
r_{\mathrm{LR}}(\beta)
&=\tilde{\vec w}_{\mathrm{L}}^H(\beta)\,\mathbf R_{nn}\,
\tilde{\vec w}_{\mathrm{R}}(\beta),\\
\mathrm{IC}_{\mathrm{out}}(\beta)
&=\frac{|r_{\mathrm{LR}}(\beta)|}
{\sqrt{\sigma_{\mathrm{L},\mathrm{out}}^2(\beta)\,
\sigma_{\mathrm{R},\mathrm{out}}^2(\beta)}}.
\end{aligned}\tag{14-22}$$

在下文正实对称 $\gamma_{\mathrm{in}} = 0.2$ 算例中，相干度随 $\beta$ 增大平滑下降；但一般情形下 $\mathrm{IC}_{\mathrm{out}}(\beta)$ 并不单调。例如当噪声存在负相关、协方差矩阵为：

$$\mathbf R_{nn}=\begin{bmatrix}1 & -0.5\\ -0.5 & 1\end{bmatrix}$$

时，代入下文对称通式（$\gamma_{\mathrm{in}} = -0.5$）算得 $\sigma_{\mathrm{out}}^2(\beta) = 0.25 + 0.75\beta^2$、$r_{\mathrm{LR}}(\beta) = 0.25 - 0.75\beta^2$，于是 $\mathrm{IC}_{\mathrm{out}}(\beta) = \frac{|0.25 - 0.75\beta^2|}{0.25 + 0.75\beta^2}$。随着 $\beta$ 从 $0$ 增至 $1$，它会先在 $\beta = 1/\sqrt{3} \approx 0.577$ 处降至 $0$，随后反向回升至 $0.5$。

#### 锚点手算 14-3：扩散场耳间相干度坍缩与混合恢复（及图 77 解读）

下面用一个双耳两麦对称算例把这条折中曲线算清（对应函数 `binaural_coherence_with_mixing`）。取 $M = 2$、参考位 $r_{\mathrm{L}} = 1, r_{\mathrm{R}} = 2$（代码零基索引为 `(0, 1)`），设正前方目标到达两耳同幅同相 $\vec a = [1, 1]^\top$、干源功率 $\phi_s = 1$（输入单耳信噪比 $0\ \mathrm{dB}$），扩散背景噪声在两耳方差均为 $1$、实相干系数 $\gamma_{\mathrm{in}} = 0.2$：

1. **纯 BMVDR（$\beta = 0$）**：对称矩阵 $\mathbf R_{nn}$ 满足 $\mathbf R_{nn}^{-1}[1, 1]^\top = \frac{1}{1+\gamma_{\mathrm{in}}}[1, 1]^\top$，代入式(14-20)归一化得两耳权重均为 $[0.5, 0.5]^\top$。输出单耳噪声方差为 $(1 + \gamma_{\mathrm{in}})/2 = 0.6$，信噪比提升 $10\log_{10}(1 / 0.6) \approx +2.22\ \mathrm{dB}$；但两耳权重完全相同，跨耳噪声互协方差 $r_{\mathrm{LR}}(0)$ 也等于 $0.6$，输出耳间相干度坍缩为 $\mathrm{IC}_{\mathrm{out}}(0) = 1.00000$。

2. **引入参考混合 $\beta \in (0, 1]$**：代入式(14-21)得左耳混合权重 $\frac{1}{2}[1+\beta, 1-\beta]^\top$、右耳混合权重 $\frac{1}{2}[1-\beta, 1+\beta]^\top$。直接展开二次型 $\tilde{\vec w}_{\mathrm{L}}^H\mathbf R_{nn}\tilde{\vec w}_{\mathrm{L}}$ 与跨耳互协方差 $\tilde{\vec w}_{\mathrm{L}}^H\mathbf R_{nn}\tilde{\vec w}_{\mathrm{R}}$ 并合并同类项，得到任意 $\gamma_{\mathrm{in}}$ 与 $\beta$ 的解析通式：

    $$\begin{aligned}
    \sigma_{\mathrm{out}}^2(\beta)
    &=\tfrac{1}{4}\bigl[(1+\beta)^2+(1-\beta)^2
    +2\gamma_{\mathrm{in}}(1-\beta^2)\bigr]\\
    &=\frac{1+\gamma_{\mathrm{in}}}{2}
    +\frac{1-\gamma_{\mathrm{in}}}{2}\beta^2
    =0.6+0.4\beta^2,\\
    r_{\mathrm{LR}}(\beta)
    &=\tfrac{1}{4}\bigl[2(1-\beta^2)
    +\gamma_{\mathrm{in}}\bigl((1+\beta)^2+(1-\beta)^2\bigr)\bigr]\\
    &=\frac{1+\gamma_{\mathrm{in}}}{2}
    -\frac{1-\gamma_{\mathrm{in}}}{2}\beta^2
    =0.6-0.4\beta^2,\\
    \mathrm{IC}_{\mathrm{out}}(\beta)
    &=\frac{0.6-0.4\beta^2}{0.6+0.4\beta^2}
    =\frac{3-2\beta^2}{3+2\beta^2}.
    \end{aligned}$$

逐点核查三个关键工作点：

- **$\beta = 0.2$**：$\sigma_{\mathrm{out}}^2 = 0.616$，SNR 增益 $+2.10\ \mathrm{dB}$（仅比纯 BMVDR 少 $0.11\ \mathrm{dB}$），耳间相干度 $\mathrm{IC}_{\mathrm{out}} = 73/77 \approx 0.94805$；
- **$\beta = 0.5$**：$\sigma_{\mathrm{out}}^2 = 0.700$，SNR 增益 $+1.55\ \mathrm{dB}$，背景耳间相干度显著降至 $\mathrm{IC}_{\mathrm{out}} = 5/7 \approx 0.71429$；
- **$\beta = 1.0$**：退回原始单耳观测，$\mathrm{IC}_{\mathrm{out}} = 0.20000$，降噪增益归零。

除标量参考混合外，在一般多通道助听器场景中，Marquardt、Hohmann 与 Doclo（2015）以及 Marquardt 与 Doclo（2018）还将耳间相干度保持推广为**带相干度约束的双耳多通道维纳滤波（BMWF-IC）**与**部分噪声估计加谱后置滤波**，在非对称阵列与真实头部传递函数下实现更精细的降噪—包围感折中。

![图77：高频双耳信号匹配（BSM-LS vs MagLS）与扩散噪声耳间相干度保持](../figures/fig77_bsm_ls_vs_magls.png)

图 77 将 §14.5～§14.7 的高频双耳匹配与背景耳间相干度折中汇总在四幅子图中：

- **子图 (a) 双麦三方向手算算例幅度对比**：横轴为端射 $+90^\circ$、正横 $0^\circ$、端射 $-90^\circ$，纵轴为无量纲合成幅度增益。在正横 $0^\circ$ 处，红色柱（BSM-LS）因目标反相冲突跌至 $0$，两侧端射也衰减至 $1/\sqrt{2} \approx 0.707$；绿色柱（BSM-MagLS）经一步投影便与深灰目标柱在全部三个方向等高重合于 $1.0$。
- **子图 (b) $4\ \mathrm{kHz}$ 左耳（$+90^\circ$）全方位合成幅度方向图**：横轴为水平方位角（$0^\circ$～$355^\circ$，步长 $5^\circ$ 共 $Q = 72$ 方向），纵轴为幅度响应（单位：$\mathrm{dB}$）。实验模拟半径 $2.5\ \mathrm{cm}$ 正交四麦圆环，在 $\mathbf W_\Omega = \mathbf I_{72}$、$\varepsilon = 0.05$ 与头影调幅 $1 + 0.55\sin\varphi$ 下拟合 $+90^\circ$ 左耳响应（更粗 $Q = 12$ 网格对照见 [E14-06](#e14-06)）：红色虚线（BSM-LS）在 $210^\circ$～$330^\circ$ 对侧头影区出现逾 $12\ \mathrm{dB}$ 波纹凹陷（平均幅度均方误差 $0.2483$），而绿色点划线（$25$ 轮 BSM-MagLS）平滑贴合目标声影包络（误差压低至 $0.00058$）。
- **子图 (c) BSM-MagLS 迭代目标单调下降曲线**：横轴为迭代轮次 $t \in [1, 25]$，纵轴为正则化目标值 $J(\vec w, \vec\phi)$。蓝色折线验证了目标值在前 $10$ 轮内迅速下降，全程满足 $J^{(t+1)} \le J^{(t)}$ 并平稳收敛。
- **子图 (d) BMVDR 参考混合系数 $\beta$ 折中曲线**：横轴为混合比例 $\beta \in [0, 1]$，采用双纵轴分开展示空间属性与降噪收益。左纵轴紫色实线（标出 $\beta = 0, 0.2, 0.5, 1.0$）显示 $\mathrm{IC}_{\mathrm{out}}(\beta)$ 从 $1.0$ 平滑回落至 $0.2$；右纵轴橙色虚线显示单耳 SNR 增益从 $+2.22\ \mathrm{dB}$ 降至 $0\ \mathrm{dB}$，表明小比例混合（如 $\beta \in [0.3, 0.5]$）可用很小的降噪代价换回显著的背景空间包围感。

<a name="sec-14-8"></a>

### 14.8 可穿戴微孔径阵列的湍流风噪物理模型

#### Corcos 对流湍流相干长度为何远短于声波长

戴着 TWS 耳机在户外快步走、骑车或站在微风街口打电话时，最令传统双麦克风波束形成器棘手的干扰是**气流湍流风噪（Wind Noise）**。初学者容易把风声当成远处传来的低频声波，以为用两支相距 $d = 1.5\ \mathrm{cm}$ 的外麦做差分对消就能滤掉风噪。物理事实恰恰相反：麦克风振膜拾取到的轰鸣风噪并不是以声速 $c \approx 343\ \mathrm{m/s}$ 传播的辐射声波，而是气流掠过耳廓和耳机壳体棱角时脱落的**局部湍流边界层伪声压脉动（Hydrodynamic Pseudo-sound）**。

流体力学中的 **Corcos（1964）湍流脉动互谱模型**定量刻画了这一现象。可以用“高铁对散步”记住两者的速度鸿沟：远场声波像以 $343\ \mathrm{m/s}$ 飞驰的高铁，掠过 $1.5\ \mathrm{cm}$ 耳机两支麦只花几十微秒，两麦波形几乎一致；风吹过耳廓脱落的涡旋像以 $2$～$5\ \mathrm{m/s}$ 慢悠悠散步的气团（对流速度 $U_c$ 约为风速的 $0.6$～$0.8$ 倍），还没走到下一支麦就已耗散。

沿流向相距 $d$ 的两支传感器间，风噪脉动空间相干度模长 $\gamma_{\mathrm{wind}}(f)$ 按对流波数 $\kappa_c = 2\pi f / U_c$ 呈指数衰减，与三维各向同性扩散声场的正弦比值核 $\gamma_{\mathrm{acoustic}}(f)$ 形成鲜明对照：

$$\begin{aligned}
\gamma_{\mathrm{wind}}(f)
&=\exp\!\left(-\alpha_{\mathrm{long}}
\frac{2\pi f d}{U_c}\right),\\
\gamma_{\mathrm{acoustic}}(f)
&=\operatorname{sinc}\!\left(\frac{2fd}{c}\right)\\
&=\frac{\sin(2\pi fd/c)}{2\pi fd/c},
\end{aligned}\tag{14-23}$$

式中 $\alpha_{\mathrm{long}} \approx 0.14$ 为流向衰减常数；若两麦连线垂直于气流方向，横向衰减更快（$\alpha_{\mathrm{lat}} \approx 0.7$）。需要注意，式(14-23)写出的是复相干度**模长**；在正频率复相量因子 $e^{+\mathrm{j}\omega t}$ 下，下游麦 $2$ 相对上游麦 $1$ 的完整流向复相干函数带有对流滞后相位 $e^{-\mathrm{j}2\pi f d / U_c}$，即 $\Gamma_{21,\mathrm{wind}}(f) = \gamma_{\mathrm{wind}}(f)\,e^{-\mathrm{j}2\pi f d / U_c}$。

代入一组典型耳机参数 $d = 0.015\ \mathrm{m}$、$U_c = 3.0\ \mathrm{m/s}$、$c = 343\ \mathrm{m/s}$，对比 $f = 250\ \mathrm{Hz}$ 与 $1000\ \mathrm{Hz}$ 的数值差距：

- **远场声波**：在 $250\ \mathrm{Hz}$ 处，声波相位积 $2\pi fd / c \approx 0.0687\ \mathrm{rad}$，扩散声场相干度高达 $\gamma_{\mathrm{acoustic}} \approx 0.9992$，两麦上的环境声几乎同相一致；
- **对流风噪**：在 $250\ \mathrm{Hz}$ 处，湍流对流相位积已达 $2\pi fd / U_c = 2.5\pi \approx 7.854\ \mathrm{rad}$，不仅模长骤降至 $\gamma_{\mathrm{wind}}(250\ \mathrm{Hz}) \approx 0.333$，且 $e^{-\mathrm{j}2.5\pi} = -\mathrm{j}$ 使实部 $\operatorname{Re}\{\Gamma_{21,\mathrm{wind}}\} = 0$；到 $1000\ \mathrm{Hz}$ 时模长进一步跌至 $0.012$，在相距 $15\ \mathrm{mm}$ 的两支麦上已近乎**空间互不相关**。

#### 小孔径超指向性放大风噪的机理与检测门控

看清“风噪空间不相干”这一物理特性，就能理解[第 5 章 §5.3 超指向波束](05_beamforming.md#sec-5-3)在户外风中剧烈恶化的根源。对间距 $d$ 的端射双麦差分输出 $y = x_1 - e^{-\mathrm{j}\omega\tau} x_2$（目标声波从麦 $1$ 传向麦 $2$，满足 $x_2 = e^{-\mathrm{j}\kappa d} x_1$），设两麦风噪方差均为 $\sigma_w^2$、流向互谱满足 $\mathbb{E}[v_2 v_1^*] = \sigma_w^2\gamma_{\mathrm{wind}}(f)e^{\mp\mathrm{j}2\pi f d/U_c}$（负号顺风、正号逆风）。展开差分风噪功率并写齐前向目标响应幅度：

$$\begin{aligned}
|H_{\mathrm{card}}(f)|
&=\bigl|1-e^{-\mathrm{j}2\kappa d}\bigr|=2|\sin(\kappa d)|
\quad(\tau=d/c),\\
|H_{\mathrm{dip}}(f)|
&=\bigl|1-e^{-\mathrm{j}\kappa d}\bigr|=2|\sin(\kappa d/2)|
\quad(\tau=0),\\
\sigma_{\mathrm{diff,wind}}^2(f)
&=\mathbb{E}\bigl[\lvert v_1-e^{-\mathrm{j}\omega\tau}v_2\rvert^2\bigr]\\
&=2\sigma_w^2-2\operatorname{Re}\bigl\{
e^{-\mathrm{j}\omega\tau}\mathbb{E}[v_2 v_1^*]\bigr\}\\
&=2\sigma_w^2\bigl[1-\gamma_{\mathrm{wind}}(f)
\cos(2\pi fd/U_c\pm\omega\tau)\bigr].
\end{aligned}$$

其中 $\pm\omega\tau$ 的正号对应顺风（气流从麦 $1$ 流向麦 $2$，内延时 $\tau$ 与对流滞后 $d/U_c$ 叠加），负号对应逆风（内延时与对流滞后部分抵消）。一旦风噪空间不相干（$\gamma_{\mathrm{wind}} \to 0$），交叉抵消项消失，差分输出方差自动翻倍至 $2\sigma_w^2$（$+3.01\ \mathrm{dB}$）。

在 $250\ \mathrm{Hz}$（声波长 $1.37\ \mathrm{m}$）、$d = 1.5\ \mathrm{cm}$ 处，沿着**三步因果链**就能算清风噪为何被拉爆：

1. **差分先“自残”约 $86\%$ 的人声**：两麦间距远小于波长（$\kappa d \approx 0.0687\ \mathrm{rad}$），心形差分（$\tau = d/c$）把目标人声幅度压扁成 $2\sin(\kappa d) \approx 0.137$，白白抵消掉约 $86.3\%$；
2. **强加 $7.3$ 倍低频均衡**：为把人声拉回正常响度，滤波器不得不对差分输出施加强烈均衡——心形差分需放大 $1/[2\sin(\kappa d)] \approx 7.3$ 倍（$+17.25\ \mathrm{dB}$），零延时偶极差分（$\tau = 0$）更须放大 $14.6$ 倍（$+23.26\ \mathrm{dB}$）；
3. **顺带把风噪拉爆逾 $+20.3\ \mathrm{dB}$**：高度相关的远场声能在相减中被抵消，而两麦对流风噪互不相关，相减后功率反而翻倍——偶极因 $\cos(2.5\pi) = 0$ 精确升 $+3.01\ \mathrm{dB}$，心形顺逆风为 $+3.11\ \mathrm{dB}$ 或 $+2.91\ \mathrm{dB}$。叠加上步均衡增益后，心形与偶极差分输出的低频风噪比单支裸麦分别高出约 $+20.2$～$+20.4\ \mathrm{dB}$（约 $+20.3\ \mathrm{dB}$）与 $+26.3\ \mathrm{dB}$。

因此，商用耳机语音链路普遍配备基于**低频跨麦相干度跌落与高能低频斜率**的实时风噪检测器：一旦监测到 $50$～$500\ \mathrm{Hz}$ 子带的麦间相干度显著低于声学下界且能量突增，系统立刻增大自适应波束的对角加载量（退化为正权延迟求和），或将低频拾音平滑切换给封闭耳道内的跨模态传感器。

**防风海绵与长毛防风套的 Strouhal 涡脱落抑制机理**：讨论完电子降风噪，再看传统外置麦克风为何依赖多孔防风罩。气流以速度 $U$ 掠过特征直径 $D$ 的裸露壳体或耳机柄时，尾流区会周期性脱落卡门涡街，主涡脱落频率服从 **Strouhal 关系** $f_{\mathrm{St}} = \mathrm{St}\,U / D$（以 $f_{\mathrm{St}}$ 区分采样率 $f_s$），圆柱杆体亚临界区典型值 $\mathrm{St} \approx 0.2$。

代入骑行工况 $U = 5\ \mathrm{m/s}$、$D = 6\ \mathrm{mm}$，算得 $f_{\mathrm{St}} = 0.2 \times 5 / 0.006 \approx 167\ \mathrm{Hz}$，正好落在人声基频带内，很难用简单高通滤波器切净。

开孔聚氨酯防风海绵与长毛防风套（deadcat）靠**两项耦合机理**压制风噪：

1. **增大气动边界层直径**：有效直径 $D_{\mathrm{eff}} \gg D$ 压低了涡脱落主频，并将湍流源推离振膜，使局部伪声压在到达拾音孔前显著衰减；
2. **多孔表面空间平均**：小尺度涡团的 Corcos 相关长度远小于防风罩尺寸（$\ell_c \sim U_c / \omega \ll D_{\mathrm{eff}}$），多孔表面对互不相干的局部涡压完成空间平均抵消，而远场声波在低中频满足 $\kappa D_{\mathrm{eff}} \ll 1$，几乎不产生相位相消。

工程实测中，厚防风海绵或长毛套可提供 $15$～$30\ \mathrm{dB}$ 低频风噪抑制，代价是 $1$～$4\ \mathrm{dB}$ 高频插入损耗，且汗水或雨水堵塞微孔后高频衰减会急剧恶化。体积极度受限的 TWS 耳机无法套用厚防风罩，因而必须把内凹防风网声学结构、本节的跨麦相干风噪检测与 §14.9 的耳道内跨模态自语音融合协同起来。

<a name="sec-14-9"></a>

### 14.9 气导麦克风与耳道闭塞内麦 / 骨导传感器的跨模态自语音融合

#### 耳道闭塞效应（Occlusion Effect）与高频骨导衰减特性

当佩戴者自己开口说话时，声音通过两条截然不同的物理通道传向耳戴设备：一条是绕过脸颊到达机身外置气导麦克风（Air-Conduction Microphone）的外部空气辐射通路；另一条则是声带与声道壁振动经颌骨、颅骨软骨传导至外耳道壁，在被硅胶耳塞封闭的耳道腔内激起声压（由内向耳道麦克风 In-Ear Microphone 拾取），或直接激励骨导语音拾取传感器（Voice Pickup Unit，VPU，常由贴合耳道壁的骨导振动加速度计实现）。

![图113：可穿戴微阵列声学解剖与跨模态自语音路径](../figures/fig113_wearable_own_voice_anatomy.png)

读图 113 可同时把握穿戴设备的两套物理约束：**子图 (a)** 展示侧视跨模态路径——外置气导麦克风直接暴露在 Corcos 风噪与环境喧嚣中，却保留宽带清辅音的自然音色；封闭耳道内的反馈麦克风与骨导 VPU 借耳塞隔绝风噪，但频响随频率剧烈起伏。**子图 (b)** 则与 §14.5 呼应，俯视呈现 $a \approx 8.5\ \mathrm{cm}$ 头颅上的 $4$ 支蓝色**镜框微麦（$M = 4$）**如何面对高频头影衰减（ILD）与绕射延时（ITD），从而说明为何 BSM 必须依赖实测头部传递流形。

回到子图 (a) 的气骨跨模态互补特性，试想在大风天念一句“十四、四十”就能立刻体会两路传感器的接力分工：元音里的低频基音稳稳穿过颅骨钻进封闭耳道，完全不怕外面的狂风；但区分“十”与“四”的清擦齿音全在 $2\ \mathrm{kHz}$ 以上，被耳道软组织挡得发闷发糊，而恰好这个高频段外部风噪已经自然消退，正好交由外置气导麦接棒补全。具体体现在以下两点：

- **低频耳道闭塞增益与防风隔离**：用手指堵住双耳开口说话或嚼脆饼时，脑袋里会立刻传来一阵低沉的嗡嗡声——封闭的耳道腔就像一只小打气筒，把本应向外散逸的颅骨振动闷在密封腔内反复压缩，这就是在 $100$～$800\ \mathrm{Hz}$ 格外显著的**耳道闭塞效应（Occlusion Effect）**。它既大幅抬升了耳内低频自语音声压（量值取决于耳塞密封度、插入深度与测点），又借耳塞物理隔绝了外部气流湍流与大部分环境喧嚣。
- **高频骨导衰减与朴素逆均衡的底噪放大**：在 $2\ \mathrm{kHz}$ 以上的清辅音（如 `/s/`、`/sh/`、`/t/`）频段，骨导振动经软组织与壳体耦合迅速衰减，此时外部风噪恰好自然消退，外置气导麦拥有良好高频清晰度。若仅靠单支耳内麦直接乘上逆滤波 $1/H_{\mathrm{occ}}(f)$ 拉平高频，会把耳内传感器的电路本底热噪声同步放大数十倍，引入明显的高频嘶嘶白噪。

硬件选型时还需留意**耳内反馈麦克风**与**骨导加速度计（VPU）**的差异：虽然后文在统一双通道线性模型中将其合并记作传递函数 $H_{\mathrm{occ}}(f)$，但骨导 VPU 的有效机械带宽通常仅约 $1$～$2\ \mathrm{kHz}$，且灵敏度对耳甲腔贴合压力高度敏感，佩戴松动就会引起 $H_{\mathrm{occ}}(f)$ 幅相漂移。此外，VPU 对外部空气声近乎免疫，却会直接拾取跑步脚底冲击、咀嚼、吞咽及外壳手指摩擦等体导机械伪影，因此工程链路需配合语音活动检测与在线相对传递函数跟踪器共同抑噪。

#### 跨模态无失真 MVDR 与维纳后置滤波（MMSE）融合推导 [★★ 进阶选读]

怎样在每个频点上自动取长补短，既不引入闷罐音色失真，又不放大高频底噪？把外置参考气导麦复频谱 $Y_{\mathrm{air}}(f)$ 与耳内闭塞麦（或骨导传感器）复频谱 $Y_{\mathrm{in}}(f)$ 拼成二维跨模态观测向量 $\vec y(f)$，并以**外置气导麦上的干净佩戴者自语音 $S_{\mathrm{air}}(f)$** 作为统一音色参考目标（暂省频率记号 $f$）：

$$\begin{aligned}
\vec y
&=\begin{bmatrix}Y_{\mathrm{air}}\\Y_{\mathrm{in}}\end{bmatrix}
=\vec c\,S_{\mathrm{air}}+\vec v,\\
\vec c
&=\begin{bmatrix}1\\H_{\mathrm{occ}}\end{bmatrix},\qquad
\mathbf R_{nn}=\mathbb{E}[\vec v\vec v^H].
\end{aligned}\tag{14-24}$$

式(14-24)中，$H_{\mathrm{occ}} \in \mathbb{C}$ 是耳内通道相对外置气导参考通道的跨模态相对传递函数——低频处 $|H_{\mathrm{occ}}| > 1$、高频处 $|H_{\mathrm{occ}}| \ll 1$，实际产品在无风安静说话段在线跟踪更新该量。$\phi_s = \mathbb{E}[|S_{\mathrm{air}}|^2] > 0$ 为目标自语音功率谱，$\mathbf R_{nn} \succ \mathbf 0$ 为包含风噪、环境声与传感器热噪声的 $2 \times 2$ 噪声协方差矩阵，且目标语音与噪声互不相关（$\mathbb{E}[S_{\mathrm{air}}\vec v^H] = \vec 0^\top$）。

先求无失真线性融合解：要求输出 $\hat S = \vec g^H \vec y$ 对参考音色 $S_{\mathrm{air}}$ 满足 $\vec g^H \vec c = 1$，同时最小化残余总噪声方差 $\vec g^H\mathbf R_{nn}\vec g$，沿用[第 5 章 §5.4](05_beamforming.md#sec-5-4) MVDR 推导得到**跨模态 MVDR 融合权重** $\vec g_{\mathrm{MVDR}}$。

再求均方误差最小的维纳解 $\vec g_{\mathrm{MMSE}} = \arg\min_{\vec g}\mathbb{E}[|\vec g^H\vec y - S_{\mathrm{air}}|^2]$。在语音与噪声零互相关下，观测协方差为 $\mathbf R_{yy} = \phi_s\vec c\vec c^H + \mathbf R_{nn}$，互相关向量为 $\mathbb{E}[\vec y S_{\mathrm{air}}^*] = \phi_s\vec c$。展开均方误差并对 $\vec g^*$ 求 Wirtinger 复梯度令零（[第 0 章 §0.4.1](00_math-foundations.md#sec-0-4-1)）：

$$\begin{aligned}
\mathrm{MSE}(\vec g)
&=\vec g^H\mathbf R_{yy}\vec g
-\phi_s\vec g^H\vec c-\phi_s\vec c^H\vec g+\phi_s,\\
\frac{\partial\,\mathrm{MSE}}{\partial\vec g^*}
&=\mathbf R_{yy}\vec g-\phi_s\vec c=\vec 0
\;\;\Longrightarrow\;\;
\vec g_{\mathrm{MMSE}}=\phi_s\mathbf R_{yy}^{-1}\vec c.
\end{aligned}$$

借助[第 0 章 §0.3.4](00_math-foundations.md#sec-0-3-4) Sherman–Morrison 秩一求逆公式计算 $\mathbf R_{yy}^{-1}\vec c$：

$$\begin{aligned}
\mathbf R_{yy}^{-1}\vec c
&=\left(\mathbf R_{nn}^{-1}
-\frac{\phi_s\mathbf R_{nn}^{-1}\vec c\vec c^H\mathbf R_{nn}^{-1}}
{1+\phi_s\vec c^H\mathbf R_{nn}^{-1}\vec c}\right)\vec c\\
&=\frac{\mathbf R_{nn}^{-1}\vec c}
{1+\phi_s\vec c^H\mathbf R_{nn}^{-1}\vec c}.
\end{aligned}$$

两边同乘 $\phi_s$，并在分子分母同乘正标量 $\vec c^H\mathbf R_{nn}^{-1}\vec c$ 以显式分离出 $\gamma_{\mathrm{out}} = \phi_s(\vec c^H\mathbf R_{nn}^{-1}\vec c)$ 与无失真权重 $\vec g_{\mathrm{MVDR}}$，便将 **MMSE 多通道维纳融合权重**分解为跨模态 MVDR 级联一路标量维纳后置滤波：

$$\begin{aligned}
\vec g_{\mathrm{MVDR}}
&=\frac{\mathbf R_{nn}^{-1}\vec c}
{\vec c^H\mathbf R_{nn}^{-1}\vec c},\\
\sigma_{\mathrm{out,MVDR}}^2
&=\frac{1}{\vec c^H\mathbf R_{nn}^{-1}\vec c},\\
\gamma_{\mathrm{out}}
&=\phi_s\bigl(\vec c^H\mathbf R_{nn}^{-1}\vec c\bigr),\\
\vec g_{\mathrm{MMSE}}
&=\frac{\gamma_{\mathrm{out}}}{1+\gamma_{\mathrm{out}}}
\vec g_{\mathrm{MVDR}}.
\end{aligned}\tag{14-25}$$

将正规方程 $\mathbf R_{yy}\vec g_{\mathrm{MMSE}} = \phi_s\vec c$ 代回 $\mathrm{MSE}(\vec g)$ 展开式，首项 $\vec g_{\mathrm{MMSE}}^H(\phi_s\vec c)$ 与第二项 $-\phi_s\vec g_{\mathrm{MMSE}}^H\vec c$ 正好抵消，再代入无失真等式 $\vec c^H\vec g_{\mathrm{MVDR}} = 1$ 得到最小均方误差闭式：

$$\begin{aligned}
\mathrm{MSE}_{\mathrm{MMSE}}
&=\phi_s\bigl(1-\vec c^H\vec g_{\mathrm{MMSE}}\bigr)\\
&=\phi_s\left(1-\frac{\gamma_{\mathrm{out}}}{1+\gamma_{\mathrm{out}}}\right)
=\frac{\phi_s}{1+\gamma_{\mathrm{out}}}.
\end{aligned}$$

在对角噪声 $\mathbf R_{nn} = \operatorname{diag}(\sigma_{\mathrm{air}}^2, \sigma_{\mathrm{in}}^2)$（两路噪声互不相关）下把式(14-25)拆成标量分式，记二次型 $q = \vec c^H\mathbf R_{nn}^{-1}\vec c$，物理分工一目了然：

$$\begin{aligned}
q
&=\frac{1}{\sigma_{\mathrm{air}}^2}
+\frac{|H_{\mathrm{occ}}|^2}{\sigma_{\mathrm{in}}^2},\\
g_{\mathrm{MVDR},2}
&=\frac{H_{\mathrm{occ}}/\sigma_{\mathrm{in}}^2}{q}.
\end{aligned}$$

可见，**融合输出信干噪比等于气导单通道信噪比与耳内单通道信噪比的代数和**——这在通信与阵列处理中正是经典的**最大比合并（Maximal Ratio Combining，MRC）**：两路传感器按各自在当前频点的局部信噪比投票决定话语权，谁更干净就自动把权重倾向谁。

同时耳内权重 $g_{\mathrm{MVDR},2}$ 自动完成了幅相均衡与信噪比门控：低频外麦受强风冲击（$\sigma_{\mathrm{air}}^2 \to \infty$）时，权重趋向 $[0, 1/H_{\mathrm{occ}}^*]^\top$。这里带共轭星号，是因为滤波输出做共轭内积 $\hat S = g_2^* Y_{\mathrm{in}} = (1/H_{\mathrm{occ}})(H_{\mathrm{occ}}S_{\mathrm{air}} + v_{\mathrm{in}})$，恰好消去 $H_{\mathrm{occ}}$ 还原音色。

相反，高频骨导衰减（$H_{\mathrm{occ}} \to 0$）时，权重平滑趋向 $\vec g_{\mathrm{MVDR}} \to [1, 0]^\top$，自动切断耳内底噪放大通路。

当极端强风与喧嚣同时压垮外麦高频支路、仅剩低通骨导或耳内信号可用时，现代可穿戴产品进一步引入**轻量级神经带宽扩展与注意力门控气骨融合**：从早期时域多模态网络 SEANet（Tagliasacchi 等，2020），到极低时延重建缺失高频谐波的 **Configurable EBEN**（Hauret 等，2023），再到兼顾移动片上存储预算的混合 Transformer–Mamba 架构 **TRAMBA**（Sui 等，2024），经典 MVDR/MMSE 统计前端已与端侧神经语音恢复紧密衔接。

#### 锚点手算 14-4：250 Hz 强风与 4000 Hz 高频衰减下的跨模态融合

设参考自语音功率归一化为 $\phi_s = 1.0$，在低频 $250\ \mathrm{Hz}$ 与高频 $4000\ \mathrm{Hz}$ 两个典型频点上手算跨模态融合权重与信干噪比收益（对应函数 `cross_modal_mvdr_mmse`）：

1. **低频 $250\ \mathrm{Hz}$（强风冲击外麦 + 耳道闭塞增效）**：耳道闭塞效应使内麦自语音幅度翻倍 $H_{\mathrm{occ}} = 2.0$（$\vec c = [1, 2]^\top$）；外麦强风噪声方差达 $\sigma_{\mathrm{air}}^2 = 4.0$（单外麦 $\mathrm{SINR} = -6.02\ \mathrm{dB}$），密封耳道底噪方差仅 $\sigma_{\mathrm{in}}^2 = 0.04$（单内麦 $\mathrm{SINR} = 100$，即 $+20.00\ \mathrm{dB}$）。代入式(14-25)：

    $$\begin{aligned}
    \mathbf R_{nn}^{-1}\vec c
    &=\begin{bmatrix}1/4.0 & 2.0/0.04\end{bmatrix}^\top
    =\begin{bmatrix}0.25 & 50\end{bmatrix}^\top,\\
    \vec c^H\mathbf R_{nn}^{-1}\vec c
    &=0.25+100=\frac{401}{4},\\
    \vec g_{\mathrm{MVDR}}(250\ \mathrm{Hz})
    &=\frac{4}{401}\begin{bmatrix}0.25\\50\end{bmatrix}
    =\begin{bmatrix}1/401\\200/401\end{bmatrix}.
    \end{aligned}$$

    检验无失真约束：$\frac{1}{401}\times 1 + \frac{200}{401}\times 2 = 1$。融合器将外麦强风权重压低至 $1/401 \approx 0.00249$，同时给内麦赋予接近 $0.5$ 的均衡增益，输出 $\mathrm{SINR}_{\mathrm{out}} = 100.25$（即 **$+20.01\ \mathrm{dB}$**，较单外麦提升逾 $26\ \mathrm{dB}$）。

2. **高频 $4000\ \mathrm{Hz}$（风噪消退 + 骨导重度衰减）**：高频骨导衰减至 $H_{\mathrm{occ}} = 0.1$（$-20\ \mathrm{dB}$，$\vec c = [1, 0.1]^\top$）；此时外麦风噪消退至 $\sigma_{\mathrm{air}}^2 = 0.05$（单外麦 $\mathrm{SINR} = +13.01\ \mathrm{dB}$），内麦底噪仍为 $\sigma_{\mathrm{in}}^2 = 0.04$（单内麦 $\mathrm{SNR} = -6.02\ \mathrm{dB}$）。若对单内麦做朴素逆均衡乘 $1/0.1 = 10$ 倍，内麦底噪方差会被放大 $100$ 倍至 $4.0$（恶化 $+20.00\ \mathrm{dB}$）。代入式(14-25)：

    $$\begin{aligned}
    \mathbf R_{nn}^{-1}\vec c
    &=\begin{bmatrix}1/0.05 & 0.1/0.04\end{bmatrix}^\top
    =\begin{bmatrix}20 & 2.5\end{bmatrix}^\top,\\
    \vec c^H\mathbf R_{nn}^{-1}\vec c
    &=20+0.25=\frac{81}{4},\\
    \vec g_{\mathrm{MVDR}}(4000\ \mathrm{Hz})
    &=\frac{4}{81}\begin{bmatrix}20\\2.5\end{bmatrix}
    =\begin{bmatrix}80/81\\10/81\end{bmatrix}.
    \end{aligned}$$

    检验无失真约束：$(80 + 1)/81 = 1$。外置气导支路贡献了 $80/81 \approx 98.8\%$ 的无失真目标分量，输出 $\mathrm{SINR}_{\mathrm{out}} = 20.25$（即 **$+13.06\ \mathrm{dB}$**），彻底避免了高频底噪放大。

#### 图 78 解读：为何朴素逆均衡把高频底噪放大 20 dB

![图78：可穿戴抗风噪与气导/耳内闭塞跨模态 MVDR 自语音融合](../figures/fig78_own_voice_fusion.png)

图 78 将风噪相干模型、跨频段融合增益与双频合成音频的实测误差逐一对应：

- **子图 (a) $1.5\ \mathrm{cm}$ 麦间距：声扩散与湍流风噪相干度**：横轴为线性频率（$0$～$4000\ \mathrm{Hz}$），纵轴为无量纲空间相干系数（$c = 343\ \mathrm{m/s}$、$\alpha_{\mathrm{long}} = 0.14$）。蓝色实线三维扩散声场在 $2\ \mathrm{kHz}$ 以下始终高于 $0.95$，而红色虚线 Corcos 对流风噪（$U_c = 3\ \mathrm{m/s}$）在数百赫兹内迅速跌零，直观解释了微孔径差分无法消风。
- **子图 (b) 跨模态自语音融合输出 SINR 频响**：横轴为对数频率（$100$～$6000\ \mathrm{Hz}$），纵轴为输出 $\mathrm{SINR}$（单位：$\mathrm{dB}$）。尽管 $H_{\mathrm{occ}}(f)$ 与 $\sigma_{\mathrm{air}}^2(f)$ 沿对数频率单调插值，绿色实线融合输出 $\mathrm{SINR}$ 并非单调：它从 $250\ \mathrm{Hz}$ 的 $+20.01\ \mathrm{dB}$ 出发，在 $2.37\ \mathrm{kHz}$ 交越区（骨导已衰减而外麦风噪未全退）下探至 $+6.34\ \mathrm{dB}$ 谷值，随后回升至 $4000\ \mathrm{Hz}$ 的 $+13.06\ \mathrm{dB}$，并全程严格包络在两条单模态曲线之上。
- **子图 (c) 双频目标幅度保持比（$250\ \mathrm{Hz}$ / $4\ \mathrm{kHz}$）**：以黑色水平虚线标出无失真基准 `1.0`，分频并列对比四组输出在 $250\ \mathrm{Hz}$（蓝柱）与 $4000\ \mathrm{Hz}$（橙斜纹柱）的相对目标幅度增益。外麦受风（`1.00 / 1.00`）、朴素逆均衡（`1.00 / 1.00`）与 MVDR 融合（`1.00 / 1.00`）均保持双频目标平坦；内麦未均衡则呈 `2.00 / 0.10` 的剧烈低频闭塞抬升与高频衰减。
- **子图 (d) 稳窗参考误差分解（$\mathrm{MSE} \times 10^{-3}$）**：将总均方误差（黑色圆点，单位 $10^{-3}$）拆分为紫斜纹**目标失真**与红斜纹**残余噪声**两层堆叠柱。外麦受风（`20.3`）几乎全为残余风噪；内麦未均衡（`9.45`）以目标音色失真为主；朴素逆均衡把失真清零却令高频底噪膨胀百倍，总误差反升至 `20.0`；唯有跨模态 MVDR 融合同时压平失真与噪声，将总误差降至 `0.30`（相对外麦受风实现 **`−18.3 dB`** 融合降噪）。

**真实人声风噪与气骨融合听诊室（G11 第 2 组）**：下面三段 $16\ \mathrm{kHz}$、$3.6\ \mathrm{s}$、共用导出增益的真实朗读语音（叠真实强低频风噪），直观再现了“强风掩蔽 → 骨导抗风发闷 → 气骨跨模态接力还原”的全过程：

| 真实人声试听样本 | 传感器通道与处理 | 实测输出 SNR | 听感要点 |
|---|---|---|---|
| 1. [强风下外置气导麦](../assets/real_audio_clinic/audio/g11_wind_outer_mic.wav) | 暴露在强风中的外部气导麦 | **$-4.00\ \mathrm{dB}$** | $400\ \mathrm{Hz}$ 以下风噪隆隆轰鸣，严重遮蔽基音 |
| 2. [耳内 / 骨导传感器](../assets/real_audio_clinic/audio/g11_inner_bone_muffled.wav) | 封闭耳道内麦 / 骨导拾音 | **$+26.97\ \mathrm{dB}$** | 狂风几乎听不见，但 $1\ \mathrm{kHz}$ 以上齿音缺失、发闷发暗 |
| 3. [气骨跨模态最优融合](../assets/real_audio_clinic/audio/g11_air_bone_fusion.wav) | 频域跨模态 MVDR + MMSE 融合 | **$+24.59\ \mathrm{dB}$** | 低频借骨导避风、高频借外麦补齿音，兼得抗风干净与清亮自然 |

<a name="sec-14-10"></a>

### 14.10 真无线耳机通透模式（Hear-Through）与处理延迟梳状滤波

#### 被动耳道漏声与主动电声通路的相干叠加模型

除了把佩戴者的声音清晰发往远端，现代入耳式耳机还必须解决“听清周围世界”的需求——即**主动通透模式（Hear-Through / Transparency Mode）**：用机身外向麦克风拾取外部环境声，经数字滤波器补偿耳塞隔声损失后，由耳机微型扬声器（受话器，Receiver）实时重放进耳道。

物理上，外部环境声并不是只靠受话器这一条路到达鼓膜的。中低频声波会透过硅胶耳塞壁与耳道皮肤缝隙直接**被动漏入（Passive Acoustic Leakage）**耳道，而主动电声通路采集、处理并重放出的同一列声波，要多经历模数转换（ADC）、数字滤波缓冲、数模转换（DAC）与换能器传播时延，因而会晚一步到达鼓膜。

![图114：通透模式（Hear-Through）物理双路径与梳状滤波成因](../figures/fig114_hear_through_leakage_path.png)

读图 114 可沿左右两幅子图直观核对物理模型与频响凹口：

- **子图 (a) 耳道双路径物理叠加模型**：绘出鼓膜处的声压叠加 $Y(f) = \bigl(g_{\mathrm{leak}} + g_{\mathrm{ht}}e^{-\mathrm{j}2\pi f\tau_{\mathrm{proc}}}\bigr)S(f)$，其中 $g_{\mathrm{leak}} \in \mathbb{R}$ 为近零延迟被动漏声增益，$g_{\mathrm{ht}} \in \mathbb{R}$ 为主动通透 DSP 路径增益，$\tau_{\mathrm{proc}} \ge 0$ 为两路净到达时差。
- **子图 (b) 梳状滤波凹口（$g_{\mathrm{leak}} = 0.45, g_{\mathrm{ht}} = 0.55$）**：同相峰为 $0.45 + 0.55 = 1.0$（$0\ \mathrm{dB}$），反相谷为 $|0.45 - 0.55| = 0.10$（$-20\ \mathrm{dB}$）。红色实线（$\tau_{\mathrm{proc}} = 0.5\ \mathrm{ms}$）在 $1, 3, 5\ \mathrm{kHz}$ 切出 $-20\ \mathrm{dB}$ 强梳状凹口；绿色虚线（$\tau_{\mathrm{proc}} = 0.1\ \mathrm{ms}$）将**首凹口推至 $5\ \mathrm{kHz}$**（$4\ \mathrm{kHz}$ 内无深陷），但在语音频带内并非完全平坦，而是随余弦项平滑滚降：在 $2\ \mathrm{kHz}$ 处约 $-1.8\ \mathrm{dB}$、$3\ \mathrm{kHz}$ 处约 $-4.5\ \mathrm{dB}$、$4\ \mathrm{kHz}$ 处约 $-9.8\ \mathrm{dB}$。

由此写出鼓膜处的等效传递函数 $H_{\mathrm{total}}(f)$ 与功率增益 $|H_{\mathrm{total}}(f)|^2$：

$$\begin{aligned}
H_{\mathrm{total}}(f)
&=g_{\mathrm{leak}}
+g_{\mathrm{ht}}e^{-\mathrm{j}2\pi f\tau_{\mathrm{proc}}},\\
|H_{\mathrm{total}}(f)|^2
&=g_{\mathrm{leak}}^2+g_{\mathrm{ht}}^2\\
&\quad+2g_{\mathrm{leak}}g_{\mathrm{ht}}
\cos(2\pi f\tau_{\mathrm{proc}}).
\end{aligned}\tag{14-26}$$

当两路同极性叠加（$g_{\mathrm{leak}} g_{\mathrm{ht}} > 0$）且幅度接近时，只要延迟相位满足 $2\pi f_m \tau_{\mathrm{proc}} = (2m + 1)\pi$（即延迟等于半周期的奇数倍），余弦项取 $-1$，主动声与被动漏声在鼓膜处反相抵消，切出一连串等间距的**周期性梳状陷波（Comb Notches）**：

$$f_m
=\frac{2m+1}{2\tau_{\mathrm{proc}}},\qquad
m=0,1,2,\ldots
\tag{14-27}$$

由式(14-27)可以直接算出延迟设计边界：当主动与被动两路幅度接近、且要求把首个相消陷波 $f_0 = 1/(2\tau_{\mathrm{proc}})$ 推到 $5\ \mathrm{kHz}$ 以上时，两路相对到达延迟须满足 **$\tau_{\mathrm{proc}} \le 100\ \mu\mathrm{s}$**（这是针对特定路径与频带的设计条件，而非普适听觉阈值）。

反之，若套用语音通信常见的 $16\ \mathrm{ms}$ 帧长、$8\ \mathrm{ms}$ 帧移 STFT 分帧缓冲（按单帧移计相对到达延迟 $\tau_{\mathrm{proc}} = 8\ \mathrm{ms}$），首个陷波在 $f_0 = 62.5\ \mathrm{Hz}$ 就会出现，每隔 $125\ \mathrm{Hz}$ 产生一处深谷，并在整数周期频点 $f_m^{\mathrm{peak}} = m/\tau_{\mathrm{proc}}$ 形成同相峰，使外部环境声和自语音带有明显的金属桶状染色。

实际耳塞还需关注两个物理细节：第一，硅胶耳塞被动漏声 $g_{\mathrm{leak}}(f)$ 呈低通滚降，陷波相对峰值的峰谷深度为 $20\log_{10}\frac{\bigl||g_{\mathrm{leak}}(f)| - |g_{\mathrm{ht}}(f)|\bigr|}{|g_{\mathrm{leak}}(f)| + |g_{\mathrm{ht}}(f)|}$，仅在两路幅度相等的交越频段跌入深谷；第二，硬件联调须核查受话器极性——若动铁受话器反相或 DSP 符号反接导致 $g_{\mathrm{leak}} g_{\mathrm{ht}} < 0$，余弦项反号会使相长峰与相消谷互换，$f = 0\ \mathrm{Hz}$ 至百赫兹将塌陷成宽带低音空洞。

在完整耳戴控制环路中，前馈通透均衡还与三项声学约束紧密耦合：

- **声学反馈啸叫（Acoustic Feedback Howling）**：受话器声波经通气孔或耳塞缝隙泄回外麦形成反馈路径 $H_{\mathrm{fb}}(f)$。记正反馈环路为 $L(z) = G_{\mathrm{ht}}(z)H_{\mathrm{fb}}(z)$，须依据闭环极点或完整 Nyquist 判据评估稳定性（单个同相频点 $|L|>1$ 并非一般失稳充分条件），并在高频补偿增益与反馈抵消（AFC）设计中留足稳定余量。
- **混合 ANC 与通透模式平滑切换**：现代耳机常在同一套低延迟前馈/反馈双二阶（Biquad）滤波器上通过系数渐变实现降噪与通透的无缝过渡。
- **主动闭塞效应消除（OEC）**：仅开外向通透未必能充分削弱封闭耳道的低频自语音增强，OEC 可借助耳内反馈麦与受话器的闭环控制减轻闭塞感（Liebich 与 Vary，2022）。其 2018 年专用低延迟 DSP 演示报告模拟进出延迟约 $40\ \mu\mathrm{s}$，整机设计仍须核对实际总延迟与环路带宽。

#### 锚点手算 14-5：2 ms 延迟引发的 250 Hz 陷波与图 79 解读

即便把分帧压得很短，使相对到达延迟降至 $\tau_{\mathrm{proc}} = 2.0\ \mathrm{ms}$（$f_s = 16\ \mathrm{kHz}$ 下恰好对应整数 $D = 32$ 采样点），听感仍像**脑袋扣着一只空铁桶说话**。取等幅同相 $g_{\mathrm{leak}} = g_{\mathrm{ht}} = 1.0$ 代入式(14-26)～(14-27)，只需三行手算就能看清铁桶音色的精确频谱来源（对应函数 `hear_through_response`，完整设计核算见 [E14-11](#e14-11)）：

1. **第一陷波与等距凹口**：$f_0 = \frac{1}{2\tau_{\mathrm{proc}}} = \frac{1}{2 \times 0.002} = 250\ \mathrm{Hz}$——延迟 $32$ 点恰为半周期，$e^{-\mathrm{j}\pi} = -1$ 使 $H_{\mathrm{total}} = 0$。此后每隔 $1/\tau_{\mathrm{proc}} = 500\ \mathrm{Hz}$ 切出一个深谷，在 $[0, 4500]\ \mathrm{Hz}$ 语音频带内刻出 $9$ 道陷波（$250, 750, 1250, \ldots, 4250\ \mathrm{Hz}$）。
2. **偶数倍同相突起**：在 $500, 1000, \ldots, 4000\ \mathrm{Hz}$ 处延迟为整数周期（如 $4000\ \mathrm{Hz}$ 恰为 $8$ 周期，$e^{-\mathrm{j}16\pi} = +1$），幅度翻倍为 $2.0$（$+6.02\ \mathrm{dB}$），峰谷交替形成典型金属腔体共鸣。
3. **透明通透的微秒红线**：要把第一陷波推到 $5\ \mathrm{kHz}$ 以上须压缩至 $\tau_{\mathrm{proc}} \le 100\ \mu\mathrm{s}$；若进一步要求 $2\ \mathrm{kHz}$ 内两路相位滞后不超过 $30^\circ$（$\pi/6$），上限更收紧至 $\tau_{\max} = 1/(12 \times 2000)\ \mathrm{s} \approx 41.67\ \mu\mathrm{s}$。

**真实人声通透模式听诊室（G11 第 3 组）**：把 $2.0\ \mathrm{ms}$ 与 $0.1\ \mathrm{ms}$ 两条电声通路叠到同一段真实人声直达漏声上，铁桶染色与通透透明一耳即分（也可在[实时链路与可穿戴通透/头追实验室](../assets/readme/lab/pipeline-lab.html?tab=wearable)连续拖动延迟微调）：

| 真实人声试听样本 | 通透路径延迟 | 梳状陷波特征 | 听感要点 |
|---|---|---|---|
| 1. [通透模式 2.0 ms 延迟](../assets/real_audio_clinic/audio/g11_hearthrough_2ms_comb.wav) | $2.0\ \mathrm{ms}$ | 首凹口 $250\ \mathrm{Hz}$，每隔 $500\ \mathrm{Hz}$ 出现深陷 | 明显空洞金属铁桶声，语谱图可见水平条纹 |
| 2. [通透模式 0.1 ms 超低延迟](../assets/real_audio_clinic/audio/g11_hearthrough_01ms_transparent.wav) | $0.1\ \mathrm{ms}$ | 首凹口推至 $5000\ \mathrm{Hz}$ | 语音频带内通透自然，铁桶味彻底消失 |

![图79：TWS 通透模式（Hear-Through）处理延迟与耳道漏声梳状滤波效应](../figures/fig79_hear_through_comb.png)

图 79 通过三幅子图从频域增益、延迟标度律到双频 PCM 验算印证了上述规律：

- **子图 (a) 通透模式漏声叠加功率增益频响**：横轴为频率（$0$～$4500\ \mathrm{Hz}$），纵轴为等幅两路叠加功率增益（下限截断于 $-30\ \mathrm{dB}$）。红色实线（$\tau = 2.0\ \mathrm{ms}$）在 $250\ \mathrm{Hz}$ 及奇次倍频率周期性跌入深谷，而在 $500, 1000, \ldots, 4000\ \mathrm{Hz}$ 处抬升至 $+6.0\ \mathrm{dB}$；蓝色虚线（$\tau = 0.1\ \mathrm{ms}$）在整个核心语音带内避开了相消陷波，随频率升高持续衰减，在绘图区之外的 $5000\ \mathrm{Hz}$ 处出现第一个精确零点。
- **子图 (b) 处理延迟 $\tau$ 与首个相消陷波位置**：双对数坐标绘出斜率为 $-1$ 的反比律 $f_0 = 1/(2\tau)$，黑圆点标出 $(0.1\ \mathrm{ms}, 5\ \mathrm{kHz})$ 与 $(2.0\ \mathrm{ms}, 250\ \mathrm{Hz})$。绿色虚线所示的 $\tau = 0.125\ \mathrm{ms}$ 使首陷波恰在 $4\ \mathrm{kHz}$。要把首陷波移到 $4\ \mathrm{kHz}$ 以上，延迟须小于该值。
- **子图 (c) 双频 PCM 验算（$\tau = 2.0\ \mathrm{ms}$）：$250\ \mathrm{Hz}$ 陷波相消与 $4000\ \mathrm{Hz}$ 同相倍增**：对 $28800$ 点稳窗做双频正弦投影测得峰值幅度。蓝色直达参考柱在两频点均为 `0.10`；红色斜纹 $2\ \mathrm{ms}$ 叠加柱在 $250\ \mathrm{Hz}$（$\tau = 0.5$ 周期）因半周期延迟而反相归零（`0.00`，增益 `0×`），而在 $4000\ \mathrm{Hz}$（$\tau = 8$ 周期）精确同相倍增至 `0.20`（增益 `2.0×`，即 `+6.0 dB`）。

#### 端到端微秒级时域硬件链路与毫瓦级算力预算

上述微秒级与毫秒级的延迟分野（全书端到端延迟拆解见[第 10 章 §10.1](10_engineering-practice.md#sec-10-1)，紧凑阵列与功耗选型见[第 11 章 §11.3](11_selection-guide.md#sec-11-3)与[§11.4](11_selection-guide.md#sec-11-4)），直接决定了可穿戴音频 SoC 的**异构双通路架构**：

1. **超低延迟时域协处理器通路（服务 ANC 与通透模式）**：采用逐样本运行的 IIR 双二阶节或短 FIR 避开分帧缓冲，采样率与阶数须结合相位响应选定。例如 $32$ 抽头线性相位 FIR 在 $96\ \mathrm{kHz}$ 下的通带群延迟约 $(32-1)/(2\times96000)\ \mathrm{s}\approx161.46\ \mu\mathrm{s}$；整机预算还需计入 ADC/DAC、换能器及声学传播时延，并以主动声相对被动漏声的净延迟代入式(14-26)。
2. **分帧频域 DSP / NPU 通路（服务上行通话、跨模态融合与空间渲染）**：以 $16\ \mathrm{kHz}$、窗长 $N = 256$（$16\ \mathrm{ms}$）、帧移 $H = 128$（稳定调用周期 $8\ \mathrm{ms}$）的 WOLA 链路为例，在 $129$ 个非负频点上执行式(14-25)融合。对 $M = 3$ 通道（双外麦 + 单内麦），全频带单精度复数 `complex64`（$8$ 字节）协方差仅占 $129 \times 9 \times 8 = 9288$ 字节，可常驻片上紧耦合 SRAM 降低功耗（见 [E14-12](#e14-12)）。

**可穿戴 ANC 与语音上行的共存耦合**：与[第 6 章 §6.1](06_aec.md#sec-6-1)区分“数字波形相减（AEC）”与“空气中声波叠加（ANC / 通透）”的物理分野一致，支持混合 ANC 的 TWS 耳机让前馈外麦（FF）与耳内反馈麦（FB）同时服务 ANC 环路和通话上行，由此产生两项必须解耦的交互：

- **耳道次级路径 $S(z)$ 回声预抵消**：通话期间，受话器同时向封闭耳道播放远端语音与 ANC 反相声波，经**次级路径 $S(z)$**（耳机扬声器经封闭耳道传到耳内 FB 麦的声学通道）耦合入 FB 麦，其声压常比骨导自语音高 $+10$～$+25\ \mathrm{dB}$。因此必须在 FB 信号进入 §14.9 跨模态融合前，利用已知驱动信号与在线辨识的 $\hat S(z)$ 先做耳道内线性回声抵消，防止污染上行流与 $H_{\mathrm{occ}}(f)$ 估计。
- **自语音期间的 `FxLMS` 自适应门控**：自适应反馈/混合 ANC 普遍采用**滤波参考最小均方算法 `FxLMS`**（先用 $\hat S(z)$ 补偿耳道声学通路再更新抗噪权重）来压低耳道残差；佩戴者说话时强骨导自语音进入 FB 误差麦，若不加约束会被 `FxLMS` 误当成噪声引发发散或扭曲自语音。工程系统通常用自语音活动检测器（OVAD，融合 FF/FB 能量比与相干度）实时冻结或收窄 `FxLMS` 步长，并平稳切换至主动闭塞消除（OEC）。

**蓝牙经典免提配置文件（HFP）与低功耗音频（BLE LE Audio）上行链路权衡**：无线空口协议直接限定了可穿戴前端能否向主机传输双耳多通道空间音频。蓝牙经典 **HFP（Hands-Free Profile，免提配置文件）** 基于同步面向连接链路（`SCO` / `eSCO`）；而新一代低功耗蓝牙音频 **BLE LE Audio** 引入了**连接同步流（Connected Isochronous Stream，CIS）**与**广播同步流（Broadcast Isochronous Stream，BIS）**：

| 无线空口协议 | 典型编解码与带宽 | 上行通道与拓扑 | 空间前端工程含义 |
|---|---|---|---|
| **蓝牙经典 HFP**（`SCO` / `eSCO`） | $8\ \mathrm{kHz}$ `CVSD`、$16\ \mathrm{kHz}$ `mSBC`、HFP 1.9 $32\ \mathrm{kHz}$ `LC3-SWB` | 仅**单声道上行**；开启通话时下行常回落语音模式 | 耳机端必须在片上把多麦波束与 §14.9 跨模态融合坍缩为单路单声道发送 |
| **LE Audio**（`CIS` / `BIS`） | LC3 示例：$48\ \mathrm{kHz}$、$10\ \mathrm{ms}$、每帧 $100$ 字节，对应每声道 $80\ \mathrm{kbit/s}$ | `CIS` 可承载协商的单向或双向单播音频流；`BIS` 用于广播 | 双耳分别上行并同时下行，需要两耳和主机均支持并配置相应的源端与接收端音频流 |

表中 LC3 示例取自蓝牙基础音频配置文件的 `48_2_1` 配置，每声道净码率为 $100\times8/0.010=80000\ \mathrm{bit/s}$。规范分别定义最大传输时延和呈现延迟；若要报告端到端延迟，还需在实际设备上从采样输入测到应用输出。双耳融合依赖两路麦克风之间的采样时差与采样率偏差，见[第 10 章 §10.2](10_engineering-practice.md#sec-10-2)和[第 13 章](13_distributed-enhancement.md)。[Bluetooth SIG，BAP §4.4、表 4.1 与表 5.2](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/BAP_v1.0/out/en/index-en.html)。

<a name="sec-14-11"></a>

### 14.11 可复算代码入口、合成音频对照与练习（E14-01～E14-16）

> **配套代码、合成试听音频与复现入口**：本章纯 NumPy 算法核与 16 道练习入口位于 `codes/chapters/ch14/`（涵盖四面体编码、BSM-MagLS、跨模态融合与 $\max\text{-}r_E$/SOFA 核验），运行 `.venv/bin/python -m codes.chapters.ch14.chapter14_exercises` 与 `generate_wearable_audio --check` 即可只读复算全部习题并校验 $6$ 份 $16\,\mathrm{kHz}$ 确定性双音合成 WAV（供机制演示，非实测耳道或风洞录音；含 $4$～$5\,\mathrm{kHz}$ 纯音，佩戴耳机试听前请先调低音量）。
>
> 配套合成试听与核验清单：[干净双音参考](../codes/chapters/ch14/wearable_audio/wearable_clean_ref.wav) ｜ [外置双气导麦受风](../codes/chapters/ch14/wearable_audio/wearable_air_wind_2ch.wav) ｜ [耳内闭塞原始观测](../codes/chapters/ch14/wearable_audio/wearable_inear_occluded.wav) ｜ [单内麦朴素逆均衡](../codes/chapters/ch14/wearable_audio/wearable_inear_equalized.wav) ｜ [跨模态分频 MVDR 融合](../codes/chapters/ch14/wearable_audio/wearable_fused_output.wav) ｜ [通透模式 2 ms 梳状](../codes/chapters/ch14/wearable_audio/wearable_hearthrough_comb.wav) ｜ [三层核验音频清单](../codes/chapters/ch14/wearable_audio/MANIFEST.json)。
>
> 完整模块清单、合成参数、重绘脚本命令与外部库接口校验记录，分别见[练习、音频与复现手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)及[前沿方法与接口核验手册](../codes/chapters/ch00/research/06_frontier_and_verification.md)。

在三层误差核验中，我们将解析期望、导出前 `float64` 分量与重读 16 位整型 WAV 后的稳窗归一化均方误差（按满量程 $32768$ 对齐）分栏记录（[E14-13](#e14-13) 给出完整复算）：

$$\mathrm{NMSE}_{\mathrm{PCM}}
=\frac{\sum_{n=1600}^{30399}\bigl(Y_{\mathrm{int}}[n]
-D_{\mathrm{int}}[n]\bigr)^2}
{\sum_{n=1600}^{30399}D_{\mathrm{int}}[n]^2}.
\tag{14-28}$$

以下 $16$ 道配套练习保留原有标准题号 `E14-01`～`E14-16`，按学习梯度分为两层，方便按需选做：

| 练习层级 | 涵盖题号 | 核心训练主题 | 对应正文与跨章关联 |
|---|---|---|---|
| **基础巩固与核心推导** | [E14-01](#e14-01)～[E14-05](#e14-05) | FOA 四面体编码、开球零陷、三维旋转与 DirAC 扩散度 | §14.2～§14.4 |
| **基础巩固与核心推导** | [E14-06](#e14-06)～[E14-11](#e14-11) | BSM-MagLS、参考混合 IC、Corcos 风噪、跨模态融合与通透梳状 | §14.5～§14.10 |
| **★ 进阶与跨章延伸** | [E14-12](#e14-12)～[E14-16](#e14-16) | SoC 算力/SRAM、音频三层核验、`max-rE` 解码、`SOFA` 延迟与刚性球 $N=2$ HOA | §14.2/§14.4/§14.10 及第 5、10、11 章 |

<a id="e14-01"></a>

#### E14-01：正四面体 A-format 到 SN3D B-format 编码矩阵与通道排序

**题目**：验证式(14-3)正四面体四胶囊方向矩阵 $\mathbf U$ 满足 $\vec 1_4^\top\mathbf U = \vec 0^\top$ 与 $\mathbf U^\top\mathbf U = \frac{4}{3}\mathbf I_3$。取标准心形胶囊 $\alpha = 0.5$，手算水平面 $\theta = 45^\circ$、$\phi = 0^\circ$ 单位平面波产生的四路 A-format 响应，并用式(14-5)解码为 `WXYZ` 与 `ACN` 两种通道序的 SN3D B-format 向量。

**参考答案**：$\mathbf U$ 每列均由两个 $+1/\sqrt{3}$ 与两个 $-1/\sqrt{3}$ 组成，列元素和为零，自身平方和为 $4 \times (1/3) = 4/3$，不同列内积为 $(1 - 1 - 1 + 1)/3 = 0$，故 $\mathbf U^\top\mathbf U = \frac{4}{3}\mathbf I_3$。当 $\theta = 45^\circ$、$\phi = 0^\circ$ 时，源单位向量为 $[1/\sqrt{2}, 1/\sqrt{2}, 0]^\top$。代入式(14-4)（$\alpha = 0.5$）：

- 胶囊 1（FLU）与胶囊 4（BRU）中 $u_{q,x} + u_{q,y}$ 分别为 $+2/\sqrt{3}$ 与 $-2/\sqrt{3}$，故 $a_1 = \frac{1}{2} + \frac{1}{\sqrt{6}} \approx 0.908248$，$a_4 = \frac{1}{2} - \frac{1}{\sqrt{6}} \approx 0.091752$；
- 胶囊 2（FRD）与胶囊 3（BLD）中 $+1/\sqrt{3}$ 与 $-1/\sqrt{3}$ 正负抵消，故 $a_2 = a_3 = 0.5$。

左乘式(14-5)编码矩阵（$g_W = 1/2$、$g_1 = \sqrt{3}/2$）：全向项 $W = \frac{1}{2}(a_1 + a_2 + a_3 + a_4) = 1$，方向项由 $\frac{\sqrt{3}}{2}\cdot\frac{2}{\sqrt{6}}$ 化简得 $X = 1/\sqrt{2}$、$Y = 1/\sqrt{2}$、$Z = 0$。因此 `WXYZ` 序输出为 $[1, 1/\sqrt{2}, 1/\sqrt{2}, 0]^\top$，置换为 `ACN` 序（$[W, Y, Z, X]^\top$）即为 $[1, 1/\sqrt{2}, 0, 1/\sqrt{2}]^\top$。

<a id="e14-02"></a>

#### E14-02：开球四面体阵列的模态零陷频率 $\kappa R = \pi$ 与空间混叠边界

**题目**：设开球四面体全向阵列的球面半径为 $R = 1.5\ \mathrm{cm}$，声速 $c = 343\ \mathrm{m/s}$。求：（1）零阶径向权重 $b_0(\kappa R) = 0$ 对应的首个禁频 $f_{\mathrm{null}}$；（2）经验一阶混叠参考值 $\kappa R = 1$ 对应的频率 $f_{\mathrm{alias}}$；（3）在低频 $f = 100\ \mathrm{Hz}$ 处一阶偶极模态幅度 $|b_1(\kappa R)|$ 及径向逆均衡所需的增益分贝数，并说明正四面体作为球面 2-design 在 $\kappa R < 1$ 时的离散混叠泄漏边界。

**参考答案**：逐项代入计算：

- **（1）首个全向零陷**：令 $\kappa R = 2\pi f R / c = \pi$，解得 $f_{\mathrm{null}} = c / (2R) = 343 / 0.03 \approx 11433.33\ \mathrm{Hz}$，此处 $b_0(\pi) = 0$，开球全向和彻底丢失零阶声压。
- **（2）一阶混叠参考频率**：令 $\kappa R = 1$，由 $f_{\mathrm{alias}} = c / (2\pi R)$ 算出约 $3639.34\ \mathrm{Hz}$，这个参考值用来估计高阶混叠明显的频率范围，低于该频率仍须检查具体阵列的泄漏。
- **（3）低频均衡与 2-design 离散泄漏**：在 $f = 100\ \mathrm{Hz}$ 处，$\kappa R = 3\pi / 343 \approx 0.0274775$，代入式(14-6)得 $|b_1| \approx 0.0091585$，逆均衡增益高达 $-20\log_{10}(0.0091585) \approx +40.76\ \mathrm{dB}$，故必须限幅以防放大自噪声。按 §14.2 球面 2-design 闭合比 $|Z|/|X| = \left|\tan(\kappa R/\sqrt{6})\right|$，水平 $\theta = 45^\circ$ 平面波在 $\kappa R = 0.5$ 与 $1.0$ 时分别诱发 $20.70\%$ 与 $43.26\%$ 的二阶混叠垂直泄漏。

<a id="e14-03"></a>

#### E14-03：三维声场旋转与佩戴者头部追踪逆旋转的区别

**题目**：世界系中有两个单位源：源 A 在正前 $+x$（$\vec b_A = [1, 1, 0, 0]^\top$），源 B 在正左 $+y$（$\vec b_B = [1, 0, 1, 0]^\top$）。对比：（1）将声场主动偏航旋转 $\phi_z = +90^\circ$ 后源 A 的新 FOA 向量；（2）声场静止而佩戴者头部向左偏航 $\phi_z = +90^\circ$ 后，源 A 与源 B 在头部坐标系下的 FOA 向量；（3）验证先偏航 $+90^\circ$ 再俯仰 $+90^\circ$ 与交换次序后的矩阵差非零。

**参考答案**：代入式(14-7)中 $\phi_z = \pi/2$ 的偏航阵 $\mathbf R_z(\pi/2)$（把 $+x$ 映为 $+y$、$+y$ 映为 $-x$）：

- **（1）声场主动旋转**：左乘 $\mathbf R_z(\pi/2)$，源 A 变为 $[1, 0, 1, 0]^\top$（移至 $+y$）。
- **（2）佩戴者头部向左转 $+90^\circ$**：按式(14-9)左乘转置 $\mathbf R_z^\top(\pi/2)$，世界 $+x$ 处的源 A 变为 $[1, 0, -1, 0]^\top$（落在头部正右方 $-y_{\mathrm{head}}$），世界 $+y$ 处的源 B 变为 $[1, 1, 0, 0]^\top$（正对鼻尖 $+x_{\mathrm{head}}$），与听觉直觉一致。
- **（3）非交换性验证**：计算 $\mathbf R_z(\pi/2)\mathbf R_y(\pi/2) - \mathbf R_y(\pi/2)\mathbf R_z(\pi/2)$，差矩阵含 $6$ 个幅值为 $1$ 的非零元，Frobenius 范数为 $\sqrt{6} \approx 2.4495 > 0$，证得三维有限欧拉旋转不可交换。

<a id="e14-04"></a>

#### E14-04：有功声强、无功声强与扩散度 $\psi \in [0, 1]$ 的边界验证

**题目**：在归一化媒质 $\rho_0 = 1$、$c = 1$ 下，分别计算下列三种波场的 $\vec I_a, \vec I_r, E$ 与 $\psi$：（1）单列 $+x$ 行波 $p = 1$、$\vec u = [1, 0, 0]^\top$；（2）两列反向等幅平面波在原点波腹叠加 $p = 2$、$\vec u = [0, 0, 0]^\top$；（3）纯无功正交场 $p = 1$、$\vec u = [\mathrm{j}, 0, 0]^\top$。

**参考答案**：代入式(14-11)～(14-12)逐一核验：

- **（1）自由场行波**：$\vec I_a = [0.5, 0, 0]^\top$，$\vec I_r = \vec 0$，$E = 0.5$，$\psi = 0$。
- **（2）驻波声压波腹**：$\vec I_a = \vec 0$，$\vec I_r = \vec 0$，$E = \frac{4}{4} + 0 = 1.0$，$\psi = 1.0$；净有功能流为零故无明确主波达方向，实现中应标记方向无效并跳过归一化除法。
- **（3）纯无功正交场**：$p^*\vec u = [\mathrm{j}, 0, 0]^\top$，实部 $\vec I_a = \vec 0$，虚部 $\vec I_r = [0.5, 0, 0]^\top$，$E = \frac{1}{4} + \frac{1}{4} = 0.5$，$\psi = 1.0$，能量仅局部吞吐而不向外净辐射。

<a id="e14-05"></a>

#### E14-05：DirAC 参数化空间音频主分量与扩散分量能量分解

**题目**：（1）对 $\Delta\phi = 90^\circ$ 的双正交波（$E = 1.0$、$\psi = 1 - 1/\sqrt{2}$），求 DirAC 解码器分给直达定向流 $(1 - \psi)E$ 与扩散环境流 $\psi E$ 的能量；（2）设有两个等功率、跨帧四相正交（相位依次取 $0^\circ, 90^\circ, 180^\circ, 270^\circ$）的反向声源分别沿 $+x$ 与 $-x$ 入射，求四快拍统计平均下的 $\mathbb{E}[E]$、$\mathbb{E}[\vec I_a]$ 与 $\psi$，说明该结果揭示的模型边界。

**参考答案**：分两步核对：

- （1）直达流能量为 $(1 - \psi)E = \frac{1}{\sqrt{2}} \approx 0.707107$，扩散流能量为 $\psi E = 1 - \frac{1}{\sqrt{2}} \approx 0.292893$，两者之和精确守恒为 $1.0$。
- （2）反向双波在第 $k$ 个快拍有 $p_k = 1 + e^{\mathrm{j}\phi_k}$、$u_{x,k} = 1 - e^{\mathrm{j}\phi_k}$。四快拍平均下交叉项抵消，$\mathbb{E}[|p|^2] = 2$、$\mathbb{E}[|u_x|^2] = 2$，故 $\mathbb{E}[E] = 1.0$，而乘积 $p_k^* u_{x,k} = -2\mathrm{j}\sin\phi_k$ 的实部恒为零，故 $\mathbb{E}[\vec I_a] = \vec 0$、$\psi = 1.0$。此时单波 DirAC 会将全部能量路由至去相关扩散器，丢失两侧说话人的点声像；多说话人同频重叠场景需改用高阶 Ambisonics（HOA）或子空间多源参数化方法（如空间重分配或 Epain 与 Jin 2016 年提出的 COMEDIE 协方差扩散度估计）。

<a id="e14-06"></a>

#### E14-06：BSM-MagLS 交替相位投影一步精确恢复与目标单调性验证

**题目**：（1）在式(14-19)（锚点手算 14-2）的双麦三方向阵列上，从零相位初值出发执行 $1$ 步 BSM-MagLS 更新，验证其输出幅度与目标幅度完全一致；（2）作为图 77(b) $Q = 72$ 稠密网格的粗网格对照，在半径 $2.5\ \mathrm{cm}$ 四麦圆阵、$4\ \mathrm{kHz}$、$Q = 12$ 个等间隔水平方位角（目标调幅 $1 + 0.60\sin\varphi$）与正则化 $\varepsilon = 0.05$ 下运行 $25$ 轮 BSM-MagLS，核对目标序列单调不增且加权幅度误差显著低于 BSM-LS。

**参考答案**：分两步验证：

- **（1）双麦三方向精确恢复**：对照锚点手算 14-2，零初相更新直接得到 $\vec w^{(1)} = [1, 0]^\top$ 与全向平坦幅度 $|\hat{\vec p}| = [1, 1, 1]^\top$，幅度均方误差一步归零（相较同阵列 BSM-LS 的 $(4 - 2\sqrt{2})/3 \approx 0.390524$ 消除了正横零陷）。
- **（2）粗网格 $Q = 12$ 单调性核验**：运行 `chapter14_exercises` 的 `E14-06` 条目，BSM-LS 平均幅度均方误差约为 $0.2441$，而 $25$ 轮 BSM-MagLS 将其压低至约 $0.00049$（精确值 $0.000485$，最大方向幅度偏差仅约 $0.34\ \mathrm{dB}$），全部相邻迭代步均满足 $J^{(t+1)} - J^{(t)} \le 0$。

<a id="e14-07"></a>

#### E14-07：BSM 方向加权矩阵与 Tikhonov 正则化权衡

**题目**：在式(14-19)模型中，若将方向权重改为优先保护正前方正横 $0^\circ$ 的 $\mathbf W_\Omega = \operatorname{diag}(1, 4, 1)$，分别在 $\varepsilon = 0$ 与 $\varepsilon = 2.0$ 下求 BSM-LS 权重 $\vec w$、权重范数平方 $\|\vec w\|_2^2$（白噪声放大指标）及正前方合成幅度 $|\hat p_2|$。

**参考答案**：当 $\mathbf W_\Omega = \operatorname{diag}(1, 4, 1)$ 时：

$$\begin{aligned}
\mathbf H\mathbf W_\Omega\mathbf H^H
&=\begin{bmatrix}6 & 4\\4 & 6\end{bmatrix},\\
\mathbf H\mathbf W_\Omega\vec p_e^*
&=\begin{bmatrix}-2 & -4\end{bmatrix}^\top.
\end{aligned}$$

（1）$\varepsilon = 0$ 时：行列式为 $36 - 16 = 20$，求逆相乘解得 $\vec w = [0.2, -0.8]^\top$，正前方合成响应 $\hat p_2 = 0.2 - 0.8 = -0.6$（幅度回升至 $0.6$，消除了等权时的零陷），$\|\vec w\|_2^2 = 0.04 + 0.64 = 0.68$。（2）$\varepsilon = 2.0$ 时：正规矩阵对角元增至 $8$（行列式 $48$），解得 $\vec w = [0, -0.5]^\top$，$\|\vec w\|_2^2$ 降至 $0.25$（白噪声放大减小 $4.35\ \mathrm{dB}$），正前方幅度调整为 $0.5$。

<a id="e14-08"></a>

#### E14-08：参考麦克风混合系数 $\beta$ 对耳间相干度与降噪量的精细折中

**题目**：在锚点手算 14-3 的对称双耳模型（$\gamma_{\mathrm{in}} = 0.2$）中，先核对纯 BMVDR（$\beta = 0$）时的输出相干度与降噪增益，再求解若感知设计规范要求输出背景噪声耳间相干度不得高于 $\mathrm{IC}_{\max} = 0.5$ 时所需的最小参考混合系数 $\beta_{\min}$ 及保留的单耳信噪比增益。

**参考答案**：对照锚点手算 14-3，纯 BMVDR（$\beta = 0$）时输出噪声方差为 $\sigma_{\mathrm{out}}^2 = 0.6$（SNR 增益 $+2.22\ \mathrm{dB}$），背景耳间相干度坍缩为 $\mathrm{IC}_{\mathrm{out}}(0) = 1.00000$。

由解析通式令 $(3 - 2\beta^2)/(3 + 2\beta^2) \le 1/2$，去分母得 $6 - 4\beta^2 \le 3 + 2\beta^2$，化简为 $6\beta^2 \ge 3$，解得 $\beta \ge 1/\sqrt{2} \approx 0.707107$。取临界值 $\beta_{\min} = 1/\sqrt{2}$ 代入方差公式得 $\sigma_{\mathrm{out}}^2 = 0.6 + 0.4 \times 0.5 = 0.8$：此时目标双耳线索无损，背景耳间相干度控制在 $0.50000$，仍保留 $10\log_{10}(1 / 0.8) \approx +0.9691\ \mathrm{dB}$ 的双耳协同降噪增益。

<a id="e14-09"></a>

#### E14-09：Corcos 湍流风噪相干长度与声学扩散场相干度计算

**题目**：给定耳机双外麦间距 $d = 1.5\ \mathrm{cm}$、微风对流速度 $U_c = 3.0\ \mathrm{m/s}$、流向衰减系数 $\alpha_{\mathrm{long}} = 0.14$、声速 $c = 343\ \mathrm{m/s}$，计算 $f \in \{100, 250, 500, 1000, 2000\}\ \mathrm{Hz}$ 五个频点上的风噪相干度 $\gamma_{\mathrm{wind}}(f)$ 与声扩散相干度 $\gamma_{\mathrm{acoustic}}(f)$。

**参考答案**：按式(14-23)逐点代入（注意 $\frac{2\pi d}{U_c} = 0.01\pi\ \mathrm{s}$）：

- $100\ \mathrm{Hz}$：$\gamma_{\mathrm{wind}} = e^{-0.14\pi} \approx 0.64415$，$\gamma_{\mathrm{acoustic}} \approx 0.99987$；
- $250\ \mathrm{Hz}$：$\gamma_{\mathrm{wind}} = e^{-0.35\pi} \approx 0.33302$，$\gamma_{\mathrm{acoustic}} \approx 0.99921$；
- $500\ \mathrm{Hz}$：$\gamma_{\mathrm{wind}} = e^{-0.70\pi} \approx 0.11090$，$\gamma_{\mathrm{acoustic}} \approx 0.99686$；
- $1000\ \mathrm{Hz}$：$\gamma_{\mathrm{wind}} = e^{-1.40\pi} \approx 0.01230$，$\gamma_{\mathrm{acoustic}} \approx 0.98746$；
- $2000\ \mathrm{Hz}$：$\gamma_{\mathrm{wind}} = e^{-2.80\pi} \approx 0.00015$，$\gamma_{\mathrm{acoustic}} \approx 0.95042$。

在 $500\ \mathrm{Hz}$ 以上风噪已基本退化为对角白噪声，而环境声直至 $2\ \mathrm{kHz}$ 仍高于 $0.95$，跨麦相干度差值成为区分风噪与远场声的可靠物理判据。

<a id="e14-10"></a>

#### E14-10：气导与耳道闭塞内麦跨模态 MVDR 及 MMSE 融合权重推导

**题目**：沿用锚点手算 14-4 的两组参数（$\phi_s = 1$）：低频 $250\ \mathrm{Hz}$ 取 $H_{\mathrm{occ}} = 2.0$ 与 $\mathbf R_{nn} = \operatorname{diag}(4.0, 0.04)$，高频 $4000\ \mathrm{Hz}$ 取 $H_{\mathrm{occ}} = 0.1$ 与 $\mathbf R_{nn} = \operatorname{diag}(0.05, 0.04)$。

请计算式(14-25)对应的维纳后置增益、权重向量 $\vec g_{\mathrm{MMSE}}$ 与最小均方误差 $\mathrm{MSE}_{\mathrm{MMSE}}$，并核对单内麦朴素逆均衡在 $4000\ \mathrm{Hz}$ 处的噪声放大倍数。

**参考答案**：逐频计算：

- **（1）$250\ \mathrm{Hz}$**：已知 $\mathrm{SINR}_{\mathrm{out}} = 100.25 = 401/4$，维纳标量增益为 $401/405 \approx 0.990123$，$\vec g_{\mathrm{MMSE}} = [1/405, 200/405]^\top$，最小均方误差 $\mathrm{MSE}_{\mathrm{MMSE}} = 4/405 \approx 0.009877$。
- **（2）$4000\ \mathrm{Hz}$**：已知 $\mathrm{SINR}_{\mathrm{out}} = 20.25 = 81/4$，维纳标量增益为 $81/85 \approx 0.952941$，$\vec g_{\mathrm{MMSE}} = [80/85, 10/85]^\top$，最小均方误差 $\mathrm{MSE}_{\mathrm{MMSE}} = 4/85 \approx 0.047059$。
- **（3）朴素逆均衡对比**：单内麦在 $4000\ \mathrm{Hz}$ 乘增益 $1/0.1 = 10$，将底噪方差从 $0.04$ 放大至 $10^2 \times 0.04 = 4.0$（功率恶化 $+20.00\ \mathrm{dB}$），是跨模态 MVDR 残余噪声方差（$4/81 \approx 0.04938$）的 $81$ 倍。

<a id="e14-11"></a>

#### E14-11：TWS 通透模式处理延迟与耳道漏声梳状陷波设计核算

**题目**：设通透模式漏声与电声增益均为 $1.0$。（1）列出 $\tau_{\mathrm{proc}} = 2.0\ \mathrm{ms}$ 时 $[0, 4500]\ \mathrm{Hz}$ 内的全部相消陷波频率；（2）若工程规范要求在 $f \le 2000\ \mathrm{Hz}$ 范围内电声通路相对漏声通路的相位滞后不超过 $30^\circ$（$\pi/6\ \mathrm{rad}$），求允许的最大两路相对到达延迟 $\tau_{\max}$。

**参考答案**：分两步求解：

- **（1）陷波列举**：由式(14-27)得 $f_m = 250(2m + 1)\ \mathrm{Hz}$。在 $4500\ \mathrm{Hz}$ 以内取 $m = 0, \ldots, 8$，共 $9$ 个陷波，依次为 $250, 750, 1250, 1750, 2250, 2750, 3250, 3750, 4250\ \mathrm{Hz}$。
- **（2）相位滞后上限**：约束 $2\pi f\tau_{\mathrm{proc}} \le \pi/6$ 在最高频 $f = 2000\ \mathrm{Hz}$ 最紧，解得 $\tau_{\max} = 1/(12 \times 2000)\ \mathrm{s} \approx 41.67\ \mu\mathrm{s}$。此时 $2000\ \mathrm{Hz}$ 处两路叠加幅度为 $2\cos 15^\circ \approx 1.9319$，避免了相消凹陷。

<a id="e14-12"></a>

#### E14-12：眼镜与 TWS 超低功耗算力、内存与帧延迟预算核算

**题目**：对比同一颗可穿戴音频 SoC 上的两条流水线：（1）上行通话三通道（双外麦 + 单内麦）WOLA 跨模态融合链路，采样率 $f_s = 16\ \mathrm{kHz}$、FFT 窗长 $N = 256$、跳长 $H = 128$，计算分析窗时长、稳定帧调用周期、非负频点数及保存一套 `complex64` 噪声协方差所需的字节数；（2）本地通透模式单耳 $16$ 抽头时域 FIR 滤波器运行在 $96\ \mathrm{kHz}$ 高采样率下，计算单样本采样周期与每秒乘加次数（MAC/s）。

**参考答案**：按两条通路分别核算：

- （1）上行链路分析窗时长为 $256 / 16000 = 16.0\ \mathrm{ms}$，新增音频帧调用周期为 $H / f_s = 128 / 16000 = 8.0\ \mathrm{ms}$。按[第 10 章 §10.4.2 式(10-20)](10_engineering-practice.md#sec-10-4-2)，实时因子分母须取新增源音频时长 $8.0\ \mathrm{ms}$ 而非分析窗长 $16.0\ \mathrm{ms}$。非负频点数为 $256/2 + 1 = 129$，每频点 $3 \times 3$ 矩阵含 $9$ 个 `complex64`（$8$ 字节），共占 $129 \times 9 \times 8 = 9288$ 字节（`complex128` 翻倍为 $18576$ 字节）。
- （2）通透时域链路单样本周期为 $10^6 / 96000 \approx 10.417\ \mu\mathrm{s}$，单耳每秒乘加次数为 $96000 \times 16 = 1.536 \times 10^6\ \mathrm{MAC/s}$（约 $1.54\ \mathrm{MMAC/s}$），可由毫瓦级低功耗硬件协处理器常驻运行。

<a id="e14-13"></a>

#### E14-13：6 组可穿戴合成音频的解析期望、双精度浮点与 16 位 PCM 三层对账

**题目**：运行 `chapter14_exercises` 的 `E14-13` 条目，核对稳定窗 $[1600, 30400)$ 上 `wearable_air_wind_2ch`（第 $0$ 声道）、`wearable_inear_equalized`、`wearable_fused_output` 与 `wearable_hearthrough_comb` 四路信号相对 `wearable_clean_ref` 的解析、浮点与 16 位 PCM 均方误差。

同时请解释：`wearable_hearthrough_comb` 的稳态解析值与因果有限窗实测值之间存在微小尾差（浮点 MSE 差约 $7.83 \times 10^{-9}$），且 $4000\ \mathrm{Hz}$ 幅度差约 $3.64 \times 10^{-8}$，其物理来源是什么？

**参考答案**：在 $28800$ 点整数周期稳定窗上：

- 外麦受风通道：解析与浮点 MSE 均为 $0.020 + 0.00025 = 0.020250$，16 位 PCM 实测约为 $0.020250$（$\mathrm{NMSE} \approx 2.025$）；
- 内麦朴素逆均衡：目标失真为零，高频底噪放大 $100$ 倍使解析与浮点 MSE 达 $0.00005 + 0.020 = 0.020050$，16 位 PCM 实测约为 $0.020049$（$\mathrm{NMSE} \approx 2.005$）；
- 跨模态 MVDR 融合：解析与浮点 MSE 精确等于 $0.005/100.25 + 0.005/20.25 \approx 0.00029679$，16 位 PCM 实测约为 $0.00029680$（$\mathrm{NMSE} \approx 0.02968$，相对单模态降低逾 $67$ 倍）；
- 通透 $2\ \mathrm{ms}$ 梳状叠加：无限稳态解析 MSE 为 $0.005 + 0.005 = 0.010000$，因果有限窗 `float64` 实测低约 $7.83 \times 10^{-9}$，16 位 PCM 实测约 $0.010001$（$\mathrm{NMSE} \approx 1.00011$）。上述微小尾差源于因果延迟波形在窗口前端 $n \in [1600, 1632)$ 读取了 $n - 32 \in [1568, 1600)$ 的升余弦淡入过渡段（包络由 $0.999013$ 升至 $1.0$），清晰区分了无限稳态与有限因果边界。

<a id="e14-14"></a>

#### E14-14：一阶 Ambisonics 扬声器能量矢量解码与旁瓣抑制

**题目**：设 $L$ 支扬声器构成中心对称的 $D$ 维球面 3-design 各向同性布局，满足一阶矩 $\sum_\ell \vec u_\ell = \vec 0$、三阶矩 $\sum_\ell (\vec u_\ell^\top \vec n_s)^2 \vec u_\ell = \vec 0$ 以及二阶矩 $\mathbf U^\top\mathbf U = \frac{L}{D}\mathbf P_D$。取布局所在空间内的单位源方向，即 $\mathbf P_D\vec n_s=\vec n_s$。

具体取两种六扬声器配置：$D = 2$ 取正六边形环阵（$L = 6$，$\mathbf P_2 = \operatorname{diag}(1, 1, 0)$），$D = 3$ 取三维正八面体（$L = 6$，$\mathbf P_3 = \mathbf I_3$）。作为对照，§14.2 的四元正四面体仅为 2-design，不满足三阶矩归零。

一阶解码器以偶极阶次权重 $g_1 \ge 0$ 馈送扬声器，求：（1）证明馈送增益平方和 $\sum_\ell d_\ell^2$ 与源方向 $\vec n_s$ 无关，导出 Gerzon 能量矢量 $\vec r_E$ 闭式并求 $D = 2, 3$ 下最大化 $\|\vec r_E\|_2$ 的最优权重 $g_1^{\star}$；（2）对正前源 $\vec n_s = [1, 0, 0]^\top$，复算两种布局在基础解码（$g_1 = 1$）、$\max\text{-}r_E$ 与同相解码（$g_1 = 1/D$）下的 $\|\vec r_E\|_2$、最小增益和相对 Basic 的后方馈送功率变化。各模式使用同一零阶馈送增益 $1/L$。

**参考答案**：（1）在 $D \in \{2, 3\}$ 球面 3-design 上，源单位向量 $\vec n_s$ 满足一次和 $\sum_{\ell=1}^L (\vec u_\ell^\top \vec n_s) = 0$、二次和 $\sum_{\ell=1}^L (\vec u_\ell^\top \vec n_s)^2 = L / D$ 及三阶奇次矩 $\sum_{\ell=1}^L (\vec u_\ell^\top \vec n_s)^2 \vec u_\ell = \vec 0$。

将馈送增益 $d_\ell(\vec n_s) = \frac{1}{L}(1 + D g_1 \vec u_\ell^\top\vec n_s)$ 平方后求和，一次交叉项为零，得 $\sum_\ell d_\ell^2 = \frac{1}{L}(1 + D g_1^2)$，与 $\vec n_s$ 无关。再计算加权方向和 $\sum_\ell d_\ell^2\vec u_\ell$：零次与二次奇对称项归零，仅剩一次交叉项 $\frac{2g_1}{L}\vec n_s$，相除后约去 $1/L$ 得到：

$$\begin{aligned}
d_\ell(\vec n_s)
&=\frac{1}{L}\bigl(1+D\,g_1\,\vec u_\ell^\top\vec n_s\bigr),\\
\vec r_E
&=\frac{\sum_{\ell=1}^L d_\ell^2\vec u_\ell}
{\sum_{\ell=1}^L d_\ell^2}
=\frac{2g_1}{1+D\,g_1^2}\,\vec n_s.
\end{aligned}\tag{14-29}$$

对 $f(g_1) = 2g_1 / (1 + D g_1^2)$ 求导，令分子 $2(1 - D g_1^2) = 0$，解得最优权重 $g_1^{\star} = 1 / \sqrt{D}$。二维环阵（$D = 2$）对应二阶切比雪夫多项式 $T_2(g_1) = 2g_1^2 - 1 = 0$ 的正根 $1/\sqrt{2} \approx 0.707107$；三维球面阵（$D = 3$）对应二阶勒让德多项式 $P_2(g_1) = \frac{1}{2}(3g_1^2 - 1) = 0$ 的正根 $1/\sqrt{3} \approx 0.577350$，两者不可混用。

（2）取 $\vec n_s = [1, 0, 0]^\top$ 逐项核对（对应配套全景声解码核与 `E14-14` 条目）：

- **二维正六边形环阵（$D = 2, L = 6$）**：基础解码（$g_1 = 1$）给出 $\|\vec r_E\|_2 = 2/3 \approx 0.666667$，正后方 $-x$ 增益为 $-1/6 \approx -0.166667$；$\max\text{-}r_E$（$g_1 = 1/\sqrt{2}$）将 $\|\vec r_E\|_2$ 升至 $1/\sqrt{2} \approx 0.707107$（能量散布角 $2\arccos\|\vec r_E\|_2 = 90.00^\circ$），后方增益压低至 $(1 - \sqrt{2})/6 \approx -0.069036$，相对 Basic 的后方馈送功率比 $(\sqrt{2} - 1)^2$ 对应功率变化 $-7.66\ \mathrm{dB}$；同相解码（$g_1 = 0.5$）令后方增益归零并保持 $\|\vec r_E\|_2 = 2/3$。
- **三维正八面体阵（$D = 3, L = 6$）**：基础解码（$g_1 = 1$）增益为 $[2/3, -1/3, 1/6, 1/6, 1/6, 1/6]$，$\|\vec r_E\|_2 = 0.500000$，正后方出现 $-1/3$ 反相旁瓣；三维 $\max\text{-}r_E$（$g_1 = 1/\sqrt{3}$）将 $\|\vec r_E\|_2$ 提至 $1/\sqrt{3} \approx 0.577350$，后方增益降至 $(1 - \sqrt{3})/6 \approx -0.122008$，相对 Basic 的后方馈送功率变化为 $-8.73\ \mathrm{dB}$；三维同相解码（$g_1 = 1/3$）给出非负馈送 $[1/3, 0, 1/6, 1/6, 1/6, 1/6]$，后方馈送归零，$\|\vec r_E\|_2$ 回到 $0.5$。

<a id="e14-15"></a>

#### E14-15：SOFA 双耳测量坐标约定与头部追踪延迟容限

**题目**：（1）在 AES69-2022（`SOFA 2.1`）`SimpleFreeFieldHRIR` 规范中，`ReceiverPosition` 采用听者局部坐标（$+x$ 正前、$+y$ 正左、$+z$ 正上），而 `ListenerView`/`ListenerUp` 给出全局方向。球面三元组 `[az_deg, el_deg, r_m]` 按 $x = r\cos\phi\cos\theta$、$y = r\cos\phi\sin\theta$、$z = r\sin\phi$ 转换为直角坐标。

请手算源位置 `[30, 45, 1.5]` 的精确笛卡尔坐标，并指出默认姿态下两种配置故障：一是双耳接收矩阵 $\begin{bmatrix}90 & 0 & 0.09\\ -90 & 0 & 0.09\end{bmatrix}$ 漏标球面属性，二是左右耳误写成 $\begin{bmatrix}0 & -0.09 & 0\\ 0 & +0.09 & 0\end{bmatrix}$。

（2）设世界系水平面（$\phi = 0^\circ$）有一单位平面波 $|p| = 1$，佩戴者以偏航角速度 $\dot\theta_{\mathrm{yaw}} = 180^\circ/\mathrm{s}$ 转头。推导总延迟 $\tau_{\mathrm{lag}}$ 引起的角度滞后与 FOA 弦长误差，对比 $20\ \mathrm{ms}$、$80\ \mathrm{ms}$ 链路及施加 $\hat\tau = 65\ \mathrm{ms}$ 线性前瞻后的稳态滞后与急停超调。

**参考答案**：（1）代入 $\theta = 30^\circ$（$\cos 30^\circ = \sqrt{3}/2$）、$\phi = 45^\circ$（$\cos 45^\circ = \sin 45^\circ = \sqrt{2}/2$）与 $r = 3/2\ \mathrm{m}$，得精确笛卡尔坐标 $[3\sqrt{6}/8, 3\sqrt{2}/8, 3\sqrt{2}/4]^\top \approx [0.918559, 0.530330, 1.060660]^\top\ \mathrm{m}$（模长还原 $1.5\ \mathrm{m}$）。

默认姿态下听者左耳轴 $\vec v_{\mathrm{up}} \times \vec v_{\mathrm{view}}$ 指向 $+y$，合规球面双耳转换后为左耳 $[0, +0.09, 0]^\top\ \mathrm{m}$、右耳 $[0, -0.09, 0]^\top\ \mathrm{m}$，头部偏航后局部耳位不再重复投影到全局左轴。

若漏读 `Type = "spherical"` 属性，解析器会把 $90^\circ$ 误当作 $x = +90\ \mathrm{m}$；若首行左耳写成 $y_{\mathrm{L}} = -0.09\ \mathrm{m} < 0$，则双耳 ITD/ILD 镜像颠倒。配套函数 `audit_sofa_simple_freefield_geometry` 可依据局部耳位正负、对称性与头半径启发式自动检出这两类配置错误。

（2）设延迟 $\tau_{\mathrm{lag}}$ 引入的方位偏差为 $\delta = \Delta\theta_{\mathrm{lag}} \in [0, \pi]$。纯偏航下零阶 $W$ 与垂直分量 $Z$ 不变，误差集中于水平偶极向量之差，其模平方展开为：

$$\begin{aligned}
\|\vec b_{\mathrm{lag}}-\vec b_{\mathrm{ideal}}\|_2^2
&=|p|^2\cos^2\phi\bigl[(\cos(\theta-\delta)-\cos\theta)^2\\
&\quad+(\sin(\theta-\delta)-\sin\theta)^2\bigr]\\
&=|p|^2\cos^2\phi\,(2-2\cos\delta)\\
&=4|p|^2\cos^2\phi\,\sin^2(\delta/2).
\end{aligned}$$

两边开方得到：

$$\begin{aligned}
\Delta\theta_{\mathrm{lag}}
&=|\dot\theta_{\mathrm{yaw}}|\,\tau_{\mathrm{lag}},\\
\|\vec b_{\mathrm{lag}}-\vec b_{\mathrm{ideal}}\|_2
&=2|p|\cos\phi\,\sin(\Delta\theta_{\mathrm{lag}}/2).
\end{aligned}\tag{14-30}$$

在 $\dot\theta_{\mathrm{yaw}} = 180^\circ/\mathrm{s}$、$|p| = 1$、$\phi = 0^\circ$ 下逐档复算：

- **专用低延迟链路（$\tau_{\mathrm{lag}} = 20\ \mathrm{ms}$）**：$\Delta\theta_{\mathrm{lag}} = 3.60^\circ$（弦长误差 $2\sin 1.80^\circ \approx 0.062822$），虽略高于静态正前最小可觉差（MAA 约 $1^\circ$～$2^\circ$），但仍落在动态最小可觉运动角（MAMA 约 $4^\circ$～$6^\circ$）容限内，听感保持稳定锚定；
- **缓冲无线链路（$\tau_{\mathrm{lag}} = 80\ \mathrm{ms}$）**：$\Delta\theta_{\mathrm{lag}} = 14.40^\circ$（弦长误差 $\approx 0.250666$），超过静态 MAA 七倍以上，声像在转头瞬间明显拖尾；
- **线性前瞻补偿（$\hat\tau = 65\ \mathrm{ms}$）**：匀速转头段残余延迟压缩至 $|80 - 65| = 15\ \mathrm{ms}$，滞后降至 $2.70^\circ$（弦长误差 $\approx 0.047120$）；但头部突然刹停时，无阻尼纯线性外推会产生 $|\dot\theta_{\mathrm{yaw}}|\hat\tau = 11.70^\circ$ 的反向超调，因此实用引擎通常将前瞻限制在 $20$～$40\ \mathrm{ms}$ 并配合角加速度门控。

<a id="e14-16"></a>

#### E14-16：刚性球高阶全景声（$N=2$ 九通道 vs. $N=1$ 四通道）径向模态提升与低频 WNG 放大

**题目**：考虑半径 $R = 4.2\ \mathrm{cm}$（商用 $Q = 32$ 胶囊 Eigenmike em32 尺度）、声速 $c = 343\ \mathrm{m/s}$ 的刚性实心球面阵列，采用 §14.2 球面均值归一化口径。该口径满足低频零阶极限 $b_0^{\mathrm{rigid}}(0) = 1$，即把[附录 C §18.6.2 式(18-20)](18_appendix-advanced-math.md#sec-18-6-2)的刚性球权重除以 $4\pi$：

$$\begin{aligned}
b_l^{\mathrm{rigid}}(\kappa R)
&=\mathrm{j}^l\!\left[j_l(\kappa R)
-\frac{j_l'(\kappa R)}{h_l^{(2)\prime}(\kappa R)}\,
h_l^{(2)}(\kappa R)\right]\\
&=\frac{\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)}.
\end{aligned}$$

对比一阶 FOA（$N = 1$，共 $4$ 通道）与二阶 HOA（$N = 2$，共 $9$ 通道）在 $\kappa R \in \{0.2, 0.5, 1.0\}$ 上的径向均衡表现：

1. 计算对应频率 $f$、各阶模长 $\lvert b_l^{\mathrm{rigid}}\rvert$ 与无正则逆均衡增益 $20\log_{10}(1/\lvert b_l^{\mathrm{rigid}}\rvert)$，核验低频斜率 $l=1$（$+20\ \mathrm{dB/dec}$）与 $l=2$（$+40\ \mathrm{dB/dec}$）；
2. 代入 §14.2 的 Tikhonov 径向滤波器 $d_l(\kappa R) = b_l^{\mathrm{rigid}*} / (\lvert b_l^{\mathrm{rigid}}\rvert^2 + \lambda_{\mathrm{reg}}^2)$（取 $\lambda_{\mathrm{reg}} = \beta = 0.05$），对比各阶正则增益、保留响应 $h_l^{\mathrm{reg}} = d_l b_l^{\mathrm{rigid}}$、平面波分解（PWD）白噪声增益 $\mathrm{WNG}^{(N)}/Q$（及 $Q = 32$ 时的 $\mathrm{WNG}_{Q=32}^{(N)}$）与 N3D 均通道底噪放大 $\bar{G}_{\mathrm{noise}}^{(N)}$，说明为何实用 HOA 编码器在空间截止频率以下需自动从 $N = 2$ 平滑回退至 $N = 1$。

**参考答案**：（1）由 $f = \kappa R \cdot c / (2\pi R)$ 算得 $\kappa R \in \{0.2, 0.5, 1.0\}$ 依次对应 $f \approx 259.95, 649.88, 1299.77\ \mathrm{Hz}$。展开前两阶第二类球汉克尔导数，得到便于手算复核的有理恒等式（记 $x = \kappa R$）：

$$\begin{aligned}
\frac{1}{\lvert b_0^{\mathrm{rigid}}(x)\rvert^2}
&=1+x^2,\qquad
\frac{1}{\lvert b_1^{\mathrm{rigid}}(x)\rvert^2}
=\frac{4}{x^2}+x^2,\\
\frac{1}{\lvert b_2^{\mathrm{rigid}}(x)\rvert^2}
&=\frac{81}{x^4}+\frac{9}{x^2}-2+x^2.
\end{aligned}$$

在 $x \ll 1$ 时保留主项，得到低频渐近关系 $\lvert b_1^{\mathrm{rigid}}(x)\rvert \approx x/2$（逆增益按 $+20\ \mathrm{dB/dec}$ 上升）与 $\lvert b_2^{\mathrm{rigid}}(x)\rvert \approx x^2/9$（逆增益按 $+40\ \mathrm{dB/dec}$ 陡增）。

由均值不等式可知，Tikhonov 滤波器模长满足严格上限 $\lvert d_l\rvert \le \frac{1}{2\lambda_{\mathrm{reg}}} = 10$（$+20.00\ \mathrm{dB}$），恰好在 $\lvert b_l\rvert = \lambda_{\mathrm{reg}}$ 处取得。逐点复算结果见下表（对应 `E14-16`）：

| $\kappa R$（$f$） | 阶次 $l$（通道数） | $\lvert b_l^{\mathrm{rigid}}\rvert$ | 无正则提升（dB） | 正则增益 $\lvert d_l\rvert$（dB） | 正则保留响应 $h_l^{\mathrm{reg}}$ |
|---|---|---:|---:|---:|---:|
| $0.2$（$259.95\ \mathrm{Hz}$） | $l=0$（$1$） | $0.980581$ | $+0.17$ | $+0.15$ | $0.9974$ |
| $0.2$（$259.95\ \mathrm{Hz}$） | $l=1$（$3$） | $0.099980$ | $+20.00$ | $+18.06$ | $0.7999$ |
| $0.2$（$259.95\ \mathrm{Hz}$） | $l=2$（$5$） | $0.004435$ | $+47.06$ | $+4.91$ | $0.0078$ |
| $0.5$（$649.88\ \mathrm{Hz}$） | $l=0$（$1$） | $0.894427$ | $+0.97$ | $+0.94$ | $0.9969$ |
| $0.5$（$649.88\ \mathrm{Hz}$） | $l=1$（$3$） | $0.248069$ | $+12.11$ | $+11.76$ | $0.9610$ |
| $0.5$（$649.88\ \mathrm{Hz}$） | $l=2$（$5$） | $0.027418$ | $+31.24$ | $+18.52$ | $0.2312$ |
| $1.0$（$1299.77\ \mathrm{Hz}$） | $l=0$（$1$） | $0.707107$ | $+3.01$ | $+2.97$ | $0.9950$ |
| $1.0$（$1299.77\ \mathrm{Hz}$） | $l=1$（$3$） | $0.447214$ | $+6.99$ | $+6.88$ | $0.9877$ |
| $1.0$（$1299.77\ \mathrm{Hz}$） | $l=2$（$5$） | $0.106000$ | $+19.49$ | $+17.75$ | $0.8180$ |

由 $\kappa R = 0.5$ 降至 $0.2$（跨度 $0.3979\ \mathrm{dec}$），一阶逆提升增加 $7.89\ \mathrm{dB}$（$19.84\ \mathrm{dB/dec}$），二阶逆提升骤增 $15.82\ \mathrm{dB}$（$39.76\ \mathrm{dB/dec}$），印证了 $(\kappa R)^{-l}$ 幂律缩放。

在 $\kappa R = 1.0$ 处有精确值 $\lvert b_0\rvert = 1/\sqrt{2}$、$\lvert b_1\rvert = 1/\sqrt{5}$、$\lvert b_2\rvert = 1/\sqrt{89}$；而在 $260\ \mathrm{Hz}$ 处二阶无正则逆均衡已飙升至 $225.50$ 倍（$+47.06\ \mathrm{dB}$）。

（2）在 $Q$ 支均匀球面胶囊（球面 $2N$-design）上，N3D 均通道噪声放大与 $N$ 阶 PWD 波束白噪声增益闭式为：

$$\begin{aligned}
\bar{G}_{\mathrm{noise}}^{(N)}
&=\frac{1}{(N+1)^2}\sum_{l=0}^{N}(2l+1)\,\lvert d_l\rvert^2,\\
\frac{\mathrm{WNG}^{(N)}}{Q}
&=\frac{\bigl(\sum_{l=0}^{N}(2l+1)\,d_l b_l^{\mathrm{rigid}}\bigr)^2}
{\sum_{l=0}^{N}(2l+1)\,\lvert d_l\rvert^2}.
\end{aligned}$$

按 $N = 1$（$4$ 通道）与 $N = 2$（$9$ 通道）并列对比无正则与 $\lambda_{\mathrm{reg}} = 0.05$ 正则化结果（括号内同步列出 $Q = 32$ 胶囊时的 $\mathrm{WNG}_{Q=32}$）：

| $\kappa R$ | 阶数（通道） | 无正则 $\mathrm{WNG}/Q$（$Q=32$）（dB） | 正则 $\mathrm{WNG}/Q$（$Q=32$）（dB） | 无正则均通道噪声 $\bar{G}_{\mathrm{noise}}$（dB） | 正则均通道噪声 $\bar{G}_{\mathrm{noise}}$（dB） |
|---|---|---:|---:|---:|---:|
| $0.2$ | $N=1$（$4$） | $-12.75$（$+2.30$） | $-12.23$（$+2.82$） | $+18.77$ | $+16.84$ |
| $0.2$ | $N=2$（$9$） | $-34.97$（$-19.92$） | $-12.47$（$+2.58$） | $+44.52$ | $+13.65$ |
| $0.5$ | $N=1$（$4$） | $-4.95$（$+10.10$） | $-4.88$（$+10.18$） | $+10.97$ | $+10.63$ |
| $0.5$ | $N=2$（$9$） | $-19.18$（$-4.13$） | $-12.00$（$+3.05$） | $+28.72$ | $+16.50$ |
| $1.0$ | $N=1$（$4$） | $-0.26$（$+14.79$） | $-0.25$（$+14.80$） | $+6.28$ | $+6.18$ |
| $1.0$ | $N=2$（$9$） | $-7.56$（$+7.49$） | $-6.86$（$+8.19$） | $+17.10$ | $+15.43$ |

在 $\kappa R = 0.2$（$260\ \mathrm{Hz}$）处，强行做无正则二阶编码会使 $32$ 胶囊球阵的 WNG 从 $N = 1$ 的 $+2.30\ \mathrm{dB}$ 跌落 $22.22\ \mathrm{dB}$ 至 $-19.92\ \mathrm{dB}$（均通道底噪放大 $+44.52\ \mathrm{dB}$）。

施加 $\lambda_{\mathrm{reg}} = 0.05$ 正则化后，因 $\lvert b_2\rvert = 0.004435 \ll \lambda_{\mathrm{reg}}$，二阶增益自动折返至 $+4.91\ \mathrm{dB}$ 且保留响应压至 $h_2^{\mathrm{reg}} = 0.0078$。这把 WNG 挽回 $+22.50\ \mathrm{dB}$ 至 $+2.58\ \mathrm{dB}$，底噪放大回落至 $+13.65\ \mathrm{dB}$，使系统平滑回退为 $N = 1$。

频率升至 $\kappa R = 0.5$（$650\ \mathrm{Hz}$）后进入过渡区，此时 $h_2^{\mathrm{reg}} = 0.2312$、WNG 挽回 $+7.18\ \mathrm{dB}$；直到 $\kappa R = 1.0$（$1300\ \mathrm{Hz}$）附近才全面解锁二阶空间分辨率，获得 $h_2^{\mathrm{reg}} = 0.8180$ 与 $\mathrm{WNG}_{Q=32} = +8.19\ \mathrm{dB}$。

<a name="sec-14-12"></a>

### 14.12 原始资料与延伸阅读

#### 空间声场编码、双耳匹配与可穿戴跨模态核心文献

以下原始文献与标准规范支撑本章的球谐表示、参数化声强分析、双耳匹配优化与可穿戴跨模态融合推导：

- Gerzon, M. A.，*Periphony: With-Height Sound Reproduction*，*Journal of the Audio Engineering Society (JAES)* 21(1)，1973，第 2～10 页（[AES E-Library](https://www.aes.org/publications/elibrary-page/?id=2012)）：奠定一阶 Ambisonics（$W, X, Y, Z$）与正四面体球面采集几何基础。
- Nachbar, C.、Zotter, F.、Deleflie, E. 与 Sontacchi, A.，*AmbiX — A Suggested Ambisonics Format*，Ambisonics Symposium 2011：定义现代通用的 ACN 通道编号、SN3D 施密特半归一化约定与旋转变换接口。
- Rafaely, B.，*Fundamentals of Spherical Array Processing*，Springer（第 1 版 2015；第 2 版 2019，第 2～4 章，[DOI](https://doi.org/10.1007/978-3-319-99561-8)）；以及 Zotter, F. 与 Frank, M.，*Ambisonics: A Practical 3D Audio Theory for Recording, Studio Production, Sound Reinforcement, and Virtual Reality*，Springer，2019（[DOI](https://doi.org/10.1007/978-3-030-17207-7)）：系统推导开球与刚性球径向模态权重 $b_l(\kappa R)$、高阶旋转与三维全景声编解码理论。
- Pulkki, V.，*Spatial Sound Reproduction with Directional Audio Coding*，*JAES* 55(6)，2007，第 503～516 页（[AES E-Library](https://www.aes.org/publications/elibrary-page/?id=14170)）；以及 Epain, N. 与 Jin, C. T.，*Spherical Harmonic Signal Covariance and Sound Field Diffuseness*，*IEEE/ACM Transactions on Audio, Speech, and Language Processing* 24(10)，2016，第 1796～1807 页（[DOI](https://doi.org/10.1109/TASLP.2016.2585862)）：前者建立基于有功声强与扩散度 $\psi$ 的 DirAC 参数化框架，后者提出高阶球谐协方差特征值扩散度估计（COMEDIE）。
- 3GPP，*TS 26.253: Codec for Immersive Voice and Audio Services (IVAS); Detailed Algorithmic Description*，2024–2025；以及 ISO/IEC，*ISO/IEC 23090-4:2025: Information Technology — Coded Representation of Immersive Media — Part 4: MPEG-I Immersive Audio*，2025：分别将 DirAC 演进出的 MASA 元数据参数化空间音频纳入 5G 实时语音标准，并将 3DoF 渲染拓展至含遮挡、衍射与多普勒的 6DoF 沉浸声标准。
- Schörkhuber, C.、Zaunschirm, M. 与 Höldrich, R.，*Binaural Rendering of Ambisonic Signals via Magnitude Least Squares*，DAGA 2018，第 339～342 页。式(12)给出低频复数拟合与高频幅度拟合，式(13)～(15)给出相邻频点的整体相位对齐。[作者稿](https://pub.dega-akustik.de/DAGA_2018/data/articles/000301.pdf)
- Madmoni, L.、Donley, J.、Tourbabin, V. 与 Rafaely, B.，*Beamforming-Based Binaural Reproduction by Matching of Binaural Signals*，AES AVAR，2020；以及 Madmoni, L.、Ben-Hur, Z.、Donley, J.、Tourbabin, V. 与 Rafaely, B.，*Design and Analysis of Binaural Signal Matching with Arbitrary Microphone Arrays and Listener Head Rotations*，*EURASIP Journal on Audio, Speech, and Music Processing* 2025:11，2025（[DOI](https://doi.org/10.1186/s13636-025-00402-9)）：建立面向智能眼镜与头戴非规则阵列的 BSM-LS、高频 BSM-MagLS 与头追旋转设计流程。
- Donley, J. 等，*EasyCom: An Augmented Reality Dataset to Support Algorithms for Easy Communication in Noisy Environments*，2021（[arXiv:2107.04174](https://arxiv.org/abs/2107.04174)）；Engel, J. 等，*Project Aria: A New Tool for Egocentric Multi-Modal AI Research*，2023（[arXiv:2308.13561](https://arxiv.org/abs/2308.13561)）；Hafezi, S. 等，*Subspace Hybrid Beamforming for Head-Worn Microphone Arrays*，ICASSP 2023（[arXiv:2303.08967](https://arxiv.org/abs/2303.08967)）；以及 Corey, R. M. 与 Singer, A. C.，*Motion-Tolerant Beamforming with Deformable Microphone Arrays*，IEEE WASPAA 2019（[DOI](https://doi.org/10.1109/WASPAA.2019.8937147)）：建立智能眼镜第一视角空间音频基准与面向快速头动、可形变可穿戴阵列的自适应波束架构。
- Marquardt, D.、Hohmann, V. 与 Doclo, S.，*Interaural Coherence Preservation in Multi-Channel Wiener Filtering-Based Noise Reduction for Binaural Hearing Aids*，*IEEE/ACM Transactions on Audio, Speech, and Language Processing* 23(12)，2015，第 2162～2176 页（[DOI](https://doi.org/10.1109/TASLP.2015.2471096)）：系统分析单目标双耳维纳与 MVDR 滤波的背景噪声耳间相干度坍缩，并建立 BMWF-IC 优化框架。
- Marquardt, D. 与 Doclo, S.，*Interaural Coherence Preservation for Binaural Noise Reduction Using Partial Noise Estimation and Spectral Postfiltering*，*IEEE/ACM Transactions on Audio, Speech, and Language Processing* 26(7)，2018，第 1261～1274 页（[DOI](https://doi.org/10.1109/TASLP.2018.2823081)）：通过部分噪声估计与谱后置滤波在降噪量与背景空间自然度之间实现平滑折中。
- Corcos, G. M.，*The Structure of the Turbulent Pressure Field in Boundary-Layer Flows*，*Journal of Fluid Mechanics* 18(3)，1964，第 353～378 页（[DOI](https://doi.org/10.1017/S002211206400026X)）：建立式(14-23)边界层湍流壁面脉动压力的流向与横向指数互谱衰减模型。
- Tagliasacchi, M. 等，*SEANet: A Multi-Modal Speech Enhancement Network*，Interspeech 2020（[DOI](https://doi.org/10.21437/Interspeech.2020-1563)）；Hauret, J.、Joubaud, T.、Zimpfer, V. 与 Bavu, É.，*Configurable EBEN: Extreme Bandwidth Extension Network to Enhance Body-Conducted Speech Capture*，*IEEE/ACM Transactions on Audio, Speech, and Language Processing* 31，2023，第 3499～3512 页（[DOI](https://doi.org/10.1109/TASLP.2023.3313433)）；以及 Sui, Y. 等，*TRAMBA: A Hybrid Transformer and Mamba Architecture for Practical Audio and Bone Conduction Speech Super Resolution and Enhancement on Mobile and Wearable Platforms*，2024（[arXiv:2405.01242](https://arxiv.org/abs/2405.01242)）：展示从气骨跨模态融合到轻量级神经骨导带宽扩展与端侧增强的演进路线。
- Liebich, S. 与 Vary, P.，*Occlusion Effect Cancellation in Headphones and Hearing Devices—The Sister of Active Noise Cancellation*，*IEEE/ACM Transactions on Audio, Speech, and Language Processing* 30，2022，第 35～48 页（[DOI](https://doi.org/10.1109/TASLP.2021.3130966)；及 Liebich 等，ICASSP 2018）：系统分析封闭耳道闭塞效应机理及主动闭塞消除（OEC）与 ANC 的闭环控制耦合。
- Stone, M. A. 与 Moore, B. C. J.，*Tolerable Hearing Aid Delays. I. Estimation of Limits Imposed by the Auditory Path Alone Using Simulated Hearing Losses*，*Ear and Hearing* 20(3)，1999，第 182～192 页（[DOI](https://doi.org/10.1097/00003446-199906000-00002)）；Denk, F.、Ernst, S. M. A.、Ewert, S. D. 与 Kollmeier, B.，*Adapting Hearing Devices to the Individual Ear Acoustics: Database and Target Response Correction Functions for Various Device Styles*，*Trends in Hearing* 22，2018（[DOI](https://doi.org/10.1177/2331216518779313)）；以及 Denk, F.、Ohlmann, K. 与 Kollmeier, B.，*Detection Mechanisms for Processing Delays in Simulated Vented Hearing Devices*，*JASA Express Letters* 1(1)，014402，2021（[DOI](https://doi.org/10.1121/10.0003064)）：定量研究通透及开放式耳戴设备的处理延迟、漏声梳状滤波与主观音色染色阈限。
- Zotter, F. 与 Frank, M.，*All-Round Ambisonic Panning and Decoding*，*JAES* 60(10)，2012，第 807～820 页（[AES E-Library](https://www.aes.org/publications/elibrary-page/?id=16554)）：提出面向不规则扬声器布局的 AllRAD 解码架构，并系统导出二维环阵与三维球面阵的能量矢量最优阶次权重 $\max\text{-}r_E$ 闭式根与双频带解码准则。
- Audio Engineering Society，*AES69-2022: AES Standard for File Exchange — Spatial Acoustic Data File Format (SOFA 2.1)*，2022（[AES Standards](https://www.aes.org/publications/standards/preview.cfm?ID=99)）：规范头相关冲激响应（`SimpleFreeFieldHRIR`）的球面与笛卡尔坐标体系、听者姿态三轴与双耳接收点元数据规范。

---

> 📄 本篇信息：配图 10 张 ｜ [回首页](00_overview.md)
