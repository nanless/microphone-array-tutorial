🌐 **简体中文** ｜ [English](../chapters_en/15_target-extraction-diarization.md)

> **第 15 章 · 扩展专题Ⅳ（条件目标提取与多通道日志）** ｜ [首页导读](00_overview.md) ｜ 上一篇：[第 14 章](14_spatial-wearable-arrays.md) ｜ 下一篇：[附录 A](16_appendix-symbols-math.md) ｜ 按需速查：[附录 A 符号表](16_appendix-symbols-math.md) · [附录 C 进阶数学](18_appendix-advanced-math.md)

---

## 第 15 章：条件目标提取、多通道日志与远场多模态前端

> **双轨阅读提示**：本章默认无标小节为核心主干，顺着“线索条件 TSE 与双态损失 → 近场距离气泡 → 多人日志 DER 与空谱 TS-VAD → 视听帧对齐与遮挡回退 → 工程排障选型”展开。标有 `[★★ 进阶选读]` 或 `[★★★ 专题深化]` 的小节承接声纹骨干与角度条件网络、小孔径 WNG 塌缩正则、二抽头因果 FIR 试听、硬单标签重叠误差下界、TS-VAD 到 GSS/MVDR 协方差门控及级联与联合会议架构对比，首遍可跳过，按需深入。

<a name="sec-15-1"></a>

### 15.1 从盲分离走向线索驱动：我们究竟认识目标的什么？

#### 盲分离的槽位歧义与条件提取的问题切换

回顾[第 8 章 §8.1](08_speech-separation.md#sec-8-1)，盲源分离（Blind Source Separation，BSS）与置换不变训练（Permutation Invariant Training，PIT）在不预先指定“谁是目标”的前提下，试图将混合录音拆成 $K$ 条独立的单人语音流。落到智能眼镜、车载座舱、开放式办公位或多人会议系统时，无条件盲分离立刻面临三项结构性限制：

1. **输出槽位缺少全局身份锚点**：两秒钟的分块分离器在这一块把张三放进第 1 槽、李四放进第 2 槽，下一块很可能翻转顺序；即使声音已经分开，系统仍不知道哪一路属于唤醒设备的主人。
2. **真实说话人数 $K$ 动态未知**：会议室里可能连续五分钟只有一人发言，随后突然出现三人抢话。固定 $K=2$ 或 $K=3$ 的网络在单人段容易把清辅音错误拆进空闲槽位，在四人同时说话时又会漏掉多余声源。
3. **非目标人声浪费算力与带宽**：智能手表或定向助听器只需要提取面前交谈对象的声音，把餐厅隔壁桌多位食客的聊天逐一分离重建纯属无效开销。

**目标说话人提取（Target Speaker Extraction，TSE）**把问题从“分离所有人”切换为“给定一条描述目标的先验线索 $\mathcal C$，直接从多通道混合观测中只提取与 $\mathcal C$ 匹配的单一目标语音”。文献中也常称其为目标语音提取（Target Speech Extraction），系统综述见 [Žmolíková 等（*IEEE Signal Processing Magazine* 2023）](https://doi.org/10.1109/MSP.2023.3240008)。

按照这一任务定义，条件提取器必须同时满足两种工作状态：目标在当前时段说话时，输出清晰不失真的目标波形；目标保持沉默而只有旁人说话时，输出安静的零信号。

#### 五类目标线索的物理形态与缩写对照

在工程设计中，“先验线索 $\mathcal C$”并不局限于预先录好的一段注册语音。只要某种物理量或模态能够把目标说话人与周围干扰区分开，就可以编码成条件向量来驱动提取器。下表对比了远场与可穿戴设备中最常用的五类目标线索及其失效边界：

| 线索模态 | 物理可观测量 | 典型应用场景 | 核心失效条件 |
|---|---|---|---|
| **注册声纹线索** | 3～10 s 注册语音提取的说话人嵌入向量 | 个人手机免提、定制语音助手 | 双胞胎或音色相近、感冒变声、耳语发声 |
| **空间角度锥线索** | 目标方位角与俯仰角区间 $(\theta_0 \pm \Delta\theta)$ | 智能电视前向拾音、车载主副驾分区 | 干扰源恰好站在目标身后同一直线上 |
| **近场距离气泡线索** | 球面波前曲率限定的径向距离 $r \le r_{\mathrm{bubble}}$ | 开放式工位麦克风、双耳智能眼镜 | 阵列孔径过小（$r \gg 2D^2/\lambda$）或低频段 |
| **视觉唇动线索** | 人脸检测框内嘴唇开合与口型时序特征 | 视频会议终端、带摄像头智能屏 | 端杯遮挡嘴唇、侧脸转头、相机管线滞后 |
| **语义/概念提示线索** | 文本标签或事件类别嵌入（如 [Semantic Hearing，UIST 2023](https://doi.org/10.1145/3586183.3606779)） | 听觉场景按需拾音、双耳辅助听觉设备 | 多人同属同一宽泛类别（如两位成年男性） |

从这张表可以一眼看出选型规律：没有任何单一模态能在全部场景下覆盖所有干扰。声纹不怕同方向遮挡但怕音色相近与短促应答词；空间角度免注册却分不开同向远近声源；距离气泡能压制同向远端串音却受孔径与波长制约；视觉唇动免疫房间混响却怕水杯挡嘴和相机滞后。因此，现代前端常结合多模态线索与置信度门控回退，让互补模态在各自失效区平稳接管。

![图115：条件目标提取（TSE）与多说话人会议前端架构对比](../figures/fig115_tse_multitalker_architectures.png)

图 115 从系统框图视角串联了本章的两条主线——单目标条件提取与多说话人会议前端：

- **子图 (a) 线索条件目标提取（FiLM 与存在门控）**：声学编码器将多麦混合观测 $\mathbf X$ 变成特征 $\mathbf H$。线索编码器将声纹、到达方向、唇动或距离气泡线索编码为 $\vec e$。FiLM 用 $\vec\gamma(\vec e)\odot\mathbf H+\vec\beta(\vec e)$ 调制特征，解码后得到初估波形 $\tilde{\vec s}$。存在门控结合当前声学信息和线索 $\vec e$，判断目标此刻是否发声。输出 $\hat{\vec s}=g_{\mathrm{act}}\tilde{\vec s}$ 能在目标停顿时压低旁人的声音（见 §15.2）。
- **子图 (b) 多说话人会议三大前端范式对比**：当任务升级为“全员转写”时，工程上形成三条代表性路线——可解释的模块化级联（`TS-VAD → GSS → 单人自动语音识别 ASR`）、端到端按序插入 `<sc>` 切换符的串行输出（`SOT`），以及以日志帧级标签经帧级日志依赖变换（FDDT）门控预训练模型的 `DiCoW`。后文 §15.4～§15.5 剖析日志与 GSS 协同原理，§15.7 给出三类架构的定量评测与选型依据。

本章集中使用的专业缩写汇总如下，方便后续推导随时回查：

| 缩写 | 中文名与英文全称 | 在本章中的作用 |
|---|---|---|
| TSE | 目标说话人提取（Target Speaker Extraction，亦称目标语音提取） | 依据给定目标线索 $\mathcal C$ 从混合观测中仅恢复目标语音的条件提取任务 |
| FiLM | 特征级线性调制（Feature-wise Linear Modulation） | 用线索生成的通道缩放与偏置向量对主干网络特征做逐通道仿射调制 |
| AF | 空间角度特征（Angle Feature） | 用实测麦间相位差与目标理论导向相位差的余弦匹配度构造的免注册空间线索 |
| SI-SDR | 尺度不变信号失真比（Scale-Invariant Signal-to-Distortion Ratio） | 将估计波形正交投影到真实目标方向后度量能量比，消除整体增益影响 |
| PIT | 置换不变训练（Permutation Invariant Training） | 在计算多槽位损失前搜索最优说话人排列，解决输出顺序不固定的训练歧义 |
| DER | 说话人日志误差率（Diarization Error Rate） | 将漏检、虚警与说话人混淆三项时长之和除以参考说话人总时长，分母须大于零 |
| EEND | 端到端神经说话人日志（End-to-End Neural Diarization） | 直接将多说话人日志建模为多标签帧分类并用置换不变损失训练的网络 |
| EDA | 编码器—解码器吸引子（Encoder–Decoder Attractors） | 由序列解码器动态生成可变个数的说话人吸引子，突破固定输出头人数上限 |
| TS-VAD | 目标说话人语音活动检测（Target-Speaker Voice Activity Detection） | 以候选人特征为条件，并行输出每位说话人在每帧的独立活动后验概率 |
| GSS | 导引源分离（Guided Source Separation） | 利用说话人活动时间戳约束空间混合模型与掩码估计，驱动波束形成提取 |
| SOT | 序列化输出训练（Serialized Output Training） | 用特殊说话人切换标记将重叠多人转写按发言次序串接后单解码器输出 |
| DiCoW | 日志条件化语音识别（Diarization-Conditioned Whisper） | 将帧级说话人活动掩码直接注入预训练大模型编码器层的条件转写架构 |

<a name="sec-15-2"></a>

### 15.2 条件特征调制与目标不存在时的奇异损失

#### 线索向量怎样进入特征主干：FiLM 仿射调制与交叉注意力

同一套冻结或共享的主干权重，为何换一个线索向量 $\vec e$ 就能切去提取另一位说话人？设主干网络第 $\ell$ 层输出特征图 $\mathbf H \in \mathbb{R}^{C \times T}$（$C$ 通道、$T$ 帧；二维时频特征沿通道维 $C$ 同步调制），可以把这 $C$ 个通道看成一组学得的声学滤波器——有的对低频男声谐波敏感，有的对高频女声共振峰或特定麦间相位差敏感。

条件注入的本质，就像给**调音台推子**装上按线索联动的控制面板——线索编码器给出的静态向量 $\vec e = g_{\mathrm{clue}}(\mathcal C) \in \mathbb{R}^D$ 或唇动序列 $\mathbf E_{\mathrm{lip}} \in \mathbb{R}^{D \times T_{\mathrm{v}}}$ 决定怎么拨动这 $C$ 条声学通道：

- **拼接（Concat）**像只往调音台母线叠一个固定电压偏置，单层线性变换没法直接拉动每条通道的音量推子；
- **FiLM** 像带电动推子的可编程均衡器，用 $\gamma_c$ 逐通道拉高目标声带谐波、拉低干扰通道，再用 $\beta_c$ 微调激活门限；
- **交叉注意力（Cross-Attention）**则像盯着说话人嘴唇的现场调音师，每一帧音频都动态比对唇动或注册片段，实时推拉最匹配的通道。

![图175：条件目标提取的三种特征注入机制：维度流与调制直觉对比](../figures/fig175_tse_concat_film_crossattn.png)

读图 175 可在进入矩阵公式前先看清三者的张量流与分工：**子图 (a)** 拼接只是给 $\mathbf W_H\mathbf H$ 加上常值偏置 $\mathbf W_e\vec e\vec 1_T^\top$；**子图 (b)** FiLM 经逐元素乘法 $\vec\gamma(\vec e)\odot\mathbf H$ 像调音台推子一样直接重塑通道增益；**子图 (c)** 交叉注意力用帧级相似度 $\operatorname{softmax}(\mathbf K^\top\mathbf Q/\sqrt{d_k})$ 软对齐时变唇动序列，计算开销 $\mathcal O(T\cdot T_{\mathrm{v}})$ 更高且须防视听失步。

下面借助矩阵乘法、逐元素 Hadamard 积 $\odot$（见[附录 C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3) 与[附录 A §16.1](16_appendix-symbols-math.md#sec-16-1) N3 规范）与链式求导法则，逐一写出三种主流条件注入路线的前向张量运算与反向梯度传流：

1. **特征拼接（Concat + Linear）**：以 VoiceFilter（[Wang 等，Interspeech 2019](https://arxiv.org/abs/1810.04826)）为代表。把静态条件向量 $\vec e \in \mathbb{R}^D$ 沿时间轴复制 $T$ 份得 $\vec e\,\vec 1_T^\top \in \mathbb{R}^{D \times T}$，与 $\mathbf H \in \mathbb{R}^{C \times T}$ 沿通道维拼成 $(C+D)\times T$ 矩阵，再乘以线性层 $[\mathbf W_H,\ \mathbf W_e] \in \mathbb{R}^{C \times (C+D)}$ 与偏置 $\vec b \in \mathbb{R}^C$：

$$\mathbf Z_{\mathrm{cat}}=\mathbf W_H\mathbf H+\mathbf W_e\vec e\,\vec 1_T^\top+\vec b.$$

仔细观察上式右端：在进入下一层非线性激活之前，拼接后的线性投影只是给 $\mathbf W_H\mathbf H$ 加上一个**与 $\mathbf H$ 无关的常值偏置 $\mathbf W_e\vec e$**。其对主干特征的局部梯度为 $\partial\mathbf Z_{\mathrm{cat}}/\partial\mathbf H = \mathbf W_H$，完全不含 $\vec e$。因此单层拼接无法直接缩放通道增益，只能依赖更深层的非线性激活间接实现通道筛选。

2. **特征级线性调制（FiLM）**：由 Perez 等提出（[AAAI 2018](https://arxiv.org/abs/1709.07871)），与 SpeakerBeam（[Žmolíková 等，IEEE JSTSP 2019](https://doi.org/10.1109/JSTSP.2019.2922820)）的乘性通道适配一脉相承。两个轻量线性层先把 $\vec e \in \mathbb{R}^D$ 投射为 $C$ 维通道缩放向量 $\vec\gamma \in \mathbb{R}^C$ 与偏置向量 $\vec\beta \in \mathbb{R}^C$：

$$\begin{aligned}
\vec\gamma&=\mathbf W_\gamma\vec e+\vec b_\gamma,\\
\vec\beta&=\mathbf W_\beta\vec e+\vec b_\beta.
\end{aligned}\tag{15-1}$$

式中 $\mathbf W_\gamma, \mathbf W_\beta \in \mathbb{R}^{C \times D}$，$\vec b_\gamma, \vec b_\beta \in \mathbb{R}^C$。随后将 $\vec\gamma, \vec\beta$ 沿时间轴广播，对第 $c$ 通道（$c = 1, \ldots, C$）、第 $t$ 帧执行逐元素仿射变换，输出 $\mathbf Z \in \mathbb{R}^{C \times T}$：

$$\begin{gathered}
Z_{c,t}=\gamma_c H_{c,t}+\beta_c,\\
\mathbf Z=\vec\gamma\odot\mathbf H+\vec\beta.
\end{gathered}\tag{15-2}$$

对损失 $\mathcal L$ 按链式法则求偏导，可以直接看清 FiLM 在前向与反向传流中的双重机制：

$$\begin{aligned}
\frac{\partial Z_{c,t}}{\partial H_{c,t}}&=\gamma_c,\\
\frac{\partial\mathcal L}{\partial\gamma_c}
&=\sum_{t=0}^{T-1}\frac{\partial\mathcal L}{\partial Z_{c,t}}\,H_{c,t},\\
\frac{\partial\mathcal L}{\partial\beta_c}
&=\sum_{t=0}^{T-1}\frac{\partial\mathcal L}{\partial Z_{c,t}}.
\end{aligned}$$

前向传播时，$\gamma_c>1$ 放大通道中的输入特征，$\gamma_c<0$ 翻转其符号。$\gamma_c=0$ 时仍有 $Z_{c,t}=\beta_c$。例如若 $\beta_c=1$，经过 $\operatorname{ReLU}$ 后该通道仍输出 $1$。负偏置则要求缩放后的特征 $\gamma_c H_{c,t}$ 高于 $-\beta_c$ 才会激活。

反向传播时，$\partial Z_{c,t}/\partial H_{c,t}=\gamma_c$ 也缩放这条路径上的梯度，$\gamma_c=0$ 时该梯度为零。对 $\gamma_c$ 的梯度仍可通过上游梯度与 $H_{c,t}$ 的内积学习缩放系数。训练初期令 $\vec\gamma = \vec 1_C$、$\vec\beta = \vec 0_C$，式(15-2) 退化为恒等映射 $\mathbf Z = \mathbf H$，可平滑接入预训练主干。

3. **跨模态交叉注意力（Cross-Attention）**：当线索随时间变化，例如 $T_{\mathrm{v}}$ 帧唇动序列 $\mathbf E_{\mathrm{lip}} \in \mathbb{R}^{D \times T_{\mathrm{v}}}$ 或逐帧注册语音时，常值 $\vec\gamma, \vec\beta$ 无法刻画帧级开合。此时由音频特征生成查询矩阵 $\mathbf Q = \mathbf W_Q\mathbf H \in \mathbb{R}^{d_k \times T}$，由线索序列生成键矩阵 $\mathbf K = \mathbf W_K\mathbf E_{\mathrm{lip}} \in \mathbb{R}^{d_k \times T_{\mathrm{v}}}$ 与值矩阵 $\mathbf V = \mathbf W_V\mathbf E_{\mathrm{lip}} \in \mathbb{R}^{C \times T_{\mathrm{v}}}$，按缩放点积对齐融合：

$$\mathbf Z_{\mathrm{attn}}=\mathbf H
+\mathbf V\,\operatorname{softmax}\!\left(
\frac{\mathbf K^\top\mathbf Q}{\sqrt{d_k}}\right).\tag{15-3}$$

初次对照 Transformer 常见教材的读者容易对式(15-3) 的矩阵顺序产生疑惑：许多文献把帧按**行**排列（$\mathbf Q_{\mathrm{row}}\in\mathbb R^{T\times d_k}, \mathbf K_{\mathrm{row}}\in\mathbb R^{T_{\mathrm v}\times d_k}, \mathbf V_{\mathrm{row}}\in\mathbb R^{T_{\mathrm v}\times C}$），写成 $\operatorname{softmax}_{\mathrm{row}}(\mathbf Q_{\mathrm{row}}\mathbf K_{\mathrm{row}}^\top/\sqrt{d_k})\mathbf V_{\mathrm{row}}$；本章因特征图沿**列**排帧（$\mathbf Q=\mathbf Q_{\mathrm{row}}^\top, \mathbf K=\mathbf K_{\mathrm{row}}^\top, \mathbf V=\mathbf V_{\mathrm{row}}^\top$），把常见写法整体转置便得到 $\mathbf V\operatorname{softmax}_{\mathrm{col}}(\mathbf K^\top\mathbf Q/\sqrt{d_k})$，两者在数学上完全等价。

相似度矩阵 $\mathbf S=\mathbf K^\top\mathbf Q/\sqrt{d_k}$ 的形状为 $T_{\mathrm{v}}\times T$。若查询与键的各分量相互独立、均值为 $0$、方差为 $1$，则点积方差为 $d_k$，缩放后为 $1$。这个模型解释了缩放为何能减轻大维数时的 softmax 饱和。见 [Vaswani 等，2017，§3.2.1](https://papers.neurips.cc/paper/7181-attention-is-all-you-need.pdf#page=4)。

对 $\mathbf S$ 沿列做 softmax，得到权重矩阵 $\mathbf A$。每个音频帧只对有效线索帧分配权重，权重和为 $1$。用最简的 2 帧手算（$C=1, d_k=1$）走一遍即可看透：设两帧线索键 $\mathbf K=[1, 0]$、值 $\mathbf V=[10, 2]$，当前音频帧查询 $q=2$，打分列为 $\mathbf K^\top q/\sqrt{1}=[2, 0]^\top$；沿列取 softmax 得权重 $[e^2/(e^2+1),\,1/(e^2+1)]^\top\approx[0.881, 0.119]^\top$，融合值 $\mathbf V\vec a\approx 10\times 0.881 + 2\times 0.119 \approx 9.05$，权重自动偏向更匹配的第 1 帧线索。

在线推理还须屏蔽决策时尚未到达的线索帧，且**必须在进入 softmax 前把未来帧打分设为 $-\infty$（不能置 $0$）**：因为 $e^{-\infty}=0$ 才能让未来帧权重彻底归零，而若只把打分置 $0$，由于 $e^0=1$，未来帧仍会分走正权重（如上例若把第 2 帧打分置 $0$，它仍会抢走 $11.9\%$ 权重；设为 $-\infty$ 后权重才变成 $[1, 0]^\top$）。若只有一帧可用，权重就是 $1$；若没有任何可用帧，可把该列融合残差置零，沿用该帧的声学特征。最后将 $\mathbf V\mathbf A\in\mathbb R^{C\times T}$ 加回 $\mathbf H$。视频帧可用时刻见 [§15.6](#sec-15-6)。

下表从运算形式、张量开销、调制直觉与失效模式四个维度对比三种条件融合机制：

| 融合方式 | 核心运算与输出形状 | 参数量与计算复杂度 | 特征/梯度调制直觉与失效边界 |
|---|---|---|---|
| **特征拼接（Concat）** | $\mathbf W_H\mathbf H+\mathbf W_e\vec e\vec 1_T^\top+\vec b \in \mathbb{R}^{C\times T}$ | 参数 $C(C+D)+C$；计算 $\mathcal O\bigl(C(C+D)T\bigr)$ | 仅施加与 $\mathbf H$ 无关的加性偏置，局部梯度 $\mathbf W_H$ 不随 $\vec e$ 改变；输入音量大变时偏置易被淹没（见 [E15-15](#e15-15)） |
| **FiLM 仿射调制** | $\vec\gamma(\vec e)\odot\mathbf H+\vec\beta(\vec e) \in \mathbb{R}^{C\times T}$ | 参数 $2C(D+1)$；计算 $\mathcal O(CT+CD)$ | 用 $\gamma_c$ 逐通道缩放特征与反传梯度。输入较弱时，较大的偏置可能改变通道之间的强弱对比。 |
| **交叉注意力（Cross-Attention）** | $\mathbf H+\mathbf V\operatorname{softmax}(\mathbf K^\top\mathbf Q/\sqrt{d_k}) \in \mathbb{R}^{C\times T}$ | 参数 $d_k(C+D)+CD$；注意力核心 $\mathcal O\bigl(TT_{\mathrm{v}}(d_k+C)\bigr)$，另计线性投影 | 为每帧音频动态重加权时变线索键/值，原生适配唇动与免池化注册；$TT_{\mathrm{v}}$ 显存开销高，视听失步时注意力错配 |

看一个两通道单帧手算就能体会乘性缩放的威力：设 $\vec h = [2.0, -1.0]^\top$，原始通道功率比为 $2^2/(-1)^2 = 4.0$（$+6.02\ \mathrm{dB}$）。若只加偏置 $\vec\beta = [0.1, 0.0]^\top$，功率比仅微调至 $2.1^2/1^2 = 4.41$；而 FiLM 缩放 $\vec\gamma = [0.2, 1.5]^\top$ 把输出变为 $[0.4, -1.5]^\top$，功率比翻转至 $0.071$（$-11.48\ \mathrm{dB}$，摆幅 $17.50\ \mathrm{dB}$），输入放大 $10$ 倍仍稳健（见 [E15-15](#e15-15)）。

当然，各类融合也各有适用边界：静态 FiLM 假设整段线索恒定，遇到帧级唇动或段内换人即失效；交叉注意力则受 $TT_{\mathrm{v}}$ 显存与延迟约束，且要求音视频时钟对齐。工程上静态声纹与固定方向锥优先选轻量 FiLM，帧同步唇动或逐帧注册特征改用交叉注意力或时变 FiLM。

#### 声纹嵌入骨干（x-vector / ECAPA-TDNN / WavLM）与空间角度条件网络 [★★ 进阶选读]

静态声纹条件 $\vec e = g_{\mathrm{clue}}(\mathcal C)$ 的判别力直接影响提取器上限。现代声纹编码器经历了四代典型演进：

1. **d-vector（深度帧均值嵌入）**：早期深度说话人表征将逐帧梅尔频谱送入深度神经网络（DNN）或循环网络，把最后一层隐状态沿时间做简单算术平均并归一化，得到定长说话人向量。它结构极简，但在混响或短句中易受静音帧和内容波动干扰。
2. **x-vector（统计池化时延网络）**：[Snyder 等（ICASSP 2018）](https://doi.org/10.1109/ICASSP.2018.8461375) 用多层时延神经网络（Time-Delay Neural Network，TDNN）提取多帧上下文声学表征，再沿整段注册语音同时拼接均值与标准差（Statistics Pooling），显著提升了抗时长变化与抗噪能力。
3. **ECAPA-TDNN（通道注意力与多尺度聚合）**：[Desplanques 等（Interspeech 2020）](https://arxiv.org/abs/2005.07143) 全称为 Emphasized Channel Attention, Propagation and Aggregation in TDNN。它在一维残差块中引入多尺度 Res2Net 分支、挤压激励（Squeeze-and-Excitation，SE）通道重标定与通道相关注意力统计池化，重点聚焦携带共振峰与基频个性的活跃浊音帧，是目前端侧常用的紧凑骨干。
4. **自监督语音基座（如 WavLM）**：[Chen 等（IEEE JSTSP 2022）](https://doi.org/10.1109/JSTSP.2022.3188113) 在预训练阶段主动加入多说话人重叠与噪声混叠任务，其多层加权特征在多人混叠与低信噪比注册条件下较传统梅尔频谱前端更具抗干扰能力。

**注册语音较短时应检查什么？** 片段只覆盖少数音素时，池化特征容易受当前说话内容影响；有效发声时长以及注册与测试录音的信道匹配度也需要一并核查。例如 [SpeakerBeam（2019，§VIII-C 与图 10）](https://doi.org/10.1109/JSTSP.2019.2922820) 在 WSJ0-2mix 上截取 $0.5$～$8\ \mathrm{s}$ 注册语音对照，发现约 $1\ \mathrm{s}$ 注册已接近更长注册效果，$0.5\ \mathrm{s}$ 仍有平均 SDR 提升，但趋势依赖训练数据。声纹相近时仍可能误提干扰者，评测时应单独统计目标与干扰的混淆率。

为了缓解声纹编码器与提取主干之间的表征失配，时域提取代表架构采用了不同适配路径：**Time-Domain SpeakerBeam**（[Delcroix 等，ICASSP 2020](https://doi.org/10.1109/ICASSP40776.2020.9054683)）以时域编码与乘性说话人适配为核心；**SpEx+**（[Ge 等，Interspeech 2020](https://arxiv.org/abs/2005.04686)）则在混合与注册两条支路共享多尺度时域编码器，并辅以说话人分类损失。两者结构不同，选型时应分开评估。

面对**未注册的陌生说话人**，若已知目标方位角 $\theta_0$，多麦前端还可构造**空间角度特征（Angle Feature，AF）**作为条件线索。在[第 3 章 §3.1](03_array-geometry.md#sec-3-1) 与式(15-10)～(15-11) 的正横坐标系下，记频点下标 $k$ 对应的物理频率为 $f_k$，第 $p, q$ 支麦的理论导向相位差为 $\Delta\phi_{pq}(\theta_0, k) = +\frac{2\pi f_k}{c}(x_p - x_q)\sin\theta_0$。

遵循全书 N5 规范，本章将 STFT 时频下标统一记为 $[k, \ell]$（频点 $k$、时间帧 $\ell$；后文说话人编号改记 $s$ 或 $c$，避免与频点 $k$ 冲突）。记第 $p$ 支麦的复 STFT 系数为 $X_p = X_p[k, \ell]$，则 $\angle(X_p X_q^*)$ 即实测麦间相位差（Inter-channel Phase Difference，IPD）。对选定麦克风对集合 $\mathcal P$ 求余弦平均，得到空间角度特征 $AF[k, \ell] \in [-1, +1]$：

$$\begin{aligned}
AF[k,\ell]=\frac{1}{|\mathcal P|}\sum_{(p,q)\in\mathcal P}
\cos\Bigl(&\angle(X_p X_q^*)\\
&-\Delta\phi_{pq}(\theta_0,k)\Bigr).
\end{aligned}$$

当直达声来自目标方向 $\theta_0$ 时，观测相位差与理论值吻合，$AF[k,\ell]\to +1$。这个分数度量单个频点的相位匹配程度。其他方向也可能产生相近或相同的相位差，可以结合多通道频谱或声纹辅助判断。

取间距 $4\ \mathrm{cm}$ 的一对麦克风，声速为 $343\ \mathrm{m/s}$。让目标与干扰分别位于 $+90^\circ$ 与 $-90^\circ$，两方向的正弦差为 $\sin(+90^\circ)-\sin(-90^\circ)=2$，代入 $\Delta\phi=\frac{2\pi fd}{c}\Delta(\sin\theta)$ 得两者麦间相位差相隔 $2\times\frac{2\pi fd}{c}=4\pi f(0.04)/343$。这一单对算例直观暴露了纯相位特征“**低频糊、高频混**”的两端局限：在 $250\ \mathrm{Hz}$ 低频处波长远大于麦距，相位差仅约 $0.366\ \mathrm{rad}$，取余弦得分高达 $0.934$，干扰与目标 $+1$ 糊在一起拉不开差距；而在 $4287.5\ \mathrm{Hz}$ 高频处相位差正好绕满一整圈 $2\pi$，两个相反方向同得 $+1$，落入[第 3 章](03_array-geometry.md)讨论的空间混叠。

为了不迷失在近年涌现的大量模型名里，先立起一条清晰的**问题演进轴**，再把六类代表架构挂到对应节点上：

1. **摆脱“必须提前录声纹”**：先靠二分方位角窗（`Cone of Silence`）实现免注册纯空间提取，再拓展到可自定义三维拾音盒（`ReZero`）与文本/事件提示的双耳按需拾音（`Semantic Hearing`）；
2. **充分榨干多麦强混响空间信息**：通过窄带与跨带交替的多通道空间注意力（`SpatialNet`），在单一主干里联合完成分离、降噪与去混响；
3. **破解短注册瓶颈与端侧低算力约束**：用帧级交叉注意力直接对齐混合谱与原始注册语音（`USEF-TSE`）绕开定长池化损失，或用分带循环网络（`pBSRNN`）压低端侧流式算力。

| 代表方法 | 目标线索与输入模态 | 核心网络机制 | 典型适用场景与优势 |
|---|---|---|---|
| **Cone of Silence**（[NeurIPS 2020](https://arxiv.org/abs/2010.06007)） | 多麦方位角窗口 | 由粗到细二分角窗逐层锁定任意角度声源 | 未知人数与未注册说话人的纯空间定位提取 |
| **Semantic Hearing**（[ACM UIST 2023](https://doi.org/10.1145/3586183.3606779)） | 双耳音频 + 文本/声学类别 | 约 $6.6\ \mathrm{ms}$ 低延迟双耳因果架构，保留 ITD/ILD | 可穿戴听觉场景按需过滤，兼顾空间听感 |
| **ReZero**（[IEEE/ACM TASLP 2024](https://doi.org/10.1109/TASLP.2024.3393713)） | 多麦 + 自定义三维空间区域 | 将任意空间包围盒编码为区域查询特征 | 开放式空间中灵活划定三维拾音区与禁音区 |
| **SpatialNet**（[IEEE/ACM TASLP 2024](https://doi.org/10.1109/TASLP.2024.3357036)） | 多通道复 STFT 谱 | 交替堆叠窄带与跨带多通道空间注意力块 | 强混响多麦前端的联合分离、降噪与去混响 |
| **USEF-TSE**（[IEEE TASLP 2025](https://arxiv.org/abs/2409.02615)） | 混合谱 + 原始注册语音 | 用帧级交叉注意力直接对齐混合谱与注册帧 | 绕开定长声纹嵌入池化瓶颈，减轻短注册失配 |
| **pBSRNN**（[Yu 等，Interspeech 2023](https://doi.org/10.21437/Interspeech.2023-1433)） | 混合谱 + 注册声纹条件 | 个性化分带循环网络（Band-Split RNN） | 面向低算力端侧的连续流式目标语音提取 |

选型时可抓住两条主线：当设备拥有稳定几何阵列且目标身份未注册时，优先利用 `SpatialNet` 或区域条件架构挖掘多麦空间自由度；当依赖声纹但注册语音较短、端侧算力受限时，可在免池化帧对齐（`USEF-TSE`）与轻量流式主干（`pBSRNN`）之间按延迟预算折中。

#### 目标沉默时标准 SI-SDR 为何出现零除零奇异

目标说话人提取与盲分离在训练目标上有一处容易被忽视的差异：从长对话切出的 $2\ \mathrm{s}$～$4\ \mathrm{s}$ 训练片段里，**目标说话人很可能全程保持沉默**，此时参考真值波形恒为零向量 $\vec s_{\mathrm{ref}} = \vec 0 \in \mathbb{R}^N$，而背景干扰说话人仍在讲话（混合输入 $\vec x \ne \vec 0$）。回顾[第 8 章 §8.5](08_speech-separation.md#sec-8-5) 的尺度不变信号失真比（SI-SDR，[Le Roux 等，ICASSP 2019](https://arxiv.org/abs/1811.02508)），如果直接将其负值用作训练损失，先写出正交投影分解来定位奇异点：

$$\begin{aligned}
\alpha&=\frac{\hat{\vec s}^\top\vec s_{\mathrm{ref}}}
{\|\vec s_{\mathrm{ref}}\|_2^2},\\
\vec s_{\mathrm{proj}}&=\alpha\vec s_{\mathrm{ref}},\\
\vec e_{\mathrm{noise}}&=\hat{\vec s}-\vec s_{\mathrm{proj}},
\end{aligned}\tag{15-4}$$

$$\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}})
=10\log_{10}\!\left(
\frac{\|\vec s_{\mathrm{proj}}\|_2^2}
{\|\vec e_{\mathrm{noise}}\|_2^2}
\right).\tag{15-5}$$

这里 $\hat{\vec s}, \vec s_{\mathrm{ref}} \in \mathbb{R}^N$ 分别为提取器输出波形与干净目标参考波形。将目标沉默条件 $\vec s_{\mathrm{ref}} = \vec 0$ 代入式(15-4) 与式(15-5)，立即出现两类失效：

1. **目标投影轴消失（$0/0$ 代数奇异）**：SI-SDR 的几何本质是把估计波形 $\hat{\vec s}$ 投影到真实目标 $\vec s_{\mathrm{ref}}$ 所在直线上；一旦目标沉默（$\vec s_{\mathrm{ref}} = \vec 0$），**那条投影坐标轴本身消失了**，分母 $\|\vec s_{\mathrm{ref}}\|_2^2 = 0$ 与分子 $\hat{\vec s}^\top\vec 0 = 0$ 同时归零，投影系数 $\alpha$ 变成无定义的 $0/0$，产生 `NaN` 污染整批梯度。
2. **尺度不变性与静音保真冲突**：即便人为加微小常数 $\varepsilon > 0$，目标沉默时输出必须老实压到安静底噪，而非允许任意缩放的干扰残余透传。因此沉默段误差需要一套随录音响度自适应的**相对安全气囊**——以混合输入能量作为标尺度量漏声。

#### 双态能量地板损失与单人过切分旁路保护

为了在同一套准则下兼顾“发声段保真”与“沉默段抑噪”，条件提取器采用由参考能量门限 $\varepsilon_s \ge 0$ 切换的**双态损失函数（Dual-State TSE Loss）**，相关静音约束与误触发评测见 [Borsdorf 等（Interspeech 2021）](https://doi.org/10.21437/Interspeech.2021-1939) 与 [Delcroix 等（Interspeech 2022）](https://doi.org/10.21437/Interspeech.2022-11252)。

设沉默态相对混合能量地板系数为 $\tau_{\mathrm{floor}} > 0$（常取 $10^{-3}$，对应混合功率以下 $-30\ \mathrm{dB}$ 的底噪目标），记混合能量地板 $E_{\mathrm{floor}}=\tau_{\mathrm{floor}}\|\vec x\|_2^2$，定义双态损失 $\mathcal L_{\mathrm{dual}}$ 为：

$$\mathcal L_{\mathrm{dual}}=
\begin{cases}
-\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}}),
& \|\vec s_{\mathrm{ref}}\|_2^2>\varepsilon_s,\\
10\log_{10}\!\left(1+\dfrac{\|\hat{\vec s}\|_2^2}
{E_{\mathrm{floor}}}\right),
& \|\vec s_{\mathrm{ref}}\|_2^2\le\varepsilon_s.
\end{cases}\tag{15-6}$$

在沉默分支中，当 $\|\vec s_{\mathrm{ref}}\|_2^2 \le \varepsilon_s$ 且 $\|\vec x\|_2^2 > 0$ 时，代回 $E_{\mathrm{floor}}=\tau_{\mathrm{floor}}\|\vec x\|_2^2$ 得沉默态惩罚函数：

$$\mathcal L_{\mathrm{absent}}(\hat{\vec s},\vec x)
=10\log_{10}\!\left(
1+\frac{\|\hat{\vec s}\|_2^2}{\tau_{\mathrm{floor}}\|\vec x\|_2^2}
\right)\ge 0.\tag{15-7}$$

下面按链式法则展开式(15-7) 对 $\hat{\vec s}$ 的梯度并检验其边界性质。先利用换底公式 $\log_{10}(u) = \ln(u)/\ln 10$ 与 $\nabla_{\hat{\vec s}}\|\hat{\vec s}\|_2^2 = 2\hat{\vec s}$：

$$\begin{aligned}
\nabla_{\hat{\vec s}}\mathcal L_{\mathrm{absent}}
&=\frac{10}{\ln 10}\cdot\frac{1}{1+\|\hat{\vec s}\|_2^2/E_{\mathrm{floor}}}\cdot\frac{2\hat{\vec s}}{E_{\mathrm{floor}}}\\
&=\frac{20}{\ln 10}\frac{\hat{\vec s}}{E_{\mathrm{floor}}+\|\hat{\vec s}\|_2^2}.
\end{aligned}$$

由这一闭式梯度可以直接看出两项良好性质：

- **理想静音极小点、防梯度爆炸与相对安全气囊**：式(15-7) 括号里的“$1+$”不可省去——若去掉 $1+$ 直接写 $10\log_{10}(\|\hat{\vec s}\|_2^2/E_{\mathrm{floor}})$，当输出逼近理想静音 $\|\hat{\vec s}\|_2\to 0$ 时，损失会跌向 $-\infty$，梯度 $\propto\hat{\vec s}/\|\hat{\vec s}\|_2^2$ 反而发散爆炸。加上 $1+$ 后，当输出精确静音 $\hat{\vec s} = \vec 0$ 时，$\mathcal L_{\mathrm{absent}} = 10\log_{10} 1 = 0\ \mathrm{dB}$ 达到全局下界且梯度平滑归零；分母中的 $E_{\mathrm{floor}} = \tau_{\mathrm{floor}}\|\vec x\|_2^2$ 就像一层随输入音量自动充气的**相对安全气囊**——无论录音整体放大或缩小 $10\ \mathrm{dB}$，相同比例的漏声受到完全相同的 dB 惩罚。再对非负实数 $a=\sqrt{E_{\mathrm{floor}}}$ 与 $b=\|\hat{\vec s}\|_2$ 应用均值不等式 $a^2+b^2\ge 2ab$，立刻得到全局有界的梯度范数上界：

  $$\begin{aligned}
  E_{\mathrm{floor}}+\|\hat{\vec s}\|_2^2&\ge 2\sqrt{E_{\mathrm{floor}}}\,\|\hat{\vec s}\|_2,\\
  \bigl\|\nabla_{\hat{\vec s}}\mathcal L_{\mathrm{absent}}\bigr\|_2
  &=\frac{20}{\ln 10}\frac{\|\hat{\vec s}\|_2}{E_{\mathrm{floor}}+\|\hat{\vec s}\|_2^2}
  \le\frac{10}{\ln 10\sqrt{E_{\mathrm{floor}}}},
  \end{aligned}$$

  等号在 $\|\hat{\vec s}\|_2=\sqrt{E_{\mathrm{floor}}}$ 处取到，从根本上杜绝了静音零点附近的梯度爆炸。

**真实人声条件提取听诊室（G12 第 1 组：前 $1.5\ \mathrm{s}$ 目标沉默防漏）**：下面三段 $16\ \mathrm{kHz}$、$4.0\ \mathrm{s}$、共用导出增益的真实中文对话样本中，$0$～$1.5\ \mathrm{s}$ 只有干扰男声讲话、目标女声完全沉默，$1.5\ \mathrm{s}$ 后女声才加入开口，直观听出纯 SI-SDR 与双态能量地板的差别：

| 真实人声试听样本 | 提取策略 | 前 $1.5\ \mathrm{s}$ 沉默段实测 RMS | 听感要点 |
|---|---|---|---|
| 1. [双人混合原始输入](../assets/real_audio_clinic/audio/g12_mix_target_silent_1p5s.wav) | 原始混合（前 $1.5\ \mathrm{s}$ 仅干扰男声） | **$-17.08\ \mathrm{dBFS}$** | 前段只有男声，第 $1.5\ \mathrm{s}$ 起目标女声重叠加入 |
| 2. [含沉默地板双态 TSE](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav) | 启用式(15-6) 双态能量地板损失 | **$-71.06\ \mathrm{dBFS}$** | 前 $1.5\ \mathrm{s}$ 静谧无串音，$1.5\ \mathrm{s}$ 准时完整放出女声 |
| 3. [纯 SI-SDR 病态输出](../assets/real_audio_clinic/audio/g12_tse_pure_sisdr_leak.wav) | 仅用尺度不变 SI-SDR 训练 | **$-33.45\ \mathrm{dBFS}$** | 前 $1.5\ \mathrm{s}$ 沉默段明显漏出干扰男声残余串台 |

图 115(a) 中，解码器把初估波形 $\tilde{\vec s}$ 送入目标存在门控。固定的注册声纹在停顿前后相同，因此门控还需从当前声学信息判断目标是否发声。式(15-6)～(15-7) 约束最终输出波形。训练时可另用目标活动标签，让门控值在发声时接近 $1$、在停顿时接近 $0$。

在双槽或多槽前端中，与“目标沉默”相对的另一类常见退化是**单人说话段的清辅音过切分（Over-Splitting）**。房间里只有一人发言时，双输出分离器常把浊音元音放进主槽 $\vec y_1$，却把高频清擦音（如 `/s/`、`/f/`、`/ɕ/`）或词尾送气误判成第二人塞进次槽 $\vec y_2$，使主槽听感发闷缺字。

为此可在后处理设立**零重叠能量比旁路判决**：计算次槽相对主槽的能量比 $R_{21,\mathrm{dB}}$，与门限 $\eta_{\mathrm{dB}}$（常取 $-18\ \mathrm{dB}$～$-15\ \mathrm{dB}$）比较：

$$\begin{gathered}
R_{21,\mathrm{dB}}=10\log_{10}\!\left(
\frac{\|\vec y_2\|_2^2}{\|\vec y_1\|_2^2}\right),\\
\vec y_{\mathrm{out}}=\begin{cases}
\vec y_1+\vec y_2, & R_{21,\mathrm{dB}}<\eta_{\mathrm{dB}},\\
\vec y_1, & R_{21,\mathrm{dB}}\ge\eta_{\mathrm{dB}}.
\end{cases}
\end{gathered}\tag{15-8}$$

当 $R_{21,\mathrm{dB}} < \eta_{\mathrm{dB}}$ 时，能量门限触发合并 $\vec y_1 + \vec y_2$，或切回单路增强。若次槽确实是被误切走的清辅音，且两槽波形的增益、极性与时间对齐一致，直接相加可以补回这部分能量。这只是启发式判断。直接相加时，若门限取 $-18\ \mathrm{dB}$ 时，低于主槽 $20\ \mathrm{dB}$ 的第二位说话人也会被合并回主槽。

#### 锚点手算算例 15-1：FiLM 调制、沉默段奇异性与双态损失复算

下面用可口算的微型数组，把式(15-2) 与式(15-5)～(15-8) 完整走通一遍。配套实现见 `film_conditioning`、`tse_dual_state_loss` 与 `zero_overlap_bypass_decision`。

**1. FiLM 通道调制复算。** 设两通道三帧特征图 $\mathbf H$ 第 1 行为 $[1.0, -0.5, 2.0]$、第 2 行为 $[0.5, 1.5, -1.0]$，调制参数为 $\vec\gamma = [2.0, 0.5]^\top$、$\vec\beta = [-0.5, 0.25]^\top$。按式(15-2) 逐行计算：第 1 行乘 $2.0$ 再减 $0.5$ 得 $[1.5, -1.5, 3.5]$；第 2 行乘 $0.5$ 再加 $0.25$ 得 $[0.5, 1.0, -0.25]$，拼成调制特征矩阵 $\mathbf Z$。

**2. 目标发声段与沉默段的双态损失对比。** 取四点正交基向量：干净目标 $\vec s_{\mathrm{ref}} = [1, 1, -1, -1]^\top$（能量 $4$），正交干扰 $\vec v = [1, -1, 1, -1]^\top$（满足 $\vec s_{\mathrm{ref}}^\top\vec v = 0$，能量同为 $4$），设 $\tau_{\mathrm{floor}} = 10^{-3}$、$\varepsilon_s = 10^{-8}$：

- **情形 A（目标在场）**：混合信号 $\vec x = \vec s_{\mathrm{ref}} + \vec v = [2, 0, 0, -2]^\top$（能量 $8$）；提取器输出整体衰减一半的目标并残留少量干扰 $\hat{\vec s} = 0.5\vec s_{\mathrm{ref}} + 0.05\vec v$。因 $\|\vec s_{\mathrm{ref}}\|_2^2 = 4 > 10^{-8}$，走发声分支：内积 $\hat{\vec s}^\top\vec s_{\mathrm{ref}} = 2.0$，投影系数 $\alpha = 2.0 / 4 = 0.5$，目标投影 $\vec s_{\mathrm{proj}} = 0.5\vec s_{\mathrm{ref}}$（能量 $1.0$），残余失真 $\vec e_{\mathrm{noise}} = 0.05\vec v$（能量 $0.01$）。代入式(15-5) 得 $+20.0\ \mathrm{dB}$，故 $\mathcal L_{\mathrm{dual}} = -20.0\ \mathrm{dB}$，不受幅度减半影响。
- **情形 B（目标沉默）**：令 $\vec s_{\mathrm{ref}} = [0, 0, 0, 0]^\top$，混合输入仅含干扰 $\vec x = \vec v$（能量 $4$）。标准 SI-SDR 在式(15-4) 遭遇 $0/0$ 奇异；双态损失切入式(15-7)，能量地板 $E_{\mathrm{floor}} = 0.004$，三档输出对照如下：

    - 准确输出静音 $\hat{\vec s} = \vec 0$：能量为 $0$，$\mathcal L_{\mathrm{dual}} = 0.0\ \mathrm{dB}$；
    - 泄漏约十分之一（精确取 $9.9\%$ 以便凑整心算）混合能量，即 $\hat{\vec s} = \sqrt{0.099}\,\vec v$、$\|\hat{\vec s}\|_2^2 = 0.396$：对数真数恰好凑成整百 $1 + 0.396 / 0.004 = 1 + 99 = 100$，$\mathcal L_{\mathrm{dual}} = +20.0\ \mathrm{dB}$；
    - 完全失效原样透传 $\hat{\vec s} = \vec x$（能量 $4$）：惩罚升至 $10\log_{10}(1001) \approx +30.00\ \mathrm{dB}$。

**3. 结论与适用边界。** 双态损失消除了静音段除零奇异，并用统一 dB 量纲惩罚干扰透传。但它的失效边界在于参考标签纯度：若微弱耳语目标被误标为零参考，或参考通道串入邻座人声导致 $\|\vec s_{\mathrm{ref}}\|_2^2 > \varepsilon_s$，切换开关就会跳错分支。因此训练数据需配合近讲通道交叉门限清洗参考标签。

![图80：条件目标说话人提取的特征调制、沉默态损失与单人旁路保护](../figures/fig80_tse_conditioning_modes.png)

图 80 定量展示了条件目标说话人提取的四项核心机制：

- **子图 (a) FiLM 通道仿射调制前后特征**：横轴为特征帧索引 $t \in \{0, 1, 2\}$，纵轴为无量纲激活值。红方块实线（调制后通道 1）相比蓝圆点虚线（原始通道 1）将动态范围放大两倍并下移 $0.5$；紫菱形点划线（调制后通道 2）相比绿三角点线（原始通道 2）将动态范围压缩一半并上移 $0.25$。
- **子图 (b) 目标沉默段双态能量地板惩罚**：横轴为残余泄漏相对混合能量的分贝比，纵轴为沉默态损失 $\mathcal L_{\mathrm{absent}}$（单位均为 dB），三条曲线对应 $\tau_{\mathrm{floor}}=10^{-4},10^{-3},10^{-2}$。令 $r=\|\hat{\vec s}\|_2^2/(\tau_{\mathrm{floor}}\|\vec x\|_2^2)$，损失 $10\log_{10}(1+r)$ 对横轴的斜率为 $r/(1+r)$：极低泄漏时趋于零，在地板 $r=1$ 处为 $1/2$，远高于地板后渐近趋于 $1\ \mathrm{dB/dB}$。
- **子图 (c) 目标存在段的幅度缩放不变性**：横轴为幅度缩放系数 $\alpha \in [0.2, 2.2]$，纵轴为损失或相对误差（dB）。蓝色实线（$-\mathrm{SI\text{-}SDR}$）全区间恒为 $-20.0\ \mathrm{dB}$。对 $\hat{\vec s} = \alpha(\vec s_{\mathrm{ref}} + 0.1\vec v)$（两者正交且等范数），橙色虚线的归一化均方误差（Normalized Mean Squared Error，NMSE）为 $10\log_{10}(1.01\alpha^2 - 2\alpha + 1)$：其连续导数 $2.02\alpha - 2 = 0$ 给出理论最小值在 $\alpha = 100/101$ 处（NMSE $= 1/101 \approx -20.04\ \mathrm{dB}$），而在图中 $0.05$ 步长网格上最小采样点落在 $\alpha = 1.0$（$-20.0\ \mathrm{dB}$）；向两侧偏离后误差迅速抬升，在 $\alpha = 2/1.01 \approx 1.98$ 处越过 $0\ \mathrm{dB}$ 并在 $\alpha = 2.2$ 处升至 $+1.73\ \mathrm{dB}$，直观说明未标定增益网络需要正交投影来解耦幅度。
- **子图 (d) 零重叠旁路门限与擦音保护**：横轴为次槽对主槽能量比 $R_{21,\mathrm{dB}}$（dB），纵轴为次槽激活状态（$0$ 合并旁路，$1$ 独立分离）。红色竖直虚线标出 $-18\ \mathrm{dB}$ 门限；单人清擦音泄漏点（$-20\ \mathrm{dB}$，绿圆点）落在左侧触发合并，双人真实重叠点（$-6.02\ \mathrm{dB}$，蓝方块）落在右侧保持双流分离。

<a name="sec-15-3"></a>

### 15.3 远场角度失灵时：近场球面波与声学距离气泡

#### 球面波导向矢量与菲涅耳近场距离判据

设想在开放式工位或嘈杂咖啡馆里，用户佩戴智能眼镜或面对桌面阵列说话，距离阵列中心仅 $r_1 = 0.40\ \mathrm{m}$；而在用户正后方同一直线上 $r_2 = 4.00\ \mathrm{m}$ 处，另一位同事也在大声打电话。此时目标与干扰方位角完全相同，均处于正横方向 $\theta = 0^\circ$（broadside）。回顾[第 5 章 §5.1](05_beamforming.md#sec-5-1)，远场平面波波束只看到达角 $\theta$：两声源导向矢量重合，常规角度波束无法只保近人而压制正后方的远处干扰。

近场球面波的**波前曲率**提供了区分同方向声源的线索。在给定频率和孔径下，近处声源在不同阵元间产生可测的非线性程差。下文的三麦模型用这一程差保留指定近点，同时抑制同方向的远处声源。佩戴式设备还有两种不同的实验目标。Sound Bubbles 以头戴设备的多麦信号驱动神经网络，实测了可设定半径的距离选择；ClearBuds 用同步双耳麦克风和双通道网络增强佩戴者本人的近嘴语音。[Sound Bubbles，2024](https://doi.org/10.1038/s41928-024-01276-z)；[ClearBuds，2022](https://doi.org/10.1145/3498361.3538933)。

在[第 0 章 §0.2.1](00_math-foundations.md#sec-0-2-1) 与[第 2 章 §2.2.2](02_basics-signal-model.md#sec-2-2-2) 中，我们曾用球面波二阶展开判断何时能忽略曲率（三维近场导向另见[第 2 章 §2.7](02_basics-signal-model.md#sec-2-7)）；这里把同一展开反过来用，定量刻画同方向不同距离声源的程差。

设 $M$ 元均匀线阵（ULA）沿 $x$ 轴对称排列，第 $m$ 支麦克风坐标为 $(x_m, 0)$，中心位于原点 $(0, 0)$，总物理孔径 $D = \max_m x_m - \min_m x_m$。方位角 $\theta \in [-\pi/2, \pi/2]$ 自正横 $+y$ 轴向 $+x$ 轴度量，则距原点 $r$、方位角 $\theta$ 的点声源位于 $(r\sin\theta, r\cos\theta)$，它到第 $m$ 支麦克风的精确距离 $r_m(r, \theta)$ 为：

$$\begin{aligned}
r_m(r,\theta)&=\sqrt{(r\sin\theta-x_m)^2+(r\cos\theta)^2}\\
&=\sqrt{r^2+x_m^2-2rx_m\sin\theta}.
\end{aligned}\tag{15-9}$$

为看清它与远场平面波的关系，从根号提出 $r$ 并令 $u = -\frac{2x_m\sin\theta}{r} + \frac{x_m^2}{r^2}$。在 $r \gg |x_m|$ 条件下，代入二阶泰勒展开 $\sqrt{1 + u} = 1 + \frac{1}{2}u - \frac{1}{8}u^2 + \mathcal O(u^3)$，按 $r^{-1}$ 阶合并各项：

$$\begin{aligned}
r_m(r,\theta)-r
&=r\Biggl[1+\frac{1}{2}\!\left(
-\frac{2x_m\sin\theta}{r}+\frac{x_m^2}{r^2}\right)\\
&\quad-\frac{1}{8}\!\left(-\frac{2x_m\sin\theta}{r}\right)^2
+\mathcal O\!\left(\frac{|x_m|^3}{r^3}\right)\Biggr]-r\\
&=-x_m\sin\theta+\frac{x_m^2\cos^2\theta}{2r}
+\mathcal O\!\left(\frac{|x_m|^3}{r^2}\right).
\end{aligned}\tag{15-10}$$

逐项读懂式(15-10)：第一项 $-x_m\sin\theta$ 与距离 $r$ 无关，是远场平面波线性程差，在正横 $\theta = 0^\circ$ 时恒为零。**第二项 $+\frac{x_m^2\cos^2\theta}{2r}$ 在 $\theta = 0^\circ$ 时恰好达到最大值 $\frac{x_m^2}{2r}$**，它正比于 $x_m^2$、反比于 $r$，正是分辨同方向不同距离声源的**球面波二次曲率程差**。

按全书统一的前向傅里叶核 $e^{-\mathrm{j}2\pi f t}$，记波数 $\kappa = 2\pi f / c = 2\pi / \lambda$。以原点距离 $r$ 为相位与幅度参考，建模时需区分两种球面波导向矢量——**纯相位曲率导向矢量** $\vec a_{\mathrm{ph}}(r, \theta)$ 与**含球面扩散衰减的导向矢量** $\vec a_{\mathrm{att}}(r, \theta)$：

$$\begin{aligned}
\bigl[\vec a_{\mathrm{ph}}(r,\theta)\bigr]_m
&=\exp\bigl(-\mathrm{j}\kappa\,[r_m(r,\theta)-r]\bigr),\\
\bigl[\vec a_{\mathrm{att}}(r,\theta)\bigr]_m
&=\frac{r}{r_m(r,\theta)}\,
\exp\bigl(-\mathrm{j}\kappa\,[r_m(r,\theta)-r]\bigr).
\end{aligned}\tag{15-11}$$

判断平面波近似何时适用，可沿用[第 2 章 §2.2.2](02_basics-signal-model.md#sec-2-2-2)的相位误差限。对正横方向，取阵列边缘 ($|x_m|=D/2$) 的二次曲率项引起的相位误差为 $\pi/8$，相应程差为 $\lambda/16$。令 $\frac{(D/2)^2}{2r_F}=\frac{\lambda}{16}$，得到这一误差限下的 **Fraunhofer 远场边界**。

$$r_F=\frac{2D^2}{\lambda}=\frac{2D^2 f}{c}.\tag{15-12}$$

在相同的相位误差限下，$r_F$ 与总孔径平方 $D^2$ 和频率 $f$ 成正比。孔径缩小为五分之一，$r_F$ 变为二十五分之一。能否区分两个距离，还要看两组导向矢量相差多少，以及所需滤波权重会放大多少麦克风底噪。

#### 同方向远场零陷：三麦距离气泡的二阶空间差分闭式解

如何让三支对称麦克风（坐标 $-d, 0, +d$，总孔径 $D = 2d$）“听见近处弯波前、屏蔽同向远处平波前”？可以想象在平静池塘里插三根等距细杆：如果近处扔下一颗石子，一圈**弯曲的池塘涟漪**会先碰到中间杆、稍晚一点才同时碰到左右两杆；而远处传来的大浪几乎是一条**笔直的直线**，三根杆同时起落。对三点做二阶中心差分 $[1, -2, 1]$ 就是在量涟漪的**曲率**：直线波前算出来是 $1 - 2 + 1 = 0$（精确相消），弯曲涟漪则留下非零响应。

借助[第 5 章 §5.5](05_beamforming.md#sec-5-5) 的线性约束最小方差（Linearly Constrained Minimum Variance，LCMV）闭式解 $\vec w = \mathbf R_{nn}^{-1}\mathbf C(\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C)^{-1}\vec f$ 与[第 1 章 §1.1.6](01_problem-definition.md#sec-1-1-6) 的白噪声增益 $\mathrm{WNG} = 1/\|\vec w\|_2^2$，我们在正横 $\theta = 0^\circ$ 上采用式(15-11) 纯相位模型推导精确闭式解（$r / r_m$ 幅度修正见 [E15-04](#e15-04)）。中心阵元距声源为 $r$，两侧阵元距声源均为 $\sqrt{r^2 + d^2}$，相对中心的额外程差与滞后相位为：

$$\begin{aligned}
\Delta r(r)&=\sqrt{r^2+d^2}-r,\\
\phi(r)&=-\kappa\,\Delta r(r)
=-\frac{2\pi}{\lambda}\!\left(\sqrt{r^2+d^2}-r\right)<0.
\end{aligned}\tag{15-13}$$

令复单位相量 $u_1 = e^{\mathrm{j}\phi_1}$（其中 $\phi_1 = \phi(r_1)$），则近场目标导向矢量为 $\vec a_1 = [u_1, 1, u_1]^\top$，同方向无穷远平面波（$r \to \infty$ 时 $\phi \to 0$）的导向矢量为 $\vec a_\infty = [1, 1, 1]^\top$。在空间白传感器底噪（$\mathbf R_{nn} = \mathbf R_{vv} = \mathbf I_3$）下，最小化传感器自噪声放大功率 $\|\vec w\|_2^2$ 的双约束 LCMV 优化为：

$$\begin{gathered}
\min_{\vec w\in\mathbb{C}^3}\;\|\vec w\|_2^2\\
\text{s.t.}\quad\vec w^H\vec a_1=1,\quad\vec w^H\vec a_\infty=0.
\end{gathered}\tag{15-14}$$

设 $3 \times 2$ 约束矩阵 $\mathbf C = [\vec a_1, \vec a_\infty]$、期望响应 $\vec f = [1, 0]^\top$，最小范数解满足 $\vec w = \mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$。利用左右对称性，分三步写出 $\vec w = [w_{-1}, w_0, w_{+1}]^\top$：

1. **利用对称性降维**：由最小范数解 $\vec w = \mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$，令系数向量 $\vec\alpha=(\mathbf C^H\mathbf C)^{-1}\vec f=[\alpha_1,\alpha_2]^\top$，则 $\vec w=\alpha_1\vec a_1+\alpha_2\vec a_\infty$ 必落在 $\{\vec a_1, \vec a_\infty\}$ 张成的列空间内（任何与该列空间正交的反对称分量都不改变两条约束，却只会增大 $\|\vec w\|_2^2$，因而在最优解中必为零）。由于 $\vec a_1$ 与 $\vec a_\infty$ 均左右对称，两者的线性组合必然满足两侧权重相等，记 $w_{-1} = w_{+1} = w_{\mathrm{out}}$。
2. **代入远场零陷约束**：$\vec w^H [1, 1, 1]^\top = w_{\mathrm{out}}^* + w_0^* + w_{\mathrm{out}}^* = 0$，移项得 $w_0^* = -2w_{\mathrm{out}}^*$，两边取共轭得到 $w_0 = -2w_{\mathrm{out}}$。权重正比于二阶空间中心差分 $[1, -2, 1]^\top$。正横平面波在三个阵元的相位一致，因而精确抵消。其他来向的平面波有不同的阵元相位，须另算响应。
3. **代入近场无失真约束**：把 $w_0 = -2w_{\mathrm{out}}$ 代入 $\vec w^H [u_1, 1, u_1]^\top = 1$，展开得 $w_{\mathrm{out}}^* u_1 - 2w_{\mathrm{out}}^* + w_{\mathrm{out}}^* u_1 = 2w_{\mathrm{out}}^*(u_1 - 1) = 1$。解出 $w_{\mathrm{out}}^* = \frac{1}{2(u_1 - 1)}$，再取共轭（$u_1^* = e^{-\mathrm{j}\phi_1}$），得到闭式最优权重：

$$\vec w_{\mathrm{bubble}}
=\frac{1}{2\bigl(e^{-\mathrm{j}\phi_1}-1\bigr)}
\begin{bmatrix}1\\-2\\1\end{bmatrix}.\tag{15-15}$$

![图126：近场球面波前曲率、二阶空间差分与声学距离气泡边界几何](../figures/fig126_nearfield_distance_bubble_geometry.png)

*图 126：正横 $0^\circ$ 上的波前曲率与距离气泡。(a) $[1, -2, 1]$ 二阶空间差分对弯曲球面波与理想平面波的响应；(b) 用 $r_F = 2D^2/\lambda$ 标出正横平面波近似的距离尺度。*

对照图 126 与[第 2 章 §2.2.2](02_basics-signal-model.md#sec-2-2-2) 的近远场路程差界，可以把上面的代数机制直观读懂：

- **子图 (a) 波前曲率与 $[1, -2, 1]$ 二阶差分相消**：同处于正横 $0^\circ$ 轴线上的近场源呈明显圆弧，声波先到中心麦再晚到两侧麦（额外程差 $\Delta r_1 = \sqrt{r_1^2+d^2}-r_1 > 0$），相量 $[u_1, 1, u_1]^\top$ 经 $[1, -2, 1]$ 差分后留下非零响应 $2(u_1 - 1)$；远处源波前近乎平直（$\Delta r_\infty \approx 0$），三麦同相 $[1, 1, 1]^\top$ 经 $[1, -2, 1]$ 精确抵消为零。
- **子图 (b) 正横曲率的距离尺度**：式(15-12) 和[第 2 章 §2.2.2](02_basics-signal-model.md#sec-2-2-2) 用约 $\lambda/16$ 的阵列边缘程差定义 $r_F$。跨过这个距离时，曲率逐渐变弱。能否分开两个同向声源，要看两组导向矢量的差异和处理后的底噪。两路距离都远大于 $r_F$ 时，导向矢量趋近重合。

接下来将式(15-15) 作用于任意正横距离 $r$ 的球面波 $\vec a(r, 0^\circ) = [e^{\mathrm{j}\phi(r)}, 1, e^{\mathrm{j}\phi(r)}]^\top$。先展开复内积，再代入欧拉半角恒等式 $|e^{\mathrm{j}\phi} - 1|^2 = (1 - \cos\phi)^2 + \sin^2\phi = 2 - 2\cos\phi = 4\sin^2(\phi / 2)$，即可求出**径向距离功率响应** $|B(r, 0^\circ)|^2$ 与**白噪声增益（WNG）**：

$$\begin{aligned}
|B(r,0^\circ)|^2&=|\vec w_{\mathrm{bubble}}^H\vec a(r,0^\circ)|^2\\
&=\left|\frac{2e^{\mathrm{j}\phi(r)}-2}{2\bigl(e^{\mathrm{j}\phi_1}-1\bigr)}\right|^2
=\left|\frac{e^{\mathrm{j}\phi(r)}-1}{e^{\mathrm{j}\phi_1}-1}\right|^2
=\frac{\sin^2\!\bigl(\phi(r)/2\bigr)}{\sin^2(\phi_1/2)},
\end{aligned}\tag{15-16}$$

$$\begin{aligned}
\|\vec w_{\mathrm{bubble}}\|_2^2
&=\frac{1^2+(-2)^2+1^2}{4\,|e^{-\mathrm{j}\phi_1}-1|^2}
=\frac{6}{16\sin^2(\phi_1/2)}
=\frac{3}{8\sin^2(\phi_1/2)},\\
\mathrm{WNG}&=\frac{1}{\|\vec w_{\mathrm{bubble}}\|_2^2}
=\frac{8}{3}\sin^2\!\left(\frac{\phi_1}{2}\right).
\end{aligned}\tag{15-17}$$

先做两项退化极限自检：在目标位置 $r = r_1$ 处，$\phi(r_1) = \phi_1$，式(15-16) 精确给出 $|B(r_1, 0^\circ)|^2 = 1$；当声源退向无穷远 $r \to \infty$ 时，$\phi(r) \to 0$，响应精确归零。

代入两个极端相位滞后就能直观摸清数量级：大孔径给出 $\phi_1 = -\pi/2$ 时，$\sin^2(-\pi/4) = 1/2$，式(15-17) 给出 $\mathrm{WNG} = 4/3$（$+1.25\ \mathrm{dB}$），底噪反而受抑；小孔径使 $|\phi_1| = 0.03\ \mathrm{rad}$ 时，$\mathrm{WNG} \approx 6.0\times 10^{-4}$（$-32.2\ \mathrm{dB}$），热噪声暴涨逾千倍。

在 $r_1, r_2 \gg d$ 的小角度区，$\phi(r) \approx -\pi d^2 / (\lambda r)$，远端干扰功率按 $(r_1 / r_2)^2$ 衰减（远 $10$ 倍约抑 $20\ \mathrm{dB}$）。但该机制也有明确的孔径与频率红线：一旦 $r_1 \gg r_F = 2D^2/\lambda$，二阶差分必陷入下节分析的底噪放大困境。

#### 孔径缩水与白噪声增益塌缩：可穿戴小阵列的物理红线 [★★ 进阶选读]

普通三麦远场延迟求和波束（Delay-and-Sum Beamformer，DSB）$\vec w_{\mathrm{DSB}} = [1/3, 1/3, 1/3]^\top$ 的白噪声增益为 $\mathrm{WNG}_{\mathrm{DSB}} = 3$（$+4.77\ \mathrm{dB}$），能压低麦克风底噪。而距离气泡靠二阶差分 $[1, -2, 1]^\top$ 抵消平面波：当间距 $d$ 过小或频率 $f$ 过低致 $|\phi_1| \ll 1$ 时，为什么白噪声增益会按间距的**四次方**陡降？顺着“二次叠二次”的三步代数链一眼看清：

1. **球面曲率程差出第一个 $d^2$**：当 $d \ll r_1$ 时，由式(15-10) 得正横外侧额外程差 $\Delta r_1 = \sqrt{r_1^2+d^2}-r_1 \approx \frac{d^2}{2r_1}$；
2. **乘以波数得滞后相位**：$\phi_1 = -\frac{2\pi f}{c}\Delta r_1 \approx -\frac{\pi f d^2}{c r_1}$，同样正比于 $d^2$；
3. **小角正弦平方再叠一次平方**：在 $|\phi_1|\ll 1$ 时有 $\sin(\phi_1/2)\approx\phi_1/2$，代入式(15-17) 得：

   $$\mathrm{WNG} = \frac{8}{3}\sin^2\!\left(\frac{\phi_1}{2}\right)
   \approx \frac{2}{3}\phi_1^2
   \approx \frac{2\pi^2 d^4 f^2}{3 r_1^2 c^2}\propto d^4.$$

几何曲率的 $d^2$ 与功率增益的平方相乘，形成了严苛的四次方物理红线：把阵元间距缩至原来的 $1/5$（如从 $10\ \mathrm{cm}$ 缩到 $2\ \mathrm{cm}$），线性白噪声增益骤降 $5^4 = 625$ 倍，换算分贝约恶化 $10\log_{10}625 \approx 27.96\ \mathrm{dB}$（这正是下文算例 15-2 中大、小孔径相差 $27.61\ \mathrm{dB}$ 的根源）。

在 $|\phi_1| \ll 1$ 区域如果直接硬解式(15-14)，分母 $e^{-\mathrm{j}\phi_1} - 1 \to 0$ 会把各支麦克风的热噪声放大几十甚至上千倍。工程上常给约束 Gram 阵加上阻尼 $\delta > 0$——相当于在硬约束上**稍微松一口子**，允许目标增益略微低于 $1$、远场零陷不再绝对为零，以此换取权重范数大幅收敛：

$$\vec w_{\mathrm{reg}}
=\mathbf C\bigl(\mathbf C^H\mathbf C+\delta\mathbf I_2\bigr)^{-1}
\vec f.\tag{15-18}$$

为什么要在**约束空间的 $2\times 2$ Gram 阵**上加 $\delta\mathbf I_2$，而不是在传感器空间对 $\mathbf R_{nn} = \mathbf I_3$ 加白噪加载 $\varepsilon\mathbf I_3$？因为后者只是把 $\mathbf I_3$ 乘以标量 $(1 + \varepsilon)$，代入 $\mathbf R_{nn}^{-1}\mathbf C(\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C)^{-1}\vec f$ 后分子分母精确抵消，解纹丝不动。

反观式(15-18)，从直接展开即相等的矩阵分配律 $\mathbf C(\mathbf C^H\mathbf C+\delta\mathbf I_2) = (\mathbf C\mathbf C^H+\delta\mathbf I_3)\mathbf C$ 出发，两边同时左乘 $(\mathbf C\mathbf C^H+\delta\mathbf I_3)^{-1}$、右乘 $(\mathbf C^H\mathbf C+\delta\mathbf I_2)^{-1}$，便得到推入恒等式 $\mathbf C(\mathbf C^H\mathbf C+\delta\mathbf I_2)^{-1} = (\mathbf C\mathbf C^H+\delta\mathbf I_3)^{-1}\mathbf C$；再右乘 $\vec f$ 即知式(15-18) 精确求解软约束最小二乘 $\min_{\vec w}\|\mathbf C^H\vec w - \vec f\|_2^2 + \delta\|\vec w\|_2^2$。当 $\vec a_1$ 与 $\vec a_\infty$ 几乎共线时，式(15-18) 虽能压住权重范数，却不得不以同时牺牲近场增益 $|B(r_1, 0^\circ)|^2 < 1$ 与远场零陷深度为代价。

#### 锚点手算算例 15-2：10 cm 桌面线阵对 2 cm 微型线阵的距离气泡复算

设声速 $c = 343\ \mathrm{m/s}$、频率 $f = 3430\ \mathrm{Hz}$（波长 $\lambda = c / f = 0.10\ \mathrm{m}$），正横近场目标位于 $r_1 = 0.40\ \mathrm{m}$，同向远端干扰位于 $r_2 = 4.00\ \mathrm{m}$。下面并列复算桌面线阵（$d = 0.10\ \mathrm{m}$，$D = 0.20\ \mathrm{m}$）与微型耳柄线阵（$d = 0.02\ \mathrm{m}$，$D = 0.04\ \mathrm{m}$），对应函数 `broadside_distance_bubble_weights`：

1. **桌面线阵（$d = 0.10\ \mathrm{m}$，$D = 0.20\ \mathrm{m}$）**：

    - 由式(15-12) 算菲涅耳边界：$r_F = 2 \times 0.20^2 / 0.10 = 0.80\ \mathrm{m} > r_1 = 0.40\ \mathrm{m}$，目标落在菲涅耳近场区内。
    - 由式(15-13) 算程差与曲率相位：$\Delta r_1 = \sqrt{0.17} - 0.40 \approx 12.311\ \mathrm{mm}$，滞后相位 $\phi_1 \approx -44.32^\circ$（$-0.7735\ \mathrm{rad}$）。
    - 代入式(15-17) 算白噪声增益：$\sin(\phi_1/2) \approx -0.37718$，故 $\mathrm{WNG} = \frac{8}{3}\sin^2(\phi_1/2) \approx 0.3794$（$-4.21\ \mathrm{dB}$），自噪声代价温和。
    - 代入式(15-16) 算 $r_2 = 4.00\ \mathrm{m}$ 干扰抑制：$\Delta r_2 = \sqrt{16.01} - 4.00 \approx 1.2498\ \mathrm{mm}$，$\phi_2 \approx -4.499^\circ$，$\sin^2(\phi_2/2) \approx 0.001541$，功率比 $|B(r_2, 0^\circ)|^2 \approx 0.01083$，即对**同方向** $4\ \mathrm{m}$ 干扰实现了 **$19.65\ \mathrm{dB}$ 物理空间抑制**。

2. **微型线阵（$d = 0.02\ \mathrm{m}$，$D = 0.04\ \mathrm{m}$）**：

    - 菲涅耳边界骤缩 25 倍至 $r_F = 0.032\ \mathrm{m}$（仅 $3.2\ \mathrm{cm}$），$0.40\ \mathrm{m}$ 说话人已落入远场。
    - 程差缩至 $\Delta r_1 = \sqrt{0.1604} - 0.40 \approx 0.500\ \mathrm{mm}$，曲率相位仅剩 $\phi_1 \approx -1.80^\circ$。
    - 代入式(15-17) 得 $\mathrm{WNG} \approx 6.571 \times 10^{-4}$，即 **$\mathrm{WNG} = -31.82\ \mathrm{dB}$**，权重范数 $\|\vec w\|_2 \approx 39.01$，将传感器热噪声功率放大了 $1522$ 倍。

这个微型三麦阵列的相邻阵元间距为 $d=2\ \mathrm{cm}$，两端之间的总孔径为 $D=2d=4\ \mathrm{cm}$。在本例 $3430\ \mathrm{Hz}$、目标距离 $0.40\ \mathrm{m}$ 的条件下，满足近处单位响应和远场零陷所需的大权重会显著放大自噪声。对眼镜或双耳阵列，可按实际孔径、工作频带和噪声水平重新核算曲率与白噪声增益，再决定哪些频带适合用距离筛选。

#### 二抽头因果实滤波器与合成音频试听验算 [★★ 进阶选读]

式(15-15) 求出的正横距离气泡权重 $\vec w_{\mathrm{bubble}} \in \mathbb{C}^3$ 是复向量。如何把它转成直接处理实采样流 $x_m[n]$ 的因果时域滤波器，既避免整块 FFT 循环卷积边界伪影，又在目标频率 $f_{\mathrm{tar}}$ 上保持零相位失真、对全频带正横平面波维持精确零陷？

做法是给每通道构造**二抽头因果实系数 FIR 滤波器**（见 `broadside_two_tap_real_fir`）；此处采用零基下标 $m \in \{0, 1, 2\}$，依次对应前文左、中、右阵元 $\{-1, 0, +1\}$。对数字角频率 $\Omega_{\mathrm{tar}} = 2\pi f_{\mathrm{tar}} / f_s \in (0, \pi)$（满足 $\sin\Omega_{\mathrm{tar}} > 0$），实滤波器 $h_m[0] + h_m[1]z^{-1}$ 在 $\Omega_{\mathrm{tar}}$ 处的频率响应为：

$$H_m(\Omega_{\mathrm{tar}})
=h_m[0]+h_m[1]e^{-\mathrm{j}\Omega_{\mathrm{tar}}}
=\bigl(h_m[0]+h_m[1]\cos\Omega_{\mathrm{tar}}\bigr)
-\mathrm{j}\,h_m[1]\sin\Omega_{\mathrm{tar}}.$$

令其精确等于内积波束 $y = \vec w^H\vec x$ 所需的共轭权重 $w_m^* = \operatorname{Re}(w_m) - \mathrm{j}\operatorname{Im}(w_m)$。先比对虚部解出 $h_m[1]$，再回代实部解出 $h_m[0]$，得到唯一实抽头系数与时域滤波式：

$$\begin{aligned}
h_m[1]&=\frac{\operatorname{Im}(w_m)}
{\sin\Omega_{\mathrm{tar}}},\\
h_m[0]&=\operatorname{Re}(w_m)
-h_m[1]\cos\Omega_{\mathrm{tar}},
\end{aligned}\tag{15-19}$$

$$y[n]=\sum_{m=0}^{M-1}\bigl(
h_m[0]\,x_m[n]+h_m[1]\,x_m[n-1]\bigr).\tag{15-20}$$

式(15-19)～(15-20) 同时满足两项关键性质：

1. **目标频点零失真匹配**：在 $f_{\mathrm{tar}}$ 上，它的幅度与相位与复数波束 $\vec w^H\vec x$ 精确一致，稳态输出无需事后拟合增益或对齐时延，即可直接与阵列中心目标参考逐点求差。
2. **正横平面波全频带零陷**：由于距离气泡权重满足 $\sum_{m=0}^2 w_m = 0$，其实部和与虚部和同时为零。代入式(15-19) 线性关系可知 $\sum_{m=0}^2 h_m[1] = 0$ 且 $\sum_{m=0}^2 h_m[0] = 0$，因此正横方向任意频率的远场平面波（包括另一频率的远端干扰）在两颗抽头上自动同步相消。

为了把这一理论落成可试听波形，本章在 `codes/chapters/ch15/tse_audio/` 构建了 6 份采样率 $f_s = 16\ \mathrm{kHz}$、时长 $2.0\ \mathrm{s}$（$32000$ 点）的受控双音合成音频（实现细节与校验核见[练习音频手册 §18](../codes/chapters/ch00/research/05_exercises_and_audio.md#tse-exercises-audio)）。

音频实验选用 $f_{\mathrm{tar}} = 3200\ \mathrm{Hz}$（$\Omega_{\mathrm{tar}} = 2\pi/5 = 72^\circ$）的近场目标（$r_1 = 0.40\ \mathrm{m}$）与 $f_{\mathrm{int}} = 2500\ \mathrm{Hz}$ 的同向 $4.00\ \mathrm{m}$ 球面波干扰，两者峰值幅度均为 $0.16$（稳态均方功率 $0.0128$，输入信干比 $0\ \mathrm{dB}$）。

三支麦克风另叠加峰值 $0.012$（功率 $7.2 \times 10^{-5}$，输入信噪比 $+22.5\ \mathrm{dB}$）的 $1100 / 1300 / 1700\ \mathrm{Hz}$ 独立正弦自噪声基底。之所以将目标频率从算例 15-2 的 $3430\ \mathrm{Hz}$ 调整为 $3200\ \mathrm{Hz}$，是因为在 $1.8\ \mathrm{s}$ 稳定评分窗 $\mathcal I = [1600, 30400)$（首尾各留 $800$ 点渐变）内，上述五个频率恰好分别完成 $5760, 4500, 1980, 2340, 3060$ 个整数周期，离散内积严格正交。

六份样本的声道配置与稳窗归一化均方误差（NMSE，相对近场目标参考功率）汇总如下；试听前请调低音量，完整三层对账记录见[距离气泡三层核验清单](../codes/chapters/ch15/tse_audio/MANIFEST.json)：

| 音频样本（试听与下载） | 声道、信号构成与稳窗指标核对 |
|---|---|
| [近场目标参考](../codes/chapters/ch15/tse_audio/tse_near_target_ref.wav) | 单声道；$r_1 = 0.40\ \mathrm{m}$ 处 $3200\ \mathrm{Hz}$ 纯净目标，稳窗均方功率 $0.0128$，用作统一比较基准 |
| [同向远端干扰参考](../codes/chapters/ch15/tse_audio/tse_far_interferer_ref.wav) | 单声道；$r_2 = 4.00\ \mathrm{m}$ 处 $2500\ \mathrm{Hz}$ 同向等幅干扰，稳窗均方功率 $0.0128$ |
| [三麦近场混合观测](../codes/chapters/ch15/tse_audio/tse_array_3ch.wav) | 三声道；$d = 10\ \mathrm{cm}$ 线阵原始拾音（含底噪），各声道稳窗均方功率 $0.025672$ |
| [传统远场延迟求和](../codes/chapters/ch15/tse_audio/tse_farfield_dsb.wav) | 单声道；等权波束 $[1/3, 1/3, 1/3]$，解析/浮点 NMSE 为 $1.2227$、PCM16 整型 NMSE 为 $1.2226$（$+0.87\ \mathrm{dB}$），同向干扰几乎原样残留 |
| [阵元间距10 cm的距离气泡](../codes/chapters/ch15/tse_audio/tse_bubble_d10cm.wav) | 单声道；无正则二抽头实滤波输出，解析/浮点与 PCM16 整型 NMSE 均降至 **$0.0246$（$-16.10\ \mathrm{dB}$）**，同向 $4\ \mathrm{m}$ 干扰压低 $21.72\ \mathrm{dB}$ |
| [阵元间距2 cm的正则气泡](../codes/chapters/ch15/tse_audio/tse_bubble_d2cm_illcond.wav) | 单声道；$d = 2\ \mathrm{cm}$、阻尼 $\delta = 2\times 10^{-4}$，解析/浮点 NMSE 为 $2.2762$、PCM16 整型 NMSE 为 **$2.2760$（$+3.57\ \mathrm{dB}$）**，目标衰减且底噪显著放大 |

本地生成或只读核验这组音频可执行：

```bash
.venv/bin/python -m codes.chapters.ch15.examples.generate_tse_audio
.venv/bin/python -m codes.chapters.ch15.examples.generate_tse_audio --check
```

建议按三步试听对照：

1. 先听 `tse_near_target_ref.wav`（较高的 $3200\ \mathrm{Hz}$ 目标音）与 `tse_far_interferer_ref.wav`（较低的 $2500\ \mathrm{Hz}$ 干扰音），记住两个音高；三声道原始观测 `tse_array_3ch.wav` 建议在音频软件或 Python 中分声道查看。
2. 切换对比 `tse_farfield_dsb.wav` 与 `tse_bubble_d10cm.wav`：远场 DSB 中高低双音几乎等幅并存，而 $10\ \mathrm{cm}$ 距离气泡把 $2500\ \mathrm{Hz}$ 低音大幅压除，仅留下清晰的 $3200\ \mathrm{Hz}$ 目标音。
3. 最后播放 `tse_bubble_d2cm_illcond.wav`，可以直观听到孔径跌破菲涅耳边界后，$1100 / 1300 / 1700\ \mathrm{Hz}$ 三频底噪和弦反过来压过目标声的物理代价。

![图81：近场球面波距离气泡的径向抑制与小孔径底噪边界](../figures/fig81_nearfield_distance_bubble.png)

图 81 用配套音频的目标频率 $3200\ \mathrm{Hz}$ 和小孔径正则系数 $\delta=2\times 10^{-4}$，对照距离、间距的理论计算和音频读回结果。算例 15-2 取 $3430\ \mathrm{Hz}$，便于用波长 $\lambda = 0.10\ \mathrm{m}$ 手算。

- **子图 (a) 径向距离响应**：固定 $3200\ \mathrm{Hz}$，横轴为径向距离 $r \in [0.15, 5.0]\ \mathrm{m}$，纵轴为功率增益（dB）。红虚线（远场 DSB，$10\ \mathrm{cm}$）在极近场 $r = 0.15\ \mathrm{m}$ 处因曲率失配略跌至 $-3.3\ \mathrm{dB}$（精确 $-3.32\ \mathrm{dB}$），在远场保持 $0\ \mathrm{dB}$ 无抑制能力；蓝实线（$10\ \mathrm{cm}$ 距离气泡）在 $r_1 = 0.40\ \mathrm{m}$ 精确穿过 $0\ \mathrm{dB}$，在 $r_2 = 4.00\ \mathrm{m}$ 压低至 $-19.68\ \mathrm{dB}$；橙点划线（$2\ \mathrm{cm}$ 正则气泡）则在 $r_1$ 处衰减至 $-2.00\ \mathrm{dB}$，同时失去近场增益与远场抑制斜率。
- **子图 (b) 阵元间距与 WNG**：固定 $3200\ \mathrm{Hz}$，横轴为间距 $d$（cm），纵轴为无正则 $\mathrm{WNG}$（dB）。小间距下，线性 $\mathrm{WNG}$ 约按 $d^4$ 降低。图中以 $-10\ \mathrm{dB}$ 为参照，标出 $d = 10\ \mathrm{cm}$ 时的 $-4.8\ \mathrm{dB}$ 和 $d = 2\ \mathrm{cm}$ 时的 $-32.4\ \mathrm{dB}$。
- **子图 (c) 音频验算（$3200\ \mathrm{Hz},\ \delta=2\times 10^{-4}$）：双频幅度**：柱状图直接对比三种波束输出中 $3200\ \mathrm{Hz}$ 近场目标（蓝柱）与 $2500\ \mathrm{Hz}$ 远场干扰（红斜线柱）的峰值幅度，水平虚线标出原始输入幅度 $0.16$。远场 DSB 输出为 $0.15$ 与 $0.16$，干扰几乎无衰减；间距 $d=10\ \mathrm{cm}$ 的距离气泡保住 $0.16$ 目标并将干扰压低至 $0.01$（精确 $0.0131$，抑制 $21.72\ \mathrm{dB}$）；间距 $d=2\ \mathrm{cm}$ 的正则化气泡将目标幅度降至 $0.13$，干扰仍残留 $0.04$。
- **子图 (d) 音频验算（$3200\ \mathrm{Hz},\ \delta=2\times 10^{-4}$）：参考误差比**：对比三者稳窗归一化误差比 $E_{\mathrm{PCM}} / P_{\mathrm{ref}}$，依次为 $1.22$（精确 $1.2226$）、$0.02$（精确 $0.0246$）与 $2.28$（精确 $2.2760$），清晰印证小孔径正则气泡虽压住了部分干扰，却因目标衰减与底噪放大反而推高了总误差。

<a name="sec-15-4"></a>

### 15.4 说话人日志评价指标与硬单标签聚类的重叠盲区

#### 说话人日志误差率（DER）的三项分解与最优排列匹配

当场景从“已知单一目标”扩展到“人数未知的多人会议室”时，前端首先要回答“谁在什么时间段说了话”——即**说话人日志（Speaker Diarization）**。把一段会议录音均匀分成 $T$ 帧，每帧时长 $\Delta T$ 秒，录音物理总时长为 $T_{\mathrm{rec}} = T\Delta T$。

设真实说话人数为 $K_{\mathrm{ref}}$，系统预测的轨道数为 $K_{\mathrm{hyp}}$，取 $K = \max(K_{\mathrm{ref}}, K_{\mathrm{hyp}})$ 并将较少一侧补全零空轨道。为避免与 STFT 频点 $k$ 混淆，本节统一以 $s \in \{1, \ldots, K\}$ 编号说话人：记二值参考活动矩阵为 $\mathbf R \in \{0, 1\}^{K \times T}$、预测活动矩阵为 $\mathbf H \in \{0, 1\}^{K \times T}$，其中 $r_{s,t} = 1$ 表示第 $s$ 位真实说话人在第 $t$ 帧发声。

由于日志输出的簇编号（如“说话人 A / B”）没有固定顺序，国际标准（[NIST RT-06 评测规范](https://www.nist.gov/itl/iad/mig/rich-transcription-evaluation)）先在全部双射排列 $\pi \in \mathcal S_K$ 中找使匹配时长最大的最优一对一映射 $\pi^\star$，再逐帧统计三类互斥误差：

1. **参考总说话人时长分母 $T_{\mathrm{ref}}$**：累加每位真实说话人各自的发声时长。需要注意，**双人同时说话 $1\ \mathrm{s}$ 会贡献 $2\ \mathrm{s}$ 参考说话人时长**，因此存在重叠语音时 $T_{\mathrm{ref}}$ 可以大于录音物理时长 $T_{\mathrm{rec}}$：

    $$\begin{aligned}
    N_{\mathrm{ref}}(t)&=\sum_{s=1}^{K}r_{s,t},\\
    T_{\mathrm{ref}}&=\Delta T\sum_{t=0}^{T-1}N_{\mathrm{ref}}(t).
    \end{aligned}\tag{15-21}$$

2. **逐帧漏检（Miss）、虚警（FA）与说话人混淆（Confusion）**：固定排列 $\pi$，记第 $t$ 帧预测活跃人数为 $N_{\mathrm{hyp}}(t) = \sum_{s=1}^K h_{\pi(s),t}$，身份正确命中的人数为 $N_{\mathrm{cor}}^{(\pi)}(t) = \sum_{s=1}^K r_{s,t} h_{\pi(s),t}$，则该帧的三项人数误差定义为：

    $$\begin{aligned}
    E_{\mathrm{miss}}(t)&=\max\bigl(0,\;
    N_{\mathrm{ref}}(t)-N_{\mathrm{hyp}}(t)\bigr),\\
    E_{\mathrm{FA}}(t)&=\max\bigl(0,\;
    N_{\mathrm{hyp}}(t)-N_{\mathrm{ref}}(t)\bigr),\\
    E_{\mathrm{conf}}^{(\pi)}(t)&=\min\bigl(
    N_{\mathrm{ref}}(t),N_{\mathrm{hyp}}(t)\bigr)
    -N_{\mathrm{cor}}^{(\pi)}(t).
    \end{aligned}\tag{15-22}$$

对式(15-22) 的混淆项 $E_{\mathrm{conf}}^{(\pi)}(t)$ 可以用“配对槽位”来理解：每帧多报的人数已计入虚警、少报的人数已计入漏检，剩下能在真值与预测之间两两配对的槽位恰好有 $\min\bigl(N_{\mathrm{ref}}(t), N_{\mathrm{hyp}}(t)\bigr)$ 个；扣除其中身份完全对上的 $N_{\mathrm{cor}}^{(\pi)}(t)$ 个，余下的就是“报了有人说话、却贴错人名”的混淆人数。举一个单帧微例：若某帧真实发声者为甲、乙（$N_{\mathrm{ref}}=2$），系统只报出丙一人（$N_{\mathrm{hyp}}=1, N_{\mathrm{cor}}=0$），则漏检 $2-1=1$、虚警 $0$、配对槽位 $\min(2,1)=1$，混淆为 $1-0=1$（漏掉一人、另一人还贴错名，同一人不会被重复计两次）。再对式(15-22) 三式求和做一步代数核验：无论 $a \ge b$ 还是 $b > a$，恒有 $\max(0, a - b) + \max(0, b - a) + \min(a, b) = \max(a, b)$。因此第 $t$ 帧三项误差之和等于 $\max\bigl(N_{\mathrm{ref}}(t), N_{\mathrm{hyp}}(t)\bigr) - N_{\mathrm{cor}}^{(\pi)}(t)$。

因为 $E_{\mathrm{miss}}(t)$ 与 $E_{\mathrm{FA}}(t)$ 不依赖排列 $\pi$，最小化总误差等价于在 $K \times K$ 整数共现矩阵 $M_{s,j} = \sum_{t=0}^{T-1} r_{s,t} h_{j,t}$ 上求**最大权二分图匹配**，可用匈牙利算法在 $\mathcal O(K^3)$ 时间内精确解出 $\pi^\star$：

$$\begin{aligned}
\pi^\star&=\arg\max_{\pi\in\mathcal S_K}
\sum_{s=1}^{K}\sum_{t=0}^{T-1}r_{s,t}\,h_{\pi(s),t},\\
\mathrm{DER}&=\frac{\sum_{t=0}^{T-1}\bigl[
E_{\mathrm{miss}}(t)+E_{\mathrm{FA}}(t)
+E_{\mathrm{conf}}^{(\pi^\star)}(t)\bigr]}
{\sum_{t=0}^{T-1}N_{\mathrm{ref}}(t)}.
\end{aligned}\tag{15-23}$$

式(15-23)和式(15-24)都要求参与评分的参考说话人总时长 $T_{\mathrm{ref}}>0$。如果参考全程静音，DER 无定义，可单独报告虚警说话人时长。

评测日志系统时需要注意两项常见误区：

1. **$\mathrm{DER}$ 为何可以合法超过 $100\%$（$\mathrm{DER} > 1.0$）**：它不是传统“错帧占总帧数比例”，而是**三项误差时长之和除以真实发言总时长**。只要系统在静音段幻想出多条虚警轨道，把 $E_{\mathrm{FA}}(t)$ 叠加在原有漏检与混淆之上，分子完全可以大于分母，因此评测脚本不应做 $\min(1.0, \cdot)$ 截断。
2. **显式声明宽容边界（Forgiveness Collar）与重叠段口径**：同一段参考和预测，使用不同的边界豁免或重叠处理规则会得到不同 DER。[DIHARD II](https://www.isca-archive.org/interspeech_2019/ryant19_interspeech.pdf)采用零宽容边界并计入重叠语音，[CHiME-7](https://www.isca-archive.org/chime_2023/cornell23_chime.pdf#page=2)沿用 CHiME-6 的 $250\ \mathrm{ms}$ DER 宽容边界。[CHiME-8 DASR](https://www.chimechallenge.org/challenges/chime8/task1/submission)用于排名的 $5\ \mathrm{s}$ 宽容边界属于词级指标 tcpWER。比较 DER 前，先确认评分区间、参考边界豁免和重叠段规则。

#### 硬单标签聚类在重叠语音帧上的误差下界证明 [★★ 进阶选读]

早期级联流水线通常按“语音活动检测（Voice Activity Detection，VAD）分段 $\to$ 每段提一个声纹向量 $\to$ 聚类给每帧分配**至多一个**标签”运行。在自然多人讨论（重叠占比常达 $15\%$～$30\%$）中，这套框架为何总存在难以突破的瓶颈？

从式(15-22) 出发可以直接推出严格下界。硬单标签聚类器在任意帧 $t$ 满足约束 $N_{\mathrm{hyp}}(t) \le 1$，因此漏检人数满足 $E_{\mathrm{miss}}(t) = \max\bigl(0, N_{\mathrm{ref}}(t) - N_{\mathrm{hyp}}(t)\bigr) \ge \max\bigl(0, N_{\mathrm{ref}}(t) - 1\bigr)$。即使系统拥有完美 VAD（$E_{\mathrm{FA}}(t) = 0$）与零身份混淆（$E_{\mathrm{conf}}(t) = 0$），逐帧累加并除以 $\sum_t N_{\mathrm{ref}}(t)$ 仍锁死在如下正下界之上：

$$\mathrm{DER}_{\mathrm{single}}
\ge\mathrm{DER}_{\min}^{\mathrm{single}}
=\frac{\sum_{t=0}^{T-1}\max\!\bigl(0,\;N_{\mathrm{ref}}(t)-1\bigr)}
{\sum_{t=0}^{T-1}N_{\mathrm{ref}}(t)}.\tag{15-24}$$

式(15-24) 给出了明确的架构结论：只要保留“每帧至多一个标签”的假设，无论声纹编码器多强，都无法削减分毫重叠漏检下界。处理重叠对话必须允许同一帧激活多条说话人轨，代表框架包括端到端神经日志（EEND，[Fujita 等，Interspeech 2019](https://doi.org/10.21437/Interspeech.2019-2899)）与目标说话人语音活动检测（TS-VAD，[Medennikov 等，Interspeech 2020](https://arxiv.org/abs/2005.07272)）。

会议录音没有固定的说话人编号。同一位说话人被分到不同输出槽时，训练仍应给予相同评价。**EEND-PIT** 沿用[第 8 章 §8.1](08_speech-separation.md#sec-8-1) 的置换不变训练，在参考说话人与输出槽之间寻找总损失最小的匹配，并沿选中的匹配更新梯度。

对于人数未知的录音，**EEND-EDA** 把每个候选说话人编码成一块**“人像磁铁”——吸引子（Attractor）** $\vec a_s$：序列解码器边读全局隐状态边按需吐出磁铁，每一帧声学嵌入 $\vec e_t$ 和哪几块磁铁的吸力大（内积过 Sigmoid 大于 $0.5$），就说明这几个人在该帧同时开口；一旦新吐出磁铁的存在概率 $q_s$ 跌破 $0.5$，解码器自动停机（见图 176）。

![图176：多人重叠语音的 DER 误差下界与 EEND-EDA 动态吸引子多标签解码](../figures/fig176_der_overlap_eend_attractors.png)

读图 176 可把两项核心机制一眼看清：**子图 (a)** 把 $10\ \mathrm{s}$ 双人会议的 `MS / FA / SC` 三项误差展开在时间轴上——$2.0\ \mathrm{s}$ 双人重叠区把任何硬单标签系统的漏检下界锁死在 $2.0 / 10.4 = 19.2\%$；**子图 (b)** 展示 EEND-EDA 按需吐出两块有效人像磁铁 $\vec a_1, \vec a_2$ 并在 $q_3 = 0.12 < 0.5$ 处自动停机，底部曲线在重叠区同时让两轨后验跃过 $0.5$，彻底打破单标签下界。

结合 Logistic Sigmoid 函数 $\sigma(z) = (1 + e^{-z})^{-1}$（见[第 0 章 §0.5.1](00_math-foundations.md#sec-0-5-1)）与二元交叉熵（BCE），先看 **EEND-PIT 置换不变二元交叉熵损失**。记单帧单槽的二元交叉熵（真值 $y \in \{0, 1\}$、预测后验 $\hat y \in (0, 1)$）为：

$$\mathrm{BCE}(y,\hat y)
=-\bigl[y\ln\hat y+(1-y)\ln(1-\hat y)\bigr].$$

给定 $T$ 帧录音和 $K$ 个固定输出槽，逐帧的活动概率为 $\hat y_{t,s}\in(0,1)$。各槽独立打分，因此同一帧可以有多位说话人同时活动。令双射 $\pi\in\mathcal S_K$ 将参考说话人 $s$ 配到输出槽 $\pi(s)$，则 **EEND-PIT** 的训练目标为

$$\mathcal L_{\mathrm{PIT}}
=\frac{1}{TK}\min_{\pi\in\mathcal S_K}
\sum_{t=1}^{T}\sum_{s=1}^{K}
\mathrm{BCE}\bigl(y_{t,s},\;\hat y_{t,\pi(s)}\bigr).$$

取一个 $K = 2, T = 2$ 的小算例检验排列选取：第 1 帧单讲真值 $(y_{1,1}, y_{1,2}) = (1, 0)$，第 2 帧双讲真值 $(1, 1)$。设网络输出槽位翻转：第 1 帧 $(\hat y_{1,1}, \hat y_{1,2}) = (0.1, 0.9)$，第 2 帧 $(0.8, 0.9)$。分别核算两种排列：

- **恒等排列 $\pi_1 = (1, 2)$**：第 1 帧真值 $(1, 0)$ 配预测 $(0.1, 0.9)$，两槽分别代入 $y=1$ 与 $y=0$ 分支得 $-\ln(0.1) - \ln(1 - 0.9) = -\ln 0.1 - \ln 0.1 \approx 4.605$；第 2 帧得 $-\ln 0.8 - \ln 0.9 \approx 0.329$，四项均值 $4.934 / 4 \approx 1.233$；
- **对调排列 $\pi_2 = (2, 1)$**：第 1 帧真值 $(1, 0)$ 配预测 $(0.9, 0.1)$，两槽代入得 $-\ln(0.9) - \ln(1 - 0.1) = -2\ln 0.9 \approx 0.211$；第 2 帧仍为 $0.329$，四项均值 $0.539 / 4 \approx 0.135$。

两人例可直接比较两种排列，选中 $\pi_2$，平均损失约为 $0.135$。对更多说话人，可先构造代价矩阵 $C_{sj}=\sum_{t=1}^T\mathrm{BCE}(y_{t,s},\hat y_{t,j})$。原式的最小化随之化为 $\min_\pi\sum_s C_{s,\pi(s)}$。构造代价矩阵需要 $O(TK^2)$ 运算，匈牙利算法用 $O(K^3)$ 运算找到精确匹配。这种做法依赖损失可按说话人对相加。输出槽数仍限制同时可表示的人数，例如三个说话人同时发言时，两个槽最多能给出两人的活动标签。[成对代价与最优指派](https://www.isca-archive.org/interspeech_2021/dovrat21_interspeech.pdf#page=2)。

再看突破固定槽位上限的 **EEND-EDA（编码器—解码器吸引子）**。Horiguchi 等（[IEEE/ACM TASLP 2022](https://doi.org/10.1109/TASLP.2022.3162080)）将主干输出的一组 $D$ 维帧嵌入 $\{\vec e_t\}_{t=1}^T \subset \mathbb{R}^D$ 先送入长短期记忆（LSTM）编码器汇总成全局隐状态 $(\vec h_0, \vec c_0) = \operatorname{LSTM}_{\mathrm{enc}}(\vec e_1, \ldots, \vec e_T)$，再由 LSTM 解码器以零向量为输入逐步吐出候选吸引子 $\vec a_s \in \mathbb{R}^D$（$s = 1, 2, \ldots$）：

$$\begin{aligned}
(\vec h_s,\vec c_s)
&=\operatorname{LSTM}_{\mathrm{dec}}\bigl(
\vec 0,\;\vec h_{s-1},\;\vec c_{s-1}\bigr),\\
\vec a_s&=\vec h_s\in\mathbb{R}^D.
\end{aligned}$$

每生成一个候选吸引子，就用同一组线性参数 $(\vec w \in \mathbb{R}^D, b \in \mathbb{R})$ 预测该吸引子是否对应真实说话人的**存在概率 $q_s$**；随后将保留下的吸引子与每一帧嵌入 $\vec e_t$ 做点积并过 Sigmoid，直接给出多标签**帧活动后验 $\hat y_{t,s}$**（矩阵形式见练习 [E15-13](#e15-13) 式(15-33)，那里将 $q_s$ 记为 $p_s$）：

$$\begin{aligned}
q_s&=\sigma\bigl(\vec w^\top\vec a_s+b\bigr),\\
\hat y_{t,s}&=\sigma\bigl(\vec e_t^\top\vec a_s\bigr).
\end{aligned}$$

推理时从 $s = 1$ 起顺序生成，遇到首个 $q_s < \tau_{\mathrm{exist}}$（常取 $0.5$）即自动停机，保留前 $\hat S = s - 1$ 位说话人。**为何可变人数不再需要固定输出头？** 因为帧分类不再依赖维度写死的 $D \times K$ 线性分类矩阵，而是只靠固定维数的内积 $\vec e_t^\top\vec a_s$——会议里多来一位发言人，解码器只需多滚一步、多生成一列 $\vec a_s$ 即可动态扩出一条活动轨。

代入具体数值即可看清停机门控：设 $\vec w = [1, 1, 1]^\top, b = -1.0$，若解码器依次吐出 $\vec a_1 = [2, 0, 0]^\top$、$\vec a_2 = [0, 2, 0]^\top$ 与空槽 $\vec a_3 = [0.1, 0.1, 0]^\top$，则存在概率依次为 $q_1 = q_2 = \sigma(1.0) \approx 0.731 \ge 0.5$ 与 $q_3 = \sigma(-0.8) \approx 0.310 < 0.5$，准确停在 $\hat S = 2$（三人场景与固定双槽下界对比见 [E15-13](#e15-13)）。

需要注意，基础 EEND-EDA 需读完较长整段才能编码出 $(\vec h_0, \vec c_0)$，难以满足实时字幕的低延迟要求；且当会议人数远超训练集覆盖范围时，LSTM 存在门控可能过早停机。

面对“离线整段延迟高、长会人数超限、多标签阈值难调”三座大山，近年神经日志沿一条清晰的**问题演进轴**拆解推进：

1. **攻克流式低延迟与人数上限**：先用说话人追踪缓存（`EEND-STB`）稳住滑块跨块身份，再以局部吸引子加在线全局归并（`EEND-GLA`）打破人数上限；
2. **消除多阈值调参并强化抗噪**：把活跃组合打包成互斥幂集单分类（`Powerset`），再结合自监督 WavLM 多层特征与层次聚类（`DiariZen`）抬升复杂声场精度；
3. **绕开 PIT 排列搜索歧义**：直接按各说话人首次开口到达顺序排列监督（`Sortformer / Streaming`），兼顾简化训练与在线缓存流式输出。

| 代表架构 | 核心机制 | 流式能力与人数扩展 | 工程特点与边界 |
|---|---|---|---|
| **EEND-STB**（[Xue 等，SLT 2021](https://doi.org/10.1109/SLT48900.2021.9383523)） | 说话人追踪缓存（STB），新块前拼接历史代表帧 | 支持 $1$～$2\ \mathrm{s}$ 滑块流式推理，消除跨块排列跳变 | 依赖缓存帧挑选策略，长时会议需控缓存容量 |
| **EEND-GLA**（[Horiguchi 等，TASLP 2023](https://doi.org/10.1109/TASLP.2022.3233237)） | 短块局部吸引子 + 无监督在线全局聚类归并 | 流式低延迟重叠检测，且全局人数不设硬上限 | 局部与全局吸引子合并门限需防碎片化分裂 |
| **Powerset**（[Plaquet & Bredin，Interspeech 2023](https://doi.org/10.21437/Interspeech.2023-205)） | 将每帧的活跃说话人集合编码为一个互斥类别 | [pyannote 分段模型 3.0](https://huggingface.co/pyannote/segmentation-3.0)每片段最多 3 个说话人槽位，每帧最多 2 人同时说话 | 7 类包括静音、3 种单人和 3 种双人组合，可免逐类二值门限调参 |
| **Sortformer / Streaming**（[ICML 2025](https://arxiv.org/abs/2409.06656)；[IS 2025](https://arxiv.org/abs/2507.18446)） | 按首次发言时刻排序的 Sort Loss + 到达序缓存（AOSC） | 替代 PIT 消除排列歧义，支持在线流式推理 | 依赖清晰的首发到达序监督，对极短插话敏感 |
| **DiariZen**（[Han 等，ICASSP 2025](https://arxiv.org/abs/2409.09408)） | WavLM 多层表征 + Conformer 幂集分割 + 凝聚层次聚类（AHC） | 离线/分块高精度多说话人长会议归并 | 抗噪与泛化强，但自监督骨干算力开销相对较高 |

工程选型可按延迟与硬件预算落位：需要实时流式字幕时，优先考察带追踪缓存或到达序缓存的在线框架（`EEND-STB`、`EEND-GLA` 或 `Streaming Sortformer`）；离线高精度会议归档则可结合幂集局部分割与自监督表征（`pyannote` 3.0 或 `DiariZen`）。

<a name="sec-15-5"></a>

### 15.5 多通道目标说话人语音活动检测（TS-VAD）与 GSS 协同闭环

#### 空间相位差与声纹相似度的对数几率贝叶斯融合

在多麦克风会议室（如 CHiME-6 / CHiME-7 多人对话）中，单靠单通道声纹做 TS-VAD 仍容易在双人重叠帧上犹豫：两人声音叠加后，混合频谱提取出的嵌入向量落在两位说话人中心的中间地带，余弦相似度双双跌至 $0.45$ 左右。此时阵列的**空间通道间相位差（IPD）**恰好提供互补证据——即便两人同时发声，他们在不同频点上仍暴露出各自的到达方向相位。

在下述对数几率融合模型中，以 $s$ 编号说话人、$\ell$ 编号时间帧：$z_{s,\ell}\in\{0,1\}$ 表示第 $s$ 位说话人在第 $\ell$ 帧是否发声。模型输出 $\gamma_{s,\ell}=P(z_{s,\ell}=1\mid\mathcal O_\ell)$，是给定观测时该指示量为 $1$ 的边缘概率。一帧内可以有多人同时发声，例如该帧可同时得到 $\gamma_{1,\ell}=0.90$ 与 $\gamma_{2,\ell}=0.88$。

设说话人 $s$ 的先验发声概率为 $\pi_s \in (0, 1)$。第 $\ell$ 帧的空间相位匹配度记为 $c_{s,\ell}^{\mathrm{sp}} = \cos(\Delta\psi_\ell - \Delta\phi_s) \in [-1, 1]$，其中 $\Delta\psi_\ell$ 为实测麦间相位差，$\Delta\phi_s$ 为说话人 $s$ 的先验方向相位差；帧级声纹余弦相似度记为 $c_{s,\ell}^{\mathrm{emb}} \in [-1, 1]$。

为什么融合公式会把先验与两路线索在对数空间里直接相加？用四行贝叶斯对数几率即可直推出来：记观测 $\mathcal O_\ell=(c_{s,\ell}^{\mathrm{sp}}, c_{s,\ell}^{\mathrm{emb}})$，在给定发声状态 $z_{s,\ell}$ 后假设空间与声纹观测条件独立，由贝叶斯定理写出后验几率之比并取对数：

$$\begin{aligned}
\frac{\gamma_{s,\ell}}{1-\gamma_{s,\ell}}
&=\frac{P(z_{s,\ell}=1\mid\mathcal O_\ell)}{P(z_{s,\ell}=0\mid\mathcal O_\ell)}\\
&=\frac{\pi_s}{1-\pi_s}
\cdot\frac{p(c_{s,\ell}^{\mathrm{sp}}\mid z_{s,\ell}=1)}{p(c_{s,\ell}^{\mathrm{sp}}\mid z_{s,\ell}=0)}
\cdot\frac{p(c_{s,\ell}^{\mathrm{emb}}\mid z_{s,\ell}=1)}{p(c_{s,\ell}^{\mathrm{emb}}\mid z_{s,\ell}=0)}.
\end{aligned}$$

两边取自然对数后乘法化为加法；在指数族似然假设下，两项对数似然比分别是关于 $c_{s,\ell}^{\mathrm{sp}}$ 与 $c_{s,\ell}^{\mathrm{emb}}$ 的线性打分，记后验对数几率为 $\eta_{s,\ell}=\ln\bigl(\gamma_{s,\ell}/(1-\gamma_{s,\ell})\bigr)$ 并反解 $\gamma_{s,\ell}$，便得到式(15-25)～(15-26)：

$$\begin{aligned}
\eta_{s,\ell}&=\ln\!\left(\frac{\pi_s}{1-\pi_s}\right)
+\kappa_{\mathrm{sp}}\bigl(
c_{s,\ell}^{\mathrm{sp}}-\tau_{\mathrm{sp}}\bigr)\\
&\quad+\kappa_{\mathrm{emb}}\bigl(
c_{s,\ell}^{\mathrm{emb}}-\tau_{\mathrm{emb}}\bigr),
\end{aligned}\tag{15-25}$$

$$\gamma_{s,\ell}=\sigma(\eta_{s,\ell})
=\frac{1}{1+\exp(-\eta_{s,\ell})}.\tag{15-26}$$

式中 $\kappa_{\mathrm{sp}}, \kappa_{\mathrm{emb}} \ge 0$ 控制判别锐度，$\tau_{\mathrm{sp}}, \tau_{\mathrm{emb}}$ 为中性阈值。代码实现（`tsvad_spatial_spectral_posterior`）在 $\eta_{s,\ell} < 0$ 分支改写为等价形式 $\frac{\exp(\eta_{s,\ell})}{1 + \exp(\eta_{s,\ell})}$，避免大负值下 $\exp(-\eta_{s,\ell})$ 上溢。

#### 从 TS-VAD 软后验到导引源分离（GSS）与 MVDR 协方差门控 [★★★ 专题深化]

拿到逐帧活动后验 $\gamma_{c,\ell}$（下文为免与目标协方差下标 $ss$ 混淆，将说话人编号记为 $c \in \{1, \ldots, K\}$）后，Boeddeker 等提出的**导引源分离（GSS）**（[CHiME-5 2018](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)）将其转化为空间波束，把本节与[第 5 章 §5.9](05_beamforming.md#sec-5-9) 的掩码导引 Souden MVDR（[第 5 章 E05-11](05_beamforming.md#e05-11)）以及[第 8 章 §8.4](08_speech-separation.md#sec-8-4) 的复角中心高斯混合模型（Complex Angular Central Gaussian Mixture Model，cACGMM）贯通起来。

可以把 MVDR 想象成一面“放行目标方向、把干扰挖成零陷”的空间滤网：它需要两张干净的协方差画像——目标画像 $\hat{\mathbf R}_{ss}^{(c)}$ 不能混进双讲抢话或房间底噪，总干扰加噪画像 $\hat{\mathbf R}_{nn}^{(c)}$ 则要涵盖所有非目标人声与背景底噪。遵循全书 N2 符号约定，下文以 **$\hat{\mathbf R}_{vv}$ 专指全场静音段的背景底噪协方差**，以 **$\hat{\mathbf R}_{nn}^{(c)}$ 专指除目标 $c$ 外的总干扰加背景噪声协方差**。

开始推导前，需要先将**工程完整版时频 GSS** 与下方**教学帧级闭式版**划清边界：完整 GSS 在每个时频点 $[k, \ell]$ 上以日志活动约束迭代更新 cACGMM 空间后验，凭借语音时频稀疏性甚至能拆开 $100\%$ 全程重叠双讲；下方教学帧级版省去迭代，把核心代数直觉浓缩为“排他性门控”与“扣除静默底噪 $\hat{\mathbf R}_{vv}$”两步闭式公式，前提是窗口内存在目标独白帧与全场静音帧。

在固定 STFT 频点 $k$ 上将第 $\ell$ 帧多通道复观测向量简记为 $\vec x_\ell \equiv \vec x[k, \ell] \in \mathbb{C}^M$（对应[第 8 章 §8.4](08_speech-separation.md#sec-8-4) 的多通道观测）。帧级协方差估计需同时规避两类统计偏差：

1. **排他性门控（Target-Exclusive Gating）**：若直接用原始后验 $\gamma_{c,\ell}$ 累加目标协方差，双讲帧（如 $\gamma_{1,\ell}=\gamma_{2,\ell}=0.9$）会把干扰能量高权重混入目标协方差。乘积权重 $m_{c,\ell}^{\mathrm{tar}}$ 将例中双讲帧的目标权重从 $0.9$ 降至 $0.09$。用它估计单讲协方差 $\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}$，用目标静默权重 $m_{c,\ell}^{\mathrm{int}}$ 估计干扰加底噪协方差 $\hat{\mathbf R}_{nn,0}^{(c)}$，用全体静默权重 $m_\ell^{\mathrm{sil}}$ 估计背景底噪 $\hat{\mathbf R}_{vv}$。

$$\begin{aligned}
m_{c,\ell}^{\mathrm{tar}}&=\gamma_{c,\ell}
\prod_{j\ne c}\bigl(1-\gamma_{j,\ell}\bigr),\\
m_{c,\ell}^{\mathrm{int}}&=1-\gamma_{c,\ell},\\
m_\ell^{\mathrm{sil}}&=\prod_{j=1}^{K}\bigl(1-\gamma_{j,\ell}\bigr).
\end{aligned}\tag{15-27}$$

给定观测后，若各说话人的活动相互独立，乘积就等于对应的联合概率。其余情况下可将乘积用作软权重。设两人必有一人说话，而且两人等可能各自单讲，边缘活动概率都是 $0.5$。乘积会把指定一人单讲和全场静音都估成 $0.25$，而实际概率分别是 $0.5$ 和 $0$。

2. **单讲观测协方差的静默底噪 $\hat{\mathbf R}_{vv}$ 扣除（防“保护空调”）**：不要把单讲观测协方差 $\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}$ 直接当作纯净目标协方差 $\hat{\mathbf R}_{ss}^{(c)}$。独白帧里除了说话人，还有持续运转的会议室空调声 $\vec x_\ell = \vec a_c s_{c,\ell} + \vec v_\ell$，期望为 $\mathbf R_{ss}^{(c)} + \mathbf R_{vv}$。如果不扣掉 $\hat{\mathbf R}_{vv}$，Souden MVDR 就会把空调底噪当成目标声音的一部分去“保护”，反过来把真的人声压低 $3$～$4\ \mathrm{dB}$！

    为了看清这一缩水如何发生，先提前写出下文式(15-29)（源自[第 5 章 E05-11](05_beamforming.md#e05-11)）的 Souden MVDR 形式：给定目标协方差估计 $\mathbf R_{\mathrm{tar}}$ 与总干扰加噪协方差 $\mathbf R_{nn}^{(c)}$，参考通道 $r$（$\vec e_r$ 为第 $r$ 分量为 $1$ 的单位列向量）的权重为 $\vec w_c = \frac{(\mathbf R_{nn}^{(c)})^{-1}\mathbf R_{\mathrm{tar}}\vec e_r}{\operatorname{tr}[(\mathbf R_{nn}^{(c)})^{-1}\mathbf R_{\mathrm{tar}}]}$，其理想无失真目标是使通道 $r$ 上的目标响应满足 $\vec w_c^H\vec a_c = a_{c,r}$（即归一化通带比 $\vec w_c^H\vec a_c / a_{c,r} = 1$）。

    现在考察无其他干扰人时的各向同性白底噪情形：$\mathbf R_{nn}^{(c)} = \mathbf R_{vv} = \sigma_v^2\mathbf I_M$，若不扣底噪，直接把独白观测协方差 $\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)} = \phi_s\vec a_c\vec a_c^H + \sigma_v^2\mathbf I_M$ 当作 $\mathbf R_{\mathrm{tar}}$ 代入上式。记单麦信噪比 $\rho = \phi_s / \sigma_v^2$，设单位模导向矢量 $|a_{c,m}| = 1$（$\vec a_c^H\vec a_c = M$），并注意标量内积 $\vec a_c^H\vec e_r = a_{c,r}^*$（取出 $\vec a_c$ 第 $r$ 分量的复共轭）。逐步展开四行代数，即可算出归一化通带增益 $\vec w_c^H\vec a_c / a_{c,r}$ 的严格收缩：

    $$\begin{aligned}
    \bigl(\mathbf R_{nn}^{(c)}\bigr)^{-1}\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}
    &=\mathbf R_{vv}^{-1}\bigl(\phi_s\vec a_c\vec a_c^H+\sigma_v^2\mathbf I_M\bigr)
    =\rho\,\vec a_c\vec a_c^H+\mathbf I_M,\\
    \operatorname{tr}\!\bigl[\mathbf R_{vv}^{-1}
    \hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}\bigr]
    &=\rho\,\vec a_c^H\vec a_c+\operatorname{tr}(\mathbf I_M)=M\rho+M,\\
    \vec w_c
    &=\frac{(\rho\,\vec a_c\vec a_c^H+\mathbf I_M)\vec e_r}{M\rho+M}
    =\frac{\rho\,a_{c,r}^*\vec a_c+\vec e_r}{M\rho+M},\\
    \frac{\vec w_c^H\vec a_c}{a_{c,r}}
    &=\frac{\rho\,a_{c,r}(\vec a_c^H\vec a_c)+a_{c,r}}{(M\rho+M)a_{c,r}}
    =\frac{M\rho+1}{M\rho+M}<1.
    \end{aligned}$$

    例如在 $M = 4$ 且 $0\ \mathrm{dB}$ 底噪（$\rho = 1$）下，目标幅度会缩水至 $5/8$（$-4.08\ \mathrm{dB}$）；即使 $\mathbf R_{nn}^{(c)}$ 叠加正交强干扰 $\phi_i\vec b\vec b^H$（$\vec b \perp \vec a_c, \phi_i \to \infty$）使分母迹降至 $M\rho + M - 1$，通带比仍缩水至 $5/7$（$-2.92\ \mathrm{dB}$）。

因此必须从 $\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}$ 中扣除静音段背景底噪 $\hat{\mathbf R}_{vv}$ 并投影回半正定锥 $(\cdot)_+$。工程上也可对矩阵对 $(\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}, \hat{\mathbf R}_{vv})$ 做广义特征值分解并用同一背景 $\hat{\mathbf R}_{vv}$ 回着色提取相对传递函数；由于独白帧不含其他说话人，此处不能用含干扰人的总协方差 $\hat{\mathbf R}_{nn}^{(c)}$ 替代静默背景 $\hat{\mathbf R}_{vv}$（详见[第 5 章 §5.9](05_beamforming.md#sec-5-9) 与[第 13 章 §13.12](13_distributed-enhancement.md#sec-13-12)）：

$$\begin{aligned}
\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}
&=\frac{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{tar}}\,\vec x_\ell\vec x_\ell^H}
{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{tar}}},
\qquad
\hat{\mathbf R}_{vv}
=\frac{\sum_{\ell=0}^{T-1}m_\ell^{\mathrm{sil}}\,\vec x_\ell\vec x_\ell^H}
{\sum_{\ell=0}^{T-1}m_\ell^{\mathrm{sil}}},\\
\hat{\mathbf R}_{ss}^{(c)}
&=\bigl(\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}-\hat{\mathbf R}_{vv}\bigr)_+,\\
\hat{\mathbf R}_{nn,0}^{(c)}
&=\frac{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{int}}\,\vec x_\ell\vec x_\ell^H}
{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{int}}},
\qquad
\hat{\mathbf R}_{nn}^{(c)}
=\hat{\mathbf R}_{nn,0}^{(c)}
+\frac{\alpha_{\mathrm{dl}}\,\operatorname{tr}(\hat{\mathbf R}_{nn,0}^{(c)})}{M}
\mathbf I_M.
\end{aligned}\tag{15-28}$$

式中 $(\mathbf M)_+ = \mathbf Q\operatorname{diag}\bigl(\max(\lambda_m, 0)\bigr)\mathbf Q^H$ 将有限样本相减可能引入的负特征值截断归零；$\hat{\mathbf R}_{vv}$ 为全场静音段估计的静默背景噪声协方差，$\hat{\mathbf R}_{nn,0}^{(c)}$ 与加载后的 $\hat{\mathbf R}_{nn}^{(c)}$ 为除目标 $c$ 外的总干扰加背景噪声协方差（与全书 N2 规范及[第 5 章 §5.9](05_beamforming.md#sec-5-9) 保持一致），$\alpha_{\mathrm{dl}} \ge 0$ 为相对迹加载系数。仅在极高环境信噪比（$\rho \gg 1$）时才可近似省略减底噪步。

最后求解[第 5 章 E05-11](05_beamforming.md#e05-11) 的 Souden 参考通道无失真 MVDR 权重（第 $r$ 支麦为单位列向量 $\vec e_r$）：

$$\begin{aligned}
\vec w_c&=\frac{\bigl(\hat{\mathbf R}_{nn}^{(c)}\bigr)^{-1}
\hat{\mathbf R}_{ss}^{(c)}\vec e_r}
{\operatorname{tr}\bigl[\bigl(\hat{\mathbf R}_{nn}^{(c)}\bigr)^{-1}
\hat{\mathbf R}_{ss}^{(c)}\bigr]},\\
\hat s_{c,r}[k,\ell]&=\vec w_c^H\vec x_\ell,
\end{aligned}\tag{15-29}$$

再将这组空间权重 $\vec w_c$ 反过来作用到包含双讲重叠段在内的全部时间帧，在重叠帧上把干扰说话人压入空间零陷。

在双讲重叠帧 $(\gamma_1, \gamma_2) = (0.85, 0.86)$ 上，直接用 $\gamma_1$ 会以 $0.85$ 高权重混入干扰，而式(15-27) 排他权重降至 $m_1^{\mathrm{tar}} = 0.85 \times (1 - 0.86) = 0.119$，把重叠污染压低 $7$ 倍以上（双麦仿真增益差见 [E15-10](#e15-10)）。不过该帧级闭式简化版依赖独白帧与静默帧的存在：若整段窗口内两位说话人 $100\%$ 全程重叠（$\sum_\ell m_{c,\ell}^{\mathrm{tar}} \approx 0$）或无静音帧可估 $\hat{\mathbf R}_{vv}$，则须退回完整时频级 cACGMM 迭代 GSS。

#### 锚点手算算例 15-3：六帧重叠会议的 DER 下界、超百反例与空谱 TS-VAD 恢复

考察一段 $T = 6$ 帧、步长 $\Delta T = 0.5\ \mathrm{s}$（物理时长 $3.0\ \mathrm{s}$）的双人会议片段，配套函数为 `compute_der_components`、`single_label_overlap_der_bound` 与 `tsvad_spatial_spectral_posterior`。

- **真实活动时间表**：帧 $0, 1$（$0.0$～$1.0\ \mathrm{s}$）仅说话人 1 发声；帧 $2, 3$（$1.0$～$2.0\ \mathrm{s}$）双人重叠；帧 $4$（$2.0$～$2.5\ \mathrm{s}$）仅说话人 2 发声；帧 $5$（$2.5$～$3.0\ \mathrm{s}$）全场静音。写成 $2 \times 6$ 参考矩阵 $\mathbf R$，第 1 行为 $[1, 1, 1, 1, 0, 0]$，第 2 行为 $[0, 0, 1, 1, 1, 0]$。

1. **核算参考总时长分母**：说话人 1 发声 $2.0\ \mathrm{s}$，说话人 2 发声 $1.5\ \mathrm{s}$，故式(15-21) 分母 $T_{\mathrm{ref}} = 3.5\ \mathrm{s}$，因含 $1.0\ \mathrm{s}$ 双讲重叠而比 $3.0\ \mathrm{s}$ 物理时长多 $0.5\ \mathrm{s}$。
2. **硬单标签聚类下界核验**：重叠帧 $t = 2, 3$ 均有 $N_{\mathrm{ref}}(t) = 2$。代入式(15-24) 至少漏检 $2$ 帧（$1.0\ \mathrm{s}$），最低误差率为 $\mathrm{DER}_{\min}^{\mathrm{single}} = 1.0 / 3.5 = 2/7 \approx 28.57\%$。若双簇预测 $\mathbf H$ 第 1 行为 $[1, 1, 1, 0, 1, 0]$、第 2 行为 $[0, 0, 0, 1, 0, 1]$，在最优排列 $\pi^\star = (0, 1)$ 下除 $1.0\ \mathrm{s}$ 漏检外，还在帧 $5$ 虚警 $0.5\ \mathrm{s}$、帧 $4$ 混淆 $0.5\ \mathrm{s}$，总误差升至 $\mathrm{DER} = 2.0 / 3.5 = 4/7 \approx 57.14\%$。
3. **合法 $\mathrm{DER} > 100\%$ 构造验证**：若过触发输出三轨 $\mathbf H_{\mathrm{over}}$，三行依次为 $[0, 0, 0, 0, 1, 1]$、$[0, 0, 1, 0, 1, 1]$ 与 $[1, 1, 0, 0, 1, 1]$。补零至 $3 \times 6$ 后最优匹配为第 1 真值配第 3 轨、第 2 真值配第 2 轨，共命中 $4$ 帧。逐帧统计得帧 $2, 3$ 漏检 $3$ 帧（$1.5\ \mathrm{s}$），帧 $4, 5$ 共虚警 $5$ 帧（$2.5\ \mathrm{s}$），混淆 $0\ \mathrm{s}$。总误差时长 $4.0\ \mathrm{s} > 3.5\ \mathrm{s}$，$\mathrm{DER} = 8/7 \approx 114.29\%$。
4. **空谱联合 TS-VAD 恢复与排他门控**：取先验 $\pi_s = 0.5$（对数几率 $0$），参数 $\kappa_{\mathrm{sp}} = 3.0, \tau_{\mathrm{sp}} = 0.25$ 与 $\kappa_{\mathrm{emb}} = 4.0, \tau_{\mathrm{emb}} = 0.45$。在重叠帧 $\ell = 2$，说话人 1 的声纹余弦跌至 $c_{1,2}^{\mathrm{emb}} = 0.48$：仅靠声纹得 $\eta = 0.12$、$\gamma \approx 0.530$；融合空间相位对齐度 $c_{1,2}^{\mathrm{sp}} = 0.82$ 后，对数几率升至 $1.83$、后验推高至 $\gamma_{1,2} \approx 0.862$。同帧说话人 2 对应 $c_{2,2}^{\mathrm{emb}} = 0.46$ 与 $c_{2,2}^{\mathrm{sp}} = 0.78$，得 $\eta_{2,2} = 1.63$、$\gamma_{2,2} \approx 0.836$，门限化后六帧 $\mathrm{DER}$ 降为 $0.00\%$。式(15-27) 同时将重叠帧目标权重压低至 $m_{1,2}^{\mathrm{tar}} \approx 0.141$（非零但显著削弱），而保留单讲帧 $\ell = 0$ 的高纯度权重 $m_{1,0}^{\mathrm{tar}} \approx 0.950$。

![图82：多人重叠会议日志的 DER 分解、空谱 TS-VAD 与 GSS 掩码](../figures/fig82_diarization_tsvad_gss.png)

图 82 完整展示了这段六帧重叠会议从日志误差诊断到波束门控的全流程：

- **子图 (a) RTTM（富转写时间标记）双泳道真值活动（总参考 $3.5\ \mathrm{s}$）**：横轴为会议时间 $0.0$～$3.0\ \mathrm{s}$（每帧 $0.5\ \mathrm{s}$），纵轴按水平泳道分列说话人 1 与说话人 2。蓝色水平条标示说话人 1（$0.0$～$2.0\ \mathrm{s}$，共 $2.0\ \mathrm{s}$），橙色斜线水平条标示说话人 2（$1.0$～$2.5\ \mathrm{s}$，共 $1.5\ \mathrm{s}$），淡红色竖带清晰高亮 $[1.0, 2.0]\ \mathrm{s}$ 双讲重叠区（任何单标签聚类在此必漏 $1.0\ \mathrm{s}$）。
- **子图 (b) 四种输出假设的 DER 三分量分解**：堆叠柱拆分漏检（蓝）、虚警（红斜线）与混淆（橙网格）占参考总时长（$3.5\ \mathrm{s}$）的百分比，依次对比单标签下界（$28.6\%$）、含混淆双簇（$57.1\%$）、越过 $100\%$ 基准线的过触发案例（$114.3\%$）与空谱联合 TS-VAD（$0.0\%$）。
- **子图 (c) 重叠帧上 TS-VAD 后验概率恢复**：横轴为帧索引 $t \in \{0, \ldots, 5\}$，纵轴为后验 $\gamma$。仅用声纹（红虚线）在重叠帧 $2, 3$ 跌至 $0.5$ 附近；融合空间相位差后，说话人 1（蓝实线）与说话人 2（绿点划线）在重叠区均保持在 $0.83$ 以上。
- **子图 (d) GSS 协方差门控权重（提取说话人 1）**：对比未排他的原始 $\gamma_1$（紫点线）与目标独占权重 $m_{\mathrm{tar}}$（蓝实线），重叠帧 $t = 2, 3$ 的权重被明显压低，让纯净单讲帧 $t = 0, 1$ 主导目标协方差；干扰加噪权重 $m_{\mathrm{int}}$（红虚线）准确覆盖说话人 2 独白帧 $t = 4$ 与静音帧 $t = 5$。

<a name="sec-15-6"></a>

### 15.6 远场视听多模态前端：帧率异构、管线滞后与唇部遮挡

#### 音频 STFT 帧与视频曝光帧的物理时间轴映射

当带屏智能音箱、车载视觉或会议终端配备摄像头时，视觉唇动（Lip Motion）能提供免疫房间混响与声学串音的辅助线索。早期代表工作包括 [Looking to Listen（SIGGRAPH 2018）](https://arxiv.org/abs/1804.03619) 与 [The Conversation（Interspeech 2018）](https://arxiv.org/abs/1804.04121)。

后续研究进一步引入预训练唇读与跨模态融合结构，例如采用 ResNet18/V-TCN 与音视频自注册的 **MuSE**（[Pan 等，ICASSP 2021](https://arxiv.org/abs/2010.07775)），以及采用跨模态交叉注意力的 **AV-SepFormer**（[Lin 等，ICASSP 2023](https://doi.org/10.1109/ICASSP49357.2023.10094306)）。落到真实硬件时，工程师首先需要处理两项物理异步问题：

1. **采样帧率不成整数倍**：语音 STFT 常采用 $f_s = 16\ \mathrm{kHz}$、帧移 $H = 256$ 点（步长 $H_{\mathrm{a}} = 16\ \mathrm{ms}$，即 $62.5$ 帧/秒），而摄像头常运行在 $f_{\mathrm{v}} = 25\ \mathrm{fps}$（周期 $T_{\mathrm{v}} = 40\ \mathrm{ms}$）或 $30\ \mathrm{fps}$（$33.33\ \mathrm{ms}$）。当比值 $T_{\mathrm{v}} / H_{\mathrm{a}} = 2.5$ 时，每 $2$ 帧视频对应 $5$ 帧音频，呈现交替复用 `[2, 3, 2, 3, ...]` 的有理节拍。
2. **图像信号处理器（ISP）与传输管线滞后**：麦克风音频经 I2S/TDM 总线进入 DSP 只需数毫秒；而 CMOS 曝光读出、ISP 降噪、USB/MIPI 传输与人脸裁剪常比同一物理时刻的声音晚到主机 **$\Delta t_{\mathrm{av}} = +60\ \mathrm{ms}$～$+150\ \mathrm{ms}$**。

把这两个时间轴关系写成显式公式（对应 `map_video_to_audio_frames`）。相机快门在整个曝光窗口 $[m T_{\mathrm{v}}, (m+1)T_{\mathrm{v}})$ 内持续感光积分，因此工程上用区间中点 $t_{\mathrm{v}}[m] = (m + 0.5)T_{\mathrm{v}}$ 代表第 $m$ 帧所捕捉唇形的平均物理时刻；相应地，第 $\ell$ 个音频跳步 $[\ell H_{\mathrm{a}}, (\ell+1)H_{\mathrm{a}})$ 也取区间中点 $t_{\mathrm{a}}[\ell] = (\ell + 0.5)H_{\mathrm{a}}$ 对齐到同一物理时间轴。

受相机管线滞后 $\Delta t_{\mathrm{av}} \ge 0$ 影响，第 $m$ 帧视频抵达主机的时刻推迟至 $t_{\mathrm{v}}[m] + \Delta t_{\mathrm{av}} = (m + \tfrac{1}{2})T_{\mathrm{v}} + \Delta t_{\mathrm{av}}$。流式程序在音频决策时刻 $t_{\mathrm{a}}[\ell]$ 只能读取**已经抵达**的视频帧，因此要求满足一行因果到达不等式：

$$\bigl(m+\tfrac{1}{2}\bigr)T_{\mathrm{v}}+\Delta t_{\mathrm{av}}\le t_{\mathrm{a}}[\ell]
\;\;\Longleftrightarrow\;\;
m\le\frac{t_{\mathrm{a}}[\ell]-\Delta t_{\mathrm{av}}}{T_{\mathrm{v}}}-\frac{1}{2}.$$

取满足上式的最大整数 $m$，便直接得到式(15-30) 中带 $-\frac{1}{2}$ 项的向下取整关联索引 $m[\ell]$：

$$\begin{gathered}
t_{\mathrm{a}}[\ell]=\bigl(\ell+0.5\bigr)H_{\mathrm{a}},\\
m[\ell]=\left\lfloor\frac{t_{\mathrm{a}}[\ell]-\Delta t_{\mathrm{av}}}
{T_{\mathrm{v}}}-\frac{1}{2}\right\rfloor,\qquad
\mathrm{valid}[\ell]=\mathbf{1}\{m[\ell]\ge0\}.
\end{gathered}\tag{15-30}$$

该模型按跳步中心作出音频决策。真实 STFT 帧须等分析窗所需样本到齐，整帧读出和视觉推理时延也需实测。视频索引为负时还没有可用视频帧，有效掩码置假。

代码的两种模式都先用音频中心减去 `av_offset_s`，再选择视频帧。离线模式 `offline_nearest_exposure` 取最接近查询时刻的曝光中心。若离线的音频中心和视频曝光时间戳已对齐到同一物理时间轴，应设 `av_offset_s=0`，因为此时可以使用已经录下的全部视频。例如在 $25\ \mathrm{fps}$ 下，$168\ \mathrm{ms}$ 的音频中心离线配对到 $180\ \mathrm{ms}$。若仍减去 $120\ \mathrm{ms}$，查询时刻会变成 $48\ \mathrm{ms}$，并配对到 $60\ \mathrm{ms}$。

#### 摄像头正滞后对词首塞擦辅音的截断效应

在持续元音段，迟到几帧的视频可能仍能提示说话人在发声。遇到停顿后的词首塞音或清擦音时，若直接用旧画面硬门控音频，门控可能把已经开始的声音判成静音。

假设说话人在 $t_{\mathrm{onset}}=\ell_0 H_{\mathrm{a}}$ 开始发出持续 $L_{\mathrm{cons}}$ 帧的词首辅音，此前嘴唇闭合。若某一辅音帧没有可用视频，或最新到达视频帧的曝光中心早于 $t_{\mathrm{onset}}$，依赖唇部开合的硬门控便可能压低该帧。发音后的画面到达后，剩余辅音帧仍可能保留。

在这个硬门控模型中，把这些音频帧的占比记作 $R_{\mathrm{clip}}$：

$$R_{\mathrm{clip}}=\frac{1}{L_{\mathrm{cons}}}
\sum_{\ell=\ell_0}^{\ell_0+L_{\mathrm{cons}}-1}
\mathbf{1}\!\Bigl\{m[\ell]<0\ \mathrm{or}\ \bigl(m[\ell]+0.5\bigr)T_{\mathrm{v}}
<t_{\mathrm{onset}}\Bigr\}.\tag{15-31}$$

式中 $\mathbf{1}\{\cdot\}$ 为指示函数。从生活听感看，汉语里的词首送气塞擦音（例如“请”“四”的声母 `q-`、`s-`）与英语词首清辅音往往只持续 $100$～$160\ \mathrm{ms}$：一旦摄像头滞后达到 $+120$～$+160\ \mathrm{ms}$，在声音刚出口的整段声母期里，视觉门控看到的仍是“嘴巴闭着”的旧画面，会把词首清辅音整截切掉（定量逐帧枚举见 [E15-11](#e15-11)）。

**真实人声视听滞后听诊室（G12 第 2 组：160 ms 滞后切掉词首辅音）**：将同一段在 $1.50\ \mathrm{s}$ 开口的目标女声，分别送入零滞后干净提取与 $+160\ \mathrm{ms}$ 视觉滞后门控，直观听出 $1.50$～$1.66\ \mathrm{s}$ 字头被硬生生切掉的听感：

| 真实人声试听样本 | 视觉门控状态 | $1.50$～$1.66\ \mathrm{s}$ 词首能量变化 | 听感要点 |
|---|---|---|---|
| 1. [零滞后干净双态提取](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav) | 同步开启 | **$0.00\ \mathrm{dB}$**（参考基准） | 第 $1.50\ \mathrm{s}$ 开口声母与起音清晰完整 |
| 2. [视觉唇动滞后 160 ms](../assets/real_audio_clinic/audio/g12_av_lag_160ms_clipped.wav) | 摄像头滞后 $160\ \mathrm{ms}$ | **$-21.94\ \mathrm{dB}$** | 门控晚开导致 $1.50$～$1.66\ \mathrm{s}$ 词首辅音明显缺头 |

式(15-31)估计的是硬门控模型中的截断比例。实际系统应在每个音频帧的决策时刻，检查哪些视觉特征已经到达，以及门控是否让该帧通过。缓冲、分析窗等待和音频回退都会改变结果。

广播播放同步另有一套时间定义。对同一事件，以画面呈现时刻减去声音呈现时刻作为偏移，正值表示声音超前，负值表示声音滞后。[ITU-R BT.1359-1，前言 (g) 与注 1](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I!!PDF-E.pdf#page=1) 报告的平均可察觉偏移两侧阈值约为 $-125$、$+45\ \mathrm{ms}$，平均可接受偏移两侧阈值约为 $-185$、$+90\ \mathrm{ms}$。正负号不对称可以用生活常识一眼记住：自然界光速远快于声速，人脑早已习惯“先见嘴动后闻其声”（负值、声音滞后），因此宽容到 $-125\ \mathrm{ms}$ 才察觉；而现实中几乎不会出现“先闻其声后见嘴动”（正值、声音超前），人耳对此极其敏感，只要超前 $+45\ \mathrm{ms}$ 就会觉得嘴型对不上。若最终播放时声音实际超前画面 $100\ \mathrm{ms}$，则超出该实验的平均可接受上界。式(15-30) 的 $\Delta t_{\mathrm{av}}$ 是视频从曝光中心到主机可用的内部管线延迟。播放偏移须在呈现端测量。

工程上通常先用同步闪光与拍手信号标定 $\Delta t_{\mathrm{av}}$，再给音频增加等长缓冲补偿管线偏移；这会增加系统等待，且零偏移下仍存在视频采样节拍导致的基线等待。若产品延迟预算极紧（如 $15\ \mathrm{ms}$），建议让词首瞬态由音频主导，避免用视觉直接硬门控高频子带，而让视觉慢速更新空间追踪先验。

#### 唇部遮挡下的视觉置信度门控与纯音频平滑回退

真实会议室里的另一类高频退化是**唇部遮挡**：端咖啡杯挡住下半张脸、低头看笔记、转身写白板或逆光丢点。若融合网络过度信任视觉分支，一旦看不见嘴唇运动，频点 $k$、时间帧 $\ell$ 上的视听掩码 $M_{\mathrm{av}}[k, \ell] \in [0, 1]$ 便会骤跌至接近 $0$，导致正常人声断流。

稳健架构应在视觉编码器末端并行输出逐帧**视觉可见度置信度** $\alpha_\ell \in [0, 1]$：正脸清晰时 $\alpha_\ell \to 1$，侧脸时降至中等值，遮挡或丢帧时趋近 $0$。随后用凸组合门控在纯音频掩码 $M_{\mathrm{audio}}[k, \ell]$ 与视听联合掩码 $M_{\mathrm{av}}[k, \ell]$ 之间平滑插值（见 `av_confidence_gated_mask`）：

$$\begin{aligned}
M_{\mathrm{fused}}[k,\ell]
&=\bigl(1-\alpha_\ell\bigr)M_{\mathrm{audio}}[k,\ell]\\
&\quad+\alpha_\ell\,M_{\mathrm{av}}[k,\ell].
\end{aligned}\tag{15-32}$$

由 $0\le\alpha_\ell\le1$ 可知融合掩码恒留在 $[0,1]$ 内；当视觉失效且 $\alpha_\ell=0$ 时，输出逐点精确退回纯音频掩码。需要注意，非零视觉权重在部分遮挡时仍可能压低目标频点，因此部署前应按词首保留率与下游识别率验证门控斜坡。

#### 锚点手算算例 15-4：异构帧对齐、+120 ms 滞后吃字与遮挡门控复算

固定音频 $f_s = 16\ \mathrm{kHz}$、帧移 $H_{\mathrm{a}} = 16\ \mathrm{ms}$（$256$ 点），视频 $f_{\mathrm{v}} = 25\ \mathrm{fps}$（周期 $T_{\mathrm{v}} = 40\ \mathrm{ms}$）：

1. **零滞后在线到达核验**：视频中心依次在 $20, 60, 100, 140, 180,\ldots\ \mathrm{ms}$ 到达。前五个音频中心为 $8, 24, 40, 56, 72\ \mathrm{ms}$，映射结果为“无可用帧、0、0、0、1”，$8\ \mathrm{ms}$ 处不会借用未到达的首帧；稳态保持交替的 2/3 帧复用（离线最近曝光模式见 `offline_nearest_exposure`）。
2. **$+120\ \mathrm{ms}$ 在线滞后核算**：设词首于 $160\ \mathrm{ms}$ 开口，八个音频中心为 $168, 184, \ldots, 280\ \mathrm{ms}$；最新到达视频索引依次为 $0, 1, 1, 1, 2, 2, 3, 3$，对应曝光中心均不高于 $140\ \mathrm{ms}$，全部早于 $160\ \mathrm{ms}$。因此硬门控模型截断全部八帧（$128\ \mathrm{ms}$，$100\%$），首个张嘴帧 $m=4$（中心 $180\ \mathrm{ms}$）要到 $300\ \mathrm{ms}$ 才抵达。
3. **三阶段遮挡门控复算**：设发声段纯音频掩码稳定在 $M_{\mathrm{audio}} = 0.82$。依次考察正脸清晰（$\alpha = 0.90, M_{\mathrm{av}} = 0.96$）、侧脸转头（$\alpha = 0.40, M_{\mathrm{av}} = 0.65$）与举杯全遮挡（$\alpha = 0.05, M_{\mathrm{av}} = 0.05$）：代入式(15-32) 得融合掩码依次为 $0.946$、$0.752$ 与 $0.7815$。举杯瞬间未门控掩码从 $0.96$ 骤跌至 $0.05$，而置信度门控稳住了 $0.7815$ 的通带增益。

![图83：远场视听多模态异构帧率、相机滞后截断与遮挡置信度回退](../figures/fig83_av_asynchrony_occlusion.png)

图 83 将视听异步对齐、滞后吃字与遮挡置信度回退三个环节并列呈现（多说话人前端延迟架构对比见 §15.1 图 115(b) 与 §15.7）：

- **子图 (a) 音频决策时刻关联最近已到达的视频帧**：横轴为音频帧索引 $\ell$，纵轴为关联视频索引 $m$，首帧到达前留空。蓝实线（$0\ \mathrm{ms}$）与红虚线（$+120\ \mathrm{ms}$）分别展示交替 2/3 帧复用节拍及滞后引起的前九帧缺帧。
- **子图 (b) 视觉正滞后引起的词首辅音丢失**：横轴为滞后 $\Delta t_{\mathrm{av}}$（ms），纵轴为 $128\ \mathrm{ms}$ 词首辅音截断率（%），图例置于左上角空白处不遮挡阶梯曲线。$0, 40, 80, 120\ \mathrm{ms}$ 分别截断 $1, 4, 6, 8$ 帧（$12.5\%, 50\%, 75\%, 100\%$）；零滞后仍含帧率节拍等待。
- **子图 (c) 唇部遮挡下的置信度门控平滑回退**：橙色阴影区（$\ell = 6$～$9$）模拟手部挡嘴，未门控 $M_{\mathrm{av}}$（红虚线）跌至 $0.04$，门控融合 $M_{\mathrm{fused}}$（蓝实线）随置信度 $\alpha_\ell$（紫点线）下调平稳回退至 $0.74$～$0.78$ 区间。

<a name="sec-15-7"></a>

### 15.7 多人会议转写架构选型：级联模块化链路与端到端联合建模

#### 级联链路（Diarization → GSS → ASR）与联合架构（SOT / DiCoW）对比 [★★ 进阶选读]

如图 115(b) 所示，多人远场会议转写主要有两类架构路线：一类是**模块化级联链路**，将日志、增强与识别拆开处理（例如多通道 TS-VAD $\to$ WPE 去混响 + GSS 空间掩码波束 $\to$ 单人 ASR），常见公开评测包括 CHiME-6/7/8 远场自动语音识别（DASR）与 **NOTSOFAR-1**（[Vinnikov 等，Interspeech 2024](https://doi.org/10.21437/Interspeech.2024-1788)）。

另一类是**端到端或条件化联合识别**，代表方案为序列化输出训练（SOT，[Kanda 等，Interspeech 2020](https://arxiv.org/abs/2003.12687)）与日志条件化 Whisper（DiCoW，[Polok 等，*Computer Speech & Language* 2026](https://doi.org/10.1016/j.csl.2025.101841)）。两者内部机制各有特点：

- **SOT** 不输出分离音频，而是在单个解码器的词元流中插入说话人切换标记 `<sc>`，按各句起始时刻（First-In, First-Out）串行转写多人重叠语音。
- **DiCoW** 保留外部多标签日志输出的帧级活动矩阵，将其编码为“静音/目标单讲/目标重叠/非目标”四态条件掩码，经帧级日志依赖变换（FDDT）注入预训练 Whisper 编码器各层，免去波形重建而逐人解码文字。

下表从六个工程维度对比三类范式：

| 评估维度 | 级联链路（TS-VAD → GSS → ASR） | 序列化联合识别（SOT） | 日志条件化大模型（DiCoW） |
|---|---|---|---|
| **是否输出独立可听音频** | **是**（生成估计的单人波束波形，可人工复核，仍须检查串音和失真） | **否**（仅输出插入 `<sc>` 分隔符的多人文本流） | **否**（直接由条件编码特征解码目标说话人文本） |
| **物理多麦相位利用率** | 显式利用复空间协方差；在给定导向约束下最小化干扰噪声功率，目标方向的设计响应由约束指定 | 取决于前端多通道编码层，缺少显式线性零陷保证 | 依赖外部日志质量，编码器在特征域抑制非目标语音 |
| **端到端系统等待延迟** | 较高（全局聚类与 GSS 统计通常需要数秒上下文缓冲） | 依具体版本（原 SOT 2020 使用完整双向编码与 FIFO 序列，不能据此赋予流式延迟） | 中至高（受限于前端日志窗口与 Whisper 分块长度） |
| **可查看的结果** | GSS 输出波形、说话人活动与 ASR 词序列 | 识别词序列与 `<sc>` 标记，不输出单人波形 | 输入活动掩码与目标说话人转写 |
| **同时重叠人数上限扩展** | 随日志轨道数线性扩展（每人在各自活动窗内独立求波束） | 结构上不预设人数上限；串接序列随总词元数增长（原论文实验为 $1$～$3$ 人） | 按检测到的每位活跃说话人分别执行一次条件前向推理 |
| **小样本领域热词适配** | 直接替换后端 ASR 语言模型或热词表，无需重训前端 | 检查模型是否支持热词偏置；若微调，应一起复测 `<sc>` 处理与 WER | 原 DiCoW 采用预热后全参数微调的分阶段训练 |

若业务需要保留每位发言人的独立音频以供复核（如庭审、问诊质检或混音转发），或已具备标定清晰的 $4$～$8$ 麦阵列，`TS-VAD + WPE + GSS + 单人 ASR` 便于分别核查日志、串音与转写误差；若只需最终文本，则可重点比较 `SOT` 与 `DiCoW`，并在目标设备上实测延迟与内存。

单目标识别场景同样需要在**级联 `TSE + ASR`** 与**目标说话人识别（TS-ASR）**之间权衡。级联方案输出可听波形、可单独替换识别器，有干净参考时还能评测前端 SI-SDR；`TS-ASR` 直接在识别模型内融合目标线索，例如 [Kanda 等（Interspeech 2019）](https://www.isca-archive.org/interspeech_2019/kanda19_interspeech.pdf#page=2) 将声学特征与 i-vector 送入混合声学模型并加干扰识别辅助损失，而 `DiCoW` 则用日志掩码条件化 Whisper。

**多说话人词错率口径与 `cpWER` 10 词会议账本。** 拼接最小排列词错率（`cpWER`）、时间约束最小排列词错率（`tcpWER`）及 `MeetEval` 评分定义已在[第 11 章 §11.2 式(11-1)](11_selection-guide.md#sec-11-2)和[练习 E11-17 式(11-20)](11_selection-guide.md#e11-17) 统一给出（连续分离拼接与验收规格另见[第 8 章 §8.6](08_speech-separation.md#sec-8-6)、[第 10 章 §10.5](10_engineering-practice.md#sec-10-5) 与[第 11 章 §11.5.2](11_selection-guide.md#sec-11-5-2)）。

用一本极简的 **10 词会议账本**，一眼看懂“字全听对为何 `cpWER` 飙到 $60\%$”以及“全局最优重排的边界”：设真实会议共 $10$ 词——**甲说句 1（$3$ 词）+ 句 2（$3$ 词）**，**乙说句 3（$4$ 词）**。

| 错标情形 | 预测甲轨内容 | 预测乙轨内容 | 固定映射编辑数 | 全局最优排列编辑数（`cpWER`） |
|---|---|---|---:|---:|
| **情形 1：字全对，把甲的句 2 错贴给乙** | 句 1（$3$ 词） | 句 2（$3$ 词）+ 句 3（$4$ 词） | 甲删 $3$ + 乙插 $3 = 6$ 错 | 保持甲对甲、乙对乙仍为 **$6$ 错（$60\%$）** |
| **情形 2：把甲全部 $6$ 词都并入乙轨** | 空（$0$ 词） | 句 1 + 句 2 + 句 3（$10$ 词） | 甲删 $6$ + 乙插 $6 = 12$ 错（$120\%$） | 对调“预测乙→真甲、预测甲→真乙”：真甲多出句 3（插 $4$）+ 真乙漏掉句 3（删 $4$）= **$8$ 错（$80\%$）** |

这本 10 词账本划出了两条关键直觉：在情形 1 中，识别引擎一个字都没听错，仅因日志把 $3$ 词错贴到另一条轨，就会在原轨计 $3$ 删、错轨计 $3$ 插，立刻形成 $2M_w = 6$ 错的**串槽双倍惩罚**；而在情形 2 中，`cpWER` 允许对整场会议重选说话人映射，反而把固定映射下的 $12$ 错收窄为 $8$ 错。因此排障时应同时查看日志误差与识别字错。面向音频大模型与全双工语音交互的新一代前端需求，可进一步参见[附录 B §17.3](17_appendix-guide.md#sec-17-3)。

<a id="same-meetings-transcript-scoring"></a>

**同一批会议录音的转写对照。** 在 NOTSOFAR-1 的 dev-set-2 上，BUT/JHU 用同一批多通道真实会议录音比较了日志引导 GSS 级联与 FDDT 条件化 Whisper（[Polok 等，CHiME 2024，表 1](https://www.isca-archive.org/chime_2024/polok24_chime.pdf#page=4)，5 秒容差下逐会话等权平均 tcpWER）：

| dev-set-2 多通道系统 | tcpWER |
|---|---:|
| BUT/JHU 日志 + GSS + Whisper Medium | 29.6% |
| BUT/JHU FDDT + Whisper Large | 33.2% |
| BUT/JHU FDDT + Whisper Small | 36.9% |
| NOTSOFAR-1 基线，CSS + ASR + 日志 | 31.6% |

在这组开发集配置里，GSS 级联比 Large 版 FDDT 低 3.6 个百分点（两者识别器规模与训练设置不同，该差值反映整套配置对比）。原 SOT 论文（[Interspeech 2020 §5.1](https://www.isca-archive.org/interspeech_2020/kanda20b_interspeech.pdf#page=3)）评测于 LibriSpeech 合成混合，与上表分属不同基准。

另外，[Kocour 等（ICASSP 2026，表 4）](https://arxiv.org/html/2510.03723v2#S4.T4) 在同一批 AMI 单远场麦克风录音上使用标注活动评测两套模型：逐人转写的 DiCoW 取得 16.3% cpWER，而共享解码器串行输出说话人标签的 SA-DiCoW 取得 18.1% cpWER。

**在同一批 AMI 远场切片上比较三条路线。** 我们在 AMI ES2011a 开发集的三段双人重叠远场切片上测试三条路线：三段总长 $48.21\ \mathrm{s}$，共 $150$ 个参考词，分别含 $2.60, 0.22, 2.57\ \mathrm{s}$ 重叠。在统一英文规范化与逐段最优排列 cpWER 下，对比结果如下：

| 离线处理方式 | 插入 / 删除 / 替换 | cpWER | 计算耗时（秒） | RTF |
|---|---:|---:|---:|---:|
| 原单麦按活动裁段 → Whisper Tiny | 23 / 14 / 46 | 55.3% | 11.73 | 0.24 |
| 两麦 GSS 后按活动裁段 → Whisper Tiny | 12 / 15 / 38 | 43.3% | 32.64 | 0.68 |
| 两麦 GSS 后按整段 → Whisper Tiny | 103 / 14 / 41 | 105.3% | 24.76 | 0.51 |
| 单麦 ESPnet Whisper Small SOT | 7 / 6 / 21 | 22.7% | 38.92 | 0.81 |
| 单麦 DiCoW v3.3，标注活动 | 2 / 8 / 15 | 16.7% | 158.18 | 3.28 |

这五组离线对照给出了三条清晰的工程启示：

1. **多麦空间增强可显著降低识别错误**：固定同一 Whisper Tiny 与同一活动裁段（前两行），加入两麦 WPE+GSS 后总错误从 83 词降至 65 词（cpWER 降 12.0 个百分点）。
2. **缺少活动裁段会引发严重插入并使 cpWER 超过 100%**：第三行把两麦增强波形不加裁段整段送入识别器，插入暴增 91 词，使 cpWER 达到 105.3%。
3. **模型容量、条件信息与算力需联合权衡**：单麦 SOT（22.7%）与使用标注活动的 DiCoW v3.3（16.7%）误差更低，但 DiCoW 逐人条件解码的离线实时因子（RTF）升至 3.28，且三类系统在识别器规模与是否使用标注活动上存在差异。

在复现公开转写榜单时，还要固定汇总口径：例如在 NOTSOFAR-1 eval-small 的 160 个单通道标注活动会话（$235,740$ 个参考词，$5\ \mathrm{s}$ 容差）上，逐会话等权平均 tcpWER 为 20.86%，而先汇总全部 $51,532$ 个编辑错误再除以总词数则为 21.86%。两种口径对长短会话赋权不同，横向对比时必须统一。

> **适用范围与复现提示**：本章 §15.3 的六份距离气泡合成音频用于受控验证物理曲率与二抽头因果滤波，详细三层校验与纯 NumPy 核说明见[练习音频手册 §18](../codes/chapters/ch00/research/05_exercises_and_audio.md#tse-exercises-audio)。上表 AMI 三段离线对照与 NOTSOFAR-1 复评分的完整环境依赖、切片范围、模型版本与配套评测脚本入口，集中记录在[分离与目标提取源码手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#target-extraction-diarization)；离线耗时不代表流式首字延迟。

#### 注册声纹漂移、双胞胎音色近似与冷启动工程对策

部署条件目标提取（TSE）系统时，不应把安静实验室注册集上的高分当成外场无条件保障。纯声纹线索在真实产品中存在四类常见退化及配套工程解法：

1. **嘈杂环境与发声状态变化**。安静环境下录制的注册语音，与提高嗓门或鼻音发生变化后的语音，可能产生不同的声纹匹配分数。分数变化取决于嵌入模型、注册材料和录音条件，部署时可用同一说话人在这些条件下的样本校准门限。更新注册模板宜选身份可信、只有目标发言的片段，避免混入他人语音。
2. **同性别近亲或近似音色冲突**：当干扰者音色与主人相近时，单靠全局声纹容易在停顿间隙把旁人语句误吸进来。此时应结合唤醒词瞬态确定的方位角与距离锚点 $(\hat\theta_0, \hat r_0)$，用空间与声纹双门限联合约束提取器。
3. **短促应答词冷启动**：目标只说“好”“对”“嗯”等短词（不足 $300\ \mathrm{ms}$）时，音素覆盖有限。可结合前序追踪状态（见[第 9 章 §9.3](09_source-tracking.md#sec-9-3) 的航迹保持机制）延续已有波束指向，避免凭单帧声纹波动误切方向，评测时分别记录短词漏检与波束误切。
4. **注册片段串音污染与排他门控池化**：免提注册尾随停顿常混入邻座插话；仅靠能量 VAD 池化会把干扰嵌入线性掺入模板，同时激活两人通带。注册建库时应复用式(15-27) 的排他掩码剔除抢话帧后再归一化（推导与复算见 [E15-14](#e15-14)）。

<a name="sec-15-8"></a>

### 15.8 工程排障清单与选型决策树

#### 常见线上故障现象、物理根因与定位步骤

将条件提取、多说话人日志与视听前端推向硬件产品时，遇到指标异常或听感退化可按下面六维排障表快速定位根因：

| 线上故障现象 | 高概率物理或算法根因 | 定量核查与工程修复动作 |
|---|---|---|
| 目标不说话时输出端频繁冒出旁人碎语或呼吸声 | 训练语料仅含目标全程发声样本，或仅用尺度不变 SI-SDR 导致静音段无幅度惩罚 | 统计训练集中目标沉默切片占比（建议 $15\%$～$25\%$），启用式(15-6) 双态地板损失并核查 $\tau_{\mathrm{floor}}$ |
| 安静房间单人讲话时，句中 `s / sh / f` 清辅音发闷发虚 | 双槽分离网络发生单人过切分，把高频无周期擦音误分流至次槽 | 检查双槽能量比分布，部署式(15-8) 零重叠旁路门限（如 $-18\ \mathrm{dB}$）将微弱次槽合并回主输出 |
| 开启近场距离气泡后，远端人声变小但底噪嘶嘶声急剧抬升 | 阵元孔径相对工作频率过小（$r_1 \gg 2D^2/\lambda$），二阶空间差分引起 $\mathrm{WNG}$ 按 $d^4$ 陡降 | 按式(15-17) 绘制全频带 $\mathrm{WNG}(f)$ 曲线；在 $r_F(f) < r_1$ 的低频子带加随频正则 $\delta(f)$ 或切回一阶波束 |
| 会议录音 VAD 很准，但多人讨论段 $\mathrm{DER}$ 始终卡在 $25\%$ 左右下不去 | 日志后端仍采用每帧单标签谱聚类，受制于式(15-24) 重叠漏检理论下界 | 单独统计参考重叠帧时长与 $T_{\mathrm{ref}}$ 之比；升级为 EEND 或多通道空谱联合 TS-VAD 多标签输出 |
| 视听前端抗噪很好，唯独每次停顿后开口第一个字的前半截被吞掉 | 摄像头 ISP 与 USB 传输存在 $+80$～$+150\ \mathrm{ms}$ 正滞后，开口瞬间仍读到闭嘴旧帧 | 录制拍手闪光同步测试片实测 $\Delta t_{\mathrm{av}}$；在音频进入融合层前补齐精确匹配的 FIFO 延迟缓冲 |
| 目标沉默间隙频繁漏出固定某位邻座同事的清晰整句 | 注册录音尾段混入该同事插话，纯能量 VAD 池化导致注册向量双通带激活 | 检查注册缓冲逐帧说话人后验，按 [E15-14](#e15-14) 叠加排他概率门限剔除串音帧或提示重录 |

#### 远场目标提取与多人前端选型核查清单

立项确定前端技术栈前，建议先打开全书唯一的前端架构选型决策树[第 11 章 §11.2 图 108](11_selection-guide.md#sec-11-2)，顺着“是否有全双工外放 → 是否强混响 → 是否极低功耗或多人重叠”三条主分支把产品形态落位到智能音箱、会议条形机、车载、耳机/眼镜或分布式会议网，再围绕本章的条件提取与多人日志依次核对以下四道细化选型问题：

1. **交互目标是“锁定单人”还是“全员转写”？** 个人免提通话、定向助听与唤醒后指令识别应优先采用轻量级条件提取（TSE），省去全局日志聚类等待；会议纪要、庭审与群访转写则需引入多标签日志模块。
2. **可用孔径 $D$ 能提供多大的曲率差？** 先用式(15-12) 估算正横的曲率尺度，再用式(15-17) 核对无正则白噪声增益，并实测正则化后的目标衰减和干扰残留。例如 $c=343\ \mathrm{m/s}$，三麦阵列总孔径 $D=16\ \mathrm{cm}$、目标距离 $r_1=0.8\ \mathrm m$ 时，$1\ \mathrm{kHz}$ 和 $3\ \mathrm{kHz}$ 的 $r_F$ 分别约为 $0.15$ 和 $0.45\ \mathrm m$，对应 $\mathrm{WNG}$ 约为 $-24.5$ 和 $-15.0\ \mathrm{dB}$。这样的孔径在低频易放大底噪，可评估更大的同步孔径或结合骨传导、声纹等线索。
3. **跨模态时钟与遮挡回退是否到位？** 引入视觉唇动前需确认延迟预算能否容纳相机管线等待，并配备式(15-32) 的视觉置信度回退支路：置信度归零时精确退回纯音频分支，部分遮挡区间则需结合词首保留率单独评测。
4. **下游消费的是“可听波形”还是“纯文本”？** 需要人工复听或对接既有单人 ASR 时，优先采用 `TS-VAD + GSS` 线性空间波束链路（同时留意残余串音与伪影）；仅需最终文字流且算力受限时，可评估分块 `SOT` 或 `DiCoW` 条件转写方案。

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

**参考答案**：承接锚点手算算例 15-1。

1. 目标在场时 $\|\vec s_{\mathrm{ref}}\|_2^2 = 4 > 10^{-8}$，正交投影得 $\alpha = 0.5$、$\|\vec s_{\mathrm{proj}}\|_2^2 = 1.0$、$\|\vec e_{\mathrm{noise}}\|_2^2 = 0.01$，故 $\mathrm{SI\text{-}SDR} = 20.0\ \mathrm{dB}$、双态损失为 $-20.0\ \mathrm{dB}$。
2. 当 $\vec s_{\mathrm{ref}} = \vec 0$ 时，式(15-4) 投影系数遭遇 $0/0$ 奇异。切入式(15-7) 沉默分支后地板能量为 $E_{\mathrm{floor}} = 0.004$，三种输出（能量 $0, 0.396, 4.0$）对应损失依次为 $0.0\ \mathrm{dB}$、$+20.0\ \mathrm{dB}$ 与 $10\log_{10}(1001) \approx +30.004\ \mathrm{dB}$。

<a id="e15-02"></a>

#### E15-02：单人语音零重叠旁路门限与清擦音过切分恢复

**题目**：承接[第 8 章 E08-26](08_speech-separation.md#e08-26) 的流式分离旁路核算，本题聚焦双槽条件提取中的单人擦音保护。主槽输出 $\vec y_1 = [1.0, 0.0, -1.0, 0.0]^\top$，旁路门限 $\eta_{\mathrm{dB}} = -18.0\ \mathrm{dB}$。分别对清擦音泄漏次槽 $\vec y_2^{(a)} = [0.0, 0.1, 0.0, -0.1]^\top$ 与双人重叠次槽 $\vec y_2^{(b)} = [0.0, 0.5, 0.0, -0.5]^\top$ 计算 $R_{21,\mathrm{dB}}$、判决结果与最终输出能量。

**参考答案**：主槽能量为 $\|\vec y_1\|_2^2 = 2.0$。情形 (a) 次槽能量 $0.02$，$R_{21,\mathrm{dB}} = 10\log_{10}(0.02 / 2.0) = -20.0\ \mathrm{dB} < -18.0\ \mathrm{dB}$，触发合并 $\vec y_{\mathrm{out}} = \vec y_1 + \vec y_2^{(a)} = [1.0, 0.1, -1.0, -0.1]^\top$，总输出能量恢复为 $2.02$。

情形 (b) 次槽能量 $0.5$，$R_{21,\mathrm{dB}} = 10\log_{10}(0.25) \approx -6.02\ \mathrm{dB} \ge -18.0\ \mathrm{dB}$，保持双流分离，$\vec y_{\mathrm{out}} = \vec y_1$（能量 $2.0$）。

<a id="e15-03"></a>

#### E15-03：三麦正横距离气泡闭式权重、WNG 与同向远场抑制比

**题目**：承接 §15.3 锚点手算算例 15-2 参数，$c = 343\ \mathrm{m/s}$、$f = 3430\ \mathrm{Hz}$、$r_1 = 0.40\ \mathrm{m}$。利用式(15-15)～(15-17) 手算 $d = 0.10\ \mathrm{m}$ 与 $d = 0.02\ \mathrm{m}$ 两种孔径下的外侧滞后相位 $\phi_1$、白噪声增益 $\mathrm{WNG}$（dB）以及对同向 $r_2 = 4.00\ \mathrm{m}$ 干扰的功率抑制比。

**参考答案**：对照锚点手算算例 15-2：当 $d = 0.10\ \mathrm{m}$ 时，$\phi_1 \approx -44.32^\circ$、$\mathrm{WNG} \approx 0.37937$（$-4.21\ \mathrm{dB}$），在 $r_2 = 4.00\ \mathrm{m}$（$\phi_2 \approx -4.499^\circ$）处功率比为 $0.01083$（抑制 $19.65\ \mathrm{dB}$）。

当孔径缩至 $d = 0.02\ \mathrm{m}$ 时，$\phi_1 \approx -1.799^\circ$、$\mathrm{WNG} \approx 6.571 \times 10^{-4}$（$-31.82\ \mathrm{dB}$，较桌面阵恶化 $27.61\ \mathrm{dB}$）。尽管无噪理想条件下对 $4\ \mathrm{m}$ 干扰抑制达 $19.99\ \mathrm{dB}$，但传感器热噪声功率被放大 $1522$ 倍，实际不可用。

<a id="e15-04"></a>

#### E15-04：纯相位导向模型与球面扩散衰减模型下的距离气泡失配分析

**题目**：在 $d = 0.10\ \mathrm{m}$、$r_1 = 0.40\ \mathrm{m}$、$f = 3430\ \mathrm{Hz}$ 下，自由场球面波在外侧阵元除相位滞后外还伴有式(15-11) 的幅度衰减 $\rho = r_1 / \sqrt{r_1^2 + d^2}$。（1）求 $\rho$；（2）若波束形成器仍用纯相位权重式(15-15) 接收含 $\rho$ 衰减的真实近场波，目标功率增益偏离 $0\ \mathrm{dB}$ 多少？对无穷远平面波的零陷是否受影响？

**参考答案**：（1）外侧幅度比为 $\rho = 4 / \sqrt{17} \approx 0.97014$（仅比中心低 $0.26\ \mathrm{dB}$）。

（2）含衰减目标导向矢量为 $[\rho u_1, 1, \rho u_1]^\top$（$u_1 = e^{\mathrm{j}\phi_1}$），代入式(15-15) 得复响应 $(\rho u_1 - 1)/(u_1 - 1)$，模平方为 $0.9717$，仅偏离 $-0.125\ \mathrm{dB}$。

由于纯相位权重仍满足 $w_{-1} + w_0 + w_{+1} = 0$，它对无穷远平面波 $[1, 1, 1]^\top$ 的零陷依然精确为零；若按含衰减模型重解式(15-14)，匹配 $\mathrm{WNG}$ 为 $-4.33\ \mathrm{dB}$，$4\ \mathrm{m}$ 抑制比为 $19.53\ \mathrm{dB}$。

<a id="e15-05"></a>

#### E15-05：小孔径病态距离气泡的 Tikhonov 正则化权衡

**题目**：对 $d = 0.02\ \mathrm{m}$、$r_1 = 0.40\ \mathrm{m}$、$f = 3430\ \mathrm{Hz}$ 的病态距离气泡，按式(15-18) 代入 $\delta \in \{0, 10^{-4}, 5\times 10^{-4}, 2\times 10^{-3}\}$，观察权重范数 $\|\vec w\|_2$、目标功率增益 $|B(r_1)|^2$ 与 $4.0\ \mathrm{m}$ 干扰残留功率 $|B(r_2)|^2$ 的变化趋势并总结物理规律。

**参考答案**：$\delta = 0$ 时，$\|\vec w\|_2 \approx 39.01$，$|B(r_1)|^2 = 1.000$，$|B(r_2)|^2 \approx 0.0100$；$\delta$ 增至 $10^{-4}, 5\times 10^{-4}, 2\times 10^{-3}$ 时，权重范数回落至 $29.91, 15.47, 5.51$，但目标功率增益跌至 $0.780, 0.488, 0.325$，干扰残留功率同步升至 $0.037, 0.117, 0.197$。

当外侧曲率相位滞后仅约 $1.80^\circ$ 时，$\vec a_1$ 与 $\vec a_\infty$ 之间的埃尔米特夹角 $\theta_H = \arccos(|\vec a_\infty^H\vec a_1|/3) = \arcsin\!\bigl(\frac{2\sqrt{2}}{3}|\sin(\phi_1/2)|\bigr)$ 缩窄至约 $0.85^\circ$（精确 $0.8480^\circ$），线性正则化只能在底噪放大与“目标衰减加干扰漏入”之间折中。

<a id="e15-06"></a>

#### E15-06：六帧重叠会议的 DER 分解与标签置换不变性核验

**题目**：取 §15.5 锚点算例的六帧参考矩阵 $\mathbf R$，步长 $\Delta T = 0.5\ \mathrm{s}$，两行分别为 $[1, 1, 1, 1, 0, 0]$ 与 $[0, 0, 1, 1, 1, 0]$；另给双簇预测 $\mathbf H$，两行分别为 $[1, 1, 1, 0, 1, 0]$ 与 $[0, 0, 0, 1, 0, 1]$。手算共现矩阵 $\mathbf M = \mathbf R\mathbf H^\top$、最优排列、三项误差秒数与总 $\mathrm{DER}$；再对调 $\mathbf H$ 两行验证不变性。

**参考答案**：共现矩阵 $\mathbf M = \mathbf R\mathbf H^\top$ 第 1 行为 $[3, 1]$、第 2 行为 $[2, 1]$（第 2 行第 1 列来自帧 $t = 2, 4$）。恒等排列 $\pi = (0, 1)$ 命中 $3 + 1 = 4$ 帧，交换排列 $\pi = (1, 0)$ 命中 $1 + 2 = 3$ 帧，故最优排列为 $\pi^\star = (0, 1)$。

逐帧核对 $t = 0\ldots 5$：帧 $2, 3$ 各漏检 $1$ 人（$1.0\ \mathrm{s}$），帧 $5$ 虚警 $1$ 人（$0.5\ \mathrm{s}$），帧 $4$ 混淆 $1$ 人（$0.5\ \mathrm{s}$）。分母 $T_{\mathrm{ref}} = 3.5\ \mathrm{s}$，故 $\mathrm{DER} = 2.0 / 3.5 = 4/7 \approx 57.14\%$；对调 $\mathbf H$ 两行后 $\pi^\star$ 翻转为 $(1, 0)$，各项输出不变。

<a id="e15-07"></a>

#### E15-07：硬单标签聚类在多人重叠帧上的最低 DER 下界算例

**题目**：若一段 $10\ \mathrm{s}$ 会议录音由 $5\ \mathrm{s}$ 单人独白、$3\ \mathrm{s}$ 双人同时说话和 $2\ \mathrm{s}$ 三人同时说话组成，求参考说话人总时长 $T_{\mathrm{ref}}$ 以及任意硬单标签聚类系统的理论最低 $\mathrm{DER}_{\min}^{\mathrm{single}}$，并用代码核验 §15.5 六帧算例的下界。

**参考答案**：参考总说话人时长为 $T_{\mathrm{ref}} = 5 + 6 + 6 = 17\ \mathrm{s}$。硬单标签系统每刻至多输出 $1$ 个标签，因此在 $3\ \mathrm{s}$ 双讲段必漏 $3\ \mathrm{s}$、在 $2\ \mathrm{s}$ 三人重叠段必漏 $4\ \mathrm{s}$，合计至少漏检 $7\ \mathrm{s}$，理论最低误差率为 $\mathrm{DER}_{\min}^{\mathrm{single}} = 7 / 17 \approx 41.18\%$。

在 §15.5 六帧算例上，代码求得重叠帧数 $2$、最少漏检 $1.0\ \mathrm{s}$、下界 $2/7 \approx 28.57\%$，与理想单标签输出一致。

<a id="e15-08"></a>

#### E15-08：虚警与漏检叠加导致合法 DER 超过 100% 的构造算例

**题目**：在 [E15-06](#e15-06) 的六帧参考矩阵 $\mathbf R$（$T_{\mathrm{ref}} = 3.5\ \mathrm{s}$）下，给定三轨预测矩阵 $\mathbf H$，三行依次为 $[0, 0, 0, 0, 1, 1]$、$[0, 0, 1, 0, 1, 1]$ 与 $[1, 1, 0, 0, 1, 1]$。手算补零后的 $3 \times 3$ 最优排列、三项误差秒数与真实 $\mathrm{DER}$，并说明为何评测脚本不应将 $\mathrm{DER}$ 截断到 $100\%$。

**参考答案**：将 $\mathbf R$ 补第 3 行全零后算 $3 \times 3$ 共现矩阵 $\mathbf M_3 = \mathbf R_3\mathbf H_3^\top$，三行依次为 $[0, 1, 2]$、$[1, 2, 1]$ 与 $[0, 0, 0]$，最优排列 $\pi^\star = (2, 1, 0)$ 共命中 $4$ 帧。

对比 $N_{\mathrm{ref}}(t) = [1, 1, 2, 2, 1, 0]$ 与 $N_{\mathrm{hyp}}(t) = [1, 1, 1, 0, 3, 3]$：帧 $2, 3$ 漏检 $3$ 帧（$1.5\ \mathrm{s}$），帧 $4, 5$ 虚警 $5$ 帧（$2.5\ \mathrm{s}$），混淆 $0\ \mathrm{s}$。总误差时长 $4.0\ \mathrm{s}$，$\mathrm{DER} = 4.0 / 3.5 = 8/7 \approx 114.29\%$；若截断为 $100\%$，将掩盖多生成一条全静音虚警轨道与两条轨道间的真实差距。

<a id="e15-09"></a>

#### E15-09：空间相位差与声纹相似度的 TS-VAD 对数几率贝叶斯融合

**题目**：设先验 $\pi_s = 0.5$，融合参数 $\kappa_{\mathrm{sp}} = 3.0, \tau_{\mathrm{sp}} = 0.25$ 与 $\kappa_{\mathrm{emb}} = 4.0, \tau_{\mathrm{emb}} = 0.45$。在第 $3$ 帧双讲重叠处，测得说话人 1 的空间与声纹余弦为 $(0.80, 0.47)$，说话人 2 为 $(0.81, 0.49)$。手算仅用声纹（$\kappa_{\mathrm{sp}} = 0$）与空谱联合两种模式的后验，并解释为何两者后验之和可以大于 $1$。

**参考答案**：先验项 $\ln(0.5 / 0.5) = 0$。仅用声纹时：$\eta_1 = 4.0 \times (0.47 - 0.45) = 0.08$（$\gamma_1 \approx 0.520$），$\eta_2 = 4.0 \times (0.49 - 0.45) = 0.16$（$\gamma_2 \approx 0.540$），均接近随机猜测。

引入空间相位差后：$\eta_1 = 3.0 \times 0.55 + 0.08 = 1.73$，得 $\gamma_1 = (1 + e^{-1.73})^{-1} \approx 0.849$；$\eta_2 = 3.0 \times 0.56 + 0.16 = 1.84$，得 $\gamma_2 = (1 + e^{-1.84})^{-1} \approx 0.863$。$\gamma_1 + \gamma_2 \approx 1.712 > 1$ 是给定这一帧的观测后，活动人数的条件期望。只有两位候选说话人时，这个和大于 $1$，说明模型给同时发声分配了非零概率。这一帧实际有谁在说话，仍需核对录音或标注。

<a id="e15-10"></a>

#### E15-10：由 TS-VAD 软后验构造 GSS 排他掩码并驱动 MVDR 波束

**题目**：承接 [E15-09](#e15-09) 求出的重叠帧后验 $(\gamma_1, \gamma_2) = (0.849, 0.863)$，对比用原始 $\gamma_1$ 与用式(15-27) 排他掩码 $m_1^{\mathrm{tar}} = \gamma_1(1 - \gamma_2)$ 估计目标协方差的差异，核对双麦 MVDR 仿真中的干扰残留增益差，并说明高信噪比与低信噪比下是否可省略静默背景噪声 $\hat{\mathbf R}_{vv}$ 扣除。

**参考答案**：在双讲重叠帧上，原始 $\gamma_1 = 0.849$ 会把说话人 2 能量以 $0.849$ 的高权重掺入 $\hat{\mathbf R}_{ss}^{(1)}$，误将干扰方向纳入目标子空间；式(15-27) 排他权重降至 $m_1^{\mathrm{tar}} = 0.849 \times 0.137 \approx 0.116$，显著减轻重叠污染。

在配套 60 子帧双麦窄带仿真中，排他掩码 GSS-MVDR 将说话人 2 方向增益压至约 $-30.5\ \mathrm{dB}$，相比朴素掩码的 $-19.2\ \mathrm{dB}$ 多抑约 $11.3\ \mathrm{dB}$。

本算例底噪幅值 $0.05$（相对目标 $1.0$ 对应 $+26\ \mathrm{dB}$ 环境信噪比，$\rho = 400$），未扣底噪的收缩因子 $(M\rho + 1)/(M\rho + M) = 801/802 \approx 0.9988$（仅 $-0.01\ \mathrm{dB}$）；但在 $0\ \mathrm{dB}$ 强噪房间中须按式(15-28) 扣除静默背景噪声 $\hat{\mathbf R}_{vv}$ 并投影回半正定锥，否则会出现约 $-3$～$-4\ \mathrm{dB}$ 目标衰减。

<a id="e15-11"></a>

#### E15-11：摄像头管线正滞后对词首辅音段的能量截断定量计算

**题目**：沿用 §15.6 算例 15-4 设定，$H_{\mathrm{a}} = 16\ \mathrm{ms}$、$f_{\mathrm{v}} = 25\ \mathrm{fps}$、$T_{\mathrm{v}} = 40\ \mathrm{ms}$。说话人于 $\ell_0 = 10$（$t_{\mathrm{onset}} = 160\ \mathrm{ms}$）开口发出 $L_{\mathrm{cons}} = 8$ 帧（$128\ \mathrm{ms}$）词首清擦音。按式(15-30)～(15-31) 手算滞后 $\Delta t_{\mathrm{av}} \in \{0, 40, 80, 120\}\ \mathrm{ms}$ 时被截断的音频帧数与占比。

**参考答案**：词首辅音覆盖 $\ell = 10, \ldots, 17$，中心时刻依次为 $168, 184, 200, 216, 232, 248, 264, 280\ \mathrm{ms}$。闭嘴旧视频帧为 $m \le 3$（曝光中心不高于 $140\ \mathrm{ms}$），首个张嘴视频中心为 $180\ \mathrm{ms}$，故在线策略下凡 $t_{\mathrm{a}}[\ell] < 180\ \mathrm{ms} + \Delta t_{\mathrm{av}}$ 的帧均被截断。

逐项枚举得 $0, 40, 80, 120\ \mathrm{ms}$ 滞后分别截断 $1, 4, 6, 8$ 帧（$12.5\%, 50\%, 75\%, 100\%$）。首帧到达前 `valid_video_mask=False`，不可用索引 $-1$ 读取数组末帧。

<a id="e15-12"></a>

#### E15-12：二抽头因果实滤波器实现正横距离气泡及三层误差核验

**题目**：针对 §15.3 合成音频设定，$f_s = 16\ \mathrm{kHz}$、$f_{\mathrm{tar}} = 3200\ \mathrm{Hz}$、$f_{\mathrm{int}} = 2500\ \mathrm{Hz}$、$r_1 = 0.40\ \mathrm{m}$、$r_2 = 4.00\ \mathrm{m}$，通道零基下标 $m \in \{0, 1, 2\}$：（1）证明式(15-19) 构造的实系数满足 $\sum_{m=0}^2 h_m[0] = 0$ 且 $\sum_{m=0}^2 h_m[1] = 0$；（2）对比远场 DSB、$10\ \mathrm{cm}$ 气泡与 $2\ \mathrm{cm}$ 气泡的三层稳窗 NMSE。

**参考答案**：（1）正横平面波零陷约束 $\vec w^H [1, 1, 1]^\top = 0$ 给出 $\sum_{m=0}^2 w_m = 0$，即 $\sum_{m=0}^2 \operatorname{Re}(w_m) = 0$ 且 $\sum_{m=0}^2 \operatorname{Im}(w_m) = 0$。

对式(15-19) 第一式关于 $m$ 求和得 $\sum_{m=0}^2 h_m[1] = \frac{1}{\sin\Omega_{\mathrm{tar}}}\sum_{m=0}^2\operatorname{Im}(w_m) = 0$；再对第二式求和得 $\sum_{m=0}^2 h_m[0] = 0$。代入式(15-20) 可见任意频率正横平面波 $x_m[n] = p[n]$ 恒满足 $y[n] \equiv 0$。

（2）三层稳窗 NMSE 高度吻合：远场 DSB 为 $1.2227$（解析/浮点）与 $1.2226$（PCM16）；$10\ \mathrm{cm}$ 距离气泡在三层均降至 $0.0246$（$4\ \mathrm{m}$ 干扰压低 $21.72\ \mathrm{dB}$，残差以底噪为主）；$2\ \mathrm{cm}$ 正则气泡升至 $2.2762$（解析/浮点）与 $2.2760$（PCM16），约 $1$～$2 \times 10^{-4}$ 尾差来自 16 位量化舍入。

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

**参考答案**：（1）三个候选的存在对数几率依次为 $+1.0, +1.0, -0.8$，故 $p_1 = p_2 = \sigma(1.0) \approx 0.731059 \ge 0.5$，$p_3 = \sigma(-0.8) \approx 0.310026 < 0.5$，准确停在 $\hat S = 2$。

（2）三人场景总参考帧数为 $3 + 2 + 2 = 7$（$T_{\mathrm{ref}} = 3.5\ \mathrm{s}$，帧 $t = 2$ 为三人重叠）。EEND-EDA 在第 4 个候选处得 $p_4 = \sigma(-0.7) \approx 0.331812 < 0.5$，自动停在 $\hat S = 3$；内积 $\mathbf A^\top\mathbf E$ 发声处全为 $+4$、沉默处全为 $-4$，门限化后 $\mathrm{DER}_{\mathrm{EDA}} = 0.00\%$。

反之，任何固定双槽（$K_{\mathrm{fixed}} = 2$）模型在一对一匹配下至多覆盖两人，至少产生 $2$ 帧错误（$1.0\ \mathrm{s}$，可为漏检或混淆），理论最低误差率仍卡在 $2 / 7 \approx 28.57\%$（对应配套吸引子与注册稳健性验证核）。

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

**参考答案**：（1）记 $Z = \sqrt{1 + 2\alpha\rho_{12} + \alpha^2}$，干扰余弦为 $(\rho_{12} + \alpha)/Z$。当 $\alpha = 0.5, \rho_{12} = 0$ 时，$Z = \sqrt{5}/2$：目标余弦降至 $2/\sqrt{5} \approx 0.894427$（漂移 $26.57^\circ$），干扰余弦升至 $1/\sqrt{5} \approx 0.447214$。

此时正交干扰门控从 $\sigma(-3.2) \approx 0.039166$ 飙升至 $0.593320$，膨胀约 $15.15$ 倍。当 $\rho_{12} = 0.3$ 时，$Z = \sqrt{1.55}$，目标余弦 $0.923702$，干扰余弦升至 $0.642575$。

（2）全部 $6$ 帧均满足 $\mathrm{SNR}_t \ge 10\ \mathrm{dB}$，纯能量池化均值归一化得 $[2/\sqrt{5}, 1/\sqrt{5}, 0]^\top$（重现 $\alpha = 0.5$ 污染）。叠加式(15-27) 排他概率后，前 $4$ 帧 $m_{1,t}^{\mathrm{tar}} = 0.912 \ge 0.60$ 保留，后 $2$ 帧 $0.004 < 0.60$ 剔除，精确还原纯净模板 $[1, 0, 0]^\top$（见 `gated_enrollment_pooling`）。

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

**参考答案**：（1）代入式(15-2) 计算（见 `chapter15_exercises` 的 `E15-15` 条目）：

- **目标 A**：$\vec h'_A = [3.1, -0.2]^\top$，通道能量比 $240.25$（$+23.81\ \mathrm{dB}$）；
- **目标 B**：$\vec h'_B = [0.4, -1.4]^\top$，通道能量比 $4/49 \approx 0.081633$（$-10.88\ \mathrm{dB}$）。

从 A 切到 B 实现 $34.69\ \mathrm{dB}$ 对比度摆幅；纯加性偏置仅得 $+6.44\ \mathrm{dB}$ 对 $+6.94\ \mathrm{dB}$（摆幅 $-0.49\ \mathrm{dB}$），无法翻转主导关系。

当输入放大 $10$ 倍至 $10\vec h$ 时，FiLM 仍保持 $34.97\ \mathrm{dB}$ 摆幅（逼近乘性极限 $40\log_{10}(1.5/0.2) \approx 35.00\ \mathrm{dB}$），而加性偏置摆幅萎缩至 $-0.04\ \mathrm{dB}$，说明乘性缩放 $\vec\gamma$ 不可或缺。

（2）单模态后验为 $p_A = \sigma(2.0) \approx 0.880797$、$p_V = \sigma(-4.0) \approx 0.017986$，三种工况如下：

| 门控工况 | 视觉置信度 $c_v$ | 视觉权重 $w_v$ | 融合对数几率 $\ell_{\mathrm{AV}}$ | 融合后验 $p_{\mathrm{AV}}$ | 判决结果（$p_{\mathrm{AV}} \ge 0.5$） |
|---|---:|---:|---:|---:|---|
| 未门控固定融合 | — | $1.00$ | $-2.00$ | $0.119203$ | 误判静音（目标语音断流） |
| 重度遮挡回退 | $0.25$ | $0.00$ | $+2.00$ | $0.880797$ | 检出（平滑退回纯音频） |
| 部分遮挡降权 | $0.45$ | $0.30$ | $+0.80$ | $0.689974$ | 检出（抑制假阴性下拉） |

令 $\ell_{\mathrm{AV}} = 2.0 - 4.0\,w_v = 0$ 得临界权重 $w_v^\star = 0.50$，代回斜坡解得 $c_v^\star = 0.55$。重度遮挡（$c_v = 0.25$）令 $w_v = 0$ 精确退回纯音频基线 $0.880797$；部分遮挡（$c_v = 0.45$）保持 $p_{\mathrm{AV}} \approx 0.689974 > 0.5$，但仍低于纯音频后验，不构成普遍不劣于音频的保证。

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

---

> 📄 本篇信息：配图 8 张（另引用第 11 章图 108） ｜ [回首页](00_overview.md)
