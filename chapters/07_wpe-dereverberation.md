🌐 **简体中文** ｜ [English](../chapters_en/07_wpe-dereverberation.md)

> 第 7 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 6 章](06_aec.md) ｜ 下一篇：[第 8 章](08_speech-separation.md)

---

## 7. 去混响（WPE）

> **章首导航**
>
> - **按基础直跳**：**零基础读者**先花 1 分钟试听下方 G06 双口径真实房间录音，再按 `§7.1→§7.5` 顺读主干并手算 2 帧拔河；**已熟悉短时傅里叶与自适应滤波的工程师**可直跳 [§7.2](#sec-7-2)（逆方差权重与 IRLS）、[§7.4](#sec-7-4)（因果在线 RLS-WPE 与静音防爆）、[§7.5](#sec-7-5)（`nara_wpe` 工程排雷）及 [§7.6](#sec-7-6)（级联铁律、神经/扩散/流匹配去混响与 WPD）。
> - **三档参考耗时**：速览 **45 分钟**（听 G06 + 掌握 $\Delta$ 与 $1/\sigma^2$ 核心直觉及图 208 选型）｜ 精读 **2.5 小时**（完成全部经典离线/在线/WPD 推导与现代扩散/流匹配张量流）｜ 动手 **4.5 小时**（实操 `wpe-lab`、`toy08`、`toy18`、`nara_wpe` 与 21 道练习）。
> - **跨章接力棒**：承接[第 6 章](06_aec.md)剥离扬声器回声后的纯净远场拾音；本章在无已知干声参考的前提下，从经典盲线性预测 WPE/WPD 一路推进到神经方差先验、复数扩散、薛定谔桥与因果流匹配去混响；完成单说话人去混响后，下一站[第 8 章](08_speech-separation.md)将直面多位说话人同时开口的鸡尾酒会分离难题。

在瓷砖浴室或空旷会议室里打电话，人声像蒙了一层湿毛巾，每个字后面都拖着嗡嗡的回荡感——这就是房间墙壁反复反射制造的**晚期混响拖尾**。第 6 章的声学回声消除（AEC）握有已知的扬声器播放参考信号，远场去混响却没有说话人嘴边的干声参考，只能从麦克风自身的历史观测或语料先验里找规律，把滞后的拖尾干净剥离，同时保护刚出口的直达语音。

读完本章，你将听懂混响拖尾、保护间隔过短伤元音以及生成式再生之间的真实差别，跨过 WPE 最核心的**“保护间隔 $\Delta$ + 逆方差权重 $1/\sigma^2_{k,\ell}$”**双门槛，掌握单/多通道离线 WPE、因果在线 RLS-WPE、联合卷积波束 WPD 与 `nara_wpe` 工程排雷，并系统掌握 DNN-WPE、FullSubNet+、TF-GridNet、SpatialNet、SGMSE+、StoRM、薛定谔桥 SB-VE/A2SB、MambAttention、MeanFlowSE 与严格因果流式 Stream.FM 的张量流、训练损失、流式缓存与防幻觉选型边界。

| 阅读轨道 | 对应小节 | 本遍学习目标 |
|---|---|---|
| **第一轨 · 核心主干（首遍顺读）** | `§7.1` → `§7.2` → `§7.3` → `§7.4`（块在线与三帧手算）→ `§7.5` → `§7.6`（级联顺序、判别与生成式神经去混响及八大基准）→ `§7.7` → `§7.8` → `§7.9` | 建立保护间隔与逆方差加权直觉，走通离线单/多通道 WPE 与 `nara_wpe` 实践，掌握扩散与流匹配去混响选型、防幻觉准则与参数换算 |
| **第二轨 · `[★★ 进阶选读]`（首遍可跳过）** | `§7.4`（复数 RLS-WPE 与静音防爆）、`§7.6`（MINT/P-MINT 与子带卡尔曼、分布式源时刻对齐、联合卷积波束 WPD） | 深入长静音首字爆音防护、多通道逆滤波底噪代价、大间距延迟对齐与 WPD 舒尔补等价边界 |

> **先听真声、再动手试错**：建议先花一分钟试听下方 §7.1 的**真实房间去混响双口径主听诊台（G06）**，顺手打开零安装[盲去混响（WPE）交互实验室](../assets/readme/lab/wpe-lab.html)拖动 $\Delta$ 与 $K$，再运行[微玩具 toy08（WPE 逆方差与保护延迟）](../micro_toys/toy08_wpe_irls_guard.py)及[微玩具 toy18（条件流匹配与 Euler ODE）](../micro_toys/toy18_flow_matching_ode.py)亲眼复现故障。数学推导只需[第 0 章](00_math-foundations.md)的复内积与 Wirtinger 求导；纯 NumPy 教学代码位于[第 7 章代码目录](../codes/chapters/ch07/)，开源接口走读见[WPE 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#wpe)，高阶代数证明归档于[去混响与盲分离进阶手册](../deep-dives/separation-tracking-advanced.md#一去混响进阶mint--cr-多通道逆滤波与复数加权-rls-wpe)。

<a name="sec-7-1"></a>

### 7.1 问题、模型与直觉算例

#### 先用耳朵听清混响与保护间隔的代价

走进空旷会议室听到的嗡嗡发闷，是直达声 $50\ \mathrm{ms}$ 之后密集涌来的**晚期混响**铺进了下一个音节，把辅音边界糊掉；反过来走进消声室觉得扁平发干，则是缺少直达声之后约 $30$～$50\ \mathrm{ms}$ 内能提亮响度的**早期反射**。与[第 5 章](05_beamforming.md)单帧波束形成相比，真实房间混响时间 $T_{60}$ 动辄数百毫秒，远超单帧 STFT 窗长，单帧波束削不掉沿目标方向迟到的历史残影，因此需要先做跨帧时间去拖尾，再做单帧空间选方向。

在看任何公式之前，请调低耳机音量，按顺序试听下面这组 **真实音频听诊室 v3 · G06 双口径去混响主听诊台**（$16\ \mathrm{kHz}$、时长 $4.50\ \mathrm{s}$、同组共用导出增益 `1.7825`、零 Oracle 先验；数据许可与完整溯源见[真音频听诊台说明](../assets/real_audio_clinic_v3/NOTICE.txt)）。前 3 轨采用 LibriSpeech 真人女声卷积 OpenSLR SLR28 REVERB 2014 真实大会议室 8 麦 RIR（取前 4 麦，直达主峰索引 `2187` 精确对齐），同步汇报**50 ms 早期参考 $\mathrm{SI\text{-}SDR}_{\mathrm{early50}}$**、**纯干声 $\mathrm{SI\text{-}SDR}_{\mathrm{dry}}$** 与无参考 **SRMR 清晰度**；后 2 轨直接采自汉堡大学语音组（SP-UHH）StoRM 官方 Demo 页的同源混响输入与生成式输出：

| 试听轨（点击播放） | $\mathrm{SI\text{-}SDR}_{\mathrm{early50}}$ / $\mathrm{SI\text{-}SDR}_{\mathrm{dry}}$ | SRMR 清晰度 | RMS / 峰值（dBFS） | 听感与物理诊断要点 |
|---|---:|---:|---:|---|
| 1. [真实实测 RIR 混响参考麦 `g06_reverb_mic0.wav`](../assets/real_audio_clinic_v3/audio/g06_reverb_mic0.wav) | **`+4.43` / `-12.33 dB`** | `18.54 dB` | `-16.38 / -1.00` | 主峰对齐后早反射参考为正、干声参考为负，拖尾明显发闷 |
| 2. [盲 `nara_wpe` 去混响（$\Delta=3,K=10$）`g06_blind_wpe_d3.wav`](../assets/real_audio_clinic_v3/audio/g06_blind_wpe_d3.wav) | `-1.86` / **`-4.67 dB`** | **`18.87 dB`** | `-23.53 / -3.99` | 剥离 50 ms 后晚期拖尾，干声口径净增 `+7.66 dB`、SRMR 升高且元音自然 |
| 3. [过短保护间隔 $\Delta=1$ 盲 WPE 反例 `g06_blind_wpe_d1_overdamage.wav`](../assets/real_audio_clinic_v3/audio/g06_blind_wpe_d1_overdamage.wav) | **`-4.12`** / `-4.52 dB` | **`17.48 dB`** | `-32.51 / -12.46` | 预测器吃掉直达元音基音谐波，早反射口径与 SRMR 同步跌落、音色干瘪 |
| 4. [StoRM 官方 Demo 混响输入 `g06_gen_demo_in.wav`](../assets/real_audio_clinic_v3/audio/g06_gen_demo_in.wav) | 无参考实录 | `18.48 dB` | `-19.48 / -1.00` | 汉堡大学语音组官方强混响原轨，音节间充满密集扩散尾音 |
| 5. [StoRM 官方生成式配对输出 `g06_gen_demo_out.wav`](../assets/real_audio_clinic_v3/audio/g06_gen_demo_out.wav) | 无参考实录 | **`19.27 dB`** | `-20.52 / -1.00` | 判别锚点加扩散再生，尾部极其干净，直观看清线性与生成式的听感权衡 |

![G06 真实实测 RIR 混响参考麦波形与语谱图](../assets/real_audio_clinic_v3/plots/g06_reverb_mic0.webp)

![G06 盲 nara_wpe 去混响 Delta=3 波形与语谱图](../assets/real_audio_clinic_v3/plots/g06_blind_wpe_d3.webp)

![G06 过短保护间隔 Delta=1 盲 WPE 反例波形与语谱图](../assets/real_audio_clinic_v3/plots/g06_blind_wpe_d1_overdamage.webp)

![G06 StoRM 官方 Demo 混响输入波形与语谱图](../assets/real_audio_clinic_v3/plots/g06_gen_demo_in.webp)

![G06 StoRM 官方生成式去混响配对输出波形与语谱图](../assets/real_audio_clinic_v3/plots/g06_gen_demo_out.webp)

> **为什么去混响必须汇报 `early50` 与 `dry` 双口径及 SRMR？** 对照第 1、2 轨的实测数值即可看清：真实房间 0～50 ms 早期反射与直达声叠加后形成密集相位染色，用单标量对齐纯干声时，`g06_reverb_mic0.wav` 的干声 SI-SDR 低至 `-12.33 dB`，而对齐 50 ms 早期参考时为 `+4.43 dB`。开启盲 `nara_wpe`（$\Delta=3$）后，晚期混响大减，干声 SI-SDR 净升 `+7.66 dB`、SRMR 升至 `18.87 dB`；而因为盲 WPE 在 $24\ \mathrm{ms}$ 后就开始削弱 $24$～$50\ \mathrm{ms}$ 的部分早反射，相对 50 ms 参考会出现 `-1.86 dB` 偏移。反观第 3 轨把 $\Delta$ 压到 `1` 帧后，虽然干声数值表面相近，早反射口径却跌到 `-4.12 dB`、SRMR 骤降至 `17.48 dB`、整体 RMS 掉失逾 `16 dB`，耳朵一听便知元音已被啃伤。

> **兼容基础对照档案（REVERB 2014 真实大会议室 8 麦 RIR，$T_{60}=0.746\ \mathrm{s}$，单麦 vs 4 麦 MIMO 对照）**：[干声参考](../assets/real_audio_clinic/audio/g06_dry_ref.wav) ｜ [单麦混响（`-17.14 dB`）](../assets/real_audio_clinic/audio/g06_reverb_1mic.wav) ｜ [单麦离线 WPE（`-16.00 dB`，净增 `+1.14 dB`）](../assets/real_audio_clinic/audio/g06_wpe_1mic.wav) ｜ [4 麦 MIMO-WPE（`-12.67 dB`，净增 `+4.47 dB`）](../assets/real_audio_clinic/audio/g06_wpe_4mic_mimo.wav) ｜ [$\Delta=1$ 反例（`-18.62 dB`）](../assets/real_audio_clinic/audio/g06_wpe_delta1_damage.wav)。

听完真声后，打开[盲去混响（WPE）交互实验室](../assets/readme/lab/wpe-lab.html)切换三组预设，并在终端运行[微玩具 toy08](../micro_toys/toy08_wpe_irls_guard.py)的真实音频模式（`--mode real`）与[微玩具 toy18](../micro_toys/toy18_flow_matching_ode.py)，直观体验经典 WPE 与现代流匹配的参数边界。

<a id="fig-149"></a>![图149：房间脉冲响应三段切分与 WPE 保护延迟、预测抽头映射](../figures/fig149_rir_wpe_delay_taps.png)

结合图 149 将听感钉到时间轴上：(a) 标出直达声（深绿）、早反射保护窗 $\Delta$（橙色）与 WPE 剥离目标——密集晚期混响（蓝色，$T_{60}=0.65\ \mathrm{s}$）；(b) 按**左过去、右现在**的 STFT 因果时间轴排布：最右端为当前帧 $\ell$，中间跳过 $\Delta-1=3$ 帧作为保护区，左侧从首抽头 $\ell-4$ 起排布 $K=20$ 帧预测抽头，红框警示一旦缩至 $\Delta=1$ 帧，抽头会落入元音自相关区并吞噬直达人声。

##### Polack 统计指数衰减 RIR 与 Habets 晚期混响谱减铺垫

在引入复数相干预测之前，先看工程界最早普及的超低算力基线——**统计指数衰减谱减**。Polack（1988）把房间晚期冲激响应近似为乘上指数衰减包络的高斯白噪声 $h(t)=b(t)e^{-\gamma_{\mathrm d} t}\mathbf 1_{t\ge 0}$，其中幅度阻尼率 $\gamma_{\mathrm d}=3\ln(10)/T_{60}$。

在这一统计假设下，Lebart 与 Habets 等人（[Habets 等，*IEEE SPL*，2009](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Sep2009.pdf)）只需估计房间混响时间 $T_{60}$，就能用一阶递推追踪每个频点的晚期混响平均功率 $\hat\sigma_r^2[k,\ell]$，再乘上实数维纳或谱减增益压制拖尾（完整功率与幅度衰减率换算见 [§7.6 式(7-26)～(7-28)](#sec-7-6)）。

这种方法每帧只需 $O(F)$ 标量运算，在算力极紧的助听器或低端微控制器上仍有价值。但实数谱增益只能按能量衰减幅度、**无法修正被混响搅乱的复谱相位**，在 $T_{60}>0.6\ \mathrm{s}$ 的强混响里既残留空洞感又易冒出“水滴状”音乐噪声。为了在复数域相干减去真实波形拖尾同时不伤早反射，现代远场前端跃迁到了本章主角——**加权预测误差（WPE）**。

#### 最小术语与统一记号

遵循全书 `N1–N10` 符号基准，本章 STFT 复谱下标采用 **`[k,\ell]`**（离散频点 $k\in\{0,\dots,F-1\}$ 在前、离散帧号 $\ell$ 在后），延迟预测的滞后帧下标记为 **$\tau$**，早期目标语音的时变谱功率方差按规范 N4 统一记为 **$\sigma^2_{k,\ell}$**（单频点推导省略 $k$ 时简记为 $\sigma_\ell^2$，释放 $\lambda$ 专供波长）。`nara_wpe`、进阶深度手册及部分早期 WPE 文献与插图（如图 23、图 99、图 100）将该时变功率谱方差记作 $\lambda_{k,\ell}$（单频简记 $\lambda_\ell$ 或 $\lambda$），两者定义与数值完全等价，仅符号记法不同。

| 记号或术语 | 本章含义 |
|---|---|
| $X[k,\ell],E[k,\ell]$ | 麦克风观测复谱与去拖尾残差复谱（早期语音估计） |
| $k,\ell,\tau$ | 离散频点索引、STFT 帧索引、预测滞后帧索引（$\tau=\Delta,\dots,\Delta+K-1$） |
| $\Delta,K$ | 保护延迟（帧数）与预测阶数（历史抽头帧数） |
| $\sigma^2_{k,\ell},\sigma^2_{\min}$ | 早期语音时变谱功率方差（规范 N4，单频简记 $\sigma_\ell^2$，等价于部分文献及 `nara_wpe` 中的 $\lambda_{k,\ell}$）与功率地板 |
| $G[k,\tau],\vec g,\mathbf G$ | 线性预测滤波器系数（单通道 $K\times 1$，多通道 $MK\times M$） |
| $\mathbf R,\vec r,\mathbf P,\vec q_\ell$ | 逆方差加权自相关、互相关统计量与 $D=MK$ 维滞后优先历史向量 |
| $\alpha,\mathbf\Psi_\ell,\varepsilon,\alpha_{\mathrm{dl}}$ | 在线遗忘因子、RLS 逆相关阵、绝对加载与相对加载比例（规范 N6） |

从第 6 章切换到本章时只需记住三处区分：本章 $X[k,\ell]$ 为无参考含混响观测、时变方差记 $\sigma^2_{k,\ell}$、RLS 逆阵记 $\mathbf\Psi_\ell$；`nara_wpe`、进阶深度手册及图 23/99/100 沿用文献帧号 $t$ 与方差 $\lambda_{k,\ell}$（简记 $\lambda_\ell$ 或 $\lambda$），与正文 $\ell,\sigma^2_{k,\ell}$ 一一对应。

#### 四条去混响路线与选型对照

| 技术路线 | 代表方法 | 核心机理与工程定位 | 主要失效边界 |
|---|---|---|---|
| 延迟线性预测 | 离线 / 在线 WPE、WPD | 复数 STFT 域跨帧相干减尾音；远场 ASR 首选前置 | 短口令统计不足、强加性噪声或 $K$ 过大 |
| 空间波束形成 | MVDR、GEV（[第 5 章](05_beamforming.md)） | 空间方向性压弥散反射；常接在 WPE 之后 | 强混响模糊直达线索、通道数少 |
| 神经与生成去混响 | DNN-WPE、TF-GridNet、StoRM、Stream.FM | 语料先验估方差、判别复谱回归或扩散/流匹配再生（见 §7.6） | 逐麦非线性坏相位；纯生成需防低 DRR 幻觉 |
| 精确逆与统计谱减 | MINT/P-MINT、子带卡尔曼、Habets 谱减 | 互质逆滤波、状态空间联合降噪或 $O(F)$ 指数功率减（见 §7.6） | 人头微动失配、公共零点爆底噪或音乐噪 |

REVERB 2014 挑战赛（[Kinoshita 等，2016](https://doi.org/10.1186/s13634-016-0306-6)）表明，多通道去混响串联空间波束是降低远场 WER 的主力框架；跨论文对比时须先对齐通道数、前瞻延迟与后端识别器。

#### 保护间隔 $\Delta$ 的大白话直觉与延迟预测模型

先用一句大白话把 **WPE 的第一道核心门槛——保护间隔 $\Delta$** 讲透：**你拉长音念一声“啊——”时，声带每几毫秒重复一次几乎相同的振动，相邻 $8\ \mathrm{ms}$ 的两帧频谱长得几乎一模一样。如果你把保护间隔设成 $\Delta=1$，预测器就会拿上一帧的“啊”去减当前帧的“啊”，把你刚出口的直达元音当成回声一并吞掉，声音瞬间发干发瘪！** 只有跳过紧邻当前帧的 $\Delta-1$ 帧（通常约 $24$～$32\ \mathrm{ms}$，避开元音短时自相关区并保住有益早期反射），只拿更久远的历史去预测当前帧，才能精准剥离晚期拖尾。

固定单个频点 $k$ 并省略下标 $k$，单通道延迟线性预测模型写为：

$$\begin{aligned}
X[\ell]&=E[\ell]+\hat r[\ell],\\
\hat r[\ell]&=\sum_{\tau=\Delta}^{\Delta+K-1}
G^*[\tau]\,X[\ell-\tau].
\end{aligned}\tag{7-1}$$

式(7-1)中，$X[\ell]$ 为含混响观测复谱，$E[\ell]=X[\ell]-\hat r[\ell]$ 为早期语音估计，$G[\tau]$ 为第 $\tau$ 个滞后抽头的复预测系数。对系数取共轭 $G^*[\tau]$ 是为了写成向量内积 $\vec g^H\vec x_\ell$，与第 5 章波束形成 $\vec w^H\vec x$ 保持统一求导习惯。

初学者常问：**过去帧 $X[\ell-\tau]$ 自己也带混响，拿它去减当前帧会不会算重？** 用理想指数回声来看：设每推进一帧幅度按 $|a|<1$ 衰减，观测满足 $X[\ell]=s[\ell]+aX[\ell-1]$；把递推往回展开 $\Delta$ 步得

$$X[\ell]=s[\ell]+a s[\ell-1]+\dots+a^{\Delta-1}s[\ell-\Delta+1]+a^\Delta X[\ell-\Delta].$$

可见 $\Delta$ 帧之前的整条无限长晚期拖尾，早已完整打包在单个历史帧 $X[\ell-\Delta]$ 里——减去 $a^\Delta X[\ell-\Delta]$ 就能一次剥净全部晚期拖尾，同时原样保住直达声和前 $\Delta-1$ 帧早期反射，不会算重。

同时要区分一个关键因果界限：虽然式(7-1)只读过去帧 $X[\ell-\tau]$，但**离线批处理 WPE 并非因果算法**，因为它在解滤波器系数与方差时汇总了整段录音（含未来帧）的统计量；只有把统计与更新全部改成逐帧递推（§7.4），才具备真正因果性。

为什么建筑声学与语音识别通常将早晚反射的分界划在约 $50\ \mathrm{ms}$？一方面源于**哈斯优先效应**（$30$～$50\ \mathrm{ms}$ 内的早期反射与直达声融合、增强响度）；另一方面可由清晰度指标 $C_{50}$ 与施罗德扩散场下的**调制传递函数（MTF）**量化。日常说话每秒约 $4$ 个音节（调制频率 $f_{\mathrm{mod}}\approx 4\ \mathrm{Hz}$），能量衰减率 $\gamma=6\ln 10/T_{60}\approx 13.82/T_{60}$ 下无噪 MTF 为（[延迟线性预测说明 §3](https://ntt-review.jp/archive/ntttechnical.php?contents=ntr201107ra3.html)）：

$$\begin{aligned}
C_{50}&=10\log_{10}\frac{\int_0^{0.05}h^2(t)\,\mathrm{d}t}
  {\int_{0.05}^{\infty}h^2(t)\,\mathrm{d}t}\quad(\mathrm{dB}),\\
m(f_{\mathrm{mod}})
&=\left[1+\left(\frac{2\pi f_{\mathrm{mod}}T_{60}}
  {6\ln 10}\right)^2\right]^{-1/2}.
\end{aligned}\tag{7-2}$$

代入 $f_{\mathrm{mod}}=4\ \mathrm{Hz}$：在 $T_{60}=0.6\ \mathrm{s}$ 的会议室里，$m(4\ \mathrm{Hz})\approx 0.68$；到 $T_{60}=1.5\ \mathrm{s}$ 的大厅里，它骤降至约 $0.34$，音节起伏被压扁一半以上，语音识别特征随之模糊。

#### 算例 7-1：单步延迟预测与共轭手算（$K=2,\ \Delta=2$）

设 $K=2,\ \Delta=2$（读 $\ell-2,\ell-3$、跳过保护帧 $\ell-1$）：历史观测 $X[\ell-2]=0.8+0.1\mathrm{j}$、$X[\ell-3]=0.5-0.2\mathrm{j}$；系数 $G[2]=0.5+0.1\mathrm{j}$、$G[3]=0.3-0.05\mathrm{j}$；当前观测 $X[\ell]=0.9+0.4\mathrm{j}$。先取共轭 $G^*[2]=0.5-0.1\mathrm{j}$、$G^*[3]=0.3+0.05\mathrm{j}$ 代入式(7-1)：

$$\begin{aligned}
\hat r[\ell]&=(0.5-0.1\mathrm{j})(0.8+0.1\mathrm{j})+(0.3+0.05\mathrm{j})(0.5-0.2\mathrm{j})\\
&=(0.41-0.03\mathrm{j})+(0.16-0.035\mathrm{j})=0.57-0.065\mathrm{j},\\
E[\ell]&=X[\ell]-\hat r[\ell]=0.33+0.465\mathrm{j}.
\end{aligned}$$

单帧幅度从 $0.985$ 降至 $0.570$（降 $4.75\ \mathrm{dB}$）。若把 $\Delta$ 放宽到 $3$，未知数维数不变，仅将历史窗向过去平移一帧到 $\ell-3,\ell-4$；漏写共轭会直接翻转虚部符号导致算错（见[E07-02](#e07-02)）。

![图23：WPE 的帧索引与分析窗支撑区间](../figures/fig23_wpe_frames.png)

图 23（横轴 $t$ 对应正文 $\ell$）对比离散帧号与时域分析窗：(a) 显示 $\Delta=3,K=5$ 跳过两帧保护区、读取 $\ell-3$ 至 $\ell-7$；(b) 提醒在 $32\ \mathrm{ms}$ 窗、$8\ \mathrm{ms}$ 帧移下，$\Delta=3$ 仍有 $8\ \mathrm{ms}$ 时域采样重叠，帧起点间隔不等于无重叠隔离带。

<a name="sec-7-2"></a>

### 7.2 离线 WPE：逆方差权重直觉与交替迭代推导

#### 先破第二道门槛：为什么必须乘逆方差权重 $1/\sigma^2_{k,\ell}$？

理解了保护延迟 $\Delta$，就来到 WPE 的第二道核心门槛：**为什么不能用普通最小二乘（OLS）直接拟合混响滤波器，而非要给每一帧乘上逆方差权重 $1/\sigma^2_{k,\ell}$？**

先看一场**2 帧拔河口算（算例 7-2）**。假设真实房间衰减系数为 $g_{\mathrm{true}}=0.5$，在两帧里送进预测器的历史观测完全相同，均为 $u_1=u_2=1.0$（对应房间拖尾真值 $g_{\mathrm{true}} u = 0.5$）：

- **帧 1（音节后的纯净静音拖尾）**：说话人刚好停顿，直达语音 $s_1=0.0$，麦克风只录到纯净混响尾 $X_1=0.5$；该帧语音很安静，方差极小，取 $\sigma_1^2=0.01$。
- **帧 2（突然爆发的重读强元音）**：说话人喊出响亮元音，直达语音 $s_2=9.5$，叠加上 $0.5$ 的拖尾，麦克风总观测冲高到 $X_2=10.0$；该帧能量爆发，方差极大，取 $\sigma_2^2=100$。

现在让**不加权 OLS** 和 **WPE 逆方差加权** 同台估计房间系数 $\hat g$：

1. **不加权 OLS（两帧平权 $w_1=w_2=1$）**：强元音像一头大象直接压垮了天平——

    $$\hat g_{\mathrm{OLS}}
    =\frac{u_1 X_1 + u_2 X_2}{u_1^2 + u_2^2}
    =\frac{1\times 0.5 + 1\times 10.0}{1^2 + 1^2}
    =\frac{10.5}{2}=\mathbf{5.25}.$$

    真实房间系数只有 $0.5$，OLS 却狂偏 **$10.5$ 倍**爆估成 $5.25$。用它去减当前帧，帧 2 原本 $9.5$ 的元音被斩成 $10.0 - 5.25 = 4.75$（误差达 $4.75$），帧 1 的静音拖尾也被过减成 $-4.75$ 的巨大假回声。

2. **WPE 逆方差加权（权重 $w_\ell = 1/\sigma_\ell^2$）**：静音拖尾帧获得 $w_1 = 1/0.01 = 100$ 的高话语权，强元音被压成 $w_2 = 1/100 = 0.01$，**权重翻转 $10\,000$ 倍**——

    $$\hat g_{\mathrm{WPE}}
    =\frac{w_1 u_1 X_1 + w_2 u_2 X_2}{w_1 u_1^2 + w_2 u_2^2}
    =\frac{100\times 0.5 + 0.01\times 10.0}{100 + 0.01}
    =\frac{50.10}{100.01}\approx\mathbf{0.5009}.$$

    仅此一步，估计值就被锁死在 **`0.5009`**（相对真值 $0.5000$ 误差仅 **$0.19\%$**）。减完后帧 2 强元音几乎毫发无损（$9.4991$），帧 1 尾音干净抹平（$-0.0009$）。

![图206：2 帧拔河：大象元音绑架 OLS vs WPE 逆方差翻盘天平](../figures/fig206_wpe_ols_vs_irls_seesaw.png)

对照图 206 的三幅面板，这一机理一目了然：图 206(a) 里等权 OLS 被强元音压垮，爆出 $\hat g=5.25$；图 206(b) 除以时变方差 $\sigma^2_{k,\ell}$ 后，把话语权交回纯净的静音拖尾帧，天平立刻翻盘；图 206(c) 的柱状实测对比定格了 $10\,000$ 倍权重翻转带来的差别。简言之：**逆方差权重 $1/\sigma^2_{k,\ell}$ 是一台自动“避强就弱”的听诊器——强元音来了就自动闭耳不学、防毁直达声；音节停顿拖尾露头时就立刻凑近倾听、精准锁定房间规律。**

#### 从概率模型到加权正规方程的完整推导

有了上面的直觉，下面固定单频点 $k$（省略下标 $k$），把“时不变房间滤波器 + 时变语音方差”的思想写成最大似然推导（[Nakatani 等，2010](https://doi.org/10.1109/TASL.2010.2052251)；[Kinoshita 等，2017](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.pdf)）。

先把第 $\ell$ 帧之前的连续 $K$ 个预测历史谱值排成列向量 $\vec x_\ell\in\mathbb{C}^{K\times 1}$，预测系数按相同滞后顺序排成 $\vec g\in\mathbb{C}^{K\times 1}$：

$$\begin{aligned}
\vec x_\ell&=\begin{bmatrix}
  X[\ell-\Delta]\\
  \vdots\\
  X[\ell-\Delta-K+1]
  \end{bmatrix},\qquad
\vec g=\begin{bmatrix}
  G[\Delta]\\
  \vdots\\
  G[\Delta+K-1]
  \end{bmatrix},\\
\hat r[\ell]&=\vec g^H\vec x_\ell,\qquad
E[\ell]=X[\ell]-\hat r[\ell].
\end{aligned}\tag{7-3}$$

设早期语音残差 $E[\ell]=a+\mathrm{j}b$ 的实虚部独立同分布于 $\mathcal N(0,\sigma_\ell^2/2)$，则总能量期望 $\mathbb{E}[|E[\ell]|^2]=\sigma_\ell^2$ 且伪协方差 $\mathbb{E}[E[\ell]^2]=0$，满足相位旋转不变的**圆对称复高斯分布**（见[第 0 章 §0.5](00_math-foundations.md#sec-0-5)）。两个实高斯密度相乘后，$\sqrt{2\pi(\sigma^2/2)}^2=\pi\sigma^2$，指数 $2(\sigma^2/2)$ 中的 $2$ 与 $1/2$ 约消，由此得：

$$p(E[\ell]\mid\sigma_\ell^2)=\frac{1}{\pi\sigma_\ell^2}
\exp\!\left(-\frac{|E[\ell]|^2}{\sigma_\ell^2}\right).
\tag{7-4}$$

直流与偶数长奈奎斯特频点为纯实数，其负对数似然恰为复数式的一半，不改极值点，故工程代码对全部单边频点统一复用同一套更新式。

记具备完整 $K$ 个历史抽头的有效帧索引集合为 $\mathcal V$。按条件概率链式法则连乘所有有效帧条件密度，得到条件似然函数：

$$L=\prod_{\ell\in\mathcal V}
\frac{\exp[-|E[\ell]|^2/\sigma_\ell^2]}{\pi\sigma_\ell^2}.
\tag{7-5}$$

这里有一处保护模型不塌缩的代数关键：**从观测 $X$ 映射到残差 $E$ 的雅可比行列式为何恒等于 $1$？** 以 $3$ 帧、$K=1,\Delta=1$ 为例，映射关系为 $E[1]=X[1]$、$E[2]=X[2]-g^*X[1]$、$E[3]=X[3]-g^*X[2]$。只要 $\Delta\ge 1$ 且当前帧系数钉死为 $1$，映射矩阵 $\mathbf J$ 恒为主对角元全为 $1$ 的下三角阵，行列式与实空间体积因子 $|\det\mathbf J|^2$ 恒为 $1$，天然封死零解；若违规取 $\Delta=0$ 且不补雅可比屏障，优化器只需取 $g_0^*=1$ 就会吃光直达语音。

对式(7-5)取负自然对数并略去常数项 $|\mathcal V|\ln\pi$，得到离线 WPE 联合代价函数：

$$\mathcal J(\vec g,\sigma^2)
=\sum_{\ell\in\mathcal V}\frac{|E[\ell]|^2}{\sigma_\ell^2}
+\sum_{\ell\in\mathcal V}\ln\sigma_\ell^2.
\tag{7-6}$$

式(7-6)中 $\vec g$ 与 $\sigma_\ell^2$ 通过除法耦合，采用**交替坐标最小化（IRLS）**分两步闭式求解：

**第一步：固定正方差 $\sigma_\ell^2>0$，求加权最小二乘滤波器 $\vec g$。** 此时 $\sum\ln\sigma_\ell^2$ 为常数，问题化为：

$$\begin{aligned}
J(\vec g)&=\sum_{\ell\in\mathcal V}
\frac{|X[\ell]-\vec g^H\vec x_\ell|^2}{\sigma_\ell^2},\\
\hat{\vec g}&=\arg\min_{\vec g}J(\vec g).
\end{aligned}\tag{7-7}$$

展开单帧残差模平方 $|X[\ell]-\vec g^H\vec x_\ell|^2=|X[\ell]|^2-X[\ell]\vec x_\ell^H\vec g-X^*[\ell]\vec g^H\vec x_\ell+\vec g^H\vec x_\ell\vec x_\ell^H\vec g$，除以 $\sigma_\ell^2$ 并对 $\ell\in\mathcal V$ 求和，整理为厄米二次型 $J(\vec g)=c-\vec r^H\vec g-\vec g^H\vec r+\vec g^H\mathbf R\vec g$。

调用[第 0 章 §0.4.1](00_math-foundations.md#sec-0-4-1) 的 Wirtinger 共轭求导法则，把 $\vec g$ 视为常量、仅对 $\vec g^*$ 求导。因为 $\frac{\partial}{\partial g^*}=\frac{1}{2}(\frac{\partial}{\partial u}+\mathrm{j}\frac{\partial}{\partial v})$ 的因子 $\frac{1}{2}$ 恰好约消实微分的系数 $2$，驻点条件写作：

$$\frac{\partial J}{\partial\vec g^*}=-\vec r+\mathbf R\vec g=\vec 0.$$

由此导出 $K\times K$ 复数加权正规方程与统计量：

$$\begin{aligned}
\mathbf R\vec g&=\vec r,\\
\mathbf R&=\sum_{\ell\in\mathcal V}
  \frac{\vec x_\ell\vec x_\ell^H}{\sigma_\ell^2},\qquad
\vec r=\sum_{\ell\in\mathcal V}
  \frac{\vec x_\ell X^*[\ell]}{\sigma_\ell^2}.
\end{aligned}\tag{7-8}$$

矩阵 $\mathbf R$ 厄米半正定；工程上为防静音或共线输入导致秩亏奇异，按规范 N6 施加相对对角加载 $\alpha_{\mathrm{dl}}\ge 0$。该项等价于最小化 $J(\vec g)+\varepsilon\|\vec g\|_2^2$（见[E07-03](#e07-03)、[E07-08](#e07-08)）：

$$\begin{aligned}
(\mathbf R+\varepsilon\mathbf I)\vec g&=\vec r,\\
\varepsilon&=\alpha_{\mathrm{dl}}\operatorname{tr}(\mathbf R)/K.
\end{aligned}\tag{7-9}$$

全零频点满足 $\operatorname{tr}(\mathbf R)=0$，直接旁路输出零谱；正定时用 Cholesky 分解求解。

**第二步：固定滤波器 $\vec g$，逐帧更新时变方差 $\sigma_\ell^2$。** 记单帧残差能量 $a_\ell=|E[\ell]|^2\ge 0$，各帧彻底解耦，只需最小化 $f(\sigma^2)=a_\ell/\sigma^2+\ln\sigma^2$。求导 $f'(\sigma^2)=(\sigma^2-a_\ell)/(\sigma^2)^2=0$ 得唯一极小点 $\hat\sigma_\ell^2=a_\ell$。当 $a_\ell=0$ 时 $\ln\sigma^2\to-\infty$ 且 $1/\sigma^2$ 除零溢出，因此施加正数功率地板 $\sigma_{\min}^2>0$：

$$\begin{aligned}
\hat\sigma_\ell^2&=a_\ell\quad(a_\ell>0),\\
\hat\sigma_{\mathrm{floor}}^2[\ell]
&=\max\{a_\ell,\ \sigma_{\min}^2\}.
\end{aligned}\tag{7-10}$$

从更一般的稀疏先验视角（[Jukić 等，*IEEE/ACM TASLP*，2015](https://doi.org/10.1109/TASLP.2015.2438549)），最小化 $\sum_\ell |E[\ell]|^p$ 对应的 IRLS 权重为 $(|E[\ell]|^2+\sigma_{\min}^2)^{p/2-1}$：$p=2$ 退化为等权 OLS，随着 $p\to 0$ 稀疏罚项平滑收敛到对数能量 $\ln|E|^2$，权重指数恰落到 $-1$，即标准 WPE 的 $1/\sigma_\ell^2$。固定有效帧集合、无加载无平滑时，两步交替对应坐标最小化、目标函数单调不增；若加了加载或跨帧方差平滑，诊断时需说明目标已随之改变（见[练习 E07-09](#e07-09)）。

##### 离线 WPE 交替迭代（IRLS）框图与跨帧方差平滑

单帧功率 $|E[\ell]|^2$ 的样本自由度极低（单麦仅 $2$ 个实自由度），直接取倒数容易让噪声起伏带偏加权矩阵。离线工程实现（如 `nara_wpe` 的 `psd_context` 参数）通常对当前帧前后各 $B_c$ 帧做**居中滑动平均**再施加相对功率地板 $\sigma_{\min}^2$：

$$\bar\sigma^2[k,\ell]=\max\!\left\{\frac{1}{2B_c+1}\sum_{b=-B_c}^{B_c}\frac{1}{M}\sum_{m=1}^{M}\bigl|E_m[k,\ell+b]\bigr|^2,\;\sigma_{\min}^2\right\}.$$

离线 WPE 交替更新的完整数据流与防炸约束归纳如下（单通道与多通道统一适用）：

```text
+--------------------+     +---------------------------+
| 混响复谱 X (F,M,T) |---->| 构造滞后张量 Q (F,MK,T_v) |
| complex128 双精度  |     | 跳过 Δ-1 帧保护区         |
+---------+----------+     +-------------+-------------+
          | 初始化 E = X                 |
          v                              v
+---------+----------+     +-------------+-------------+
| 方差步 (E-step):   |     | 滤波步 (M-step): 逐频求解 |
| 跨麦均值+居中平滑  |---->| R = (Q/σ^2) Q^H (MK x MK) |
| + 地板 -> σ^2(F,Tv)|     | P = (Q/σ^2) X^H (MK x M)  |
+---------+----------+     | (R+εI)G = P -> E = X-G^HQ |
          ^                +-------------+-------------+
          |     迭代 3~5 轮收敛          |
          +------------------------------+
                                         v
                           +-------------+-------------+
                           | 逆变换 iSTFT -> 保相位波形 |
                           +---------------------------+
```

实际部署须牢记两条数值防线：一是**自由度守恒**，多麦下令预测总跨度 $(\Delta+K)H\approx 0.3$～$0.5\,T_{60}$ 且 $MK \ll T_v$，防止短句过拟合；二是**双精度求逆**，由于相邻历史帧高度相关，$\mathbf R$ 的条件数常达 $10^7$～$10^{10}$，建议统一在 `complex128` 下组装与求解，避免单精度 `complex64` 触发数值塌陷。

#### 10 行即贴即跑 IRLS 微代码与微玩具故障注入

把刚才算例 7-2 的 2 帧拔河写成 10 行纯 NumPy 代码，立刻亲眼验证 OLS 与 IRLS 的巨大差距：

```python
import numpy as np

u = np.array([1.0, 1.0])              # 两帧相同的延迟历史输入
y = np.array([0.5, 10.0])             # 帧 1 纯拖尾 0.5；帧 2 强元音 9.5 + 拖尾 0.5
g_ols = (u @ y) / (u @ u)             # 等权 OLS -> 5.25（狂偏 10.5 倍！）
sigma2 = y**2                         # 首轮用观测能量初始化方差 [0.25, 100.0]
for _ in range(5):
    w = 1.0 / np.maximum(sigma2, 1e-6)
    g_wpe = np.sum(w * u * y) / np.sum(w * u * u)
    sigma2 = (y - g_wpe * u) ** 2     # 5 轮 IRLS 收敛至 0.5000，元音 9.5 毫发无损！
print(f"OLS={g_ols:.4f} | WPE(IRLS)={g_wpe:.4f}")
```

想进一步在终端注入**“关掉逆方差加权”**、**“保护延迟缩成 $\Delta=1$”**两种经典故障，并在真实会议室录音上实测尾音压制与元音保留，直接运行仓内[微玩具 toy08（WPE 逆方差与保护延迟）](../micro_toys/toy08_wpe_irls_guard.py)：

```bash
.venv/bin/python micro_toys/toy08_wpe_irls_guard.py --verify            # 正常基线：IRLS 锁死 0.50，Delta=4 保住元音
.venv/bin/python micro_toys/toy08_wpe_irls_guard.py --break no_weighting # 故障 1：无权重 OLS 爆估 5.25，毁灭直达元音
.venv/bin/python micro_toys/toy08_wpe_irls_guard.py --break delta1       # 故障 2：Delta=1 过小，平稳元音能量塌陷
.venv/bin/python micro_toys/toy08_wpe_irls_guard.py --mode real          # 真实混响语音实跑：对比尾音压制与活跃元音保留
```

#### 图 20：单通道离线 WPE 语谱图对比与双指标检验

<a id="fig-20"></a>![图20：单通道 WPE 去混响语谱图对比](../figures/fig20_wpe.png)

图 20 展示 $16\ \mathrm{kHz}$、$1.4\ \mathrm{s}$ 合成谐波音节在 $T_{60}=0.6\ \mathrm{s}$、$\mathrm{DRR}=6\ \mathrm{dB}$ 混响下的单通道离线 WPE 效果（$512$ 点窗、$128$ 点帧移、$\Delta=6,K=10$、迭代 $3$ 次、居中 $5$ 帧方差平滑）。对照两对红色虚线框可见：混响输入（b）的静音缝隙被横向亮雾填满、句末拉出长尾；WPE 输出（c）重现清晰暗带、显著压低句末拖尾。

工程评测应将**停顿区拖尾压制**与**有声段保真度**拆成两项独立指标。按干净参考逐帧能量划定有声帧集合 $\mathcal A$（不低于峰值 $10\%$）与安静帧集合 $\mathcal Q$（不高于峰值 $1\%$），定义静音区能量占比 $L_Q(Y)$：

$$\begin{aligned}
Q(Y)&=\sum_{k,\ell\in\mathcal Q}|Y[k,\ell]|^2,\qquad
T(Y)=\sum_{k,\ell}|Y[k,\ell]|^2,\\
L_Q(Y)&=10\log_{10}\frac{Q(Y)}{T(Y)}.
\end{aligned}\tag{7-11}$$

再把有声段 $\mathcal A$ 的待评复谱与干净参考拉直成列向量 $\vec y,\vec s$，用单全局复标量对齐后定义归一化均方误差（NMSE）：

$$\begin{aligned}
a&=\frac{\vec y^H\vec s}{\vec y^H\vec y},\qquad
\mathrm{NMSE}=\frac{\|a\vec y-\vec s\|_2^2}{\|\vec s\|_2^2},\\
L_{\mathrm{NMSE}}&=10\log_{10}\mathrm{NMSE}.
\end{aligned}\tag{7-12}$$

图 20 实测中，$L_Q$ 从 $-17.56\ \mathrm{dB}$ 改善至 $-20.13\ \mathrm{dB}$（静音绝对能量降 $4.60\ \mathrm{dB}$）；而高度周期性的纯合成谐波有声段 $L_{\mathrm{NMSE}}$ 由 $-8.67\ \mathrm{dB}$ 略升至 $-7.70\ \mathrm{dB}$。这正是单通道纯谐波预测的能力上限——对照 §7.1 真实会议室对照可见，引入 4 麦空间自由度后，SI-SDR 净增立刻从单麦 `+1.14 dB` 跃升至 **`+4.47 dB`**。下一节展开多通道 MIMO-WPE。

<a name="sec-7-3"></a>

### 7.3 多通道 WPE（MIMO-WPE）

#### 多通道空时抽头堆叠与矩阵正规方程

单支麦克风在房间驻波深谷处容易丢失历史线索；多支麦克风从不同空间位置同步采样同一声场，彼此补位，显著拓宽预测自由度。**多输入多输出 WPE（MIMO-WPE / MCLP，[Yoshioka 与 Nakatani，2012](https://doi.org/10.1109/TASL.2012.2210879)）**在预测第 $m$ 麦当前帧时，同时组合**全部 $M$ 支麦**过去 $K$ 个滞后帧的历史观测。

![图207：MCLP 多通道延迟线性预测：空时抽头堆叠与保护间隔积木图](../figures/fig207_wpe_mclp_stacking.png)

对照图 207 的积木拼装视图即可理清高维矩阵结构（图 207(a) 中将预测抽头窗口长度标为 $L$ 帧，对应正文记号 $K$）：

- **图 207(a)（空时抽头布局）**：频点 $k$ 上，左方是过去 $K$ 帧全部 $M$ 支麦的历史块，中间空出保护间隔 $\Delta$，右侧是当前帧 $\ell$ 的 $M$ 路观测；
- **图 207(b)（积木堆叠与线性减法）**：把左方历史块按滞后帧拉直成一根长 $D=MK$ 的空时超向量，乘上 $M\times MK$ 滤波器矩阵 $\mathbf G_k^H$ 得到晚期混响估计，再从当前观测减去——**全过程保持纯线性复数运算，完整保留跨麦空间相位，输出可直接送进下游波束形成器**。

固定频点 $k$（省略下标 $k$），约定 $G_{m',m}[\tau]$ 的首位 $m'$ 为历史输入通道、次位 $m$ 为输出通道，多通道延迟预测写为：

$$\begin{aligned}
b_{m,\tau}[\ell]&=\sum_{m'=1}^M G^*_{m',m}[\tau]\,X_{m'}[\ell-\tau],\\
\hat r_m[\ell]&=\sum_{\tau=\Delta}^{\Delta+K-1} b_{m,\tau}[\ell],\qquad
X_m[\ell]=E_m[\ell]+\hat r_m[\ell].
\end{aligned}\tag{7-13}$$

本书统一按**滞后帧优先（lag-major）**把过去 $K$ 帧的 $M$ 维观测向量 $\vec X_{\ell-\tau}\in\mathbb{C}^{M\times 1}$ 纵向堆叠成 $D=MK$ 维历史列向量 $\vec q_\ell$，联立全部 $M$ 个输出通道的滤波器矩阵 $\mathbf G\in\mathbb{C}^{D\times M}$：

$$\begin{aligned}
\vec q_\ell&=\begin{bmatrix}
  \vec X_{\ell-\Delta}\\
  \vdots\\
  \vec X_{\ell-\Delta-K+1}
  \end{bmatrix},\qquad
\mathbf R=\sum_{\ell\in\mathcal V}\frac{\vec q_\ell\vec q_\ell^H}{\sigma_\ell^2},\\
\mathbf P&=\sum_{\ell\in\mathcal V}\frac{\vec q_\ell\vec X_\ell^H}{\sigma_\ell^2},\qquad
\mathbf R\mathbf G=\mathbf P,\qquad
\vec E_\ell=\vec X_\ell-\mathbf G^H\vec q_\ell.
\end{aligned}\tag{7-14}$$

展开最简双麦单抽头（$M=2,K=1$）即可看清跨通道联动：

$$\mathbf G^H\vec q_\ell
=\begin{bmatrix}G_{11}^*&G_{21}^*\\G_{12}^*&G_{22}^*\end{bmatrix}
\begin{bmatrix}X_1[\ell-\Delta]\\X_2[\ell-\Delta]\end{bmatrix}
=\begin{bmatrix}
G_{11}^*X_1[\ell-\Delta]+G_{21}^*X_2[\ell-\Delta]\\
G_{12}^*X_1[\ell-\Delta]+G_{22}^*X_2[\ell-\Delta]
\end{bmatrix}.$$

全部 $M$ 个输出通道共享同一张左端矩阵 $\mathbf R\in\mathbb{C}^{MK\times MK}$，因此每个频点只需对 $\mathbf R$ 做**一次** Cholesky 分解就能同时解齐全部 $M$ 列（复数手算见[E07-08](#e07-08)，展平顺序置换检验见[E07-10](#e07-10)）。

#### 直接设计矩阵求解：避免条件数平方

构造正规矩阵 $\mathbf R=\mathbf A^H\mathbf A$ 会把矩阵条件数平方，即 $\kappa_2(\mathbf A^H\mathbf A)=\kappa_2(\mathbf A)^2$（见[第 0 章 §0.3.3](00_math-foundations.md#sec-0-3-3)与[急救卡 M-03](../deep-dives/math-toolbox.md#card-m03)）。当多麦历史高度共线、原矩阵条件数达 $10^9$ 量级时，平方后的 $10^{18}$ 会被双精度浮点舍入吞噬。

将预测残差取共轭转置得行形式 $\vec E_\ell^H=\vec X_\ell^H-\vec q_\ell^H\mathbf G$，按权重 $w_\ell=1/\sigma_\ell^2$ 构造加权设计矩阵 $\mathbf A\in\mathbb{C}^{T_v\times D}$（第 $\ell$ 行为 $\sqrt{w_\ell}\vec q_\ell^H$）与目标矩阵 $\mathbf B\in\mathbb{C}^{T_v\times M}$（第 $\ell$ 行为 $\sqrt{w_\ell}\vec X_\ell^H$），增广对角加载后构成直接最小二乘问题（精确算术下与式(7-14)带加载解完全等价，QR/SVD 分解彻底绕开条件数平方，见[练习 E07-15](#e07-15)）：

$$\begin{aligned}
\mathbf A_\varepsilon&=\begin{bmatrix}
  \mathbf A\\
  \sqrt\varepsilon\,\mathbf I_D
  \end{bmatrix},\qquad
\mathbf B_\varepsilon=\begin{bmatrix}
  \mathbf B\\
  \mathbf 0
  \end{bmatrix},\qquad
\varepsilon=\alpha_{\mathrm{dl}}\|\mathbf A\|_F^2/D,\\
\hat{\mathbf G}&=\arg\min_{\mathbf G}\|\mathbf A_\varepsilon\mathbf G-\mathbf B_\varepsilon\|_F^2.
\end{aligned}\tag{7-15}$$

对读代码时留意张量轴序：正文公式统一写作 $X_m[k,\ell]$，而仓内代码与 `nara_wpe` 为沿频点并行求解，多通道复谱数组统一排布为 `(F, M, T)`。

#### 共享功率方差模型与空间协方差消去

为什么 $M$ 路输出可以共用一个标量权重 $\sigma_\ell^2$？因为紧凑阵列上同一说话人的短时能量起伏在各麦高度同步，将残差建模为球形复高斯 $\vec E_\ell\sim\mathcal{CN}(\vec 0,\sigma_\ell^2\mathbf I_M)$ 时，由 $\det(\sigma_\ell^2\mathbf I_M)=(\sigma_\ell^2)^M$ 与 $A_\ell=\|\vec E_\ell\|_2^2$ 得单帧负对数似然及极值（见[练习 E07-06](#e07-06)）：

$$\begin{aligned}
\ell_\ell(\sigma^2)&=M\ln\sigma^2+A_\ell/\sigma^2,\qquad
\ell_\ell'(\sigma^2)=M/\sigma^2-A_\ell/(\sigma^2)^2,\\
\hat\sigma_\ell^2&=A_\ell/M=\frac{1}{M}\sum_{m=1}^M|E_m[\ell]|^2\quad(A_\ell>0).
\end{aligned}\tag{7-16}$$

<a id="fig-99"></a>![图99：离线 WPE 交替迭代（IRLS）与时变方差加权机理](../figures/fig99_wpe_irls_variance.png)

结合图 99 可以看清两步闭环（图中 $t,f,\lambda$ 对应正文 $\ell,k,\sigma^2$）：步骤 1 固定方差解加权最小二乘滤波器 $\mathbf G$；步骤 2 按式(7-16)用多麦残差均值刷新方差 $\sigma_\ell^2$ 并钳位地板 $\sigma_{\min}^2$。图 99(b) 展示了语音包络与逆方差权重 $1/\sigma^2$ 的互补关系——强音节波峰压低权重防损伤，衰减拖尾段抬高权重抓紧学习。

若放宽球形假设、允许早期直达声具有跨帧时不变的正定空间协方差 $\mathbf C$，即 $\vec E_\ell\sim\mathcal{CN}(\vec 0,\sigma_\ell^2\mathbf C)$，展开负对数似然并利用矩阵迹循环移位与 Wirtinger 求导（[附录 C 式(18-8)](18_appendix-advanced-math.md#sec-18-4-1)），可得（[Drude 等，2018，§4](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf)）：

$$\begin{aligned}
\mathbf 0&=(\mathbf R\mathbf G-\mathbf P)\mathbf C^{-1}
\;\Longrightarrow\; \mathbf R\mathbf G=\mathbf P,\\
\hat\sigma_\ell^2&=\frac{\vec E_\ell^H\mathbf C^{-1}\vec E_\ell}{M}.
\end{aligned}\tag{7-17}$$

可见**在固定当轮方差 $\sigma_\ell^2$ 时，$\mathbf C^{-1}$ 可被右乘精确消去**，不改变当轮滤波器 $\mathbf G$ 的闭式解；但 $\mathbf C$ 会经由白化能量更新下一轮的 $\hat\sigma_\ell^2$。若某麦硬件增益异常偏大，球形均值会被该通道主导，需先做好通道增益校准。

##### MIMO-WPE 完整可执行伪代码（含居中平滑与双精度防护）

下面给出可直接落地的离线多通道 MIMO-WPE 纯 NumPy 参考实现，显式包含滞后优先堆叠、居中 `psd_context` 方差平滑、逐频相对地板、厄米强制对称与相对对角加载：

```python
import numpy as np

def mimo_wpe_offline(X_stft, taps=10, delay=3, iterations=3, psd_context=2,
                     floor_rel=1e-10, alpha_dl=1e-6):
    """X_stft: (F, M, T) -> 保相位多通道去混响复谱 (F, M, T)。"""
    F, M, T = X_stft.shape
    X = X_stft.astype(np.complex128, copy=True)
    start = delay + taps - 1
    if T <= start + 2:
        return X
    T_v, MK = T - start, M * taps
    Q = np.zeros((F, MK, T_v), dtype=np.complex128)
    for k_tap in range(taps):
        t0 = start - delay - k_tap
        Q[:, k_tap * M : (k_tap + 1) * M, :] = X[:, :, t0 : t0 + T_v]

    X_cur = X[:, :, start:]
    E = X_cur.copy()
    I_MK = np.eye(MK, dtype=np.complex128)
    for _ in range(iterations):
        pow_ft = np.mean(np.abs(E) ** 2, axis=1)           # (F, T_v)
        if psd_context > 0:
            win = np.ones(2 * psd_context + 1) / (2 * psd_context + 1)
            pow_ft = np.apply_along_axis(np.convolve, -1, pow_ft, win, mode="same")
        f_floor = np.maximum(np.max(pow_ft, axis=1, keepdims=True) * floor_rel, 1e-18)
        inv_var = 1.0 / np.maximum(pow_ft, f_floor)
        for f in range(F):
            Q_f = Q[f]
            Q_w = Q_f * inv_var[f][None, :]
            R_f = Q_w @ Q_f.conj().T
            P_f = Q_w @ X_cur[f].conj().T
            R_f = 0.5 * (R_f + R_f.conj().T)
            tr_r = max(float(np.real(np.trace(R_f))), 1e-12)
            G_f = np.linalg.solve(R_f + (alpha_dl * tr_r / MK) * I_MK, P_f)
            E[f] = X_cur[f] - G_f.conj().T @ Q_f
    X[:, :, start:] = E
    return X
```

#### 有效帧数、算力规模与系统配合

记有效回归帧数 $T_v=\max(0,T-\Delta-K+1)$、堆叠维数 $D=MK$。单频点单轮复杂度中，累加 $\mathbf R$ 为 $O(T_v D^2)$（长录音主导）、累加 $\mathbf P$ 为 $O(T_v DM)$、Cholesky 分解为 $O(D^3)$（随 $MK$ 立方飙升）、回代为 $O(D^2 M)$。

以 $M=8,K=10\ (D=80)$、$F=257$ 频点、`complex128` 核算，全频驻留 $\mathbf R$ 需约 $25.10\ \mathrm{MiB}$；升至 $M=16$ 时内存涨 $4\times$、$O(D^3)$ 涨 $8\times$（分频带瘦身账本见 §7.8）。系统集成中，MIMO-WPE 削弱拖尾后接掩码 MVDR/GEV 即可大幅提升强混响 ASR 精度（[Drude 等，2018](https://www.isca-archive.org/interspeech_2018/drude18_interspeech.html)）。

<a name="sec-7-4"></a>

### 7.4 在线 WPE 的因果更新

#### 块在线与逐帧因果

离线批处理须收齐整句话才能迭代，实时通话与流式 ASR 需改用**滑动块在线**或**逐帧递推**更新（[Caroselli 等，2017](https://doi.org/10.21437/Interspeech.2017-1791)；[Kinoshita 等，2017](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.html)）。阅读“online”论文时需核实是否暗含块长等待或未来几帧上下文前瞻。流式部署遇音频丢帧时，应保持物理帧号不压缩、缺口帧旁路输出并冻结统计累加，待环形缓冲重新凑齐完整历史后再恢复预测。

#### 递推统计、先验输出与三帧手算

引入指数遗忘因子 $\alpha\in(0,1)$，其有效记忆窗长约为 $T_{\mathrm{eff}}\approx 1/(1-\alpha)$ 帧。在 $8\ \mathrm{ms}$ 帧移下，$\alpha=0.99$ 约记 $0.8\ \mathrm{s}$，$\alpha=0.995$ 约记 $1.6\ \mathrm{s}$。固定频点上的因果统计递推为（批量等价性见[E07-11](#e07-11)）：

$$\begin{aligned}
\mathbf R_\ell&=\alpha\mathbf R_{\ell-1}
  +\frac{\vec q_\ell\vec q_\ell^H}{\sigma_\ell^2},\qquad
\vec r_\ell=\alpha\vec r_{\ell-1}
  +\frac{\vec q_\ell X_\ell^*}{\sigma_\ell^2},\\
(\mathbf R_\ell+\varepsilon\mathbf I)\vec g_\ell&=\vec r_\ell.
\end{aligned}\tag{7-18}$$

为杜绝用刚拟合的当帧系数去消当帧自身的数据泄漏，因果流式严格遵循**“先用旧系数吐出先验输出，再吸收当前帧更新统计”**：

$$E_\ell^{\mathrm{prior}}=X_\ell-\vec g_{\ell-1}^H\vec q_\ell.
\tag{7-19}$$

多通道情形写作 $\vec E_\ell^{\mathrm{prior}}=\vec X_\ell-\mathbf G_{\ell-1}^H\vec q_\ell$，当前因果方差取 $\sigma_\ell^2=\max\{\frac{1}{M}\|\vec E_\ell^{\mathrm{prior}}\|_2^2,\ \sigma_{\min}^2\}$（可先做因果一阶指数平滑再钳位地板）。

**三帧因果手算**：取单频点 $K=1,\Delta=3$、六帧实数观测 $X_{0:5}=[1,2,1,0.8,1.6,1.0]$，有效帧 $\ell=3,4,5$ 配对 $(q_\ell,X_\ell)$ 为 $(1,0.8),(2,1.6),(1,1.0)$；设 $\alpha=0.5,\sigma_\ell^2=1,\varepsilon=0$、零初值 $R_2=r_2=0$：

1. $\ell=3$：尚无旧系数，先旁路输出 $E_3^{\mathrm{prior}}=0.8$；再更新 $R_3=1,\ r_3=0.8\Rightarrow g_3=0.8$。
2. $\ell=4$：先用 $g_3=0.8$ 输出 $E_4^{\mathrm{prior}}=1.6-0.8\times 2=0$；再更新 $R_4=4.5,\ r_4=3.6\Rightarrow g_4=0.8$。
3. $\ell=5$：先用 $g_4=0.8$ 输出 $E_5^{\mathrm{prior}}=1.0-0.8\times 1=0.2$；再更新 $R_5=3.25,\ r_5=2.8\Rightarrow g_5\approx 0.8615$。

注意第 $5$ 帧因果输出是 $0.2$（旧系数 $0.8$），而不是事后用新系数 $0.8615$ 重算的 $0.1385$。

#### 复数加权 RLS-WPE 与静音防爆保护 [★★ 进阶选读]

每帧求解 $D\times D$ 方程需 $O(D^3)$ 算力。在持续加载 $\varepsilon=0$、仅留衰减正定初值 $\mathbf R_0$ 的前提下，对逆相关矩阵 $\mathbf\Psi_\ell=\mathbf R_\ell^{-1}$ 施加 **Sherman-Morrison-Woodbury 秩一求逆引理**，即可将每帧开销压降至 $O(D^2)$（完整四步矩阵推导见[进阶深度手册：复数加权在线 RLS-WPE](../deep-dives/separation-tracking-advanced.md#13-复数加权在线-rls-wpe-四步推导与静音防爆保护)，原始文献见 [Drude 等，2018](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf)）。记 $\mathbf A=\alpha\mathbf R_{\ell-1}$、$\vec u=\vec q_\ell/\sigma_\ell$，利用 $(\mathbf A+\vec u\vec u^H)^{-1}=\mathbf A^{-1}-\frac{\mathbf A^{-1}\vec u\vec u^H\mathbf A^{-1}}{1+\vec u^H\mathbf A^{-1}\vec u}$ 并代回 $\mathbf A^{-1}=\alpha^{-1}\mathbf\Psi_{\ell-1}$，整理得到复数加权 RLS-WPE 三式：

$$\begin{aligned}
\vec k_\ell&=\frac{\mathbf\Psi_{\ell-1}\vec q_\ell}
  {\alpha\sigma_\ell^2+\vec q_\ell^H\mathbf\Psi_{\ell-1}\vec q_\ell},\\
\mathbf\Psi_\ell&=\frac{1}{\alpha}\Bigl(\mathbf\Psi_{\ell-1}
  -\vec k_\ell\vec q_\ell^H\mathbf\Psi_{\ell-1}\Bigr),\\
\vec g_\ell&=\vec g_{\ell-1}
  +\vec k_\ell\bigl(E_\ell^{\mathrm{prior}}\bigr)^*.
\end{aligned}\tag{7-20}$$

从物理直觉读式(7-20)：**卡尔曼增益 $\vec k_\ell$ 是随语音强弱自动伸缩的自适应步长**。强元音到来时 $\sigma_\ell^2$ 骤大、分母撑开，步长 $\vec k_\ell$ 自动缩得很小防止带偏滤波器；停顿拖尾段 $\sigma_\ell^2$ 极小，步长自动放大抓紧跟踪房间响应。多通道下把 $(E_\ell^{\mathrm{prior}})^*$ 换为行向量 $(\vec E_\ell^{\mathrm{prior}})^H$ 即可同步更新 $\mathbf G_\ell$。

![图100：在线因果 RLS-WPE（先预测后更新）与遗忘因子权衡](../figures/fig100_online_causal_wpe.png)

结合图 100 可以把握两条流式选型红线（图面横轴以 $t$ 标帧号、$\lambda$ 标方差，对应正文 $\ell,\sigma^2$）：图 100(a) 钉死了“旧权重输出 → 算增益 → 更新权重与逆阵”的零前瞻时序；图 100(b) 展示遗忘因子 $\alpha$ 的经典权衡——$\alpha$ 越接近 $1$，稳态误差地板越低，但遇到说话人走动突变时追得越慢（快速走动场景常把 $\alpha$ 下调至 $0.985$～$0.992$）。

**长静音防爆保护**：式(7-20)在长静音下暗藏两重风险。一是 $\vec q_\ell\approx\vec 0$ 使 $\mathbf\Psi_\ell\approx\alpha^{-1}\mathbf\Psi_{\ell-1}$ 指数膨胀：在 $\alpha=0.99$ 下仅静音 $8\ \mathrm{s}$ 就放大 $2.32\times 10^4$ 倍，复声瞬间卡尔曼增益飙至 $70.06$，触发 **`+36.80 dB` 首字爆音**（手算见[E07-20](#e07-20)），若持续静音上万帧甚至直接溢出为永不自愈的 `NaN`。二是 $\sigma_\ell^2\to 0$ 令分母失去缓冲引发抽头乱跳。

工程上需同时配齐**因果方差地板 $\sigma_{\min}^2$** 与**能量门控凸对角回拉**：当帧能量 $e_\ell=|X_\ell|^2+\|\vec q_\ell\|_2^2$ 低于静音门限 $\tau_e$（常设在本底热噪上方 $6$～$10\ \mathrm{dB}$）时，冻结抽头并将 $\mathbf\Psi_\ell$ 温和拉回目标逆 $\delta^{-1}\mathbf I_D$：

$$\begin{aligned}
\vec g_\ell&=\vec g_{\ell-1}\quad(e_\ell<\tau_e),\\
\mathbf\Psi_\ell&=(1-\beta)\mathbf\Psi_{\ell-1}
  +\beta\delta^{-1}\mathbf I_D\quad(0\le\beta\le 1,\;e_\ell<\tau_e).
\end{aligned}\tag{7-21}$$

启用式(7-21)后，上述 8 秒静音后的复声卡尔曼增益被稳压在 $0.0101$，彻底根治首字炸响。此外，分块流式调用时须跨块保留 STFT 重叠缓存与 WPE 历史缓冲，否则每个短块都会重陷冷启动秩亏。

##### Online RLS-WPE 环形状态机框图与防爆纯 NumPy 实现

在线多通道部署建议配合三道硬防护（静音门控冻结、强制厄米对称化 $\mathbf\Psi\leftarrow\frac{1}{2}(\mathbf\Psi+\mathbf\Psi^H)$ 与迹上限重置），状态机流转如下：

```text
新帧 x[k,l]: (F,M) --> 环形历史缓冲 X_ring: (F,M,Δ+K)
                             | 冷启动前 Δ+K 帧旁路直通
                             v
                       拼滞后向量 q[k,l]: (F,MK)
                             |
                             v
                       先验输出 e_pri = x - G^H q --> 送往 iSTFT
                             |
                       +-----+-----+
                       | 能量门控? |
                       +--+-----+--+
                  低于门限 |     | 高于门限
                          v     v
            冻结 G, 凸回拉 Ψ   算因果方差 σ^2 -> 增益 k
            (杜绝 α^-n 溢出)   更新 G, Ψ + 强制厄米 + 迹钳位
```

对应的防爆纯 NumPy 逐帧更新核心骨架如下：

```python
class OnlineRLSWPE:
    """带静音冻结、厄米对称化与迹上限保护的多通道流式 RLS-WPE。"""
    def __init__(self, F, M, taps=10, delay=3, alpha=0.995, psi_init=1e2,
                 gamma_var=0.8, sil_thresh=1e-7, max_trace_ratio=1e4):
        self.F, self.M, self.K, self.Delta = F, M, taps, delay
        self.MK = M * taps
        self.alpha, self.gamma_var, self.sil_thresh = alpha, gamma_var, sil_thresh
        self.max_trace = psi_init * self.MK * max_trace_ratio
        self.ring = np.zeros((F, M, delay + taps), dtype=np.complex128)
        self.G = np.zeros((F, self.MK, M), dtype=np.complex128)
        self.Psi = np.broadcast_to(
            np.eye(self.MK, dtype=np.complex128) * psi_init, (F, self.MK, self.MK)
        ).copy()
        self.var_ema = np.full(F, 1e-4, dtype=np.float64)
        self.frame_cnt = 0

    def step(self, x_frame):
        """x_frame: (F, M) -> 因果去混响单帧 (F, M)。"""
        self.ring[:, :, 1:] = self.ring[:, :, :-1]
        self.ring[:, :, 0] = x_frame
        self.frame_cnt += 1
        if self.frame_cnt < self.Delta + self.K:
            return x_frame.copy()
        q_all = self.ring[:, :, self.Delta : self.Delta + self.K].transpose(0, 2, 1).reshape(self.F, self.MK)
        e_out = np.zeros_like(x_frame)
        for f in range(self.F):
            x_f, q_f = x_frame[f], q_all[f]
            e_pri = x_f - self.G[f].conj().T @ q_f
            e_out[f] = e_pri
            if (np.real(np.vdot(x_f, x_f)) / self.M < self.sil_thresh
                    or np.real(np.vdot(q_f, q_f)) / self.MK < self.sil_thresh):
                continue
            err_pow = float(np.real(np.vdot(e_pri, e_pri)) / self.M)
            self.var_ema[f] = self.gamma_var * self.var_ema[f] + (1.0 - self.gamma_var) * err_pow
            sigma2 = max(self.var_ema[f], 1e-8)
            Psi_q = self.Psi[f] @ q_f
            denom = self.alpha * sigma2 + float(np.real(np.vdot(q_f, Psi_q)))
            k_gain = Psi_q / max(denom, 1e-12)
            self.G[f] += np.outer(k_gain, np.conj(e_pri))
            Psi_new = (self.Psi[f] - np.outer(k_gain, Psi_q.conj())) / self.alpha
            Psi_new = 0.5 * (Psi_new + Psi_new.conj().T)
            tr_val = float(np.real(np.trace(Psi_new)))
            if tr_val > self.max_trace or not np.isfinite(tr_val):
                Psi_new = np.eye(self.MK, dtype=np.complex128) * 1e2
            self.Psi[f] = Psi_new
        return e_out
```

<a name="sec-7-5"></a>

### 7.5 `nara_wpe` 的接口与时间索引

#### 10 行端到端调用示例

学术与工业界最常用的开源参考实现是帕德博恩大学的 **[`nara_wpe`](https://github.com/fgnt/nara_wpe)**。复数 STFT 输入 `Y` 的末尾两轴约定为 `(..., D, T)`——留意其文档用 `D` 记**麦克风数 $M$**（不是本章的 $MK$），前置轴为频点 `F`、末轴为帧 `T`。下面给出 10 行完整的端到端离线多通道去混响示例（将 STFT 输出 `(M, T, F)` 转轴为 `(F, M, T)` 送入 `wpe()` 再逆变换回波形）：

```python
import numpy as np
from nara_wpe.wpe import wpe
from nara_wpe.utils import stft, istft

# x_mc 形状为 (M, N_samples)，例如 4 麦 16 kHz 混响录音
Y = stft(x_mc, size=512, shift=128)              # (M, T, F)
Y_ft = Y.transpose(2, 0, 1)                      # 转为 nara_wpe 约定的 (F, M, T)
Z_ft = wpe(Y_ft, taps=10, delay=3, iterations=3) # 离线 MIMO-WPE（含整段未来统计）
z_mc = istft(Z_ft.transpose(1, 2, 0), size=512, shift=128)  # 还原 (M, N_samples) 波形
```

#### 流式对象实例化与索引探针提醒

离线 `wpe()` 即使把 `iterations` 设为 `1`，依然汇总整段统计，不属于因果流式。迁往实时管线时应改用有状态类 `OnlineWPE`，在会话初始化时创建一次并逐帧调用 `step_frame()`（输入单帧形状 `(F, M)`），不要每来一块音频就重新实例化，否则滤波器会永远停留在冷启动状态。

不同 WPE 开源实现（甚至同一库内的离线函数与在线状态类）在 `delay` 起始偏移与多通道展平次序（滞后优先 vs 通道优先）上常存在 $1$～$2$ 帧的口径差异，因此不要把离线解出的滤波器权重直接拷贝进在线状态对象。工程移植前，建议送入递增整数探针序列 $[10,20,30,40]$ 并固定单抽头权重为 $1$，核实真实回溯帧号后再接主链路（各接口逐行源码对比见[WPE 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#wpe)）。

##### `nara_wpe` 工程实测四类高发坑点与排查清单

结合真实录音与源码审计，移植或调用 `nara_wpe` 时最容易踩中以下四类隐蔽故障：

| 坑点类别 | 常见表现与根因 | 工程规避与排查动作 |
|---|---|---|
| 帧长/帧移与 $(K,\Delta)$ 错配 | 沿用 `taps=10, delay=3` 却把帧移从 $8\ \mathrm{ms}$ 改成 $16\ \mathrm{ms}$，保护区暴涨到 $48\ \mathrm{ms}$ 漏掉中早期尾音 | 始终按物理毫秒反算：$\Delta H\approx 24$～$32\ \mathrm{ms}$；单麦 $K=20$～$30$，4～8 麦 $K=8$～$12$ |
| 功率地板版本差异与静音除零 | 离线旧版 `wpe_v6/v7` 用全频最大功率 $\times 10^{-10}$ 作地板，`wpe_v8` 改用逐频最大功率 $\times 10^{-10}$；纯静音块全零时引发除零 | 锁定具体版本接口并设置绝对底噪地板 $\ge 10^{-18}$；全零帧直接旁路 |
| 跨入口展平轴序不一致 | `build_y_tilde`、`online_wpe_step` 与 `OnlineWPE` 的通道/滞后展平次序及偏移各不相同，混用权重必出乱码 | 不跨入口拷贝权重；移植前用递增整数探针序列验明滞后索引 |
| `complex64` 塌陷与长静音 NaN | 用单精度 `complex64` 组装高条件数 $\mathbf R$ 导致求逆发散；`OnlineWPE` 遇连续长静音持续除以 $\alpha$ 溢出永不自愈 `NaN` | 强制 `complex128` 组装正规方程；在线流式必加静音能量门控与凸对角回拉 |

<a name="sec-7-6"></a>

### 7.6 与其他模块组合、神经去混响与失效边界

本节把去混响放回完整多麦前端与 2026 年前沿技术全景中，按四条清晰主线展开：第一，传统前端级联铁律；第二，从判别式网络到扩散、薛定谔桥与因果流匹配的**现代神经与生成式去混响完整体系**（含防幻觉准则与八大混响基准总表）；第三，经典失配边界、MINT/P-MINT 与子带卡尔曼对照；第四，分布式源时刻对齐、晚期谱方差单位与联合卷积波束 WPD。

#### 前端级联铁律：AEC → WPE → BF → RES/NLP

在全双工智能音箱或会议终端中，各模块遵循[第 10 章 §10.1 图 22](10_engineering-practice.md#sec-10-1) 的标准主干：**多麦采集 → 线性 AEC → MIMO-WPE → 波束形成 → 单通道残余非线性抑制（RES/NLP）+ NS/AGC**。顺序背后的两条代数铁律非常直白：

1. **先线性 AEC，再 MIMO-WPE**：远端扬声器回声常比远场人声高出 $10$～$30\ \mathrm{dB}$，若把 WPE 放在 AEC 前面，强回声会劫持 WPE 的方差与回归抽头，且时变 WPE 权重会让后级 AEC 的等效回声路径不停漂移。
2. **WPE 之前保留纯线性残差**：若在 WPE 之前插入逐帧开关的非线性 RES/NLP 增益 $\gamma_\ell$，设原纯净混响满足 $\vec Z_\ell=\vec E_\ell+\sum_\tau\mathbf G_\tau^H\vec Z_{\ell-\tau}$，乘以 $\gamma_\ell$ 后变成

$$\widetilde{\vec Z}_\ell=\gamma_\ell\vec E_\ell
+\sum_{\tau=\Delta}^{\Delta+K-1}\frac{\gamma_\ell}{\gamma_{\ell-\tau}}\,
\mathbf G_\tau^H\widetilde{\vec Z}_{\ell-\tau}.$$

跨帧增益比 $\gamma_\ell/\gamma_{\ell-\tau}$ 随双讲与压制状态剧烈跳变，直接破坏了 WPE 赖以成立的时不变线性预测结构。在六帧精确分数对照实验中（真实抽头 $[1/2,1/4]^\top$，完整手算见[E07-21](#e07-21)），三种接法高下立判：

| 级联顺序方案 | WPE 估得抽头 $\hat{\vec g}$ | 尾音残差平方和 | 工程后果 |
|---|---|---:|---|
| **线性 AEC → WPE（标准顺序）** | $[1/2,\ 1/4]^\top$（无偏还原） | $0.0000$ | 线性回声先清场，WPE 无损剥离混响尾 |
| 线性 AEC → 前置 NLP（$\gamma_2=0$）→ WPE | $[8/17,\ 53/136]^\top$ | $0.0460$ | 一帧非线性开关破坏跨帧线性，漏出假尾音 |
| WPE → 线性 AEC（顺序颠倒） | $[47/246,\ 119/492]^\top$ | $1.9756$ | 强回声劫持回归，尾音误差放大逾 $40$ 倍 |

#### 神经去混响四大范式演进与选型

传统统计 WPE 只靠单句自身统计量估计时变方差，遇到极短唤醒词、强环境噪声或极高混响（$T_{60}>1.0\ \mathrm{s}$）时会遇到天花板。近十年**神经与生成式去混响**围绕“听感、ASR 保真、低延迟与可控性”分化出四大主流范式，并在 2024–2026 年通过薛定谔桥与因果流匹配突破了实时门槛：

![图208：神经去混响四大范式演进图谱与工程选型对比](../figures/fig208_neural_dereverb_taxonomy.png)

顺着图 208(a) 与 (b) 可以总览四大范式的核心取舍：

1. **范式 ① · 掩码增强（IRM / cIRM）**：轻量级 RNN/TCN 直接预测时频掩码乘在混合谱上，端侧算力极低且易做到 $10$～$32\ \mathrm{ms}$ 低延迟；但逐通道独立掩蔽会破坏多麦相位，通常只放在波束形成之后的单通道链路上。
2. **范式 ② · 复谱直接映射（FullSubNet+ / TF-GridNet / SpatialNet / MambAttention）**：以单麦或多麦 STFT 复谱为输入，直接回归干净复谱实虚部，能联合降噪与去混响并拿下极高客观分，但强混响未见房间易轻微过平滑。
3. **范式 ③ · 神经方差先验混合（DNN-WPE）**：网络只负责估计跨通道共享的早期语音实掩码 $m_{\mathrm{DNN}}[k,\ell]\in[0,1]$ 或方差，**复谱线性滤波依然交给解析式(7-14)**（[Kinoshita 等，Interspeech 2017](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.pdf)）：

    $$\hat\sigma^2_{k,\ell}=\max\!\left\{\frac{1}{M}\sum_{m=1}^{M}
    \bigl|m_{\mathrm{DNN}}[k,\ell]\,X_m[k,\ell]\bigr|^2,\;
    \sigma_{\min}^2\right\}.\tag{7-22}$$

    网络凭语料先验将强元音与拖尾噪声一眼分清，往往只需**单次闭式求解**即可大幅压低短句过拟合，同时 $100\%$ 保持跨麦物理相位、零神经网络幻觉——**仍是远场 ASR 最稳健的工业常青主干**。

4. **范式 ④ · 生成式扩散、薛定谔桥与因果流匹配（SGMSE+ / StoRM / SB-VE / A2SB / MeanFlowSE / Stream.FM）**：把去混响建模为条件生成，在 $T_{60}>1.0\ \mathrm{s}$ 的极端大厅里能再生缺失的高频清辅音纹理，主观听感远超判别式过平滑输出；近年通过两阶段锚定、薛定谔桥与因果少步流匹配，已把推理延迟压进 $20$～$48\ \mathrm{ms}$ 实时门槛，同时须严守防音素幻觉红线。

下面逐层拆解从神经方差、判别式网格到 2026 因果流匹配的核心架构、张量流、训练损失与实测榜单。

##### 1. 神经方差与判别式去混响：DNN-WPE、FullSubNet+、TF-GridNet 与 SpatialNet

**DNN-WPE**（[Kinoshita 等，2017](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.pdf)）用轻量级因果 GRU/TCN 或 BLSTM（典型 $1\text{–}5\mathrm{M}$ 参数）单次估计早期目标方差 $\hat\sigma^2_{k,\ell}$，替代多轮 IRLS 迭代，直接输入式(7-14)离线求解或式(7-20)在线 RLS-WPE：

```text
M 麦混响复谱 X: [B, M, F, T]
  |--+-> [轻量因果 GRU/TCN] 输入 |X| -> 预测早期掩码 m_DNN: [B, F, T]
  |  |   按式(7-22)算共享方差 σ̂^2[k,l]: [B,F,T] (对齐前 50 ms 早反射)
  |  +-----------------------------------------------+
  |                                                  v
  +----> [纯线性 MIMO-WPE / Online RLS-WPE] <-- 注入权重 1/σ̂^2
         滞后张量 Q: [B, F, MK, T_v] -> 单次闭式求解 G (免 3~5 轮 IRLS)
         线性减拖尾 E = X - G^H Q: [B, M, F, T] -> 保相位送往波束/iSTFT
```

训练 DNN-WPE 的黄金铁律是**目标对齐**：网络监督目标设为直达声加前 $50\ \mathrm{ms}$ 早期反射的功率谱或对数幅度谱 MSE，与保护间隔 $\Delta$ 保留区严格一致。配合因果网络时，算法延迟仅为 1 帧 STFT 窗长（$16$～$32\ \mathrm{ms}$），保护间隔 $\Delta$ 仅回溯历史而不引入额外未来延迟。

**FullSubNet / FullSubNet+**（[Hao 等，ICASSP 2021](https://arxiv.org/abs/2010.15508)；[Chen 等，ICASSP 2022](https://arxiv.org/abs/2203.12188)）针对单通道低延迟判别去混响与降噪设计“全带 + 子带”串行融合架构。FullSubNet+ 将幅度与实虚部三通道复谱 `[B, 3, F, T]` 送入带多尺度通道注意力（MulCA）的全带网络捕获全局房间声学特征，再将全带特征与每个频点邻近 $\pm N$ 频点复谱拼接为 `[B·F, T, 3(2N+1)+1]`，交由逐频共享的单向因果 LSTM 精细追踪单频混响指数衰减包络，输出复理想比值掩码 cIRM `[B, 2, F, T]`。该结构以单向 LSTM 隐状态为显式流式缓存，实现 $32\ \mathrm{ms}$ 帧因果实时去混响，但在 $T_{60}>0.8\ \mathrm{s}$ 的极端强混响下仍会出现清辅音过平滑。

**多通道联合复谱映射（MC TF-GridNet / SpatialNet）**直接把 $M$ 支麦的实虚部堆叠成 `[B, 2M, T, F]`，在统一网络里同步完成去混响、降噪与空间滤波。**Multi-Channel TF-GridNet**（[Wang 等，2022](https://arxiv.org/abs/2209.03952)，架构详见[第 8 章 §8.6](08_speech-separation.md#sec-8-6)）交替运行帧内跨频 BiLSTM、子带跨时 BiLSTM 与全频自注意力；**SpatialNet**（[Quan 与 Li，*IEEE/ACM TASLP* 2024](https://arxiv.org/abs/2307.16516)）把宽带全局混合与窄带长程时序彻底解耦，充分利用单频点上的跨麦相位差与混响衰减线索，在 **REVERB Challenge 8 麦 SimData** 上实测达到 **FWSegSNR `21.80 dB`、NB-PESQ `4.05`**。

针对跨房间泛化与更强多麦去混响，**USDnet++**（[Pang 等，Interspeech 2026](https://doi.org/10.21437/Interspeech.2026-2044)）进一步推进了多通道联合去混响与空间增强基线；而 **`rir-encoder`**（[Khanagha 与 Gerkmann，2026](https://arxiv.org/abs/2606.09557)）探索用对比学习从混响语段提取共享房间声学嵌入，再经 FiLM 调制指导恢复网络适应未知声学环境。

##### 2. 复数 STFT 扩散与随机再生：SGMSE+ 与 StoRM

判别式网络在强混响下倾向输出后验条件均值，导致丢失高频谐波细节、听感发闷。**SGMSE+**（[Richter 等，*IEEE/ACM TASLP* 2023](https://arxiv.org/abs/2208.05830)）开创了复数 STFT 域连续时间分数扩散去混响范式，用 **Ornstein-Uhlenbeck 方差爆炸（OUVE）前向随机微分方程（SDE）**把干净复谱 $x_0$ 连续漂移向含混响观测 $y$（而非纯高斯白噪声）：

$$\mathrm{d}x_t = \gamma(y - x_t)\,\mathrm{d}t + g(t)\,\mathrm{d}\mathbf w, \qquad g(t) = \sigma_{\min}\!\left(\frac{\sigma_{\max}}{\sigma_{\min}}\right)^t\sqrt{2\ln\frac{\sigma_{\max}}{\sigma_{\min}}}.$$

前向过程的解析条件边缘分布为复高斯 $\mathcal{CN}\bigl(\mu(x_0,y,t),\,\sigma(t)^2\mathbf I\bigr)$，其中均值轨迹 $\mu(x_0,y,t)=e^{-\gamma t}x_0+(1-e^{-\gamma t})y$。训练阶段只需一步采样 $x_t=\mu+\sigma(t)z$（$z\sim\mathcal{CN}(0,\mathbf I)$），用改进版复数 **NCSN++（`65M` 参数）**最小化**去噪分数匹配（DSM）损失**：

$$\mathcal L_{\mathrm{DSM}}(\theta)=\mathbb E_{t,x_0,y,z}\!\left[\left\|s_\theta(x_t,y,t)+\frac{z}{\sigma(t)}\right\|_2^2\right].$$

推理阶段从 $x_T\sim\mathcal{CN}(y,\sigma(T)^2\mathbf I)$ 起步，沿**逆向 SDE**运行 **Predictor-Corrector（PC）采样器**——每步串联 1 次 Euler-Maruyama 预测器与 1 次退火朗之万校正器，通常迭代 $N=30$～$50$ 步（共 `60–100 NFE`）：

$$\mathrm{d}x_t = \bigl[-\gamma(y - x_t) - g(t)^2 s_\theta(x_t,y,t)\bigr]\mathrm{d}t + g(t)\,\mathrm{d}\bar{\mathbf w}.$$

官方训练采用 $16\ \mathrm{kHz}$ 周期 Hann 窗（`n_fft=512` 截留 $F=256$、`hop=128`）、复幅值幂压缩与 EMA 权重平滑，默认超参 $\gamma=1.5,\ \sigma_{\min}=0.05,\ \sigma_{\max}=0.5$；目标干声用同房间几何、吸声系数 `0.99` 的消声 RIR 卷积，以严格对齐直达声时延。完整张量流如下：

```text
[SGMSE+ 复数 STFT 扩散主干 (离线 65M NCSN++, 60~100 NFE)]
  x_t [B,2,256,T] + 混响观测 y [B,2,256,T]
    --> 通道拼接 [x_t, y]: [B,4,256,T] + 时间步嵌入 t
    --> 复谱 U-Net (NCSN++, 65M) --> 分数估计 s_θ(x_t,y,t): [B,2,256,T]
    --> PC 逆向循环 (N=30~50 步, Euler-Maruyama + 朗之万校正)
    --> 逆幅值压缩 + iSTFT --> 再生干声波形
```

在官方 WSJ0-REVERB 评测中，SGMSE+ 将未处理混合（POLQA `1.76`、PESQ `1.36`、ESTOI `0.46`、SI-SDR `-7.3 dB`）提升至 **POLQA `3.24`、PESQ `2.35`、ESTOI `0.85`、SI-SDR `2.4 dB`**；在 48 kHz 真实 RIR 基准 **EARS-Reverb**（[Richter 等，Interspeech 2024](https://arxiv.org/abs/2406.06185)）上将未处理（PESQ `1.48`、SI-SDR `-16.17 dB`、WER `25%`）提升至 **PESQ `3.03`、ESTOI `0.85`、SI-SDR `5.79 dB`、WER `9%`**（可对照 [SGMSE+ 官方试听页](https://uhh.de/inf-sp-sgmse) `440c020k635` 的 $9.60\ \mathrm{s}$ 同源三轨）。

但纯扩散 SGMSE+ 存在两项硬伤：一是终点 $t=1$ 时均值 $y$ 仍含浓重混响拖尾，存在**先验失配（Prior Mismatch）**；二是无锚点自由采样容易产生相位漂移与**低 DRR 音素幻觉**（波形 SI-SDR 偏低，清辅音偶尔被改写）。为此，同团队提出两阶段随机再生模型 **StoRM**（[Lemercier 等，*IEEE/ACM TASLP* 2023](https://arxiv.org/abs/2212.11851)）：

```text
[StoRM 两阶段随机再生 (2 x 27.8M NCSN++M, 判别锚点 + 扩散修纹理)]
  混响观测 y: [B,2,256,T]
    --> Stage 1 判别预测器 D_φ (27.8M): 输出粗去混响均值锚点 x̂ = D_φ(y)
        (先剥掉绝大部分拖尾并锁定相位/音素骨架, 消除先验失配与幻觉)
    --> Stage 2 条件扩散器 s_θ (27.8M): 起点 x_T ~ N_C(x̂, σ_T^2 I)
        通道拼接 [x_t, x̂, y]: [B,6,256,T] --> N=50 步逆向再生清晰高频纹理
    --> 逆幅值压缩 + iSTFT --> 高保真且自然干声波形
```

StoRM 采用端到端联合损失同时约束粗去混响锚点与条件分数匹配：

$$\mathcal L_{\mathrm{StoRM}}(\phi,\theta)=\bigl\|D_\phi(y)-x_0\bigr\|_2^2 + \lambda_{\mathrm{reg}}\,\mathcal L_{\mathrm{DSM}}\!\bigl(s_\theta(x_t,D_\phi(y),y,t)\bigr).$$

同口径 WSJ0-REVERB 对比彻底验证了“判别定骨架 + 生成修纹理”的威力：纯判别 NCSN++M 得 PESQ `2.08` / SI-SDR `6.1 dB`，纯扩散 SGMSE+M 得 PESQ `2.66` / SI-SDR `2.4 dB`，而 **StoRM 拿下 PESQ `2.83` / ESTOI `0.88` / SI-SDR `6.5 dB` 三项全胜**。读者可直接回听 §7.1 主听诊台 G06 的第 4、5 轨（`g06_gen_demo_in.wav` 与 `g06_gen_demo_out.wav`），以及 [StoRM 官方试听页](https://uhh.de/inf-sp-storm) 样例 `440c020a203090`（$9.72\ \mathrm{s}$，同句对比混响输入、判别 NCSN++、SGMSE+、StoRM 与干净参考五轨），亲耳感受判别锚点如何消除纯扩散的偶发失真并保留清亮高频。

![图276：SGMSE+ 复数 STFT 扩散评分网络与 StoRM 判别-生成两阶段架构](../figures/fig276_sgmse_and_storm_arch.png)

图276基于 Richter 等 2023（`arXiv:2208.05830`）与 Lemercier 等 2023（`arXiv:2212.11851`）独立重绘，对比两代复谱扩散去混响架构。图(a)给出 SGMSE+ 的 OUVE-SDE 扰动与逆向 PC 采样边界。图(b)与(c)说明 StoRM 先以判别预测器锚定音素骨架再借条件扩散修补高频，从而在 PESQ 与 SI-SDR 上实现双优。

##### 3. 零先验失配薛定谔桥与长序列混合：SB-VE、A2SB 与 MambAttention

为了从数学根源彻底消灭 OUVE-SDE 的终点先验失配，NVIDIA 团队将**解析高斯薛定谔桥（Schrödinger Bridge）**引入去混响，提出 **SB-SE / SB-VE**（[Jukić 等，Interspeech 2024](https://arxiv.org/abs/2407.16074)）。薛定谔桥直接构造连接干净谱 $x_0$ 与退化谱 $y$ 的数据-到-数据桥接边缘分布 $p_t(x_t)=\mathcal{CN}\bigl(w_x(t)x_0+w_y(t)y,\ \sigma_x(t)^2\mathbf I\bigr)$，在 $t=1$ 处精确收敛到点质量 $\delta(x_1-y)$（零先验失配）。网络 $f_\theta(x_t,y,t)$（约 `65M` NCSN++）改为**直接预测干净复谱**，配以复谱 L1 与时域波形 L1 复合损失：

$$\mathcal L_{\mathrm{SB}}(\theta)=\bigl\|f_\theta(x_t,y,t)-x_0\bigr\|_1 + \lambda_{\mathrm{time}}\bigl\|\operatorname{iSTFT}\bigl(f_\theta(x_t,y,t)\bigr)-s\bigr\|_1.$$

推理时既可走随机 SB-SDE，也可走确定性概率流 **SB-ODE**（无需 Corrector 步，可将步数压低至 `5–10 NFE`）。WSJ0-Reverb 同口径对比（配 FastConformer-Transducer-Large ASR）揭示了一条极其重要的物理规律：**去混响必须选用方差爆炸调度 SB-VE，不能盲套降噪常用的方差保持调度 SB-VP**——SB-VE 取得 **PESQ `2.68` / ESTOI `0.87` / SI-SDR `6.6 dB` / WER `5.91%`**，而 SB-VP 掉至 PESQ `2.26` / SI-SDR `4.1 dB` / WER `8.62%`（同测 SGMSE+ 为 PESQ `2.34` / SI-SDR `0.0 dB` / WER `5.84%`），原因是 VP 路径的幅度缩放会破坏卷积混响的线性叠加结构。

2025–2026 年该脉络进一步向两极演进：一方面，NVIDIA **A2SB**（[Kong 等，2025](https://arxiv.org/abs/2501.11311)）将端到端数据预测薛定谔桥直接推广至 44.1/48 kHz 高采样率复谱恢复，省去外挂神经声码器带来的相位失真；同年的 **SBM**（[arXiv:2510.16834](https://arxiv.org/abs/2510.16834)）将桥接与状态空间结合探索 **1-NFE** 一步生成。另一方面，在判别式长序列去混响方向，**MambAttention**（[*IEEE/ACM TASLP* 2026](https://arxiv.org/abs/2507.00966)）把 $O(T)$ 线性复杂度的选择性状态空间核（Mamba SSM，负责追踪数百毫秒混响长尾）与跨轴多头自注意力（MHSA，负责跨频全局对齐与抑制跨房间域偏移）耦合在双轴模块中，成为跨语料、跨房间泛化的高效判别标杆。

##### 4. 条件流匹配与严格因果少步生成（2025–2026 旗舰）：OT-CFM、MeanFlowSE 与 Stream.FM

扩散与薛定谔桥的最后一道工程高墙是**步数太多、整句非因果，无法进入实时通信（RTC）**。2025–2026 年的**条件流匹配（OT-CFM / Rectified Flow）**通过拉直传输轨迹攻破了这道墙。

令 $x_1$ 为退化观测（或条件噪声起点）、$x_0$ 为目标干净复谱，最优传输条件流匹配沿直线插值 $x_t=(1-t)x_0+t x_1$（$t\in[0,1]$）回归恒定目标速度场 $u_t=x_0-x_1$（按从 $t=1$ 积分回 $t=0$ 约定，或等价反号从 $0$ 积至 $1$）：

$$\mathcal L_{\mathrm{CFM}}(\theta)=\mathbb E_{t,x_0,x_1}\!\left[\bigl\|v_\theta(x_t,y,t)-(x_0-x_1)\bigr\|_2^2\right].$$

因为直线轨迹曲率接近零，大步长 Euler 或 Runge-Kutta ODE 积分不再剧烈偏航，将推理步数从 50–100 步压缩到 **1–5 步**。2026 年的 **Autonomous Rectified Flow**（[arXiv:2606.20001](https://arxiv.org/abs/2606.20001)）进一步探索去掉显式时间步 $t$ 调制编码，以自治常微分方程 $\mathrm{d}x_t/\mathrm{d}t=v_\theta(x_t,y)$ 精简推理开销。

**MeanFlowSE**（[Li 等，2025](https://arxiv.org/abs/2509.14858)）则绕开繁琐的教师-学生蒸馏，直接学习有限区间 $[r,t]$ 上的**平均速度场** $u_\theta(x_t,r,t)$，利用自动微分雅可比-向量积（JVP）构造局部一致性训练目标：

$$u(x_t,r,t)=v(x_t,t)-(t-r)\,\frac{\mathrm{d}}{\mathrm{d}t}u(x_t,r,t).$$

推理时只需令 $r=0,t=1$ 执行 **`1-NFE` 单步直达** $x_0=x_1-u_\theta(x_1,0,1)$。即使沿用 65M 参数 NCSN++ 重型骨干，在单张 V100 GPU 上实测 **RTF 仅 `0.11`**，在 VoiceBank-DEMAND 上以 1-NFE 拿下 PESQ `2.942`、SI-SDR `19.975 dB` 与 ESTOI `0.881`。

真正把生成式去混响打进 **20–48 ms 严格因果实时流式** 门槛的是两项双旗舰工作：**Microsoft Causal FM**（[Hsieh 与 Braun，2025](https://arxiv.org/abs/2510.16997)，5-NFE，总算法延迟 **`20 ms`**）与汉堡大学语音组的 **Stream.FM**（[Welker 等，*IEEE TASLPRO* 2026](https://arxiv.org/abs/2512.19442)）。

传统复谱 2D U-Net 沿时间轴做 3–4 次步幅为 2 的降采样，天然锁死 $8\times$～$16\times$ 帧移的巨大块延迟。**Stream.FM** 的核心架构创新有两条：第一，**彻底取消时间维降采样**，改为仅沿频率维做 4 级下采样（通道 `[128, 256, 256, 256]`，骨干 **`27.9M`**），可选配 `24.6M` 因果初预测器 $D_\phi$ 锁定均值锚点，并将所有时间卷积改为严格因果卷积；第二，引入**物理音频时间 $t$ 与 ODE 流时间 $\tau\in[0,1]$ 双轴解耦状态缓存池**，为 1–5 步 Euler / 可学习 Runge-Kutta（Learned RK）的每一个 ODE 阶段单独保存一份因果卷积环形历史缓存 `Cache_k`，避免不同流时刻的中间特征互相污染：

```text
物理时间帧 y_t: [B,2,256,1] (hop=16 ms, 零块前瞻)
  |
  +-> [可选因果初预测器 D_φ (24.6M)] -> 稳态粗锚点 x̂_t
  |                                          |
  |   ODE 流时间 τ ∈ [0,1] (每帧内 1~5 步)    v
  |   +----------------------------------------------------------------+
  +-->| Stage 1 (τ_1) --Cache_1--> ... --> Stage 5 (τ_5) --Cache_5-->  |
      | 共享帧因果 U-Net v_θ (27.9M, 仅频轴降采样, 无时间降采样)         |
      +-------------------------------------------------+--------------+
                                                        v
                    [逆幅值压缩 + 因果 iSTFT] -> 实时去混响帧 ŝ_t
                    (标准 32/48 ms 延迟; 低延迟档 16/24 ms; GPU RTF<1)
```

在 [Stream.FM 官方 EARS-Reverb 试听页](https://sp-uhh.github.io/streamfm_examples/)（样例 `1_p102_84`，时长 `12.0 s`）中，可同句对比混响输入、因果 Stream.FM（`1-Euler` 与 `5-Euler`）、离线 48 kHz SGMSE+ 与干净参考：严格因果 `5-Euler` 输出的尾部干度已逼近离线多步扩散，且在消费级 GPU 上实现 **RTF `< 1.0`**。想亲手验证为何“直线速度场 1 步即可命中目标，而高曲率弯曲轨迹 1 步必然飞偏”，可直接运行仓内[微玩具 toy18（条件流匹配与 Euler ODE）](../micro_toys/toy18_flow_matching_ode.py)：

```bash
.venv/bin/python micro_toys/toy18_flow_matching_ode.py --verify                       # 直线 OT-CFM: 1-NFE 误差逼近 20-NFE
.venv/bin/python micro_toys/toy18_flow_matching_ode.py --break high_curvature_1step   # 故障 1: 弯曲轨迹 1-NFE 严重过冲
.venv/bin/python micro_toys/toy18_flow_matching_ode.py --break reverse_sign           # 故障 2: ODE 积分反号沿反方向发散
```

![图277：SB-VE 薛定谔桥语音增强与 Stream.FM 物理时间×流时间因果流匹配架构](../figures/fig277_sbve_and_streamfm_arch.png)

图277基于 Jukić 等 2024（`arXiv:2407.16074`）与 Richter 等 2025/2026（`arXiv:2512.19442`）独立重绘，连接零先验失配桥接与帧因果流匹配两项进展。图(a)–(b)展示 SB-VE 在终点精确对齐观测谱且优于 SB-VP 的实测数据。图(c)拆解 Stream.FM 取消时间降采样并为每个 ODE 步配备独立因果缓存 `Cache_k` 的双轴解耦设计。

##### 5. 深度反例：极低 DRR 下的音素幻觉与防幻觉工程准则

生成式去混响最大的实战暗礁是**指标与识别结果的戏剧性背离**：在极低直达混响比（$\mathrm{DRR} < -10\ \mathrm{dB}$）、强底噪或训练集覆盖不足的小语种语段里，纯扩散或纯流匹配网络会把模糊的混响拖尾“脑补”成清晰自然却完全错误的清辅音或音节——**无参考听感分 DNSMOS 暴涨，下游 ASR 词错率（WER）却反向恶化**。URGENT 2025 挑战赛（[arXiv:2505.23212](https://arxiv.org/abs/2505.23212)）跨 5 语种、7 类退化的大规模复盘明确印证了这一点：纯判别模型对词错率保真最稳，判别前端加生成精修的混合路线综合听感与准确度最优，而纯生成模型在未见语种上存在显著幻觉风险。

面向生产落地，去混响管线须守住**四条防幻觉工程准则**：

1. **判别或物理先验锚定**：远场多麦 ASR 主干优先用 DNN-WPE / WPD 保持线性相位；若启用生成式精修，务必采用 StoRM 或 Stream.FM 式的“判别初预测器定骨架 + 条件生成补高频”两阶段结构，不把纯无锚点扩散直连识别器。
2. **训练目标严格时间对齐**：仿真卷积时将干净参考严格对齐至直达声主峰（或截留前 $50\ \mathrm{ms}$ 早反射），防止网络被迫学习无物理规律的时间平移。
3. **四联口径强制联合验收**：同步考核 $\mathrm{SI\text{-}SDR}_{\mathrm{dry}}$（看净增量）、$\mathrm{SI\text{-}SDR}_{\mathrm{early50}}$（看保早去晚是否伤元音）、无参考 **SRMR / DNSMOS**（看残余拖尾与听感），杜绝单看一项指标下结论。
4. **下游 ASR WER 一票否决**：凡涉及语音识别、声纹核验或语音大模型输入的前端，上线前必须跑真实远场语料 WER/CER 回归，出现听感提升但错词率上升即判为幻觉失格。

![图236：SGMSE+/StoRM 扩散去混响与 OT-CFM/Stream.FM 流式流匹配完整流程](../figures/fig236_diffusion_and_streamfm_flow.png)

图236汇总生成式去混响的两条完整工程流水线与防幻觉红线。上路归纳 SGMSE+ 均值漂移与 StoRM 判别锚定下的离线多步再生。下路展示 OT-CFM 直线速度场配合 Stream.FM 分步独立缓存将推理压至 `1–5 NFE`，在 `20–48 ms` 延迟内兼顾低幻觉与高干度。

##### 6. 主流神经与生成式去混响模型对比及八大国际混响基准总表

下表汇总本章覆盖的 12 个代表性神经与生成式去混响模型的张量流、步数、延迟与部署边界：

| 模型（年份） | 范式与主干 | 核心输入/条件张量 | 推理步数（NFE） | 因果延迟与流式缓存 | 实测亮点与典型边界 |
|---|---|---|---:|---|---|
| **DNN-WPE**（2017） | 神经方差 + 线性 WPE | `[B,M,F,T]` $\to$ 共享 $\hat\sigma^2$ | `1`（线性解） | `16–32 ms`；缓存 $\mathbf G,\mathbf\Psi$ | 100% 保多麦相位、零幻觉；强底噪需升格 WPD |
| **FullSubNet+**（2022） | 判别全带+子带 cIRM | `[B,3,F,T]` $\to$ `[B·F,T,·]` | `1` | `32 ms`；因果 LSTM 隐态 | 单通道实时轻量；极高 $T_{60}$ 辅音略过平滑 |
| **MC TF-GridNet**（2022） | 多麦复谱时频网格 | `[B,2M,T,F]` | `1` | 离线主线（流式需改因果） | 联合降噪去混响客观分极高；算力与显存较重 |
| **SpatialNet**（2024） | 宽带-窄带空间解耦 | `[B,2M,T,F]` | `1` | 离线 / 流式变体 `16–32 ms` | REVERB 8 麦 Sim FWSegSNR `21.80 dB` / PESQ `4.05` |
| **MambAttention**（2026） | SSM + 自注意力双轴 | `[B,2,F,T]` $\to$ `[B,D,F',T]` | `1` | 离线主线（单向可流式） | $O(T)$ 追长尾 + 抗跨房间域偏移判别新标杆 |
| **SGMSE+**（2023） | 复 STFT OUVE 扩散 | `[x_t,y]: [B,4,256,T]`（65M） | `60–100` | 离线非因果（RTF $>1$） | EARS-Reverb PESQ `3.03` / WER `9%`；有先验失配 |
| **StoRM**（2023） | 判别锚点 + 扩散再生 | `[x_t,\hat x,y]: [B,6,256,T]`（55.6M） | `51–101` | 离线高保真精修 | WSJ0-REVERB PESQ `2.83` / SI-SDR `6.5 dB` 压幻觉 |
| **SB-VE**（2024） | 零失配薛定谔桥 | `[x_t,y]: [B,4,256,T]`（65M） | `5–50` | 离线（SB-ODE 少步） | WSJ0-REVERB SI-SDR `6.6 dB` 远胜 SB-VP（`4.1 dB`） |
| **A2SB**（2025） | 48 kHz 无声码器桥接 | 全带宽复谱 `[B,2,F,T]` | 多步桥接 | 离线全带宽高保真 | 省去 Mel+Vocoder 丢相位瓶颈，一体化修复 |
| **MeanFlowSE**（2025） | JVP 区间平均速度场 | `[B,2,256,T]`（65M） | **`1`** | 分块/离线；V100 RTF `0.11` | 无蒸馏 1-NFE 达 VB-DEMAND PESQ `2.942` |
| **Causal FM**（2025） | 因果流匹配（Microsoft） | 因果帧序列 `[B,2,F,1]` | **`5`** | **`20 ms`** 总延迟；因果缓存 | 取消时间降采样，5-NFE 追平 20-NFE |
| **Stream.FM**（2026） | 双轴解耦因果流匹配 | `[B,2,256,1]`（27.9M+24.6M） | **`1–5`** | **`24–48 ms`**；分阶段 `Cache_k` | 消费级 GPU RTF `< 1.0`，EARS-Reverb 实听逼近离线 |

评测与训练去混响模型时，须依据真实度与物理场景合理选取公开基准。下表汇总全领域**八大核心混响与实测 RIR 基准**：

| 国际基准（年份） | 麦数 / 几何与采样率 | 真实 vs 仿真属性 | $T_{60}$ 范围与规模 | 核心指标与选型避坑要点 |
|---|---|---|---|---|
| **REVERB Challenge**（2014，[论文](https://doi.org/10.1186/s13634-016-0306-6)） | 8 麦圆阵（$r=10\ \mathrm{cm}$）；`16 kHz` | 真实会议录音（RealData）+ 3 房实测 RIR 仿真（SimData） | $0.25/0.5/0.7\ \mathrm{s}$；Sim 7.8k 训 / Real 372 测 | CD / FWSegSNR / SRMR / WER；RealData 无干声，只看 SRMR+WER |
| **ACE Challenge**（2016，[数据](https://doi.org/10.5281/zenodo.6257551)） | 6 种异构阵（2～32 麦）；`48 kHz` | **100% 纯真实实测**（7 间真实室 + 真实环境噪） | $0.34$～$1.25\ \mathrm{s}$；700 条实测 RIR（CC BY 4.0） | 盲 $T_{60}$ / DRR 误差与多阵型真实去混响泛化验证 |
| **BUT ReverbDB**（2019，[论文](https://arxiv.org/abs/1811.06795)） | 每室 31 麦（含 8 麦圆阵）；`16/48 kHz` | **100% 纯真实实测**（9 室 + LibriSpeech 真室扬声器重播） | $0.59$～$1.85\ \mathrm{s}$；1,426+ 真实 RIR（CC BY 4.0） | 无需 LDC 许可即可获取阶梯教室/走廊真室重播录音 |
| **dEchorate**（2021，[论文](https://arxiv.org/abs/2104.13168)） | 30 麦（6 组 5 元非均匀线阵）；`48 kHz` | **100% 激光标定实测**（10～11 种可变吸声墙面） | 多吸声档；600～1,800 条早反射精确标注 RIR | 早反射 TOA 检验与房间几何反演；注意单 HDF5 文件 80 GB |
| **Arni**（2022） | 5 测点 + 32 麦 Eigenmike；`48 kHz` | **100% 真实可变声学室**（55 块可编程吸声板） | $0.25$～$1.50\ \mathrm{s}$；26k～132k 条实测 RIR | 边界条件最密集实测库，适合神经声场插值与盲 $T_{60}$ 回归 |
| **Motus**（2021） | 32 通道 Eigenmike（4 阶 HOA）；`48 kHz` | **100% 真实可变家具室**（830 种家具遮挡布局） | $0.50$～$1.50\ \mathrm{s}$；3,320 条高阶球谐 RIR | 球谐声场散射分析与真实家具遮挡去混响检验 |
| **OpenSLR SLR28**（2017，[数据](https://www.openslr.org/28)） | 单麦及多麦（含 REVERB 8 麦）；`8/16 kHz` | 实测多麦 RIR + 60,000 仿真 RIR + 噪声 | 全覆盖；`1.2 GiB` 免登录高速直链（Apache-2.0） | 工业 ASR/去混响默认训练底座，须清洗极端异常长尾 RIR |
| **EARS-Reverb**（2024，[论文](https://arxiv.org/abs/2406.06185)） | 单通道全带宽；**`48 kHz`** | 半合成（100 h 表现力消声人声 $\times$ 聚合多库真实 RIR） | $0.2$～$2.0+\ \mathrm{s}$；聚合 ACE/BUT/Arni/Motus 等 | 现代扩散与因果流匹配（SGMSE+/Stream.FM）48 kHz 主测基准 |

#### 模型失配边界与前置路线精炼（MINT / CR / 倒谱）

| 失配场景 | 物理后果 | 工程对策 |
|---|---|---|
| 有效帧数与 $MK$ 接近 | 正规矩阵 $\mathbf R$ 秩亏或病态过拟合 | 减小 $K$、提高 $\alpha_{\mathrm{dl}}$ 或改用设计矩阵求解 |
| 弱混响或高 SNR 近讲 | 谐波自抵消（长元音/纯音跨过 $\Delta$ 被误减）盖过微弱收益 | 结合混响检测直接旁路 WPE（见[E07-13](#e07-13)） |
| 强加性背景噪声 | 标准 WPE 无噪声项，$\mathbf G$ 与 $\sigma^2$ 均被底噪污染 | 串联下游波束、升格 WPD、用子带卡尔曼或 DNN-WPE |
| 大间距分布式阵列 | 远麦当前直达声落入近麦历史窗导致目标被抹除 | 改用通道专属延迟 $\Delta_m$ 对齐源时刻（见下文） |

**前置路线精炼（MINT / P-MINT / 子带卡尔曼与图 54）**：退回 WPE 之前的经典路线，为何工业量产几乎不用盲 MINT 直接求逆房间脉冲响应？单通道房间响应常含单位圆外非最小相位零点（如 $1-2z^{-1}$），因果直接逆按 $2^n$ 发散。**MINT（[Miyoshi 与 Kaneda，1988](https://www.kanedayyy.jp/asp/pub/sig_ac/MINT1988paper.pdf)）**利用代数 **Bezout 互质定理**：只要 $M\ge 2$ 条长 $L_h$ 的路径多项式 $H_1(z),\dots,H_M(z)$ 无公共零点且逆滤波阶数满足 $L_g \ge \lceil (L_h-1)/(M-1) \rceil$，则广义 Sylvester 卷积矩阵 $\mathbf H_{\mathrm{Sylv}}=[\mathbf H_1,\dots,\mathbf H_M]$ 行满秩，存在有限长因果逆满足 $\sum_{m=1}^M H_m(z)U_m(z)=z^{-d_0}$。**交叉关系（CR）**则利用 $x_i*h_j-x_j*h_i=0$ 盲辨识路径；倒谱加窗在实倒谱取模时丢弃相位，无法还原复信道响应（见[E07-14](#e07-14)）。Sylvester 满秩证明与 CR 零空间推导见[进阶深度手册](../deep-dives/separation-tracking-advanced.md#11-多通道精确逆滤波mint与-sylvester-满秩边界)。

但在真实房间里，盲 MINT 会撞上两堵硬墙：一是**微扰失配**——$4\ \mathrm{kHz}$ 波长仅 $8.6\ \mathrm{cm}$，说话人头动 $2\ \mathrm{cm}$ 或室温波动 $1$～$2^\circ\mathrm{C}$ 引发声速偏移，就会令精确逆彻底失效；二是**近似公共零点底噪灾难**。对双麦稀疏路径 $h_1[n]=\delta[n]+a\delta[n-L]$、$h_2[n]=\delta[n]+b\delta[n-L]$（$u_1+u_2=1$），两路反射只差 $0.01$（$a=0.5,b=0.49$）时，精确逆权重飙至 $u_1=-49,u_2=50$，底噪方差放大 $4901$ 倍（$+36.9\ \mathrm{dB}$）。工程改进路线是 Tikhonov 正则或**部分冲激缩短（P-MINT）**——不再强求把长 RIR 压成单个脉冲，而是最大化前 $50\ \mathrm{ms}$ 早期能量与晚期尾部能量之比（广义瑞利商），抗扰动能力虽大幅提升，仍依赖已知或稳定 RIR 估计，因此工业量产几乎不采用盲 MINT。

如图 54 所示，引入正则 $\varepsilon_{\mathrm{MINT}}=\sigma^2/P_s$ 保留轻微反射（$|r|=0.33$），可将底噪放大压回 $545$ 倍、总均方误差削减约三分之二（手算与音频见[E07-16](#e07-16)、[E07-17](#e07-17)）。

![图54：已知两稀疏路径的逆滤波与噪声代价](../figures/fig54_mint_noise_tradeoff.png)

对照图 54 三面板：图 54(a) 双对数坐标清晰展示了逼近公共零点时精确逆（蓝线）按 $|a-b|^{-2}$ 失控飙升，而正则逆（橙虚线）稳稳封顶；图 54(b) 揭示正则逆以保留少量残余反射为代价换取噪声大降；图 54(c) 在 16 位量化 PCM 音频上实证总误差缩减三分之二。

此外，在强加性底噪与混响共存时，**子带卡尔曼去混响**（以干净历史谱 $\vec s[\ell]=[S[\ell],\dots,S[\ell-L_c+1]]^\top$ 为隐状态、观测 $\vec x[\ell]=\mathbf H[\ell]\vec s[\ell]+\vec v[\ell]$ 显式引入噪声协方差 $\mathbf R_{vv}$）可通过 EM 交替更新房间卷积传递函数 $\mathbf H$ 与语音先验方差，在同一状态空间内联合去混响与降噪；但其对未知移动声源的盲 CTF 辨识较敏感，实务中常退化为下文 WPD 或 DNN-WPE。

#### 分布式通道：先对齐源时刻，再选预测延迟 [★★ 进阶选读]

在桌面级联麦或全屋分布式阵列里，各麦距说话人远近悬殊、传播时差达数十毫秒，**“接收时钟同步”不等于“源时刻对齐”**（时钟频偏与丢包另见[第 13 章 §13.15](13_distributed-enhancement.md#sec-13-15)）。记第 $m$ 麦相对发声时刻的整数帧传播延迟为 $d_m\ge 0$、选定参考通道为 $\mathrm{ref}$，则第 $\ell$ 个接收帧上参考通道源时刻与第 $m$ 通道回退 $\Delta_m$ 帧的历史源时刻分别为：

$$\begin{aligned}
X_m[\ell]&=s[\ell-d_m],\\
i_{\mathrm{ref}}(\ell)&=\ell-d_{\mathrm{ref}},\qquad
i_m^{\mathrm{hist}}(\ell)=\ell-\Delta_m-d_m.
\end{aligned}\tag{7-23}$$

要求所有通道历史严格落后参考直达声至少 $\Delta_0$ 个源帧，令真实源间隔 $b_m=i_{\mathrm{ref}}(\ell)-i_m^{\mathrm{hist}}(\ell)=\Delta_0$，解得通道专属保护延迟与全阵有效帧数边界（[Lohmann 等，ICASSP 2023](https://doi.org/10.1109/ICASSP49357.2023.10096992)）：

$$\begin{aligned}
b_m&=\Delta_m+d_m-d_{\mathrm{ref}},\\
\Delta_m&=\Delta_0+d_{\mathrm{ref}}-d_m.
\end{aligned}\tag{7-24}$$

$$\begin{aligned}
\ell_{\min}&=\max_m(\Delta_m+K-1),\\
T_v&=\max(0,\ T-\ell_{\min}).
\end{aligned}\tag{7-25}$$

若远场参考麦 $d_{\mathrm{ref}}=3$ 帧、近讲辅助麦 $d_m=0$ 帧、期望源间隔 $\Delta_0=3$ 帧，盲套统一 $\Delta_m=3$ 会令真实源间隔塌缩为 $b_m=0$，导致近麦历史恰好装着远麦直达声、目标语音被 $100\%$ 抹除。按式(7-24)给近麦补足至 $\Delta_m=6$ 帧才能避开直达声（见图 70 与[E07-19](#e07-19)）；若某远麦算出 $\Delta_m<0$ 则违背因果性，需调大 $\Delta_0$ 或改选参考麦。

![图70：分布式传播时差下的源时刻对齐与目标误消验证](../figures/fig70_prediction_delays.png)

读图 70 三幅面板（图面局部以 $t$ 标接收帧号）：图 70(a) 标明统一延迟下辅助历史与参考目标撞在同源时刻，校正为 $\Delta_m=6$ 后清晰错开 $3$ 步；图 70(b) 展示同一接收时间轴上统一历史（虚线）与参考脉冲（蓝实线）逐点重合；图 70(c) 实测统一延迟给出 $g=1$、$\mathrm{NMSE}=1.00$（彻底抹除目标），校正后 $g=0$、$\mathrm{NMSE}=0.00$（无损保留目标）。

#### 晚期谱方差的单位：功率衰减率是幅度衰减率的两倍

区别于 WPE 的早期目标语音方差 $\sigma^2_{k,\ell}$，§7.1 介绍的统计谱方差抑制法估计的是**晚期扩散混响统计功率** $\sigma_r^2[k,\ell]$。Polack 统计房间模型（1988）将晚期冲激响应刻画为披着指数衰减外衣的白噪声 $h(t)=b(t)e^{-\gamma_{\mathrm d} t}\mathbf 1_{t\ge 0}$，其中幅度阻尼率 $\gamma_{\mathrm d}=3\ln(10)/T_{60}\ (\mathrm{s}^{-1})$。

衰减 $60\ \mathrm{dB}$ 时，幅度缩至 $10^{-3}$、功率缩至 $10^{-6}$，因此**功率衰减率 $2\gamma_{\mathrm d}$ 恒为幅度衰减率的两倍**（[Habets 等，*IEEE SPL*，2009](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Sep2009.pdf)）：

$$\begin{aligned}
\frac{A_r(\tau,f)}{A_r(0,f)}
&=e^{-\gamma_{\mathrm d}(f)\tau}=10^{-3\tau/T_{60}(f)},\\
\frac{\sigma_r^2(\tau,f)}{\sigma_r^2(0,f)}
&=e^{-2\gamma_{\mathrm d}(f)\tau}=10^{-6\tau/T_{60}(f)}.
\end{aligned}\tag{7-26}$$

离散化到帧移 $H$ 秒的 STFT 网格，每帧无量纲功率衰减因子 $\rho[k]$ 及由干声功率 $\sigma_s^2[k,\ell]$ 驱动的晚期方差递推（起始晚帧 $N_e=\lceil T_e/H\rceil$）与维纳增益为（逐帧手算见[E07-18](#e07-18)）：

$$\begin{aligned}
\rho[k]&=e^{-2\gamma_{\mathrm d}[k]H}=10^{-6H/T_{60}[k]},\\
\sigma_r^2[k,\ell+1]&=\rho[k]\,\sigma_r^2[k,\ell],\qquad
10\log_{10}\rho[k]=-60H/T_{60}[k].
\end{aligned}\tag{7-27}$$

$$\begin{aligned}
\sigma_r^2[k,\ell]&=\rho[k]\,\sigma_r^2[k,\ell-1]
+\bigl(1-\rho[k]\bigr)\,\rho[k]^{N_e}\,\sigma_s^2[k,\ell-N_e],\\
G_{\mathrm{Wiener}}[k,\ell]&=\max\!\left\{
  1-\frac{\hat\sigma_r^2[k,\ell]}{|X[k,\ell]|^2},\;
  G_{\min}\right\}.
\end{aligned}\tag{7-28}$$

#### 联合卷积波束形成 WPD [★★ 进阶选读]

既然 MIMO-WPE 与波束形成在前端紧密配合，**加权功率最小无失真响应（WPD，[Nakatani 与 Kinoshita，2019](https://doi.org/10.1109/LSP.2019.2911179)，[arXiv:1812.08400](https://arxiv.org/abs/1812.08400)）**把“当前帧空间置零”与“历史帧消混响”合并进同一个无失真约束优化，消除了两级串联时后级等权 MPDR 受强语音与残余混响偏置的目标失配。

<a id="fig-150"></a>![图150：联合去混响与波束形成：级联 WPE→MVDR 与单步联合 WPD 对比](../figures/fig150_wpe_mvdr_vs_wpd.png)

对照图 150 看清两者的结构与收益差异：图 150(a) 对比了先盲估 WPE 再做空间波束的两步级联，与把当前帧和过去 $K$ 帧拼成 $M(K+1)$ 维超向量单步求解的联合 WPD。图 150(b) 的 4 麦混响含噪仿真表明，仅开 WPE 主要去除混响：$\Delta\mathrm{SRR}=+20.4\ \mathrm{dB}$、$\Delta\mathrm{SNR}=-0.1\ \mathrm{dB}$、$\Delta\mathrm{SINRR}=+3.8\ \mathrm{dB}$；仅开 MVDR 依次为 $+10.3 / +12.1 / +11.0\ \mathrm{dB}$；级联 WPE→MVDR 推升至 $+21.9 / +12.5 / +15.8\ \mathrm{dB}$，联合 WPD 进一步达到 $+22.9 / +12.6 / +16.0\ \mathrm{dB}$。在 **REVERB Challenge 8 麦真实评测**（[arXiv:1812.08400](https://arxiv.org/abs/1812.08400)）中，无增强 Real Avg WER `18.61%` 经单独 WPE 降至 `13.11%`、经 WPE+MPDR 级联降至 `10.03%`，**统一 WPD 进一步降至 `9.27%`**（Sim FWSSNR `8.18 dB`、Real SRMR `6.64`）。

固定频点 $k$，将当前 $M$ 通道向量 $\vec x_\ell$ 与历史向量 $\vec q_\ell$ 拼成 $\bar{\vec x}_\ell=[\vec x_\ell^\top,\vec q_\ell^\top]^\top\in\mathbb C^{M(K+1)}$，目标导向补零扩展为 $\bar{\vec v}=[\vec v^\top,\vec 0_{MK}^\top]^\top$（约束 $\bar{\vec w}^H\bar{\vec v}=\vec w^H\vec v=1$ 仅锁住当前帧直达方向无失真，放手让历史抽头自由抵消混响尾），在加权时空协方差 $\bar{\mathbf R}=\sum_\ell\bar{\vec x}_\ell\bar{\vec x}_\ell^H/\sigma_\ell^2$ 下求解：

$$\begin{aligned}
&\min_{\bar{\vec w}}\ \bar{\vec w}^H\bar{\mathbf R}\bar{\vec w},\qquad
\text{s.t.}\quad\bar{\vec w}^H\bar{\vec v}=1,
\end{aligned}\tag{7-29}$$

$$\bar{\vec w}_{\mathrm{WPD}}
=\frac{\bar{\mathbf R}^{-1}\bar{\vec v}}
  {\bar{\vec v}^H\bar{\mathbf R}^{-1}\bar{\vec v}}.
\tag{7-30}$$

将 $\bar{\mathbf R}=\begin{bmatrix}\mathbf A&\mathbf B\\\mathbf B^H&\mathbf C\end{bmatrix}$ 与 $\bar{\vec w}=[\vec w^\top,\vec h^\top]^\top$ 分块配方消元，这里 $\mathbf C\in\mathbb C^{MK\times MK}$ 局部指历史自相关 $\mathbf R$、$\mathbf B^H=\mathbf P$。

定义舒尔补 $\mathbf S=\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H$、MIMO-WPE 矩阵 $\mathbf G=\mathbf C^{-1}\mathbf B^H$ 与残差项 $\vec u=\vec h+\mathbf G\vec w$，令梯度关于 $\vec h^*$ 为零消去 $\vec h$，导出核心分解（[Boeddeker 等，2020](https://doi.org/10.1109/ICASSP40776.2020.9054393)；手算见[E07-05](#e07-05)、[E07-07](#e07-07)）：

$$\begin{aligned}
\mathbf B^H\vec w+\mathbf C\vec h&=\vec 0
  \implies \vec h=-\mathbf G\vec w,\\
\bar{\vec w}^H\bar{\mathbf R}\bar{\vec w}
&=\vec w^H\mathbf S\vec w+\vec u^H\mathbf C\vec u,\\
\vec w_\star&=\frac{\mathbf S^{-1}\vec v}{\vec v^H\mathbf S^{-1}\vec v},\qquad
y_\ell=\vec w_\star^H(\vec x_\ell-\mathbf G^H\vec q_\ell).
\end{aligned}\tag{7-31}$$

记住式(7-31)的三条关键边界：第一，**单步无失配加载下**，舒尔补 $\mathbf S$ 精确等于 MIMO-WPE 残差加权协方差，WPD 与“MIMO-WPE 串联加权 MPDR”代数等价；第二，**多轮迭代时两者分道扬镳**——WPD 用波束后的单路纯净目标输出 $|y_\ell|^2$ 刷新方差 $\sigma_\ell^2$，比盲 WPE 用多麦平均更能剔除强干扰污染；第三，若两级各自独立施加对角加载，会漏掉联合舒尔补里的 $\varepsilon\mathbf G_\varepsilon^H\mathbf G_\varepsilon$ 项从而偏离联合解（见[E07-12](#e07-12)）。当未知几何导向矢量 $\vec v$ 时，可结合掩码估计目标协方差构造免特征分解的 Souden 形式 WPD（与[第 5 章 §5.2](05_beamforming.md#sec-5-2)同源），防止导向失配引发高 SNR 目标自消；动态声源下的状态空间联合方案另见 ISCLP-KF（[Dietzen 等，2020](https://doi.org/10.1109/TASLP.2020.2966869)）。

##### WPD 联合卷积波束张量流与可执行伪代码

```text
多麦复谱 X: (F,M,T)
  |--+-> 超级堆叠 X_tilde = [X[l]; Q[l]]: (F, M*(K+1), T_v)
  |--+-> 目标 RTF 补零 U_bar = [v; 0_MK]: (F, M*(K+1))
  |                                              |
  v  外层 IRLS 迭代 (3~5 轮, 用 |s_hat|^2 刷新 σ^2) v
加权时空协方差 Φ = (X_tilde/σ^2) X_tilde^H: (F, D, D), D=M(K+1)
  |
  v  单步闭式求解 (Φ + εI)^-1 U_bar / (U_bar^H (Φ + εI)^-1 U_bar)
统一权重 w_WPD: (F, D) --> 单路增强谱 s_hat = w_WPD^H X_tilde: (F, T_v)
```

对应的纯 NumPy 统一 WPD 求解参考骨架如下：

```python
def wpd_unified_beamformer(X_stft, rtf_v, taps=10, delay=3, iterations=3,
                           alpha_dl=1e-5, floor_rel=1e-10):
    """X_stft: (F, M, T), rtf_v: (F, M) -> 单通道去混响+波束增强谱 (F, T)。"""
    F, M, T = X_stft.shape
    start = delay + taps - 1
    T_v, D = T - start, M * (taps + 1)
    X_tilde = np.zeros((F, D, T_v), dtype=np.complex128)
    X_tilde[:, :M, :] = X_stft[:, :, start:]
    for k_tap in range(taps):
        t0 = start - delay - k_tap
        X_tilde[:, (k_tap + 1) * M : (k_tap + 2) * M, :] = X_stft[:, :, t0 : t0 + T_v]

    U_bar = np.zeros((F, D), dtype=np.complex128)
    U_bar[:, :M] = rtf_v
    s_hat = X_stft[:, 0, start:].astype(np.complex128, copy=True)
    I_D = np.eye(D, dtype=np.complex128)
    for _ in range(iterations):
        pow_ft = np.abs(s_hat) ** 2
        f_floor = np.maximum(np.max(pow_ft, axis=1, keepdims=True) * floor_rel, 1e-18)
        inv_var = 1.0 / np.maximum(pow_ft, f_floor)
        for f in range(F):
            Xt = X_tilde[f]
            Phi = (Xt * inv_var[f][None, :]) @ Xt.conj().T
            Phi = 0.5 * (Phi + Phi.conj().T)
            tr_p = max(float(np.real(np.trace(Phi))), 1e-12)
            Phi_inv_u = np.linalg.solve(Phi + (alpha_dl * tr_p / D) * I_D, U_bar[f])
            denom = float(np.real(np.vdot(U_bar[f], Phi_inv_u)))
            w_f = Phi_inv_u / max(denom, 1e-15)
            s_hat[f] = w_f.conj() @ Xt
    S_out = X_stft[:, 0, :].astype(np.complex128, copy=True)
    S_out[:, start:] = s_hat
    return S_out
```

![图235：批量 WPE、因果滑窗 RLS-WPE 与联合去混响波束形成 WPD 统一流程](../figures/fig235_wpe_rlswpe_wpd_flow.png)

图235把本章三代线性统计去混响闭环并列收束在同一视图下。左栏与中栏分别概括批量 IRLS 离线 WPE 的逆方差迭代以及在线 RLS-WPE 的环形缓冲与静音防爆冻结门控。右栏呈现联合 WPD 将空间置零与历史消尾合并为单步闭式卷积波束的统一框架。

<a name="sec-7-7"></a>

### 7.7 可执行教学基线与复现实验

仓内[第 7 章离线 WPE 教学核心](../codes/chapters/ch07/core/dereverberation.py)提供纯 NumPy `offline_wpe()`，支持 `(F, T)` / `(F, M, T)` 复谱与 `normal` / `design_lstsq` 双求解路径。除 G06 真声外，可试听 $2.25\ \mathrm{s}$、$16\ \mathrm{kHz}$ 单通道稀疏回声合成对照（共增益导出，播放前调低音量）：[干声参考](../codes/chapters/ch07/audio/wpe_dry.wav) ｜ [混响观测](../codes/chapters/ch07/audio/wpe_reverberant.wav) ｜ [离线 WPE 输出](../codes/chapters/ch07/audio/wpe_output.wav)。

复现本章经典实验、音频只读校验与前沿微玩具：

```bash
.venv/bin/python -m codes.chapters.ch07.chapter07_experiments
.venv/bin/python -m codes.chapters.ch07.examples.mint_teaching_demo --check
.venv/bin/python -m codes.chapters.ch07.examples.generate_delay_audio --check
.venv/bin/python micro_toys/toy08_wpe_irls_guard.py --mode real
.venv/bin/python micro_toys/toy18_flow_matching_ode.py --verify
```

**低残差不等于保住目标**：对连续六帧恒定复谱 $1+0\mathrm{j}$ 运行 $K=2,\Delta=1$ 零加载 WPE，最小范数解 $\vec g=[1/2,1/2]^\top$ 会把后四帧残差压到 $10^{-16}$，无混响输入反被彻底抹消。上线前须联合检查停顿压制与有声段保真（开源审计见[WPE 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#wpe)）。

<a name="sec-7-8"></a>

### 7.8 保护延迟与预测抽头数的参数换算

设 STFT 帧移为 $H\ \mathrm{ms}$，最近预测帧起点早 $\Delta H$，最远抽头滞后 $(\Delta+K-1)H$。以 $32\ \mathrm{ms}$ 窗、$8\ \mathrm{ms}$ 帧移、$\Delta=6,K=10$ 为例，历史窗起点跨越 $48$～$120\ \mathrm{ms}$。调参须破除两项误区：一是**帧起点间隔 $\ne$ 无重叠隔离带**（$\Delta=3$ 仍有 $8\ \mathrm{ms}$ 波形重叠）；二是**历史回溯跨度 $\ne$ 未来算法延迟**，缓存过去不增加流式等待，真正产生等待的是 STFT 攒帧与未来上下文。

工程调参遵循**先扫 $\Delta$ 保近讲底线、再按句长与算力选 $K$**。不同场景的推荐起点配置如下（$16\ \mathrm{kHz}$、$N=512$ 窗、$H=128$ 帧移 $=8\ \mathrm{ms}$）：

| 典型声学场景 | $T_{60}$ 与麦数 $M$ | 推荐 $\Delta$ / $K$ | 在线遗忘 $\alpha$ 与加载 $\alpha_{\mathrm{dl}}$ | 备注与切换条件 |
|---|---|---:|---|---|
| 客厅智能音箱 | $0.3$～$0.5\ \mathrm{s}$，$M=4$ | $\Delta=3,\ K=8$ | $\alpha=0.995,\ \alpha_{\mathrm{dl}}=10^{-5}$ | 短唤醒词优先改用 DNN-WPE |
| 大型会议室 Bar | $0.6$～$0.9\ \mathrm{s}$，$M=8$ | $\Delta=3,\ K=10$ | $\alpha=0.995,\ \alpha_{\mathrm{dl}}=10^{-5}$ | 强噪场景升格 WPD 或接 SpatialNet |
| 移动说话人通话 | $0.4$～$0.8\ \mathrm{s}$，$M=2$～$4$ | $\Delta=3,\ K=8$ | $\alpha=0.988,\ \alpha_{\mathrm{dl}}=10^{-4}$ | 降低 $\alpha$ 提速追踪，配静音冻结 |
| 极端大厅单麦精修 | $1.0$～$1.8\ \mathrm{s}$，$M=1$ | $\Delta=3,\ K=24$ | 离线或生成式精修 | 极低 DRR 改用 StoRM / Stream.FM 并核查 WER |

由于真实房间高频混响衰减远快于低频，逐频求解的 WPE 常采用**分频带非均匀阶数 $K[k]$** 成倍削减内存与 $O(D^3)$ 分解开销（手算见[E07-21](#e07-21)）：

| 阶数分配（$M=8,\ F=257$，`complex128`） | 频带配置 | 全频 $\mathbf R$ 内存 | $\sum_k D[k]^3$ 代理 |
|---|---|---:|---:|
| 全频统一高阶 | $257$ 点统一 $K=12\ (D=96)$ | $36.14\ \mathrm{MiB}$ | $227\,377\,152$ |
| 三频带非均匀 $K[k]$ | 低 $65$ 点 $12$、中 $64$ 点 $8$、高 $128$ 点 $4$ | $15.14\ \mathrm{MiB}$（省 $58.11\%$） | $78\,479\,360$（省 $65.48\%$） |

<a name="sec-7-9"></a>

### 7.9 研究方向

| 前沿方向 | 代表工作 | 核心机制与选型边界 |
|---|---|---|
| 可学习步长与房间嵌入 | MetaAF-WPE（[仓库](https://github.com/adobe-research/MetaAF)）、`rir-encoder`（[arXiv:2606.09557](https://arxiv.org/abs/2606.09557)） | 元学习循环网替代手工 $\alpha$，对比房间嵌入经 FiLM 调制恢复网；移植注意未共轭约定 |
| 单麦虚拟麦与多麦联合 | VACE-WPE（[Yang 与 Chang，2022](https://doi.org/10.1109/TASLP.2022.3205752)）、USDnet++（[Interspeech 2026](https://doi.org/10.21437/Interspeech.2026-2044)） | 虚拟第二通道辅助单麦 WPE 或端到端多麦联合增强；方差分支宜锚定物理观测 |
| 一步与因果流式生成 | MeanFlowSE（[arXiv:2509.14858](https://arxiv.org/abs/2509.14858)）、Stream.FM（[arXiv:2512.19442](https://arxiv.org/abs/2512.19442)）、SBM（[arXiv:2510.16834](https://arxiv.org/abs/2510.16834)）、Autonomous RF（[arXiv:2606.20001](https://arxiv.org/abs/2606.20001)） | 将生成式去混响推进至 1–5 NFE 与 $20$～$48\ \mathrm{ms}$ 因果流式；须双口径评测并加 WER 门控，2024–2027 持续动态见[活体生态年鉴 §1.2](../ecosystem/frontiers.md#12-九大前沿研究方向速览20242027) |

弱混响近讲场景允许旁路 WPE；当房间里同时有两位以上说话人开口时，进入下一章[第 8 章 · 语音分离](08_speech-separation.md)。

<a name="sec-7-10"></a>

### 7.10 常见错误与练习

#### 五项常见错误

1. **误设保护延迟 $\Delta=0$**：当前帧直接进入回归器，允许 $G[0]=1$ 把目标语音彻底消光，远不止“多减一点直达声”；
2. **脱离句长盲目拉大 $K$**：在短口令或多麦设置下让 $MK$ 逼近有效帧数，引发欠定过拟合；
3. **试图压制早期反射**：缩减 $\Delta$ 到 $1$ 帧会切伤元音共振峰并让声音发瘪干裂；
4. **把 WPE 当加性降噪器**：标准 WPE 不含加性底噪项，强环境噪会污染 $\mathbf R$ 与 $\sigma^2$；
5. **在干声近讲场景强开 WPE，或把纯生成式去混响不测 WER 直接上线**：近讲无尾音时线性预测会引入谐波自抵消，而极低 DRR 下的纯扩散模型可能带来高 DNSMOS 却崩坏 WER 的音素幻觉。

#### 练习 7-1（自测五题）

**1.** 默写单通道 WPE 模型并解释保护延迟 $\Delta$ 与预测阶数 $K$ 的物理分工。

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>查看核对要点</summary>

**核对要点**：如式(7-1)所示，当前观测谱拆为希望保留的早期成分 $E[\ell]$ 与历史预测的晚期混响 $\hat r[\ell]$。$\Delta$ 为保护延迟，跳过紧邻的 $\Delta-1$ 帧以保护直达声与约 $30$～$50\ \mathrm{ms}$ 早期反射；$K$ 为参与回归的历史帧数，决定覆盖的晚期拖尾跨度。
</details>

**2.** 取 $\Delta=2$、$K=2$、当前帧 $\ell=10$ 时，预测器读取哪几帧、跳过哪几帧？

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>查看核对要点</summary>

**核对要点**：读取第 $8$、$7$ 帧作为历史回归量；跳过处于保护区的第 $9$ 帧，且不使用当前第 $10$ 帧作为输入。
</details>

**3.** 写出最大似然交替优化的两步，以及固定 $\sigma^2$ 时的正规方程与加载策略。

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>查看核对要点</summary>

**核对要点**：第一步固定正方差 $\sigma^2$，按式(7-8)累加 $\mathbf R$ 与 $\vec r$ 并求解 $\mathbf R\vec g=\vec r$（工程上常按式(7-9)施相对对角加载，或按式(7-15)做直接设计矩阵分解）；第二步固定滤波器算残差 $E[\ell]$，按式(7-10)用 $\max\{|E[\ell]|^2,\sigma_{\min}^2\}$ 更新时变方差并防除零。
</details>

**4.** 在线递推 WPE 面临哪两类统计与数值困难？应如何防护？

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>查看核对要点</summary>

**核对要点**：遗忘因子 $\alpha$ 过小会放大统计方差，过大则在声源移动后滞留旧路径；此外，RLS 逆矩阵递推式(7-20)在长静音下按 $\alpha^{-\ell}$ 指数膨胀，复声时微弱非零历史可能触发极大增益与首字爆音。应在停顿段启用式(7-21)的能量门控冻结与凸对角回拉，并配因果方差地板 $\sigma_{\min}^2$。
</details>

**5.** 神经网络可以放在 WPE 前、后或内部吗？依据是什么？

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>查看核对要点</summary>

**核对要点**：逐通道独立改写复谱或波形的网络会破坏跨麦相位，通常置于多通道 WPE 与波束形成之后；仅预测跨麦共享方差 $\sigma^2$ 或掩码的网络（如式(7-22) DNN-WPE）保持线性滤波结构，可安全嵌入解析 WPE 内部，同时需核查其输入是否含未来帧前瞻。
</details>

**分层练习导航（原地保留全部 21 道标准题号 `E07-01`～`E07-21`）**

| 层级 | 对应题号 | 涵盖核心能力与对应正文 |
|---|---|---|
| **基础巩固与核心推导** | `E07-01`～`E07-11` | 帧索引与维数、复共轭、对角加载、批处理非因果、WPD 与舒尔补验证、共享方差、复数正规方程、功率地板/平滑、滞后置换、RLS 批量等价（§7.1～§7.6） |
| **★ 进阶诊断、反例与跨章延伸** | `E07-12`～`E07-21` | 联合 vs 独立加载偏差、周期纯音自抵消、实倒谱相位模糊、QR/SVD 条件数、MINT 噪声权衡与音频（§7.6 图 54）、$T_{60}$ 衰减、分布式源时刻对齐（§7.6 图 70）、长静音爆音与 AEC/NLP/WPE 级联及 $K[k]$ 预算 |

运行 `.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_enhancement` 可一键复算 E07-01～E07-05（实现见[跨章增强练习模块](../codes/chapters/ch00/cross_chapter/exercises_enhancement.py)）；E07-06 见[分步练习模块](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py)，E07-07 见[结构练习模块](../codes/chapters/ch00/cross_chapter/enhancement_structure_exercises.py)，E07-08～E07-21 统一由 `.venv/bin/python -m codes.chapters.ch07.chapter07_experiments` 运行。

<a id="e07-01"></a>

#### E07-01：有效帧与矩阵尺寸

$2$ 通道、共 $12$ 帧、$\Delta=3$、$K=2$、帧移 $8\ \mathrm{ms}$，采用零起始帧号。首个有效帧索引、有效帧总数与历史回归向量维数分别是多少？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-01">
<summary>查看思路提示与独立解答（卷三 · E07-01）</summary>

- **思考切入点**：先找出同时拥有 $\ell-\Delta$ 至 $\ell-\Delta-K+1$ 全部非负历史帧的最小帧号 $\ell_{\min}=\Delta+K-1$，再统计有效帧数 $T-\ell_{\min}$ 与堆叠回归向量维数 $MK$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-01](../solutions/exercises/ch07.md#e07-01)
</details>

<a id="e07-02"></a>

#### E07-02：复共轭写反会怎样？

令 $G=0.5+0.25\mathrm{j}$，首帧 $X_0=1$，后续帧按理想一阶过程生成 $X_\ell=G^*X_{\ell-1}$。取 $12$ 帧、单抽头 $K=1$、延迟 $\Delta=1$、$1$ 次无加载离线求解，核对有效帧残差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-02">
<summary>查看思路提示与独立解答（卷三 · E07-02）</summary>

- **思考切入点**：先按预测式 $\hat X_\ell=g^* X_{\ell-1}$ 核对复数正规方程中 $r=\sum w_\ell q_\ell X_\ell^*$ 的共轭位置，观察若把预测端或相关端的共轭写反为何无法令有效帧残差归零。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-02](../solutions/exercises/ch07.md#e07-02)
</details>

<a id="e07-03"></a>

#### E07-03：加载修复了什么？

给定秩亏正规矩阵 $\mathbf R=\begin{bmatrix}1&1\\1&1\end{bmatrix}$ 与互相关 $\vec r=[1,1]^\top$，按式(7-9)施加相对加载 $\alpha_{\mathrm{dl}}=0.1$，即 $\mathbf R+0.1\operatorname{tr}(\mathbf R)\mathbf I_2/2$，求加载前后的特征值、条件数与闭式解。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-03">
<summary>查看思路提示与独立解答（卷三 · E07-03）</summary>

- **思考切入点**：给对称矩阵 $\mathbf R$ 加上 $\varepsilon\mathbf I_2$ 会把全部特征值整体平移 $+\varepsilon$ 且不改变特征向量；先算出加载前后的两个特征值与条件数，再求解 $(\mathbf R+\varepsilon\mathbf I_2)\vec g=\vec r$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-03](../solutions/exercises/ch07.md#e07-03)
</details>

<a id="e07-04"></a>

#### E07-04：预测只用历史，为什么仍会读到未来？

取单频点四帧复谱输入：序列 A 为 $[1,1,1,1]$，序列 B 仅将末帧改为 $[1,1,1,2]$。在 $K=1$、$\Delta=1$、$1$ 次无加载离线迭代且初始方差取 $|X_\ell|^2$ 的设置下，对比两者在零起始第 $1$ 帧的输出残差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-04">
<summary>查看思路提示与独立解答（卷三 · E07-04）</summary>

- **思考切入点**：虽然预测本身只乘过去帧 $X_{\ell-1}$，但离线批量 WPE 用整段全部有效帧共同累计 $R$ 与 $r$；分别算出序列 A 与序列 B 的全局系数 $g$，再代入第 $1$ 帧核对残差变化。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-04](../solutions/exercises/ch07.md#e07-04)
</details>

<a id="e07-05"></a>

#### E07-05：WPD 的历史权重什么时候不为零？

按式(7-29)与式(7-30)，将当前两麦与一个延迟历史块拼成四维向量，扩展导向约束取 $\bar{\vec v}=[1,1,0,0]^\top$。给定正定加权协方差矩阵（特征值为 $1,1,1,3$）：

$$\bar{\mathbf R}=\begin{bmatrix}
2&0&1&0\\
0&1&0&0\\
1&0&2&0\\
0&0&0&1
\end{bmatrix},$$

求满足 $\bar{\vec w}^\top\bar{\vec v}=1$ 的最小功率权重 $\bar{\vec w}$，并与强制历史权重为零的纯空间波束对比目标功率。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-05">
<summary>查看思路提示与独立解答（卷三 · E07-05）</summary>

- **思考切入点**：先求分块矩阵 $\bar{\mathbf R}$ 的逆矩阵 $\bar{\mathbf R}^{-1}$ 并代入线性约束最小功率解 $\bar{\vec w}=\bar{\mathbf R}^{-1}\bar{\vec v}/(\bar{\vec v}^\top\bar{\mathbf R}^{-1}\bar{\vec v})$，观察当前与历史的非零互相关如何激活历史权重并压低输出功率。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-05](../solutions/exercises/ch07.md#e07-05)
</details>

<a id="e07-06"></a>

#### E07-06：共享 WPE 功率为什么除以通道数？

固定单频点、单帧与预测系数（不开跨帧平滑），设两通道复残差为 $E_1=1+\mathrm{j}$、$E_2=2$。按球形模型 $\vec E\sim\mathcal{CN}(\vec 0,\sigma^2\mathbf I_M)$ 手算共享方差 $\hat\sigma^2$，再对比“仅将第 $2$ 通道放大 $2$ 倍”与“全阵列共同放大 $2$ 倍”的差异。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-06">
<summary>查看思路提示与独立解答（卷三 · E07-06）</summary>

- **思考切入点**：写出 $M$ 维球形复高斯密度对 $\sigma^2$ 的负对数似然 $\frac{1}{\sigma^2}\|\vec E\|_2^2+M\ln\sigma^2$ 并令导数为零得出分母 $M$，再检查单通道缩放与全阵列等比缩放各自如何改变该跨麦均方。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-06](../solutions/exercises/ch07.md#e07-06)
</details>

<a id="e07-07"></a>

#### E07-07：把 WPD 拆成 WPE 与加权 MPDR，为什么还会得到同一个答案？

沿用 [E07-05](#e07-05) 的四维正定协方差矩阵，固定所有帧方差 $\sigma_\ell^2>0$ 且不加对角加载。结合正文 [§7.6 式(7-31)](#sec-7-6) 的分块配方与舒尔补分解，核验残差协方差与舒尔补的恒等关系，并代入具体数字与单帧快照复算。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-07">
<summary>查看思路提示与独立解答（卷三 · E07-07）</summary>

- **思考切入点**：将 $\bar{\mathbf R}$ 按当前与历史分成 $2\times 2$ 块 $[\mathbf A,\mathbf B;\mathbf B^H,\mathbf C]$，先算出最小均方预测阵 $\mathbf G=\mathbf C^{-1}\mathbf B^H$ 与舒尔补 $\mathbf S=\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H$，再验证二级加权 MPDR 与联合 WPD 权重完全重合。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-07](../solutions/exercises/ch07.md#e07-07)
</details>

<a id="e07-08"></a>

#### E07-08：复数加权求解与加载后的正交性

本题及后续 E07-09～E07-21 统一通过 `.venv/bin/python -m codes.chapters.ch07.chapter07_experiments` 运行，实现见[第 7 章实验脚本](../codes/chapters/ch07/chapter07_experiments.py)。

两麦、单抽头 $K=1$、$\Delta=3$，共六帧（$\ell=0,\dots,5$）。前 $3$ 帧两麦观测依次为 $[1,0]^\top$、$[0,1]^\top$、$[1,\mathrm{j}]^\top$；有效帧 $\ell=3,4,5$ 第 $1$ 麦观测依次为 $0$、$-\mathrm{j}/2$、$3$（第 $2$ 麦全为 $0$）。固定逆方差权重 $w=[1,2,1]$，求解预测第 $1$ 麦的两维滤波器 $\vec g$，并比较无加载与绝对加载 $\varepsilon=1$ 的残差及正交性。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-08">
<summary>查看思路提示与独立解答（卷三 · E07-08）</summary>

- **思考切入点**：先按有效帧 $\ell=3,4,5$ 与对应历史帧 $\ell-3$ 累计复数加权正规矩阵 $\mathbf R=\sum w_\ell\vec q_\ell\vec q_\ell^H$ 与 $\vec r=\sum w_\ell\vec q_\ell X_{1,\ell}^*$，再检验残差加权内积 $\sum w_\ell\vec q_\ell e_\ell^*$ 在无加载与加 $\varepsilon\mathbf I_2$ 时是否归零。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-08](../solutions/exercises/ch07.md#e07-08)
</details>

<a id="e07-09"></a>

#### E07-09：功率地板和平滑是否仍在最小化原目标？

固定两帧残差能量 $a=[1,9]$，考察式(7-6)的方差子目标 $\mathcal J(\sigma^2)=\sum_{\ell=1}^2(a_\ell/\sigma_\ell^2+\ln\sigma_\ell^2)$ 在无约束更新、功率地板 $\sigma_{\min}^2=2$ 与跨帧均值平滑下的取值，并检验 $a_1=0$ 时的发散行为。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-09">
<summary>查看思路提示与独立解答（卷三 · E07-09）</summary>

- **思考切入点**：先令 $\partial\mathcal J/\partial\sigma_\ell^2=0$ 求出无约束闭式极小点 $\sigma_\ell^2=a_\ell$，再分别代入功率地板与均值平滑后的方差计算 $\mathcal J$ 值增量，并检验 $a_1=0,\sigma_1^2\to 0^+$ 时 $\ln\sigma_1^2$ 的下界发散行为。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-09](../solutions/exercises/ch07.md#e07-09)
</details>

<a id="e07-10"></a>

#### E07-10：换了历史顺序，为什么矩阵尺寸仍对而结果错了？

两通道采用零起始编号 $m=0,1$，构造标签观测 $X_m[\ell]=10m+\ell$。在 $\ell=5$、$\Delta=2,K=3$ 下，给定滞后帧优先的系数向量 $\vec g=[1,\ \mathrm{j},\ 2,\ -\mathrm{j},\ 0,\ 1]^\top$。对比滞后优先、历史与系数同步重排为通道优先，以及仅重排历史而沿用旧系数三种结果。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-10">
<summary>查看思路提示与独立解答（卷三 · E07-10）</summary>

- **思考切入点**：先分别写出滞后优先与通道优先两种展平方式下的 $6$ 维历史向量 $\vec q$，确认同步置换 $\mathbf P\vec q$ 与 $\mathbf P\vec g$ 保持内积 $\vec g^H\vec q$ 不变，而只换 $\vec q$ 顺序会令滞后抽头错乘到另一通道与时刻。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-10](../solutions/exercises/ch07.md#e07-10)
</details>

<a id="e07-11"></a>

#### E07-11：递推统计等价于哪一个批量问题？

沿用 §7.4 的三帧序列 $q=[1,2,1]$、$X=[0.8,1.6,1]$、$\sigma_\ell^2=1$、$\alpha=1/2$、无加载，但改为非零初始先验 $R_0=2,r_0=1$（初始抽头 $g_0=1/2$）。求第 $3$ 步等价批量统计量、三步先验输出，以及两帧零历史下继续遗忘与冻结统计的差异。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-11">
<summary>查看思路提示与独立解答（卷三 · E07-11）</summary>

- **思考切入点**：展开三步递推 $R_\ell=\alpha R_{\ell-1}+|q_\ell|^2/\sigma_\ell^2$ 与 $r_\ell=\alpha r_{\ell-1}+q_\ell X_\ell^*/\sigma_\ell^2$ 写出初始先验与各帧的指数遗忘权重，再检验零历史帧上继续乘 $\alpha$ 为何保持比值 $g=r/R$ 不变却缩小矩阵范数。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-11](../solutions/exercises/ch07.md#e07-11)
</details>

<a id="e07-12"></a>

#### E07-12：整块加载后，后级协方差少了哪一项？

沿用 [E07-07](#e07-07) 的 $\mathbf A=\mathbf C=\operatorname{diag}(2,1)$、$\mathbf B=\operatorname{diag}(1,0)$、$\vec v=[1,1]^\top$，对四维联合矩阵整块施加对角加载 $\bar{\mathbf R}+\varepsilon\mathbf I_4$（$\varepsilon=1$）。推导已加载舒尔补 $\mathbf S_\varepsilon$ 与残差经验协方差 $\mathbf R_z$ 的精确差项，并比较波束权重差异。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-12">
<summary>查看思路提示与独立解答（卷三 · E07-12）</summary>

- **思考切入点**：先把已加载预测阵 $\mathbf G_\varepsilon=(\mathbf C+\varepsilon\mathbf I)^{-1}\mathbf B^H$ 代入残差经验协方差 $\mathbf R_z=\mathbf A-\mathbf B\mathbf G_\varepsilon-\mathbf G_\varepsilon^H\mathbf B^H+\mathbf G_\varepsilon^H\mathbf C\mathbf G_\varepsilon$，再与已加载舒尔补 $\mathbf S_\varepsilon=\mathbf A+\varepsilon\mathbf I-\mathbf B(\mathbf C+\varepsilon\mathbf I)^{-1}\mathbf B^H$ 相减分离出精确差项。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-12](../solutions/exercises/ch07.md#e07-12)
</details>

<a id="e07-13"></a>

#### E07-13：拖尾减少时，持续目标还保住了吗？

构造 $2\ \mathrm{s}$、$16\ \mathrm{kHz}$ 单声道信号：目标 $s[n]$ 为幅度 $0.12$ 的 $1\ \mathrm{kHz}$ 纯音，仅在 $[0.25,1.0)\ \mathrm{s}$ 发声（首尾 $20\ \mathrm{ms}$ 平方正弦淡入淡出）。含尾声观测 $x[n]$ 由延迟 $512$ 点（$32\ \mathrm{ms}$）的一阶反馈梳状滤波器生成：

$$\begin{aligned}
d[n]&=0.65x[n-512],\\
x[n]&=s[n]+d[n],\\
s_{\mathrm{oracle}}[n]&=x[n]-d[n].
\end{aligned}\tag{7-32}$$

采用 $512$ 点周期汉宁窗、$128$ 点帧移、`center=True`（共 $251$ 帧），设 $K=1,\Delta=4$、迭代 $3$ 次、相对加载 $10^{-6}$、地板 $10^{-5}$、无平滑，同时考核尾声衰减与稳态保真度。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-13">
<summary>查看思路提示与独立解答（卷三 · E07-13）</summary>

- **思考切入点**：先比较 $1\ \mathrm{kHz}$ 持续纯音的自相关长度与保护间隔 $\Delta=4$ 帧（$32\ \mathrm{ms}$），解释稳态段相距 $32\ \mathrm{ms}$ 的过去帧为何与当前纯音仍高度相干，从而使线性预测把目标稳态段连同尾音一并抵消。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-13](../solutions/exercises/ch07.md#e07-13)
</details>

<a id="e07-14"></a>

#### E07-14：实倒谱相同，为什么仍不能恢复相位？

设两条因果一阶实 FIR 路径为最小相位 $h_1=[1,\ 1/2]$ 与最大相位 $h_2=[1/2,\ 1]$，各补零至 $8$ 点做 DFT。证明两者的 $8$ 点对数功率实倒谱完全相同，并核对 $\Omega_{\mathrm{d}}=0,\pi/2,\pi$ 处的复数频响差异。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-14">
<summary>查看思路提示与独立解答（卷三 · E07-14）</summary>

- **思考切入点**：先验证 $h_2$ 是 $h_1$ 的时间翻转，即 $H_2(\Omega_{\mathrm d})=e^{-\mathrm j\Omega_{\mathrm d}}H_1^*(\Omega_{\mathrm d})$，由此推出两者幅度谱平方 $|H(\Omega_{\mathrm d})|^2$ 与对数功率实倒谱完全一致，但复相位响应不同。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-14](../solutions/exercises/ch07.md#e07-14)
</details>

<a id="e07-15"></a>

#### E07-15：原设计满秩，为什么正规方程回退也救不回来？

给定两行等权（$w_\ell=1$）实数回归矩阵与目标向量，取微扰元 $\eta=10^{-9}$、零对角加载，按 §7.3 构造行 $\sqrt{w_\ell}\vec q_\ell^H$ 与目标 $\sqrt{w_\ell}X_\ell^*$：

$$\mathbf A=\begin{bmatrix}1&1\\0&\eta\end{bmatrix},\qquad
\vec b=\begin{bmatrix}0\\-\eta\end{bmatrix}.$$

在 IEEE 754 双精度运算下，对比正规方程路径 `normal` 与直接设计矩阵路径 `design_lstsq` 的求解结果。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-15">
<summary>查看思路提示与独立解答（卷三 · E07-15）</summary>

- **思考切入点**：先算出原矩阵 $\mathbf A$ 的条件数量级与正规矩阵 $\mathbf A^\top\mathbf A$ 中 $1+\eta^2$ 的取值，对照 IEEE 754 双精度机器精度 $\varepsilon_{\mathrm{mach}}\approx 2.22\times 10^{-16}$，观察 $\eta^2=10^{-18}$ 如何在构成 $\mathbf A^\top\mathbf A$ 时被彻底舍入抹平。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-15](../solutions/exercises/ch07.md#e07-15)
</details>

<a id="e07-16"></a>

#### E07-16：MINT 近似公共零点噪声放大与受限正则逆的权衡

单声源经两条已知稀疏 FIR 路径 $h_1[n]=\delta[n]+a\delta[n-L]$、$h_2[n]=\delta[n]+b\delta[n-L]$（$L>0$ 为公共反射延迟采样数）到达两支麦克风，各麦在路径之后叠加独立、方差均为 $\sigma^2$ 的底噪。限制零阶实权重满足直达无失真约束 $u_1+u_2=1$：

1. 对无正则化的精确逆（要求残留反射 $au_1+bu_2=0$），对比零点分离良好（$a=0.5,b=-0.5$）、近似公共零点（$a=0.5,b=0.49$）与精确公共零点（$a=b=0.5$）下的噪声方差放大倍数 $\|\vec u\|_2^2$ 与路径扰动敏感度；
2. 对 $a=0.5,b=0.49$ 引入正则化权重 $\varepsilon_{\mathrm{MINT}}\ge 0$ 最小化反射—噪声权衡目标，求闭式解并证明 $\varepsilon_{\mathrm{MINT}}=\sigma^2/P_s$ 时与总体均方误差（MSE）精确等价。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-16">
<summary>查看思路提示与独立解答（卷三 · E07-16）</summary>

- **思考切入点**：由 $u_1+u_2=1$ 与 $au_1+bu_2=0$ 解出 $u_1=-b/(a-b)$、$u_2=a/(a-b)$ 观察分母 $|a-b|\to 0$ 如何令 $\|\vec u\|_2^2$ 剧烈膨胀；第 2 题用 $u_2=1-u_1$ 消元化为一元二次函数求极小点，并与输出总均方误差公式逐项比对。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-16](../solutions/exercises/ch07.md#e07-16)
</details>

<a id="e07-17"></a>

#### E07-17：精确逆与受限正则逆的六个PCM文件

将 [E07-16](#e07-16) 的双麦模型落到可听的 $16\ \mathrm{kHz}$ 合成音频：干净源 $s[n]$ 长 $32000$ 点（$2.0\ \mathrm{s}$），由四个零初相余弦音（$200,500,900,1200\ \mathrm{Hz}$，幅度各 $0.05$）叠加而成，首尾 $320$ 点加平方正弦淡入淡出，末尾补 $512$ 点零以容纳完整反射尾（总长 $32512$ 点）。两麦反射位于延迟 $512$ 点处（$a=0.5$，$b=-0.5$ 或 $0.49$），路径后叠加独立等概取 $\pm\sqrt{5\times 10^{-7}}$ 的双极性拉德马赫底噪：

$$\begin{aligned}
x_1[n]&=s[n]+0.5s[n-512]+\nu_1[n],\\
x_2[n]&=s[n]+b s[n-512]+\nu_2[n],\\
y[n]&=u_1x_1[n]+u_2x_2[n],\\
u_1+u_2&=1.
\end{aligned}\tag{7-33}$$

在稳态窗口 $[2400,29600)$（$27200$ 点，不做增益或时移拟合）上对比总体理论 MSE、有限样本浮点 MSE 与实际读回的 16 位量化音频（PCM）MSE。

配套试听（随仓合成 PCM，按顺序对听）：

- [源参考](../codes/chapters/ch07/mint_audio/mint_reference.wav)
- [反射系数差为1的双麦观测](../codes/chapters/ch07/mint_audio/mint_well_array.wav)
- [反射系数差为0.01的双麦观测](../codes/chapters/ch07/mint_audio/mint_near_array.wav)
- [差为1的精确逆输出](../codes/chapters/ch07/mint_audio/mint_well_exact.wav)
- [差为0.01的精确逆输出](../codes/chapters/ch07/mint_audio/mint_near_exact.wav)
- [差为0.01的受限正则输出](../codes/chapters/ch07/mint_audio/mint_near_regularized.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch07/mint_audio/MANIFEST.json)。


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-17">
<summary>查看思路提示与独立解答（卷三 · E07-17）</summary>

- **思考切入点**：先算出四音叠加信号的解析均方功率 $P_s=\sum A_i^2/2$，再将 E07-16 求出的各组 $(u_1,u_2)$ 代入残留反射与放大底噪之和算出理论 MSE，并与稳态切片上的浮点和 16 位量化 WAV 实测值对照。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-17](../solutions/exercises/ch07.md#e07-17)
</details>

<a id="e07-18"></a>

#### E07-18：0.6 s的T60如何换成8 ms的功率衰减？

固定混响时间 $T_{60}=0.6\ \mathrm{s}$、采样率 $f_s=16000\ \mathrm{Hz}$、帧移 $128$ 点，初始归一化晚期谱方差取 $1$，计算声源停止后的单帧及第 $10,25,75$ 帧自由指数功率衰减与幅度衰减。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-18">
<summary>查看思路提示与独立解答（卷三 · E07-18）</summary>

- **思考切入点**：先算出单帧时长 $\Delta t=H/f_s=8\ \mathrm{ms}$ 以及 $T_{60}$ 对应的总帧数 $T_{60}/\Delta t$，再由功率在 $T_{60}$ 内衰减 $10^{-6}$（$-60\ \mathrm{dB}$）求出单帧功率衰减因子 $10^{-6\Delta t/T_{60}}$，幅度衰减则取其平方根。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-18](../solutions/exercises/ch07.md#e07-18)
</details>

<a id="e07-19"></a>

#### E07-19：分布式传播时差下的源时刻对齐与六个 PCM 波形对照

本题分两步剖析分布式阵列中“接收时钟同步 $\ne$ 源时刻对齐”的机理：

1. **离散帧索引手算**：沿用 §7.6 式(7-23)，设脉冲源仅在 $s[0]=s[4]=1$ 非零，远场参考麦 $d_{\mathrm{ref}}=3$、近讲辅助麦 $d_m=0$、期望源间隔 $\Delta_0=3$。在有效帧 $\ell=6,7,8,9$ 上对比统一延迟 $\Delta_m=3$ 与修正延迟 $\Delta_m=6$ 的单抽头拟合残差；
2. **连续脉冲串波形核验**：构造 $16\ \mathrm{kHz}$ 脉冲串，周期 $1536$ 点（$96\ \mathrm{ms}$），每周期在 $[0,128)$ 与 $[512,640)$ 放置 $500\ \mathrm{Hz}$ 平方正弦包络脉冲，共 $21$ 周期；参考远麦晚到 $384$ 点（$24\ \mathrm{ms}$）。对比统一历史 $q_{\mathrm c}[n]=x_m[n-384]$ 与修正历史 $q_{\mathrm a}[n]=x_m[n-768]$ 的实测误差。

配套试听（随仓合成 PCM，按顺序对听）：

- [接收时轴上的参考目标](../codes/chapters/ch07/delay_audio/delay_reference.wav)
- [双通道观测：参考在前、辅助在后](../codes/chapters/ch07/delay_audio/delay_array.wav)
- [统一延迟的辅助历史](../codes/chapters/ch07/delay_audio/delay_common_history.wav)
- [修正延迟的辅助历史](../codes/chapters/ch07/delay_audio/delay_aligned_history.wav)
- [统一延迟的一参数拟合残差](../codes/chapters/ch07/delay_audio/delay_common_residual.wav)
- [修正延迟的一参数拟合残差](../codes/chapters/ch07/delay_audio/delay_aligned_residual.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch07/delay_audio/MANIFEST.json)。


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-19">
<summary>查看思路提示与独立解答（卷三 · E07-19）</summary>

- **思考切入点**：先把远场参考麦与近讲辅助麦的接收时间轴都折算回同一个声源发声时刻 $t_{\mathrm{src}}=\ell-d_m$，检验统一延迟 $\Delta_m=3$ 为何错把辅助麦的同源直达脉冲当成晚期历史，而加补偿 $\Delta_m=\Delta_0+d_{\mathrm{ref}}-d_m=6$ 可精准对齐。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-19](../solutions/exercises/ch07.md#e07-19)
</details>

<a id="e07-20"></a>

#### E07-20：长静音下在线 RLS-WPE 逆协方差指数爆炸、首字爆音与凸对角回拉门控

沿用 §7.4 式(7-20)与式(7-21)的记号 $\mathbf\Psi_\ell=\mathbf R_\ell^{-1}$，设初值 $\mathbf\Psi_0=\mathbf I_2$、$\vec g_0=[0.5,0]^\top$、$\alpha=0.99$（代码见[第 7 章实验脚本](../codes/chapters/ch07/chapter07_experiments.py)）。

本题直接给定递推器的历史向量，以检查状态恢复时的数值敏感性。若从完全静音的单路波形按正保护延迟构造历史，首个复声帧的历史向量应为零；这里另外指定一个微弱非零历史作为扰动。

在 $8\ \mathrm{ms}$ 帧移下连续输入 $1000$ 帧（$8\ \mathrm{s}$）零静音后，第 $1001$ 帧说话人开口，取 $X_{1001}=1,\;\sigma_{1001}^2=1,\;\vec q_{1001}=[0.01,0]^\top$；对第 $1002$ 帧另行给定输入 $X_{1002}=1,\;\vec q_{1002}=[1,0]^\top$。手算对比无门控与凸对角回拉门控下的首字残差，并核验 $\mathbf\Psi_0=\operatorname{diag}(4,2)$ 两步收缩轨迹。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-20">
<summary>查看思路提示与独立解答（卷三 · E07-20）</summary>

- **思考切入点**：先算出 $1000$ 帧静音连续除以 $\alpha=0.99$ 后逆协方差 $\mathbf\Psi_{1000}=\alpha^{-1000}\mathbf I_2$ 的指数放大倍数，再把微小历史 $\vec q_{1001}$ 代入式(7-20)卡尔曼增益看为何令 $\vec g$ 瞬时失控，并对比式(7-21)凸回拉门控的收缩上界。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-20](../solutions/exercises/ch07.md#e07-20)
</details>

<a id="e07-21"></a>

#### E07-21：AEC 与 WPE 线性级联可辨识性、前置 NLP 破坏反例与分频带阶数 K[k] 预算

本题分两部分（代码见[第 7 章实验脚本](../codes/chapters/ch07/chapter07_experiments.py)的 `E07-21`）：

1. **六帧三种级联次序对比**：单频点、单通道、$\Delta=2,K=2$、$\sigma_\ell^2\equiv 1$、零加载，有效帧 $\mathcal V=\{3,4,5\}$。近端早期语音 $S_{0:5}=[1,1,0,0,0,0]$ 经真实抽头 $\vec g_{\mathrm{true}}=[1/2,1/4]^\top$ 生成 $Z_{0:5}=[1,1,1/2,3/4,1/2,1/2]$；远端播放 $U_{0:5}=[0,0,2,0,0,0]$ 经 $h_{\mathrm{aec}}=[1,1/2]$ 产生回声 $Y_{0:5}=[0,0,2,1,0,0]$，混合为 $D_{0:5}=[1,1,5/2,7/4,1/2,1/2]$。对比“线性 AEC → WPE”、“线性 AEC → NLP（$\gamma_2=0$）→ WPE”与“WPE → 线性 AEC”三种顺序的抽头与尾音残差；
2. **分频带阶数 $K[k]$ 预算**：取 $M=8$ 麦、$F=257$ 频点、`complex128`（$B_c=16\ \mathrm{B}$），对比统一 $K=12$ 与三频带阶梯阶数（低频 $65$ 点 $12$、中频 $64$ 点 $8$、高频 $128$ 点 $4$）的内存与 $O(D^3)$ 节省比例。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch07.md#e07-21">
<summary>查看思路提示与独立解答（卷三 · E07-21）</summary>

- **思考切入点**：第 1 题分别在三种级联输出上用有效帧 $\mathcal V=\{3,4,5\}$ 组装 $2\times 2$ 正规方程，观察前置 NLP 置零 $Z_2$ 或 WPE 前置混入回声如何破坏线性预测可辨识性；第 2 题按各频带维数 $D_k=MK[k]$ 分别汇总 $D_k^2$（内存）与 $D_k^3$（求逆算力）。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch07.md#e07-21](../solutions/exercises/ch07.md#e07-21)
</details>

> **章尾跨章接力棒**：本章在不依赖外部参考的前提下，借保护间隔 $\Delta$ 与逆方差加权 $1/\sigma^2_{k,\ell}$ 剥离房间晚期混响，厘清了 `AEC → WPE → BF → RES/NLP` 级联铁律、WPD 联合卷积波束与从 DNN-WPE 到 SGMSE+/StoRM/SB-VE/MeanFlowSE/Stream.FM 的神经与生成式演进及防幻觉准则。完成单人去混响后，若房间内同时有两位以上说话人开口交叠，下一站[第 8 章：语音分离](08_speech-separation.md)将展开统计盲源分离、空间聚类与深度连续分离架构，把交叠人声逐轨拆清。

---

> 📄 本篇信息：配图 11 张 ｜ [回首页](00_overview.md)
