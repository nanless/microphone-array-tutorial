🌐 **简体中文** ｜ [English](../chapters_en/08_speech-separation.md)

> **第 8 章 · 语音分离** ｜ [导读首页](00_overview.md) ｜ 上一篇：[第 7 章](07_wpe-dereverberation.md) ｜ 下一篇：[第 9 章](09_source-tracking.md)

---

## 8. 语音分离

第 7 章讨论了单一或多个声源在房间传播中形成的晚期混响拖尾。先由第 7 章的 MIMO-WPE 把动辄数百毫秒的晚期混响剪短回单帧窗长以内，本章的窄带逐频乘法混合模型（式(8-2)）才能重新生效。在此基础上，本章转向经典的“鸡尾酒会问题”：当客厅左侧 $-38^\circ$ 的男声 A 与右侧 $+42^\circ$ 的女声 B 在同一空间同时开口时，怎样从混叠在一起的录音里，各自提取出清晰独立的人声流？

本章沿三条互补主线展开，并以同一场“左男声 A + 右女声 B”客厅重叠对话贯通全章：免训练的经典盲源分离（Blind Source Separation，BSS）、活动导引源分离（Guided Source Separation，GSS），以及深度神经网络与连续语音分离（CSS）。同时，§8.2 阐明三类方法在完整多麦前端链路中的接口位置与级联顺序。

> **适用范围与复现提示**：本章提供两组互补听诊资产——§8.1 的真实男女重叠听诊室采用开源实录普通话人声与真实房间噪声构造，帮助读者凭听感直接辨认分离增益、排列反转与块边界咔哒声；§8.4.5、§8.6 与章末练习则配套固定随机种子的确定性教学算例，方便纸笔复算并在普通 CPU 上精确核验误差。可运行教学代码位于 [`codes/chapters/ch08/`](../codes/chapters/ch08/)，上游开源库接口审计、实录切片口径与复现指令见[分离源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md)。

| 阅读轨道 | 建议覆盖范围 | 核心目标 |
|---|---|---|
| **第一轨 · 核心主干（无星标）** | `§8.1`、`§8.2`、`§8.3` 主干（ICA→AuxIVA→ILRMA→回投影）、`§8.4.1` & `§8.4.3`～`§8.4.5`、`§8.5`、`§8.6` 主干（四大范式演进、CSS 与条件提取）、`§8.7` | 听懂真实双人重叠分离与三重置换故障，打通 BSS、GSS、深度分离与长会议 CSS 拼接主线 |
| **第二轨 · `[★★ 进阶选读]`（首遍可跳过）** | `§8.3` 迭代源导向 ISS / 满秩 MNMF / OverIVA 背景子空间、`§8.4.2` 活动约束 EM 详证、`§8.6` 混合与 STFT 一致性投影 | 掌握无求逆秩一正交更新、超定背景正交补、cACGMM 矩阵微扰与输出一致性投影次序 |
| **第三轨 · `[★★★ 专题深化]`（按需查阅）** | `§8.3` FastMNMF 联合合同对角化、TRINICON 时域卷积模型 | 理解共享空间对角化降维边界与时域长 FIR 卷积盲分离 |

初读先听 [§8.1](#sec-8-1) 的真实双人重叠对比并看清三重置换歧义，再用 [E08-02](#e08-02) 体会短片配对与长录音身份接续的差异。若主要关心会议前端，可直接看 [§8.6](#sec-8-6) 的图 103，再手算 [E08-16](#e08-16) 的重叠区配对。经典解混与空间聚类细节可分别在 [§8.3](#sec-8-3)、[§8.4](#sec-8-4) 按需展开。

<a name="sec-8-1"></a>

### 8.1 多说话人语音分离：鸡尾酒会问题

去混响处理的是同一声源在时间轴上的反射拖尾，语音分离处理的则是不同声源在同一时刻、同一频带内的混叠干扰。想象一台四麦语音设备摆在客厅中央：左侧 $-38^\circ$ 的男声 A 声线低沉，右侧 $+42^\circ$ 的女声 B 声线明亮，两人同时开口，麦克风拾到的正是两路人声叠加房间底噪的混合波形。

先用真实普通话人声亲耳建立本章全部核心现象的听觉直觉。下面五段实测对比音频组成**真实双人重叠听诊组 G07**（同组共同增益防削波导出，16 kHz 单声道，试听前请先调低音量），直接展示正常分离收益以及本章两大高频故障——频带排列反转与块边界极性跳变。表中的 **SI-SDR**（尺度不变信号失真比，单位 $\mathrm{dB}$）衡量分离输出中目标语音能量与残余干扰失真能量的对数比值，数值越高表示听感越干净（严格定义见 §8.5）：

| 听诊组 G07 样本（左男声 A $-38^\circ$ + 右女声 B $+42^\circ$） | 处理机制 | 实测 SI-SDR（相对目标） | 听感与物理诊断 |
|---|---|---:|---|
| 1. [男女双人重叠混合](../assets/real_audio_clinic/audio/g07_overlap_mix.wav) | 4 麦参考通道原始混合 | 男 $-0.02\ \mathrm{dB}$ / 女 $-0.02\ \mathrm{dB}$ | 两人全程等响重叠交织，难以单独听清其中一方 |
| 2. [掩码 MVDR 分离：男声 A](../assets/real_audio_clinic/audio/g07_sep_male_a.wav) | 空间协方差锁定男声 A、对女声挖零陷 | **$+13.21\ \mathrm{dB}$**（净升 $+13.23\ \mathrm{dB}$） | 左侧男声明晰浮现，右侧女声被深度压低 |
| 3. [掩码 MVDR 分离：女声 B](../assets/real_audio_clinic/audio/g07_sep_female_b.wav) | 同一混合对调目标/干扰掩码角色 | **$+17.27\ \mathrm{dB}$**（净升 $+17.29\ \mathrm{dB}$） | 右侧女声清晰干净，低沉男声被有效抑制 |
| 4. [高低频排列反转（1.2 kHz 翻转）](../assets/real_audio_clinic/audio/g07_perm_inversion.wav) | $<1.2\ \mathrm{kHz}$ 留男声、$\ge 1.2\ \mathrm{kHz}$ 错换女声 | 男声骤降至 **$+5.58\ \mathrm{dB}$** | 低频是男声基音、高频却串台成女声齿音，声音撕裂失真 |
| 5. [CSS 块边界极性跳变（每 0.6 s）](../assets/real_audio_clinic/audio/g07_css_polarity_click.wav) | 相邻 $0.6\ \mathrm{s}$ 窗口未对齐极性直接拼接 | 全段含 **$5$ 处**极性反转冲击 | 在 $0.6/1.2/1.8/2.4/3.0\ \mathrm{s}$ 处出现清晰可闻的“咔哒”声 |

带着耳朵里刚听到的这五段真实声音，本节先建立多通道卷积混合与窄带模型，厘清时频掩码与空间协方差估计的联系（衔接[第 5 章 §5.9](05_beamforming.md#sec-5-9)），再把刚才听到的排列错乱与跨块翻转整理成全章统一的“三重置换歧义”对照表。

#### 最小术语与阅读顺序

| 缩写 | 含义 | 本章中的作用 |
|---|---|---|
| STFT | 短时傅里叶变换（Short-Time Fourier Transform） | 将时域混合波形变换为复数时频观测 |
| BSS | 盲源分离（Blind Source Separation） | 不依赖预先训练的监督标签，直接从混合观测估计解混器与声源 |
| SCM | 空间协方差矩阵（Spatial Covariance Matrix） | 刻画多麦克风间的二阶幅度与相位相关性 |
| RTF | 相对传递函数（Relative Transfer Function） | 描述目标声源在各麦克风相对于参考麦克风的复数传递比值 |
| NMF | 非负矩阵分解（Nonnegative Matrix Factorization） | 用少量非负谱基与时间激活的乘积刻画源功率谱的低秩结构 |
| PIT | 置换不变训练（Permutation Invariant Training） | 在监督损失中动态匹配输出槽位与参考说话人的最优排列 |
| CSS | 连续语音分离（Continuous Speech Separation） | 将长录音分配到数条连续输出轨，每一轨同一时刻至多保留一位说话人 |

进入具体公式前，先区分三个容易混淆的物理对象：

- **干声源波形（source signal）**：$s_n[t]$ 是第 $n$ 位说话人嘴边尚未经历房间传播的发声信号。
- **源图像（source image）**：声学阵列领域的专有术语，指第 $n$ 个声源单独发声、经过房间冲激响应到达某支参考麦克风 $r$ 时形成的波形分量。同一句话在不同阵元上的源图像带有不同的传播时延、幅度衰减与混响染色。
- **原始解混输出（unmixed output）**：盲分离器直接输出的分离通道虽然剥离了其他说话人，却往往带有任意的逐频复数缩放与通道排列错位。

因此，原始解混输出通常需要经过后文的回投影（projection back），才能还原到参考麦克风源图像的物理尺度。

#### 卷积混合与源数

在离散采样时间 $t$ 下，第 $m$ 支麦克风（$m=1,\dots,M$）接收到的混合波形，等于 $N$ 位说话人的干声各自与房间冲激响应卷积后的叠加，再加上麦克风底噪与环境噪声 $v_m[t]$：

$$\begin{aligned}
x_m[t]&=\sum_{n=1}^{N}\sum_{\tau=0}^{L_h-1}
h_{mn}[\tau]s_n[t-\tau]+v_m[t].
\end{aligned}\tag{8-1}$$

其中 $\tau$ 为离散延迟采样索引，$L_h$ 为有限冲激响应（Finite Impulse Response，FIR）模型的抽头长度，$h_{mn}[\tau]$ 表示从第 $n$ 个声源到第 $m$ 支麦克风的声学传递冲激响应。对照刚才的“左男声 A + 右女声 B”客厅场景，根据同时发声的源数 $N$ 与可用麦克风数 $M$ 的大小关系，分离问题呈现三种代数结构：

- **确定混合（$N=M$）**：例如 $2$ 支麦正好录男声 A 与女声 B。混合矩阵为方阵，各源传递列线性独立时才能求逆；若两人站在同一远场方向上，导向列成比例就无法单靠线性空间逆矩阵分开（近场距离衰减或不同反射路径会打破共线）。标准方阵 AuxIVA 与 ILRMA 工作于此体制。
- **超定混合（$N<M$）**：例如 $4$ 麦或 $6$ 麦设备录男声 A 与女声 B，多余空间自由度可用于压制空调和弥散底噪（如后文 OverIVA 或掩码 MVDR）。实践中应避免按总能量盲目做主成分分析（PCA）截断通道，以免强噪声下把较轻的说话人一并滤除。
- **欠定混合（$N>M$）**：例如单手机麦（$M=1$）录男声 A 与女声 B，或 $2$ 麦录 $3$ 位说话人。此时不存在方阵逆把所有声源线性拆开，需要借助多通道非负矩阵分解（MNMF）的满秩空间协方差、时频稀疏掩码或深度神经网络学到的语音先验。

#### 窄带模型与空间统计

将式(8-1)的时域卷积转换到 STFT 域后，若分析窗长相对房间冲激响应的主能量跨度足够长，卷积混合在每个频点 $f$、时间帧 $t$ 上可近似解耦为瞬时线性混合：

$$\begin{aligned}
X_m(f,t)&\approx\sum_{n=1}^{N}A_{mn}(f)S_n(f,t)+V_m(f,t).
\end{aligned}\tag{8-2}$$

写成紧凑的矩阵—列向量形式即为 $\vec X(f,t)=\mathbf A(f)\vec S(f,t)+\vec V(f,t)$。其中观测向量 $\vec X\in\mathbb{C}^{M\times 1}$，混合矩阵 $\mathbf A\in\mathbb{C}^{M\times N}$ 的第 $(m,n)$ 元 $A_{mn}(f)$ 为 $h_{mn}[\tau]$ 在频点 $f$ 的复频响，源向量 $\vec S\in\mathbb{C}^{N\times 1}$，加性噪声向量 $\vec V\in\mathbb{C}^{M\times 1}$。

阅读跨章公式时请留意局部帧号习惯：进入 STFT 域后，本章统一以 $t$ 表示离散时间帧索引（与式(8-1)的时域采样索引按上下文区分），对应附录 A 与第 5 章统一符号中的 $\ell$。窄带乘积近似式(8-2)的精度受窗长、帧移与早晚期反射能量比制约；当长混响超出单帧窗长时，可先用第 7 章的 MIMO-WPE 削去晚期拖尾，帮助式(8-2)恢复近似精度。

在自由场无反射、各阵元增益一致的理想远场平面波假设下，间距为 $d$ 的均匀线阵若以第 $1$ 支麦克风为相位参考点，混合矩阵中对应入射角 $\theta$ 的列向量退化为纯相位导向矢量：

$$\begin{aligned}
a_m(f,\theta)&=e^{\mathrm{j}(m-1)\phi},\\
\phi&=2\pi f d\sin\theta/c,\\
\vec a&=[a_1,\ldots,a_M]^\top.
\end{aligned}\tag{8-3}$$

用一组具体数字温习空间相位与空间混叠边界。取阵元间距 $d=4\ \mathrm{cm}$、声速 $c=343\ \mathrm{m/s}$、入射角 $\theta=30^\circ$，按第 5 章坐标约定（麦 $1$ 在左端，正角靠近 $+x$ 侧），相邻阵元时延差为 $\tau_{21}=t_2-t_1=-d\sin\theta/c\approx -58.3\ \mu\mathrm{s}$。

在 $f=2\ \mathrm{kHz}$（波长 $\lambda\approx 17.15\ \mathrm{cm}$，满足 $d<\lambda/2$）处，相邻阵元相位差幅值与 $4$ 麦导向矢量分别为：

$$\begin{aligned}
2\pi f|\tau_{21}|&\approx 0.733\ \mathrm{rad}
\approx 42^\circ,\\
\vec a(2\ \mathrm{kHz},30^\circ)&\approx
\bigl[1,\ e^{+\mathrm{j}42^\circ},\ 
e^{+\mathrm{j}84^\circ},\ e^{+\mathrm{j}126^\circ}\bigr]^\top.
\end{aligned}$$

频率升至 $4\ \mathrm{kHz}$ 时，相邻相位差翻倍至约 $84^\circ$。继续升至 $8\ \mathrm{kHz}$（波长约 $4.29\ \mathrm{cm}$，$d>\lambda/2$）时，将 $\sin 30^\circ=0.5$ 减去 $\lambda/d=343/(8000\times 0.04)=1.071875$ 得到 $-0.571875$，对应另一方向 $\theta'\approx -34.88^\circ$。

代回式(8-3)可见，这两个不同方向在 $8\ \mathrm{kHz}$ 的相邻麦相位恰好相差整整 $2\pi$，拥有**完全相同的导向矢量**。反之，若目标在正前方 $\theta=0^\circ$，由于 $0\pm 1.071875$ 超出 $[-1,1]$ 范围，该频点尚无实角度栅瓣。真实房间中的 $\mathbf A(f)$ 还包含早期反射与阵元频响差异，不能硬套自由场式(8-3)，这正是盲分离与掩码协方差估计发挥作用之处。

最小方差无失真响应（MVDR）、广义特征值（GEV）波束形成以及后文的 MNMF，都围绕多通道观测的**空间协方差矩阵（SCM）**展开。若统计窗口内 $\mathbf A$ 恒定、且声源与加性噪声互不相关（$\mathbb{E}[\vec S\vec V^H]=\mathbf 0$），省略频点与帧号下标可得：

$$\begin{aligned}
\mathbf R_{xx}&=\mathbb{E}[\vec X\vec X^H],\\
\mathbf R_{xx}&\approx\mathbf A\mathbf R_{ss}\mathbf A^H+\mathbf R_{vv}.
\end{aligned}\tag{8-4}$$

这里 $\mathbf R_{xx}$ 是未中心化的二阶矩，仅在零均值条件下等于严格统计协方差。若缺少源与噪声正交假设，外积展开会多出交叉项 $\mathbf A\mathbb{E}[\vec S\vec V^H]+\mathbb{E}[\vec V\vec S^H]\mathbf A^H$，而源间相关性则落在 $\mathbf R_{ss}=\mathbb{E}[\vec S\vec S^H]$ 的非对角元上。

在多麦克风系统里，声源定位、波束形成与语音分离共享同一套空间协方差语言（详见[第 5 章 §5.9](05_beamforming.md#sec-5-9) 式(5-25)）。初学者刚接触“时频掩码（time-frequency mask）”时，最容易混淆两件事：一是掩码究竟乘在什么对象上，二是实数掩码与复数掩码的能力差别。

读到“时频掩码（mask）”时，先看清它究竟乘在什么对象上：

1. **单通道谱直接掩蔽**：用掩码逐点乘以参考麦复谱 $M(f,t)X_r(f,t)$ 后做逆 STFT。非负实数掩码沿原射线缩放；负实数掩码还可翻转 $\pi$ 相位。复数掩码能给非零混合谱施加任意角度的旋转。
2. **多通道协方差统计加权**：用非负实数掩码 $\gamma(f,t)\ge 0$ 作为快照可信度权重累加外积 $\sum_t\gamma(f,t)\vec X(f,t)\vec X^H(f,t)$。它不直接改波形相位，而是通过塑造目标与干扰 SCM 来求解线性波束形成权重 $\vec w(f)$。
3. **波束后单通道后置掩蔽（post-masking）**：在多通道线性波束输出的单路复谱上再乘一层谱增益，压低残余漏音。

若用于直接乘在参考麦混合复谱 $X(f,t)$ 上提取目标声源 $S_n(f,t)$，四类最常见的理想时频掩码按“能否调幅度、能否转相位”逐级升级（完整监督公式见 §8.6 式(8-27)）：

| 掩码简称 | 名称 | 取值范围 | 直观物理意义 |
|---|---|---|---|
| **IBM** | 理想二值掩码 | $\{0,1\}$ | 硬开关：该时频格目标占优就保留，否则清零 |
| **IRM** | 理想比值掩码 | $[0,1]$ | 软衰减：按能量占比缩减混合幅值，沿用原混合相位 |
| **PSM** | 相位敏感掩码 | $(-\infty,\infty)$ | 实数最优投影：向混合相量所在的整条直线作正交投影，负系数对应反相 |
| **cIRM** | 复理想比值掩码 | $\mathbb{C}$ | 复平面全自由度：同时伸缩幅度并旋转相位，理想下可零误差还原 |

**单频格复相位小检验**：设某频格的目标复谱为 $S_1=\mathrm{j}$（指向正虚轴），干扰复谱为 $S_2=1$（指向正实轴），混合观测为 $X=1+\mathrm{j}$（落在 $45^\circ$ 射线上）。

无论给 $X$ 乘上任何实数 $m$，结果 $m(1+\mathrm{j})$ 都只能沿 $45^\circ$ 直线伸缩，离 $\mathrm{j}$ 最近也只能停在垂足 $0.5+0.5\mathrm{j}$（对应 PSM $=1/2$），无法转到纯虚轴。唯有乘上复数掩码 $M=S_1/X=(1+\mathrm{j})/2$，才能同时缩放幅度并逆时针旋转 $45^\circ$，精确还原 $\mathrm{j}$（双频对比见 §8.6 式(8-27) 与图 55）。

可见波束形成与语音分离并非对立路线：只要为每位说话人估计一组掩码并求解对应的波束权重 $\vec w_n(f)$，线性波束形成器就能并行分离多路语音。下表先总览本章三大技术流派的核心差异：

| 分离路线 | 典型代表方法 | 核心建模机制 | 主要适用前提与边界 |
|---|---|---|---|
| 经典盲源分离（BSS） | ICA、AuxIVA、ILRMA、MNMF | 利用各声源间的统计独立性与跨频包络或低秩谱结构，迭代求解解混矩阵或空间模型 | 方阵方法面向 $N=M$ 确定混合；免预训练，但依赖足够统计帧数与窄带近似（详见 §8.3） |
| 活动导引空间聚类（GSS） | 方向聚类 + 掩码波束形成 | 利用说话人起止时间标注锁住跨频排列，结合多麦空间方向聚类估出软掩码并驱动波束形成 | 免训练分离网络权重，适应真实强混响会议，但依赖外部活动标注与多帧上下文（详见 §8.4） |
| 深度学习监督分离 | 时频掩码网络、时域编解码网络、时频网格网络 | 在带参考的混合语料上端到端训练神经网络，直接预测各源掩码、复谱或波形 | 支持单麦及欠定（$N>M$）分离，推理无需长统计迭代，但受限于训练域覆盖度与算力（详见 §8.6） |

下面各节将按“免训练统计分离 → 活动导引空间聚类 → 深度监督分离与长流拼接”的顺序，由浅入深展开这三条路线。

#### PIT 与输出槽位

无论采用频域盲分离、监督神经网络还是长会议滑窗拼接，多说话人分离都绕不开**排列模糊（permutation ambiguity）**：客厅混合录音里并没有写明左男声 A 必须进“1 号槽”、右女声 B 必须进“2 号槽”。同一个根本原因，会在全章三个不同阶段以三种面貌反复出现，先用一张总对照表把它们一次认清：

| 置换类型 | 发生阶段 | 在“男声 A + 女声 B”上的表现 | 对应解法与章内落点 |
|---|---|---|---|
| **第一重：FD-ICA 频带置换** | 逐频独立盲分离 | 同一句话内不同频点把 A、B 互换；在 G07 第 4 段中，低频男声基音拼上 $\ge 1.2\ \mathrm{kHz}$ 女声齿音，SI-SDR 跌至 $+5.58\ \mathrm{dB}$ | AuxIVA 跨频包络耦合、ILRMA 音色模板（§8.3）、GSS 活动时间锚定（§8.4） |
| **第二重：PIT 训练槽位置换** | 监督神经网训练 | 网络把 A、B 分干净了却放反输出头，固定下标算误差反受重罚，梯度被迫把两路声音糊成均值 | 置换不变训练 PIT / 整句级 uPIT，动态选取最小损失排列回传梯度（本节式(8-5)） |
| **第三重：CSS 跨块置换** | 长会议滑窗流式拼接 | 第 1 块槽 1 是男声 A，第 2 块槽 1 突然翻成女声 B；即使排列对了，极性跳变也会在块边界炸出咔哒声（如 G07 第 5 段） | 重叠区互相关槽位配对 + 最小二乘极性/增益校准 + 互补交叉淡变（§8.6） |

![图101：频域盲分离排列模糊与置换不变训练（PIT）](../figures/fig101_permutation_pit.png)

结合图 101 可以把两种排列机制一眼看清：

- **图 101(a) 频域跨频排列错位**：频点 $f_1,f_2,f_3,f_4$ 各自把 A、B 拆开了，但槽位 1 与槽位 2 在相邻频点之间反复交叉互换；直接做逆 STFT 会把两个人的频段重新拼混在一起。
- **图 101(b) 两说话人 PIT 二部图匹配**：比较直连排列 $\pi_1$（损失 $0.12+0.15=0.27$）与交叉排列 $\pi_2$（损失 $1.40+1.35=2.75$），**置换不变训练（Permutation Invariant Training，PIT）**自动选中总损失更小的 $\pi_1$ 来回传梯度。

将这一思想写成一般 $N$ 说话人公式：在前向计算损失时，遍历 $N$ 个输出槽位与 $N$ 条干净参考语音之间的全部 $N!$ 种一一对应排列 $\pi\in\mathcal S_N$，挑选总配对误差最小的排列更新网络参数：

$$\begin{aligned}
\mathcal L_{\mathrm{PIT}}&=\min_{\pi\in\mathcal S_N}
\sum_{n=1}^{N}\mathcal L\bigl(\hat s_n,s_{\pi(n)}\bigr),
\end{aligned}\tag{8-5}$$

其中 $\mathcal S_N$ 表示 $\{1,\dots,N\}$ 的全排列集合。

**PIT 的 $2\times 2$ 手算算例**：设双人分离网络输出两路估计 $\hat s_1,\hat s_2$，两条干净参考为 $s_1,s_2$，四个成对失真代价排成 $2\times 2$ 矩阵：

$$
\mathbf L=
\begin{bmatrix}
\mathcal L(\hat s_1,s_1)&\mathcal L(\hat s_1,s_2)\\
\mathcal L(\hat s_2,s_1)&\mathcal L(\hat s_2,s_2)
\end{bmatrix}
=
\begin{bmatrix}0.4&3.1\\2.8&0.6\end{bmatrix}.
$$

枚举 $2!=2$ 种排列：顺排 $\pi=(1,2)$（主对角线之和）总损失为 $0.4+0.6=1.0$；反排 $\pi=(2,1)$（副对角线之和）总损失为 $3.1+2.8=5.9$。因为 $1.0<5.9$，顺排胜出，本步训练损失取 $\mathcal L_{\mathrm{PIT}}=1.0$。

式(8-5)的反向传播按**活动排列分支**执行：当最小损失对应的排列 $\pi^\star$ 唯一且成对损失可微时，局部梯度就沿胜出配对 $(\hat s_n,s_{\pi^\star(n)})$ 传回输出头。若多个排列并列且分支梯度不同，目标在该点不可微，程序须约定选支或合并规则。若梯度相同，一阶导数仍可存在，例如两条参考均为零、两个估计为 $u,v$ 时，任一排列的平方误差和都是 $u^2+v^2$。因为几个损失取最小值得到的折线往往是向下折弯（开口朝下）的非凸函数（例如 $\min(x,-x)=-|x|$ 呈倒 V 尖顶），交点处并不具备凸优化那样的全局次梯度性质，沿胜出分支回传只是深度学习框架的常规自动微分约定。

理解了排列分支开关，就能看清为什么早期逐帧独立 PIT 听感不佳，必须升级为**整句级置换不变训练（utterance-level PIT，uPIT）**：

- **逐帧 PIT 的跳变风险**：若每帧独立选最小排列，在清辅音、停顿或能量接近的过渡帧上，两套排列代价非常接近，开关 $\pi^\star$ 容易在相邻帧来回跳变，同一声道上一秒男声、下一秒女声。
- **uPIT 的整句锁定与遗留边界**：uPIT 强制整句话所有帧共享**同一个**排列 $\pi^\star$，迫使网络靠音色、基频与空间连续性自始至终锁住同一说话人。不过在长会议滑窗切块时，遇到单人静音段或块边界仍会发生**槽位翻转（slot flipping）**，这正是 §8.6 连续语音分离需要跨块拼接与单人旁路的原因。

从复杂度看，当式(8-5)严格写成 $N\times N$ 成对代价之和时，源数较多可用复杂度 $O(N^3)$ 的匈牙利线性指派替代 $O(N!)$ 暴力枚举（原始文献见 [Yu 等，ICASSP 2017](https://doi.org/10.1109/ICASSP.2017.7952154) 与 [Kolbæk 等，*IEEE/ACM TASLP*，2017](https://doi.org/10.1109/TASLP.2017.2726762)）。本书教学函数 `pit_permutation()` 为方便读者逐条核对排列，直接枚举全排列并将源数上限设为 $N\le 8$。

<a name="sec-8-2"></a>

### 8.2 处理模块的顺序

全双工多麦前端的经典主干次序已在[第 10 章 §10.1 图 22](10_engineering-practice.md#sec-10-1) 中给出：**多麦采集 `X_raw` → 线性 AEC →（端口 `X0`）→ WPE 去混响 →（端口 `X_wpe`）→ 空间分离或波束形成 → 逐流后处理（RES/NLP+NS/AGC）→ KWS/ASR**。线性 AEC 居首、MIMO-WPE 置于空间处理之前、非线性单通道网络置于链尾的代数依据详见[第 7 章 §7.6](07_wpe-dereverberation.md#sec-7-6)。

本章的三类语音分离模块全部接在图 22 的 **`X_wpe`（去混响后的多通道 STFT 流）**之后，遵循两条简明的系统原则：

1. **先去混响，再做空间分离**：MIMO-WPE 削弱跨帧晚期拖尾后，窄带混合近似式(8-2)更准确，各声源的空间方向特征也更集中。因为逐通道去混响会轻微改变通道间传递比，下游波束宜从数据协方差中自适应估计相对传递函数，而不硬套自由场导向矢量。
2. **在线性空间处理之后安排单路增强**：波形域非线性或复掩码可能改变麦间相位差；逐时频点的正实数增益保留相位，却仍可能改变麦间幅度比。例如两路复谱为 $(1,2\mathrm{j})$，各自除以 $1+|X_m|$ 后为 $(1/2,2\mathrm{j}/3)$，相位差仍为 $\pi/2$，幅度比从 $2$ 变为 $4/3$。把逐路增强放到分离输出之后，可使空间处理使用压缩前的跨麦统计。

下表先以直观视角概览本章三条路线在图 22 中的接口位置（更细致的尺度恢复、协方差防错与滑窗边界检查汇总在 §8.7 工程清单）：

| 本章分离路线 | 图 22 中的信号流位置 | 角色定位与核心接口 |
|---|---|---|
| 经典盲源分离（§8.3） | 接入端口 `X_wpe` 的多流替代主路 | 直接输入多通道复谱，通过统计独立性解混并输出多路语音流 |
| 活动导引源分离（§8.4） | 接入端口 `X_wpe` 的掩码 + 波束支路 | 结合外部说话人活动时间标注估出软掩码，驱动多麦解析波束提取各路目标 |
| 深度学习分离与长流拼接（§8.6） | 接入端口 `X_wpe` 的多流旁路 | 由神经网络直接输出多路掩码、复谱或波形，再按需衔接长会议分块拼接与逐流后处理 |

评测不同模块级联顺序时，还应避免用干净真值构造理想双讲判决的“真值泄漏”陷阱（案例见[分离源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md)）。理清各分离模块在 `X_wpe` 之后的系统定位后，§8.3 先推演免训练盲源分离是如何单凭统计独立性把多人语音拆开的。

<a name="sec-8-3"></a>

### 8.3 经典盲源分离：AuxIVA、ILRMA、MNMF 与 TRINICON

“盲源分离”中的“盲”是指不向估计器提供干净源真值或已知混合矩阵，但算法仍须在明确的统计可辨识前提下才能锁定解混方向。下面的图 102 先从全局给出四代经典统计盲分离的演进脉络，帮助读者建立地图再进入逐代推导。

![图102：统计盲源分离演进谱系（FD-ICA → AuxIVA → ILRMA → MNMF）](../figures/fig102_bss_hierarchy.png)

沿着图 102 从左到右看，经典盲分离的每一次升级都是在解决上一代的核心瓶颈：逐频 **FD-ICA** 面临跨频排列错位，**AuxIVA** 用跨频包络耦合把所有频点绑在一起，**ILRMA** 进一步加入低秩 NMF 谱先验刻画谐波结构，**MNMF / FastMNMF** 则放开方阵限制用满秩空间协方差应对欠定与强混响混合。此外，多麦少目标时可用 **OverIVA** 保留冗余自由度压制背景，时域长卷积建模则由 **TRINICON** 承担。

#### ICA 的可辨识条件与解混约定

在忽略加性底噪、源数等于麦克风数（$N=M$）且逐频混合方阵 $\mathbf A_f\in\mathbb{C}^{M\times M}$ 可逆的模型下，目标是求逐频解混方阵 $\mathbf W_f\in\mathbb{C}^{M\times M}$。按本章约定，将第 $n$ 路解混滤波器的复共轭转置 $\vec w_{nf}^H$ 存为 $\mathbf W_f$ 的第 $n$ 行：

$$\begin{aligned}
\vec y_f(t)&=\mathbf W_f\vec x_f(t),\\
y_{nf}(t)&=\vec w_{nf}^H\vec x_f(t).
\end{aligned}\tag{8-6}$$

独立成分分析（ICA）调整 $\mathbf W_f$ 使各路输出 $y_{1f},\dots,y_{Mf}$ 统计独立。为什么不能只靠“输出互不相关（协方差对角化）”完成盲分离？原因有两条：

1. **静态同分布高斯源的旋转不可辨识性**：若两真实源 $s_1,s_2$ 为独立标准正态变量，联合密度正比于 $\exp[-(s_1^2+s_2^2)/2]$，等密度线是正圆。对 $\vec s$ 乘以任意角度的正交旋转矩阵后，平方和、单位协方差与联合密度全都保持不变，仅凭静态分布无法还原原坐标轴。
2. **预白化只能消去一半自由度**：对零均值正定协方差观测做白化，可将协方差化为 $\mathbf I_M$，但左乘任意酉矩阵仍保持协方差为 $\mathbf I_M$。练习 [E08-17](#e08-17) 用四个离散非高斯点演示了“白化加 $45^\circ$ 旋转后严格零相关却明显不独立”的现象（完整证明见 [Hyvärinen 等 ICA 教材 §7.4～7.5，第 158–163 页](https://www.cs.helsinki.fi/u/ahyvarin/papers/bookfinal_ICA.pdf)）。若观测协方差本身秩亏，对角加载只能稳定求逆，不能凭空补出缺失的独立源维度。

反过来说，只要声源具备**非高斯重尾分布**（如语音的超高斯稀疏性）、**不同的时变方差包络**或**不同的跨时间自相关结构**，盲分离就能重新锁定剩余的酉旋转角。中心极限定理给出了直观的物理画面：单人说话大部分时刻在静音或弱音附近徘徊、开口瞬间才陡然冲高，幅度直方图是一座高耸的尖塔；一旦把两三位说话人叠在一起，独立随机变量相加会让分布越加越圆润、趋近钟形高斯曲线。ICA 寻找的正是“最像尖塔、最不像钟形”的投影方向，从而逆向拆出单人语音。

**从 ICA 最小互信息到似然目标的桥梁**：怎样把“两路输出尽可能统计独立”写成可优化的函数？信息论借用两个直观标尺：**微分熵 $H(y)$** 衡量信号的随机分散程度（越尖锐集中熵越小，越散漫宽胖熵越大），**互信息 $I(y_1,\dots,y_M)$** 衡量各路输出之间共享了多少重复信息（完全独立时为 $0$，仍混在一起时大于 $0$）。

为何线性变换 $\vec y=\mathbf W\vec x$ 会让熵多出对数行列式？先看一维实数缩放 $y=ax$（$a\ne 0$）：把坐标拉长 $|a|$ 倍后，概率密度必须压矮到 $1/|a|$ 才能保持总面积为 $1$，即 $p_Y(y)=\frac{1}{|a|}p_X(y/a)$，代入熵定义 $-\mathbb{E}[\ln p_Y(Y)]$ 便多出 $\ln|a|$，得到热身关系 $H(ax)=H(x)+\ln|a|$。推广到 $M$ 维复向量 $\vec y=\mathbf W\vec x$，$2M$ 维实空间 $\mathbb R^{2M}$ 上的体积缩放倍数为 $|\det\mathbf W|^2$（详见紧接下文的 $2M\times 2M$ 实雅可比推导），使微分熵增加 $\ln|\det\mathbf W|^2=2\ln|\det\mathbf W|$，展开互信息得：

$$I(y_1,\dots,y_M)=\sum_{n=1}^{M}H(y_n)-H(\vec y)=\sum_{n=1}^{M}H(y_n)-H(\vec x)-2\ln|\det\mathbf W|.$$

因为输入观测的熵 $H(\vec x)$ 与待求的 $\mathbf W$ 无关，**最小化各路输出的互信息，恰好等价于最小化“各路边缘熵之和减去对数行列式体积屏障”**。在频率域用语音的非高斯先验密度 $-\ln p(y_n)$ 近似未知的边缘熵 $H(y_n)$，便直接桥接到最大似然（最小负对数似然）框架：先验项把各路输出拉向尖峰重尾的独立语音分布，对数行列式项 $-2\ln|\det\mathbf W|$ 则阻止所有行塌缩成同一路输出。

在进入跨频联合模型前，经典**频域独立成分分析（FD-ICA）**在每个频点独立最小化上述互信息，只能事后修补第一重频带置换（若修补失败，就会听出 G07 第 4 段那样低频男声、高频女声的撕裂怪声）。代表方案 [Sawada 等（*IEEE TSAP*，2004）](https://doi.org/10.1109/TSA.2004.832994) 分两阶段执行：先由估计混合矩阵 $\hat{\mathbf A}_f=\mathbf W_f^{-1}$ 各列的通道相位比反推 DOA 归槽；再对低频分辨率不足或高频空间混叠频点，利用同一说话人跨频包络 $|y_{nf}(t)|$ 的时间相关性补齐排列。

这一思路启发了一个更直接的想法：与其各频点分开最小化单频互信息再事后修补，不如把单个标量 $y_{nf}$ 换成涵盖全频带的源向量 $\bar{\vec y}_n$，直接把“同一说话人跨频包络同起同落”写进上述互信息 / 负对数似然目标——这就是 AuxIVA。

#### AuxIVA 的目标与迭代投影

**AuxIVA（辅助函数型独立向量分析，Auxiliary-function IVA，Ono 2011）**将独立成分从单频点扩展为跨频源向量。回到客厅里的“左男声 A + 右女声 B”：当男声 A 开口念一个字时，他的基音与各次泛音在全频带同时抬升，停顿时又一起回落；女声 B 拥有另一套独立的起伏节奏。

AuxIVA 把同一说话人在所有频点上的复谱绑成宽带向量 $\bar{\vec y}_n(t)=[y_{n1}(t),\dots,y_{nF}(t)]^\top\in\mathbb{C}^{F\times 1}$，以顶横线区别于单频向量 $\vec y_f(t)=\mathbf W_f\vec x_f(t)\in\mathbb{C}^{M\times 1}$，再通过辅助函数导出免步长调参的闭式更新。

这里的包络相关并不要求不同频点的复谱本身线性相关。例如取两个频点 $Y_1=Ae^{\mathrm{j}\Phi_1}$ 与 $Y_2=Ae^{\mathrm{j}\Phi_2}$，相位独立均匀且与公共幅度 $A$ 独立，则复谱互相关 $\mathbb{E}[Y_1Y_2^*]=0$，但瞬时功率同为 $A^2$（若 $A$ 等概率取 $1$ 或 $2$，功率协方差达 $9/4$），只看线性互协方差会漏掉这种共同起伏。

在实际工程中，批处理版面向整段迭代，流式场景则改用递推协方差与后文的 ISS 秩一更新。强混响带来的窄带失配、多人包络高度同步或帧数过短会削弱分离效果，这些属于观测模型或样本量限制，不意味着原声源失去物理独立性。

**为什么复线性变换的雅可比行列式带着平方 $|\det\mathbf W_f|^2$？** 先看最简一维复标量乘法 $y=wx=(a+\mathrm{j}b)(u+\mathrm{j}v)=(au-bv)+\mathrm{j}(bu+av)$。写成实平面 $\mathbb{R}^2$ 上的矩阵乘法 $\begin{bmatrix}a&-b\\b&a\end{bmatrix}\begin{bmatrix}u\\v\end{bmatrix}$，面积缩放因子恰为行列式 $a^2+b^2=|w|^2$——实轴与虚轴各缩放 $|w|$ 倍，二维面积便放大 $|w|^2$ 倍。

**[★★ 进阶选读]** 推广到 $M$ 维复向量 $\vec y_f=\mathbf W_f\vec x_f$，拆写实部与虚部 $\mathbf W_f=\mathbf W_{\mathrm{R}}+\mathrm{j}\mathbf W_{\mathrm{I}}$，其中实矩阵 $\mathbf W_{\mathrm{R}},\mathbf W_{\mathrm{I}}\in\mathbb{R}^{M\times M}$。

对应的 $2M\times 2M$ 实雅可比矩阵为分块阵 $\mathbf J_{\mathbb{R}}=\begin{bmatrix}\mathbf W_{\mathrm{R}}&-\mathbf W_{\mathrm{I}}\\\mathbf W_{\mathrm{I}}&\mathbf W_{\mathrm{R}}\end{bmatrix}$，左乘、右乘如下行列式恒为 $1$ 的块初等矩阵 $\mathbf P$ 与 $\mathbf P^{-1}$ 作相似化简：

$$\begin{aligned}
\mathbf P\mathbf J_{\mathbb{R}}\mathbf P^{-1}
&=\begin{bmatrix}\mathbf I_M&\mathrm{j}\mathbf I_M\\
  \mathbf 0&\mathbf I_M\end{bmatrix}
  \begin{bmatrix}\mathbf W_{\mathrm{R}}&-\mathbf W_{\mathrm{I}}\\
  \mathbf W_{\mathrm{I}}&\mathbf W_{\mathrm{R}}\end{bmatrix}
  \begin{bmatrix}\mathbf I_M&-\mathrm{j}\mathbf I_M\\
  \mathbf 0&\mathbf I_M\end{bmatrix}\\
&=\begin{bmatrix}\mathbf W_f&\mathrm{j}\mathbf W_f\\
  \mathbf W_{\mathrm{I}}&\mathbf W_{\mathrm{R}}\end{bmatrix}
  \begin{bmatrix}\mathbf I_M&-\mathrm{j}\mathbf I_M\\
  \mathbf 0&\mathbf I_M\end{bmatrix}
 =\begin{bmatrix}\mathbf W_f&\mathbf 0\\
  \mathbf W_{\mathrm{I}}&\mathbf W_f^*\end{bmatrix},\\
\det\mathbf J_{\mathbb{R}}
&=\det(\mathbf W_f)\det(\mathbf W_f^*)=|\det\mathbf W_f|^2.
\end{aligned}$$

现在把上文的最小互信息桥梁落成精确负对数似然。设统计帧数为 $T$，先并排对比两种拉普拉斯先验如何决定频点各自为战还是捆成一体：经典 FD-ICA 假设各频点独立，联合密度正比于逐频连乘 $\prod_f\exp(-2|y_{nf}|)=\exp\bigl(-2\sum_f|y_{nf}|\bigr)$，交换频点顺序毫无代价；AuxIVA 则用球对称复拉普拉斯先验 $p(\bar{\vec y}_n)=C_F\exp(-r_n/\sigma)$，把全部频点打包进同一个根号，形成 $\exp\bigl(-2\sqrt{\sum_f|y_{nf}|^2}\bigr)$。

这里的尺度参数 $\sigma=1/2$ 只是把分布宽度定在 $1/2$ 的常规约定（改取其他正数 $\sigma$ 仅按常数倍缩放第一项，不改变跨频耦合本质），选 $\sigma=1/2$ 恰好在负对数里给出系数 $2$，与雅可比项系数对齐，其中全带二范数 $r_n(t)=\|\bar{\vec y}_n(t)\|_2$ 把同一说话人所有频点耦合在一起。

由各帧与各源独立，以及逐频变量代换 $p(\{\vec x_f(t)\}_f)=\prod_{n=1}^M p(\bar{\vec y}_n(t))\cdot\prod_{f=1}^F|\det\mathbf W_f|^2$，对全部 $T$ 帧取负对数再除以 $T$（常数项略去）：

$$\begin{aligned}
-\frac{1}{T}\sum_{t=1}^T\ln p\bigl(\{\vec x_f(t)\}_f\bigr)
&=\frac{2}{T}\sum_{n,t}r_n(t)
 -\frac{1}{T}\cdot T\sum_f 2\ln|\det\mathbf W_f|+\mathrm{const}.
\end{aligned}$$

第二项在全部 $T$ 帧上相同，累加出的 $T$ 与前缀 $1/T$ 精确约去，得到 AuxIVA 目标函数：

$$\begin{aligned}
r_n(t)&=\sqrt{\sum_f|y_{nf}(t)|^2},\\
J_{\mathrm{IVA}}&=\frac{2}{T}\sum_{n,t}r_n(t)
-2\sum_f\ln|\det \mathbf W_f|.
\end{aligned}\tag{8-7}$$

**公式逐项代读**：

- **宽带包络罚项 $\frac{2}{T}\sum_{n,t}r_n(t)$**：量纲同输出幅度，同一说话人在所有频点的功率经开根号耦合为一个整体包络，驱使各频点同强同弱、避免跨频串槽。
- **对数行列式体积屏障 $-2\sum_f\ln|\det\mathbf W_f|$**：无量纲，乘子 $2$ 来自复平面二维面积缩放 $|\det\mathbf W_f|^2$；一旦某频点 $\mathbf W_f$ 趋向奇异或缩零，$|\det\mathbf W_f|\to 0$ 使该项飙向 $+\infty$，防止退化。

#### 跨频排列的两频点手算

为了直观感受式(8-7)中的全带二范数 $r_n(t)=\sqrt{\sum_f|y_{nf}(t)|^2}$ 如何自动对齐不同频点的说话人槽位，我们手算一个两频点、两帧的极简数字例。

**输入与口径**：设频点 $f_1$ 的槽位 $1,2$ 在两帧上的非负幅度包络分别为 $[2,\ 0.5]$（第 $1$ 帧强、第 $2$ 帧弱）与 $[0.5,\ 2]$（第 $1$ 帧弱、第 $2$ 帧强）；频点 $f_2$ 上也出现这两条包络，但未知归属。交换 $\mathbf W_f$ 两行不改变 $|\det\mathbf W_f|$，因此式(8-7)第二项对排列中立，只需比较第一项的全带范数之和 $C=\sum_{t=1}^2\sum_{n=1}^2\|\bar{\vec y}_n(t)\|_2$：

1. **包络同起同落对齐（$f_2$ 槽位 $1$ 配 $1$、$2$ 配 $2$）**：第 $1$ 帧两路宽带幅度为 $[2,2]$ 与 $[0.5,0.5]$，二范数为 $2\sqrt{2}$ 与 $1/\sqrt{2}$，单帧和为 $5/\sqrt{2}$；第 $2$ 帧对称相同，两帧总代价为：

    $$C_{\mathrm{aligned}}=2\cdot\frac{5}{\sqrt{2}}
    =5\sqrt{2}\approx7.071.$$

2. **跨频错配换人（将 $f_2$ 两槽位对调）**：每帧每路都变成一强一弱的 $[2,0.5]$ 或 $[0.5,2]$，四个二范数全为 $\sqrt{2^2+0.5^2}=\sqrt{4.25}$，总代价升至：

    $$C_{\mathrm{swapped}}=4\sqrt{4.25}\approx8.246>7.071.$$

无监督目标在不知道谁是男声 A、谁是女声 B 的情况下，清晰选出了代价更低（$7.071<8.246$）的对齐方案；反过来，一旦频点间发生类似 G07 第 4 段的排列反转，跨频范数代价就会跳高而被优化器排斥。几何原因是凹函数 $\sqrt{\cdot}$ 偏爱能量同强同弱地集中在一起，排斥强弱错开平摊；反之，若男声 A 与女声 B 完全同步启停，这一区分度便会下降（详见 [Ono，2011](https://doi.org/10.1109/ASPAA.2011.6082320)）。

**[★★ 进阶选读]** **从跨频目标走向免步长求解（AuxIVA 迭代投影推导）**：看清式(8-7)为何能自动对齐排列后，接下来看如何高效求解最优解混矩阵 $\mathbf W_f$。早期 IVA（Kim 等，2006）采用自然梯度法，记多频得分向量 $\vec\varphi_f(\vec y_t)$ 第 $n$ 元为 $y_{nf}(t)/r_n(t)$，按步长 $\mu>0$ 更新：

$$\mathbf W_f\leftarrow\mathbf W_f+\mu\left(\mathbf I_M-\frac{1}{T}\sum_{t=1}^T\vec\varphi_f(\vec y_t)\vec y_f(t)^H\right)\mathbf W_f.$$

由于语音不同频带动态范围很大，步长 $\mu$ 偏大易震荡发散，偏小则收敛极慢。AuxIVA 借助主化—最小化（MM，见[附录 C §18.4.4](18_appendix-advanced-math.md#sec-18-4-4)），把含根号的目标化为免步长的**迭代投影（Iterative Projection，IP）**。

在推广到一般 $M$ 通道前，先用 $M=2$ 的小矩阵 $\mathbf W=\begin{bmatrix}\vec w_1^H\\\vec w_2^H\end{bmatrix}=\begin{bmatrix}w_{11}^*&w_{12}^*\\w_{21}^*&w_{22}^*\end{bmatrix}$ 看清为什么逐行更新 $\mathbf W_f$ 时对行列式求导不会搅乱整张矩阵。固定第 $2$ 行，行列式就是第 $1$ 行的线性内积：

$$\begin{aligned}
\det\mathbf W &= w_{11}^*w_{22}^* - w_{12}^*w_{21}^* = \vec w_1^H\vec c_1,\\
\vec c_1 &= \begin{bmatrix}w_{22}^*\\-w_{21}^*\end{bmatrix}.
\end{aligned}$$

直接相乘可见 $\vec w_2^H\vec c_1 = w_{21}^*w_{22}^* - w_{22}^*w_{21}^* = 0$。也就是说，余子式向量 $\vec c_1$ 严格正交于已固定的第 $2$ 行，保持 $|\vec w_1^H\vec c_1|$ 足够大就能防止第 $1$ 行塌陷到第 $2$ 行上。下面把这一几何机制推广到一般 $M$ 通道，分三步完整推导：

1. **切线上界消去根号**：带根号的 $2\sqrt{\sum_f|y_{nf}|^2}$ 像一座弯曲圆顶，把所有频点死死拧在一起没法逐频求导；MM 算法的巧思是在当前迭代点给弯曲曲线盖上一条紧紧贴合的直线切线上界，把根号拆成可逐频求导的普通二次型——每压低一次直线上界，原弯曲目标也必然跟着下降。对任意 $u\ge 0$ 与 $u_0>0$，把差值配成完全平方即可验证上界不等式：

    $$\frac{u}{\sqrt{u_0}}+\sqrt{u_0}-2\sqrt{u}
    =\frac{(\sqrt{u}-\sqrt{u_0})^2}{\sqrt{u_0}}\ge 0
    \implies\ 2\sqrt{u}\le\frac{u}{\sqrt{u_0}}+\sqrt{u_0},$$

    当且仅当 $u=u_0$ 取等号。令旧输出宽带范数为 $\sqrt{u_0}=r_n^{\mathrm{old}}(t)>0$，并把模方改写为二次型 $|\vec w_{nf}^H\vec x_f(t)|^2=\vec w_{nf}^H\bigl(\vec x_f(t)\vec x_f^H(t)\bigr)\vec w_{nf}$。

    将 $u=\sum_f|\vec w_{nf}^H\vec x_f(t)|^2$ 代入并对 $t=1,\dots,T$ 求平均后，上界按频点解耦为 $\mathcal Q_{\mathrm{IVA},f}(\mathbf W_f)=\sum_{n=1}^M\vec w_{nf}^H\mathbf V_{nf}\vec w_{nf}-2\ln|\det\mathbf W_f|$（略去常数）；固定其余行仅更新第 $n$ 行时，子目标化为：

    $$\begin{aligned}
    \mathcal Q_{nf}(\vec w_{nf})&=\vec w_{nf}^H\mathbf V_{nf}\vec w_{nf}
    -2\ln|\det\mathbf W_f|,\\
    \mathbf V_{nf}&=\frac{1}{T}\sum_{t=1}^T
    \frac{1}{r_n^{\mathrm{old}}(t)}\vec x_f(t)\vec x_f^H(t),
    \end{aligned}$$

    其中 $\mathbf V_{nf}\in\mathbb{C}^{M\times M}$ 为以 $1/r_n^{\mathrm{old}}(t)$ 加权的厄米正定观测协方差。

2. **沿第 $n$ 行作拉普拉斯余子式展开**：固定 $\mathbf W_f$ 的其余 $M-1$ 行，仅更新第 $n$ 行 $\vec w_{nf}^H$。由式(8-6)知 $(\mathbf W_f)_{nm}=(\vec w_{nf})_m^*$，沿第 $n$ 行展开行列式得：

    $$\det\mathbf W_f=\sum_{m=1}^M(\mathbf W_f)_{nm}C_{nm}=\vec w_{nf}^H\vec c_n,$$

    其中 $\vec c_n=[C_{n1},\dots,C_{nM}]^\top$ 是第 $n$ 行未取共轭的代数余子式列向量，恰好等于伴随矩阵 $\operatorname{adj}(\mathbf W_f)$ 的第 $n$ 列，它只依赖其余 $M-1$ 行。记更新第 $n$ 行前的矩阵为 $\mathbf W_f^{\mathrm{old}}$，由伴随恒等式 $\mathbf W_f^{\mathrm{old}}\operatorname{adj}(\mathbf W_f^{\mathrm{old}})=(\det\mathbf W_f^{\mathrm{old}})\mathbf I_M$ 提取第 $n$ 列，得：

    $$\mathbf W_f^{\mathrm{old}}\vec c_n = (\det\mathbf W_f^{\mathrm{old}})\,\vec e_n.$$

    这表明其余任意行 $m'\ne n$ 与 $\vec c_n$ 内积均为 $0$，而第 $n$ 行与 $\vec c_n$ 内积等于 $\det\mathbf W_f^{\mathrm{old}}$（不要给 $C_{nm}$ 误加共轭星号，否则复矩阵异行正交性会失效）。

3. **Wirtinger 驻点与余子式显式消去**：写 $-2\ln|\det\mathbf W_f|=-\ln\bigl((\vec w_{nf}^H\vec c_n)(\vec c_n^H\vec w_{nf})\bigr)$ 避开复对数支割。由[第 0 章 §0.4.1 式(0-30)](00_math-foundations.md#sec-0-4-1)，对 $\vec w_{nf}^*$ 求偏导时 $\vec w_{nf}$ 视作常量，故 $\partial(\vec w_{nf}^H\vec c_n)/\partial\vec w_{nf}^*=\vec c_n$、$\partial(\vec c_n^H\vec w_{nf})/\partial\vec w_{nf}^*=\vec 0$；由链式法则先写出完整分式再约去 $\vec c_n^H\vec w_{nf}$：

    $$\begin{aligned}
    \frac{\partial \mathcal Q_{nf}}{\partial\vec w_{nf}^*}
    &=\mathbf V_{nf}\vec w_{nf}
     -\frac{(\vec c_n^H\vec w_{nf})\,\vec c_n}
      {(\vec w_{nf}^H\vec c_n)(\vec c_n^H\vec w_{nf})}
     =\mathbf V_{nf}\vec w_{nf}-\frac{\vec c_n}{\vec w_{nf}^H\vec c_n}
     =\vec 0 \\
    \implies\quad \mathbf V_{nf}\vec w_{nf}
    &=\frac{\vec c_n}{\vec w_{nf}^H\vec c_n}.
    \end{aligned}$$

    将上式两边左乘 $\vec w_{nf}^H$，右侧约化为 $1$，得到加权二次型归一化条件 $\vec w_{nf}^H\mathbf V_{nf}\vec w_{nf}=1$。再从上式看出解向量 $\vec w_{nf}$ 必平行于 $\mathbf V_{nf}^{-1}\vec c_n$。为了完全免算余子式 $\vec c_n$，定义比例方向向量 $\vec u=\frac{1}{\det\mathbf W_f^{\mathrm{old}}}\mathbf V_{nf}^{-1}\vec c_n$，并用 $\mathbf W_f^{\mathrm{old}}\mathbf V_{nf}$ 左乘：

    $$\begin{aligned}
    \mathbf W_f^{\mathrm{old}}\mathbf V_{nf}\vec u
    &=\frac{1}{\det\mathbf W_f^{\mathrm{old}}}\mathbf W_f^{\mathrm{old}}\mathbf V_{nf}\mathbf V_{nf}^{-1}\vec c_n \\
    &=\frac{1}{\det\mathbf W_f^{\mathrm{old}}}\mathbf W_f^{\mathrm{old}}\vec c_n
    =\vec e_n.
    \end{aligned}$$

    最后将 $\vec u$ 按 $\vec w_{nf}=\vec u/\sqrt{\vec u^H\mathbf V_{nf}\vec u}$ 归一化即满足 $\vec w_{nf}^H\mathbf V_{nf}\vec w_{nf}=1$。由于目标只依赖 $|\det\mathbf W_f|$，$\vec w_{nf}$ 允许相差任意单位模相位因子 $e^{\mathrm{j}\theta}$，复标量 $\det\mathbf W_f^{\mathrm{old}}$ 的相角可在归一化时忽略。

做一句退化极限与量纲自检：当 $\mathbf W_f^{\mathrm{old}}=\mathbf I_M$ 且 $\mathbf V_{nf}=\mathbf I_M$ 时，上式给出 $\vec u=\vec e_n$、$\vec w_{nf}=\vec e_n$，保持单位正交不变；在单位尺度拉普拉斯先验下，$y_{nf}(t)$ 与 $r_n(t)$ 均无量纲，故 $\mathbf V_{nf}$ 具输入功率量纲 $[x]^2$、$\vec w_{nf}$ 具幅度倒数量纲 $[x]^{-1}$，二次型 $\vec w_{nf}^H\mathbf V_{nf}\vec w_{nf}=1$ 严格无量纲。由此汇总出式(8-8)的四步 IP 更新（$t=1,\dots,T$）：

$$\begin{aligned}
r_n(t)&=\sqrt{\sum_f|y_{nf}(t)|^2},\\
\mathbf V_{nf}&=\frac{1}{T}\sum_{t=1}^{T}
\frac{1}{r_n(t)}\vec x_f(t)\vec x_f^H(t),\\
\vec u&=(\mathbf W_f\mathbf V_{nf})^{-1}\vec e_n,\\
\vec w_{nf}&=\frac{\vec u}{\sqrt{\vec u^H \mathbf V_{nf}\vec u}}.
\end{aligned}\tag{8-8}$$

**公式逐项代读**（MM 切线上界单调下降的几何画面见[附录 C §18.4.4 图 122(a)](18_appendix-advanced-math.md#sec-18-4-4)）：

- 第 1 行 $r_n(t)$：第 $n$ 路在第 $t$ 帧的跨频总包络，作为本轮给各帧加权的标尺。
- 第 2 行 $\mathbf V_{nf}\in\mathbb{C}^{M\times M}$：以 $1/r_n(t)$ 加权的观测协方差，目标发声较弱的帧权重更大，迫使滤波器把其余干扰源压向零陷。
- 第 3 行 $\vec u$：无需显式计算余子式，直接通过线性求解得到与其余 $M-1$ 行保持加权正交的新解混方向。
- 第 4 行 $\vec w_{nf}$：把新方向按加权二次型归一至 $\vec w_{nf}^H\mathbf V_{nf}\vec w_{nf}=1$，达到本轮代理上界的最小值。乘上任意单位模相位因子仍会得到同样的最小值。

**迷你 $2\times 2$ 手算直觉与正交验证**：若双麦当前 $\mathbf W=\mathbf I_2$、加权协方差 $\mathbf V=[2,1;\ 1,2]$，解 $\mathbf W\mathbf V\vec u=\vec e_1$ 得 $\vec u=[2/3,-1/3]^\top$，按加权二次型分母 $\sqrt{2/3}$ 归一得到 $\vec w_1=[\sqrt{2/3},\ -1/\sqrt{6}]^\top\approx[0.8165,\ -0.4082]^\top$。

核对可知 $\vec w_1^\top\mathbf V\vec w_1=1$ 而欧氏模方仅 $5/6$——IP 锁住的是加权输出功率为 $1$，而非单位欧氏长度。

接着走完第 $2$ 行完成几何正交验证：把 $\vec w_1^\top$ 写回 $\mathbf W$ 第 $1$ 行后，解 $\mathbf W\mathbf V\vec u_2=\vec e_2$ 得 $\vec u_2=[0,1/2]^\top$，归一得 $\vec w_2=[0,1/\sqrt{2}]^\top$；代入验算 $\vec w_1^\top\mathbf V\vec w_2=[\sqrt{2/3},-1/\sqrt{6}][1/\sqrt{2},\sqrt{2}]^\top=1/\sqrt{3}-1/\sqrt{3}=0$，两路输出在 $\mathbf V$ 度量下严格正交、串音清零（复数写回见[E08-07](#e08-07) 与 [E08-10](#e08-10)）。

实现式(8-8)时有两条工程规则：第一，第三步调用线性方程求解器解 $(\mathbf W_f\mathbf V_{nf})\vec u=\vec e_n$，不显式求逆；第二，每算完一个源 $n$ 的列向量 $\vec w_{nf}$，应立刻取共轭转置 $\vec w_{nf}^H$ 写回 $\mathbf W_f$ 第 $n$ 行，再用新矩阵解下一个源 $n+1$。若并行读取旧矩阵更新所有行，会破坏余子式跨行正交性；各开源库在分母因子 $2r_n(t)$ 与 $r_n(t)$ 上的差异见[盲分离源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#bss)与 [Ono，2011](https://doi.org/10.1109/ASPAA.2011.6082320)。

需要注意的是，IP 更新要求 $\mathbf V_{nf}\succ\mathbf 0$ 且 $\mathbf W_f$ 可逆；当两说话人空间共线或长段静音导致 $\mathbf V_{nf}$ 秩亏时，线性方程奇异，需施加对角加载或跳过更新。

为加速单行顺序投影（常称 **IP1**），Ono（IWAENC 2012）与 [Nakashima 等（EUSIPCO 2020）](https://doi.org/10.23919/Eusipco47968.2020.9287508) 提出了同时更新两行的**成对迭代投影（IP2）**：固定其余 $M-2$ 行，将两行联合更新化为 $2\times 2$ 广义特征值问题闭式求解，通常能以更少轮数收敛至同等分离精度。

在进入更快速的 ISS 更新以及 ILRMA、OverIVA 变体之前，先看下面的图 151，把三大统计盲分离模型的建模机理一次并排看清：

![图151：三大统计盲源分离核心机理对比（AuxIVA 跨频包络耦合、ILRMA 低秩音色基与 OverIVA 背景子空间）](../figures/fig151_auxiva_ilrma_overiva_models.png)

自左向右读图 151。图中谱基 $\mathbf T_n$ 与本文式(8-10)同符号，图内激活 $\mathbf V_n$、秩 $R$ 与帧下标 $\ell$ 分别对应下文正文记号 $\mathbf H_n$、$K$ 与 $t$：

- **图 151(a) AuxIVA**：把单频 ICA 各自乱排的频带 $f_1$～$f_5$ 绑进同一个全带包络 $r_n(t)$，靠男声 A 与女声 B 不同的发言起伏自然锁住跨频排列，但遇上两人严格同步开口时区分度下降。
- **图 151(b) ILRMA**：把每位说话人的功率谱拆成少数音色模板 $\mathbf T_n$ 与时间激活的乘积，靠男声低基频模板与女声高频共振峰模板的音色差异破解同步开口难题，前提仍是确定混合 $M=N$。
- **图 151(c) OverIVA**：在 $M>N$ 的多麦阵上，只对上方 $N$ 路目标行做非高斯 IVA 迭代，下方 $M-N$ 行交由闭式正交补 $[\mathbf J_f,\ -\mathbf I_{M-N}]$ 吸收弥散混响与环境底噪。

#### 迭代源导向（ISS）与流式在线盲分离 [★★ 进阶选读]

按式(8-8)显式累加 $M$ 张矩阵 $\mathbf V_{nf}$ 并求解 $M$ 次线性方程组，单频点扫完一轮的开销为 $O(TM^3+M^4)$，在大阵列上很沉重。**迭代源导向（Iterative Source Steering，ISS；[Scheibler 与 Ono，ICASSP 2020](https://doi.org/10.1109/ICASSP40776.2020.9053556)）**的几何本质非常直接——就是把第 $k$ 路输出 $y_{kf}(t)$ 当作当前基底，对其他每一路输出执行一次**加权格拉姆—施密特（Gram–Schmidt）正交消去**，减去恰当倍数的 $y_{kf}(t)$ 以抹掉加权串音，同时把第 $k$ 路自身缩放到单位加权功率，全程无需矩阵求逆。

具体地，在第 $k$ 步（$k=1,\dots,M$），用复导向向量 $\vec v_k=[v_{1k},\dots,v_{Mk}]^\top\in\mathbb{C}^{M\times 1}$ 对 $\mathbf W_f$ 的**全部 $M$ 行同时作秩一修正**：

$$\mathbf W_f^{\mathrm{new}}=\mathbf W_f-\vec v_k\vec w_{kf}^H
=\bigl(\mathbf I_M-\vec v_k\vec e_k^\top\bigr)\mathbf W_f.$$

以 $M=2$、$k=1$ 为例，左乘因子为 $\mathbf I_2-\vec v_1\vec e_1^\top=\begin{bmatrix}1-v_{11}&0\\-v_{21}&1\end{bmatrix}$。一眼就能看出它的行列式是 $1-v_{11}$，完全不含非对角元 $v_{21}$——第 $1$ 行只负责缩放，第 $2$ 行则减去 $v_{21}$ 倍的第 $1$ 行。

下面对任意 $M$ 通道逐步展开推导：

1. **矩阵行列式引理解耦对角与非对角项**：由矩阵行列式引理 $\det(\mathbf I_M+\vec a\vec b^\top)=1+\vec b^\top\vec a$（见[附录 C §18.3.2](18_appendix-advanced-math.md#sec-18-3-2)），立即化简新行列式：

    $$\det(\mathbf I_M-\vec v_k\vec e_k^\top)=1-\vec e_k^\top\vec v_k=1-v_{kk}.$$

    因此 $\ln|\det\mathbf W_f^{\mathrm{new}}|=\ln|1-v_{kk}|+\ln|\det\mathbf W_f|$ 只依赖单个标量 $v_{kk}$，与全部 $M-1$ 个非对角元 $v_{nk}\ (n\ne k)$ 彻底解耦。

2. **分情形最小化二次型辅助代价**：更新后第 $n$ 行为 $(\vec w_{nf}^{\mathrm{new}})^H=\vec w_{nf}^H-v_{nk}\vec w_{kf}^H$，对应列向量为 $\vec w_{nf}^{\mathrm{new}}=\vec w_{nf}-v_{nk}^*\vec w_{kf}$。
    - **非对角项（$n\ne k$）**：行列式项不含 $v_{nk}$，只需最小化加权二次型：

      $$\begin{aligned}
      f_n(v_{nk})&=(\vec w_{nf}-v_{nk}^*\vec w_{kf})^H
        \mathbf V_{nf}(\vec w_{nf}-v_{nk}^*\vec w_{kf}) \\
      &=\vec w_{nf}^H\mathbf V_{nf}\vec w_{nf}
        -v_{nk}\vec w_{kf}^H\mathbf V_{nf}\vec w_{nf} \\
      &\quad -v_{nk}^*\vec w_{nf}^H\mathbf V_{nf}\vec w_{kf}
        +|v_{nk}|^2\vec w_{kf}^H\mathbf V_{nf}\vec w_{kf}.
      \end{aligned}$$

      令关于 $v_{nk}^*$ 的 Wirtinger 偏导 $-\vec w_{nf}^H\mathbf V_{nf}\vec w_{kf}+v_{nk}(\vec w_{kf}^H\mathbf V_{nf}\vec w_{kf})=0$，解得加权正交消元系数 $v_{nk}=(\vec w_{nf}^H\mathbf V_{nf}\vec w_{kf})/(\vec w_{kf}^H\mathbf V_{nf}\vec w_{kf})$。

    - **对角项（$n=k$）**：记 $s_k=\vec w_{kf}^H\mathbf V_{kf}\vec w_{kf}>0$、$\beta=|1-v_{kk}|>0$，目标简化为 $\beta^2 s_k-2\ln\beta$。求导 $2\beta s_k-2/\beta=0$ 解得 $\beta=s_k^{-1/2}$，取正实尺度 $1-v_{kk}=s_k^{-1/2}$ 得到 $v_{kk}=1-s_k^{-1/2}$。

3. **输出域内积等价，彻底省去构造 $\mathbf V_{nf}$**：将 $\mathbf V_{nf}=\frac{1}{T}\sum_{t=1}^T r_n(t)^{-1}\vec x_f(t)\vec x_f^H(t)$ 与 $y_{nf}(t)=\vec w_{nf}^H\vec x_f(t)$ 代入双线性型：

    $$\begin{aligned}
    \vec w_{nf}^H\mathbf V_{nf}\vec w_{kf}
    &=\frac{1}{T}\sum_{t=1}^T r_n(t)^{-1}
      \bigl(\vec w_{nf}^H\vec x_f(t)\bigr)
      \bigl(\vec x_f^H(t)\vec w_{kf}\bigr) \\
    &=\frac{1}{T}\sum_{t=1}^T r_n(t)^{-1}\,y_{nf}(t)\,y_{kf}^*(t).
    \end{aligned}$$

    同理 $\vec w_{kf}^H\mathbf V_{nf}\vec w_{kf}=\frac{1}{T}\sum_{t=1}^T r_n(t)^{-1}|y_{kf}(t)|^2$，且 $n\ne k$ 的比值中因子 $1/T$ 上下约去。

于是 ISS 单步更新完全在输出域以 $O(TM+M^2)$ 运算完成（矩阵更新部分仅 $O(M^2)$）：

$$\begin{aligned}
v_{nk}&=\begin{cases}
\dfrac{\sum_{t=1}^T r_n(t)^{-1}\,y_{nf}(t)\,y_{kf}^*(t)}
  {\sum_{t=1}^T r_n(t)^{-1}\,|y_{kf}(t)|^2},& n\ne k,\\
1-\left(\dfrac{1}{T}\sum_{t=1}^T
  \dfrac{|y_{kf}(t)|^2}{r_k(t)}\right)^{-1/2},& n=k,
\end{cases}\\
\mathbf W_f&\leftarrow\mathbf W_f-\vec v_k\vec w_{kf}^H,\qquad
\vec y_f(t)\leftarrow\vec y_f(t)-\vec v_k\,y_{kf}(t).
\end{aligned}\tag{8-9}$$

逐项验证式(8-9)：对所有 $n\ne k$，新输出 $y_{nf}^{\mathrm{new}}(t)=y_{nf}(t)-v_{nk}y_{kf}(t)$ 严格满足加权正交 $\sum_t r_n(t)^{-1}y_{nf}^{\mathrm{new}}(t)y_{kf}^*(t)=0$，这正是加权内积空间里的 Gram–Schmidt 投影消元；对 $n=k$，新行满足归一化 $(\vec w_{kf}^{\mathrm{new}})^H\mathbf V_{kf}\vec w_{kf}^{\mathrm{new}}=1$。

**迷你 $2\times 2$ 收敛直觉**：在给定双麦复加权协方差（精确最优代价 $\mathcal Q^\star\approx 4.396136$）上，零求逆 ISS 仅凭内积和秩一减法，首轮即将代价从 $8.000$ 压至 $4.412$，第 $2$ 轮已达 $4.39614$，第 $5$ 轮与 IP 精确重合到 $10^{-14}$ 以内（完整手算与五轮对照见[练习 E08-27](#e08-27)）。

从总复杂度看，式(8-9)扫完 $M$ 路在每个频点仅需 $O(TM^2+M^3)$，较显式构造 $\mathbf V_{nf}$ 的 IP（$O(TM^3+M^4)$）降低了一个 $M$ 因子。若如练习 [E08-27](#e08-27) 那样从已给定的稠密协方差出发，ISS 省去线性求解但逐路矩阵—向量乘仍为 $O(M^4)$。本书锁定的 `pyroomacoustics` 版 `auxiva` 采用 IP，`ssspy` 的 AuxIVA 另提供 ISS。

在线 AuxIVA-ISS 用带遗忘因子 $\alpha\in[0,1)$ 的递推式维护加权协方差，再计算 ISS 系数更新解混矩阵。[Nakashima 与 Ono（APSIPA ASC 2022）](https://doi.org/10.23919/APSIPAASC55919.2022.9979837) 在三说话人仿真中验证了单源突移场景：已知移动源索引时可只沿该索引执行导向更新。

在退化边界上，若第 $k$ 路输出在统计窗内静默导致分母 $\sum_t r_n(t)^{-1}|y_{kf}(t)|^2\to 0$，或在线遗忘因子 $\alpha$ 过小引发协方差波动，ISS 须设置正能量地板并跳过退化通道更新。

#### ILRMA 的功率模型与交替更新

**ILRMA（独立低秩矩阵分析，Independent Low-Rank Matrix Analysis）**。回到客厅场景：如果左男声 A 与右女声 B 恰好在完全相同的秒数一起开口、一起停顿，仅靠跨频包络同起同落的 AuxIVA 就会失去部分区分线索。ILRMA 引入更精细的声学先验——**音色模板**：男声基音偏低（约 $120\ \mathrm{Hz}$）、低频共振峰厚重，女声基音较高（约 $240\ \mathrm{Hz}$）、中高频谐波明亮，即便两人同步开口，各自的频谱形状也截然不同。ILRMA 用低秩非负矩阵分解（NMF）同时拟合每位说话人的功率谱与解混矩阵 $\mathbf W_f$（机理对照见图 151(b)）。

为与 §8.4 的 cACGMM 空间形状矩阵 $\mathbf B_n$ 严格区分，本章将第 $n$ 个声源的非负**谱基（音色模板）矩阵**统一记为 $\mathbf T_n\in\mathbb{R}_+^{F\times K}$。它的每一列刻画一张跨频谱模板（如某元音共振峰或清擦音高频带），时间激活矩阵 $\mathbf H_n\in\mathbb{R}_+^{K\times T}$ 的对应行记录该模板在各帧的强弱起伏。

两者相乘即可用极少数基数 $K$ 还原谐波共变结构——例如 $2\times 2$ 模板 $[1,0.2;\ 0.5,1]$ 乘以两帧激活 $[2,0.5;\ 0.1,3]$，直接算出预测功率谱 $[2.02,1.10;\ 1.10,3.25]$（完整手算见[练习 E08-08](#e08-08)）。

记谱基编号 $k=1,\dots,K$、帧号 $t=1,\dots,T$，预测功率谱矩阵 $\mathbf\Lambda_n=\mathbf T_n\mathbf H_n\in\mathbb{R}_+^{F\times T}$ 的第 $(f,t)$ 元 $\lambda_{nft}>0$ 写为：

$$\lambda_{nft}=\sum_{k=1}^K T_{nfk}H_{nkt}.\tag{8-10}$$

式(8-10)天然自带一把“跨频音色激活锁”：同一说话人的全部频点 $f$ 共用同一套时间激活系数 $H_{nkt}$。每当第 $k$ 个音色模板在第 $t$ 帧亮起，它的基频与所有高次泛音就在全频带上被同一个 $H_{nkt}$ 同步拉高，从而像拉链一样把跨频排列锁死，防止频带乱串。

假设各源在每个时频点独立服从零均值圆对称复高斯分布 $y_{nft}\sim\mathcal{CN}(0,\lambda_{nft})$，即密度为 $(\pi\lambda_{nft})^{-1}\exp(-|y_{nft}|^2/\lambda_{nft})$。连同雅可比项 $|\det\mathbf W_f|^2$ 对全部 $T$ 帧取负对数求和（此处未除以 $T$，故雅可比项保留因子 $-2T$）并略去常数，得 ILRMA 全局目标：

$$\begin{aligned}
J_{\mathrm{ILRMA}}&=\sum_{n,f,t}\Bigl(
\frac{|y_{nft}|^2}{\lambda_{nft}}+\ln\lambda_{nft}\Bigr)\\
&\quad-2T\sum_f\ln|\det \mathbf W_f|.
\end{aligned}\tag{8-11}$$

与第 7 章 §7.2 一样，实波形 STFT 的直流与偶数长度奈奎斯特频点为实数，工程软件对全频带统一优化式(8-11)属于工作准则近似（后文 MNMF 与 FastMNMF 同理）。

ILRMA 每轮交替更新空间解混器与 NMF 因子：

- **固定 $\lambda_{nft}$ 更新 $\mathbf W_f$**：将式(8-11)整体除以 $T$ 后，关于 $\mathbf W_f$ 的结构与 AuxIVA 辅助函数同构；区别仅在于逆方差权重 $1/\lambda_{nft}$ 同时随频点 $f$ 与帧 $t$ 变化，只需将式(8-8)或式(8-9)中的 $1/r_n(t)$ 换成 $1/\lambda_{nft}$，即可直接复用 IP 或 ISS。
- **固定 $\mathbf W_f$ 更新 $\mathbf T_n$ 与 $\mathbf H_n$**：记当前输出功率 $P_{nft}=|y_{nft}|^2$。完整的板仓—斋藤（Itakura–Saito，IS）散度为 $D_{\mathrm{IS}}(P\|\lambda)=P/\lambda-\ln(P/\lambda)-1=(P/\lambda+\ln\lambda)-(\ln P+1)$（见[附录 C §18.5.1 式(18-12)](18_appendix-advanced-math.md#sec-18-5-1)）；当 $P>0,\lambda>0$ 且固定观测时，末尾常数 $-\ln P-1$ 不影响寻优，故最小化式(8-11)的谱项严格等价于按源最小化 IS 散度。在 $P=0$ 的频格，复高斯谱项为有限的 $\ln\lambda$，而 IS 散度发散；有精确零值时可以直接优化式(8-11)，也可以说明对观测功率使用的正地板及其影响。

IS 散度在音频建模中尤为宝贵，因为它具备**尺度不变性**：对任意正倍数 $c>0$ 恒有 $D_{\mathrm{IS}}(cP\|c\lambda)=D_{\mathrm{IS}}(P\|\lambda)$。这使得能量相差数十分贝的高频弱清辅音与低频强元音享有同等相对拟合权重，不会像欧氏均方误差那样被强低频彻底淹没。其逐元素乘性更新法则为：

$$\begin{aligned}
\mathbf U_n&=\mathbf P_n\oslash\mathbf\Lambda_n^2,\qquad
\mathbf D_n=\mathbf 1\oslash\mathbf\Lambda_n,\\
\mathbf T_n&\leftarrow\mathbf T_n\odot
\sqrt{(\mathbf U_n\mathbf H_n^\top)
\oslash(\mathbf D_n\mathbf H_n^\top)},\\
\mathbf H_n&\leftarrow\mathbf H_n\odot
\sqrt{(\mathbf T_n^\top\mathbf U_n)
\oslash(\mathbf T_n^\top\mathbf D_n)}.
\end{aligned}\tag{8-12}$$

**公式逐项代读**（式中 $\odot$、$\oslash$、平方与根号均逐元素运算，并置为矩阵乘法）：

- $\mathbf P_n\in\mathbb{R}_+^{F\times T}$ 为当前输出功率谱（元素 $|y_{nft}|^2$），$\mathbf\Lambda_n=\mathbf T_n\mathbf H_n\in\mathbb{R}_+^{F\times T}$ 为 NMF 预测功率谱。
- $\mathbf U_n$ 与 $\mathbf D_n$ 分别是 IS 散度梯度的负、正系数矩阵，当预测精确匹配 $\mathbf\Lambda_n=\mathbf P_n$ 时两者相等、更新因子等于 $1$。
- 执行时应**先更新 $\mathbf T_n$，立即重算 $\mathbf\Lambda_n=\mathbf T_n\mathbf H_n$ 并刷新 $\mathbf U_n,\mathbf D_n$，再更新 $\mathbf H_n$**。在 $2\times 2$ 观测功率 $[1,1;\ 9,9]$ 上做这样一轮交替，谱基先拉成 $[1,3]^\top$、激活再升到 $[\sqrt{2},\sqrt{2}]$，单轮代价即从 $20$ 稳步降至 $10.20$ 再到 $9.24$（完整手算见[练习 E08-13](#e08-13)）。

**[★★ 进阶选读]** **为什么式(8-12)的乘性因子外面套了一层平方根号 $\sqrt{\cdot}$？**

固定正观测后，高斯谱项 $P/\lambda+\ln\lambda$ 由一凸（$1/\lambda$）一凹（$\ln\lambda$）两项拉锯构成。以单个时频点上只有 $K=2$ 个谱基的情形为例，旧预测功率为 $\lambda^{\mathrm{old}}=T_1^{\mathrm{old}}H_1+T_2^{\mathrm{old}}H_2$。

取两个谱基的当前贡献均严格为正，定义其占比权重 $\phi_1=T_1^{\mathrm{old}}H_1/\lambda^{\mathrm{old}}$、$\phi_2=T_2^{\mathrm{old}}H_2/\lambda^{\mathrm{old}}$（满足 $\phi_1+\phi_2=1$），就能把求和拆成凸组合 $T_1H_1+T_2H_2=\phi_1\frac{T_1H_1}{\phi_1}+\phi_2\frac{T_2H_2}{\phi_2}$，让琴生（Jensen）不等式把两个未知数彻底分开。

下面省略源号 $n$、固定 $\mathbf H$，记旧预测 $\lambda_{ft}^{\mathrm{old}}=\sum_{k=1}^K T_{fk}^{\mathrm{old}}H_{kt}>0$ 与凸权重 $\phi_{fkt}=T_{fk}^{\mathrm{old}}H_{kt}/\lambda_{ft}^{\mathrm{old}}$（满足 $\sum_{k=1}^K\phi_{fkt}=1$），分三步推导 $\mathbf T$ 的开方更新：

1. **凸倒数项用 Jensen 不等式拆分**：因 $u\mapsto 1/u$ 在 $u>0$ 上严格凸，将分母写成以 $\phi_{fkt}$ 为权重的凸组合，得：

    $$\begin{aligned}
    \frac{1}{\sum_{k=1}^K T_{fk}H_{kt}}
    &=\frac{1}{\sum_{k=1}^K \phi_{fkt}\left(\dfrac{T_{fk}H_{kt}}{\phi_{fkt}}\right)}
    \le\sum_{k=1}^K\phi_{fkt}\cdot\frac{\phi_{fkt}}{T_{fk}H_{kt}}
    =\sum_{k=1}^K\frac{\phi_{fkt}^2}{T_{fk}H_{kt}}.
    \end{aligned}$$

    当 $T_{fk}=T_{fk}^{\mathrm{old}}$ 时取等号。把 $\phi_{fkt}=T_{fk}^{\mathrm{old}}H_{kt}/\lambda_{ft}^{\mathrm{old}}$ 代入并乘以 $P_{ft}$，得到：

    $$\begin{aligned}
    \frac{P_{ft}}{\lambda_{ft}}
    &\le\sum_{k=1}^K\frac{P_{ft}}{(\lambda_{ft}^{\mathrm{old}})^2}
      (T_{fk}^{\mathrm{old}})^2 H_{kt}\,\frac{1}{T_{fk}}.
    \end{aligned}$$

2. **凹对数项用一阶切线上界拆分**：因 $u\mapsto\ln u$ 严格凹，在 $\lambda_{ft}^{\mathrm{old}}$ 处取切线上界：

    $$\ln\lambda_{ft}\le\ln\lambda_{ft}^{\mathrm{old}}+\frac{\lambda_{ft}-\lambda_{ft}^{\mathrm{old}}}{\lambda_{ft}^{\mathrm{old}}}
    =\sum_{k=1}^K\frac{H_{kt}}{\lambda_{ft}^{\mathrm{old}}}T_{fk}+\mathrm{const}.$$

3. **逐元素求驻点**：将两项上界对 $t=1,\dots,T$ 求和，辅助目标按 $(f,k)$ 完全解耦为单变量函数 $g(T_{fk})=c_1/T_{fk}+c_2 T_{fk}$，其中

    $$\begin{aligned}
    c_1&=(T_{fk}^{\mathrm{old}})^2\sum_{t=1}^T\frac{P_{ft}}{(\lambda_{ft}^{\mathrm{old}})^2}H_{kt}
       =(T_{fk}^{\mathrm{old}})^2[\mathbf U\mathbf H^\top]_{fk},\\
    c_2&=\sum_{t=1}^T\frac{1}{\lambda_{ft}^{\mathrm{old}}}H_{kt}
       =[\mathbf D\mathbf H^\top]_{fk}.
    \end{aligned}$$

    令 $g'(T_{fk})=-c_1/T_{fk}^2+c_2=0$ 并取正算术平方根，就推导出式(8-12)的开方乘性更新：

    $$T_{fk}^{\mathrm{new}}=\sqrt{\frac{c_1}{c_2}}
    =T_{fk}^{\mathrm{old}}\sqrt{\frac{[\mathbf U\mathbf H^\top]_{fk}}{[\mathbf D\mathbf H^\top]_{fk}}}.$$

自检固定点：若模型已精确匹配功率（$\lambda_{ft}^{\mathrm{old}}=P_{ft}$），则 $U_{ft}=1/\lambda_{ft}^{\mathrm{old}}=D_{ft}$，根号内比值为 $1$，参数保持不动。按同样三步交换 $\mathbf T$ 与 $\mathbf H^\top$ 的角色，就能得到 $\mathbf H$ 的更新式。

数值实现时需留意两个退化点：乘性更新一旦某元素初始化为 $0$ 就会永久锁死在 $0$，且分母含 $\lambda_{ft}^2$，实践中须采用严格正随机初始化并设置正功率地板。

#### MNMF 的满秩模型与维纳重构 [★★ 进阶选读]

**MNMF（多通道非负矩阵分解，Multichannel NMF）**。AuxIVA 与 ILRMA 都假设存在可逆方阵 $\mathbf W_f$ 将点声源切开。一旦遇到**欠定混合**（例如客厅里 $2$ 支麦同时录男声 A、女声 B 和第三位访客 C，$N>M$）或强混响使单源空间协方差不再秩一，方阵解混便会失效。MNMF 放弃解混矩阵 $\mathbf W_f$，直接在观测域为每个声源的多麦源图像 $\vec c_{nft}\in\mathbb{C}^{M\times 1}$ 建立**满秩空间协方差生成模型**。

假设不同源图像独立，第 $n$ 个源在 $(f,t)$ 服从零均值复高斯分布 $\vec c_{nft}\sim\mathcal{CN}(\vec 0,\mathbf R_{nft})$，协方差拆成低秩 NMF 功率 $\lambda_{nft}$ 与时不变 $M\times M$ 满秩正定空间矩阵 $\mathbf G_{nf}$ 的乘积。工程上常约束 $\operatorname{tr}(\mathbf G_{nf})=1$ 或 $M$，以消除与 $\lambda_{nft}$ 的标量缩放歧义。混合观测 $\vec x_{ft}=\sum_{n=1}^N\vec c_{nft}$ 的总协方差等于各源协方差之和，负对数似然目标为：

$$\begin{gathered}
\mathbf R_{nft}=\lambda_{nft}\mathbf G_{nf},\qquad
\mathbf R_{ft}=\sum_n\mathbf R_{nft},\\
\vec x_{ft}\sim\mathcal{CN}(\vec 0,\mathbf R_{ft}),\\
J_{\mathrm{MNMF}}=\sum_{f,t}\bigl(\ln\det \mathbf R_{ft}
+\vec x_{ft}^H \mathbf R_{ft}^{-1}\vec x_{ft}\bigr).
\end{gathered}\tag{8-13}$$

式(8-13)解除了 $N=M$ 限制，可处理欠定混合，但参数量大且强非凸，实践中高度依赖 AuxIVA/ILRMA 预热或方向初始化。练习 [E08-14](#e08-14) 证明，单时频点上相同总协方差 $\mathbf R_{ft}$ 存在无穷多种源拆分；跨频低秩谱基与共享空间矩阵能缩小可行解集，但本身并不普遍保证唯一分解。

参数收敛后，MNMF 用高斯后验条件均值 $\mathbb{E}[\vec c_{nft}\mid\vec x_{ft}]$——即**多通道维纳滤波（MWF）**——重构第 $n$ 个源在全部 $M$ 支麦克风上的源图像：

$$\begin{aligned}
\hat{\vec c}_{nft}&=\mathbf R_{nft}
\mathbf R_{ft}^{-1}\vec x_{ft}.
\end{aligned}\tag{8-14}$$

退化到单麦（$M=1$）就能一眼看懂式(8-14)：此时矩阵化为标量，式(8-14)正是熟悉的“按功率占比分蛋糕”公式 $\hat c_{nft}=\frac{\lambda_{nft}}{\sum_{n'}\lambda_{n'ft}}x_{ft}$；升到多麦后，只是把标量比例推广成按各源空间协方差方向切分混合向量的矩阵版本。

数值计算时应先解 $\mathbf R_{ft}\vec u=\vec x_{ft}$ 再左乘 $\mathbf R_{nft}$（两矩阵一般不可交换），再取第 $r$ 元作为参考麦分离谱。由于 $\sum_n\mathbf R_{nft}=\mathbf R_{ft}$，恒有 $\sum_n\hat{\vec c}_{nft}=\vec x_{ft}$——相加等于混合只是维纳滤波的代数恒等式，不能作为分离准确的证据（原始公式见 [FastMNMF 论文 §II-A 式(1)～(4)](https://www.eurasip.org/Proceedings/Eusipco/eusipco2019/Proceedings/papers/1570533283.pdf)）。

#### FastMNMF 的共同合同对角化 [★★★ 专题深化]

原版 MNMF 之所以运算缓慢，是因为 $\lambda_{nft}$ 随每帧变化，总协方差 $\mathbf R_{ft}=\sum_n\lambda_{nft}\mathbf G_{nf}$ 在每个 $(f,t)$ 格点都是不同的 $M\times M$ 稠密矩阵，每轮迭代需要 $F\times T$ 次 $O(M^3)$ 求逆。

**FastMNMF** 用一条简洁的代数约束消除了这一瓶颈：假设在固定频点 $f$ 上，所有 $N$ 个源的空间矩阵 $\mathbf G_{1f},\dots,\mathbf G_{Nf}$ 能被**同一个可逆矩阵 $\mathbf Q_f\in\mathbb{C}^{M\times M}$ 同时作合同对角化**（图 152 直观对比了满秩 MNMF 与 FastMNMF 的降维和算力曲线）。

用白话说，“同时合同对角化”就是先用一套公共线性换轴 $\tilde{\vec x}_{ft}=\mathbf Q_f\vec x_{ft}$ 把相互纠缠的 $M$ 路信号旋转拉伸成 $M$ 条互不相关的虚拟声道，让每个说话人在新坐标下的协方差矩阵都只剩主对角线权重：

$$\begin{aligned}
\mathbf Q_f\mathbf G_{nf}\mathbf Q_f^H
&=\operatorname{diag}(\vec g_{nf}),\\
\tilde{\vec x}_{ft}&=\mathbf Q_f\vec x_{ft},\\
d_{ftm}&=\sum_n\lambda_{nft}g_{nfm}.
\end{aligned}\tag{8-15}$$

![图152：从满秩 MNMF 到 FastMNMF 的共享联合对角化结构降维与阵元规模算力对比](../figures/fig152_fastmnmf_joint_diag.png)

读图 152 时抓住左右两幅的对应关系。图 152(a) 按常见论文记法把源空间矩阵标为 $\mathbf H_{n,f}$，与本文式(8-15)中的 $\mathbf G_{nf}$ 含义相同：

- **图 152(a) 结构降维**：满秩 MNMF 为每个声源在每频点维护独立稠密 $M\times M$ 协方差，逐帧求逆达 $O(NFTM^3)$；FastMNMF 改由一张公共可逆矩阵 $\mathbf Q_f$ 联合对角化，各源只留对角权重向量 $\vec g_n\in\mathbb{R}_+^M$，把稠密求逆化为逐元素除法。
- **图 152(b) 规模扩展收益**：在 $N=3$ 声源下随麦克风数 $M$ 增大，满秩 MNMF 呈 $O(NM^3)$ 飙升，而 FastMNMF 保持 $O(M^2+NM)$；在 $8$ 麦阵上运算量降至约 $1/25$，到 $16$ 麦阵时差距进一步拉大到约 $54\times$。

可以把 $\mathbf Q_f$ 的 $M$ 行看作一组**公共空间解相关波束组**。它不必是酉矩阵（$\mathbf Q_f\mathbf Q_f^H\ne\mathbf I_M$），也不强求每通道只剩单个说话人，而是把跨麦相关的观测 $\vec x_{ft}$ 映射到 $M$ 个互不相关的虚拟空间通道 $\tilde{\vec x}_{ft}$ 中。

在这组波束空间里，非负向量 $\vec g_{nf}\in\mathbb{R}_+^M$ 刻画了第 $n$ 位说话人在 $M$ 条公共波束上的能量指纹，变换域第 $m$ 通道总方差化为标量和 $d_{ftm}=\sum_n\lambda_{nft}g_{nfm}>0$。原麦克风域总协方差随之退去逐帧矩阵求逆：

$$\begin{aligned}
\mathbf R_{ft}&=\mathbf Q_f^{-1}
\operatorname{diag}(\vec d_{ft})\mathbf Q_f^{-H},\\
\ln\det\mathbf R_{ft}&=\sum_{m=1}^M\ln d_{ftm}
-2\ln|\det\mathbf Q_f|,\\
\vec x_{ft}^H\mathbf R_{ft}^{-1}\vec x_{ft}
&=\tilde{\vec x}_{ft}^H\operatorname{diag}(\vec d_{ft})^{-1}\tilde{\vec x}_{ft}
=\sum_{m=1}^M\frac{|\tilde x_{ftm}|^2}{d_{ftm}}.
\end{aligned}$$

代入式(8-13)，稠密矩阵求逆化简为标量除法：

$$\begin{aligned}
J_{\mathrm{FastMNMF}}&=\sum_{f,t,m}\Bigl(
\frac{|\tilde x_{ftm}|^2}{d_{ftm}}+\ln d_{ftm}\Bigr)\\
&\quad-2T\sum_f\ln|\det \mathbf Q_f|.
\end{aligned}\tag{8-16}$$

式(8-16)末尾的雅可比项 $-2T\sum_f\ln|\det\mathbf Q_f|$ 不可省略：练习 [E08-19](#e08-19) 证明，将 $\mathbf Q_f$ 乘 $2$、$\vec g_{nf}$ 乘 $4$ 时物理协方差不变，全靠该项精确抵消对数方差增量。式(8-16)对 $\mathbf Q_f$ 的形式与 AuxIVA 同构，故 $\mathbf Q_f$ 可直接用 IP 或 ISS 更新；重构时只需在变换域乘标量维纳比例 $\lambda_{nft}g_{nfm}/d_{ftm}$，再左乘一次 $\mathbf Q_f^{-1}$ 回到麦克风域（见练习 [E08-15](#e08-15)）。

这一加速假设也有明确的代数边界：线性代数保证**任意两张**厄米正定矩阵总能同时合同对角化（先白化第一张，再酉对角化第二张），但三张及以上正定矩阵一般不再存在精确公共对角化矩阵 $\mathbf Q_f$（反证见练习 [E08-18](#e08-18)）。改进版 FastMNMF2 进一步令方向指纹 $\vec g_n$ 跨频共享以压制频点置换（见 [Sekiguchi 等，EUSIPCO 2019](https://www.eurasip.org/Proceedings/Eusipco/eusipco2019/Proceedings/papers/1570533283.pdf) 与 [2020 期刊版](https://doi.org/10.1109/TASLP.2020.3019181)）。

#### TRINICON 的时域卷积模型 [★★★ 专题深化]

**TRINICON（三重 N 卷积混合盲分离，TRIple-N ICA for CONvolutive mixtures）**跳出 STFT 逐频瞬时近似，直接在时域优化长抽头解混 FIR 滤波器组。它统一联合语音的三大统计特性：**非白性（跨时滞相关性）**、**非平稳性（分块方差起伏）**与**非高斯性（高阶统计量）**。

这一路线避开了频域窄带失配与跨频排列难题，但多通道长 FIR 滤波器参数量庞大、收敛窗口长，声源移动时跟踪负担较重。需要注意，时域因果 FIR 的抽头长度决定可抵消的房间反射记忆长度，并不直接等同于流式块处理的算法等待延迟。

#### 麦克风多于目标时：PCA与OverIVA的不同取舍 [★★ 进阶选读]

在实际智能硬件（如 $6$ 麦或 $8$ 麦圆阵）中，麦克风数 $M$ 常大于目标说话人数 $N_{\mathrm{tar}}$，同时存在空调、风扇与远方人声组成的复合背景。若直接做主成分分析（PCA）保留总能量最大的前 $N_{\mathrm{tar}}$ 维再送入方阵 AuxIVA，强噪声一旦占据最大特征值，较弱的目标说话人就会在进分离器前被切进零空间，再也无法恢复（见练习 [E08-23](#e08-23) 的三维功率 $[9,4,1]$ 算例）。

**OverIVA（超定独立向量分析，[Scheibler 与 Ono，2019，§2～3](https://arxiv.org/html/1905.07880v2)）**保留全部 $M$ 个物理通道，把 $M\times M$ 可逆解混方阵拆成上下两块（见图 151(c)）：上半块 $\mathbf W_{\mathrm{tar},f}\in\mathbb{C}^{N_{\mathrm{tar}}\times M}$ 用跨频拉普拉斯模型提取目标说话人，下半块 $\mathbf U_f\in\mathbb{C}^{M_{\mathrm{bg}}\times M}$（记背景通道数 $M_{\mathrm{bg}}=M-N_{\mathrm{tar}}$）用时不变复高斯模型整体吸收背景子空间，不必把每台噪声源逐个拆开。

先用 $M=3$ 支麦录 $N_{\mathrm{tar}}=1$ 位安静说话人与二维风扇背景（$M_{\mathrm{bg}}=2$）的例子看清结构。把解混阵拆成 $\mathbf W=\begin{bmatrix}\mathbf W_{\mathrm{tar}}\\\mathbf U\end{bmatrix}$，其中 $\mathbf W_{\mathrm{tar}}\in\mathbb{C}^{1\times 3}$ 提取目标，背景块取 $\mathbf U=[\vec j,\ -\mathbf I_2]\in\mathbb{C}^{2\times 3}$。

因为右下角锁死了满秩 $-\mathbf I_2$，只要选好两维向量 $\vec j$ 让两路背景输出与目标输出二阶不相关，整张 $3\times 3$ 矩阵就自动保持可逆。

下面按三步展开一般 $M$ 通道、$N_{\mathrm{tar}}$ 目标的完整推导：

1. **写出联合负对数似然目标 $J_{\mathrm{OverIVA}}$**：记目标输出 $\vec y_{\mathrm{tar},f}(t)=\mathbf W_{\mathrm{tar},f}\vec x_f(t)$ 的全带范数为 $r_n(t)=\sqrt{\sum_f|y_{nf}(t)|^2}$（$n=1,\dots,N_{\mathrm{tar}}$），背景输出 $\vec y_{\mathrm{bg},f}(t)=\mathbf U_f\vec x_f(t)\sim\mathcal{CN}(\vec 0,\mathbf R_{\mathrm{bg},f})$，未中心化观测二阶矩为 $\mathbf C_f=\frac{1}{T}\sum_{t=1}^T\vec x_f(t)\vec x_f^H(t)$。将两类对数密度与雅可比项合并得：

    $$\begin{aligned}
    J_{\mathrm{OverIVA}}&=\frac{2}{T}\sum_{n=1}^{N_{\mathrm{tar}}}\sum_{t=1}^T r_n(t)
      -2\sum_f\ln|\det\mathbf W_f|\\
    &\quad +\sum_f\Bigl[\operatorname{tr}\!\bigl(\mathbf R_{\mathrm{bg},f}^{-1}
      \mathbf U_f\mathbf C_f\mathbf U_f^H\bigr)
      +\ln\det\mathbf R_{\mathrm{bg},f}\Bigr].
    \end{aligned}$$

2. **消去背景协方差并由舒尔补证明二阶正交条件**：对 $\mathbf R_{\mathrm{bg},f}\succ\mathbf 0$ 求驻点得样本背景协方差 $\hat{\mathbf R}_{\mathrm{bg},f}=\mathbf U_f\mathbf C_f\mathbf U_f^H$，迹项化为常数 $M_{\mathrm{bg}}$。省略下标 $f$，记分块输出协方差 $\mathbf W\mathbf C\mathbf W^H=\begin{bmatrix}\mathbf\Sigma_{\mathrm{tt}}&\mathbf\Sigma_{\mathrm{tb}}\\\mathbf\Sigma_{\mathrm{tb}}^H&\mathbf\Sigma_{\mathrm{bb}}\end{bmatrix}$，其中 $\mathbf\Sigma_{\mathrm{tt}}=\mathbf W_{\mathrm{tar}}\mathbf C\mathbf W_{\mathrm{tar}}^H$、$\mathbf\Sigma_{\mathrm{tb}}=\mathbf W_{\mathrm{tar}}\mathbf C\mathbf U^H$、$\mathbf\Sigma_{\mathrm{bb}}=\mathbf U\mathbf C\mathbf U^H\succ\mathbf 0$。调用[附录 C §18.3.2 式(18-5)](18_appendix-advanced-math.md#sec-18-3-2) 的分块矩阵舒尔补行列式恒等式：

    $$\begin{aligned}
    |\det\mathbf W|^2\det\mathbf C
    &=\det(\mathbf W\mathbf C\mathbf W^H)
     =\det\mathbf\Sigma_{\mathrm{bb}}\cdot\det(\mathbf\Sigma_{\mathrm{tt}}-\mathbf\Sigma_{\mathrm{tb}}\mathbf\Sigma_{\mathrm{bb}}^{-1}\mathbf\Sigma_{\mathrm{tb}}^H),\\
    \ln\det\mathbf\Sigma_{\mathrm{bb}}-2\ln|\det\mathbf W|
    &=-\ln\det(\mathbf\Sigma_{\mathrm{tt}}-\mathbf\Sigma_{\mathrm{tb}}\mathbf\Sigma_{\mathrm{bb}}^{-1}\mathbf\Sigma_{\mathrm{tb}}^H)
      +\ln\det\mathbf C\\
    &\ge -\ln\det\mathbf\Sigma_{\mathrm{tt}}+\ln\det\mathbf C.
    \end{aligned}$$

    记 $\mathbf\Delta=\mathbf\Sigma_{\mathrm{tb}}\mathbf\Sigma_{\mathrm{bb}}^{-1}\mathbf\Sigma_{\mathrm{tb}}^H\succeq\mathbf 0$，它使正定阵 $\mathbf\Sigma_{\mathrm{tt}}-\mathbf\Delta\preceq\mathbf\Sigma_{\mathrm{tt}}$，故 $-\ln\det$ 达下界的充要条件是 $\mathbf\Delta=\mathbf 0$，即目标与背景二阶正交：

    $$\mathbf W_{\mathrm{tar},f}\mathbf C_f\mathbf U_f^H=\mathbf 0.$$

3. **分块参数化导出闭式线性方程**：省略频点下标 $f$，令 $\mathbf U=[\mathbf J,\ -\mathbf I_{M_{\mathrm{bg}}}]$，其中 $\mathbf J\in\mathbb{C}^{M_{\mathrm{bg}}\times N_{\mathrm{tar}}}$。将 $\mathbf C\mathbf W_{\mathrm{tar}}^H$ 按前 $N_{\mathrm{tar}}$ 行与后 $M_{\mathrm{bg}}$ 行拆成 $\mathbf C_1\in\mathbb{C}^{N_{\mathrm{tar}}\times N_{\mathrm{tar}}}$ 与 $\mathbf C_2\in\mathbb{C}^{M_{\mathrm{bg}}\times N_{\mathrm{tar}}}$，对正交条件取共轭转置并展开分块乘积：

    $$\begin{aligned}
    \mathbf U\mathbf C\mathbf W_{\mathrm{tar}}^H
    &=\begin{bmatrix}\mathbf J & -\mathbf I_{M_{\mathrm{bg}}}\end{bmatrix}
      \begin{bmatrix}\mathbf C_1 \\ \mathbf C_2\end{bmatrix}
    =\mathbf J\mathbf C_1-\mathbf C_2=\mathbf 0 \\
    \implies\quad \mathbf J\mathbf C_1&=\mathbf C_2.
    \end{aligned}$$

自检 $M=2,N_{\mathrm{tar}}=1$ 的退化情形（详见练习 [E08-23](#e08-23) 式(8-37)～(8-38)）：此时 $\mathbf C_1$ 为标量，$\mathbf J=\mathbf C_2/\mathbf C_1$ 只需一次标量除法；每轮用 IP 更新完目标行 $\mathbf W_{\mathrm{tar}}$ 后，仅需解一个 $N_{\mathrm{tar}}\times N_{\mathrm{tar}}$ 小线性方程即可解析刷新背景块。

需要注意数值奇异条件：观测二阶矩 $\mathbf C$ 正定并不保证前 $N_{\mathrm{tar}}$ 行截出的子块 $\mathbf C_1$ 一定可逆。例如 $\mathbf C=\mathbf I_2$ 且 $\mathbf W_{\mathrm{tar}}=[0,1]$ 时 $\mathbf C_1=0$，工程实现遇到病态主元时应置换参考麦克风顺序。

#### 回投影与尺度恢复

基于统计独立性的频域盲分离固有两项不确定性：**排列歧义**与**复尺度歧义**。对解混矩阵 $\mathbf W(f)$ 交换两行只交换输出编号，给某行乘任意非零复常数 $d_n(f)$ 也不改变统计独立性。若带着杂乱的逐频缩放和相位翻转直接做逆 STFT，合成语音会出现严重的金属罐失真。

在方阵可逆情形下，标准修复步骤称为**回投影（projection back）**：令估计混合矩阵 $\hat{\mathbf A}(f)=\mathbf W^{-1}(f)$，选定第 $r$ 支麦克风为参考通道，用 $\hat{\mathbf A}(f)$ 第 $r$ 行元素逐路修正解混输出 $Y_n(f,t)$：

$$\tilde Y_n(f,t)=\hat A_{rn}(f)Y_n(f,t).\tag{8-17}$$

用解混矩阵的逆恢复幅度尺度可见 [Murata 等，2001](https://doi.org/10.1016/S0925-2312(00)00345-3)。

代回理想解混关系即可验证其机理：若算法收敛到带任意可逆对角阵 $\mathbf D$ 和排列阵 $\mathbf P$ 的解 $\mathbf W=\mathbf D\mathbf P\mathbf A^{-1}$，求逆得 $\hat{\mathbf A}=\mathbf A\mathbf P^{-1}\mathbf D^{-1}$。第 $n$ 路输出带着放大因子 $D_{nn}$，而 $\hat{\mathbf A}$ 对应列恰带 $D_{nn}^{-1}$，两者相乘把未知复尺度精确约去，还原出参考麦 $r$ 上的真实源图像 $A_{r,\pi(n)}(f)S_{\pi(n)}(f,t)$。

实现回投影时有三点边界需要注意：

1. **加和守恒不等于分离成功**：只要 $\mathbf W(f)$ 可逆，由 $[\mathbf W^{-1}\mathbf W\vec X]_r=X_r$ 恒有 $\sum_{n=1}^M\tilde Y_n(f,t)=X_r(f,t)$，即使根本未分开声源也满足该恒等式。
2. **联合回投影与逐路单回归不等价**：当有限帧输出仍存残余相关时，矩阵求逆或联合最小二乘回投影与每路单独向参考麦回归的结果不同（手算对比见练习 [E08-11](#e08-11)）。
3. **参考麦声学零点**。当 $|A_{rn}|$ 很小时，回投影恢复的参考麦源图像本来就很弱，容易被噪声或残余串音掩盖。若再用很小的 $|\hat A_{rn}|$ 做逆归一化，残差也会被放大。需要保留该源时，应选能稳定观测它的参考麦，并在比较结果时记下参考麦编号。

#### BSS 方法的规模与计算成本

综合本节的经典盲分离算法，可以按声学条件直接定位首选方案：正定混合（$N=M$）快速免训练首选 **AuxIVA（IP / ISS）**；多麦少目标（$M>N_{\mathrm{tar}}$）优先选用 **OverIVA** 保留冗余自由度压制背景；声源具鲜明谐波或乐音低秩结构时升级为 **ILRMA**；面临欠定混合（$N>M$）或弥散空间协方差时选用 **FastMNMF / MNMF**；需要研究时域长卷积解混机理时参考 **TRINICON**。

动手选型前，通过一组统一规格核算四类经典 BSS 的参数规模与算力阶数。设采样率 $8\ \mathrm{kHz}$、时长 $3\ \mathrm{s}$（$24000$ 点），STFT 取 $256$ 点窗与 $64$ 点帧移（名义帧率 $125\ \mathrm{帧/s}$）；不补零取完整窗得 $\lfloor(24000-256)/64\rfloor+1=372$ 帧，单边频点数 $F=256/2+1=129$：

- **AuxIVA**（$2$ 源 $2$ 麦）：在 $129$ 个频点各维护一张 $2\times 2$ 复解混方阵，总参数仅 $129\times 4=516$ 个复数，IP/ISS 均零步长调参（见 [Ono，WASPAA 2011](https://doi.org/10.1109/ASPAA.2011.6082320) 与 [piva](https://github.com/fakufaku/piva)）。
- **ILRMA**（$2$ 源 $2$ 麦，每源 $K=2$ 谱基）：除 $516$ 个复解混参数外，每源增加 $129\times 2$ 的实谱基 $\mathbf T_n$ 与 $2\times 372$ 的激活 $\mathbf H_n$，在空间更新与 NMF 更新间交替迭代（见 [Kitamura 等，*IEEE/ACM TASLP*，2016](https://doi.org/10.1109/TASLP.2016.2577880)）。
- **MNMF**（$3$ 源 $2$ 麦欠定）：每频点每源维护一张 $2\times 2$ 厄米空间矩阵（共 $387$ 张）外加三套 NMF 因子。不作联合对角化时单轮主运算达 $O(FTM^3)$，空间矩阵与源功率存储分别为 $O(FNM^2)$ 与 $O(FNT)$（见 [Sawada 等，*IEEE TASLP*，2013](https://doi.org/10.1109/TASL.2013.2239990)）。
- **TRINICON**（时域长滤波器）：在 $8\ \mathrm{kHz}$ 下，$1024$ 点与 $2048$ 点抽头分别覆盖 $128\ \mathrm{ms}$ 与 $256\ \mathrm{ms}$ 的房间反射记忆。通用框架见 [Buchner 等，ICASSP 2004](https://www.buchner-net.com/publications.html)；本书索引的 `pyroomacoustics` 实现依据 [Aichner 等，2006](https://www.buchner-net.com/lnt2006_19.pdf)，属于仅利用二阶非白性与非平稳性的两路精简特例。

<a name="sec-8-4"></a>

### 8.4 GSS：活动导引、空间聚类与波束形成

在深入空间聚类的概率推导前，先对照图 37 鸟瞰整套**导引源分离（Guided Source Separation，GSS）**的数据流。初学者只要先记住“中层定方向、底层保功率”这条分流线，后面的所有公式都会顺理成章。

![图37：活动信息约束方向聚类，原复谱与掩码共同形成SCM，波束输出目标音频](../figures/fig37_gss_flow.png)

图 37 的四层结构清晰划分了 GSS 的三条依赖：

- **顶层（输入复谱与外部活动先验）**：左侧同步多通道复谱 $\mathbf X$ 经可选 WPE 得到去混响复谱 $\mathbf Y$（形状 `(F, M, T)`），随即向下分流；右上角输入外部说话人活动矩阵 `a`（`(J, T)`），并补入恒活跃的背景类。
- **中层（方向单位化与导引 cACG 聚类支路）**：将非低能量格点的 $\mathbf Y$ 沿通道轴单位化，得到复单位球面方向张量 $\mathbf Z$（`(F, M, T)`），与活动门控汇合后迭代拟合形状矩阵 `(J+1, F, M, M)`，产出实数后验软掩码 $\boldsymbol\gamma$（`(J+1, F, T)`）。
- **底层与右下角（保留物理功率的 SCM 与波束输出）**：保留未做单位归一化的原始复谱 $\mathbf Y$，与中层送下的软掩码加权累加出目标与干扰空间协方差 `(F, M, M)`，解算逐频加载 MVDR 权重 `(F, M)` 并作用回保留尺度的 $\mathbf Y$，在右下角输出目标复谱 `(F, T)`。

如果把两帧观测从 $[\vec e_1,\vec e_2]$ 径向放大成 $[\vec e_1,3\vec e_2]$，中层投影到球面后的方向完全相同，底层未归一化 SCM 却从 $\operatorname{diag}(1/2,1/2)$ 跳变为 $\operatorname{diag}(1/2,9/2)$。正因如此，球面方向向量 $\vec z$ 只用于估掩码，不要直接拿 $\vec z\vec z^H$ 去算波束协方差。

<a name="sec-8-4-1"></a>

#### 8.4.1 输入、空间模型与完整处理链

**GSS（导引源分离，guided source separation）**在 CHiME-5/6 真实家庭晚宴多通道语音识别任务中表现突出（Boeddeker 等，CHiME-5 2018；查看 CHiME-8 等后续榜单时须核对当届通道与标注规则）。面对多设备、强生活噪声与频繁打断，纯盲分离易发生频点置换，端到端网络又受域失配影响；GSS 将外部活动时间标注与免预训练的空间方向聚类结合成三步主干链：

1. **cACGMM 空间聚类（除掉模长、只留方向指纹）**：记 MIMO-WPE 去混响输出、尚未做方向归一化的多通道 STFT 为 $\vec Y(f,t)\in\mathbb{C}^{M\times 1}$。回到客厅里左男声 A 与右女声 B 的例子：男声 A 念重音时振幅大、念轻声时振幅小，多麦向量 $\vec Y(f,t)$ 的长度在帧间剧烈伸缩，但它在多麦空间里的“相对幅相方向”几乎不变。先剔除 $\|\vec Y(f,t)\|_2\le\varepsilon_E$ 的极低能量静默点，再把其余向量除以自身二范数，投影到复单位球面得到方向指纹 $\vec z=\vec Y/\|\vec Y\|_2$——男声 A 的所有帧就会聚成球面上的一团紧致簇，女声 B 聚成另一团簇，弥散房间底噪则均匀散落四周。第 $n$ 个混合分量的复角中心高斯（cACG）方向密度定义为：

    $$\begin{aligned}
    q_n&=\vec z^H\mathbf B_n^{-1}\vec z,\\
    p(\vec z\mid\mathbf B_n)&\propto\frac{q_n^{-M}}{\det\mathbf B_n},\\
    \|\vec z\|_2&=1.
    \end{aligned}\tag{8-18}$$

    其中 $\mathbf B_n\in\mathbb{C}^{M\times M}$ 专指第 $n$ 个空间簇的厄米正定形状矩阵。将 $\mathbf B_n$ 乘以任意正标量 $c>0$ 时，分母 $\det(c\mathbf B_n)=c^M\det\mathbf B_n$ 与分子 $(q_n/c)^{-M}=c^M q_n^{-M}$ 中的因子 $c^M$ 精确抵消，因此每次更新后需固定代表尺度（如 $\operatorname{tr}(\mathbf B_n)=M$），这纯粹为了消去参数缩放歧义，与声功率无关。

    混合模型的后验概率 $\gamma_n(f,t)$ 用作软时频掩码。这里常说的“免训练”是指形状矩阵与混合权重直接在当前片段上用期望最大化（EM）迭代拟合，无需预先训练分离网络权重，但系统仍依赖上游说话人起止时间标注。

    **单源幅相抵消检验**：单人主导时 $\vec Y=s\vec a$（$s\ne 0$），归一化得 $\vec z=e^{\mathrm{j}\angle s}\frac{\vec a}{\|\vec a\|_2}$。代入 $q_n=\vec z^H\mathbf B_n^{-1}\vec z$，两端 $(e^{\mathrm{j}\angle s})^*$ 与 $e^{\mathrm{j}\angle s}$ 乘积恒为 $1$：消掉的只是每帧跳变的**全局发声相位**与响度 $|s|$，而 $\vec a$ 各分量间的**麦克风相对相位差**（时延指纹）完好保留。

    **为什么式(8-18)会出现 $-M$ 次幂 $q_n^{-M}$？** 设想原始多麦复谱服从零均值复高斯 $\vec y\sim\mathcal{CN}(\vec 0,\mathbf B_n)$，密度正比于 $\exp(-\vec y^H\mathbf B_n^{-1}\vec y)/\det\mathbf B_n$。按极坐标拆成径向幅度 $r=\|\vec y\|_2>0$ 与单位方向 $\vec z=\vec y/r$，指数随之化为 $\exp(-r^2 q_n)$。

    回忆微积分中的体积元：二维平面（$\mathbb{R}^2$）圆环面积元是 $r\,\mathrm{d}r$，三维空间（$\mathbb{R}^3$）球壳体积元是 $r^2\,\mathrm{d}r$；推广到 $2M$ 维实空间 $\mathbb{C}^M\cong\mathbb{R}^{2M}$，球壳体积元自然是 $r^{2M-1}\,\mathrm{d}r$。

    为消除响度起伏，把 $r$ 从 $0$ 积分到 $\infty$：将 $r^{2M-1}\,\mathrm{d}r$ 拆成 $(r^2)^{M-1}(r\,\mathrm{d}r)$，作换元 $u=r^2 q_n$（故 $r^2=u/q_n$、$r\,\mathrm{d}r=\mathrm{d}u/(2q_n)$），并代入伽马函数 $\Gamma(M)=\int_0^\infty u^{M-1}e^{-u}\,\mathrm{d}u=(M-1)!$：

    $$\begin{aligned}
    \int_0^\infty r^{2M-1}e^{-r^2 q_n}\,\mathrm{d}r
    &=\int_0^\infty (r^2)^{M-1}e^{-r^2 q_n}(r\,\mathrm{d}r)\\
    &=\frac{1}{2}q_n^{-M}\int_0^\infty u^{M-1}e^{-u}\,\mathrm{d}u\\
    &=\frac{\Gamma(M)}{2}q_n^{-M}=\frac{(M-1)!}{2}q_n^{-M}.
    \end{aligned}$$

    伽马积分把高斯指数函数化成了纯方向二次型的负 $M$ 次幂 $q_n^{-M}$。同时需注意，该离散类别混合模型假设每个时频点由单一类别主导（见 [Ito 等，2016，§II-A 式(3)](https://eurasip.org/Proceedings/Eusipco/Eusipco2016/papers/1570256519.pdf)），算出的 $\gamma_n(f,t)$ 是归属责任概率，真正完成空间相消滤波的是末级线性波束形成器。

2. **导引（Guided）**：若在每个频点独立跑无约束 cACGMM，不同频点的簇编号互不相通，仍会出现跨频置换。GSS 引入**说话人活动时间标注** $a_j(t)\in\{0,1\}$ 作为全频带统一锚点：当标注显示第 $t$ 帧说话人乙沉默（$a_2(t)=0$）时，所有频点上说话人乙对应的簇在该帧一律置零禁用。

    回到客厅对话的画面：只要男声 A 有一两秒独白（此时女声 B 沉默，$a_2(t)=0$），活动标注就像给这几秒内全部 $257$ 个频点统一贴上了“这是 A 的 1 号簇”标签，牢牢锁住所有频点的簇编号对应，防止高低频串台。即使标注准确，若某说话人与背景的方向分布相同，独白帧上的两类后验仍只按先验权重分配，例如先验相等时两类各占 $1/2$。CHiME-5 原论文使用人工转写时间戳作导引，自动说话人日志的漏标和误标会直接影响掩码；全员停顿时，正权重的恒活跃背景类（$a_0(t)\equiv 1$）为后验归一化提供正分母。

3. **级联**：完整流水线依次执行 **MIMO-WPE 去混响 → 活动导引 cACGMM 估计软掩码 → 掩码加权计算目标/干扰原始功率 SCM → MVDR 波束形成**（见 [Boeddeker 等，CHiME-5 2018，§3.3 式(9)～(12)](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)）。

    复现文献时需区分“同名 MVDR”的代数细节：Boeddeker 等原论文式(9)采用秩不限的 Souden 迹归一化公式（见[第 5 章 E05-11](05_beamforming.md#e05-11)），按输出信噪比选参考麦并级联盲解析归一化（BAN）；原论文式(10)以总帧数 $T$ 归一化 SCM，本书式(8-23)则按掩码权重和归一化。§8.4.5 的两麦教学链固定参考麦 $1$（代码 0 起始索引为 `0`），从目标 SCM 主特征向量提取 RTF 构造无失真 MVDR；引用 CHiME-5 原表词错率时注意不要将其混归给 GEV 或全自动日志。

<a name="sec-8-4-2"></a>

#### 8.4.2 活动约束下的 EM 迭代 [★★ 进阶选读]

**为什么需要 EM 交替迭代（“鸡生蛋、蛋生鸡”直觉）？** 要在复单位球面上把左男声 A、右女声 B 和背景噪声分开，会遇到一个典型的循环依赖：如果已知每个时频点归谁（软掩码 $\gamma_j$），就能直接汇总该说话人的方向外积、算出其方向簇形状 $\mathbf B_j$；反过来，如果已知各人的方向簇形状 $\mathbf B_j$，就能立即比较每个时频点离哪一团更近、算出归属概率 $\gamma_j$。期望最大化（EM）正是打破这一循环的工具——先给初始球形 $\mathbf B_j=\mathbf I_M$，借外部活动门控 $a_j(t)$ 启动，在 **E 步（猜归属）**与 **M 步（修形状）**之间交替逼近。

**紧凑实现顺序**。下面五步列出带门控与正定保护的教学迭代流程，明确数据流转与状态依赖：

1. **低能量筛除与球面投影**：从 WPE 输出 $\vec Y(f,t)$ 中剔除 $\|\vec Y(f,t)\|_2\le\varepsilon_E$ 的静默点，对其余有效点计算单位方向 $\vec z=\vec Y/\|\vec Y\|_2$。为 $J$ 位说话人及恒活跃背景类 $j=0$ 分配分量，用单位阵 $\mathbf I_M$ 初始化形状矩阵 $\mathbf B_j(f)$；若用单方向外积 $\vec a\vec a^H$ 初始化，需加正加载，因为多通道单方向外积仅秩一。
2. **E 步（活动门控责任概率）**：在有效点上计算门控得分 $\tilde\gamma_j(f,t)=a_j(t)\pi_j(f)p(\vec z(f,t)\mid\mathbf B_j(f))$，归一化得软掩码 $\gamma_j(f,t)=\tilde\gamma_j(f,t)/\sum_{\ell=0}^J \tilde\gamma_\ell(f,t)$（EM 框架见[附录 C §18.5.1](18_appendix-advanced-math.md#sec-18-5-1)）。工程代码在对数域防下溢计算；常驻背景类保证全员静音帧上 $\gamma_0=1$，避免分母归零。
3. **M 步（形状矩阵不动点更新与迹归一化）**：将方向外积 $\vec z\vec z^H$ 除以当轮二次型 $\vec z^H\mathbf B_j^{-1}\vec z$ 后按 $\gamma_j$ 加权累加，施加向单位阵的微弱收缩正则，再统一缩放使 $\operatorname{tr}(\mathbf B_j)=M$。若某分量后验权重总和不足通道数 $M$，则安全重置为单位阵并记录诊断计数。
4. **迭代终止与状态记录**：重复 E 步与 M 步至轮数上限或收敛阈值，记录实际轮数与重置次数。需要注意，加入收缩正则、权重地板与重置后，不应再套用理想无约束 EM 的似然单调递增保证。
5. **回接原始复谱计算功率 SCM 与波束**：以收敛后的 $\gamma_j(f,t)$ 为权重，回到**同一阶段未归一化的原始复谱外积 $\vec Y\vec Y^H$**，按式(8-23)计算目标协方差 $\mathbf R_{\mathrm{tar}}$ 与非目标协方差 $\mathbf R_{\mathrm{int}}$（汇集其余说话人与背景），最后求解 MVDR 或 GEV 波束权重。

将第 2 步写成精确递推式。设第 $t$ 帧第 $j$ 类二值活动指示为 $a_{jt}\in\{0,1\}$、全局混合权重为 $\vec\pi=[\pi_0,\pi_1,\dots,\pi_J]^\top$（$\pi_j\ge 0,\ \pi_0>0$），本帧活跃集合内的条件先验与 E 步后验为：

$$\begin{aligned}
\pi_{jt}^{\mathrm{act}}
&=\frac{a_{jt}\pi_j}{\sum_\ell a_{\ell t}\pi_\ell},\\
\gamma_{jt}&=\frac{a_{jt}\pi_jp_j(\vec z_t)}
{\sum_\ell a_{\ell t}\pi_\ell p_\ell(\vec z_t)}.
\end{aligned}\tag{8-19}$$

第一行的条件归一化分母代入贝叶斯公式后上下约消，化简为第二行。混合权重 $\vec\pi$ 通常按帧均值 $\pi_j\leftarrow\frac{1}{T}\sum_t\gamma_{jt}$ 加正地板重归一更新（见 [Boeddeker 等，2018，§3.2 式(5)～(8)](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)）。

**M 步形状更新的几何含义与标量求导热身**：在单位球面上，形状矩阵 $\mathbf B$ 就像套在球面数据上的方向椭球——当某位说话人稳稳站在固定方位时，$\mathbf B$ 沿他的导向主轴被拉成一只**细长橄榄球**（主特征值大、其余特征值小），紧裹住该方向的全部帧；弥散房间底噪没有固定方向，对应的 $\mathbf B$ 则接近一只圆滚滚的足球（$\approx\mathbf I_M$）。二次型 $q_t=\vec z_t^H\mathbf B^{-1}\vec z_t$ 衡量观测方向 $\vec z_t$ 偏离主轴的程度：离主轴越近，$q_t$ 越小、更新拉动权重 $1/q_t$ 越大。

进入复矩阵微扰前，先用 $M=2$ 对角矩阵 $\mathbf B=\operatorname{diag}(b_1,b_2)$ 做三行普通高数求导热身。对方向 $\vec z_t=[z_{t1},z_{t2}]^\top$，此时 $q_t=|z_{t1}|^2/b_1+|z_{t2}|^2/b_2$，单源极简检验下若 $\vec z_t=[1,0]^\top$ 则代价化为 $\ln(b_2/b_1)$，仅依赖轴比且单方向会令 $b_2\to 0$ 奇异塌缩。一般情形下，对 $J(b_1,b_2)=\sum_t\gamma_t(\ln b_1+\ln b_2+2\ln q_t)$ 按标量链式法则对 $b_1$ 求偏导并令为零：

$$\begin{aligned}
\frac{\partial J}{\partial b_1}
&=\sum_t\gamma_t\left(\frac{1}{b_1}
  +\frac{2}{q_t}\cdot\frac{-|z_{t1}|^2}{b_1^2}\right)=0\\
\implies\quad b_1
&=\frac{2}{\sum_t\gamma_t}\sum_t\frac{\gamma_t}{q_t}|z_{t1}|^2.
\end{aligned}$$

下面的矩阵微扰推导，正是把这三行普通标量微积分原样推广到一般非对角厄米正定矩阵 $\mathbf B$ 上。

下面固定当轮责任权重 $\gamma_t\ge 0$（省略频点与类别下标，设 $\sum_t\gamma_t>0$），由式(8-18)写出加权负对数似然子目标 $J_{\mathrm{cACG}}(\mathbf B)$：

$$\begin{aligned}
J_{\mathrm{cACG}}(\mathbf B)&=\sum_t\gamma_t\bigl[\ln\det \mathbf B
+M\ln(\vec z_t^H\mathbf B^{-1}\vec z_t)\bigr].
\end{aligned}\tag{8-20}$$

为求出最优形状矩阵，对厄米正定矩阵微扰 $\delta\mathbf B$ 取一阶微分（矩阵微分见[附录 C §18.4.1](18_appendix-advanced-math.md#sec-18-4-1)）。先对恒等式 $\mathbf B\mathbf B^{-1}=\mathbf I_M$ 两边微分得 $(\delta\mathbf B)\mathbf B^{-1}+\mathbf B\,\delta(\mathbf B^{-1})=\mathbf 0$，左乘 $\mathbf B^{-1}$ 导出 $\delta(\mathbf B^{-1})=-\mathbf B^{-1}(\delta\mathbf B)\mathbf B^{-1}$。

再联用 $\delta\ln\det\mathbf B=\operatorname{tr}(\mathbf B^{-1}\delta\mathbf B)$ 与标量迹循环移位 $\operatorname{tr}(\vec a^H\mathbf X\vec b)=\operatorname{tr}(\vec b\vec a^H\mathbf X)$，展开对数二次型的微分：

$$\begin{aligned}
\delta\ln(\vec z_t^H\mathbf B^{-1}\vec z_t)
&=\frac{\vec z_t^H\bigl(\delta(\mathbf B^{-1})\bigr)\vec z_t}{\vec z_t^H\mathbf B^{-1}\vec z_t}
 =-\frac{\vec z_t^H\mathbf B^{-1}(\delta\mathbf B)\mathbf B^{-1}\vec z_t}{\vec z_t^H\mathbf B^{-1}\vec z_t} \\
&=-\frac{\operatorname{tr}\!\bigl((\vec z_t^H\mathbf B^{-1})(\delta\mathbf B)(\mathbf B^{-1}\vec z_t)\bigr)}
  {\vec z_t^H\mathbf B^{-1}\vec z_t} \\
&=-\operatorname{tr}\!\left(\frac{\mathbf B^{-1}\vec z_t\vec z_t^H\mathbf B^{-1}}
  {\vec z_t^H\mathbf B^{-1}\vec z_t}\,\delta\mathbf B\right).
\end{aligned}$$

再把 $\delta\ln\det\mathbf B=\operatorname{tr}(\mathbf B^{-1}\delta\mathbf B)$ 合并并对帧 $t$ 求和，得到完整一阶微分：

$$\begin{aligned}
\delta J_{\mathrm{cACG}}(\mathbf B)
&=\operatorname{tr}\!\left[\sum_t\gamma_t\left(\mathbf B^{-1}
-M\frac{\mathbf B^{-1}\vec z_t\vec z_t^H\mathbf B^{-1}}
{\vec z_t^H\mathbf B^{-1}\vec z_t}\right)\delta\mathbf B\right].
\end{aligned}$$

令迹内厄米矩阵为零，再在等式左右两侧同时乘以 $\mathbf B$ 消去外层 $\mathbf B^{-1}$，得到驻点不动点方程：

$$\begin{aligned}
\Bigl(\sum_t\gamma_t\Bigr)\mathbf B^{-1}
&=M\sum_t\frac{\gamma_t}{\vec z_t^H\mathbf B^{-1}\vec z_t}
  \mathbf B^{-1}\vec z_t\vec z_t^H\mathbf B^{-1} \\
\implies\quad\Bigl(\sum_t\gamma_t\Bigr)\mathbf B
&=M\sum_t\frac{\gamma_t}{\vec z_t^H\mathbf B^{-1}\vec z_t}
  \vec z_t\vec z_t^H.
\end{aligned}$$

因为右端分母里仍含未知的 $\mathbf B^{-1}$，M 步将上一轮旧矩阵 $\mathbf B^{(r)}$ 代入分母执行**不动点更新**并做迹归一化（见 [Ito 等，EUSIPCO 2016，§III-B 式(14)](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2016/papers/1570256519.pdf)）：

$$\begin{aligned}
q_t^{(r)}&=\vec z_t^H(\mathbf B^{(r)})^{-1}\vec z_t,\\
\widetilde{\mathbf B}^{(r+1)}
&=\frac{M}{\sum_t\gamma_t}
\sum_t\frac{\gamma_t}{q_t^{(r)}}\vec z_t\vec z_t^H,\\
\mathbf B^{(r+1)}&=M\widetilde{\mathbf B}^{(r+1)}
\big/\operatorname{tr}\widetilde{\mathbf B}^{(r+1)}.
\end{aligned}\tag{8-21}$$

**迷你 $2\times 2$ 手算直觉**：若两帧单位方向为正交轴 $[1,0]^\top$ 与 $[0,1]^\top$、当前责任权重为 $3/4$ 与 $1/4$、初值 $\mathbf B^{(0)}=\mathbf I_2$（此时 $q_1=q_2=1$），一步更新便将形状矩阵拉成 $\operatorname{diag}(3/2,\ 1/2)$，让方向 $1$ 的密度因子升至方向 $2$ 的 $9$ 倍（$3$ 对 $1/3$）。哪怕把原录音第 $2$ 帧音量放大 $3$ 倍，球面方向与 $\mathbf B^{(1)}$ 仍纹丝不动——它只反映“方向权重占比”，绝不混入音量大小（完整代入与单方向奇异塌缩分析见[练习 E08-09](#e08-09)）。

**为何不动点步式(8-21)能保证无正则子目标 $J_{\mathrm{cACG}}(\mathbf B)$ 单调下降？** 令精度矩阵 $\mathbf P=\mathbf B^{-1}\succ\mathbf 0$，从而 $\ln\det\mathbf B=-\ln\det\mathbf P$，并记加权散布矩阵 $\mathbf S^{(r)}=\frac{M}{\sum_t\gamma_t}\sum_t\frac{\gamma_t}{q_t^{(r)}}\vec z_t\vec z_t^H$。

利用凹函数 $\ln u$ 在 $q_t^{(r)}>0$ 处的切线上界 $\ln(\vec z_t^H\mathbf P\vec z_t)\le\ln q_t^{(r)}+(\vec z_t^H\mathbf P\vec z_t)/q_t^{(r)}-1$，并借助标量迹恒等式 $\vec z_t^H\mathbf P\vec z_t=\operatorname{tr}(\mathbf P\vec z_t\vec z_t^H)$ 合并对帧 $t$ 的线性求和：

$$\begin{aligned}
\sum_t M\gamma_t\frac{\vec z_t^H\mathbf P\vec z_t}{q_t^{(r)}}
&=\operatorname{tr}\!\left(\mathbf P\cdot
  M\sum_t\frac{\gamma_t}{q_t^{(r)}}\vec z_t\vec z_t^H\right)
 =\Bigl(\sum_t\gamma_t\Bigr)\operatorname{tr}\!\bigl(\mathbf P\mathbf S^{(r)}\bigr).
\end{aligned}$$

代回式(8-20)即可构造紧致辅助上界：

$$\begin{aligned}
J_{\mathrm{cACG}}^+(\mathbf B\mid\mathbf B^{(r)})
&=\Bigl(\sum_t\gamma_t\Bigr)\Bigl[-\ln\det\mathbf P
+\operatorname{tr}\!\bigl(\mathbf P\mathbf S^{(r)}\bigr)\Bigr]+\mathrm{const}.
\end{aligned}$$

对 $\mathbf P=\mathbf B^{-1}$ 取一阶微扰 $\delta\mathbf P$，利用 $\delta\ln\det\mathbf P=\operatorname{tr}(\mathbf P^{-1}\delta\mathbf P)=\operatorname{tr}(\mathbf B\,\delta\mathbf P)$，求驻点 $\partial J_{\mathrm{cACG}}^+/\partial\mathbf P=\mathbf 0$：

$$\begin{aligned}
\delta J_{\mathrm{cACG}}^+&=\Bigl(\sum_t\gamma_t\Bigr)\operatorname{tr}\!\Bigl[\bigl(-\mathbf B+\mathbf S^{(r)}\bigr)\delta\mathbf P\Bigr]=0
\implies\quad \mathbf B=\mathbf S^{(r)}=\widetilde{\mathbf B}^{(r+1)}.
\end{aligned}$$

因 $-\ln\det\mathbf P$ 在正定锥 $\mathbf P\succ\mathbf 0$ 上严格凸，只要 $\mathbf S^{(r)}\succ\mathbf 0$，该驻点就是唯一闭式极小点，且迹归一化不改变 $J_{\mathrm{cACG}}$ 值，故由 MM 原理严格保证 $J_{\mathrm{cACG}}(\mathbf B^{(r+1)})\le J_{\mathrm{cACG}}(\mathbf B^{(r)})$。

不过当带正权重的方向向量 $\vec z_t$ 未能张满 $\mathbb{C}^M$（例如全部集中在单一方向）时，$\mathbf S^{(r)}$ 会秩亏不可逆，必须叠加向单位阵的收缩正则 $(1-\delta)\mathbf B+\delta\mathbf I_M$ 或重置分量，防止迭代滑向奇异边界。

还要澄清一个常被忽略的似然细节：在已知活动门控 $a_{jt}$ 下，按式(8-19)条件归一化先验写出的边缘条件对数似然为：

$$\begin{aligned}
\ell(\vec\pi,\mathbf B)
&=\sum_t\ln\left(\sum_j a_{jt}\pi_jp_j(\vec z_t)\right)\\
&\quad-\sum_t\ln\left(\sum_j a_{jt}\pi_j\right).
\end{aligned}\tag{8-22}$$

因为减号后一项同样依赖 $\pi_j$，直接套用无门控帧均值 $\pi_j\leftarrow\frac{1}{T}\sum_t\gamma_{jt}$ **并不保证使式(8-22)单调上升**。练习 [E08-12](#e08-12) 构造了三帧反例，更新 $\vec\pi$ 后 $\ell$ 反而从 $\ln 5$ 降到 $\ln 3.4$。此外，上游 GPU-GSS 默认开启 `bss_iterations_post=1` 在末轮解除硬门控并加非零地板，详情见[分离源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#bss)。

<a name="sec-8-4-3"></a>

#### 8.4.3 活动门控手算与错误标注反例

先结合下面的图 153 把“单位球面方向聚类”和“日志漏标串台”的几何画面与时间轴一次看透：

![图153：cACGMM 复单位球面方向聚类与 GSS 日志边界漏标串台反例](../figures/fig153_cacgmm_sphere_gss_error.png)

左右对照读图 153：

- **图 153(a) cACGMM 单位球面归一化**：不同响度的多麦向量经径向投影 $\vec z=\vec Y/\|\vec Y\|_2$ 落到同一单位圆上，男声 A 与女声 B 分别收拢为两团方向簇，各向同性底噪散落圆周底部。
- **图 153(b) GSS 日志边界漏标反例**：女声 B 在 $3.0\ \mathrm{s}$ 已真实开口，但日志先验在 $3.0$～$4.2\ \mathrm{s}$ 漏标，将帧级活动门控置零 $a_B(t)=0$（对应式(8-19) 中该帧条件激活权重归零），硬性门控迫使 B 的语音串入通道 A，同时把通道 B 的起音截断；工程上常给日志起止边界外扩 $\pm 1$～$2\ \mathrm{s}$ 上下文窗或保留微小软先验下限缓解。

下面用两帧算例把式(8-19)算熟。按“说话人 1、说话人 2、背景噪声”排序，固定 $\vec\pi=[0.5,\ 0.3,\ 0.2]^\top$，设三类在两帧上的相对方向密度均为 $[2,\ 1,\ 1]$。

第 $1$ 帧仅说话人 1 开口，活动向量为 $[1,0,1]$，未归一化得分为 $[1,\ 0,\ 0.2]$，除以总和 $1.2$ 得软掩码 $[5/6,\ 0,\ 1/6]$。第 $2$ 帧全员停顿，活动向量为 $[0,0,1]$，得分为 $[0,0,0.2]$，归一化后验顺理成章变为 $[0,0,1]$——若删去常驻背景类，该帧分母就会归零。

**自动说话人日志漏标与误标的三帧反例**：保持同一三类顺序，设 $\vec\pi=[0.4,\ 0.4,\ 0.2]^\top$，三帧相对方向密度依次为 $[8,1,1]$、$[1,8,1]$ 与 $[1,1,1]$，真实状态依次为“仅说话人 1 独白、仅说话人 2 独白、全员静音”：

- **标注准确时**：第 $1$ 帧活动为 $[1,0,1]$，说话人 1 得分 $3.2$、背景得分 $0.2$，目标后验达 $3.2/3.4=16/17\approx0.9412$；第 $3$ 帧活动为 $[0,0,1]$，目标后验精确为 $0$。
- **发生漏标（miss）时**：若日志漏掉第 $1$ 帧说话人 1（误标 $a_1=0$），即便空间方向密度高达 $8$，乘法门控仍将其后验硬砍为 $0$，导致目标协方差损失关键语音帧。
- **发生误报（false alarm）时**：若日志在第 $3$ 帧纯噪声段把说话人 1 错标为活跃（$[1,0,1]$），目标后验立即升至 $0.4/(0.4+0.2)=2/3$，将纯背景噪声外积混入目标协方差。复算可运行[活动门控误差演示脚本](../codes/chapters/ch08/gss_activity_error_demo.py)，原始机制见 [Boeddeker 等，2018，§3.2 图 3](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)。

外部日志的误差构成（DER 漏检、虚警、说话人混淆）、空谱联合 TS-VAD 以及排他乘积门控，将在[第 15 章 §15.4～§15.5](15_target-extraction-diarization.md#sec-15-4) 展开。

截取话语做 EM 聚类时，常在话语前后扩充数秒至十余秒的**上下文窗口（context window）**。若只截取目标全程发声的两秒，目标与恒活跃背景的活动标注相同。扩宽窗口若能纳入目标停顿，时间门控就能在这些帧排除目标类别，为背景模型和跨频关联增加信息。

<a name="sec-8-4-4"></a>

#### 8.4.4 协方差、波束权重与适用边界

先算清一段上下文窗口的网格吞吐量：在 $16\ \mathrm{kHz}$、$512$ 点窗、$128$ 点帧移（$125\ \mathrm{帧/s}$）下处理 $30\ \mathrm{s}$ 上下文，不补零完整帧数为 $\lfloor(480000-512)/128\rfloor+1=3747$ 帧，乘以 $257$ 个单边频点约有 $96.3$ 万个时频观测点参与多轮 EM。阵列 $M\ge 2$ 时具备方向聚类基础；重叠人数 $N\le M$ 时线性波束有充足零陷自由度，即使 $N>M$，仍可依靠时频稀疏与活动门控逐人估计软掩码。

得到目标软掩码 $\gamma_{ft}=\gamma(f,t)$ 后，用 WPE 输出的未归一化复谱 $\vec Y_{ft}=\vec Y(f,t)$ 估计目标空间协方差矩阵：

$$\begin{gathered}
\gamma_{ft}=\gamma(f,t),\\
\vec Y_{ft}=\vec Y(f,t),\\
\mathbf R_{\mathrm{tar}}(f)
=\frac{\sum_t\gamma_{ft}\vec Y_{ft}\vec Y_{ft}^H}
{\sum_t\gamma_{ft}+\varepsilon}.
\end{gathered}\tag{8-23}$$

式(8-23)采用加性地板 $\sum_t\gamma_{ft}+\varepsilon$ 防除零，本书教学函数 `masked_spatial_covariance()` 采用下限钳位 $\max(\sum_t\gamma_{ft},\varepsilon)$，两者在低权重区的区别见练习 [E08-05](#e08-05)。将非目标说话人与背景后验之和作为非目标掩码，按同式可得干扰加噪声协方差 $\mathbf R_{\mathrm{int}}(f)$。

调试掩码波束时，除总帧数 $T$ 外，建议监控基什（Kish）有效样本数（对非负且总和为正的掩码定义）：

$$\begin{aligned}
N_{\mathrm{eff}}(f)
&=\frac{\bigl(\sum_t\gamma(f,t)\bigr)^2}
{\sum_t\gamma^2(f,t)}.
\end{aligned}\tag{8-24}$$

式(8-24)的直觉来自“把权重折算成多少个等权帧”：若恰好有 $K$ 帧权重同为正数 $c$、其余全为 $0$，分子 $(Kc)^2$ 与分母 $Kc^2$ 消去 $c$ 后恰好等于 $K$。由柯西—施瓦茨不等式可知 $1\le N_{\mathrm{eff}}\le T_+$（$T_+$ 为严格正权重帧数），仅少数帧独大时跌近 $1$、各帧均摊时才取满 $T_+$。

例如 $900$ 帧权重全为 $1$ 则 $N_{\mathrm{eff}}=900$；若仅 $3$ 帧接近 $1$、其余近零，$N_{\mathrm{eff}}$ 立刻跌至约 $3$。此外，$\mathbf R_{\mathrm{tar}}$ 的秩至多为 $\min(T_+,M)$，即使 $N_{\mathrm{eff}}\ge M$，共线快照仍可能引起矩阵病态，求解前需检查条件数并施加对角加载（见 [Ito 等，EUSIPCO 2016](https://doi.org/10.1109/EUSIPCO.2016.7760429) 与 [Heymann 等，ICASSP 2016](https://doi.org/10.1109/ICASSP.2016.7471664)）。

**从软掩码一路手算到 MVDR 与 GEV 的二阶算例**：取两麦在两个时频点上的实快照 $\vec Y_1=[1,1]^\top$（同相）与 $\vec Y_2=[1,-1]^\top$（反相），目标软掩码 $\gamma=[0.9,\ 0.1]$（$\varepsilon=0$），非目标掩码 $1-\gamma=[0.1,\ 0.9]$。代入式(8-23)得：

$$\begin{aligned}
\mathbf R_{\mathrm{tar}}
&=0.9\vec Y_1\vec Y_1^H+0.1\vec Y_2\vec Y_2^H
=\begin{bmatrix}1&0.8\\0.8&1\end{bmatrix},\\
\mathbf R_{\mathrm{int}}
&=0.1\vec Y_1\vec Y_1^H+0.9\vec Y_2\vec Y_2^H
=\begin{bmatrix}1&-0.8\\-0.8&1\end{bmatrix}.
\end{aligned}$$

$\mathbf R_{\mathrm{tar}}$ 的最大特征值 $1.8$ 对应主特征向量（按麦 $1$ 归一）给出估计 RTF $\vec v=[1,1]^\top$。恰巧 $\vec v$ 也是 $\mathbf R_{\mathrm{int}}$ 最小特征值 $0.2$ 的特征向量，故 $\mathbf R_{\mathrm{int}}^{-1}\vec v=5\vec v$、分母 $\vec v^H(5\vec v)=10$，代入 MVDR 公式得权重 $\vec w=[0.5,\ 0.5]^\top$。

检验输出：$\vec w^H\vec Y_1=1$、$\vec w^H\vec Y_2=0$，掩码协方差输出功率分别为 $\vec w^H\mathbf R_{\mathrm{tar}}\vec w=0.9$ 与 $\vec w^H\mathbf R_{\mathrm{int}}\vec w=0.1$（比值为 $9$，其中的 $0.1$ 来自 $\vec Y_1$ 的非目标软掩码权重）。对比广义特征值（GEV）波束：矩阵束 $(\mathbf R_{\mathrm{tar}},\mathbf R_{\mathrm{int}})$ 的广义特征值为 $9$ 与 $1/9$，主广义特征向量同样沿 $[1,1]^\top$，但尺度任意，不加 BAN 或参考麦归一时会把目标放大 $2$ 倍。

**主特征向量提取 RTF 的适用边界**：只有当 $\mathbf R_{\mathrm{tar}}$ 接近秩一目标外积 $\phi\vec a\vec a^H$ 时主特征向量才对准真实 $\vec a$。若真实 $\vec a=[1,1]^\top$ 而掩码混入各向异性干扰，使 $\mathbf R_{\mathrm{tar}}=\vec a\vec a^H+\operatorname{diag}(0,3)=\begin{bmatrix}1&1\\1&4\end{bmatrix}$，解特征方程 $(1-\lambda)(4-\lambda)-1=0$ 得最大特征值 $(5+\sqrt{13})/2\approx 4.3028$。

对应的主特征向量偏斜至 $\vec v=[1,\ (3+\sqrt{13})/2]^\top\approx[1,\ 3.3028]^\top$。在 $\mathbf R_{\mathrm{int}}=\mathbf I_2$ 下，MVDR 权重 $\vec w=\vec v/\|\vec v\|_2^2$ 对真实目标的幅度增益 $\vec w^H\vec a=(1+3.3028)/(1+3.3028^2)$ 跌至 $0.3613$（功率增益 $-8.84\ \mathrm{dB}$）。

<a name="sec-8-4-5"></a>

#### 8.4.5 可运行的 cACGMM—SCM—MVDR 受控链

本仓库的[GSS 教学核心模块](../codes/chapters/ch08/core/gss_teaching.py)提供了纯 NumPy 编写的端到端 `cACGMM → 掩码 SCM → 两麦 MVDR` 实现。代码依次执行低能量门控、$8$ 轮带收缩正则的 cACGMM 迭代以及最终两麦 MVDR 波束合成：低于门限的点直接归入背景类，后验强制置为 $1$、其余类置 $0$（正文记背景类为 $j=0$，代码置于末列 `-1`），原始外积仍计入背景 SCM。

[GSS 演示脚本](../codes/chapters/ch08/examples/gss_teaching_demo.py)在 $16\ \mathrm{kHz}$ 下合成时长 $2\ \mathrm{s}$ 的两条独立高斯调制测试源：按本书 $1$ 起始麦号约定（代码 $0$ 起始索引对应 `0, 1`），源 $1$ 直达麦 $1$ 并在麦 $2$ 滞后 $2$ 点，源 $2$ 直达麦 $2$ 并在麦 $1$ 滞后 $2$ 点，叠加底噪均方根约 $0.003$。因自由场无混响故旁路 WPE，STFT 取 $256$ 点窗与 $128$ 点帧移。

下表用**去均值 SI-SDR（尺度不变信号失真比，严格定义见 §8.5 式(8-25)）**评价分离质量：它衡量输出中与目标对齐的分量能量和残余干扰失真能量的分贝比，数值越高代表串音与失真越小。在目标评分区间 $[0.2,1.45)\ \mathrm{s}$ 上的实测结果如下：

| 同一评分区间 $[0.2,1.45)\ \mathrm{s}$ 对比项 | 浮点去均值 SI-SDR（$\mathrm{dB}$） | 物理现象与管线行为说明 |
|---|---:|---|
| 参考麦 $1$ 原始混合输入 | $1.28$ | 含另一方向强干扰源与加性传感器噪声 |
| 正确活动标注驱动 GSS 输出 | $13.76$ | 球面聚类锁定目标方向，MVDR 压制反方向干扰（提升 $12.48\ \mathrm{dB}$） |
| 目标活动被全部漏标的输出 | $1.28$ | 目标后验全被门控置零，波束求解安全回退至参考麦 $1$ |

运行中全员静音帧背景后验恒为 $1$，非退化簇全程保持正定不触发奇异重置。五条配套音频以共同增益约 $0.6393$ 防削波导出，参数与状态摘要见[音频清单](../codes/chapters/ch08/gss_audio/MANIFEST.json)（面向大规模会议的 GPU 并行实现见 Raj 等，Interspeech 2023 与 [GPU-GSS 仓库](https://github.com/desh2608/gss)）。试听前请先调低音量：

- [第一路源](../codes/chapters/ch08/gss_audio/source_1.wav)
- [第二路源](../codes/chapters/ch08/gss_audio/source_2.wav)
- [混合双麦](../codes/chapters/ch08/gss_audio/mixture.wav)
- [正确活动输出](../codes/chapters/ch08/gss_audio/enhanced_correct.wav)
- [漏标输出](../codes/chapters/ch08/gss_audio/enhanced_missed.wav)

<a name="sec-8-5"></a>

### 8.5 分离指标与数据集口径

#### SI-SDR 的正交投影

在单通道与干声分离评测中，最普及的波形级指标是**尺度不变信号失真比（Scale-Invariant Signal-to-Distortion Ratio，SI-SDR）**。传统波形信噪比定义为 $\mathrm{SNR}=10\log_{10}(\|\vec s\|_2^2/\|\hat{\vec s}-\vec s\|_2^2)$。

即使输出与真值完全同形、仅把音量无失真减半（$\hat{\vec s}=0.5\vec s$），平方误差仍达 $0.25\|\vec s\|_2^2$（相对误差 $-6.02\ \mathrm{dB}$），使波形 SNR 从 $+\infty\ \mathrm{dB}$ 骤降至 **$+6.02\ \mathrm{dB}$**；若整体反相（$\hat{\vec s}=-\vec s$），误差能量高达 $4\|\vec s\|_2^2$，SNR 更跌至 **$-6.02\ \mathrm{dB}$**。

为此，[Le Roux 等（ICASSP 2019，§2.3 式(3)～(5)）](https://www.merl.com/publications/docs/TR2019-013.pdf) 先将等长实数估计 $\hat{\vec s}$（去均值口径下先减去样本均值）向非零参考 $\vec s$ 作**一维欧氏正交投影**，将平行分量定为有效目标 $\vec s_{\mathrm{tar}}=\alpha\vec s$、正交残差 $\vec e_{\perp}=\hat{\vec s}-\vec s_{\mathrm{tar}}$ 定为失真，再取能量分贝比（音量减半或反相时均保持 $+\infty\ \mathrm{dB}$）：

$$\begin{aligned}
\alpha&=\frac{\langle\hat{\vec s},\vec s\rangle}{\|\vec s\|_2^2},\qquad
\vec s_{\mathrm{tar}}=\alpha\vec s,\\
\mathrm{SI\text{-}SDR}&=10\log_{10}
\frac{\|\vec s_{\mathrm{tar}}\|_2^2}
{\|\hat{\vec s}-\vec s_{\mathrm{tar}}\|_2^2}.
\end{aligned}\tag{8-25}$$

![图154：尺度不变信噪比（SI-SDR）的正交投影几何、增益鲁棒性与静音段退化警示](../figures/fig154_sisdr_orthogonal_projection.png)

结合图 154 把几何直觉与工程陷阱一次看清：

- **图 154(a) 正交投影几何**：把估计向量 $\hat{\vec s}$ 垂直投影到参考目标 $\vec s$ 上，得平行目标 $\vec s_{\mathrm{target}}=\alpha\vec s$ 与正交误差 $\vec e_{\mathrm{noise}}=\hat{\vec s}-\alpha\vec s$。对 $\hat{\vec s}$ 乘任意正缩放 $c$，向量夹角 $\phi$ 严格不变，故 $\mathrm{SI\text{-}SDR}=10\log_{10}(\cot^2\phi)$ 保持恒定。
- **图 154(b) 增益偏移与静音段轴消失陷阱**：当输出被无失真放大 $2$ 倍（$+6\ \mathrm{dB}$）时，SI-SDR 稳稳保持 $15.0\ \mathrm{dB}$，传统未对齐 SDR 却暴跌至 $-0.4\ \mathrm{dB}$；但若目标处于静音段（$\|\vec s\|\to 0$），投影轴退化为 $0/0$ 无定义，须改测残余噪平。

**正交投影与夹角几何推导**：展开一维最小二乘误差 $g(\alpha)=\|\hat{\vec s}-\alpha\vec s\|_2^2=\|\hat{\vec s}\|_2^2-2\alpha\langle\hat{\vec s},\vec s\rangle+\alpha^2\|\vec s\|_2^2$ 并令导数为零，记估计与参考的向量夹角为 $\phi$：

$$\begin{aligned}
g'(\alpha)&=-2\langle\hat{\vec s},\vec s\rangle
 +2\alpha\|\vec s\|_2^2=0
 \implies\ \alpha=\frac{\langle\hat{\vec s},\vec s\rangle}{\|\vec s\|_2^2},\\
\langle\vec e_\perp,\vec s\rangle
&=\langle\hat{\vec s}-\alpha\vec s,\vec s\rangle
 =\langle\hat{\vec s},\vec s\rangle
  -\frac{\langle\hat{\vec s},\vec s\rangle}{\|\vec s\|_2^2}\|\vec s\|_2^2=0,\\
\|\hat{\vec s}\|_2^2
&=\|\alpha\vec s+\vec e_\perp\|_2^2
 =\|\alpha\vec s\|_2^2+\|\vec e_\perp\|_2^2,\\
\mathrm{SI\text{-}SDR}
&=10\log_{10}\frac{\|\hat{\vec s}\|_2^2\cos^2\phi}
  {\|\hat{\vec s}\|_2^2\sin^2\phi}
 =10\log_{10}\!\bigl(\cot^2\phi\bigr).
\end{aligned}$$

**SI-SDR 提升量（SI-SDRi）**定义为输出 SI-SDR 减去参考麦混合输入的 SI-SDR，两者需使用同一去均值与数值下限约定。同时需要留心两项关键盲区：

- **极性不变性陷阱**：因为 $\alpha$ 不限正负且分子取平方 $\|\alpha\vec s\|_2^2$，整段反相 $\hat{\vec s}=-\vec s$（$\alpha=-1,\ \phi=180^\circ$）同样给出 $+\infty\ \mathrm{dB}$。单句离线干声评分尚可接受，但用于长流跨块拼接或回投影核验时，仅看 SI-SDR 会彻底漏掉极性反转与音量台阶。
- **时移与线性滤波敏感性**：$\alpha$ 只是零阶单标量，哪怕多麦波束输出相对参考发生 $1$～$2$ 个采样点的传播时移（见练习 [E08-01](#e08-01)）或带有良性线性频响均衡，听感与 ASR 都清晰无比，单标量 SI-SDR 却会将其全判成失真。

**卷积不变信号失真比（CI-SDR，[Boeddeker 等，ICASSP 2021](https://doi.org/10.1109/ICASSP39728.2021.9414661)）**将单标量缩放扩充为短因果 FIR 卷积子空间的正交投影。先用最小尺寸看清卷积移位矩阵长什么样：对仅含 $N=3$ 个采样点的参考 $\vec s=[s_0,s_1,s_2]^\top$ 与 $L=2$ 抽头因果滤波器 $\vec h=[h_0,h_1]^\top$，完整卷积输出长 $N+L-1=4$，由一张 $4\times 2$ 移位矩阵张成：

$$\mathbf T_2(\vec s)\vec h
=\begin{bmatrix}
s_0 & 0\\
s_1 & s_0\\
s_2 & s_1\\
0 & s_2
\end{bmatrix}
\begin{bmatrix}h_0\\h_1\end{bmatrix}
=h_0\begin{bmatrix}s_0\\s_1\\s_2\\0\end{bmatrix}
+h_1\begin{bmatrix}0\\s_0\\s_1\\s_2\end{bmatrix}.$$

按评测库 `fgnt/ci_sdr` 的完整卷积口径推广到一般长度 $N$ 与 $L$ 抽头：估计末尾补 $L-1$ 个零记为 $\hat{\vec s}_{\mathrm{pad}}$，卷积矩阵 $\mathbf T_L(\vec s)\in\mathbb R^{(N+L-1)\times L}$ 的第 $\tau$ 列（$\tau=0,\dots,L-1$）正是参考信号向下移位 $\tau$ 点并补零的拷贝（元素 $s[t-\tau]$，越界取零），于是 $\mathbf T_L(\vec s)\vec h$ 张成所有 $L$ 抽头因果线性滤波结果：

$$\begin{aligned}
\hat{\vec h}_\star&=\arg\min_{\vec h\in\mathbb{R}^L}
\|\hat{\vec s}_{\mathrm{pad}}-\mathbf T_L(\vec s)\vec h\|_2^2
=(\mathbf T_L^\top\mathbf T_L)^{-1}
\mathbf T_L^\top\hat{\vec s}_{\mathrm{pad}},\\
\vec s_{\mathrm{tar}}&=\mathbf T_L(\vec s)\hat{\vec h}_\star,\quad
\mathrm{CI\text{-}SDR}=10\log_{10}
\frac{\|\vec s_{\mathrm{tar}}\|_2^2}
{\|\hat{\vec s}_{\mathrm{pad}}-\vec s_{\mathrm{tar}}\|_2^2}.
\end{aligned}\tag{8-26}$$

退化检验立即可核：当 $L=1$ 时无需补零，$\mathbf T_1(\vec s)=\vec s$ 退化为单列向量，式(8-26)的 $(\vec s^\top\vec s)^{-1}\vec s^\top\hat{\vec s}$ 严格还原为式(8-25)的 SI-SDR。滤波器长度 $L$ 决定评分允许吸收多长的线性响应（如 $16\ \mathrm{kHz}$ 下 $L=512$ 对应 $32\ \mathrm{ms}$），比较前应固定 $L$、去均值口径与参考定义。保留 $N+L-1$ 点完整尾部能防止 $L=N$ 时不惩罚窗外尾声而过拟合（对比手算见[练习 E08-25](#e08-25)，代码采用直接最小二乘求解避免显式求逆）。

#### 分离指标的报告口径

要让实验数字可复现、可对比，报告分离指标时需交代四项要素：

- **参考信号与通道定义**：明确参考是消声干声还是指定参考麦源图像，写明采样率与截断规则。
- **预处理与对齐自由度**：说明是否去均值、用 SI-SDR 还是 CI-SDR，以及固定算法时延是否已预先对齐。
- **排列与静音帧规则**：区分离线最优 PIT 排列与真实流式跨块关联，并注明静音段与零能量参考的处理方式。
- **输入基线与统计离散度**：给出同一函数测得的混合基线，多次随机实验一并报告均值与离散区间。

#### 数据集的录音与任务范围

不同公开数据集覆盖的声学退化差异很大，不宜跨数据集横向比较分贝高低。下表汇总六大主流基准的定位：

| 数据集 | 首要评测任务 | 音频构造与录制方式 |
|---|---|---|
| REVERB | 远场单人去混响与语音识别 | 仿真混响（三档 $T_{60}$）加真实房间多麦录音 |
| CHiME-5 / CHiME-6 | 真实家庭聚餐多人重叠语音识别 | 多台四麦设备同时录制。CHiME-6 对设备时钟和丢帧重新对齐 |
| WHAMR! | 含噪、含混响条件下的双人语音分离 | 基于 WSJ0-2mix 叠加实录环境噪声与合成房间混响 |
| WSJ0-2mix / 3mix | 无噪无混响纯净多人重叠分离 | 朗读干声直接按随机信干比线性相加 |
| LibriMix | 大规模跨语料干声/含噪重叠分离 | 基于 LibriSpeech 干声与 WHAM! 噪声合成，支持泛化评测 |
| LibriCSS | 连续会议长录音分离与多流识别 | 扬声器在真实会议室回放语料，由 $7$ 麦圆阵连续录制 |

引用各数据集数字时，逐项核对以下口径：

- **REVERB**：基于 WSJCAM0 语音，仿真集设 $0.25/0.5/0.7\ \mathrm{s}$ 三档 $T_{60}$，另含 MC-WSJ-AV 实录集，分 $8$ 麦、$2$ 麦与单麦赛道；比较时需注明通道数、识别后端与绝对/相对 WER 变化。
- **CHiME-5 与 CHiME-6 的录制**。每场部署 $6$ 台四麦 Kinect，共 $24$ 路远场通道。每台设备内的四路采样同步，CHiME-5 原始录音在设备之间存在时钟漂移，Kinect 还可能丢帧。每场另有 $4$ 名参与者的双耳录音，用于转写和同步。[CHiME-5 录制方式](https://www.chimechallenge.org/challenges/chime5/overview)
- **CHiME 赛道的评测输入**。CHiME-5 原挑战期间不向参赛者提供评测集双耳录音。CHiME-6 对原始录音重新对齐，其 Track 2 只允许用评测集双耳录音做阵列同步，日志、增强和识别使用赛道规定的远场输入。[CHiME-5 数据说明](https://www.chimechallenge.org/challenges/chime5/data.html) · [CHiME-6 Track 2 数据规则](https://www.chimechallenge.org/challenges/chime6/track2_data)
- **WHAMR!**：在 WSJ0-2mix 与 WHAM! 噪声上叠加合成 RIR，低、中、高三档 $T_{60}$ 分别为 $0.1$～$0.3\ \mathrm{s}$、$0.2$～$0.6\ \mathrm{s}$、$0.4$～$1.0\ \mathrm{s}$，提供 $8/16\ \mathrm{kHz}$ 与 `min`/`max` 版本，汇报时需写明目标是去混响干声还是保留混响源图像（见 [WHAMR! 论文 §2 与表 1](https://doi.org/10.1109/ICASSP40776.2020.9053327)）。
- **WSJ0-2mix / 3mix**：早期标准沙盒，双人集含 $30\ \mathrm{h}$ 训练、$10\ \mathrm{h}$ 验证与 $5\ \mathrm{h}$ 测试，默认 $8\ \mathrm{kHz}$（见 [Hershey 等，2016，§3.1](https://www.merl.com/publications/TR2016-003)），通过 [MERL 脚本](https://shadow.merl.com/research/highlights/deep-clustering)结合 [LDC93S6A](https://catalog.ldc.upenn.edu/LDC93S6A) 合成。
- **LibriMix**：开源规模更大，分 `clean`/`noisy`、`train-100`/`train-360`、`8/16 kHz` 与 `min/max` 组合，并衍生低重叠的 `SparseLibriMix`（见 [LibriMix 预印本](https://arxiv.org/abs/2005.11262)与[生成仓库](https://github.com/JorisCos/LibriMix)）。
- **LibriCSS**：面向连续会议长流评测，共 $10\ \mathrm{h}$（$10$ 个约一小时的会话，每个会话含 $6$ 个约十分钟的子会话，共 $60$ 个子会话），按重叠率分 `0S`、`0L`、`10%`、`20%`、`30%`、`40%` 六档，专门检验滑窗拼接与单人段防切碎（见 [LibriCSS 论文](https://doi.org/10.1109/ICASSP40776.2020.9053426)）。

<a name="sec-8-6"></a>

### 8.6 时频掩码、深度模型与连续语音分离

前两节的 BSS 与 GSS 都不需要大规模监督语料预训练，但在单麦克风（$M=1$）或高度重叠场景下，引入深度神经网络学到的语音先验往往能大幅突破线性空间自由度的上限。本节先讲清时频掩码的几何天花板与四代深度分离网络演进，再把短句分离器升级为面向长会议的**连续语音分离（CSS）**与输出一致性投影，最后简述声纹与文本条件提取。

#### 时频掩码与深度模型

为什么给混合语音乘上一张时频网格权重就能把不同人拆开？物理基础是语音的时频稀疏性——**时频不交叠假设（W-disjoint orthogonality，WDO）**：两位说话人在时域波形上时刻混叠，变换到高分辨率 STFT 平面后，基音谐波与共振峰大多落在不同时频格子里，多数非静默点由单一说话人占主导。

在单通道（或指定参考麦）STFT 域，最直观的分离方式是预测时频掩码 $M_n(f,t)$ 并逐点乘在混合复谱 $X(f,t)$ 上：

$$\hat S_n(f,t)=M_n(f,t)X(f,t).\tag{8-27}$$

围绕式(8-27)，监督语音分离定义了五类经典的**理想监督目标（oracle TF masks）**。记参考通道上第 $n$ 个源的真实复谱为 $S_n$、其余干扰加噪声复谱之和为 $V_{\bar n}$、混合复谱 $X_{\mathrm{ref}}=S_n+V_{\bar n}\ne 0$（省略下标 $(f,t)$），按值域与相位自由度递增对比如下：

| 掩码名称 | 理想公式定义 | 值域范围 | 复平面几何意义 |
|---|---|---|---|
| **IBM**（理想二值掩码） | $\mathbb{I}\bigl(\lvert S_n\rvert^2 > \tau\lvert V_{\bar n}\rvert^2\bigr)$（常取 $\tau=1$） | $\{0,1\}$ | 硬开关判决：目标占优则保留混合相量 $X_{\mathrm{ref}}$，否则置零 |
| **IRM**（理想比值掩码） | $\bigl(\lvert S_n\rvert^2\big/(\lvert S_n\rvert^2+\lvert V_{\bar n}\rvert^2)\bigr)^{\beta}$（常取 $\beta=1/2$） | $[0,1]$ | 按不相干能量比沿混合射线 $X_{\mathrm{ref}}$ 软收缩，完全沿用混合相角 $\angle X_{\mathrm{ref}}$ |
| **IAM / FFT-Mask**（理想幅度掩码） | $\lvert S_n\rvert / \lvert X_{\mathrm{ref}}\rvert$（训练常截断上界） | $[0,\infty)$ | 将混合相量伸缩到目标模长 $\lvert S_n\rvert$，相角仍锁在 $\angle X_{\mathrm{ref}}$ |
| **PSM**（相位敏感掩码） | $\dfrac{\lvert S_n\rvert}{\lvert X_{\mathrm{ref}}\rvert}\cos(\angle S_n-\angle X_{\mathrm{ref}})$<br>$=\dfrac{\operatorname{Re}(S_n X_{\mathrm{ref}}^*)}{\lvert X_{\mathrm{ref}}\rvert^2}$ | $(-\infty,\infty)$ | 将目标相量 $S_n$ 向混合射线 $X_{\mathrm{ref}}$ 作正交投影（实乘子最小二乘最优解） |
| **cRM / cIRM**（复理想比值掩码） | $\dfrac{S_n}{X_{\mathrm{ref}}}=\dfrac{\operatorname{Re}(S_n X_{\mathrm{ref}}^*)}{\lvert X_{\mathrm{ref}}\rvert^2}$<br>$+\mathrm{j}\dfrac{\operatorname{Im}(S_n X_{\mathrm{ref}}^*)}{\lvert X_{\mathrm{ref}}\rvert^2}$ | $\mathbb{C}$ | 复平面内同时执行幅度伸缩与相角旋转（实部恰为 PSM，虚部补齐正交分量） |

为何 **PSM** 是所有实数掩码中的最小均方误差最优解？对任意实数乘子 $m\in\mathbb{R}$，将复谱平方误差 $|mX_{\mathrm{ref}}-S_n|^2$ 展开并求导：

$$\begin{aligned}
\frac{\mathrm d}{\mathrm d m}
\bigl(m^2|X_{\mathrm{ref}}|^2
  -2m\operatorname{Re}(S_n X_{\mathrm{ref}}^*)
  +|S_n|^2\bigr)&=0\\
\implies\quad m^\star
&=\frac{\operatorname{Re}(S_n X_{\mathrm{ref}}^*)}{|X_{\mathrm{ref}}|^2}.
\end{aligned}$$

即便放开实数上界，乘以实数依然只能沿混合相量 $X_{\mathrm{ref}}$ 所在直线伸缩，例如 $X_{\mathrm{ref}}=1,S_n=-1$ 时最优实系数为 $-1$，能精确反相；其他相位角的目标仍有垂直于直线的分量；各掩码的原始定义见 Wang 等（2014）、Erdogan 等（2015）与 Williamson 等（2016）。下面的图 55 用 $500\ \mathrm{Hz}$ 与 $1250\ \mathrm{Hz}$ 两个频点把三种掩码的幅相天花板画得一清二楚：

![图55：实数与复数掩码的幅相表示边界与稳态均方误差对比](../figures/fig55_mask_representation.png)

读图 55 时按上、下两排观察：

- **图 55(a) $500\ \mathrm{Hz}$ 幅度天花板**：干扰与目标反相部分相消，混合幅度缩至 $0.02$ 而真实目标为 $0.1$。$[0,1]$ 有界实掩码最多保持 $0.02$，无界实掩码放大 $5$ 倍才能追上目标。
- **图 55(b) $1250\ \mathrm{Hz}$ 相位天花板**：混合落在 $45^\circ$ 射线（$0.1+0.1\mathrm{j}$），真实目标在虚轴 $0.1\mathrm{j}$。无论有界还是无界实掩码，都被钉在 $45^\circ$ 射线的垂足 $0.05+0.05\mathrm{j}$ 上，只有复数理想掩码能旋转到 $0.1\mathrm{j}$。
- **图 55(c) 稳态均方误差对比**：有界实掩码残留 MSE $=0.0057$，放开上界降至 $0.0025$（仍留有相位误差），复数理想掩码则归零；数值表与 $6$ 条试听音频见[练习 E08-21](#e08-21)。

当分离网络扩展到多麦克风阵列时，如何把跨通道空间线索送进网络？工程上有两条主流输入表征：

1. **显式空间特征（`cosIPD`/`sinIPD` 与 `ILD`）**：对阵元对 $(p,q)$，原始通道间相位差 $\Delta\phi_{pq}=\angle X_p-\angle X_q$ 在 $\pm\pi$ 处有 $2\pi$ 跳变，直接输入会破坏梯度平滑性。标准做法是将其映射到单位圆二维坐标，连同声级差拼进特征（[Wang 等，2018](https://doi.org/10.1109/ICASSP.2018.8461639)；[Gu 等，2019](https://doi.org/10.21437/Interspeech.2019-2266)）：

    $$\begin{aligned}
    \cos\mathrm{IPD}_{pq}(f,t)
    &=\cos\!\bigl(\Delta\phi_{pq}(f,t)\bigr)
     =\operatorname{Re}\!\left(\frac{X_p(f,t)X_q^*(f,t)}
     {|X_p(f,t)|\,|X_q(f,t)|}\right),\\
    \sin\mathrm{IPD}_{pq}(f,t)
    &=\sin\!\bigl(\Delta\phi_{pq}(f,t)\bigr)
     =\operatorname{Im}\!\left(\frac{X_p(f,t)X_q^*(f,t)}
     {|X_p(f,t)|\,|X_q(f,t)|}\right),\\
    \mathrm{ILD}_{pq}(f,t)
    &=20\log_{10}\frac{|X_p(f,t)|+\varepsilon}
      {|X_q(f,t)|+\varepsilon}.
    \end{aligned}\tag{8-28}$$

    在非零频格上，归一化互谱实虚部直接给出单位圆坐标，免去了 `atan2` 开销。若为防除零在分母加 $\varepsilon$，低能量点会被乘上衰减因子 $|X_p||X_q|/(|X_p||X_q|+\varepsilon)$，不再严格落在单位圆上。

2. **原始多通道堆叠复谱（Stacked RI）**：现代多麦复谱骨干网直接将 $M$ 支麦的实部与虚部堆成 $2M$ 通道输入，由网络隐式学习空时耦合，省去人工选阵元对，但对跨几何泛化要求更高。

为了摆脱固定长窗 STFT 的高延迟与实掩码相位瓶颈，深度学习分离还发展出“编码器—掩码网—解码器”可学习潜空间范式（潜表示记为 $\vec h$）：

$$\begin{aligned}
\vec h&=E_\theta(\vec x),\\
\hat{\vec s}_n&=D_\theta(\vec m_n\odot \vec h).
\end{aligned}\tag{8-29}$$

编码器 $E_\theta$ 用一维短卷积把时域波形 $\vec x$ 映为潜特征 $\vec h$，骨干网估计源掩码 $\vec m_n$，转置卷积解码器 $D_\theta$ 直接重构波形 $\hat{\vec s}_n$（早期深度聚类则将时频点映为嵌入再聚类，见 [Hershey 等，2016](https://arxiv.org/abs/1508.04306)）。

站在全章视角，把前面三节和本节的十余个经典模型收束成一条清晰的**“四大范式演进”脉络**——每一代都在解决客厅“左男声 A + 右女声 B”在真实落地中的上一代瓶颈：

1. **范式一 · 统计盲源分离（§8.3：AuxIVA / ILRMA / OverIVA / FastMNMF）**：免训练，直接利用跨频包络、低秩音色或满秩空间协方差拆解确定与超定混合；缺点是需要数秒统计窗且难以应对单麦（$M=1$）欠定混合。
2. **范式二 · 空间聚类与导引波束（§8.4：cACGMM + 掩码 MVDR / GSS）**：引入外部说话人活动时间戳锁死跨频排列，再靠无失真线性波束稳健抗击真实房间强混响；缺点是依赖上游说话人日志与多帧上下文窗。
3. **范式三 · 时频掩码与复谱网格神经网**：本节代表包括 TF-Mask、[TF-GridNet（2023）](https://doi.org/10.1109/TASLP.2023.3304482)、[TF-Locoformer（2024）](https://arxiv.org/abs/2408.03440)、[SpatialNet（2024）](https://doi.org/10.1109/TASLP.2024.3357036) 与 [MISO-BF-MISO（2021）](https://doi.org/10.1109/TASLP.2021.3083405)。它们在 STFT 二维复谱网格上交替跨频与跨时间建模，直接回归各源复谱或驱动解析 MVDR，兼顾单麦欠定、精细谐波保真与远场多麦混响稳健性；流式与跨阵变体还包括 [VarArray（2022）](https://doi.org/10.1109/ICASSP43922.2022.9746876)、DeFTAN-II（2024）与 [Online SpatialNet（2024）](https://doi.org/10.1109/LSP.2024.3418714)。
4. **范式四 · 端到端波形与双路径/状态空间网络**：本节代表包括 [Conv-TasNet（2019）](https://doi.org/10.1109/TASLP.2019.2915167)、[DPRNN（2020）](https://doi.org/10.1109/ICASSP40776.2020.9054266)、[SepFormer（2021）](https://doi.org/10.1109/ICASSP39728.2021.9413901)、[S4M（2023）](https://doi.org/10.21437/Interspeech.2023-696) 与 MossFormer2（2024）。它们用 $2\ \mathrm{ms}$ 可学习短一维卷积绕开长 STFT 窗，再借“块内 × 块间”双路径折叠或状态空间模型（SSM）破解长句显存瓶颈，将编码延迟压至数毫秒级。

下表把四大范式按核心机制、适用场景与工程选型边界并排汇总：

| 演进范式 | 代表方法 | 核心建模机制 | 首选落地场景与主要边界 |
|---|---|---|---|
| **① 统计盲源分离** | AuxIVA、ILRMA、OverIVA、FastMNMF | 跨频包络独立性、低秩音色基或共享空间对角化 | 免训练快速分离多麦确定/超定混合；单麦欠定与短时突发语段受限 |
| **② 空间聚类 / GSS** | cACGMM + 掩码 MVDR（GPU-GSS） | 活动时间门控锁排列 + 球面聚类 + 线性无失真波束 | 真实强混响多麦会议室转写；依赖上游活动标注与多秒上下文 |
| **③ 时频掩码与复谱网格** | TF-GridNet、TF-Locoformer、SpatialNet、MISO-BF-MISO | STFT 复谱交替跨频/跨时间建模，无缝衔接 `cosIPD/sinIPD` 与 MVDR | 远场多麦混响与高精度离线/半流式分离首选；全频算力较重，端侧常配梅尔子带压缩 |
| **④ 端到端波形 / 双路径** | Conv-TasNet、DPRNN、SepFormer、S4M、MossFormer2 | $2\ \mathrm{ms}$ 短卷积编码 + 时域卷积网络（TCN）/ 双路径 / SSM 潜空间掩码 | 近讲干声与超低编码延迟场景首选；无显式频率轴，强混响远场回落较明显，流式须锁定因果层归一化（`cLN`） |

**工程选型一句话决策**：追求极低编码延迟且环境接近干声近讲，先试范式④；只要进入真实远场多麦混响会议室，范式③（及其与解析 MVDR 级联的 `MISO-BF-MISO`）或离线带日志的范式②通常更稳健。

**解剖 TF-GridNet 端到端闭环（范式③的完整数据流）**：以当前远场多麦分离代表 **TF-GridNet** 为例，走通一次“从多麦录音到多路人声”的完整端到端流程。首先把 $M$ 支麦的 STFT 实部与虚部沿通道轴拼接成形状 `(2M, F, T)` 的 Stacked RI 张量，经一层 2D 卷积与归一化融合局部跨麦相位差与宽带纹理，映射为隐藏特征网格 `(C, F, T)`。

接着特征依次穿过 $B$ 个堆叠的 **GridNet 块**，每块内做三步交替扫描（标准版为离线双向，流式部署时将时间维与注意力改为单向因果）：① **帧内跨频双向扫描**（沿频率轴 $F$ 串联同一时刻的基音与高次泛音，防高低频串槽）；② **子带跨时间双向扫描**（沿时间轴 $T$ 追踪单一频点的连续能量轨迹并压低混响尾）；③ **跨帧全频自注意力**（压缩帧级摘要做全局关联，借独白段锁定整句说话人身份）。末端经反卷积直接输出参考麦上 $N$ 路复谱实虚部 `(2N, F, T)`，逆 STFT 还原 $N$ 路波形后，直接送入 §8.1 整句级 **uPIT** 与 §8.5 **负 SI-SDR** 损失端到端训练。

下表进一步从四个系统维度对比范式④与范式③两类主流神经路线：

| 对比维度 | 时域端到端编解码分离（Conv-TasNet / DPRNN / SepFormer） | 时频域复谱网格分离（TF-GridNet / TF-Locoformer / Online SpatialNet） |
|---|---|---|
| 算法固有帧延迟 | 超短编码窗（约 $2$～$4\ \mathrm{ms}$），理论编码延迟极低 | 受 STFT 分析/合成窗制约（帧长 $16$～$32\ \mathrm{ms}$、帧移 $4$～$16\ \mathrm{ms}$） |
| 混响与谐波保真度 | 无显式频率轴对齐，长混响拖尾下泛化回落较明显 | STFT 天然展开基音谐波与子带衰减尾，远场混响稳健性占优 |
| 多麦空间相位兼容性 | 时域卷积核较难直接对接经典窄带 RTF/SCM 或解析波束 | 无缝接入堆叠复谱或式(8-28) `cosIPD/sinIPD/ILD`，易于与 WPE/MVDR 级联 |
| 序列长度与算力缩放 | 短帧移令时间步数大增，长句须借双路径或 SSM 降维 | 时间步大幅缩短，全频网格随频点数 $F$ 线性增长，端侧常配梅尔子带压缩 |

落地流式神经模型前建议核查两项接口约定：第一，文献中的 SI-SNR 与 SI-SDR 在去均值正交投影下等价，但不同仓库的均值扣除或数值下限（floor）实现偶有差异，对比时宜用同一脚本重算；第二，**模型结构因果不等于推理接口支持跨块无损续算**——上线前建议对比“整段一次前向”与“切块带缓存逐块前向”的逐样本一致性（详细源码核查见[神经分离源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#neural)）。

部署流式逐频—跨带骨干网时，可按式(8-30)先估算**线性投影每秒所需的乘累加次数（MAC/s）**。一个 $D\times D$ 权重矩阵乘以 $D$ 维特征向量，输出 $D$ 个分量各有 $D$ 次乘累加，恰好消耗 $D^2$ 次 MAC。设帧移 $H$ 点（帧率 $R=f_s/H$）、骨干 $B$ 层、每层对 $F$ 个子带各执行 $K_{\mathrm{proj}}$ 次 $D\times D$ 线性投影，则这些投影的总算力为：

$$\begin{aligned}
\mathrm{MAC/s}&=R\cdot B\cdot F\cdot K_{\mathrm{proj}}D^2,
\qquad R=\frac{f_s}{H}.
\end{aligned}\tag{8-30}$$

以 $f_s=16\ \mathrm{kHz}$、$H=128$（$R=125\ \mathrm{帧/s}$）、$B=4$、$D=64$、$K_{\mathrm{proj}}=4$ 为例，在线性投影配置和帧率固定时，频带数从 $256$ 减至 $64$，投影算力从约 $2.10$ 降至 $0.524\ \mathrm{GMAC/s}$，即原来的四分之一。完整核算见[练习 E08-26](#e08-26)。

真实模型还需要计算特征转换和骨干里的其他运算。Mel-McNet 把通道间相位差信息映射到梅尔域，输出增强后的对数梅尔谱。六通道 CHiME-3 仿真集的结果表中，原版 McNet 为 $115.13\ \mathrm{GFLOP/s}$。Mel-McNet 的增强网络为 $43.75\ \mathrm{GFLOP/s}$，声码器另需 $3.21\ \mathrm{GFLOP/s}$，合计 $46.96\ \mathrm{GFLOP/s}$，整体下降约 $59\%$。[Yang 等，Interspeech 2025，表 1](https://www.isca-archive.org/interspeech_2025/yang25k_interspeech.pdf)

**未知说话人数下的递归剥离：OR-PIT 与 RSAN**。固定输出头数 $N$ 的 `uPIT` 模型在人数动态超出上限时受限，学术界提出了两类递归逐人剥离框架：

- **一分其余置换不变训练（OR-PIT，Takahashi 等，Interspeech 2019）**：用固定二输出网络把混合拆为一位前景说话人 $\hat s_1$ 与其余人的残余混合 $\hat r_1$，再把 $\hat r_k$ 递归送回网络直至停止头触发。它能在单人段一步停止，但串扰误差与延迟随人数 $N$ 串行累积。
- **循环选择性注意力网络（RSAN，Kinoshita 等，ICASSP 2018）**：在 STFT 域维护非负**残余掩码预算** $R^{(k)}$（初值 $R^{(0)}=\mathbf 1$），第 $k$ 步结合 $R^{(k-1)}$ 输出掩码 $M^{(k)}$ 并更新：

  $$R^{(k)}=\max\!\bigl(0,\;R^{(k-1)}-M^{(k)}\bigr).$$

  当剩余预算均值 $\frac{1}{FT}\sum_{f,t}R^{(k)}_{ft}<\tau$ 时终止（与[2019 年块在线版 §2.1～2.2](https://arxiv.org/pdf/1902.07881) 一致）。它无需把残余波形反复送回编码器，但在强混响与长会议中仍面临停止门限敏感与延迟递增问题，因此工业会议前端通常优先采用下文的**双槽流式 CSS**，或在第 15 章引入日志导引架构。

#### 连续录音的分块与说话人对应

实验室基准多是几秒长的裁切短句，真实会议则是长达数小时的连续音频流：活跃人数随时在 $0,1,2$ 乃至多人间切换，显存与实时延迟也不允许攒够整场再处理。**连续语音分离（Continuous Speech Separation，CSS）**将短句分离器改造成长流前端，整体流程如图 103 所示。

![图103：连续语音分离（CSS）滑窗与重叠区槽位拼接](../figures/fig103_css_window_stitching.png)

先看图 103 中窗口 1 到窗口 2 的两条输出。窗口 2 把 A 和 B 的槽位对调，重叠区 1 的匹配负责把它们接回原来的轨道。随后校正同轨信号的极性和增益，用互补权重 $(1-r,r)$ 淡变。A 结束后，窗口 3 可把 C 接到空出的轨 1。两条轨道各自在同一时刻至多保留一位说话人，A、B 重叠说话时两条轨道可以同时有声。[LibriCSS 论文 §2](https://arxiv.org/abs/2001.11482)

工程落地 CSS 需明确四项核心协议：

1. **滑窗分块与三段上下文边界**：因为窗口首尾边缘缺少足够上下文语境，分离质量往往弱于窗体中段，工业 CSS 常将每个处理块（如 $1.2\ \mathrm{s}$ 或 $2.4\ \mathrm{s}$）划分为“左侧历史缓冲 + 中间有效输出 + 右侧未来前瞻”三段，只截取中间高质量段送入拼接。
2. **互补重叠加权拼接**：规定块移步长与重叠窗，使相邻块在重叠区的权重之和严格等于 $1$。
3. **跨块输出槽位对齐（stitching）**：利用重叠区波形相关性或声纹嵌入，消除各块独立推理导致的跨块槽位翻转。
4. **单人段旁路与防清擦音吞字**。单人说话时，高频清擦音（如 `/s/`、`sh`）不含周期基音且能量窄带分散，容易被双槽分离器误当成另一路噪声而扔进副槽，若直接丢弃副槽就会出现“吞词尾/丢字”。[E08-26](#e08-26) 用能量比 $\eta_{\mathrm{dB}}=10\log_{10}(E_{(2)}/E_{(1)})$ 演示这一机制；由于轻声第二说话人也会产生低能量比，工程上可先通过独立的说话人数或重叠检测确认单人再合并，判不清时保留双槽。[Wang 等，2021，预印本 §III-B](https://arxiv.org/abs/2103.02378)

在线部署没有干净参考，最轻量的跨块对齐是比对相邻两块重叠区波形的相似度。记前一块第 $i$ 槽与当前块第 $j$ 槽在重叠区内的去均值列向量为 $\vec u_i,\vec v_j$，在两路能量高于静音门限时，计算绝对归一化互相关矩阵 $C_{ij}$ 并求最优排列 $\hat\pi$：

$$\begin{aligned}
C_{ij}&=\frac{|\vec u_i^\top \vec v_j|}
{\|\vec u_i\|_2\|\vec v_j\|_2},\\
\hat\pi&=\arg\max_{\pi\in\mathcal S_N}
\frac{1}{N}\sum_i C_{i,\pi(i)}.
\end{aligned}\tag{8-31}$$

使用式(8-31)时，只有重叠区能量充足且最优排列显著领先次优排列，才更新槽位对应关系。遇到全员静音或两槽雷同，应返回未确定状态。可暂时保留已有的对应关系，等再次取得有声片段后再用声纹辅助关联。分子取绝对值兼容了块间极性反转。**选定排列后仍须在重叠区对齐极性与标量增益**，避免反相波形在拼接区相消。

槽位配对后，用重叠区的原始样本拟合实际施加的增益。记前块第 $n$ 路为 $\vec p_n$，当前块已配对的第 $\hat\pi(n)$ 路为 $\vec c_{\hat\pi(n)}$。式(8-31)只在匹配时去均值。拟合前先检查当前块重叠区的 RMS，低于门限时跳过增益估计。若采集链路存在直流偏置，应在此之前对待拼接波形统一去直流。否则无截距最小二乘会受偏置影响（见[练习 E08-24](#e08-24) 式(8-39)～(8-40)）。

$$\begin{aligned}
g_n&=\arg\min_{g\in\mathbb R}
  \|\vec p_n-g\vec c_{\hat\pi(n)}\|_2^2
  =\frac{\vec c_{\hat\pi(n)}^\top\vec p_n}
   {\|\vec c_{\hat\pi(n)}\|_2^2},\\
\vec c_n^{\mathrm{cal}}&=g_n\vec c_{\hat\pi(n)}.
\end{aligned}$$

将 $g_n$ 乘到当前块对应的整路波形上。负号校正反相，模长 $|g_n|$ 补偿幅度跳变。完成重排与极性/增益校准后，记全局时间轴上第 $b$ 块第 $n$ 路对齐波形为 $y_{bn}[t]$，用非负窗 $w_b[t]\ge 0$ 做归一化重叠相加（Overlap-Add）：

$$\begin{aligned}
\hat s_n[t]&=\frac{\sum_b w_b[t]y_{bn}[t]}{\sum_b w_b[t]},\\
\sum_b w_b[t]&>0.
\end{aligned}\tag{8-32}$$

相邻块采用互补线性斜坡窗时分母恒为 $1$。同时需算清流式等待账本：设两块分别覆盖 $[0,1.2)\ \mathrm{s}$ 与 $[0.8,2.0)\ \mathrm{s}$（重叠 $0.4\ \mathrm{s}$），虽然 $[0,0.8)\ \mathrm{s}$ 在 $1.2\ \mathrm{s}$ 即可交付，但重叠区 $[0.8,1.2)\ \mathrm{s}$ 必须等到第二块在 $2.0\ \mathrm{s}$ 收齐并算完拼接后才能输出，实际输入等待达 $0.8$～$1.2\ \mathrm{s}$（时序核查见[第 10 章 E10-17](10_engineering-practice.md#e10-17)）。

下面的图 38 展示了式(8-31)与式(8-32)在受控双音实验上的实际拼接效果（完整手算与 $4$ 条试听 WAV 见[练习 E08-16](#e08-16)）：

![图38：跨块槽位交换的重叠相关匹配与连续包络恢复](../figures/fig38_css_overlap.png)

逐幅拆读图 38：

- **图 38(a) 重叠相关热力图**：反对角线两项（$1.00$）远高于主对角线（$20/101\approx 0.198$），不看任何干净参考就识别出第 $2$ 块发生了槽位翻转，选定排列 `[1, 0]`。
- **图 38(b) 未关联硬拼**：槽 $0$ 在灰色 $0.8$～$1.2\ \mathrm{s}$ 重叠区内 $250\ \mathrm{Hz}$ 主分量持续跌落，被 $625\ \mathrm{Hz}$ 干扰源彻底取代，全段 SI-SDR 跌至约 $-3.34\ \mathrm{dB}$。
- **图 38(c) 重叠关联拼接**：交换对齐并交叉淡变后，槽 $0$ 在整个 $2\ \mathrm{s}$ 内稳稳锁住 $250\ \mathrm{Hz}$ 目标源，SI-SDR 恢复至 $+20.00\ \mathrm{dB}$。

然而，**排列对齐只是跨块拼接的第一步——极性跳变同样致命**。回顾 §8.1 G07 第 5 段真实样本（[CSS 块边界极性跳变](../assets/real_audio_clinic/audio/g07_css_polarity_click.wav)）：哪怕每 $0.6\ \mathrm{s}$ 的窗口把男声 A 都稳稳送进了同一个槽位，只要相邻块输出出现一次正负号翻转，拼接瞬间波形突跳就会在 $0.6/1.2/1.8/2.4/3.0\ \mathrm{s}$ 炸出 $5$ 处刺耳的“咔哒”声。这种随机反相的根源正是 §8.5 指出的 **SI-SDR 极性不变性陷阱**：训练损失对 $\hat{\vec s}$ 与 $-\hat{\vec s}$ 给出完全相同的满分，使网络对正反相毫无约束，滑窗逐块前向时就可能这块输出正号、下一块翻成负号。

从代数上可以算清为什么仅靠绝对互相关匹配会失效：设重叠区 $[0.8,1.2)\ \mathrm{s}$ 内的线性过渡进度为 $r=(t-0.8)/0.4\in[0,1]$（前块权重 $1-r$、后块权重 $r$）。若第 $2$ 块顺序正确却带着 $-2$ 倍极性翻转与增益跳变，未校正叠合幅度 $(1-r)\cdot 1+r\cdot(-2)=1-3r$ 会在 $r=1/3$（约 $0.933\ \mathrm{s}$）处精确过零相消。

仅翻极性虽得 $1+r$ 避开零点，却仍留 $+6\ \mathrm{dB}$ 音量台阶；唯有先去直流再按重叠区最小二乘乘以标量 $g_n=-1/2$，才能使包络恒为 $1$，正如图 71 所示（四点手算与完整双窗误差见[练习 E08-24](#e08-24) 式(8-39)～(8-40)）：

![图71：槽位排列对齐后的极性与增益跳变校正及相对误差对比](../figures/fig71_css_polarity_gain.png)

读图 71 的四幅子图可以看到三种处理策略的分水岭：

- **图 71(a) 重叠区幅值包络**：随进度 $r\in[0,1]$ 推进，未校正曲线 $1-3r$ 从 $+1$ 跌向 $-2$ 并穿过零轴；仅翻极性曲线 $1+r$ 爬升至 $+2$（$+6\ \mathrm{dB}$ 台阶）；完整标量校正始终平直保持在 $1$。
- **图 71(b) 相消零点局部波形**：在 $r=1/3$（约 $0.933\ \mathrm{s}$）虚线处，未校正波形缩至零点再反相膨胀，听感上出现明显断声。
- **图 71(c)–(d) 主窗与后窗归一化均方误差（NMSE）**：未校正误差达 $4.15$ 与 $9.00$，仅翻极性仍残留 $0.46$ 与 $1.00$，完整标量校正后两窗误差均精确归零。

**长会议 CSS + 多流 ASR 的词错率（WER）指标选型**：

- 仅验收**未接全局说话人日志**的匿名双槽 CSS 分流转写质量，选用允许按参考话段灵活指派输出流的 **`ORC-WER`**；
- 若 CSS 之后级联了全局说话人日志或声纹聚类、要求整场分轨保持同一身份，选用整场锁死唯一排列的 **`cpWER`**，长会议中进一步采用带时间容差的 **`tcpWER`** 防止跨分钟高频词错配；
- 若产品还绑定注册实名档案并追责到具体发言人，则选用 **`sa-WER`**；
- 四类指标的统一数学定义、四词槽位交换手算及话段/时间容差协议统一归口于[第 11 章 §11.2](11_selection-guide.md#sec-11-2)（式(11-1) 与练习 [E11-16](11_selection-guide.md#e11-16)/[E11-17](11_selection-guide.md#e11-17)），会议系统级架构选型与 `cpWER` 双倍惩罚机理另见[第 15 章 §15.7](15_target-extraction-diarization.md#sec-15-7)。

#### 混合一致性与STFT一致性 [★★ 进阶选读]

神经网络直接预测复谱 $\widehat y_1,\dots,\widehat y_N$ 时，容易违背两条物理约束——各路估计之和不等于混合谱 $x$，或相邻 STFT 帧在重叠时间点上给出的波形值相互冲突。**混合一致性（mixture consistency）**与 **STFT 一致性**是架在输出端的两层可微投影，专门修补物理自洽性。

先看单时频点上的**加权混合一致性投影**。设 $N$ 条估计 $\widehat y_n$ 与混合观测 $x$ 对齐在同一参考麦尺度下（含环境噪声时应给噪声单列第 $N+1$ 槽，避免说话人槽位吞下背景噪声）。给定正不确定度权重 $v_n>0$（$v_n$ 越大说明该路越不确定、允许分摊越多残差），求解最小加权平方修正问题：

$$\begin{aligned}
\min_{\{y_n\}}\quad&\frac{1}{2}\sum_{n=1}^N
\frac{|y_n-\widehat y_n|^2}{v_n},\\
\text{满足}\quad&\sum_{n=1}^Ny_n=x.
\end{aligned}\tag{8-33}$$

先看一个两源数字例：设混合 $x=4$、初始估计 $\widehat y_1=1,\ \widehat y_2=1$（尚差残差 $r=2$），若第 $2$ 路不确定度是第 $1$ 路的 $3$ 倍（$v_1=1,\ v_2=3$），最优分配把残差按 $1:3$ 拆分，第 $1$ 路加 $0.5$、第 $2$ 路加 $1.5$ 得到 $(1.5,\ 2.5)$（完整代价对比见[练习 E08-20](#e08-20)）。

**复拉格朗日推导**：复等式约束 $u=\sum_{n=1}^N y_n-x=0$ 等价于“实部为零、虚部也为零”两条实数等式。引入复乘子 $\eta=\eta_r+\mathrm{j}\eta_i\in\mathbb{C}$ 并将 $u$ 拆成 $u_r+\mathrm{j}u_i$，则 $\operatorname{Re}(\eta^*u)=\eta_r u_r+\eta_i u_i$ 恰好把两条实约束合成一个实标量罚项，保证拉格朗日函数始终是可求极值的实值函数（仿射投影背景见[第 0 章 §0.3](00_math-foundations.md#sec-0-3) 与[§0.4](00_math-foundations.md#sec-0-4)）：

$$\mathcal L(\{y_n\},\eta)=\frac{1}{2}\sum_{n=1}^N\frac{|y_n-\widehat y_n|^2}{v_n}
+\operatorname{Re}\!\left[\eta^*\Bigl(\sum_{n=1}^N y_n-x\Bigr)\right].$$

把模方拆成 $|y_n-\widehat y_n|^2=(y_n-\widehat y_n)(y_n^*-\widehat y_n^*)$，并展开 $\operatorname{Re}(\eta^*u)=\frac{1}{2}(\eta^*u+\eta u^*)$。由 Wirtinger 复微分规则（[第 0 章 §0.4.1 式(0-30)](00_math-foundations.md#sec-0-4-1)），把 $y_n$ 视作常量对 $y_n^*$ 求偏导，第一项的系数 $1/2$ 保持不变（不出现实微分的 $2$ 倍因子），与第二项的 $1/2$ 同步约去：

$$\begin{aligned}
\frac{\partial\mathcal L}{\partial y_n^*}
=\frac{1}{2}\frac{y_n-\widehat y_n}{v_n}+\frac{1}{2}\eta&=0
\implies\quad y_n=\widehat y_n-\eta v_n.
\end{aligned}$$

对 $n=1,\dots,N$ 求和并代入等式约束 $\sum_{j=1}^N y_j=x$，解出 $-\eta$：

$$\begin{aligned}
x=\sum_{j=1}^N y_j=\sum_{j=1}^N\widehat y_j-\eta\sum_{j=1}^N v_j
\implies\quad -\eta=\frac{x-\sum_{j=1}^N\widehat y_j}{\sum_{j=1}^N v_j}.
\end{aligned}$$

将 $-\eta$ 代回 $y_n=\widehat y_n-\eta v_n$，得到按不确定度比例分配残差的闭式映射，下文将其记为**加权混合一致性投影算子 $\mathcal P_{\mathrm{mix}}$**（见 [Wisdom 等，ICASSP 2019，§3.2 式(6)～(9)](https://arxiv.org/pdf/1811.08521)）：

$$y_n=\widehat y_n+\frac{v_n}{\sum_jv_j}
\left(x-\sum_j\widehat y_j\right).\tag{8-34}$$

自检两项极限：将式(8-34)对所有 $n$ 求和，权系数之和为 $1$，故 $\sum_n y_n=x$ 严格成立；若各路等权，则退化为均分残差 $\frac{1}{N}(x-\sum_j\widehat y_j)$。

再看处理跨帧重叠冲突的 **STFT 一致性投影**。因为 STFT 相邻帧在时域高度重叠，逆 DFT 得到的相邻加窗片段在共享采样点上必须还原出同一波形值（冲突手算见[第 2 章 E02-18](02_basics-signal-model.md#e02-18)）。记满足完美重构的分析算子为 $\mathcal S$、逆变换合成算子为 $\mathcal S^{-1}$，先合成回时域再重新分析即构成线性幂等算子 $\mathcal P_{\mathcal S}$：

$$\begin{aligned}
\mathcal P_{\mathcal S}(Y)&=\mathcal S\!\left(\mathcal S^{-1}(Y)\right),\\
Y&=\mathcal P_{\mathcal S}(Y).
\end{aligned}\tag{8-35}$$

满足第二行不动点条件的复谱才对应合法的时域波形。

**两个投影串在一起，先做 $\mathcal P_{\mathrm{mix}}$（混合修正）还是先做 $\mathcal P_{\mathcal S}$（STFT 一致性）？** 设混合谱 $X$ 本身来自真实波形，满足 $\mathcal P_{\mathcal S}(X)=X$：

1. **先 $\mathcal P_{\mathrm{mix}}$ 后 $\mathcal P_{\mathcal S}$（推荐次序）**：对每路输出 $Y_n'=\mathcal P_{\mathcal S}\bigl(\mathcal P_{\mathrm{mix}}(\widehat Y)_n\bigr)$，由幂等性 $\mathcal P_{\mathcal S}^2=\mathcal P_{\mathcal S}$ 自动满足 STFT 一致性；再由 $\mathcal P_{\mathcal S}$ 的线性性验证混合一致性：

    $$\begin{aligned}
    \sum_{n=1}^N Y_n'
    =\sum_{n=1}^N \mathcal P_{\mathcal S}\!\bigl(\mathcal P_{\mathrm{mix}}(\widehat Y)_n\bigr)
    =\mathcal P_{\mathcal S}\!\left(\sum_{n=1}^N \mathcal P_{\mathrm{mix}}(\widehat Y)_n\right)
    =\mathcal P_{\mathcal S}(X)=X.
    \end{aligned}$$

    可见 $\mathcal P_{\mathcal S}\circ \mathcal P_{\mathrm{mix}}$ 一次同时满足两条一致性。

2. **先 $\mathcal P_{\mathcal S}$ 后 $\mathcal P_{\mathrm{mix}}$（反序易破坏一致）**：当归一化比例 $\alpha_n(f,t)=v_n(f,t)/\sum_j v_j(f,t)$ 随帧或频点变化时，逐点时变乘法不能与跨帧重叠相加 $\mathcal P_{\mathcal S}$ 交换；虽然加和仍等于 $X$，却会重新撕裂共享采样点、破坏 STFT 一致性（练习 [E08-22](#e08-22) 用 $6$ 点波形算出两种次序在共享点上相差 $1/8$）。

从物理作用看，一致性投影只能修补加和守恒与跨帧自洽，本身不能凭空创造声源独立性；若上游分离失败，投影后仍只输出混合残影。

#### 按注册身份提取说话人

许多端侧通话与语音助手场景不需要拆出房间里的所有人，而只想提取“提前录过几秒声纹的那位机主”。**目标说话人提取（Target Speaker Extraction，TSE，如 [SpeakerBeam 系列](https://doi.org/10.1109/JSTSP.2019.2922820)）**把注册语音提取的声纹嵌入（或视觉唇动、方向角线索）通过拼接、特征线性调制（FiLM）或交叉注意力注入分离骨干网，直接输出单路目标音频。

这一范式用注册身份锁死输出，省去了匿名多槽 PIT 排列与多路后处理，并与第 6 章 §6.5.3 个性化回声消除（pAEC）及端侧声纹隐私合规一脉相承。需要注意的是，短注册信道失配或同性别相似音色仍可能引发错提或泄漏，系统化建模见[第 15 章 §15.2](15_target-extraction-diarization.md#sec-15-2)。

#### 用文字指定要分离的声音

如果连预录声纹也没有，希望直接输入自然语言提示词（如 `"键盘敲击声"` 或 `"婴儿哭声"`）来剥离目标声音，则进入**语言查询通用音源分离**领域。典型框架先用对比语言—音频预训练模型（如 [CLAP](https://arxiv.org/abs/2206.04769)）把文本编码成语义向量，再门控调制音频分离网络提取匹配声源（代表工作 **AudioSep** 见 *IEEE/ACM TASLP* 2025，[正式论文](https://doi.org/10.1109/TASLP.2024.3520017)与[官方仓库](https://github.com/audio-agi/audiosep)）。文本查询面向宽泛声学类别，无法替代声纹级 TSE 对特定个人的身份区分。

条件注入算子、沉默段双态损失、视听多模态同步以及模块化会议前端（`TS-VAD → WPE + GSS → ASR`）与联合识别（`SOT`、`DiCoW`）的取舍，将在[第 15 章](15_target-extraction-diarization.md) 系统展开。

<a name="sec-8-7"></a>

### 8.7 教学代码与源码复现

#### 本地可运行模块与回退

本仓库的[语音分离教学核心模块](../codes/chapters/ch08/core/separation.py)与[流式评测配套模块](../codes/chapters/ch08/core/separation_metrics_streaming.py)提供了纯 NumPy 实现，覆盖 SI-SDR 与 PIT 评测、掩码加权空间协方差、两麦掩码 MVDR（遇空掩码或奇异矩阵安全回退至参考麦）、活动门控后验，以及因果 CI-SDR、流式算力与单人旁路门控。

**全链路集成防错核查清单（衔接 §8.2 与图 22）**：

- **BSS 尺度恢复**：AuxIVA/ILRMA 原始解混输出带有任意逐频复缩放，需先执行式(8-17)回投影恢复参考麦尺度，再送入逐流后处理。
- **GSS 协方差口径**：外部活动标注仅作二值时间门控，累加目标与干扰 SCM 时应使用未归一化的 `X_wpe` 外积，避免误用球面单位向量 $\vec z\vec z^H$。
- **CSS 流式状态**：部署滑窗分离旁路前，需一并锁定槽位上限、前瞻延迟、重叠区极性/增益校准与单人段旁路门控。
- **非线性后置**：单通道 RES/NS/AGC 统一置于空间滤波之后，防止逐通道幅相畸变破坏空间零陷。

运行本章练习与跨章基线可使用统一命令 `.venv/bin/python -m codes.chapters.ch08.chapter08_experiments` 与 `.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines`。

#### 外部源码及运行边界

主流开源框架涵盖传统盲分离（`pyroomacoustics`、`ssspy`、`pb_bss`、GPU-GSS）与神经架构（Asteroid、SpeechBrain、ESPnet、NBSS 与 AudioSep），其官方入口、张量轴序与复现核查清单统一归档于[盲分离与 GSS 研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#bss)及[神经分离研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#neural)。

商业集成前应按[上游源码锁表](../codes/chapters/ch00/SOURCES.lock.json)逐文件核查上游版本边界与开源许可证：部分作者原仓库限定学术或非商业用途，而合入综合库的对应模块采用 MIT 许可；代码、预训练权重与语料的许可须分开确认，完整实测记录见[盲分离上游接口复核记录](../codes/chapters/ch00/research/02_aec_wpe_separation.md#separation-upstream-audit)。

#### AuxIVA 的盲估计实验

为了演示不提供混合矩阵真值时盲分离的成功条件与失配现象，本仓库的[AuxIVA 参考复现脚本](../codes/chapters/ch08/examples/reproduce_auxiva_reference.py)直接调用 `ssspy` 的 `AuxLaplaceIVA`。按[上游源码锁表](../codes/chapters/ch00/SOURCES.lock.json)检出后，运行 `.venv/bin/python -m codes.chapters.ch08.examples.reproduce_auxiva_reference` 即可复现：脚本仅输入双麦混合复谱，由 IP 迭代 $30$ 轮并向参考麦 $1$（代码 $0$ 起始索引 `0`）回投影、逆 STFT，再与参考麦 $1$ 的真实源图像计算去均值 SI-SDR。

实验对比两组统计特性截然不同的双麦瞬时混合输入。第一组采用 $8\ \mathrm{kHz}$ 下两路独立高斯载波分别乘以不同八段起伏包络，混合矩阵为 $[1,0.9;\ 0.8,1]$（条件数约 $12.24$）；第二组采用 $16\ \mathrm{kHz}$ 下包络同步的确定性双谐波信号，混合矩阵为 $[1,0.5;\ 0.2,1]$（两组采样率与源统计不同，仅用于对比可辨识机制）：

| 盲分离测试输入类型 | 混合输入两路 SI-SDR（$\mathrm{dB}$） | 盲分离输出两路 SI-SDR（$\mathrm{dB}$） | 平均 SI-SDRi（$\mathrm{dB}$） | 回投影后对参考麦源图像的均方根（RMS）比 |
|---|---:|---:|---:|---|
| 独立高斯载波 + 不同起伏包络（$8\ \mathrm{kHz}$） | $0.90,\ -0.94$ | $37.70,\ 36.80$ | $37.27$ | $0.999,\ 0.999$（幅度尺度精准还原） |
| 确定性平稳双谐波合成信号（$16\ \mathrm{kHz}$） | $6.02,\ -6.02$ | $2.38,\ -2.10$ | $0.14$ | $0.536,\ 1.674$（包络缺乏独立变化，未能解混） |

这组对照清晰印证了 §8.3 的可辨识理论：第一组虽以高斯噪声为载波，但两路拥有**彼此独立的八段非平稳包络起伏**，契合 AuxIVA 跨频模型，平均 SI-SDR 提升逾 $37\ \mathrm{dB}$，RMS 幅度比达 $0.999$，验证了式(8-17)回投影的尺度恢复能力。若将混合矩阵两行设成相同使秩塌缩为 $1$，求解器会触发奇异异常 `LinAlgError`。

第二组确定性双谐波信号缺乏跨帧包络独立变化，相同的 $30$ 轮 IP 迭代几乎原地踏步（平均提升仅 $0.14\ \mathrm{dB}$）。当面对单帧窄带模型难以覆盖的强混响场景时，除“先 MIMO-WPE 再单帧分离”外，还可参考将相邻多帧堆叠进联合满秩空间协方差的多帧满秩空间协方差分析（mfFCA，见 [Sawada 等，*IEEE/ACM TASLP*，2023](https://www.kecl.ntt.co.jp/icl/signal/sawada/mypaper/IEEEtaslp2023sawada.pdf) 与[研究说明](../codes/chapters/ch00/research/02_aec_wpe_separation.md#mffca)）。

<a name="sec-8-8"></a>

### 8.8 练习与可复算答案

本章共配有 $27$ 道可复算练习（`E08-01`～`E08-27`）与自测三题。为兼顾入门节奏与深入推导，所有练习保持原题号顺序不变，建议按下方分层导引表分阶段完成：

| 学习分层 | 建议练习范围 | 核心训练目标 |
|---|---|---|
| **基础巩固与核心机制（首遍推荐）** | 自测三题、`E08-01`～`E08-08`、`E08-16`、`E08-20`、`E08-21`、`E08-24`、`E08-26` | 掌握 SI-SDR 时移敏感性、PIT 槽位置换、病态混合、回投影尺度、AuxIVA IP 单步、ILRMA 乘积、实/复掩码边界、CSS 拼接与极性/增益校正、流式算力与单人旁路 |
| **★ 进阶推导与边界分析（深入选做）** | `E08-09`～`E08-15`、`E08-17`～`E08-19`、`E08-22`、`E08-23`、`E08-25`、`E08-27` | 深入核验 cACG 形状收缩、复数 IP 串行共轭、活动门控似然反例、IS-NMF 单步、欠定 MNMF 非唯一性、FastMNMF 合同对角化与雅可比、白化旋转、一致性非交换、OverIVA 正交补、CI-SDR 完整尾部与 ISS 秩一收敛 |

#### 自测三题

**练习 8-1（自测三题）**

1. 说明 WDO 假设及其失效条件。

   **参考答案**：时频不交叠假设（W-disjoint orthogonality，WDO）近似认为，不同说话人在同一 $(f,t)$ 时频格上很少同时具有显著能量，因此可以按主导说话人分配掩码。一旦两人的基频谐波、共振峰或辅音瞬态落在同一时频格内，硬掩码或实数掩码就会漏掉弱势语音或残留串音；重叠越密、混响越长，与 WDO 的偏离越大。

2. GSS 三步顺序是什么？

   **参考答案**：先在多通道 STFT 域运行 MIMO-WPE 削弱晚期混响，避免漫射拖尾涂抹空间协方差的秩一结构；再由说话人活动先验门控的 cACGMM 在复单位球面上聚类，迭代估出各说话人与背景类的软掩码；最后用软掩码对去混响未归一化观测统计目标与干扰 SCM，代入 MVDR 或 GEV（配合 BAN）提取目标语音。活动先验只约束哪些类别允许激活，不能替代多麦空间相位观测。

3. 掩码换协方差要写哪两个矩阵？

   **参考答案**：至少要明确目标协方差 $\mathbf R_{\mathrm{tar}}$ 与干扰加噪声协方差 $\mathbf R_{\mathrm{int}}$。目标 SCM 取 $\sum_t\gamma_t\vec x_t\vec x_t^H/\sum_t\gamma_t$，干扰 SCM 用非目标掩码按同式归一化并在分母近零时加地板或跳过更新。多说话人加背景噪声场景应把其余干扰说话人与背景类后验之和作为非目标掩码，不能把 $1-\gamma$ 一律当成纯环境噪声；两张 SCM 必须共享同一观测尺度与参考通道。

**可运行练习 E08-01～E08-06**

运行 `.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_enhancement` 可复算以下六题，实现见[跨章增强练习模块](../codes/chapters/ch00/cross_chapter/exercises_enhancement.py)，配套音频说明见[练习及音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

<a id="e08-01"></a>

#### E08-01：尺度不变是否意味着时移不变？

取零均值序列 $\vec s=[1,0,-1,0]^\top$、$\vec u=[0,1,0,-1]^\top$，$\hat{\vec s}=\vec s+0.1\vec u$。分别计算原幅度、两信号同乘 $10^{-5}$、固定 $\vec s$ 为参考并将估计改成循环右移 $1$ 个采样点的 $\vec s$ 时的 SI-SDR。

**参考答案**：由于 $\langle \vec s,\vec u\rangle=0$ 且两者能量均为 $2$，正交投影系数 $\alpha=1$，目标投影与正交残差能量比为 $2/(0.01\times2)=100$，因此原幅度与乘以 $10^{-5}$ 后的 SI-SDR 均为 $20\ \mathrm{dB}$。将 $\vec s$ 循环右移 $1$ 点恰好变成 $\vec u$，与 $\vec s$ 完全正交，投影系数 $\alpha=0$，理论 SI-SDR 跌至 $-\infty$（代码封底 $-120\ \mathrm{dB}$）。

这个四点反例说明：SI-SDR 只消除全局标量缩放，对哪怕 $1$ 点时间错位都高度敏感。评测含固定延迟的系统时应在首尾补零对齐并取共同稳定窗，不要用循环移位卷回尾部。

<a id="e08-02"></a>

#### E08-02：PIT 分数高是否证明身份连续？

沿用上题正交序列 $\vec s,\vec u$。参考顺序为 $[\vec s,\vec u]$，分离器输出为 $[\vec u+0.1\vec s,\;\vec s+0.1\vec u]$；比较固定顺序评分与 PIT 最优排列评分。

**参考答案**：固定顺序评分时，每路输出目标幅度为 $0.1$、正交干扰为 $1$，SI-SDR 为 $-20\ \mathrm{dB}$。遍历排列交换后，每路目标幅度为 $1$、干扰为 $0.1$，两路均升至 $20\ \mathrm{dB}$，最优零起始索引排列为 `[1, 0]`。

PIT 依赖干净参考挑选最高分排列。若流式系统在相邻时间块间反复翻转槽位，逐块 PIT 仍块块高分，拼接长录音却身份错乱，因此流式系统须单独评测跨块连续性。

<a id="e08-03"></a>

#### E08-03：已知混合矩阵为何仍可能不稳？

设两源矩阵为 ${\mathbf S}$，两麦无噪瞬时混合观测为 ${\mathbf X}={\mathbf A}{\mathbf S}$，其中 ${\mathbf A}=[1,0.5;\ 0.5,1]$。直接解线性方程恢复 ${\mathbf S}$，再给单个观测列加上微扰 $[0.01,-0.01]^\top$；随后将 ${\mathbf A}$ 的两个非对角元改为 $0.99$ 重复计算。

**参考答案**：对对称矩阵 $\mathbf A=\begin{bmatrix}1&a\\a&1\end{bmatrix}$，两个特征值为 $\lambda_1=1+a$（对应 $[1,1]^\top$）与 $\lambda_2=1-a$（对应 $[1,-1]^\top$）。观测微扰 $\Delta\vec x=[0.01,-0.01]^\top$ 恰好落在最小特征值方向上，故解混误差 $\Delta\vec s=\mathbf A^{-1}\Delta\vec x=\frac{1}{1-a}\Delta\vec x$。

当 $a=0.5$ 时，$\lambda_1=1.5,\ \lambda_2=0.5$，条件数为 $3$，$\Delta\vec s=\frac{1}{0.5}[0.01,-0.01]^\top=[0.02,-0.02]^\top$。当非对角元改为 $0.99$（两源方向极其接近）时，$\lambda_1=1.99,\ \lambda_2=0.01$，条件数飙升至 $199$，同样微扰被放大 $100$ 倍成 $\Delta\vec s=\frac{1}{0.01}[0.01,-0.01]^\top=[1,-1]^\top$。这表明即便混合矩阵精确已知，空间过于接近的声源也会让线性求逆剧烈放大传感器底噪。

<a id="e08-04"></a>

#### E08-04：分开了是否就恢复了参考麦的幅度？

沿用 E08-03 的 ${\mathbf A}=[1,0.5;\ 0.5,1]$ 和 E08-01 的两源 $\vec s,\vec u$。取带任意缩放与反相的解混矩阵 ${\mathbf W}=\operatorname{diag}(2,-3){\mathbf A}^{-1}$，计算原始解混输出以及向第 $1$ 支参考麦克风回投影后的源图像。

**参考答案**：由 ${\mathbf W}{\mathbf A}=\operatorname{diag}(2,-3)$ 可知，原始解混输出为 $[2\vec s^\top,-3\vec u^\top]^\top$，两源已分开但幅度缩放且第 $2$ 路反相。求逆得 ${\mathbf W}^{-1}={\mathbf A}\operatorname{diag}(1/2,-1/3)$，其第 $1$ 行为 $[1/2,-1/6]$。

用该行系数分别乘回两路解混输出，得到 $[\vec s^\top,0.5\vec u^\top]^\top$，精确还原两源在第 $1$ 麦上的源图像（相加等于第 $1$ 麦观测 $\vec s+0.5\vec u$）。因为 SI-SDR 忽略全局缩放，核验回投影时应采用保尺度误差指标。

<a id="e08-05"></a>

#### E08-05：所有掩码乘同一个数，SCM 一定不变吗？

将单通道两帧复谱简化为标量 $[2,4]$，设两帧掩码权重相等均为 $a$，代码分母保护地板取 $\varepsilon=10^{-12}$。分别计算 $a=1,2,\varepsilon/2,\varepsilon/4$ 时的掩码加权二阶矩。

**参考答案**：加权分子为 $a(2^2+4^2)=20a$，钳位地板分母为 $\max(2a,\varepsilon)$。代入四个 $a$ 依次得 $10,10,10,5$：前三次 $2a\ge\varepsilon$，因子 $a$ 完全约消；第四次 $2a=\varepsilon/2<\varepsilon$ 触及地板，估计值减半。若改用式(8-23)加性地板 $2a+\varepsilon$，则在 $a=\varepsilon/2$ 时分母为 $2\varepsilon$，结果已降至 $5$。因此只有总权重远高于保护地板时，全局正比例缩放才不改变归一化 SCM。

<a id="e08-06"></a>

#### E08-06：每块 PIT 都是 20 dB，直接拼接为何仍会换人？

沿用 E08-01 的 $\vec s,\vec u$。第 $1$ 块输出为 $[\vec s+0.1\vec u,\;\vec u+0.1\vec s]$，第 $2$ 块两个槽位互换为 $[\vec u+0.1\vec s,\;\vec s+0.1\vec u]$。比较逐块独立 PIT 分数、固定槽位直接拼接后的全段分数，以及按参考排列对齐后拼接的全段分数。

**参考答案**：第 $1$ 块与第 $2$ 块的最优排列分别为 `[0, 1]` 与 `[1, 0]`，逐块 PIT 平均 SI-SDR 均为 $20\ \mathrm{dB}$。若直接按固定槽位跨块拼接，第 $1$ 路全段为 $\hat{\vec s}_{\mathrm{full}}=[\vec s+0.1\vec u;\ \vec u+0.1\vec s]$（能量 $4.04$），而全段参考 $\vec s_{\mathrm{full}}=[\vec s;\ \vec s]$ 能量为 $4$。

算得两者内积 $2+0.2=2.2$、投影系数 $\alpha=2.2/4=0.55$，目标投影能量 $0.55^2\times 4=1.21$，正交残差能量 $4.04-1.21=2.83$，全段固定参考 SI-SDR 跌至 $10\log_{10}(1.21/2.83)\approx -3.6900\ \mathrm{dB}$。先对齐第 $2$ 块槽位再拼接，全段分数才恢复为 $20\ \mathrm{dB}$。实际流式部署没有干净参考，需靠重叠区波形相关或声纹完成跨块对齐。

<a id="e08-07"></a>

#### E08-07：AuxIVA 怎样更新一个解混行？

根据 §8.3 的式(8-8)，给定当前解混矩阵 ${\mathbf W}={\mathbf I}_2$ 与正定加权协方差矩阵 ${\mathbf V}=[2,1;\ 1,2]$，手算第 $1$ 行解混向量的单步迭代投影（IP）更新。

**参考答案**：先解线性方程 ${\mathbf W}{\mathbf V}\vec u=\vec e_1$，即 $2u_1+u_2=1$、$u_1+2u_2=0$，消元得 $\vec u=[2/3,-1/3]^\top$。利用 $\mathbf W=\mathbf I_2$ 时 ${\mathbf V}\vec u=\vec e_1$，二次型分母为 $\vec u^\top {\mathbf V}\vec u=u_1=2/3$。代入式(8-8)归一化得：

$$\begin{aligned}
\vec w&=\frac{\vec u}{\sqrt{2/3}}
=\begin{bmatrix}\sqrt{2/3}\\-1/\sqrt{6}\end{bmatrix}
\approx\begin{bmatrix}0.81650\\-0.40825\end{bmatrix}.
\end{aligned}$$

代回检验得 $\vec w^\top {\mathbf V}\vec w=1$（${\mathbf V}$ 特征值为 $1,3$，严格正定），说明 IP 把加权输出功率约束为 $1$，而非欧氏范数归一（$\vec w^\top\vec w=5/6$）。复数情形将列向量 $\vec w$ 写回 ${\mathbf W}$ 第 $n$ 行时须取共轭转置 $\vec w^H$（复算代码见[分步增强练习模块](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py)）。

<a id="e08-08"></a>

#### E08-08：ILRMA 的谱基与激活具体相乘得到什么？

对单个声源，以频点为行、帧为列，给定非负谱基矩阵 ${\mathbf T}$ 与时间激活矩阵 ${\mathbf H}$：

$${\mathbf T}=\begin{bmatrix}1&0.2\\0.5&1\end{bmatrix},\qquad
{\mathbf H}=\begin{bmatrix}2&0.5\\0.1&3\end{bmatrix}.$$

按式(8-10)计算源功率谱矩阵 $\mathbf\Lambda={\mathbf T}{\mathbf H}$。

**参考答案**：${\mathbf T}$ 每列刻画一种跨频谱包络模板，${\mathbf H}$ 对应行刻画其随帧起伏的激活强度。逐项相乘累加得 $2.02,\ 1.10,\ 1.10,\ 3.25$，故预测功率矩阵为 $\mathbf\Lambda=[2.02,1.10;\ 1.10,3.25]$。

需要注意，$\mathbf\Lambda$ 是非负实功率方差，不含相位，不能直接做 iSTFT 还原波形（完整交替定义见 [Kitamura 等，2016](https://doi.org/10.1109/TASLP.2016.2577880)）。将 ${\mathbf T}$ 第 $1$ 列乘 $2$、${\mathbf H}$ 第 $1$ 行除 $2$ 不改变乘积，存在尺度歧义；若只留第 $1$ 基则乘积退化为秩 $1$ 矩阵 $[2,0.5;\ 1,0.25]$，高维语谱图正是靠 $K\ll\min(F,T)$ 的低秩瓶颈捕捉谐波共变。

以上 E08-07～E08-08 与 E06-11、E07-06 可由 `.venv/bin/python -m codes.chapters.ch00.cross_chapter.enhancement_step_exercises` 一键复算。

<a id="e08-09"></a>

#### E08-09：cACG 的形状更新为什么要除以二次型，又为什么没有声功率尺度？

固定单个频点和单个混合分量，给定两帧复单位球面方向 ${\vec z}_1=[1,0]^\top,{\vec z}_2=[0,1]^\top$，该分量在两帧上的责任权重分别为 $\gamma_1=3/4,\gamma_2=1/4$，初始形状矩阵取 ${\mathbf B}^{(0)}={\mathbf I}_2$。求式(8-21)的一步形状不动点更新，并计算更新后两个方向的相对密度因子。

**参考答案**：

1. **不动点方程来源**：固定责任权重 $\gamma_t$ 后，式(8-18)对应的加权负对数似然子目标即式(8-20)的 $J_{\mathrm{cACG}}({\mathbf B})$。由 §8.4.2 推导可知，二次型 $q_t={\vec z}_t^H{\mathbf B}^{-1}{\vec z}_t$ 在对数内，链式法则把 $q_t$ 放入每帧外积 ${\vec z}_t{\vec z}_t^H$ 的分母，构成不动点方程(8-21)。
2. **逐帧代入与迹归一化**：因 ${\mathbf B}^{(0)}={\mathbf I}_2$，两帧二次型均为 $q_1=q_2=1$；责任总和为 $1$，前置系数 $M/\sum_t\gamma_t=2$：

| 帧 $t$ | 单位方向 ${\vec z}_t$ | 二次型 $q_t$ | 加权外积 $\gamma_t{\vec z}_t{\vec z}_t^H/q_t$ |
|---:|---|---:|---|
| 1 | $[1,0]^\top$ | 1 | $\operatorname{diag}(3/4,0)$ |
| 2 | $[0,1]^\top$ | 1 | $\operatorname{diag}(0,1/4)$ |

求和乘以 $2$ 得 $\widetilde{\mathbf B}^{(1)}=\operatorname{diag}(3/2,1/2)$，其迹恰为 $2$，迹归一化后不变。方向 ${\vec z}_1$ 主轴更大只因责任权重更高，与原始音频物理功率无关。

3. **相对密度与尺度不变性**：新矩阵行列式为 $3/4$、逆矩阵为 $\operatorname{diag}(2/3,2)$。两方向密度因子 $(\det\mathbf B)^{-1}q_t^{-M}$ 分别为 $(4/3)(2/3)^{-2}=3$ 与 $(4/3)\times 2^{-2}=1/3$。将 ${\mathbf B}$ 换为 $c{\mathbf B}$（$c>0$）时，$c^{-M}$ 与 $(1/c)^{-M}$ 精确抵消；把原观测从 $[\vec e_1,\vec e_2]$ 放大为 $[\vec e_1,3\vec e_2]$ 时，球面方向与 cACG 密度不变，但后端未归一化功率 SCM 从 $\operatorname{diag}(1/2,1/2)$ 跳变为 $\operatorname{diag}(1/2,9/2)$，两者不要混淆。
4. **单方向退化与收缩**：继续固定权重再算一轮，迹归一后变为 $\operatorname{diag}(1.8,0.2)$；若两帧都等于 $[1,0]^\top$，一步就得到奇异矩阵 $\operatorname{diag}(2,0)$。因此迹归一后需叠加 $(1-\delta){\mathbf B}+\delta{\mathbf I}_M$ 收缩（如 $\delta=0.02$ 时特征值保底为 $1.98,0.02$），权重总和不足时重置分量（复算脚本见[结构增强练习模块](../codes/chapters/ch00/cross_chapter/enhancement_structure_exercises.py)）。

以下 E08-10～E08-27 可通过 `.venv/bin/python -m codes.chapters.ch08.chapter08_experiments` 统一运行复算，入口为[第 8 章实验脚本](../codes/chapters/ch08/chapter08_experiments.py)中的 `run_experiments()`。

<a id="e08-10"></a>

#### E08-10：复数 IP 为什么要共轭写回并逐行更新？

取初始解混矩阵 ${\mathbf W}_0={\mathbf I}_2$，令两行暂且共用同一张复厄米正定加权矩阵：

$${\mathbf V}=\begin{bmatrix}2&\mathrm{j}\\-\mathrm{j}&2\end{bmatrix}.$$

按式(8-8)先更新第 $1$ 行，再将新 ${\mathbf W}$ 代入更新第 $2$ 行（逐行顺序更新），并与两行同时读取旧矩阵 ${\mathbf W}_0$（并行同步更新）的结果对比。

**参考答案**：

1. **更新第 $1$ 列并共轭写回第 $1$ 行**：求逆得 $3{\mathbf V}^{-1}=[2,-\mathrm{j};\ \mathrm{j},2]$，故 ${\vec u}_1=[2/3,\mathrm{j}/3]^\top$，二次型 ${\vec u}_1^H{\mathbf V}{\vec u}_1=2/3$，归一化列向量为：

   $$\begin{aligned}
   {\vec w}_1&=\begin{bmatrix}\sqrt{2/3}\\
   \mathrm{j}/\sqrt{6}\end{bmatrix}.
   \end{aligned}$$

   因第 $1$ 路输出为 $y_1={\vec w}_1^H\vec x$，写回 ${\mathbf W}$ 第 $1$ 行时第 $(1,2)$ 元必须取共轭变为 $-\mathrm{j}/\sqrt{6}$，漏掉共轭会破坏正交投影方向。

2. **读取新第 $1$ 行更新第 $2$ 行**：新 ${\mathbf W}$ 第 $1$ 行右乘 ${\mathbf V}$ 为 $[\sqrt{3/2},0]$，第 $2$ 行右乘 ${\mathbf V}$ 为 $[-\mathrm{j},2]$。解 ${\mathbf W}{\mathbf V}{\vec u}_2={\vec e}_2$ 得 ${\vec u}_2=[0,1/2]^\top$，二次型为 $1/2$，归一化后顺序更新矩阵为：

   $${\mathbf W}_{\mathrm{seq}}=\begin{bmatrix}
   \sqrt{2/3}&-\mathrm{j}/\sqrt{6}\\0&1/\sqrt{2}
   \end{bmatrix}.$$

3. **对比并行同步更新**：若第 $2$ 行仍读旧 ${\mathbf W}_0$，得 ${\vec w}_2=[-\mathrm{j}/\sqrt{6},\sqrt{2/3}]^\top$。检验加权二阶矩：

   $$\begin{aligned}
   {\mathbf W}_{\mathrm{seq}}{\mathbf V}
   {\mathbf W}_{\mathrm{seq}}^H&={\mathbf I}_2,\\
   {\mathbf W}_{\mathrm{parallel}}{\mathbf V}
   {\mathbf W}_{\mathrm{parallel}}^H
   &=\begin{bmatrix}1&-\mathrm{j}/2\\\mathrm{j}/2&1\end{bmatrix}.
   \end{aligned}$$

   并行更新虽把每行自身加权功率归一为 $1$，两路间却残留幅值 $1/2$ 的交叉相关。只有逐行实时写回才能维持代数余子式正交，使式(8-7)行列式与二次型项耦合下降。

<a id="e08-11"></a>

#### E08-11：联合回投影与逐路单回归为何不同？

设 $3$ 帧上的两路实分离输出矩阵与参考麦克风观测行向量分别为：

$${\mathbf Y}=\begin{bmatrix}1&0&1\\0&1&1\end{bmatrix},\qquad
{\vec x}_r=\begin{bmatrix}1&2&3\end{bmatrix}.$$

固定分离输出 ${\mathbf Y}$，求使 ${\vec a}{\mathbf Y}$ 拟合 ${\vec x}_r$ 的多源联合最小二乘系数 ${\vec a}$，并与每路输出单独向 ${\vec x}_r$ 作标量最小二乘回归的结果比较。

**参考答案**：

1. **联合最小二乘回投影**：正规方程为 ${\vec a}({\mathbf Y}{\mathbf Y}^H)={\vec x}_r{\mathbf Y}^H$，其中：

   $${\mathbf Y}{\mathbf Y}^H=\begin{bmatrix}2&1\\1&2\end{bmatrix},\qquad
   {\vec x}_r{\mathbf Y}^H=\begin{bmatrix}4&5\end{bmatrix}.$$

   解 $2a_1+a_2=4$、$a_1+2a_2=5$ 得 ${\vec a}=[1,2]$，重构之和 ${\vec a}{\mathbf Y}=[1,2,3]={\vec x}_r$，无偏还原了参考麦观测。

2. **逐路独立单回归的偏差**：两行各自能量均为 $2$，与 ${\vec x}_r$ 内积分别为 $4$ 和 $5$，单回归系数分别为 $2$ 和 $5/2$，回投影相加得 $[2,\;5/2,\;9/2]\ne{\vec x}_r$。根源在于两路有限帧内积为 $1\ne 0$，单回归把相关能量重复计入了两路系数。

3. **复数回投影共轭约定**：对复数单帧 ${\mathbf Y}=[1,\mathrm{j}]$、${\vec x}_r=(2+\mathrm{j}){\mathbf Y}$，直接乘在 ${\mathbf Y}$ 上的系数为 $2+\mathrm{j}$。部分开源库（如 `pyroomacoustics`）返回其共轭 $2-\mathrm{j}$ 并约定乘法时再取共轭，集成时需成对核实。

<a id="e08-12"></a>

#### E08-12：活动门控后的先验均值更新一定提高似然吗？

只取目标与常驻背景两类（$j\in\{1,2\}$），$3$ 帧活动门控 $a_{jt}$ 依次为 $[1,1]$、$[0,1]$、$[0,1]$，初始全局权重 $\vec\pi^{(0)}=[1/2,1/2]^\top$。固定形状矩阵，设第 $1$ 帧两类相对密度为 $[9,1]$，例如 ${\vec z}_1={\vec e}_1$、目标形状正比于 $\operatorname{diag}(9,1)$、背景为 ${\mathbf I}_2$，第 $2,3$ 帧背景密度均为 $1$。检验帧均值更新 $\vec\pi^{(1)}=\frac{1}{T}\sum_t\vec\gamma_t$ 后，式(8-22)的条件对数似然是否单调上升。

**参考答案**：算得第 $1$ 帧后验为 $[9/10,1/10]$，第 $2,3$ 帧因目标静音均为 $[0,1]$。对 $3$ 帧直接取算术平均，得新全局权重 $\vec\pi^{(1)}=[3/10,7/10]^\top$。

代入式(8-22)检验：第 $2,3$ 帧仅背景类激活，条件先验 $\pi_{2t}^{\mathrm{act}}=1$，对数似然贡献恒为 $\ln 1=0$；第 $1$ 帧两类激活，条件混合密度由 $0.5\times 9+0.5\times 1=5$ 降至 $0.3\times 9+0.7\times 1=3.4$，总条件对数似然发生倒退：

$$\begin{aligned}
\ell_{\mathrm{old}}&=\ln 5\approx1.609438,\\
\ell_{\mathrm{new}}&=\ln 3.4\approx1.223775,\\
\ell_{\mathrm{new}}-\ell_{\mathrm{old}}&=\ln 0.68\approx-0.385662<0.
\end{aligned}$$

第 $2,3$ 帧在条件似然中本不依赖 $\vec\pi$，全帧均值却把 $[0,1]$ 掺进来稀释了 $\pi_1$。原版 GSS 将全帧均值作为实用启发步骤，工程有效但不能宣称对式(8-22)严格单调递增。

<a id="e08-13"></a>

#### E08-13：固定解混后，ILRMA 怎样更新一次谱基和激活？

固定单个源在两频点、两帧上的解混输出功率矩阵 ${\mathbf P}$，取 $K=1$ 个谱基与初始非负因子：

$$\begin{aligned}
{\mathbf P}&=\begin{bmatrix}1&1\\9&9\end{bmatrix},\quad
{\mathbf T}_0=\begin{bmatrix}1\\1\end{bmatrix},\quad
{\mathbf H}_0=\begin{bmatrix}1&1\end{bmatrix}.
\end{aligned}$$

按式(8-12)执行一次“先更新 ${\mathbf T}$、立即刷新 $\mathbf\Lambda$、再更新 ${\mathbf H}$”，核对 IS 散度子目标 $J=\sum_{f,t}(P_{ft}/\lambda_{ft}+\ln\lambda_{ft})$ 的下降过程。

**参考答案**：初始 $\mathbf\Lambda_0={\mathbf T}_0{\mathbf H}_0$ 全为 $1$，初始代价 $J_0=1+1+9+9=20$。

第一步更新 ${\mathbf T}$：频点 $1$ 乘子为 $\sqrt{(1+1)/(1+1)}=1$，频点 $2$ 乘子为 $\sqrt{(9+9)/(1+1)}=3$，得 ${\mathbf T}_1=[1,3]^\top$。刷新 $\mathbf\Lambda_1={\mathbf T}_1{\mathbf H}_0=[1,1;\ 3,3]$，每帧代价降为 $4+\ln 3$，两帧合计：

$$J_1=8+2\ln 3\approx10.197225.$$

第二步基于 ${\mathbf T}_1,\mathbf\Lambda_1$ 更新 ${\mathbf H}$：每列分子为 $1\times(1/1^2)+3\times(9/3^2)=4$，分母为 $1/1+3/3=2$，开方乘子为 $\sqrt{4/2}=\sqrt{2}$，于是：

$$\begin{aligned}
{\mathbf H}_1&=[\sqrt{2},\sqrt{2}],\\
\mathbf\Lambda_2&={\mathbf T}_1{\mathbf H}_1
=\begin{bmatrix}\sqrt{2}&\sqrt{2}\\
3\sqrt{2}&3\sqrt{2}\end{bmatrix},\\
J_2&=4\sqrt{2}+2\ln 2+2\ln 3\approx9.240373.
\end{aligned}$$

每步刷新 $\mathbf\Lambda$ 后代价单调下降（$20\to 10.197\to 9.240$），继续迭代收敛至精确匹配 $\mathbf\Lambda_*={\mathbf P}$（最小代价 $4+4\ln 3\approx 8.394449$）。编码时需给 $\lambda_{ft}$ 加微小正地板防除零与下溢。

<a id="e08-14"></a>

#### E08-14：欠定 MNMF 能写出三源，是否就能辨认三源？

在 $M=2$ 支麦克风、$N=3$ 个声源的欠定设定下，考察单个孤立时频点，设三源标量功率均为 $1$，比较以下两组正定源空间协方差模型：

$$\begin{aligned}
\text{甲: }{\mathbf R}_1&=\tfrac{1}{2}{\mathbf I}_2,\quad
{\mathbf R}_2={\mathbf R}_3=\tfrac{1}{4}{\mathbf I}_2,\\
\text{乙: }{\mathbf R}_1&=\operatorname{diag}(0.6,0.2),\\
{\mathbf R}_2&={\mathbf R}_3=\operatorname{diag}(0.2,0.4).
\end{aligned}$$

**参考答案**：两组模型的混合总协方差均为 ${\mathbf R}_{xx}=\sum_{n=1}^3{\mathbf R}_n={\mathbf I}_2$，对应完全相同的复高斯观测分布 $\mathcal{CN}(\vec 0,{\mathbf I}_2)$，无论采集多少帧，单点对数似然均恒等而不可辨识。

但在观测 $\vec x=[1,2]^\top$ 下按式(8-14)维纳重构，模型甲给出第 $1$ 源 $[0.5,1]^\top$，模型乙却给出 $[0.6,0.4]^\top$（两者三源之和均等于 $\vec x$）。跨频低秩谱基与跨帧共享空间矩阵能缩小可行解范围，但仍不保证唯一性：例如给两组模型各源协方差同乘一个正可分离时频因子，仍满足所有模型约束却给出不同源估计。

<a id="e08-15"></a>

#### E08-15：共同合同对角化后，怎样重构源图像？

固定单个频点，给定两源功率均为 $1$，两张正定空间矩阵与非酉可逆对角化矩阵分别为：

$$\begin{aligned}
{\mathbf G}_1&=\begin{bmatrix}3&2\\2&2\end{bmatrix},\qquad
{\mathbf G}_2=\begin{bmatrix}4&1\\1&1\end{bmatrix},\qquad
{\mathbf Q}=\begin{bmatrix}1&-1\\0&1\end{bmatrix}.
\end{aligned}$$

对观测向量 ${\vec x}=[2,1]^\top$，验证联合合同对角化关系，并检验变换域逐通道标量维纳滤波逆变换与原域矩阵维纳滤波是否完全等价。

**参考答案**：

1. **验证非酉合同对角化**：直接相乘得 ${\mathbf Q}{\mathbf G}_1{\mathbf Q}^H=\operatorname{diag}(1,2)$、${\mathbf Q}{\mathbf G}_2{\mathbf Q}^H=\operatorname{diag}(3,1)$。注意此时：

   $$\begin{aligned}
   {\mathbf Q}{\mathbf Q}^H
   &=\begin{bmatrix}2&-1\\-1&1\end{bmatrix}
   \ne {\mathbf I}_2,\\
   {\mathbf G}_1{\mathbf G}_2-{\mathbf G}_2{\mathbf G}_1
   &=\begin{bmatrix}0&-5\\5&0\end{bmatrix}
   \ne\mathbf 0,
   \end{aligned}$$

   说明即便两矩阵互不交换、${\mathbf Q}$ 非酉，在 $M=2$ 时依然能找到精确共同合同对角化基底。

2. **在对角变换域作标量维纳分配**：变换域波束空间观测为 $\tilde{\vec x}={\mathbf Q}{\vec x}=[1,1]^\top$（它是解耦后的波束坐标，还不是分开的声源）。两源方差向量 $[1,2]^\top$ 与 $[3,1]^\top$ 相加得 $[4,3]^\top$，故第 $1$、$2$ 源标量维纳掩码分别为 $[1/4,2/3]^\top$ 与 $[3/4,1/3]^\top$。

3. **左乘 ${\mathbf Q}^{-1}$ 回到原麦克风域**：由 ${\mathbf Q}^{-1}=[1,1;\ 0,1]$ 得：

   $$\begin{aligned}
   \hat{\vec c}_1&={\mathbf Q}^{-1}
   \begin{bmatrix}1/4\\2/3\end{bmatrix}
   =\begin{bmatrix}11/12\\2/3\end{bmatrix},\\
   \hat{\vec c}_2&={\mathbf Q}^{-1}
   \begin{bmatrix}3/4\\1/3\end{bmatrix}
   =\begin{bmatrix}13/12\\1/3\end{bmatrix}.
   \end{aligned}$$

   两者之和等于 $[2,1]^\top$，且与原域矩阵维纳滤波 ${\mathbf G}_n({\mathbf G}_1+{\mathbf G}_2)^{-1}{\vec x}$ 完全一致，省去了逐帧矩阵求逆。

<a id="e08-16"></a>

#### E08-16：用实际重叠区关联输出，再拼接长音频

合成两条时长 $2\ \mathrm{s}$、采样率 $16\ \mathrm{kHz}$（$32000$ 点）的正弦信号，频率为 $250\ \mathrm{Hz}$ 与 $625\ \mathrm{Hz}$，峰值幅度均为 $0.12$，首尾各加 $320$ 点平方正弦淡入淡出。构造带串音的模拟槽位 $v_1=s_1+0.1s_2$、$v_2=s_2+0.1s_1$：第 $1$ 块覆盖 $[0,19200)$，顺序为 $[v_1,v_2]$；第 $2$ 块覆盖 $[12800,32000)$，槽位翻转成 $[v_2,v_1]$。

**参考答案**：

1. **仅凭重叠区关联排列**：共享重叠区 $[12800,19200)$ 长 $6400$ 点（$0.8$～$1.2\ \mathrm{s}$），恰含两频率的整数个周期，故两正弦正交且等能量 $E$。各槽能量为 $1.01E$，跨槽内积为 $0.2E$，归一化互相关为 $20/101$，同槽相关为 $1$：

   $${\mathbf C}=\begin{bmatrix}20/101&1\\1&20/101\end{bmatrix}.$$

   原顺序 `[0, 1]` 均值 $20/101$，交换顺序 `[1, 0]` 均值 $1$，匹配器不依赖任何干净参考便锁定 `[1, 0]`。

2. **线性互补交叉淡变与音频核验**：重叠区内后块权重从 $0$ 线性升至 $1$、前块取 $1-w$。浮点与按[音频主清单](../codes/chapters/ch00/audio/MANIFEST.json)读回磁盘 WAV 的全段去均值 SI-SDR 如下：未关联硬拼约 $-3.3407\ \mathrm{dB}$（磁盘读回 $-3.3408,\ -3.3405\ \mathrm{dB}$），重叠关联拼接恢复至 $20.0000\ \mathrm{dB}$（磁盘读回 $19.9989,\ 19.9997\ \mathrm{dB}$），单通道混合约 $0\ \mathrm{dB}$（详细参数见[练习及音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)，重叠相关热力图与两路包络恢复曲线参见正文 §8.6 图 38）。试听前请调低音量（左、右声道分别对应槽 $0$ 与槽 $1$）：

- [双声道源参考，仅用于评分](../codes/chapters/ch08/audio/css_overlap_reference.wav)
- [单通道混合](../codes/chapters/ch08/audio/css_overlap_mixture.wav)
- [未关联的双声道拼接](../codes/chapters/ch08/audio/css_overlap_naive.wav)
- [按实际重叠关联的双声道拼接](../codes/chapters/ch08/audio/css_overlap_aligned.wav)

3. **退化保护**：重叠区全静音、两槽波形完全相同或单槽空能量均会导致排列不确定。教学匹配器通过去均值 RMS 下限（$>10^{-8}$）、配对最小相关门限（$\ge 0.5$）与领先裕度（$>0.05$）拦截上述情形，返回 `status="ambiguous"`。

<a id="e08-17"></a>

#### E08-17：白化后零相关，为什么仍可能不独立？

设两个相互独立的离散源 $s_1,s_2$ 各以等概率 $1/2$ 取 $-1$ 或 $+1$（零均值、协方差为 ${\mathbf I}_2$），经对称正定矩阵：

$${\mathbf A}=\begin{bmatrix}1&1/2\\1/2&1\end{bmatrix}$$

瞬时混合为 ${\vec x}={\mathbf A}{\vec s}$。先用精确逆矩阵白化，再左乘 $45^\circ$ 正交旋转矩阵，检验旋转后的两个分量虽然零相关却不再统计独立。

**参考答案**：

1. **二阶白化**：观测协方差 ${\mathbf R}_{xx}={\mathbf A}{\mathbf A}^\top=[5/4,1;\ 1,5/4]$（特征值 $9/4,1/4$）。取白化矩阵 ${\mathbf V}={\mathbf A}^{-1}=[4/3,-2/3;\ -2/3,4/3]$，满足 ${\mathbf V}{\mathbf R}_{xx}{\mathbf V}^\top={\mathbf I}_2$ 且 ${\mathbf V}{\vec x}={\vec s}$。
2. **正交旋转保持白化**：左乘 $45^\circ$ 旋转矩阵 ${\mathbf H}=\frac{1}{\sqrt{2}}[1,1;\ -1,1]$ 得 ${\vec y}={\mathbf H}{\vec s}={\mathbf H}{\mathbf V}{\vec x}$，四个等概率样本点如下：

| $s_1$ | $s_2$ | $y_1$ | $y_2$ |
|---:|---:|---:|---:|
| $-1$ | $-1$ | $-\sqrt{2}$ | $0$ |
| $-1$ | $+1$ | $0$ | $+\sqrt{2}$ |
| $+1$ | $-1$ | $0$ | $-\sqrt{2}$ |
| $+1$ | $+1$ | $+\sqrt{2}$ | $0$ |

核算知 $y_1,y_2$ 均值均为 $0$、方差均为 $1$，且逐点乘积 $y_1y_2\equiv 0$，故 ${\mathbf R}_{yy}={\mathbf I}_2$，二阶协方差完全无法区分 ${\vec s}$ 与 ${\vec y}$。

3. **高阶独立性检验**：边缘概率 $P(y_1=0)=P(y_2=0)=1/2$。若独立，联合概率应为 $1/4$；但四个点落在菱形顶点，不含原点，实际 $P(y_1=0,y_2=0)=0\ne 1/4$。一旦观测到 $y_1=0$，就必然有 $|y_2|=\sqrt{2}$。因此盲源分离不能止步于二阶白化，必须靠超高斯非二次先验或时变方差锁定剩余酉旋转角。

<a id="e08-18"></a>

#### E08-18：两张能共同合同对角化，三张为什么未必能？

在同一频点、$M=2$ 支麦克风下，给定三张严格正定的空间协方差矩阵（特征值分别为 $(1,1)$、$(1,2)$、$(1,3)$）：

$$\begin{aligned}
{\mathbf G}_1&={\mathbf I}_2,\qquad
{\mathbf G}_2=\operatorname{diag}(1,2),\\
{\mathbf G}_3&=\begin{bmatrix}2&1\\1&2\end{bmatrix}.
\end{aligned}$$

证明不存在任何可逆矩阵 ${\mathbf Q}\in\mathbb{C}^{2\times2}$ 能将这三张矩阵同时合同对角化。

**参考答案**：用反证法。假设存在可逆矩阵 ${\mathbf Q}$ 使 ${\mathbf Q}{\mathbf G}_n{\mathbf Q}^H$（$n=1,2,3$）全为对角阵。由 ${\mathbf G}_1={\mathbf I}_2$ 知 ${\mathbf Q}{\mathbf Q}^H={\mathbf D}$ 为正对角阵。

令 ${\mathbf U}={\mathbf D}^{-1/2}{\mathbf Q}$，则 ${\mathbf U}{\mathbf U}^H={\mathbf I}_2$ 为酉矩阵，且左乘、右乘正对角阵不破坏对角性，故 ${\mathbf U}{\mathbf G}_2{\mathbf U}^H$ 与 ${\mathbf U}{\mathbf G}_3{\mathbf U}^H$ 也必须同时为对角阵。

同一酉坐标系下的对角阵必然可交换，故换位子 ${\mathbf \Delta}_{23}={\mathbf G}_2{\mathbf G}_3-{\mathbf G}_3{\mathbf G}_2$ 应满足 ${\mathbf U}{\mathbf \Delta}_{23}{\mathbf U}^H=\mathbf 0$。直接计算乘积：

$$\begin{aligned}
{\mathbf G}_2{\mathbf G}_3&=\begin{bmatrix}2&1\\2&4\end{bmatrix},\\
{\mathbf G}_3{\mathbf G}_2&=\begin{bmatrix}2&2\\1&4\end{bmatrix},
\end{aligned}$$

得 ${\mathbf \Delta}_{23}=[0,-1;\ 1,0]\ne\mathbf 0$，经酉相似变换不可能化为零矩阵，产生矛盾。

对比 E08-15 与本题可知：两张正定矩阵总能先白化第 $1$ 张、再酉对角化第 $2$ 张而精确联合合同对角化；三张及以上则要求白化后的其余矩阵两两可交换（未白化前不能直接按原矩阵是否交换判断，如 E08-15）。因此 FastMNMF 的公共 ${\mathbf Q}_f$ 本质上是以结构近似换取速度。

<a id="e08-19"></a>

#### E08-19：FastMNMF 为什么不能省掉 Jacobian 项？

沿用 E08-15 的 ${\mathbf Q},{\mathbf G}_1,{\mathbf G}_2,{\vec x}$，其中 ${\mathbf Q}{\mathbf G}_1{\mathbf Q}^H=\operatorname{diag}(1,2)$、${\mathbf Q}{\mathbf G}_2{\mathbf Q}^H=\operatorname{diag}(3,1)$，两源功率均为 $1$。此时变换域观测 $\tilde{\vec x}={\mathbf Q}{\vec x}=[1,1]^\top$、对角总方差 $\vec d=[4,3]^\top$、$\det {\mathbf Q}=1$。

计算式(8-16)完整复高斯负对数似然代价；再检验放大 $\mathbf Q'=2\mathbf Q$ 并逆向补偿 $\vec g_n'=4\vec g_n$（$\vec d'=4\vec d$）时，物理协方差 $\mathbf R_{xx}'$ 是否不变，以及漏掉 $-2\ln|\det \mathbf Q|$ 的后果。

**参考答案**：

1. **原参数完整代价**：二次型项为 $1/4+1/3=7/12$，对数方差和为 $\ln 4+\ln 3=\ln 12$，雅可比项为 $-2\ln 1=0$，总代价为：

   $$J=\frac{7}{12}+\ln 12\approx3.068240.$$

2. **等价尺度重参数化**：令 ${\mathbf Q}'=2{\mathbf Q}$，则 $\tilde{\vec x}'=[2,2]^\top$、${\vec d}'=[16,12]^\top$。还原回原麦克风域物理协方差：

   $$\begin{aligned}
   \mathbf R_{xx}'&={\mathbf Q}'^{-1}\operatorname{diag}({\vec d}'){\mathbf Q}'^{-H}
   ={\mathbf Q}^{-1}\operatorname{diag}({\vec d}){\mathbf Q}^{-H}\\
   &=\mathbf R_{xx}=\begin{bmatrix}7&3\\3&3\end{bmatrix},
   \end{aligned}$$

   物理分布完全不变。核对三项：二次型仍为 $7/12$；对数方差和增加 $2\ln 4$；而 $\det{\mathbf Q}'=4$ 使雅可比项 $-2\ln|\det{\mathbf Q}'|=-2\ln 4$ 精确抵消增量，总代价维持 $3.068240$。

3. **漏掉雅可比项的后果**：省去 $-2\ln|\det{\mathbf Q}|$ 会让等价缩放使目标凭空增加 $2\ln 4\approx 2.772589$；反之优化器只需把 ${\mathbf Q}$ 与 ${\vec d}$ 缩向零，即可在不改善分离的前提下把错误目标刷向 $-\infty$。

<a id="e08-20"></a>

#### E08-20：混合修正为什么要按不确定度分配？

固定单个时频点的单麦混合观测 $x=4$，设两路同尺度初始估计为 $\widehat{\vec y}=[1,1]^\top$，给定严格正不确定度权重 $\vec v=[1,3]^\top$。在混合一致性约束 $y_1+y_2=4$ 下，求最小化加权平方修正代价 $\frac{1}{2}(\delta_1^2/v_1+\delta_2^2/v_2)$ 的最优分配。

**参考答案**：初始估计之和为 $2$，欠缺残差 $\delta_1+\delta_2=2$。构造拉格朗日函数 $L=\frac{1}{2}(\delta_1^2+\delta_2^2/3)+\eta(\delta_1+\delta_2-2)$，求导令为零得：

$$\delta_1+\eta=0,\qquad \frac{\delta_2}{3}+\eta=0.$$

从而 $\delta_2=3\delta_1$，代回 $\delta_1+\delta_2=2$ 解得 $\delta_1=1/2,\;\delta_2=3/2$，修正后输出为 $[3/2,5/2]^\top$。最小加权代价为：

$$\begin{aligned}
J_\star&=\frac{1}{2}\Bigl[
(1/2)^2+\frac{(3/2)^2}{3}\Bigr]=\frac{1}{2}.
\end{aligned}$$

若强行平分残差（$\delta_1=\delta_2=1$，输出 $[2,2]^\top$），加权代价升至 $\frac{1}{2}(1+1/3)=2/3>1/2$。哪一路估计越不确定，就应吸收更大比例的未解释残差。需要注意的是，混合一致性只约束加和守恒，本身不能创造分离能力；若两路初始估计全零并等权平分混合，输出满足守恒却仍未分开。

<a id="e08-21"></a>

#### E08-21：有界实掩码、无界实掩码与复数理想掩码的幅相天花板

分两步检验三类时频掩码的几何上界：

1. **单位尺度两频点对照**：考察两个复频点，目标源 $S_1=[1,\mathrm{j}]$、干扰源 $S_2=[-0.8,1]$，混合 $X=[0.2,\;1+\mathrm{j}]$。求 $[0,1]$ 有界实掩码、$[0,\infty)$ 无界实掩码与复数理想掩码的最优值及残留复平方误差。
2. **时域合成音频与磁盘核验**：按 $0.1$ 倍幅值映射到 $2\ \mathrm{s}$、$16\ \mathrm{kHz}$（$32000$ 点）实双音波形：$s(t)=0.1\cos(2\pi\cdot500t)-0.1\sin(2\pi\cdot1250t)$、$v(t)=-0.08\cos(2\pi\cdot500t)+0.1\cos(2\pi\cdot1250t)$、$x(t)=s(t)+v(t)$。对全长 FFT 两频点施加三类掩码并加首尾 $320$ 点平方正弦淡变，在稳态整数周期窗 $[2400,29600)$（$27200$ 点）上核对解析与磁盘 WAV 均方误差。

**参考答案**：

1. **单位尺度与 $0.1$ 倍相量对照**：复数理想掩码为 $M_{\mathrm{cRM}}=S_1/X=[5,\;(1+\mathrm{j})/2]$，零误差还原 $S_1$；实数最小二乘驻点为 $\operatorname{Re}(S_1X^*)/|X|^2=[5,\;1/2]$，截断至 $[0,1]$ 得有界实掩码 $[1,\;1/2]$，两点复平方误差分别为 $0.64$ 与 $0.5$。乘 $0.1$ 映射为 $500\ \mathrm{Hz}$ 与 $1250\ \mathrm{Hz}$ 实信号相量后，目标、干扰、混合相量依次为 $[0.1,\;0.1\mathrm{j}]$、$[-0.08,\;0.1]$ 与 $[0.02,\;0.1+0.1\mathrm{j}]$：

| 掩码表示集合 | $500\ \mathrm{Hz}$ 掩码 | $1250\ \mathrm{Hz}$ 掩码 | 输出复相量 |
|---|---:|---:|---|
| 有界实掩码 $[0,1]$ | $1$ | $1/2$ | $[0.02,\;0.05+0.05\mathrm{j}]$ |
| 无界实掩码 $[0,\infty)$ | $5$ | $1/2$ | $[0.1,\;0.05+0.05\mathrm{j}]$ |
| 复数理想掩码 $\mathbb{C}$ | $5$ | $(1+\mathrm{j})/2$ | $[0.1,\;0.1\mathrm{j}]$ |

   放开实数上界解决了 $500\ \mathrm{Hz}$ 的幅度亏损，但 $1250\ \mathrm{Hz}$ 的实数乘子仍被锁在 $45^\circ$ 射线的垂足 $0.05+0.05\mathrm{j}$ 上，无法转到虚轴目标 $0.1\mathrm{j}$。若 $X=0$ 而 $S_1\ne0$，任意有限的逐点乘子乘 $X$ 都等于零。其他通道可提供额外信息：例如 $X_0=S_1+S_2=0$、$X_1=S_1-S_2=2$，按已知混合关系可求 $S_1=(X_0+X_1)/2=1$。直接输出复谱或波形的模型也可利用上下文估计该频点，精度取决于可用线索。

2. **解析时域均方误差与磁盘读回核验**：稳态整数周期窗内，单频复相量误差 $\Delta S$ 贡献时域 MSE $=|\Delta S|^2/2$。目标功率 $P_s=0.01$，原混合误差 $0.0082$；有界实掩码两频点残留 $0.0032+0.0025=0.0057$；无界实掩码残留相位误差 $0.0025$；复数理想掩码解析 MSE 为 $0$。

   [掩码音频清单](../codes/chapters/ch08/mask_audio/MANIFEST.json)与[掩码表征教学模块](../codes/chapters/ch08/core/mask_representation.py)记录了 $6$ 条 WAV 的完整高精度统计，运行 `.venv/bin/python -m codes.chapters.ch08.examples.mask_representation_demo --check` 即可复现校验，幅相几何与稳态误差柱图参见正文 §8.6 图 55。固定时间轴从磁盘读回 $27200$ 点稳窗样本的实测误差（保留 $3$ 位有效数字，全精度数值见上述音频清单）如下：

| 固定时轴输出 | 解析 MSE | 实测 WAV MSE | 实测相对平方误差（NMSE） |
|---|---:|---:|---:|
| 原混合 | $0.0082$ | $0.00820$ | $0.820$ |
| 有界实掩码 | $0.0057$ | $0.00570$ | $0.570$ |
| 无界实掩码 | $0.0025$ | $0.00250$ | $0.250$ |
| 复数理想掩码 | $0$ | $0$ | $0$ |

   复数理想掩码量化为 $16$ 位 WAV 后与目标 WAV 完全一致。试听以下 $6$ 条音频前请先调低音量：

- [目标](../codes/chapters/ch08/mask_audio/mask_target.wav)
- [另一源](../codes/chapters/ch08/mask_audio/mask_other.wav)
- [混合](../codes/chapters/ch08/mask_audio/mask_mixture.wav)
- [有界实掩码](../codes/chapters/ch08/mask_audio/mask_bounded_real.wav)
- [无界实掩码](../codes/chapters/ch08/mask_audio/mask_unbounded_real.wav)
- [复数理想掩码](../codes/chapters/ch08/mask_audio/mask_complex_oracle.wav)

<a id="e08-22"></a>

#### E08-22：两个一致性操作的次序，怎样改变重叠样本？

调用第 2 章的[STFT 实现模块](../codes/chapters/ch02/core/spectral.py)：取长度 $4$ 矩形窗、帧移 $2$、不居中补零，则 $6$ 点混合波形 $\vec x=[1,1,1,1,1,1]^\top$ 切出两帧（共享 $n=2,3$），每帧采用未归一化 DFT 与带 $1/4$ 的 iDFT。设第 $1$ 路两帧逆变换为 $[0,0,0,0]$ 与 $[1,1,1,1]$（共享点冲突），第 $2$ 路全零。

按帧给定混合修正权重：第 $0$ 帧 $v_1(0)=3,v_2(0)=1$，第 $1$ 帧 $v_1(1)=1,v_2(1)=3$。记加权混合修正算子为 $\mathcal P_{\mathrm{mix}}$，STFT 合成再分析投影算子为 $\mathcal P_{\mathcal S}$，第 $1$ 路在两帧中分担残差的比例为：

$$\begin{aligned}
\alpha_1(t)&=\frac{v_1(t)}{v_1(t)+v_2(t)},\\
\alpha_1(0)&=3/4,\qquad\alpha_1(1)=1/4.
\end{aligned}\tag{8-36}$$

由于帧内各频点同权，混合修正等价于帧内时域逐点分配，请手算比较 $\mathcal P_{\mathcal S}(\mathcal P_{\mathrm{mix}}(Y))$ 与 $\mathcal P_{\mathrm{mix}}(\mathcal P_{\mathcal S}(Y))$。

**参考答案**：

1. **次序一：先 $\mathcal P_{\mathrm{mix}}$ 后 $\mathcal P_{\mathcal S}$**：第 $0$ 帧残差 $[1,1,1,1]$ 按 $3:1$ 分配后，两路得 $[3/4,\dots]$ 与 $[1/4,\dots]$；第 $1$ 帧残差为 $0$，保持 $[1,1,1,1]$ 与 $[0,0,0,0]$。矩形窗重叠相加（共享点除以 $2$）后，第 $1$ 路共享点为 $(3/4+1)/2=7/8$，第 $2$ 路为 $1/8$：

| 第 $1$ 路输出检查项 | 次序一 $\mathcal P_{\mathcal S}(\mathcal P_{\mathrm{mix}}(Y))$ |
|---|---|
| 合成的 $6$ 点时域波形 | $[3/4,\;3/4,\;7/8,\;7/8,\;1,\;1]$ |
| 重新分析的第 $0$ 帧 | $[3/4,\;3/4,\;7/8,\;7/8]$ |
| 重新分析的第 $1$ 帧 | $[7/8,\;7/8,\;1,\;1]$ |

   第 $2$ 路波形为 $[1/4,1/4,1/8,1/8,0,0]$。两路相加精确等于 $\vec x$，且每路重分析谱处于一致子空间内，同时满足两条一致性。

2. **次序二：先 $\mathcal P_{\mathcal S}$ 后 $\mathcal P_{\mathrm{mix}}$**：先施加 $\mathcal P_{\mathcal S}$ 将第 $1$ 路共享点平均为 $1/2$，重分析两帧为 $[0,0,1/2,1/2]$ 与 $[1/2,1/2,1,1]$。再施加变权 $\mathcal P_{\mathrm{mix}}$：第 $0$ 帧残差 $[1,1,1/2,1/2]$ 乘 $3/4$ 加给第 $1$ 路得 $[3/4,3/4,7/8,7/8]$；第 $1$ 帧残差 $[1/2,1/2,0,0]$ 乘 $1/4$ 加给第 $1$ 路却得 $[5/8,5/8,1,1]$。共享点再次撕裂为 $7/8\ne 5/8$，合成平均落到 $3/4$：

| 第 $1$ 路输出检查项 | 次序二 $\mathcal P_{\mathrm{mix}}(\mathcal P_{\mathcal S}(Y))$ |
|---|---|
| 混合修正后的第 $0$ 帧逆变换 | $[3/4,\;3/4,\;7/8,\;7/8]$ |
| 混合修正后的第 $1$ 帧逆变换 | $[5/8,\;5/8,\;1,\;1]$ |
| 最终合成的 $6$ 点时域波形 | $[3/4,\;3/4,\;3/4,\;3/4,\;1,\;1]$ |

3. **误差对比**：对次序二合成波形再分析，第 $0$ 帧末两点从 $7/8$ 跌至 $3/4$，未归一化 DC 谱差为 $-1/4$，两种次序在共享点相差 $1/8$：

| 约束残差指标 | 先修混合再一致性 $\mathcal P_{\mathcal S}(\mathcal P_{\mathrm{mix}}(Y))$ | 先一致性再修混合 $\mathcal P_{\mathrm{mix}}(\mathcal P_{\mathcal S}(Y))$ |
|---|---:|---:|
| 输出总谱与混合谱的最大绝对差 | $0$ | $0$ |
| 输出谱与其合成后再分析谱的最大绝对差 | $0$ | $1/4$ |

   只有当 $\alpha_n$ 跨时频恒定时两算子才可交换；时变加权下应把 $\mathcal P_{\mathcal S}$ 放在最外层（代码见[一致性投影教学模块](../codes/chapters/ch08/core/consistency_teaching.py)，理论见 [Wisdom 等，2019](https://arxiv.org/pdf/1811.08521)）。

<a id="e08-23"></a>

#### E08-23：强背景会怎样影响 PCA，背景行又怎样构造？

分两组对照算例：第一组用 $M=3$ 支麦克风演示强背景噪声下 PCA 功率截断如何把弱目标清零；第二组用 $M=2$ 支麦克风、$N_{\mathrm{tar}}=1$ 条给定目标行演示 OverIVA 如何闭式构造背景子空间行。

**参考答案**：

1. **算例一：PCA 截断误删弱目标**：设三维观测协方差为 ${\mathbf C}=\operatorname{diag}(9,4,1)$，${\vec e}_1$ 为强背景干扰（功率 $9$），${\vec e}_2,{\vec e}_3$ 为强、弱两位目标说话人（功率 $4$ 与 $1$）。若执行 PCA 保留前两大特征值，投影矩阵为 $[{\vec e}_1,{\vec e}_2]^H$，弱目标 ${\vec e}_3 s_3$ 投影输出恒为 $[0,0]^\top$。即便加对角加载 $\delta{\mathbf I}_3$，特征值顺序不变，弱目标仍落入零空间。

2. **算例二：OverIVA 背景正交补行构造**：两通道给定观测协方差与目标解混行：

   $$\begin{gathered}
   {\mathbf C}=\begin{bmatrix}2&1\\1&2\end{bmatrix},\qquad
   {\mathbf W}_{\mathrm{tar}}=\begin{bmatrix}1&1/2\end{bmatrix},\qquad
   {\mathbf U}=\begin{bmatrix}J&-1\end{bmatrix}.
   \end{gathered}$$

   拼成 $2\times 2$ 方阵并施加目标与背景输出二阶去相关约束：

   $$\begin{aligned}
   \widetilde{\mathbf W}^\top
   &=\begin{bmatrix}
   {\mathbf W}_{\mathrm{tar}}^\top&{\mathbf U}^\top
   \end{bmatrix},\\
   \begin{bmatrix}y_{\mathrm{tar}}\\y_{\mathrm{bg}}\end{bmatrix}
   &=\widetilde{\mathbf W}{\vec x},\\
   {\mathbf W}_{\mathrm{tar}}{\mathbf C}{\mathbf U}^H&=0.
   \end{aligned}\tag{8-37}$$

   算得 ${\mathbf W}_{\mathrm{tar}}{\mathbf C}=[5/2,\;2]$，代入 $(5/2)J-2=0$ 解出 $J=4/5$，故背景行为 ${\mathbf U}=[4/5,-1]$。此时目标输出功率为 $3.5$、背景输出功率为 $1.68$，增广方阵行列式为 $-7/5\ne 0$。

3. **推广到一般多麦多目标矩阵形式**：记选择矩阵 ${\mathbf E}_1$ 提取前 $K=N_{\mathrm{tar}}$ 个坐标、${\mathbf E}_2$ 提取后 $M_{\mathrm{bg}}=M-K$ 个坐标，定义分块矩阵 ${\mathbf C}_1\in\mathbb{C}^{K\times K}$ 与 ${\mathbf C}_2\in\mathbb{C}^{M_{\mathrm{bg}}\times K}$：

   $$\begin{aligned}
   {\mathbf C}_1
   &={\mathbf E}_1{\mathbf C}{\mathbf W}_{\mathrm{tar}}^H,\\
   {\mathbf C}_2
   &={\mathbf E}_2{\mathbf C}{\mathbf W}_{\mathrm{tar}}^H,\\
   {\mathbf J}{\mathbf C}_1&={\mathbf C}_2,\\
   {\mathbf U}&=\begin{bmatrix}{\mathbf J}&-{\mathbf I}_{M_{\mathrm{bg}}}\end{bmatrix}.
   \end{aligned}\tag{8-38}$$

   对式(8-37)末式取共轭转置得到 ${\mathbf U}{\mathbf C}{\mathbf W}_{\mathrm{tar}}^H=\mathbf 0$，展开恰为 ${\mathbf J}{\mathbf C}_1={\mathbf C}_2$。每更新完目标行只需解一个小规模 $K\times K$ 方程即可解析更新背景块（见 [Scheibler 与 Ono，2019](https://arxiv.org/html/1905.07880v2)）。

   编码时需注意两点：复数情形下式(8-38)的共轭转置 $(\cdot)^H$ 不能省成普通转置；正定 ${\mathbf C}$ 不自动保证子块 ${\mathbf C}_1$ 可逆。例如 ${\mathbf C}={\mathbf I}_2$ 且 ${\mathbf W}_{\mathrm{tar}}=[0,1]$ 时 ${\mathbf C}_1=[0]$，退化时应置换参考通道（实现见[OverIVA 教学模块](../codes/chapters/ch08/core/overiva_teaching.py)）。

<a id="e08-24"></a>

#### E08-24：排列已匹配时的极性与增益跳变：手算与连续两块音频

分两步剖析“排列对了但波形仍相消或跳变”的现象：

1. **四点重叠区手算**：设前块在 $4$ 点重叠区上的两路输出为 ${\mathbf P}=[1,-1,0,0;\ 0,0,1,-1]$，分别令当前块为 ${\mathbf C}=-{\mathbf P}$ 与 ${\mathbf C}=-2{\mathbf P}$。检验绝对互相关排列匹配、直接重叠平均与标量最小二乘回归对齐，并说明直流偏置的影响。
2. **连续两块合成音频核验**：构造 $2\ \mathrm{s}$、$16\ \mathrm{kHz}$（$32000$ 点）双声道正弦信号——槽 $1$ 为 $0.1\sin(2\pi\cdot500t)$、槽 $2$ 为 $0.1\sin(2\pi\cdot1500t)$，首尾加 $320$ 点平方正弦淡变。前块覆盖 $[0,19200)$ 为 $s_i[n]$，当前块覆盖 $[12800,32000)$ 为 $-2s_i[n]$，共享重叠区 $6400$ 点，对比未校正、仅极性校正与完整标量校正的包络与误差。

**参考答案**：

1. **四点手算与最小二乘对齐**：前块两路零均值、正交且能量均为 $2$。无论 ${\mathbf C}=-{\mathbf P}$ 还是 $-2{\mathbf P}$，绝对相关矩阵均为 ${\mathbf I}_2$，排列返回 `[0, 1]`。直接重叠平均在 $-{\mathbf P}$ 时归零相消，在 $-2{\mathbf P}$ 时落到 $-{\mathbf P}/2$。最小化 $\|{\vec p}_i-g_i{\vec c}_i\|_2^2$（${\vec c}_i\ne\vec 0$）得出无参考标量对齐公式：

   $$\begin{aligned}
   g_i&=\frac{{\vec c}_i^\top {\vec p}_i}
   {{\vec c}_i^\top {\vec c}_i},\\
   \text{校正后重叠}&=\frac{1}{2}({\vec p}_i+g_i{\vec c}_i).
   \end{aligned}\tag{8-39}$$

   代入 $-{\mathbf P}$ 得 $g_i=-1$，代入 $-2{\mathbf P}$ 得 $g_i=-1/2$，均精确还原 ${\mathbf P}$。需注意式(8-39)是无截距比例回归：若 $\vec p=[-1,1,-1,1]^\top,\ \vec c=2\vec p+3\vec 1$，未去直流会算得 $g=2/13$ 并残留 $9/13$ 均方误差，工程上应先去直流并对低能重叠段限幅回退。

2. **两秒音频的重叠回归与过渡零点**：$6400$ 点重叠区含 $500\ \mathrm{Hz}$ 与 $1500\ \mathrm{Hz}$ 各 $200$ 与 $600$ 个整周期，前块能量 $32$、当前块 $128$、内积 $-64$，式(8-39)给出 $g_i=-1/2$。记相对索引 $k=n-12800\in\{0,\dots,6399\}$、线性权重 $r_k=k/6399$，三种策略（未校正 $\mathrm{u}$、仅翻极性 $\mathrm{p}$、完整校正 $\mathrm{g}$）的重叠区波形为：

   $$\begin{aligned}
   \widehat s_i^{\mathrm{u}}[n]&=(1-3r_k)s_i[n],\\
   \widehat s_i^{\mathrm{p}}[n]&=(1+r_k)s_i[n],\\
   \widehat s_i^{\mathrm{g}}[n]&=s_i[n].
   \end{aligned}\tag{8-40}$$

   未校正包络 $1-3r_k$ 在 $k=2133$（约 $0.933\ \mathrm{s}$）处过零相消；仅翻极性消除了死点，但包络 $1+r_k$ 仍留 $6\ \mathrm{dB}$ 音量台阶；完整标量校正使包络恒为 $1$。

3. **后窗解析手算与磁盘 WAV 核验**：纯稳定后窗 $[19200,29600)$（$10400$ 点）上参考功率为 $0.005$；未校正输出 $-2s_i$ 误差为 $-3s_i$（MSE $=0.045$、相对误差 $=9$）；仅翻极性误差 $+s_i$（MSE $=0.005$、相对误差 $=1$）；完整标量校正误差为 $0$。注意若在此后窗套用 SI-SDR，三种输出与参考共线，都会打出虚高满分。

   [CSS 音频清单](../codes/chapters/ch08/css_audio/MANIFEST.json)与[CSS 核心模块](../codes/chapters/ch08/core/css.py)、[CSS 音频工具](../codes/chapters/ch08/core/css_audio.py)记录了主窗 $[2400,29600)$ 与后窗的完整高精度统计。运行 `.venv/bin/python -m codes.chapters.ch08.examples.generate_css_audio --check` 可复现校验，过渡包络、相消零点波形与两窗误差柱图参见正文 §8.6 图 71（下表保留 $3$ 位有效数字，全精度数值见上述音频清单）：

| 输出方式 | 主窗解析 MSE | 主窗实测 MSE | 主窗实测 NMSE | 后窗解析 MSE | 后窗实测 MSE | 后窗实测 NMSE |
|---|---:|---:|---:|---:|---:|---:|
| 未校正 | $0.0207$ | $0.0207$ | $4.15$ | $0.045$ | $0.0450$ | $9.00$ |
| 仅极性校正 | $0.00230$ | $0.00230$ | $0.461$ | $0.005$ | $0.00500$ | $1.00$ |
| 完整标量校正 | $0$ | $0$ | $0$ | $0$ | $0$ | $0$ |

   表中列第 $1$ 声道实测值，完整标量校正导出 WAV 后误差精确归零。试听以下双声道 WAV 前请调低音量（左、右声道分别对应槽 $1$ 与槽 $2$）：

- [共同参考](../codes/chapters/ch08/css_audio/css_reference.wav)
- [正确排列但未校正](../codes/chapters/ch08/css_audio/css_naive.wav)
- [只校正极性](../codes/chapters/ch08/css_audio/css_polarity.wav)
- [直接标量校正](../codes/chapters/ch08/css_audio/css_corrected.wav)

<a id="e08-25"></a>

#### E08-25：卷积不变 CI-SDR 与滤波器过拟合边界

在长度 $N=4$ 的记录上，设参考 $\vec s_0=[1,0,-1,0]^\top$，延迟一路为 $\vec s_1=[0,1,0,-1]^\top$，微弱干扰 $\vec w=0.1[1,-1,1,-1]^\top$。按式(8-26)保留 $N+L-1$ 点完整卷积尾部并把估计末尾补 $L-1$ 个零；相对能量下限 $10^{-12}$，零投影和零残差分别记 $-120$ 与 $+120\ \mathrm{dB}$。计算：

1. $\hat{\vec s}=\vec s_1$，比较 $L=1$ 与 $L=2$；
2. $\hat{\vec s}=\vec s_0+\vec s_1+\vec w$，比较 $L=1$ 与 $L=2$；
3. $\hat{\vec s}=[1,-1,1,-1]^\top$，比较 $L=4$ 的完整评分与只拟合前四点的截尾评分。

**参考答案**：

1. **前两种情形**：$L=2$ 时两列卷积基正交且 $\mathbf T_2^\top\mathbf T_2=2\mathbf I_2$，均与补零后的 $\vec w$ 正交（$\|\vec w\|^2=0.04$）。情形 1 中 $L=1$ 得 $-120\ \mathrm{dB}$，$L=2$ 取 $\hat{\vec h}=[0,1]^\top$ 得 $+120\ \mathrm{dB}$。情形 2 中 $L=1$ 目标能量 $2$、残差 $2.04$，得 $10\log_{10}(50/51)\approx -0.086002\ \mathrm{dB}$；$L=2$ 取 $\hat{\vec h}=[1,1]^\top$，目标能量 $4$、残差 $0.04$，得 $20\ \mathrm{dB}$。

2. **完整尾部与截尾评分差异**：情形 3 中，完整 $7$ 行卷积矩阵 $\mathbf T_4$ 由前 $4$ 行截尾子阵 $\mathbf T_{4,\mathrm{crop}}$ 与后 $3$ 行尾部子阵 $\mathbf T_{4,\mathrm{tail}}$ 纵向拼成：

   $$\mathbf T_{4,\mathrm{crop}}=
   \begin{bmatrix}1&0&0&0\\0&1&0&0\\-1&0&1&0\\0&-1&0&1\end{bmatrix},\qquad
   \mathbf T_{4,\mathrm{tail}}=
   \begin{bmatrix}0&0&-1&0\\0&0&0&-1\\0&0&0&0\end{bmatrix}.$$

   若只拟合前四点，$\mathbf T_{4,\mathrm{crop}}\hat{\vec h}=[1,-1,1,-1]^\top$ 解得 $\hat{\vec h}=[1,-1,2,-2]^\top$，前四点残差为零，却在后三行窗外留下 $\mathbf T_{4,\mathrm{tail}}\hat{\vec h}=[-2,2,0]^\top$（能量高达 $8$）。纳入全部 $7$ 行后，正规方程为：

   $$\begin{bmatrix}2&0&-1&0\\0&2&0&-1\\-1&0&2&0\\0&-1&0&2\end{bmatrix}\hat{\vec h}
   =[0,0,1,-1]^\top.$$

   联立解得 $\hat{\vec h}=[1,-1,2,-2]^\top/3$，目标投影能量 $4/3$、残差能量 $8/3$，故完整 $\mathrm{CI\text{-}SDR}=10\log_{10}(1/2)\approx -3.0103\ \mathrm{dB}$。完整尾部有效防止了 $L=N$ 给纯干扰打出满分（实现见[流式评测教学模块](../codes/chapters/ch08/core/separation_metrics_streaming.py)）。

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
\end{aligned}\tag{8-41}$$

式(8-41)要求主槽能量达到静音门限。两槽全静音时比值为 $0/0$，应保留未判定状态。教学函数对低于能量下限的输入显式报错，应用可先检测静音再调用。

取门限 $\tau_{\mathrm{gate}}=-18.0\ \mathrm{dB}$。假设漏掉词尾会错一个词，其余各词均识别正确，比较直接取主槽与门控合并后的 SI-SDR 和 WER。再分别取两位说话人的槽位能量为 $(99,9.9)$ 和 $(99,1)$，检查两种情况下门控是否保留独立输出。

**参考答案**：

1. **梅尔子带压缩的算力节省**：单点线性投影乘加数为 $K_{\mathrm{proj}}D^2=16384$，代入式(8-30)得：

   $$\begin{aligned}
   \mathrm{MAC}_{\mathrm{full}}
   &=125\times 4\times 256\times 4\times 4096
   =2{,}097{,}152{,}000,\\
   \mathrm{MAC}_{\mathrm{mel}}
   &=125\times 4\times 64\times 4\times 4096
   =524{,}288{,}000.
   \end{aligned}$$

   在题设的投影配置下，从 $256$ 个频点压缩到 $64$ 个梅尔子带，线性投影开销从约 $2.10\ \mathrm{GMAC/s}$ 降至约 $0.524\ \mathrm{GMAC/s}$，恰为原来的四分之一。

2. **主槽评分与门控边界**。将主槽 $\hat{\vec{s}}_1=\vec{s}_{\mathrm{v}}$ 投影到真值 $\vec{s}=\vec{s}_{\mathrm{v}}+\vec{s}_{\mathrm{f}}$，得到 $\alpha_\star=0.99$。目标能量为 $98.01$，正交误差能量为 $0.99$，SI-SDR 为 $10\log_{10}(99)\approx +19.96\ \mathrm{dB}$。按题设的转写假定，漏掉词尾时 $4$ 个词错 $1$ 个，WER 为 $25\%$。

   对单人片段，$\eta_{\mathrm{dB}}\approx -19.96\ \mathrm{dB}$，满足门控条件。合并后的波形恰等于真值，正交误差能量为零。SI-SDR 在无数值下限时为 $+\infty$，按[本书评分实现](../codes/chapters/ch08/core/separation.py)的默认相对能量下限 $10^{-12}$ 计算为 $+120\ \mathrm{dB}$。清擦音恢复，按题设的转写假定得到 $0\%$ WER。两位说话人的能量为 $(99,9.9)$ 时，$\eta_{\mathrm{dB}}=-10\ \mathrm{dB}$，保留两槽。若能量改为 $(99,1)$，同样得到 $-19.96\ \mathrm{dB}$，也触发合并，较弱的说话人失去独立输出。[门控教学实现](../codes/chapters/ch08/core/separation_metrics_streaming.py)

<a id="e08-27"></a>

#### E08-27：AuxIVA 迭代源导向（ISS）无求逆秩一更新与迭代投影（IP）收敛对照

考察 §8.3 单个复频点上的双通道 AuxIVA 辅助目标最小化。给定两张厄米正定加权协方差与初始解混矩阵（$\mathbf W$ 第 $n$ 行为 $\vec w_n^H$）：

$$\mathbf V_1=\begin{bmatrix}4&4\mathrm j\\-4\mathrm j&20\end{bmatrix},\qquad
\mathbf V_2=\begin{bmatrix}20&4\mathrm j\\-4\mathrm j&4\end{bmatrix},\qquad
\mathbf W^{(0)}=\mathbf I_2.$$

定义固定加权协方差下的 AuxIVA 辅助代价函数：

$$\mathcal Q_{\mathrm{IVA}}(\mathbf W)=\sum_{n=1}^2 \vec w_n^H\mathbf V_n\vec w_n-2\ln\lvert\det\mathbf W\rvert.$$

完成复算：（1）求初始代价 $\mathcal Q_{\mathrm{IVA}}(\mathbf W^{(0)})$；（2）分别手算一轮完整 **IP（式(8-8)）**与一轮完整 **ISS（式(8-9)秩一更新）**，验证 $\mathcal Q_{\mathrm{IVA}}(\mathbf W^{(0)})>\mathcal Q_{\mathrm{IVA}}(\mathbf W_{\mathrm{ISS}}^{(1)})$；（3）将 IP 与 ISS 迭代至 $K=5$ 轮，核对单调下降、距全局最小值的误差、合同变换非对角项与运算量。

**参考答案**：

1. **初始代价**：$\vec w_1^{(0)}=[1,0]^\top$、$\vec w_2^{(0)}=[0,1]^\top$ 且 $\det\mathbf W^{(0)}=1$，得 $\mathcal Q_{\mathrm{IVA}}(\mathbf W^{(0)})=4+4-2\ln 1=8$。
2. **第 1 轮 IP 扫描（两次 $2\times 2$ 线性求解）**：
    - 第 $1$ 行：解 $\mathbf W^{(0)}\mathbf V_1\vec u_1=\vec e_1$（$\det\mathbf V_1=64$）得 $\vec u_1=[5/16,\;\mathrm j/16]^\top$，二次型 $5/16$，共轭写回第 $1$ 行 $[\sqrt{5}/4,\;-\mathrm j/(4\sqrt{5})]$，代价降至 $5+\ln(16/5)\approx 6.163151$。
    - 第 $2$ 行：用新 $\mathbf W$ 解 $(\mathbf W\mathbf V_2)\vec u_2=\vec e_2$ 得 $\vec u_2=[-\mathrm j/20,\;3/10]^\top$，二次型 $29/100$，归一化后得：

        $$\begin{aligned}
        \mathbf W_{\mathrm{IP}}^{(1)}&=\begin{bmatrix}\dfrac{\sqrt{5}}{4}&-\dfrac{\mathrm j}{4\sqrt{5}}\\\dfrac{\mathrm j}{2\sqrt{29}}&\dfrac{3}{\sqrt{29}}\end{bmatrix},\\
        \mathcal Q_{\mathrm{IVA}}(\mathbf W_{\mathrm{IP}}^{(1)})&=2+\ln\frac{320}{29}\approx 4.401025.
        \end{aligned}$$

3. **第 1 轮 ISS 扫描（零求逆，纯内积与秩一外积）**：按 $v_{nk}=(\vec w_n^H\mathbf V_n\vec w_k)/(\vec w_k^H\mathbf V_n\vec w_k)$（$n\ne k$）与 $v_{kk}=1-(\vec w_k^H\mathbf V_k\vec w_k)^{-1/2}$ 推进：
    - $k=1$ 步（沿 $\vec w_1^{(0)}=[1,0]^\top$）：$v_{11}=1/2$，$v_{21}=-\mathrm j/5$；更新得 $\mathbf W^{(1/2)}_{\mathrm{ISS}}=\begin{bmatrix}1/2&0\\\mathrm j/5&1\end{bmatrix}$，第 $2$ 行二次型缩至 $16/5$，代价降至 $21/5+2\ln 2\approx 5.586294$。
    - $k=2$ 步（沿 $\vec w_2^{(1/2)}=[-\mathrm j/5,\;1]^\top$），第 $2$ 行为 $[\mathrm j/5,\;1]$：$v_{22}=1-\sqrt{5}/4\approx 0.440983$；由 $\mathbf V_1\vec w_2^{(1/2)}=[16\mathrm j/5,\;96/5]^\top$ 得分子 $8\mathrm j/5$、分母 $464/25$，故 $v_{12}=\frac{5}{58}\mathrm j$。执行秩一复数减法更新两行：第 $1$ 行为 $[\frac{1}{2},\;0]-\frac{5\mathrm j}{58}[\frac{\mathrm j}{5},\;1]=[\frac{1}{2}-\frac{\mathrm j^2}{58},\;-\frac{5\mathrm j}{58}]=[\frac{15}{29},\;-\frac{5}{58}\mathrm j]$，第 $2$ 行为 $(1-v_{22})[\frac{\mathrm j}{5},\;1]=[\frac{\mathrm j}{4\sqrt{5}},\;\frac{\sqrt{5}}{4}]$，汇总得：

        $$\begin{aligned}
        \mathbf W_{\mathrm{ISS}}^{(1)}&=\begin{bmatrix}\dfrac{15}{29}&-\dfrac{5}{58}\mathrm j\\\dfrac{\mathrm j}{4\sqrt{5}}&\dfrac{\sqrt{5}}{4}\end{bmatrix},\\
        \mathcal Q_{\mathrm{IVA}}(\mathbf W_{\mathrm{ISS}}^{(1)})&=\frac{54}{29}+\ln\frac{64}{5}\approx 4.411514<8.
        \end{aligned}$$

4. **$K=5$ 轮收敛与运算量对照**：广义特征值问题 $\mathbf V_1\vec u=\mu\mathbf V_2\vec u$ 的精确特征值为 $\mu_{1,2}=3\mp 2\sqrt{2}$，对应全局最小代价 $\mathcal Q^\star=2+\ln\bigl(64(3-2\sqrt{2})\bigr)\approx 4.396135909321$。五轮扫描的 IP 与 ISS 代价对比如下：

    | 轮次 | IP 代价 | ISS 代价 |
    |---:|---:|---:|
    | $0$ | $8.000000000000$ | $8.000000000000$ |
    | $1$ | $4.401025165807$ | $4.411514136443$ |
    | $2$ | $4.396140157111$ | $4.396140166916$ |
    | $3$ | $4.396135913002$ | $4.396135913002$ |
    | $4$ | $4.396135909324$ | $4.396135909324$ |
    | $5$ | $4.396135909321$ | $4.396135909321$ |

    第 $5$ 轮时，两者距 $\mathcal Q^\star$ 均小于 $10^{-14}$，彼此差约 $8.88\times 10^{-16}$。此时 $\mathbf W\mathbf V_1\mathbf W^H$ 与 $\mathbf W\mathbf V_2\mathbf W^H$ 接近 $\operatorname{diag}(1,\;3+2\sqrt{2})$ 与 $\operatorname{diag}(3+2\sqrt{2},\;1)$，残留非对角项模约 $1.25\times 10^{-7}$（复算见[第 8 章实验脚本](../codes/chapters/ch08/chapter08_experiments.py)）。

    从给定稠密协方差推广到 $M$ 路时，ISS 省去了线性求解，但逐路矩阵—向量乘使整轮仍为 $O(M^4)$；§8.3 式(8-9)直接在 $T$ 帧输出域累加内积才将单轮复杂度压降至 $O(TM^2+M^3)$。

---

> 📄 本篇信息：配图 11 张（另跨章参见图 22） ｜ [回首页](00_overview.md)
