🌐 **简体中文** ｜ [English](../chapters_en/14_spatial-wearable-arrays.md)

> **第 14 章 · 扩展专题Ⅲ（空间声场与可穿戴阵列）** ｜ [导读首页](00_overview.md) ｜ 上一篇：[第 13 章](13_distributed-enhancement.md) ｜ 下一篇：[第 15 章](15_target-extraction-diarization.md) ｜ 按需速查：[附录 A 符号表](16_appendix-symbols-math.md#sec-16-1) · [统一数学工具箱](../deep-dives/math-toolbox.md#card-m16)

---

## 第 14 章：空间声场采集、参数化编码与可穿戴阵列

> **章首导航**
> - **按基础直跳分流**：**初次接触全景声与可穿戴声学的读者**先戴耳机花 30 秒听完 §14.1 的真实同步气骨导与低延迟主听诊台（G11，含 EBEN 官方带宽扩展与 4 ms 助听延迟对照），再沿第一轨顺读 `§14.1`～`§14.10`；标 `[★★ 进阶选读]` 的球谐转换与高阶解码首遍可跳过。**音频算法与穿戴硬件工程师**可直跳 [§14.2](#sec-14-2)（AmbiX/FuMa 与刚性球径向均衡）、[§14.4](#sec-14-4)（DirAC 与 3GPP IVAS MASA / MPEG-H）、[§14.6](#sec-14-6)（BSM-iMagLS 与 SPARO）、[§14.7](#sec-14-7)（BLCMV 与 BMWF-IC）以及 [§14.9](#sec-14-9)～[§14.10](#sec-14-10)（气骨神经融合、混合 ANC+OEC 与助听部署）。
> - **三档参考耗时**：速览 **30 分钟**（听 G11 主听诊台 + 联动 G02 + 抓图 218、图 171～174、图 113～114）｜ 精读 **85 分钟**（打通空间声场编解码与可穿戴助听双支柱推导）｜ 动手 **120 分钟**（运行 `chapter14_exercises` 复算全部 16 题并打开可穿戴交互实验室）。
> - **跨章接力棒**：本章承接[第 5 章 §5.8](05_beamforming.md#sec-5-8) 的球谐指针与[第 13 章](13_distributed-enhancement.md)的跨设备极窄带协同；本章把声场从单路增强推进至**支柱 A**（三维全景声采集、Wigner-D 旋转、IVAS MASA / MPEG-H 编解码与双耳渲染）与**支柱 B**（双耳保线索波束、Corcos 抗风、气骨神经融合、混合 ANC+OEC 与助听低延迟部署）；下一站[第 15 章](15_target-extraction-diarization.md)将结合声纹、近场距离气泡与视觉唇动线索，解决多人重叠场景下的条件目标提取与说话人日志问题。

前面各章大多追求同一条单声道输出：把远处说话人干干净净提成一路音频。一旦走进全景声录制、XR 头显、智能眼镜、真无线（TWS）耳机与双耳助听器，声音不仅要“听得清”，还要**带着完整三维方位感、耳外包围感，且转头时稳稳锁在真实世界里**。与此同时，穿戴硬件的物理条件格外苛刻：机身孔径缩至不足 $2\,\mathrm{cm}$、头颅强散射挡出 $-10$～$-20\,\mathrm{dB}$ 头影区、大风湍流淹没外麦、左右耳跨头射频衰减约 $30\,\mathrm{dB}$，连 $2\,\mathrm{ms}$ 的通透延迟都会在耳道里切出刺耳的“铁桶梳状音”。

本章承接[第 5 章 §5.8](05_beamforming.md#sec-5-8) 指针，集中展开全书**球谐函数与刚性球物理应用**，并以“空间声场采集与双耳渲染”和“可穿戴与助听微阵列”两大支柱贯通从球面采集到端侧部署的完整链路。

| 阅读轨道 | 对应小节 | 本遍学习目标与时间建议 |
|---|---|---|
| **第一轨 · 空间声场支柱（约 45 分钟）** | `§14.1`（G11 主听诊台 + G02 联动）→ `§14.2`（FOA/HOA、AmbiX/FuMa 与 Eigenmike 刚性球）→ `§14.3`（Wigner-D 头追逆旋转与 OLA 平滑）→ `§14.4`（DirAC、3GPP IVAS MASA 与 MPEG-H / MPEG-I）→ `§14.5`～`§14.6`（BRIR、BSM-MagLS/iMagLS 与 WarpNet / SPARO） | 掌握球谐声场表征、标准编解码元数据流与高频幅度最小二乘双耳渲染，消除高频塌陷与头动失稳 |
| **第二轨 · 可穿戴助听支柱（约 40 分钟）** | `§14.7`（BMVDR 秩 1 坍缩、BLCMV 与 BMWF-IC）→ `§14.8`（Corcos 湍流风噪与盲检降级）→ `§14.9`（气骨融合边界、EBEN / TRAMBA / VibOmni 与 OVD）→ `§14.10`（混合 ANC+OEC、非对称 WOLA、Clarity / ECHI 与 `StreamGTCRN`） | 掌握双耳空间线索保持、气骨跨模态神经恢复、微秒级通透红线、2～5 ms 非对称 WOLA 与助听流式部署 |
| **第三轨 · `[★★ 进阶选读]`（首遍可跳过）** | `§14.2`（实复球谐转换与 $N_{\mathrm{sh}}=1,2,4$ 径向均衡表）、`§14.4`（扩散度界与 HOA $\max\text{-}r_E$ 解码）、`§14.6`（MagLS 单调证明与 iMagLS 伪代码）、`§14.7`（BLCMV 拉格朗日闭式） | 深入球谐标准换算、能量矢量解码与联合梯度求解；球坐标亥姆霍兹方程与 Wronskian 长证明链至[数学工具箱 M-16](../deep-dives/math-toolbox.md#card-m16) |

| 核心缩写 / 符号 | 含义与全书 `N1–N10` 统一约定 | 本章角色 |
|---|---|---|
| FOA / HOA（$N_{\mathrm{sh}}$） | 一阶 / 高阶全景声（球谐最高阶统一记作 $N_{\mathrm{sh}}$） | $(N_{\mathrm{sh}}+1)^2$ 路球谐声场通道，标准采用 AmbiX（ACN + SN3D） |
| DirAC / IVAS MASA | 定向音频编码 / 3GPP 5G 元数据辅助空间音频 | 以 1～2 路传输流加方向与扩散度元数据实现 13.2～512 kbps 空间通话 |
| BRIR / BSM-iMagLS / SPARO | 双耳房间冲激响应 / 双耳联合幅度最小二乘 / 神经算子 HRTF 上采样 | 兼顾直达 ITD、耳廓谱凹口、双耳 ILD 精度与全向个性化渲染 |
| BLCMV / BMWF-IC / OVD | 双耳线性约束最小方差 / 相干保持双耳维纳 / 自语音检测 | 打破纯 BMVDR 头中坍缩，防止气骨融合被旁人或咀嚼冲击误触发 |
| ANC / OEC / NFMI / BLE | 主动降噪 / 主动堵耳抵消 / 近场磁感应 / 低功耗蓝牙同步流 | 协调耳道声学闭环、微秒级通透梳状红线与跨头无线低功耗互联 |
| $\mathbf A,\vec v_{\mathrm{p}},\varepsilon_{\mathrm{reg}},\vec v,\mathbf R_{nn}$ | 阵列流形矩阵 $\mathbf A$；质点振速 $\vec v_{\mathrm{p}}$；球阵径向加载 $\varepsilon_{\mathrm{reg}}$；加性底噪 $\vec v$ 与噪声协方差 $\mathbf R_{nn}$ | 严格遵循 `N1–N10`；波数 $\kappa=2\pi f/c$，STFT 索引 `[k,\ell]` |

> **适用范围与复现提示**：本章主听诊台接入**真实物理同步气骨导与低延迟听诊室（G11，5 条 16 kHz 真录 WAV + 5 张时频图）**，同时联动**实测双耳空间线索（G02，SADIE II KU100 HRIR）**与可交互[实时链路与可穿戴通透/头追实验室](../assets/readme/lab/pipeline-lab.html?tab=wearable)（含 48 kHz 真实人声通透梳状滤波演示）；纯 NumPy 求解核位于 `codes/chapters/ch14/`，运行 `.venv/bin/python -m codes.chapters.ch14.chapter14_exercises` 可复算全部 16 道练习。三维 $\mathrm{SO}(3)$ 旋转与球谐/贝塞尔详证见[统一数学工具箱 M-13](../deep-dives/math-toolbox.md#card-m13) 与 [M-16](../deep-dives/math-toolbox.md#card-m16)。

<a name="sec-14-1"></a>

### 14.1 先听 30 秒：从单路增强走向全向空间与随身听觉

#### 首屏听诊钩子：戴上耳机听懂可穿戴三大痛点（G11 导览）

打开任何公式前，先戴上耳机花 30 秒点听本章 **G11 真实物理气骨导与低延迟主听诊台**。这 5 条 16 kHz 实测音频采自 CC BY 4.0 真实同步气骨导数据集 Vibravox 与 EBEN 官方流式 Demo，无人工低通替代，详见[实测音频元数据清单](../assets/real_audio_clinic_v3/MANIFEST.json)：

| 编号与试听样本 | 同步波形与频谱图 | 实测物理参数 | 核心听诊要点 |
|---|---|---|---|
| 1. [Vibravox 真实同步气导参考麦](../assets/real_audio_clinic_v3/audio/g11_vibravox_air_raw.wav) | [时频图](../assets/real_audio_clinic_v3/plots/g11_vibravox_air_raw.webp) | 4.5 s，SRMR `14.01 dB`，RMS `-19.30 dBFS` | 外置气导参考麦带宽完整、齿音清亮，但直接暴露在外部环境与风噪中 |
| 2. [Vibravox 同帧真实骨导传感器](../assets/real_audio_clinic_v3/audio/g11_vibravox_bone_raw.wav) | [时频图](../assets/real_audio_clinic_v3/plots/g11_vibravox_bone_raw.webp) | 2～6 kHz 相对气导 **`-2.97 dB`** | 同一发声时刻的前额骨导加速度计直采：天然抗环境噪，真实颅骨衰减清晰可辨 |
| 3. [盲 Welch RTF 气骨跨模态融合](../assets/real_audio_clinic_v3/audio/g11_blind_crossmodal_fusion.wav) | [时频图](../assets/real_audio_clinic_v3/plots/g11_blind_crossmodal_fusion.webp) | 骨导活跃率 **`0.495`**，交越 **`1400 Hz`** | 零先验传递函数，由真实骨导语音段盲估非参数传函：低频靠骨导抗噪、高频靠气导保齿音 |
| 4. [EBEN 官方流式单骨导带宽扩展](../assets/real_audio_clinic_v3/audio/g11_eben_demo_bwe_out.wav) | [时频图](../assets/real_audio_clinic_v3/plots/g11_eben_demo_bwe_out.webp) | 2～6 kHz 高频能量恢复 **`+23.77 dB`** | 仅凭单路骨导经 PQMF 生成式网络重建清擦音与高频谐波，对比 #3 线性融合边界 |
| 5. [穿戴因果 WOLA 延迟对照（左 4 ms / 右 32 ms）](../assets/real_audio_clinic_v3/audio/g11_wearable_wola_4ms_vs_32ms.wav) | [时频图](../assets/real_audio_clinic_v3/plots/g11_wearable_wola_4ms_vs_32ms.webp) | 左 **`4.0 ms`** 助听红线 vs 右 **`32.0 ms`** | 双耳对比开放耳道声学漏音下的因果帧长红线，直观感受 4 ms 与 32 ms 的实时差异 |

若想同时体验**双耳头中坍缩**与**真实 HRIR 空间外化**，可配合以下两套对照入口：

- **双耳空间线索真测（联动 G02，SADIE II KU100 HRIR × 真人声）**：戴耳机对比[仅 ITD（0.505 ms 右耳领先）](../assets/real_audio_clinic_v3/audio/g02_itd_only.wav)、[仅 ILD（4.43 dB 头影差）](../assets/real_audio_clinic_v3/audio/g02_ild_only.wav)、[ITD+ILD 完整 $60^\circ$ 外化](../assets/real_audio_clinic_v3/audio/g02_synergy_right.wav)与[线索冲突撕裂](../assets/real_audio_clinic_v3/audio/g02_conflict.wav)，亲耳验证双工理论如何支撑 §14.5～§14.6 的 BRIR 与 BSM-iMagLS 设计。
- **单因素受控机制对照（保留原有受控演示，供原理拆解）**：对比[纯 BMVDR 头中坍缩](../assets/real_audio_clinic/audio/g11_bmvdr_collapse.wav)与[混入 $\beta=0.25$ 恢复耳外包围感](../assets/real_audio_clinic/audio/g11_bmvdr_mix_beta025.wav)（§14.7），以及[受控强风外置气导麦](../assets/real_audio_clinic/audio/g11_wind_outer_mic.wav)、[三阶低通受控模拟骨导](../assets/real_audio_clinic/audio/g11_inner_bone_muffled.wav)与[跨模态线性融合](../assets/real_audio_clinic/audio/g11_air_bone_fusion.wav)（§14.9），以及[通透 2.0 ms 延迟](../assets/real_audio_clinic/audio/g11_hearthrough_2ms_comb.wav)与[通透 0.1 ms 超低延迟](../assets/real_audio_clinic/audio/g11_hearthrough_01ms_transparent.wav)（§14.10）；其中三阶低通仅作受控低通机制示意，真实物理骨导听诊一律以上表 Vibravox + EBEN 主听诊台为准。真实 48 kHz 人声在耳道漏声下的连续通透梳状滤波扫频，还可在[实时链路与可穿戴通透/头追实验室](../assets/readme/lab/pipeline-lab.html?tab=wearable)中实时拖动延迟滑块试听。

| 应用形态 | 典型传感器配置 | 期望输出目标 | 核心物理与工程瓶颈 |
|---|---|---|---|
| 紧凑全景声采集 | 正四面体 $4$ 胶囊或 Eigenmike $32/64$ 麦球阵 | 正交球谐通道与 IVAS MASA 参数流 | 高频空间混叠 $\kappa R\approx N_{\mathrm{sh}}$、开球零陷与低频径向噪爆 |
| 智能眼镜 / XR 头显 | 镜框 $4$～$7$ 支非规则微麦 + 6DoF IMU | BSM-iMagLS 双耳匹配或头追渲染流 | 高频相位缠绕致幅值凹坑、头影散射与动作到声音延迟 |
| 双耳助听器协同 | 左右耳挂各 $2$～$3$ 麦 + NFMI / BLE 链路 | 保留双耳线索与包围感的低噪音频 | 纯 BMVDR 头中坍缩、$\le 5\,\mathrm{ms}$ 梳状延迟红线与 $1\text{–}3\,\mathrm{mW}$ 功耗 |
| TWS 通话与通透 | 双气导外麦 + 闭塞内麦 / 骨导 VPU / IMU | 抗风噪自语音上行与自然通透重放 | Corcos 湍流不相干、骨导高频滚降、ANC/OEC 耦合与微秒级梳状滤波 |

<a name="sec-14-2"></a>

### 14.2 球谐声场、一阶 Ambisonics（FOA）与刚性球阵列

> **全书球谐物理应用总览**：本节承接[第 5 章 §5.8](05_beamforming.md#sec-5-8) 指针，统一交付 FOA/HOA 编码、AmbiX 与 FuMa 换算、正四面体与 Lebedev 球阵采样、开球零陷、刚性球散射消零与 Tikhonov 径向均衡；底层球坐标亥姆霍兹方程与 Wronskian 朗斯基证明归档于[统一数学工具箱 M-16](../deep-dives/math-toolbox.md#card-m16)。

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

**30 秒 FOA 叠加指麦口算例（不转硬件，只改权重指向 $45^\circ$）**：设水平面声源幅度 $p=1$，其 FOA 前三路为 $[W,X,Y]=[1,\cos\theta,\sin\theta]$。想合成一支指向 $\theta_0=45^\circ$ 的**虚拟心形麦克风**，只需按权重 $y = 0.5\,W + 0.5\,(\cos 45^\circ X + \sin 45^\circ Y) = 0.5\,W + 0.354\,X + 0.354\,Y$ 线性相加：

- 声源在正对方向 $\theta=+45^\circ$：$y = 0.5 + 0.5(\cos 0^\circ) = \mathbf{1.000}$（满额拾音）；
- 声源在正前方 $\theta=0^\circ$：$y = 0.5 + 0.354 = \mathbf{0.854}$（$-1.4\,\mathrm{dB}$）；
- 声源在背向 $\theta=-135^\circ$：$y = 0.5 + 0.5(\cos 180^\circ) = \mathbf{0.000}$（完美零陷挡住干扰）。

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

但无论开球还是刚性球，高阶模态在低频均按 $(\kappa R)^l$ 滚降（每降一倍频程需 $+6l\,\mathrm{dB}$ 逆增益）。工程上采用带正则参数 $\varepsilon_{\mathrm{reg}}$ 的 **Tikhonov 软限幅径向均衡** $d_l(\kappa R)=b_l^*/(|b_l|^2+\varepsilon_{\mathrm{reg}}^2)$，将单模态最大增益封顶在 $1/(2\varepsilon_{\mathrm{reg}})$（如 $\varepsilon_{\mathrm{reg}}=0.05$ 时封顶 $+20\,\mathrm{dB}$），再按需导出最小相位或短线性相位 FIR 供实时编码器逐帧卷积。

![图171：正四面体一阶 Ambisonics 编码与球面阵列径向均衡机制](../figures/fig171_tetrahedron_foa_open_rigid_eq.png)

读图 171 核对全部细节：(a) 正四面体四顶点与式(14-5) A→B 编码（无额外 `/4`）；(b) 红色虚线开球在 $\kappa R=\pi$ 跌入深零陷，蓝/紫线刚性球彻底消零，绿实线 Tikhonov 均衡（$\varepsilon_{\mathrm{reg}}=0.05$）将低频逆增益稳稳封顶 $+20\,\mathrm{dB}$。

##### AmbiX 与 FuMa 精确换算表、Lebedev 球面求积与 Eigenmike 空间混叠上限

跨工具库拼接全景声流时，**AmbiX（现代主流）**与**FuMa（历史 B-Format）**之间的通道排列、归一化因子与俯仰角定义一旦错位，就会造成声像左右翻转或全向能量偏移 $3.01\,\mathrm{dB}$。四项底层协议差异与一阶精确换算系数对照如下：

| 球谐阶次 $(n, m)$ | 物理空间基 | ACN 下标（AmbiX） | FuMa 下标（上限 3 阶） | SN3D $\to$ N3D 系数 | SN3D $\to$ FuMa (`maxN`) 系数 |
|---|---|---:|---:|---:|---:|
| $(0, 0)$ | 全向声压 $W$ | `0`（$W$） | `0`（`W`） | $1$ | $1/\sqrt{2} \approx 0.7071$ |
| $(1, -1)$ | 左向偶极 $Y$ | `1`（$Y$） | `2`（`Y`） | $\sqrt{3}$ | $1$ |
| $(1, 0)$ | 上向偶极 $Z$ | `2`（$Z$） | `3`（`Z`） | $\sqrt{3}$ | $1$ |
| $(1, +1)$ | 前向偶极 $X$ | `3`（$X$） | `1`（`X`） | $\sqrt{3}$ | $1$ |

工程核对要点有三条：一是 **ACN 编号规则**固定为 $\mathrm{ACN}=n^2+n+m$，而 FuMa 仅定义至 3 阶（共 16 通道），$N_{\mathrm{sh}}\ge 4$ 一律改用 AmbiX；二是 FuMa 的 $W$ 通道自带 $1/\sqrt{2}$（$-3.01\,\mathrm{dB}$）缩放因子，直接喂给 SN3D 解码器会让全向声压偏低并破坏心形零陷；三是 `SOFA` 采用俯仰角 $\phi\in[-90^\circ,90^\circ]$，而部分球谐库（如 `spaudiopy`）接收余纬角 $\vartheta = 90^\circ - \phi\in[0,\pi]$，跨库调用前须先输入轴向单位向量验证符号。

要把球面离散麦克风准确投影为 $N_{\mathrm{sh}}$ 阶球谐系数，球面求积节点须满足离散正交条件 $\sum_{q=1}^{Q} w_q Y_{l,m}(\Omega_q)Y_{l',m'}(\Omega_q)=\delta_{ll'}\delta_{mm'}$。工程上常用**球面 $t$-design**（等权 $w_q=4\pi/Q$，如 $Q=32$ 截角二十面体/十二面体对偶面心）或 **Lebedev 球面求积节点**（按八面体对称分布配非均匀权重 $w_q$，在给定精度 $2N_{\mathrm{sh}}$ 下所需节点数极少），最低阵元数受 $Q\ge (N_{\mathrm{sh}}+1)^2$ 约束。

当声波波长短于相邻胶囊间距时，高阶球谐能量会混叠进低阶通道，实用空间混叠上限遵循经验准则 **$\kappa R \approx N_{\mathrm{sh}}$**，即 $f_{\mathrm{alias}}\approx N_{\mathrm{sh}}c/(2\pi R)$。以商用刚性球阵为例（$R=4.2\,\mathrm{cm},\;c=343\,\mathrm{m/s}$）：**Eigenmike em32**（$Q=32$ 胶囊，支持 $N_{\mathrm{sh}}=4$、25 路 HOA）的空间混叠上限约 **$5.20\,\mathrm{kHz}$**；升级至 **Eigenmike em64**（$Q=64$ 胶囊，支持 $N_{\mathrm{sh}}=6$、49 路 HOA）后，上限推高至约 **$7.80\,\mathrm{kHz}$**，显著扩展了高保真三维声场采集带宽。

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

**高阶 Wigner-D 分块稀疏旋转（ZYZ 欧拉角 / 四元数）与 OLA 平滑防拉链噪**

对于 $N_{\mathrm{sh}}\ge 2$ 的高阶全景声，旋转变换保持各阶球谐子空间封闭，总旋转阵 $\mathbf T_{\mathrm{SH}}(\mathbf q)\in\mathbb{R}^{(N_{\mathrm{sh}}+1)^2\times(N_{\mathrm{sh}}+1)^2}$ 呈严格**分块对角稀疏结构**：第 $n$ 阶子块 $\mathbf D^{(n)}\in\mathbb{R}^{(2n+1)\times(2n+1)}$ 仅在同一阶内线性混合，零阶恒为 $1$，一阶等价于 $\mathrm{SO}(3)$ 矩阵的重排。直接构造任意旋转的三维稠密矩阵开销较高，实时渲染器普遍先将头追 IMU 输出的单位四元数 $\mathbf q$ 转为 **$Z$-$Y$-$Z$ 欧拉角 $(\alpha,\beta,\gamma)$**，将每个阶块进一步拆为三步稀疏乘积：

$$\mathbf D^{(n)}(\alpha,\beta,\gamma)
=\mathbf D_z^{(n)}(\alpha)\,\mathbf D_y^{(n)}(\beta)\,\mathbf D_z^{(n)}(\gamma),\qquad n=1,\ldots,N_{\mathrm{sh}}.$$

其中绕 $z$ 轴的旋转块 $\mathbf D_z^{(n)}(\alpha)$ 仅在相反次号 $(m,-m)$ 间做 $2\times 2$ 平面旋转（仅需计算 $\cos(m\alpha),\sin(m\alpha)$，每阶乘加次数仅为 $O(n)$），而绕 $y$ 轴的旋转块 $\mathbf D_y^{(n)}(\beta)$ 既可用 Ivanic–Ruedenberg 递归由低阶递推，也可再拆为“固定 $90^\circ$ 轴交换 + 绕 $z$ 轴旋转 $\beta$ + 逆交换”。整套分块稀疏旋转的总算力从稠密矩阵的 $O(N_{\mathrm{sh}}^4)$ 降至 **$O(N_{\mathrm{sh}}^3)$**（以 $N_{\mathrm{sh}}=3$ 的 16 路 HOA 为例，单块稀疏化即可节省逾 60% 乘法量）。

**防咔哒与防拉链噪的 OLA 平滑机制**：头追 IMU 刷新率（通常 $50\text{–}200\,\mathrm{Hz}$）与音频块长度（如 $128\text{–}256$ 样本）往往不同步。若在音频块边界硬切换旋转矩阵 $\mathbf T_{\mathrm{SH}}(\mathbf q_{\ell-1}) \to \mathbf T_{\mathrm{SH}}(\mathbf q_\ell)$，快速转头瞬间会在波形接缝处激发高频阶跃（听感呈颗粒状“拉链噪”或咔哒声）。稳健实现采用两级平滑：一是用四元数球面线性插值（SLERP）对齐每个音频帧中心时刻；二是在时域或 STFT 域按半正弦/汉宁重叠相加（OLA）窗口对前后两帧旋转矩阵输出做线性交叉淡变，确保 $48\,\mathrm{kHz}$ 快速转头零突变。

**头部追踪“动作到声音（Motion-to-Sound）”延迟容限与前瞻超调陷阱**：即便逆旋转符号写对，IMU 采样、BLE 回传与音频缓冲累加的总延迟 $\tau_{\mathrm{lag}}$ 若超标，转头时声像仍会发飘拖尾。当佩戴者以常见快转速度 $\dot\theta_{\mathrm{yaw}}=180^\circ/\mathrm{s}$ 扭头时，动态角度滞后为 $\Delta\theta = \dot\theta_{\mathrm{yaw}}\tau_{\mathrm{lag}}$：

- **低延迟链路（$\tau_{\mathrm{lag}} = 20\,\mathrm{ms}$）**：滞后仅 **$3.6^\circ$**，接近人耳动态最小可听角，声像牢牢钉在世界坐标；
- **普通蓝牙高延迟链路（$\tau_{\mathrm{lag}} = 80\,\mathrm{ms}$）**：滞后飙升至 **$14.4^\circ$**，肉耳可明显感到声音“慢半拍追着头跑”；
- **线性前瞻预测的急停反噬**：若用角速度外推 $\hat\tau=65\,\mathrm{ms}$ 强行补偿 $80\,\mathrm{ms}$ 延迟，匀速转头时稳态滞后虽压回 $2.7^\circ$，但在**转头急停瞬间会产生 $\dot\theta_{\mathrm{yaw}}\hat\tau = 11.7^\circ$ 的反向超调甩尾**（详见 [E14-15](#e14-15)）。因此 XR 与空间耳机宜将端到端头追延迟压在 $\lesssim 30\text{–}50\,\mathrm{ms}$，并对预测步长施加加速度自适应阻尼。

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

单列行波对应 $\psi=0$，纯驻波或各向同性扩散场对应 $\psi=1$；直达声叠加不相关扩散场时精确服从 $\psi=1/(1+\mathrm{DDR}_{\mathrm{lin}})$。对于高阶球阵（$N_{\mathrm{sh}}\ge 2$），还可采用基于球谐协方差矩阵特征值均匀度的 **COMEDIE** 估计器（Epain & Jin 2016），缓解一阶声强在双源重叠时的低估。

需要注意**多源失效边界**：单箭头 $\vec I_a$ 面对两列正交同响波会合成 $45^\circ$ 幻象方向（$\Delta\phi=90^\circ$ 时 $\psi=1-1/\sqrt{2}\approx 0.293$），面对两列迎面反向波更会抵消成 $\psi=1$ 纯混响（见图 76 与 [E14-05](#e14-05)）。

![图76：FOA 声强参数化分析：双波干涉、扩散度映射与开球模态边界](../figures/fig76_foa_intensity_diffuseness.png)

**DirAC 直达/弥散双路合成管线与 3GPP IVAS MASA / MPEG-H 3D / MPEG-I 国际标准**

获得每个时频格 $[k,\ell]$ 的波达方向 $\hat{\vec n}_{\mathrm{DOA}}[k,\ell]$ 与扩散度 $\psi[k,\ell]$ 后，DirAC 合成端并不直接回放低空间分辨的原始 FOA，而是把全向参考流按能量守恒拆成**直达定向流**与**去相关弥散流**双路并行渲染：

```text
FOA [W,X,Y,Z] -> [STFT/CLDFB] -+-> 声强分析 -> DOA (θ,φ) + 扩散度 ψ[k,ℓ]
                               |
  +----------------------------+---------------------------------------+
  | 1. 直达路: X_dir = sqrt(1-ψ) W -> VBAP 扬声器 / HRTF 双耳定位      |
  | 2. 弥散路: X_dif = sqrt(ψ) W   -> 全通 / Velvet Noise 去相关滤波   |
  +------------------------+------------------------+------------------+
                           v                        v
                    [空间混音平滑] -> [综合滤波组] -> 扬声器 / 双耳输出
```

这一物理参数化思想已被正式标准化为 5G 沉浸式通话核心标准 **3GPP IVAS（TS 26.253 / TS 26.254 / Rel-19 TS 26.249）** 中的 **MASA（Metadata-Assisted Spatial Audio）** 模式。MASA 抛弃高码率全通道 HOA 传输，改用“1～2 路向下兼容的传统单/立体声传输声道 + 轻量化物理空间元数据”，弹性覆盖 **13.2～512 kbps** 全码率：

1. **精确时频分析网格**：采样率 $f_s=48\,\mathrm{kHz}$、帧长 **$20\,\mathrm{ms}$（960 样本）**；经 **60-bin CLDFB（复低延迟滤波器组）** 分解为 16 时隙 × 60 复频带（每时隙 $1.25\,\mathrm{ms}$、每带 $400\,\mathrm{Hz}$），再按人耳听觉分辨率聚合为 **24 个非均匀 MASA 频带 × 4 子帧（每子帧 $5\,\mathrm{ms}$）**——其中 Band 0～19 每带 $400\,\mathrm{Hz}$ 精细覆盖 $0\text{–}8\,\mathrm{kHz}$，Band 20～23 带宽依次加宽为 $2000/2000/4000/8000\,\mathrm{Hz}$ 覆盖 $8\text{–}24\,\mathrm{kHz}$。
2. **元数据物理要素**：每个时频块提取 1～2 组球面量化方向 $(\theta,\phi)$、直达能量比 $r_{\mathrm{dir}}\in[0,1]$ 与扩散能量比 $r_{\mathrm{diff}}=1-r_{\mathrm{dir}}$（对应 $1-\psi$ 与 $\psi$），以及**扩展相干度（Spread Coherence）**与**环绕相干度（Surround Coherence）**，用以区分点源、宽幅乐器面源与全向漫反射混响。
3. **四套双耳渲染引擎与 Rel-19 分离渲染（Split Rendering）**：TS 26.254 按输入格式精准调度四套引擎——**Parametric Binaural**（MASA 与低码率 SBA，CLDFB 域闭式协方差混音，算力最低）、**FastConv**（中高码率 HOA，合并球谐解码与 HRIR 分块卷积）、**Crend**（全长 BRIR 高真实外化）与 **TD Object Renderer**（时域 B-Spline 分数 ITD 渲染离散对象，零块边界拉链噪）。**Rel-19 TS 26.249 Split Rendering** 进一步将重算力双耳预渲染卸载至手机或边缘端，仅把带姿态校正矩阵的预渲染流发给 AR 眼镜或 TWS，穿戴端结合本地 IMU 执行亚毫秒级轻量微调。

面向广播电视、流媒体与 6DoF 扩展现实，ISO/IEC 则确立了 **MPEG-H 3D Audio（ISO/IEC 23008-3）** 与 **MPEG-I 沉浸式音频（ISO/IEC 23090-4）** 两代标准。MPEG-H 3D Audio 统一融合“声道（Channels）+ 独立对象（Objects）+ 高阶全景声场景（HOA）”，支持听众端交互调节对白增益与多语种切换；MPEG-I 进一步从 3DoF 转向 6DoF 自由漫游，在渲染管线中显式引入几何声学物理引擎：

```text
[多源流: 通道/对象/HOA/MASA] + [6DoF 位姿 (x,y,z,q) 与 3D 场景几何]
  |
  v 1. 解码与元数据分离 (IVAS TS 26.253/254 | MPEG-H | MPEG-I)
  v 2. 几何渲染 (距离衰减 / 多普勒 / 遮挡衍射 / 早期反射与 FDN 混响)
  v 3. 头追逆旋转 R^T + OLA 平滑 + 双耳 HRTF / BSM-iMagLS 匹配
  v 4. 双耳外化输出 [L, R] (或 Rel-19 Split Rendering 端边协同)
```

需要注意两类协议边界：一是 MASA 每格最多表达 2 个独立方向，同一时频格内出现 3 个及以上等能声源时会退化为能量重心折中；二是 MPEG-I 6DoF 的虚实声学融合（AR 房间早期反射与 $T_{60}$ 匹配）高度依赖端侧对真实房间混响的准确估计。

![图258：三维空间音频编解码与双耳渲染闭环：球谐采集、IVAS MASA 与 BSM-iMagLS](../figures/fig258_ivas_masa_dirac_bsm_flow.png)

图 258 串联了刚性球 FOA/HOA 采集、Wigner-D 头追逆旋转、DirAC 与 3GPP IVAS MASA 编码，以及分频段 BSM-iMagLS 双耳渲染的完整闭环。底部的 IMU 头部姿态反馈同步更新球谐旋转与双耳滤波，将总头追延迟压在 $20\,\mathrm{ms}$ 以内。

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

由此串联起**四态双耳空间感演进**（见图 218(c)）：① **单声道/单路波束坍缩**（声音挤在脑门正中）→ ② **干 HRTF / 仅保目标 ITD**（有方向感但干扁贴头）→ ③ **静态 BRIR / 保留双耳混响线索**（真实外化有房间感，但一转头整座房间跟着脑袋一起转）→ ④ **头部追踪逆旋转 $\mathbf R^\top$ + 动态 BRIR**（转头声场纹丝不动锁死物理世界）。

**联动实听（G02，SADIE II KU100 实测 HRIR × 真人声）**：本节双工线索与耳廓谱过滤机制可直接通过实测 KU100 人工头音频验证——[仅 ITD（0.505 ms）](../assets/real_audio_clinic_v3/audio/g02_itd_only.wav)（[时频图](../assets/real_audio_clinic_v3/plots/g02_itd_only.webp)）能把低频基音拉向右侧但音色偏平；[仅 ILD（4.43 dB）](../assets/real_audio_clinic_v3/audio/g02_ild_only.wav)（[时频图](../assets/real_audio_clinic_v3/plots/g02_ild_only.webp)）呈现清晰的对侧高频头影衰减；[ITD+ILD 一致协同（右偏 $60^\circ$）](../assets/real_audio_clinic_v3/audio/g02_synergy_right.wav)（[时频图](../assets/real_audio_clinic_v3/plots/g02_synergy_right.webp)）立显饱满的耳外方位；一旦把 ITD 与 ILD 反向撕裂成[线索冲突](../assets/real_audio_clinic_v3/audio/g02_conflict.wav)（[时频图](../assets/real_audio_clinic_v3/plots/g02_conflict.webp)），声像立刻分裂漂移。工业双耳研发常用的公开 `SOFA` 测量库包括 **SADIE II**（Apache-2.0，KU100 人工头与真人 HRIR/BRIR）、**HUTUBS**（CC BY 4.0，96 主体含三维头模网格与个性化耳廓测量）以及 **SONICOM**（逾 200 名真人 48 kHz 高密度实测）。

#### 2. 头影临界频率与双耳信号匹配（BSM-LS）

把成人头颅近似为半径 **$a \approx 8.75\,\mathrm{cm}$** 的刚性球（与 §14.9 图 113(b) 标注一致），由绕射—头影分界 $\kappa a = 1$ 得头影临界频率 $f_{\mathrm{hs}}=c/(2\pi a)\approx 624\,\mathrm{Hz}$。跨过约 $620\,\mathrm{Hz}$ 后，对侧耳跌入 $-10$～$-20\,\mathrm{dB}$ 高频头影区，智能眼镜框上的 $M$ 支非规则微麦需要直接用实测头部散射流形来拟合双耳鼓膜声压（**BSM**）。

在 $Q$ 个三维方向 $\Omega_1,\ldots,\Omega_Q$ 上，记机身 $M$ 支麦的**阵列流形矩阵为 $\mathbf A\in\mathbb{C}^{M\times Q}$**、目标耳（$e\in\{\mathrm{L},\mathrm{R}\}$）真实 HRTF 向量为 $\vec p_e\in\mathbb{C}^{Q\times 1}$：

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

读图 173 看清为何 BSM-LS 在 $1.5\,\mathrm{kHz}$ 以上会崩盘：(a) 镜框微麦远离耳道口，高频相位随方向急剧缠绕；(b) 若某方向目标在复平面 $-1$ 而低维阵列只能输出正实轴，硬输出正确幅度 $+1$ 的误差平方高达 $|1-(-1)|^2=4$，**BSM-LS 宁可把幅值压成 $0$**（误差降为 $1$），造成高频 $6\text{–}12\,\mathrm{dB}$ 深度凹陷发暗。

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

单调不增的几何原因十分直接：由三角不等式 $\big||z|-m\big|\le |z-m e^{-\mathrm{j}\phi}|$，固定 $\vec w_e$ 将相位对齐当前合成辐角必令复距离缩至最短；固定 $\vec\phi$ 求解带对角加载的二次正规方程必达全局极小，因此每轮迭代目标值严格单调不增。为防止相邻频点相位跳变在 iFFT 回时域时诱发长拖尾前振铃，工程上常先沿频率轴自下而上做**频率递推初始化**（用上一频点权重预测当前相位 $\phi_q[k]=\angle(\vec w_e^H[k-1]\vec a_q[k])$），再执行交替投影。

**极简双麦三方向算例（[E14-06](#e14-06)、[E14-07](#e14-07)）**：取 $\mathbf W_\Omega=\mathbf I_3,\;\varepsilon=0$，三方向幅度目标全为 $1$，仅正横 $0^\circ$ 反相为 $-1$：

$$\mathbf A
=\begin{bmatrix}
1 & 1 & 1\\
\mathrm{j} & 1 & -\mathrm{j}
\end{bmatrix},\qquad
\vec p_e
=\begin{bmatrix}1\\-1\\1\end{bmatrix}.\tag{14-19}$$

BSM-LS 解出 $\vec w_{\mathrm{LS}}=[0.5,-0.5]^\top$，在正横 $0^\circ$ 直接相消挖出**零陷**（幅度 $[0.707,\,0,\,0.707]^\top$，平均幅度误差 $0.391$）。相比之下，BSM-MagLS 从零相位出发仅 $1$ 步就解出 $\vec w_{\mathrm{MagLS}}^{(1)}=[1,0]^\top$，三方向合成幅度全为 $[1,1,1]^\top$，误差降至零。

**BSM-iMagLS（2025）跨频导数与 ILD 联合优化及完整求解伪代码**

独立求解左耳与右耳的常规 BSM-MagLS 仍潜藏两处听觉痛点：其一，在侧面大方位角（如 $\theta=90^\circ$ 对侧耳跌入深头影区），左耳微高 $+2\,\mathrm{dB}$、右耳微低 $-3\,\mathrm{dB}$ 会叠加成 **$+5\,\mathrm{dB}$ 的双耳 ILD 定位偏差**；其二，单纯拟合逐频点幅度容易抹平 $6\text{–}12\,\mathrm{kHz}$ 的精细耳廓谱凹口（仰角与前后定位线索）。

**BSM-iMagLS**（Berebi 等，*IEEE/ACM TASLP* 2025，[arXiv:2501.18227](https://arxiv.org/abs/2501.18227)）将左右耳滤波器 $(\vec w_{\mathrm{L}},\vec w_{\mathrm{R}})$ 纳入同一联合目标函数，同步优化单耳幅度、跨频幅度一阶导数与显式双耳 ILD：

$$\begin{aligned}
J_{\mathrm{iMagLS}}(\vec w_{\mathrm{L}},\vec w_{\mathrm{R}})
&=\sum_{e\in\{\mathrm{L},\mathrm{R}\}}\Bigl\|\mathbf W_\Omega^{1/2}\bigl(|\mathbf A^H\vec w_e|-\vec m_e\bigr)\Bigr\|_2^2
+\alpha_{\mathrm{deriv}}\sum_{e\in\{\mathrm{L},\mathrm{R}\}}\Bigl\|\mathbf W_\Omega^{1/2}\bigl(\partial_f|\mathbf A^H\vec w_e|-\partial_f\vec m_e\bigr)\Bigr\|_2^2\\
&\quad+\alpha_{\mathrm{ILD}}\sum_{q=1}^{Q} w_{\Omega,q}\left|20\log_{10}\frac{|\vec w_{\mathrm{L}}^H\vec a_q|+\delta}{|\vec w_{\mathrm{R}}^H\vec a_q|+\delta}-\mathrm{ILD}_{\mathrm{ref},q}\right|^2
+\varepsilon\bigl(\|\vec w_{\mathrm{L}}\|_2^2+\|\vec w_{\mathrm{R}}\|_2^2\bigr).
\end{aligned}$$

离线设计并在端侧导出为因果短 FIR 查表的完整求解流程如下：

```python
def solve_bsm_imagls(A_all, p_l_all, p_r_all, w_omega, f_cut_idx,
                     alpha_deriv=0.2, alpha_ild=0.5, reg=1e-3, steps=300):
    """离线设计 BSM-iMagLS 滤波器组: A_all [F, M, Q], p_l_all/p_r_all [F, Q]."""
    # 1. 低频 k < f_cut_idx 用 BSM-LS 保 ITD; 高频用频率递推 MagLS 赋平滑初值防前振铃
    w_l, w_r = init_bsm_ls_and_recursive_magls(A_all, p_l_all, p_r_all, w_omega, f_cut_idx, reg)
    # 2. 对高频段 k >= f_cut_idx 执行左右耳联合可微优化 (Adam / L-BFGS)
    for _ in range(steps):
        mag_l = np.abs(np.einsum("fmq,fm->fq", A_all[f_cut_idx:].conj(), w_l[f_cut_idx:]))
        mag_r = np.abs(np.einsum("fmq,fm->fq", A_all[f_cut_idx:].conj(), w_r[f_cut_idx:]))
        ref_l, ref_r = np.abs(p_l_all[f_cut_idx:]), np.abs(p_r_all[f_cut_idx:])
        loss_mag = weighted_mse(mag_l, ref_l, w_omega) + weighted_mse(mag_r, ref_r, w_omega)
        loss_der = (weighted_mse(np.diff(mag_l, axis=0), np.diff(ref_l, axis=0), w_omega)
                    + weighted_mse(np.diff(mag_r, axis=0), np.diff(ref_r, axis=0), w_omega))
        ild_hat = 20.0 * np.log10((mag_l + 1e-6) / (mag_r + 1e-6))
        ild_ref = 20.0 * np.log10((ref_l + 1e-6) / (ref_r + 1e-6))
        loss_ild = weighted_mse(ild_hat, ild_ref, w_omega)
        loss = loss_mag + alpha_deriv * loss_der + alpha_ild * loss_ild + reg * l2_norm(w_l, w_r)
        w_l, w_r = complex_optimizer_step(w_l, w_r, loss)
    # 3. 经跨频相位平滑后 irFFT 截窗导出因果短 FIR 查表部署至眼镜/耳机 DSP
    return freq_to_causal_fir(w_l), freq_to_causal_fir(w_r)
```

工程渲染器普遍采用“低频 BSM-LS 保 ITD + 高频 BSM-MagLS/iMagLS 救耳廓谱与 ILD”的分频拼接；若输入已是球谐流则对应球谐域 **HOA-MagLS**（便于直接配合 Wigner-D 旋转），非规则镜框则采用传声器域 **BSM-iMagLS**。需要注意权重偏置边界：$\alpha_{\mathrm{ILD}}$ 过大虽可压低侧向定位误差，但会牺牲单耳响度平坦度并引入染色。

**神经双耳渲染与 HRTF 个性化前沿：WarpNet、感知隐空间与 SPARO（2021–2026）**

面对动态 6DoF 双耳合成与听者个体耳廓差异，神经渲染沿两条互补路径推进：

1. **端到端时域神经双耳渲染（WarpNet，Richard 等，ICLR 2021 Oral）**：直接对 48 kHz 波形做 $\ell_2$ 回归时，微小相位偏差便会招致高额损失并诱发高频滚降。WarpNet 引入**可微神经时间扭曲（Neural Time Warping）**显式剥离几何传播时延、ITD 与多普勒频移，再交由 3 组 10 层因果扩张卷积（经 7 维三维位姿条件调制）专注学习精细耳廓谱凹口与早期反射，辅以显式相位损失支撑 48 kHz 实时流式合成；其局限在于权重绑定训练人头几何，跨听者迁移仍需个性化 HRTF 支撑。
2. **神经算子 HRTF 上采样与感知隐空间（SPARO & MMDS，2025–2026）**：传统隐式神经场（如 RANF）每查询一个新方向都要重跑一次 MLP，难以支撑快速头动重采样。**SPARO**（Krishnan 等，2026，[arXiv:2610.20400](https://arxiv.org/abs/2610.20400)）用神经算子将稀疏实测方向交叉投影至紧致球面潜在模态，经全局球面自注意力后一次性并行解码全向稠密 HRTF（联合优化对数谱失真 LSD 与 ILD 误差），在 SONICOM 与 HUTUBS 基准上较 RANF 提速 **`15×`～`373×`** 且同步刷新更低 LSD 与 ILD 误差。姊妹工作（Zhang 等，WASPAA 2025，[arXiv:2507.02815](https://arxiv.org/abs/2507.02815)）则在 HRTF 隐空间引入度量多维缩放（MMDS），直接对齐人类听觉定位感知距离而非单纯对数谱均方误差。当稀疏采样严重缺漏正后方或高仰角方向时，外推区 $>8\,\mathrm{kHz}$ 耳廓凹口仍依赖人群统计先验，偶发前后混淆。

![图288：BSM-LS 与 BSM-iMagLS 高频误差对比及 SPARO 神经算子双耳渲染架构](../figures/fig288_bsm_imagls_and_sparo_arch.png)

图 288 总结了高频双耳匹配与 HRTF 上采样的两项前沿进展，基于 Berebi 等（2025，`arXiv:2501.18227`）与 Krishnan 等（2026，`arXiv:2610.20400`）对应论文独立重绘。子图 (a) 显示 BSM-iMagLS 在 $1.5\,\mathrm{kHz}$ 以上同步压低单耳幅度与双耳 ILD 误差；子图 (b) 展示 SPARO 一次并行解码全向稠密 HRTF 的架构。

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

2. **BLCMV（双耳线性约束最小方差）**：面向含少数明确**定向点干扰**（如邻桌大声说话人）的场景，同时对目标施加无失真约束、对第 $i$ 个干扰施加缩放保向约束（压低干扰响度却保留其真实耳外方位），代价是每多锁一个方向就消耗 $1$ 个阵列自由度。
3. **BMWF-IC（相干度约束双耳多通道维纳滤波，Marquardt 等 2015/2018）**：面向漫反射**扩散背景噪声**，直接在多通道维纳代价中加入耳间相干度偏差惩罚（或配合部分噪声估计与谱后置滤波），按频段精细守住耳外包围感。

**BMVDR 秩 1 坍缩严格证明、BLCMV 闭式拉格朗日推导与 BMWF-IC / 神经双耳保线索**

设双耳阵列共 $M$ 支麦，以左参考麦 $r_{\mathrm{L}}$ 归一化目标相对传递函数为 $\vec a_{\mathrm{L}}=\vec a/a_{r_{\mathrm{L}}}$，定义目标耳间传递函数 $\mathrm{ITF}_{\mathrm{tar}}\triangleq a_{r_{\mathrm{R}}}/a_{r_{\mathrm{L}}}$。由式(14-20)可把双耳权重并排写成 $M\times 2$ 矩阵 $\mathbf W_{\mathrm{BMVDR}}=\vec w_{\mathrm{L},\mathrm{BMVDR}}\,[1,\;\mathrm{ITF}_{\mathrm{tar}}^*]$；由于两列严格成标量比例，该矩阵满足 $\operatorname{rank}(\mathbf W_{\mathrm{BMVDR}})=1$。对任意正定噪声协方差 $\mathbf R_{nn}$，双耳残余噪声互谱矩阵为：

$$\mathbf R_{v,\mathrm{out}}
=\mathbf W_{\mathrm{BMVDR}}^H\mathbf R_{nn}\mathbf W_{\mathrm{BMVDR}}
=\bigl(\vec w_{\mathrm{L}}^H\mathbf R_{nn}\vec w_{\mathrm{L}}\bigr)
\begin{bmatrix}1 & \mathrm{ITF}_{\mathrm{tar}}^*\\ \mathrm{ITF}_{\mathrm{tar}} & |\mathrm{ITF}_{\mathrm{tar}}|^2\end{bmatrix}
\implies \mathrm{IC}_{\mathrm{out}}=\frac{\mathrm{ITF}_{\mathrm{tar}}^*}{|\mathrm{ITF}_{\mathrm{tar}}|}.$$

这表明 $|\mathrm{IC}_{\mathrm{out}}|\equiv 1$ 恒成立，且全部背景噪声被迫与目标共享同一耳间传递函数，造成佩戴者丧失过马路辨向与鸡尾酒会双耳去掩蔽能力。

**BLCMV 闭式拉格朗日推导**：当场景含 $K$ 个主方向干扰（左耳归一化 RTF 为 $\vec b_1,\ldots,\vec b_K$，各自真实耳间传递函数为 $\mathrm{ITF}_i$）时，构造约束矩阵 $\mathbf C=[\vec a_{\mathrm{L}},\vec b_1,\ldots,\vec b_K]\in\mathbb{C}^{M\times(K+1)}$。要求输出端严格满足目标无失真且第 $i$ 个干扰按可控比例 $\eta_i\in(0,1)$ 衰减但保持原方位（即 $\vec w_{\mathrm{R}}^H\vec a_{\mathrm{L}}=\mathrm{ITF}_{\mathrm{tar}}$ 与 $\vec w_{\mathrm{R}}^H\vec b_i=\eta_i\mathrm{ITF}_i$，取共轭转置后右耳列对全部 $\mathrm{ITF}$ 取共轭）：

$$\min_{\mathbf W\in\mathbb{C}^{M\times 2}}\ \operatorname{tr}\!\bigl(\mathbf W^H\mathbf R_{nn}\mathbf W\bigr)
\qquad\text{s.t.}\qquad
\mathbf C^H\mathbf W=\mathbf F
=\begin{bmatrix}
1 & \mathrm{ITF}_{\mathrm{tar}}^*\\
\eta_1 & \eta_1\mathrm{ITF}_1^*\\
\vdots & \vdots\\
\eta_K & \eta_K\mathrm{ITF}_K^*
\end{bmatrix}.$$

引入拉格朗日乘子矩阵 $\mathbf\Lambda\in\mathbb{C}^{(K+1)\times 2}$，构造 $\mathcal L(\mathbf W,\mathbf\Lambda)=\operatorname{tr}(\mathbf W^H\mathbf R_{nn}\mathbf W)-\operatorname{tr}(\mathbf\Lambda^H(\mathbf C^H\mathbf W-\mathbf F))-\operatorname{tr}((\mathbf W^H\mathbf C-\mathbf F^H)\mathbf\Lambda)$。令 Wirtinger 梯度 $\nabla_{\mathbf W^*}\mathcal L=\mathbf R_{nn}\mathbf W-\mathbf C\mathbf\Lambda=\mathbf 0$，得 $\mathbf W=\mathbf R_{nn}^{-1}\mathbf C\mathbf\Lambda$；代回约束 $\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C\mathbf\Lambda=\mathbf F$ 消去 $\mathbf\Lambda$，整理得到 **BLCMV 精确闭式解**：

$$\mathbf W_{\mathrm{BLCMV}}=\mathbf R_{nn}^{-1}\mathbf C\bigl(\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C\bigr)^{-1}\mathbf F.$$

执行两项必查校验：一是 $K=0$ 退化极限下 $\mathbf C=\vec a_{\mathrm{L}}$、$\mathbf F=[1,\mathrm{ITF}_{\mathrm{tar}}^*]$，精确退回式(14-20)，且目标输出耳间传函 $(\vec w_{\mathrm{R}}^H\vec a_{\mathrm{L}})/(\vec w_{\mathrm{L}}^H\vec a_{\mathrm{L}})=(\mathrm{ITF}_{\mathrm{tar}}^*)^*=\mathrm{ITF}_{\mathrm{tar}}$ 符号零反转；二是双精度线性求解的约束残差 $\|\mathbf C^H\mathbf W_{\mathrm{BLCMV}}-\mathbf F\|_F$ 实测可达 **`7.85e-17`** 机器精度级。需注意自由度红线 **$M\ge K+2$**：4 麦双耳助听器至多精确锁定 1 目标与 2 个点干扰，约束逼近 $M$ 或强混响（$T_{60}>0.6\,\mathrm{s}$）下干扰偏离秩一模型时，宜叠加对角加载并与 BMWF-IC 协同。

**BMWF-IC 与神经双耳保线索**：面向无明确方位的漫反射背景，BMWF-IC 在双耳多通道维纳代价中显式叠加扩散相干度偏差项：

$$\min_{\vec w_{\mathrm{L}},\vec w_{\mathrm{R}}}\ \mathcal J_{\mathrm{BMWF}}(\vec w_{\mathrm{L}},\vec w_{\mathrm{R}})
+\mu_{\mathrm{IC}}\left|\frac{\vec w_{\mathrm{L}}^H\mathbf R_{nn}\vec w_{\mathrm{R}}}{\sqrt{(\vec w_{\mathrm{L}}^H\mathbf R_{nn}\vec w_{\mathrm{L}})(\vec w_{\mathrm{R}}^H\mathbf R_{nn}\vec w_{\mathrm{R}})}}-\mathrm{IC}_{\mathrm{in}}\right|^2.$$

在因果神经网络双耳增强（如 Clarity 5 ms 助听与 CHiME-9 ECHI 20 ms 眼镜链路）中，若仅最小化左右耳各自 SI-SDR 或复谱损失，网络同样会破坏自然 ILD/ITD 关系。现代双耳神经前端通常采用**对称共享权重的双耳联合输出头**，并在主重构损失中附加显式双耳线索保真项 $\lambda_{\mathrm{ILD}}\mathcal L_{\mathrm{ILD}}+\lambda_{\mathrm{IPD}}\mathcal L_{\mathrm{IPD}}$，在 $5\text{–}20\,\mathrm{ms}$ 因果延迟约束下同时守住降噪增益与空间方位准确度。

![图174：双耳 MVDR 空间坍缩机理与参考混合因子 β 的包围感—降噪权衡](../figures/fig174_binaural_mvdr_collapse_beta.png)

读图 174 核对推荐工作点：在 4 麦 $1.2\,\mathrm{kHz}$ 算例中，取 **$\beta=0.25$** 即可把输出相干度压至 $0.74$、让背景声退回耳外，而单耳 SNR 增益仅付出 $-0.82\,\mathrm{dB}$ 极小代价；在双麦对称算例（$\gamma_{\mathrm{in}}=0.2$，[E14-08](#e14-08)）中解析通式为 $\mathrm{IC}_{\mathrm{out}}(\beta)=\frac{3-2\beta^2}{3+2\beta^2}$；当 $\beta=0.5$ 时，输出 $\mathrm{IC}$ 降至 $0.714$，SNR 增益仍保留 $+1.55\,\mathrm{dB}$。

**真实人声双耳受控机制听诊（请戴耳机）**：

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

户外风噪并非以 $c=343\,\mathrm{m/s}$ 飞驰的远场声波，而是气流掠过耳廓脱落、以 $U_c\approx 2$～$5\,\mathrm{m/s}$ 慢悠悠移动的**局部湍流伪声压脉动**。依据 **Corcos（1964）** 互谱模型，间距 $d$ 两麦上的风噪空间相干度模长按对流波数指数崩塌，与扩散声场 $\operatorname{sinc}$ 核截然相反（[E14-09](#e14-09)）：

$$\begin{aligned}
\gamma_{\mathrm{wind}}(f)
&=\exp\!\left(-\alpha_{\mathrm{long}}\frac{2\pi f d}{U_c}\right),\\
\gamma_{\mathrm{acoustic}}(f)
&=\operatorname{sinc}\!\left(\frac{2fd}{c}\right)
=\frac{\sin(2\pi fd/c)}{2\pi fd/c}.
\end{aligned}\tag{14-23}$$

在耳机 $d=1.5\,\mathrm{cm},U_c=3\,\mathrm{m/s},\alpha_{\mathrm{long}}=0.14$ 下，$250\,\mathrm{Hz}$ 远场声波相干度高达 $0.999$，风噪却跌至 $0.333$，$1\,\mathrm{kHz}$ 更跌至 $0.012$ 近乎互不相关。因此，小孔径超指向差分波束在 $250\,\mathrm{Hz}$ 会先抵消掉 $86\%$ 的目标人声，施加 $+17.3\,\mathrm{dB}$ 低频均衡拉回人声时，反而把互不相关的双麦风噪连同相减翻倍一并**放大逾 $+20.3\,\mathrm{dB}$**。

**完整 Corcos 横纵向衰减、低频跨麦相干风噪检测与单麦降级状态机**

对于二维平放或错位排布的眼镜与耳机微阵列（沿顺风方向间距 $\Delta x$、垂直横风方向间距 $\Delta y$），完整 Corcos 复空间相干函数同时包含**流向衰减**、**更剧烈的横向衰减**（典型 $\alpha_{\mathrm{lat}}\approx 0.7\text{–}1.2 \gg \alpha_{\mathrm{long}}\approx 0.10\text{–}0.16$）以及慢速对流相位滞后：

$$\Gamma_{\mathrm{wind}}(f,\Delta x,\Delta y)
=\exp\!\left(-\alpha_{\mathrm{long}}\frac{2\pi f|\Delta x|}{U_c}
-\alpha_{\mathrm{lat}}\frac{2\pi f|\Delta y|}{U_c}\right)
\exp\!\left(-\mathrm{j}\frac{2\pi f\Delta x}{U_c}\right).$$

这一性质赋予了工程界极可靠的**低频跨麦相干度风噪盲检器**：真实声波在 $100\text{–}500\,\mathrm{Hz}$ 极低频波长超过 $0.68\,\mathrm{m}$，微孔径双麦幅值平方相干度 $\overline{\mathrm{MSC}}_{\mathrm{low}}$ 接近 $1$；一旦起风，局部湍流伪声压令 $\overline{\mathrm{MSC}}_{\mathrm{low}}$ 骤降至 $0.4$ 以下，同时低频能量占比陡升且双麦能量常因迎风/背风面遮挡呈现明显不对称。可穿戴前端据此驱动三态抗风降级状态机（辅以防风网孔增大 Strouhal 特征直径 $f_{\mathrm{St}}=\mathrm{St}\,U/D$）：

```text
[双外麦 100-500 Hz 盲测: 跨麦相干 MSC_low + 低频占比 + 双麦电平差]
  |
  +-- MSC_low >= 0.75 (无风) -> 状态 0: 全带差分 / 自适应双麦波束
  +-- 0.35 <= MSC_low < 0.75 -> 状态 1: 加大对角加载 -> 退化为 DSB
  +-- MSC_low < 0.35 (强风)  -> 状态 2: 关闭差分; 选背风单麦 / 骨导接管
                                        (150-300 ms 滞回防阵风乒乓)
```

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

对角噪声下，输出信干噪比恰等于两通道单路信噪比之和（最大比合并 MRC）。在 $250\,\mathrm{Hz}$ 强风下，取 $H_{\mathrm{occ}}=2.0,\;\sigma_{\mathrm{air}}^2=4.0,\;\sigma_{\mathrm{in}}^2=0.04$，融合器自动把外麦权重压至 $1/401$，输出 SINR 升至 **$+20.01\,\mathrm{dB}$**。到 $4\,\mathrm{kHz}$ 骨导衰减区（$H_{\mathrm{occ}}=0.1,\;\sigma_{\mathrm{air}}^2=0.05$），外麦接管 $80/81\approx 98.8\%$ 目标权重，输出 SINR 稳守 **$+13.06\,\mathrm{dB}$**，避开了单内麦朴素逆均衡把高频底噪放大 $+20\,\mathrm{dB}$ 的问题。

![图78：可穿戴抗风噪与气导/耳内闭塞跨模态 MVDR 自语音融合](../figures/fig78_own_voice_fusion.png)

**真实物理气骨导与 EBEN 官方 Demo 主听诊对照（G11，零人工低通）**：

| 真实物理试听样本 | 传感器与处理路径 | 实测关键指标 | 听诊对比要点 |
|---|---|---|---|
| 1. [Vibravox 同步气导参考](../assets/real_audio_clinic_v3/audio/g11_vibravox_air_raw.wav) | 真实外置气导头戴麦 | SRMR `14.01 dB` | 全带宽清亮自然，无高频滚降，但无物理抗噪屏障 |
| 2. [Vibravox 同步真实骨导](../assets/real_audio_clinic_v3/audio/g11_vibravox_bone_raw.wav) | 同帧前额骨导加速度计 | 2～6 kHz **`-2.97 dB`** | 真实颅骨传导特征：低频饱满抗噪，高频发闷 |
| 3. [盲 Welch RTF 跨模态融合](../assets/real_audio_clinic_v3/audio/g11_blind_crossmodal_fusion.wav) | 零先验非参数传函融合 | 活跃率 **`0.495`**，交越 `1400 Hz` | 无需预先标定 $H_{\mathrm{occ}}$，平滑衔接骨导低频与气导高频 |
| 4. [EBEN 官方流式单骨导 BWE](../assets/real_audio_clinic_v3/audio/g11_eben_demo_bwe_out.wav) | 单骨导 PQMF 生成式扩展 | 2～6 kHz 恢复 **`+23.77 dB`** | 脱离气导也可重构高频齿音，展现非线性带宽扩展上限 |

作为单因素受控机制对照（人工三阶低通模拟骨导低通特性，与上表真实物理采集严格区分）：[受控强风外置气导麦（$-4.00\,\mathrm{dB}$）](../assets/real_audio_clinic/audio/g11_wind_outer_mic.wav) ｜ [受控三阶低通骨导模型（$+26.97\,\mathrm{dB}$）](../assets/real_audio_clinic/audio/g11_inner_bone_muffled.wav) ｜ [受控跨模态线性融合（$+24.59\,\mathrm{dB}$）](../assets/real_audio_clinic/audio/g11_air_bone_fusion.wav)。

**线性融合信息论天花板与神经气骨融合前沿：EBEN、TRAMBA、VibOmni 与 OVD 自语音门控**

由式(14-25)立见线性融合不可逾越的物理边界：在高频段（$f>2\,\mathrm{kHz}$），受颅骨与软组织黏滞阻尼限制，$|H_{\mathrm{occ}}(f)|\to 0$（商业 TWS 内置 IMU 采样率往往仅 $800\text{–}1600\,\mathrm{Hz}$，奈奎斯特频率更是硬截止在 $400\text{–}800\,\mathrm{Hz}$）。一旦外置气导在高频也遭遇强宽带噪声（$\mathrm{SNR}_{\mathrm{air}}\to 0$），则有效信噪比 $\mathrm{SNR}_{\mathrm{eff}}=\mathrm{SNR}_{\mathrm{air}}+\mathrm{SNR}_{\mathrm{bone}}\to 0$，任何线性滤波器都无法凭空恢复清擦音 `/s/,/f/,/sh/`。跨越这一死墙需引入条件生成与跨模态神经架构：

1. **EBEN**——PQMF 多带轻量 U-Net GAN 骨导带宽扩展（Hauret 等，*IEEE/ACM TASLP* 2023，[arXiv:2303.10008](https://arxiv.org/abs/2303.10008)）：先用 $M=4$ 通道伪正交镜像滤波器组（PQMF，4× 降采样）把 $16\,\mathrm{kHz}$ 体传导波形拆为 4 个 $2\,\mathrm{kHz}$ 子带，**直接丢弃纯底噪的高频 3 带，仅把有效低频 $P=1$ 子带送入 4 kHz 帧率轻量因果 U-Net 生成器**，大幅削减端侧算力；训练期采用 3 个高频子带判别器 + 1 个 MelGAN 波形判别器，联合 Hinge 对抗、多层特征匹配与重构损失抑制音素幻觉：

$$\mathcal L_G = -\mathbb E\bigl[D(G(x_{\mathrm{bc}}))\bigr]
+\lambda_{\mathrm{fm}}\sum_{d=1}^{4}\sum_{l=1}^{L_d}\frac{1}{N_{d,l}}\bigl\|D_d^{(l)}(y)-D_d^{(l)}(G(x_{\mathrm{bc}}))\bigr\|_1
+\lambda_{\mathrm{rec}}\mathcal L_{\mathrm{rec}}\bigl(y,G(x_{\mathrm{bc}})\bigr).$$

配套开源数据集 **Vibravox**（Hauret 等，2024，[arXiv:2407.11828](https://arxiv.org/abs/2407.11828)，CC BY 4.0）收录 188 名说话人在 5 种体传导传感器与 3D HOA 噪声下的 48 kHz 同步实录，也是本节 G11 主听诊台的上游物理母带。需注意单骨导生成式扩展存在信息论边界：低频声学近乎等价的清擦音（如 `/s/` 与 `/f/`）存在不可避免的音素歧义，且牙齿咬合冲击易被误扩展为高频爆裂声。

2. **TRAMBA**——Transformer SAFiLM + Mamba 气骨协同增强（Sui 等，2024，[arXiv:2405.01242](https://arxiv.org/abs/2405.01242)）：在 1D 卷积编解码器各级嵌入**纯缩放注意力调制（SAFiLM，仅保留动态尺度 $\gamma$ 而略去偏置以保幅稳态）**，瓶颈改用 $O(T)$ 线性复杂度的选择性状态空间模型 **Mamba** 捕获长程基频谐波与跨模态上下文；先在大规模气导退化语料上预训练，再用少量真实骨导/IMU 语料微调。在 ABCS 与 Vibravox 基准上，TRAMBA 模型体积 **`< 20 MB`**、推理最高提速 **`465×`**，PESQ 最高提升 `+7.3%`、STOI 提升 `+1.8%`。
3. **VibOmni**——商业 TWS 耳机 IMU 骨振与气导跨模态融合（He 等，*IEEE TMC* 2026，[arXiv:2512.02515](https://arxiv.org/abs/2512.02515)）：直面商用耳机内置低采 IMU（$800\text{–}1600\,\mathrm{Hz}$）与佩戴松紧漂移痛点，以双支路因果编码器分别提取 16 kHz 气导复谱与对齐骨振低频特征，再经跨模态门控注意力在瓶颈动态分配权重——强噪与竞争人声段由骨振锁定抗噪基音掩膜，清亮高频段由气导补全清擦音。实测实现最高 **`+21%` PESQ**、**`+26%` SNR/SI-SDR**、约 **`40%` WER 相对下降**，移动端推理延迟较重型前代方案降低 **`31×`**（对照纯气导双耳协作方案 ClearBuds，[arXiv:2206.13611](https://arxiv.org/abs/2206.13611)，其无线双耳同步误差 $<64\,\mu\mathrm{s}$、手机端推理 $21.4\,\mathrm{ms}$）。
4. **OVD（自语音检测）防风噪与旁人误触发机制**：气骨融合仅对**佩戴者本人发声**成立；若旁人近距离开口而系统误启骨导主导，旁人语音会被抑制而出现断续，反之若跑步脚步或牙齿咀嚼产生低频机械冲击触发纯能量 VPU-VAD，则会误开噪声门放进满屏风声。量产 TWS 普遍将骨导低频谐波周期性检验（区分声带基频谐波与非周期性咀嚼冲击）、气骨低频互相关门限与耳内扬声器在线密封校准联动，构成稳健 OVD 闭环。

| 方案路线 | 物理信息来源 | 极端全带强噪表现 | 典型端侧开销与代表模型 | 核心失效边界 |
|---|---|---|---|---|
| 线性跨模态 MVDR / MMSE | 当前帧气导 + 骨导物理加权 | 低频极强；高频受式(14-25)上限锁死 | 极低（$<10\,\mathrm{kB}$ SRAM） | 依赖 $H_{\mathrm{occ}}$ 在线跟踪与精准 OVD |
| 单骨导神经 BWE | 低频体传导 + 语言音素先验 | 可脱离气导恢复清亮全带听感 | PQMF 4× 降采样轻量 U-Net（EBEN） | 清擦音 `/s/` 与 `/f/` 信息论歧义与咬合爆音 |
| 气骨双支路神经融合 | 气导高频真线索 + 骨振低频抗噪锚 | 综合最优（兼顾高可懂与低幻觉） | `< 20 MB` / 延迟降 `31×`（TRAMBA / VibOmni） | 佩戴极松或强运动冲击时须降权骨振支路 |

![图289：三代气骨导融合语音增强架构演进：EBEN、TRAMBA 与 VibOmni](../figures/fig289_eben_tramba_vibomni_arch.png)

图 289 梳理了气骨导融合语音增强的三代架构演进，基于 Hauret 等（2023）、Sui 等（2024）与 He 等（2025）对应论文独立重绘。三代方案依次从 PQMF 单骨导扩展、SAFiLM 与 Mamba 状态空间建模，演进至结合商用 TWS 低采 IMU 与 OVD 门控的双支路自适应融合。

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

延迟 $\tau_{\mathrm{proc}}=2.0\,\mathrm{ms}$ 在 $250\,\mathrm{Hz}$ 起每隔 $500\,\mathrm{Hz}$ 切出 $9$ 道深谷（铁桶音），$\tau_{\mathrm{proc}}<0.5\,\mathrm{ms}$ 方能把首凹口推过 $1\,\mathrm{kHz}$ 核心元音区，进一步压至 $\tau_{\mathrm{proc}}\le 100\,\mu\mathrm{s}$ 则可将首凹口推至 $5\,\mathrm{kHz}$ 以上（见图 79、受控通透听诊对照，以及[可穿戴通透/头追实验室](../assets/readme/lab/pipeline-lab.html?tab=wearable)中的 48 kHz 真实人声交互梳状滤波演示）。

**混合 ANC（FF+FB FxLMS）+ 主动堵耳抵消（OEC）+ 超低延迟通透完整硬件信号流**：真实入耳耳机与助听器并非把 ANC、OEC 与通透各自独立运行，而是在同一颗物理隔离的高速超低延迟协处理器（采样率常达 $96\text{–}768\,\mathrm{kHz}$）上协调四条耦合闭环：

```text
外界噪 x(n) -> [初级路径 P(z) + 漏声 H_leak(z)] -------------------+
  |                                                                v (+)
  +-> [前馈麦 FF] -+-> FF FxLMS W_ff(z) (宽带降噪) --+      [鼓膜 e(n)]
  |                +-> 通透均衡 H_ht(z) (<0.5 ms)  --+           |
  |                                                  v (+)       v
  |  [自语音骨导] -> [闭塞 100-800 Hz] -> [受话器 S(z)] <-- [内麦 FB]
  |                                                  ^           |
  |  [播放/助听] -> [次级抵消 S_hat(z)] -------------+- FB FxLMS + OEC
  +------------------- (OVD 自语音期冻结 FxLMS; 开放助听加 AFC 防啸叫)
```

该硬件拓扑揭示四条设计要点：一是**前馈 FF** 借外麦提前感知外界宽带噪声，经次级路径滤波参考 `FxLMS` 在鼓膜处生成反相抵消波；二是**反馈 FB** 借耳内误差麦在低频执行闭环抑制，并自然延伸为**主动堵耳抵消（OEC，Liebich & Vary 2022）**，专门压制 $100\text{–}800\,\mathrm{Hz}$ 自身语音堵塞闷响；三是回放音乐或通透信号前须经预辨识的次级路径模型 $\hat S(z)$ 从误差麦中预先扣除，防止反馈环路把有用音乐或通透声当噪声抵消；四是开放耳道助听器在高增益下须串联**自适应声反馈消除（AFC）**抑制啸叫，并在 OVD 检测到自语音时及时限制 `FxLMS` 步长防发散。

![图259：可穿戴耳机三大声学回路硬件集成框图：混合 ANC、主动堵耳抵消 OEC 与超低延迟通透](../figures/fig259_hybrid_anc_oec_hearthrough_flow.png)

图 259 展示了入耳耳机在 $96\text{–}768\,\mathrm{kHz}$ 专用低延迟协处理器上集成混合 ANC、主动堵耳抵消（OEC）与超低延迟通透模式的硬件闭环。耳道残余声压 $e(n)$ 持续驱动反馈与 OEC 自适应更新，同时在内麦端经 $\hat S(z)$ 预先抵消播放音乐以防误消有用信号。

**2～5 ms 超低延迟非对称 WOLA（助听器核心破局）**：常规对称汉宁窗要在 $16\,\mathrm{kHz}$ 维持 $62.5\,\mathrm{Hz}$ 频率分辨率，须取 $N=256$（算法延迟 $16\,\mathrm{ms}$），直接击穿助听器 $5\,\mathrm{ms}$ 延迟红线。商用助听器 ASIC 广泛采用**长分析窗 + 短尾部非对称综合窗**（Mauler & Martin 2007）：保持 $N=256$ 长分析窗 $w_{\mathrm{a}}[n]$ 换取窄频带分辨，同时取仅覆盖尾部 $M_{\mathrm{s}}=2H$ 个最新样本的短窗 $g[m]=\sin^2(\pi m/M_{\mathrm{s}})$（满足 $H$ 移位精确重建），反解对偶综合窗 $w_{\mathrm{s}}[n]$：

$$w_{\mathrm{s}}[n]=
\begin{cases}
0, & 0 \le n < N - M_{\mathrm{s}},\\
\dfrac{g[n-(N-M_{\mathrm{s}})]}{w_{\mathrm{a}}[n]}, & N - M_{\mathrm{s}} \le n < N,
\end{cases}\tag{14-28}$$

因 $w_{\mathrm{a}}[n]w_{\mathrm{s}}[n]\equiv g[n-(N-M_{\mathrm{s}})]$，在帧移 $H=M_{\mathrm{s}}/2$ 下严格满足无失真 COLA 条件，而总算法延迟由 $N/f_s$ 骤降至尾部支撑长度：

$$T_{\mathrm{WOLA,asym}}=\frac{M_{\mathrm{s}}}{f_s}.\tag{14-29}$$

取 $f_s=16\,\mathrm{kHz},H=32,M_{\mathrm{s}}=64$ 时，$T_{\mathrm{WOLA,asym}}=4.0\,\mathrm{ms}$（若取 $H=16,M_{\mathrm{s}}=32$ 则仅 $2.0\,\mathrm{ms}$），既守住助听红线又保住 $62.5\,\mathrm{Hz}$ 频率分辨率。戴上耳机回听主听诊台第 5 轨[因果 WOLA 延迟对照（左 4.0 ms / 右 32.0 ms）](../assets/real_audio_clinic_v3/audio/g11_wearable_wola_4ms_vs_32ms.wav)（[时频图](../assets/real_audio_clinic_v3/plots/g11_wearable_wola_4ms_vs_32ms.webp)），即可直观体会开放耳道下的帧长延迟边界；上行通话分帧 WOLA 在 $16\,\mathrm{kHz},N=256,H=128$ 下保存 $3$ 麦 `complex64` 协方差仅占 $9.3\,\mathrm{kB}$ 片上 SRAM（[E14-12](#e14-12)）。

**真实人声通透模式受控机制对照**：

| 真实人声试听样本 | 通透路径延迟 | 梳状陷波特征 | 听感要点 |
|---|---|---|---|
| 1. [通透模式 2.0 ms 延迟](../assets/real_audio_clinic/audio/g11_hearthrough_2ms_comb.wav) | $2.0\,\mathrm{ms}$ | 首凹口 $250\,\mathrm{Hz}$，每隔 $500\,\mathrm{Hz}$ 深陷 | 明显空洞金属铁桶声 |
| 2. [通透模式 0.1 ms 超低延迟](../assets/real_audio_clinic/audio/g11_hearthrough_01ms_transparent.wav) | $0.1\,\mathrm{ms}$ | 首凹口推至 $5000\,\mathrm{Hz}$ | 语音频带内通透自然，铁桶味消失 |

![图79：TWS 通透模式（Hear-Through）处理延迟与耳道漏声梳状滤波效应](../figures/fig79_hear_through_comb.png)

#### 2. 无线耳塞左右耳极窄带跨头互联：NFMI vs 2.4 GHz 与 BLE LE Audio

要把左右两只无线耳塞或双耳助听器联成 §14.7 的 4 麦双耳阵列，最大的物理拦路虎正是佩戴者自己的脑袋——**人体头颅含水量约 $70\%$，对 $2.4\,\mathrm{GHz}$ 电磁波形成高达 $20$～$35\,\mathrm{dB}$ 的穿头吸收衰减**。由此分化出三类耳间互联与主机上行链路：

| 无线链路形态 | 载频与穿头物理特性 | 净带宽与有效距离 | 双耳前端架构影响 |
|---|---|---|---|
| **NFMI（近场磁感应）**（双耳助听器主力） | $10$～$13\,\mathrm{MHz}$ 非辐射近场磁耦合，**穿透人体几乎无衰减**，微瓦级功耗 | 极窄带（约数十～数百 $\mathrm{kbit/s}$），距离 $<20\,\mathrm{cm}$ | 无法回传全通道原始波形，正契合[第 13 章](13_distributed-enhancement.md)单路压缩流或仅传低速协方差/控制参数 |
| **耳间 2.4 GHz 私有射频 / 蓝牙镜像**（TWS 耳机） | $2.4\,\mathrm{GHz}$ 沿头表绕射传播，易受手掌遮挡与人体运动致突发丢包 | 数百 $\mathrm{kbit/s}$～数 $\mathrm{Mbit/s}$ | 须控制射频占空比保续航，跨耳相干波束需配合硬截止回退与 SRO 同步 |
| **主机上行：经典 HFP vs BLE LE Audio（CIS/BIS）** | 经典 HFP（`mSBC`/`LC3-SWB`）仅**单声道上行**；LE Audio `CIS` 支持每路 $80\,\mathrm{kbit/s}$（$48\,\mathrm{kHz}$ LC3）双向立体声 | 主机距耳机数米，端到端时延需实机测量 | 经典 HFP 迫使耳机片上先坍缩为单声道；LE Audio 与 Auracast 为双耳独立空间上行与无障碍广播打开通道 |

##### 国际可穿戴与助听基准及 `StreamGTCRN` 端侧流式部署

将可穿戴与助听算法推向量产，离不开公开基准的严苛延迟红线与真实人耳声学差异检验：

| 国际基准 / 数据库 | 硬件阵型与声学场景 | 因果延迟与功耗红线 | 核心指标与里程碑结论 |
|---|---|---|---|
| **Denk Hearpiece**（Zenodo [3733190](https://doi.org/10.5281/zenodo.3733190)，CC BY-SA 4.0） | 25 名真人 + KEMAR 4 麦开放/闭塞耳道传函与 87 方向 HRTF | 开放耳道通气孔漏声 $<5\,\mathrm{ms}$ 梳状边界 | 量化个体耳道几何与通气孔低通漏声差异，是开放式助听与通透建模基石 |
| **EasyCom**（[arXiv:2107.04174](https://arxiv.org/abs/2107.04174)） | AR 眼镜 6 麦（镜框 4 + 双耳 2）嘈杂餐厅自然对话 | 实时头动、低 SNR 多人交谈 | 建立第一视角音视频+头姿语料，凸显快速转头下固定波束失锁难题 |
| **SPEAR**（[官方挑战赛页](https://imperialcollegelondon.github.io/spear-challenge/)） | 6 麦头戴眼镜实测多方向 `Device_ATFs` 与动态多说话人 | 在线低延迟头动追踪与增强 | 推动子空间混合波束与抗头动自适应双耳增强评估（[arXiv:2303.08967](https://arxiv.org/abs/2303.08967)） |
| **Clarity CEC1–3**（[官方门户](https://claritychallenge.org/)） | 6 麦双耳 BTE 助听器（左 3 + 右 3）+ 2～3 干扰源 + 头动 | **严格 $\le 5\,\mathrm{ms}$ 因果算法延迟**（1～3 mW 助听目标） | 锚定听障感知 **HASPI v2** / **HASQI v2**；CEC2 冠军 WavLab E009（[arXiv:2302.07928](https://arxiv.org/abs/2302.07928)，4 ms 窗 / 2 ms 移因果 MC TF-GridNet）将 NAL-R 基线 HASPI 约 `0.25` 推至 **`0.85`～`0.96`** 区间 |
| **CHiME-9 ECHI**（[arXiv:2609.26306](https://arxiv.org/abs/2609.26306)） | 真实嘈杂餐厅 4 人自然对话（约 29 h）：7 麦 Aria 智能眼镜 + 4 麦双耳助听器 | **严格 $\le 20\,\mathrm{ms}$ 因果算法延迟** | 联合考核 STOI、PESQ、DNSMOS、HASPI 与人工听测，直面真实佩戴运动与多麦辅听落地 |

在 `Clarity` 的 $4\,\mathrm{ms}$ 超短窗下，频率分辨率会从常规 $31.25\,\mathrm{Hz}$ 退化至 $250\,\mathrm{Hz}$，迫使算法高度依赖多麦空间线索与严格因果循环状态；而要在手机伴侣芯片或穿戴 DSP 上稳定运行轻量神经前端，**显式流式缓存张量契约**决定了部署成败。以超轻量级端侧基线 **`StreamGTCRN`**（Rong 等，ICASSP 2024，[arXiv:2308.15165](https://arxiv.org/abs/2308.15165)）为例，模型仅含 `48.2K` 参数与 `33 MMAC/s` 计算量，采用 512 点 FFT、256 点帧移与 33 维 ERB 子带压缩；其单帧前向接口 `forward(spec, conv_cache, tra_cache, inter_cache)` 要求外部运行时持久维护并回传三组跨帧状态张量，总片上状态仅 **`70.5 KiB`**：

| 流式缓存张量 | 固定形状（批大小 $B=1$） | 内部切片归属与端侧部署边界 |
|---|---|---|
| `conv_cache` | `(2, B, 16, 16, 33)` | 轴 0 为 `[encoder, decoder]`；时间历史长 $16=8(k_T-1)$，按扩张率 $d_T\in\{1,2,5\}$ 切分为 `:2`、`2:6`、`6:16` 三段因果卷积缓冲 |
| `tra_cache` | `(2, 3, 1, B, 16)` | 轴 0 为 `[encoder, decoder]`，轴 1 对应 3 个 `StreamTRA` 时间循环注意力模块的单层 GRU 隐状态 |
| `inter_cache` | `(2, 1, B*33, 16)` | 两级 `DPGRNN` 在 33 个 ERB 子带沿时间轴并行保留的跨帧 GRU 隐状态 |

移植至嵌入式 NPU 或 C/ONNX 运行时前，建议执行三项闭环验证：一是固定随机输入逐帧对比离线 `GTCRN` 与逐帧 `StreamGTCRN` 的最大逐点误差（确保严格因果零泄漏）；二是单独测试静音重置与丢包清零缓存路径防止隐状态漂移；三是把该轻量神经后置核与前级 BLCMV / 气骨融合作异构协同，在算力、延迟与空间保真之间取得均衡。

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

以下原始文献、标准规范与实测数据集支撑本章的球谐表示、参数化声强编码、双耳匹配优化、神经双耳渲染与可穿戴助听前端推导：

- Gerzon, M. A.，*Periphony: With-Height Sound Reproduction*，*Journal of the Audio Engineering Society (JAES)* 21(1)，1973，第 2～10 页（[AES E-Library](https://www.aes.org/publications/elibrary-page/?id=2012)）：奠定一阶 Ambisonics（$W, X, Y, Z$）与正四面体球面采集几何基础。
- Nachbar, C.、Zotter, F.、Deleflie, E. 与 Sontacchi, A.，*AmbiX — A Suggested Ambisonics Format*，Ambisonics Symposium 2011：定义现代通用的 ACN 通道编号、SN3D 施密特半归一化约定与旋转变换接口。
- Rafaely, B.，*Fundamentals of Spherical Array Processing*，Springer（第 1 版 2015；第 2 版 2019，第 2～4 章，[DOI](https://doi.org/10.1007/978-3-319-99561-8)）；以及 Zotter, F. 与 Frank, M.，*Ambisonics: A Practical 3D Audio Theory for Recording, Studio Production, Sound Reinforcement, and Virtual Reality*，Springer，2019（[DOI](https://doi.org/10.1007/978-3-030-17207-7)）：系统推导开球与刚性球径向模态权重 $b_l(\kappa R)$、高阶旋转与三维全景声编解码理论。
- Pulkki, V.，*Spatial Sound Reproduction with Directional Audio Coding*，*JAES* 55(6)，2007，第 503～516 页（[AES E-Library](https://www.aes.org/publications/elibrary-page/?id=14170)）；以及 Epain, N. 与 Jin, C. T.，*Spherical Harmonic Signal Covariance and Sound Field Diffuseness*，*IEEE/ACM Transactions on Audio, Speech, and Language Processing* 24(10)，2016，第 1796～1807 页（[DOI](https://doi.org/10.1109/TASLP.2016.2585862)）：前者建立基于有功声强与扩散度 $\psi$ 的 DirAC 参数化框架，后者提出高阶球谐协方差特征值扩散度估计（COMEDIE）。
- 3GPP，*TS 26.253 / TS 26.254 / Rel-19 TS 26.249: Codec for Immersive Voice and Audio Services (IVAS) & Split Rendering*，2024–2026；ISO/IEC，*ISO/IEC 23008-3: MPEG-H 3D Audio* 与 *ISO/IEC 23090-4:2025: MPEG-I Immersive Audio*，2025–2026：分别确立 5G 实时 MASA 空间通话、通道/对象/HOA 混合广播与含遮挡衍射的 6DoF 沉浸声标准。
- Schörkhuber, C.、Zaunschirm, M. 与 Höldrich, R.，*Binaural Rendering of Ambisonic Signals via Magnitude Least Squares*，DAGA 2018，第 339～342 页。式(12)给出低频复数拟合与高频幅度拟合，式(13)～(15)给出相邻频点的整体相位对齐。[作者稿](https://pub.dega-akustik.de/DAGA_2018/data/articles/000301.pdf)
- Madmoni, L.、Donley, J.、Tourbabin, V. 与 Rafaely, B.，*Beamforming-Based Binaural Reproduction by Matching of Binaural Signals*，AES AVAR，2020；Madmoni, L.、Ben-Hur, Z.、Donley, J.、Tourbabin, V. 与 Rafaely, B.，*Design and Analysis of Binaural Signal Matching with Arbitrary Microphone Arrays and Listener Head Rotations*，*EURASIP Journal on Audio, Speech, and Music Processing* 2025:11，2025（[DOI](https://doi.org/10.1186/s13636-025-00402-9)）；以及 Berebi, O. 等，*BSM-iMagLS: Binaural Signal Matching with Joint Magnitude, Spectral-Derivative, and ILD Optimization*，*IEEE/ACM TASLP* 2025（[arXiv:2501.18227](https://arxiv.org/abs/2501.18227)）：建立从 BSM-LS、高频 BSM-MagLS 到左右耳联合 BSM-iMagLS 的完整设计体系。
- Richard, A. 等，*Neural Synthesis of Binaural Speech From Mono Audio (WarpNet)*，ICLR 2021 Oral；Zhang, Y. 等，*Towards Perception-Informed Latent HRTF Representations*，WASPAA 2025（[arXiv:2507.02815](https://arxiv.org/abs/2507.02815)）；以及 Krishnan, M. 等，*SPARO: HRTF Upsampling and Personalization via Neural Operators*，2026（[arXiv:2610.20400](https://arxiv.org/abs/2610.20400)）：覆盖可微神经时间扭曲双耳合成、感知隐空间对齐与神经算子高速全向 HRTF 个性化。
- Armstrong, C. 等，*SADIE II Database*（[DOI](https://doi.org/10.5281/zenodo.12542676)，Apache-2.0）；Brinkmann, F. 等，*The HUTUBS HRTF Database*（[DOI](https://doi.org/10.14279/depositonce-8487)，CC BY 4.0）；Donley, J. 等，*EasyCom: An Augmented Reality Dataset*，2021（[arXiv:2107.04174](https://arxiv.org/abs/2107.04174)）；Engel, J. 等，*Project Aria*，2023（[arXiv:2308.13561](https://arxiv.org/abs/2308.13561)）；SPEAR 挑战赛与头戴混合波束（[官方挑战赛页](https://imperialcollegelondon.github.io/spear-challenge/)；Hafezi, S. 等，ICASSP 2023，[arXiv:2303.08967](https://arxiv.org/abs/2303.08967)）；以及 Corey, R. M. 与 Singer, A. C.，*Motion-Tolerant Beamforming with Deformable Microphone Arrays*，IEEE WASPAA 2019（[DOI](https://doi.org/10.1109/WASPAA.2019.8937147)）：建立权威双耳测量库与第一视角智能眼镜空间音频基准。
- Marquardt, D.、Hohmann, V. 与 Doclo, S.，*Interaural Coherence Preservation in Multi-Channel Wiener Filtering-Based Noise Reduction for Binaural Hearing Aids*，*IEEE/ACM Transactions on Audio, Speech, and Language Processing* 23(12)，2015，第 2162～2176 页（[DOI](https://doi.org/10.1109/TASLP.2015.2471096)）；以及 Marquardt, D. 与 Doclo, S.，*Interaural Coherence Preservation for Binaural Noise Reduction Using Partial Noise Estimation and Spectral Postfiltering*，*IEEE/ACM TASLP* 26(7)，2018，第 1261～1274 页（[DOI](https://doi.org/10.1109/TASLP.2018.2823081)）：系统分析单目标双耳维纳与 MVDR 滤波的背景噪声耳间相干度坍缩，并建立 BMWF-IC 与部分噪声估计框架。
- Corcos, G. M.，*The Structure of the Turbulent Pressure Field in Boundary-Layer Flows*，*Journal of Fluid Mechanics* 18(3)，1964，第 353～378 页（[DOI](https://doi.org/10.1017/S002211206400026X)）：建立式(14-23)边界层湍流壁面脉动压力的流向与横向指数互谱衰减模型。
- Tagliasacchi, M. 等，*SEANet: A Multi-Modal Speech Enhancement Network*，Interspeech 2020（[DOI](https://doi.org/10.21437/Interspeech.2020-1563)）；Hauret, J.、Joubaud, T.、Zimpfer, V. 与 Bavu, É.，*Configurable EBEN: Extreme Bandwidth Extension Network to Enhance Body-Conducted Speech Capture*，*IEEE/ACM TASLP* 31，2023，第 3499～3512 页（[DOI](https://doi.org/10.1109/TASLP.2023.3313433)，[arXiv:2303.10008](https://arxiv.org/abs/2303.10008)，[官方 Demo](https://jhauret.github.io/eben/)）；Hauret, J. 等，*Vibravox: A Dataset of French Speech Captured with Body-Conduction Audio Sensors*，2024（[arXiv:2407.11828](https://arxiv.org/abs/2407.11828)，[Hugging Face 数据集](https://huggingface.co/datasets/Cnam-LMSSC/vibravox)）；Sui, Y. 等，*TRAMBA: A Hybrid Transformer and Mamba Architecture for Practical Audio and Bone Conduction Speech Super Resolution and Enhancement*，2024（[arXiv:2405.01242](https://arxiv.org/abs/2405.01242)）；He, L. 等，*VibOmni: Towards Scalable Bone-conduction Speech Enhancement on Earables*，*IEEE TMC* 2026（[arXiv:2512.02515](https://arxiv.org/abs/2512.02515)）；以及 Chatterjee, I. 等，*ClearBuds: Wireless Binaural Earbuds for Learning-Based Speech Enhancement*，ACM MobiSys 2022（[arXiv:2206.13611](https://arxiv.org/abs/2206.13611)）：展示从真实同步气骨导语料到轻量级神经带宽扩展与商用 TWS 跨模态增强的演进路线。
- Liebich, S. 与 Vary, P.，*Occlusion Effect Cancellation in Headphones and Hearing Devices—The Sister of Active Noise Cancellation*，*IEEE/ACM Transactions on Audio, Speech, and Language Processing* 30，2022，第 35～48 页（[DOI](https://doi.org/10.1109/TASLP.2021.3130966)；及 Liebich 等，ICASSP 2018）：系统分析封闭耳道闭塞效应机理及主动闭塞消除（OEC）与 ANC 的闭环控制耦合。
- Stone, M. A. 与 Moore, B. C. J.，*Tolerable Hearing Aid Delays. I.*，*Ear and Hearing* 20(3)，1999，第 182～192 页（[DOI](https://doi.org/10.1097/00003446-199906000-00002)）；Denk, F. 等，*Adapting Hearing Devices to the Individual Ear Acoustics*，*Trends in Hearing* 22，2018（[DOI](https://doi.org/10.1177/2331216518779313)）；Denk, F. 与 Kollmeier, B.，*The Hearpiece Database*，Zenodo（[DOI](https://doi.org/10.5281/zenodo.3733190)，CC BY-SA 4.0）；以及 Denk, F.、Ohlmann, K. 与 Kollmeier, B.，*Detection Mechanisms for Processing Delays in Simulated Vented Hearing Devices*，*JASA Express Letters* 1(1)，014402，2021（[DOI](https://doi.org/10.1121/10.0003064)）：定量研究开放式耳戴设备的处理延迟、漏声梳状滤波与个体耳道声学差异。
- Clarity Challenge（[官方门户](https://claritychallenge.org/)）；Cornell, S. 等，*Multi-Channel Target Speaker Extraction with Refinement: The WavLab Submission to the Second Clarity Enhancement Challenge*，2023（[arXiv:2302.07928](https://arxiv.org/abs/2302.07928)）；CHiME-9 Task 2 ECHI，*Enhancing Conversations to Address Hearing Impairment*，2026（[arXiv:2609.26306](https://arxiv.org/abs/2609.26306)）；以及 Rong, X. 等，*GTCRN: A Speech Enhancement Model Requiring Ultralow Computational Resources*，ICASSP 2024（[arXiv:2308.15165](https://arxiv.org/abs/2308.15165)）：锚定医疗助听 5 ms 红线、真实餐厅多麦辅听 20 ms 红线与超轻量级端侧流式缓存部署范式。
- Zotter, F. 与 Frank, M.，*All-Round Ambisonic Panning and Decoding*，*JAES* 60(10)，2012，第 807～820 页（[AES E-Library](https://www.aes.org/publications/elibrary-page/?id=16554)）：提出面向不规则扬声器布局的 AllRAD 解码架构，并系统导出二维环阵与三维球面阵的能量矢量最优阶次权重 $\max\text{-}r_E$ 闭式根与双频带解码准则。
- Audio Engineering Society，*AES69-2022: AES Standard for File Exchange — Spatial Acoustic Data File Format (SOFA 2.1)*，2022（[AES Standards](https://www.aes.org/publications/standards/preview.cfm?ID=99)）：规范头相关冲激响应（`SimpleFreeFieldHRIR`）的球面与笛卡尔坐标体系、听者姿态三轴与双耳接收点元数据规范。

> **章尾接力棒**：完成三维全景声场与可穿戴微阵列后，面对声纹注册、同向近远场分离与多人抢话会议转写，请继续阅读收官专题[第 15 章：条件目标提取、多通道日志与远场多模态前端](15_target-extraction-diarization.md)。

---

> 📄 本篇信息：配图 11 张 ｜ [回首页](00_overview.md)
