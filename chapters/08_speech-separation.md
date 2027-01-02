🌐 **简体中文** ｜ [English](../chapters_en/08_speech-separation.md)

> **第 8 章 · 语音分离** ｜ [导读首页](00_overview.md) ｜ 上一篇：[第 7 章](07_wpe-dereverberation.md) ｜ 下一篇：[第 9 章](09_source-tracking.md)

---

## 8. 语音分离

> **章首导航**
>
> - **按基础直跳**：**零基础读者**先花 1 分钟试听下方 G07 零 Oracle 真实双人重叠听诊台，打开盲源分离交互实验室把“胖钟”挤回“尖塔”，再按第一轨顺读 `§8.1→§8.3` 主干、`§8.4`、`§8.5` 与 `§8.6`（标 `[★★ 进阶选读]` 的 ISS/FastMNMF2/OverIVA 与一致性投影首遍可跳过）；**已熟悉 ICA 或深度分离的工程师**可直跳 [§8.3](#sec-8-3)（AuxIVA-IP/ISS、ILRMA、FastMNMF2 与 OverIVA 完整闭环）、[§8.4](#sec-8-4)（CGMM→cACGMM、安全 E 步与活动导引 GSS）、[§8.5](#sec-8-5)（SI-SDR 陷阱与会议基准）及 [§8.6](#sec-8-6)（uPIT 静音损失、TF-GridNet/TIGER、ArrayDPS 与 CSS/Graph-PIT）。
> - **三档参考耗时**：速览 **60 分钟**（听 G07 真录 + 交互实验室 + 抓图 209/210/211 选型脉络）｜ 精读 **3.5 小时**（走通经典 BSS/GSS 推导、现代神经张量流与全部手算例）｜ 动手 **6 小时**（实操 `toy09`/`toy16`/`toy18`、GSS 纯 NumPy 闭环与 27 道练习）。
> - **跨章接力棒**：承接[第 7 章](07_wpe-dereverberation.md)用 MIMO-WPE 把长混响剪短回单帧窗长内，使窄带线性混合模型成立；本章通过非高斯性、空间方向聚类、判别式与生成式深度分离及长会议 CSS 拆清多位同时开口的说话人；然而静态分离假定人站着不动，下一站[第 9 章](09_source-tracking.md)将引入卡尔曼与粒子滤波，持续追踪走动与停顿中的声源轨迹。

如果客厅左侧 $-38^\circ$ 的男声 A 与右侧 $+42^\circ$ 的女声 B 同时开口，麦克风录到的就是两路人声叠在一起的混合波形——这就是经典的**“鸡尾酒会问题”**。先用[第 7 章](07_wpe-dereverberation.md)的 MIMO-WPE 把数百毫秒的晚期混响剪短回单帧窗长内，本章的窄带线性混合模型才能稳妥生效，再把混在一起的多位说话人拆成清晰独立的人声流。

读完本章，你将听懂零 Oracle 真实多麦双人重叠分离与生成式扩散精修的听感差异，跨过盲源分离的**“尖塔变胖钟 + 四把排列锁”**核心门槛。全章覆盖从经典统计盲分离（FD-ICA / AuxIVA / ILRMA / FastMNMF2 / OverIVA / TRINICON）与空间方向聚类（CGMM → cACGMM / GSS），到判别式深度架构（Conv-TasNet / SepFormer / MossFormer2 / TF-GridNet / TIGER）、生成式物理引导分离（DiffSep / FlowSep / FLOSS / ArrayDPS / Uni-ArrayDPS）与长会议连续语音分离（CSS / Graph-PIT）的完整工程主线。

| 阅读轨道 | 对应小节 | 本遍学习目标 |
|---|---|---|
| **第一轨 · 核心主干（首遍顺读）** | `§8.1` → `§8.2` → `§8.3` 主干（ICA → AuxIVA → ILRMA → 回投影）→ `§8.4.1` & `§8.4.3`～`§8.4.5` → `§8.5` → `§8.6` 主干（掩码、uPIT、Conv-TasNet/TF-GridNet、ArrayDPS、CSS）→ `§8.7` | 听懂真实重叠分离与三重置换故障，掌握四把排列锁、CGMM 到 cACGMM 阶梯、现代深度分离张量流与会议 CSS 拼接 |
| **第二轨 · `[★★ 进阶选读]`（首遍可跳过）** | `§8.3`（ISS 推导、MNMF / FastMNMF2、OverIVA、TRINICON）、`§8.4.2`（cACGMM 活动约束安全 EM）、`§8.6`（混合与 STFT 一致性投影） | 深入无求逆秩一更新、全频共享联合对角化、超定背景正交补、安全球面 EM 迭代与输出双一致性投影 |

> **先听真声、再动手做实验**：建议先试听下方 §8.1 的**零 Oracle 真实多麦分离主听诊台（G07）**，随即打开零安装浏览器交互实验室——**[盲源分离交互实验室](../assets/readme/lab/separation-lab.html)**——亲手拖动解混旋转角把“胖钟”挤回“尖塔”并体验跨频排列锁，再运行[微玩具 toy09（ICA 峰度与跨频排列对齐）](../micro_toys/toy09_ica_kurtosis_perm.py)、[微玩具 toy16（uPIT 与双态静音感知损失）](../micro_toys/toy16_upit_graph_pit.py)与[微玩具 toy18（条件流匹配与欧拉 ODE 采样）](../micro_toys/toy18_flow_matching_ode.py)做故障注入。纯 NumPy 教学代码位于[`codes/chapters/ch08/`](../codes/chapters/ch08/)，开源库审计见[分离源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md)，高阶矩阵微扰与联合对角化证明归档于[去混响与盲分离进阶手册](../deep-dives/separation-tracking-advanced.md#二盲源分离进阶overivafastmnmftrinicon-与-cacgmm-矩阵微扰)。进阶手册 §二 沿用原论文记法，将本章说话人数 $K$ 与统计总帧数 $T$ 分别记为 $N$（目标源数记 $N_{\mathrm{tar}}$，源索引 $n$）与 $L$，其余 STFT 下标 $[k,\ell]$ 保持一致。

<a name="sec-8-1"></a>

### 8.1 多说话人语音分离：鸡尾酒会问题

#### 首屏真声听诊与浏览器交互实验室

去混响剥离的是**同一声源**在时间轴上的反射尾，语音分离拆解的则是**不同声源**在同一时刻、同一频带内的混叠重叠。真实房间里的重叠分离比理想干声相加困难得多，因为房间反射会涂抹各麦相位差，且测试现场不存在“先偷看干净真值再算掩码”的 Oracle 捷径。

在读任何公式前，先戴上耳机并调低音量，试听**真实音频听诊室 v3 · G07 零 Oracle 真实多麦分离主听诊台**。本组采样率为 $16\ \mathrm{kHz}$、共用导出增益 `1.78` 防削波，全部为 A 层真实实录与官方论文实跑输出，零人工混音且零 Oracle 掩码；完整指标见[实测指标清单](../assets/real_audio_clinic_v3/MANIFEST.json)，来源与许可见[真实音频听诊室 v3 数据说明](../assets/real_audio_clinic_v3/NOTICE.txt)。前三段源自 [LOCATA Challenge](https://doi.org/10.5281/zenodo.3630471) Task 2 真实房间双静态说话人同时发声的 DICIT 阵列物理原录（通道 `[0, 3]`，`4.50 s`），后两段采自 [ArrayDPS 官方演示页](https://arraydps.github.io/ArrayDPSDemo/)的 3 麦 SMS-WSJ 会议重叠与无监督扩散后验分离输出（`4.50 s`）：

| 听诊组 G07 零 Oracle 样本（$16\ \mathrm{kHz},\ 4.50\ \mathrm{s}$） | 来源与盲处理机制 | 实测 SRMR / RMS | 听感与物理诊断 |
|---|---|---|---|
| 1. [真实双人重叠混合原录 `g07_real_overlap_mix.wav`](../assets/real_audio_clinic_v3/audio/g07_real_overlap_mix.wav) | LOCATA Task 2 物理双人重叠参考麦（通道 `[0, 3]`） | RMS `-18.88 dBFS` / Peak `-1.00 dBFS` | 真室混响下两位说话人自然重叠，无人工混合、无真值掩码 |
| 2. [纯盲 AuxIVA-IP 分离流 1 `g07_blind_auxiva_s1.wav`](../assets/real_audio_clinic_v3/audio/g07_blind_auxiva_s1.wav) | 25 轮纯盲球形拉普拉斯 AuxIVA-IP + MDP 回投 | SRMR **`12.58 dB`** / 互相关 **`0.0767`** | 零先验把第一路说话人拆离，直观可闻真实房间混响下盲分离上限 |
| 3. [纯盲 AuxIVA-IP 分离流 2 `g07_blind_auxiva_s2.wav`](../assets/real_audio_clinic_v3/audio/g07_blind_auxiva_s2.wav) | 同次 25 轮纯盲 AuxIVA-IP 成对第二路输出 | SRMR **`14.02 dB`** / 互相关 **`0.0767`** | 与流 1 波形绝对互相关低至 `0.0767`，残余轻微混响串话真实可见 |
| 4. [ArrayDPS 官方重叠输入 `g07_arraydps_demo_in.wav`](../assets/real_audio_clinic_v3/audio/g07_arraydps_demo_in.wav) | ArrayDPS 官方 3 麦 SMS-WSJ 双人会议重叠参考麦 | SRMR **`15.96 dB`** / RMS `-18.56 dBFS` | 真实混响场景下的多麦重叠输入，两位说话人全程交错掩蔽 |
| 5. [ArrayDPS 官方扩散输出 `g07_arraydps_demo_out.wav`](../assets/real_audio_clinic_v3/audio/g07_arraydps_demo_out.wav) | 无监督单人扩散先验 + 多通道混合似然引导输出 | SRMR **`16.20 dB`** / RMS `-22.07 dBFS` | 结合空间物理似然与语音扩散先验，听感自然且无传统盲分离闷罐感 |

配合下方五张波形与语谱图观察双路分离后的时频稀疏化与谐波保真差异：

![G07 真实双人重叠混合原录（LOCATA Task 2 参考麦）波形与语谱图](../assets/real_audio_clinic_v3/plots/g07_real_overlap_mix.webp)

![G07 纯盲 AuxIVA-IP 分离流 1（SRMR 12.58 dB，双流互相关 0.0767）波形与语谱图](../assets/real_audio_clinic_v3/plots/g07_blind_auxiva_s1.webp)

![G07 纯盲 AuxIVA-IP 分离流 2（SRMR 14.02 dB，双流互相关 0.0767）波形与语谱图](../assets/real_audio_clinic_v3/plots/g07_blind_auxiva_s2.webp)

![G07 ArrayDPS 官方 3 麦重叠输入（SRMR 15.96 dB）波形与语谱图](../assets/real_audio_clinic_v3/plots/g07_arraydps_demo_in.webp)

![G07 ArrayDPS 官方无监督扩散后验采样分离输出（SRMR 16.20 dB）波形与语谱图](../assets/real_audio_clinic_v3/plots/g07_arraydps_demo_out.webp)

> **关于旧版故障对照音频的口径说明**：下方保留原有 5 段普通话男女双人故障演示音频作为**受控教学对照**。需要坦诚说明的是，这组旧版对照并非真实 4 麦会议实录，而是 2 麦无混响理想掩码自混样本（第 4、5 段分别人为施加 1.2 kHz 切频翻转与每 0.6 s 极性反转），因此**不作为真实性能结论依据**，仅用于让初学者一耳朵记住“频带排列串台”与“块边界极性咔哒声”两种典型故障听感（表中 SI-SDR 定义见 §8.5）：

| 受控故障对照样本（2 麦无混响对照：左男声 A $-38^\circ$ + 右女声 B $+42^\circ$） | 构造机制 | 实测 SI-SDR（相对目标） | 故障听感教学要点 |
|---|---|---:|---|
| 1. [男女双人重叠混合（对照）](../assets/real_audio_clinic/audio/g07_overlap_mix.wav) | 2 麦参考通道无混响等响混合 | 男 $-0.02\ \mathrm{dB}$ / 女 $-0.02\ \mathrm{dB}$ | 两人全程等响交织，用作故障演示基准 |
| 2. [理想掩码分离：男声 A（对照）](../assets/real_audio_clinic/audio/g07_sep_male_a.wav) | 受控理想掩码分离男声 A | **$+13.21\ \mathrm{dB}$**（净升 $+13.23\ \mathrm{dB}$） | 正常对齐时的左侧男声清晰对照 |
| 3. [理想掩码分离：女声 B（对照）](../assets/real_audio_clinic/audio/g07_sep_female_b.wav) | 受控理想掩码分离女声 B | **$+17.27\ \mathrm{dB}$**（净升 $+17.29\ \mathrm{dB}$） | 正常对齐时的右侧女声清晰对照 |
| 4. [高低频排列反转（1.2 kHz 翻转）](../assets/real_audio_clinic/audio/g07_perm_inversion.wav) | $<1.2\ \mathrm{kHz}$ 留男声、$\ge 1.2\ \mathrm{kHz}$ 错换女声 | 男声骤降至 **$+5.58\ \mathrm{dB}$** | 低频是男声基音、高频却串台成女声齿音，声音诡异撕裂 |
| 5. [CSS 块边界极性跳变（每 0.6 s）](../assets/real_audio_clinic/audio/g07_css_polarity_click.wav) | 相邻 $0.6\ \mathrm{s}$ 窗未对齐极性直接拼接 | 全段含 **$5$ 处**极性反转冲击 | 在 $0.6/1.2/1.8/2.4/3.0\ \mathrm{s}$ 处炸出清晰“咔哒”声 |

听完两组真声与故障对照后，马上打开**[盲源分离交互实验室](../assets/readme/lab/separation-lab.html)**：你可以一边拖动解混旋转角观察直方图与超额峰度曲线如何从高斯“胖钟”重新挤出语音“尖塔”，一边开关跨频排列锁，亲眼看见频带错拼与包络锁定的区别。

#### 最小术语与 `N1–N10` 统一记号

遵循全书 `N1–N10` 符号基准，本章 STFT 下标采用 **`[k,\ell]`**（频点 $k$ 在前、帧号 $\ell$ 在后），**说话人数记为 $K$**（源索引 $c=1,\dots,K$，释放 $N$ 专供 FFT 点数），NMF 谱基数记为 $R$，绝对加载与保护地板记为 $\varepsilon$。

| 符号或术语 | 本章统一含义 |
|---|---|
| $M,\ K,\ R$ | 麦克风通道数（$m=1,\dots,M$）、说话人数（$c=1,\dots,K$）、NMF 谱基秩（$r=1,\dots,R$） |
| $k,\ \ell,\ T$ | 离散 STFT 频点索引、离散时间帧索引、统计总帧数（$N$ 专指 FFT 点数） |
| $\vec X[k,\ell],\ \vec S[k,\ell]$ | 第 $k$ 频点第 $\ell$ 帧的多麦混合观测列向量（$M\times 1$）与干声源向量（$K\times 1$） |
| $\mathbf A[k],\ \mathbf W[k]$ | 频点 $k$ 的 $M\times K$ 混合矩阵与 $M\times M$ 解混方阵（第 $c$ 行为 $\vec w_c^H[k]$） |
| 干声源 / 源图像 / 原始解混 | 分别指嘴边干声 $s_c[n]$、单源到达参考麦 $r_0$ 的波形分量、以及尚未校准尺度的盲解混输出 |
| BSS / GSS / PIT / CSS | 盲源分离 / 导引源分离 / 置换不变训练 / 连续语音分离 |

#### 卷积混合与三类混合体制

在离散采样时刻 $n$ 下，第 $m$ 支麦克风录到的波形是 $K$ 位说话人干声与房间冲激响应卷积后的叠加，加上底噪 $v_m[n]$：

$$x_m[n]=\sum_{c=1}^{K}\sum_{\tau=0}^{L_h-1}
h_{mc}[\tau]\,s_c[n-\tau]+v_m[n].\tag{8-1}$$

对照“左男声 A + 右女声 B”客厅场景，按说话人数 $K$ 与麦克风数 $M$ 的关系分为三种代数体制：

- **确定混合（$K=M$）**：$2$ 麦录 $2$ 人，混合矩阵为方阵，各源导向线性独立时存在方阵逆；AuxIVA 与 ILRMA 工作于此体制。
- **超定混合（$K<M$）**：$4$ 麦或 $8$ 麦录 $2$ 人，多余自由度可用于压制环境噪声（如 OverIVA 或掩码 MVDR）；不宜靠 PCA 盲裁通道，以免强噪声下切掉较轻的目标人声。
- **欠定混合（$K>M$）**：单手机麦（$M=1$）录 $2$ 人或 $2$ 麦录 $3$ 人，不存在方阵逆，需借助满秩空间协方差（MNMF / FastMNMF2）、时频稀疏掩码或深度神经网络。

#### 窄带模型、空间统计与掩码分工

将式(8-1)变换到 STFT 域，若窗长覆盖主要冲激能量（强混响房间需先跑第 7 章 MIMO-WPE 剪短拖尾），卷积近似解耦为逐频瞬时线性混合：

$$\vec X[k,\ell]\approx\mathbf A[k]\,\vec S[k,\ell]+\vec V[k,\ell].\tag{8-2}$$

在自由场理想远场平面波下，间距为 $d$ 的均匀线阵导向矢量退化为纯相位列向量（与第 2～5 章坐标约定一致，麦 1 在原点，正角向 $+x$ 顺时针度量）：

$$\begin{aligned}
a_m(f,\theta)&=e^{\mathrm{j}(m-1)\phi},\qquad
\phi=2\pi f d\sin\theta/c,\\
\vec a&=[a_1,\dots,a_M]^\top.
\end{aligned}\tag{8-3}$$

温习一下空间混叠边界：取 $d=4\ \mathrm{cm},c=343\ \mathrm{m/s},\theta=30^\circ$，在 $2\ \mathrm{kHz}$ 处相邻麦相位差约 $42^\circ$，到 $4\ \mathrm{kHz}$ 翻倍至 $84^\circ$；升至 $8\ \mathrm{kHz}$（$d>\lambda/2$）时，$\sin 30^\circ-\lambda/d=-0.571875$ 对应另一方向 $\theta'\approx -34.88^\circ$，两方向拥有完全相同的导向矢量。

真实房间中 $\mathbf A[k]$ 包含反射与阵元差异，因此需要自适应估计**空间协方差矩阵（SCM）**（零均值且声源与噪声不相关时）：

$$\mathbf R_{xx}[k]=\mathbb{E}\bigl[\vec X[k,\ell]\vec X^H[k,\ell]\bigr]
\approx\mathbf A[k]\mathbf R_{ss}[k]\mathbf A^H[k]+\mathbf R_{vv}[k].\tag{8-4}$$

读到“时频掩码（mask）”时，务必区分它的三种用法：① **单通道直接掩蔽**：乘在参考麦复谱 $M_c[k,\ell]X_{r_0}[k,\ell]$ 上逆变换；② **多通道协方差加权**：用非负实掩码 $\gamma_c[k,\ell]$ 统计目标与干扰 SCM 来求解线性 MVDR 波束（不改波形相位）；③ **波束后单通道后置掩蔽**。下表预览本章四大分离路线（完整掩码公式与复平面天花板见 §8.6）：

| 分离路线 | 代表方法 | 核心机理 | 适用前提与边界 |
|---|---|---|---|
| 经典盲源分离（§8.3） | FD-ICA、AuxIVA、ILRMA、FastMNMF2、OverIVA | 统计独立性 + 跨频包络、低秩音色或联合对角化 | 免训练；方阵法需 $K=M$ 与数秒静态统计窗 |
| 活动导引聚类（§8.4） | CGMM → cACGMM + Souden-MVDR（GSS） | 说话人活动时间门控锁排列 + 球面方向聚类 | 免训练分离网络、抗强混响；依赖外部活动日志 |
| 判别式深度与 CSS（§8.6） | Conv-TasNet、MossFormer2、TF-GridNet、TF-Locoformer、TIGER、Graph-PIT | 端到端学习复谱/掩码/波形 + 滑窗与图着色拼接 | 支持单麦欠定、低延迟与无限长会议；受域偏移制约 |
| 生成式物理引导（§8.6） | DiffSep、FlowSep、FLOSS、ArrayDPS、Uni-ArrayDPS | 扩散/流匹配语音先验 + 多麦物理混合似然引导 | 自然度极高、零配对泛化任意阵列；多步采样延迟高 |

#### 30 秒看懂“源排列模糊”：贯穿全章的三重置换

客厅混合录音里没有写明左男声 A 必须进“1 号槽”、右女声 B 必须进“2 号槽”。这同一个根本原因——**排列模糊（permutation ambiguity）**——会在全章三个阶段以三种面貌反复现身：

| 置换类型 | 发生阶段 | 在“男声 A + 女声 B”上的表现 | 对应解法与章内落点 |
|---|---|---|---|
| **第一重：频带置换** | 逐频独立盲分离（FD-ICA） | 低频留男声、高频串台成女声（如故障对照第 4 段，SI-SDR 跌至 $+5.58\ \mathrm{dB}$） | AuxIVA 包络绳、ILRMA 音色拉链、FastMNMF2 全频空间基（§8.3）、GSS 日程表钉子（§8.4） |
| **第二重：训练槽位置换** | 深度神经网监督训练 | 网络分干净了但把 A、B 放反输出头，固定标签算误差反遭重罚 | 置换不变训练 PIT / 整句级 uPIT / 图着色 Graph-PIT（§8.6） |
| **第三重：跨块置换** | 长会议滑窗流式拼接（CSS） | 第 1 块槽 1 是 A，第 2 块槽 1 突然翻成 B 或极性翻转炸咔哒声（故障对照第 5 段） | 重叠区互相关配对 + 极性/增益校准 + 交叉淡变（§8.6） |

记住这张“三重置换地图”，后面每学到一个新算法，先问一句“它锁住了哪一重置换”，整章脉络瞬间豁然开朗。

<a name="sec-8-2"></a>

### 8.2 处理模块的顺序

全双工多麦前端遵循[第 10 章 §10.1 图 22](10_engineering-practice.md#sec-10-1) 的标准主干：**多麦采集 → 线性 AEC → MIMO-WPE（端口 `X_wpe`）→ 空间分离或波束形成 → 逐流后处理（RES/NLP + NS/AGC）→ ASR**。本章各条分离路线接入 **`X_wpe`（去混响后的多麦 STFT 流）**后，守住两条系统原则：

1. **先去混响、再做空间分离**：WPE 剪短晚期拖尾后，窄带乘法模型式(8-2)重新生效，各声源空间方向簇更紧致。现代端到端多麦深度网络（如 Multi-Channel TF-GridNet 与 SpatialNet）在中等混响下具备联合去混响能力，可直吃原始多麦 STFT，但在极长混响（$T_{60}>0.7\ \mathrm{s}$）或经典统计 BSS/GSS 中前置 MIMO-WPE 仍收益显著。
2. **先线性空间分离、再单路非线性增强**：逐麦非线性增益会改变跨麦幅相比例，破坏空间零陷，因此 RES/NS/AGC 一律后置到分离出来的单路人声流上。

| 本章分离路线 | 图 22 中的接入位置 | 角色与接口边界 |
|---|---|---|
| 经典盲源分离（§8.3） | `X_wpe` 后的多流主路 | 输入多麦复谱解混，须经回投影或 MWF 恢复参考麦尺度再送后处理 |
| 活动导引分离（§8.4） | `X_wpe` 后的掩码 + 波束支路 | 结合活动日志估软掩码，用未归一化 `X_wpe` 累加 SCM 求 MVDR |
| 深度分离、生成式精修与 CSS（§8.6） | `X_wpe` 后（或直连多麦）旁路 | 神经网直出多路掩码/复谱/波形，长流须接滑窗对齐与单人旁路 |

<a name="sec-8-3"></a>

### 8.3 经典盲源分离：尖塔变胖钟与四把排列锁

“盲源分离”不给算法提供干净真值，也不提供说话人方位，只靠多支麦克风录到的混合声音自己拆出各路人声。先看下面的图 102，把经典统计盲分离与现代深度分离放到同一张“空间建模维度 × 源谱先验粒度”的二维地图上：

![图102：语音分离算法二维谱系（空间建模维度 × 源谱先验粒度）](../figures/fig102_bss_hierarchy.png)

读图 102 的二维演进规律：左下区（FD-ICA → AuxIVA → ILRMA → MNMF/FastMNMF2）属于**免训练统计分离**，可解释、零域外失真，逐步往里加“跨频包络”“低秩 NMF 音色”“满秩联合对角化空间协方差”；右上区（cACGMM/GSS → 神经掩码/TF-GridNet → 端到端波形与扩散先验）引入**精细时频先验与数据驱动**，在单麦和重度重叠下威力倍增。

#### 灵魂门槛 8：为什么“把声音挤回尖塔”就能拆开混音？

初学 ICA 最困惑的问题是：**连房间和说话人在哪都不知道，算法凭什么分辨“哪一路是分干净的单人声、哪一路还是混音”？** 答案藏在概率论最著名的**中心极限定理**里——独立随机变量一相加，分布形状必然向钟形高斯曲线靠拢！

**掷 2 颗骰子的极简口算直觉**：

- 单独掷 **1 颗均匀骰子**，点数 $1$～$6$ 概率全是 $1/6$，直方图是一块平平的矩形（超额峰度 $\kappa=-1.27$）；
- 把 **2 颗独立骰子**的点数相加，总和落在 $2$～$12$：两端 $2$ 点（$1+1$）和 $12$ 点（$6+6$）概率暴跌到 $1/36$，中间 $7$ 点（$1+6,2+5,\dots,6+1$）概率猛冲到 $6/36=1/6$——仅仅两数相加，平分布瞬间拱成一座**中间鼓、两头矮的高斯小山包**（超额峰度立刻收拢到 $-0.63$）！

人类语音比骰子极端得多：单人说话大部分时刻在静音或轻音附近徘徊、开口重音瞬间才冲向高幅值，直方图是一座**瘦高锋利的“尖塔”**（超额峰度 $\kappa>0$）。一旦男声 A 和女声 B 混合，尖塔立刻被压矮变胖成圆润的**“胖钟”**（$\kappa\to 0$）。所以盲分离的几何本质极其直白：**在平面上旋转解混坐标系，谁转出来的输出分布最像“尖塔”、峰度最大、最不像高斯“胖钟”，谁就找回了单人原声！**

![图209：“尖塔变胖钟”与四把排列锁：看穿盲源分离两大核心](../figures/fig209_ica_spire_bell_and_four_locks.png)

对照图 209 的三幅面板，一次打通盲源分离的两大核心：

- **图 209(a)（尖塔相加变胖钟）**：蓝实线纯净语音呈高耸尖塔（$\kappa>0$），两路混合后的红虚线立刻塌成圆胖高斯钟（$\kappa\to 0$）；
- **图 209(b)（ICA 扫角找最大峰度）**：把混合信号按角度 $\theta$ 旋转扫描，峰度曲线在 $35^\circ$ 与 $125^\circ$ 冲出双高峰（精准挤回两路单人尖塔），在 $80^\circ$ 跌进最胖混合谷；
- **图 209(c)（四把排列锁）**：逐频 FD-ICA 解混后，各频带的红/蓝说话人会胡乱串槽；全书共有**四把排列锁**把碎频带串回整齐双轨——**① 包络绳（AuxIVA）**靠跨频同起同落串起频带，**② 音色拉链（ILRMA）**靠低秩谐波谱模板拉合同一人音色，**③ 日程表钉子（GSS）**靠说话人活动时间轴逐帧钉死归属，**④ 空间路标（DOA）**靠跨频导向方位统一标号。

#### 10 行即贴即跑旋转扫峰度微代码与 `toy09` 故障注入

用 10 行纯 NumPy 代码亲手把两路按 $36.87^\circ$（$3$-$4$-$5$ 直角三角形）混合的稀疏语音脉冲旋转扫角，看最大峰度如何精准锁死真实角度：

```python
import numpy as np

rng = np.random.default_rng(808)
s = rng.standard_normal((2, 4000)) * (rng.random((2, 4000)) < 0.12)
s = (s - s.mean(1, keepdims=True)) / s.std(1, keepdims=True)
mix = np.array([[0.8, -0.6], [0.6, 0.8]]) @ s       # 真实混合角 arctan(3/4) = 36.87°
kurt = lambda z: np.mean(((z - z.mean()) / z.std()) ** 4) - 3.0
degs = np.linspace(0, 89.9, 900)
scores = [abs(kurt(np.cos(np.radians(d))*mix[0] + np.sin(np.radians(d))*mix[1]))
        + abs(kurt(-np.sin(np.radians(d))*mix[0] + np.cos(np.radians(d))*mix[1])) for d in degs]
print(f"最大峰度还原角: {degs[int(np.argmax(scores))]:.2f}° (真值 36.87°)")
```

马上在终端运行仓内[微玩具 toy09（ICA 峰度还原与跨频排列对齐）](../micro_toys/toy09_ica_kurtosis_perm.py)，依次检验基线合成、真实双人语音与两类故障注入：

```bash
.venv/bin/python micro_toys/toy09_ica_kurtosis_perm.py --verify                # 基线：36.9° 精准还原 + 跨频锁定
.venv/bin/python micro_toys/toy09_ica_kurtosis_perm.py --mode real             # 真声模式：加载实录双人语音测峰度还原与跨频相关
.venv/bin/python micro_toys/toy09_ica_kurtosis_perm.py --break gaussian_source # 故障 1：高斯源旋转不变，峰度躺平失效
.venv/bin/python micro_toys/toy09_ica_kurtosis_perm.py --break perm_swap       # 故障 2：关闭包络相关，男女声高低频错拼
```

#### ICA 的可辨识条件与最小互信息桥梁

在忽略底噪的确定混合（$K=M$）下，逐频解混方阵 $\mathbf W[k]\in\mathbb{C}^{M\times M}$ 第 $c$ 行为 $\vec w_c^H[k]$：

$$\vec y[k,\ell]=\mathbf W[k]\,\vec x[k,\ell],\qquad
y_c[k,\ell]=\vec w_c^H[k]\,\vec x[k,\ell].\tag{8-5}$$

为何只做“白化去相关”不够？因为独立标准高斯源等密度线是正圆，乘以任意正交旋转矩阵后分布纹丝不动，白化后仍残留任意酉旋转自由度（四点离散反例见[E08-17](#e08-17)，详见 [Hyvärinen 等 ICA 教材 §7.4](https://www.cs.helsinki.fi/u/ahyvarin/papers/bookfinal_ICA.pdf)）。唯有利用语音的**非高斯重尾、时变包络或自相关**，才能锁死旋转角。

信息论用**互信息**衡量输出独立性。对 $M$ 维复线性变换 $\vec y=\mathbf W\vec x$，一维复乘 $y=wx$ 将实虚两轴各拉长 $|w|$ 倍、面积缩放 $|w|^2$，推广到 $2M$ 维实空间 $\mathbb R^{2M}$ 体积缩放倍数为 $|\det\mathbf W|^2$，使微分熵增加 $2\ln|\det\mathbf W|$：

$$I(y_1,\dots,y_M)=\sum_{c=1}^{M}H(y_c)-H(\vec x)-2\ln|\det\mathbf W|.$$

用非高斯负对数先验密度 $-\ln p(y_c)$ 逼近边缘熵 $H(y_c)$，最小化互信息便等价于最大似然：**先验项把各路输出挤成尖塔，体积屏障 $-2\ln|\det\mathbf W|$ 防止所有行塌缩成同一路**。

##### FD-ICA 频点排列模糊与两级后对齐机制

早期 **FD-ICA（频域独立成分分析）** 在每个频点 $k$ 上各自独立优化 $\mathbf W[k]$，虽然单频点能分开两路信号，却无法保证 $500\ \mathrm{Hz}$ 与 $2500\ \mathrm{Hz}$ 的第 1 槽属于同一位说话人。经典修复遵循两级排列对齐（[Sawada 等，2004](https://doi.org/10.1109/TSA.2004.832994)）：

1. **第一级：DOA 空间聚类粗对齐**：由 $\hat{\mathbf A}[k]=\mathbf W^{-1}[k]$ 提取各列相对参考麦的相位差，反推波达方向 $\hat\theta_c[k]$ 并在跨频间按方位聚类。该步在低中频（$d < \lambda/2$）极其可靠，但在空间混叠高频段会出现多方向重叠。
2. **第二级：跨频幅度包络相关精对齐**：计算相邻频点与谐波频点上各槽幅度包络 $e_c[k,\ell]=|y_c[k,\ell]|$ 的皮尔逊相关系数，优先从高置信频带向模糊高频带逐步传播锁定。

**FD-ICA 失效边界**：一旦两说话人方位接近或混响导致高频 $\hat{\mathbf A}[k]$ 失真，事后对齐仍有漏网频带引发高频串台；这正是 AuxIVA 与 ILRMA 将排列锁直接写入联合目标函数的动机。

#### AuxIVA：包络绳锁排列与“交换求和拆频点”魔术步

**AuxIVA（辅助函数型独立向量分析，[Ono，WASPAA 2011](https://doi.org/10.1109/ASPAA.2011.6082320)）**把单频标量升级为全频宽带向量 $\bar{\vec y}_c[\ell]=[y_c[0,\ell],\dots,y_c[F-1,\ell]]^\top$，采用球对称复拉普拉斯先验 $\exp(-2r_c[\ell])$。全带二范数 $r_c[\ell]=\|\bar{\vec y}_c[\ell]\|_2$ 就像一根“包络绳”把所有频点捆进同一个根号，对 $T$ 帧取平均负对数似然得 AuxIVA 目标：

$$\begin{aligned}
r_c[\ell]&=\sqrt{\sum_{k=0}^{F-1}|y_c[k,\ell]|^2},\\
J_{\mathrm{IVA}}&=\frac{2}{T}\sum_{c=1}^{M}\sum_{\ell=1}^{T}r_c[\ell]
-2\sum_{k=0}^{F-1}\ln\lvert\det\mathbf W[k]\rvert.
\end{aligned}\tag{8-6}$$

**两频点跨频锁排列手算**：设频点 $k_1$ 两槽位在两帧的幅度包络为 $[2,0.5]$ 与 $[0.5,2]$，频点 $k_2$ 同现这两条包络。因交换行不改 $|\det\mathbf W|$，只需比全带范数和：同起同落对齐时每帧范数为 $2\sqrt{2}+1/\sqrt{2}=5/\sqrt{2}$，总代价 $5\sqrt{2}\approx\mathbf{7.071}$；若把 $k_2$ 两槽错配对调，四个范数全变成 $\sqrt{2^2+0.5^2}=\sqrt{4.25}$，总代价飙升至 $4\sqrt{4.25}\approx\mathbf{8.246}>7.071$。无监督目标自动挑中正确对齐！

**关键推导：MM 切线上界与“交换求和次序拆开频点”魔术步**。式(8-6)里的根号 $\sqrt{\sum_k |y_c[k,\ell]|^2}$ 把所有频点死死拧在一起，怎么做到逐频免步长闭式求解？分三步完成 Majorization-Minimization 推导：

1. **切线上界拆掉根号**：利用恒等式 $2\sqrt{u}\le u/\sqrt{u_0}+\sqrt{u_0}$（当且仅当 $u=u_0$ 取等号），在旧包络 $\sqrt{u_0}=\max(r_c^{\mathrm{old}}[\ell],\varepsilon_r)>0$ 处给根号盖上直线切线上界：

    $$\frac{2}{T}\sum_{\ell=1}^{T}\sqrt{\sum_{k=0}^{F-1}\bigl|\vec w_c^H[k]\vec x[k,\ell]\bigr|^2}
    \le\frac{1}{T}\sum_{\ell=1}^{T}\frac{1}{r_c^{\mathrm{old}}[\ell]}
    \sum_{k=0}^{F-1}\bigl|\vec w_c^H[k]\vec x[k,\ell]\bigr|^2+\mathrm{const}.$$

2. **交换求和次序拆开频点**：根号一旦消失，把外层 $\sum_\ell$ 和内层 $\sum_k$ 轻轻一换，原本纠缠不清的全频耦合瞬间彻底裂解为 $F$ 个各自独立的单频二次型：

    $$\frac{1}{T}\sum_{\ell=1}^{T}\frac{1}{r_c^{\mathrm{old}}[\ell]}
    \sum_{k=0}^{F-1}\vec w_c^H[k]\vec x[k,\ell]\vec x^H[k,\ell]\vec w_c[k]
    =\sum_{k=0}^{F-1}\vec w_c^H[k]\underbrace{\left(\frac{1}{T}\sum_{\ell=1}^{T}
    \frac{\vec x[k,\ell]\vec x^H[k,\ell]}{r_c^{\mathrm{old}}[\ell]}\right)}_{\mathbf V_c[k]}\vec w_c[k].$$

3. **余子式展开导出免步长迭代投影（IP）**：固定 $\mathbf W[k]$ 的其余 $M-1$ 行，沿第 $c$ 行展开 $\det\mathbf W[k]=\vec w_c^H[k]\vec c_c$，对 $\vec w_c^*[k]$ 求 Wirtinger 偏导置零得 $\mathbf V_c[k]\vec w_c[k]=\vec c_c/(\vec w_c^H[k]\vec c_c)$，由此导出 $\vec w_c^H[k]\mathbf V_c[k]\vec w_c[k]=1$；再借伴随恒等式 $\mathbf W^{\mathrm{old}}[k]\vec c_c=(\det\mathbf W^{\mathrm{old}}[k])\vec e_c$ 免算余子式，汇总出四步 **IP 更新**。实现时每解完第 $c$ 行须立刻取共轭转置写回 $\mathbf W[k]$ 再解下一行（手算见[E08-07](#e08-07)、[E08-10](#e08-10)）：

$$\begin{aligned}
r_c[\ell]&=\sqrt{\sum_{k=0}^{F-1}|y_c[k,\ell]|^2},\qquad
\mathbf V_c[k]=\frac{1}{T}\sum_{\ell=1}^{T}
\frac{\vec x[k,\ell]\vec x^H[k,\ell]}{r_c[\ell]},\\
\vec u&=\bigl(\mathbf W[k]\mathbf V_c[k]\bigr)^{-1}\vec e_c,\qquad
\vec w_c[k]=\frac{\vec u}{\sqrt{\vec u^H\mathbf V_c[k]\vec u}}.
\end{aligned}\tag{8-7}$$

**迷你 $2\times 2$ 手算**：若 $\mathbf W=\mathbf I_2,\ \mathbf V=[2,1;\ 1,2]$，解 $\mathbf W\mathbf V\vec u=\vec e_1$ 得 $\vec u=[2/3,-1/3]^\top$，归一得 $\vec w_1=[\sqrt{2/3},-1/\sqrt{6}]^\top$；立刻写回第 1 行再解第 2 行得 $\vec w_2=[0,1/\sqrt{2}]^\top$，验算 $\vec w_1^\top\mathbf V\vec w_2=0$，两路输出在 $\mathbf V$ 度量下严格正交、串音清零！

![图151：三大统计盲源分离核心机理对比（AuxIVA 跨频包络耦合、ILRMA 低秩音色基与 OverIVA 背景子空间）](../figures/fig151_auxiva_ilrma_overiva_models.png)

并排看图 151（图中源数 $N$ 与激活 $\mathbf V_n$ 对应正文 $K$ 与 $\mathbf H_c$）：(a) AuxIVA 用全带包络 $r_c[\ell]$ 锁排列；(b) ILRMA 用低秩音色基 $\mathbf T_c$ 破解同步开口；(c) OverIVA 用闭式背景块吸收冗余噪声。

#### 迭代源导向（ISS）[★★ 进阶选读]

显式构造 $\mathbf V_c[k]$ 并求 $M$ 次逆的 IP 单频一轮耗 $O(TM^3+M^4)$。**ISS（[Scheibler 与 Ono，ICASSP 2020](https://doi.org/10.1109/ICASSP40776.2020.9053556)）**直接把第 $p$ 路输出当作基底，在输出域用秩一更新同时修正全部 $M$ 行 $\mathbf W[k]\leftarrow\mathbf W[k]-\vec v_p\vec w_p^H[k]$。利用行列式矩阵引理 $\det(\mathbf W-\vec v_p\vec w_p^H)=(1-v_{pp})\det\mathbf W$，对 $v_{cp}^*$ 逐分量求导置零，直接解出非对角与对角两支闭式解，把单频算力降为 $O(TM^2+M^3)$、全程零求逆（收敛对照见[E08-27](#e08-27)）：

$$\begin{aligned}
v_{cp}&=\begin{cases}
\dfrac{\sum_{\ell=1}^{T} r_c[\ell]^{-1}\,y_c[k,\ell]\,y_p^*[k,\ell]}
  {\sum_{\ell=1}^{T} r_c[\ell]^{-1}\,|y_p[k,\ell]|^2},& c\ne p,\\
1-\left(\dfrac{1}{T}\sum_{\ell=1}^{T}
  \dfrac{|y_p[k,\ell]|^2}{r_p[\ell]}\right)^{-1/2},& c=p,
\end{cases}\\
\mathbf W[k]&\leftarrow\mathbf W[k]-\vec v_p\vec w_p^H[k],\qquad
\vec y[k,\ell]\leftarrow\vec y[k,\ell]-\vec v_p\,y_p[k,\ell].
\end{aligned}\tag{8-8}$$

与 IP 相比，ISS 的每轮下降幅度在通道数 $M=2$ 时与 IP 接近，而在 $M\ge 4$ 时不仅免去高维病态求逆、大幅加速，还能无缝兼容超定阵列更新。

#### ILRMA：音色拉链与中学“对勾函数”开方直觉

如果男声 A 与女声 B 在相同秒数齐声开口、齐声停顿，AuxIVA 的包络绳就会失灵。**ILRMA（[Kitamura 等，2016](https://doi.org/10.1109/TASLP.2016.2577880)）**改用第二把锁——**低秩 NMF 音色拉链**：把第 $c$ 人的功率谱拆成 $R$ 张非负音色模板 $\mathbf T_c\in\mathbb R_+^{F\times R}$ 与时间激活 $\mathbf H_c\in\mathbb R_+^{R\times T}$ 的乘积（手算见[E08-08](#e08-08)）：

$$\lambda_c[k,\ell]=\sum_{r=1}^{R} T_{c,kr}H_{c,r\ell}.\tag{8-9}$$

同一人的全部频点 $k$ 共用同一条时间激活 $H_{c,r\ell}$，就像拉链一样把基频与各次泛音牢牢拉合。假设 $y_c[k,\ell]\sim\mathcal{CN}(0,\lambda_c[k,\ell])$，得 ILRMA 全局负对数似然目标：

$$J_{\mathrm{ILRMA}}=\sum_{c,k,\ell}\Bigl(
\frac{|y_c[k,\ell]|^2}{\lambda_c[k,\ell]}+\ln\lambda_c[k,\ell]\Bigr)
-2T\sum_{k=0}^{F-1}\ln\lvert\det\mathbf W[k]\rvert.\tag{8-10}$$

固定 $\lambda_c[k,\ell]$ 时直接复用 IP/ISS 更新 $\mathbf W[k]$（把 $1/r_c[\ell]$ 换成 $1/\lambda_c[k,\ell]$）；固定 $\mathbf W[k]$ 时等价于最小化具备**尺度不变性**（让弱高频清辅音和强低频元音平权）的 Itakura–Saito（IS）散度。记输出功率谱 $\mathbf P_c$ 与预测谱 $\mathbf\Lambda_c=\mathbf T_c\mathbf H_c$，执行时先更新 $\mathbf T_c$、刷新 $\mathbf\Lambda_c$ 再更新 $\mathbf H_c$（手算见[E08-13](#e08-13)）：

$$\begin{aligned}
\mathbf U_c&=\mathbf P_c\oslash\mathbf\Lambda_c^2,\qquad
\mathbf D_c=\mathbf 1\oslash\mathbf\Lambda_c,\\
\mathbf T_c&\leftarrow\mathbf T_c\odot
\sqrt{(\mathbf U_c\mathbf H_c^\top)\oslash(\mathbf D_c\mathbf H_c^\top)},\\
\mathbf H_c&\leftarrow\mathbf H_c\odot
\sqrt{(\mathbf T_c^\top\mathbf U_c)\oslash(\mathbf T_c^\top\mathbf D_c)}.
\end{aligned}\tag{8-11}$$

**为什么乘性更新外面偏偏套了一层平方根号 $\sqrt{\cdot}$？——中学“对勾函数”直觉！**
IS 散度由凸倒数项 $P/\lambda$ 与凹对数项 $\ln\lambda$ 拉锯而成：用 Jensen 不等式拆分 $1/\sum_r T_{kr}H_{r\ell}$、用一阶切线上界拆开 $\ln\lambda$，关于单个元素 $x=T_{kr}>0$ 的辅助上界立刻化为中学数学最熟悉的**对勾函数**

$$g(x)=\frac{c_1}{x}+c_2 x,\qquad c_1=(T_{kr}^{\mathrm{old}})^2[\mathbf U\mathbf H^\top]_{kr},\quad c_2=[\mathbf D\mathbf H^\top]_{kr}.$$

由基本均值不等式 $\frac{c_1}{x}+c_2 x\ge 2\sqrt{c_1 c_2}$，当且仅当两项打平 $\frac{c_1}{x}=c_2 x$ 即 **$x^\star=\sqrt{c_1/c_2}=T_{kr}^{\mathrm{old}}\sqrt{[\mathbf U\mathbf H^\top]_{kr}/[\mathbf D\mathbf H^\top]_{kr}}$** 时直达唯一谷底！这正是那层平方根号的全部秘密（实现时元素须严格正初始化并设功率地板，防零锁死）。

##### ILRMA 对非平稳人声的局限与统一交替优化伪代码

为什么 ILRMA 在乐器分离和清晰双人对话上远胜 AuxIVA，却在复杂非平稳人声与强混响中碰到天花板？核心原因有两条：一是语音的基频与共振峰随音节快速滑移，谱基秩 $R$ 设得过小（如 $R=1$）会欠拟合复杂音色，设得过大（如 $R\ge 20$）又会让各频点独立拟合、削弱跨频拉链约束（语音经验值通常取 $R=2$）；二是每轮交替后若不沿全频全时轴 `(F, T)` 同步重标定 $\vec w_c[k], Y_c[k,\ell], \mathbf T_c$ 的功率尺度，数值容易发生浮点上下溢。

下图统一概括了 AuxIVA、ILRMA 与 FastMNMF2 的交替优化张量流：

```text
多麦 STFT X: [F, M, T]
  |
  v
[初始化] 空间矩阵 W[k] 或 Q[k] = I_M; NMF T:(K,F,R), H:(K,R,T), g:(K,M)
  |
  +---------------------------------------------------------------+
  v                                                               |
[谱模型更新]                                                      |
  - AuxIVA:    全带包络 r_c[l] = sqrt(sum_k |Y_c[k,l]|^2)          |
  - ILRMA / FastMNMF2: IS-NMF 乘性更新 T_c -> 刷 Lambda -> 更 H_c  |
  |                                                               |
  v                                                               |
[空间模型更新]                                                    |
  - AuxIVA / ILRMA: IP 或零求逆 ISS 逐源更新 W[k] 与 Y[k,l]        |
  - OverIVA:        仅更前 K 行 W_tar, 闭式刷新正交背景块 J[k]     |
  - FastMNMF2:      IS 乘性更全频共享 g_c + IP 更新对角化阵 Q[k]   |
  |                                                               |
  v                                                               |
[跨全频尺度重标定 (防浮点上下溢)] -> 同步缩放 W/Q, Y, T, g         |
  |                                                               |
  +--- 未达 iter 或收敛门限 --------------------------------------+
  | 已收敛
  v
[尺度恢复输出] AuxIVA/ILRMA: 正则 MDP 回投 | FastMNMF2: 联合对角 MWF
```

下面给出可直接运行的 **ILRMA + 零求逆 ISS + 全轴尺度重标定 + 正则 MDP 回投** 核心伪代码：

```python
def ilrma_iss_separate(X, n_basis=2, n_iter=40, ref_mic=0, eps=1e-10, seed=2026):
    """正定确定混合 (M=K): 输入 X 为 complex128 (F, M, T), 返回参考麦源图像 (F, M, T)"""
    rng = np.random.default_rng(seed)
    F, M, T = X.shape
    Y = X.copy()                                         # 初始 W = I_M => Y = X
    W = np.broadcast_to(np.eye(M, dtype=np.complex128), (F, M, M)).copy()
    T_nmf = rng.uniform(0.1, 1.0, size=(M, F, n_basis))
    H_nmf = rng.uniform(0.1, 1.0, size=(M, n_basis, T))
    Lambda = np.maximum(np.einsum("mfr,mrt->mft", T_nmf, H_nmf), eps)

    for _ in range(n_iter):
        P_y = np.maximum(np.abs(Y.transpose(1, 0, 2)) ** 2, eps)
        # 1) IS-NMF 乘性更新: 先更新 T, 立刻刷新 Lambda, 再更新 H
        inv_L = 1.0 / Lambda
        T_nmf *= np.sqrt(np.einsum("mft,mrt->mfr", P_y * inv_L * inv_L, H_nmf) /
                         np.maximum(np.einsum("mft,mrt->mfr", inv_L, H_nmf), eps))
        Lambda = np.maximum(np.einsum("mfr,mrt->mft", T_nmf, H_nmf), eps)
        inv_L = 1.0 / Lambda
        H_nmf *= np.sqrt(np.einsum("mft,mfr->mrt", P_y * inv_L * inv_L, T_nmf) /
                         np.maximum(np.einsum("mft,mfr->mrt", inv_L, T_nmf), eps))
        Lambda = np.maximum(np.einsum("mfr,mrt->mft", T_nmf, H_nmf), eps)

        # 2) ISS 零求逆空间更新 (逐基底源 p = 0..M-1)
        w_aux = 1.0 / Lambda
        for p in range(M):
            Yp = Y[:, p, :]
            denom = np.maximum(np.einsum("mft,ft->mf", w_aux, np.abs(Yp) ** 2), eps)
            numer = np.einsum("mft,fmt,ft->mf", w_aux, Y, np.conj(Yp))
            v = numer / denom
            v[p, :] = 1.0 - 1.0 / np.sqrt(np.maximum(denom[p, :] / T, eps))
            Y -= v.T[:, :, None] * Yp[:, None, :]
            W -= v.T[:, :, None] * W[:, p : p + 1, :]

        # 3) 跨全频全时轴 (F, T) 正确重标定, 防浮点上下溢且保持目标不变
        scales = np.sqrt(np.maximum(np.mean(np.abs(Y) ** 2, axis=(0, 2)), eps))
        Y /= scales[None, :, None]
        W /= scales[None, :, None]
        T_nmf /= (scales ** 2)[:, None, None]
        Lambda /= (scales ** 2)[:, None, None]

    # 4) 最小失真原理 (MDP) 回投参考麦 + Tikhonov 正则防奇异频点尖峰
    Y_out = np.zeros_like(Y)
    for k in range(F):
        W_inv = np.linalg.solve(W[k] + 1e-10 * np.eye(M), np.eye(M))
        Y_out[k] = W_inv[ref_mic, :][:, None] * Y[k]
    return Y_out
```

#### 欠定与超定拓展：MNMF、FastMNMF2、OverIVA 与 TRINICON [★★ 进阶选读]

遇到**欠定混合（$K>M$）**或强混响非秩一源时，方阵解混不再适用。**满秩 MNMF（[Sawada 等，2013](https://doi.org/10.1109/TASL.2013.2239990)）**直接对每路源图像 $\vec c_c[k,\ell]\sim\mathcal{CN}(\vec 0,\lambda_c[k,\ell]\mathbf G_c[k])$ 建模，总协方差 $\mathbf R[k,\ell]=\sum_{c=1}^K\lambda_c[k,\ell]\mathbf G_c[k]$，收敛后按多通道维纳滤波（MWF）按空间协方差占比“切蛋糕”重构（单源可辨识边界见[E08-14](#e08-14)）：

$$\begin{aligned}
J_{\mathrm{MNMF}}&=\sum_{k,\ell}\Bigl(\ln\det\mathbf R[k,\ell]
+\vec x^H[k,\ell]\mathbf R[k,\ell]^{-1}\vec x[k,\ell]\Bigr),
\end{aligned}\tag{8-12}$$

$$\hat{\vec c}_c[k,\ell]=\mathbf R_c[k,\ell]\mathbf R[k,\ell]^{-1}\vec x[k,\ell].\tag{8-13}$$

满秩 MNMF 每格都要 $O(M^3)$ 求逆。**FastMNMF / FastMNMF2（[Sekiguchi 等，2020](https://doi.org/10.1109/TASLP.2020.3019181)）**假设同一频点全部 $\mathbf G_c[k]$ 可被共享可逆矩阵 $\mathbf Q[k]$ 同时合同对角化，把稠密求逆化为标量除法，复杂度降至 $O(M^2)$，16 麦算力下降约 $54\times$（见图 152；三阵边界见[E08-18](#e08-18)，雅可比项见[E08-19](#e08-19)）：

$$\begin{aligned}
\mathbf Q[k]\mathbf G_c[k]\mathbf Q^H[k]&=\operatorname{diag}(\vec g_c[k]),\qquad
\tilde{\vec x}[k,\ell]=\mathbf Q[k]\vec x[k,\ell],\\
d_m[k,\ell]&=\sum_{c=1}^{K}\lambda_c[k,\ell]\,g_{c,m}[k],
\end{aligned}\tag{8-14}$$

$$J_{\mathrm{FastMNMF}}=\sum_{k,\ell,m}\left(\frac{|\tilde x_m[k,\ell]|^2}{d_m[k,\ell]}+\ln d_m[k,\ell]\right)
-2T\sum_{k=0}^{F-1}\ln\lvert\det\mathbf Q[k]\rvert.\tag{8-15}$$

![图152：从满秩 MNMF 到 FastMNMF 的共享联合对角化结构降维与阵元规模算力对比](../figures/fig152_fastmnmf_joint_diag.png)

读图 152：图 152(a) 展示共享 $\mathbf Q[k]$ 如何将稠密空间矩阵压成对角权重向量 $\vec g_c[k]$；图 152(b) 对比 $3$ 源随阵元数增长的算力曲线，$8$ 麦降 $25\times$、$16$ 麦降 $54\times$。

##### FastMNMF2 全频共享空间权重与欠定维纳重构

初代 FastMNMF 的对角权重 $\vec g_c[k]$ 逐频独立，跨频排列只靠 NMF 激活弱耦合。**FastMNMF2** 进一步将空间权重设为**全频共享非负向量** $\tilde{\vec g}_c\in\mathbb R_+^M$（令 $d_m[k,\ell]=\sum_{c=1}^K \lambda_c[k,\ell]\tilde g_{c,m}$），用同一条跨频空间通道分布把每个说话人的所有频带钉在一起，同时直接求解欠定（$K>M$）与强混响满秩混合：

$$\tilde g_{c,m}\leftarrow \tilde g_{c,m}\sqrt{\frac{\sum_{k,\ell}\lambda_c[k,\ell]\,|\tilde x_m[k,\ell]|^2\,d_m^{-2}[k,\ell]}{\sum_{k,\ell}\lambda_c[k,\ell]\,d_m^{-1}[k,\ell]}},$$

$$\hat{\vec s}_c[k,\ell]=\mathbf Q^{-1}[k]\operatorname{diag}\!\left(\frac{\lambda_c[k,\ell]\,\tilde{\vec g}_c}{\vec d[k,\ell]}\right)\mathbf Q[k]\vec x[k,\ell].$$

每轮交替更新 $\tilde{\vec g}_c$、$\mathbf T_c$、$\mathbf H_c$ 与共享对角化矩阵 $\mathbf Q[k]$（按 IP 逐行更新，使用加权协方差 $\mathbf V_m[k]=\frac{1}{T}\sum_\ell \vec x[k,\ell]\vec x^H[k,\ell]/d_m[k,\ell]$），并强制迹归一化 $\operatorname{tr}(\mathbf Q[k]\mathbf Q^H[k])=M$ 与 $\sum_m \tilde g_{c,m}=1$（把缩放因子同步吸收进 $\mathbf T_c$），即可稳定收敛。

而在**超定混合（$M>K$）**下，用 PCA 强截通道易把弱目标切入零空间（见[E08-23](#e08-23)）。**OverIVA（[Scheibler 与 Ono，2019](https://arxiv.org/html/1905.07880v2)）**保留全部 $M$ 通道，把解混阵拆为 $K\times M$ 目标块 $\mathbf W_{\mathrm{tar}}$ 与 $M_{\mathrm{bg}}\times M$ 时不变高斯背景块 $\mathbf U=[\mathbf J,\ -\mathbf I_{M_{\mathrm{bg}}}]$（$M_{\mathrm{bg}}=M-K$）。

记观测二阶矩 $\mathbf C=\frac{1}{T}\sum_\ell\vec x[k,\ell]\vec x^H[k,\ell]$，并将 $\mathbf C\mathbf W_{\mathrm{tar}}^H$ 按行分块为 $[\mathbf C_1^\top,\mathbf C_2^\top]^\top$（或等价将 $\mathbf W_{\mathrm{tar}}\mathbf C$ 按列分块为 $[\mathbf E_1,\mathbf E_2]$，其中 $\mathbf E_1\in\mathbb C^{K\times K}$）。由舒尔补消去背景协方差可知，最优背景块满足目标与背景二阶正交：

$$\mathbf W_{\mathrm{tar}}\mathbf C\mathbf U^H=\mathbf 0
\;\Longleftrightarrow\;
\mathbf J\mathbf C_1=\mathbf C_2.\tag{8-16}$$

其闭式解为 $\mathbf J[k]=\mathbf C_2\mathbf C_1^{-1}=\mathbf E_2^H(\mathbf E_1^H)^{-1}$（实现中对 $\mathbf E_1$ 施以列主元选通道或微小对角加载防病态）。每轮先拼装完整 $M\times M$ 矩阵 $[\mathbf W_{\mathrm{tar}};\ \mathbf U]$ 并仅对前 $K$ 个目标行执行 IP 更新，再刷新 $\mathbf J[k]$，既吃满全部 $M$ 支麦的空间抗噪自由度，又省去更新 $M-K$ 个背景行的无用功。

另一条支线 **TRINICON（三非卷积独立成分分析）** 跳出 STFT 窄带近似，把非高斯性、非平稳性与非白化（时间相关性）三大统计线索统一写进时域长抽头 FIR 块解混目标函数中，直接求解宽带卷积解混滤波器。它天然避开频域排列模糊，但在长混响下待估 FIR 抽头数庞大、收敛较慢且对走动说话人跟踪较重。MNMF / FastMNMF2、OverIVA 舒尔补详证与 TRINICON 的完整进阶推导归档于[去混响与盲分离进阶手册 §二](../deep-dives/separation-tracking-advanced.md#二盲源分离进阶overivafastmnmftrinicon-与-cacgmm-矩阵微扰)。

#### 回投影与尺度恢复

频域盲分离输出的每一路都带着任意逐频复缩放，直接逆 STFT 会产生严重金属罐失真。确定混合下的标准修复是**最小失真原理回投影（MDP / projection back，[Murata 等，2001](https://doi.org/10.1016/S0925-2312(00)00345-3)）**：令 $\hat{\mathbf A}[k]=(\mathbf W[k]+\varepsilon\mathbf I_M)^{-1}$（加微小 Tikhonov 正则防止接近奇异频点炸出尖峰），选参考麦 $r_0$ 逐路乘上对应元素还原源图像尺度（验证见[E08-04](#e08-04)、[E08-11](#e08-11)）：

$$\tilde Y_c[k,\ell]=\hat A_{r_0,c}[k]\,Y_c[k,\ell].\tag{8-17}$$

需注意：加和守恒 $\sum_c\tilde Y_c=X_{r_0}$ 是矩阵求逆恒等式，不代表分离成功；参考麦若落在某源声学零点上，应换选能稳定拾取该源的参考通道。

![图237：AuxIVA、ILRMA 与 FastMNMF2 空间联合对角化盲源分离迭代流程](../figures/fig237_auxiva_ilrma_fastmnmf2_flow.png)

图 237 横向对照三代经典统计盲分离的迭代闭环。AuxIVA 与 ILRMA 依次借助宽带包络和低秩 NMF 音色锁排列并经 MDP 回投，FastMNMF2 则以共享对角化矩阵 $\mathbf Q[k]$ 突破正定上限，用欠定多通道维纳滤波重构多源。

**经典统计 BSS 全族选型速查**：

| 经典算法 | 适用体制 | 排列锁定机制 | 单频算力 / 核心优势 | 主要失效边界 |
|---|---|---|---|---|
| **FD-ICA** | $K=M$ | 事后 DOA + 包络对齐 | 最简单、单频解耦 | 高频混叠与混响下排列易漏网串台 |
| **AuxIVA-IP / ISS** | $K=M$ | 宽带球形包络绳 $r_c[\ell]$ | 免训练快速；ISS 零求逆 $O(TM^2)$ | 说话人同步起停时包络失灵；假设静态源 |
| **ILRMA** | $K=M$ | 低秩 NMF 音色拉链（$R\approx 2$） | 收敛远快于 AuxIVA，音色更干净 | $R$ 过大破坏排列锁；非平稳人声与强混响受限 |
| **OverIVA** | $M>K$ | 目标 IVA + 正交背景子空间 | 保留全部 $M$ 麦压环境噪，免 PCA 切弱源 | 需先验目标数 $K$；对高度非平稳背景降效 |
| **FastMNMF2** | 任意（含 $K>M$） | 共享 $\mathbf Q[k]$ + 全频共享 $\tilde{\vec g}_c$ | 满秩 SCM 抗强混响，支持欠定，降速比高 | 3 源以上近似联合对角化存在模型失配 |
| **TRINICON** | 卷积宽带 | 时域长 FIR 天然无频带排列 | 统一非高斯/非平稳/非白化三大线索 | 抽头庞大、收敛重，难跟快速走动声源 |

以 $8\ \mathrm{kHz}$、$3\ \mathrm{s}$（$F=129,T=372$）为例，$2$ 麦 AuxIVA 仅需 $516$ 个复解混参数，在普通 CPU 上几百毫秒即可跑完。

<a name="sec-8-4"></a>

### 8.4 GSS：从 CGMM 到 cACGMM 的空间聚类与活动导引分离

纯盲分离在真实家庭聚餐（如 CHiME-5/6）与真实高重叠会议室（如 AliMeeting / NOTSOFAR-1）的强混响、频繁打断与设备杂音下仍容易跨频串槽。**导引源分离（Guided Source Separation，GSS，[Boeddeker 等，CHiME-5 2018](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)）**亮出图 209 的第三把排列锁——**外部说话人活动时间轴（日程表钉子）**——先用它盯死全频带簇编号，再由多麦空间方向聚类估出软掩码驱动 MVDR 波束。

先对照三车道流程图 37 鸟瞰整套 GSS 数据流，牢记“车道 2 定方向、车道 3 保功率”的分流线：

![图37：导引源分离（GSS）三车道数据流：活动导引、空间聚类与原始能量保真](../figures/fig37_gss_flow.png)

自上而下读懂图 37 的三条平行车道：

- **车道 1 · 外部活动导引（谁在何时说话）**：说话人日志标出每位说话人的活跃时间轴，并叠加一个恒活跃的背景噪声类，防止静音帧被强行分给说话人；
- **车道 2 · 空间方向聚类（分离目标与干扰掩码）**：同步多麦复谱（先经 WPE 去混响）按阵元长度做单位化，剥离音量只留波来向相位差，送入受车道 1 约束的 cACGMM 迭代输出目标与干扰/噪声后验软掩码；
- **车道 3 · 原始幅度保真与波束输出**：保留**不做单位化**的原始复谱副本，用车道 2 送下的软掩码加权统计真实功率空间协方差（SCM），最后求解 Souden-MVDR 权重并直接作用回原始未缩放多麦复谱输出干净目标语音。

<a name="sec-8-4-1"></a>

#### 8.4.1 从 CGMM 到 cACGMM：补齐单位球归一化的关键阶梯

为什么 GSS 要把复谱先除以模长再聚类，而不是直接对多麦复谱做高斯聚类？看清**从 CGMM 到 cACGMM** 的一级阶梯就彻底明白了：

1. **第一级：CGMM（复高斯混合模型，Complex Gaussian Mixture Model）**。最直观的想法是把未归一化多麦观测向量建模为时变功率加权的复高斯混合：$\vec Y[k,\ell]\mid j \sim \mathcal{CN}(\vec 0,\ \phi_j[k,\ell]\mathbf R_j[k])$。但人类语音响度在帧间剧烈起伏（重读元音和轻擦音差几十分贝），导致同一方向的点在多维空间里被音量拉成一条从原点伸出去的**细长射线**。EM 迭代不仅要估空间协方差 $\mathbf R_j[k]$，还得逐格同步估未知标量功率 $\phi_j[k,\ell]$，参数耦合重、受响度异常点干扰大。
2. **关键一步：单位球归一化**。把非静默点（$\|\vec Y[k,\ell]\|_2>\varepsilon_E$）全部除以自身二范数，径向压实到复单位球壳上：$\vec z[k,\ell]=\vec Y[k,\ell]/\|\vec Y[k,\ell]\|_2$。
3. **第二级：cACGMM（复角中心高斯混合模型，[Ito 等，EUSIPCO 2016](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2016/papers/1570256519.pdf)）**。剥离幅度起伏后，单源向量 $\vec Y=s\vec a$ 化为 $\vec z=e^{\mathrm{j}\angle s}\frac{\vec a}{\|\vec a\|_2}$：消掉的只是每帧跳变的响度 $|s|$ 与全局相位，各麦之间的**相对相位差指纹**毫发无损！原本被拉成长射线的点立刻收拢成单位球壳上紧致的纯方向聚团，彻底免疫音量波动。

![图210：从 CGMM 到 cACGMM：单位球归一化如何剥离音量只留空间方向](../figures/fig210_cgmm_vs_cacgmm_sphere.png)

图 210 直观展示了这一跨越：(a) CGMM 空间里音量起伏把两位说话人拉成两束从原点放射的长射线；(b) 经 $\vec z[k,\ell]=\vec Y[k,\ell]/\|\vec Y[k,\ell]\|_2$ 径向压实到单位球壳；(c) cACGMM 球壳上只剩两团紧致纯净的方向弧，聚类彻底免疫音量波动。

将复高斯密度按极坐标拆成径向模长 $r=\|\vec Y\|_2$ 与单位方向 $\vec z$，在 $2M$ 维实空间球壳体积元 $r^{2M-1}\,\mathrm{d}r$ 上将 $r$ 从 $0$ 积到 $\infty$。利用伽马积分 $\int_0^\infty r^{2M-1}e^{-r^2 q}\,\mathrm{d}r=\frac{(M-1)!}{2}q^{-M}$，推导得到 **cACG 方向概率密度**：

$$\begin{aligned}
q_j[k,\ell]&=\vec z^H[k,\ell]\mathbf B_j^{-1}[k]\vec z[k,\ell],\\
p\bigl(\vec z[k,\ell]\mid\mathbf B_j[k]\bigr)
&\propto\frac{\bigl(q_j[k,\ell]\bigr)^{-M}}{\det\mathbf B_j[k]},\qquad
\|\vec z[k,\ell]\|_2=1.
\end{aligned}\tag{8-18}$$

其中 $\mathbf B_j[k]\succ\mathbf 0$ 为第 $j$ 类方向簇的形状矩阵（满足尺度不变性，每轮归一 $\operatorname{tr}(\mathbf B_j)=M$ 纯为消歧、与声功率无关）。

引入说话人活动时间标注 $a_j[\ell]\in\{0,1\}$（外加恒活跃背景类 $a_0[\ell]\equiv 1$）：只要男声 A 有一两秒独白（女声 B 沉默，$a_2[\ell]=0$），活动标注就像钉子把这几秒内全部频点牢牢钉给“男声 A 簇”，彻底消除跨频置换。随后按图 37 车道 3 串联 **MIMO-WPE → 活动导引 cACGMM → 原始功率 SCM → Souden-MVDR** 完成分离。

<a name="sec-8-4-2"></a>

#### 8.4.2 活动约束下的 EM 迭代 [★★ 进阶选读]

在单位球面上同时找“每格归谁（掩码 $\gamma_j$）”和“每团长啥样（形状 $\mathbf B_j$）”，由 EM 交替打破循环：

- **E 步（活动门控责任概率）**：在有效点上按活跃类条件先验计算后验软掩码（全员静音帧由常驻背景类 $j=0$ 兜底保证分母非零）：

$$\begin{aligned}
\pi_{j,\ell}^{\mathrm{act}}
&=\frac{a_j[\ell]\pi_j}{\sum_{j'} a_{j'}[\ell]\pi_{j'}},\\
\gamma_j[k,\ell]&=\frac{a_j[\ell]\pi_j\,p_j(\vec z[k,\ell])}
{\sum_{j'} a_{j'}[\ell]\pi_{j'}\,p_{j'}(\vec z[k,\ell])}.
\end{aligned}\tag{8-19}$$

- **M 步（形状矩阵不动点更新）**：几何上，固定方向的说话人会把 $\mathbf B_j$ 拉成沿导向主轴的细长“橄榄球”，弥散噪声则接近圆滚滚的“足球”（$\approx\mathbf I_M$）。最小化加权负对数似然 $J_{\mathrm{cACG}}(\mathbf B)=\sum_\ell\gamma_\ell[\ln\det\mathbf B+M\ln(\vec z_\ell^H\mathbf B^{-1}\vec z_\ell)]$，经一阶矩阵微扰与 MM 切线上界证明导出不动点迭代（详证见[进阶手册](../deep-dives/separation-tracking-advanced.md#23-cacgmm-矩阵微扰mm-单调性与活动门控似然反例)，手算见[E08-09](#e08-09)）：

$$\begin{aligned}
q_\ell^{(r)}&=\vec z_\ell^H\bigl(\mathbf B^{(r)}\bigr)^{-1}\vec z_\ell,\\
\widetilde{\mathbf B}^{(r+1)}
&=\frac{M}{\sum_\ell\gamma_\ell}
\sum_\ell\frac{\gamma_\ell}{q_\ell^{(r)}}\vec z_\ell\vec z_\ell^H,\qquad
\mathbf B^{(r+1)}=M\frac{\widetilde{\mathbf B}^{(r+1)}}{\operatorname{tr}\widetilde{\mathbf B}^{(r+1)}}.
\end{aligned}\tag{8-20}$$

工程上须对 $\mathbf B$ 叠加向单位阵的微弱收缩正则防单方向秩亏塌缩。同时留意一项隐蔽边界：活动门控下的条件边缘对数似然为

$$\ell(\vec\pi,\mathbf B)
=\sum_\ell\ln\!\left(\sum_j a_j[\ell]\pi_j p_j(\vec z_\ell)\right)
-\sum_\ell\ln\!\left(\sum_j a_j[\ell]\pi_j\right).\tag{8-21}$$

因为后一项也依赖 $\pi_j$，直接套用无门控均值 $\pi_j\leftarrow\frac{1}{T}\sum_\ell\gamma_{j,\ell}$ 并不保证式(8-21)单调上升（三帧反例见[E08-12](#e08-12)）。

##### 工业 GSS 扩窗流程、安全 log-sum-exp E 步与可执行伪代码

在真实长会议（CHiME-6/8 与 NOTSOFAR-1）中落地 GSS 时，仅靠单个短话段（如 $1.5\ \mathrm{s}$）往往缺少独白帧，空间矩阵 $\mathbf B_j[k]$ 极易欠估计。标准工业流程对目标话段 $[t_s,t_e]$ 向左右各扩窗 $15\ \mathrm{s}$ 上下文，全链张量流如下：

```text
长会议多麦录音 + RTTM -> 截取 [t_s - 15s, t_e + 15s] 扩窗段
  |
  +-> [车道 1: MIMO-WPE] 去混响复谱 X_wpe: [F, M, T_ext]
  |        |                                      |
  |        v                                      | (保持未归一化副本!)
  |   [单位球归一化] Z = X_wpe / ||X_wpe||_2       |
  |        |                                      |
  |        v                                      |
  +-> [车道 2: 活动门控 cACGMM EM (20 轮)]        |
  |     * E 步: 先置非活跃 log_score = -inf,       |
  |             再在活跃类内执行 log-sum-exp!      |
  |     * M 步: 更新 B_j -> 厄米化 -> 迹归 M       |
  |             + 向 I_M 收缩 (样本 < M 回退 I_M)  |
  |        |                                      |
  |        v 后验软掩码 gamma_{j*}: [F, T_ext]    |
  +-> [车道 3: 未归一化 X_wpe 累加 R_tar, R_int] <-+
           |
           v
      [最大后验 SNR 自动选麦 r* + Souden-MVDR] -> 裁回原段 [t_s, t_e]
```

实现 E 步时有一处经典的**浮点下溢陷阱**：如果先在全类别上减去最大对数似然 $\max_i L_i$，再乘以二值活动掩码 $a_j[\ell]$，那么当某个**当前未说话的非活跃类**恰巧拥有极大对数似然时，所有活跃类减去这个极大值后会集体下溢为 `0.0`，引发 `0/0` 的 `NaN` 崩溃。正确做法是**先将所有非活跃类的对数得分置为 $-\infty$，再仅在活跃支持集上执行 `log-sum-exp`**：

$$L_j[k,\ell]=\begin{cases}
\ln\pi_j[k]-\ln\det\mathbf B_j[k]-M\ln\!\bigl(\vec z^H[k,\ell]\mathbf B_j^{-1}[k]\vec z[k,\ell]\bigr),& a_j[\ell]=1,\\
-\infty,& a_j[\ell]=0,
\end{cases}$$

$$\gamma_j[k,\ell]=\frac{\exp\!\bigl(L_j[k,\ell]-\max_i L_i[k,\ell]\bigr)}{\sum_i\exp\!\bigl(L_i[k,\ell]-\max_m L_m[k,\ell]\bigr)}.$$

下面给出完整的安全 cACGMM EM 纯 NumPy 伪代码（含有效非静音格筛查、低有效帧回退 $\mathbf I_M$ 与收缩正则）：

```python
def gss_cacgmm_em_safe(X_wpe, activity, n_iter=20, shrink=1e-3, eps=1e-10):
    """X_wpe: complex128 (F, M, T); activity: bool (K_all, T), 末类为常活跃噪声"""
    F, M, T = X_wpe.shape
    K_all = activity.shape[0]
    norms = np.maximum(np.sqrt(np.sum(np.abs(X_wpe) ** 2, axis=1, keepdims=True)), eps)
    Z = X_wpe / norms
    valid_tf = norms[:, 0, :] > 1e-6

    I_M = np.eye(M, dtype=np.complex128)
    B = np.broadcast_to(I_M, (F, K_all, M, M)).copy()
    pi_w = np.ones((F, K_all), dtype=np.float64) / K_all

    for _ in range(n_iter):
        # 1) 安全 E 步: 先把非活跃类得分设为 -inf, 再执行 log-sum-exp
        log_s = np.full((F, K_all, T), -np.inf, dtype=np.float64)
        for k in range(F):
            Zk = Z[k]
            for j in range(K_all):
                idx = np.where(activity[j])[0]
                if len(idx) == 0:
                    continue
                _, logdet = np.linalg.slogdet(B[k, j])
                BiZ = np.linalg.solve(B[k, j], Zk[:, idx])
                quad = np.maximum(np.real(np.sum(np.conj(Zk[:, idx]) * BiZ, axis=0)), eps)
                log_s[k, j, idx] = np.log(max(pi_w[k, j], eps)) - np.real(logdet) - M * np.log(quad)

        max_ls = np.max(log_s, axis=1, keepdims=True)
        max_ls = np.where(np.isfinite(max_ls), max_ls, 0.0)
        exp_ls = np.exp(log_s - max_ls)
        gamma = exp_ls / np.maximum(np.sum(exp_ls, axis=1, keepdims=True), eps)

        # 2) 安全 M 步: 不动点更新 + 厄米化 + 迹归一化 + 低样本回退 I_M
        for k in range(F):
            Zk = Z[k]
            for j in range(K_all):
                gw = gamma[k, j] * valid_tf[k]
                w_sum = float(np.sum(gw))
                pi_w[k, j] = max(w_sum / max(int(np.sum(valid_tf[k])), 1), 1e-4)
                if w_sum < M:
                    B[k, j] = I_M.copy()
                    continue
                BiZ = np.linalg.solve(B[k, j], Zk)
                quad = np.maximum(np.real(np.sum(np.conj(Zk) * BiZ, axis=0)), eps)
                wt = gw / quad
                B_new = (M / w_sum) * ((Zk * wt[None, :]) @ Zk.conj().T)
                B_new = 0.5 * (B_new + B_new.conj().T)
                B_new = (M / max(float(np.real(np.trace(B_new))), eps)) * B_new
                B[k, j] = (1.0 - shrink) * B_new + shrink * I_M
    return gamma
```

<a name="sec-8-4-3"></a>

#### 8.4.3 活动门控手算与错误标注反例

![图153：cACGMM 复单位球面方向聚类与 GSS 日志边界漏标串台反例](../figures/fig153_cacgmm_sphere_gss_error.png)

结合图 153 看清日志误差的破坏力：图 153(a) 呈现实测球面聚团；图 153(b) 揭示一旦女声 B 在 $3.0$～$4.2\ \mathrm{s}$ 被日志漏标（$a_B=0$），安全 E 步把她的对数得分硬置为 $-\infty$，导致该时段内目标后验 $\gamma_B\equiv 0$ 而干扰后验 $1-\gamma_B\equiv 1$——**真实目标人声不仅被踢出 $\hat{\mathbf R}_{\mathrm{tar}}$，反而被当成强干扰累加进 $\hat{\mathbf R}_{\mathrm{int}}$，最终被 MVDR 精准打上深零陷彻底切碎静音！** 工程上通常采取两项缓释策略：一是对 RTTM 话段首尾做 $\pm 0.25$～$1.0\ \mathrm{s}$ 的边界膨胀，二是在后半程迭代中为话段边界保留微弱软先验下限（但不宜彻底撤掉活动约束，以免回流强串话）。

**三帧漏标与误报手算**：按“说话人 1、说话人 2、背景”排序，设 $\vec\pi=[0.4,0.4,0.2]^\top$，三帧方向密度依次为 $[8,1,1],[1,8,1],[1,1,1]$（真值：人 1 独白、人 2 独白、全员静音）。标注准确时第 1 帧人 1 后验达 $3.2/3.4\approx 0.9412$、第 3 帧为 $0$；若第 1 帧漏标 $a_1=0$，即便方向密度高达 $8$ 后验仍被硬砍为 $0$；若第 3 帧静音误报 $a_1=1$，纯噪声帧竟获得 $2/3$ 的目标权重并污染目标协方差（复算脚本见[活动门控演示](../codes/chapters/ch08/gss_activity_error_demo.py)，日志 DER 体系见[第 15 章 §15.4](15_target-extraction-diarization.md#sec-15-4)）。

<a name="sec-8-4-4"></a>

#### 8.4.4 掩码协方差、波束权重与有效样本数

回到图 37 车道 3，用软掩码 $\gamma[k,\ell]$ 与**未归一化**的去混响复谱 $\vec Y[k,\ell]$ 统计目标（及非目标）空间协方差矩阵，并用 Kish 有效样本数监控是否仅靠极少数帧撑起矩阵（低权重地板对比见[E08-05](#e08-05)）：

$$\mathbf R_{\mathrm{tar}}[k]
=\frac{\sum_\ell\gamma[k,\ell]\,\vec Y[k,\ell]\vec Y^H[k,\ell]}
{\sum_\ell\gamma[k,\ell]+\varepsilon},\tag{8-22}$$

$$N_{\mathrm{eff}}[k]
=\frac{\bigl(\sum_\ell\gamma[k,\ell]\bigr)^2}
{\sum_\ell\gamma^2[k,\ell]}.\tag{8-23}$$

**二阶掩码 MVDR 手算**：取两快照 $\vec Y_1=[1,1]^\top,\vec Y_2=[1,-1]^\top$，目标掩码 $\gamma=[0.9,0.1]$、非目标 $1-\gamma=[0.1,0.9]$，代入式(8-22)得 $\mathbf R_{\mathrm{tar}}=[1,0.8;\ 0.8,1]$ 与 $\mathbf R_{\mathrm{int}}=[1,-0.8;\ -0.8,1]$。

主特征向量按麦 1 归一给出 RTF $\vec h_{\mathrm{rtf}}=[1,1]^\top$，算得 MVDR 权重 $\vec w=[0.5,0.5]^\top$，精准保留同相目标（$\vec w^H\vec Y_1=1$）并彻底置零反相干扰（$\vec w^H\vec Y_2=0$）。注意当掩码混入强各向异性干扰时，主特征向量会偏离真实 RTF 引发目标衰减。

<a name="sec-8-4-5"></a>

#### 8.4.5 可运行的 cACGMM—SCM—MVDR 受控链

仓内[GSS 教学核心模块](../codes/chapters/ch08/core/gss_teaching.py)与[GSS 演示脚本](../codes/chapters/ch08/examples/gss_teaching_demo.py)实现了纯 NumPy 的两麦 `cACGMM → 掩码 SCM → MVDR` 闭环（16 kHz、2 s 合成双源，目标区间 $[0.2,1.45)\ \mathrm{s}$）：

| 同一评分区间对比项 | 去均值 SI-SDR（$\mathrm{dB}$） | 管线行为说明 |
|---|---:|---|
| 参考麦 1 原始混合 | $1.28$ | 含反方向强干扰与传感器底噪 |
| 正确活动标注 GSS 输出 | **$13.76$** | 球面聚类锁方向 + MVDR 置零（净增 **`+12.48 dB`**） |
| 目标活动全部漏标输出 | $1.28$ | 门控置零后安全回退至参考麦 1 |

配套 5 段共增益导出的受控合成教学音频（播放前请先调低音量，清单见[GSS 音频清单](../codes/chapters/ch08/gss_audio/MANIFEST.json)）：
[第一路源](../codes/chapters/ch08/gss_audio/source_1.wav) ｜ [第二路源](../codes/chapters/ch08/gss_audio/source_2.wav) ｜ [混合双麦](../codes/chapters/ch08/gss_audio/mixture.wav) ｜ [正确活动输出](../codes/chapters/ch08/gss_audio/enhanced_correct.wav) ｜ [漏标输出](../codes/chapters/ch08/gss_audio/enhanced_missed.wav)（大规模会议 GPU 并行版见 [GPU-GSS](https://github.com/desh2608/gss)）。

![图238：引导源分离 GSS 三车道会议处理管线与漏检防护机制](../figures/fig238_gss_three_lane_meeting_flow.png)

图 238 梳理了长会议工业级 GSS 的三车道闭环：先扩窗 $\pm 15\ \mathrm{s}$ 做 MIMO-WPE 去混响，再分叉出单位球聚类与未归一化 Souden-MVDR 两条支路。图中同时标出日志漏标反灌干扰协方差引发自消的风险，以及扩窗和边界缓冲防护措施。

<a name="sec-8-5"></a>

### 8.5 分离指标与数据集口径

#### SI-SDR 几何正交直觉与 CI-SDR

传统波形 SNR 对纯音量缩放极其敏感（音量无损减半就会从 $+\infty$ 暴跌至 $+6.02\ \mathrm{dB}$）。**尺度不变信号失真比（SI-SDR，[Le Roux 等，ICASSP 2019](https://www.merl.com/publications/docs/TR2019-013.pdf)）**将去均值估计 $\hat{\vec s}$ 向参考 $\vec s$ 做一维欧氏正交投影，把平行分量定为有效目标 $\vec s_{\mathrm{tar}}=\alpha\vec s$、垂直残差定为失真，几何上恰好等于向量夹角余切的平方对数 $10\log_{10}(\cot^2\phi)$：

$$\begin{aligned}
\alpha&=\frac{\langle\hat{\vec s},\vec s\rangle}{\|\vec s\|_2^2},\qquad
\vec s_{\mathrm{tar}}=\alpha\vec s,\\
\mathrm{SI\text{-}SDR}&=10\log_{10}
\frac{\|\vec s_{\mathrm{tar}}\|_2^2}
{\|\hat{\vec s}-\vec s_{\mathrm{tar}}\|_2^2}.
\end{aligned}\tag{8-24}$$

![图154：尺度不变信噪比（SI-SDR）的正交投影几何、增益鲁棒性与静音段退化警示](../figures/fig154_sisdr_orthogonal_projection.png)

结合图 154 牢记 SI-SDR 的两处盲区：一是**极性不变陷阱**——整段反相 $\hat{\vec s}=-\vec s$ 照样拿 $+\infty\ \mathrm{dB}$，会漏掉 CSS 拼接咔哒声；二是**时移与线性滤波敏感**——哪怕仅移位 $1$ 个采样点也会大跌分（见[E08-01](#e08-01)），且静音段参考归零无定义。关于 SI-SDR 与语音质量 PESQ、可懂度 STOI 及下游识别 WER 的完整端到端评测体系、报告口径与跨模块对齐规范，统一归口于[第 10 章 §10.5 评测体系总站](10_engineering-practice.md#sec-10-5)；对比分离算法时，应在同一脚本、同一参考通道与同一输入基线下汇报提升量 SI-SDRi。

为允许良性短时移与线性均衡，**卷积不变信号失真比（CI-SDR，[Boeddeker 等，ICASSP 2021](https://doi.org/10.1109/ICASSP39728.2021.9414661)）**将标量投影扩展为 $L$ 抽头因果卷积矩阵 $\mathbf T_L(\vec s)\in\mathbb R^{(N_s+L-1)\times L}$ 的子空间投影（$L=1$ 时精确退化回 SI-SDR；尾部过拟合边界见[E08-25](#e08-25)）：

$$\begin{aligned}
\hat{\vec h}_\star&=\arg\min_{\vec h\in\mathbb R^L}
\|\hat{\vec s}_{\mathrm{pad}}-\mathbf T_L(\vec s)\vec h\|_2^2,\qquad
\vec s_{\mathrm{tar}}=\mathbf T_L(\vec s)\hat{\vec h}_\star,\\
\mathrm{CI\text{-}SDR}&=10\log_{10}
\frac{\|\vec s_{\mathrm{tar}}\|_2^2}
{\|\hat{\vec s}_{\mathrm{pad}}-\vec s_{\mathrm{tar}}\|_2^2}.
\end{aligned}\tag{8-25}$$

#### 主流公开数据集定位速查

跨数据集不宜直接横向攀比分贝，横向对比模型还需严防三类常见口径混用：不混比有无动态混音（DM）成绩、不混比 `mix_clean` 与含噪 `mix_both` 成绩、不混比消声干声与混响直达声参考。下表汇总现代分离与会议 CSS 十大主流基准：

| 数据集 | 阵列与采样率 | 首要评测任务与关键口径 |
|---|---|---|
| **WSJ0-2mix / 3mix** | 单麦，$8/16\ \mathrm{kHz}$ | 无噪无混响纯净重叠沙盒，经典起步基准（[Hershey 等，2016](https://www.merl.com/publications/TR2016-003)） |
| **WHAMR!** | $1/2$ 麦，$8/16\ \mathrm{kHz}$ | 含真实餐厅噪与三档混响（$T_{60}\le 1.0\ \mathrm{s}$），须标明干声或混响参考（[WHAMR! 论文](https://doi.org/10.1109/ICASSP40776.2020.9053327)） |
| **LibriMix / SparseLibriMix** | 单麦，$8/16\ \mathrm{kHz}$ | 基于 LibriSpeech + WHAM! 完全开源；Sparse 版覆盖 `0%–100%` 六档稀疏重叠（[LibriMix](https://arxiv.org/abs/2005.11262)） |
| **SMS-WSJ** | $6$ 麦圆阵，$8/16\ \mathrm{kHz}$ | 空间化多麦混响双人分离核心仿真基准（$T_{60}\in[0.2,0.5]\ \mathrm{s}$），评 SI-SDR / WER |
| **EchoSet** | 单麦，$16\ \mathrm{kHz}$ | 含物体遮挡与真实材质反射的 3D 物理混响分离集（随 [TIGER](https://arxiv.org/abs/2410.01469) 发布） |
| **REVERB** | $1/2/8$ 麦，$16\ \mathrm{kHz}$ | 远场单人去混响与 ASR，含仿真三档 $T_{60}$ 与真实会议室实录 |
| **CHiME-5 / 6** | $6\times 4$ 麦，$16\ \mathrm{kHz}$ | 真实家庭聚餐多人多麦识别，CHiME-6 重对齐时钟与丢帧（[官网](https://www.chimechallenge.org/challenges/chime5/overview)） |
| **LibriCSS** | $7$ 麦圆阵，$16\ \mathrm{kHz}$ | 真实会议室 $10\ \mathrm{h}$ 连续回放，覆盖 `0S/0L/10%–40%` 六档重叠（[论文](https://doi.org/10.1109/ICASSP40776.2020.9053426)） |
| **AMI / AliMeeting** | $8$ 麦圆阵，$16\ \mathrm{kHz}$ | 纯真实职场会议（英文 ~100 h / 中文 118.75 h，AliMeeting 平均重叠率 40%～42%），评 DER / cpCER |
| **NOTSOFAR-1** | $7$ 麦圆阵 + 单麦，$16\ \mathrm{kHz}$ | CHiME-8 Task 2 真实办公室短会议（~300 场 + 1000 h 真实 ATF 仿真），主指标 `tcpWER`（[论文](https://arxiv.org/abs/2401.08887)） |

![图303：NOTSOFAR-1 真实会议室 315 场多通道基准划分与 8 类桌面及房前阵列规格原表](../figures/fig303_paper_notsofar1_pipeline.png)

图 303 展示 NOTSOFAR-1 基准中 8 类桌面环形 7 麦与房前线阵的布置规格，以及 315 场真实会议的训练、开发与盲测集划分。原表引自 Vinnikov et al., *Interspeech* 2024, `arXiv:2401.08887`, Tables 1–2，按 CC BY 4.0 许可使用。

<a name="sec-8-6"></a>

### 8.6 深度语音分离、PIT 与连续语音分离（CSS）

单麦克风（$M=1$）或重度重叠场景突破了线性空间自由度的物理上限，必须借助深度神经网络从海量语音里学到的声学先验。本节分三大板块系统展开：① **判别式深度分离全景**，覆盖掩码天花板、uPIT 静音感知损失及 Conv-TasNet 到 TF-GridNet / TF-Locoformer / SPMamba / TIGER 的张量流与算力账本；② **生成式与物理引导多通道分离**，拆解 DiffSep、FlowSep、FLOSS 与 ArrayDPS / Uni-ArrayDPS；③ **长会议连续语音分离（CSS）与 Graph-PIT 图着色**。

#### 时频掩码的幅相天花板与多麦空间特征

语音在时频平面满足近似**时频不交叠假设（WDO）**，单麦 STFT 域最直观的分离是逐格乘上预测掩码：

$$\hat S_c[k,\ell]=M_c[k,\ell]\,X[k,\ell].\tag{8-26}$$

记混合复谱 $X=S_c+V_{\bar c}\ne 0$，五类理想监督掩码按幅相自由度递增如下：

| 掩码 | 理想公式 | 值域 | 复平面几何意义 |
|---|---|---|---|
| **IBM** | $\mathbb I(|S_c|^2>\tau|V_{\bar c}|^2)$ | $\{0,1\}$ | 硬开关：目标占优保留混合相量，否则清零 |
| **IRM** | $\bigl(|S_c|^2/(|S_c|^2+|V_{\bar c}|^2)\bigr)^{1/2}$ | $[0,1]$ | 沿混合射线软收缩，沿用原混合相位 |
| **IAM** | $|S_c|/|X|$ | $[0,\infty)$ | 伸缩至目标模长，相角仍锁死在 $\angle X$ |
| **PSM** | $\operatorname{Re}(S_c X^*)/|X|^2$ | $(-\infty,\infty)$ | 实数最小二乘最优解：向混合直线作正交投影 |
| **cIRM** | $S_c/X$ | $\mathbb C$ | 复平面全自由度：同时伸缩幅度与旋转相位 |

![图55：实数与复数掩码的幅相表示边界与稳态均方误差对比](../figures/fig55_mask_representation.png)

读图 55 一眼看破实掩码天花板（完整手算与 6 段音频见[E08-21](#e08-21)）：在 $500\ \mathrm{Hz}$ 目标与干扰反相相消导致混合缩水时，$[0,1]$ 有界实掩码封顶补不回；在 $1250\ \mathrm{Hz}$ 混合落在 $45^\circ$ 而目标在虚轴时，任何实数掩码都被钉死在 $45^\circ$ 垂足，唯有复掩码能旋转至零误差。

扩展到多麦网络时，除直接堆叠 $M$ 支麦实虚部（**Stacked RI**，$2M$ 通道）外，常用避免 $\pm\pi$ 跳变的单位圆**通道间相位差与声级差特征**（[Wang 等，2018](https://doi.org/10.1109/ICASSP.2018.8461639)）：

$$\begin{aligned}
\cos\mathrm{IPD}_{pq}[k,\ell]
&=\operatorname{Re}\!\left(\frac{X_p[k,\ell]X_q^*[k,\ell]}
  {|X_p[k,\ell]|\,|X_q[k,\ell]|}\right),\qquad
\sin\mathrm{IPD}_{pq}[k,\ell]
=\operatorname{Im}\!\left(\frac{X_p[k,\ell]X_q^*[k,\ell]}
  {|X_p[k,\ell]|\,|X_q[k,\ell]|}\right),\\
\mathrm{ILD}_{pq}[k,\ell]
&=20\log_{10}\frac{|X_p[k,\ell]|+\varepsilon}
  {|X_q[k,\ell]|+\varepsilon}.
\end{aligned}\tag{8-27}$$

#### 置换不变训练（PIT / uPIT）：破解监督训练的槽位模糊

到了监督训练神经网络这一步，§8.1 预告的**第二重置换歧义**立刻现身：假设网络有 $K=2$ 个输出头，它把男声 A 和女声 B 分得一尘不染，只是把 A 吐到了 2 号头、B 吐到了 1 号头。如果死板按固定下标算误差，网络反而会挨重罚，梯度被迫把两路声音糊成折中均值！

![图101：频域盲分离排列模糊与置换不变训练（PIT）](../figures/fig101_permutation_pit.png)

**置换不变训练（PIT，[Yu 等，2017](https://doi.org/10.1109/ICASSP.2017.7952154)；[Kolbæk 等，2017](https://doi.org/10.1109/TASLP.2017.2726762)）**的解法极其干脆（见图 101(b)）：前向计算损失时，枚举 $K$ 个输出槽与 $K$ 条参考之间的全部 $K!$ 种一一对应排列 $\pi\in\mathcal S_K$（人数多时用 $O(K^3)$ 匈牙利指派替代），只挑总损失最小的那套配对回传梯度：

$$\mathcal L_{\mathrm{PIT}}=\min_{\pi\in\mathcal S_K}
\sum_{c=1}^{K}\mathcal L\bigl(\hat s_c,\ s_{\pi(c)}\bigr).\tag{8-28}$$

**$2\times 2$ 手算**：若成对损失矩阵为 $\mathbf L=[0.4,3.1;\ 2.8,0.6]$，顺排总损 $0.4+0.6=1.0$、反排总损 $3.1+2.8=5.9$，顺排胜出，本步损失取 $1.0$。从优化几何看，几个函数取最小值构成开口朝下的非凸折线（如 $\min(x,-x)=-|x|$），并列交点处不具备凸次梯度性质；自动微分框架按胜出分支 $(\hat s_c,s_{\pi^\star(c)})$ 局部回传梯度即可。

工程上需用**整句级 uPIT** 取代早期逐帧 PIT：逐帧独立选排列会在停顿或能量接近处让两声道来回串人，uPIT 强制整句话共享同一排列 $\pi^\star$，迫使网络靠音色与空间连续性自始至终锁住同一说话人（块边界跨块翻转则交由下文 CSS 解决，见[E08-02](#e08-02)、[E08-06](#e08-06)）。

##### uPIT 目标缺席静音梯度爆炸与双态静音感知损失

固定 $C=3$ 个输出槽的模型在遇到仅 2 人或 1 人说话的会议片段时，必然有空槽对应的参考真值为全零 $\vec s_c=\vec 0$。若直接套用标准负 SI-SDR 损失，分子中投影范数 $\|\vec s_{\mathrm{tar}}\|_2^2$ 恒为零，梯度退化为 $\nabla_{\hat{\vec s}}\mathcal L\propto\hat{\vec s}/(\|\hat{\vec s}\|_2^2+\varepsilon)$：当模型把残余泄漏压到 $-60\ \mathrm{dB}$ 时，分母趋近 $\varepsilon$，梯度范数反而炸到上万倍，直接冲毁网络权重！

标准工程解法是**双态静音感知损失**：活跃槽（$\|\vec s_c\|_2^2 > 0$）继续用截断负 SI-SDR（如软截断至 $-30\ \mathrm{dB}$），缺席静音槽（$\|\vec s_c\|_2^2 = 0$）自动切换为以混合能量 $\|\vec x\|_2^2$ 为基底的温和压制目标（典型 $\tau=10^{-3}$ 对应 $-30\ \mathrm{dB}$ 地板）：

$$\mathcal L_{\mathrm{silent}}(\hat{\vec s},\vec x)
=10\log_{10}\!\left(\frac{\|\hat{\vec s}\|_2^2+\tau\|\vec x\|_2^2}{\|\vec x\|_2^2}\right),\qquad
\nabla_{\hat{\vec s}}\mathcal L_{\mathrm{silent}}
=\frac{20}{\ln 10}\,\frac{\hat{\vec s}}{\|\hat{\vec s}\|_2^2+\tau\|\vec x\|_2^2}.$$

当泄漏趋近零时，分母由 $\tau\|\vec x\|_2^2$ 稳稳托住，梯度平滑归零而不再爆棚。在终端运行仓内[微玩具 toy16（3 说话人 uPIT 与双态静音感知损失）](../micro_toys/toy16_upit_graph_pit.py)，可直观复现固定顺序崩分与静音梯度尖峰：

```bash
.venv/bin/python micro_toys/toy16_upit_graph_pit.py --verify                   # 验证 uPIT 与双态静音梯度平滑收敛
.venv/bin/python micro_toys/toy16_upit_graph_pit.py --break fixed_order        # 故障 1：关掉 PIT，顺序错位 SI-SDR 暴跌
.venv/bin/python micro_toys/toy16_upit_graph_pit.py --break naive_sisdr_silent # 故障 2：目标缺席用朴素 SI-SDR，静音梯度暴冲
```

#### 现代工业深度分离双主力：时域 Conv-TasNet vs 多通道时频 TF-GridNet

学术界近十年提出了几十种分离网络，先吃透最核心的**两大基石路线**——时域端到端经典 **Conv-TasNet** 与多通道时频主力 **TF-GridNet**——再沿两条演进支线看穿截至 2026 年的现代旗舰架构。

![图211：现代神经语音分离双主力：时域 Conv-TasNet vs 多通道时频 TF-GridNet](../figures/fig211_neural_separation_architectures.png)

对照图 211 上下两幅架构图，先拆懂两位基石主力的内部齿轮与分工：

**1. 时域端到端基石 · Conv-TasNet（图 211(a)，[Luo 与 Mesgarani，2019](https://doi.org/10.1109/TASLP.2019.2915167)）**

它彻底抛弃固定长窗 STFT，改用可学习的短一维编解码潜空间：

$$\vec h=E_\theta(\vec x),\qquad
\hat{\vec s}_c=D_\theta(\vec m_c\odot\vec h).\tag{8-29}$$

- **1D 编码器（极短 $2\ \mathrm{ms}$ 窗）**：用卷积核仅 $16$～$32$ 点的 1D 卷积直接把混合波形切进非负潜空间，彻底绕过 STFT 的相位重建限制，将理论编码延迟压到 $2\ \mathrm{ms}$ 级；
- **空洞膨胀 1D-TCN 掩码网**：堆叠空洞率按 $1,2,4,8,\dots$ 指数扩张的一维深度可分离卷积块，用很小的参数量撑出覆盖数秒语境的超长感受野，输出 $K$ 路掩码 $\vec m_c$；
- **逐元素相乘 + 1D 转置卷积解码器**：直接把掩蔽后的潜特征还原为各路分离波形，端到端用 uPIT + 负 SI-SDR 训练。
- **优势与短板**：近讲干声下极致轻快、超低延迟；流式需采用因果层归一化 `cLN` 与单侧因果填充，但 WSJ0-2mix 会从 `15.3 dB` 回落至约 `10.6 dB`。因缺少显式频率轴，它在真实远场强混响与多麦相位融合上易落后于时频网格网。

**2. 多通道时频基石 · TF-GridNet（图 211(b)，[Wang 等，2023](https://doi.org/10.1109/TASLP.2023.3304482)）**

真实远场会议室里，STFT 网格反而成了天然优势——谐波排列整齐、混响呈子带衰减、多麦相位差直接摊在复谱实虚部里。TF-GridNet 直接执行**复数谱映射（CSM）**而非受限掩蔽，在 STFT 网格上重复堆叠 $B=6$ 层三联交替模块：

- **输入层**：把 $M$ 支麦的 STFT 实部与虚部直接沿通道轴堆叠成 `[B, 2M, T, F]`（天然吃进全部跨麦相位差，无需手工挑阵元对）；
- **模块 1（帧内全带 BiLSTM）**：沿频率轴经 `Unfold(k=4, s=1)` 与 BiLSTM 扫描，把同一时刻的基音、各次谐波与跨麦相位差串成整体，从根源扼杀高低频串槽；
- **模块 2（子带时序 BiLSTM）**：沿时间轴逐频点扫描，追踪长时语音轨迹并压制子带混响长尾；
- **模块 3（全频跨帧自注意力）**：用点卷积把通道压至 $E=4$ 后展平为 `[B, T, E·F]` 做多头自注意力，借助独白帧把整句话的说话人身份牢牢锁死；
- **输出层**：由 `Deconv2d` 直接回归参考麦 $K$ 路干净目标复谱 `[B, 2K, T, F]` 经 iSTFT 还原波形，或接解析 MVDR 构成两阶段波束精修链路。

##### 时域演进与无 RNN 混合注意力：DPRNN、SepFormer、MossFormer2 与 SepReformer

为突破 Conv-TasNet 卷积感受野上限，时域路线沿四步演进（逐层张量流以 $8\ \mathrm{kHz},\ 4\ \mathrm{s}$ 单通道混合为例）：

```text
混合波形 x: [B, 1, 32000] -> Conv1d(k=16, s=8, N=256/512) -> W: [B, N, 3999]
  |
  +-> [DPRNN (~2.6M)]        切块 [B, 256, K, S] -> 块内/块间 BiLSTM 交替
  |
  +-> [SepFormer (~26.0M)]   切块 [B, 256, 250, 33] -> 2x(8块内+8块间MHSA)
  |
  +-> [MossFormer2 (55.7M)]  免切块 24 混合块 (GPU 全并行, 无 RNN 串行瓶颈):
  |     分支 A: 块内局部注意力(256) + O(L) 全局线性注意力 + SiLU 门控
  |     分支 B: 膨胀深度可分离 FSMN + GCU 门控循环 + DenseNet 跳连
  |
  +-> [SepReformer (ESSD)]   重型多尺度下采样编码 -> 浅中层早分离 C 路特征
                             -> 共享轻量解码器逐级上采样重建
  |
  v
逐元素掩蔽 W * M_c (或直接解码) -> ConvTranspose1d -> ŝ: [B, C, 32000]
```

- **DPRNN（[Luo 等，ICASSP 2020](https://arxiv.org/abs/1910.06379)）**与 **SepFormer（[Subakan 等，ICASSP 2021](https://arxiv.org/abs/2010.13154)）**：通过 50% 重叠分块把超长序列拆成块内局部与块间全局两级建模，再结合**动态混音（Dynamic Mixing，DM：训练时随机重抽说话人、语速扰动与增益叠加）**，单通道 WSJ0-2mix 从 `18.8 dB` 跃升至 `22.3–22.4 dB`（Adam，初始 `lr=1.5e-4`，梯度裁剪 `5.0`，`200 Epochs`）。
- **MossFormer2（[Zhao 等，ICASSP 2024](https://arxiv.org/abs/2312.11825)）**：免去显式双路径切块与 BiLSTM 串行瓶颈，用局部二次注意力加 $O(L)$ 全局线性注意力融合无 RNN 膨胀 FSMN 门控循环，在单张 V100 上即可训出 **WSJ0-2mix `24.1 dB`**、**WHAM! `18.1 dB`** 与 **Libri2Mix `21.7 dB`**，成为工业离线开源主力；流式化需将 FSMN 换因果卷积、线性注意力换因果前缀和。
- **SepReformer（[Shin 等，NeurIPS 2024](https://arxiv.org/abs/2405.11468)）**：采用非对称早分离共享解码器（ESSD），在多尺度编码下采样中尽早拆出各路特征，再用共享轻量解码器重建，将 WSJ0-2mix (+DM) 推至 **`25.1–25.4 dB`**。

![图278：Conv-TasNet 与 MossFormer2 混合注意力加循环门控架构对比](../figures/fig278_convtasnet_mossformer2_arch.png)

图 278 对照时域编解码基石 Conv-TasNet 与无 RNN 混合注意力主力 MossFormer2，呈现空洞 1D-TCN 到局部二次注意力、线性全局注意力与膨胀 FSMN 门控循环的演进。本图基于 Luo & Mesgarani 2019 `arXiv:1809.07454` 与 Zhao 等 2024 `arXiv:2312.11825` 独立重绘。

##### 多通道时频顶流与线性压缩：TF-GridNet、TF-Locoformer、SpatialNet、SPMamba 与 TIGER

面对远场混响和多麦阵列，时频网格架构展现出显著统治力。首先看 **Multi-Channel TF-GridNet** 的精确张量流与尺度保持训练目标：

```text
M 麦 STFT 实虚部 X: [B, 2M, T, F] -> Conv2d(3x3) + gLN -> Z: [B, D=48, T, F]
  |
  v 堆叠 B=6 个三路径块 (每块含残差):
    (1) 帧内全带(F): Unfold(k=4,s=1) -> [B*T, F', 4D] -> BiLSTM -> Deconv1d
    (2) 子带时序(T): Unfold(k=4,s=1) -> [B*F, T', 4D] -> BiLSTM -> Deconv1d
    (3) 跨帧注意(T): Pointwise Conv 压至 E=4 -> [B, T, E*F] -> 4头 MHSA
  |
  v Deconv2d(3x3, 48->2K) -> 复谱 Ŝ: [B, 2K, T, F] -> iSTFT -> ŝ: [B, K, L]
```

TF-GridNet 采用标志性的**混合归一化尺度保持损失（`Wav+Mag+MC`）**配 uPIT，既保留绝对物理电平又规避纯 SI-SDR 的静音奇异。官方 16 kHz 训练采用 `32 ms` 窗与 `8 ms` 移 `sqrt-Hann`，Adam 初始 `lr=1e-3`，梯度裁剪 `1.0`：

$$\mathcal L_{\mathrm{GridNet}}
=\min_{\pi\in\mathcal S_K}\frac{1}{K}\sum_{c=1}^{K}
\left(\frac{\|\hat{\vec s}_{\pi(c)}-\vec s_c\|_1}{\|\vec x\|_1}
+\frac{\bigl\||\hat{\mathbf S}_{\pi(c)}|-|\mathbf S_c|\bigr\|_1}{\||\mathbf X|\|_1}
+\frac{\|\operatorname{RI}(\hat{\mathbf S}_{\pi(c)})-\operatorname{RI}(\mathbf S_c)\|_1}{\|\operatorname{RI}(\mathbf X)\|_1}\right).$$

然而全带宽 TF-GridNet 参数达 `14M–16M`、算力高达 `300–450 GMACs/s`（多通道 4 s 输入复现 `14.7M / 462 G MACs`），且全句跨帧注意力显存按 $O(T^2)$ 增长。由此催生了三条关键演进支线：

1. **TF-Locoformer（[Saijo 等，IWAENC 2024](https://arxiv.org/abs/2408.03440)）**：彻底淘汰串行 BiLSTM，在频轴 `[B·T, F, D]` 与时轴 `[B·F, T, D]` 交替堆叠纯并行 **Macaron Conv-SwiGLU + RoPE 多头自注意力**，并以 `RMSGroupNorm` 保护跨通道能量比例；S/M/L 三档分别为 `5.0M`、`15.0M` 与 `22.5M`。Conv-SwiGLU（$K=4$，强混响 WHAMR! 增至 $K=8$）精准补回局部邻域偏置，RoPE 赋予谐波与长度外推性，在 WSJ0-2mix (+DM) 达 **`25.1 dB`**，在含噪强混响 WHAMR! 达 **`18.5 dB`**（全面超越单麦时域模型）。
2. **SpatialNet 与 OnlineSpatialNet（[Quan 与 Li，TASLP 2024](https://arxiv.org/abs/2307.16516)；[IEEE SPL 2024](https://arxiv.org/abs/2403.07675)）**：沿 `[B, F, T, 2M]` 交替运行逐帧跨带块（天然零前瞻因果，提取跨频相位斜率锁排列）与逐频窄带块（隐式空域协方差聚类）。离线 `SpatialNet-large`（`6.5M–7.3M`）在 6 麦 SMS-WSJ 斩获 **`25.1 dB` SI-SDR / `6.70%` WER**；流式 **`oSpatialNet-Mamba`**（仅 **`1.4M`**、`18.4 GFLOPs/s`）以因果选择性 SSM 替代窄带注意力，做到零未来前瞻（算法延迟仅 `32 ms` 窗长）、$O(1)$ 恒定隐状态内存，既在静止源保长程统计，又在移动说话人场景瞬时遗忘过期方位。
3. **选择性状态空间与亚百万端侧压缩（SPMamba / Mamba-TasNet & TIGER）**：
   - **SPMamba（[Li 等，2024](https://arxiv.org/abs/2404.02063)）**与 **Mamba-TasNet（[Jiang 等，2024](https://arxiv.org/abs/2403.18257)）**将 TF-GridNet 的 BiLSTM 或 SepFormer 的 Transformer 替换为双向选择性 SSM（$h_t=\bar{\mathbf A}_t h_{t-1}+\bar{\mathbf B}_t x_t$，算力从 $O(L^2)$ 降至 $O(L)$）。SPMamba 仅 **`6.1M`** 参数即在 WSJ0-2mix 拿 `22.5 dB` SI-SNRi。需注意：双向 Mamba 仍属离线架构，唯有将时间轴改为**单向因果 Mamba**，才能真正解锁每步 $O(1)$ 固定隐状态缓存的流式红利。
   - **TIGER（[Xu 等，ICLR 2025](https://arxiv.org/abs/2410.01469)）**直击 TF-GridNet 在高频数百线性频点上浪费算力的痛点：按人耳听觉低频密、高频疏的非线性频带切分压缩频轴，再交错堆叠多尺度选择卷积（MSA）与轻量全频帧注意力（$F^3A$）。TIGER 把参数量压到惊人的 **`0.76M–0.82M`**，每秒算力仅 **`7.65–10.57 GMACs`**（较 TF-GridNet 削减超 `94%` 参数与约 `95.3%` MACs），却在 Libri2Mix、LRS2-2Mix 与 3D 遮挡混响集 EchoSet 上追平重型网格网。

![图279：TF-Locoformer 局域卷积增强双轴 Transformer 与 TIGER 频带切分轻量架构](../figures/fig279_tflocoformer_and_tiger_arch.png)

图 279 并列拆解 TF-Locoformer 的 Conv-SwiGLU 加 RoPE 双轴并行块与 TIGER 的非线性频带切分轻量主干，并在右侧给出参数与算力帕累托实证。本图基于 Saijo 等 2024 `arXiv:2408.03440` 与 Xu 等 2025 `arXiv:2410.01469` 独立重绘。

下表汇总判别式旗舰架构的规模、延迟与实测榜单（所有成绩均按原论文严格口径列示）：

| 代表模型 | 域 / 通道 | 参数量 | 流式因果与状态缓存 | 权威实测成绩（SI-SDRi / SI-SDR） |
|---|---|---:|---|---|
| **Conv-TasNet** | 时域 / 单麦 | `~5.1M` | 因果 `cLN` + 环形缓存，`2 ms` 延迟 | WSJ0-2mix `15.3 dB`（+DM `15.6`；因果 `~10.6`） |
| **DPRNN** | 时域 / 单麦 | `~2.6M` | 块间受块长约束（`32–128 ms`） | WSJ0-2mix `18.8 dB` |
| **SepFormer** | 时域 / 单麦 | `~26.0M` | 原生离线，跨块 $O(L^2)$ | WSJ0-2mix `20.4 dB`（+DM **`22.3–22.4 dB`**） |
| **MossFormer2** | 时域 / 单麦 | `37.8M / 55.7M` | 离线并行；因果前缀和+因果 FSMN 可流式 | WSJ0-2mix **`24.1 dB`** / Libri2Mix `21.7` / WHAMR! `17.0` |
| **TF-GridNet** | 时频 / 单&多麦 | `14M–16M` | 离线；换单向 LSTM + 滑窗 KV 可流式 | WSJ0-2mix（无 DM）**`23.5 dB`**；6 麦 SMS-WSJ 两阶段 **`22.8 dB`** |
| **TF-Locoformer** | 时频 / 单&多麦 | `5.0M / 15.0M / 22.5M` | 离线；时轴换因果卷积+滑窗注意可流式 | WSJ0-2mix-L (+DM) **`25.1 dB`**；WHAMR!-M **`18.5 dB`**；Libri2Mix `22.1` |
| **SpatialNet / oSpatialNet** | 时频 / 多麦 | `1.4M–7.3M` | `oSpatialNet-Mamba` 零前瞻 `32 ms`，$O(1)$ 状态 | 6 麦 SMS-WSJ **`25.1 dB`**（WER `6.70%`）；流式移动源 `10.7 dB` |
| **SPMamba** | 时频 / 单麦 | `~6.1M` | 离线双向；单向 Mamba 享 $O(1)$ 隐状态 | WSJ0-2mix `22.5 dB` / WHAM! `17.4` / Libri2Mix `19.9` |
| **TIGER** | 子带时频 / 单麦 | **`0.76M–0.82M`** | `7.65–10.57 GMACs/s`（降 `~95.3%` 算力） | Libri2Mix / LRS2-2Mix / EchoSet 逼近或追平 TF-GridNet |

部署流式逐频—跨带骨干网前，可先按式(8-30)估算线性投影算力。记帧率 $R=f_s/H$、骨干 $B$ 层、频带数 $F$、每层 $K_{\mathrm{proj}}$ 次 $D\times D$ 投影（实算见[E08-26](#e08-26)，梅尔子带实测见 [Yang 等，Interspeech 2025](https://www.isca-archive.org/interspeech_2025/yang25k_interspeech.pdf)）：

$$\mathrm{MAC/s}=R\cdot B\cdot F\cdot K_{\mathrm{proj}}D^2,\qquad R=\frac{f_s}{H}.\tag{8-30}$$

面对未知动态人数，递归剥离路线（OR-PIT、RSAN）虽能按残余预算逐人剥离，但串行延迟与误差随人数累积；真实会议前端更常采用下文的**固定槽位连续语音分离（CSS）**与 **Graph-PIT**。

##### 生成式与物理引导多麦分离：DiffSep、FlowSep、FLOSS、ArrayDPS 与 Uni-ArrayDPS

判别式网络以均方误差或 SI-SDR 回归后验均值，在重度混响与极低信噪比下容易把丢失的高频清辅音“抹平发闷”。生成式模型改用扩散随机微分方程（SDE）或**条件流匹配（Flow Matching）**从噪声分布采样重建逼真语音细节：

- **DiffSep（[Scheibler 等，ICASSP 2023](https://arxiv.org/abs/2210.17327)）**：构建从单源分布渐进漂移至混合分布的正向 SDE，再借逆向分数采样拆出自然声学细节。
- **FlowSep（[Yuan 等，2024](https://arxiv.org/abs/2409.07614)）与 FLOSS（[Scheibler 等，2025](https://arxiv.org/abs/2505.16119)）**：采用直线最优传输路径 $\vec x_t=(1-t)\vec x_0+t\vec x_1$ 训练常速度场 $v_\theta(\vec x_t,t,\vec y)\approx\vec x_1-\vec x_0$，把几十步随机采样压成几步欧拉 ODE 积分；其中 FLOSS 为单通道混合 $\vec x$ 增广 $(K-1)$ 维辅助高斯噪声并用置换等变速度场演化，推理输出天然满足严格混合一致性 $\sum_{c=1}^K \hat{\vec s}_c\equiv\vec x$。读者可在终端运行[微玩具 toy18（条件流匹配与欧拉 ODE 采样）](../micro_toys/toy18_flow_matching_ode.py)直观体验直线流与弯曲路径的少步精度差异：

```bash
.venv/bin/python micro_toys/toy18_flow_matching_ode.py --verify                     # 验证直线流 1/5/20-NFE 欧拉采样收敛
.venv/bin/python micro_toys/toy18_flow_matching_ode.py --break reverse_sign         # 故障 1：积分反号发散
.venv/bin/python micro_toys/toy18_flow_matching_ode.py --break high_curvature_1step # 故障 2：高曲率路径单步严重漂移
```

不过，纯单通道生成式分离存在一项顽疾：**无物理约束的采样容易在语音重叠谷底发生说话人音色串台或音素幻觉**。**ArrayDPS（[Xu 等，ICML 2025](https://arxiv.org/abs/2505.05657)）**与零训练精修版本 **Uni-ArrayDPS（[Xu 等，2026](https://arxiv.org/abs/2603.24810)）**给出了优雅的物理破局——将**阵列无关的单通道纯净语音扩散先验**与**测试期多通道空间物理似然**彻底解耦：

```text
未知阵列多麦混合复谱 Y: [M, F, T] (+ Uni-ArrayDPS 可接任意判别前端初分离)
  |  (唯一预训练模型: 单通道纯净语音扩散得分模型 s_theta(X_tau, tau))
  v
反向扩散步 tau = T_diff .. 1:
  (1) Tweedie 先验去噪: 由噪声态 X_tau^(c) 预测各路纯净谱估计 X_hat_0^(c)
  (2) 在线空间更新 (M 步): 由 X_hat_0 与 Y 估混合阵 A[k] 及噪声阵 Phi_n[k]
      (Uni-ArrayDPS 直接以判别前端残差初始化 Phi_n[k], 零训练即插即用!)
  (3) 多通道混合似然梯度引导 (压制说话人串台!):
      grad log p(Y|X_tau) ~= -grad ||Y - sum_c A[k] X_hat_0^(c)||^2_Phi^-1
  (4) 融合先验与物理似然更新 X_{tau-1}^(c) -> 末步 iSTFT 输出高自然度波形
```

在反向采样每一步 $\tau$ 中，后验分数严格拆为语音自然度先验与多麦阵列空间物理约束两项之和：

$$\nabla_{\vec S_\tau}\log p(\vec S_\tau\mid\vec Y)
=\underbrace{\vec s_\theta(\vec S_\tau,\tau)}_{\text{单人语音扩散先验}}
+\underbrace{\zeta_\tau\,\nabla_{\vec S_\tau}\log p(\vec Y\mid\vec S_\tau)}_{\text{多麦空间混合似然引导}}.$$

![图280：ArrayDPS 与 Uni-ArrayDPS 零样本多麦扩散后验采样分离架构](../figures/fig280_arraydps_uniarraydps_arch.png)

图 280 展示 ArrayDPS 与 Uni-ArrayDPS 如何将单通道语音扩散先验与测试期多麦物理混合似然解耦，在反向扩散每步联合在线空间估计与似然梯度引导。本图基于 Xu 等 2025 `arXiv:2505.05657` 与 2026 `arXiv:2603.24810` 独立重绘。

由于似然项强制分离结果经空间传递矩阵叠加后逐频贴合真实多麦观测 $\vec Y$，生成采样不再盲目“脑补”成另一位说话人，而且一套单通道语音先验就能零样本泛化到任意麦克风数与几何排布。官方实测演示验证了两条互补定位：

- **ArrayDPS 零配对无监督盲分离（[官方 Demo](https://arraydps.github.io/ArrayDPSDemo/)）**：在 3 麦 SMS-WSJ 会议双人混合样本（`7.03 s`，$8\ \mathrm{kHz}$ 上采 $16\ \mathrm{kHz}$）上，经典 IVA 基线残留明显串话，而无监督 ArrayDPS 将节选听诊段 `g07_arraydps_demo_in.wav`（SRMR `15.96 dB`）分离为 `g07_arraydps_demo_out.wav`（SRMR `16.20 dB`）；其双路输出 RMS 达 `0.0146 / 0.0137`，贴近干净参考 `0.0148 / 0.0141`。
- **Uni-ArrayDPS 零训练判别后精修（[官方 Demo](https://xzwy.github.io/Uni-ArrayDPS/)）**：在多麦双人会议样本（`4.00 s`，$16\ \mathrm{kHz}$）上，直接接在强判别前端 SpatialNet 后做零训练扩散精修，抹除判别模型残留的金属闷糊感；精修后双路 RMS 为 `0.1182 / 0.0539`，紧贴干净参考 `0.1255 / 0.0566`，优于未精修 SpatialNet 的 `0.1198 / 0.0617`。

**生成式分离工程边界**：多步扩散后验采样（数十步 NFE 叠加每步似然反传梯度）离线计算开销显著高于判别式模型，不适用于超低延迟实时双向通话，现阶段最务实的定位是离线会议高保真精修、播客后期或搭配少步流匹配（FlowSep / FLOSS）加速落地。

#### 连续语音分离（CSS）：滑窗拼接与极性/增益校准

真实会议动辄数小时，活跃人数在 $0,1,2$ 间随时切换。**连续语音分离（CSS，[LibriCSS 论文 §2](https://arxiv.org/abs/2001.11482)）**把短句分离器改造成长流前端：用滑动窗口分段推理，把长录音分流进 $2$ 条（或 $3$ 条）无重叠输出轨，每条轨同一时刻至多保留一位说话人，如图 103 所示。

![图103：连续语音分离（CSS）滑窗与重叠区槽位拼接](../figures/fig103_css_window_stitching.png)

读图 103 掌握 CSS 四项落地协议：① 滑窗切“左历史 + 中有效输出 + 右前瞻”三段，只取高质量中段拼接；② 跨块**重叠区互相关配对**消除窗口间 A/B 互换；③ 校准极性与增益后做**互补交叉淡变**；④ 单人段防清擦音 `/s/` 误扔进副槽导致吞词尾，需结合重叠检测实施**单人旁路门控**（详见[E08-26](#e08-26)）。

记前块第 $i$ 槽与当前块第 $j$ 槽在重叠区的去均值向量为 $\vec u_i,\vec v_j$，先按绝对归一化互相关解出最优排列 $\hat\pi$：

$$\begin{aligned}
C_{ij}&=\frac{|\vec u_i^\top\vec v_j|}{\|\vec u_i\|_2\|\vec v_j\|_2},\\
\hat\pi&=\arg\max_{\pi\in\mathcal S_K}\frac{1}{K}\sum_{i=1}^{K}C_{i,\pi(i)}.
\end{aligned}\tag{8-31}$$

**注意：排列对齐之后，应立刻做极性与增益最小二乘校准！** 因为 SI-SDR 损失对正反相盲目，相邻块即使排对了人，也可能这块正号、下块反相，直接重叠相加就会在块边界炸出故障对照第 5 段那样的“咔哒”声或在过渡区过零断声！先统一去直流，再用重叠区前块 $\vec p_c$ 与当前块已配对路 $\vec c_{\hat\pi(c)}$ 拟合标量校准系数 $g_c$，最后做归一化重叠相加（完整手算与双窗音频见[E08-16](#e08-16)、[E08-24](#e08-24)）：

$$g_c=\frac{\vec c_{\hat\pi(c)}^\top\vec p_c}{\|\vec c_{\hat\pi(c)}\|_2^2},\qquad
\vec c_c^{\mathrm{cal}}=g_c\,\vec c_{\hat\pi(c)},\tag{8-32}$$

$$\hat s_c[n]=\frac{\sum_b w_b[n]\,y_{bc}[n]}{\sum_b w_b[n]}\qquad\Bigl(\sum_b w_b[n]>0\Bigr).\tag{8-33}$$

![图38：跨块槽位交换的重叠相关匹配与连续包络恢复](../figures/fig38_css_overlap.png)

![图71：槽位排列对齐后的极性与增益跳变校正及相对误差对比](../figures/fig71_css_polarity_gain.png)

对照图 38 与图 71 一目了然：图 38 展示不关联硬拼让 SI-SDR 从 $+20.00\ \mathrm{dB}$ 暴跌至 $-3.34\ \mathrm{dB}$，重叠配对后完美恢复；图 71 揭示排列对了但带 $-2$ 倍极性跳变时，未校正包络 $1-3r$ 在 $r=1/3$ 处精确过零断声，唯有经式(8-32)标量校准后主后两窗误差才双双归零。

##### 长会议 Conformer-CSS、Graph-PIT 图着色与工业实测榜单

传统 uPIT 要求整个训练片段内累计出现的总说话人数 $K\le C$（最多 2～3 人）。但一小时会议往往有 6～8 位参会者轮流插话，任意瞬间同时开口人数通常不超过 2～3 人。**Graph-PIT（[von Neumann 等，Interspeech 2021](https://arxiv.org/abs/2103.00560)）**用一个简洁的图论思想打破了人数上限：

把长片段内所有独立话语视作图顶点 $V$，凡时间存在重叠的两条话语之间连一条无向边 $E$，构成**重叠冲突图 $G=(V,E)$**。只要两条话语彼此不重叠，就可以安全地复用同一条输出轨 $c\in\{1,\dots,C\}$！训练时在所有合法图 $C$-着色分配 $\phi:V\to\{1,\dots,C\}$ 中挑选总损失最小的一组回传梯度：

$$\mathcal L_{\mathrm{Graph\text{-}PIT}}
=\min_{\phi\in\mathcal C_{\mathrm{valid}}(G)}\sum_{c=1}^{C}
\mathcal L\!\left(\hat{\vec s}_c,\;\sum_{u:\,\phi(u)=c}\vec s_u\right).$$

Graph-PIT 让 2～3 轨输出网络直接学会处理任意人数的长会议流。配合 **Conformer-CSS（[Chen 等，ICASSP 2021](https://arxiv.org/abs/2008.05773)）**与多通道掩码 MVDR，形成 CHiME-8 NOTSOFAR-1 等现代会议系统的工业闭环：

```text
长会议多麦连续流 [M=7, T_total] (任意人数, 动态进出)
  |
  v [Stage 1: 滑窗切分 (经典 2.4 s = 0.8 s 历史 + 0.8 s 输出 + 0.8 s 前瞻)]
    输入特征: 多麦 STFT + cos/sin IPD (或 TF-CorrNet 的 PHAT-beta 相关矩阵)
  |
  v [Stage 2: Conformer-CSS / TF-GridNet 分离骨干 + 掩码 MVDR]
    每窗输出 C=2/3 路无重叠说话人掩码 + 1 路噪声掩码 -> MVDR 输出 C 路子流
  |
  v [Stage 3: 重叠区配对 + 极性/增益校准 + 单人旁路 + 20 ms 交叉淡变]
    pi* = argmin_{pi in S_C} sum_c ||O_L^(n)[pi(c)] - O_R^(n-1)[c]||_1
  |
  v [Stage 4: CHiME-8 会议级联闭环]
    CSS 子流 -> 说话人日志/JDS -> 反向驱动多麦 GPU-GSS (左右扩 15 s)
            -> 领域微调 ASR (Whisper/Conformer) -> 带时间戳转写 (评 tcpWER)
```

![图239：uPIT、连续语音分离 CSS 滑窗拼接与 Graph-PIT 无上限说话人训练与推理流程](../figures/fig239_upit_css_graphpit_flow.png)

图 239 串联了长会议深度分离的训练与推理闭环。上排对比 uPIT 双态静音感知损失与 Graph-PIT 重叠冲突图着色，下排展示 2.4 s 滑窗、重叠区配对与极性增益校准的 CSS 连续拼接流程。

- **延迟演进账本**：经典滑窗 Conformer-CSS 因需 $0.8\ \mathrm{s}$ 右前瞻窗，算法延迟高达 **`800 ms–1.6 s`**；2025 年面向流式多通道会议的 **TF-CorrNet（[arXiv:2509.16481](https://arxiv.org/abs/2509.16481)）**（引入 $\mathrm{PHAT}\text{-}\beta$ 空间相关特征）、**TFACM（[arXiv:2505.13094](https://arxiv.org/abs/2505.13094)）**与因果 `oSpatialNet-Mamba` 已将多麦实时流式分离延迟压缩至 **`16–64 ms`** 级。
- **三大真实会议基准权威战绩与端到端选型表**：指标口径上，`ORC-WER` 评匿名分流，`cpWER / tcpWER` 评带说话人归属转写，`sa-WER` 评实名注册；统一定义见[第 10 章 §10.5](10_engineering-practice.md#sec-10-5) 与[第 15 章 §15.7](15_target-extraction-diarization.md#sec-15-7)。

| 会议基准 | 阵列与重叠特征 | 代表工业管线 | 权威实测指标 | 工程选型核心启示 |
|---|---|---|---|---|
| **LibriCSS** | $7$ 麦圆阵，真实室回放 `0S–OV40` | Conformer-CSS + MVDR / Graph-PIT / TF-CorrNet | `OV40` 重度重叠压至个位数 WER | 单人 `0S/0L` 段须配旁路门控，防清擦音拆分拉高 WER |
| **AliMeeting** | $8$ 麦圆阵，纯真实中文 `40%–42%` 重叠 | GPU-GSS（扩窗 15 s + WPE）+ 强多麦日志 | 8 麦远场较单麦 WER 降超 15 个百分点 | 中文高重叠会议中，日志精度直接决定 GSS 会否切词 |
| **NOTSOFAR-1**（CHiME-8） | $7$ 麦圆阵 vs 单麦，真实办公 4～8 人 | 官方基线（`dev-set-1`） | 单麦 `46.8%` → 7 麦 **`32.4%`** tcpWER | 多麦空间阵列仅基线即可直降 `14.4` 个百分点 |
| **NOTSOFAR-1**（CHiME-8） | 同上（`eval` 集） | 双赛道冠军 [USTC-NERCSLIP](https://arxiv.org/abs/2409.02041)（CSS + JDS + GSS + Whisper） | 单麦 `22.2%` / 7 麦 **`10.8%`** tcpWER | “CSS 拆重叠 → 日志定时间 → GPU-GSS 线性提纯 → 强 ASR”是离线会议最优闭环 |

**端到端分离选型决策树**：
- **无训练数据 / 需零域外音色失真**：正定选 **AuxIVA-ISS / ILRMA**；多麦少目标选 **OverIVA**；强混响或欠定选 **FastMNMF2**；已有可靠说话人日志选 **WPE + GPU-GSS**。
- **超低延迟实时端侧（$< 32\ \mathrm{ms}$）**：单麦超轻选 **TIGER（0.76M）** 或因果 **Conv-TasNet**；多麦选 **`oSpatialNet-Mamba`（1.4M, 32 ms）** 或 **TF-CorrNet / TFACM**。
- **离线会议极限精度与高保真母带**：单麦离线选 **TF-Locoformer / SepReformer / MossFormer2**；多麦离线选 **Multi-Channel TF-GridNet / SpatialNet**；多说话人长会议用 **Conformer-CSS（Graph-PIT）+ GPU-GSS** 级联；离线追求极致自然听感可后接 **Uni-ArrayDPS** 零训练扩散精修。

#### 混合一致性与 STFT 一致性 [★★ 进阶选读]

神经网直出复谱 $\widehat y_1,\dots,\widehat y_K$ 可能既不满足各路加和等于混合 $x$，又在 STFT 重叠帧上互相冲突。在正不确定度权重 $v_c>0$ 下，最小加权修正目标及其复拉格朗日闭式解即**混合一致性投影 $\mathcal P_{\mathrm{mix}}$**（[Wisdom 等，2019](https://arxiv.org/pdf/1811.08521)；手算见[E08-20](#e08-20)）：

$$\min_{\{y_c\}}\ \frac{1}{2}\sum_{c=1}^{K}\frac{|y_c-\widehat y_c|^2}{v_c}\quad
\text{s.t.}\quad \sum_{c=1}^{K}y_c=x,\tag{8-34}$$

$$y_c=\widehat y_c+\frac{v_c}{\sum_{j=1}^K v_j}\left(x-\sum_{j=1}^K\widehat y_j\right).\tag{8-35}$$

**STFT 一致性投影**则定义为先逆变换回时域再重新分析的线性幂等算子：

$$\mathcal P_{\mathcal S}(Y)=\mathcal S\bigl(\mathcal S^{-1}(Y)\bigr),\qquad Y=\mathcal P_{\mathcal S}(Y).\tag{8-36}$$

两算子串联须严格遵循**“先 $\mathcal P_{\mathrm{mix}}$、后 $\mathcal P_{\mathcal S}$”**：因 $\mathcal P_{\mathcal S}$ 线性且原始混合谱满足 $\mathcal P_{\mathcal S}(X)=X$，先做混合修正再做 STFT 投影能一次性同时满足两条一致性；反过来若后做时变权重的 $\mathcal P_{\mathrm{mix}}$，会重新撕裂重叠采样点（$6$ 点波形手算见[E08-22](#e08-22)）。

#### 条件目标提取预告：声纹与文本查询

当产品只想提取特定机主（**目标说话人提取 TSE**，如 [SpeakerBeam](https://doi.org/10.1109/JSTSP.2019.2922820) 注入声纹嵌入）或按自然语言提示词分离特定声音（**AudioSep**，[官方论文](https://doi.org/10.1109/TASLP.2024.3520017)借 CLAP 文本嵌入调制分离网）时，身份锚定天然消除了匿名多槽 PIT 歧义，完整条件提取与会议级联架构将在[第 15 章](15_target-extraction-diarization.md)系统展开。

<a name="sec-8-7"></a>

### 8.7 教学代码与源码复现

仓内[语音分离教学核心](../codes/chapters/ch08/core/separation.py)与[流式评测配套模块](../codes/chapters/ch08/core/separation_metrics_streaming.py)提供纯 NumPy 实现，覆盖 SI-SDR / CI-SDR、PIT、掩码 SCM 与两麦 MVDR 安全回退、活动门控及单人旁路。上线全链路防错六要点：① BSS 原始输出须先经带微小正则的 MDP 回投影；② ILRMA 每轮须沿全频全时轴 `(F, T)` 正确重标定；③ GSS 的 E 步须先置非活跃类为 $-\infty$ 再做 `log-sum-exp`，且统计 SCM 须用未归一化 `X_wpe`；④ uPIT 训练空槽须切至双态静音感知损失防梯度爆炸；⑤ CSS 滑窗须同步校准极性与增益并加单人旁路；⑥ 单路非线性后处理一律置于空间滤波之后。

[AuxIVA 参考复现脚本](../codes/chapters/ch08/examples/reproduce_auxiva_reference.py)调用 `ssspy` 在两组统计特性截然不同的双麦瞬时混合上直观验证了 §8.3 的可辨识条件（$30$ 轮 IP + 回投影）：

| 双麦瞬时混合测试输入 | 混合输入 SI-SDR（$\mathrm{dB}$） | 盲分离输出 SI-SDR（$\mathrm{dB}$） | 平均 SI-SDRi | 回投影 RMS 幅度比 |
|---|---:|---:|---:|---|
| 独立高斯载波 + 不同起伏包络（$8\ \mathrm{kHz}$） | $0.90,\ -0.94$ | $37.70,\ 36.80$ | **`+37.27 dB`** | $0.999,\ 0.999$（尺度精准还原） |
| 确定性平稳双谐波信号（$16\ \mathrm{kHz}$） | $6.02,\ -6.02$ | $2.38,\ -2.10$ | `+0.14 dB` | $0.536,\ 1.674$（包络同步未能解混） |

复现本章实验可运行以下全套命令：

```bash
.venv/bin/python -m codes.chapters.ch08.chapter08_experiments
.venv/bin/python micro_toys/toy09_ica_kurtosis_perm.py --mode real
.venv/bin/python micro_toys/toy16_upit_graph_pit.py --verify
.venv/bin/python micro_toys/toy18_flow_matching_ode.py --verify
```

开源框架接口核查与许可证边界统一归档于[分离源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#bss)及[上游源码锁表](../codes/chapters/ch00/SOURCES.lock.json)。

<a name="sec-8-8"></a>

### 8.8 练习与可复算答案

本章共配有 $27$ 道可复算练习（`E08-01`～`E08-27`）与自测三题。为兼顾入门节奏与深入推导，所有练习保持原题号顺序不变，建议按下方分层导引表分阶段完成：

| 学习分层 | 建议练习范围 | 核心训练目标 |
|---|---|---|
| **基础巩固与核心机制（首遍推荐）** | 自测三题、`E08-01`～`E08-08`、`E08-16`、`E08-20`、`E08-21`、`E08-24`、`E08-26` | 掌握 SI-SDR 时移敏感性、PIT 槽位置换、病态混合、回投影尺度、AuxIVA IP 单步、ILRMA 乘积、实/复掩码边界、CSS 拼接与极性/增益校正、流式算力与单人旁路 |
| **★ 进阶推导与边界分析（深入选做）** | `E08-09`～`E08-15`、`E08-17`～`E08-19`、`E08-22`、`E08-23`、`E08-25`、`E08-27` | 深入核验 cACG 形状收缩、复数 IP 串行共轭、活动门控似然反例、IS-NMF 单步、欠定 MNMF 非唯一性、FastMNMF 合同对角化与雅可比、白化旋转、一致性非交换、OverIVA 正交补、CI-SDR 完整尾部与 ISS 秩一收敛 |

#### 自测三题

**练习 8-1（自测三题）**

**1.** 说明 WDO 假设及其失效条件。

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>查看核对要点</summary>

**核对要点**：时频不交叠假设（W-disjoint orthogonality，WDO）近似认为，不同说话人在同一 $[k,\ell]$ 时频格上很少同时具有显著能量，因此可以按主导说话人分配掩码。一旦两人的基频谐波、共振峰或辅音瞬态落在同一时频格内，硬掩码或实数掩码就会漏掉弱势语音或残留串音；重叠越密、混响越长，与 WDO 的偏离越大。
</details>

**2.** GSS 三步顺序是什么？

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>查看核对要点</summary>

**核对要点**：先在多通道 STFT 域运行 MIMO-WPE 削弱晚期混响，避免漫射拖尾涂抹空间协方差的秩一结构；再由说话人活动先验门控的 cACGMM 在复单位球面上聚类，迭代估出各说话人与背景类的软掩码；最后用软掩码对去混响未归一化观测统计目标与干扰 SCM，代入 MVDR 或 GEV（配合 BAN）提取目标语音。活动先验只约束哪些类别允许激活，不能替代多麦空间相位观测。
</details>

**3.** 掩码换协方差要写哪两个矩阵？

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>查看核对要点</summary>

**核对要点**：至少要明确目标协方差 $\mathbf R_{\mathrm{tar}}$ 与干扰加噪声协方差 $\mathbf R_{\mathrm{int}}$。目标 SCM 取 $\sum_\ell\gamma_\ell\vec x_\ell\vec x_\ell^H/\sum_\ell\gamma_\ell$，干扰 SCM 用非目标掩码按同式归一化并在分母近零时加地板或跳过更新。多说话人加背景噪声场景应把其余干扰说话人与背景类后验之和作为非目标掩码，不能把 $1-\gamma$ 一律当成纯环境噪声；两张 SCM 必须共享同一观测尺度与参考通道。
</details>

**可运行练习 E08-01～E08-06**

运行 `.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_enhancement` 可复算以下六题，实现见[跨章增强练习模块](../codes/chapters/ch00/cross_chapter/exercises_enhancement.py)，配套音频说明见[练习及音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

<a id="e08-01"></a>

#### E08-01：尺度不变是否意味着时移不变？

取零均值序列 $\vec s=[1,0,-1,0]^\top$、$\vec u=[0,1,0,-1]^\top$，$\hat{\vec s}=\vec s+0.1\vec u$。分别计算原幅度、两信号同乘 $10^{-5}$、固定 $\vec s$ 为参考并将估计改成循环右移 $1$ 个采样点的 $\vec s$ 时的 SI-SDR。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-01">
<summary>查看思路提示与独立解答（卷三 · E08-01）</summary>

- **思考切入点**：先写出尺度不变投影系数 $\alpha=\langle\hat{\vec s},\vec s\rangle/\|\vec s\|_2^2$，验证整体缩放 $10^{-5}$ 如何在分子分母抵消，再计算循环右移 $1$ 点后的内积为何让目标投影归零。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-01](../solutions/exercises/ch08.md#e08-01)
</details>

<a id="e08-02"></a>

#### E08-02：PIT 分数高是否证明身份连续？

沿用上题正交序列 $\vec s,\vec u$。参考顺序为 $[\vec s,\vec u]$，分离器输出为 $[\vec u+0.1\vec s,\;\vec s+0.1\vec u]$；比较固定顺序评分与 PIT 最优排列评分。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-02">
<summary>查看思路提示与独立解答（卷三 · E08-02）</summary>

- **思考切入点**：先算出参考 $[\vec s,\vec u]$ 与两路输出的 $2\times 2$ 逐对 SI-SDR 矩阵，再对比主对角线（固定槽位）与反对角线（PIT 置换匹配）的平均分差，观察单段高 PIT 分如何掩盖槽位对调。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-02](../solutions/exercises/ch08.md#e08-02)
</details>

<a id="e08-03"></a>

#### E08-03：已知混合矩阵为何仍可能不稳？

设两源矩阵为 ${\mathbf S}$，两麦无噪瞬时混合观测为 ${\mathbf X}={\mathbf A}{\mathbf S}$，其中 ${\mathbf A}=[1,0.5;\ 0.5,1]$。直接解线性方程恢复 ${\mathbf S}$，再给单个观测列加上微扰 $[0.01,-0.01]^\top$；随后将 ${\mathbf A}$ 的两个非对角元改为 $0.99$ 重复计算。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-03">
<summary>查看思路提示与独立解答（卷三 · E08-03）</summary>

- **思考切入点**：先从线性混合模型 $\mathbf X=\mathbf A\mathbf S$ 出发求出两种非对角元下 $\mathbf A$ 的特征值与条件数，再计算微扰 $[0.01,-0.01]^\top$ 经 $\mathbf A^{-1}$ 放大后的恢复误差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-03](../solutions/exercises/ch08.md#e08-03)
</details>

<a id="e08-04"></a>

#### E08-04：分开了是否就恢复了参考麦的幅度？

沿用 E08-03 的 ${\mathbf A}=[1,0.5;\ 0.5,1]$ 和 E08-01 的两源 $\vec s,\vec u$。取带任意缩放与反相的解混矩阵 ${\mathbf W}=\operatorname{diag}(2,-3){\mathbf A}^{-1}$，计算原始解混输出以及向第 $1$ 支参考麦克风回投影后的源图像。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-04">
<summary>查看思路提示与独立解答（卷三 · E08-04）</summary>

- **思考切入点**：先算出原始解混输出 $\mathbf W\mathbf X$ 的幅值缩放与反相符号，再按式(8-17)求出 $\hat{\mathbf A}=\mathbf W^{-1}$ 并乘以参考麦 $1$ 所在行元素，验证源图像尺度是否还原。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-04](../solutions/exercises/ch08.md#e08-04)
</details>

<a id="e08-05"></a>

#### E08-05：所有掩码乘同一个数，SCM 一定不变吗？

将单通道两帧复谱简化为标量 $[2,4]$，设两帧掩码权重相等均为 $a$，代码分母保护地板取 $\varepsilon=10^{-12}$。分别计算 $a=1,2,\varepsilon/2,\varepsilon/4$ 时的掩码加权二阶矩。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-05">
<summary>查看思路提示与独立解答（卷三 · E08-05）</summary>

- **思考切入点**：写出带分母地板的掩码加权二阶矩 $\sum_\ell m_\ell|x_\ell|^2/(\sum_\ell m_\ell+\varepsilon)$，再比较权重 $a\gg\varepsilon$ 时的尺度不变性与 $a\sim\varepsilon$ 时地板项引入的系统衰减。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-05](../solutions/exercises/ch08.md#e08-05)
</details>

<a id="e08-06"></a>

#### E08-06：每块 PIT 都是 20 dB，直接拼接为何仍会换人？

沿用 E08-01 的 $\vec s,\vec u$。第 $1$ 块输出为 $[\vec s+0.1\vec u,\;\vec u+0.1\vec s]$，第 $2$ 块两个槽位互换为 $[\vec u+0.1\vec s,\;\vec s+0.1\vec u]$。比较逐块独立 PIT 分数、固定槽位直接拼接后的全段分数，以及按参考排列对齐后拼接的全段分数。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-06">
<summary>查看思路提示与独立解答（卷三 · E08-06）</summary>

- **思考切入点**：分别计算两块独立的 PIT 分数，再把固定槽位直接拼接后的长向量投影到参考 $\vec s$ 与 $\vec u$ 上，观察后半段换人后误差能量如何吞噬全段 SI-SDR，并与按参考对齐拼接的结果对照。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-06](../solutions/exercises/ch08.md#e08-06)
</details>

<a id="e08-07"></a>

#### E08-07：AuxIVA 怎样更新一个解混行？

根据 §8.3 的式(8-7)，给定当前解混矩阵 ${\mathbf W}={\mathbf I}_2$ 与正定加权协方差矩阵 ${\mathbf V}=[2,1;\ 1,2]$，手算第 $1$ 行解混向量的单步迭代投影（IP）更新。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-07">
<summary>查看思路提示与独立解答（卷三 · E08-07）</summary>

- **思考切入点**：按式(8-7)先解线性方程 $\mathbf V\vec u=\vec e_1$ 求未归一化方向，再除以二次型平方根 $\sqrt{\vec u^H\mathbf V\vec u}$ 完成第 $1$ 行迭代投影（IP）更新，并验证 $\vec w_1^H\mathbf V\vec w_1=1$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-07](../solutions/exercises/ch08.md#e08-07)
</details>

<a id="e08-08"></a>

#### E08-08：ILRMA 的谱基与激活具体相乘得到什么？

对单个声源，以频点为行、帧为列，给定非负谱基矩阵 ${\mathbf T}$ 与时间激活矩阵 ${\mathbf H}$：

$${\mathbf T}=\begin{bmatrix}1&0.2\\0.5&1\end{bmatrix},\qquad
{\mathbf H}=\begin{bmatrix}2&0.5\\0.1&3\end{bmatrix}.$$

按式(8-9)计算源功率谱矩阵 $\mathbf\Lambda={\mathbf T}{\mathbf H}$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-08">
<summary>查看思路提示与独立解答（卷三 · E08-08）</summary>

- **思考切入点**：按式(8-9)将谱基矩阵 $\mathbf T$ 的每一列与时间激活矩阵 $\mathbf H$ 的对应行作外积并沿秩 $R$ 求和，核对各时频格的建模功率谱。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-08](../solutions/exercises/ch08.md#e08-08)
</details>

<a id="e08-09"></a>

#### E08-09：cACG 的形状更新为什么要除以二次型，又为什么没有声功率尺度？

固定单个频点和单个混合分量，给定两帧复单位球面方向 ${\vec z}_1=[1,0]^\top,{\vec z}_2=[0,1]^\top$，该分量在两帧上的责任权重分别为 $\gamma_1=3/4,\gamma_2=1/4$，初始形状矩阵取 ${\mathbf B}^{(0)}={\mathbf I}_2$。求式(8-20)的一步形状不动点更新，并计算更新后两个方向的相对密度因子。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-09">
<summary>查看思路提示与独立解答（卷三 · E08-09）</summary>

- **思考切入点**：先计算初值 $\mathbf B^{(0)}=\mathbf I_2$ 下两帧的二次型 $q_\ell^{(0)}$，按式(8-20)累计加权外积并将 $\mathbf B^{(1)}$ 的迹归一化为 $M=2$，再比较两方向的相对密度因子。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-09](../solutions/exercises/ch08.md#e08-09)
</details>

<a id="e08-10"></a>

#### E08-10：复数 IP 为什么要共轭写回并逐行更新？

取初始解混矩阵 ${\mathbf W}_0={\mathbf I}_2$，令两行暂且共用同一张复厄米正定加权矩阵：

$${\mathbf V}=\begin{bmatrix}2&\mathrm{j}\\-\mathrm{j}&2\end{bmatrix}.$$

按式(8-7)先更新第 $1$ 行，再将新 ${\mathbf W}$ 代入更新第 $2$ 行（逐行顺序更新），并与两行同时读取旧矩阵 ${\mathbf W}_0$（并行同步更新）的结果对比。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-10">
<summary>查看思路提示与独立解答（卷三 · E08-10）</summary>

- **思考切入点**：按式(8-7)逐行计算复数 IP 更新，注意将第 $1$ 步求出的 $\vec w_1^H$ 共轭转置立即写回 $\mathbf W$ 第 $1$ 行后再解第 $2$ 行，并与并行读取旧矩阵 $\mathbf W_0$ 的奇异性对比。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-10](../solutions/exercises/ch08.md#e08-10)
</details>

<a id="e08-11"></a>

#### E08-11：联合回投影与逐路单回归为何不同？

设 $3$ 帧上的两路实分离输出矩阵与参考麦克风观测行向量分别为：

$${\mathbf Y}=\begin{bmatrix}1&0&1\\0&1&1\end{bmatrix},\qquad
{\vec x}_r=\begin{bmatrix}1&2&3\end{bmatrix}.$$

固定分离输出 ${\mathbf Y}$，求使 ${\vec a}{\mathbf Y}$ 拟合 ${\vec x}_r$ 的多源联合最小二乘系数 ${\vec a}$，并与每路输出单独向 ${\vec x}_r$ 作标量最小二乘回归的结果比较。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-11">
<summary>查看思路提示与独立解答（卷三 · E08-11）</summary>

- **思考切入点**：先检验分离输出矩阵 $\mathbf Y$ 的两行是否正交，再分别求解多源联合正规方程 $\vec a\mathbf Y\mathbf Y^\top=\vec x_r\mathbf Y^\top$ 与两路各自独立的标量投影回归。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-11](../solutions/exercises/ch08.md#e08-11)
</details>

<a id="e08-12"></a>

#### E08-12：活动门控后的先验均值更新一定提高似然吗？

只取目标与常驻背景两类（$j\in\{1,2\}$），$3$ 帧活动门控 $a_{j,\ell}$ 依次为 $[1,1]$、$[0,1]$、$[0,1]$，初始全局权重 $\vec\pi^{(0)}=[1/2,1/2]^\top$。固定形状矩阵，设第 $1$ 帧两类相对密度为 $[9,1]$，例如 ${\vec z}_1={\vec e}_1$、目标形状正比于 $\operatorname{diag}(9,1)$、背景为 ${\mathbf I}_2$，第 $2,3$ 帧背景密度均为 $1$。检验帧均值更新 $\vec\pi^{(1)}=\frac{1}{T}\sum_\ell\vec\gamma_\ell$ 后，式(8-21)的条件对数似然是否单调上升。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-12">
<summary>查看思路提示与独立解答（卷三 · E08-12）</summary>

- **思考切入点**：先用初值 $\vec\pi^{(0)}$ 求出三帧后验责任 $\vec\gamma_\ell$ 及其帧均值 $\vec\pi^{(1)}$，再把 $\vec\pi^{(0)}$ 与 $\vec\pi^{(1)}$ 分别代入式(8-21)比较门控条件对数似然的增减方向。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-12](../solutions/exercises/ch08.md#e08-12)
</details>

<a id="e08-13"></a>

#### E08-13：固定解混后，ILRMA 怎样更新一次谱基和激活？

固定单个源在两频点、两帧上的解混输出功率矩阵 ${\mathbf P}$，取 $R=1$ 个谱基与初始非负因子：

$$\begin{aligned}
{\mathbf P}&=\begin{bmatrix}1&1\\9&9\end{bmatrix},\quad
{\mathbf T}_0=\begin{bmatrix}1\\1\end{bmatrix},\quad
{\mathbf H}_0=\begin{bmatrix}1&1\end{bmatrix}.
\end{aligned}$$

按式(8-11)执行一次“先更新 ${\mathbf T}$、立即刷新 $\mathbf\Lambda$、再更新 ${\mathbf H}$”，核对 IS 散度子目标 $J=\sum_{k,\ell}(P[k,\ell]/\lambda[k,\ell]+\ln\lambda[k,\ell])$ 的下降过程。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-13">
<summary>查看思路提示与独立解答（卷三 · E08-13）</summary>

- **思考切入点**：按式(8-11)先用当前 $\mathbf\Lambda$ 计算分子分母更新 $\mathbf T$，立即刷新 $\mathbf\Lambda=\mathbf T\mathbf H$ 后再更新 $\mathbf H$，并逐阶段核算 IS 散度子目标 $J$ 的下降幅度。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-13](../solutions/exercises/ch08.md#e08-13)
</details>

<a id="e08-14"></a>

#### E08-14：欠定 MNMF 能写出三源，是否就能辨认三源？

在 $M=2$ 支麦克风、$K=3$ 个声源的欠定设定下，考察单个孤立时频点，设三源标量功率均为 $1$，比较以下两组正定源空间协方差模型：

$$\begin{aligned}
\text{甲: }{\mathbf R}_1&=\tfrac{1}{2}{\mathbf I}_2,\quad
{\mathbf R}_2={\mathbf R}_3=\tfrac{1}{4}{\mathbf I}_2,\\
\text{乙: }{\mathbf R}_1&=\operatorname{diag}(0.6,0.2),\\
{\mathbf R}_2&={\mathbf R}_3=\operatorname{diag}(0.2,0.4).
\end{aligned}$$

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-14">
<summary>查看思路提示与独立解答（卷三 · E08-14）</summary>

- **思考切入点**：分别把甲、乙两组模型下三个声源的空间协方差相加得到观测总协方差 $\mathbf R$，再比较单频点观测能否区分两组模型以及对应多通道维纳滤波（MWF）的输出差异。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-14](../solutions/exercises/ch08.md#e08-14)
</details>

<a id="e08-15"></a>

#### E08-15：共同合同对角化后，怎样重构源图像？

固定单个频点，给定两源功率均为 $1$，两张正定空间矩阵与非酉可逆对角化矩阵分别为：

$$\begin{aligned}
{\mathbf G}_1&=\begin{bmatrix}3&2\\2&2\end{bmatrix},\qquad
{\mathbf G}_2=\begin{bmatrix}4&1\\1&1\end{bmatrix},\qquad
{\mathbf Q}=\begin{bmatrix}1&-1\\0&1\end{bmatrix}.
\end{aligned}$$

对观测向量 ${\vec x}=[2,1]^\top$，验证联合合同对角化关系，并检验变换域逐通道标量维纳滤波逆变换与原域矩阵维纳滤波是否完全等价。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-15">
<summary>查看思路提示与独立解答（卷三 · E08-15）</summary>

- **思考切入点**：先计算合同变换 $\mathbf Q\mathbf G_c\mathbf Q^H$ 确认其为对角阵，再对变换观测 $\mathbf Q\vec x$ 逐通道施加标量维纳比值并左乘 $\mathbf Q^{-1}$ 映回原麦域，核对与矩阵维纳滤波的等价性。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-15](../solutions/exercises/ch08.md#e08-15)
</details>

<a id="e08-16"></a>

#### E08-16：用实际重叠区关联输出，再拼接长音频

合成两条时长 $2\ \mathrm{s}$、采样率 $16\ \mathrm{kHz}$（$32000$ 点）的正弦信号，频率为 $250\ \mathrm{Hz}$ 与 $625\ \mathrm{Hz}$，峰值幅度均为 $0.12$，首尾各加 $320$ 点平方正弦淡入淡出。构造带串音的模拟槽位 $v_1=s_1+0.1s_2$、$v_2=s_2+0.1s_1$：第 $1$ 块覆盖 $[0,19200)$，顺序为 $[v_1,v_2]$；第 $2$ 块覆盖 $[12800,32000)$，槽位翻转成 $[v_2,v_1]$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-16">
<summary>查看思路提示与独立解答（卷三 · E08-16）</summary>

- **思考切入点**：截取两块共享的 $6400$ 点重叠区，按式(8-31)计算两路槽位间的 $2\times 2$ 互相关矩阵判定排列置换，再对比直接重叠相加与排列对齐后拼接的波形误差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-16](../solutions/exercises/ch08.md#e08-16)
</details>

<a id="e08-17"></a>

#### E08-17：白化后零相关，为什么仍可能不独立？

设两个相互独立的离散源 $s_1,s_2$ 各以等概率 $1/2$ 取 $-1$ 或 $+1$（零均值、协方差为 ${\mathbf I}_2$），经对称正定矩阵：

$${\mathbf A}=\begin{bmatrix}1&1/2\\1/2&1\end{bmatrix}$$

瞬时混合为 ${\vec x}={\mathbf A}{\vec s}$。先用精确逆矩阵白化，再左乘 $45^\circ$ 正交旋转矩阵，检验旋转后的两个分量虽然零相关却不再统计独立。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-17">
<summary>查看思路提示与独立解答（卷三 · E08-17）</summary>

- **思考切入点**：列出离散独立源经白化再左乘 $45^\circ$ 正交旋转后的全部 $4$ 个离散支撑点，检验两分量协方差为零时联合概率 $P(y_1=0,y_2=0)$ 是否等于边缘概率乘积 $P(y_1=0)P(y_2=0)$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-17](../solutions/exercises/ch08.md#e08-17)
</details>

<a id="e08-18"></a>

#### E08-18：两张能共同合同对角化，三张为什么未必能？

在同一频点、$M=2$ 支麦克风下，给定三张严格正定的空间协方差矩阵（特征值分别为 $(1,1)$、$(1,2)$、$(1,3)$）：

$$\begin{aligned}
{\mathbf G}_1&={\mathbf I}_2,\qquad
{\mathbf G}_2=\operatorname{diag}(1,2),\\
{\mathbf G}_3&=\begin{bmatrix}2&1\\1&2\end{bmatrix}.
\end{aligned}$$

证明不存在任何可逆矩阵 ${\mathbf Q}\in\mathbb{C}^{2\times2}$ 能将这三张矩阵同时合同对角化。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-18">
<summary>查看思路提示与独立解答（卷三 · E08-18）</summary>

- **思考切入点**：由 $\mathbf Q\mathbf G_1\mathbf Q^H=\mathbf Q\mathbf Q^H$ 必须对角推出 $\mathbf Q$ 经行缩放后为酉矩阵，再检验能否用同一组正交基同时对角化不对易的 $\mathbf G_2$ 与 $\mathbf G_3$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-18](../solutions/exercises/ch08.md#e08-18)
</details>

<a id="e08-19"></a>

#### E08-19：FastMNMF 为什么不能省掉 Jacobian 项？

沿用 E08-15 的 ${\mathbf Q},{\mathbf G}_1,{\mathbf G}_2,{\vec x}$，其中 ${\mathbf Q}{\mathbf G}_1{\mathbf Q}^H=\operatorname{diag}(1,2)$、${\mathbf Q}{\mathbf G}_2{\mathbf Q}^H=\operatorname{diag}(3,1)$，两源功率均为 $1$。此时变换域观测 $\tilde{\vec x}={\mathbf Q}{\vec x}=[1,1]^\top$、对角总方差 $\vec d=[4,3]^\top$、$\det {\mathbf Q}=1$。

计算式(8-15)完整复高斯负对数似然代价；再检验放大 $\mathbf Q'=2\mathbf Q$ 并逆向补偿 $\vec g_c'=4\vec g_c$（$\vec d'=4\vec d$）时，物理协方差 $\mathbf R_{xx}'$ 是否不变，以及漏掉 $-2\ln|\det \mathbf Q|$ 的后果。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-19">
<summary>查看思路提示与独立解答（卷三 · E08-19）</summary>

- **思考切入点**：将同步缩放 $\mathbf Q'=2\mathbf Q$ 与 $\vec g_c'=4\vec g_c$ 分别代入式(8-15)的二次项、对数方差项与对数行列式项，核对物理协方差是否不变以及删去雅可比项后目标为何趋向负无穷。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-19](../solutions/exercises/ch08.md#e08-19)
</details>

<a id="e08-20"></a>

#### E08-20：混合修正为什么要按不确定度分配？

固定单个时频点的单麦混合观测 $x=4$，设两路同尺度初始估计为 $\widehat{\vec y}=[1,1]^\top$，给定严格正不确定度权重 $\vec v=[1,3]^\top$。在混合一致性约束 $y_1+y_2=4$ 下，求最小化加权平方修正代价 $\frac{1}{2}(\delta_1^2/v_1+\delta_2^2/v_2)$ 的最优分配。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-20">
<summary>查看思路提示与独立解答（卷三 · E08-20）</summary>

- **思考切入点**：利用拉格朗日乘子法或直接套用式(8-35)，将混合一致性残差 $x-(\widehat y_1+\widehat y_2)$ 按不确定度权重 $v_1,v_2$ 的比例分配给两路估计。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-20](../solutions/exercises/ch08.md#e08-20)
</details>

<a id="e08-21"></a>

#### E08-21：有界实掩码、无界实掩码与复数理想掩码的幅相天花板

分两步检验三类时频掩码的几何上界：

1. **单位尺度两频点对照**：考察两个复频点，目标源 $S_1=[1,\mathrm{j}]$、干扰源 $S_2=[-0.8,1]$，混合 $X=[0.2,\;1+\mathrm{j}]$。求 $[0,1]$ 有界实掩码、$[0,\infty)$ 无界实掩码与复数理想掩码的最优值及残留复平方误差。
2. **时域合成音频与磁盘核验**：按 $0.1$ 倍幅值映射到 $2\ \mathrm{s}$、$16\ \mathrm{kHz}$（$32000$ 点）实双音波形：$s(t)=0.1\cos(2\pi\cdot500t)-0.1\sin(2\pi\cdot1250t)$、$v(t)=-0.08\cos(2\pi\cdot500t)+0.1\cos(2\pi\cdot1250t)$、$x(t)=s(t)+v(t)$。对全长 FFT 两频点施加三类掩码并加首尾 $320$ 点平方正弦淡变，在稳态整数周期窗 $[2400,29600)$（$27200$ 点）上核对解析与磁盘 WAV 均方误差。

配套试听（随仓合成 PCM，按顺序对听）：

- [目标](../codes/chapters/ch08/mask_audio/mask_target.wav)
- [另一源](../codes/chapters/ch08/mask_audio/mask_other.wav)
- [混合](../codes/chapters/ch08/mask_audio/mask_mixture.wav)
- [有界实掩码](../codes/chapters/ch08/mask_audio/mask_bounded_real.wav)
- [无界实掩码](../codes/chapters/ch08/mask_audio/mask_unbounded_real.wav)
- [复数理想掩码](../codes/chapters/ch08/mask_audio/mask_complex_oracle.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch08/mask_audio/MANIFEST.json)。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-21">
<summary>查看思路提示与独立解答（卷三 · E08-21）</summary>

- **思考切入点**：对实掩码先将复目标 $S_1$ 投影到混合相量 $X$ 所在射线并按 $[0,1]$ 或 $[0,\infty)$ 截断，对复数理想掩码直接计算复比值 $S_1/X$，再核算各掩码在两频点与稳态 WAV 上的残留均方误差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-21](../solutions/exercises/ch08.md#e08-21)
</details>

<a id="e08-22"></a>

#### E08-22：两个一致性操作的次序，怎样改变重叠样本？

调用第 2 章的[STFT 实现模块](../codes/chapters/ch02/core/spectral.py)：取长度 $4$ 矩形窗、帧移 $2$、不居中补零，则 $6$ 点混合波形 $\vec x=[1,1,1,1,1,1]^\top$ 切出两帧（共享 $n=2,3$），每帧采用未归一化 DFT 与带 $1/4$ 的 iDFT。设第 $1$ 路两帧逆变换为 $[0,0,0,0]$ 与 $[1,1,1,1]$（共享点冲突），第 $2$ 路全零。

按帧给定混合修正权重：第 $0$ 帧 $v_1(0)=3,v_2(0)=1$，第 $1$ 帧 $v_1(1)=1,v_2(1)=3$。记加权混合修正算子为 $\mathcal P_{\mathrm{mix}}$，STFT 合成再分析投影算子为 $\mathcal P_{\mathcal S}$，第 $1$ 路在两帧中分担残差的比例为：

$$\begin{aligned}
\alpha_1[\ell]&=\frac{v_1[\ell]}{v_1[\ell]+v_2[\ell]},\\
\alpha_1[0]&=3/4,\qquad\alpha_1[1]=1/4.
\end{aligned}\tag{8-37}$$

由于帧内各频点同权，混合修正等价于帧内时域逐点分配，请手算比较 $\mathcal P_{\mathcal S}(\mathcal P_{\mathrm{mix}}(Y))$ 与 $\mathcal P_{\mathrm{mix}}(\mathcal P_{\mathcal S}(Y))$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-22">
<summary>查看思路提示与独立解答（卷三 · E08-22）</summary>

- **思考切入点**：分别按 $\mathcal P_{\mathcal S}(\mathcal P_{\mathrm{mix}}(Y))$ 与 $\mathcal P_{\mathrm{mix}}(\mathcal P_{\mathcal S}(Y))$ 两条次序追踪共享重叠样本 $n=2,3$ 的取值变化，检验终态是否能同时满足混合一致性与 STFT 一致性。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-22](../solutions/exercises/ch08.md#e08-22)
</details>

<a id="e08-23"></a>

#### E08-23：强背景会怎样影响 PCA，背景行又怎样构造？

分两组对照算例：第一组用 $M=3$ 支麦克风演示强背景噪声下 PCA 功率截断如何把弱目标清零；第二组用 $M=2$ 支麦克风、$K=1$ 条给定目标行按式(8-16)演示 OverIVA 如何闭式构造背景子空间行。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-23">
<summary>查看思路提示与独立解答（卷三 · E08-23）</summary>

- **思考切入点**：第一组对比强方向噪声主导下总协方差的最大特征向量与弱目标方向；第二组将观测协方差与给定目标行代入式(8-16)的正交条件 $\mathbf J\mathbf C_1=\mathbf C_2$ 直接解出背景行。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-23](../solutions/exercises/ch08.md#e08-23)
</details>

<a id="e08-24"></a>

#### E08-24：排列已匹配时的极性与增益跳变：手算与连续两块音频

分两步剖析“排列对了但波形仍相消或跳变”的现象：

1. **四点重叠区手算**：设前块在 $4$ 点重叠区上的两路输出为 ${\mathbf P}=[1,-1,0,0;\ 0,0,1,-1]$，分别令当前块为 ${\mathbf C}=-{\mathbf P}$ 与 ${\mathbf C}=-2{\mathbf P}$。检验绝对互相关排列匹配、直接重叠平均与式(8-32)标量最小二乘回归对齐，并说明直流偏置的影响。
2. **连续两块合成音频核验**：构造 $2\ \mathrm{s}$、$16\ \mathrm{kHz}$（$32000$ 点）双声道正弦信号——槽 $1$ 为 $0.1\sin(2\pi\cdot500t)$、槽 $2$ 为 $0.1\sin(2\pi\cdot1500t)$，首尾加 $320$ 点平方正弦淡变。前块覆盖 $[0,19200)$ 为 $s_i[n]$，当前块覆盖 $[12800,32000)$ 为 $-2s_i[n]$，共享重叠区 $6400$ 点，对比未校正、仅极性校正与完整标量校正的包络与误差。

配套试听（随仓合成 PCM，按顺序对听）：

- [共同参考](../codes/chapters/ch08/css_audio/css_reference.wav)
- [正确排列但未校正](../codes/chapters/ch08/css_audio/css_naive.wav)
- [只校正极性](../codes/chapters/ch08/css_audio/css_polarity.wav)
- [直接标量校正](../codes/chapters/ch08/css_audio/css_corrected.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch08/css_audio/MANIFEST.json)。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-24">
<summary>查看思路提示与独立解答（卷三 · E08-24）</summary>

- **思考切入点**：在共享重叠区上按式(8-32)计算标量最小二乘校正因子 $g_c$，再分别对比未校正、仅极性校正与完整标量校正在线性交叉淡变区上的幅值包络与误差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-24](../solutions/exercises/ch08.md#e08-24)
</details>

<a id="e08-25"></a>

#### E08-25：卷积不变 CI-SDR 与滤波器过拟合边界

在长度 $N_s=4$ 的记录上，设参考 $\vec s_0=[1,0,-1,0]^\top$，延迟一路为 $\vec s_1=[0,1,0,-1]^\top$，微弱干扰 $\vec w=0.1[1,-1,1,-1]^\top$。按式(8-25)保留 $N_s+L-1$ 点完整卷积尾部并把估计末尾补 $L-1$ 个零；相对能量下限 $10^{-12}$，零投影和零残差分别记 $-120$ 与 $+120\ \mathrm{dB}$。计算：

1. $\hat{\vec s}=\vec s_1$，比较 $L=1$ 与 $L=2$；
2. $\hat{\vec s}=\vec s_0+\vec s_1+\vec w$，比较 $L=1$ 与 $L=2$；
3. $\hat{\vec s}=[1,-1,1,-1]^\top$，比较 $L=4$ 的完整评分与只拟合前四点的截尾评分。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-25">
<summary>查看思路提示与独立解答（卷三 · E08-25）</summary>

- **思考切入点**：先用参考向量 $\vec s_0$ 构造保留完整 $N_s+L-1$ 点卷积尾部的托普利茨矩阵 $\mathbf T_L(\vec s_0)$，按式(8-25)求最小二乘滤波投影，并对比第 3 题截断至前 $4$ 点时的过拟合现象。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-25](../solutions/exercises/ch08.md#e08-25)
</details>

<a id="e08-26"></a>

#### E08-26：窄带跨带流式算力预算与单人段旁路门控

题设分成两部分：

1. **流式骨干算力账**：按 §8.6 式(8-30)核算窄带—跨带网络的每秒乘累加次数（MAC/s）：设 $f_s=16\ \mathrm{kHz}$、$H=128$（$R=125\ \mathrm{帧/s}$）、$B=4$、$D=64$、$K_{\mathrm{proj}}=4$，比较全频点 $F=256$ 与梅尔子带压缩 $F_{\mathrm{mel}}=64$ 的算力。
2. **单人清擦音误切分与旁路门控**：设含 $4$ 个词的单人语音总能量 $100$，浊元音 $\vec{s}_{\mathrm{v}}$ 能量 $99$，高频清擦音 `/s/` $\vec{s}_{\mathrm{f}}$ 能量 $1$。两个分量均已去均值且彼此正交，即 $\vec{s}_{\mathrm{v}}^\top\vec{s}_{\mathrm{f}}=0$。分离器将其分入两槽 $\hat{\vec{s}}_1=\vec{s}_{\mathrm{v}}$、$\hat{\vec{s}}_2=\vec{s}_{\mathrm{f}}$。定义双槽旁路门控规则：

$$\begin{aligned}
p&=\arg\max_{i\in\{1,2\}}E_i,\qquad
\eta_{\mathrm{dB}}=10\log_{10}\frac{E_{3-p}}{E_p},\\
(\hat{\vec{s}}_{\mathrm{out},1},\hat{\vec{s}}_{\mathrm{out},2})
&=\begin{cases}
(\hat{\vec{s}}_1+\hat{\vec{s}}_2,\ \vec{0}),&
\eta_{\mathrm{dB}}\le\tau_{\mathrm{gate}},\ p=1,\\
(\vec{0},\ \hat{\vec{s}}_1+\hat{\vec{s}}_2),&
\eta_{\mathrm{dB}}\le\tau_{\mathrm{gate}},\ p=2,\\
(\hat{\vec{s}}_1,\ \hat{\vec{s}}_2),&
\eta_{\mathrm{dB}}>\tau_{\mathrm{gate}}.
\end{cases}
\end{aligned}\tag{8-38}$$

式(8-38)要求主槽能量达到静音门限。两槽全静音时比值为 $0/0$，应保留未判定状态。教学函数对低于能量下限的输入显式报错，应用可先检测静音再调用。

取门限 $\tau_{\mathrm{gate}}=-18.0\ \mathrm{dB}$。假设漏掉词尾会错一个词，其余各词均识别正确，比较直接取主槽与门控合并后的 SI-SDR 和 WER。再分别取两位说话人的槽位能量为 $(99,9.9)$ 和 $(99,1)$，检查两种情况下门控是否保留独立输出。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-26">
<summary>查看思路提示与独立解答（卷三 · E08-26）</summary>

- **思考切入点**：第 1 题直接代入式(8-30)对比 $F=256$ 与 $F_{\mathrm{mel}}=64$ 的每秒乘累加次数；第 2 题对三组能量配对计算次/主槽能量比 $\eta_{\mathrm{dB}}=10\log_{10}(E_{\mathrm{sec}}/E_{\mathrm{pri}})$ 并对照门限 $\tau_{\mathrm{gate}}=-18.0\ \mathrm{dB}$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-26](../solutions/exercises/ch08.md#e08-26)
</details>

<a id="e08-27"></a>

#### E08-27：AuxIVA 迭代源导向（ISS）无求逆秩一更新与迭代投影（IP）收敛对照

考察 §8.3 单个复频点上的双通道 AuxIVA 辅助目标最小化。给定两张厄米正定加权协方差与初始解混矩阵（$\mathbf W$ 第 $c$ 行为 $\vec w_c^H$）：

$$\mathbf V_1=\begin{bmatrix}4&4\mathrm j\\-4\mathrm j&20\end{bmatrix},\qquad
\mathbf V_2=\begin{bmatrix}20&4\mathrm j\\-4\mathrm j&4\end{bmatrix},\qquad
\mathbf W^{(0)}=\mathbf I_2.$$

定义固定加权协方差下的 AuxIVA 辅助代价函数：

$$\mathcal Q_{\mathrm{IVA}}(\mathbf W)=\sum_{c=1}^2 \vec w_c^H\mathbf V_c\vec w_c-2\ln\lvert\det\mathbf W\rvert.$$

完成复算：（1）求初始代价 $\mathcal Q_{\mathrm{IVA}}(\mathbf W^{(0)})$；（2）分别手算一轮完整 **IP（式(8-7)）**与一轮完整 **ISS（式(8-8)秩一更新）**，验证 $\mathcal Q_{\mathrm{IVA}}(\mathbf W^{(0)})>\mathcal Q_{\mathrm{IVA}}(\mathbf W_{\mathrm{ISS}}^{(1)})$；（3）将 IP 与 ISS 迭代至 $5$ 轮，核对单调下降、距全局最小值的误差、合同变换非对角项与运算量。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch08.md#e08-27">
<summary>查看思路提示与独立解答（卷三 · E08-27）</summary>

- **思考切入点**：对给定的 $2\times 2$ 复厄米矩阵手算一轮完整 IP（式(8-7)）与一轮完整 ISS（式(8-8)秩一更新），再追踪 $5$ 轮迭代中辅助代价 $\mathcal Q_{\mathrm{IVA}}(\mathbf W)$ 与非对角合同残差的单调收敛轨迹。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch08.md#e08-27](../solutions/exercises/ch08.md#e08-27)
</details>

> **章尾跨章接力棒**：本章沿非高斯“尖塔变胖钟”、四把跨频排列锁、单位球面 cACGMM 聚类、现代判别式/生成式深度分离与长会议 CSS/Graph-PIT 拼接，打通了多位同时说话人的分轨难题。但上述模型大多假定说话人在统计窗内基本静止；真实会议与客厅里，说话人会边走边讲、频繁停顿并伴随墙面假反射。下一站[第 9 章：声源追踪](09_source-tracking.md)将建立全书卡尔曼与粒子滤波追踪基座，把断续摇摆的单帧定位快照平滑成连贯的多目标轨迹。

---

> 📄 本篇信息：编号插图 14 张 + 实录听诊波形语谱图 5 张（另跨章参见图 22） ｜ [回首页](00_overview.md)
