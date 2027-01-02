🌐 **简体中文** ｜ [English](../chapters_en/14_spatial-wearable-arrays.md)

> **第 14 章 · 扩展专题Ⅲ（空间声场与可穿戴阵列）** ｜ [导读首页](00_overview.md) ｜ 上一篇：[第 13 章](13_distributed-enhancement.md) ｜ 下一篇：[第 15 章](15_target-extraction-diarization.md) ｜ 按需速查：[附录 A 符号表](16_appendix-symbols-math.md#sec-16-1) · [统一数学工具箱](../deep-dives/math-toolbox.md#card-m16)

---

## 第 14 章：空间声场采集、参数化编码与可穿戴阵列

> **章首导航**
> - **按基础直跳分流**：**初次接触全景声与可穿戴声学的读者**先戴耳机花 30 秒听完 §14.1 的 G11 三组听诊对照，再沿第一轨顺读 `§14.1`～`§14.10`（标 `[★★ 进阶选读]` 的球谐转换与高阶解码首遍可跳过）；**音频算法与穿戴硬件工程师**可直跳 [§14.2](#sec-14-2)（刚性球径向均衡）、[§14.6](#sec-14-6)（BSM-MagLS 高频幅值恢复）、[§14.7](#sec-14-7)（参考混合打破头中坍缩）与 [§14.9](#sec-14-9)～[§14.10](#sec-14-10)（气骨跨模态融合、微秒通透梳状与 NFMI/BLE 链路）。
> - **三档参考耗时**：速览 **25 分钟**（听 G11 三组录音 + 抓图 218、图 171～174、图 113～114）｜ 精读 **65 分钟**（完成 FOA 虚拟指麦、头追逆旋转、BSM-MagLS 与气骨融合推导）｜ 动手 **100 分钟**（运行 `chapter14_exercises` 复算全部 16 题并打开可穿戴交互实验室）。
> - **跨章接力棒**：本章承接[第 5 章 §5.8](05_beamforming.md#sec-5-8) 的球谐指针与[第 13 章](13_distributed-enhancement.md)的跨设备极窄带协同；本章把声场从单路增强推进至三维全景采集、头追渲染、双耳包围感保持及抗风微秒通透；下一站[第 15 章](15_target-extraction-diarization.md)将结合声纹、近场距离气泡与视觉唇动线索，解决多人重叠场景下的条件目标提取与说话人日志问题。

前面各章大多追求同一条单声道输出：把远处说话人干干净净提成一路音频。一旦走进全景声录制、XR 头显、智能眼镜、真无线（TWS）耳机与双耳助听器，声音不仅要“听得清”，还要**带着完整三维方位感、耳外包围感，且转头时稳稳锁在真实世界里**。与此同时，物理条件也变得格外苛刻：机身孔径缩至不足 $2\,\mathrm{cm}$、头颅强散射挡出 $-10$～$-20\,\mathrm{dB}$ 头影区、大风湍流淹没外麦、左右耳跨头射频衰减约 $30\,\mathrm{dB}$，连 $2\,\mathrm{ms}$ 的通透延迟都会在耳道里切出刺耳的“铁桶梳状音”。

本章承接[第 5 章 §5.8](05_beamforming.md#sec-5-8) 指针，集中讲透全书**球谐函数与刚性球物理应用**，并沿“全景声采集与旋转 → BRIR 与 BSM-MagLS 双耳匹配 → 双耳相干保持与跨头链路 → 抗风噪气骨融合与微秒通透”四幕打通空间与可穿戴声学全链路。

| 阅读轨道 | 对应小节 | 本遍学习目标与时间建议 |
|---|---|---|
| **第一轨 · 核心主干（约 65 分钟）** | `§14.1`（先听 G11 听诊导览）→ `§14.2`（FOA 四瓣、四面体编码与刚性球）→ `§14.3`（头追逆旋转与延迟容限）→ `§14.4`（声强与 DirAC）→ `§14.5`～`§14.7`（BRIR 四态、BSM-MagLS、BLCMV/BMWF-IC 与参考混合）→ `§14.8`～`§14.10`（Corcos 风噪、气骨融合、通透梳状与 NFMI/BLE） | 亲耳辨认头中坍缩、狂风气骨接力与铁桶梳状，掌握 FOA 虚拟指麦、BRIR 外化、MagLS 救回高频响度、双耳包围感保持与微秒级硬件约束 |
| **第二轨 · `[★★ 进阶选读]`（首遍可跳过）** | `§14.2`（实复球谐转换桥、球谐加法定理与 $N_{\mathrm{sh}}=1,2,4$ 径向均衡表）、`§14.4`（扩散度严格界与 HOA $\max\text{-}r_E$ 解码）、`§14.6`（MagLS 单调证明与 HOA-MagLS 对比）、`§14.9`（跨模态 MVDR/MMSE 完整推导） | 深入球谐标准换算、高阶解码能量矢量与交替相位投影收敛细节；球坐标亥姆霍兹方程与 Wronskian 长证明链至[数学工具箱 M-16](../deep-dives/math-toolbox.md#card-m16) |

| 核心缩写 / 符号 | 含义与全书 `N1–N10` 统一约定 | 本章角色 |
|---|---|---|
| FOA / HOA（$N_{\mathrm{sh}}$） | 一阶 / 高阶全景声（球谐最高阶统一记作 $N_{\mathrm{sh}}$） | $(N_{\mathrm{sh}}+1)^2$ 路球谐声场通道（一阶为 $W,X,Y,Z$ 四路） |
| BRIR / HRTF / BSM | 双耳房间脉冲响应 / 头相关传递函数 / 双耳信号匹配 | 刻画直达 ITD/ILD、早反射外化与晚混响，并用非规则机身麦拟合 |
| MagLS / BLCMV / BMWF-IC | 高频幅度最小二乘 / 双耳约束波束 / 相干保持双耳维纳 | 解决高频相位塌陷与纯 BMVDR 头中坍缩的两套双耳武器 |
| NFMI / BLE LE Audio | 近场磁感应（$10$～$13\,\mathrm{MHz}$）/ 低功耗蓝牙同步流（CIS/BIS） | 克服人头高含水量射频衰减的左右耳跨头无线互联方案 |
| $\mathbf A,\vec v_{\mathrm{p}},\varepsilon_{\mathrm{reg}},\vec v,\mathbf R_{nn}$ | 阵列流形矩阵 $\mathbf A$；质点振速 $\vec v_{\mathrm{p}}$；球阵径向加载 $\varepsilon_{\mathrm{reg}}$；加性底噪 $\vec v$ 与噪声协方差 $\mathbf R_{nn}$ | 严格遵循 `N1–N10`；波数 $\kappa=2\pi f/c$，STFT 索引 `[k,\ell]` |

> **适用范围与复现提示**：本章配套三组 **16 kHz 真实人声听诊室（G11 第 1～3 组）**与可交互[实时链路与可穿戴通透/头追实验室](../assets/readme/lab/pipeline-lab.html?tab=wearable)；纯 NumPy 求解核位于 `codes/chapters/ch14/`，运行 `.venv/bin/python -m codes.chapters.ch14.chapter14_exercises` 可复算全部 16 道练习。三维 $\mathrm{SO}(3)$ 旋转与球谐/贝塞尔详证见[统一数学工具箱 M-13](../deep-dives/math-toolbox.md#card-m13) 与 [M-16](../deep-dives/math-toolbox.md#card-m16)。

<a name="sec-14-1"></a>

### 14.1 先听 30 秒：从单路增强走向全向空间与随身听觉

#### 首屏听诊钩子：戴上耳机听懂可穿戴三大痛点（G11 导览）

打开任何公式前，先花 30 秒戴上耳机点听本章 **G11 真实人声听诊室**的三组鲜明对比（各组 16 kHz / 3.6 s、同组共增益导出，详情与指标表分置 §14.7 / §14.9 / §14.10）：

- **痛点 1（双耳头中坍缩）**：对比[纯 BMVDR 头中坍缩](../assets/real_audio_clinic/audio/g11_bmvdr_collapse.wav)与[混入 $\beta=0.25$ 恢复耳外包围感](../assets/real_audio_clinic/audio/g11_bmvdr_mix_beta025.wav)——纯单目标双耳波束把四周环境声硬拽进脑门正中，加回 $25\%$ 原声缝隙立刻把空间放回耳外！
- **痛点 2（大风摧毁外麦）**：对比[强风外置气导麦（$-4.0\,\mathrm{dB}$）](../assets/real_audio_clinic/audio/g11_wind_outer_mic.wav)、[闷罐骨导内麦（$+27.0\,\mathrm{dB}$）](../assets/real_audio_clinic/audio/g11_inner_bone_muffled.wav)与[气骨跨模态最优融合（$+24.6\,\mathrm{dB}$）](../assets/real_audio_clinic/audio/g11_air_bone_fusion.wav)——低频靠骨导避风、高频靠外麦补齿音！
- **痛点 3（通透铁桶梳状音）**：对比[通透 2.0 ms 延迟（铁桶染色）](../assets/real_audio_clinic/audio/g11_hearthrough_2ms_comb.wav)与[通透 0.1 ms 超低延迟（透明自然）](../assets/real_audio_clinic/audio/g11_hearthrough_01ms_transparent.wav)——多 $1.9\,\mathrm{ms}$ 就会在人声带切出 $9$ 道相消深谷！

| 应用形态 | 典型传感器配置 | 期望输出目标 | 核心物理与工程瓶颈 |
|---|---|---|---|
| 紧凑全景声采集 | 正四面体 $4$ 胶囊球阵 | 正交球谐通道与参数化声场流 | 高频空间混叠、开球 $\kappa R=\pi$ 零陷与低频噪爆 |
| 智能眼镜 / XR 头显 | 镜框 $4$～$6$ 支非规则微麦 | 双耳匹配信号（BSM）或头追渲染流 | 高频相位缠绕诱发幅值凹坑、头影散射与头追延迟 |
| 双耳助听器协同 | 左右耳挂各 $2$ 麦 + 跨头链路 | 保留双耳线索与包围感的低噪音频 | 单目标波束致头中坍缩、人头对 $2.4\,\mathrm{GHz}$ 穿头衰减 |
| TWS 通话与通透 | 双气导外麦 + 闭塞内麦 / 骨导 VPU | 抗风噪自语音上行与自然通透重放 | Corcos 湍流不相干、骨导高频滚降与微秒级梳状滤波 |

<a name="sec-14-2"></a>

### 14.2 球谐声场、一阶 Ambisonics（FOA）与刚性球阵列

> **全书球谐物理应用总览**：本节承接[第 5 章 §5.8](05_beamforming.md#sec-5-8) 指针，统一交付 FOA/HOA 编码、正四面体矩阵、开球零陷、刚性球散射消零与 Tikhonov 径向均衡；底层球坐标亥姆霍兹方程与 Wronskian 朗斯基证明归档于[统一数学工具箱 M-16](../deep-dives/math-toolbox.md#card-m16)。

#### 1. FOA 四瓣形直觉与 30 秒任意角虚拟心形麦口算

想象把一只透明地球仪罩在阵心周围，三维声场就像涂在球面上的光斑，可以拆成一套标准**“方向花瓣”**（球谐基）的线性叠加：零阶（$l=0$）是全向圆球 **$W$**，记录总声压；一阶（$l=1$）再添上沿前后（$+x$）、左右（$+y$）、上下（$+z$）正交摆放的三组“8 字形”双瓣 **$X,Y,Z$**。这四路合称**一阶全景声（FOA）**；叠加至 $N_{\mathrm{sh}}$ 阶共 $(N_{\mathrm{sh}}+1)^2$ 路即**高阶全景声（HOA）**。

沿用 AmbiX / `SOFA` 听者局部右手系，规定 $+x$ 正前、$+y$ 正左、$+z$ 正上，方位角 $\theta$ 从 $+x$ 向 $+y$ 逆时针为正，俯仰 $\phi\in[-\pi/2,\pi/2]$ 向上为正。在此坐标系下，指向远场声源的单位方向向量为：

$$\vec n_{\mathrm{src}}(\theta,\phi)
=\begin{bmatrix}n_x\\n_y\\n_z\end{bmatrix}
=\begin{bmatrix}
\cos\phi\cos\theta\\
\cos\phi\sin\theta\\
\sin\phi
\end{bmatrix}.\tag{14-1}$$

对原点复声压为 $p$ 的远场平面波，SN3D（施密特半归一化，各一阶偶极峰值归一为 $1$）下的理想 FOA 四通道按笛卡尔序 `WXYZ` 与标准 `ACN` 序分别写为：

$$\begin{aligned}
\vec b_{\mathrm{WXYZ}}
&=\begin{bmatrix}W & X & Y & Z\end{bmatrix}^\top
 =p\begin{bmatrix}1 & n_x & n_y & n_z\end{bmatrix}^\top,\\
\vec b_{\mathrm{ACN}}
&=\begin{bmatrix}W & Y & Z & X\end{bmatrix}^\top
 =p\begin{bmatrix}1 & n_y & n_z & n_x\end{bmatrix}^\top.
\end{aligned}\tag{14-2}$$

**30 秒 FOA 叠加指麦口算例（不转硬件，只改权重指向 $45^\circ$！）**：设水平面声源幅度 $p=1$，其 FOA 前三路为 $[W,X,Y]=[1,\cos\theta,\sin\theta]$。想合成一支指向 $\theta_0=45^\circ$ 的**虚拟心形麦克风**，只需按权重 $y = 0.5\,W + 0.5\,(\cos 45^\circ X + \sin 45^\circ Y) = 0.5\,W + 0.354\,X + 0.354\,Y$ 线性相加：

- 声源在正对方向 $\theta=+45^\circ$：$y = 0.5 + 0.5(\cos 0^\circ) = \mathbf{1.000}$（满额拾音！）；
- 声源在正前方 $\theta=0^\circ$：$y = 0.5 + 0.354 = \mathbf{0.854}$（$-1.4\,\mathrm{dB}$）；
- 声源在背向 $\theta=-135^\circ$：$y = 0.5 + 0.5(\cos 180^\circ) = \mathbf{0.000}$（完美零陷挡死干扰！）。

图 218(a) 直观画出 $W/X/Y/Z$ 四瓣形如何叠加成这支绿色的 $45^\circ$ 虚拟心形麦（图 218(b)(c) 的 BRIR 与四态空间感将在 §14.5 展开）。

![图218：一阶 Ambisonics 四瓣转向与 BRIR 双耳空间感四态演进](../figures/fig218_foa_petals_and_binaural_brir.png)

#### 2. 正四面体 A→B 编码矩阵与开球/刚性球径向均衡

现实中把四支心形胶囊放在正方体隔角挑出的四个顶点（FLU、FRD、BLD、BRU，即 **A-format**），构成正四面体方向矩阵 $\mathbf U\in\mathbb{R}^{4\times 3}$：

$$\begin{aligned}
\mathbf U
&=\bigl[\vec u_1,\vec u_2,\vec u_3,\vec u_4\bigr]^\top
 =\frac{1}{\sqrt{3}}\begin{bmatrix}
+1 & +1 & +1\\
+1 & -1 & -1\\
-1 & +1 & -1\\
-1 & -1 & +1
\end{bmatrix}.
\end{aligned}\tag{14-3}$$

利用正交性质 $\vec 1_4^\top\mathbf U=\vec 0^\top$ 与 $\mathbf U^\top\mathbf U=\frac{4}{3}\mathbf I_3$，混合系数为 $\alpha\in(0,1)$ 的四支心形胶囊响应式(14-4)经简单加减即可精确解耦成 `WXYZ` B-format 式(14-5)。取标准心形 $\alpha=1/2$ 时，$g_W=\frac{1}{2},\;g_1=\frac{\sqrt{3}}{2}\approx 0.866$（详见 [E14-01](#e14-01)）：

$$\vec a=(1-\alpha)p\vec 1_4+\alpha p\mathbf U\vec n_{\mathrm{src}},\tag{14-4}$$

$$\begin{aligned}
\vec b_{\mathrm{WXYZ}}&=\mathbf E_{\mathrm{A}\to\mathrm{B}}\vec a,\qquad
\mathbf E_{\mathrm{A}\to\mathrm{B}}
=\begin{bmatrix}
g_W & g_W & g_W & g_W\\
g_1 & g_1 & -g_1 & -g_1\\
g_1 & -g_1 & g_1 & -g_1\\
g_1 & -g_1 & -g_1 & g_1
\end{bmatrix},\\
g_W&=\frac{1}{4(1-\alpha)},\qquad g_1=\frac{\sqrt{3}}{4\alpha}.
\end{aligned}\tag{14-5}$$

真实球面阵列半径 $R>0$。在透声**开球**与实心**刚性球**上，球面均值归一化口径的径向模态权重（满足低频 $b_0(0)=1$，亥姆霍兹方程与 Wronskian 详证见[数学工具箱 M-16](../deep-dives/math-toolbox.md#card-m16)）分别为：

$$\begin{aligned}
b_0^{\mathrm{open}}(\kappa R)&=j_0(\kappa R)=\frac{\sin(\kappa R)}{\kappa R},\qquad
b_1^{\mathrm{open}}(\kappa R)=\mathrm{j}\,j_1(\kappa R),\\
b_l^{\mathrm{rigid}}(\kappa R)&=\frac{\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)},\qquad
\big|b_0^{\mathrm{rigid}}(\kappa R)\big|=\frac{1}{\sqrt{1+(\kappa R)^2}}>0.
\end{aligned}\tag{14-6}$$

物理画面非常干脆：**开球**在 $\kappa R=\pi$（球直径 $2R=\lambda$）处球面恰好排满整周期，产生深零阶零陷（$b_0^{\mathrm{open}}(\pi)=0$），直接求逆会剧烈放大底噪。换成实心**刚性球**后，声波无法穿透内部空腔形成驻波，全频带零陷彻底消失，且低频一阶有效孔径增至开球的 $3/2$ 倍（灵敏度抬升 $+3.52\,\mathrm{dB}$）。

但无论开球还是刚性球，高阶模态在低频均按 $(\kappa R)^l$ 滚降（每降一倍频程需 $+6l\,\mathrm{dB}$ 逆增益）。工程上必须采用带正则参数 $\varepsilon_{\mathrm{reg}}$ 的 **Tikhonov 径向均衡** $d_l(\kappa R)=b_l^*/(|b_l|^2+\varepsilon_{\mathrm{reg}}^2)$，将单模态最大增益封顶在 $1/(2\varepsilon_{\mathrm{reg}})$（如 $\varepsilon_{\mathrm{reg}}=0.05$ 时封顶 $+20\,\mathrm{dB}$）。

![图171：正四面体一阶 Ambisonics 编码与球面阵列径向均衡机制](../figures/fig171_tetrahedron_foa_open_rigid_eq.png)

读图 171 核对全部细节：(a) 正四面体四顶点与式(14-5) A→B 编码（无额外 `/4`）；(b) 红色虚线开球在 $\kappa R=\pi$ 跌入深零陷，蓝/紫线刚性球彻底消零，绿实线 Tikhonov 均衡（$\varepsilon_{\mathrm{reg}}=0.05$）将低频逆增益稳稳封顶 $+20\,\mathrm{dB}$。

#### 实复球谐转换桥与高阶球阵权衡 `[★★ 进阶选读]`

三套球谐幅度刻度恒满足 $Y_{l,m}^{\mathrm{N3D}}=\sqrt{2l+1}\,Y_{l,m}^{\mathrm{SN3D}}=\sqrt{4\pi}\,Y_{l,m}^{\mathrm{ortho}}$；SN3D 下球谐加法定理简写为 $\sum_{m=-l}^l Y_{l,m}^{\mathrm{SN3D}}(\Omega_1)Y_{l,m}^{\mathrm{SN3D}}(\Omega_2)=P_l(\cos\gamma)$，实复转换不附 Condon–Shortley 符号以避免 $X,Y$ 反相。

四元正四面体仅构成球面 $2$-design，在 $45^\circ$ 水平波下 $\kappa R=0.5$ 时已出现 $|Z|/|X|=\tan(\kappa R/\sqrt{6})\approx 20.7\%$ 的垂直混叠泄漏（[E14-02](#e14-02)）。以商用 $32$ 胶囊刚性球（$R=4.2\,\mathrm{cm},\;\varepsilon_{\mathrm{reg}}=0.05$）为例，高阶 $N_{\mathrm{sh}}$ 带来窄主瓣与高混叠频率 $f_{\mathrm{alias}}\approx N_{\mathrm{sh}}c/(2\pi R)$，但低频无正则 $\mathrm{WNG}/Q$ 剧烈恶化，须靠径向正则自动回退低阶（[E14-16](#e14-16)）：

| 最高阶 $N_{\mathrm{sh}}$（通道数） | 最高 3D DI / 主瓣宽（$-3\,\mathrm{dB}$） | 混叠参考 $f_{\mathrm{alias}}$ | $\kappa R=0.5$ 无正则 / 正则 $\mathrm{WNG}/Q$ |
|---|---|---|---|
| $N_{\mathrm{sh}}=1$（$4$ 路） | $6.02\,\mathrm{dB}$ / $104.9^\circ$ | $1.30\,\mathrm{kHz}$ | $-4.95\,\mathrm{dB}$ / $-4.88\,\mathrm{dB}$ |
| $N_{\mathrm{sh}}=2$（$9$ 路） | $9.54\,\mathrm{dB}$ / $65.0^\circ$ | $2.60\,\mathrm{kHz}$ | $-19.18\,\mathrm{dB}$ / $-12.00\,\mathrm{dB}$ |
| $N_{\mathrm{sh}}=4$（$25$ 路） | $13.98\,\mathrm{dB}$ / $37.7^\circ$ | $5.20\,\mathrm{kHz}$ | $-60.17\,\mathrm{dB}$ / $-12.03\,\mathrm{dB}$ |

<a name="sec-14-3"></a>

### 14.3 三维声场旋转、头部追踪逆旋转与延迟容限

在 FOA 中旋转整座声场无需先分离声源，只需保持零阶 $W$ 不变、对 $[X,Y,Z]^\top$ 左乘 $Z$-$Y$-$X$ 欧拉复合旋转阵 $\mathbf R_{\mathrm{scene}}=\mathbf R_z(\phi_z)\mathbf R_y(\phi_y)\mathbf R_x(\phi_x)\in\mathrm{SO}(3)$。高阶 HOA 则对应分块对角 Wigner-D 阵 $\operatorname{blkdiag}(1,\mathbf D^{(1)},\ldots,\mathbf D^{(N_{\mathrm{sh}})})$（四元数插值见[数学工具箱 M-13](../deep-dives/math-toolbox.md#card-m13)）：

$$\begin{aligned}
\mathbf R_z(\phi_z)&=\begin{bmatrix}
\cos\phi_z & -\sin\phi_z & 0\\
\sin\phi_z & \cos\phi_z & 0\\
0 & 0 & 1
\end{bmatrix},\quad
\mathbf R_y(\phi_y)=\begin{bmatrix}
\cos\phi_y & 0 & \sin\phi_y\\
0 & 1 & 0\\
-\sin\phi_y & 0 & \cos\phi_y
\end{bmatrix},\quad
\mathbf R_x(\phi_x)=\begin{bmatrix}
1 & 0 & 0\\
0 & \cos\phi_x & -\sin\phi_x\\
0 & \sin\phi_x & \cos\phi_x
\end{bmatrix},
\end{aligned}\tag{14-7}$$

$$\vec b'_{\mathrm{WXYZ}}
=\begin{bmatrix}1 & \vec 0^\top\\ \vec 0 & \mathbf R_{\mathrm{scene}}(\phi_z,\phi_y,\phi_x)\end{bmatrix}\vec b_{\mathrm{WXYZ}}.\tag{14-8}$$

**头部追踪必须施加转置逆旋转 $\mathbf R^\top$**：世界正前方 $+x_w$ 摆着电视，当你向左转头 $+90^\circ$ 时，你的**右耳**正对电视——电视相对头部跑到了正右方 $-y_{\mathrm{head}}$（即顺时针 $-90^\circ$）。因此头追渲染必须左乘正交转置 $\mathbf R_{\mathrm{scene}}^\top$（漏写转置会把声像反跑 $180^\circ$ 甩到左耳，见 [E14-03](#e14-03) 与图 172）：

$$\vec b_{\mathrm{head}}
=\begin{bmatrix}1 & \vec 0^\top\\ \vec 0 & \mathbf R_{\mathrm{scene}}^\top(\phi_z,\phi_y,\phi_x)\end{bmatrix}\vec b_{\mathrm{world}}.\tag{14-9}$$

![图172：Ambisonics 头部追踪稳定渲染：为何必须施加逆旋转矩阵 R^T](../figures/fig172_ambisonic_head_tracking_rt.png)

**头部追踪“动作到声音（Motion-to-Sound）”延迟容限与前瞻超调陷阱**：即便逆旋转符号写对，IMU 采样、BLE 回传与音频缓冲累加的总延迟 $\tau_{\mathrm{lag}}$ 若超标，转头时声像仍会发飘拖尾。当佩戴者以常见快转速度 $\dot\theta_{\mathrm{yaw}}=180^\circ/\mathrm{s}$ 扭头时，动态角度滞后为 $\Delta\theta = \dot\theta_{\mathrm{yaw}}\tau_{\mathrm{lag}}$：

- **低延迟链路（$\tau_{\mathrm{lag}} = 20\,\mathrm{ms}$）**：滞后仅 **$3.6^\circ$**，接近人耳动态最小可听角，声像牢牢钉在世界坐标；
- **普通蓝牙高延迟链路（$\tau_{\mathrm{lag}} = 80\,\mathrm{ms}$）**：滞后飙升至 **$14.4^\circ$**，肉耳可明显感到声音“慢半拍追着头跑”；
- **线性前瞻预测的急停反噬**：若用角速度外推 $\hat\tau=65\,\mathrm{ms}$ 强行补偿 $80\,\mathrm{ms}$ 延迟，匀速转头时稳态滞后虽压回 $2.7^\circ$，但在**转头急停瞬间会产生 $\dot\theta_{\mathrm{yaw}}\hat\tau = 11.7^\circ$ 的反向超调甩尾**（详见 [E14-15](#e14-15)）！因此 XR 与空间耳机必须将端到端头追延迟压在 $\lesssim 30$～$50\,\mathrm{ms}$ 并对预测步长做加速度自适应阻尼。

<a name="sec-14-4"></a>

### 14.4 有功声强、扩散度（DirAC）与 HOA 扬声器解码

**定向音频编码（DirAC，Pulkki 2007）**在 STFT 每个时频点 $[k,\ell]$ 上利用原点声压 $p$ 与三维**质点振速相量 $\vec v_{\mathrm{p}}$**（单位 $\mathrm{m/s}$）判断主来向与混响占比。由频域欧拉动量方程 $\mathrm{j}\omega\rho_0\vec v_{\mathrm{p}}=-\nabla p$，振速指向**声能传播方向** $\vec d_{\mathrm{prop}}=-\vec n_{\mathrm{src}}$，与 FOA 偶极刚好反号：

$$\begin{aligned}
\vec v_{\mathrm{p}}
&=-\frac{p}{\rho_0 c}\vec n_{\mathrm{src}}
=+\frac{p}{\rho_0 c}\vec d_{\mathrm{prop}}
=-\frac{1}{\rho_0 c}\begin{bmatrix}X & Y & Z\end{bmatrix}^\top.
\end{aligned}\tag{14-10}$$

时间平均**有功声强** $\vec I_a$（像稳定流走的河水）、**无功声强** $\vec I_r$（像盆里晃荡却不外流的浪花）与**总声能密度** $E$（势能加动能）分别为：

$$\begin{aligned}
\vec I_a&=\frac{1}{2}\operatorname{Re}\{p^*\vec v_{\mathrm{p}}\},\qquad
\vec I_r=\frac{1}{2}\operatorname{Im}\{p^*\vec v_{\mathrm{p}}\},\\
E&=\frac{|p|^2}{4\rho_0 c^2}+\frac{\rho_0\|\vec v_{\mathrm{p}}\|_2^2}{4}.
\end{aligned}\tag{14-11}$$

指向声源的波达方向为 $\hat{\vec n}_{\mathrm{DOA}}=-\mathbb{E}[\vec I_a]/\|\mathbb{E}[\vec I_a]\|_2$。由配方法可得 $cE-\|\vec I_a\|_2\ge\frac{1}{4}\bigl(|p|/\sqrt{\rho_0 c}-\sqrt{\rho_0 c}\,\|\vec v_{\mathrm{p}}\|_2\bigr)^2\ge 0$，这保证无量纲**声场扩散度 $\psi$** 严格落在 $[0,1]$ 内：

$$\psi = 1-\frac{\|\mathbb{E}[\vec I_a]\|_2}{c\,\mathbb{E}[E]}\in[0,1].\tag{14-12}$$

单列行波对应 $\psi=0$，纯驻波或各向同性扩散场对应 $\psi=1$；直达声叠加不相关扩散场时精确服从 $\psi=1/(1+\mathrm{DDR}_{\mathrm{lin}})$。DirAC 据此把信号拆为 $(1-\psi)E$ 直达定向流与 $\psi E$ 去相关扩散流，并已演进为 5G 沉浸语音标准 **3GPP TS 26.253 IVAS MASA** 与 6DoF 标准 **MPEG-I**。

需要注意**多源失效边界**：单箭头 $\vec I_a$ 面对两列正交同响波会合成 $45^\circ$ 幻象方向（$\Delta\phi=90^\circ$ 时 $\psi=1-1/\sqrt{2}\approx 0.293$），面对两列迎面反向波更会抵消成 $\psi=1$ 纯混响（见图 76 与 [E14-05](#e14-05)）。

![图76：FOA 声强参数化分析：双波干涉、扩散度映射与开球模态边界](../figures/fig76_foa_intensity_diffuseness.png)

#### HOA 扬声器解码与 Gerzon 能量矢量 $\max\text{-}r_E$ `[★★ 进阶选读]`

需无失真同时回放多声源时，影院与球阵改用固定线性解码矩阵：规则球面常用采样解码 SAD 或模式匹配 MMD；不规则影院则用能量保持 EPAD（$\propto\mathbf U\mathbf V^\top$）或经 VBAP 映射的全向解码 AllRAD（Zotter & Frank 2012）。

在约 $700\,\mathrm{Hz}$ 以上，各扬声器声波按功率非相干叠加，听感由 **Gerzon 能量矢量 $\vec r_E$** 主导。对中心对称 $D$ 维球面 $3$-design 扬声器布局，一阶馈送增益 $d_\ell(\vec n_s)=\frac{1}{L}(1+D g_1\vec u_\ell^\top\vec n_s)$ 的能量矢量及最大化聚焦度的 $\max\text{-}r_E$ 最优权重闭式为（详见 [E14-14](#e14-14)）：

$$\begin{aligned}
\vec r_E&=\frac{\sum_{\ell=1}^L d_\ell^2\vec u_\ell}{\sum_{\ell=1}^L d_\ell^2}
=\frac{2g_1}{1+D g_1^2}\vec n_s,\\
g_1^\star&=\arg\max_{g_1\ge 0}\|\vec r_E\|_2=\frac{1}{\sqrt{D}}
\quad\big(D=2:\;0.707;\;D=3:\;0.577\big).
\end{aligned}\tag{14-13}$$

一般三维 $N_{\mathrm{sh}}$ 阶解码在低频（$<700\,\mathrm{Hz}$）用全 $1$ 的 **Basic** 保窄主瓣，中高频改用 **$\max\text{-}r_E$**，权重近似满足 $g_l\approx P_l(\cos\frac{137.9^\circ}{N_{\mathrm{sh}}+1.51})$，其一阶后向功率比 Basic 低 $8.73\,\mathrm{dB}$；大剧场多人偏心坐席则用全非负 **in-phase**（$g_1=1/3$）。

<a name="sec-14-5"></a>

### 14.5 BRIR 双耳外化、非规则微阵与双耳信号匹配（BSM）

#### 1. BRIR 解剖与四态双耳空间感演进

戴上普通耳机听音频，为什么有时觉得声音死死挤在脑门正中（头内化），有时却仿佛歌手真的站在面前房间里（外化）？秘密藏在**双耳房间脉冲响应（Binaural Room Impulse Response，BRIR）**的三段物理结构中（对照前文 **图 218(b)(c)**）：

1. **直达声（$0$～$10\,\mathrm{ms}$）**：决定左右耳到达时间差（ITD）与声级差（ILD），给出声源方位；但仅凭消声室干 **HRTF** 缺乏房间反射参照，声音仍偏干扁、易显头内化；
2. **早期反射（约 $10$～$50\,\mathrm{ms}$）**：墙壁、桌面与天花板的前几道强反射以不同于直达声的角度与时差进入双耳，为大脑提供房间尺度与距离线索，是**把声音从脑门里“推到头外”实现真实外化（Externalization）的关键**；
3. **晚期混响（$>50\,\mathrm{ms}$）**：来自四面八方的密集漫反射使左右耳高度**去相关**（耳间相干度低），赋予宽松自然的包围感。

由此串联起**四态双耳空间感演进**（见图 218(c)）：① **单声道/单路波束坍缩**（声音挤在脑门正中）→ ② **干 HRTF / 仅保目标 ITD**（有方向感但干扁贴头）→ ③ **静态 BRIR / 保留双耳混响线索**（真实外化有房间感，但一转头整座房间跟着脑袋一起转）→ ④ **头部追踪逆旋转 $\mathbf R^\top$ + 动态 BRIR**（转头声场纹丝不动锁死物理世界，彻底身临其境！）。

#### 2. 头影临界频率与双耳信号匹配（BSM-LS）

把成人头颅近似为半径 **$a \approx 8.75\,\mathrm{cm}$** 的刚性球（与 §14.9 返工后图 113(b) 标注一致），由绕射—头影分界 $\kappa a = 1$ 得头影临界频率 $f_{\mathrm{hs}}=c/(2\pi a)\approx 624\,\mathrm{Hz}$。跨过约 $620\,\mathrm{Hz}$ 后，对侧耳跌入 $-10$～$-20\,\mathrm{dB}$ 高频头影区，智能眼镜框上的 $M$ 支非规则微麦必须直接用实测头部散射流形来拟合双耳鼓膜声压（**BSM**）。

在 $Q$ 个三维方向 $\Omega_1,\ldots,\Omega_Q$ 上，记机身 $M$ 支麦的**阵列流形矩阵为 $\mathbf A\in\mathbb{C}^{M\times Q}$**（统一全书流形记号！）、目标耳（$e\in\{\mathrm{L},\mathrm{R}\}$）真实 HRTF 向量为 $\vec p_e\in\mathbb{C}^{Q\times 1}$：

$$\begin{aligned}
\mathbf A&=\bigl[\vec a(\Omega_1),\ldots,\vec a(\Omega_Q)\bigr]
\in\mathbb{C}^{M\times Q},\\
\vec p_e&=\bigl[p_e(\Omega_1),\ldots,p_e(\Omega_Q)\bigr]^\top
\in\mathbb{C}^{Q\times 1}.
\end{aligned}\tag{14-14}$$

在共轭内积 $\hat{\vec p}_e^\top = \vec w_e^H\mathbf A$ 下取共轭转置得 $\mathbf A^H\vec w_e=\hat{\vec p}_e^*$，这里需要注意保留目标共轭 $*$ 以免左右耳相位翻转。施加方向权重 $\mathbf W_\Omega$ 与绝对对角加载 $\varepsilon\ge 0$，并记正则化正规矩阵 $\mathbf M_{\mathrm{reg}}=\mathbf A\mathbf W_\Omega\mathbf A^H+\varepsilon\mathbf I_M$，可得**复数最小二乘双耳信号匹配（BSM-LS）**代价与闭式正规解：

$$\begin{aligned}
J_{\mathrm{LS}}(\vec w_e)
&=\bigl(\mathbf A^H\vec w_e-\vec p_e^*\bigr)^H
\mathbf W_\Omega\bigl(\mathbf A^H\vec w_e-\vec p_e^*\bigr)
+\varepsilon\|\vec w_e\|_2^2,
\end{aligned}\tag{14-15}$$

$$\begin{aligned}
\mathbf M_{\mathrm{reg}}
&=\mathbf A\mathbf W_\Omega\mathbf A^H+\varepsilon\mathbf I_M,\\
\vec w_{e,\mathrm{LS}}
&=\mathbf M_{\mathrm{reg}}^{-1}\mathbf A\mathbf W_\Omega\vec p_e^*.
\end{aligned}\tag{14-16}$$

![图173：可穿戴双耳信号匹配：高频相位失配诱发的幅值坍缩与 MagLS 恢复几何](../figures/fig173_wearable_bsm_phase_collapse.png)

读图 173 看清为何 BSM-LS 在 $1.5\,\mathrm{kHz}$ 以上会崩盘：(a) 镜框微麦远离耳道口，高频相位随方向急剧缠绕；(b) 若某方向目标在复平面 $-1$ 而低维阵列只能输出正实轴，硬输出正确幅度 $+1$ 的误差平方高达 $|1-(-1)|^2=4$，**BSM-LS 宁可把幅值压成 $0$**（误差降为 $1$），造成高频深度凹陷发暗！

<a name="sec-14-6"></a>

### 14.6 高频幅度最小二乘（BSM-MagLS）与交替相位投影

依据听觉双工理论，$1.5$～$2\,\mathrm{kHz}$ 以上人耳主要依赖双耳声级差（ILD）与耳廓幅度包络 $m_{e,q}=|p_e(\Omega_q)|$，不再敏感于高频绝对相位。**BSM-MagLS**（Schörkhuber 等 2018；Madmoni 等 2020/2025）把复平面上的“死点”放宽为整圈目标圆周 $|z|=m_{e,q}$（图 173(b) 绿虚线圆），引入自由相位 $\vec\phi$ 最小化：

$$\begin{aligned}
J_{\mathrm{MagLS}}(\vec w_e,\vec\phi)
&=\bigl\|\mathbf W_\Omega^{1/2}\bigl(\mathbf A^H\vec w_e
-\vec m_e\odot e^{-\mathrm{j}\vec\phi}\bigr)\bigr\|_2^2
+\varepsilon\|\vec w_e\|_2^2.
\end{aligned}\tag{14-17}$$

交替迭代两步单调下降（详见[数学工具箱 M-15](../deep-dives/math-toolbox.md#card-m15)）——**锁靶调旋钮**（固定 $\vec\phi^{(t)}$ 闭式解线性方程）与**沿射线滑靶点**（更新相位为当前合成辐角）：

$$\begin{aligned}
\vec w_e^{(t+1)}&=\mathbf M_{\mathrm{reg}}^{-1}\mathbf A\mathbf W_\Omega
\bigl(\vec m_e\odot e^{-\mathrm{j}\vec\phi^{(t)}}\bigr),\\
\phi_q^{(t+1)}
&=\angle\bigl(\vec w_e^{(t+1)H}\vec a(\Omega_q)\bigr),\qquad q=1,\ldots,Q.
\end{aligned}\tag{14-18}$$

**极简双麦三方向算例（[E14-06](#e14-06)、[E14-07](#e14-07)）**：取 $\mathbf W_\Omega=\mathbf I_3,\;\varepsilon=0$，三方向幅度目标全为 $1$，仅正横 $0^\circ$ 反相为 $-1$：

$$\mathbf A
=\begin{bmatrix}
1 & 1 & 1\\
\mathrm{j} & 1 & -\mathrm{j}
\end{bmatrix},\qquad
\vec p_e
=\begin{bmatrix}1\\-1\\1\end{bmatrix}.\tag{14-19}$$

BSM-LS 解出 $\vec w_{\mathrm{LS}}=[0.5,-0.5]^\top$，在正横 $0^\circ$ 直接相消挖出**零陷**（幅度 $[0.707,\,0,\,0.707]^\top$，平均幅度误差 $0.391$）。相比之下，BSM-MagLS 从零相位出发仅 $1$ 步就解出 $\vec w_{\mathrm{MagLS}}^{(1)}=[1,0]^\top$，三方向合成幅度全为 $[1,1,1]^\top$，误差降至零。

工程完整渲染器采用**“低频 BSM-LS 保 ITD + 高频 BSM-MagLS 救 ILD/耳廓谱”**分频拼接（跨频须相位连续以防 FIR 前振铃）；若输入已是球谐流则对应球谐域 **HOA-MagLS**（可直接用 Wigner-D 阵轻量头追），非规则镜框则用传声器域 **BSM-MagLS**。

<a name="sec-14-7"></a>

### 14.7 双耳波束空间坍缩、参考混合与 BLCMV / BMWF-IC

在双耳助听器与通话耳机中，对含左右耳参考位 $r_{\mathrm{L}},r_{\mathrm{R}}$ 的阵列施加单目标无失真约束，得到的**双耳 MVDR（BMVDR）**左右耳权重严格共线（$\vec w_{\mathrm{R}}=\eta\vec w_{\mathrm{L}}$）：

$$\vec w_{e,\mathrm{BMVDR}}
=\frac{\mathbf R_{nn}^{-1}\vec a}
{\vec a^H\mathbf R_{nn}^{-1}\vec a}a_{r_e}^*,
\qquad e\in\{\mathrm{L},\mathrm{R}\}.\tag{14-20}$$

共线秩一结构使残余背景噪声在两耳间严格线性相关，**耳间相干度锁死在 $\mathrm{IC}_{\mathrm{out}}\equiv 1$**——四周环境声瞬间被拽进头颅正中（头中坍缩）。恢复耳外空间感有三条递进工程路线：

1. **参考麦克风混合法（低算力首选）**：把 $(1-\beta)$ 倍 BMVDR 与 $\beta\in[0,1]$ 倍原始参考麦观测做凸混合，既**严格无失真保留目标 ITD/ILD**（$\tilde{\vec w}_e^H(\beta)\vec a=a_{r_e}$），又靠线性无关的 $\vec e_{r_{\mathrm{L}}},\vec e_{r_{\mathrm{R}}}$ 立刻打破共线坍缩：

$$\begin{aligned}
\tilde{\vec w}_{\mathrm{L}}(\beta)
&=(1-\beta)\vec w_{\mathrm{L},\mathrm{BMVDR}}+\beta\vec e_{r_{\mathrm{L}}},\\
\tilde{\vec w}_{\mathrm{R}}(\beta)
&=(1-\beta)\vec w_{\mathrm{R},\mathrm{BMVDR}}+\beta\vec e_{r_{\mathrm{R}}},
\end{aligned}\tag{14-21}$$

$$\begin{aligned}
\sigma_{e,\mathrm{out}}^2(\beta)&=\tilde{\vec w}_e^H(\beta)\,\mathbf R_{nn}\,\tilde{\vec w}_e(\beta),\qquad
r_{\mathrm{LR}}(\beta)=\tilde{\vec w}_{\mathrm{L}}^H(\beta)\,\mathbf R_{nn}\,\tilde{\vec w}_{\mathrm{R}}(\beta),\\
\mathrm{IC}_{\mathrm{out}}(\beta)&=\frac{|r_{\mathrm{LR}}(\beta)|}{\sqrt{\sigma_{\mathrm{L},\mathrm{out}}^2(\beta)\,\sigma_{\mathrm{R},\mathrm{out}}^2(\beta)}}.
\end{aligned}\tag{14-22}$$

2. **BLCMV（双耳线性约束最小方差）**：面向含少数明确**定向点干扰**（如邻桌大声说话人）的场景，同时对目标施加无失真约束 $\vec w_e^H\vec a=a_{r_e}$、对第 $i$ 个干扰施加缩放保向约束 $\vec w_e^H\vec b_i=\eta_i b_{i,r_e}$（$0<\eta_i<1$，压低干扰响度却**保留干扰原有的双耳方向**而非将其拽进头中），代价是每多锁一个方向就消耗 $1$ 个阵列自由度。
3. **BMWF-IC（相干度约束双耳多通道维纳滤波，Marquardt 等 2015/2018）**：面向漫反射**扩散背景噪声**，直接在多通道维纳代价中加入耳间相干度偏差惩罚 $\lambda_{\mathrm{IC}}|\mathrm{IC}_{\mathrm{out}}-\mathrm{IC}_{\mathrm{in}}|^2$（或配合部分噪声估计与谱后置滤波），比固定标量 $\beta$ 更精细地按频段守住真实耳外包围感，同时少引入全频未滤波噪底。

![图174：双耳 MVDR 空间坍缩机理与参考混合因子 β 的包围感—降噪权衡](../figures/fig174_binaural_mvdr_collapse_beta.png)

读图 174 核对推荐工作点：在 4 麦 $1.2\,\mathrm{kHz}$ 算例中，取 **$\beta=0.25$** 即可把输出相干度压至 $0.74$、让背景声退回耳外，而单耳 SNR 增益仅付出 $-0.82\,\mathrm{dB}$ 极小代价；在双麦对称算例（$\gamma_{\mathrm{in}}=0.2$，[E14-08](#e14-08)）中解析通式为 $\mathrm{IC}_{\mathrm{out}}(\beta)=\frac{3-2\beta^2}{3+2\beta^2}$；当 $\beta=0.5$ 时，输出 $\mathrm{IC}$ 降至 $0.714$，SNR 增益仍保留 $+1.55\,\mathrm{dB}$。

**真实人声双耳听诊室（G11 第 1 组，请戴耳机）**：

| 立体声试听样本 | 处理方式 | 实测残余噪声相干度 | 听感要点 |
|---|---|---:|---|
| 1. [双耳 BMVDR 头中坍缩](../assets/real_audio_clinic/audio/g11_bmvdr_collapse.wav) | 纯 BMVDR（$\beta = 0$） | **$0.943$** | 左右耳残余噪声高度同相，背景缩成头颅中央一团 |
| 2. [BMVDR + 参考混合 $\beta=0.25$](../assets/real_audio_clinic/audio/g11_bmvdr_mix_beta025.wav) | 混入 $25\%$ 原始双耳参考 | **$0.618$** | 降噪量几乎无损，环境声舒展回到自然耳外空间 |

**12 行纯 NumPy 核心微代码（FOA $45^\circ$ 虚拟心形麦 + 双耳 BMVDR 参考混合）**：

```python
import numpy as np

# 1. FOA 虚拟心形麦: 无需转硬件, 仅调 [W, X, Y] 权重指向 +45°
w_card = np.array([0.5, 0.5 * np.cos(np.pi / 4), 0.5 * np.sin(np.pi / 4)])
for ang in (45, 0, -135):                                       # 正对=1.000, 正前=0.854, 背向=0.000
    b = np.array([1.0, np.cos(np.deg2rad(ang)), np.sin(np.deg2rad(ang))])
    print(f"FOA({ang:+4d} deg) -> {w_card @ b:.3f}")
# 2. 双耳 BMVDR + 参考混合 beta: 打破 IC=1 头中坍缩
a, R_nn = np.array([1.0, 1.0]), np.array([[1.0, 0.2], [0.2, 1.0]])
w_bm = np.linalg.solve(R_nn, a) / (a @ np.linalg.solve(R_nn, a))
for beta in (0.0, 0.25, 0.5):                                   # beta=0.5: IC 1.000->0.714, SNR=+1.55 dB
    wL = (1 - beta) * w_bm + beta * np.array([1.0, 0.0])
    wR = (1 - beta) * w_bm + beta * np.array([0.0, 1.0])
    ic = abs(wL @ R_nn @ wR) / np.sqrt((wL @ R_nn @ wL) * (wR @ R_nn @ wR))
    print(f"beta={beta:.2f}: IC={ic:.3f}, SNR_gain={10*np.log10(1/(wL@R_nn@wL)):+.2f} dB")
```

![图77：高频双耳信号匹配（BSM-LS vs MagLS）与扩散噪声耳间相干度保持](../figures/fig77_bsm_ls_vs_magls.png)

图 77 汇总了 §14.5～§14.7 四组定量检验：(a) 式(14-19)双麦算例 MagLS 一步填平 $0^\circ$ 零陷；(b) $4\,\mathrm{kHz}$ 四麦圆环上 BSM-LS 在头影区现逾 $12\,\mathrm{dB}$ 凹陷而 MagLS 紧贴目标；(c) MagLS 目标单调收敛；(d) 对称双耳模型 $\mathrm{IC}_{\mathrm{out}}(\beta)$ 与单耳 SNR 增益折中。

<a name="sec-14-8"></a>

### 14.8 可穿戴微孔径阵列的湍流风噪物理模型

户外风噪并非以 $c=343\,\mathrm{m/s}$ 飞驰的远场声波，而是气流掠过耳廓脱落、以 $U_c\approx 2$～$5\,\mathrm{m/s}$ 慢悠悠移动的**局部湍流伪声压脉动**（高铁对散步）。依据 **Corcos（1964）** 互谱模型，间距 $d$ 两麦上的风噪空间相干度模长按对流波数指数崩塌，与扩散声场 $\operatorname{sinc}$ 核截然相反（[E14-09](#e14-09)）：

$$\begin{aligned}
\gamma_{\mathrm{wind}}(f)
&=\exp\!\left(-\alpha_{\mathrm{long}}\frac{2\pi f d}{U_c}\right),\\
\gamma_{\mathrm{acoustic}}(f)
&=\operatorname{sinc}\!\left(\frac{2fd}{c}\right)
=\frac{\sin(2\pi fd/c)}{2\pi fd/c}.
\end{aligned}\tag{14-23}$$

在耳机 $d=1.5\,\mathrm{cm},U_c=3\,\mathrm{m/s},\alpha_{\mathrm{long}}=0.14$ 下，$250\,\mathrm{Hz}$ 远场声波相干度高达 $0.999$，风噪却跌至 $0.333$，$1\,\mathrm{kHz}$ 更跌至 $0.012$ 近乎互不相关。因此，小孔径超指向差分波束在 $250\,\mathrm{Hz}$ 会先抵消掉 $86\%$ 的目标人声，施加 $+17.3\,\mathrm{dB}$ 低频均衡拉回人声时，反而把互不相关的双麦风噪连同相减翻倍一并**放大逾 $+20.3\,\mathrm{dB}$**。

工程上除利用防风海绵或毛套增大 Strouhal 特征直径（$f_{\mathrm{St}}=\mathrm{St}\,U/D$）并做多孔空间平均外，TWS 耳机还需配备低频相干度风噪检测器：一旦起风，立刻加重对角加载退化为延迟求和，并把低频交棒给耳道内传感器。

<a name="sec-14-9"></a>

### 14.9 气导麦克风与耳道闭塞内麦 / 骨导传感器的跨模态融合

![图113：可穿戴微阵列声学解剖与跨模态自语音路径](../figures/fig113_wearable_own_voice_anatomy.png)

读图 113 把握两套物理图景：(a) 外置气导麦保宽带清辅音但怕 Corcos 风噪，耳道闭塞内麦与骨导 VPU 借硅胶耳塞隔风且在 $100$～$800\,\mathrm{Hz}$ 享**耳道闭塞增益**（$|H_{\mathrm{occ}}|>1$），但 $2\,\mathrm{kHz}$ 以上齿音严重滚降（$|H_{\mathrm{occ}}|\ll 1$）；(b) 成人头颅半径 **$a\approx 8.75\,\mathrm{cm}$** 引起高频头影衰减（ILD）与绕射延时（ITD），$4$ 支镜框微麦须靠实测流形做 BSM。

把外麦 $Y_{\mathrm{air}}$ 与耳内/骨导 $Y_{\mathrm{in}}$ 拼成二维观测 $\vec y$，以干净外麦自语音 $S_{\mathrm{air}}$ 为音色参考目标（跨模态相对传递函数 $H_{\mathrm{occ}}$ 在无风段在线跟踪）：

$$\begin{aligned}
\vec y&=\begin{bmatrix}Y_{\mathrm{air}}\\Y_{\mathrm{in}}\end{bmatrix}
=\vec c\,S_{\mathrm{air}}+\vec v,\qquad
\vec c=\begin{bmatrix}1\\H_{\mathrm{occ}}\end{bmatrix},\qquad
\mathbf R_{nn}=\mathbb{E}[\vec v\vec v^H].
\end{aligned}\tag{14-24}$$

按[第 5 章 §5.3](05_beamforming.md#sec-5-3) 与维纳滤波导出**跨模态 MVDR 与 MMSE 融合权重**（[E14-10](#e14-10)）：

$$\begin{aligned}
\vec g_{\mathrm{MVDR}}&=\frac{\mathbf R_{nn}^{-1}\vec c}{\vec c^H\mathbf R_{nn}^{-1}\vec c},\qquad
\sigma_{\mathrm{out,MVDR}}^2=\frac{1}{\vec c^H\mathbf R_{nn}^{-1}\vec c},\\
\gamma_{\mathrm{out}}&=\phi_s\bigl(\vec c^H\mathbf R_{nn}^{-1}\vec c\bigr),\qquad
\vec g_{\mathrm{MMSE}}=\frac{\gamma_{\mathrm{out}}}{1+\gamma_{\mathrm{out}}}\vec g_{\mathrm{MVDR}}.
\end{aligned}\tag{14-25}$$

对角噪声下，输出信干噪比恰等于两通道单路信噪比之和（最大比合并 MRC）。在 $250\,\mathrm{Hz}$ 强风下，取 $H_{\mathrm{occ}}=2.0,\;\sigma_{\mathrm{air}}^2=4.0,\;\sigma_{\mathrm{in}}^2=0.04$，融合器自动把外麦权重压至 $1/401$，输出 SINR 升至 **$+20.01\,\mathrm{dB}$**。

到 $4\,\mathrm{kHz}$ 骨导衰减区（$H_{\mathrm{occ}}=0.1,\;\sigma_{\mathrm{air}}^2=0.05$），外麦接管 $80/81\approx 98.8\%$ 目标权重，输出 SINR 稳守 **$+13.06\,\mathrm{dB}$**，避开了单内麦朴素逆均衡把高频底噪放大 $+20\,\mathrm{dB}$ 的问题；极端强风下还可级联 EBEN 或 TRAMBA 等端侧神经带宽扩展。

![图78：可穿戴抗风噪与气导/耳内闭塞跨模态 MVDR 自语音融合](../figures/fig78_own_voice_fusion.png)

**真实人声风噪与气骨融合听诊室（G11 第 2 组）**：

| 真实人声试听样本 | 传感器通道与处理 | 实测输出 SNR | 听感要点 |
|---|---|---:|---|
| 1. [强风下外置气导麦](../assets/real_audio_clinic/audio/g11_wind_outer_mic.wav) | 暴露在强风中的外部气导麦 | **$-4.00\,\mathrm{dB}$** | $400\,\mathrm{Hz}$ 以下风噪隆隆轰鸣，严重遮蔽基音 |
| 2. [耳内 / 骨导传感器](../assets/real_audio_clinic/audio/g11_inner_bone_muffled.wav) | 封闭耳道内麦 / 骨导拾音 | **$+26.97\,\mathrm{dB}$** | 狂风几乎听不见，但 $1\,\mathrm{kHz}$ 以上齿音缺失发闷 |
| 3. [气骨跨模态最优融合](../assets/real_audio_clinic/audio/g11_air_bone_fusion.wav) | 频域跨模态 MVDR + MMSE 融合 | **$+24.59\,\mathrm{dB}$** | 低频借骨导避风、高频借外麦补齿音，干净且清亮自然 |

<a name="sec-14-10"></a>

### 14.10 通透模式梳状滤波、ANC 耦合与左右耳极窄带无线互联

#### 1. 通透模式（Hear-Through）双路径与微秒级梳状红线

开启通透模式时，被动穿透耳塞缝隙的直达漏声 $g_{\mathrm{leak}}$ 与经 ADC/DSP/DAC 晚到 $\tau_{\mathrm{proc}}$ 的电声重放 $g_{\mathrm{ht}}$ 在鼓膜处相干叠加（图 114）：

![图114：通透模式（Hear-Through）物理双路径与梳状滤波成因](../figures/fig114_hear_through_leakage_path.png)

$$\begin{aligned}
H_{\mathrm{total}}(f)&=g_{\mathrm{leak}}+g_{\mathrm{ht}}e^{-\mathrm{j}2\pi f\tau_{\mathrm{proc}}},\\
|H_{\mathrm{total}}(f)|^2&=g_{\mathrm{leak}}^2+g_{\mathrm{ht}}^2+2g_{\mathrm{leak}}g_{\mathrm{ht}}\cos(2\pi f\tau_{\mathrm{proc}}).
\end{aligned}\tag{14-26}$$

同极性叠加下，凡满足半周期奇数倍的频率都会切出深不见底的**周期梳状陷波**（[E14-11](#e14-11)）：

$$f_m = \frac{2m+1}{2\tau_{\mathrm{proc}}},\qquad m=0,1,2,\ldots\tag{14-27}$$

延迟 $\tau_{\mathrm{proc}}=2.0\,\mathrm{ms}$ 在 $250\,\mathrm{Hz}$ 起每隔 $500\,\mathrm{Hz}$ 切出 $9$ 道深谷（铁桶音），而压缩至 $\tau_{\mathrm{proc}}\le 100\,\mu\mathrm{s}$ 可将首凹口推至 $5\,\mathrm{kHz}$ 以上（见图 79 与下表 G11 第 3 组实听）。

因此可穿戴 SoC 普遍采用**异构双通路**：通透与 ANC 运行逐样本超低延迟时域双二阶或短 FIR 协处理器，并配备耳道次级路径 $\hat S(z)$ 预抵消、声学反馈稳定余量及自语音期间冻结 `FxLMS` 防发散；上行通话与空间渲染则运行分帧 WOLA 频域 DSP，在 $16\,\mathrm{kHz},N=256,H=128$ 下 $3$ 麦 `complex64` 协方差仅占 $9.3\,\mathrm{kB}$ 片上 SRAM（[E14-12](#e14-12)）。

**真实人声通透模式听诊室（G11 第 3 组）**：

| 真实人声试听样本 | 通透路径延迟 | 梳状陷波特征 | 听感要点 |
|---|---|---|---|
| 1. [通透模式 2.0 ms 延迟](../assets/real_audio_clinic/audio/g11_hearthrough_2ms_comb.wav) | $2.0\,\mathrm{ms}$ | 首凹口 $250\,\mathrm{Hz}$，每隔 $500\,\mathrm{Hz}$ 深陷 | 明显空洞金属铁桶声 |
| 2. [通透模式 0.1 ms 超低延迟](../assets/real_audio_clinic/audio/g11_hearthrough_01ms_transparent.wav) | $0.1\,\mathrm{ms}$ | 首凹口推至 $5000\,\mathrm{Hz}$ | 语音频带内通透自然，铁桶味消失 |

![图79：TWS 通透模式（Hear-Through）处理延迟与耳道漏声梳状滤波效应](../figures/fig79_hear_through_comb.png)

#### 2. 无线耳塞左右耳极窄带跨头互联：NFMI vs 2.4 GHz 与 BLE LE Audio

要把左右两只无线耳塞或双耳助听器联成 §14.7 的 4 麦双耳阵列，最大的物理拦路虎正是佩戴者自己的脑袋——**人体头颅含水量约 $70\%$，对 $2.4\,\mathrm{GHz}$ 电磁波形成高达 $20$～$35\,\mathrm{dB}$ 的穿头吸收衰减**！由此分化出两类耳间互联与主机上行链路：

| 无线链路形态 | 载频与穿头物理特性 | 净带宽与有效距离 | 双耳前端架构影响 |
|---|---|---|---|
| **NFMI（近场磁感应）**（双耳助听器主力） | $10$～$13\,\mathrm{MHz}$ 非辐射近场磁耦合，**穿透人体几乎无衰减**，微瓦级功耗 | 极窄带（约数十～数百 $\mathrm{kbit/s}$），距离 $<20\,\mathrm{cm}$ | 无法回传全通道原始波形，正契合[第 13 章](13_distributed-enhancement.md)单路压缩流或仅传低速协方差/控制参数 |
| **耳间 2.4 GHz 私有射频 / 蓝牙镜像**（TWS 耳机） | $2.4\,\mathrm{GHz}$ 沿头表绕射传播，易受手掌遮挡与人体运动致突发丢包 | 数百 $\mathrm{kbit/s}$～数 $\mathrm{Mbit/s}$ | 须控制射频占空比保续航，跨耳相干波束需配合硬截止回退与 SRO 同步 |
| **主机上行：经典 HFP vs BLE LE Audio（CIS/BIS）** | 经典 HFP（`mSBC`/`LC3-SWB`）仅**单声道上行**；LE Audio `CIS` 支持每路 $80\,\mathrm{kbit/s}$（$48\,\mathrm{kHz}$ LC3）双向立体声 | 主机距耳机数米，端到端时延需实机测量 | 经典 HFP 迫使耳机片上先坍缩为单声道；LE Audio 为双耳独立空间上行与低功耗同步流打开通道 |

<a name="sec-14-11"></a>

### 14.11 可复算代码入口、合成音频对照与练习（E14-01～E14-16）

- **纯 NumPy 算法核与练习复算**：本章算法实现与 $16$ 道练习入口位于 `codes/chapters/ch14/`，运行 `.venv/bin/python -m codes.chapters.ch14.chapter14_exercises` 可复算 `E14-01`～`E14-16`。
- **确定性 $16\,\mathrm{kHz}$ 双音对比音频**（用于机制核验，含 $4\,\mathrm{kHz}$ 纯音，试听前请先调低音量）：[干净参考](../codes/chapters/ch14/wearable_audio/wearable_clean_ref.wav) ｜ [外麦受风](../codes/chapters/ch14/wearable_audio/wearable_air_wind_2ch.wav) ｜ [耳内闭塞](../codes/chapters/ch14/wearable_audio/wearable_inear_occluded.wav) ｜ [朴素逆均衡](../codes/chapters/ch14/wearable_audio/wearable_inear_equalized.wav) ｜ [跨模态 MVDR 融合](../codes/chapters/ch14/wearable_audio/wearable_fused_output.wav) ｜ [通透 2 ms 梳状](../codes/chapters/ch14/wearable_audio/wearable_hearthrough_comb.wav)。详细合成配方与开源接口比对见[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)及[前沿方法与接口核验手册](../codes/chapters/ch00/research/06_frontier_and_verification.md)。

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch14/wearable_audio/MANIFEST.json)。

| 练习层级 | 涵盖题号 | 核心训练主题 |
|---|---|---|
| **基础巩固与核心推导** | [E14-01](#e14-01)～[E14-11](#e14-11) | FOA 编码与开球零陷、头追逆旋转、DirAC 扩散度、BSM-MagLS、参考混合 IC、Corcos 风噪、跨模态融合与通透梳状 |
| **★ 进阶与跨章延伸** | [E14-12](#e14-12)～[E14-16](#e14-16) | SoC 算力/SRAM、音频核验、`max-rE` 解码、`SOFA` 头追延迟与刚性球 $N_{\mathrm{sh}}=2$ HOA |

<a id="e14-01"></a>

#### E14-01：正四面体 A-format 到 SN3D B-format 编码矩阵与通道排序

**题目**：验证式(14-3)正四面体四胶囊方向矩阵 $\mathbf U$ 满足 $\vec 1_4^\top\mathbf U = \vec 0^\top$ 与 $\mathbf U^\top\mathbf U = \frac{4}{3}\mathbf I_3$。取标准心形胶囊 $\alpha = 0.5$，手算水平面 $\theta = 45^\circ$、$\phi = 0^\circ$ 单位平面波产生的四路 A-format 响应，并用式(14-5)解码为 `WXYZ` 与 `ACN` 两种通道序的 SN3D B-format 向量。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-01">
<summary>查看思路提示与独立解答（卷三 · E14-01）</summary>

- **思考切入点**：直接用式(14-3)中 $\pm 1/\sqrt{3}$ 符号核算 $\vec 1_4^\top\mathbf U$ 与 $\mathbf U^\top\mathbf U$，再把 $\vec n_{\mathrm{src}}(\theta=45^\circ,\phi=0^\circ)$ 代入式(14-4)～(14-5)并把 `WXYZ` 重排为 `ACN` 序 `[W,Y,Z,X]`。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-01](../solutions/exercises/ch14.md#e14-01)
</details>

<a id="e14-02"></a>

#### E14-02：开球四面体阵列的模态零陷频率 $\kappa R = \pi$ 与空间混叠边界

**题目**：设开球四面体全向阵列的球面半径为 $R = 1.5\ \mathrm{cm}$，声速 $c = 343\ \mathrm{m/s}$。求：（1）零阶径向权重 $b_0(\kappa R) = 0$ 对应的首个禁频 $f_{\mathrm{null}}$；（2）经验一阶混叠参考值 $\kappa R = 1$ 对应的频率 $f_{\mathrm{alias}}$；（3）在低频 $f = 100\ \mathrm{Hz}$ 处一阶偶极模态幅度 $|b_1(\kappa R)|$ 及径向逆均衡所需的增益分贝数，并说明正四面体作为球面 2-design 在 $\kappa R < 1$ 时的离散混叠泄漏边界。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-02">
<summary>查看思路提示与独立解答（卷三 · E14-02）</summary>

- **思考切入点**：先由 $\kappa R=2\pi fR/c$ 分别令其等于 $\pi$ 与 $1$ 解出 $f_{\mathrm{null}}$ 和 $f_{\mathrm{alias}}$，再利用低频球贝塞尔极限 $j_1(\kappa R)\approx\kappa R/3$ 估算 $100\ \mathrm{Hz}$ 的模态衰减与逆均衡提升。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-02](../solutions/exercises/ch14.md#e14-02)
</details>

<a id="e14-03"></a>

#### E14-03：三维声场旋转与佩戴者头部追踪逆旋转的区别

**题目**：世界系中有两个单位源：源 A 在正前 $+x$（$\vec b_A = [1, 1, 0, 0]^\top$），源 B 在正左 $+y$（$\vec b_B = [1, 0, 1, 0]^\top$）。对比：（1）将声场主动偏航旋转 $\phi_z = +90^\circ$ 后源 A 的新 FOA 向量；（2）声场静止而佩戴者头部向左偏航 $\phi_z = +90^\circ$ 后，源 A 与源 B 在头部坐标系下的 FOA 向量；（3）验证先偏航 $+90^\circ$ 再俯仰 $+90^\circ$ 与交换次序后的矩阵差非零。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-03">
<summary>查看思路提示与独立解答（卷三 · E14-03）</summary>

- **思考切入点**：区分作用在 $[X,Y,Z]^\top$ 上的声场主动旋转 $\mathbf R_z(+90^\circ)$ 与头部追踪逆旋转 $\mathbf R_z^\top(+90^\circ)$，再直接乘出 $\mathbf R_y\mathbf R_z$ 与 $\mathbf R_z\mathbf R_y$ 核对不可交换性。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-03](../solutions/exercises/ch14.md#e14-03)
</details>

<a id="e14-04"></a>

#### E14-04：有功声强、无功声强与扩散度 $\psi \in [0, 1]$ 的边界验证

**题目**：在归一化媒质 $\rho_0 = 1$、$c = 1$ 下，分别计算下列三种波场的 $\vec I_a, \vec I_r, E$ 与 $\psi$：（1）单列 $+x$ 行波 $p = 1$、$\vec v_{\mathrm{p}} = [1, 0, 0]^\top$；（2）两列反向等幅平面波在原点波腹叠加 $p = 2$、$\vec v_{\mathrm{p}} = [0, 0, 0]^\top$；（3）纯无功正交场 $p = 1$、$\vec v_{\mathrm{p}} = [\mathrm{j}, 0, 0]^\top$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-04">
<summary>查看思路提示与独立解答（卷三 · E14-04）</summary>

- **思考切入点**：把三组 $(p,\vec v_{\mathrm{p}})$ 直接代入式(14-11)～(14-12)，区分 $p^*\vec v_{\mathrm{p}}$ 为纯实数、零向量与纯虚数时有功声强 $\vec I_a$、无功声强 $\vec I_r$ 及扩散度 $\psi$ 的边界取值。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-04](../solutions/exercises/ch14.md#e14-04)
</details>

<a id="e14-05"></a>

#### E14-05：DirAC 参数化空间音频主分量与扩散分量能量分解

**题目**：（1）对 $\Delta\phi = 90^\circ$ 的双正交波（$E = 1.0$、$\psi = 1 - 1/\sqrt{2}$），求 DirAC 解码器分给直达定向流 $(1 - \psi)E$ 与扩散环境流 $\psi E$ 的能量；（2）设有两个等功率、跨帧四相正交（相位依次取 $0^\circ, 90^\circ, 180^\circ, 270^\circ$）的反向声源分别沿 $+x$ 与 $-x$ 入射，求四快拍统计平均下的 $\mathbb{E}[E]$、$\mathbb{E}[\vec I_a]$ 与 $\psi$，说明该结果揭示的模型边界。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-05">
<summary>查看思路提示与独立解答（卷三 · E14-05）</summary>

- **思考切入点**：先按 $(1-\psi)E$ 与 $\psi E$ 拆分定向流和扩散流能量，再对四相正交快拍逐帧求 $p^*\vec v_{\mathrm{p}}$ 的算术平均，观察等功率反向双波如何令净有功声强 $\mathbb{E}[\vec I_a]$ 归零。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-05](../solutions/exercises/ch14.md#e14-05)
</details>

<a id="e14-06"></a>

#### E14-06：BSM-MagLS 交替相位投影一步精确恢复与目标单调性验证

**题目**：（1）在 §14.6 式(14-19)的双麦三方向阵列上，从零相位初值出发执行 $1$ 步 BSM-MagLS 更新，验证其输出幅度与目标幅度完全一致；（2）作为图 77(b) $Q = 72$ 稠密网格的粗网格对照，在半径 $2.5\ \mathrm{cm}$ 四麦圆阵、$4\ \mathrm{kHz}$、$Q = 12$ 个等间隔水平方位角（目标调幅 $1 + 0.60\sin\varphi$）与正则化 $\varepsilon = 0.05$ 下运行 $25$ 轮 BSM-MagLS，核对目标序列单调不增且加权幅度误差显著低于 BSM-LS。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-06">
<summary>查看思路提示与独立解答（卷三 · E14-06）</summary>

- **思考切入点**：从零相位初值代入式(14-19)执行 $1$ 步交替相位投影，核对合成幅度是否与目标完全一致，再在 $4\ \mathrm{kHz}$ 四麦圆阵 $Q=12$ 网格上追踪 $25$ 轮 BSM-MagLS 目标值单调下降与加权幅度误差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-06](../solutions/exercises/ch14.md#e14-06)
</details>

<a id="e14-07"></a>

#### E14-07：BSM 方向加权矩阵与 Tikhonov 正则化权衡

**题目**：在式(14-19)模型中，若将方向权重改为优先保护正前方正横 $0^\circ$ 的 $\mathbf W_\Omega = \operatorname{diag}(1, 4, 1)$，分别在 $\varepsilon = 0$ 与 $\varepsilon = 2.0$ 下求 BSM-LS 权重 $\vec w$、权重范数平方 $\|\vec w\|_2^2$（白噪声放大指标）及正前方合成幅度 $|\hat p_2|$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-07">
<summary>查看思路提示与独立解答（卷三 · E14-07）</summary>

- **思考切入点**：将方向权重阵 $\mathbf W_\Omega=\operatorname{diag}(1,4,1)$ 代入式(14-19)加权正则最小二乘解，分别算出 $\varepsilon=0$ 与 $\varepsilon=2.0$ 下的权重向量 $\vec w$、范数平方 $\|\vec w\|_2^2$ 和正前方幅度 $|\hat p_2|$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-07](../solutions/exercises/ch14.md#e14-07)
</details>

<a id="e14-08"></a>

#### E14-08：参考麦克风混合系数 $\beta$ 对耳间相干度与降噪量的精细折中

**题目**：在 §14.7 式(14-21)～(14-22)的对称双耳模型（$\gamma_{\mathrm{in}} = 0.2$）中，先核对纯 BMVDR（$\beta = 0$）时的输出相干度与降噪增益，再求解若感知设计规范要求输出背景噪声耳间相干度不得高于 $\mathrm{IC}_{\max} = 0.5$ 时所需的最小参考混合系数 $\beta_{\min}$ 及保留的单耳信噪比增益。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-08">
<summary>查看思路提示与独立解答（卷三 · E14-08）</summary>

- **思考切入点**：把 $\gamma_{\mathrm{in}}=0.2$ 代入式(14-21)～(14-22)，先验纯 BMVDR 在 $\beta=0$ 时的相干度坍缩，再令输出耳间相干度不超过 $0.5$ 解出最小混合系数 $\beta_{\min}$ 及保留的单耳信噪比增益。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-08](../solutions/exercises/ch14.md#e14-08)
</details>

<a id="e14-09"></a>

#### E14-09：Corcos 湍流风噪相干长度与声学扩散场相干度计算

**题目**：给定耳机双外麦间距 $d = 1.5\ \mathrm{cm}$、微风对流速度 $U_c = 3.0\ \mathrm{m/s}$、流向衰减系数 $\alpha_{\mathrm{long}} = 0.14$、声速 $c = 343\ \mathrm{m/s}$，计算 $f \in \{100, 250, 500, 1000, 2000\}\ \mathrm{Hz}$ 五个频点上的风噪相干度 $\gamma_{\mathrm{wind}}(f)$ 与声扩散相干度 $\gamma_{\mathrm{acoustic}}(f)$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-09">
<summary>查看思路提示与独立解答（卷三 · E14-09）</summary>

- **思考切入点**：将 $d=1.5\ \mathrm{cm}$、$U_c=3.0\ \mathrm{m/s}$、$\alpha_{\mathrm{long}}=0.14$ 与 $c=343\ \mathrm{m/s}$ 分别代入 Corcos 指数模型 $\exp(-2\pi f\alpha_{\mathrm{long}}d/U_c)$ 和扩散场 $\operatorname{sinc}(2fd/c)$，逐频比较风噪与声场相干度的衰减速率。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-09](../solutions/exercises/ch14.md#e14-09)
</details>

<a id="e14-10"></a>

#### E14-10：气导与耳道闭塞内麦跨模态 MVDR 及 MMSE 融合权重推导

**题目**：沿用 §14.9 式(14-24)～(14-25)的两组参数（$\phi_s = 1$）：低频 $250\ \mathrm{Hz}$ 取 $H_{\mathrm{occ}} = 2.0$ 与 $\mathbf R_{nn} = \operatorname{diag}(4.0, 0.04)$，高频 $4000\ \mathrm{Hz}$ 取 $H_{\mathrm{occ}} = 0.1$ 与 $\mathbf R_{nn} = \operatorname{diag}(0.05, 0.04)$。

请计算式(14-25)对应的维纳后置增益、权重向量 $\vec g_{\mathrm{MMSE}}$ 与最小均方误差 $\mathrm{MSE}_{\mathrm{MMSE}}$，并核对单内麦朴素逆均衡在 $4000\ \mathrm{Hz}$ 处的噪声放大倍数。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-10">
<summary>查看思路提示与独立解答（卷三 · E14-10）</summary>

- **思考切入点**：以导向向量 $\vec h=[1,H_{\mathrm{occ}}]^\top$ 与对角噪声阵 $\mathbf R_{nn}$ 代入式(14-24)～(14-25)，算出高低频两组的维纳增益、$\vec g_{\mathrm{MMSE}}$ 与 $\mathrm{MSE}_{\mathrm{MMSE}}$，再对照 $4000\ \mathrm{Hz}$ 单内麦 $1/H_{\mathrm{occ}}^2$ 的底噪放大。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-10](../solutions/exercises/ch14.md#e14-10)
</details>

<a id="e14-11"></a>

#### E14-11：TWS 通透模式处理延迟与耳道漏声梳状陷波设计核算

**题目**：设通透模式漏声与电声增益均为 $1.0$。（1）列出 $\tau_{\mathrm{proc}} = 2.0\ \mathrm{ms}$ 时 $[0, 4500]\ \mathrm{Hz}$ 内的全部相消陷波频率；（2）若工程规范要求在 $f \le 2000\ \mathrm{Hz}$ 范围内电声通路相对漏声通路的相位滞后不超过 $30^\circ$（$\pi/6\ \mathrm{rad}$），求允许的最大两路相对到达延迟 $\tau_{\max}$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-11">
<summary>查看思路提示与独立解答（卷三 · E14-11）</summary>

- **思考切入点**：写出漏声与电声等幅叠加响应 $1+e^{-\mathrm{j}2\pi f\tau_{\mathrm{proc}}}$，令相位差为奇数倍 $\pi$ 列出 $[0,4500]\ \mathrm{Hz}$ 全部陷波频点，再由 $2\pi f\tau_{\max}\le\pi/6$ 在 $2000\ \mathrm{Hz}$ 处反解 $\tau_{\max}$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-11](../solutions/exercises/ch14.md#e14-11)
</details>

<a id="e14-12"></a>

#### E14-12：眼镜与 TWS 超低功耗算力、内存与帧延迟预算核算

**题目**：对比同一颗可穿戴音频 SoC 上的两条流水线：（1）上行通话三通道（双外麦 + 单内麦）WOLA 跨模态融合链路，采样率 $f_s = 16\ \mathrm{kHz}$、FFT 窗长 $N = 256$、跳长 $H = 128$，计算分析窗时长、稳定帧调用周期、非负频点数及保存一套 `complex64` 噪声协方差所需的字节数；（2）本地通透模式单耳 $16$ 抽头时域 FIR 滤波器运行在 $96\ \mathrm{kHz}$ 高采样率下，计算单样本采样周期与每秒乘加次数（MAC/s）。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-12">
<summary>查看思路提示与独立解答（卷三 · E14-12）</summary>

- **思考切入点**：对上行链路依次核算窗长 $N/f_s$、帧周期 $H/f_s$、非负频点数 $N/2+1$ 及 $3\times 3$ `complex64` 协方差阵字节数；对本地通透 FIR 核算 $96\ \mathrm{kHz}$ 采样周期与 $16\times f_s$ 每秒乘加量。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-12](../solutions/exercises/ch14.md#e14-12)
</details>

<a id="e14-13"></a>

#### E14-13：6 组可穿戴合成音频的解析期望、双精度浮点与 16 位 PCM 三层对账

**题目**：运行 `chapter14_exercises` 的 `E14-13` 条目，核对稳定窗 $[1600, 30400)$ 上 `wearable_air_wind_2ch`（第 $0$ 声道）、`wearable_inear_equalized`、`wearable_fused_output` 与 `wearable_hearthrough_comb` 四路信号相对 `wearable_clean_ref` 的解析、浮点与 16 位 PCM 均方误差。

同时请解释：`wearable_hearthrough_comb` 的稳态解析值与因果有限窗实测值之间存在微小尾差（浮点 MSE 差约 $7.83 \times 10^{-9}$），且 $4000\ \mathrm{Hz}$ 幅度差约 $3.64 \times 10^{-8}$，其物理来源是什么？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-13">
<summary>查看思路提示与独立解答（卷三 · E14-13）</summary>

- **思考切入点**：先在稳态窗 `[1600, 30400)` 上核对四路信号的解析、`float64` 与 PCM16 三层均方误差，再从因果有限延迟与窗端斜坡截断的角度追查 `wearable_hearthrough_comb` 微小尾差的来源。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-13](../solutions/exercises/ch14.md#e14-13)
</details>

<a id="e14-14"></a>

#### E14-14：一阶 Ambisonics 扬声器能量矢量解码与旁瓣抑制

**题目**：设 $L$ 支扬声器构成中心对称的 $D$ 维球面 3-design 各向同性布局，满足一阶矩 $\sum_\ell \vec u_\ell = \vec 0$、三阶矩 $\sum_\ell (\vec u_\ell^\top \vec n_s)^2 \vec u_\ell = \vec 0$ 以及二阶矩 $\mathbf U^\top\mathbf U = \frac{L}{D}\mathbf P_D$。取布局所在空间内的单位源方向，即 $\mathbf P_D\vec n_s=\vec n_s$。

具体取两种六扬声器配置：$D = 2$ 取正六边形环阵（$L = 6$，$\mathbf P_2 = \operatorname{diag}(1, 1, 0)$），$D = 3$ 取三维正八面体（$L = 6$，$\mathbf P_3 = \mathbf I_3$）。作为对照，§14.2 的四元正四面体仅为 2-design，不满足三阶矩归零。

一阶解码器以偶极阶次权重 $g_1 \ge 0$ 馈送扬声器，求：（1）证明馈送增益平方和 $\sum_\ell d_\ell^2$ 与源方向 $\vec n_s$ 无关，导出 Gerzon 能量矢量 $\vec r_E$ 闭式并求 $D = 2, 3$ 下最大化 $\|\vec r_E\|_2$ 的最优权重 $g_1^{\star}$；（2）对正前源 $\vec n_s = [1, 0, 0]^\top$，复算两种布局在基础解码（$g_1 = 1$）、$\max\text{-}r_E$ 与同相解码（$g_1 = 1/D$）下的 $\|\vec r_E\|_2$、最小增益和相对 Basic 的后方馈送功率变化。各模式使用同一零阶馈送增益 $1/L$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-14">
<summary>查看思路提示与独立解答（卷三 · E14-14）</summary>

- **思考切入点**：利用球面 3-design 的一、二、三阶矩恒等式化简 $\sum_\ell d_\ell^2$ 与能量矢量 $\vec r_E$，对 $\|\vec r_E(g_1)\|_2$ 求导得 $D=2,3$ 最优权重 $g_1^\star$，再对照 Basic、$\max\text{-}r_E$ 与同相解码的后方馈送功率。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-14](../solutions/exercises/ch14.md#e14-14)
</details>

<a id="e14-15"></a>

#### E14-15：SOFA 双耳测量坐标约定与头部追踪延迟容限

**题目**：（1）在 AES69-2022（`SOFA 2.1`）`SimpleFreeFieldHRIR` 规范中，`ReceiverPosition` 采用听者局部坐标（$+x$ 正前、$+y$ 正左、$+z$ 正上），而 `ListenerView`/`ListenerUp` 给出全局方向。球面三元组 `[az_deg, el_deg, r_m]` 按 $x = r\cos\phi\cos\theta$、$y = r\cos\phi\sin\theta$、$z = r\sin\phi$ 转换为直角坐标。

请手算源位置 `[30, 45, 1.5]` 的精确笛卡尔坐标，并指出默认姿态下两种配置故障：一是双耳接收矩阵 $\begin{bmatrix}90 & 0 & 0.09\\ -90 & 0 & 0.09\end{bmatrix}$ 漏标球面属性，二是左右耳误写成 $\begin{bmatrix}0 & -0.09 & 0\\ 0 & +0.09 & 0\end{bmatrix}$。

（2）设世界系水平面（$\phi = 0^\circ$）有一单位平面波 $|p| = 1$，佩戴者以偏航角速度 $\dot\theta_{\mathrm{yaw}} = 180^\circ/\mathrm{s}$ 转头。推导总延迟 $\tau_{\mathrm{lag}}$ 引起的角度滞后与 FOA 弦长误差，对比 $20\ \mathrm{ms}$、$80\ \mathrm{ms}$ 链路及施加 $\hat\tau = 65\ \mathrm{ms}$ 线性前瞻后的稳态滞后与急停超调。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-15">
<summary>查看思路提示与独立解答（卷三 · E14-15）</summary>

- **思考切入点**：按 AES69-2022 球面转直角公式算 `[30, 45, 1.5]` 并逐项对照接收矩阵坐标类型与 $+y$ 左耳符号，再由角滞后 $\Delta\theta=\dot\theta_{\mathrm{yaw}}\tau_{\mathrm{lag}}$ 计算 FOA 弦长误差并比较前瞻预测的稳态滞后与急停超调。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-15](../solutions/exercises/ch14.md#e14-15)
</details>

<a id="e14-16"></a>

#### E14-16：刚性球高阶全景声（$N_{\mathrm{sh}}=2$ 九通道 vs. $N_{\mathrm{sh}}=1$ 四通道）径向模态提升与低频 WNG 放大

**题目**：考虑半径 $R = 4.2\ \mathrm{cm}$（商用 $Q = 32$ 胶囊 Eigenmike em32 尺度）、声速 $c = 343\ \mathrm{m/s}$ 的刚性实心球面阵列，采用 §14.2 球面均值归一化口径。该口径满足低频零阶极限 $b_0^{\mathrm{rigid}}(0) = 1$，即把[附录 C §18.6.2 式(18-20)](18_appendix-advanced-math.md#sec-18-6-2)的刚性球权重除以 $4\pi$：

$$\begin{aligned}
b_l^{\mathrm{rigid}}(\kappa R)
&=\mathrm{j}^l\!\left[j_l(\kappa R)
-\frac{j_l'(\kappa R)}{h_l^{(2)\prime}(\kappa R)}\,
h_l^{(2)}(\kappa R)\right]\\
&=\frac{\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)}.
\end{aligned}$$

对比一阶 FOA（$N_{\mathrm{sh}} = 1$，共 $4$ 通道）与二阶 HOA（$N_{\mathrm{sh}} = 2$，共 $9$ 通道）在 $\kappa R \in \{0.2, 0.5, 1.0\}$ 上的径向均衡表现：

1. 计算对应频率 $f$、各阶模长 $\lvert b_l^{\mathrm{rigid}}\rvert$ 与无正则逆均衡增益 $20\log_{10}(1/\lvert b_l^{\mathrm{rigid}}\rvert)$，核验低频斜率 $l=1$（$+20\ \mathrm{dB/dec}$）与 $l=2$（$+40\ \mathrm{dB/dec}$）；
2. 代入 §14.2 的 Tikhonov 径向滤波器 $d_l(\kappa R) = b_l^{\mathrm{rigid}*} / (\lvert b_l^{\mathrm{rigid}}\rvert^2 + \varepsilon_{\mathrm{reg}}^2)$（取 $\varepsilon_{\mathrm{reg}} = 0.05$），对比各阶正则增益、保留响应 $h_l^{\mathrm{reg}} = d_l b_l^{\mathrm{rigid}}$、平面波分解（PWD）白噪声增益 $\mathrm{WNG}^{(N_{\mathrm{sh}})}/Q$（及 $Q = 32$ 时的 $\mathrm{WNG}_{Q=32}^{(N_{\mathrm{sh}})}$）与 N3D 均通道底噪放大 $\bar{G}_{\mathrm{noise}}^{(N_{\mathrm{sh}})}$，说明为何实用 HOA 编码器在空间截止频率以下需自动从 $N_{\mathrm{sh}} = 2$ 平滑回退至 $N_{\mathrm{sh}} = 1$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch14.md#e14-16">
<summary>查看思路提示与独立解答（卷三 · E14-16）</summary>

- **思考切入点**：先由 $f=c(\kappa R)/(2\pi R)$ 换算各测试频率并核对刚性球 $l=1,2$ 低频逆均衡的 $+20/+40\ \mathrm{dB/dec}$ 斜率，再代入 $\varepsilon_{\mathrm{reg}}=0.05$ 径向滤波比较一阶 FOA 与二阶 HOA 的 WNG 及 N3D 均通道底噪放大。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch14.md#e14-16](../solutions/exercises/ch14.md#e14-16)
</details>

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

> **章尾接力棒**：完成三维全景声场与可穿戴微阵列后，面对声纹注册、同向近远场分离与多人抢话会议转写，请继续阅读收官专题[第 15 章：条件目标提取、多通道日志与远场多模态前端](15_target-extraction-diarization.md)。

---

> 📄 本篇信息：配图 11 张 ｜ [回首页](00_overview.md)
