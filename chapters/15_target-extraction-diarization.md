🌐 **简体中文** ｜ [English](../chapters_en/15_target-extraction-diarization.md)

> **第 15 章 · 扩展专题Ⅳ（条件目标提取、多通道日志与全双工语音大模型前端）** ｜ [导读首页](00_overview.md) ｜ 上一篇：[第 14 章](14_spatial-wearable-arrays.md) ｜ 下一篇：[附录 A](16_appendix-symbols-math.md) ｜ 按需速查：[附录 A 符号表](16_appendix-symbols-math.md#sec-16-1) · [统一数学工具箱](../deep-dives/math-toolbox.md#card-m17)

---

## 第 15 章：条件目标提取、多通道日志与全双工语音大模型前端

> **章首导航**
> - **按基础直跳分流**：**初次接触目标说话人提取与多人日志的读者**先花 1 分钟听完 §15.1 的 G12 与 G15 真实音频主听诊台，再沿第一轨顺读 `§15.1`～`§15.6` 与 `§15.8`（标 `[★★ 进阶选读]` 的小节首遍可跳过）；**熟悉盲源分离与神经前端的工程师**可直跳 [§15.2](#sec-15-2)（声纹 TSE 张量流、静音梯度证明与 `toy16`）、[§15.3](#sec-15-3)（距离气泡、Sound Bubbles 与 `toy12`）、[§15.4](#sec-15-4)～[§15.5](#sec-15-5)（VBx、Powerset、DiariZen、Sortformer 与 GSS）及 [§15.7](#sec-15-7)（DiCoW、会议榜单与全双工大模型前端）。
> - **三档参考耗时**：速览 **25 分钟**（听 G12/G15 主听诊台 + 抓图 115、图 219、四模态收官表、全双工延迟账本与排障表）｜ 精读 **75 分钟**（完成 3D 声纹门控、静音梯度上界、距离气泡 $[1,-2,1]$、VBx/Powerset/STNO 推导与全双工打断状态机）｜ 动手 **120 分钟**（跑通 `toy12` 与 `toy16` 故障注入并运行 `chapter15_exercises` 复算全部 15 题）。
> - **跨章接力棒**：本章承接[第 6 章](06_aec.md)的全双工回声消除、[第 8 章](08_speech-separation.md)的盲源分离与[第 14 章](14_spatial-wearable-arrays.md)的可穿戴微阵列，贯通**声纹、空间距离气泡、视觉唇动、自然语言文本**四模态条件目标提取（TSE）、现代多通道说话人日志—波束—会议转写闭环，以及面向原生全双工与空间音频大模型的前端新范式。读完四篇扩展专题后，可继续查阅[附录 A](16_appendix-symbols-math.md)统一符号与数值速查卡、[附录 B](17_appendix-guide.md)排障手册及[附录 C](18_appendix-advanced-math.md)高阶数学急救卡。

[第 8 章](08_speech-separation.md)的盲源分离试图把混合录音拆成 $K$ 条匿名音轨，但真实产品往往提出三类更尖锐的诉求。第一类是**只认准唯一目标**（如手表主人、面前半米内的谈话对象或文本指定声源），目标闭嘴时输出必须静默。第二类是在**人数未知、高重叠的多人会议室**里回答“谁在什么时间开口说话”（说话人日志），再协同多麦波束或大模型完成全员转写。第三类则是面向 **Moshi、Qwen3–3.8-Omni、Freeze-Omni 与空间音频大模型** 的全双工硬件前端，在毫秒级打断的同时完好保留神经音频编解码器所需的声学词元与空间方位信息。

| 阅读轨道 | 对应小节 | 本遍学习目标与时间建议 |
|---|---|---|
| **第一轨 · 核心主干（约 70 分钟）** | `§15.1`（听 G12/G15 主听诊台）→ `§15.2`（3D 声纹单位球、FiLM/交叉注意力、声纹 TSE 四代张量流、双态静音损失与 `toy16`）→ `§15.3`（近场距离气泡、Sound Bubbles / SonicSieve 与 `toy12`）→ `§15.4`～`§15.5`（日志流水线、VBx、Powerset、DiariZen、Sortformer、MC-NSD-MS2S 与 GSS）→ `§15.6`（唇动 ROI、Falcon/MoMuSE、AudioSep/FlowSep/FlowTSE、G12 听诊台与四模态总表）→ `§15.8` | 亲耳分辨真实条件提取与全双工过激门控伤音，打通四模态条件提取与现代多通道日志—波束全闭环，跑通 `toy12` 与 `toy16` 故障注入实验 |
| **第二轨 · `[★★ 进阶选读]`（首遍可跳过）** | `§15.2`（CIENet 与梯度上界证明）、`§15.3`（$d^4$ 白噪红线与因果 FIR）、`§15.4`（VBx 变分 EM 与 AOSC 缓存）、`§15.5`（GSS 静默扣除）、`§15.7`（DiCoW、会议榜单与全双工 Speech LLM 前端） | 深入掌握无池化声纹对齐、变分 HMM 参数调控、到达序流式日志、STNO/FDDT 会议大模型及全双工语音大模型 Echo Guard 状态机 |

| 核心缩写 / 符号 | 含义与全书 `N1–N10` 统一约定 | 本章角色 |
|---|---|---|
| TSE / FiLM / AF | 目标说话人提取 / 特征级线性调制 / 空间角度特征 | 依据声纹、空间距离、唇动或文本线索提取唯一目标语音 |
| SI-SDR / Silent Collapse | 尺度不变信号失真比 / 静音塌缩 | 平衡目标发声保真与目标缺席静默防漏的双向约束 |
| DER / VBx / EEND-EDA | 说话人日志误差率 / 变分贝叶斯 HMM 聚类 / 动态吸引子 | 拆分漏检/虚警/混淆三项，实现重叠多标签与人数自适应 |
| TS-VAD / GSS / SOT / DiCoW | 目标说话人活动检测 / 导引源分离 / 序列化输出 / 日志条件 Whisper | 串联多标签活动估计、多麦空间协方差波束与会议转写 |
| STNO / FDDT / Echo Guard | 四态活动掩码 / 帧级日志依赖变换 / 播音期防自打断护盾 | 驱动 Whisper 会议转写，并守住全双工大模型打断与词元保真红线 |
| $\vec x[k,\ell],\vec v,\mathbf R_{vv},\mathbf R_{nn},r_F$ | STFT 观测（频点 $k$、帧 $\ell$）；加性底噪；静默与总干扰协方差；夫琅禾费边界 $r_F=2D^2/\lambda$ | 统一遵循 `N1–N10`，避免说话人号 $s/c$ 与频点 $k$ 冲突 |

> **适用范围与复现提示**：本章配置两套零 Oracle 真实音频主听诊台——**G12（5 轨：FlowSep 官方文本条件提取配对 + LOCATA Task 2 真双人盲对照）**与**G15（3 轨：AEC-Challenge 全双工密集双讲打断与 OA 保真对照）**，并配齐可一键运行的微玩具 `micro_toys/toy12_spatial_tse_bubble.py` 与 `micro_toys/toy16_upit_graph_pit.py`。纯 NumPy 数值核与 15 道练习位于 `codes/chapters/ch15/`，运行 `.venv/bin/python -m codes.chapters.ch15.chapter15_exercises` 可复算全部结果；AMI 与 NOTSOFAR-1 复评分明细归档于[分离与目标提取源码手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#target-extraction-diarization)。

<a name="sec-15-1"></a>

### 15.1 先听 30 秒：从盲分离走向线索驱动与多人日志

#### 首屏听诊钩子：听懂目标提取最痛的两类失效（G12 导览）

进入公式之前，建议先戴上耳机调低音量，试听本章两套零 Oracle 真实音频主听诊台（完整校验参数与上游许可见[实测指标清单](../assets/real_audio_clinic_v3/MANIFEST.json)与[数据溯源说明](../assets/real_audio_clinic_v3/NOTICE.txt)）：

- **主听诊台 G12（真实神经条件提取与双人盲对照，5 WAV + 5 WebP）**：先对比 [FlowSep 官方混合输入（SRMR `1.59 dB`）](../assets/real_audio_clinic_v3/audio/g12_flowsep_demo_mix.wav)、[FlowSep 文本条件提取输出（SRMR 跃升至 **`4.36 dB`**）](../assets/real_audio_clinic_v3/audio/g12_flowsep_demo_target.wav) 与 [官方配对目标参考（SRMR `8.34 dB`）](../assets/real_audio_clinic_v3/audio/g12_flowsep_demo_contrast.wav)，感受真实复杂声景下文本线索的提取边界；再对比 LOCATA Task 2 真实房间双人重叠中的[盲分离目标流（`-20.48 dBFS`）](../assets/real_audio_clinic_v3/audio/g12_real_mix_blind_target.wav)与[盲分离非目标流（`-23.27 dBFS`，电平差 **`2.79 dB`**）](../assets/real_audio_clinic_v3/audio/g12_real_mix_blind_nontarget.wav)，完整语谱图与剖析见 §15.6。
- **主听诊台 G15（全双工语音大模型打断前端，3 WAV + 3 WebP）**：在 Microsoft AEC-Challenge 真实密集双讲录音上，对比[无 AEC 裸麦（远端播报易触发自打断）](../assets/real_audio_clinic_v3/audio/g15_fullduplex_raw_mic.wav)、[盲 `160 ms` AEC + OA `0.16` 地板防自打断门控（活跃保留 **`56.3%`**）](../assets/real_audio_clinic_v3/audio/g15_aec_plus_oa_bargein_gate.wav)与[过激硬门控（`0.02` 地板，活跃骤降至 **`37.4%`** 并切伤词首）](../assets/real_audio_clinic_v3/audio/g15_over_aggressive_gate_hurt.wav)，完整语谱图与全双工架构剖析见 §15.7。
- **配套受控机制教学演示（两类典型 TSE 失效隔离）**：除上述真实录音外，本章另备受控中文双人机制样本（$16\,\mathrm{kHz}$、$4.0\,\mathrm{s}$，前 $1.5\,\mathrm{s}$ 目标沉默）用于孤立展示单项机理——对比[受控双人混合](../assets/real_audio_clinic/audio/g12_mix_target_silent_1p5s.wav)、[缺沉默保护串漏演示（`-33.5 dBFS`）](../assets/real_audio_clinic/audio/g12_tse_pure_sisdr_leak.wav)、[双态能量地板静默演示（`-71.1 dBFS`）](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav)与[视觉滞后 160 ms 切字演示（词首跌 `-21.9 dB`）](../assets/real_audio_clinic/audio/g12_av_lag_160ms_clipped.wav)；该组为受控机制演示，真实神经模型实跑与无真值盲分离结果以上述主听诊台 G12 与 G15 为准。

**目标说话人提取（TSE）**绕开了盲分离的槽位翻转、未知人数与多余算力开销：给定一条先验线索 $\mathcal C$（注册声纹、空间角度锥、近场距离气泡、视觉唇动或自然语言描述），只提取与 $\mathcal C$ 匹配的唯一目标语音，目标沉默时保持安静。图 115 画清了单目标条件提取与多人会议三大转写范式的全景地图。

![图115：条件目标提取（TSE）与多说话人会议前端架构对比](../figures/fig115_tse_multitalker_architectures.png)

读图 115 抓住两条架构主线：(a) **线索条件提取**用 FiLM（$\vec\gamma(\vec e)\odot\mathbf H+\vec\beta(\vec e)$）按多模态线索 $\vec e$ 调制声学特征 $\mathbf H$，并由**目标存在门控 $g_{\mathrm{act}}$** 融合声学特征与线索，在目标缺席时压低输出防串台；(b) **多人会议三大范式**依次为可解释的级联链路（`TS-VAD → GSS → ASR`）、端到端串行输出（`SOT`）以及日志帧级门控大模型（`DiCoW`）。

<a name="sec-15-2"></a>

### 15.2 声纹单位球几何、条件调制与双态损失（静音塌缩权衡）

#### 1. 入门基石 ①：声纹嵌入 3D 单位球余弦相似度几何

声纹编码器（如 x-vector、ECAPA-TDNN、ReDimNet 或 WavLM 基座）把一段 3 秒注册语音变成什么？从几何上看，它将任意长度的语音压缩并归一化到**高维单位球面上的一个方向向量** $\vec e$（$\|\vec e\|_2 = 1$）。音量大小与录音长短都被归一抹平，**唯一承载身份的是两根向量之间的夹角余弦 $\cos(\vec e_a,\vec e_b)=\vec e_a^\top\vec e_b\in[-1,1]$**。同一个人不同句子的向量在球面上紧紧聚成一小团（典型 $\cos\approx 0.85$），不同说话人的向量则张开大夹角（$\cos\approx 0.1$，直观画面见后文 §15.4 **图 219(a)**）。

**30 秒 3D 单位球声纹门控口算例**（与 §15.3 微玩具 `toy12` 精确同步）：设注册声纹在 $+x$ 轴 $\vec e_{\mathrm{enroll}}=[1,\,0,\,0]^\top$，当前目标说话人帧嵌入略带偏移 $\vec e_{\mathrm{tar}}=[0.96,\,0.28,\,0]^\top$（满足 $0.96^2+0.28^2=1$），正交干扰人嵌入 $\vec e_{\mathrm{int}}=[0,\,0.8,\,0.6]^\top$（$0.8^2+0.6^2=1$）。口算内积得 $\cos_t = 0.96$、$\cos_i = 0.00$。送入 Sigmoid 门控 $g = \sigma\bigl(12(\cos - 0.5)\bigr)$ 后，目标放行 $g_t = \sigma(+5.52) = \mathbf{0.996}$，干扰关门 $g_i = \sigma(-6.0) = \mathbf{0.0025}$，两路门控抑噪比达 **$+52.1\,\mathrm{dB}$**。

#### 2. 线索如何调制主干网络：Concat、FiLM 与 Cross-Attention

拿到静态声纹向量 $\vec e\in\mathbb{R}^D$ 或时变唇动序列 $\mathbf E_{\mathrm{lip}}\in\mathbb{R}^{D\times T_{\mathrm{v}}}$ 后，如何指挥主干特征图 $\mathbf H\in\mathbb{R}^{C\times T}$ 挑选通道？可以把这一步理解为操作一台调音台（见图 175）：

- **通道拼接（Concat）与乘性门控**：拼接 $\mathbf Z_{\mathrm{cat}}=\mathbf W_H\mathbf H+\mathbf W_e\vec e\vec 1_T^\top+\vec b$ 在单层中只叠加固定偏置，无法直接推拉每条通道增益；早期 SpeakerBeam / SpEx+ 的纯乘性门控 $\hat{\vec z}_t = \vec z_t\odot\sigma(\mathbf W_c\vec c+\vec b_c)$ 具备通道缩放能力，但缺少加性偏置项，难以在层归一化后平移特征中心。
- **FiLM 仿射调制（Perez 等 2018；WeSep / Sound Bubbles / AudioSep 默认范式）**：最适配静态声纹、可编程半径或文本提示。先生成逐通道缩放与偏置向量，再按 Hadamard 积 $\odot$ 像电动推子般放大目标通道、压低干扰通道；工程微调常采用零初始化残差写法 $\mathbf Z=(\mathbf 1+\vec\gamma)\odot\mathbf H+\vec\beta$ 保护预训练表征（动态范围鲁棒性见 [E15-15](#e15-15)）：

$$\begin{aligned}
\vec\gamma&=\mathbf W_\gamma\vec e+\vec b_\gamma,\qquad
\vec\beta=\mathbf W_\beta\vec e+\vec b_\beta,
\end{aligned}\tag{15-1}$$

$$\begin{gathered}
Z_{c,t}=\gamma_c H_{c,t}+\beta_c,\qquad
\mathbf Z=\vec\gamma\odot\mathbf H+\vec\beta.
\end{gathered}\tag{15-2}$$

- **帧级交叉注意力（Cross-Attention；USEF-TSE / CIENet）**：原生适配时变唇动或免池化注册，逐帧软对齐音频查询 $\mathbf Q=\mathbf W_Q\mathbf H$ 与线索键/值 $\mathbf K,\mathbf V$。注册语音在会话开始时固定不变，因此 $\mathbf K,\mathbf V$ 可在首帧离线预计算并常驻缓存，在线单步对齐仅需 $\mathcal O(d\,T_{\mathrm{v}})$；因果流式推理须在 softmax 前把未来帧打分置 $-\infty$ 而非 $0$：

$$\mathbf Z_{\mathrm{attn}}=\mathbf H
+\mathbf V\,\operatorname{softmax}\!\left(
\frac{\mathbf K^\top\mathbf Q}{\sqrt{d_k}}\right).\tag{15-3}$$

![图175：条件目标提取的三种特征注入机制：维度流与调制直觉对比](../figures/fig175_tse_concat_film_crossattn.png)

面对未注册陌生人时，多麦前端还可按实测麦间相位差与目标理论相位差的余弦均值构造**空间角度特征（AF）**，但单对麦相位在低频波长过大时分辨率模糊、在高频超过半波长时又会产生空间混叠。声纹骨干则从早期帧均值 d-vector、统计池化 x-vector、通道注意力 ECAPA-TDNN / ReDimNet 一路演进到含重叠预训练的自监督 WavLM。

##### 声纹条件 TSE 四代代表架构与逐层张量流：SpeakerBeam 到 CIENet

把近八年音频声纹条件 TSE 的演进放进同一张工程坐标系，可以清晰看到四代跃迁：第一代 **TD-SpeakerBeam**（`arXiv:2001.08378`）与 **SpEx+**（`arXiv:2005.04686`）分别奠定因式分解适配与多尺度共享时域编码器，联合多尺度 SI-SDR 与说话人交叉熵，在 WSJ0-2mix 上达到约 `16.9–17.4 dB` SI-SDRi；第二代 **WeSep BSRNN-TSE**（`arXiv:2409.15799` 与 2026 多线索组合版 `arXiv:2607.27436`）以 Apache-2.0 模块化框架打通声纹/空间/视觉/文本线索；第三代 48 kHz 实时冠军 **TEA-PSE 3.0**（`arXiv:2303.07704`）夺得 ICASSP 2023 DNS5 双赛道第一；第四代 **CIENet**（`arXiv:2402.17146`）突破固定向量池化瓶颈，配套 **ClearerVoice-Studio**（以 MossFormer2 `arXiv:2312.11825` 为代表）推动工业化落地。

下面以 **WeSep BSRNN-TSE**（16 kHz、512/128 STFT）与 **CIENet-mDPTNet**（无固定维度声纹瓶颈）为例，给出精确逐层张量流：

```text
[路线 A: WeSep BSRNN-TSE 静态声纹 FiLM 工业流 (16 kHz, 512/128 STFT)]
注册语音 e:[B, L_e] -> WeSpeaker (ECAPA/ResNet34) -> 嵌入 c:[B, 192]
                                                        |-> FiLM (γ, β)
混合语音 x:[B, L] -> STFT -> X:[B, 2, 257, T]           v
  -> Band-Split (按听觉划 K=25..41 子带) -> Z_0:[B, K, T, N=128]
  -> 堆叠 B=6..12 层 BSRNN 双轴块:
     1) FiLM 调制: (1 + γ) ⊙ Z + β (静态 c 离线预提，在线零声纹算力)
     2) 时序轴 (沿 T): BiLSTM (离线) 或 UniLSTM (因果流式, 延迟 16-32 ms)
     3) 频带轴 (沿 K): BiLSTM -> 子带 MLP 恢复复掩码 M:[B, 2, 257, T]
  -> Ŷ = M ⊙ X -> iSTFT -> 目标波形 ŷ:[B, L]

[路线 B: CIENet 帧级复谱 Cross-Attention (仅 2.9M 参数, 破除单向量瓶颈)]
混合 X_c:[B,2,F,T_m] -> 2D Conv -> H_x:[B,C,F',T_m] -> Q:[B,D_k,T_m]
注册 E_c:[B,2,F,T_e] -> 2D Conv -> H_e:[B,C,F',T_e] -> K,V (首帧缓存)
  -> A = Softmax(Q^T K / sqrt(d_k)):[B,T_m,T_e] (逐帧检索相似音素帧)
  -> E_aligned = Reshape(V A^T) -> 拼接 [H_x; E_aligned]:[B,2C,F',T_m]
  -> 掩码双路径 mDPTNet (2.9M) -> 复掩码 M -> iSTFT -> ŷ:[B, L]
```

四类代表声纹条件架构与空间/语义衍生体系的实测规格、动态混音配方与因果延迟汇总如下：

| 代表架构 | 线索与注入位置 | 参数量 / 算力 / 延迟 | 基准实证与关键机理 | 核心适用边界 |
|---|---|---|---|---|
| **TD-SpeakerBeam / SpEx+** | 静态声纹；乘性门控 / 多尺度共享时域编码 | 约 `8–12M`；可改因果 Conv | WSJ0-2mix `~16.9–17.4 dB` SI-SDRi；奠定联合说话人 CE 训练范式 | 单一乘性门控难调偏置，近音色同性双讲易串台 |
| **WeSep BSRNN-TSE**（`2607.27436`） | 声纹/空间/视觉/文本可组合；子带 FiLM / Cross-Attn | `8M–25M`；因果 UniLSTM `16–32 ms` | 动态混音（`-5～+5 dB` SNR、随机裁剪 `2–10 s` 注册、`10%–25%` 缺席） | 短注册（`< 1.5 s`）或注册混入旁人时易偏移 |
| **TEA-PSE 3.0**（`2303.07704`） | 48 kHz 声纹；**LGR 局部-全局动态相关性** + S-TCN/UniLSTM | `22.24M` / `19.66 GMACs/s`；**`20 ms` 因果**，Xeon CPU **RTF `0.46`** | ICASSP 2023 DNS5 双赛道第一（Track 1 耳机 SIG **`4.12`** / OVRL `~3.91`） | 面向 PC/会议主机 CPU，超出蓝牙耳机 DSP 预算 |
| **CIENet-mDPTNet**（`2402.17146`） | 原始注册复谱；帧级时频 Cross-Attention（免声纹前端） | 仅 **`2.9M`**（mDPRNN `2.7M`）；`K,V` 静态预缓存 | WSJ0-2mix 刷出 **`21.4 dB` SI-SDRi** / `21.6 dB` SDRi | 注册与混合存在极端混响/信道失配时复谱相似度下滑 |
| **ClearerVoice-Studio / USEF-TSE** | 声纹嵌入或无池化注册；MossFormer2 / 帧级交叉注意力 | 覆盖轻量到高保真开源工程套件 | Apache-2.0 工程可复现生态，缓解短注册池化失配 | 大参数离线模型需裁剪或蒸馏后方能部署端侧 |
| **Cone of Silence / ReZero / SpatialNet** | 方位角窗 / 3D 区域盒 / 多麦复 STFT | 端侧流式至多麦高保真 | 无需声纹注册即可锁定陌生人空间扇区或 3D 工位 | 同方向重叠或强反射墙面需联动声纹/视觉消歧 |

#### 3. 双态能量地板损失与“静音塌缩（Silent Collapse）”双向权衡

长对话切片里目标经常全程沉默（$\vec s_{\mathrm{ref}}=\vec 0$）。回顾[第 8 章 §8.5](08_speech-separation.md#sec-8-5) 的尺度不变信号失真比（SI-SDR）：

$$\begin{aligned}
\alpha&=\frac{\hat{\vec s}^\top\vec s_{\mathrm{ref}}}{\|\vec s_{\mathrm{ref}}\|_2^2},\qquad
\vec s_{\mathrm{proj}}=\alpha\vec s_{\mathrm{ref}},\qquad
\vec e_{\mathrm{noise}}=\hat{\vec s}-\vec s_{\mathrm{proj}},
\end{aligned}\tag{15-4}$$

$$\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}})
=10\log_{10}\!\left(\frac{\|\vec s_{\mathrm{proj}}\|_2^2}{\|\vec e_{\mathrm{noise}}\|_2^2}\right).\tag{15-5}$$

一旦 $\vec s_{\mathrm{ref}}=\vec 0$，投影轴本身消失，式(15-4) 发生 $0/0$ 奇异，且尺度不变性无法把干扰压向静音。为此引入以参考能量门限 $\varepsilon_s$ 切换的**双态损失函数**，其中混合能量地板取 $E_{\mathrm{floor}}=\tau_{\mathrm{floor}}\|\vec x\|_2^2$，常设 $\tau_{\mathrm{floor}}=10^{-3}$ 即 $-30\,\mathrm{dB}$（[E15-01](#e15-01)）：

$$\mathcal L_{\mathrm{dual}}=
\begin{cases}
-\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}}),
& \|\vec s_{\mathrm{ref}}\|_2^2>\varepsilon_s,\\
10\log_{10}\!\left(1+\dfrac{\|\hat{\vec s}\|_2^2}{E_{\mathrm{floor}}}\right),
& \|\vec s_{\mathrm{ref}}\|_2^2\le\varepsilon_s,
\end{cases}\tag{15-6}$$

$$\mathcal L_{\mathrm{absent}}(\hat{\vec s},\vec x)
=10\log_{10}\!\left(1+\frac{\|\hat{\vec s}\|_2^2}{\tau_{\mathrm{floor}}\|\vec x\|_2^2}\right)\ge 0.\tag{15-7}$$

##### 目标缺席双态静音感知防漏损失：梯度上界证明与四套工程配方

为何仅仅在分母加一个极小常数 $\varepsilon=10^{-8}$ 并把 $\vec s_{\mathrm{ref}}=\vec 0$ 塞进 $-\mathrm{SI\text{-}SDR}$ 会毁掉训练？把 $\alpha=0$ 代入含 $\varepsilon$ 的裸负 SI-SDR 可得 $\mathcal L_{\mathrm{raw}}(\hat{\vec s}) = 10\log_{10}(\|\hat{\vec s}\|_2^2+\varepsilon)-10\log_{10}\varepsilon$，求梯度并在 $\|\hat{\vec s}\|_2=\sqrt{\varepsilon}$ 处取极大值：

$$\nabla_{\hat{\vec s}}\mathcal L_{\mathrm{raw}} = \frac{20}{\ln 10}\cdot\frac{\hat{\vec s}}{\|\hat{\vec s}\|_2^2+\varepsilon},\qquad \max_{\hat{\vec s}}\big\|\nabla_{\hat{\vec s}}\mathcal L_{\mathrm{raw}}\big\|_2 = \frac{10}{\ln 10\sqrt{\varepsilon}} \approx 4.343\times 10^4.$$

当输出已压低到 $\|\hat{\vec s}\|_2=10^{-3}$ 时，裸缺席损失仍高达 $+20\,\mathrm{dB}$ 并伴随上万量级的尖峰梯度，直接把优化器推向全零平凡解 $\hat{\vec s}\equiv\vec 0$——这就是**静音塌缩（Silent Collapse）**，连目标开口说话也被一并静音。相反，在式(15-7) 中引入加权系数 $\lambda_{\mathrm{sil}}$ 与能量地板 $\tau_{\mathrm{floor}}\|\vec x\|_2^2$ 后，缺席分支梯度模长严格有界：

$$\max_{\hat{\vec s}}\big\|\nabla_{\hat{\vec s}}\bigl(\lambda_{\mathrm{sil}}\mathcal L_{\mathrm{absent}}\bigr)\big\|_2 = \frac{10\lambda_{\mathrm{sil}}}{\ln 10\,\sqrt{\tau_{\mathrm{floor}}}\,\|\vec x\|_2}.$$

取 $\|\vec x\|_2^2=1$、$\tau_{\mathrm{floor}}=10^{-3}$（$-30\,\mathrm{dB}$ 地板）与 $\lambda_{\mathrm{sil}}=0.2$ 手算即可验证：全局梯度上界被锁在 **$27.5$**，比裸 SI-SDR 骤降 **$1500\times$ 以上**；当残留压至 $-40\,\mathrm{dB}$ 时损失仅剩 $0.083\,\mathrm{dB}$，梯度温和归零。工业动态混音通常联用四套互补配方：① 式(15-6) 相对能量地板（$\tau_{\mathrm{floor}}\in[10^{-4},10^{-3}]$）；② 批内控制 **`10%–25%`** 目标缺席切片（超过 `40%` 易重新诱发塌缩），长句按 $1$～$2\,\mathrm{s}$ 短窗分段算损防局部静默漏罚；③ 训练期施加零推理开销的**编码器空间说话人对比损失**（拉远目标与近场干扰隐表征余弦距离）；④ 并行训练**帧级目标激活门控头（TSE-V）**配 `150–250 ms` 平滑释放时间防词首/词尾截断。

> **动手做故障注入（微玩具 `toy16`）**：直接运行仓库内置微玩具，在同一真实语音样本上对比双态静音感知损失与裸 SI-SDR 的梯度与防漏落差：
> ```bash
> .venv/bin/python micro_toys/toy16_upit_graph_pit.py                           # 基线: 缺席梯度范数 8.68, 残留泄漏 -120.00 dB
> .venv/bin/python micro_toys/toy16_upit_graph_pit.py --break naive_sisdr_silent # 故障: 裸 SI-SDR 梯度暴涨至 8599.89, 泄漏 -16.70 dB
> ```

**必须警惕“静音塌缩（Silent Collapse）”双向权衡**（见 §15.4 图 219(a) 底部框）：阈值过严或沉默权重过高会误杀感冒变声、轻声应答与强混响起音；阈值过松或缺少沉默保护又会漏出清晰旁人碎语。同时，双槽前端还需用**零重叠旁路门限**（常取 $\eta_{\mathrm{dB}}=-18\,\mathrm{dB}$，[E15-02](#e15-02)）防止单人清擦音被误切分到次槽：

$$\begin{gathered}
R_{21,\mathrm{dB}}=10\log_{10}\!\left(\frac{\|\vec y_2\|_2^2}{\|\vec y_1\|_2^2}\right),\qquad
\vec y_{\mathrm{out}}=\begin{cases}
\vec y_1+\vec y_2, & R_{21,\mathrm{dB}}<\eta_{\mathrm{dB}},\\
\vec y_1, & R_{21,\mathrm{dB}}\ge\eta_{\mathrm{dB}}.
\end{cases}
\end{gathered}\tag{15-8}$$

**受控机制教学演示（前 $1.5\,\mathrm{s}$ 目标沉默防漏机理对照；真实神经模型配对实测见 §15.6 主听诊台 G12）**：

| 受控教学试听样本 | 机制对照策略 | 前 $1.5\,\mathrm{s}$ 沉默段 RMS | 听感要点 |
|---|---|---:|---|
| 1. [受控双人混合原始输入](../assets/real_audio_clinic/audio/g12_mix_target_silent_1p5s.wav) | 原始混合（前 $1.5\,\mathrm{s}$ 仅干扰男声） | **$-17.08\,\mathrm{dBFS}$** | 前段只有男声，$1.5\,\mathrm{s}$ 起目标女声重叠加入 |
| 2. [含沉默地板双态机制输出](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav) | 模拟式(15-6) 双态能量地板静默抑制 | **$-71.06\,\mathrm{dBFS}$** | 前 $1.5\,\mathrm{s}$ 静谧无串音，$1.5\,\mathrm{s}$ 准时完整放出女声 |
| 3. [缺沉默保护串漏反例演示](../assets/real_audio_clinic/audio/g12_tse_pure_sisdr_leak.wav) | 模拟缺少缺席保护时的残余串音 | **$-33.45\,\mathrm{dBFS}$** | 前 $1.5\,\mathrm{s}$ 沉默段清晰听出干扰男声残余串台 |

![图80：条件目标说话人提取的特征调制、沉默态损失与单人旁路保护](../figures/fig80_tse_conditioning_modes.png)

<a name="sec-15-3"></a>

### 15.3 空间距离线索：近场球面波夫琅禾费边界、距离气泡与微玩具 `toy12`

如果干扰者恰好站在目标正后方同一直线（同为正横 $\theta=0^\circ$），远场角度波束彻底失灵；若目标又未注册声纹，能否单靠**距离远近**把近处说话人从同向远端干扰中抠出来？答案是利用近场球面波前曲率构筑**声学距离气泡（Sound Bubble）**——与 §15.2 声纹线索、§15.6 视觉与文本线索共同构成四模态条件提取。

#### 1. 球面波二次曲率与夫琅禾费边界（Fraunhofer Boundary）

对称均匀线阵（阵元坐标 $(x_m,0)$，总孔径 $D=\max x_m - \min x_m$）接收位于 $(r\sin\theta,r\cos\theta)$ 的点源，精确距与二阶展开程差为：

$$\begin{aligned}
r_m(r,\theta)&=\sqrt{r^2+x_m^2-2rx_m\sin\theta},
\end{aligned}\tag{15-9}$$

$$\begin{aligned}
r_m(r,\theta)-r
&=-x_m\sin\theta+\frac{x_m^2\cos^2\theta}{2r}+\mathcal O\!\left(\frac{|x_m|^3}{r^2}\right).
\end{aligned}\tag{15-10}$$

在正横 $\theta=0^\circ$ 时，线性角程差为零，二次曲率程差 $+\frac{x_m^2}{2r}$ 恰好最大。由此写出纯相位曲率与含球面扩散衰减两套导向矢量（[E15-04](#e15-04)），以及阵列边缘程差为 $\lambda/16$（相位差 $\pi/8$）对应的**夫琅禾费边界（Fraunhofer Boundary）$r_F$**：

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

读图 126 看清物理边界：(a) 远场平面波 $[1,1,1]^\top$ 经 $[1,-2,1]$ 精确归零，弯曲近场波留出非零曲率响应；(b) **夫琅禾费边界 $r_F=2D^2/\lambda$** 划定了曲率明显区——孔径缩为 $1/5$ 时 $r_F$ 缩小 $25$ 倍，且 $|\phi_1|\ll 1$ 时 $\mathrm{WNG}\approx\frac{2}{3}\phi_1^2\propto d^4$ 按孔径**四次方**下降。以 $f=3430\,\mathrm{Hz}, r_1=0.4\,\mathrm{m}, r_2=4.0\,\mathrm{m}$ 为例：桌面阵 $d=10\,\mathrm{cm}$（$r_F=0.80\,\mathrm{m}$）对同向 $4\,\mathrm{m}$ 干扰抑低 **$19.65\,\mathrm{dB}$** 且 $\mathrm{WNG}=-4.21\,\mathrm{dB}$；缩到耳柄 $d=2\,\mathrm{cm}$（$r_F=3.2\,\mathrm{cm}$）时 $\mathrm{WNG}$ 降至 **$-31.82\,\mathrm{dB}$**，须在约束 Gram 阵加阻尼 $\delta\mathbf I_2$ 软化约束（[E15-05](#e15-05)）：

$$\vec w_{\mathrm{reg}}=\mathbf C\bigl(\mathbf C^H\mathbf C+\delta\mathbf I_2\bigr)^{-1}\vec f.\tag{15-18}$$

将单频复权重转成因果实滤波输出（通道零基下标 $m\in\{0,1,2\}$，在全频带保留正横平面波零陷，[E15-12](#e15-12)）：

$$\begin{aligned}
h_m[1]&=\frac{\operatorname{Im}(w_m)}{\sin\Omega_{\mathrm{tar}}},\qquad
h_m[0]=\operatorname{Re}(w_m)-h_m[1]\cos\Omega_{\mathrm{tar}},
\end{aligned}\tag{15-19}$$

$$y[n]=\sum_{m=0}^{M-1}\bigl(h_m[0]\,x_m[n]+h_m[1]\,x_m[n-1]\bigr).\tag{15-20}$$

![图81：近场球面波距离气泡的径向抑制与小孔径底噪边界](../figures/fig81_nearfield_distance_bubble.png)

##### 神经距离气泡与仿生微结构定向提取（Sound Bubbles 与 SonicSieve）

经典线性三麦二阶差分在宽带语音与穿戴小孔径下容易撞上 $d^4$ 白噪红线。近年两条空间条件提取前沿路线分别用“跨头多麦神经半径调制”与“物理仿生微结构方向编码”突破了这一局限：

- **Sound Bubbles（*Nature Electronics* 2024，[DOI](https://doi.org/10.1038/s41928-024-01276-z)）**：在头戴降噪耳机左右耳罩与头梁布置 **6 支麦克风**（利用跨头约 $18$～$22\,\mathrm{cm}$ 物理孔径），提取近场球面波复谱与跨麦相位差（IPD）及声级差（ILD）梯度。模型用轻量因果 TF-GridNet 变体（Frequency-LSTM 串联严格因果 Time-LSTM）处理 `8 ms` 音频块（`288` 点 Hann 窗 / `192` 点帧移），通过 FiLM 注入用户可编程半径条件 $r_0 \in \{1.0\,\mathrm{m}, 1.5\,\mathrm{m}, 2.0\,\mathrm{m}\}$。当气泡内有目标时用 SNR + 复谱 L1 保真，气泡内全沉默时切入静音能量地板抑制。在嵌入式 CPU（Raspberry Pi 4B / GAP9 等）上单块推理仅 **`6.36 ms`**（满足 `<= 10 ms` 实时锁定气泡内说话人，系统端到端 `< 20 ms`），将气泡外干扰与噪声最高衰减 **`49 dB`**。其物理边界在于强依赖跨头 6 麦孔径，且强混响硬墙早反射会在 $r_0 \pm 0.3\,\mathrm{m}$ 过渡带制造镜像虚源误判。
- **SonicSieve（`arXiv:2504.10793`，2025）**：面向仅 2 支麦克风、物理孔径严重受限的智能手机，在线控麦外安装零功耗 3D 打印**仿生被动声学微结构**，使不同入射角 $\theta$ 激发独特的衍射谐振凹口滤波 $H_{\mathrm{micro}}(f,\theta)$，再以手机顶部参考麦构成双通道输入。后端极轻量因果 **DSENet**（算法延迟仅 **`4 ms`**）将目标 $30^\circ$ 扇区方向角编码为 FiLM 调制向量，从双通道谱差与相位差中解码目标人声：面对 `8 ms` 音频块，在 Google Pixel 7 CPU 上实测单块仅 **`4.46 ms`**（Motorola Edge `7.12 ms`），在复杂噪声中取得 **`+5.0 dB` SI-SDRi**，以 2 支麦克风逼近 5～6 麦阵列定向能力。其失效边界是微结构朝向标定与佩戴稳固性：线控自由摆动或被衣物遮挡会令方向频谱指纹失配。

```text
[Sound Bubbles 6 麦神经距离气泡 (Nature Electronics 2024, 6.36 ms/8 ms 块)]
6 麦块 x:[1,6,8ms] -> 流式 STFT(288/192) -> X:[1,6,145,T] (含 IPD+ILD 梯度)
  -> 因果轻量 TF-GridNet (Freq-LSTM + 严格因果 Time-LSTM)
     + 半径嵌入 Z_q(r_0 ∈ {1.0,1.5,2.0}m) 经 FiLM: γ(Z_q)⊙H + β(Z_q)
  -> 复掩码 M:[1,2,145,T] -> OLA iSTFT -> 气泡内保真 / 气泡外抑 49 dB

[SonicSieve 仿生微结构 + 手机双麦因果 DSENet (4 ms 延迟, Pixel 7 4.46 ms)]
通道1(线控麦+3D 微结构 H_micro(f,θ)) + 通道2(手机顶参考麦) -> STFT:[1,4,F,T]
  -> 因果 DSENet + 30° 扇区方向角 FiLM(γ(θ), β(θ)) -> 复掩码 M -> 目标语音 ŝ
```

> **动手做故障注入（微玩具 `toy12`）**：立即运行仓库内置微玩具，既可复现解析单频基线与两种经典故障，也可通过 `--mode real` 在真实语音录音上验证宽带距离气泡与声纹门控联手效果：
> ```bash
> .venv/bin/python micro_toys/toy12_spatial_tse_bubble.py                        # 基线: 气泡 SIR=+48.0 dB, 声纹门比=+52.1 dB
> .venv/bin/python micro_toys/toy12_spatial_tse_bubble.py --mode real            # 真音: 5麦宽带 SIR=+24.59 dB, 倒谱门比=+34.7 dB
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

配套 $16\,\mathrm{kHz}$ 距离气泡受控对比试听（$3200\,\mathrm{Hz}$ 近目标对 $2500\,\mathrm{Hz}$ 同向远干扰，请调低音量）：[近场参考](../codes/chapters/ch15/tse_audio/tse_near_target_ref.wav) ｜ [远场延迟求和](../codes/chapters/ch15/tse_audio/tse_farfield_dsb.wav) ｜ [10 cm 距离气泡（抑干扰 21.7 dB）](../codes/chapters/ch15/tse_audio/tse_bubble_d10cm.wav) ｜ [2 cm 小孔径正则气泡](../codes/chapters/ch15/tse_audio/tse_bubble_d2cm_illcond.wav)。

- [同向远端干扰参考](../codes/chapters/ch15/tse_audio/tse_far_interferer_ref.wav)
- [三麦近场混合观测](../codes/chapters/ch15/tse_audio/tse_array_3ch.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch15/tse_audio/MANIFEST.json)。

<a name="sec-15-4"></a>

### 15.4 说话人日志四步流水线、DER 下界与多标签演进

当会议室里发言人数未知、系统必须回答“全员谁在何时说话”时，就进入了**说话人日志（Speaker Diarization）**。

#### 1. 入门基石 ②：传统说话人日志四步流水线与单麦 TS-VAD 演进

刚接触日志的读者常把它当成黑箱，其实经典级联日志是一条清晰透明的四步流水线（对照 **图 219(b)**）：

1. **VAD 语音活动检测**：切掉大片静音段，标出有声区间边界；
2. **滑窗提取声纹嵌入**：用 ECAPA-TDNN、ResNet34-LM 或 ReDimNet 每隔短步长在约 $1.5\,\mathrm{s}$ 滑窗上提取一枚单位球声纹向量；
3. **无监督聚类**：按余弦或 PLDA 相似度把同人向量聚成一簇（常用 **AHC 凝聚层次聚类**、**谱聚类**或 **VBx 变分贝叶斯 HMM 聚类**）；
4. **边界平滑与重叠检测后处理**：修补短毛刺、合并过短碎段，可选叠加重叠检测器，最终输出标准 **RTTM** 时间轴（`Spk A | A+B | Spk B`）。

![图219：声纹单位球余弦几何、静音塌缩权衡与四步说话人日志流水线](../figures/fig219_speaker_embedding_and_diarization_pipe.png)

读图 219 把前两节最核心的入门基石一图打通：**子图 (a)** 直观展示单位球面上的同人聚团（$\cos\approx 0.85$）与异人大夹角（$\cos\approx 0.1$），以及底部“过严阈值 $\to$ 静音塌缩（误杀目标） vs 过松阈值 $\to$ 串入干扰说话人”的双向权衡；**子图 (b)** 从 `01` 到 `04` 拆解传统日志四步流水线与最终 RTTM 时间轴输出。

##### 经典聚类深度拆解：AHC、谱聚类与 VBx 变分贝叶斯 HMM 原理

在四步流水线的第 3 步中，**AHC** 依靠平均连接与固定距离阈值自底向上合并声纹簇，简单快速但对阈值敏感；**谱聚类**基于归一化拉普拉斯矩阵特征间隙自动估计人数，适合球面分布较干净的会议；但二者都忽视了话语的时间连续性，容易在长句中间切出大量毫秒级碎片切换。**VBx（Variational Bayes HMM Clustering of x-vectors）**在 PLDA 白化对角空间引入一阶隐马尔可夫平滑，成为现代混合日志（含 DiariZen 与 pyannote 4.0）的全局聚类主力：

1. **PLDA 对角空间与高自环 HMM 转移**：经中心化、长度归一化与白化变换将每段嵌入映射为 $\vec y_t\in\mathbb R^{d_p}$，其中每个全局说话人 $s$ 拥有隐身份因子 $\vec\mu_s\sim\mathcal N(\vec 0,\mathbf I)$、类内噪声单位阵 $\mathbf I$ 与对角类间协方差 $\boldsymbol\Phi=\operatorname{diag}(\phi_1,\dots,\phi_{d_p})$。隐状态转移矩阵显式赋予高自环概率 $P_{\mathrm{loop}}\in[0.85,0.99]$ 防止频繁乱换人：

$$p(\vec y_t\mid z_t=s,\vec\mu_s)=\mathcal N\!\big(\vec y_t\mid\boldsymbol\Phi^{1/2}\vec\mu_s,\mathbf I\big),\qquad P(z_t=s'\mid z_{t-1}=s)=P_{\mathrm{loop}}\,\delta_{s,s'}+(1-P_{\mathrm{loop}})\,\pi_{s'}.$$

2. **变分 EM 与核心超参数 $F_A, F_B$ 的物理作用**：近似后验分解为 $q(\mathbf Z,\boldsymbol\mu)=q(\mathbf Z)\prod_s q(\vec\mu_s)$。由于相邻滑窗声纹高度重叠、帧间并不统计独立，VBx 引入**声学证据缩放因子 $F_A$**（降权冗余帧似然，常取 $0.2$～$0.4$）与**说话人正则缩放因子 $F_B$**（控制新建说话人簇的惩罚力度；增大 $F_B$ 会压紧身份后验方差并抑制碎簇，促使多余槽位先验 $\pi_s\to 0$ 自动完成人数剪枝）：

$$\mathbf V_s=\Big(\mathbf I+\frac{F_A}{F_B}N_s\boldsymbol\Phi\Big)^{-1},\qquad \vec m_s=\frac{F_A}{F_B}\mathbf V_s\boldsymbol\Phi^{1/2}\sum_{t=1}^{T_{\mathrm{seg}}}\gamma_{t,s}\vec y_t,\qquad N_s=\sum_{t=1}^{T_{\mathrm{seg}}}\gamma_{t,s},$$

$$\ln\tilde L_{t,s}=F_A\!\left(\vec y_t^\top\boldsymbol\Phi^{1/2}\vec m_s-\frac{1}{2}\operatorname{tr}\!\big(\boldsymbol\Phi(\mathbf V_s+\vec m_s\vec m_s^\top)\big)\right),\qquad \gamma_{t,s}=\operatorname{ForwardBackward}\!\big(\ln\tilde{\mathbf L},P_{\mathrm{loop}},\vec\pi\big).$$

工程中通常先用 AHC 初始化 $\gamma_{t,s}$ 再跑 10～20 轮变分迭代。需要注意 $P_{\mathrm{loop}}$ 过高（如 $>0.99$）会抹平持续仅 $0.3$～$0.5\,\mathrm{s}$ 的短插话，而 $F_B$ 过大会把音色相近的两位说话人错误合并。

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

传统四步流水线的第 3 步给每帧最多贴 $1$ 个标签（$N_{\mathrm{hyp}}(t)\le 1$），即使 VAD 与聚类完全无错，在重叠帧上仍被锁在正漏检下界之上（[E15-07](#e15-07)）：

$$\mathrm{DER}_{\mathrm{single}}
\ge\mathrm{DER}_{\min}^{\mathrm{single}}
=\frac{\sum_{t=0}^{T-1}\max\!\bigl(0,\;N_{\mathrm{ref}}(t)-1\bigr)}
{\sum_{t=0}^{T-1}N_{\mathrm{ref}}(t)}.\tag{15-24}$$

#### 3. 打破重叠下界的两条多标签路线：EEND-EDA 与单麦 TS-VAD 演进

- **端到端神经日志（EEND / EEND-EDA）**：用多标签二元交叉熵 + PIT 直接允许同帧多人激活；**EEND-EDA**（Horiguchi 等 2022）借 LSTM 解码器按需吐出说话人“人像磁铁”吸引子 $\vec a_s$，存在概率 $q_s<0.5$ 时自动停机突破固定人数头（[E15-13](#e15-13)）。
- **单麦 TS-VAD 演进（Medennikov 等 2020）**：针对 4～8 人会议中纯 EEND 难收敛的问题，**单麦 TS-VAD** 嫁接了传统聚类与多标签序列网络——先初估每位参会者的声纹嵌入，再把全部候选人声纹与语音特征并行送入双向序列网络，同步输出每位说话人独立的逐帧活动概率 $\gamma_{s,\ell}\in(0,1)$，单麦即可让重叠双轨同时跃过 $0.5$。

##### 端到端与混合日志旗舰：pyannote 3.1/4.0、DiariZen-s80 与 Streaming Sortformer v2

面向“零阈值调参、强抗混响与亚秒级在线流式”三大工业诉求，现代日志系统收敛出三条旗舰路线：

1. **pyannote 3.1 → 4.0（`community-1`，Powerset 7 类互斥多类编码）**：在 `10 s` 局部滑窗内限定最多 $K_{\mathrm{loc}}=3$ 名局部说话人、单帧最多 $M_{\mathrm{ov}}=2$ 人同时重叠，将全部合法激活子集打包为 $\binom{3}{0}+\binom{3}{1}+\binom{3}{2}=7$ 个互斥单标签类，由映射矩阵 $\mathbf M_{\mathrm{pow}}\in\{0,1\}^{7\times 3}$ 唯一编码：

$$\mathbf M_{\mathrm{pow}} = \begin{bmatrix}0&0&0\\ 1&0&0\\ 0&1&0\\ 0&0&1\\ 1&1&0\\ 1&0&1\\ 0&1&1\end{bmatrix},\qquad \vec p_{\mathrm{pow}}[t]=\operatorname{Softmax}(\vec o[t]),\qquad \vec a_{\mathrm{soft}}[t]=\mathbf M_{\mathrm{pow}}^\top\vec p_{\mathrm{pow}}[t].$$

`pyannote/segmentation-3.0`（SincNet + 4 层 BiLSTM，仅 `1.47M` 参数，GPU RTF `< 0.02`）用 7 类交叉熵彻底消灭了 Sigmoid 起止双阈值调参；`community-1` 进一步优化跨窗计数平滑与全局 VBx 聚合，在零领宽（0 s collar）下将 AMI-SDM DER 从 `22.7%` 降至 `19.9%`、AliMeeting 从 `24.5%` 降至 `20.3%`。

2. **DiariZen-Large-s80（`arXiv:2505.24111`、`2506.18623`）**：该架构用自监督 **WavLM-Large** 跨层可学习加权融合替代 SincNet，接 Conformer 局部 Powerset 分割（约 `6.1M`），后端仅在非重叠单人段提 WeSpeaker ResNet34-LM 嵌入并交 VBx 聚类。其核心突破是**先面向日志任务微调、再 80% 结构化剪枝与特征蒸馏**（避免先剪枝误删声纹与重叠判别头），把 WavLM-Large 从 `316.6M` 压至 **`63.3M`**、算力从 `17.8` 降至 **`3.8 GMACs/s`**，提速约 `4×` 且几乎零掉点。部署时将剪枝后的 Conformer 分割子图导出为 **ONNX / TensorRT FP16 引擎**并采用静态批长滑窗，可在边缘 GPU 上实现毫秒级推理，同时守住四榜零领宽 SOTA：AMI-SDM **`13.9%`**、AliMeeting **`10.8%`**、DIHARD III **`14.5%`**、VoxConverse **`9.1%`**。其局限仍是离线滑窗与 7 类局部 $\le 2$ 重叠上限。

3. **Streaming Sortformer v2（`arXiv:2409.06656`、`2507.18446`）**：传统 EEND 使用排列不变损失（PIL），在线分块时跨块槽位容易翻转。Sortformer 引入**到达序损失（Sort Loss）**——按每位说话人首次开口的时间戳升序固定槽位 `0..3`，联合优化 $\mathcal L_{\mathrm{Sortformer}}=(1-\alpha_{\mathrm{sort}})\mathcal L_{\mathrm{PIL}}+\alpha_{\mathrm{sort}}\mathcal L_{\mathrm{BCE}}(\hat{\mathbf P},\mathbf Y^{\mathrm{sort}})$。在线推理采用 **`109M` NEST Fast-Conformer**（8 倍下采样，`1 帧 = 80 ms`，总参 `117M`）配 **AOSC（188 帧高纯度到达序缓存）+ FIFO（188 帧近期队列）**：

```text
16 kHz 流式音频 -> 128 维 Log-Mel (取消全局均值方差归一化, 保持因果流式)
  -> NEST Fast-Conformer 编码器 (8x 下采样, 1 帧 = 80 ms)
  -> 当前块 C_t [L_k 帧] + 右看上下文 R_t [L_r 帧]
  -> 拼接固定上限上下文送入 Transformer 编解码器:
     [ AOSC 到达序缓存 (<=188 帧) | FIFO 队列 (<=188 帧) | C_t | R_t ]
  -> 输出当前块 4 通道到达序概率 P_t:[L_k, 4] (原生支持 2..4 人重叠)
  -> 缓存闭环: C_t 推入 FIFO; 溢出帧与 AOSC 合并, 按单人纯度选 Top-M
     u_{t,s} = p_{t,s} * prod_{j!=s}(1 - p_{t,j}), 严格按到达序压回 188 帧
```

   其缓冲延迟满足精确公式 $\mathrm{Latency}_{\mathrm{buf}}=(L_k+L_r)\times 80\,\mathrm{ms}$：在单卡 RTX 6000 Ada 上，**超低延迟档（$L_k=3, L_r=1$）延迟 `0.32 s`（RTF `0.180`）**，**主力流式档（$L_k=6, L_r=7$）延迟 `1.04 s`（RTF `0.093`）**，在 DIHARD III（$\le 4$ 人）达 **`14.49%` DER**。其工程红线在于硬编码 **4 人上限**：面对 $\ge 5$ 人会议时，DIHARD III 子集 DER 会飙升至 **`40.74%–42.22%`**，大型圆桌须换用 DiariZen 或全局声纹聚类。

![图304：pyannote.audio 模块化日志流水线与 Sortformer 到达时间排序混合损失官方原图对照](../figures/fig304_paper_pyannote_sortformer.png)

图 304 对照两代日志范式的官方原图。(a) 展示 `pyannote.audio` 的模块化日志流水线，(b) 展示 Sortformer 结合到达时间排序与排列不变混合损失的端到端架构。原图署名：Bredin et al., `arXiv:1911.01255` Fig. 1 & Park et al., `arXiv:2409.06656` Fig. 2, CC BY 4.0。

| 代表架构 | 核心机制 | 延迟与规模特性 | 典型适用落位与上限边界 |
|---|---|---|---|
| **EEND-STB / EEND-GLA** | 追踪缓存 / 局部吸引子 + 全局在线聚类 | $1$～$2\,\mathrm{s}$ 块流式，突破全局人数上限 | 在线多语种会议长流追踪 |
| **pyannote 3.1 / 4.0** | SincNet + BiLSTM + **7 类 Powerset** + AHC/VBx | `1.47M` 分割网，GPU RTF `< 0.02`（离线） | 工业免阈值通用基线；强混响弱于 SSL 底座 |
| **DiariZen-Large-s80** | 80% 剪枝 WavLM-Large + Conformer Powerset + VBx | `63.3M`（`3.8 GMACs/s`）+ `6.1M`，可 TensorRT 加速 | 离线高精度会议归档；受限于局部 $\le 2$ 重叠 |
| **Streaming Sortformer v2** | **Sort Loss 到达序** + 188 帧 AOSC + FIFO 队列 | `117M`；**`0.32 s / 1.04 s`** 流式（RTF `0.093`） | 亚秒/秒级在线字幕；硬限 **$\le 4$ 名说话人** |
| **MC-NSD-MS2S**（§15.5） | MA-MSE 记忆净化嵌入 + 多通道 MS2S 解码 | 离线服务器级联部署 | 4～8 人高重叠多通道/视听会议（CHiME-7/8、MISP） |

![图176：多人重叠语音的 DER 误差下界与 EEND-EDA 动态吸引子多标签解码](../figures/fig176_der_overlap_eend_attractors.png)

读图 176 核对单标签下界与动态吸引子：(a) 双人 $10\,\mathrm{s}$ 会议中 $2.0\,\mathrm{s}$ 重叠区将硬单标签预测轨的最低误差锁死在 $2.0/10.4=19.2\%$；(b) EEND-EDA 按需吐出两块有效吸引子 $\vec a_1(q_1=0.94),\vec a_2(q_2=0.89)$ 并在 $q_3=0.12<0.5$ 停机，重叠区两条概率轨同时越过 $0.5$ 打破下界。

<a name="sec-15-5"></a>

### 15.5 多通道空谱联合 TS-VAD 与 GSS 协同闭环

多麦会议室里，单麦 TS-VAD 在重度双讲帧上混合频谱嵌入仍易犹豫（余弦同跌至 $0.45$ 附近）。此时融合各麦的**空间相位匹配度 $c_{s,\ell}^{\mathrm{sp}}$** 与**声纹余弦 $c_{s,\ell}^{\mathrm{emb}}$**，由贝叶斯对数几率直接相加得到稳健的多通道空谱 TS-VAD 后验（[E15-09](#e15-09)）：

$$\begin{aligned}
\eta_{s,\ell}&=\ln\!\left(\frac{\pi_s}{1-\pi_s}\right)
+\kappa_{\mathrm{sp}}\bigl(c_{s,\ell}^{\mathrm{sp}}-\tau_{\mathrm{sp}}\bigr)
+\kappa_{\mathrm{emb}}\bigl(c_{s,\ell}^{\mathrm{emb}}-\tau_{\mathrm{emb}}\bigr),
\end{aligned}\tag{15-25}$$

$$\gamma_{s,\ell}=\sigma(\eta_{s,\ell})=\frac{1}{1+\exp(-\eta_{s,\ell})}.\tag{15-26}$$

**多通道神经 TS-VAD 与记忆感知序列解码（NSD-MS2S / MC-NSD-MS2S）**

上述贝叶斯对数几率揭示了空谱融合的统计直觉；在真实 4～8 人远场会议（CHiME-7/8、MISP 2025）中，工业多通道神经日志进一步以 **NSD-MS2S**（`arXiv:2305.06071`、`2309.09180`）与多通道扩展 **MC-NSD-MS2S**（`arXiv:2505.16387`）化解两大核心难题：

- **MA-MSE 记忆感知说话人嵌入净化**：传统 TS-VAD 依赖初级聚类（谱聚类或 VBx）提供的初始说话人声纹；在 40% 高重叠远场会议里，初始向量常混入旁人串音，导致迭代越洗越脏。NSD-MS2S 维护一张跨语料可学习说话人原型记忆库 $\mathbf M_{\mathrm{mem}}\in\mathbb R^{K_{\mathrm{mem}}\times D_{\mathrm{spk}}}$，以粗糙初始向量为查询检索并重组出纯净的目标嵌入，再送入同时沿时间轴与说话人轴做交叉注意力的 **MS2S 序列解码器**，原生支持任意多人同步重叠激活。
- **多通道空间特征融合与 MISP 2025 实证**：MC-NSD-MS2S 在声学前端并行注入跨麦相位差（IPD）与波束空间特征，叠加视觉唇动线索后推动 MISP 2025 家居多设备会议基准的 **AVSD DER 降至 `8.09%`**、**AVDR cpCER 降至 `11.56%`**（`arXiv:2505.13971`）。其边界在于需要两阶段先验聚类，不支持亚秒级流式输出，且极短全程重叠插话（1～2 s）若被初级聚类漏召回会缺失对应槽位。

拿到活动后验 $\gamma_{c,\ell}$ 后，**导引源分离（GSS，Boeddeker 等 2018）**将其转化为多通道波束，衔接[第 5 章 §5.9](05_beamforming.md#sec-5-9) 与[第 8 章 §8.4](08_speech-separation.md#sec-8-4) 的 cACGMM。下式为帧级教学闭式版，完整工程版迭代逐时频 cACGMM 甚至能拆开 $100\%$ 全程重叠；防污染依靠两把关键锁：

- **排他性目标掩码 $m_{c,\ell}^{\mathrm{tar}}$**：把双讲帧 $(\gamma_1,\gamma_2)=(0.85,0.86)$ 的目标权重从 $0.85$ 压至 $0.119$，避免干扰混入目标协方差。
- **扣除静默背景底噪 $\hat{\mathbf R}_{vv}$**：防止 Souden MVDR 把会议室空调声当成目标去保护，从而避免 $M=4,\;0\,\mathrm{dB}$ 下目标缩水 $-4.08\,\mathrm{dB}$（[E15-10](#e15-10)）：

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

### 15.6 视觉唇动 ROI、文本生成式 TSE 与四模态互补收官

#### 1. 入门基石 ③：视觉嘴唇 ROI 特征抽取直觉

摄像头拍下的整张高清画面不会直接塞进语音增强网络（背景晃动与光照变化纯属干扰），工程视听前端（Looking to Listen、MuSE、AV-SepFormer、AV-TF-GridNet）统一执行三步**嘴唇 ROI 特征抽取流水线**：

1. **人脸检测与追踪**：在 $25$/$30\,\mathrm{fps}$ 视频流中锁定目标说话人人脸框并跨帧关联身份；
2. **嘴唇感兴趣区域（Lip ROI）裁剪与对齐**：依据面部关键点（嘴角与上下唇中点）仿射对齐并裁剪出紧致嘴唇方块（典型 $88\times 88$ 像素灰度或 RGB 序列）；
3. **时空视觉编码器抽取口型特征**：先过一层 **3D 卷积**捕获连续 3～5 帧嘴唇开合运动速度，再经轻量 **ResNet-18** 与时序卷积（V-TCN）编码为逐帧口型特征序列 $\mathbf E_{\mathrm{lip}}\in\mathbb{R}^{D\times T_{\mathrm{v}}}$，按 §15.2 式(15-3) 交叉注意力或时变 FiLM 注入音频主干。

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

**受控视听滞后机制演示（160 ms 滞后切掉词首辅音）**：

| 受控机制试听样本 | 视觉门控状态 | $1.50$～$1.66\,\mathrm{s}$ 词首能量变化 | 听感要点 |
|---|---|---:|---|
| 1. [零滞后干净双态机制输出](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav) | 同步开启 | **$0.00\,\mathrm{dB}$**（基准） | 第 $1.50\,\mathrm{s}$ 开口声母与起音清晰完整 |
| 2. [视觉唇动滞后 160 ms 反例](../assets/real_audio_clinic/audio/g12_av_lag_160ms_clipped.wav) | 摄像头滞后 $160\,\mathrm{ms}$ | **$-21.94\,\mathrm{dB}$** | 门控晚开导致词首辅音明显缺头 |

遇端杯遮挡嘴唇或侧脸时，必须借逐帧视觉置信度 $\alpha_\ell\in[0,1]$ 在视听掩码 $M_{\mathrm{av}}$ 与纯音频掩码 $M_{\mathrm{audio}}$ 间平滑回退（对数几率版本见 [E15-15](#e15-15)）：

$$M_{\mathrm{fused}}[k,\ell]=\bigl(1-\alpha_\ell\bigr)M_{\mathrm{audio}}[k,\ell]+\alpha_\ell\,M_{\mathrm{av}}[k,\ell].\tag{15-32}$$

![图83：远场视听多模态异构帧率、相机滞后截断与遮挡置信度回退](../figures/fig83_av_asynchrony_occlusion.png)

读图 83 核对三道实测防线：(a) 音频帧索引 $\ell$ 关联最新已到达视频帧，$+120\,\mathrm{ms}$ 滞后使前 9 帧无画可用；(b) $+120\,\mathrm{ms}$ 滞后把 $128\,\mathrm{ms}$ 词首辅音 $100\%$ 截断（标定后应加音频 FIFO 匹配延迟，极低延迟产品改让音频主导词首）；(c) 帧 $\ell=6$～$9$ 挡嘴区未门控红线塌至 $0.04$，置信度门控蓝线稳守 $0.74$～$0.78$。

##### 因果流式音视频 TSE 与遮挡保持（Falcon / AV-TF-GridNet / MoMuSE）

早期高精度视听分离（如 **AV-TF-GridNet**，`arXiv:2310.19644`）虽用 3D-Conv + ResNet-18 唇读前端配合网格主干在 LRS2-2Mix 上取得高保真分离，却存在算力沉重与难以流式低延迟部署的痛点；同时真实视频通话中频繁出现**侧脸、端杯遮挡嘴唇、出画与音画时延漂移**，导致纯唇动前端出现严重掉音。近年两条架构创新攻克了这一落地瓶颈：

- **Falcon（NeurIPS 2026，`arXiv:2610.32749`）**：采用严格因果分块 STFT 与**单通多尺度 T-F 编码—解码器**（避免循环多层叠加延迟），并在训练期引入零推理开销的**编码器空间说话人对比损失**，强推开隐空间中目标与近场干扰余弦距离以抑制泄漏。与因果 AV-TF-GridNet 相比，Falcon 参数量削减 **`91.9%`** 至仅 **`~0.5M`**，计算量暴降 **`20.2×`**，GPU 推理延迟压缩 **`11.1×`** 至 **`~51.3 ms`**。随文发布的 **RealSSA** 基准（涵盖 `1–5` 近场干扰 + `10–15` 远场干扰的仿真与实录集）验证了其真实多干扰场景的因果流式优势。
- **锁定后遮挡保持（Occlusion Retention）与 MoMuSE（`arXiv:2412.08247`）**：纯视觉线索在目标侧脸或口罩遮挡时立即失效。**MoMuSE** 在视频有效且目标清晰发声的帧上，持续提取在线声纹特征并以指数动量记忆更新目标状态 $\vec m_t = \alpha_{\mathrm{mem}}\vec m_{t-1} + (1-\alpha_{\mathrm{mem}})\vec e_t$；一旦视觉置信度骤降或人脸出画，提取器无缝切换至动量声纹记忆接管，显著提升遮挡保持率。在长视频流式部署中，还需叠加音画时钟漂移在线标定与 `150–250 ms` 双态平滑释放门控，防止短暂眨眼或侧头误切话。

![图290：Sound Bubbles 8 ms 距离气泡提取与 Falcon 单通因果视听目标提取架构](../figures/fig290_sound_bubbles_and_falcon_arch.png)

图 290 基于 Chen et al.（*Nature Electronics* 2024）与 Falcon（`arXiv:2610.32749`）独立重绘。(a) 概括 §15.3 的 Sound Bubbles `8 ms` 距离气泡流程；(b) 展示 Falcon 单通因果视听主干与 MoMuSE 遮挡保持。

##### 文本与开放语义条件 TSE：AudioSep、CLAPSep、FlowSep 与 FlowTSE

当用户希望用一句自然语言（如 `"female speech"` 或 `"dog barking"`）而非预先录好的声纹去抠出目标声源时，就进入了**第四模态——文本与开放语义条件提取**：

- **AudioSep（ICLR 2024，`arXiv:2308.04437`）与 CLAPSep（`arXiv:2402.17455`）**：AudioSep 冻结 LAION-CLAP 文本编码器提取 512 维语义嵌入，经 FiLM 调制 30 层 ResUNet 预测幅度掩码与相位残差；依托 **`14,100` 小时**多模态数据训练，在 AudioCaps 达 `7.03 dB` SI-SDRi（`6.45 dB` SI-SDR / `7.68 dB` SDRi），在 Clotho 达 `4.84 dB` SI-SDR / `6.51 dB` SDRi。**CLAPSep** 复用 CLAP 音频与文本双先验大幅降本，并支持“正向保留 + 负向抑制”（如保留人声同时减去掌声）复合查询。
- **FlowSep（ICASSP 2025，`arXiv:2409.07614`）与 FlowTSE（`arXiv:2505.14465`）**：将条件流匹配（Conditional Flow Matching）引入目标提取。FlowSep 在隐空间沿直线流轨迹解码自然语言查询目标声源；**FlowTSE** 则用 22 层 DiT（`16` 头、$D=1024$）以混合与注册 100 维 Log-Mel 为条件积分生成干净目标 Mel 谱，并用**混合复数 STFT 条件的相位 Vocos 声码器**锁定目标相位——在 Libri2Mix 上把生成式 TSE 的波形级 SI-SDR 从无相位声码器的 **`-25.64 dB`** 暴拉至 **`+10.81 dB`**。需要注意，纯文本语义无法区分语义标签相同的两位个体（如两名同时演讲的男性），且生成式 TSE 在极低信干比（`SIR < -10 dB`）下仍有音节幻觉风险，离线算力也显著高于判别轻量模型。

```text
[路径 1: Falcon 因果流式 AV-TSE (~0.5M, ~51.3 ms, 编码器对比防漏)]
唇部视频 V:[B,T_v,..] -> 轻因果视觉编码器 -> 对齐帧特征 V_t
音频 x -> 因果 STFT -> 单通多尺度 T-F 编码 -> 跨模态融合 -> 解码 -> ŷ
                         |-> [仅训练期, 零推理开销] 空间说话人对比损失
                         +-> [遮挡回退 MoMuSE] 声纹动量记忆 m_t 接管

[路径 2: FlowTSE 流匹配 + 复谱相位 Vocos (SI-SDR -25.64 -> +10.81 dB)]
注册 M_e + 混合 M_x + 高斯噪 z_0 -> 22 层 DiT 速度场 v_θ (AdaLN 时间 t)
  -> Euler ODE 积分得干净目标 Mel M̂_s:[B,T_x,100]
  -> [相位条件 Vocos(M̂_s, 原始混合复谱 X_complex)] -> 24 kHz 波形 ŷ
```

##### G12 主听诊台：FlowSep 官方文本条件提取配对与 LOCATA Task 2 真双人盲对照（5 WAV + 5 WebP）

下表完整接入本章 **G12 零 Oracle 真实音频主听诊台**（$16\,\mathrm{kHz}$，同组共用导出增益 `1.7825`），前 3 轨直接取自 FlowSep / AudioSep 官方演示页真实多事件混合与配对输出，后 2 轨取自 LOCATA Task 2 真实房间 DICIT 阵列双人重叠物理录音的盲分离对照（完整元数据与校验见[实测指标清单](../assets/real_audio_clinic_v3/MANIFEST.json)）：

| G12 主听诊台音轨 | 来源层级与算法 | 时长 / RMS（dBFS） | 实测关键指标与听感剖析 |
|---|---|---:|---|
| 1. [FlowSep 官方真实多事件混合](../assets/real_audio_clinic_v3/audio/g12_flowsep_demo_mix.wav) | 官方 Demo 原始复杂混合 | `5.0 s` / `-14.74` | SRMR 清晰度 **`1.59 dB`**，多类真实声源重叠交织 |
| 2. [FlowSep 文本条件目标提取输出](../assets/real_audio_clinic_v3/audio/g12_flowsep_demo_target.wav) | FlowSep 条件流匹配文本查询输出 | `5.0 s` / `-32.07` | SRMR 升至 **`4.36 dB`**（净升 `+2.77 dB`），清晰听出目标事件剥离效果与轻量残余边界 |
| 3. [FlowSep 官方配对目标源参考](../assets/real_audio_clinic_v3/audio/g12_flowsep_demo_contrast.wav) | 官方配对参考轨（仅作听诊对照） | `5.0 s` / `-25.18` | SRMR **`8.34 dB`**，提供真实保真上限参照 |
| 4. [LOCATA T2 真实双人盲分离目标流](../assets/real_audio_clinic_v3/audio/g12_real_mix_blind_target.wav) | LOCATA Task 2 4 麦盲 AuxIVA（0 Oracle） | `4.5 s` / **`-20.48`** | 真实房间混响下提取出的目标说话人流（导出前 `-25.50 dBFS`） |
| 5. [LOCATA T2 对应非目标干扰流](../assets/real_audio_clinic_v3/audio/g12_real_mix_blind_nontarget.wav) | 同段真实录音剥离出的非目标流 | `4.5 s` / **`-23.27`** | 较目标流低 **`2.79 dB`**（导出前 `-28.29 dBFS`），建立真实房间目标/非目标空间听感对照 |

![G12 样本 1：FlowSep 官方真实多事件混合输入波形与语谱图](../assets/real_audio_clinic_v3/plots/g12_flowsep_demo_mix.webp)

![G12 样本 2：FlowSep 自然语言文本条件提取输出（SRMR 4.36 dB）波形与语谱图](../assets/real_audio_clinic_v3/plots/g12_flowsep_demo_target.webp)

![G12 样本 3：FlowSep 官方配对目标源参考轨（SRMR 8.34 dB）波形与语谱图](../assets/real_audio_clinic_v3/plots/g12_flowsep_demo_contrast.webp)

![G12 样本 4：LOCATA Task 2 真实双人混合盲分离目标流（-20.48 dBFS）波形与语谱图](../assets/real_audio_clinic_v3/plots/g12_real_mix_blind_target.webp)

![G12 样本 5：LOCATA Task 2 对应非目标干扰流（-23.27 dBFS）波形与语谱图](../assets/real_audio_clinic_v3/plots/g12_real_mix_blind_nontarget.webp)

#### 3. 四模态条件线索（声纹 + 空间距离 + 视觉唇动 + 文本语义）互补收官总表

| 条件线索 | 物理/语义抓手与代表架构 | 杀手级优势 | 物理或语义失效死角 | 工程互补搭档 |
|---|---|---|---|---|
| **① 音频声纹条件**（§15.2） | 单位球余弦 + FiLM/跨注意力 + 双态损失（WeSep / TEA-PSE 3.0 / CIENet） | 不怕同方向遮挡，单麦即可工作 | 同性别近似音色、感冒/短注册、注册串音（[E15-14](#e15-14)） | 叠空间方向/距离锚点 + 排他门控注册池化 |
| **② 空间几何与距离气泡**（§15.3） | 近场球面波曲率 + 跨麦 IPD/ILD 或微结构（Sound Bubbles / SonicSieve） | 免注册，可切开同向 $0^\circ$ 远近人，`<= 10 ms` 端侧实时 | 小孔径/低频 $\mathrm{WNG}\propto d^4$ 暴跌，硬墙强早反射虚源 | 低频切回一阶波束，或联合声纹/骨导传感器 |
| **③ 视觉唇动条件**（§15.6） | 嘴唇 ROI + 3D-CNN/ResNet + 因果多尺度融合（Falcon / MoMuSE） | 彻底免疫强混响与纯声学串音 | 端杯遮挡、侧脸、相机 $+120\,\mathrm{ms}$ 滞后吃字 | 音频 FIFO 对齐 + 式(15-32) 回退 + MoMuSE 声纹动量 |
| **④ 文本与开放语义条件**（§15.6） | CLAP 文本/音例嵌入 + 条件流匹配（AudioSep / CLAPSep / FlowSep / FlowTSE） | 零注册按语义自由筛选任意声源，支持正/负提示 | 无法区分同类标签的多个体（如两位男性），低 SIR 生成幻觉 | 与声纹/空间锚点组合，实时端侧用判别轻主干 |

![图260：声纹、方向距离、视觉与语义四模态条件目标说话人提取统一融合框架](../figures/fig260_four_modality_tse_fusion_flow.png)

图 260 将声纹、近场距离气泡、视觉唇动与文本语义四类线索收束至统一框架。四路线索经 Concat、FiLM 或交叉注意力注入主干，分流至判别式或生成式 FlowTSE 分支，并由双态静音损失抑制缺席泄漏。

<a name="sec-15-7"></a>

### 15.7 多人会议转写架构、主流基准与全双工语音大模型前端 `[★★ 进阶选读]`

多人会议转写主要有三条路线（图 115(b)）：**模块化级联（`TS-VAD → GSS → 单人 ASR`）**、**序列化联合输出（`SOT`，单解码器插 `<sc>` 切换符）**与**日志条件大模型（`DiCoW / SE-DiCoW`，帧级四态掩码直驱 Whisper）**。评测词错率用[第 11 章 §11.2](11_selection-guide.md#sec-11-2) 统一的 `cpWER` / `tcpWER`：一本 **10 词会议账本**即可看清串槽双倍惩罚——甲说 6 词、乙说 4 词，识别全对却把甲的 3 词错贴给乙，原轨计 3 删、错轨计 3 插，瞬间飙出 **$60\%$ `cpWER`**。

**DiCoW v3.3 与 SE-DiCoW：STNO 四态时间掩码与 FDDT 调制 Whisper 数据流**

传统单麦远场（SDM）场景无法施展多麦 GSS，而 SOT 又易丢失预训练大模型的强语言先验并出现时间戳漂移。**DiCoW v3.3**（`arXiv:2501.00114`，*CSL* 2026）与 **SE-DiCoW**（`arXiv:2601.19194`，ICASSP 2026）绕开显式声纹注册，把上游日志（如 DiariZen）输出的 $S$ 名说话人逐帧概率 $p_{t,j}\in[0,1]$（对齐 Whisper 50 Hz / 20 ms 帧率）转化为针对目标说话人 $k$ 的四类互斥完备概率 **STNO**（静音 $S_t$、目标单讲 $T_t$、目标重叠 $O_t$、仅非目标 $N_t$）：

$$\begin{aligned}
S_t &= \prod_{j=1}^{S}(1-p_{t,j}), &
T_t &= p_{t,k}\prod_{j\ne k}(1-p_{t,j}),\\
O_t &= p_{t,k}\!\left(1-\prod_{j\ne k}(1-p_{t,j})\right), &
N_t &= (1-p_{t,k})\!\left(1-\prod_{j\ne k}(1-p_{t,j})\right),
\end{aligned}$$

四项精确满足恒等归一化 $S_t+T_t+O_t+N_t \equiv 1$。随后在 Whisper 编码器第 $l$ 层隐状态 $\vec z_t^l\in\mathbb R^d$ 处施加 **FDDT（帧级日志依赖变换）**四态仿射凸组合：

$$\hat{\vec z}_t^l = (\mathbf W_S^l\vec z_t^l+\vec b_S^l)\,S_t + (\mathbf W_T^l\vec z_t^l+\vec b_T^l)\,T_t + (\mathbf W_N^l\vec z_t^l+\vec b_N^l)\,N_t + (\mathbf W_O^l\vec z_t^l+\vec b_O^l)\,O_t.$$

训练起步强制设 $\mathbf W_T^l=\mathbf I_d,\ \vec b_T^l=\vec 0$ 以零失真透传 Whisper 原表征，同时把 $\mathbf W_S^l,\mathbf W_N^l$ 零初始化抑制非目标帧，并在解码器施加 QKb 负偏置抑制幻觉复读。若窗口几乎全程处于多人重叠（$O_t\approx 1$），**SE-DiCoW** 自动从同场会议截取目标 $k$ 纯度 $T_t$ 最高的非重叠段作**零人工注册的自注册特征 $\mathbf E_{\mathrm{self}}$**，经跨注意力注入编码器各层，在 Libri3Mix 重度三人重叠上较初版 DiCoW 降错 **`> 70%`**。

```text
16 kHz 长会议录音 -> 上游日志 (DiariZen / Sortformer) -> 帧概率 p_{t,j}
                        |-> 构造目标 k 四态掩码 STNO:[B, 1500, 4]
                        |-> [SE-DiCoW] 截高纯度单讲段 -> E_self (缓存)
30s Log-Mel [128,3000] -> Whisper 2xConv1d (50 Hz, T=1500) -> 第 l 层:
  1) FDDT 仿射: z_hat^l = sum_{c in {S,T,N,O}} (W_c^l z^l + b_c^l)*c_t
  2) [SE-DiCoW] CrossAttn(Q=z_hat^l, K=E_self, V=E_self) -> 破重叠歧义
  3) 原生 Whisper Transformer Self-Attention + FFN
  -> Whisper Decoder (QKb 抑非目标帧) -> 目标 k 时间戳转写 -> tcpWER
```

![图261：DiariZen、Sortformer v2 说话人日志与 SE-DiCoW 目标条件转写会议全管线](../figures/fig261_diarization_sedicow_meeting_flow.png)

图 261 串联现代多通道日志引擎、STNO 四态概率掩码与 FDDT 条件化转写全流程。上游日志输出经 STNO 与可选多通道 GSS 衔接至 Whisper 各层 FDDT 仿射调制，再由 SE-DiCoW 自注册特征抑制重叠串词。

**主流会议基准同底座对照（AMI / AliMeeting / NOTSOFAR-1 / CHiME-8 / MISP）**

横向对比会议日志与多说话人转写系统时，必须把 **DER（严格标明 `0 s collar` 含重叠）** 与 **cpWER / tcpWER（标明 `5 s collar` 与 ASR 底座规模）** 分账对照，避免跨口径混比：

| 公开会议基准 | 物理录型与场景痛点 | 评测口径 | 代表系统与截至 2026-12-25 权威实测成绩 |
|---|---|---|---|
| **AMI（SDM / MDM）** | 8 麦圆阵 + 单麦远场，4 人职场会议 | DER（`0 s` collar） / tcpWER（`5 s`） | 日志：pyannote 3.1 `22.4%` → `community-1` `19.9%` → **DiariZen-s80 `13.9%`**；转写（Whisper-large-v3-turbo 底座）：掩码基线 `52.8%` → DiCoW v3.3 `18.7%` → **SE-DiCoW `18.5%`** |
| **AliMeeting（Far）** | 8 麦圆阵中文高重叠会议（重叠率 `~40%–42%`） | DER（`0 s` collar） | pyannote 3.1 `24.4%` → `community-1` `20.3%` → **DiariZen-Large-s80 `10.8%`**（多麦 8-ch TS-VAD 路线可达 `~3%–5%`） |
| **NOTSOFAR-1** | 7 麦圆阵 + 商业单麦，4–8 人自然办公辩论 | tcpWER（`5 s` collar） | 单通道 Small-SC：掩码基线 `61.6%` → DiCoW v3.3 `26.6%` → **SE-DiCoW `26.2%`**；多通道 Eval：官方基线 `41.4%` → **USTC-NERCSLIP 级联 `10.8%–22.2%`**（视子轨） |
| **CHiME-8 DASR** | 跨 4 异构多麦场景（禁硬编码几何） | Eval Macro tcpWER（`5 s`） | 冠军多设备级联 **STCON `20.24% / 19.86%`**（Dev `21.3%`）；联动多系统投票进一步降错 |
| **MISP 2025** | 6 麦线阵 + 多视角高清相机中文家居会议 | AVSD DER / AVDR cpCER | 多通道视听 **MC-NSD-MS2S** 路线推动冠军 **AVSD DER `8.09%`**、**AVDR cpCER `11.56%`**（`2505.13971`） |
| **DIHARD III / VoxConverse** | 11 域极难单麦（1–9 人） / 野外视听（1–21 人） | DER（`0 s` collar） | 离线 **DiariZen-s80**：DIHARD III **`14.5%`** / VoxConverse **`9.1%`**；在线流式 **Streaming Sortformer v2**（`1.04 s`）：DIHARD III（$\le 4$ 人）**`14.49%`**（$\ge 5$ 人升至 `40.74%–42.22%`） |
| **CHiME-9 MCoRec** | 单室 8 人 4 组并行对话（最高 `100%` 重叠 + 360° 视频） | AVSD + 对话分组 + tcpWER | 突破单组 $\le 2$ 重叠上限，检验 360° 视觉 + 多麦空间分组与大槽位日志联合极限（`2510.23276`） |

![图291：DiariZen-Large-s80、Streaming Sortformer v2 与 SE-DiCoW STNO+FDDT 三联架构](../figures/fig291_diarizen_sortformer_dicow_arch.png)

图 291 基于 Han et al.（2025）、Park et al.（2025）与 Polok et al.（2026）独立重绘三套代表会议系统。(a) 为剪枝 WavLM 加 Powerset/VBx 离线高精度方案，(b) 为 AOSC/FIFO 亚秒流式方案，(c) 为 STNO/FDDT 驱动的自注册会议转写结构。

<a id="same-meetings-transcript-scoring"></a>

在 NOTSOFAR-1 dev-set-2 上，BUT/JHU 多通道 `日志 + GSS + Whisper Medium` 取得 `29.6%` tcpWER，优于同组 `FDDT + Whisper Large`（`33.2%`）。在 AMI ES2011a 三段双人重叠远场切片（$48.21\,\mathrm{s}$、$150$ 参考词）上的离线实测同样印证了空间增强与活动裁段的必要性。下表前三行共享 Whisper Tiny 底座用于检验 GSS 与裁段收益，后两行分别采用 Whisper Small 与更大底座加标注活动，跨行比对时须计入模型规模与 RTF 差异：

| 离线处理方式 | 插入 / 删除 / 替换 | cpWER | 计算耗时（s） | RTF |
|---|---:|---:|---:|---:|
| 原单麦按活动裁段 → Whisper Tiny | 23 / 14 / 46 | 55.3% | 11.73 | 0.24 |
| 两麦 GSS 后按活动裁段 → Whisper Tiny | 12 / 15 / 38 | **43.3%** | 32.64 | 0.68 |
| 两麦 GSS 后不裁段整段送入 → Whisper Tiny | 103 / 14 / 41 | **105.3%** | 24.76 | 0.51 |
| 单麦 ESPnet Whisper Small SOT | 7 / 6 / 21 | 22.7% | 38.92 | 0.81 |
| 单麦 DiCoW v3.3（标注活动） | 2 / 8 / 15 | 16.7% | 158.18 | 3.28 |

选型结论十分直接：需要留存各人可听波形人工复核、替换热词或已配备标定多麦阵列时，首选 `DiariZen/MC-NSD-MS2S + WPE + GSS + 单人 ASR`；单通道远场且算力充足时优先权衡 `DiariZen + SE-DiCoW`（并注意后者依赖上游日志且受限于 30 s 窗离线/块级延迟）。

**全双工与空间原生语音大模型前端新范式（Moshi / Qwen3–3.8-Omni / Freeze-Omni / Spatial-AST / BAT）**

2024–2026 年，智能语音交互正从“半双工级联（`VAD → ASR → 文本 LLM → TTS`，响应延迟 `1.5–4.0 s`）”跃迁为**原生全双工与空间音频大模型**。代表模型包括采用 12.5 Hz / `80 ms` 帧 Mimi 编解码器与三轨并行自回归的 **Moshi**（`arXiv:2410.00037`，理论 `160 ms` / L4 实测 `~200 ms`），采用 Thinker-Talker 双轨与 TMRoPE 的 **Qwen2.5 / Qwen3 / Qwen3.5–3.8-Omni**（`arXiv:2503.20215`、`2509.17765`、`2604.15804`、`2609.25611`），其中 Qwen3-Omni 冷启动理论首包低至 **`234 ms`**，采用冻结文本底座配块级状态头的 **Freeze-Omni**（`arXiv:2411.00774`，实验 `~745 ms`），以及 **StepAudio 3 Realtime**（`arXiv:2609.14005`）、**LLaMA-Omni 2**（`arXiv:2505.02625`）与面向三维空间声景推理的 **Spatial-AST / BAT**。这一范式对前端麦克风阵列提出五大颠覆性要求：

1. **毫秒级全双工打断（Barge-in）与防自打断状态机**：模型边播音（含笑声、叹气与情感起伏）边实时聆听，哪怕外放漏出 `-20 dB` 的 `100 ms` 残余回声，都会触发**自打断死循环（Self-Interruption Loop）**。前端必须用**硬件同源时钟 WebRTC AEC3** + 轻量非线性 RES（Align-ULCNet `2410.13620` / EchoFree `2508.06271`）先压回声，再由超轻量声学 VAD（**TEN-VAD**，`306 KiB`、`RTF < 0.015`）叠加 **Echo Guard 动态门限护盾**，在系统播音态按远端参考能量 $E_{\mathrm{ref}}[\ell]$ 与实时 $\widehat{\mathrm{ERLE}}[\ell]$ 动态抬高触发门限：

$$\theta_{\mathrm{vad}}^{\mathrm{eff}}[\ell] = \mathrm{clip}\!\Big(\theta_0 + \kappa_{\mathrm{eg}}\cdot\max\!\big(0,\,E_{\mathrm{ref}}[\ell]-E_{\mathrm{ref,min}}-\widehat{\mathrm{ERLE}}[\ell]\big) + \kappa_{\mathrm{dt}}\cdot\mathbb{I}(\mathrm{ERL}_{\mathrm{low}}),\,\theta_0,\,0.95\Big).$$

疑似打断时先做 `6 dB` 闪避并宽限 `150–300 ms`，交由轻量语义回合模型（Pipecat **Smart Turn v3** ONNX 或 LiveKit Turn Detector）区分“附和词（嗯/好的 → Keep）”与“真抢话（Yield）”；一旦确认 Yield，客户端必须在 **`< 20 ms`** 内本地清零扬声器环形缓冲止音，同时经 WebRTC DataChannel 异步发送 `response.cancel`。

2. **保护神经音频 Codec 离散词元，避免过度单通道降噪**：Moshi 的 **Mimi**、**EnCodec** 与 **Qwen Audio Tokenizer** 直接把连续波形量化为多码本离散声学词元，依赖呼吸、笑声、停顿与高频谐波做情感与回合理解。传统激进单通道谱减或重度黑箱降噪会把音频压成平滑机械音、切掉词首清辅音并破坏 Codec 词元分布。因此全双工前端坚持**线性多麦空间波束为主 + 轻度保真残余抑制 + 观测加回（OA）地板 `0.10–0.16`**，宁留极轻自然底噪也绝不削伤副语言线索。

3. **空间方位角与距离元信息直通空间音频大模型（Spatial-AST / BAT）**：传统单路混合送云端会把阵列测出的空间方位、仰角与距离全部抹平。面对 **Spatial-AST**、**BAT** 与结合 DCASE 3D SELD / **SAID**（`arXiv:2609.31492`）的空间多模态大模型，前端阵列应同步输出两路信息：一路是锁定近场主说话人（结合 Sound Bubbles 或空间扇区屏蔽电视与路人）的高保真波形或双耳/FOA 多通道流；另一路是结构化空间元数据（声源方位角 $\hat\theta$、仰角 $\hat\phi$、估计距离 $\hat r$ 与活跃轨道 ID），让大模型直接理解多声源空间布局。

4. **端到端五级流式延迟红线与缓冲预算（目标口到口 TTFA `200–350 ms`）**：媒体传输采用 **WebRTC UDP + Opus 20 ms 帧 + PLC/FEC**，避开 TCP WebSocket 弱网队头阻塞；端侧音频前端须满足同源时钟硬件取参考（消除 OS 缓冲漂移）、选用高 AOP（$\ge 130\,\mathrm{dB\ SPL}$）MEMS 防外放振膜削波，并按 Full-Duplex-Bench（`arXiv:2503.04721`、`2507.23159`）联合验收停止延迟、TTFA 与 Yield/Keep 准确率。

5. **五态防自打断闭环与端到端延迟对账**：

```text
[五级全双工硬件前端与五态防自打断闭环 (目标 TTFA 200-350 ms)]
① 硬件同源采集 + AEC3 + 线性波束/距离气泡 (12-20 ms) -> 高 AOP + 闭环 Ref
② 端侧 TEN-VAD (306 KiB, RTF<0.015) + 轻 RES/OA 0.10-0.16 (10-16 ms)
③ Echo Guard 抬升 θ_vad^eff + Smart Turn v3 判 Keep/Yield (15-40 ms 并行)
   ├─ 附和/咳嗽/残余回声 (Keep) -> 保持播音, 恢复正常音量
   └─ 真抢话 (Yield) -> 本地 <20 ms 清播音 RingBuffer + 发 response.cancel
④ WebRTC UDP (Opus 20 ms + PLC/FEC) + 空间元数据 (θ, φ, r) 上行 (20-60 ms)
⑤ 全双工 Speech LLM 首包推理 + 流式发声 (120-220 ms) -> 下行外放回环
```

| 旗舰全双工模型 | 架构与音频编码机制 | 报告首包 / 端到端延迟 | 打断机制与前端关键约束 |
|---|---|---|---|
| **Moshi**（`2410.00037`） | 7B Temporal+Depth Transformer 三轨并行；**Mimi** `80 ms` 编解码器 | 理论 **`160 ms`**；L4 实测 **`~200 ms`** | 原生双轨随时重叠打断；外放必配客户端 AEC3 + OA 保真防回灌自打断 |
| **Qwen3–3.8-Omni**（`2509.17765` / `2609.25611`） | **Thinker-Talker** 双轨 + TMRoPE + 因果 ConvNet / 滑窗 DiT | Qwen3-Omni 冷启动理论 **`234 ms`** | Thinker 持续监听多模态流，Talker 低延迟流式吐包并支持瞬时中断 |
| **Freeze-Omni**（`2411.00774`） | 冻结文本 LLM + 三阶段前缀微调 + **块级对话状态头** | 实验 **`~745 ms`**（含路由约 `~1.2 s`） | 状态头逐块判定继续听/可插话/立即打断，保住文本智力 |
| **StepAudio 3 Realtime**（`2609.14005`） | **Think-While-Speaking** 思维与发声并行循环 | 实时低延迟流式（Full-Duplex Bench `98.9`） | 播音期间持续并行评估外部抢话与语境变化 |
| **LLaMA-Omni 2**（`2505.02625`） | 语音编码 + 适配器 + `0.5B–14B` LLM + 自回归流式解码器 | v1 `226–346 ms`；v2 **`540–580 ms`** | 边生成文本边流式合成，全双工打断依赖前端 VAD 与 Cancel 信令 |

![图292：全双工与空间原生语音大模型三轨硬件接口及 TTFA 延迟拆解](../figures/fig292_fullduplex_speech_llm_interface.png)

图 292 基于 Moshi、Qwen3-Omni、Freeze-Omni 与 Spatial-AST 相关研究独立重绘。(a) 拆解保真音频、打断控制与空间元数据三轨硬件接口；(b) 对照半双工级联与原生全双工架构的端到端首字延迟（TTFA）构成。

**G15 主听诊台：全双工密集双讲防自打断与 OA 地板保真对照（3 WAV + 3 WebP）**

下面直接试听本章 **G15 真实全双工打断主听诊台**。本组源自 Microsoft AEC-Challenge ICASSP 2022 真实密集双讲录音，`6.0 s`、$16\,\mathrm{kHz}$，同组共增益 `1.4011` 且零 Oracle，完整校验见[实测指标清单](../assets/real_audio_clinic_v3/MANIFEST.json)。对比“裸麦自打断”、“盲 `160 ms` PBFDAF AEC（盲锁延迟 `3415` 采样、盲 DTD 节流 `44.5%`、盲 ERLE `2.56 dB`）+ 能量/谱平坦度门控 + **OA `0.16` 地板**”与“**`0.02` 地板过激硬门控**”的清晰差异：

| G15 主听诊台音轨 | 处理配置与地板参数 | RMS（dBFS） | 活跃保留占比 | 听感与语音大模型词元影响 |
|---|---|---:|---:|---|
| 1. [G15-1 无 AEC 原始麦裸流](../assets/real_audio_clinic_v3/audio/g15_fullduplex_raw_mic.wav) | 无 AEC 裸拾音（远端活跃占 `30.0%`） | `-19.76` | — | 远端外放清晰混入麦端，直接触发下游 VAD 自打断死循环 |
| 2. [G15-2 盲 AEC + 谱平坦度门控 + OA `0.16`](../assets/real_audio_clinic_v3/audio/g15_aec_plus_oa_bargein_gate.wav) | 盲 `160 ms` AEC + 10 帧释放 + **OA 地板 `0.16`** | `-21.38` | **`56.3%`** | 稳健抑制远端播报同时完整保留人声谐波、词首与副语言自然度 |
| 3. [G15-3 过激硬门控反例（地板 `0.02`）](../assets/real_audio_clinic_v3/audio/g15_over_aggressive_gate_hurt.wav) | 同线性 AEC + 2 帧短释放 + **高门限 `0.02` 地板** | `-21.96` | **`37.4%`** | 底噪虽死寂，但活跃段被生硬砍去近 19 个百分点，切伤词首清辅音与轻声呼吸 |

![G15 样本 1：无 AEC 全双工高重叠双讲裸麦（自打断风险）波形与语谱图](../assets/real_audio_clinic_v3/plots/g15_fullduplex_raw_mic.webp)

![G15 样本 2：盲 160 ms AEC + 谱平坦度防自打断门控 + OA 0.16 保真（活跃保留 56.3%）波形与语谱图](../assets/real_audio_clinic_v3/plots/g15_aec_plus_oa_bargein_gate.webp)

![G15 样本 3：过激硬门控反例（0.02 地板，活跃骤降至 37.4% 切伤词首与副语言）波形与语谱图](../assets/real_audio_clinic_v3/plots/g15_over_aggressive_gate_hurt.webp)

<a name="sec-15-8"></a>

### 15.8 工程排障清单与选型核查

立项选型可先对齐全书总决策树[第 11 章 §11.2 图 108](11_selection-guide.md#sec-11-2)，线上排障直接查下表：

| 线上故障现象 | 高概率物理或算法根因 | 定量核查与修复动作 |
|---|---|---|
| 目标沉默时频频冒出旁人碎语 | 仅用尺度不变 SI-SDR 或训练集缺沉默片 | 保持 `10%–25%` 目标沉默片，启用式(15-6) 双态地板损失并分段计算 |
| 目标开口轻声/感冒时被整体静音吞字 | 门控阈值过严或沉默惩罚过重诱发**静音塌缩** | 放宽门控迟滞门限、控缺席样本 `<= 25%` 并结合空间锚点避免单点一票否决 |
| 单人讲话时 `s / sh / f` 清辅音发虚 | 双槽网络单人过切分把清擦音分流次槽 | 部署式(15-8) 零重叠能量比旁路（如 `-18 dB`）合并次槽 |
| 开距离气泡后底噪嘶嘶暴涨 | 阵元孔径落于夫琅禾费边界之外（$r_1\gg r_F$），$\mathrm{WNG}\propto d^4$ 崩塌 | 绘制式(15-17) 全频 WNG，低频加式(15-18) 正则或改跨头多麦神经气泡 |
| 多人会议 DER 卡在 $20\%$～$30\%$ 下不去 | 后端仍用硬单标签聚类，锁死在式(15-24) 重叠漏检下界 | 升级为 Powerset（pyannote/DiariZen）、EEND-EDA 或 MC-NSD-MS2S |
| 流式日志在 5 人以上会议突然大面积漏人 | 使用硬限 4 槽位的 Streaming Sortformer v2 | 4 人以下走 Sortformer（`0.32–1.04 s`），大型圆桌切回 DiariZen 或全局聚类 |
| 视听前端停顿后首字前半截被切掉 | 相机管线正滞后 $+80$～$+150\,\mathrm{ms}$ 读到闭嘴旧帧 | 拍手闪光标定 $\Delta t_{\mathrm{av}}$ 并加音频 FIFO 缓冲，遮挡配式(15-32) 与 MoMuSE 动量记忆 |
| 目标沉默时固定漏出邻座同事整句 | 注册录音混入插话，纯能量 VAD 池化污染模板 | 按式(15-27) 与 [E15-14](#e15-14) 施加排他门限净化注册缓冲 |
| 全双工语音大模型外放笑声时频繁自打断 | 扬声器非线性残余回声击穿裸 VAD 触发 `CancelFrame` | 硬件闭环取 Ref 跑 AEC3 + 轻 RES + Echo Guard 动态门限 + Smart Turn v3 区分 Keep/Yield |
| 接降噪前端后语音大模型情感失真或吞词头 | 过激单通道谱减或低地板硬门控摧毁 Mimi/Qwen 词元分布 | 降级为线性多麦波束 + 轻保真 RES，留足 `0.10–0.16` 观测加回（OA）地板（见 G15） |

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

**条件调制、声纹骨干与四模态目标说话人提取**

- Perez, E., Strub, F., de Vries, H., Dumoulin, V., & Courville, A. (2018), *FiLM: Visual Reasoning with a General Conditioning Layer*, AAAI 2018（[arXiv:1709.07871](https://arxiv.org/abs/1709.07871)）。
- Snyder, D., Garcia-Romero, D., Sell, G., Povey, D., & Khudanpur, S. (2018), *X-Vectors: Robust DNN Embeddings for Speaker Recognition*, ICASSP 2018, pp. 5329–5333（[DOI](https://doi.org/10.1109/ICASSP.2018.8461375)）。
- Desplanques, B., Thienpondt, J., & Demuynck, K. (2020), *ECAPA-TDNN: Emphasized Channel Attention, Propagation and Aggregation in TDNN Based Speaker Verification*, Interspeech 2020（[arXiv:2005.07143](https://arxiv.org/abs/2005.07143)）。
- Chen, S., et al. (2022), *WavLM: Large-Scale Self-Supervised Pre-Training for Full Stack Speech Processing*, *IEEE JSTSP*, 16(6), 1505–1518（[DOI](https://doi.org/10.1109/JSTSP.2022.3188113)）。
- Žmolíková, K., Delcroix, M., Ochiai, T., Kinoshita, K., Černocký, J., & Yu, D. (2023), *Neural Target Speech Extraction: An Overview*, *IEEE Signal Processing Magazine*, 40(3), 8–29（[DOI](https://doi.org/10.1109/MSP.2023.3240008)）。
- Žmolíková, K., et al. (2019), *SpeakerBeam: Speaker Aware Neural Network for Target Speaker Extraction in Speech Mixtures*, *IEEE JSTSP*, 13(4), 800–814（[DOI](https://doi.org/10.1109/JSTSP.2019.2922820)）。
- Wang, Q., et al. (2019), *VoiceFilter: Targeted Voice Separation by Speaker-Conditioned Spectrogram Masking*, Interspeech 2019（[arXiv:1810.04826](https://arxiv.org/abs/1810.04826)）。
- Delcroix, M., et al. (2020), *Improving Speaker Discrimination of Target Speech Extraction With Time-Domain SpeakerBeam*, ICASSP 2020（[DOI](https://doi.org/10.1109/ICASSP40776.2020.9054683)；[arXiv:2001.08378](https://arxiv.org/abs/2001.08378)）。
- Ge, M., Xu, C., Wang, L., Chng, E. S., Dang, J., & Li, H. (2020), *SpEx+: A Complete Time Domain Speaker Extraction Network*, Interspeech 2020（[arXiv:2005.04686](https://arxiv.org/abs/2005.04686)）。
- Jenrungrot, T., Jayaram, V., Seitz, S. M., & Kemelmacher-Shlizerman, I. (2020), *The Cone of Silence: Speech Separation by Localization*, NeurIPS 2020（[arXiv:2010.06007](https://arxiv.org/abs/2010.06007)）。
- Borsdorf, M., Xu, C., Li, H., & Schultz, T. (2021), *Universal Speaker Extraction in the Presence and Absence of Target Speakers for Speech of One and Two Talkers*, Interspeech 2021, pp. 1469–1473（[DOI](https://doi.org/10.21437/Interspeech.2021-1939)）。
- Delcroix, M., et al. (2022), *Listen only to me! How well can target speech extraction handle false alarms?*, Interspeech 2022, pp. 216–220（[DOI](https://doi.org/10.21437/Interspeech.2022-11252)；[arXiv:2204.04811](https://arxiv.org/abs/2204.04811)）。
- Veluri, B., Itani, M., Chan, J., Yoshioka, T., & Gollakota, S. (2023), *Semantic Hearing: Programming Acoustic Scenes with Binaural Hearables*, ACM UIST 2023（[DOI](https://doi.org/10.1145/3586183.3606779)）。
- Ju, Y., et al. (2023), *TEA-PSE 3.0: Tencent-Ethereal-Audio-Lab Personalized Speech Enhancement System For ICASSP 2023 DNS Challenge*, ICASSP 2023（[arXiv:2303.07704](https://arxiv.org/abs/2303.07704)）。
- Yu, J., Chen, H., Luo, Y., Gu, R., & Weng, C. (2023), *High Fidelity Speech Enhancement with Band-split RNN*, Interspeech 2023, pp. 2483–2487（[DOI](https://doi.org/10.21437/Interspeech.2023-1433)）。
- Zhao, S., et al. (2024), *MossFormer2: Combining Transformer and RNN-Free Recurrent Network for Enhanced Time-Domain Monaural Speech Separation*, ICASSP 2024（[arXiv:2312.11825](https://arxiv.org/abs/2312.11825)；[ClearerVoice-Studio](https://github.com/modelscope/ClearerVoice-Studio)）。
- Yang, Y., et al. (2024), *Target Speaker Extraction by Directly Exploiting Contextual Information in the Time-Frequency Domain* (CIENet), ICASSP / *IEEE/ACM TASLP* 2024（[arXiv:2402.17146](https://arxiv.org/abs/2402.17146)）。
- Gu, R., & Luo, Y. (2024), *ReZero: Region-Customizable Sound Extraction*, *IEEE/ACM TASLP*, 32, 2576–2589（[DOI](https://doi.org/10.1109/TASLP.2024.3393713)）。
- Quan, C., & Li, X. (2024), *SpatialNet: Extensively Learning Spatial Information for Multichannel Joint Speech Separation, Denoising and Dereverberation*, *IEEE/ACM TASLP*, 32, 1310–1323（[DOI](https://doi.org/10.1109/TASLP.2024.3357036)）。
- Wang, S., et al. (2024 / 2026), *WeSep: A Modular and Cue-Composable Framework for Target Speaker Extraction*（[arXiv:2409.15799](https://arxiv.org/abs/2409.15799)；[arXiv:2607.27436](https://arxiv.org/abs/2607.27436)；[GitHub](https://github.com/wenet-e2e/wesep)）。
- Zeng, B., & Li, M. (2025), *USEF-TSE: Universal Speaker Embedding Free Target Speaker Extraction*, *IEEE TASLP*, 33, 2110–2124（[arXiv:2409.02615](https://arxiv.org/abs/2409.02615)）。
- Liu, X., et al. (2024), *Separate Anything You Describe* (AudioSep), ICLR 2024（[arXiv:2308.04437](https://arxiv.org/abs/2308.04437)）。
- Ma, H., et al. (2024), *CLAPSep: Leveraging Contrastive Pre-trained Models for Multi-Modal Query-Conditioned Target Sound Extraction*（[arXiv:2402.17455](https://arxiv.org/abs/2402.17455)）。
- Yuan, Y., Liu, X., et al. (2025), *FlowSep: Language-Queried Sound Separation with Rectified Flow Matching*, ICASSP 2025（[arXiv:2409.07614](https://arxiv.org/abs/2409.07614)；[DOI](https://doi.org/10.1109/ICASSP49660.2025.10890129)；[官方 Demo](https://audio-agi.github.io/FlowSep_demo/)）。
- Navon, A., et al. (2025), *FlowTSE: Target Speaker Extraction with Flow Matching*（[arXiv:2505.14465](https://arxiv.org/abs/2505.14465)）。

**近场声学距离气泡、仿生微结构与可穿戴近场增强**

- Chatterjee, I., et al. (2022), *ClearBuds: Wireless Binaural Earbuds for Learning-Based Speech Enhancement*, ACM MobiSys 2022（[DOI](https://doi.org/10.1145/3498361.3538933)）。
- Chen, T., et al. (2024), *Hearable devices with sound bubbles*, *Nature Electronics*, 7, 1047–1058（[DOI](https://doi.org/10.1038/s41928-024-01276-z)）。
- Chen, T., et al. (2025), *SonicSieve: Bringing Directional Speech Extraction to Smartphones Using Acoustic Microstructures*（[arXiv:2504.10793](https://arxiv.org/abs/2504.10793)）。

**多标签说话人日志、流式扩展、多通道神经 TS-VAD 与导引源分离（GSS）**

- Boeddeker, C., et al. (2018), *Front-end Processing for the CHiME-5 Dinner Party Scenario*, CHiME-5 Workshop 2018（[ISCA Archive](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)）。
- Fujita, Y., et al. (2019), *End-to-End Neural Speaker Diarization with Permutation-Free Objectives*, Interspeech 2019（[DOI](https://doi.org/10.21437/Interspeech.2019-2899)）。
- Bredin, H., et al. (2020), *pyannote.audio: neural building blocks for speaker diarization*, ICASSP 2020（[arXiv:1911.01255](https://arxiv.org/abs/1911.01255)）。
- Medennikov, I., et al. (2020), *Target-Speaker Voice Activity Detection: A Novel Approach for Multi-Speaker Diarization in a Dinner Party Scenario*, Interspeech 2020（[arXiv:2005.07272](https://arxiv.org/abs/2005.07272)）。
- Xue, Y., et al. (2021), *Online End-to-End Neural Diarization with Speaker-Tracing Buffer*, IEEE SLT 2021（[DOI](https://doi.org/10.1109/SLT48900.2021.9383523)）。
- Horiguchi, S., et al. (2022), *Encoder-Decoder Based Attractors for End-to-End Neural Diarization*, *IEEE/ACM TASLP*, 30, 1493–1507（[DOI](https://doi.org/10.1109/TASLP.2022.3162080)）。
- Horiguchi, S., et al. (2023), *Online Neural Diarization of Unlimited Numbers of Speakers Using Global and Local Attractors*, *IEEE/ACM TASLP*, 31, 706–720（[DOI](https://doi.org/10.1109/TASLP.2022.3233237)）。
- Plaquet, A., & Bredin, H. (2023), *Powerset Multi-Class Cross Entropy Loss for Neural Speaker Diarization*, Interspeech 2023（[DOI](https://doi.org/10.21437/Interspeech.2023-205)；[arXiv:2310.13025](https://arxiv.org/abs/2310.13025)）。
- He, M., Cai, D., & Li, M. (2023–2025), *NSD-MS2S & MC-NSD-MS2S: Memory-Aware Multi-Speaker Embedding and Multi-Channel Sequence-to-Sequence Diarization*（[arXiv:2305.06071](https://arxiv.org/abs/2305.06071)；[arXiv:2309.09180](https://arxiv.org/abs/2309.09180)；[arXiv:2505.16387](https://arxiv.org/abs/2505.16387)）。
- Park, T. J., et al. (2025), *Sortformer: A Novel Approach for Permutation-Resolved Speaker Supervision in Speech-to-Text Systems*, ICML 2025（[arXiv:2409.06656](https://arxiv.org/abs/2409.06656)）。
- Medennikov, I., Park, T. J., et al. (2025), *Streaming Sortformer: Speaker Cache-Based Online Speaker Diarization with Arrival-Time Ordering*, Interspeech 2025（[arXiv:2507.18446](https://arxiv.org/abs/2507.18446)）。
- Han, J., et al. (2025), *Leveraging Self-Supervised Learning and Structured Pruning for Speaker Diarization* (DiariZen / DiariZen-s80), ICASSP 2025（[arXiv:2409.09408](https://arxiv.org/abs/2409.09408)；[arXiv:2505.24111](https://arxiv.org/abs/2505.24111)；[arXiv:2506.18623](https://arxiv.org/abs/2506.18623)）。

**远场视听融合、会议基准、目标条件化 ASR 与全双工语音大模型前端**

- ITU-R Recommendation BT.1359-1 (1998), *Relative Timing of Sound and Vision for Broadcasting*。
- Ephrat, A., et al. (2018), *Looking to Listen at the Cocktail Party*, ACM SIGGRAPH 2018（[arXiv:1804.03619](https://arxiv.org/abs/1804.03619)）。
- Afouras, T., Chung, J. S., & Zisserman, A. (2018), *The Conversation: Deep Audio-Visual Speech Enhancement*, Interspeech 2018（[arXiv:1804.04121](https://arxiv.org/abs/1804.04121)）。
- Kanda, N., et al. (2019), *Auxiliary Interference Speaker Loss for Target-Speaker Speech Recognition*, Interspeech 2019, pp. 236–240（[DOI](https://doi.org/10.21437/Interspeech.2019-1126)；[原文 PDF](https://www.isca-archive.org/interspeech_2019/kanda19_interspeech.pdf)）。
- Kanda, N., et al. (2020), *Serialized Output Training for End-to-End Overlapped Speech Recognition*, Interspeech 2020（[arXiv:2003.12687](https://arxiv.org/abs/2003.12687)）。
- Pan, Z., Tao, R., Xu, C., & Li, H. (2021 / 2023 / 2024), *MuSE / AV-TF-GridNet / MoMuSE Audio-Visual Target Speaker Extraction*（[arXiv:2010.07775](https://arxiv.org/abs/2010.07775)；[arXiv:2310.19644](https://arxiv.org/abs/2310.19644)；[arXiv:2412.08247](https://arxiv.org/abs/2412.08247)）。
- Lin, J., et al. (2023), *AV-SepFormer: Cross-Attention SepFormer for Audio-Visual Target Speaker Extraction*, ICASSP 2023（[DOI](https://doi.org/10.1109/ICASSP49357.2023.10094306)）。
- Li, K., et al. (2026), *Falcon: Efficient Streaming Audio-Visual Target Speaker Extraction for Real-World Acoustic Scenes*, NeurIPS 2026（[arXiv:2610.32749](https://arxiv.org/abs/2610.32749)）。
- von Neumann, T., Boeddeker, C., Delcroix, M., & Haeb-Umbach, R. (2023), *MeetEval: A Toolkit for Computation of Word Error Rates for Meeting Transcription Systems*, CHiME-7 Workshop 2023（[DOI](https://doi.org/10.21437/CHiME.2023-6)）。
- Vinnikov, A., et al. (2024), *NOTSOFAR-1 Challenge: New Datasets, Baseline, and Tasks for Distant Meeting Transcription*, Interspeech 2024（[DOI](https://doi.org/10.21437/Interspeech.2024-1788)；[arXiv:2401.08887](https://arxiv.org/abs/2401.08887)）。
- CHiME-8 / MISP 2025 / CHiME-9 MCoRec 会议多通道基准（[arXiv:2410.13411](https://arxiv.org/abs/2410.13411)；[arXiv:2505.13971](https://arxiv.org/abs/2505.13971)；[arXiv:2510.23276](https://arxiv.org/abs/2510.23276)）。
- Polok, A., et al. (2026), *DiCoW & SE-DiCoW: Diarization-Conditioned Whisper for Target Speaker Automatic Speech Recognition*, *Computer Speech & Language*, Vol. 95, 101841 & ICASSP 2026（[DOI](https://doi.org/10.1016/j.csl.2025.101841)；[arXiv:2501.00114](https://arxiv.org/abs/2501.00114)；[arXiv:2601.19194](https://arxiv.org/abs/2601.19194)）。
- 全双工实时与空间原生语音大模型前端谱系：Moshi（[arXiv:2410.00037](https://arxiv.org/abs/2410.00037)）、Freeze-Omni（[arXiv:2411.00774](https://arxiv.org/abs/2411.00774)）、LLaMA-Omni 2（[arXiv:2505.02625](https://arxiv.org/abs/2505.02625)）、Qwen2.5 / Qwen3 / Qwen3.5–3.8-Omni（[arXiv:2503.20215](https://arxiv.org/abs/2503.20215)；[arXiv:2509.17765](https://arxiv.org/abs/2509.17765)；[arXiv:2604.15804](https://arxiv.org/abs/2604.15804)；[arXiv:2609.25611](https://arxiv.org/abs/2609.25611)）、StepAudio 3 Realtime（[arXiv:2609.14005](https://arxiv.org/abs/2609.14005)）、Full-Duplex-Bench（[arXiv:2503.04721](https://arxiv.org/abs/2503.04721)；[arXiv:2507.23159](https://arxiv.org/abs/2507.23159)）、Align-ULCNet / EchoFree（[arXiv:2410.13620](https://arxiv.org/abs/2410.13620)；[arXiv:2508.06271](https://arxiv.org/abs/2508.06271)）及 SAID 语义声学成像（[arXiv:2609.31492](https://arxiv.org/abs/2609.31492)）。

> **章尾接力棒**：至此四篇扩展专题已全部收官。后续查符号与数值陷阱请直奔[附录 A：符号、术语与数学基础](16_appendix-symbols-math.md)，做系统联调排障与跨章复算请翻阅[附录 B：学习路径、排错、练习与复现](17_appendix-guide.md)，补强高阶推导请查阅[附录 C：高阶数学急救卡](18_appendix-advanced-math.md)。

---

> 📄 本篇信息：配图 17 张（含 9 张章节编号图 + 8 张真实音频听诊室 G12/G15 语谱图，另引用第 11 章图 108） ｜ [回首页](00_overview.md)
