🌐 **简体中文** ｜ [English](../chapters_en/15_target-extraction-diarization.md)

> **第 15 章 · 扩展专题Ⅳ（条件目标提取与多通道日志）** ｜ [导读首页](00_overview.md) ｜ 上一篇：[第 14 章](14_spatial-wearable-arrays.md) ｜ 下一篇：[附录 A](16_appendix-symbols-math.md) ｜ 按需速查：[附录 A 符号表](16_appendix-symbols-math.md#sec-16-1) · [统一数学工具箱](../deep-dives/math-toolbox.md#card-m17)

---

## 第 15 章：条件目标提取、多通道日志与远场多模态前端

> **章首导航**
> - **按基础直跳分流**：**初次接触目标说话人提取与多人日志的读者**先花 30 秒听完 §15.1 的 G12 两组真实对话对比，再沿第一轨顺读 `§15.1`～`§15.6` 与 `§15.8`（标 `[★★ 进阶选读]` 的小节首遍可跳过）；**熟悉盲源分离与神经前端的工程师**可直跳 [§15.2](#sec-15-2)（双态能量地板损失与静音塌缩）、[§15.3](#sec-15-3)（近场距离气泡与 `toy12`）、[§15.5](#sec-15-5)（空谱 TS-VAD + 排他 GSS）及 [§15.7](#sec-15-7)（级联 vs SOT vs DiCoW 会议转写实测）。
> - **三档参考耗时**：速览 **20 分钟**（听 G12 听诊室 + 抓图 115、图 219、三线索收官总表与排障表）｜ 精读 **60 分钟**（完成 3D 声纹门控、距离气泡 $[1,-2,1]$、DER 下界与视听滞后推导）｜ 动手 **100 分钟**（跑通 `toy12` 故障注入并运行 `chapter15_exercises` 复算全部 15 题）。
> - **跨章接力棒**：本章承接[第 8 章](08_speech-separation.md)的盲源分离与[第 14 章](14_spatial-wearable-arrays.md)的可穿戴微阵列；本章打通声纹、近场距离气泡、唇动 ROI 三类目标线索与多人会议日志—波束—转写全闭环；读完四篇扩展专题后，可继续翻阅[附录 A](16_appendix-symbols-math.md)统一符号与数值速查卡、[附录 B](17_appendix-guide.md)排障手册及[附录 C](18_appendix-advanced-math.md)高阶数学急救卡。

[第 8 章](08_speech-separation.md)的盲源分离试图把混合录音拆成 $K$ 条匿名音轨，但在真实产品里往往面临两种更具体的诉求：要么**只认准一个目标**（比如唤醒手表的主人、面前半米内的谈话对象），目标闭嘴时必须彻底安静；要么在**人数未知、抢话不断的多人会议室**里精确回答“谁在什么时间开口说话”（说话人日志），再驱动多麦波束或大模型全员转写。本章用一条清晰主线贯通这两大前沿范式：**先打通条件目标提取（TSE）的声纹单位球几何、特征调制、双态损失/静音塌缩权衡与空间距离气泡线索，再破译说话人日志四步流水线、多标签 TS-VAD + GSS 协同闭环与视觉唇动 ROI 多模态前端，最后落脚会议转写架构与排障清单。**

| 阅读轨道 | 对应小节 | 本遍学习目标与时间建议 |
|---|---|---|
| **第一轨 · 核心主干（约 60 分钟）** | `§15.1`（先听 G12 听诊导览）→ `§15.2`（3D 声纹单位球、FiLM/交叉注意力、双态损失与静音塌缩）→ `§15.3`（空间距离气泡与微玩具 `toy12`）→ `§15.4`～`§15.5`（日志四步流水线、DER 下界、TS-VAD 与 GSS）→ `§15.6`（唇动 ROI、滞后与遮挡回退、三线索总表）→ `§15.8` | 亲耳听出目标沉默串音与视听滞后吃字，打通声纹/距离/视觉三大目标线索与多人会议日志—波束闭环，跑通 `toy12` 故障注入实验 |
| **第二轨 · `[★★ 进阶选读]`（首遍可跳过）** | `§15.2`（声纹骨干与角度网络谱系）、`§15.3`（小孔径 WNG $d^4$ 红线与二抽头因果 FIR）、`§15.4`（EEND-PIT/EDA 与流式神经日志）、`§15.5`（GSS 静默底噪扣除详证）、`§15.7`（级联 vs SOT vs DiCoW 实测与 `cpWER` 账本） | 深入理解小孔径正则权衡、动态吸引子停机机制、Souden MVDR 静默扣除代数及会议评测指标口径 |

| 核心缩写 / 符号 | 含义与全书 `N1–N10` 统一约定 | 本章角色 |
|---|---|---|
| TSE / FiLM / AF | 目标说话人提取 / 特征级线性调制 / 空间角度特征 | 依据注册声纹、角度、距离或唇动线索仅提取唯一目标语音 |
| SI-SDR / Silent Collapse | 尺度不变信号失真比 / 静音塌缩 | 发声段保真尺度与沉默段门控过严误杀目标的双向权衡 |
| DER / EEND-EDA | 说话人日志误差率 / 编码器—解码器动态吸引子 | 拆分漏检/虚警/混淆三项，并突破单标签与固定槽位人数上限 |
| TS-VAD / GSS / SOT / DiCoW | 目标说话人活动检测 / 导引源分离 / 序列化输出 / 日志条件 Whisper | 串联多标签活动估计、空间协方差波束与端到端会议转写 |
| $\vec x[k,\ell],\vec v,\mathbf R_{vv},\mathbf R_{nn},r_F$ | STFT 观测（频点 $k$、帧 $\ell$）；加性底噪；静默底噪与总干扰协方差；夫琅禾费边界 $r_F=2D^2/\lambda$ | 严格遵循 `N1–N10`，避免说话人号 $s/c$ 与频点 $k$ 撞车 |

> **适用范围与复现提示**：本章配套两组 **16 kHz 真实中文对话听诊室（G12 第 1～2 组）**与一键可运行的近场气泡/3D 声纹微玩具（`.venv/bin/python micro_toys/toy12_spatial_tse_bubble.py`）；纯 NumPy 算法核与 15 道练习位于 `codes/chapters/ch15/`，运行 `.venv/bin/python -m codes.chapters.ch15.chapter15_exercises` 可一键复算。AMI 远场实测与 NOTSOFAR-1 复评分明细归档于[分离与目标提取源码手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#target-extraction-diarization)。

<a name="sec-15-1"></a>

### 15.1 先听 30 秒：从盲分离走向线索驱动与多人日志

#### 首屏听诊钩子：听懂目标提取最痛的两类失效（G12 导览）

进入公式前，先花 30 秒点听本章 **G12 真实中文对话听诊室**的两组对比。两组音频均为 $16\,\mathrm{kHz}$、$4.0\,\mathrm{s}$ 同组共增益导出，前 $1.5\,\mathrm{s}$ 只有干扰男声，$1.5\,\mathrm{s}$ 起目标女声开口：

- **典型失效 1（目标沉默期漏出旁人）**：对比[双人原始混合](../assets/real_audio_clinic/audio/g12_mix_target_silent_1p5s.wav)、[纯 SI-SDR 病态输出（前 1.5 s 串台 $-33.5\,\mathrm{dBFS}$）](../assets/real_audio_clinic/audio/g12_tse_pure_sisdr_leak.wav)与[双态能量地板 TSE（前 1.5 s 静谧 $-71.1\,\mathrm{dBFS}$）](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav)——不加沉默保护，目标没开口时提取器照样把旁人声音放进来！
- **典型失效 2（摄像头滞后 160 ms 切掉词首辅音）**：对比[零滞后干净提取](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav)与[视觉唇动滞后 160 ms（词首能量暴跌 $-21.9\,\mathrm{dB}$）](../assets/real_audio_clinic/audio/g12_av_lag_160ms_clipped.wav)——相机晚到几帧，刚开口的第一个字头就被“闭嘴旧画面”硬生生切掉！

**目标说话人提取（TSE）**绕开了盲分离的槽位翻转、未知人数与多余算力开销：给定一条先验线索 $\mathcal C$（注册声纹、空间角度锥、近场距离气泡、视觉唇动或语义类别），只提取与 $\mathcal C$ 匹配的唯一目标语音，目标沉默时老实静音。图 115 一次画清“单目标条件提取”与“多人会议三大转写范式”的全景地图。

![图115：条件目标提取（TSE）与多说话人会议前端架构对比](../figures/fig115_tse_multitalker_architectures.png)

读图 115 抓住两大架构主线：(a) **线索条件提取**用 FiLM（$\vec\gamma(\vec e)\odot\mathbf H+\vec\beta(\vec e)$）按多模态线索 $\vec e$ 调制声学特征 $\mathbf H$，并由**目标存在门控 $g_{\mathrm{act}}$** 同时融合声学特征 $\mathbf H$ 与线索 $\vec e$，在目标缺席时把输出置零防串台；(b) **多人会议三大范式**依次为可解释的级联链路（`TS-VAD → GSS → ASR`）、端到端串行输出（`SOT`）及日志帧级门控大模型（`DiCoW`）。

<a name="sec-15-2"></a>

### 15.2 声纹单位球几何、条件调制与双态损失（静音塌缩权衡）

#### 1. 入门基石 ①：声纹嵌入 3D 单位球余弦相似度几何

声纹编码器（如 x-vector、ECAPA-TDNN、ReDimNet 或 WavLM 基座）到底把一段 3 秒注册语音变成了什么？从几何上看，它把任意长度的语音压缩并归一化到**高维单位球面上的一个方向向量** $\vec e$（$\|\vec e\|_2 = 1$）：音量大小与录音长短都被归一抹平，**唯一承载身份的是两根向量之间的夹角余弦 $\cos(\vec e_a,\vec e_b)=\vec e_a^\top\vec e_b\in[-1,1]$**！同一个人不同句子的向量在球面上紧紧聚成一小团（典型 $\cos\approx 0.85$），不同说话人的向量则张开大夹角（$\cos\approx 0.1$，直观画面见后文 §15.4 **图 219(a)**）。

**30 秒 3D 单位球声纹门控口算例**（与 §15.3 微玩具 `toy12` 精确同步）：设注册声纹在 $+x$ 轴 $\vec e_{\mathrm{enroll}}=[1,\,0,\,0]^\top$，当前目标说话人帧嵌入略带偏移 $\vec e_{\mathrm{tar}}=[0.96,\,0.28,\,0]^\top$（满足 $0.96^2+0.28^2=1$），正交干扰人嵌入 $\vec e_{\mathrm{int}}=[0,\,0.8,\,0.6]^\top$（$0.8^2+0.6^2=1$）。

口算内积得 $\cos_t = 0.96$、$\cos_i = 0.00$。送入 Sigmoid 门控 $g = \sigma\bigl(12(\cos - 0.5)\bigr)$：目标放行 $g_t = \sigma(+5.52) = \mathbf{0.996}$，干扰关门 $g_i = \sigma(-6.0) = \mathbf{0.0025}$，两路门控抑噪比达 **$+52.1\,\mathrm{dB}$**。

#### 2. 线索如何调制主干网络：Concat、FiLM 与 Cross-Attention

拿到静态声纹向量 $\vec e\in\mathbb{R}^D$ 或时变唇动序列 $\mathbf E_{\mathrm{lip}}\in\mathbb{R}^{D\times T_{\mathrm{v}}}$ 后，如何指挥主干特征图 $\mathbf H\in\mathbb{R}^{C\times T}$ 挑选通道？好比操作一台调音台（见图 175）：

- **通道拼接（Concat）**：$\mathbf Z_{\mathrm{cat}}=\mathbf W_H\mathbf H+\mathbf W_e\vec e\vec 1_T^\top+\vec b$，单层只是加固定偏置，无法直接推拉每条通道的音量推子；
- **FiLM 仿射调制（Perez 等 2018；SpeakerBeam）**：最适配静态声纹/固定方向锥——先生成逐通道缩放与偏置向量，再按 Hadamard 积 $\odot$ 像电动推子般放大目标通道、拉低干扰通道（动态范围鲁棒性见 [E15-15](#e15-15)）：

$$\begin{aligned}
\vec\gamma&=\mathbf W_\gamma\vec e+\vec b_\gamma,\qquad
\vec\beta=\mathbf W_\beta\vec e+\vec b_\beta,
\end{aligned}\tag{15-1}$$

$$\begin{gathered}
Z_{c,t}=\gamma_c H_{c,t}+\beta_c,\qquad
\mathbf Z=\vec\gamma\odot\mathbf H+\vec\beta.
\end{gathered}\tag{15-2}$$

- **交叉注意力（Cross-Attention）**：原生适配时变唇动或免池化注册（如 USEF-TSE），逐帧软对齐音频查询 $\mathbf Q=\mathbf W_Q\mathbf H$ 与线索键/值 $\mathbf K,\mathbf V$；在线因果推理须在 softmax 前把未来帧打分置 $-\infty$ 而非 $0$，开销为 $\mathcal O(TT_{\mathrm{v}})$：

$$\mathbf Z_{\mathrm{attn}}=\mathbf H
+\mathbf V\,\operatorname{softmax}\!\left(
\frac{\mathbf K^\top\mathbf Q}{\sqrt{d_k}}\right).\tag{15-3}$$

![图175：条件目标提取的三种特征注入机制：维度流与调制直觉对比](../figures/fig175_tse_concat_film_crossattn.png)

面对未注册陌生人时，多麦前端还可按实测麦间相位差与目标理论相位差的余弦均值构造**空间角度特征（AF）**（纯相位单对麦存在“低频波长太大糊成一片、高频超半波长空间混叠”的两端局限）。声纹骨干从早期帧均值 d-vector、统计池化 x-vector、通道注意力 ECAPA-TDNN / ReDimNet 一路演进到含重叠预训练的自监督 WavLM；下表汇总近年六类代表 TSE 架构的演进与选型落位：

| 代表架构 | 目标线索与输入 | 核心机制 | 典型适用场景 |
|---|---|---|---|
| **Cone of Silence** / **ReZero** | 方位角窗 / 自定义 3D 空间盒 | 二分角窗或 3D 区域查询 | 未注册陌生人的纯空间提取与开放工位拾音 |
| **Semantic Hearing** | 双耳音频 + 文本/事件类别 | 约 $6.6\,\mathrm{ms}$ 低延迟因果保双耳线索 | 耳机/眼镜按需听觉场景过滤 |
| **SpatialNet** | 多通道复 STFT 谱 | 窄带与跨带交替多通道空间注意力 | 强混响多麦联合分离、降噪与去混响 |
| **USEF-TSE** / **pBSRNN** | 混合谱 + 原始注册 / 声纹嵌入 | 帧级交叉注意力免池化 / 分带循环网络 | 破解短注册失配与端侧低算力流式推理 |

#### 3. 双态能量地板损失与“静音塌缩（Silent Collapse）”双向权衡

长对话切片里目标经常全程沉默（$\vec s_{\mathrm{ref}}=\vec 0$）。回顾[第 8 章 §8.5](08_speech-separation.md#sec-8-5) 的尺度不变信号失真比（SI-SDR）：

$$\begin{aligned}
\alpha&=\frac{\hat{\vec s}^\top\vec s_{\mathrm{ref}}}{\|\vec s_{\mathrm{ref}}\|_2^2},\qquad
\vec s_{\mathrm{proj}}=\alpha\vec s_{\mathrm{ref}},\qquad
\vec e_{\mathrm{noise}}=\hat{\vec s}-\vec s_{\mathrm{proj}},
\end{aligned}\tag{15-4}$$

$$\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}})
=10\log_{10}\!\left(\frac{\|\vec s_{\mathrm{proj}}\|_2^2}{\|\vec e_{\mathrm{noise}}\|_2^2}\right).\tag{15-5}$$

一旦 $\vec s_{\mathrm{ref}}=\vec 0$，投影轴本身消失，式(15-4) 发生 $0/0$ 奇异爆 `NaN`，且尺度不变性无法把干扰压向静音。为此引入以参考能量门限 $\varepsilon_s$ 切换的**双态损失函数**，其中混合能量地板取 $E_{\mathrm{floor}}=\tau_{\mathrm{floor}}\|\vec x\|_2^2$，常设 $\tau_{\mathrm{floor}}=10^{-3}$ 即 $-30\,\mathrm{dB}$（[E15-01](#e15-01)）：

$$\mathcal L_{\mathrm{dual}}=
\begin{cases}
-\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}}),
& \|\vec s_{\mathrm{ref}}\|_2^2>\varepsilon_s,\\
10\log_{10}\!\left(1+\dfrac{\|\hat{\vec s}\|_2^2}{E_{\mathrm{floor}}}\right),
& \|\vec s_{\mathrm{ref}}\|_2^2\le\varepsilon_s,
\end{cases}\tag{15-6}$$

$$\mathcal L_{\mathrm{absent}}(\hat{\vec s},\vec x)
=10\log_{10}\!\left(1+\frac{\|\hat{\vec s}\|_2^2}{\tau_{\mathrm{floor}}\|\vec x\|_2^2}\right)\ge 0.\tag{15-7}$$

括号内的“$1+$”保证 $\hat{\vec s}=\vec 0$ 时损失稳落 $0\,\mathrm{dB}$ 且梯度范数全局有界 $\le\frac{10}{\ln 10\sqrt{E_{\mathrm{floor}}}}$，彻底防梯度爆炸；$E_{\mathrm{floor}}$ 随输入响度缩放，充当相对安全气囊。

**必须警惕“静音塌缩（Silent Collapse）”双向权衡**（见 §15.4 图 219(a) 底部框）：工程中目标存在门控与沉默态损失是一把双刃剑——**阈值过严或沉默样本/惩罚权重过大时，模型会学会“遇到拿不准就一律输出静音”的偷懒捷径（静音塌缩）**，导致目标感冒变声、轻声应答或强混响起音被直接误杀吞字；反之**阈值过松或缺沉默保护**，则会像下方 G12 第 1 组纯 SI-SDR 那样在沉默期漏出清晰干扰人声。同时，双槽前端还需用**零重叠旁路门限**（常取 $\eta_{\mathrm{dB}}=-18\,\mathrm{dB}$，[E15-02](#e15-02)）防止单人清擦音被误切分到次槽：

$$\begin{gathered}
R_{21,\mathrm{dB}}=10\log_{10}\!\left(\frac{\|\vec y_2\|_2^2}{\|\vec y_1\|_2^2}\right),\qquad
\vec y_{\mathrm{out}}=\begin{cases}
\vec y_1+\vec y_2, & R_{21,\mathrm{dB}}<\eta_{\mathrm{dB}},\\
\vec y_1, & R_{21,\mathrm{dB}}\ge\eta_{\mathrm{dB}}.
\end{cases}
\end{gathered}\tag{15-8}$$

**真实人声条件提取听诊室（G12 第 1 组：前 $1.5\,\mathrm{s}$ 目标沉默防漏）**：

| 真实人声试听样本 | 提取策略 | 前 $1.5\,\mathrm{s}$ 沉默段 RMS | 听感要点 |
|---|---|---:|---|
| 1. [双人混合原始输入](../assets/real_audio_clinic/audio/g12_mix_target_silent_1p5s.wav) | 原始混合（前 $1.5\,\mathrm{s}$ 仅干扰男声） | **$-17.08\,\mathrm{dBFS}$** | 前段只有男声，$1.5\,\mathrm{s}$ 起目标女声重叠加入 |
| 2. [含沉默地板双态 TSE](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav) | 启用式(15-6) 双态能量地板损失 | **$-71.06\,\mathrm{dBFS}$** | 前 $1.5\,\mathrm{s}$ 静谧无串音，$1.5\,\mathrm{s}$ 准时完整放出女声 |
| 3. [纯 SI-SDR 病态输出](../assets/real_audio_clinic/audio/g12_tse_pure_sisdr_leak.wav) | 仅用尺度不变 SI-SDR 训练 | **$-33.45\,\mathrm{dBFS}$** | 前 $1.5\,\mathrm{s}$ 沉默段明显漏出干扰男声残余串台 |

![图80：条件目标说话人提取的特征调制、沉默态损失与单人旁路保护](../figures/fig80_tse_conditioning_modes.png)

<a name="sec-15-3"></a>

### 15.3 空间距离线索：近场球面波夫琅禾费边界、距离气泡与微玩具 `toy12`

如果干扰者恰好站在目标正后方同一直线（同为正横 $\theta=0^\circ$），远场角度波束彻底失灵；若目标又未注册声纹，能否单靠**距离远近**把近处说话人从同向远端干扰中抠出来？答案是利用近场球面波前曲率构筑**声学距离气泡（Sound Bubble）**——与 §15.2 声纹线索、§15.6 视觉线索并列为单目标条件提取的三大物理线索。

#### 1. 球面波二次曲率与夫琅禾费边界（Fraunhofer Boundary）

对称均匀线阵（阵元坐标 $(x_m,0)$，总孔径 $D=\max x_m - \min x_m$）接收位于 $(r\sin\theta,r\cos\theta)$ 的点源，精确距与二阶展开程差为：

$$\begin{aligned}
r_m(r,\theta)&=\sqrt{r^2+x_m^2-2rx_m\sin\theta},
\end{aligned}\tag{15-9}$$

$$\begin{aligned}
r_m(r,\theta)-r
&=-x_m\sin\theta+\frac{x_m^2\cos^2\theta}{2r}+\mathcal O\!\left(\frac{|x_m|^3}{r^2}\right).
\end{aligned}\tag{15-10}$$

在正横 $\theta=0^\circ$ 时，线性角程差为零，二次曲率程差 $+\frac{x_m^2}{2r}$ 恰好最大！由此写出纯相位曲率与含球面扩散衰减两套导向矢量（[E15-04](#e15-04)），以及阵列边缘程差为 $\lambda/16$（相位差 $\pi/8$）对应的**夫琅禾费边界（Fraunhofer Boundary）$r_F$**：

$$\begin{aligned}
\bigl[\vec a_{\mathrm{ph}}(r,\theta)\bigr]_m&=\exp\bigl(-\mathrm{j}\kappa\,[r_m(r,\theta)-r]\bigr),\qquad
\bigl[\vec a_{\mathrm{att}}(r,\theta)\bigr]_m=\frac{r}{r_m(r,\theta)}\,\exp\bigl(-\mathrm{j}\kappa\,[r_m(r,\theta)-r]\bigr),
\end{aligned}\tag{15-11}$$

$$r_F=\frac{2D^2}{\lambda}=\frac{2D^2 f}{c}.\tag{15-12}$$

#### 2. 三麦 $[1,-2,1]$ 二阶差分距离气泡与 $d^4$ 白噪声红线

取三支对称麦 $(-d,0,+d)$，正横声源外侧额外程差与滞后相位为：

$$\begin{aligned}
\Delta r(r)&=\sqrt{r^2+d^2}-r,\qquad
\phi(r)=-\kappa\,\Delta r(r)<0.
\end{aligned}\tag{15-13}$$

令近场目标 $\vec a_1=[e^{\mathrm{j}\phi_1},1,e^{\mathrm{j}\phi_1}]^\top$ 无失真通过、同向远场平面波 $\vec a_\infty=[1,1,1]^\top$ 精确归零（双约束 LCMV，见图 126(a)）：

$$\begin{gathered}
\min_{\vec w\in\mathbb{C}^3}\;\|\vec w\|_2^2,\qquad
\text{s.t.}\quad\vec w^H\vec a_1=1,\quad\vec w^H\vec a_\infty=0,
\end{gathered}\tag{15-14}$$

解出正比于二阶空间中心差分 $[1,-2,1]^\top$ 的闭式权重、径向响应与白噪声增益（[E15-03](#e15-03)）：

$$\vec w_{\mathrm{bubble}}
=\frac{1}{2\bigl(e^{-\mathrm{j}\phi_1}-1\bigr)}
\begin{bmatrix}1\\-2\\1\end{bmatrix},\tag{15-15}$$

$$|B(r,0^\circ)|^2=\frac{\sin^2\!\bigl(\phi(r)/2\bigr)}{\sin^2(\phi_1/2)},\tag{15-16}$$

$$\mathrm{WNG}=\frac{1}{\|\vec w_{\mathrm{bubble}}\|_2^2}
=\frac{8}{3}\sin^2\!\left(\frac{\phi_1}{2}\right).\tag{15-17}$$

![图126：近场球面波前曲率、二阶空间差分与声学距离气泡边界几何](../figures/fig126_nearfield_distance_bubble_geometry.png)

读图 126 看清物理边界：(a) 远场平面波 $[1,1,1]^\top$ 经 $[1,-2,1]$ 精确归零，弯曲近场波留出非零曲率响应；(b) **夫琅禾费边界 $r_F=2D^2/\lambda$** 划定了曲率明显区——孔径缩为 $1/5$ 时 $r_F$ 缩小 $25$ 倍，且 $|\phi_1|\ll 1$ 时 $\mathrm{WNG}\approx\frac{2}{3}\phi_1^2\propto d^4$ 按孔径**四次方**下降。

以 $f=3430\,\mathrm{Hz}, r_1=0.4\,\mathrm{m}, r_2=4.0\,\mathrm{m}$ 为例：桌面阵 $d=10\,\mathrm{cm}$（$r_F=0.80\,\mathrm{m}$）对同向 $4\,\mathrm{m}$ 干扰抑低 **$19.65\,\mathrm{dB}$** 且 $\mathrm{WNG}=-4.21\,\mathrm{dB}$；缩到耳柄 $d=2\,\mathrm{cm}$（$r_F=3.2\,\mathrm{cm}$）时 $\mathrm{WNG}$ 降至 **$-31.82\,\mathrm{dB}$**，须在约束 Gram 阵加阻尼 $\delta\mathbf I_2$ 软化约束（[E15-05](#e15-05)）：

$$\vec w_{\mathrm{reg}}=\mathbf C\bigl(\mathbf C^H\mathbf C+\delta\mathbf I_2\bigr)^{-1}\vec f.\tag{15-18}$$

将单频复权重转成因果实滤波输出（通道零基下标 $m\in\{0,1,2\}$，在全频带保留正横平面波零陷，[E15-12](#e15-12)）：

$$\begin{aligned}
h_m[1]&=\frac{\operatorname{Im}(w_m)}{\sin\Omega_{\mathrm{tar}}},\qquad
h_m[0]=\operatorname{Re}(w_m)-h_m[1]\cos\Omega_{\mathrm{tar}},
\end{aligned}\tag{15-19}$$

$$y[n]=\sum_{m=0}^{M-1}\bigl(h_m[0]\,x_m[n]+h_m[1]\,x_m[n-1]\bigr).\tag{15-20}$$

![图81：近场球面波距离气泡的径向抑制与小孔径底噪边界](../figures/fig81_nearfield_distance_bubble.png)

> **动手做故障注入（微玩具 `toy12`）**：立即运行仓库内置微玩具，亲眼观察同向 $0^\circ$ 近人（$0.35\,\mathrm{m}$）与远人（$5.0\,\mathrm{m}$）的距离气泡，以及 3D 声纹单位球门控如何联手工作，并故意注入两种故障：
> ```bash
> .venv/bin/python micro_toys/toy12_spatial_tse_bubble.py                        # 基线: 气泡 SIR=+48.0 dB, 声纹门比=+52.1 dB
> .venv/bin/python micro_toys/toy12_spatial_tse_bubble.py --break farfield_model # 故障1: 换远场平面波 -> SIR 跌至 -1.3 dB
> .venv/bin/python micro_toys/toy12_spatial_tse_bubble.py --break wrong_embedding # 故障2: 拿错注册声纹 -> 门比倒挂 -29.1 dB
> ```

**12 行纯 NumPy 核心微代码（近场距离气泡 + 3D 声纹单位球门控）**：

```python
import numpy as np

def nearfield_sv(r, mic_x, f=2000.0, c=343.0):
    d = np.sqrt(r**2 + mic_x**2)
    a = (r / d) * np.exp(-1j * 2 * np.pi * f * (d - r) / c)
    return a / np.linalg.norm(a)

mic_x = np.array([-0.16, -0.08, 0.0, 0.08, 0.16])                   # 5 麦 32 cm 线阵
a_near, a_far = nearfield_sv(0.35, mic_x), nearfield_sv(5.0, mic_x) # 同向 0° 近/远球面导向
R = np.outer(a_far, a_far.conj()) + 1e-3 * np.eye(5)                # 对同向远端 5 m 挖零陷
w = np.linalg.solve(R, a_near); w /= (a_near.conj() @ w)            # MVDR 距离气泡: SIR = +48.0 dB
# 叠加 3D 单位球声纹余弦门控: 目标 cos=0.96 -> 0.996, 干扰 cos=0.00 -> 0.0025 (+52.1 dB)
e_reg, e_t, e_i = np.array([1.,0.,0.]), np.array([.96,.28,0.]), np.array([0.,.8,.6])
gate = lambda e: 1.0 / (1.0 + np.exp(-12.0 * (float(e @ e_reg) - 0.5)))
print(f"SIR={20*np.log10(abs(w.conj()@a_near)/abs(w.conj()@a_far)):+.1f} dB, g_t={gate(e_t):.3f}, g_i={gate(e_i):.4f}")
```

配套 $16\,\mathrm{kHz}$ 距离气泡对比试听（$3200\,\mathrm{Hz}$ 近目标对 $2500\,\mathrm{Hz}$ 同向远干扰，请调低音量）：[近场参考](../codes/chapters/ch15/tse_audio/tse_near_target_ref.wav) ｜ [远场延迟求和](../codes/chapters/ch15/tse_audio/tse_farfield_dsb.wav) ｜ [10 cm 距离气泡（抑干扰 21.7 dB）](../codes/chapters/ch15/tse_audio/tse_bubble_d10cm.wav) ｜ [2 cm 小孔径正则气泡](../codes/chapters/ch15/tse_audio/tse_bubble_d2cm_illcond.wav)。

- [同向远端干扰参考](../codes/chapters/ch15/tse_audio/tse_far_interferer_ref.wav)
- [三麦近场混合观测](../codes/chapters/ch15/tse_audio/tse_array_3ch.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch15/tse_audio/MANIFEST.json)。

<a name="sec-15-4"></a>

### 15.4 说话人日志四步流水线、DER 下界与多标签演进

当会议室里发言人数未知、系统必须回答“全员谁在何时说话”时，就进入了**说话人日志（Speaker Diarization）**。

#### 1. 入门基石 ②：传统说话人日志四步流水线与单麦 TS-VAD 演进

刚接触日志的新手常把它当成黑箱，其实经典级联日志就是清晰透明的四步工厂流水线（对照 **图 219(b)**）：

1. **VAD 语音活动检测**：切掉大片静音段，标出有声区间边界；
2. **滑窗提取声纹嵌入**：用 ECAPA-TDNN 或 ReDimNet 每隔短步长在约 $1.5\,\mathrm{s}$ 滑窗上提取一枚单位球声纹向量；
3. **无监督聚类**：按余弦相似度把同人向量聚成一簇（常用 **AHC 凝聚层次聚类**、**谱聚类**或基于概率线性判别与隐马尔可夫的 **VBx** 变分贝叶斯聚类）；
4. **边界平滑与重叠检测后处理**：修补短毛刺、合并过短碎段，可选叠加重叠检测器，最终输出标准 **RTTM** 时间轴（`Spk A | A+B | Spk B`）。

![图219：声纹单位球余弦几何、静音塌缩权衡与四步说话人日志流水线](../figures/fig219_speaker_embedding_and_diarization_pipe.png)

读图 219 把前两节最核心的入门基石一图打通：**子图 (a)** 直观展示单位球面上的同人聚团（$\cos\approx 0.85$）与异人大夹角（$\cos\approx 0.1$），以及底部“过严阈值 $\to$ 静音塌缩（误杀目标） vs 过松阈值 $\to$ 串入干扰说话人”的双向权衡；**子图 (b)** 从 `01` 到 `04` 拆解传统日志四步流水线与最终 RTTM 时间轴输出。

#### 2. DER 三项分解与硬单标签聚类的重叠盲区

设参考与预测二值活动矩阵为 $\mathbf R,\mathbf H\in\{0,1\}^{K\times T}$（帧步长 $\Delta T$，说话人号 $s=1,\ldots,K$）。注意**双人同时说话 $1\,\mathrm{s}$ 贡献 $2\,\mathrm{s}$ 参考总时长 $T_{\mathrm{ref}}$**：

$$\begin{aligned}
N_{\mathrm{ref}}(t)&=\sum_{s=1}^{K}r_{s,t},\qquad
T_{\mathrm{ref}}=\Delta T\sum_{t=0}^{T-1}N_{\mathrm{ref}}(t),
\end{aligned}\tag{15-21}$$

$$\begin{aligned}
E_{\mathrm{miss}}(t)&=\max\bigl(0,\;N_{\mathrm{ref}}(t)-N_{\mathrm{hyp}}(t)\bigr),\qquad
E_{\mathrm{FA}}(t)=\max\bigl(0,\;N_{\mathrm{hyp}}(t)-N_{\mathrm{ref}}(t)\bigr),\\
E_{\mathrm{conf}}^{(\pi)}(t)&=\min\bigl(N_{\mathrm{ref}}(t),N_{\mathrm{hyp}}(t)\bigr)-N_{\mathrm{cor}}^{(\pi)}(t).
\end{aligned}\tag{15-22}$$

用匈牙利算法求使命中时长最大的最优排列 $\pi^\star$，即可定义**说话人日志误差率（DER）**。因虚警可叠在漏检之上，**DER 可以合法超过 $100\%$**，评测脚本不应截断至 $100\%$（见 [E15-06](#e15-06)、[E15-08](#e15-08)）：

$$\begin{aligned}
\pi^\star&=\arg\max_{\pi\in\mathcal S_K}\sum_{s=1}^{K}\sum_{t=0}^{T-1}r_{s,t}\,h_{\pi(s),t},\qquad
\mathrm{DER}=\frac{\sum_{t=0}^{T-1}\bigl[E_{\mathrm{miss}}(t)+E_{\mathrm{FA}}(t)+E_{\mathrm{conf}}^{(\pi^\star)}(t)\bigr]}{\sum_{t=0}^{T-1}N_{\mathrm{ref}}(t)}.
\end{aligned}\tag{15-23}$$

传统四步流水线的第 3 步给每帧最多贴 $1$ 个标签（$N_{\mathrm{hyp}}(t)\le 1$），即使 VAD 与聚类完美无错，在重叠帧上仍被死锁在正漏检下界之上（[E15-07](#e15-07)）：

$$\mathrm{DER}_{\mathrm{single}}
\ge\mathrm{DER}_{\min}^{\mathrm{single}}
=\frac{\sum_{t=0}^{T-1}\max\!\bigl(0,\;N_{\mathrm{ref}}(t)-1\bigr)}
{\sum_{t=0}^{T-1}N_{\mathrm{ref}}(t)}.\tag{15-24}$$

#### 3. 打破重叠下界的两条多标签路线：EEND-EDA 与单麦 TS-VAD 演进

- **端到端神经日志（EEND / EEND-EDA）**：用多标签二元交叉熵 + PIT 直接允许同帧多人激活；**EEND-EDA**（Horiguchi 等 2022）借 LSTM 解码器按需吐出说话人“人像磁铁”吸引子 $\vec a_s$，存在概率 $q_s<0.5$ 时自动停机突破固定人数头（[E15-13](#e15-13)）。面向“流式低延迟、长会议人数无上限、免多阈值调参”三大痛点，近年神经日志沿下表五类主流架构分工演进：

| 代表架构 | 核心机制 | 流式能力与适用落位 |
|---|---|---|
| **EEND-STB**（Xue 等 2021） | 说话人追踪缓存（STB）拼接历史代表帧 | 支持 $1$～$2\,\mathrm{s}$ 滑块流式推理，消除跨块身份翻转 |
| **EEND-GLA**（Horiguchi 等 2023） | 短块局部吸引子 + 在线全局聚类归并 | 流式低延迟且突破全局人数硬上限 |
| **Powerset**（pyannote 3.0） | 将每帧活跃组合打包为互斥类别（如 7 类） | 免去逐说话人二值门限调参，工程落地稳健 |
| **Sortformer / Streaming**（2025） | 按首次发言到达顺序监督（Sort Loss + AOSC） | 替代 PIT 消除排列歧义，原生适配在线流式字幕 |
| **DiariZen**（Han 等 2025） | WavLM 多层表征 + Conformer 幂集 + AHC | 离线/分块高精度会议归档，强抗噪与强泛化 |

- **单麦 TS-VAD 演进（Medennikov 等 2020）**：针对多说话人（如 4～8 人）会议中端到端 EEND 难收敛的问题，**单麦 TS-VAD** 巧妙嫁接了传统流水线与多标签网络——先用传统聚类初估每位参会者的声纹嵌入（如 i-vector / ECAPA），再将全部候选人声纹与语音特征并行送入双向序列网络，同时输出每位说话人独立的逐帧活动概率 $\gamma_{s,\ell}\in(0,1)$！仅凭单麦克风就能在双讲重叠帧上让两轨同时跃过 $0.5$，打破单标签下界。

![图176：多人重叠语音的 DER 误差下界与 EEND-EDA 动态吸引子多标签解码](../figures/fig176_der_overlap_eend_attractors.png)

读图 176 核对单标签下界与动态吸引子：(a) 双人 $10\,\mathrm{s}$ 会议中 $2.0\,\mathrm{s}$ 重叠区将硬单标签预测轨的最低误差锁死在 $2.0/10.4=19.2\%$（预测轨清晰区分正确段与斜线标示的混淆 `SC`/虚警 `FA`）；(b) EEND-EDA 按需吐出两块有效吸引子 $\vec a_1(q_1=0.94),\vec a_2(q_2=0.89)$ 并在 $q_3=0.12<0.5$ 停机，重叠区两条概率轨同时越过 $0.5$ 打破下界。

<a name="sec-15-5"></a>

### 15.5 多通道空谱联合 TS-VAD 与 GSS 协同闭环

多麦会议室里，单麦 TS-VAD 在重度双讲帧上混合频谱嵌入仍易犹豫（余弦同跌至 $0.45$ 附近）；此时融合各麦的**空间相位匹配度 $c_{s,\ell}^{\mathrm{sp}}$** 与**声纹余弦 $c_{s,\ell}^{\mathrm{emb}}$**，由贝叶斯对数几率直接相加得到稳健的多通道空谱 TS-VAD 后验（[E15-09](#e15-09)）：

$$\begin{aligned}
\eta_{s,\ell}&=\ln\!\left(\frac{\pi_s}{1-\pi_s}\right)
+\kappa_{\mathrm{sp}}\bigl(c_{s,\ell}^{\mathrm{sp}}-\tau_{\mathrm{sp}}\bigr)
+\kappa_{\mathrm{emb}}\bigl(c_{s,\ell}^{\mathrm{emb}}-\tau_{\mathrm{emb}}\bigr),
\end{aligned}\tag{15-25}$$

$$\gamma_{s,\ell}=\sigma(\eta_{s,\ell})=\frac{1}{1+\exp(-\eta_{s,\ell})}.\tag{15-26}$$

拿到活动后验 $\gamma_{c,\ell}$ 后，**导引源分离（GSS，Boeddeker 等 2018）**将其转化为多通道波束，衔接[第 5 章 §5.9](05_beamforming.md#sec-5-9) 与[第 8 章 §8.4](08_speech-separation.md#sec-8-4) 的 cACGMM。下式为帧级教学闭式版，完整工程版迭代逐时频 cACGMM 甚至能拆开 $100\%$ 全程重叠；防污染依靠两把关键锁：

- **排他性目标掩码 $m_{c,\ell}^{\mathrm{tar}}$**：把双讲帧 $(\gamma_1,\gamma_2)=(0.85,0.86)$ 的目标权重从 $0.85$ 压至 $0.119$，避免干扰混入目标协方差。
- **扣除静默背景底噪 $\hat{\mathbf R}_{vv}$**：防止 Souden MVDR 把会议室空调声当成目标去“保护”，从而避免 $M=4,\;0\,\mathrm{dB}$ 下目标缩水 $-4.08\,\mathrm{dB}$（[E15-10](#e15-10)）：

$$\begin{aligned}
m_{c,\ell}^{\mathrm{tar}}&=\gamma_{c,\ell}\prod_{j\ne c}\bigl(1-\gamma_{j,\ell}\bigr),\qquad
m_{c,\ell}^{\mathrm{int}}=1-\gamma_{c,\ell},\qquad
m_\ell^{\mathrm{sil}}=\prod_{j=1}^{K}\bigl(1-\gamma_{j,\ell}\bigr),
\end{aligned}\tag{15-27}$$

$$\begin{aligned}
\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}
&=\frac{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{tar}}\,\vec x_\ell\vec x_\ell^H}{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{tar}}},\qquad
\hat{\mathbf R}_{vv}
=\frac{\sum_{\ell=0}^{T-1}m_\ell^{\mathrm{sil}}\,\vec x_\ell\vec x_\ell^H}{\sum_{\ell=0}^{T-1}m_\ell^{\mathrm{sil}}},\\
\hat{\mathbf R}_{ss}^{(c)}&=\bigl(\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}-\hat{\mathbf R}_{vv}\bigr)_+,\qquad
\hat{\mathbf R}_{nn}^{(c)}=\frac{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{int}}\,\vec x_\ell\vec x_\ell^H}{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{int}}}+\frac{\alpha_{\mathrm{dl}}\operatorname{tr}(\hat{\mathbf R}_{nn,0}^{(c)})}{M}\mathbf I_M,
\end{aligned}\tag{15-28}$$

$$\begin{aligned}
\vec w_c&=\frac{\bigl(\hat{\mathbf R}_{nn}^{(c)}\bigr)^{-1}\hat{\mathbf R}_{ss}^{(c)}\vec e_r}{\operatorname{tr}\bigl[\bigl(\hat{\mathbf R}_{nn}^{(c)}\bigr)^{-1}\hat{\mathbf R}_{ss}^{(c)}\bigr]},\qquad
\hat s_{c,r}[k,\ell]=\vec w_c^H\vec x_\ell.
\end{aligned}\tag{15-29}$$

![图82：多人重叠会议日志的 DER 分解、空谱 TS-VAD 与 GSS 掩码](../figures/fig82_diarization_tsvad_gss.png)

读图 82 走通六帧双人重叠会议闭环（总参考 $3.5\,\mathrm{s}$、帧步长 $0.5\,\mathrm{s}$）：(a) 双泳道真值标出 $1.0\,\mathrm{s}$ 双讲重叠；(b) 对比单标签下界（$28.6\%$）、含混淆双簇（$57.1\%$）、合法超百过触发（$114.3\%$）与空谱联合 TS-VAD（$0.0\%$）；(c) 横轴为**帧索引 $\ell$**，融合空间相位差后两轨在重叠帧 $\ell=2,3$ 后验同步拉回 $0.83$ 以上；(d) 排他掩码 $m_{\mathrm{tar}}$ 显著压低重叠帧 $\ell=2,3$ 权重，由纯净单讲帧 $\ell=0,1$ 主导目标协方差。

<a name="sec-15-6"></a>

### 15.6 视觉唇动 ROI 多模态前端与三线索互补收官

#### 1. 入门基石 ③：视觉嘴唇 ROI 特征抽取直觉

摄像头拍下的整张高清画面绝不会直接塞进语音增强网络（背景晃动与光照变化纯属干扰），工程视听前端（如 Looking to Listen、MuSE、AV-SepFormer）统一执行三步**嘴唇 ROI 特征抽取流水线**：

1. **人脸检测与追踪**：在 $25$/$30\,\mathrm{fps}$ 视频流中锁定目标说话人人脸框并跨帧关联身份；
2. **嘴唇感兴趣区域（Lip ROI）裁剪与对齐**：依据面部关键点（嘴角与上下唇中点）仿射对齐并裁剪出紧致嘴唇方块（典型 $88\times 88$ 像素灰度或 RGB 序列）；
3. **时空视觉编码器抽取口型特征**：先过一层 **3D 卷积**捕获连续 3～5 帧嘴唇开合运动速度，再经轻量 **ResNet-18** 与时序卷积（V-TCN）编码为逐帧口型特征序列 $\mathbf E_{\mathrm{lip}}\in\mathbb{R}^{D\times T_{\mathrm{v}}}$，按 §15.2 式(15-3) 交叉注意力或时变 FiLM 注入音频主干！

#### 2. 异构帧率映射、+120 ms 滞后吃掉词首辅音与遮挡门控

音频 STFT 帧移常为 $H_{\mathrm{a}}=16\,\mathrm{ms}$（$62.5\,\mathrm{Hz}$），摄像头多为 $25\,\mathrm{fps}$（$T_{\mathrm{v}}=40\,\mathrm{ms}$），且 ISP 曝光与 USB 传输常带来 $\Delta t_{\mathrm{av}}=+60$～$+150\,\mathrm{ms}$ 正滞后。在线因果决策在音频中心时刻 $t_{\mathrm{a}}[\ell]=(\ell+0.5)H_{\mathrm{a}}$ 只能读取已到达的最新视频帧 $m[\ell]$：

$$\begin{gathered}
t_{\mathrm{a}}[\ell]=\bigl(\ell+0.5\bigr)H_{\mathrm{a}},\qquad
m[\ell]=\left\lfloor\frac{t_{\mathrm{a}}[\ell]-\Delta t_{\mathrm{av}}}{T_{\mathrm{v}}}-\frac{1}{2}\right\rfloor,\qquad
\mathrm{valid}[\ell]=\mathbf{1}\{m[\ell]\ge0\}.
\end{gathered}\tag{15-30}$$

当词首清擦音（持续 $L_{\mathrm{cons}}$ 帧、约 $100$～$160\,\mathrm{ms}$）刚出口时，滞后相机送来的仍是闭嘴旧帧，硬门控会把整个声母字头截断（截断比例 $R_{\mathrm{clip}}$，[E15-11](#e15-11)）：

$$R_{\mathrm{clip}}=\frac{1}{L_{\mathrm{cons}}}
\sum_{\ell=\ell_0}^{\ell_0+L_{\mathrm{cons}}-1}
\mathbf{1}\!\Bigl\{m[\ell]<0\ \mathrm{or}\ \bigl(m[\ell]+0.5\bigr)T_{\mathrm{v}}<t_{\mathrm{onset}}\Bigr\}.\tag{15-31}$$

**真实人声视听滞后听诊室（G12 第 2 组：160 ms 滞后切掉词首辅音）**：

| 真实人声试听样本 | 视觉门控状态 | $1.50$～$1.66\,\mathrm{s}$ 词首能量变化 | 听感要点 |
|---|---|---:|---|
| 1. [零滞后干净双态提取](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav) | 同步开启 | **$0.00\,\mathrm{dB}$**（基准） | 第 $1.50\,\mathrm{s}$ 开口声母与起音清晰完整 |
| 2. [视觉唇动滞后 160 ms](../assets/real_audio_clinic/audio/g12_av_lag_160ms_clipped.wav) | 摄像头滞后 $160\,\mathrm{ms}$ | **$-21.94\,\mathrm{dB}$** | 门控晚开导致词首辅音明显缺头 |

遇端杯遮挡嘴唇或侧脸时，必须借逐帧视觉置信度 $\alpha_\ell\in[0,1]$ 在视听掩码 $M_{\mathrm{av}}$ 与纯音频掩码 $M_{\mathrm{audio}}$ 间平滑回退（对数几率版本见 [E15-15](#e15-15)）：

$$M_{\mathrm{fused}}[k,\ell]=\bigl(1-\alpha_\ell\bigr)M_{\mathrm{audio}}[k,\ell]+\alpha_\ell\,M_{\mathrm{av}}[k,\ell].\tag{15-32}$$

![图83：远场视听多模态异构帧率、相机滞后截断与遮挡置信度回退](../figures/fig83_av_asynchrony_occlusion.png)

读图 83 核对三道实测防线：(a) 音频帧索引 $\ell$ 关联最新已到达视频帧，$+120\,\mathrm{ms}$ 滞后使前 9 帧无画可用；(b) $+120\,\mathrm{ms}$ 滞后把 $128\,\mathrm{ms}$ 词首辅音 $100\%$ 截断（标定后应加音频 FIFO 匹配延迟，极低延迟产品改让音频主导词首）；(c) 帧 $\ell=6$～$9$ 挡嘴区未门控红线塌至 $0.04$，置信度门控蓝线稳守 $0.74$～$0.78$！

#### 3. 三线索（声纹 + 空间距离 + 视觉唇动）互补收官总表

| 条件线索 | 物理抓手与核心方程 | 杀手级优势 | 物理失效死角 | 工程互补搭档 |
|---|---|---|---|---|
| **① 注册声纹**（§15.2） | 单位球余弦相似度 + FiLM + 双态损失（式 15-1～15-8） | 不怕同方向遮挡、单麦可用 | 同性别近似音色、感冒/短词、注册串音（[E15-14](#e15-14)） | 叠空间方向/距离锚点 + 排他门控注册池化 |
| **② 空间距离气泡**（§15.3） | 近场球面波曲率 + 夫琅禾费边界 $r_F=2D^2/\lambda$（式 15-9～15-20） | 免注册、可切开同向 $0^\circ$ 远近人 | 小孔径/低频 $\mathrm{WNG}\propto d^4$ 暴跌 | 低频切回一阶波束或联合声纹/骨导 |
| **③ 视觉唇动 ROI**（§15.6） | 嘴唇 ROI + 3D-CNN/ResNet + 置信度门控（式 15-30～15-32） | 彻底免疫强混响与声学串音 | 端杯遮挡、侧脸、相机 $+120\,\mathrm{ms}$ 滞后吃字 | 音频 FIFO 对齐 + 式(15-32) 纯音频回退 |

<a name="sec-15-7"></a>

### 15.7 多人会议转写架构选型：级联链路与端到端联合建模 `[★★ 进阶选读]`

多人会议转写主要有三条路线（图 115(b)）：**模块化级联（`TS-VAD → GSS → 单人 ASR`）**、**序列化联合输出（`SOT`，单解码器插 `<sc>` 切换符）**与**日志条件大模型（`DiCoW`，帧级活动掩码经 FDDT 调制 Whisper）**。评测词错率用[第 11 章 §11.2](11_selection-guide.md#sec-11-2) 统一的 `cpWER` / `tcpWER`：一本 **10 词会议账本**就能看穿串槽双倍惩罚——甲说 6 词、乙说 4 词，识别全对却把甲的 3 词错贴给乙，原轨计 3 删、错轨计 3 插，瞬间飙出 **$60\%$ `cpWER`**！

<a id="same-meetings-transcript-scoring"></a>

在 NOTSOFAR-1 dev-set-2 上，BUT/JHU 多通道 `日志 + GSS + Whisper Medium` 取得 `29.6%` tcpWER，优于同组 `FDDT + Whisper Large`（`33.2%`）。在 AMI ES2011a 三段双人重叠远场切片（$48.21\,\mathrm{s}$、$150$ 参考词）上的同口径离线对照进一步印证了空间增强与活动裁段的必要性：

| 离线处理方式 | 插入 / 删除 / 替换 | cpWER | 计算耗时（s） | RTF |
|---|---:|---:|---:|---:|
| 原单麦按活动裁段 → Whisper Tiny | 23 / 14 / 46 | 55.3% | 11.73 | 0.24 |
| 两麦 GSS 后按活动裁段 → Whisper Tiny | 12 / 15 / 38 | **43.3%** | 32.64 | 0.68 |
| 两麦 GSS 后不裁段整段送入 → Whisper Tiny | 103 / 14 / 41 | **105.3%** | 24.76 | 0.51 |
| 单麦 ESPnet Whisper Small SOT | 7 / 6 / 21 | 22.7% | 38.92 | 0.81 |
| 单麦 DiCoW v3.3（标注活动） | 2 / 8 / 15 | 16.7% | 158.18 | 3.28 |

选型结论十分直接：需要留存各人可听波形人工复核、替换热词或已配备标定多麦阵列时，首选 `TS-VAD + WPE + GSS + 单人 ASR`；只需最终文本流且算力充足时，再重点权衡 `SOT` 与 `DiCoW`（并注意后者逐人前向 RTF 较高）。

<a name="sec-15-8"></a>

### 15.8 工程排障清单与选型核查

立项选型可先对齐全书总决策树[第 11 章 §11.2 图 108](11_selection-guide.md#sec-11-2)，线上排障直接查下表：

| 线上故障现象 | 高概率物理或算法根因 | 定量核查与修复动作 |
|---|---|---|
| 目标沉默时频频冒出旁人碎语 | 仅用尺度不变 SI-SDR 或训练集缺沉默片 | 保持 $15\%$～$25\%$ 目标沉默片，启用式(15-6) 双态地板损失 |
| 目标开口轻声/感冒时被整体静音吞字 | 门控阈值过严或沉默惩罚过重诱发**静音塌缩** | 放宽门控迟滞门限、结合空间锚点避免单靠声纹一票否决 |
| 单人讲话时 `s / sh / f` 清辅音发虚 | 双槽网络单人过切分把清擦音分流次槽 | 部署式(15-8) 零重叠能量比旁路（如 $-18\,\mathrm{dB}$）合并次槽 |
| 开距离气泡后底噪嘶嘶暴涨 | 阵元孔径落于夫琅禾费边界之外（$r_1\gg r_F$），$\mathrm{WNG}\propto d^4$ 崩塌 | 绘制式(15-17) 全频 WNG，低频加式(15-18) 正则或退回一阶波束 |
| 多人会议 DER 卡在 $20\%$～$30\%$ 下不去 | 后端仍用硬单标签聚类，锁死在式(15-24) 重叠漏检下界 | 升级为 EEND-EDA / Powerset 或多通道空谱联合 TS-VAD |
| 视听前端停顿后首字前半截被切掉 | 相机管线正滞后 $+80$～$+150\,\mathrm{ms}$ 读到闭嘴旧帧 | 拍手闪光标定 $\Delta t_{\mathrm{av}}$ 并加音频 FIFO 缓冲，遮挡配式(15-32) 回退 |
| 目标沉默时固定漏出邻座同事整句 | 注册录音混入插话，纯能量 VAD 池化污染模板 | 按式(15-27) 与 [E15-14](#e15-14) 施加排他门限净化注册缓冲 |

<a name="sec-15-9"></a>

### 15.9 本章练习（E15-01～E15-15）

以下 15 道练习覆盖双态损失、单人旁路保护、近场距离气泡、重叠日志边界、空谱 TS-VAD/GSS、视听滞后截断、可变人数吸引子、抗串音注册以及 FiLM 调制与遮挡回退的完整计算链。运行全部练习或按题号单独复核（如 `--exercise E15-02`）：

```bash
.venv/bin/python -m codes.chapters.ch15.chapter15_exercises
.venv/bin/python -m codes.chapters.ch15.chapter15_exercises --exercise E15-02
```

为便于循序渐进，下表按难度与主题将 15 道练习原地分为两层（题号与锚点保持不变）：

| 分层定位 | 题号（页内直达） | 核心训练目标 |
|---|---|---|
| **基础巩固与核心推导** | [E15-01](#e15-01)、[E15-02](#e15-02)、[E15-03](#e15-03)、[E15-06](#e15-06)、[E15-07](#e15-07)、[E15-09](#e15-09)、[E15-11](#e15-11)、[E15-12](#e15-12) | 走通双态损失、擦音旁路、距离气泡闭式解与二抽头实滤波、DER 分解与下界、空谱 TS-VAD 与相机滞后截断 |
| **★ 进阶与系统边界延伸** | [E15-04](#e15-04)、[E15-05](#e15-05)、[E15-08](#e15-08)、[E15-10](#e15-10)、[E15-13](#e15-13)、[E15-14](#e15-14)、[E15-15](#e15-15) | 分析球面扩散失配、小孔径正则权衡、超百 DER 构造、GSS 排他去噪、EEND-EDA 停机、注册串音净化与动态范围回退 |

<a id="e15-01"></a>

#### E15-01：目标沉默段标准 SI-SDR 奇异性与双态地板损失手算

**题目**：设正交四维向量 $\vec s_{\mathrm{ref}} = [1, 1, -1, -1]^\top$、干扰 $\vec v = [1, -1, 1, -1]^\top$。

1. 当目标在场、混合信号为 $\vec x = \vec s_{\mathrm{ref}} + \vec v$ 且输出为 $\hat{\vec s} = 0.5\vec s_{\mathrm{ref}} + 0.05\vec v$ 时，求式(15-6) 双态损失；
2. 当目标沉默且 $\vec s_{\mathrm{ref}} = \vec 0$、$\vec x = \vec v$、$\tau_{\mathrm{floor}} = 10^{-3}$ 时，说明标准 SI-SDR 在哪一步失效，并求 $\hat{\vec s} = \vec 0$、$\sqrt{0.099}\,\vec v$ 与 $\vec v$ 三种输出下的双态损失。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-01">
<summary>查看思路提示与独立解答（卷三 · E15-01）</summary>

- **思考切入点**：先核对目标沉默时 $\vec s_{\mathrm{ref}}=\vec 0$ 为何令标准 SI-SDR 的缩放投影出现 $0/0$ 奇异，再把目标在场与沉默两类输入分别代入式(15-6) 的能量地板项比较输出泄漏惩罚。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-01](../solutions/exercises/ch15.md#e15-01)
</details>

<a id="e15-02"></a>

#### E15-02：单人语音零重叠旁路门限与清擦音过切分恢复

**题目**：承接[第 8 章 E08-26](08_speech-separation.md#e08-26) 的流式分离旁路核算，本题聚焦双槽条件提取中的单人擦音保护。主槽输出 $\vec y_1 = [1.0, 0.0, -1.0, 0.0]^\top$，旁路门限 $\eta_{\mathrm{dB}} = -18.0\ \mathrm{dB}$。分别对清擦音泄漏次槽 $\vec y_2^{(a)} = [0.0, 0.1, 0.0, -0.1]^\top$ 与双人重叠次槽 $\vec y_2^{(b)} = [0.0, 0.5, 0.0, -0.5]^\top$ 计算 $R_{21,\mathrm{dB}}$、判决结果与最终输出能量。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-02">
<summary>查看思路提示与独立解答（卷三 · E15-02）</summary>

- **思考切入点**：先按次槽与主槽的能量比算出分贝值 $R_{21,\mathrm{dB}}$ 并与旁路门限 $\eta_{\mathrm{dB}}$ 对照，再分别核对触发旁路合并与保留双槽分离时的最终输出能量。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-02](../solutions/exercises/ch15.md#e15-02)
</details>

<a id="e15-03"></a>

#### E15-03：三麦正横距离气泡闭式权重、WNG 与同向远场抑制比

**题目**：沿用 §15.3 式(15-13)～(15-17) 的三麦距离气泡参数，$c = 343\ \mathrm{m/s}$、$f = 3430\ \mathrm{Hz}$、$r_1 = 0.40\ \mathrm{m}$。利用式(15-15)～(15-17) 手算 $d = 0.10\ \mathrm{m}$ 与 $d = 0.02\ \mathrm{m}$ 两种孔径下的外侧滞后相位 $\phi_1$、白噪声增益 $\mathrm{WNG}$（dB）以及对同向 $r_2 = 4.00\ \mathrm{m}$ 干扰的功率抑制比。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-03">
<summary>查看思路提示与独立解答（卷三 · E15-03）</summary>

- **思考切入点**：先由几何路径差 $\sqrt{r_1^2+d^2}-r_1$ 求出两种孔径下的外侧相位滞后 $\phi_1$，再代入式(15-15)～(15-17) 联算权重范数、白噪声增益与 $4.00\ \mathrm{m}$ 远场抑制比。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-03](../solutions/exercises/ch15.md#e15-03)
</details>

<a id="e15-04"></a>

#### E15-04：纯相位导向模型与球面扩散衰减模型下的距离气泡失配分析

**题目**：在 $d = 0.10\ \mathrm{m}$、$r_1 = 0.40\ \mathrm{m}$、$f = 3430\ \mathrm{Hz}$ 下，自由场球面波在外侧阵元除相位滞后外还伴有式(15-11) 的幅度衰减 $\rho = r_1 / \sqrt{r_1^2 + d^2}$。（1）求 $\rho$；（2）若波束形成器仍用纯相位权重式(15-15) 接收含 $\rho$ 衰减的真实近场波，目标功率增益偏离 $0\ \mathrm{dB}$ 多少？对无穷远平面波的零陷是否受影响？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-04">
<summary>查看思路提示与独立解答（卷三 · E15-04）</summary>

- **思考切入点**：先写出计入球面幅度衰减 $\rho$ 后的真实近场导向矢量 $\vec d_{\mathrm{sph}}(r_1)$，再与纯相位权重式(15-15) 做内积 $\vec w^H\vec d$，分别检验近场增益偏移与无穷远零陷条件。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-04](../solutions/exercises/ch15.md#e15-04)
</details>

<a id="e15-05"></a>

#### E15-05：小孔径病态距离气泡的 Tikhonov 正则化权衡

**题目**：对 $d = 0.02\ \mathrm{m}$、$r_1 = 0.40\ \mathrm{m}$、$f = 3430\ \mathrm{Hz}$ 的病态距离气泡，按式(15-18) 代入 $\delta \in \{0, 10^{-4}, 5\times 10^{-4}, 2\times 10^{-3}\}$，观察权重范数 $\|\vec w\|_2$、目标功率增益 $|B(r_1)|^2$ 与 $4.0\ \mathrm{m}$ 干扰残留功率 $|B(r_2)|^2$ 的变化趋势并总结物理规律。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-05">
<summary>查看思路提示与独立解答（卷三 · E15-05）</summary>

- **思考切入点**：将小孔径下的近远场导向矢量与四个正则项 $\delta$ 依次代入式(15-18)，追踪权重范数 $\|\vec w\|_2$ 下降的同时近场保真 $|B(r_1)|^2$ 与远场泄漏 $|B(r_2)|^2$ 的同步消长。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-05](../solutions/exercises/ch15.md#e15-05)
</details>

<a id="e15-06"></a>

#### E15-06：六帧重叠会议的 DER 分解与标签置换不变性核验

**题目**：取 §15.5 锚点算例的六帧参考矩阵 $\mathbf R$，步长 $\Delta T = 0.5\ \mathrm{s}$，两行分别为 $[1, 1, 1, 1, 0, 0]$ 与 $[0, 0, 1, 1, 1, 0]$；另给双簇预测 $\mathbf H$，两行分别为 $[1, 1, 1, 0, 1, 0]$ 与 $[0, 0, 0, 1, 0, 1]$。手算共现矩阵 $\mathbf M = \mathbf R\mathbf H^\top$、最优排列、三项误差秒数与总 $\mathrm{DER}$；再对调 $\mathbf H$ 两行验证不变性。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-06">
<summary>查看思路提示与独立解答（卷三 · E15-06）</summary>

- **思考切入点**：先乘出共现矩阵 $\mathbf M=\mathbf R\mathbf H^\top$ 并按最大总重合选定最优标签映射 $\pi^\star$，再逐帧统计漏检、虚警与说话人混淆秒数，并检验对调 $\mathbf H$ 行序后的结果。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-06](../solutions/exercises/ch15.md#e15-06)
</details>

<a id="e15-07"></a>

#### E15-07：硬单标签聚类在多人重叠帧上的最低 DER 下界算例

**题目**：若一段 $10\ \mathrm{s}$ 会议录音由 $5\ \mathrm{s}$ 单人独白、$3\ \mathrm{s}$ 双人同时说话和 $2\ \mathrm{s}$ 三人同时说话组成，求参考说话人总时长 $T_{\mathrm{ref}}$ 以及任意硬单标签聚类系统的理论最低 $\mathrm{DER}_{\min}^{\mathrm{single}}$，并用代码核验 §15.5 六帧算例的下界。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-07">
<summary>查看思路提示与独立解答（卷三 · E15-07）</summary>

- **思考切入点**：先累加各时段说话人数量与时长的乘积算出分母 $T_{\mathrm{ref}}$，再抓住硬单标签每帧至多覆盖 $1$ 人、在 $k$ 人重叠段至少漏检 $k-1$ 人的约束求理论下界。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-07](../solutions/exercises/ch15.md#e15-07)
</details>

<a id="e15-08"></a>

#### E15-08：虚警与漏检叠加导致合法 DER 超过 100% 的构造算例

**题目**：在 [E15-06](#e15-06) 的六帧参考矩阵 $\mathbf R$（$T_{\mathrm{ref}} = 3.5\ \mathrm{s}$）下，给定三轨预测矩阵 $\mathbf H$，三行依次为 $[0, 0, 0, 0, 1, 1]$、$[0, 0, 1, 0, 1, 1]$ 与 $[1, 1, 0, 0, 1, 1]$。手算补零后的 $3 \times 3$ 最优排列、三项误差秒数与真实 $\mathrm{DER}$，并说明为何评测脚本不应将 $\mathrm{DER}$ 截断到 $100\%$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-08">
<summary>查看思路提示与独立解答（卷三 · E15-08）</summary>

- **思考切入点**：将参考矩阵 $\mathbf R$ 补零扩为 $3\times 3$ 对齐规模后求出最优排列，再逐帧累加多出的预测轨虚警与缺失真值漏检，观察分子为何能合法超过参考总时长 $T_{\mathrm{ref}}$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-08](../solutions/exercises/ch15.md#e15-08)
</details>

<a id="e15-09"></a>

#### E15-09：空间相位差与声纹相似度的 TS-VAD 对数几率贝叶斯融合

**题目**：设先验 $\pi_s = 0.5$，融合参数 $\kappa_{\mathrm{sp}} = 3.0, \tau_{\mathrm{sp}} = 0.25$ 与 $\kappa_{\mathrm{emb}} = 4.0, \tau_{\mathrm{emb}} = 0.45$。在第 $3$ 帧双讲重叠处，测得说话人 1 的空间与声纹余弦为 $(0.80, 0.47)$，说话人 2 为 $(0.81, 0.49)$。手算仅用声纹（$\kappa_{\mathrm{sp}} = 0$）与空谱联合两种模式的后验，并解释为何两者后验之和可以大于 $1$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-09">
<summary>查看思路提示与独立解答（卷三 · E15-09）</summary>

- **思考切入点**：先将两位说话人的声纹与空间余弦分别换算为先验与模态对数几率相加，再经 sigmoid 映射求独立二元后验，从各轨独立判别的角度理解两者之和为何可超过 $1$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-09](../solutions/exercises/ch15.md#e15-09)
</details>

<a id="e15-10"></a>

#### E15-10：由 TS-VAD 软后验构造 GSS 排他掩码并驱动 MVDR 波束

**题目**：承接 [E15-09](#e15-09) 求出的重叠帧后验 $(\gamma_1, \gamma_2) = (0.849, 0.863)$，对比用原始 $\gamma_1$ 与用式(15-27) 排他掩码 $m_1^{\mathrm{tar}} = \gamma_1(1 - \gamma_2)$ 估计目标协方差的差异，核对双麦 MVDR 仿真中的干扰残留增益差，并说明高信噪比与低信噪比下是否可省略静默背景噪声 $\hat{\mathbf R}_{vv}$ 扣除。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-10">
<summary>查看思路提示与独立解答（卷三 · E15-10）</summary>

- **思考切入点**：先比较原始后验 $\gamma_1$ 与式(15-27) 排他掩码 $\gamma_1(1-\gamma_2)$ 在双讲帧上的权重落差，再从目标协方差矩阵中干扰渗漏与底噪占比两条线索分析省略 $\hat{\mathbf R}_{vv}$ 扣除的边界。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-10](../solutions/exercises/ch15.md#e15-10)
</details>

<a id="e15-11"></a>

#### E15-11：摄像头管线正滞后对词首辅音段的能量截断定量计算

**题目**：沿用 §15.6 式(15-30)～(15-31) 的异构帧率设定，$H_{\mathrm{a}} = 16\ \mathrm{ms}$、$f_{\mathrm{v}} = 25\ \mathrm{fps}$、$T_{\mathrm{v}} = 40\ \mathrm{ms}$。

说话人于 $\ell_0 = 10$（$t_{\mathrm{onset}} = 160\ \mathrm{ms}$）开口发出 $L_{\mathrm{cons}} = 8$ 帧（$128\ \mathrm{ms}$）词首清擦音。按式(15-30)～(15-31) 手算滞后 $\Delta t_{\mathrm{av}} \in \{0, 40, 80, 120\}\ \mathrm{ms}$ 时被截断的音频帧数与占比。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-11">
<summary>查看思路提示与独立解答（卷三 · E15-11）</summary>

- **思考切入点**：先由音频帧移与视频周期按式(15-30) 算出不同 $\Delta t_{\mathrm{av}}$ 下首帧视觉响应到达的音频帧号，再与词首辅音起止窗口 $[\ell_0,\ell_0+L_{\mathrm{cons}})$ 求交集统计截断帧数。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-11](../solutions/exercises/ch15.md#e15-11)
</details>

<a id="e15-12"></a>

#### E15-12：二抽头因果实滤波器实现正横距离气泡及三层误差核验

**题目**：针对 §15.3 合成音频设定，$f_s = 16\ \mathrm{kHz}$、$f_{\mathrm{tar}} = 3200\ \mathrm{Hz}$、$f_{\mathrm{int}} = 2500\ \mathrm{Hz}$、$r_1 = 0.40\ \mathrm{m}$、$r_2 = 4.00\ \mathrm{m}$，通道零基下标 $m \in \{0, 1, 2\}$：（1）证明式(15-19) 构造的实系数满足 $\sum_{m=0}^2 h_m[0] = 0$ 且 $\sum_{m=0}^2 h_m[1] = 0$；（2）对比远场 DSB、$10\ \mathrm{cm}$ 气泡与 $2\ \mathrm{cm}$ 气泡的三层稳窗 NMSE。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-12">
<summary>查看思路提示与独立解答（卷三 · E15-12）</summary>

- **思考切入点**：先将式(15-19) 中实系数 $h_m[0]$ 与 $h_m[1]$ 沿通道求和并代入复权重满足远场零陷的条件 $\sum_m w_m^*=0$，再对照解析、浮点与 PCM16 三层口径审视两种孔径的稳窗误差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-12](../solutions/exercises/ch15.md#e15-12)
</details>

<a id="e15-13"></a>

#### E15-13：EEND-EDA 吸引子存在性门控与固定槽位误差下界

**题目**：给定 $D = 3$ 维帧特征矩阵 $\mathbf E \in \mathbb{R}^{3 \times T}$，吸引子模块依次解码 $\vec a_s \in \mathbb{R}^3$，由线性存在头 $\vec w_{\mathrm{exist}} = [1, 1, 1]^\top$、偏置 $b = -1.0$ 与门限 $0.5$ 决定停止个数 $\hat S$，拼成 $\mathbf A = [\vec a_1, \ldots, \vec a_{\hat S}]$ 输出活动后验：

$$\begin{aligned}
p_s&=\sigma\bigl(\vec w_{\mathrm{exist}}^\top\vec a_s+b\bigr),\\
\hat{\mathbf Y}
&=\sigma\bigl(\mathbf A^\top\mathbf E\bigr)
\in(0,1)^{\hat S\times T}.
\end{aligned}\tag{15-33}$$

1. 双人场景输出候选吸引子 $\vec a_1 = [2, 0, 0]^\top$、$\vec a_2 = [0, 2, 0]^\top$、$\vec a_3 = [0.1, 0.1, 0]^\top$，求 $p_1, p_2, p_3$ 与 $\hat S$；
2. 切入三人场景（$T = 4$ 帧、步长 $0.5\ \mathrm{s}$），真值 $\mathbf R_{\mathrm{3spk}}$ 三行为 $[1, 1, 1, 0]$、$[0, 1, 1, 0]$、$[0, 0, 1, 1]$，帧特征 $\mathbf E$ 三行为 $[2, 2, 2, -2]$、$[-2, 2, 2, -2]$、$[-2, -2, 2, 2]$，候选吸引子为前三个正交基倍乘 $2$ 及 $\vec a_4 = [0.1, 0.1, 0.1]^\top$，对比 EEND-EDA 与固定双槽 PIT 的最低 $\mathrm{DER}$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-13">
<summary>查看思路提示与独立解答（卷三 · E15-13）</summary>

- **思考切入点**：先按式(15-33) 逐个计算存在概率 $p_s$ 确定门控停止人数 $\hat S$ 与内积后验矩阵 $\hat{\mathbf Y}$，再对三人真值矩阵统计固定双槽模型无法避免的最小漏检帧数。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-13](../solutions/exercises/ch15.md#e15-13)
</details>

<a id="e15-14"></a>

#### E15-14：条件目标提取中的注册声纹串音污染与排他门控

**题目**：设目标与干扰的单位声纹嵌入满足 $\|\vec e_1\|_2 = \|\vec e_2\|_2 = 1$、内积 $\rho_{12} = \vec e_1^\top\vec e_2 \in (-1, 1)$。注册片段混入比例 $\alpha > 0$ 的干扰嵌入并归一化后形成受污染模板：

$$\begin{aligned}
\vec e_{\mathrm{cont}}
&=\frac{\vec e_1+\alpha\vec e_2}
{\|\vec e_1+\alpha\vec e_2\|_2},\\
\vec e_{\mathrm{cont}}^\top\vec e_1
&=\frac{1+\alpha\rho_{12}}
{\sqrt{1+2\alpha\rho_{12}+\alpha^2}}.
\end{aligned}\tag{15-34}$$

1. 取 $\alpha = 0.5$，分别在正交（$\rho_{12} = 0$）与同性别相近（$\rho_{12} = 0.3$）下求目标与干扰余弦，以及门控 $g_k = \sigma(8(\vec e^\top\vec e_k - 0.40))$ 下正交干扰门控的膨胀倍数；
2. 给定 $6$ 帧注册缓冲：前 $4$ 帧为目标独白，满足 $\vec e_1 = [1, 0, 0]^\top$、$\mathrm{SNR}_t = 20\ \mathrm{dB}$、$\gamma_{1,t} = 0.95, \gamma_{2,t} = 0.04$；后 $2$ 帧为干扰插话，满足 $\vec e_2 = [0, 1, 0]^\top$、$\mathrm{SNR}_t = 15\ \mathrm{dB}$、$\gamma_{1,t} = 0.05, \gamma_{2,t} = 0.92$。对比纯能量门限（$\mathrm{SNR}_t \ge 10\ \mathrm{dB}$）与叠加式(15-27) 排他门限（$m_{1,t}^{\mathrm{tar}} \ge 0.60$）的池化精度。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-14">
<summary>查看思路提示与独立解答（卷三 · E15-14）</summary>

- **思考切入点**：先代入式(15-34) 算出污染模板与目标、干扰嵌入的余弦值及门控响应变化，再逐帧检验 $6$ 帧注册缓冲在纯 SNR 门限与式(15-27) 排他门限下的留存帧集合差异。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-14](../solutions/exercises/ch15.md#e15-14)
</details>

<a id="e15-15"></a>

#### E15-15：FiLM 仿射条件调制与唇部遮挡下的视觉置信度门控回退

**题目**：

1. **FiLM 仿射调制动态范围鲁棒性（§15.2）**：设主干二维特征 $\vec h = [2.0, -1.0]^\top$（原始通道能量比 $4.0$，即 $+6.02\ \mathrm{dB}$）。式(15-1) 将目标 A、B 映射为 $\vec\gamma_A = [1.5, 0.2]^\top, \vec\beta_A = [0.1, 0.0]^\top$ 与 $\vec\gamma_B = [0.2, 1.5]^\top, \vec\beta_B = [0.0, 0.1]^\top$。按式(15-2) 求输出与切换对比度摆幅，并与纯加性偏置 $\vec h + \vec\beta_k$ 对比（含输入扩大 $10$ 倍至 $10\vec h$ 情形）。
2. **唇部遮挡对数几率置信度门控（§15.6）**：与式(15-32) 掩码域凸组合呼应，定义对数几率视听融合

$$\begin{aligned}
\ell_{\mathrm{AV}}&=\ell_A+w_v(c_v)\,\ell_V,\\
p_{\mathrm{AV}}&=\sigma(\ell_{\mathrm{AV}})
=\frac{1}{1+e^{-\ell_{\mathrm{AV}}}},\\
w_v(c_v)&=\operatorname{clip}\!\left(
\frac{c_v-c_{\min}}{c_{\max}-c_{\min}},\,0,\,1\right),
\end{aligned}$$

其中 $c_{\min} = 0.3, c_{\max} = 0.8$。给定音频对数几率 $\ell_A = +2.0$ 与遮挡误报 $\ell_V = -4.0$，计算 $p_A, p_V$ 以及（a）未门控（$w_v = 1.0$）、（b）重度遮挡（$c_v = 0.25$）、（c）部分遮挡（$c_v = 0.45$）下的 $\ell_{\mathrm{AV}}, p_{\mathrm{AV}}$，并求翻转临界置信度 $c_v^\star$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch15.md#e15-15">
<summary>查看思路提示与独立解答（卷三 · E15-15）</summary>

- **思考切入点**：第一问把缩放 $\vec\gamma_k$ 与偏置 $\vec\beta_k$ 分别代入 $\vec h$ 和 $10\vec h$ 比较乘性调制与纯加性偏置的尺度保持能力；第二问由分段线性权重 $w_v(c_v)$ 反解使 $\ell_{\mathrm{AV}}=0$ 的临界置信度 $c_v^\star$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch15.md#e15-15](../solutions/exercises/ch15.md#e15-15)
</details>

<a name="sec-15-10"></a>

### 15.10 原始资料与延伸阅读

#### 条件提取、近场气泡、多说话人日志与视听前端核心文献

**条件调制、声纹骨干与目标说话人提取**

- Perez, E., Strub, F., de Vries, H., Dumoulin, V., & Courville, A. (2018), *FiLM: Visual Reasoning with a General Conditioning Layer*, AAAI 2018（[arXiv:1709.07871](https://arxiv.org/abs/1709.07871)）。
- Snyder, D., Garcia-Romero, D., Sell, G., Povey, D., & Khudanpur, S. (2018), *X-Vectors: Robust DNN Embeddings for Speaker Recognition*, ICASSP 2018, pp. 5329–5333（[DOI](https://doi.org/10.1109/ICASSP.2018.8461375)）。
- Desplanques, B., Thienpondt, J., & Demuynck, K. (2020), *ECAPA-TDNN: Emphasized Channel Attention, Propagation and Aggregation in TDNN Based Speaker Verification*, Interspeech 2020（[arXiv:2005.07143](https://arxiv.org/abs/2005.07143)）。
- Chen, S., et al. (2022), *WavLM: Large-Scale Self-Supervised Pre-Training for Full Stack Speech Processing*, *IEEE JSTSP*, 16(6), 1505–1518（[DOI](https://doi.org/10.1109/JSTSP.2022.3188113)）。
- Žmolíková, K., Delcroix, M., Ochiai, T., Kinoshita, K., Černocký, J., & Yu, D. (2023), *Neural Target Speech Extraction: An Overview*, *IEEE Signal Processing Magazine*, 40(3), 8–29（[DOI](https://doi.org/10.1109/MSP.2023.3240008)）。
- Žmolíková, K., et al. (2019), *SpeakerBeam: Speaker Aware Neural Network for Target Speaker Extraction in Speech Mixtures*, *IEEE JSTSP*, 13(4), 800–814（[DOI](https://doi.org/10.1109/JSTSP.2019.2922820)）。
- Wang, Q., et al. (2019), *VoiceFilter: Targeted Voice Separation by Speaker-Conditioned Spectrogram Masking*, Interspeech 2019（[arXiv:1810.04826](https://arxiv.org/abs/1810.04826)）。
- Delcroix, M., et al. (2020), *Improving Speaker Discrimination of Target Speech Extraction With Time-Domain SpeakerBeam*, ICASSP 2020（[DOI](https://doi.org/10.1109/ICASSP40776.2020.9054683)）。
- Ge, M., Xu, C., Wang, L., Chng, E. S., Dang, J., & Li, H. (2020), *SpEx+: A Complete Time Domain Speaker Extraction Network*, Interspeech 2020（[arXiv:2005.04686](https://arxiv.org/abs/2005.04686)）。
- Jenrungrot, T., Jayaram, V., Seitz, S. M., & Kemelmacher-Shlizerman, I. (2020), *The Cone of Silence: Speech Separation by Localization*, NeurIPS 2020（[arXiv:2010.06007](https://arxiv.org/abs/2010.06007)）。
- Borsdorf, M., Xu, C., Li, H., & Schultz, T. (2021), *Universal Speaker Extraction in the Presence and Absence of Target Speakers for Speech of One and Two Talkers*, Interspeech 2021, pp. 1469–1473（[DOI](https://doi.org/10.21437/Interspeech.2021-1939)）。
- Delcroix, M., et al. (2022), *Listen only to me! How well can target speech extraction handle false alarms?*, Interspeech 2022, pp. 216–220（[DOI](https://doi.org/10.21437/Interspeech.2022-11252)）。
- Veluri, B., Itani, M., Chan, J., Yoshioka, T., & Gollakota, S. (2023), *Semantic Hearing: Programming Acoustic Scenes with Binaural Hearables*, ACM UIST 2023（[DOI](https://doi.org/10.1145/3586183.3606779)）。
- Yu, J., Chen, H., Luo, Y., Gu, R., & Weng, C. (2023), *High Fidelity Speech Enhancement with Band-split RNN*, Interspeech 2023, pp. 2483–2487（[DOI](https://doi.org/10.21437/Interspeech.2023-1433)）。
- Gu, R., & Luo, Y. (2024), *ReZero: Region-Customizable Sound Extraction*, *IEEE/ACM TASLP*, 32, 2576–2589（[DOI](https://doi.org/10.1109/TASLP.2024.3393713)）。
- Quan, C., & Li, X. (2024), *SpatialNet: Extensively Learning Spatial Information for Multichannel Joint Speech Separation, Denoising and Dereverberation*, *IEEE/ACM TASLP*, 32, 1310–1323（[DOI](https://doi.org/10.1109/TASLP.2024.3357036)）。
- Zeng, B., & Li, M. (2025), *USEF-TSE: Universal Speaker Embedding Free Target Speaker Extraction*, *IEEE TASLP*, 33, 2110–2124（[arXiv:2409.02615](https://arxiv.org/abs/2409.02615)）。

**近场声学距离气泡与可穿戴近场增强**

- Chatterjee, I., et al. (2022), *ClearBuds: Wireless Binaural Earbuds for Learning-Based Speech Enhancement*, ACM MobiSys 2022（[DOI](https://doi.org/10.1145/3498361.3538933)）。
- Chen, T., et al. (2024), *Hearable devices with sound bubbles*, *Nature Electronics*, 7, 1047–1058（[DOI](https://doi.org/10.1038/s41928-024-01276-z)）。

**多标签说话人日志、流式扩展与导引源分离（GSS）**

- Boeddeker, C., et al. (2018), *Front-end Processing for the CHiME-5 Dinner Party Scenario*, CHiME-5 Workshop 2018（[ISCA Archive](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)）。
- Fujita, Y., et al. (2019), *End-to-End Neural Speaker Diarization with Permutation-Free Objectives*, Interspeech 2019（[DOI](https://doi.org/10.21437/Interspeech.2019-2899)）。
- Medennikov, I., et al. (2020), *Target-Speaker Voice Activity Detection: A Novel Approach for Multi-Speaker Diarization in a Dinner Party Scenario*, Interspeech 2020（[arXiv:2005.07272](https://arxiv.org/abs/2005.07272)）。
- Xue, Y., et al. (2021), *Online End-to-End Neural Diarization with Speaker-Tracing Buffer*, IEEE SLT 2021（[DOI](https://doi.org/10.1109/SLT48900.2021.9383523)）。
- Horiguchi, S., et al. (2022), *Encoder-Decoder Based Attractors for End-to-End Neural Diarization*, *IEEE/ACM TASLP*, 30, 1493–1507（[DOI](https://doi.org/10.1109/TASLP.2022.3162080)）。
- Horiguchi, S., et al. (2023), *Online Neural Diarization of Unlimited Numbers of Speakers Using Global and Local Attractors*, *IEEE/ACM TASLP*, 31, 706–720（[DOI](https://doi.org/10.1109/TASLP.2022.3233237)）。
- Plaquet, A., & Bredin, H. (2023), *Powerset Multi-Class Cross Entropy Loss for Neural Speaker Diarization*, Interspeech 2023（[DOI](https://doi.org/10.21437/Interspeech.2023-205)）。
- Park, T. J., et al. (2025), *Sortformer: A Novel Approach for Permutation-Resolved Speaker Supervision in Speech-to-Text Systems*, ICML 2025（[arXiv:2409.06656](https://arxiv.org/abs/2409.06656)）。
- Medennikov, I., Park, T. J., et al. (2025), *Streaming Sortformer: Speaker Cache-Based Online Speaker Diarization with Arrival-Time Ordering*, Interspeech 2025（[arXiv:2507.18446](https://arxiv.org/abs/2507.18446)）。
- Han, J., et al. (2025), *Leveraging Self-Supervised Learning for Speaker Diarization* (DiariZen), ICASSP 2025（[arXiv:2409.09408](https://arxiv.org/abs/2409.09408)）。

**远场视听融合、会议基准与多说话人联合转写**

- ITU-R Recommendation BT.1359-1 (1998), *Relative Timing of Sound and Vision for Broadcasting*。
- Ephrat, A., et al. (2018), *Looking to Listen at the Cocktail Party*, ACM SIGGRAPH 2018（[arXiv:1804.03619](https://arxiv.org/abs/1804.03619)）。
- Afouras, T., Chung, J. S., & Zisserman, A. (2018), *The Conversation: Deep Audio-Visual Speech Enhancement*, Interspeech 2018（[arXiv:1804.04121](https://arxiv.org/abs/1804.04121)）。
- Kanda, N., et al. (2019), *Auxiliary Interference Speaker Loss for Target-Speaker Speech Recognition*, Interspeech 2019, pp. 236–240（[DOI](https://doi.org/10.21437/Interspeech.2019-1126)；[原文 PDF](https://www.isca-archive.org/interspeech_2019/kanda19_interspeech.pdf)）。
- Kanda, N., et al. (2020), *Serialized Output Training for End-to-End Overlapped Speech Recognition*, Interspeech 2020（[arXiv:2003.12687](https://arxiv.org/abs/2003.12687)）。
- Pan, Z., Tao, R., Xu, C., & Li, H. (2021), *MuSE: Multi-Modal Target Speaker Extraction with Visual Cues*, ICASSP 2021（[arXiv:2010.07775](https://arxiv.org/abs/2010.07775)）。
- Lin, J., et al. (2023), *AV-SepFormer: Cross-Attention SepFormer for Audio-Visual Target Speaker Extraction*, ICASSP 2023（[DOI](https://doi.org/10.1109/ICASSP49357.2023.10094306)）。
- von Neumann, T., Boeddeker, C., Delcroix, M., & Haeb-Umbach, R. (2023), *MeetEval: A Toolkit for Computation of Word Error Rates for Meeting Transcription Systems*, CHiME-7 Workshop 2023（[DOI](https://doi.org/10.21437/CHiME.2023-6)）。
- Vinnikov, A., et al. (2024), *NOTSOFAR-1 Challenge: New Datasets, Baseline, and Tasks for Distant Meeting Transcription*, Interspeech 2024（[DOI](https://doi.org/10.21437/Interspeech.2024-1788)）。
- Polok, A., et al. (2026), *DiCoW: Diarization-Conditioned Whisper for Target Speaker Automatic Speech Recognition*, *Computer Speech & Language*, Vol. 95, 101841（[DOI](https://doi.org/10.1016/j.csl.2025.101841)）。

> **章尾接力棒**：至此四篇扩展专题已全部收官。后续查符号与数值陷阱请直奔[附录 A：符号、术语与数学基础](16_appendix-symbols-math.md)，做系统联调排障与跨章复算请翻阅[附录 B：学习路径、排错、练习与复现](17_appendix-guide.md)，补强高阶推导请查阅[附录 C：高阶数学急救卡](18_appendix-advanced-math.md)。

---

> 📄 本篇信息：配图 9 张（另引用第 11 章图 108） ｜ [回首页](00_overview.md)
