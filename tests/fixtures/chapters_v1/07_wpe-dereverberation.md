🌐 **简体中文** ｜ [English](../chapters_en/07_wpe-dereverberation.md)

> 第 7 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 6 章](06_aec.md) ｜ 下一篇：[第 8 章](08_speech-separation.md)

---

## 7. 去混响（WPE）

第 6 章讨论了扬声器播放信号耦合回麦克风所形成的声学回声。本章转向另一类由房间传播引起的干扰：声波在墙壁、天花板与家具之间反复反射形成的晚期混响拖尾。我们将重点推导工业界广泛采用的加权预测误差（Weighted Prediction Error，WPE）去混响算法，并在 [§7.6](#sec-7-6) 厘清“线性 AEC → WPE → 波束形成 → 残余非线性抑制（RES/NLP）”的前端级联顺序；多说话人混合分离、时频掩码估计与多路流集成则在[第 8 章](08_speech-separation.md)展开。

为避免初次阅读时陷入高阶矩阵推导，本章采用**单文件双轨导航**，你可以按需要分两遍通读：

| 阅读轨道 | 对应小节 | 本遍学习目标 |
|---|---|---|
| **第一轨 · 核心主干（首遍顺读）** | `§7.1` → `§7.2` → `§7.3` → `§7.4`（块在线、先验输出与三帧手算）→ `§7.5` → `§7.6`（级联顺序、失配边界与晚期谱方差单位）→ `§7.7` → `§7.8` → `§7.9` | 听懂混响与去混响听感差异，掌握延迟预测模型、单/多通道离线 WPE 推导、因果先验输出、`nara_wpe` 避坑、前级级联顺序与参数换算 |
| **第二轨 · `[★★ 进阶选读]` 与 `[★★★ 专题深化]`（首遍可跳过）** | `§7.4`（复数 RLS-WPE Woodbury 递推与静音门控 `[★★]`）、`§7.6`（MINT/CR/倒谱 `[★★★]`、分布式源时刻对齐 `[★★]`、联合卷积波束 WPD `[★★]`） | 深入 $O(D^2)$ 递推与长静音防爆音、精确逆滤波的底噪代价、大间距阵列延迟对齐与 WPD 舒尔补等价定理 |

> **阅读与复现提示**：本章开篇接入真实大会议室 5 段听诊音频（G06）与零安装交互页（[打开 WPE 交互实验室](../assets/readme/lab/wpe-lab.html)），建议先听真声、拖动参数建立直觉再读推导。正文合成算例与单元测试采用固定种子的确定性对照以隔离单一机理，纯 NumPy 教学代码位于[第 7 章代码目录](../codes/chapters/ch07/)；开源源码走读、完整清单与复现细节集中收录于 [WPE 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#wpe) 与[练习及音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md#101-离线-wpe-稀疏回声与可预测周期目标反例主清单-7-wav关联-e07-01e07-03e07-13)。

<a name="sec-7-1"></a>

### 7.1 问题、模型与直觉算例

在瓷砖浴室或空旷会议室里打电话，人声像蒙了一层湿毛巾，每个字后面都拖着嗡嗡的回荡感，这便是**混响拖尾发闷**；反过来走进贴满吸音棉的消声室，话音干脆却扁平生硬，缺乏空间自然度，这便是**消声室发干**。两者之间的分界线就在直达声到达后的约 $30$～$50\ \mathrm{ms}$：此前到达的稀疏早期反射会与直达声融合、提亮响度；此后密集涌来的晚期混响则会铺进下一个音节，把辅音边界彻底糊掉。

声学回声消除（Acoustic Echo Cancellation，AEC）握有已知的扬声器播放参考信号做自适应抵消，远场去混响却没有说话人嘴边的干声参考，只能从麦克风自身的观测里挖掘跨帧规律。与[第 5 章](05_beamforming.md)单帧波束形成相比，真实房间混响时间 $T_{60}$ 往往长达数百毫秒，远超单帧 STFT 窗长（如 $32\ \mathrm{ms}$）；单帧波束能压低偏离方向的弥散反射，却剥不掉沿目标方向迟到的历史残影，因此需要先做跨帧时间去拖尾，再做单帧空间选方向。

加权预测误差法（WPE）的思路直截了当：在短时傅里叶变换（STFT）域，用过去多帧观测线性预测当前帧里的晚期拖尾并减去它；同时在当前帧与预测历史之间留出**保护延迟 $\Delta$**，避免把说话人自己的直达元音当成混响一并消掉。

在看公式之前，先用一分钟试听下面这组**真实大会议室混响听诊室（G06）**。该组采用真实英文女声经 REVERB 2014（OpenSLR SLR28）真实大会议室 8 麦 RIR 卷积生成，实测 $T_{60}=0.746\ \mathrm{s}$，采样率 $16\ \mathrm{kHz}$、时长 $3.6\ \mathrm{s}$，同组共增益导出，帮你一次听懂单麦上限、4 麦飞跃以及 $\Delta$ 过小的代价。下面条目中的尺度不变信号失真比（SI-SDR）先将输出按单标量对齐干声参考，再衡量对齐目标能量与残余失真能量的分贝比，数值越高代表拖尾与失真越小（严格定义见[第 8 章 §8.5](08_speech-separation.md#sec-8-5)）：

- [干声参考：无混响原声（清晰干脆）](../assets/real_audio_clinic/audio/g06_dry_ref.wav)
- [真实大会议室单麦混响：$T_{60}=0.746\ \mathrm{s}$，实测 SI-SDR `−17.14 dB`](../assets/real_audio_clinic/audio/g06_reverb_1mic.wav)
- [单麦离线 WPE：$\Delta=3$ 帧 / $24\ \mathrm{ms}$，实测 SI-SDR `−16.00 dB`，净增 `+1.14 dB`](../assets/real_audio_clinic/audio/g06_wpe_1mic.wav)
- [4 麦 MIMO-WPE：$\Delta=3$ 帧 / $24\ \mathrm{ms}$，实测 SI-SDR `−12.67 dB`，净增 `+4.47 dB`](../assets/real_audio_clinic/audio/g06_wpe_4mic_mimo.wav)
- [保护间隔过小反例：$\Delta=1$ 帧 / $8\ \mathrm{ms}$，实测 SI-SDR `−18.62 dB`，元音发瘪](../assets/real_audio_clinic/audio/g06_wpe_delta1_damage.wav)

> **为什么混响与去混响的 SI-SDR 都是负数？** 真实大会议室 RIR 包含密集的早期反射与相位染色；用单标量去对齐干声参考波形时，与直达声不同相的早期反射会被归入误差项，因此绝对分贝值常落为负数。读这组真实实测时，重点看同源对比的净增量（单麦 `+1.14 dB`、4 麦 `+4.47 dB`）以及拖尾听感消退，而不必把负绝对值误判为算法失效。

试听完同源 5 段真声，可以顺手对比 [§7.2 图 20](#fig-20) 的红框语谱图：单麦盲预测受限于单一路径自由度，仅能温和压低停顿区拖尾；一旦扩展为 4 麦 MIMO-WPE，跨通道历史联合预测立刻把真实混响语音的 SI-SDR 从 `-17.14 dB` 拉升到 `-12.67 dB`，拖尾大幅消退而音色饱满。若还想亲手体验参数红线，直接打开[盲去混响（WPE）实验室](../assets/readme/lab/wpe-lab.html)，一键切换“推荐配置 (T60=0.6s, Δ=3, K=6)”“致命反例：Δ=0 吃掉直达元音”“Δ 过大漏除早期拖尾”三组预设，或拖动 $T_{60}$、抽头 $K$ 与保护间隔 $\Delta$，亲眼观察预测器吃掉直达元音的反例。

<a id="fig-149"></a>![图149：房间脉冲响应三段切分与 WPE 保护延迟、预测抽头映射](../figures/fig149_rir_wpe_delay_taps.png)

结合图 149 的上下两个面板，可以把上面的听感直接钉到时间轴和离散帧上（图中沿用部分文献的 $(k,\ell)$ 频点—帧下标，分别对应本章统一记号中的频点 $f$ 与帧号 $n$）：

- **图 149(a)（房间脉冲响应三段切分）**：横轴为相对延迟时间（$\mathrm{ms}$），纵轴为归一化冲激幅度 $h(t)$。深绿主峰是直达声，紧跟其后的橙色区域是需保留的早期反射保护窗 $\Delta$，右侧蓝色密集指数衰减长尾（图中示意 $T_{60}=0.65\ \mathrm{s}$）才是 WPE 线性预测要剥离的目标；
- **图 149(b)（离散帧保护窗与抽头排布）**：在帧移 $H=8\ \mathrm{ms}$ 下，当前帧左侧先空出 $\Delta=4$ 帧（$32\ \mathrm{ms}$）的橙色豁免保护区，再连续读取 $K=20$ 帧蓝色历史抽头参与预测。底部红框标出了最容易踩中的参数红线：一旦将 $\Delta$ 缩成 $1$ 帧（$8\ \mathrm{ms}$），最近抽头就会直接落进元音短时自相关区内，把直达人声当作混响一起减掉，正是上方 G06 第 5 段 SI-SDR 跌至 `-18.62 dB` 的物理成因。

#### 最小术语与记号

全章 STFT 复谱与时变谱功率方差统一采用离散帧索引与频点索引记号 **$(n,f)$** 与 **$\lambda_{nf}$**（单频点推导省略 $f$ 时简记为 $n$ 与 $\lambda_n$）；个别插图与外部文献以 $t$ 或 $\ell$ 标帧号、以 $k$ 标频点，读图时均就近注明对应关系。

| 记号或术语 | 本章含义 |
|---|---|
| $X(n,f),E(n,f)$ | 第 $n$ 帧第 $f$ 频点的麦克风观测复谱与减去预测拖尾后的残差复谱；模型希望 $E$ 逼近早期语音，但不保证精确相等 |
| $n,f$ | 本章统一的零起始离散 STFT 帧索引与单边离散频点索引；注意与第 6 章时域采样点索引 $n$ 区分 |
| $\Delta,K$ | 保护延迟（最近预测帧距当前帧的间隔）与预测滤波器阶数（使用的历史帧数），单位均为帧 |
| $\lambda_{nf}$ | 第 $n$ 帧第 $f$ 频点早期语音成分的时变谱功率方差（单频点简记 $\lambda_n$），与复谱模平方 $\lvert E\rvert^2$ 同量纲 |
| $G,g$ | 线性预测滤波器系数；在同一 STFT 归一化尺度下无量纲 |
| $\mathbf R,\vec r,\mathbf P$ | 逆功率加权的历史自相关矩阵、单通道互相关向量与多通道互相关矩阵；单通道为 $K\times K$ 与 $K\times 1$，多通道为 $MK\times MK$ 与 $MK\times M$ |
| $\vec q_n$ | 按滞后帧优先堆叠的 $D=MK$ 维多通道历史观测列向量（单通道 $M=1$ 时亦记为 $\vec x(n)$） |
| $\alpha$ | 在线递推 WPE 的指数遗忘因子（$0<\alpha<1$），对应有效记忆窗长 $T_{\mathrm{eff}}\approx 1/(1-\alpha)$ 帧 |
| $\mathbf\Psi_n$ | 在线 RLS-WPE 递推维护的逆相关矩阵 $\mathbf R_n^{-1}$，与阶数 $K$ 及互相关矩阵 $\mathbf P$ 区分 |
| 对角加载、功率地板 | 分别以绝对加载 $\varepsilon=\alpha_{\mathrm{dl}}\operatorname{tr}(\mathbf R)/D$ 稳定求逆、以功率地板 $\lambda_{\min}$ 防止 $1/\lambda_{nf}$ 除零溢出，二者不能互相替代 |

刚读完第 6 章 AEC 再切入本章，几个高频字母含义发生了变化。动笔推导前先扫一眼下面这张**第 6 章 AEC vs 第 7 章 WPE 符号防撞牌**：

| 符号 | 第 6 章（AEC）含义 | 第 7 章（WPE）含义 | 防撞要点 |
|---|---|---|---|
| $n$ | 时域离散采样点索引 | 离散 STFT 帧索引（全章统一 $(n,f)$） | 时域采样算例局部改写时均显式声明 |
| $k$ | 离散频点索引（如第 2、6 章） | 延迟预测的**滞后帧数** | 本章离散频点统一改记为 $f$ |
| $x / X$ | 已知的远端扬声器播放参考 | 麦克风含混响观测复谱 $X(n,f)$ | WPE 为盲处理，没有已知干声参考 |
| $e / E$ | 减去回声后的近端残差 | 减去晚期拖尾后的早期语音估计 $E(n,f)$ | 同为残差形态，但物理抵消对象不同 |
| $\lambda$ | §6.6.4 RLS 指数遗忘因子 | 时变早期语音谱功率方差 $\lambda_{nf}$ | 本章在线遗忘因子统一改记为 $\alpha$ |
| $\mathbf P$ | §6.6.4 RLS 逆相关矩阵 | 多通道加权互相关矩阵（$MK\times M$） | 本章 RLS 逆相关矩阵统一改记为 $\mathbf\Psi_n$ |
| $D$ | 无固定专指 | 多通道堆叠历史维数 $D=MK$ | 读 `nara_wpe` 文档时注意其 `D` 指麦克风数 $M$ |
| 时频下标 | $(k,m)$（先频点后块号） | 正文统一 $(n,f)$（先帧号后频点） | 图 23/70/99/100 标作 $(t,f)$，图 149/150 沿用 $(k,\ell)$（先频点 $k$、后帧号 $\ell$），与正文 $(n,f)$ 一一对应 |

本章复谱幅度沿用分析 STFT 的数值尺度，不直接等同于以帕斯卡（Pa）为单位的物理声压。各变量的维度约定将在进入对应小节时逐一写明；上标 $H$ 统一表示复共轭转置，而大写字母 $H$ 表示帧移时会明确标出秒（s）或采样点单位。

#### 四条去混响路线与选型对照

工程与文献中的去混响方法主要沿四条路线演进。初学者可以先通过下表看清各路线的输入门槛与主要边界，再进入 WPE 的具体模型：

| 技术路线 | 代表方法与核心机理 | 所需前提与因果性 | 工程定位与主要失效边界 |
|---|---|---|---|
| 空间波束形成 | MVDR、GEV（[第 5 章](05_beamforming.md)）；利用空间选择性压低弥散混响与定向干扰 | 多通道同步信号及目标导向矢量或掩码；可逐帧因果运行 | 强混响模糊直达线索或通道很少时抑制有限；常接在 WPE 之后 |
| 延迟线性预测 | 离线 / 在线 WPE；在复数 STFT 域用历史帧相干减去晚期拖尾 | 单/多通道复谱、保护延迟 $\Delta$ 与足够有效帧；在线版逐帧递推 | 极短口令统计不足、强加性底噪或 $K$ 过大时易病态；远场 ASR 首选前置模块 |
| 谱方差抑制与神经增强 | 统计谱方差抑制、DNN 去混响；通过实增益或网络映射压制全带混响与噪声 | 可靠 $T_{60}$/晚期功率估计或匹配训练语料；延迟取决于网络前瞻 | 实数谱减易带音乐噪声，逐通道非线性处理会破坏空间相位；常放在波束后的单通道链路 |
| 精确逆滤波与同态倒谱 | MINT 精确逆、CR 盲辨识、倒谱加窗；试图直接求逆或对数拆分房间冲激响应 | 精确已知或无噪盲辨识的互素 RIR、相位解缠假设；多为离线理论模型 | 对路径漂移、近似公共零点底噪放大及长尾阶数失配极度敏感（详见 [§7.6 进阶深化](#sec-7-6)） |

在远场语音前端选型中，若系统主要受困于长混响拖尾，通常优先评估多通道 WPE。当现场同时存在空调、电视或旁人干扰时，可将多通道 WPE 置于 MVDR/GEV 波束形成之前组成级联主干；若算力充裕且追求人耳主观听感干净度，可在波束输出后的**单通道信号**上再接神经网络后滤波（完整拓扑见 §7.6 与[第 10 章 §10.1](10_engineering-practice.md#sec-10-1)）。

REVERB 2014 挑战赛设单麦、双麦和八麦任务，包含 $T_{60}$ 约为 $0.25$～$0.7\ \mathrm{s}$ 的仿真数据和真实会议室录音。总结论文把各参赛系统放在一起比较，观察到低词错率（WER）系统中多通道处理和去混响较常见。不同系统还采用了不同的训练集与识别后端。[Kinoshita 等，2016，§2 与附录 A 图 9](https://doi.org/10.1186/s13634-016-0306-6)

由于不同研究的阵列孔径、后端识别器与前瞻延迟各不相同，对比文献结果时应标明通道数与测试子集，不宜将跨数据集的 WER 降幅拼成横向排行，详见 [REVERB Challenge 任务说明](https://reverb2014.audiolabs-erlangen.de/index.html)与 [Kinoshita 等，2016，§2、§4.1.1 与图 5](https://doi.org/10.1186/s13634-016-0306-6)。

#### 延迟预测模型与帧索引

当房间声学路径在统计窗口内近似不变时，长混响冲激响应在 STFT 域表现为跨帧卷积拖尾。WPE 将第 $n$ 帧观测复谱拆成两部分：希望保留的直达声与早期反射 $E(n,f)$，以及由历史观测帧线性预测出的晚期混响 $\hat r(n,f)$。

人类语音的短时能量在元音、辅音与停顿之间剧烈起伏，与平稳自回归过程截然不同。为此，WPE 引入随帧变化的早期语音谱方差 $\lambda_{nf}$ 刻画非平稳性，并用保护延迟 $\Delta$ 跳过紧邻当前帧的 $\Delta-1$ 个历史帧，防止预测器把语音自身的短时相关性当成混响抹除。

这里先厘清一个常见因果性区别：虽然预测公式在计算拖尾时只读取过去帧 $X(n-k)$（$k\ge\Delta$），但**经典批处理 WPE 并不是因果流式算法**。它在求解滤波器系数 $G$ 和功率 $\lambda_{nf}$ 时汇总了整段录音（含未来帧）的统计量；只有把相关矩阵、抽头与功率全部改为逐帧因果递推，并计入 STFT 攒点等待时间，才能构成真正的因果在线 WPE。

在展开公式前再次确认**本章的局部频率与滞后记号**：与主流 WPE 文献及开源代码一致，本章在 $X(n,f)$ 中用无量纲整数 $n$ 表示帧号、$f\in\{0,1,\dots,\lfloor N/2\rfloor\}$ 表示实信号单边 STFT 的离散频点索引，对应物理频率 $f_{\mathrm{Hz}}=f f_s/N$（$N$ 为 FFT 点数，$f_s$ 为采样率，偶数 $N$ 末项对应 $f_s/2$）。求和下标 $k$ 专指**滞后帧数**，注意与第 2 章表示频点索引的 $k$ 区分。

由于不同频点的混响衰减速率不同，单通道 WPE 对每个频点 $f$ 独立建模并可并行求解。固定频点并省略下标 $f$，此时 $X(n)$、$E(n)$ 与 $G(k)$ 均为复数标量，单通道延迟线性预测模型写为：

$$\begin{aligned}
X(n)&=E(n)+\hat r(n),\\
\hat r(n)&=\sum_{k=\Delta}^{\Delta+K-1}
G^*(k)X(n-k).
\end{aligned}\tag{7-1}$$

对照式(7-1)逐项核对物理意义与符号约定：

- $X(n)$ 是麦克风在第 $n$ 帧观测到的含混响复谱，残差 $E(n)=X(n)-\hat r(n)$ 是扣掉预测拖尾后希望保留的直达声与早期反射估计；
- $G(k)$ 是第 $k$ 个滞后抽头的复数预测系数，乘在历史观测 $X(n-k)$ 前面的是其**复共轭 $G^*(k)$**；写成向量内积 $\vec g^H\vec x(n)$ 时，恰好与第 5 章波束形成的 $\vec w^H\vec x$ 保持同一习惯；
- 求和从 $k=\Delta$ 起算、共取 $K$ 项到 $k=\Delta+K-1$ 结束，即把紧邻当前帧的 $n-1,\dots,n-\Delta+1$ 共 $\Delta-1$ 帧划入保护区，仅用更早的连续 $K$ 帧做回归；$\Delta$ 与 $K$ 需结合 STFT 帧移、语句时长与失真容忍度共同选定。

初次见到式(7-1)常有两个直觉疑问。第一，**过去帧 $X(n-k)$ 本身也含混响，拿它去减当前帧会不会像套娃一样算重？** 用理想指数回声即可看清：设每推进一帧复谱幅度按常数 $a$（$|a|<1$，对应能量按 $|a|^2$ 衰减）衰减，观测满足 $X(n)=s(n)+aX(n-1)$；顺着递推展开 $\Delta$ 步得 $X(n)=s(n)+a s(n-1)+\dots+a^{\Delta-1}s(n-\Delta+1)+a^\Delta X(n-\Delta)$。可见滞后 $\Delta$ 帧之前的整条无限长混响尾，早已打包在单个历史帧 $X(n-\Delta)$ 里——减去 $a^\Delta X(n-\Delta)$ 就能“一锅端”剪掉全部晚期拖尾，同时原样保留直达声与前 $\Delta-1$ 帧早期反射，不会算重。

第二，系数上的**共轭星号 $G^*(k)$** 只是复数内积的记账习惯，并无额外物理魔力：这样写可使求和写成 $\vec g^H\vec x(n)$，直接复用第 5 章波束形成的复数求导规则，工程实现时只要建方程与做预测两端保持同一共轭约定即可。

为什么要刻意保留直达声之后约 $30$～$50\ \mathrm{ms}$ 的早期反射，而集中削弱超过 $50\ \mathrm{ms}$ 的晚期混响？这源于听觉、清晰度指标与统计预测三方面的共同机理：

- **哈斯优先效应（Haas / precedence effect）**：结合[第 2 章 §2.4 图 92](02_basics-signal-model.md#sec-2-4) 的房间脉冲响应三段解剖可知，直达声之后约 $30$～$50\ \mathrm{ms}$ 内的稀疏早期反射会与直达声融合为同一听觉事件，增强有效响度与音节信噪比；超过约 $50\ \mathrm{ms}$ 的密集晚期反射则会拖尾覆盖下一音节的辅音边界。
- **清晰度指标 $C_{50}$ 与调制传递函数（MTF / STI）**：建筑声学与 REVERB 评测用**清晰度指标 $C_{50}$** 衡量早期与晚期能量比（直达声到达记为 $t=0$），并用施罗德（Schroeder）扩散声场下的**调制传递函数（Modulation Transfer Function，MTF）**刻画混响对音节包络起伏的压扁效应。这里的 $f_{\mathrm{mod}}$ 指语音响度包络的调制速率——日常说话每秒约 $3$～$5$ 个音节，对应 $f_{\mathrm{mod}}\approx 4\ \mathrm{Hz}$。设能量衰减率 $\gamma=6\ln 10/T_{60}\approx 13.82/T_{60}$（对应 $T_{60}$ 时间内能量降至 $10^{-6}=e^{-6\ln 10}$），将归一化能量冲激响应 $\gamma e^{-\gamma t}$ 作傅里叶积分 $\int_0^\infty \gamma e^{-\gamma t}e^{-\mathrm{j}2\pi f_{\mathrm{mod}}t}\,\mathrm{d}t=\gamma/(\gamma+\mathrm{j}2\pi f_{\mathrm{mod}})$，取模得到无噪极限下的 MTF：

$$\begin{aligned}
C_{50}&=10\log_{10}\frac{\int_0^{0.05}h^2(t)\,\mathrm{d}t}
  {\int_{0.05}^{\infty}h^2(t)\,\mathrm{d}t}\quad(\mathrm{dB}),\\
m(f_{\mathrm{mod}})
&=\left[1+\left(\frac{2\pi f_{\mathrm{mod}}T_{60}}
  {6\ln 10}\right)^2\right]^{-1/2}.
\end{aligned}\tag{7-2}$$

离散实测时，$C_{50}$ 的积分改用对应 $50\ \mathrm{ms}$ 采样点数的平方和。代入典型音节速率 $f_{\mathrm{mod}}=4\ \mathrm{Hz}$ 感受一下衰减幅度：在 $T_{60}=0.6\ \mathrm{s}$ 的会议室里，$m(4\ \mathrm{Hz})\approx 0.68$（精确 $0.676$）；换到 $T_{60}=1.5\ \mathrm{s}$ 的大厅里，$m(4\ \mathrm{Hz})$ 骤降至约 $0.34$，音节起伏被压扁一半以上。

这种低通衰减会削弱语音传输指数（Speech Transmission Index，STI）所依据的包络调制，也会模糊自动语音识别（ASR）的帧特征。$C_{50}$ 用房间脉冲响应的固定 $50\ \mathrm{ms}$ 分界定义早晚能量比。WPE 的 $\Delta$ 指预测历史与当前帧的间隔，选择它时还要考虑窗长和目标自身的相关性。[延迟线性预测作者说明 §3](https://ntt-review.jp/archive/ntttechnical.php?contents=ntr201107ra3.html)

- **避免过度减去目标语音**。若设 $\Delta=0$，当前帧 $X(n)$ 进入自己的预测器，取 $G(0)=1$ 就能让输出 $E(n)\equiv 0$。即使设 $\Delta=1$，声带周期、缓慢变化的共振峰和重叠窗也可能让当前帧与上一帧相似。此时预测器会减去一部分目标。跳过 $\Delta-1$ 帧能降低这种风险，持续纯音仍可能跨过保护延迟而被抵消（见 [E07-13](#e07-13)）。

下面先用两组极简数字算例把滞后索引与复共轭走通，再对照图 23 把 $\Delta=3$ 下的离散帧号与分析窗时域重叠彻底对上号。

#### 算例 7-1：WPE 的一步直觉数值例（单通道、单频点）

完整 WPE 需要在多帧数据上交替估计预测系数 $G$ 与时变功率 $\lambda$。本算例先将系数 $G$ 视为已知常数，把单帧滞后索引与复共轭相乘走通一遍。

**输入与口径**：取单通道、单频点，$K=2$，$\Delta=2$。此时求和遍历 $k=2,3$，即用第 $n-2,n-3$ 帧预测当前第 $n$ 帧，跳过紧邻的第 $n-1$ 帧。给定无量纲复谱与预测系数如下：

- 历史帧观测复谱：$X(n-2)=0.8+0.1\mathrm{j}$，$X(n-3)=0.5-0.2\mathrm{j}$；
- 预测滤波器系数：$G(2)=0.5+0.1\mathrm{j}$，$G(3)=0.3-0.05\mathrm{j}$；
- 当前帧观测复谱：$X(n)=0.9+0.4\mathrm{j}$。

**逐步代入与中间数字**：运算遵循复数乘法 $(a+b\mathrm{j})(c+d\mathrm{j})=(ac-bd)+(ad+bc)\mathrm{j}$。代入式(7-1)前，先将预测系数虚部变号取复共轭，得 $G^*(2)=0.5-0.1\mathrm{j}$ 与 $G^*(3)=0.3+0.05\mathrm{j}$。

1. **第 1 步（计算滞后 $k=2$ 的拖尾分量）**：

    $$\begin{aligned}
    G^*(2)X(n-2)
    &=(0.5-0.1\mathrm{j})(0.8+0.1\mathrm{j}).
    \end{aligned}$$

    实部为 $0.5\times0.8-(-0.1)\times0.1=0.41$，虚部为 $0.5\times0.1+(-0.1)\times0.8=-0.03$，故第一项为 $0.41-0.03\mathrm{j}$。

2. **第 2 步（计算滞后 $k=3$ 的拖尾分量）**：

    $$\begin{aligned}
    G^*(3)X(n-3)
    &=(0.3+0.05\mathrm{j})(0.5-0.2\mathrm{j}).
    \end{aligned}$$

    实部为 $0.3\times0.5-0.05\times(-0.2)=0.16$，虚部为 $0.3\times(-0.2)+0.05\times0.5=-0.035$，故第二项为 $0.16-0.035\mathrm{j}$。

3. **第 3 步（累加得到晚期混响估计 $\hat r(n)$）**：

    $$\begin{aligned}
    \hat r(n)&=(0.41-0.03\mathrm{j})+(0.16-0.035\mathrm{j})\\
    &=0.57-0.065\mathrm{j}.
    \end{aligned}$$

4. **第 4 步（从当前帧观测中减去预测拖尾）**：

    $$\begin{aligned}
    E(n)&=X(n)-\hat r(n)\\
    &=(0.9-0.57)+(0.4+0.065)\mathrm{j}\\
    &=0.33+0.465\mathrm{j}.
    \end{aligned}$$

**最终结果**：当前观测幅度为 $|X(n)|=\sqrt{0.9^2+0.4^2}=\sqrt{0.97}\approx0.985$，残差幅度为 $|E(n)|=\sqrt{0.33^2+0.465^2}=\sqrt{0.325125}\approx0.570$。单点谱能量从 $0.97$ 降至约 $0.325$，对应 $10\log_{10}(0.97/0.325125)\approx 4.75\ \mathrm{dB}$ 的能量下降。

**边界说明**：第一，共轭符号 $G^*(k)$ 会直接翻转虚部交叉项的正负号，写漏共轭会让残差算错（见练习 [E07-02](#e07-02)）。第二，单帧能量下降并不等于去混响成功：本例的 $G$ 是人为给定的，若预测器过拟合平稳元音，能量同样会大降却损伤语音，真实系统还须结合多帧统计与干净参考保真度共同评估。

#### 算例 7-2：保护期加宽一帧（$\Delta=3$、$K=2$）

保持预测阶数 $K=2$ 不变，只把保护延迟从 $\Delta=2$ 增大到 $\Delta=3$，观察历史取样窗口如何平移。

**输入与口径**：单通道、单频点，$\Delta=3$，$K=2$。此时求和下标变为 $k=3,4$，跳过紧邻当前帧的 $n-1,n-2$ 两帧（如 $n=10$ 时跳过第 $9,8$ 帧，改取第 $7,6$ 帧）。已知：

- 历史帧观测：$X(n-3)=0.6+0.2\mathrm{j}$，$X(n-4)=0.4+0.3\mathrm{j}$；
- 预测系数：$G(3)=0.4-0.2\mathrm{j}$，$G(4)=0.2+0.1\mathrm{j}$；
- 当前帧观测：$X(n)=1.0+0.5\mathrm{j}$。

**逐步代入与中间数字**：先取复共轭 $G^*(3)=0.4+0.2\mathrm{j}$ 与 $G^*(4)=0.2-0.1\mathrm{j}$，分别计算两项历史预测：

$$
\begin{aligned}
G^*(3)X(n-3)
&=(0.4+0.2\mathrm{j})(0.6+0.2\mathrm{j})\\
&=(0.4\times0.6-0.2\times0.2)\\
&\quad+(0.4\times0.2+0.2\times0.6)\mathrm{j}\\
&=0.20+0.20\mathrm{j},
\end{aligned}
$$

$$
\begin{aligned}
G^*(4)X(n-4)
&=(0.2-0.1\mathrm{j})(0.4+0.3\mathrm{j})\\
&=(0.2\times0.4+0.1\times0.3)\\
&\quad+(0.2\times0.3-0.1\times0.4)\mathrm{j}\\
&=0.11+0.02\mathrm{j}.
\end{aligned}
$$

将两项预测相加得到晚期拖尾估计 $\hat r(n)$，再从当前观测 $X(n)$ 中减去，即可得到输出残差 $E(n)$：

$$\begin{aligned}
\hat r(n)&=(0.20+0.20\mathrm{j})+(0.11+0.02\mathrm{j})\\
&=0.31+0.22\mathrm{j},\\
E(n)&=X(n)-\hat r(n)\\
&=(1.0-0.31)+(0.5-0.22)\mathrm{j}=0.69+0.28\mathrm{j}.
\end{aligned}$$

**最终结果与启示**：输入幅度 $|X(n)|=\sqrt{1.25}\approx1.118$，输出幅度 $|E(n)|=\sqrt{0.5545}\approx0.745$，能量下降约 $3.53\ \mathrm{dB}$（两算例输入与指定系数不同，不直接对比 dB 高低）。

关键启示在于参数职责分离：在固定 $K=2$ 时，把 $\Delta$ 从 $2$ 增至 $3$ **并不减少未知抽头个数**，正规方程仍是二维的；它只是把长度为 $K$ 的历史窗口向更久远的过去推开一帧，给直达声与早期反射留出更宽缓冲带（参数换算见 §7.8）。

![图23：WPE 的帧索引与分析窗支撑区间](../figures/fig23_wpe_frames.png)

结合图 23 的两个子图，可以把 $\Delta=3$ 时的离散帧号与真实采样时间彻底对上号（图面横轴沿用常见文献记号 $t$，对应正文帧号 $n$）：

- **图 23(a)（帧索引关系）**：横轴为从左向右递增的帧号，与 `nara_wpe 0.0.11` 离线函数 `build_y_tilde()` 一致。当 $\Delta=3,K=5$ 时，预测当前帧 $n$ 会跳过 $n-1,n-2$ 两帧保护区，送入预测器的五个历史抽头依次为 $n-3$ 至 $n-7$。令 $q=0,\dots,K-1$ 且记 $G_q=G(\Delta+q)$，预测式可紧凑写作

$$\hat r(n)=\sum_{q=0}^{K-1}G_q^*X(n-\Delta-q),$$

其中首项 $q=0$ 对应最近预测帧 $n-\Delta$。

- **图 23(b)（时域分析窗支撑区间）**：在 $16\ \mathrm{kHz}$、$512$ 点（$32\ \mathrm{ms}$）非居中窗与 $128$ 点（$8\ \mathrm{ms}$）帧移下，当前帧 $n$ 覆盖 $[0,32)\ \mathrm{ms}$，而帧起点早了 $\Delta=3$ 帧（$24\ \mathrm{ms}$）的最近历史帧 $n-3$ 覆盖 $[-24,8)\ \mathrm{ms}$。两窗在 $[0,8)\ \mathrm{ms}$ 内**仍有 $8\ \mathrm{ms}$ 波形重叠**，可见帧起点相隔 $\Delta$ 帧并不意味着时域波形之间存在无重叠隔离带，也不构成早期与晚期反射的硬分界。

<a name="sec-7-2"></a>

### 7.2 离线 WPE：交替估计预测器与语音功率

#### 先定义历史向量与概率模型

下面固定单个频点并省略下标 $f$，将式(7-1)写为紧凑的列向量内积。把第 $n$ 帧之前的连续 $K$ 个预测历史谱值排成列向量 $\vec x(n)\in\mathbb{C}^{K\times 1}$，预测系数按相同滞后顺序排成 $\vec g\in\mathbb{C}^{K\times 1}$：

$$\begin{aligned}
\vec x(n)&=\begin{bmatrix}
  X(n-\Delta)\\
  \vdots\\
  X(n-\Delta-K+1)
  \end{bmatrix},\\
\vec g&=\begin{bmatrix}
  G(\Delta)\\
  \vdots\\
  G(\Delta+K-1)
  \end{bmatrix},\\
\hat r(n)&=\vec g^H\vec x(n),\\
E(n)&=X(n)-\hat r(n).
\end{aligned}\tag{7-3}$$

由于上标 $H$ 表示共轭转置，内积 $\vec g^H\vec x(n)$ 展开为 $\sum_{k=\Delta}^{\Delta+K-1}G^*(k)X(n-k)$，与式(7-1)完全一致。在离线批处理模型中，滤波器向量 $\vec g$ 在整段录音内保持时不变（对应房间声学路径固定），而残差功率方差 $\lambda(n)$ 随帧号 $n$ 自由变化（对应说话人语音包络起伏）。

正是“时不变房间滤波器 + 时变语音方差”的分离假设，构成了 WPE 逆功率加权的物理根基。原始推导见 [Nakatani 等（2010）](https://doi.org/10.1109/TASL.2010.2052251)，简洁的交替更新总结可对读 [Kinoshita 等（2017，§3.1 式(8)～(12)）](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.pdf)。

为了写出似然函数，需要给残差复谱 $E(n)$ 指定概率分布。令复标量 $E=a+\mathrm{j}b$，设实部 $a$ 与虚部 $b$ 为独立、零均值且方差均为 $\lambda/2$ 的实高斯变量，则总模平方期望 $\mathbb{E}[|E|^2]=\mathbb{E}[a^2]+\mathbb{E}[b^2]=\lambda$。同时，展开平方 $E^2=(a^2-b^2)+\mathrm{j}\,2ab$ 可见，实部与虚部等方差且独立让期望 $\mathbb{E}[E^2]=(\lambda/2-\lambda/2)+\mathrm{j}\cdot 0=0$，即伪协方差恒为零——几何上说明复谱在复平面上不存在偏心椭圆拉伸，绕原点旋转任意相位分布完全不变。

满足这一相位旋转不变条件的分布称为**圆对称（proper）复高斯分布**（详见[第 0 章 §0.5](00_math-foundations.md#sec-0-5)），其概率密度函数为：

$$p(E\mid\lambda)=\frac{1}{\pi\lambda}
\exp\!\left(-\frac{|E|^2}{\lambda}\right).
\tag{7-4}$$

对比实高斯密度时，读者常会问：指数上的 $1/2$ 和分母里的根号去了哪里？把两个方差为 $\lambda/2$ 的独立实高斯密度相乘即可看清：

$$\begin{aligned}
p(a)p(b)
&=\frac{1}{\sqrt{2\pi(\lambda/2)}}
  \exp\!\left(-\frac{a^2}{2(\lambda/2)}\right)\\
&\quad\cdot\frac{1}{\sqrt{2\pi(\lambda/2)}}
  \exp\!\left(-\frac{b^2}{2(\lambda/2)}\right).
\end{aligned}$$

化简后，两个 $\sqrt{\pi\lambda}$ 相乘得到 $\pi\lambda$，指数里 $2(\lambda/2)$ 中的 $2$ 与 $1/2$ 恰好约去，合并为 $-|E|^2/\lambda$。注意 $\lambda$ 的量纲是功率（幅度平方），不是幅度本身。

这里还要补充实信号单边谱的两处端点细节。式(7-4)严格适用于频谱内部的复数频点；实信号 STFT 的直流分量（$f=0$）以及偶数 FFT 长度下的奈奎斯特分量（$f=N/2$）恒为纯实数，虚部恒为零，并不满足实虚部等方差的圆对称复高斯假设。

若对这两个实端点改用零均值实高斯密度 $(2\pi\lambda)^{-1/2}\exp[-E^2/(2\lambda)]$，每帧与参数相关的负对数似然变为 $\frac{1}{2}\ln\lambda+\frac{E^2}{2\lambda}$，恰是式(7-4)复数目标的一半。单频点目标整体乘常数 $1/2$ 不改变滤波器闭式解与方差更新式，因此工程代码常对全部单边频点复用同一套更新公式，但理论上应区分两类端点（见[第 2 章 §2.5](02_basics-signal-model.md#sec-2-5)）。

#### 从条件似然到加权最小二乘

预测第 $n$ 帧需要回看到最远的第 $n-\Delta-K+1$ 帧，因此录音开头的若干帧缺少完整历史。固定启动历史后，记拥有完整 $K$ 个历史抽头的有效帧索引集合为 $\mathcal V$。给定过去观测时，假设当前预测残差 $E(n)$ 服从式(7-4)，按条件概率链式法则将所有 $n\in\mathcal V$ 的条件密度连乘，得到条件似然函数 $L$：

$$L=\prod_{n\in\mathcal V}
\frac{\exp[-|E(n)|^2/\lambda(n)]}{\pi\lambda(n)}.
\tag{7-5}$$

这里并不是假设观测序列 $X(n)$ 各帧彼此统计独立；恰恰相反，过去帧 $X(n-k)$ 已作为已知条件进入条件均值 $\vec g^H\vec x(n)$，链式法则据此把联合密度拆为各帧条件新息密度的乘积。

这里还有一个决定算法成败的概率关键点：**从观测到残差的变量替换雅可比行列式为何恒等于 $1$？** 用 $3$ 帧观测与单抽头（$K=1$）直接写出变换矩阵就能看清：局部以 $1,2,3$ 标帧并取启动边界 $X(0)=0$，当保护延迟 $\Delta=1$ 时，$E(1)=X(1)$、$E(2)=X(2)-g^*X(1)$、$E(3)=X(3)-g^*X(2)$，写成矩阵即为：

$$\begin{bmatrix}E(1)\\E(2)\\E(3)\end{bmatrix}
=\begin{bmatrix}1&0&0\\-g^*&1&0\\0&-g^*&1\end{bmatrix}
\begin{bmatrix}X(1)\\X(2)\\X(3)\end{bmatrix}.$$

只要 $\Delta\ge 1$ 且当前帧系数钉死为 $1$，整段映射矩阵 $\mathbf J$ 始终是主对角线全为 $1$ 的下三角矩阵，行列式等于对角元之积 $1\times 1\times 1=1$（实空间体积因子 $|\det\mathbf J|^2=1$）——几何上只做剪切而不压缩体积，因此观测的条件密度精确等于残差密度，优化时天然封死平凡零解。反之，若违规取 $\Delta=0$ 让当前帧也乘上待估权重 $g_0^*$，主对角元立刻变为 $1-g_0^*$，复矩阵行列式为 $\det\mathbf J=(1-g_0^*)^3$，复变量代换进入实概率密度的雅可比因子为 $|\det\mathbf J|^2=|1-g_0^*|^6$，观测似然不再等于残差似然；此时**若仍沿用不含雅可比屏障的残差代价式(7-6)/(7-7)**，优化器只需取 $g_0^*=1$ 就能令映射奇异并把残差与直达语音一并吃光、塌缩到零解。

对式(7-5)逐项取负自然对数展开，把乘积化为求和：

$$-\ln L=\sum_{n\in\mathcal V}\left(
\frac{|E(n)|^2}{\lambda_n}+\ln\lambda_n+\ln\pi
\right).$$

略去与优化变量无关的常数项 $|\mathcal V|\ln\pi$，得到离线 WPE 的联合代价函数（单频点下简记 $\lambda_n=\lambda_{nf}$）：

$$\begin{aligned}
\mathcal J(\vec g,\lambda)
&=\sum_{n\in\mathcal V}\frac{|E(n)|^2}{\lambda_n}
+\sum_{n\in\mathcal V}\ln\lambda_n.
\end{aligned}\tag{7-6}$$

在式(7-6)中，$\vec g$ 与 $\lambda_n$ 通过除法耦合，无法直接写出联合闭式解；但固定其中一组变量后，另一组的子问题就十分简洁。先固定所有正功率 $\lambda_n>0$，右侧第二项成为常数，问题退化为标准**加权最小二乘（Weighted Least Squares，WLS）**：

$$\begin{aligned}
J(\vec g)&=\sum_{n\in\mathcal V}
\frac{|X(n)-\vec g^H\vec x(n)|^2}{\lambda_n},\\
\hat{\vec g}&=\arg\min_{\vec g}J(\vec g).
\end{aligned}\tag{7-7}$$

**为什么非要用逆方差 $1/\lambda_n$ 加权，而不能用普通最小二乘（OLS）？** 如果去掉 $1/\lambda_n$（等价于每帧权重全取 $1$），语音里能量最强的重读元音帧比音节尾部的混响高出二三十分贝，会在平方和里独占绝大部分话语权；预测器为了压低总平方误差，会拼命拟合强元音的共振峰，把干净元音削薄伤及音色。乘上 $1/\lambda_n$ 相当于按每帧自身的“正常响度”重新分配投票权：强元音帧方差大、投票权自动缩小；音节结束后的停顿间隙与弱拖尾方差小、投票权成倍放大，迫使预测器把回归精力集中到纯混响拖尾上。

#### 展开复数二次型，再解正规方程

**为什么复数二次型求导后 $\mathbf R\vec g$ 前面没有系数 $2$？** 习惯实数微积分的读者知道，实二次型 $\vec g^\top\mathbf R\vec g$ 求导会冒出 $2\mathbf R\vec g$。在复数域，模平方 $|g|^2=gg^*$ 包含复共轭，不满足柯西—黎曼方程，工程上采用**维尔廷格（Wirtinger）复数微积分**（详证见[第 0 章 §0.4.1](00_math-foundations.md#sec-0-4-1) 与[附录 A](16_appendix-symbols-math.md)）。

用一维复标量 $g=u+\mathrm{j}v$ 把这一步算透：$|g|^2=u^2+v^2$，其对实部与虚部的实偏导分别为 $2u$ 和 $2v$。按 Wirtinger 共轭偏导定义 $\frac{\partial}{\partial g^*}=\frac{1}{2}\bigl(\frac{\partial}{\partial u}+\mathrm{j}\frac{\partial}{\partial v}\bigr)$，前置因子 $\frac{1}{2}$ 恰好与系数 $2$ 约消：

$$\frac{\partial |g|^2}{\partial g^*}
=\frac{1}{2}(2u+\mathrm{j}\,2v)=u+\mathrm{j}v=g.$$

形式上，只需把 $\vec g$ 与 $\vec g^*$ 视作彼此独立的变量：对 $\vec g^H\mathbf R\vec g=\sum_{i,j}g_i^* R_{ij}g_j$ 仅就共轭分量 $g_i^*$ 求导、把非共轭分量 $g_j$ 当作常数，结果就是 $\sum_j R_{ij}g_j=(\mathbf R\vec g)_i$，无需再乘 $2$，且实值代价函数的无约束驻点条件为 $\frac{\partial J}{\partial \vec g^*}=\vec 0$。

固定正功率后，$J(\vec g)$ 是半正定二次型，驻点即为全局极小点；若正规矩阵严格正定，解唯一。按复共轭定义 $|z|^2=z^*z$ 与标量共轭关系 $(\vec g^H\vec x)^*=\vec x^H\vec g$ 逐步展开单帧残差模平方：

$$\begin{aligned}
|X(n)-\vec g^H\vec x(n)|^2
&=\bigl(X^*(n)-\vec x^H(n)\vec g\bigr)
  \bigl(X(n)-\vec g^H\vec x(n)\bigr)\\
&=|X(n)|^2-X(n)\vec x^H(n)\vec g
  -X^*(n)\vec g^H\vec x(n)\\
&\quad+\vec g^H\vec x(n)\vec x^H(n)\vec g.
\end{aligned}$$

中间两项互为复共轭，相加恒为实数。将上式除以 $\lambda(n)>0$ 并对 $n\in\mathcal V$ 求和，先明确定义三组跨帧统计量——常数项 $c$、$K\times K$ 逆功率加权自相关矩阵 $\mathbf R$ 与 $K\times 1$ 加权互相关向量 $\vec r$：

$$\begin{aligned}
c&=\sum_{n\in\mathcal V}\frac{|X(n)|^2}{\lambda(n)},\\
\mathbf R&=\sum_{n\in\mathcal V}
  \frac{\vec x(n)\vec x^H(n)}{\lambda(n)},\\
\vec r&=\sum_{n\in\mathcal V}
  \frac{\vec x(n)X^*(n)}{\lambda(n)}.
\end{aligned}$$

核对交叉项可知 $\vec r^H=\sum_{n\in\mathcal V}X(n)\vec x^H(n)/\lambda(n)$ 且 $\vec g^H\vec r=\sum_{n\in\mathcal V}X^*(n)\vec g^H\vec x(n)/\lambda(n)$，于是式(7-7)整理为标准厄米二次型：

$$J(\vec g)=c-\vec r^H\vec g-\vec g^H\vec r+\vec g^H\mathbf R\vec g.$$

按前述 Wirtinger 法则，把 $\vec g$ 视为常数、仅对 $\vec g^*$（即带共轭转置的 $\vec g^H$）逐项求导：

$$\begin{aligned}
\frac{\partial c}{\partial \vec g^*}&=\vec 0,\qquad
\frac{\partial (-\vec r^H\vec g)}{\partial \vec g^*}=\vec 0,\\
\frac{\partial (-\vec g^H\vec r)}{\partial \vec g^*}&=-\vec r,\qquad
\frac{\partial (\vec g^H\mathbf R\vec g)}{\partial \vec g^*}=\mathbf R\vec g.
\end{aligned}$$

将四项导数相加并令 $\frac{\partial J}{\partial \vec g^*}=\mathbf R\vec g-\vec r=\vec 0$，汇总 $K\times K$ 复数正规方程及其统计量累加公式如下：

$$\begin{aligned}
\mathbf R\vec g&=\vec r,\\
\mathbf R&=\sum_{n\in\mathcal V}
  \frac{\vec x(n)\vec x^H(n)}{\lambda(n)},\\
\vec r&=\sum_{n\in\mathcal V}
  \frac{\vec x(n)X^*(n)}{\lambda(n)}.
\end{aligned}\tag{7-8}$$

核对式(7-8)的维度与共轭位置：$\vec x(n)\in\mathbb{C}^{K\times 1}$ 与 $\vec x^H(n)\in\mathbb{C}^{1\times K}$ 构成的外积累加为 $K\times K$ 厄米半正定矩阵 $\mathbf R$。因为对任意 $\vec u\in\mathbb{C}^{K\times 1}$，都有 $\vec u^H\mathbf R\vec u=\sum_{n\in\mathcal V}|\vec u^H\vec x(n)|^2/\lambda(n)\ge 0$。

互相关向量 $\vec r\in\mathbb{C}^{K\times 1}$ 中的当前观测带有共轭 $X^*(n)$，与式(7-3)的预测项 $\vec g^H\vec x(n)$ 保持一致。未加载的 $\mathbf R$ 要严格正定可逆，不仅要求有效帧数 $|\mathcal V|\ge K$，还要求历史向量张成整个 $\mathbb{C}^K$ 空间；若输入全是共线信号或静音，即使帧数很多，$\mathbf R$ 依然秩亏（见练习 [E07-03](#e07-03)）。

工程实现中常引入相对对角加载以防止 $\mathbf R$ 接近奇异时系数爆炸；按全书规范 N6，绝对加载记为 $\varepsilon$，无量纲相对加载记为 $\alpha_{\mathrm{dl}}$：

$$\begin{aligned}
(\mathbf R+\varepsilon\mathbf I)\vec g&=\vec r,\\
\varepsilon&=\alpha_{\mathrm{dl}}\operatorname{tr}(\mathbf R)/K.
\end{aligned}\tag{7-9}$$

无量纲比例系数 $\alpha_{\mathrm{dl}}\ge 0$ 乘上对角平均功率 $\operatorname{tr}(\mathbf R)/K$ 后，绝对加载量 $\varepsilon$ 与 $\mathbf R$ 同量纲。固定 $\lambda$ 与 $\varepsilon$ 时，式(7-9)等价于最小化带吉洪诺夫（Tikhonov）$L_2$ 惩罚的目标 $J(\vec g)+\varepsilon\|\vec g\|_2^2$：它通过限制抽头范数换取稳定性，原无加载误差 $J(\vec g)$ 会略高于无加载最优解（见练习 [E07-08](#e07-08)）。

若某频点输入全为零，$\operatorname{tr}(\mathbf R)=0$ 会使 $\varepsilon=0$，此时应直接旁路输出零谱；矩阵正定时优先用 Cholesky 分解求解而不显式求逆。多通道强共线场景下如何避开构造 $\mathbf R$ 带来的条件数平方损失，将在 §7.3 给出直接设计矩阵求解法。

#### 功率更新、地板与交替迭代闭环

完成“固定功率 $\lambda$ 求滤波器 $\vec g$”之后，再看交替优化的另一半：**固定滤波器系数 $\vec g$，更新每帧早期语音功率 $\lambda(n)$**。此时残差能量 $a_n=|E(n)|^2\ge 0$ 为已知非负常数，式(7-6)对各帧解耦，第 $n$ 帧只需独立最小化一维函数 $f(\lambda)=a_n/\lambda+\ln\lambda$（$\lambda>0$）：

$$f'(\lambda)=-\frac{a_n}{\lambda^2}+\frac{1}{\lambda}
=\frac{\lambda-a_n}{\lambda^2}.$$

当 $a_n>0$ 时，导数在 $\lambda<a_n$ 处为负、在 $\lambda>a_n$ 处为正，故 $\hat\lambda(n)=a_n$ 是全局唯一极小点。若某帧残差恰好为零（$a_n=0$），$f(\lambda)=\ln\lambda$ 在 $\lambda\downarrow 0^+$ 时趋向 $-\infty$，下一轮计算 $1/\lambda(n)$ 也会发生除零崩溃。工程上因此引入正数功率地板 $\lambda_{\min}>0$，即在闭区间 $\lambda(n)\ge\lambda_{\min}$ 内更新：

$$\begin{aligned}
\hat\lambda(n)&=a_n\quad(a_n>0),\\
\hat\lambda_{\mathrm{floor}}(n)
&=\max\{a_n,\lambda_{\min}\}.
\end{aligned}\tag{7-10}$$

当 $a_n<\lambda_{\min}$ 时，整个可行区间内均有 $f'(\lambda)>0$，函数单调递增，左端点 $\lambda_{\min}$ 正是受约束问题的精确最优解。部分实现还会对 $|E(n)|^2$ 做跨相邻帧滑动平均平滑以刻画语音包络连续性；这改动了功率先验策略，诊断时不应再假定未经修改的原似然式(7-6)每轮单调下降（见练习 [E07-09](#e07-09)）。

从更一般的稀疏先验视角看，[Jukić、van Waterschoot、Gerkmann 与 Doclo（*IEEE/ACM TASLP*，2015）](https://doi.org/10.1109/TASLP.2015.2438549) 将 WPE 纳入多通道 $\ell_p$ 范数稀疏线性预测与迭代重加权最小二乘（IRLS）框架。其概率桥很直观：若把早期语音残差建模为复广义正态分布（GGD），密度满足 $p(E)\propto \exp(-|E|^p/\beta)$，最大化似然便等价于最小化 $\sum_n |E(n)|^p$；把 $|E(n)|^p$ 拆写成 $|E(n)|^{p-2}|E(n)|^2$，每轮将前一轮残差幅度固定为权重 $w(n)=(|E(n)|^2+\lambda_{\min})^{p/2-1}$，非凸目标就转化为可闭式求解的 IRLS 加权最小二乘。

由此一根参数轴串联起三种特例：$p=2$ 退化为恒权普通最小二乘（OLS），$0<p\le 1$ 压低强直达音节权重实现稀疏 $\ell_p$ 预测；而由微积分极限 $\lim_{p\to 0}\frac{|E|^p-1}{p}=\ln|E|$ 可见，随着 $p\to 0$，稀疏罚项平滑过渡到对数能量 $\ln|E|^2$，权重指数 $p/2-1$ 恰好落到 $-1$，直接对应标准时变高斯 WPE 的逆功率权重 $1/(|E(n)|^2+\lambda_{\min})$。

这一“固定方差求滤波器、固定滤波器更新方差”的交替过程将在 [§7.3](#sec-7-3) 扩展至多通道。[图 99](#fig-99) 用 $t$ 与 $f$ 标记帧号和频点，展示两步如何交替以及方差如何影响权重。

每个频点的一轮工程迭代可以按以下顺序执行：

1. 用观测功率初始化 $\lambda^{(0)}$，声明下限及其参考尺度。
2. 从 $n=\Delta+K-1$ 起构造完整历史，固定这一轮的有效帧集合。
3. 用当前功率累加式(7-8)，按声明的加载方式（如式(7-9)）求系数。
4. 由新系数计算残差，再按声明的地板和平滑方式更新功率。
5. 达到迭代上限，或声明的诊断量变化阈值时停止；同时报告失败、旁路和矩阵条件。

固定有效帧集合、无加载、无平滑且各次精确更新存在时，交替求解对应同一目标的坐标最小化；采用固定约束 $\lambda\ge\lambda_{\min}$ 时，式(7-10)仍是该可行域内的精确更新，目标值同样不增。加载会引入惩罚项，功率平滑也会改变更新，须分别说明其目标，不能自动宣称原似然每轮下降。目标单调不增本身不保证迭代点收敛到驻点，更不保证全局最优；驻点结论还需满足正则性与有界性条件。

边界检查包括：$K=0$ 时旁路为输入；零频点不求逆；共同缩放观测及功率后，相对加载的滤波器形状保持不变。

#### 算例 7-3：加权最小二乘求解器的手算（单抽头 $K=1$、3 个有效帧）

**输入与口径**：取单通道、单频点、单抽头 $K=1$、保护延迟 $\Delta=3$，未知数仅有一个实标量 $g=G(3)$。从零开始计帧，给定六帧实数观测 $X(0{:}5)=[0.8,\ 0.5,\ 0.4,\ 1.0,\ 0.6,\ 0.2]$。

首个具备完整历史的帧号为 $\Delta+K-1=3$，前三帧 $n=0,1,2$ 只作历史输入。在有效帧集合 $\mathcal V=\{3,4,5\}$ 上，当前观测依次为 $X(n)=[1.0,\ 0.6,\ 0.2]$，对应历史回归量为 $x(n)=X(n-3)=[0.8,\ 0.5,\ 0.4]$。固定逆功率权重 $w(n)=1/\lambda(n)=[1,\ 4,\ 1]$（第 $4$ 帧方差 $\lambda(4)=0.25$ 最小，获 $4$ 倍权重），零对角加载，求闭式解 $\hat g$。

**逐步代入与中间数字**：在实数单抽头特例下，式(7-8)退化为标量方程 $R g=r$，其中 $R=\sum_{n=3}^5 w(n)x^2(n)$、$r=\sum_{n=3}^5 w(n)x(n)X(n)$：

$$\begin{aligned}
R&=1\times0.8^2+4\times0.5^2+1\times0.4^2\\
&=0.64+1.00+0.16=1.80,\\
r&=1\times0.8\times1.0+4\times0.5\times0.6+1\times0.4\times0.2\\
&=0.80+1.20+0.08=2.08.
\end{aligned}$$

**最终结果与加权作用**：相除得 $\hat g=2.08/1.80\approx1.156$（人为构造算例的回归斜率可大于 $1$，不代表无源房间能量增益）。三帧局部比值 $X(n)/x(n)$ 依次为 $1.25$、$1.20$ 与 $0.50$。

若去掉逆功率加权（权重全取 $1$），则 $R=1.05$、$r=1.18$，普通最小二乘解为 $\hat g_{\mathrm{ols}}=1.18/1.05\approx1.124$；给第 $4$ 帧施加 $4$ 倍权重后，估计值从 $1.124$ 向第 $4$ 帧的比值 $1.20$ 拉近到 $1.156$。当 $K>1$ 或升至多通道时，矩阵正规方程自动完成同样的加权牵引。

#### 图 20：单通道离线 WPE 语谱图对比与双指标检验

在进入多通道 MIMO-WPE 之前，先用一段合成混响音节直观看清**单通道离线 WPE** 的语谱图变化与单麦能力上限。

<a id="fig-20"></a>![图20：单通道 WPE 去混响语谱图对比](../figures/fig20_wpe.png)

**仿真口径**：输入为 $16\ \mathrm{kHz}$、时长 $1.4\ \mathrm{s}$ 的确定性合成谐波音节；合成 RIR 含 $10\ \mathrm{ms}$（$160$ 点）直达传播延迟与指数衰减随机混响尾（$T_{60}=0.6\ \mathrm{s}$，$\mathrm{DRR}=6\ \mathrm{dB}$）。STFT 采用 $512$ 点（$32\ \mathrm{ms}$）对称汉宁窗与 $128$ 点（$8\ \mathrm{ms}$）帧移，全段共 $172$ 帧；单通道离线 WPE 设 $\Delta=6$、$K=10$、迭代 $3$ 次。

为使三幅子图严格对齐在同一接收时间轴上，干净参考信号被因果延迟了 $160$ 点。图面纵轴聚焦展示谐波最密集的 $0$～$2.5\ \mathrm{kHz}$ 频段并共用颜色标尺，客观指标则在全部 $257$ 个单边频点（$0$～$8\ \mathrm{kHz}$）上统计。

沿时间横轴对照阅读三个子图，重点留意图中的两对红色虚线高亮框：

- **图 20(a)（干净参考）**：每个音节起止边界干脆利落，音节之间的停顿间隙呈深色低能量背景；
- **图 20(b)（混响输入）**：每个音节结束后，水平谐波亮带后面都拖出明显横向亮雾并渗入下一音节开头，左侧红框内“静音缝隙被尾声填满”，右侧红框内“句末晚期混响长尾”清晰可见，安静帧能量比为 $-17.6\ \mathrm{dB}$；
- **图 20(c)（WPE 输出）**：左侧红框内“缝隙重现清晰暗带”，右侧红框内“晚期拖尾显著抑制”，安静帧能量比降至 $-20.1\ \mathrm{dB}$。

定性观感之外，工程评估应把**停顿区拖尾压制**与**发声区目标保真度**拆成两项独立指标。按干净参考的逐帧全带能量划分集合：不低于峰值 $10\%$ 的 $96$ 帧为有声活动帧 $\mathcal A$，不高于峰值 $1\%$ 的 $61$ 帧为安静停顿帧 $\mathcal Q$（其余 $15$ 帧过渡段不计入）。对待评复谱 $Y$，定义静音区谱能量占比 $L_Q(Y)$：

$$\begin{aligned}
Q(Y)&=\sum_{n\in\mathcal Q,f}|Y(n,f)|^2,\\
T(Y)&=\sum_{n,f}|Y(n,f)|^2,\\
L_Q(Y)&=10\log_{10}\frac{Q(Y)}{T(Y)}.
\end{aligned}\tag{7-11}$$

在图 20 中，混响输入与 WPE 输出的 $L_Q$ 分别为 $-17.56\ \mathrm{dB}$ 与 $-20.13\ \mathrm{dB}$（改善 $2.57\ \mathrm{dB}$）；若看静音区绝对能量 $Q(Y)$，则从 $11884.24$ 降至 $4119.55$（下降 $4.60\ \mathrm{dB}$），两者差值源于总能量 $T(Y)$ 同步从 $677482.17$ 降至 $424136.95$。

再考核有声段 $\mathcal A$ 的语音失真。把 $\mathcal A$ 中待评复谱与干净参考分别拉直成列向量 $\vec y$ 与 $\vec s$，先通过最小化 $\|a\vec y-\vec s\|_2^2$ 拟合单个全局复标量增益 $a=\vec y^H\vec s/\|\vec y\|_2^2$（分母 $\vec y^H\vec y=\|\vec y\|_2^2$，仅消除统一缩放与全局相移），再除以参考能量 $\|\vec s\|_2^2$，定义归一化均方误差（Normalized Mean Squared Error，NMSE）：

$$\begin{aligned}
a&=\frac{\vec y^H\vec s}{\vec y^H\vec y},\\
\mathrm{NMSE}&=\frac{\|a\vec y-\vec s\|_2^2}{\|\vec s\|_2^2},\\
L_{\mathrm{NMSE}}&=10\log_{10}\mathrm{NMSE}.
\end{aligned}\tag{7-12}$$

编程实现时注意零能量边界：$T(Y)=0$ 或 $\vec s=\vec 0$ 时指标无定义；$\vec s\ne\vec 0$ 且 $\vec y=\vec 0$ 时直接记 $\mathrm{NMSE}=1$；$\mathrm{NMSE}=0$ 时对数值为 $-\infty$。

实测图 20 的有声段 $L_{\mathrm{NMSE}}$ 在混响输入上为 $-8.67\ \mathrm{dB}$，经单通道 WPE 后变为 $-7.70\ \mathrm{dB}$，略微恶化约 $0.97\ \mathrm{dB}$；该仿真采用居中 $5$ 帧功率平滑、功率地板 $10^{-5}$ 与相对加载 $10^{-6}$，完整数据见[图 20 数值报告](../codes/chapters/ch07/reports/figure20_wpe.json)。

初看这组数字，初学者容易产生疑问：既然有声段 NMSE 反而变差了 $0.97\ \mathrm{dB}$，WPE 到底值不值得开？答案在于区分**单通道纯谐波合成极限**与**真实多麦语音场景**：图 20 的测试源是高度周期性的稳定谐波，单通道预测器在压低停顿区拖尾的同时，难免略微削弱有声段自身的可预测谐波。

对照 [§7.1 真实会议室听诊室（G06）](#sec-7-1) 的同源实测就能看清全局：在真实大会议室录音（$T_{60}=0.746\ \mathrm{s}$）上，单麦 WPE 已将 SI-SDR 从 `-17.14 dB` 提升至 `-16.00 dB`（`+1.14 dB`），而升到 4 麦 MIMO-WPE 后更直接跃升至 `-12.67 dB`（`+4.47 dB`）。下一节展开多通道 MIMO-WPE，正是为了用空间多路自由度彻底打开这一瓶颈。

<a name="sec-7-3"></a>

### 7.3 多通道 WPE

#### 多输出预测器的矩阵排列

单支麦克风只能靠单条通道过去帧的自相关去猜混响，保护延迟一拉长，单路预测能力就会迅速衰减。在真实房间里，墙壁反射会在空间各处制造出不同的驻波与频域深谷：某支麦克风在某个频率恰好落进“声学盲区”时，相隔几厘米的另一支麦克风往往正处在信号波峰上。多麦克风阵列从不同空间位置同步采样同一声场，跨通道历史互相补位，提供了远比单麦丰富的声场自由度（正如 [§7.6 进阶深化](#sec-7-6)中 MINT 所揭示的）。多输入多输出（Multiple-Input Multiple-Output，MIMO）WPE（Yoshioka 与 Nakatani，2012）在预测第 $m$ 支麦克风（$m=1,\dots,M$）的当前帧时，同时利用**全部 $M$ 支麦克风**过去 $K$ 个滞后帧的观测做线性组合。

固定频点并省略下标 $f$，先写出第 $k$ 个滞后帧上全部 $M$ 支麦克风对第 $m$ 路输出的跨通道预测贡献 $b_{m,k}(n)$。这里约定 $G_{m',m}(k)$ 的首位 $m'$ 为历史输入通道、次位 $m$ 为输出通道，对应下文式(7-14)滞后子块 $\mathbf G_k\in\mathbb{C}^{M\times M}$ 的第 $(m',m)$ 元，从而 $(\mathbf G_k^H)_{m,m'}=G^*_{m',m}(k)$ 无需额外转置：

$$b_{m,k}(n)=\sum_{m'=1}^M
G^*_{m',m}(k)X_{m'}(n-k).$$

将 $K$ 个滞后抽头的贡献累加，便得到第 $m$ 支麦克风的晚期混响预测 $\hat r_m(n)$ 与残差 $E_m(n)$：

$$\begin{aligned}
\hat r_m(n)&=\sum_{k=\Delta}^{\Delta+K-1}b_{m,k}(n),\\
X_m(n)&=E_m(n)+\hat r_m(n).
\end{aligned}\tag{7-13}$$

核对式(7-13)的参数规模：每个滞后 $k$ 上都有一张 $M\times M$ 复系数矩阵；跨 $K$ 个滞后堆叠后，单帧历史回归向量长度升至 $D=MK$，联合滤波器矩阵维度为 $D\times M$，正规矩阵 $\mathbf R$ 尺寸也从单通道的 $K\times K$ 扩大为 $MK\times MK$。

编写多通道代码或调用外部库时，最隐蔽的错误是“矩阵形状合法，但通道轴与滞后轴展平顺序写反”。本书统一采用**按滞后帧优先排列（lag-major）**：把最近预测帧 $n-\Delta$ 的 $M$ 路观测排成列向量 $\vec X_{n-\Delta}\in\mathbb{C}^{M\times 1}$，紧接下一滞后帧 $\vec X_{n-\Delta-1}$，直至 $\vec X_{n-\Delta-K+1}$，拼成长 $D=MK$ 的历史列向量 $\vec q_n\in\mathbb{C}^{D\times 1}$。

记当前帧 $M$ 通道观测列向量为 $\vec X_n\in\mathbb{C}^{M\times 1}$，联合滤波器矩阵 $\mathbf G\in\mathbb{C}^{D\times M}$ 的第 $m$ 列存放预测第 $m$ 麦的 $D$ 个系数，则多通道正规方程与残差输出紧凑写为：

$$\begin{aligned}
\vec q_n&=\begin{bmatrix}
  \vec X_{n-\Delta}\\
  \vdots\\
  \vec X_{n-\Delta-K+1}
  \end{bmatrix},\\
\mathbf R&=\sum_{n\in\mathcal V}\vec q_n\vec q_n^H/\lambda_n,\\
\mathbf P&=\sum_{n\in\mathcal V}\vec q_n\vec X_n^H/\lambda_n,\\
\mathbf R\mathbf G&=\mathbf P,\\
\vec E_n&=\vec X_n-\mathbf G^H\vec q_n.
\end{aligned}\tag{7-14}$$

把最小多麦特例 $M=2,K=1$ 展开写成显式 $2\times 2$ 矩阵，就能一眼看清 $\mathbf G^H\vec q_n$ 怎样跨通道联动：此时历史向量为 $\vec q_n=\begin{bmatrix}X_1(n-\Delta)\\X_2(n-\Delta)\end{bmatrix}$，系数矩阵为 $\mathbf G=\begin{bmatrix}G_{11}&G_{12}\\G_{21}&G_{22}\end{bmatrix}$，取共轭转置后相乘得到：

$$\mathbf G^H\vec q_n
=\begin{bmatrix}G_{11}^*&G_{21}^*\\G_{12}^*&G_{22}^*\end{bmatrix}
\begin{bmatrix}X_1(n-\Delta)\\X_2(n-\Delta)\end{bmatrix}
=\begin{bmatrix}
G_{11}^*X_1(n-\Delta)+G_{21}^*X_2(n-\Delta)\\
G_{12}^*X_1(n-\Delta)+G_{22}^*X_2(n-\Delta)
\end{bmatrix}.$$

展开式的第 $1$ 行用两支麦的历史共同预测第 $1$ 麦拖尾，第 $2$ 行用两支麦的历史共同预测第 $2$ 麦拖尾；当 $K>1$ 时只需把更多滞后块纵向续接进来。

核对式(7-14)的矩阵形状与**单麦到多麦的维度映射**：单支麦克风只能沿着自己一条时间线回看 $K$ 帧；$M$ 支麦克风则在每个滞后帧同时拍下声场的 $M$ 个空间切面，把 $K$ 个滞后打包成 $D=MK$ 维空时历史向量 $\vec q_n$ 后，相当于用一张 $D\times M$ 的“跨空间—跨时间网格”同时预测全部 $M$ 路输出：

| 对象 | 单通道 WPE（$M=1$） | 多通道 MIMO-WPE（$M$ 麦，$D=MK$） | 物理与计算角色 |
|---|---|---|---|
| 当前观测 / 输出残差 | 标量 $X(n),E(n)$ | $M\times 1$ 列向量 $\vec X_n,\vec E_n$ | 同帧全部 $M$ 支麦同步输出，完整保留跨麦相位 |
| 延迟历史回归向量 | $K\times 1$ 向量 $\vec x(n)$ | $MK\times 1$ 滞后优先向量 $\vec q_n$ | 汇集 $M$ 个空间位置过去 $K$ 帧的声场快照 |
| 预测滤波器系数 | $K\times 1$ 向量 $\vec g$ | $MK\times M$ 矩阵 $\mathbf G$ | 第 $m$ 列用全部 $M$ 麦历史预测第 $m$ 麦拖尾 |
| 加权自相关 / 互相关 | $K\times K$ 阵 $\mathbf R$、$K\times 1$ 向量 $\vec r$ | $MK\times MK$ 阵 $\mathbf R$、$MK\times M$ 阵 $\mathbf P$ | $M$ 路输出共享同一张 $\mathbf R$，只需一次分解解齐 $M$ 列 |

正因为全部 $M$ 个输出通道共享同一个左端矩阵 $\mathbf R$，每个频点只需对 $\mathbf R$ 做**一次** Cholesky 分解即可同时解出 $\mathbf P$ 的全部 $M$ 列（复数手算见练习 [E07-08](#e07-08)，置换不变性见 [E07-10](#e07-10)）。这也是 G06 真实会议室录音中，4 麦 MIMO-WPE 相对单麦 WPE 额外多赚 `+3.33 dB` SI-SDR 的几何根源。

#### 直接设计矩阵求解：避免条件数平方

正规方程式(7-14)在多通道工程中需要格外留意数值精度：构造自相关阵 $\mathbf R=\mathbf A^H\mathbf A$ 会令条件数平方，即 $\kappa_2(\mathbf A^H\mathbf A)=\kappa_2(\mathbf A)^2$（[第 0 章 式(0-21)](00_math-foundations.md#sec-0-3-3)）。

双精度浮点约有 $16$ 位十进制精度，分辨极限约 $2.22\times 10^{-16}$：若两麦历史高度共线、有效差模仅 $10^{-9}$ 量级，直接解原矩阵仍可分辨，平方后却被压到 $10^{-18}$，在 $1+10^{-18}\approx 1$ 的舍入中被彻底吞噬。

为此，将单通道（$D=K,M=1$）与多通道（$D=MK$）统一写进矩阵最小二乘。因为标准求解器要求未知矩阵 $\mathbf G$ 位于右侧（$\|\mathbf A\mathbf G-\mathbf B\|_F^2$），而预测式 $\vec E_n=\vec X_n-\mathbf G^H\vec q_n$ 里 $\mathbf G^H$ 在左侧，先对两边取共轭转置得行向量 $\vec E_n^H=\vec X_n^H-\vec q_n^H\mathbf G$，就把 $\mathbf G$ 移到了右侧。

记有效帧数 $T_v=|\mathcal V|$、正权重 $w_n=1/\lambda_n$，构造加权设计矩阵 $\mathbf A\in\mathbb{C}^{T_v\times D}$（第 $n$ 行为 $\sqrt{w_n}\vec q_n^H$）与加权目标矩阵 $\mathbf B\in\mathbb{C}^{T_v\times M}$（第 $n$ 行为 $\sqrt{w_n}\vec X_n^H$）。

于是全部有效帧的加权残差平方和精确等于弗罗贝尼乌斯范数平方 $\|\mathbf A\mathbf G-\mathbf B\|_F^2$，且满足 $\mathbf A^H\mathbf A=\mathbf R$、$\mathbf A^H\mathbf B=\mathbf P$。结合式(7-9)的对角加载，得到增广最小二乘问题：

$$\begin{aligned}
\mathbf A_\varepsilon&=\begin{bmatrix}
  \mathbf A\\
  \sqrt\varepsilon\,\mathbf I_D
  \end{bmatrix},\\
\mathbf B_\varepsilon&=\begin{bmatrix}
  \mathbf B\\
  \mathbf 0
  \end{bmatrix},\\
J_\varepsilon(\mathbf G)
&=\|\mathbf A_\varepsilon\mathbf G-\mathbf B_\varepsilon\|_F^2,\\
\hat{\mathbf G}&=\arg\min_{\mathbf G}J_\varepsilon(\mathbf G),\\
\varepsilon&=\alpha_{\mathrm{dl}}\|\mathbf A\|_F^2/D.
\end{aligned}\tag{7-15}$$

展开分块范数可知下半块正好贡献 $\varepsilon\|\mathbf G\|_F^2$，且 $\|\mathbf A\|_F^2=\operatorname{tr}(\mathbf R)$，故式(7-15)与带加载的正规方程式(7-9)/(7-14)在精确算术下完全等价（$\varepsilon=0$ 时省去下方块即可）。在浮点运算中，直接对 $\mathbf A_\varepsilon$ 做 QR 或奇异值分解（SVD，见 [LAPACK 用户指南线性最小二乘章节](https://www.netlib.org/lapack/lug/node27.html)）可完全绕开条件数平方损失。

本书教学代码同时提供 `solver="normal"`（传统正规方程）与 `solver="design_lstsq"`（直接分解式(7-15)的 $\mathbf A_\varepsilon$）两条路径。练习 [E07-15](#e07-15) 用条件数为 $2\times 10^9$ 的二阶矩阵展示了两条路径的显著差异；对比诊断条件数时，也需留意两者相差平方关系。

对读代码时还需留意**张量轴序约定**：正文公式按时频分析习惯写作 $X(n,f)$ 或 $X_m(n,f)$，而仓内代码与 `nara_wpe` 为便于沿各频点独立并行批处理，多通道复谱张量统一排布为 `(F, M, T)`（单通道为 `(F, T)`，分别代表频点、通道与帧轴）。

#### 共享功率是一项模型选择

为什么式(7-14)中全部 $M$ 个输出通道可以共用同一个标量权重 $\lambda_n$，从而共享一张左端矩阵 $\mathbf R$？这源于一项明确的统计建模选择：将第 $n$ 帧 $M$ 维残差向量 $\vec E_n$ 建模为零均值球形圆对称复高斯分布 $\vec E_n\sim\mathcal{CN}(\vec 0,\lambda_n\mathbf I_M)$。

对孔径紧凑的阵列，同一说话人在各阵元上的短时包络起伏高度同步，用共享标量 $\lambda_n$ 既贴合物理直觉，又省去了分别构造和分解 $M$ 张矩阵的开销。不过，若某支麦克风硬件增益异常偏大，它就会主导球形模型的平均功率（见练习 [E07-06](#e07-06)）。

将式(7-4)推广到任意正定协方差阵 $\mathbf\Sigma\in\mathbb{C}^{M\times M}$，零均值多通道圆对称复高斯向量 $\vec E_n\sim\mathcal{CN}(\vec 0,\mathbf\Sigma)$ 的概率密度函数为（见[第 0 章 §0.5.1](00_math-foundations.md#sec-0-5-1)）：

$$p(\vec E_n\mid\mathbf\Sigma)
=\frac{1}{\pi^M\det\mathbf\Sigma}
\exp\!\bigl(-\vec E_n^H\mathbf\Sigma^{-1}\vec E_n\bigr).$$

对于缩放协方差 $\mathbf\Sigma=\lambda_n\mathbf C$，矩阵行列式随维度按 $M$ 次幂缩放，即 $\det(\lambda_n\mathbf C)=\lambda_n^M\det\mathbf C$。先取最简球形模型 $\mathbf C=\mathbf I_M$，有 $\det(\lambda_n\mathbf I_M)=\lambda_n^M$，取负对数产生 $M\ln\lambda_n$；指数二次型化简为 $A_n/\lambda_n$，其中 $A_n=\sum_{m=1}^M|E_m(n)|^2=\|\vec E_n\|_2^2$。省略常数 $M\ln\pi$ 后，单帧负对数似然及导数为：

$$\begin{aligned}
\ell_n(\lambda)&=M\ln\lambda+A_n/\lambda,\\
\ell_n'(\lambda)&=M/\lambda-A_n/\lambda^2,\\
\hat\lambda_n&=A_n/M\quad(A_n>0).
\end{aligned}\tag{7-16}$$

令导数为零便得到共享功率更新：对全部 $M$ 路残差模平方求算术平均，并在 $A_n=0$ 时以功率地板保护；逐通道独立方差与缩放单位阵模型对比见 [Yoshioka 与 Nakatani，2012，§V-A、§V-B](https://www.audiolabs-erlangen.de/resources/aps-w23/papers/sap_Yoshioka2012.pdf)。

<a id="fig-99"></a>![图99：离线 WPE 交替迭代（IRLS）与时变方差加权机理](../figures/fig99_wpe_irls_variance.png)

结合图 99 可以把式(7-14)与式(7-16)组成的多通道离线交替迭代闭环一眼看清（图中以 $t,f$ 标帧号与频点，对应正文的 $(n,f)$ 与 $\lambda_{nf}$）：

- **图 99(a)（IRLS 两步交替闭环）**：首轮用混响输入功率初始化方差 $\lambda_{t,f}^{(0)}=\max(\|\vec X_{t,f}\|_2^2/M,\lambda_{\min})$。步骤 1 固定方差、用延迟历史堆叠向量 $\vec q_{t,f}$ 求解加权最小二乘滤波器 $\mathbf G_f$ 并输出残差 $\vec E_{t,f}=\vec X_{t,f}-\mathbf G_f^H\vec q_{t,f}$；步骤 2 按式(7-16)由最新残差更新目标语音方差 $\lambda_{t,f}\leftarrow\max(\|\vec E_{t,f}\|_2^2/M,\lambda_{\min})$ 并送回下一轮。每轮都根据新残差重新分配权重，单帧的残差功率和权重可随迭代升降。
- **图 99(b)（语音包络与逆方差权重 $1/\lambda_{t,f}$ 互补）**：蓝色实线与橙色虚线示意混响语音包络及其对应的逆方差权重。在强直达音节峰值处（约 $0.2\ \mathrm{s}$ 与 $0.7\ \mathrm{s}$），较低的权重减弱这些帧对加权拟合的影响，能降低目标被抵消的风险。在音节后的衰减段（约 $0.4$～$0.6\ \mathrm{s}$），较高的权重使较弱的残差也能影响拟合，$\lambda_{\min}$ 为逆权重设定上限。持续纯音即使在权重很低时也可被抵消，见 [E07-13](#e07-13)。

读者常会进一步追问：紧凑阵列上的早期直达声在各麦之间高度空间相干（协方差并非 $\mathbf I_M$），为何固定 $\lambda_n$ 求解 $\mathbf G$ 时却不需要估计空间协方差？下面逐步展开这一消去性质。假设残差服从空间相关模型 $\vec E_n\sim\mathcal{CN}(\vec 0,\lambda_n\mathbf C)$，其中 $\mathbf C\in\mathbb{C}^{M\times M}$ 为跨帧时不变的厄米正定空间形状矩阵，代入 $\det(\lambda_n\mathbf C)=\lambda_n^M\det\mathbf C$ 得负对数似然（略去常数）为：

$$\begin{aligned}
\mathcal J(\mathbf G,\lambda)
&=\sum_{n\in\mathcal V}\Bigl(M\ln\lambda_n+\ln\det\mathbf C\\
&\quad+\frac{1}{\lambda_n}
  \vec E_n^H\mathbf C^{-1}\vec E_n\Bigr).
\end{aligned}$$

固定所有 $\lambda_n>0$ 与正定矩阵 $\mathbf C$ 对 $\mathbf G$ 最小化时，前两项为常数。利用标量等于其迹以及**矩阵迹的循环交换律** $\operatorname{tr}(\mathbf X\mathbf Y)=\operatorname{tr}(\mathbf Y\mathbf X)$，把不随帧号变化的 $\mathbf C^{-1}$ 移到外积左侧并提出求和号：

$$\begin{aligned}
\sum_{n\in\mathcal V}\frac{1}{\lambda_n}
\vec E_n^H\mathbf C^{-1}\vec E_n
&=\sum_{n\in\mathcal V}\frac{1}{\lambda_n}
  \operatorname{tr}\!\left(
  \mathbf C^{-1}\vec E_n\vec E_n^H\right)\\
&=\operatorname{tr}\!\Biggl[\mathbf C^{-1}
  \sum_{n\in\mathcal V}\frac{1}{\lambda_n}
  (\vec X_n-\mathbf G^H\vec q_n)
  (\vec X_n-\mathbf G^H\vec q_n)^H\Biggr]\\
&=\operatorname{tr}\!\Bigl[\mathbf C^{-1}\bigl(
  \mathbf S_X-\mathbf P^H\mathbf G
  -\mathbf G^H\mathbf P\\
&\quad+\mathbf G^H\mathbf R\mathbf G\bigr)\Bigr],
\end{aligned}$$

其中 $\mathbf S_X=\sum_{n\in\mathcal V}\vec X_n\vec X_n^H/\lambda_n$ 与 $\mathbf G$ 无关，$\mathbf R,\mathbf P$ 与式(7-14)一致。再做一次迹循环移位并略去无关项，含 $\mathbf G^*$ 的部分化为

$$\operatorname{tr}\bigl(
-\mathbf G^H\mathbf P\mathbf C^{-1}
+\mathbf G^H\mathbf R\mathbf G\mathbf C^{-1}\bigr).$$

这里用逐元素求和核验一条矩阵 Wirtinger 求导恒等式：与 §7.2 标量法则一致，把 $\mathbf G$ 与 $\mathbf G^*$ 视作彼此独立，仅对共轭项求导而固定 $\mathbf G$。

展开 $\operatorname{tr}(\mathbf G^H\mathbf M)=\sum_{i,j}(\mathbf G^H)_{ij}M_{ji}=\sum_{i,j}G_{ji}^*M_{ji}$，对 $G_{ji}^*$ 求偏导恰好取出 $M_{ji}$，故 $\frac{\partial\operatorname{tr}(\mathbf G^H\mathbf M)}{\partial\mathbf G^*}=\mathbf M$（[附录 C 式(18-8)](18_appendix-advanced-math.md#sec-18-4-1)）。

分别取 $\mathbf M=-\mathbf P\mathbf C^{-1}$ 与 $\mathbf M=\mathbf R\mathbf G\mathbf C^{-1}$ 对 $\mathbf G^*$ 求偏导；同时记白化能量 $q_n=\vec E_n^H\mathbf C^{-1}\vec E_n$，对单帧项 $M\ln\lambda_n+q_n/\lambda_n$ 关于 $\lambda_n$ 求导得 $M/\lambda_n-q_n/\lambda_n^2=0$，令两个导数均为零解得：

$$\begin{aligned}
\mathbf 0&=(\mathbf R\mathbf G-\mathbf P)\mathbf C^{-1},\\
\mathbf R\mathbf G&=\mathbf P,\\
\hat\lambda_n&=\frac{\vec E_n^H\mathbf C^{-1}\vec E_n}{M}.
\end{aligned}\tag{7-17}$$

由式(7-17)前两行可见：由于 $\mathbf C$ 正定可逆，两端右乘 $\mathbf C$ 即可消去 $\mathbf C^{-1}$（[Drude 等，2018，§4 式(4)后说明](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf)）。但观察第三行可知：虽然在**同一组给定权重 $\lambda_n$** 下 $\mathbf C$ 不影响当轮 $\mathbf G$，它却改变了白化功率更新 $\hat\lambda_n$，从而影响**下一轮迭代**的帧权重。

用一个二阶小例看清第三行的差异：取 $\mathbf C=\begin{bmatrix}1&1/2\\1/2&1\end{bmatrix}$，其逆 $\mathbf C^{-1}=\frac{4}{3}\begin{bmatrix}1&-1/2\\-1/2&1\end{bmatrix}$。对总能量同为 $2$ 的两个残差快照，同相 $\vec E=[1,1]^\top$ 给出 $\vec E^H\mathbf C^{-1}\vec E=4/3$ 与 $\hat\lambda=2/3$，反相 $\vec E=[1,-1]^\top$ 给出二次型 $4$ 与 $\hat\lambda=2$，而单位阵模型 $\mathbf C=\mathbf I_2$ 对两者均估出 $1$。

此外，若空间协方差 $\mathbf C_n$ 随帧快速变化（如说话人急走），$\mathbf C_n^{-1}$ 无法提到求和号外，右乘消去条件随之失效；若需联合估计未知 $\mathbf C$ 与 $\lambda_n$，还应附加如 $\operatorname{tr}(\mathbf C)=M$ 的尺度约束。

#### 帧数、阶数与计算成本

部署 MIMO-WPE 前要先算清有效样本数与矩阵规模。以 $M=8$ 麦圆阵、阶数 $K=10$ 为例，单频点历史维数为 $D=MK=80$，正规矩阵 $\mathbf R$ 尺寸为 $80\times 80$。总长为 $T$ 帧时，有效回归帧数为 $T_v=\max(0,T-\Delta-K+1)$；一旦 $T_v<80$，未加载的 $\mathbf R$ 必然秩亏，即便 $T_v\ge 80$，长静音或通道强相关仍会导致病态，工程上应联合监控 $T_v$、数值秩与条件数。

记有效帧数为 $T_v$、堆叠维数为 $D=MK$，单频点单轮迭代四个线性代数步骤的浮点运算阶数如下：

| 计算步骤 | 运算复杂度阶数 | 复杂度主导因素说明 |
|---|---|---|
| 累加加权自相关矩阵 $\mathbf R$ | $O(T_v D^2)$ | 长录音（$T_v\gg D$）时往往是整轮迭代最耗时的步骤 |
| 累加多输出互相关矩阵 $\mathbf P$ | $O(T_v D M)$ | 比构造 $\mathbf R$ 少乘一个阶数因子 $K$ |
| Cholesky 分解 $\mathbf R$ | $O(D^3)$ | 随通道数与抽头数乘积 $D=MK$ 的立方急剧增长 |
| 回代求解 $M$ 个输出通道 | $O(D^2 M)$ | 复用同一次三角分解因子，无需重复求逆 |

将上表开销乘以有效频点数 $F$ 与迭代轮数，即可估算整句批处理总算力。内存占用也可直接手算：在 $16\ \mathrm{kHz}$、$512$ 点 FFT 的 $F=257$ 单边频点下，若用 `complex128`（每元素 $16\ \mathrm{B}$）同时驻留全部 $80\times 80$ 矩阵 $\mathbf R$，仅此一项即需 $257\times 80^2\times 16=26\,316\,800\ \mathrm{B}\approx 25.10\ \mathrm{MiB}$，全部 $\mathbf G$（每频点 $80\times 8$）另占约 $2.51\ \mathrm{MiB}$。

一旦通道数翻倍至 $M=16$（$K=10,D=160$），$\mathbf R$ 与 $\mathbf G$ 的内存及 $O(T_v D^2)$ 累加开销均增至 $4$ 倍（分别约 $100.39\ \mathrm{MiB}$ 与 $10.04\ \mathrm{MiB}$），$O(D^3)$ 分解开销更增至 $8$ 倍。本书教学实现采用逐频循环处理；按频带阶梯削减 $K(f)$ 的内存与算力账本见 §7.8 与练习 [E07-21](#e07-21)，多通道识别收益的系统实验见 [Yoshioka 与 Nakatani（2012）](https://doi.org/10.1109/TASL.2012.2210879)。

#### 与空间处理组成系统

在远场会议转写与智能音箱前端中，MIMO-WPE 最经典的搭档是掩码驱动的 MVDR 或 GEV 波束形成器。先由多通道 WPE 削弱破坏空间相干性的晚期混响，使目标声源的空间协方差恢复接近秩一的清晰方向结构，再交由掩码 MVDR 压制加性背景噪声与定向干扰人（串联收益评测见 [Drude 等，Interspeech 2018](https://www.isca-archive.org/interspeech_2018/drude18_interspeech.html)）。

在第 8 章将展开的免训练会议分离体系中，“WPE → 导引源分离（GSS） → MVDR/GEV”构成了 CHiME 系列挑战赛的经典基线；Raj 等（Interspeech 2023）还提供了面向多会话批处理的 GPU 并行实现（评估加速比时需结合其显卡、音频时长与批大小）。进入系统集成前，我们先在 §7.4 与 §7.5 厘清在线流式递推与 `nara_wpe` 接口细节。

<a name="sec-7-4"></a>

### 7.4 在线 WPE 的因果更新

#### 块在线与逐帧因果是不同条件

离线批处理需要收齐整句话才能开始迭代，无法用于实时通话或低延迟流式语音识别。工程上的**在线 WPE** 主要沿两条路线改造：一类是**滑动块在线更新**，在最近固定长度的历史块上统计二阶矩并求解；另一类是**逐帧递推更新**，用指数遗忘因子逐帧更新相关矩阵（或其逆矩阵）与预测抽头，奠基工作见 [Caroselli 等，Interspeech 2017](https://doi.org/10.21437/Interspeech.2017-1791) 与 [Kinoshita 等，Interspeech 2017](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.html)。

阅读文献里的“online”实验时，应核查其真实前瞻延迟。例如 [Kinoshita 等（2017）§5.1.2](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.pdf) 采用 $2\ \mathrm{s}$ 不重叠块与 $0.7$ 的跨块遗忘，其单向 LSTM 功率网络也拼接了左右各 $5$ 帧（在 $8\ \mathrm{ms}$ 帧移下引入 $40\ \mathrm{ms}$ 未来前瞻），并非零前瞻逐帧方案。

滑动块长度本身存在方差与跟踪的折中：块过短时有效回归样本太少，$\lambda_t$ 与 $\mathbf R$ 起伏剧烈；块过长时不仅增大首包等待和内存占用，说话人走动后还会长期滞留旧路径统计。

真正的流式实现不只是把离线迭代次数设为 $1$，还需妥善处理冷启动正则化、长静音防膨胀门控与音频丢帧恢复。以偶发丢帧为例，最稳妥的做法是**保持原始物理帧号不压缩、显式标记缺口**：当 $\Delta=3,K=2$ 时，第 $t$ 帧需要读取 $t-3,t-4$ 两帧；一旦第 $j$ 帧丢失，随后的第 $j+3,j+4$ 帧都会踩到缺口，直到第 $j+5$ 帧才重新凑齐完整历史。

此时若强行压紧编号，回归向量会错配到错误的物理延迟。工程上应在历史残缺的帧暂时旁路输出、冻结统计累加，同时让环形缓冲区按真实时钟节拍继续推进（硬件断流处理详见[第 10 章 §10.1.2](10_engineering-practice.md#sec-10-1-2)）。

#### 递推统计、先验输出与三帧手算

延续全章统一的零起始离散帧索引 $n$，在固定频点处记第 $n$ 帧堆叠历史向量为 $\vec q_n\in\mathbb{C}^{D\times 1}$，单路观测为 $X_n$（多通道时替换为 $\vec X_n^H$ 形成 $\mathbf P_n$），由当前及历史因果估计的早期功率为 $\lambda_n>0$：

$$\begin{aligned}
\mathbf R_n&=\alpha \mathbf R_{n-1}
  +\frac{\vec q_n\vec q_n^H}{\lambda_n},\\
\vec r_n&=\alpha \vec r_{n-1}
  +\frac{\vec q_nX_n^*}{\lambda_n},\\
(\mathbf R_n+\varepsilon\mathbf I)\vec g_n&=\vec r_n.
\end{aligned}\tag{7-18}$$

其中 $\alpha\in(0,1)$ 为指数遗忘因子，$\varepsilon\ge 0$ 为同量纲绝对对角加载量。将式(7-18)从起点展开可见，越久远的历史外积被乘上越多次 $\alpha$，初始先验 $\mathbf R_0$ 也按 $\alpha^n$ 衰减（等价批量形式见练习 [E07-11](#e07-11)）。

由几何级数之和 $\sum_{k=0}^\infty\alpha^k=1/(1-\alpha)$ 可知，$\alpha$ 对应的**有效记忆窗长**约为 $T_{\mathrm{eff}}\approx 1/(1-\alpha)$ 帧：在 $8\ \mathrm{ms}$ 帧移下，$\alpha=0.99$ 约记忆 $100$ 帧（$0.8\ \mathrm{s}$），$\alpha=0.995$ 约记忆 $200$ 帧（$1.6\ \mathrm{s}$）。

为避免“用刚拟合出的当帧系数反过来消去当帧自身”的数据泄漏，因果在线流程严格遵循**先用上一帧旧系数输出先验残差，再吸收当前帧更新统计量**：

$$E_n^{\mathrm{prior}}=X_n-\vec g_{n-1}^H\vec q_n.
\tag{7-19}$$

多通道情形下先验残差写作 $\vec E_n^{\mathrm{prior}}=\vec X_n-\mathbf G_{n-1}^H\vec q_n$。算得先验残差后，即可严格按因果方式估计当前帧的早期语音功率方差 $\lambda_n$：

$$\lambda_n=\max\!\left\{
  \frac{1}{M}\bigl\|\vec E_n^{\mathrm{prior}}\bigr\|_2^2,\;
  \lambda_{\min}
\right\}.$$

单通道（$M=1$）时分子退化为 $|E_n^{\mathrm{prior}}|^2$。为抑制单帧谱功率起伏，工程上也可在钳位 $\lambda_{\min}$ 前对 $\frac{1}{M}\|\vec E_n^{\mathrm{prior}}\|_2^2$ 叠加严格因果的一阶指数平滑 $\tilde\lambda_n=\eta_\lambda\tilde\lambda_{n-1}+(1-\eta_\lambda)\frac{1}{M}\|\vec E_n^{\mathrm{prior}}\|_2^2$（$0\le\eta_\lambda<1$），全程不读取任何未来帧。

在引入复杂的矩阵求逆递推之前，先用最简标量序列手算三帧式(7-18)与式(7-19)，把“先预测、后更新”的因果时序牢牢钉住。

**三帧手算输入与口径**：取单频点、单抽头 $K=1$、保护延迟 $\Delta=3$，六帧实数观测为 $X_{0:5}=[1,\ 2,\ 1,\ 0.8,\ 1.6,\ 1.0]$。自首个有效帧 $n=3$ 起，三帧配对 $(q_n,X_n)=(X_{n-3},X_n)$ 依次为 $(1,0.8)$、$(2,1.6)$ 与 $(1,1.0)$。设 $\alpha=0.5$、$\lambda_n=1$、$\varepsilon=0$ 及零初值 $R_2=r_2=0$，标量更新化为 $R_n=0.5R_{n-1}+q_n^2$、$r_n=0.5r_{n-1}+q_nX_n$ 与 $g_n=r_n/R_n$。

1. **第 $n=3$ 帧**：尚无旧系数 $g_2$，先旁路输出 $E_3^{\mathrm{prior}}=X_3=0.8$；再吸收 $(1,0.8)$ 得 $R_3=1$、$r_3=0.8$，算出 $g_3=0.8$ 供下一帧使用。
2. **第 $n=4$ 帧**：先用旧系数 $g_3=0.8$ 输出 $E_4^{\mathrm{prior}}=1.6-0.8\times 2=0$；再吸收 $(2,1.6)$ 得 $R_4=0.5\times 1+4=4.5$、$r_4=0.5\times 0.8+3.2=3.6$，算出 $g_4=3.6/4.5=0.8$。
3. **第 $n=5$ 帧**：先用旧系数 $g_4=0.8$ 输出 $E_5^{\mathrm{prior}}=1.0-0.8\times 1=0.2$；再吸收 $(1,1.0)$ 得 $R_5=0.5\times 4.5+1=3.25$、$r_5=0.5\times 3.6+1=2.8$，算出 $g_5=2.8/3.25\approx0.8615$。

注意第 $n=5$ 帧的因果输出是 $0.2$（来自旧系数 $0.8$），而非用更新后的 $g_5\approx 0.8615$ 算出的 $0.1385$。实际在线系统中，$\lambda_n$ 应沿用上面的因果瞬时或因果指数平滑公式，不能混入图 20 那类读取未来两帧的居中平滑。

#### 复数加权 RLS-WPE：Woodbury 递推与静音防膨胀 [★★ 进阶选读]

**直觉与边界前提**：每帧对 $D\times D$（如 $80\times 80$）矩阵做 $O(D^3)$ 分解在实时嵌入式端往往过重。注意到式(7-18)每来一帧只是把旧相关阵乘 $\alpha$ 再叠加一个秩一外积 $\vec q_n\vec q_n^H/\lambda_n$，只沿一个方向弯曲矩阵，因而可直接用 $O(D^2)$ 代价递推更新逆相关阵。

进入递推前须明确**持续加载与衰减先验的边界**：若每帧都要求保持固定加载 $\varepsilon\mathbf I$，令 $\mathbf A_n=\mathbf R_n+\varepsilon\mathbf I$，展开得 $\mathbf A_n=\alpha\mathbf A_{n-1}+\vec q_n\vec q_n^H/\lambda_n+(1-\alpha)\varepsilon\mathbf I$。末项 $(1-\alpha)\varepsilon\mathbf I$ 满秩且不可省略，因此下面仅含秩一修正的递推严格对应**持续加载 $\varepsilon=0$、仅保留随 $\alpha^n$ 衰减的正定初始先验 $\mathbf R_0$** 的情形。

记逆相关矩阵为 $\mathbf\Psi_n=\mathbf R_n^{-1}$（与[第 6 章 §6.6.4](06_aec.md#sec-6-6-4) RLS 逆协方差同构，区别于阶数 $K$ 与互相关 $\mathbf P$）。先写出复数加权 RLS-WPE 的完整递推式，再分四步完整展开推导：

$$\begin{aligned}
\vec k_n&=\frac{\mathbf\Psi_{n-1}\vec q_n}
  {\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n},\\
\mathbf\Psi_n&=\frac{1}{\alpha}\Bigl(\mathbf\Psi_{n-1}
  -\vec k_n\vec q_n^H\mathbf\Psi_{n-1}\Bigr),\\
\vec g_n&=\vec g_{n-1}
  +\vec k_n\bigl(E_n^{\mathrm{prior}}\bigr)^*.
\end{aligned}\tag{7-20}$$

在展开代数前，先看清式(7-20)里的**卡尔曼增益 $\vec k_n$** 扮演的物理角色：它相当于一个逐帧自动伸缩的“学习步长向量”，而分母 $\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n$ 就是调节阀门。当说话人发出强重读元音时，早声方差 $\lambda_n$ 很大，分母撑大、步长 $\vec k_n$ 自动缩得很小，避免滤波器被强元音带偏；当音节结束落入弱混响尾或停顿间隙时，$\lambda_n$ 骤降，步长 $\vec k_n$ 自动放大，趁机抓紧学习纯净的房间混响规律。

**分步推导式(7-20)**（对照[第 0 章 §0.3.4](00_math-foundations.md#sec-0-3-4) 谢尔曼—莫里森—伍德伯里引理）：

1. **第 1 步（复厄米秩一求逆）**：将 $\mathbf R_n=\alpha\mathbf R_{n-1}+\lambda_n^{-1}\vec q_n\vec q_n^H$ 代入秩一逆公式 $(\mathbf A+\vec u c^{-1}\vec u^H)^{-1}=\mathbf A^{-1}-\frac{\mathbf A^{-1}\vec u\vec u^H\mathbf A^{-1}}{c+\vec u^H\mathbf A^{-1}\vec u}$，取 $\mathbf A=\alpha\mathbf R_{n-1}$（逆为 $\alpha^{-1}\mathbf\Psi_{n-1}$）、$\vec u=\vec q_n$、$c=\lambda_n$。对第二项分子分母同乘 $\alpha$，再把公共因子 $\frac{1}{\alpha}$ 提出括号，并将左侧 $\mathbf\Psi_{n-1}\vec q_n$ 与分母结合记为 $\vec k_n$：

    $$\begin{aligned}
    \mathbf\Psi_n
    &=\alpha^{-1}\mathbf\Psi_{n-1}
      -\frac{\alpha^{-2}\mathbf\Psi_{n-1}\vec q_n\,\vec q_n^H\mathbf\Psi_{n-1}}
        {\lambda_n+\alpha^{-1}\vec q_n^H\mathbf\Psi_{n-1}\vec q_n}\\
    &=\frac{1}{\alpha}\mathbf\Psi_{n-1}
      -\frac{1}{\alpha}\cdot
      \frac{\mathbf\Psi_{n-1}\vec q_n\,\vec q_n^H\mathbf\Psi_{n-1}}
        {\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n}\\
    &=\frac{1}{\alpha}\Bigl(\mathbf\Psi_{n-1}
      -\underbrace{\frac{\mathbf\Psi_{n-1}\vec q_n}
        {\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n}}_{\vec k_n}
      \vec q_n^H\mathbf\Psi_{n-1}\Bigr).
    \end{aligned}$$

2. **第 2 步（验证卡尔曼增益恒等式）**：将 $\mathbf\Psi_n$ 右乘 $\lambda_n^{-1}\vec q_n$，把括号内两项通分到公共分母 $\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n$，二次型项正负抵消，分子恰好剩下 $\alpha\lambda_n$ 并与前置 $(\alpha\lambda_n)^{-1}$ 约消：

    $$\begin{aligned}
    \mathbf\Psi_n\frac{\vec q_n}{\lambda_n}
    &=\frac{1}{\alpha\lambda_n}\Bigl(\mathbf\Psi_{n-1}\vec q_n
      -\frac{\mathbf\Psi_{n-1}\vec q_n(\vec q_n^H\mathbf\Psi_{n-1}\vec q_n)}
        {\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n}\Bigr)\\
    &=\frac{1}{\alpha\lambda_n}\cdot
      \frac{\alpha\lambda_n\,\mathbf\Psi_{n-1}\vec q_n}
        {\alpha\lambda_n+\vec q_n^H\mathbf\Psi_{n-1}\vec q_n}
    =\vec k_n.
    \end{aligned}$$

3. **第 3 步（代入互相关递推）**：把式(7-18)第二行 $\vec r_n=\alpha\vec r_{n-1}+\lambda_n^{-1}\vec q_n X_n^*$ 代入 $\vec g_n=\mathbf\Psi_n\vec r_n$，同时利用 $\alpha\mathbf\Psi_n=\mathbf\Psi_{n-1}-\vec k_n\vec q_n^H\mathbf\Psi_{n-1}$ 与 $\mathbf\Psi_{n-1}\vec r_{n-1}=\vec g_{n-1}$：

    $$\begin{aligned}
    \vec g_n&=\mathbf\Psi_n\Bigl(\alpha\vec r_{n-1}+\frac{\vec q_n}{\lambda_n}X_n^*\Bigr)\\
    &=\bigl(\mathbf\Psi_{n-1}-\vec k_n\vec q_n^H\mathbf\Psi_{n-1}\bigr)\vec r_{n-1}
      +\Bigl(\mathbf\Psi_n\frac{\vec q_n}{\lambda_n}\Bigr)X_n^*\\
    &=\vec g_{n-1}-\vec k_n\vec q_n^H\vec g_{n-1}+\vec k_n X_n^*.
    \end{aligned}$$

4. **第 4 步（合并出共轭先验残差）**：合并末两项并利用标量共轭性质 $(X_n-\vec g_{n-1}^H\vec q_n)^*=X_n^*-\vec q_n^H\vec g_{n-1}$，得到式(7-20)第三行：

    $$\vec g_n=\vec g_{n-1}+\vec k_n\bigl(X_n^*-\vec q_n^H\vec g_{n-1}\bigr)
    =\vec g_{n-1}+\vec k_n\bigl(E_n^{\mathrm{prior}}\bigr)^*.$$

**标量自检与量纲核对**：代回前面手算的第 $n=4,5$ 帧（$\Psi_3=1/R_3=1,\;\alpha=0.5,\;\lambda_n=1$）：在 $n=4$（$q_4=2,E_4^{\mathrm{prior}}=0$）有 $k_4=2/(0.5+4)=4/9$、$\Psi_4=2(1-\frac{8}{9})=2/9=1/4.5$、$g_4=0.8$；在 $n=5$（$q_5=1,E_5^{\mathrm{prior}}=0.2$）有 $k_5=\frac{2/9}{0.5+2/9}=4/13$、$g_5=0.8+\frac{4}{13}\times 0.2=56/65\approx 0.8615$，与直接求逆完全吻合。

量纲上，$\mathbf\Psi_{n-1}\sim\lambda/X^2$、增益 $\vec k_n\sim 1/X$，乘以 $(E_n^{\mathrm{prior}})^*\sim X$ 后保持滤波器抽头无量纲。多通道 MIMO 情形下，$\vec g_n$ 升维为 $D\times M$ 矩阵 $\mathbf G_n$，只需把标量 $(E_n^{\mathrm{prior}})^*$ 换为 $1\times M$ 行向量 $(\vec E_n^{\mathrm{prior}})^H$。

![图100：在线因果 RLS-WPE（先预测后更新）与遗忘因子权衡](../figures/fig100_online_causal_wpe.png)

结合图 100 可以一眼看清因果递推的时序与遗忘因子选型权衡（图面横轴以 $t$ 标示帧号，对应正文中的 $n$）：

- **图 100(a)（因果逐帧流程）**：未来帧 $n+1,\dots$ 严格不可见；每帧按“① 用旧滤波器 $\mathbf G_{n-1}$ 预测并输出 $\vec e_n$ → ② 由 $\mathbf R_{n-1}^{-1}$ 与 $\lambda_n$ 算增益 $\vec k_n$ → ③ 以遗忘因子 $\alpha$ 更新 $\mathbf G_n$ 与 $\mathbf R_n^{-1}$”三步闭环推进。
- **图 100(b)（遗忘因子的稳态精度与跟踪速度权衡）**：**遗忘因子 $\alpha$ 越接近 $1$，稳态误差地板越低、滤波越稳，但遇到说话人移位或路径突变时追得越慢**。图中三条示意曲线的设定地板为 $b=3.9(1-\alpha)/(1+\alpha)$，从第 $240$ 帧起叠加单位突变项 $\alpha^{2(n-240)}$，纵轴取总和的十倍常用对数：对 $\alpha=0.980,0.995,0.999$，稳态渐近值依次约为 $-14.05,-20.10,-27.10\ \mathrm{dB}$，但最慢的 $\alpha=0.999$ 到第 $1800$ 帧仍滞留在约 $-13.37\ \mathrm{dB}$。实际 WPE 跟踪误差还取决于声场、激励与功率估计。

**长静音失效边界（两类发散机理）与首字炸响实战保护**：在长时间静音或微弱信号段，式(7-18)与式(7-20)同时面临两类截然不同的数值发散机理：

1. **逆矩阵按 $\alpha^{-n}$ 指数膨胀与静音 8 秒后 `+36.8 dB` 首字爆音（$\vec q_n\approx\vec 0$）**：当静音使 $\vec q_n\approx\vec 0$ 且 $\vec k_n\approx\vec 0$ 时，式(7-20)第二行失去秩一减项，退化为纯指数放大 $\mathbf\Psi_n\approx\alpha^{-1}\mathbf\Psi_{n-1}$。在 $\alpha=0.95$ 下静默约 $110\ \mathrm{s}$（$13838$ 帧）就会溢出为 `Inf`/`NaN`（见 [E07-11](#e07-11)）。即使还没溢出，在更温和的 $\alpha=0.99$（$8\ \mathrm{ms}$ 帧移）下仅静音 $8\ \mathrm{s}$（$1000$ 帧），逆矩阵就已经放大到 $0.99^{-1000}\approx 2.32\times 10^4$ 倍。此时说话人一旦复声、微弱非零历史向量（如 $[0.01,0]^\top$）刚落入回归器，卡尔曼增益就会瞬间飙升至约 $70.06$，一步把预测抽头推到 $70.21$，在下一帧直接爆出幅度约 $-69.21$、高达 **`+36.80 dB` 的首字过冲炸响**（完整手算见 [E07-20](#e07-20)）。
2. **近零方差触发的增益失控（$\lambda_n\to 0$）**：在静音或先验残差极小的帧上，若未对 $\lambda_n$ 设正数地板 $\lambda_{\min}$，会同时引发两重崩溃：在式(7-18)中 $1/\lambda_n\to\infty$ 把微弱底噪外积放大成巨大尖峰冲进 $\mathbf R_n$；在式(7-20)第一行中 $\alpha\lambda_n\to 0$ 令分母失去正定缓冲项，卡尔曼增益模长退化为 $\|\vec k_n\|\approx\|\mathbf\Psi_{n-1}\vec q_n\|/(\vec q_n^H\mathbf\Psi_{n-1}\vec q_n)\propto 1/\|\vec q_n\|$，微弱输入反而引发抽头巨幅跳变。

[Drude 等的逐帧在线 WPE](https://groups.uni-paderborn.de/nt/pubs/2018/ITG_2018_Drude_Paper.pdf) 给出逐帧递推。工程落地时，需要同时用**因果功率地板 $\lambda_{\min}$** 兜住第 2 类机理，并用**能量门控与凸对角回拉**守住第 1 类机理：当帧能量 $e_n=|X_n|^2+\|\vec q_n\|_2^2$ 低于静音门限 $\tau_e$（实用配置通常设在本底热噪声上方 $6$～$10\ \mathrm{dB}$）时，环形缓冲区照常按帧推进，但禁止 $1/\alpha$ 放大，转而冻结 $\vec g_n=\vec g_{n-1}$ 并将 $\mathbf\Psi_n$ 凸组合拉向目标逆 $\delta^{-1}\mathbf I_D$：

$$\begin{aligned}
\vec g_n&=\vec g_{n-1}\quad(e_n<\tau_e),\\
\mathbf\Psi_n&=(1-\beta)\mathbf\Psi_{n-1}
  +\beta\delta^{-1}\mathbf I_D\quad(0\le\beta\le 1,\;e_n<\tau_e).
\end{aligned}\tag{7-21}$$

这里的 $\delta>0$ 设定静音回拉的目标先验强度，区别于式(7-18)中持续施加的对角加载 $\varepsilon$。$\beta=0$ 为纯冻结；$0<\beta\le 1$ 严格保持厄米正定并使矩阵迹单调靠拢 $D/\delta$。回到前面静音 $8\ \mathrm{s}$ 的实战场景，启用式(7-21)门控回拉后，复声帧的卡尔曼增益被稳稳压在 $0.0101$，下一帧残差温和落在 $0.49$，彻底消除首字炸响；不过 $\delta$ 过小仍会让目标逆矩阵偏大，须与本底噪声电平匹配（完整验证见 [E07-20](#e07-20)）。

最后提醒无状态分块处理时的有效帧账本：在 $8\ \mathrm{ms}$ 帧移、$32\ \mathrm{ms}$ 窗且不补零、不跨块延续采样的设定下，$T\ge 32\ \mathrm{ms}$ 的音频块含 $1+\lfloor(T-32)/8\rfloor$ 帧，即 $0.25\ \mathrm{s}$ 块仅 $28$ 帧（$2\ \mathrm{s}$ 块为 $247$ 帧）。在 $\Delta=3,K=10$ 下，若每块丢弃前 $\Delta+K-1=12$ 帧历史，$0.25\ \mathrm{s}$ 块只剩 $16$ 个有效帧，对 $4$ 麦（$MK=40$）必然严重秩亏；跨块持续保留 STFT 重叠缓存与 WPE 历史缓冲，后续音频块才能从第 $1$ 帧起无缝拥有完整历史。

<a name="sec-7-5"></a>

### 7.5 `nara_wpe` 的接口与时间索引

#### 离线轴序与版本

工业研究中最常用的开源参考库是帕德博恩大学的 **`nara_wpe`**。由于不同版本的张量轴序与在线类接口可能变动，本节锁定 `nara-wpe==0.0.11` 进行说明：

```bash
pip install nara-wpe==0.0.11
```

```python
from nara_wpe.wpe import wpe
Z = wpe(Y, taps=10, delay=3,   # taps=K（预测阶数），delay=Δ（保护延迟）
        iterations=3)          # 离线交替迭代次数；即使设为 1 仍是整段离线统计
```

复数 STFT 输入 `Y` 的末尾两轴约定为 `(..., D, T)`。需要留意上游文档用 `D` 表示**麦克风通道数**（即本章的 $M$，不是堆叠维数 $MK$），最后一轴 `T` 为帧轴，前置轴通常为频点 `F`。`wpe()` 始终在整段输入上汇总统计量，属于纯离线接口。

#### 同名delay参数不保证同一时间戳

将离线原型迁往流式管线时，工程师常改用 `nara_wpe` 提供的状态类 `OnlineWPE.step_frame()`。每次送入形状为 `(频点, 通道)` 的单帧复谱，对象内部跨帧维护逆相关矩阵、抽头与环形缓冲；建议不要每来一块音频就重新实例化该对象，否则算法会一直停留在冷启动状态。

移植第三方 WPE 库时还需注意隐蔽的索引偏移：在 `nara-wpe 0.0.11` 中，离线 `build_y_tilde()`、无状态 `online_wpe_step()` 与有状态 `OnlineWPE.step_frame()` 虽接受同名的 `delay` 与 `taps`，但同一 `delay=1` 实际读取的历史时间戳相差 $1$～$2$ 帧（分别为 $X_{n-1}$、$X_{n-2}$ 与 $X_{n-3}$），且多通道展平次序各不相同。

因此离线求得的滤波器权重不能直接拷入在线对象使用。工程移植前，可以先送入递增整数探针序列（如 $[10,20,30,40]$）并固定单抽头权重为 $1$，核实真实回溯帧号与通道顺序后再接入主链路（三组接口的逐行对照与 TensorFlow 端细节见 [WPE 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#wpe)）。

<a name="sec-7-6"></a>

### 7.6 与其他模块组合及失效边界

本节将前面推导出的 WPE 放回真实多麦语音前级系统，并集中交代五类常见失效边界与拓展结构。由于本节涵盖从工程级联到进阶联合优化的多层主题，初读时可按下方分段导航直接取舍：

| 本节子主题 | 轨道定位 | 核心回答的问题 |
|---|---|---|
| 网络输出决定模块位置 & 数据与模型失配 | **核心主干（首遍必读）** | `AEC → WPE → BF → RES/NLP` 顺序为何不能乱？DNN-WPE 放哪里？哪些场景必须旁路 WPE？ |
| 晚期谱方差的单位 | **核心主干（首遍必读）** | 为什么 Polack 混响模型里功率衰减率是幅度衰减率的两倍？ |
| 前置路线深化（MINT / CR / 倒谱与图 54） | `[★★★ 专题深化]` | 精确房间逆滤波的代数条件是什么？为何近似公共零点会把底噪放大上千倍？ |
| 分布式通道源时刻对齐 & 联合卷积波束 WPD（含图 150） | `[★★ 进阶选读]` | 大间距阵列如何避免辅助麦吃掉直达声？WPD 与级联 WPE→MVDR 在何种条件下等价？ |

#### 网络输出决定模块位置

在全双工智能音箱、会议终端或车载多麦前端中，去混响通常嵌入[第 10 章 §10.1 图 22](10_engineering-practice.md#sec-10-1) 的标准主干：**多麦采集 → 线性 AEC →（线性残差）→ MIMO-WPE →（去混响多通道）→ 波束形成 → 残余非线性抑制（RES/NLP）+ NS/AGC**，并由线性 AEC 向链尾 RES/NLP 提供残余回声谱与相干度旁路。这一顺序由各级使用的参考信号与线性前提决定：

1. **先做线性 AEC，再做 MIMO-WPE**：当扬声器回声比远场人声高出 $10$～$30\ \mathrm{dB}$ 时，先用播放参考压低线性回声，可避免强回声主导 WPE 的功率估计 $\lambda_{nf}$ 与预测抽头。若把自适应 WPE 放在 AEC 之前，WPE 系数随时间更新会让后级 AEC 看到时变等效回声路径，加重跟踪负担（仅固定不变的线性滤波才能并入后级 AEC 的等效路径）。
2. **MIMO-WPE 之前保留线性残差**：逐帧变化的 RES/NLP 增益通常会使原预测系数失配。逐通道不同的复谱处理还可能改变空间相对传递函数（RTF），因此强非线性抑制通常放在波束形成之后的单通道链路。在同一时频格，跨通道共同的非零复增益 $\gamma_n$ 会在各通道的比值中约去。

把第 2 点的跨帧失配写成代数式：设线性 AEC 精确减除回声后的纯净近端混响残差满足 $\vec Z_n=\vec E_n+\sum_{k=\Delta}^{\Delta+K-1}\mathbf G_k^H\vec Z_{n-k}$，其中 $\mathbf G_k\in\mathbb{C}^{M\times M}$ 为式(7-14)中滞后 $k$ 对应的系数子块。若在 WPE 之前给同一频点的各通道乘上非零标量增益，得到 $\widetilde{\vec Z}_n=\gamma_n\vec Z_n$，则加权后的预测关系为：

$$\widetilde{\vec Z}_n=\gamma_n\vec E_n+
\sum_{k=\Delta}^{\Delta+K-1}\frac{\gamma_n}{\gamma_{n-k}}\,
\mathbf G_k^H\widetilde{\vec Z}_{n-k}.$$

各滞后的增益比一般随帧变化，直接沿用原系数 $\mathbf G_k^H$ 会使预测失配。若增益恰为 $\gamma_n=a r^n$（$a,r\ne0$），比值 $r^k$ 只取决于滞后，可并入另一组固定系数。

每当双讲结束、$\gamma_n$ 从压制态恢复到 $1$ 时，历史缓冲里躺着的仍是几帧前被压低的 $\gamma_{n-k}\vec Z_{n-k}$，迫使预测器 $\mathbf G$ 偏离真实房间响应并在停顿段留下虚假残余。把这一级联顺序放进一组六帧精确分数测试——真实抽头 $\vec g_{\mathrm{true}}=[1/2,1/4]^\top$、远端突发回声叠加近端混响，完整手算见 [E07-21](#e07-21)——三种接法的高下立见分晓：

| 级联顺序方案 | WPE 估得抽头 $\hat{\vec g}$ | 尾音残差平方和 | 工程后果判断 |
|---|---|---:|---|
| **线性 AEC → WPE（标准顺序）** | $[1/2,\ 1/4]^\top$（无偏还原） | $0.0000$ | 线性回声先清场，WPE 精准剥离混响尾 |
| 线性 AEC → 前置 NLP（$\gamma_2=0$）→ WPE | $[8/17,\ 53/136]^\top$ | $0.0460$ | 一帧非线性开关破坏跨帧线性结构，停顿段漏出假尾音 |
| WPE → 线性 AEC（顺序颠倒） | $[47/246,\ 119/492]^\top$ | $1.9756$ | 强回声劫持 WPE 回归，尾音误差放大逾 $40$ 倍并破坏后级回声路径 |

虽然学术界提出过把回声与晚期混响装入同一最大似然框架的联合方案（如 [Togami 与 Kawaguchi，*IEEE/ACM TASLP*，2014](https://doi.org/10.1109/TASLP.2014.2341918)），但联合状态维数随 $M(L_{\mathrm{aec}}+K_{\mathrm{wpe}})$ 膨胀，端侧主干仍以解耦流水线为主。

神经网络与 WPE 的结合位置同样取决于其输出属性：

- 逐通道独立修改复谱或波形的网络会破坏跨麦相位，通常放在多通道 WPE 与波束形成之后的单通道链路上；
- **DNN-WPE（神经辅助功率估计）**：若网络仅预测跨通道共享的早期语音实数掩码 $m_{\mathrm{DNN}}(n,f)\in[0,1]$ 或非负功率谱 $\hat\lambda_{\mathrm{DNN}}(n,f)$，而多通道复谱滤波仍交给解析式(7-14)，即可安全嵌入 MIMO-WPE 内部（[Kinoshita 等，Interspeech 2017](https://www.isca-archive.org/interspeech_2017/kinoshita17_interspeech.pdf)）。该网络通常在成对的混响观测与早期参考语音上监督训练，学会在每个时频格估计目标早期语音的能量占比，而不改写各麦相位：

    $$\hat\lambda_{nf}=\max\!\left\{\frac{1}{M}\sum_{m=1}^{M}
    \bigl|m_{\mathrm{DNN}}(n,f)\,X_m(n,f)\bigr|^2,\;
    \lambda_{\min}\right\}.\tag{7-22}$$

    相比传统 WPE 首轮用含混响观测初始化 $\lambda^{(0)}$，DNN-WPE 借助语音先验直接把停顿混响尾与噪声段的方差压小、把强元音段方差留大，常只需**单次闭式求解**式(7-14)便能缓解短句过拟合与底噪退化，同时完整保持线性滤波的跨麦相位一致；

- 端到端多通道复数网络可在单一模型中联合完成去混响与空间滤波，但部署前需严格核查跨阵列泛化与未来帧前瞻延迟。

#### 数据与模型失配：谐波自抵消与逆滤波噪声代价

WPE 的目标是剥离可由延迟历史线性预测的晚期混响，而非消除直达声或早期反射。下表汇总了四类典型模型失配场景及应对策略：

| 失配场景 | 物理现象与后果 | 工程对策 |
|---|---|---|
| 有效帧数与参数量 $MK$ 接近 | 二阶统计方差激增，正规矩阵 $\mathbf R$ 秩亏或严重病态 | 减小抽头数 $K$、提高相对加载 $\alpha_{\mathrm{dl}}$ 或改用设计矩阵求解；在线版调大 $\alpha$ |
| 弱混响房间或高信噪比近讲 | 晚期拖尾微弱，盲预测带来的谐波自抵消失真盖过收益 | 评估混响强度与旁路前后识别率差异，弱混响下直接旁路 |
| 强加性背景噪声 | 标准 WPE 不含独立加性噪声项，$\mathbf G$ 与 $\lambda$ 均被底噪污染 | 串联下游波束形成或采用含噪联合模型；评测时区分降噪与去混响贡献 |
| 大间距分布式麦克风阵列 | 各麦距声源远近悬殊，远麦当前直达声落入近麦“历史窗” | 引入通道相关预测延迟，按传播时差分别对齐源时刻（[Lohmann 等，ICASSP 2023](https://doi.org/10.1109/ICASSP49357.2023.10096992)） |

**谐波自抵消边界**：WPE 能够区分“目标语音”与“晚期混响”，核心依赖两条前提——语音是非平稳的，且其自身短时相关性在跨越保护延迟 $\Delta$ 后迅速衰减。一旦遇到长持续元音、乐音或周期性纯音（例如 [§7.2 图 20](#sec-7-2) 的谐波音节或练习 [E07-13](#e07-13) 的 $1\ \mathrm{kHz}$ 连续纯音），声源本身在 $\Delta H$ 之外仍保持高度相干，盲线性预测便会把这部分目标能量当成“可预测混响”一并减去。工程上可通过增大保护延迟 $\Delta$、借助多通道空间自由度以及在干声/近讲段旁路 WPE 来约束谐波自抵消幅度。

除了盲延迟预测自身的谐波自抵消边界，如果退回到精确房间逆滤波或盲通道辨识等前置路线，又会遇到怎样的代数条件与底噪代价？下一小节展开三类前置路线的进阶剖析，并在图 54 给出逆滤波噪声放大的定量权衡。

#### 前置路线深化：MINT 精确逆、CR 盲辨识与倒谱/谱方差 [★★★ 专题深化]

本小节剖析三类经典前置路线（MINT 精确逆滤波、CR 盲通道辨识、倒谱与谱方差抑制）的代数前提与失效根源，并承接图 54 量化逆滤波的底噪代价。初次入门的读者可先跳过，直接读下方“晚期谱方差的单位”与后续实战章节。

**1. 多通道逆滤波定理（MINT）与 Sylvester 满秩边界**

多通道逆滤波定理（Multiple-input/output INverse Theorem，MINT）回答的是：若房间冲激响应（RIR）完全已知，能否用有限长滤波器把混响彻底抵消？前置 Z 变换与极零点基础可复习[附录 C §18.2](18_appendix-advanced-math.md#sec-18-2) 与图 117(a)。记 $z^{-1}$ 为单采样点延迟算子，第 $m$ 麦阶数为 $N_h$（抽头长 $N_h+1$，与第 8 章的 $L_h$ 区分）的 FIR 传递函数为 $H_m(z)=\sum_{\tau=0}^{N_h}h_m[\tau]z^{-\tau}$。

先看单麦（$M=1$）为何无法直接求逆。真实房间响应通常是非最小相位系统，单位圆外存在零点（见附录 C 图 117(a)）。取极简两抽头路径 $H_1(z)=1-2z^{-1}$（零点 $z_0=2$ 落在单位圆外），对应的时域房间方程是 $y[n]=x[n]-2x[n-1]$（此处局部以 $x[n]$ 记时域干声输入、$y[n]$ 记麦克风时域输出），其中回声比直达声强 $2$ 倍。若想在时域因果反解原声 $x[n]=y[n]+2x[n-1]$，哪怕第 $0$ 个采样点只混进 $0.001$ 的传感器微噪，误差也会按 $0.001\to 0.002\to 0.004\to\cdots$ 每步翻倍，短短 $10$ 步就放大逾千倍（$2^{10}=1024$，误差涨至 $1.024$），$20$ 步后更暴涨逾百万倍（绝对值破千）；换成 Z 域因果级数展开同样如此：

$$\frac{1}{H_1(z)}=\frac{1}{1-2z^{-1}}
=1+2z^{-1}+4z^{-2}+8z^{-3}+\cdots,$$

脉冲响应系数按 $2^n$ 指数发散，任何有限噪声都会令因果单通道直接逆瞬间崩溃。

MINT 引入 $M\ge 2$ 支麦克风，用**多项式线性组合代替多项式除法**。可以用初等整数最大公约数做类比：两个互质整数（如 $3$ 和 $5$，最大公约数为 $1$）总能找到整数权重 $u_1=2,u_2=-1$ 使 $3u_1+5u_2=1$。多项式上的**贝祖恒等式（Bézout's identity）**道理完全相同：只要双通道多项式没有公共零点，就存在有限长因果 FIR 滤波器 $U_m(z)=\sum_{\tau=0}^{N_u}u_m[\tau]z^{-\tau}$ 把合成响应还原为纯延迟 $z^{-d_0}$（整数 $d_0\ge 0$ 吸收公共传播延迟）：

$$\sum_{m=1}^M H_m(z)U_m(z)=z^{-d_0}.$$

先用最小的两抽头手算例（$M=2,N_h=1,N_u=0$）看清矩阵结构：取 $H_1(z)=1+a z^{-1}$、$H_2(z)=1+b z^{-1}$ 与标量权重 $u_1,u_2$，要求 $(1+a z^{-1})u_1+(1+b z^{-1})u_2=1+0\cdot z^{-1}$。分别对齐常数项与 $z^{-1}$ 项系数，得到 $2\times 2$ 线性方程组：

$$\begin{bmatrix}1 & 1\\ a & b\end{bmatrix}
\begin{bmatrix}u_1\\ u_2\end{bmatrix}
=\begin{bmatrix}1\\ 0\end{bmatrix},\qquad
\det\mathcal{H}=b-a.$$

只要两路反射系数不等（$a\ne b$，对应互异零点 $z_1=-a$ 与 $z_2=-b$），行列式 $b-a\ne 0$，方程就有唯一有限解 $u_1=-b/(a-b)$、$u_2=a/(a-b)$——哪怕 $|a|>1$ 且 $|b|>1$（两路均非最小相位），双麦组合也能无发散地彻底消去反射。

顺手代入一组数字就能看清近似公共零点的破坏力：若两路反射系数反相（$a=0.5,b=-0.5$），解得 $u_1=u_2=0.5$，后路径独立底噪方差反降为 $0.5\sigma^2$；可一旦两路反射只差 $0.01$（$a=0.5,b=0.49$），权重瞬间飙升至 $u_1=-0.49/0.01=-49$、$u_2=0.50/0.01=50$。此时第 $1$ 路只要有 $0.001$ 的路径估计微误差，残留反射就被放大 $49$ 倍（$-0.049$），传感器独立底噪功率更被放大 $(-49)^2+50^2=4901$ 倍（约 $+36.9\ \mathrm{dB}$），彻底淹没语音（完整正则权衡见下文图 54 与 [E07-16](#e07-16)）。

把这一对齐推广到一般阶数 $N_h,N_u$：记延迟变量 $\zeta=z^{-1}$（避免与逆滤波器权重 $\vec u$ 重名），对齐 $\zeta^0$ 至 $\zeta^{N_h+N_u}$ 的系数便得到线性方程组 $\mathcal{H}\vec u=\vec e_{d_0}$，其中广义 Sylvester 卷积矩阵 $\mathcal{H}\in\mathbb{R}^{(N_h+N_u+1)\times M(N_u+1)}$。要使任意合法延迟 $d_0$ 均精确可解，$\mathcal{H}$ 须满行秩，先要求列数不少于行数：

$$\begin{aligned}
M(N_u+1)&\ge N_h+N_u+1\\
\iff N_u&\ge\left\lceil\frac{N_h-M+1}{M-1}\right\rceil.
\end{aligned}$$

取 $M=2,N_h=2,N_u=1$ 写出具体的 $4\times 4$ 经典 Sylvester 矩阵：设 $H_m(\zeta)=h_{m,0}+h_{m,1}\zeta+h_{m,2}\zeta^2$、$U_m(\zeta)=u_{m,0}+u_{m,1}\zeta$，对齐 $\zeta^0,\zeta^1,\zeta^2,\zeta^3$ 得到：

$$\mathcal{H}=\begin{bmatrix}
h_{1,0} & 0       & h_{2,0} & 0\\
h_{1,1} & h_{1,0} & h_{2,1} & h_{2,0}\\
h_{1,2} & h_{1,1} & h_{2,2} & h_{2,1}\\
0       & h_{1,2} & 0       & h_{2,2}
\end{bmatrix},\quad
\vec u=\begin{bmatrix}
u_{1,0}\\ u_{1,1}\\ u_{2,0}\\ u_{2,1}
\end{bmatrix}.$$

矩阵左半两列是 $h_1$ 依次下移一位的副本，右半两列是 $h_2$ 依次下移一位的副本。需要说明的是，练习 [E07-16](#e07-16) 与 [E07-17](#e07-17) 采用稀疏两抽头路径 $h_m[n]=\delta[n]+a_m\delta[n-L]$（物理滞后 $L=512$，物理阶数 $N_h=512$）；若以 $\zeta_L=z^{-L}$ 为变量，它在代数上恰等价于上面的 $N_h=1,N_u=0$ 最简 $2\times 2$ 矩阵。讨论满行秩时先剥除各通道共有的首部传播零（否则公共因子 $\zeta^d$ 令前 $d$ 行为零），再按 $\zeta=z^{-1}$ 的实际多项式区分两种情形：

- **双麦情形（$M=2,\;N_u=N_h-1$）**：由贝祖恒等式，方阵 $\mathcal{H}$ 满行秩的充要条件是 $H_1(z),H_2(z)$ **互素**（在非零有限复平面上无公共零点 $z_0$ 使 $H_1(z_0)=H_2(z_0)=0$），且首末抽头不全为零；
- **多麦情形（$M\ge 3$）**：最小阶数下界仅保证列数不少于行数，虽对连续空间中几乎所有房间响应成立，但仅凭互素并**不能**保证在该最小阶数下严格满行秩。例如取 $M=3,N_h=2$（下界 $N_u=0$），令 $H_1(z)=1+z^{-1}+z^{-2}$、$H_2(z)=2+2z^{-1}+3z^{-2}$、$H_3(z)=3+3z^{-1}+5z^{-2}$，三者严格互素，但 $3\times 3$ 矩阵 $\mathcal{H}=\begin{bmatrix}1&2&3\\1&2&3\\1&3&5\end{bmatrix}$ 前两行重合、秩仅为 $2$。在 $N_u=0$ 下，延迟 $0$ 或 $1$ 所需的单位向量前两项不同，因而无法精确实现。延迟 $2$ 则有精确解：取 $\vec u=(-2,1,0)^\top$，得到 $-2H_1(z)+H_2(z)=z^{-2}$。固定目标延迟时要查相应单位向量是否属于列空间，要求所有合法延迟均可达时才需要满行秩（[Miyoshi 与 Kaneda，§III～IV](https://www.kanedayyy.jp/asp/pub/sig_ac/MINT1988paper.pdf)）。

物理上，当一支麦克风陷入声学零陷时，另一支未归零的麦克风可互补恢复纯延迟响应。但真实房间里存在两重工程瓶颈：第一，在 $4\ \mathrm{kHz}$ 下声波波长仅为 $c/f\approx 8.6\ \mathrm{cm}$，说话人转头移动短短 $2\ \mathrm{cm}$ 就会令高频传播相位偏转近 $90^\circ$，导致预先测得的 RIR 迅速失配；第二，**近似公共零点**会让逆权重按 $|a-b|^{-1}$ 急剧膨胀，将传感器底噪放大成百上千倍（紧接下文的图 54 给出完整定量曲线）。

**2. 交叉关系（CR）盲通道辨识与立体声 AEC 的孪生代数结构**

既然 MINT 依赖预先测出的 RIR，能否先盲辨识出各路冲激响应再求逆？在无噪 $M$ 通道单输入多输出（SIMO）房间中，观测满足 $x_m[n]=(h_m*s)[n]$（$m=1,\dots,M$）。由线性卷积交换律，任意一对通道 $1\le i<j\le M$ 恒满足**交叉关系恒等式（Cross-Relation，CR；Xu 等，*IEEE TSP*，1995）**：

$$x_i[n]*h_j[n]-x_j[n]*h_i[n]=0\qquad(\forall\,1\le i<j\le M).$$

以最简的双通道（$M=2$）为例，把与 $x_m[n]$ 的线性卷积写成托普利茨卷积矩阵 $\mathbf X_m$，则交叉关系 $x_2*h_1-x_1*h_2=0$ 直接化为齐次分块线性方程：

$$\begin{bmatrix}\mathbf X_2 & -\mathbf X_1\end{bmatrix}
\begin{bmatrix}\vec h_1\\ \vec h_2\end{bmatrix}=\vec 0.$$

这条恒等式与**[第 6 章 §6.7.2 多参考与立体声 AEC 去相关](06_aec.md#sec-6-7-2)**中立体声回声路径非唯一性的 $(g_2*x_1)[n]-(g_1*x_2)[n]=0$ 具有完全相同的孪生代数结构：在立体声 AEC 里，它制造出令自适应滤波器无法唯一收敛的零空间；在多麦盲辨识里，人们恰恰反向利用这个零空间去反推房间冲激响应。

将全部 $\binom{M}{2}$ 对通道在估计阶数 $L$（每路 $L+1$ 抽头）下堆叠，整理为齐次块 Sylvester 线性系统 $\mathbf X_{\mathrm{CR}}\vec h=\vec 0$，其中 $\vec h=[\vec h_1^\top,\dots,\vec h_M^\top]^\top\in\mathbb{R}^{M(L+1)}$。当通道多项式互素、阶数匹配真值 $L=L_{\mathrm{true}}$ 且声源持续激励时，$\mathbf X_{\mathrm{CR}}$ 具有唯一一维右零空间，可在相差单个公共标量增益的意义下辨识全部路径。

然而在真实房间中，“CR 盲辨识 + MINT 求逆”会在三个环节同时失效：

- **加性底噪扰动**：噪声抬高 $\mathbf X_{\mathrm{CR}}$ 的最小奇异值并偏转零空间基向量，抽头估计误差随信噪比下降迅速放大；
- **近似公共零点**：通道接近共享零点时会引入多个近零奇异值，令 CR 辨识先病态，后续 MINT 又在同一批零点上二次放大底噪；
- **通道阶数高估（$L>L_{\mathrm{true}}$）**：任意阶数不超过 $L-L_{\mathrm{true}}$ 的公共因子 $C(z)$ 都会构造出合法解 $\tilde H_m(z)=C(z)H_m(z)$，使零空间维数膨胀至 $L-L_{\mathrm{true}}+1$；真实房间的指数长尾不存在精确截断阶数，唯一性随之瓦解。

**3. 倒谱域加窗与晚期谱方差抑制**

**倒谱域加窗（liftering）**通过同态变换对观测功率谱取自然对数 $\ln|X|^2$（为对数幅度实倒谱两倍，零谱处设正下限）再做逆傅里叶变换，横轴倒频率（quefrency）量纲为时间或采样点。若长卷积能写成逐频乘积 $X=SH$，取对数便拆成 $\ln|S|^2+\ln|H|^2$；但短时 STFT 窗不满足长卷积条件，基音谐波与早期反射在倒频率轴上也常重叠，更关键的是实倒谱取模时已丢弃相位，无法恢复复数信道响应。精确回声分离需借助复倒谱与相位解缠，详见 [Oppenheim、Schafer 与 Stockham，1968，§VI](https://dsp-group.mit.edu/wp-content/uploads/2024/11/nonnlinearfiltering_1968.pdf) 与练习 [E07-14](#e07-14)。

**谱方差抑制**放弃相位相消，转而在能量域估计晚期混响谱方差 $\sigma_r^2(\tau,f)$，再乘以类似单通道维纳滤波的实数增益压低拖尾，代表方法包括 Lebart、Boucher 与 Denbigh（2001）及 [Habets、Gannot 与 Cohen，*IEEE SPL*，2009，§II～V](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Sep2009.pdf)（衰减单位推导见下文“晚期谱方差的单位”）。它计算开销极小，但缺乏复数相位相消，衰减偏强易产生音乐噪声与吃字，衰减偏弱又残留明显混响感。

对比这三类前置路线可以看出 WPE 的精准定位：它既不需要预先测准或盲辨识 RIR，也不放弃复数相位相消，而是直接在复数 STFT 域借由语音自身的非平稳包络加权，稳健估计多帧延迟线性预测器来相干减去晚期混响。

**多通道逆滤波的噪声放大权衡（图 54）**：承接上文第 1 部分的精确逆滤波（MINT）推导，理论上它可做到零目标失真并彻底消除反射，却会撞上另一堵墙——**近似公共零点下的传感器底噪放大**。

以双麦稀疏路径 $h_1[n]=\delta[n]+a\delta[n-L]$、$h_2[n]=\delta[n]+b\delta[n-L]$（后路径叠加独立方差 $\sigma^2$ 底噪）为例，约束直达增益 $u_1+u_2=1$ 时，精确逆权重幅度按 $|a-b|^{-1}$ 膨胀，传感器噪声方差放大倍数 $\|\vec u\|_2^2$ 按 $|a-b|^{-2}$ 急剧飙升；在此直达增益约束下，取 $\varepsilon_{\mathrm{MINT}}=\sigma^2/P_s$ 使残余反射与输出噪声的总均方误差最小。

其他正则权重也可能优于精确逆：练习中的参数取 $\varepsilon_{\mathrm{MINT}}=0,\;0.00005,\;0.0001$ 时，总均方误差分别约为 $0.002451,\;0.000919,\;0.000817$（完整手算与六条音频对照见练习 [E07-16](#e07-16) 与 [E07-17](#e07-17)）。

![图54：已知两稀疏路径的逆滤波与噪声代价](../figures/fig54_mint_noise_tradeoff.png)

对照图 54 的三个子图可以清晰看懂逆滤波中“残余反射 vs 传感器底噪”的权衡：

- **图 54(a)** 在双对数坐标下绘制底噪方差放大倍数 $\|\vec u\|_2^2$ 随反射系数差 $|a-b|$ 的变化：从右向左逼近公共零点（$|a-b|\to 0$）时，精确逆（蓝实线，$\varepsilon_{\mathrm{MINT}}=0$）按 $|a-b|^{-2}$ 陡峭飙升（在 $|a-b|=0.01$ 处高达 $4901$ 倍），而直达约束正则逆（橙虚线，$\varepsilon_{\mathrm{MINT}}=10^{-4}$）将放大倍数有效抑止在 $545$ 倍；
- **图 54(b)** 绘制对应的残余反射幅度 $|r|=|au_1+bu_2|$：精确逆恒为 $0$，正则逆在 $|a-b|=0.01$ 处主动保留 $|r|=0.33$ 的轻微反射以换取底噪大幅回落；
- **图 54(c)** 对比三种典型配置下（练习 [E07-17](#e07-17)）的理论总体 MSE 与有限长 16 位量化音频（PCM）实测总误差：在 $|a-b|=0.01$ 时，正则逆把总误差削减了约三分之二，印证了“盲目追求精确逆不如控制病态放大”的工程原则。

#### 分布式通道：先比较源时刻，再选预测延迟 [★★ 进阶选读]

承接前文失配表最后一行的大间距分布式阵列场景：即使各节点已对齐到同一接收时钟，也还需处理时钟频偏、网络抖动与丢包（详见[扩展专题Ⅱ §13.15](13_distributed-enhancement.md#sec-13-15)）。下面先在时钟同步的前提下，把分布式通道的传播时差与保护延迟算清楚（本小节与图 70、练习 [E07-19](#e07-19) 局部以 $t$ 记接收帧号，以便与连续波形采样点索引 $n$ 区分）。

在直径几厘米的紧凑圆阵上，声波掠过全阵的时差不足 $0.3\ \mathrm{ms}$，远小于 $8\ \mathrm{ms}$ 帧移，各麦在同一帧 $t$ 看到的是几乎相同的声源时刻。但在会议桌级联麦或全屋分布式场景中，两麦距说话人的距离差可达数米、到达时间相差数十毫秒——此时“接收时钟同步”并不等于“源时刻对齐”，近讲辅助麦的“历史帧”可能正好装着远场参考麦此刻收到的直达语音。

**已知整数帧传播延迟的最小模型**：暂不引入窗重叠、反射或底噪，记声源帧序列为 $s[t]$（负时间补零；此处方括号记帧序列，与后文 [E07-13](#e07-13) 的时域采样序列区分），第 $m$ 麦相对发声时刻的整数帧传播延迟为 $d_m\ge 0$（离声源越远 $d_m$ 越大）。选定参考通道 $\mathrm{ref}$，在第 $t$ 个接收帧上，参考通道当前源时刻 $i_{\mathrm{ref}}(t)$ 与第 $m$ 通道回退 $\Delta_m$ 帧后的历史源时刻 $i_m^{\mathrm{hist}}(t)$ 为：

$$\begin{aligned}
X_m[t]&=s[t-d_m],\\
i_{\mathrm{ref}}(t)&=t-d_{\mathrm{ref}},\\
i_m^{\mathrm{hist}}(t)&=t-\Delta_m-d_m.
\end{aligned}\tag{7-23}$$

注意区分两类延迟：$d_m$ 是声波空气传播的物理延迟，$\Delta_m$ 是算法在接收缓冲中人为回跳的帧数。

**由源时刻之差反解通道专属保护延迟**：用 $i_{\mathrm{ref}}(t)$ 减去 $i_m^{\mathrm{hist}}(t)$，得到两者在声源时间轴上的真实源帧间隔 $b_m$。要求所有通道历史起点均严格落后参考直达声至少 $\Delta_0$ 个源帧（令 $b_m=\Delta_0$），移项得到：

$$\begin{aligned}
b_m&=\Delta_m+d_m-d_{\mathrm{ref}},\\
\Delta_m&=\Delta_0+d_{\mathrm{ref}}-d_m.
\end{aligned}\tag{7-24}$$

代入一组数字验证：设远场参考麦 $d_{\mathrm{ref}}=3$ 帧、近讲辅助麦 $d_m=0$ 帧、期望源间隔 $\Delta_0=3$ 帧。按式(7-24)应为辅助麦设 $\Delta_m=3+3-0=6$ 帧；倘若一律套用紧凑阵列的 $\Delta_m=3$，真实源间隔会塌缩为 $b_m=0$，辅助麦所谓“$3$ 帧前历史”装着的恰是参考麦此刻要保留的直达声 $s[t-3]$，最小二乘拟合会把目标语音彻底抵消（图示与波形验证见 [§7.8 图 70](#sec-7-8) 与练习 [E07-19](#e07-19)）。

**因果前瞻与有效帧边界**：若某辅助麦比参考麦更远（$d_m>d_{\mathrm{ref}}+\Delta_0$），式(7-24)算出的 $\Delta_m<0$ 意味着要读取未来帧，违背零前瞻因果约束，此时需增大 $\Delta_0$、改选更晚到达的参考麦或剔除该通道。当所有通道满足 $\Delta_m\ge 0$ 且各取 $K$ 抽头时，全阵凑齐完整历史的首帧索引 $t_{\min}$ 与总长 $T$ 下的有效帧数 $T_v$ 为：

$$\begin{aligned}
t_{\min}&=\max_m(\Delta_m+K-1),\\
T_v&=\max(0,T-t_{\min}).
\end{aligned}\tag{7-25}$$

对照 [Lohmann 等（2023，§2～4 式(4)、(16)～(25)）](https://arxiv.org/pdf/2301.07649v1) 时留意符号方向：该文记 $\tau_m^{\mathrm{int}}=\tau+\delta_m^{\mathrm{frame}}$，其中 $\delta_m^{\mathrm{frame}}$ 对应这里的 $d_{\mathrm{ref}}-d_m$，且进一步扩展到分数采样延迟与跨子带滤波。

#### 晚期谱方差的单位：功率衰减不是幅度衰减

阅读去混响文献时，应明确区分两类谱方差以及功率与幅度的平方关系：WPE 的 $\lambda_{nf}$ 估计的是**早期目标语音**功率；前文前置路线介绍的谱方差抑制法估计的 $\sigma_r^2(\tau,f)$ 则是**晚期扩散混响**统计功率。

扩散混响为何会呈现平滑的指数衰减？**Polack 统计房间冲激响应模型（1988）**给出了直观画面：直达声与几次清晰的早期墙面反弹过去之后，声波在墙壁、天花板与桌椅间折射成千上万次，到达方向和相位彻底随机化，在时域波形上就像一团**披着平滑指数衰减外衣的白噪声**，写作 $h(t)=b(t)e^{-\gamma_{\mathrm d} t}\mathbf 1_{t\ge 0}$。

上式中 $b(t)$ 为平稳白噪声，$\mathbf 1_{t\ge 0}$ 为因果指示函数（$t\ge 0$ 取 $1$、$t<0$ 取 $0$）；连续幅度阻尼率记为 $\gamma_{\mathrm d}=3\ln(10)/T_{60}\ (\mathrm{s}^{-1})$，采样率 $f_s$ 下每点阻尼率为 $\gamma_{\mathrm d,s}=3\ln(10)/(T_{60}f_s)$，以此与在线 RLS 遗忘因子 $\alpha$ 区分。

考察声源停发后流逝时间 $\tau$（$\mathrm{s}$）的自由衰减：能量下降 $60\ \mathrm{dB}$ 意味着**幅度包络 $A_r$ 缩至千分之一（$10^{-60/20}=10^{-3}$）**，而**功率谱方差 $\sigma_r^2\propto A_r^2$ 缩至百万分之一（$10^{-60/10}=10^{-6}$）**，因此功率的指数衰减率 $2\gamma_{\mathrm d}$ 恰好是幅度衰减率 $\gamma_{\mathrm d}$ 的两倍：

$$\begin{aligned}
\frac{A_r(\tau,f)}{A_r(0,f)}
&=e^{-\gamma_{\mathrm d}(f)\tau}=10^{-3\tau/T_{60}(f)},\\
\frac{\sigma_r^2(\tau,f)}{\sigma_r^2(0,f)}
&=e^{-2\gamma_{\mathrm d}(f)\tau}=10^{-6\tau/T_{60}(f)}.
\end{aligned}\tag{7-26}$$

核对式(7-26)：$\tau$ 与 $T_{60}(f)$ 同以秒计，对第一行取 $20\log_{10}$ 与对第二行取 $10\log_{10}$ 同得 $-60\tau/T_{60}(f)\ \mathrm{dB}$。

离散化到帧移 $H$ 秒（$H=H_s/f_s$）的 STFT 网格后，每推进一帧的无量纲功率衰减因子 $\rho(f)$ 与单帧分贝变化为：

$$\begin{aligned}
\rho(f)&=e^{-2\gamma_{\mathrm d}(f)H}=10^{-6H/T_{60}(f)},\\
\sigma_r^2(\tau+H,f)&=\rho(f)\sigma_r^2(\tau,f),\\
10\log_{10}\rho(f)&=-60H/T_{60}(f).
\end{aligned}\tag{7-27}$$

说话人持续发声时，因为 $0<\rho(f)<1$ 满足几何级数 $\sum_{k=0}^\infty \rho(f)^k=\frac{1}{1-\rho(f)}$，在总能量归一的离散 Polack 模型下，第 $n$ 帧总混响功率写为 $\sigma_x^2(n,f)=(1-\rho(f))\sum_{k=0}^{\infty}\rho(f)^k\sigma_s^2(n-k,f)$，其中 $\sigma_s^2(n,f)$ 为**干声源功率谱**。

设晚期成分从 $T_e$ 开始，将迟到时间不小于 $T_e$ 的帧归入晚期。第一个满足 $kH\ge T_e$ 的整数帧编号为 $N_e=\lceil T_e/H\rceil$。若 $T_e=50\ \mathrm{ms}$、$H=8\ \mathrm{ms}$，第 $6$ 帧只滞后 $48\ \mathrm{ms}$，应从第 $7$ 帧的 $56\ \mathrm{ms}$ 起计。

将晚期尾部和 $\sigma_r^2(n,f)=(1-\rho)\sum_{k=N_e}^{\infty}\rho^k\sigma_s^2(n-k,f)$ 拆出首项 $k=N_e$，再对剩余项作指标平移 $j=k-1$（即 $n-k=(n-1)-j$）：

$$\begin{aligned}
\sigma_r^2(n,f)
&=(1-\rho)\,\rho^{N_e}\,\sigma_s^2(n-N_e,f)\\
&\quad+\rho\,(1-\rho)\sum_{j=N_e}^{\infty}
  \rho^j\sigma_s^2(n-1-j,f).
\end{aligned}$$

第二项中除前置因子 $\rho$ 外的求和恰为上一帧晚期功率 $\sigma_r^2(n-1,f)$，由此得到由**干声功率驱动**的一阶递推及配套单通道维纳实数增益：

$$\begin{aligned}
\sigma_r^2(n,f)&=\rho(f)\,\sigma_r^2(n-1,f)\\
&\quad+\bigl(1-\rho(f)\bigr)\,\rho(f)^{N_e}\,
  \sigma_s^2(n-N_e,f),\\
G_{\mathrm{Wiener}}(n,f)&=\max\!\left\{
  1-\frac{\hat\sigma_r^2(n,f)}{|X(n,f)|^2},\;
  G_{\min}\right\}.
\end{aligned}\tag{7-28}$$

干声停止（$\sigma_s^2(n-N_e,f)=0$）时，式(7-28)第一行严格退化回自由衰减式(7-27)。若直接用含混响观测功率 $|X(n-N_e,f)|^2$ 替代输入干声功率，相当于把已经拖过一次指数尾的信号再送进同一衰减器拖第二遍：固定频点、零初始状态下，离散 Polack 模型与式(7-28)串联，从第 $N_e$ 帧起（令 $m=n-N_e\ge 0$）卷积求得 $\sum_{j=0}^{m}\rho^j\rho^{m-j}=\sum_{j=0}^{m}\rho^m=(m+1)\rho^m$，单位冲激响应变为 $(1-\rho)^2\rho^{N_e}(m+1)\rho^m$，多出的 $(m+1)$ 因子会把拖尾拉长，但在 $0<\rho<1$ 时仍趋于零。

实际观测驱动法中，Lebart 等（2001）在纯扩散极限下直接做单次缩放 $\hat\sigma_r^2(n,f)=e^{-2\gamma_{\mathrm d}(f)T_e}\hat\sigma_x^2(n-N_e,f)$，[Habets、Gannot 与 Cohen（*IEEE SPL*，2009，§III 式(10)～(15)）](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Sep2009.pdf) 则引入依赖 DRR 的参数 $\kappa$ 拆分直达脉冲与扩散尾部。功率与幅度衰减因子的逐帧数值对照见练习 [E07-18](#e07-18)（反向积分 $T_{20}$ 拟合见附录 B [E17-12](17_appendix-guide.md#e17-12)）。

#### WPD将历史与空间约束放入同一目标 [★★ 进阶选读]

**直觉与联合目标**：既然“MIMO-WPE 去混响 + MVDR/MPDR 波束形成”在工程中紧密配合，能否把“当前帧空间选方向”和“历史帧消混响”写进同一个约束优化一次求完？加权功率最小无失真响应（WPD，Weighted Power minimization Distortionless response）正是这一思路，详见 [Nakatani 与 Kinoshita，2019](https://doi.org/10.1109/LSP.2019.2911179)。复习[第 5 章 §5.4](05_beamforming.md#sec-5-4)可知，当目标导向矢量无失配时，基于含目标总协方差的 MPDR 与基于纯干扰协方差的 MVDR 给出完全相同的最优波束权重，因此后文将按总协方差口径严格写作加权 MPDR。

<a id="fig-150"></a>![图150：联合去混响与波束形成：级联 WPE→MVDR 与单步联合 WPD 对比](../figures/fig150_wpe_mvdr_vs_wpd.png)

先对照图 150 看清两类方案的结构差异与实测互补关系。图中沿用部分文献的 $(k,\ell)$ 下标，分别对应本章的频点 $f$ 与帧号 $n$；图面将级联基线简记为 `WPE→MVDR`，在共享含目标总协方差 $\bar{\mathbf R}$ 口径下对应下文证明中的 `WPE→加权 MPDR`：

- **图 150(a)（两步级联 vs 单步联合）**：方案一先由多通道 WPE 盲估 $\mathbf G$ 剥离混响，再交由空间波束形成做定向置零，第一级并不感知目标导向矢量与空间干扰结构；方案二则把当前帧与过去 $K$ 个滞后帧打包成 $M(K+1)$ 维增广时空向量，在单步重加权优化里同时完成空间置零与晚期混响抵消。需要准确区分两步等价边界：在**单步且无失配加载**条件下，基于含目标总观测时空协方差 $\bar{\mathbf R}$ 的 WPD 与“MIMO-WPE 串联**加权 MPDR**（同样基于含目标总协方差）”严格代数等价（详见下文舒尔补证明）；而在**多轮交替迭代**时，WPD 用波束成形后的单路目标输出功率更新共享时变方差 $\lambda_n$，能减少强定向干扰对每一帧方差估计的污染，使 WPD 在多轮收敛与强干扰场景下真正拉开与盲级联的差距；
- **图 150(b)（4 麦混响含噪仿真增益对比）**：纵轴对比去混响增益（$\Delta\mathrm{SRR}$）、降噪增益（$\Delta\mathrm{SNR}$）与综合信干混比增益（$\Delta\mathrm{SINRR}$）。仅开 WPE 时去混响增益清晰可见，但因模型不含加性空间噪声，降噪增益非常有限；接入空间波束后，去混响、降噪与综合增益同步跃升。同时需留意，联合 WPD 将未知参数维数扩大到 $M(K+1)$，在有限样本与固定对角加载下，其相对级联方案的净胜负会随估计方差与正则化设置变化，具体代数等价边界紧接下文展开。

记当前 $M$ 通道观测列向量为 $\vec x_n$（即式(7-14)的 $\vec X_n$，改用小写以衔接第 5 章的 $\vec w^H\vec x_n$），与延迟历史 $\vec q_n$ 拼成 $(M+MK)\times 1$ 增广时空向量 $\bar{\vec x}_n=[\vec x_n^\top,\vec q_n^\top]^\top$。

目标导向矢量 $\vec v\in\mathbb{C}^{M\times 1}$ 补零扩展为 $\bar{\vec v}=[\vec v^\top,\vec 0^\top]^\top$，仅对当前帧目标方向保持单位无失真，对历史抽头不设硬约束。在正权重 $1/\lambda_n$ 下累加时空协方差 $\bar{\mathbf R}=\sum_n\bar{\vec x}_n\bar{\vec x}_n^H/\lambda_n$，WPD 求解：

$$\begin{aligned}
&\min_{\bar{\vec w}}\ \bar{\vec w}^H\bar{\mathbf R}\bar{\vec w},\\
&\text{s.t.}\quad\bar{\vec w}^H\bar{\vec v}=1.
\end{aligned}\tag{7-29}$$

式(7-29)与[第 5 章 §5.4](05_beamforming.md#sec-5-4) MVDR 同构。当 $\bar{\mathbf R}$ 厄米正定且 $\vec v\ne\vec 0$ 时，由拉格朗日平稳条件 $\bar{\mathbf R}\bar{\vec w}=\eta\bar{\vec v}$ 与约束 $\bar{\vec w}^H\bar{\vec v}=1$（归一化分母 $\bar{\vec v}^H\bar{\mathbf R}^{-1}\bar{\vec v}>0$），得到 WPD 卷积波束闭式解：

$$\begin{aligned}
\bar{\vec w}_{\mathrm{WPD}}
&=\frac{\bar{\mathbf R}^{-1}\bar{\vec v}}
  {\bar{\vec v}^H\bar{\mathbf R}^{-1}\bar{\vec v}}.
\end{aligned}\tag{7-30}$$

**4 维退化手算**：取 $2$ 麦、$1$ 个历史块，$\vec v=[1,1]^\top$，$\bar{\vec v}=[1,1,0,0]^\top$。若当前帧与历史互不相关，令 $\bar{\mathbf R}=\operatorname{diag}(2,1,4,4)$，则 $\bar{\mathbf R}^{-1}\bar{\vec v}=[0.5,1,0,0]^\top$，分母为 $1.5$，算得 $\bar{\vec w}_{\mathrm{WPD}}=[1/3,\ 2/3,\ 0,\ 0]^\top$。无跨帧互相关时，历史权重自动归零，WPD 平滑退化为纯空间的**加权 MPDR**。

**分块消元与舒尔补等价定理**：当前帧与历史块确实存在互相关时，WPD 的历史抽头何时启用、又为何在单步下严格等价于“MIMO-WPE 串联加权 MPDR”？将时空协方差 $\bar{\mathbf R}$ 与权重 $\bar{\vec w}$ 按当前块（$M$ 维）与历史块（$D=MK$ 维）显式分块（分块消元与舒尔补基础见[附录 C §18.3.2 式(18-5)](18_appendix-advanced-math.md#sec-18-3-2)）：

$$\bar{\mathbf R}=\begin{bmatrix}
\mathbf A&\mathbf B\\
\mathbf B^H&\mathbf C
\end{bmatrix},\qquad
\bar{\vec w}=\begin{bmatrix}
\vec w\\
\vec h
\end{bmatrix},\qquad
y_n=\vec w^H\vec x_n+\vec h^H\vec q_n,$$

先逐块对照式(7-14)的符号——注意此处 $\mathbf C$ 是局部临时分块记号，专指历史自相关阵 $\mathbf R$，不要与 §7.3 的空间形状矩阵混淆。

具体对应为：$\mathbf A=\sum_n\vec x_n\vec x_n^H/\lambda_n\in\mathbb{C}^{M\times M}$ 是当前块加权协方差，$\mathbf C=\sum_n\vec q_n\vec q_n^H/\lambda_n=\mathbf R\in\mathbb{C}^{D\times D}$ 是历史加权自相关阵，$\mathbf B^H=\sum_n\vec q_n\vec x_n^H/\lambda_n=\mathbf P\in\mathbb{C}^{D\times M}$ 是历史—当前互相关阵。

因为 $\bar{\mathbf R}\succ\mathbf 0$，主子阵 $\mathbf C$ 与舒尔补 $\mathbf S=\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H$ 均严格正定。把拉格朗日平稳条件 $\bar{\mathbf R}\bar{\vec w}=\eta\bar{\vec v}$（其中 $\bar{\vec v}=[\vec v^\top,\vec 0^\top]^\top$）按行写成两块方程：

$$\begin{aligned}
\mathbf A\vec w+\mathbf B\vec h&=\eta\vec v,\\
\mathbf B^H\vec w+\mathbf C\vec h&=\vec 0.
\end{aligned}$$

因为历史块不受无失真约束，第二块右端为零，直接解出 $\vec h=-\mathbf C^{-1}\mathbf B^H\vec w=-\mathbf G\vec w$，其中 $\mathbf G=\mathbf C^{-1}\mathbf B^H=\mathbf R^{-1}\mathbf P$ 正是式(7-14)的 MIMO-WPE 预测矩阵。

下面的矩阵配方与初中标量配方 $aw^2+2bwh+ch^2=(a-b^2/c)w^2+c(h+\frac{b}{c}w)^2$ 思路一致——把 $\vec h$ 全部收进非负二次型，剩余纯 $\vec w$ 项系数正是舒尔补 $\mathbf S$。令 $\vec u=\vec h+\mathbf G\vec w$，展开后同时减去并加上 $\vec w^H\mathbf B\mathbf C^{-1}\mathbf B^H\vec w$ 完成配方：

$$\begin{aligned}
\bar{\vec w}^H\bar{\mathbf R}\bar{\vec w}
&=\vec w^H\mathbf A\vec w+\vec w^H\mathbf B\vec h
  +\vec h^H\mathbf B^H\vec w+\vec h^H\mathbf C\vec h\\
&=\vec w^H\bigl(\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H\bigr)\vec w\\
&\quad+\bigl(\vec w^H\mathbf B\mathbf C^{-1}\mathbf B^H\vec w
  +\vec w^H\mathbf B\vec h+\vec h^H\mathbf B^H\vec w+\vec h^H\mathbf C\vec h\bigr)\\
&=\vec w^H\bigl(\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H\bigr)\vec w\\
&\quad+\bigl(\vec h+\mathbf C^{-1}\mathbf B^H\vec w\bigr)^H
  \mathbf C\bigl(\vec h+\mathbf C^{-1}\mathbf B^H\vec w\bigr).
\end{aligned}$$

因 $\mathbf C\succ\mathbf 0$，第二项非负且仅在 $\vec u=\vec 0$ 时取零；令 $\vec h=-\mathbf G\vec w$ 后，约束优化退化为在 $\vec w^H\vec v=1$ 下最小化 $\vec w^H\mathbf S\vec w$。

临门一脚把 $\vec h_\star=-\mathbf G\vec w_\star$ 取共轭转置得 $\vec h_\star^H=-\vec w_\star^H\mathbf G^H$，代回总输出式即有 $y_n=\vec w_\star^H\vec x_n+\vec h_\star^H\vec q_n=\vec w_\star^H(\vec x_n-\mathbf G^H\vec q_n)$。汇总三步分块消元结论如下：

$$\begin{aligned}
\mathbf B^H\vec w+\mathbf C\vec h&=\vec 0
  \implies \vec h=-\mathbf C^{-1}\mathbf B^H\vec w=-\mathbf G\vec w,\\
\bar{\vec w}^H\bar{\mathbf R}\bar{\vec w}
&=\vec w^H\mathbf S\vec w+\vec u^H\mathbf C\vec u,
  \qquad \mathbf S=\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H,\\
\vec w_\star&=\frac{\mathbf S^{-1}\vec v}{\vec v^H\mathbf S^{-1}\vec v},\qquad
\vec h_\star=-\mathbf G\vec w_\star,\qquad
y_n=\vec w_\star^H(\vec x_n-\mathbf G^H\vec q_n).
\end{aligned}\tag{7-31}$$

为何舒尔补 $\mathbf S$ 恰好就是第一级 MIMO-WPE 残差 $\vec z_n=\vec x_n-\mathbf G^H\vec q_n$ 的加权协方差？利用 $\mathbf C\mathbf G=\mathbf B^H$ 与 $\mathbf G^H\mathbf C=\mathbf B$ 直接展开即可核验：

$$\begin{aligned}
\sum_n\frac{\vec z_n\vec z_n^H}{\lambda_n}
&=\mathbf A-\mathbf B\mathbf G-\mathbf G^H\mathbf B^H
  +\mathbf G^H\mathbf C\mathbf G\\
&=\mathbf A-\mathbf B\mathbf G
  =\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H=\mathbf S.
\end{aligned}$$

结合式(7-31)核对三条物理与工程结论；数值手算见练习 [E07-05](#e07-05)、[E07-07](#e07-07)，出处见 [Boeddeker 等，ICASSP 2020](https://doi.org/10.1109/ICASSP40776.2020.9054393) 与 [Nakatani 与 Kinoshita，EUSIPCO 2019](https://doi.org/10.23919/EUSIPCO.2019.8902753)：

- **历史抽头的启用条件**：由第一行 $\vec h=-\mathbf C^{-1}\mathbf B^H\vec w$ 可见，即使互相关块 $\mathbf B\ne\mathbf 0$，只要 $\mathbf B^H$ 在空间波束 $\vec w$ 上的投影为零（$\mathbf B^H\vec w=\vec 0$），历史抽头仍为零。例如取 $\mathbf A=2\mathbf I_2,\mathbf C=\mathbf I_2$、两行分别为 $[1/2,0]$ 与 $[-1/2,0]$ 的反对称 $\mathbf B$ 以及 $\vec v=[1,1]^\top$，同相波束 $\vec w=[1/2,1/2]^\top$ 在空间求和时已把反相历史干扰抵消，故 $\vec h=\vec 0$。
- **单步等价 vs 多轮迭代分道扬镳**：在共享固定正权重 $1/\lambda_n$、同一有效帧集且**无失配正则化**的前提下，单步 WPD 严格等价于“先跑 MIMO-WPE 得到残差 $\vec z_n=\vec x_n-\mathbf G^H\vec q_n$（加权协方差为 $\mathbf S$），再跑同权加权 MPDR”。但进入**多轮交替迭代**后，WPD 用波束形成后的**单路纯净目标输出**更新方差 $\hat\lambda_n^{\mathrm{WPD}}=\max\{|y_n|^2,\lambda_{\min}\}$，比级联 WPE 只能用多通道均值 $\frac{1}{M}\|\vec E_n\|_2^2$ 更新更能剔除定向干扰人的污染。
- **两项失效边界（独立对角加载与谐波自抵消）**：第一，上述单步等价只在无失配加载时成立；若对联合矩阵整块施加 $\bar{\mathbf R}+\varepsilon\mathbf I$，加载后的舒尔补等于残差经验协方差 $\mathbf R_z$ 加上 $\varepsilon\mathbf I+\varepsilon\mathbf G_\varepsilon^H\mathbf G_\varepsilon$，因此在 WPE 与 MPDR 两级**各自独立加对角加载**会因漏掉 $\varepsilon\mathbf G_\varepsilon^H\mathbf G_\varepsilon$ 而偏离联合解（精确对比见练习 [E07-12](#e07-12)）。第二，式(7-29)的无失真约束只锁住当前帧导向 $\vec v$，若保护延迟过短使历史块仍含可预测目标谐波，无约束历史抽头 $\vec h$ 同样会造成目标自抵消。

除批处理/递推 WPD 外，在动态声源与干扰场景下，[Dietzen、Doclo、Moonen 与 van Waterschoot（*IEEE/ACM TASLP*，2020）](https://doi.org/10.1109/TASLP.2020.2966869) 提出了**集成旁瓣抵消与线性预测卡尔曼滤波（ISCLP-KF）**，将广义旁瓣抵消器（GSC，见[第 5 章 §5.6](05_beamforming.md#sec-5-6)）与多通道线性预测（MCLP）去混响纳入同一状态空间联合在线递推（面向空间干扰抑制与去混响，与声学回声消除 AEC 无关）。

<a name="sec-7-7"></a>

### 7.7 可执行教学基线与复现实验

#### 教学实现与诊断取点

本仓库[第 7 章离线 WPE 教学核心](../codes/chapters/ch07/core/dereverberation.py)提供了仅依赖 NumPy 的单/多通道函数 `offline_wpe()`。它接收单通道 `(F, T)` 或多通道 `(F, M, T)` 复数 STFT 张量并返回同形状复谱，完整实现了保护延迟 $\Delta$、滞后帧优先的多通道堆叠、球形共享功率更新、相对对角加载与复共轭预测。

求解前逐频点按最大幅度做无损缩放并在输出时还原尺度；遇到 `taps=0`、零迭代、帧数不足或全零静音频点时直接安全旁路。参数 `power_context` 控制功率平滑半径：默认 `0` 为逐帧瞬时更新，`2` 为居中 $5$ 帧滑动均值（图 20 采用此设置）；开启 `return_diagnostics=True` 可查看求解器路径（`normal` 或 `design_lstsq`）、数值秩、条件数与奇异回退计数。

除了 [§7.1 真实会议室听诊室（G06）](#sec-7-1) 的真实人声录音外，本节稀疏回声样本及练习 E07-17、E07-19 的配套音频均为固定参数、共同导出增益的确定性合成对照，用于隔离检验单一物理机理。

复现与只读核验可运行 `.venv/bin/python -m codes.chapters.ch07.chapter07_experiments`、`.venv/bin/python -m codes.chapters.ch07.examples.mint_teaching_demo --check` 及 `.venv/bin/python -m codes.chapters.ch07.examples.generate_delay_audio --check`，完整清单与源码细节见 [WPE 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#wpe) 与[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md#101-离线-wpe-稀疏回声与可预测周期目标反例主清单-7-wav关联-e07-01e07-03e07-13)。

下面可试听一组 $2.25\ \mathrm{s}$、$16\ \mathrm{kHz}$ 单通道稀疏回声合成对照样本（播放前建议先调低音量；参数记录见[主音频清单](../codes/chapters/ch00/audio/MANIFEST.json)）：

- [无回声干声参考](../codes/chapters/ch07/audio/wpe_dry.wav)
- [含稀疏回声拖尾的观测](../codes/chapters/ch07/audio/wpe_reverberant.wav)
- [离线 WPE 处理输出](../codes/chapters/ch07/audio/wpe_output.wav)

#### 低残差不等于保住了目标

调试 WPE 代码时，不应把“残差能量极小”直接等同于“去混响正常”。看一个极简反例：取单频点、单通道连续六帧恒定复谱 $1+0\mathrm{j}$，设 $K=2,\Delta=1$、迭代 $1$ 次、零对角加载。

四个有效帧 $n=2,3,4,5$ 的历史向量全为 $[1,1]^\top$，累加得秩 $1$ 正规阵 $\mathbf R=4\begin{bmatrix}1&1\\1&1\end{bmatrix}$ 与 $\vec r=[4,4]^\top$。最小范数解 $\vec g=[1/2,1/2]^\top$ 把四帧全部预测为 $1$，残差在双精度下归零（约 $10^{-16}$），仅开头两帧原样保留——输入中并无混响，稳态目标却被完全抵消。

跨章节联合基线可通过 `.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines` 运行复算。

工业级开源实现（包括 `nara-wpe` 离线与在线接口、ESPnet `DNN-WPE` / WPD 与 GPU 批处理）的源码入口、张量轴序与移植核查清单，统一归档于 [WPE 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#wpe)。与 `nara-wpe 0.0.11` 的离线复数对齐、在线跨块状态保持及零前瞻因果扰动验证脚本，详见[源码复现手册](../codes/chapters/ch00/research/04_source_reproduction.md)与[上游源版本锁表](../codes/chapters/ch00/SOURCES.lock.json)。

<a name="sec-7-8"></a>

### 7.8 保护延迟与预测抽头数的参数换算

#### 帧时间戳、窗支持与处理等待

调参第一步是把无量纲帧数 $\Delta,K$ 换算为物理毫秒（ms）。设 STFT 帧移为 $H\ \mathrm{ms}$，则最近预测帧 $n-\Delta$ 与当前帧 $n$ 的**帧起点间隔**为 $\Delta H$；全部 $K$ 个抽头覆盖 $n-\Delta$ 至 $n-(\Delta+K-1)$，最远一帧滞后为 $(\Delta+K-1)H$（括号内减 $1$ 是因为 $n-\Delta$ 已占去第 $1$ 个抽头）。

以图 20 为例。采样率为 $16\ \mathrm{kHz}$，分析窗长 $512$ 点（$32\ \mathrm{ms}$），帧移 $128$ 点（$8\ \mathrm{ms}$）。取 $\Delta=6$、$K=10$ 时，预测读取 $n-6$ 至 $n-15$ 共 $10$ 帧，起点比当前帧早 $48$～$120\ \mathrm{ms}$。这些数字描述历史窗的起点。目标的实际保留程度需要用图 20 的分量指标和有声段检验。

同时需要区分两类常被混淆的时间概念：

1. **帧起点间隔不等于无重叠隔离带**：如 §7.1 图 23(b) 所示，在 $32\ \mathrm{ms}$ 窗与 $8\ \mathrm{ms}$ 帧移下，$\Delta=3$（起点差 $24\ \mathrm{ms}$）仍有 $8\ \mathrm{ms}$ 采样重叠，到 $\Delta=4$（$32\ \mathrm{ms}$）两窗支撑才刚刚错开；即便两窗不重叠，元音共振峰的自相关依然跨越数十毫秒。
2. **历史回溯跨度不增加未来算法延迟**：缓存过去 $120\ \mathrm{ms}$ 历史帧只占片上内存，过去数据早已到达麦克风，**不需等待未来输入**。真正决定流式端到端延迟的是 STFT 攒帧等待、合成重叠前瞻、滑块统计窗或神经网络未来上下文，离线整段等待更不能记成 $\Delta H$。

在大间距分布式阵列中，保护延迟 $\Delta_m$ 还必须结合各通道的物理传播延迟 $d_m$ 按 §7.6 式(7-24)逐通道对齐源时刻。图 70 用三联图将这一时间—延迟边界从离散索引到真实波形完整核验一遍（完整手算与音频见 [E07-19](#e07-19)）：

![图70：分布式传播时差下的源时刻对齐与目标误消验证](../figures/fig70_prediction_delays.png)

逐面板拆读图 70 的三条结论：

- **图 70(a)（离散源时刻对齐）**：当远场参考麦滞后 $d_{\mathrm{ref}}=3$ 帧、近讲辅助麦 $d_m=0$ 帧时，盲目套用统一延迟 $\Delta_m=3$ 会让辅助历史与参考当前目标落在同一接收帧 $t=7$（同源时刻）；按式(7-24)改为校正延迟 $\Delta_m=6$ 后，辅助历史退回 $s[t-6]$，在接收轴上与参考脉冲清晰隔开 $3$ 步。
- **图 70(b)（共同接收时轴波形）**：在一个 $96\ \mathrm{ms}$ 周期内，统一延迟历史（虚线）与参考目标（蓝实线）逐点重合；校正历史（绿点划线）距源 $48\ \mathrm{ms}$（相对参考 $+24\ \mathrm{ms}$），脉冲支撑与参考完全错开。
- **图 70(c)（目标误消验证）**：单参数拟合下，统一延迟因历史与目标重合给出 $g=1$，看似输出归零，实则造成 $100\%$（$\mathrm{NMSE}=1.00$）目标抹除；校正延迟后拟合系数归零（$g=0$），参考目标无损保留（$\mathrm{NMSE}=0.00$）。

#### 根据损伤与数据量选参

面对新阵列与新场景，建议按“先保底线、再追上限”的顺序调参：先固定中等阶数 $K$，在近讲与弱混响测试集上从小到大扫描 $\Delta$，将早声失真与识别替换错误压在安全线内；再结合常见语句长度与算力预算调整 $K$，同时监控矩阵条件数、拖尾衰减量与下游识别词错率。不要脱离通道数与句长单纯按 $T_{60}$ 拉大 $K$，以免短口令或强噪声下出现欠定过拟合。

此外，真实房间的混响时间 $T_{60}(f)$ 几乎总是**低频长、高频短**：多孔吸声材料与空气吸收在 $4\ \mathrm{kHz}$ 以上迅速耗散声能，而 $1$～$2\ \mathrm{kHz}$ 以下低频模态衰减更慢。由于 STFT 域 MIMO-WPE 逐频独立求解，工程上常采用**分频带预测阶数 $K(f)$**，在低频保留充裕阶数、中高频阶梯缩减，既减少高频过拟合，又成倍节省内存与 $O(D(f)^3)$ 分解开销（手算复核见练习 [E07-21](#e07-21)）：

| 阶数分配方案（$M=8$，$F=257$，`complex128`） | 频带与阶数配置 | 全频带 $\mathbf R(f)$ 驻留内存 | $\sum_f D(f)^3$ 分解规模代理 |
|---|---|---:|---:|
| 全频带统一高阶 | $257$ 个频点统一取 $K=12$（$D=96$） | $36.14\ \mathrm{MiB}$ | $227\,377\,152$ |
| 三频带非均匀 $K(f)$ | 低频 $65$ 点取 $12$、中频 $64$ 点取 $8$、高频 $128$ 点取 $4$ | $15.14\ \mathrm{MiB}$（省 $58.11\%$） | $78\,479\,360$（省 $65.48\%$） |

<a name="sec-7-9"></a>

### 7.9 研究方向

WPE 的改进主要围绕四个限制展开：

- 分布式阵列在时钟漂移（SRO）与节点丢包下需将 §7.6 的通道延迟模型扩展到协同去混响与分布式增强（详见[第 13 章](13_distributed-enhancement.md)）；
- 麦克风很多时需要参考通道或子集选择；
- 短块和强噪声下需要更稳健的功率估计；
- 系统级方法尝试把去混响与波束形成联合求解。

神经网络可以为这些解析结构估计功率、掩码或先验，但比较结果时要对齐数据集、通道数、因果性和延迟。下表梳理了几种研究路线的核心机制与工程边界：

| 前沿方向 | 代表工作 | 核心机制与改进 | 物理边界与工程选型 |
|---|---|---|---|
| 可学习递推步长 | MetaAF-WPE（[MetaAF 仓库](https://github.com/adobe-research/MetaAF)） | 保留频域延迟预测外壳，用元学习 GRU/FGRU 替代手工遗忘因子 $\alpha$ 动态输出更新步长 | 提升突变跟踪速度；移植源码时需留意其未共轭相乘约定（差一次共轭） |
| 单麦虚拟通道扩展 | VACE-WPE（[Yang 与 Chang，2022](https://doi.org/10.1109/TASLP.2022.3205752)） | 由网络从单麦语谱图合成互补“虚拟第二通道”，再送入双通道 WPE | 不增加真实物理孔径，实质为引入高阶谱先验；功率分支仍应仅读物理通道而非套用式(7-16)等权平均 |
| 流式生成恢复 | Stream.FM（[Welker 等，2026](https://doi.org/10.1109/TASLPRO.2026.3696215)，[作者版 §IV-C、§V-A](https://arxiv.org/html/2512.19442v3)） | 条件流匹配模型逐帧生成恢复信号 | 主模型算法时延为 $32\ \mathrm{ms}$，总时延为 $48\ \mathrm{ms}$；语音增强低时延变体分别为 $16\ \mathrm{ms}$ 和约 $24\ \mathrm{ms}$ |
| 扩散模型与卷积波束形成 | DiffCBF（[Kimura 等，EUSIPCO 2025，§V](https://eusipco2025.org/wp-content/uploads/pdfs/0000945.pdf)） | 多通道卷积波束先分离，扩散模型再逐路恢复，两者迭代细化 | 作者以 $8\ \mathrm{kHz}$、三麦、WSJ0 语音和 CHiME-3 噪声合成含混响的观测，与 DiffSep 对照；推理时需给定声源数 |

两项工作的评价对象不同。逐帧通话恢复需要核对算法等待和总时延，多人分离还要检查每路输出是否保留正确说话人的内容。

若后端任务是转写或声纹核验，可在相同录音上比较生成恢复与 MIMO-WPE 加波束形成，分别报告词错率或等错误率。听感评价和任务错误率回答不同问题。具体实现见 [WPE 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#wpe)。

参数设置应先在目标数据上把直达声和早期反射的损伤控制在声明的指标阈值内，再根据晚期拖尾长度和可用帧数选择 $K$。保护延迟不能保证早期成分完全不变；弱混响时可以旁路 WPE。完成下方练习后，多说话人语音分离见[第 8 章](08_speech-separation.md)。

<a name="sec-7-10"></a>

### 7.10 常见错误与练习

#### 五项常见错误

1. **误设保护延迟 $\Delta=0$**：会把当前帧观测直接放进预测回归器，允许恒等预测 $G(0)=1$ 把目标信号彻底消光，绝非仅仅“多减一点直达声”；
2. **脱离样本量盲目拉大阶数 $K$**：在短口令词或多麦设置下令 $MK$ 逼近有效帧数，导致相关矩阵欠定过拟合；
3. **试图压制早期反射**：约前 $30$～$50\ \mathrm{ms}$ 的早期反射能够增强响度与语音可懂度，强行缩减 $\Delta$ 往往得不偿失；
4. **把 WPE 当作加性降噪器使用**：标准 WPE 生成模型不含独立加性底噪项，强环境噪声会同时污染 $\mathbf R$ 与 $\lambda$；
5. **在近讲或干声房间强行常开 WPE**：缺少晚期混响拖尾时，线性预测只会白白引入轻微的有声段谐波自抵消。

工程上线前应联合检查当前帧泄漏、有声段保真度、有效回归样本数与矩阵条件数，并对比旁路开关前后的下游识别指标，不宜仅凭单一 $T_{60}$ 读数拍板。

#### 练习 7-1（自测五题）

1. 默写单通道 WPE 模型并解释保护延迟 $\Delta$ 与预测阶数 $K$ 的物理分工。

    **参考答案**：如式(7-1)所示，当前观测谱拆为希望保留的早期成分 $E(n)$ 与历史预测的晚期混响 $\hat r(n)$。$\Delta$ 为保护延迟，跳过紧邻的 $\Delta-1$ 帧以保护直达声与约 $30$～$50\ \mathrm{ms}$ 早期反射；$K$ 为参与回归的历史帧数，决定覆盖的晚期拖尾跨度。

2. 取 $\Delta=2$、$K=2$、当前帧 $n=10$ 时，预测器读取哪几帧、跳过哪几帧？

    **参考答案**：读取第 $8$、$7$ 帧作为历史回归量；跳过处于保护区的第 $9$ 帧，且不使用当前第 $10$ 帧作为输入。

3. 写出最大似然交替优化的两步，以及固定 $\lambda$ 时的正规方程与加载策略。

    **参考答案**：第一步固定正功率 $\lambda$，按式(7-8)累加 $\mathbf R$ 与 $\vec r$ 并求解 $\mathbf R\vec g=\vec r$（工程上常按式(7-9)施相对对角加载，或按式(7-15)做直接设计矩阵分解）；第二步固定滤波器算残差 $E(n)$，按式(7-10)用 $\max\{|E(n)|^2,\lambda_{\min}\}$ 更新时变功率并防除零。

4. 在线递推 WPE 面临哪两类统计与数值困难？应如何防护？

    **参考答案**：遗忘因子 $\alpha$ 过小会放大统计方差，过大则在声源移动后滞留旧路径；此外，RLS 逆矩阵递推式(7-20)在长静音下按 $\alpha^{-t}$ 指数膨胀，恢复时若历史向量为零且权重有限，首帧预测仍为零。随后非零的历史样本可能触发较大的增益与权重更新，过冲幅度取决于这些输入。应在停顿段启用式(7-21)的能量门控冻结与凸对角回拉，并联合核查拖尾压制与有声段保真度。

5. 神经网络可以放在 WPE 前、后或内部吗？依据是什么？

    **参考答案**：逐通道独立改写复谱或波形的网络会破坏跨麦相位，通常置于多通道 WPE 与波束形成之后；仅预测跨麦共享功率 $\lambda$ 或掩码的网络（如式(7-22) DNN-WPE）保持线性滤波结构，可安全嵌入解析 WPE 内部，同时需核查其输入是否含未来帧前瞻。

**分层练习导航（原地保留全部 21 道标准题号 `E07-01`～`E07-21`）**

| 层级 | 对应题号 | 涵盖核心能力与对应正文 |
|---|---|---|
| **基础巩固与核心推导** | `E07-01`～`E07-11` | 帧索引与维数、复共轭、对角加载、批处理非因果、WPD 与舒尔补验证、共享方差、复数正规方程、功率地板/平滑、滞后置换、RLS 批量等价（§7.1～§7.6） |
| **★ 进阶诊断、反例与跨章延伸** | `E07-12`～`E07-21` | 联合 vs 独立加载偏差、周期纯音自抵消、实倒谱相位模糊、QR/SVD 条件数、MINT 噪声权衡与音频（§7.6 图 54）、$T_{60}$ 衰减、分布式源时刻对齐（§7.8 图 70）、长静音爆音与 AEC/NLP/WPE 级联及 $K(f)$ 预算 |

运行 `.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_enhancement` 可一键复算 E07-01～E07-05（实现见[跨章增强练习模块](../codes/chapters/ch00/cross_chapter/exercises_enhancement.py)）；E07-06 见[分步练习模块](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py)，E07-07 见[结构练习模块](../codes/chapters/ch00/cross_chapter/enhancement_structure_exercises.py)，E07-08～E07-21 统一由 `.venv/bin/python -m codes.chapters.ch07.chapter07_experiments` 运行。

<a id="e07-01"></a>

#### E07-01：有效帧与矩阵尺寸

$2$ 通道、共 $12$ 帧、$\Delta=3$、$K=2$、帧移 $8\ \mathrm{ms}$，采用零起始帧号。首个有效帧索引、有效帧总数与历史回归向量维数分别是多少？

**参考答案**：首个具备完整历史的帧号为 $\Delta+K-1=3+2-1=4$（回读第 $1$、$0$ 两帧，每帧含 $2$ 个通道）。有效帧总数为 $12-4=8$ 帧；堆叠回归向量维数为 $D=MK=4$，正规矩阵尺寸为 $4\times 4$；最近与最远历史帧起点分别滞后 $24\ \mathrm{ms}$ 与 $32\ \mathrm{ms}$。样本数 $8>4$ 仅是满秩的必要条件，是否良态仍取决于历史向量是否线性独立。

<a id="e07-02"></a>

#### E07-02：复共轭写反会怎样？

令 $G=0.5+0.25\mathrm{j}$，首帧 $X_0=1$，后续帧按理想一阶过程生成 $X_t=G^*X_{t-1}$。取 $12$ 帧、单抽头 $K=1$、延迟 $\Delta=1$、$1$ 次无加载离线求解，核对有效帧残差。

**参考答案**：由生成式得 $X_1=(0.5-0.25\mathrm{j})\times 1=0.5-0.25\mathrm{j}$。正规方程精确恢复 $G=0.5+0.25\mathrm{j}$，用共轭 $G^*X_{t-1}$ 预测后，第 $1$～$11$ 帧残差在双精度误差内全为零（仅首帧 $X_0=1$ 保留）。若在预测相减时漏写共轭误算为 $G X_0$，第 $1$ 帧残差会冒出 $(0.5-0.25\mathrm{j})-(0.5+0.25\mathrm{j})=-0.5\mathrm{j}$ 的纯虚部误差。

<a id="e07-03"></a>

#### E07-03：加载修复了什么？

给定秩亏正规矩阵 $\mathbf R=\begin{bmatrix}1&1\\1&1\end{bmatrix}$ 与互相关 $\vec r=[1,1]^\top$，按式(7-9)施加相对加载 $\alpha_{\mathrm{dl}}=0.1$，即 $\mathbf R+0.1\operatorname{tr}(\mathbf R)\mathbf I_2/2$，求加载前后的特征值、条件数与闭式解。

**参考答案**：加载前 $\mathbf R$ 的特征值为 $0$ 与 $2$，不可逆（只要各帧历史向量共线，外积和便始终秩 $1$）。由 $\operatorname{tr}(\mathbf R)=2$ 得绝对加载量 $\varepsilon=0.1\times 2/2=0.1$，加载后特征值平移为 $0.1$ 与 $2.1$，条件数降为 $21$，唯一解为 $\vec g=[1/2.1,1/2.1]^\top\approx[0.47619,0.47619]^\top$。加载通过惩罚抽头范数选出稳定的对称解，但不能凭空补回缺失的差模信息。

<a id="e07-04"></a>

#### E07-04：预测只用历史，为什么仍会读到未来？

取单频点四帧复谱输入：序列 A 为 $[1,1,1,1]$，序列 B 仅将末帧改为 $[1,1,1,2]$。在 $K=1$、$\Delta=1$、$1$ 次无加载离线迭代且初始功率取 $|X_n|^2$ 的设置下，对比两者在零起始第 $1$ 帧的输出残差。

**参考答案**：两段序列的有效帧均为 $n=1,2,3$，历史回归量均为 $[1,1,1]$。序列 A 的权重为 $[1,1,1]$，得 $R=3,r=3,\hat g=1$，有效帧残差全为 $0$；序列 B 因第 $3$ 帧翻倍，权重变为 $[1,1,1/4]$，得 $R=9/4,r=5/2$，全局抽头变为 $\hat g=10/9$。

于是第 $1$ 帧输出从 $0$ 变成 $1-10/9=-1/9$（第 $3$ 帧为 $8/9$）。运行 `offline_wpe()` 可直接复现：即便不开跨帧功率平滑，只要 $\hat g$ 由全段统计算出，未来第 $3$ 帧的改动也会改变过去第 $1$ 帧的输出。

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

**参考答案**：先解 $\bar{\mathbf R}\vec u=\bar{\vec v}$：第 $1,3$ 行联立 $2u_1+u_3=1$、$u_1+2u_3=0$ 得 $u_1=2/3,u_3=-1/3$；第 $2,4$ 行得 $u_2=1,u_4=0$。归一化分母为 $\bar{\vec v}^\top\vec u=5/3$，故最优权重为 $\bar{\vec w}=[0.4,\ 0.6,\ -0.2,\ 0]^\top$，最小输出功率为 $1/(5/3)=0.6$。

若强制历史权重为零，仅用左上角 $\operatorname{diag}(2,1)$ 求 MPDR 得 $[1/3,\ 2/3,\ 0,\ 0]^\top$，输出功率升至 $2/3\approx 0.667$。正是第 $1$ 麦当前观测与第 $3$ 维历史分量之间的非零互相关 $1$，使历史抽头 $-0.2$ 得以介入相消（出处见 [Nakatani 与 Kinoshita，2019，§II、§IV](https://arxiv.org/pdf/1908.02710)）。

<a id="e07-06"></a>

#### E07-06：共享 WPE 功率为什么除以通道数？

固定单频点、单帧与预测系数（不开跨帧平滑），设两通道复残差为 $E_1=1+\mathrm{j}$、$E_2=2$。按球形模型 $\vec E\sim\mathcal{CN}(\vec 0,\lambda\mathbf I_M)$ 手算共享方差 $\hat\lambda$，再对比“仅将第 $2$ 通道放大 $2$ 倍”与“全阵列共同放大 $2$ 倍”的差异。

**参考答案**：

1. **由似然导出通道平均**：对 $M$ 维圆对称复高斯向量，负对数似然如式(7-16)所示为 $M\ln\lambda+\sum_{m=1}^M|E_m|^2/\lambda$。令一阶导数为零得 $M\lambda=\sum_{m=1}^M|E_m|^2$，故共享方差等于 $M$ 路模平方的算术均值。
2. **代入初值**：由 $|1+\mathrm{j}|^2=2$、$|2|^2=4$，算得共享方差 $\hat\lambda=(2+4)/2=3$（逐通道独立模型分别给出 $2$ 与 $4$）。
3. **单路失配与全局缩放**：仅第 $2$ 路翻倍得 $[1+\mathrm{j},\ 4]$，共享功率跃升至 $(2+16)/2=9$（被强通道主导）；两路同乘 $c=2$ 时共享功率按 $|c|^2=4$ 缩放到 $12$，在正规方程式(7-14)中分子与分母的 $|c|^2$ 精确约消，滤波器系数保持不变，而单路增益失配则会改变帧间权重（代码见[分步练习实现](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py)）。

<a id="e07-07"></a>

#### E07-07：把 WPD 拆成 WPE 与加权 MPDR，为什么还会得到同一个答案？

沿用 [E07-05](#e07-05) 的四维正定协方差矩阵，固定所有帧功率 $\lambda_t>0$ 且不加对角加载。结合正文 [§7.6 式(7-31)](#sec-7-6) 的分块配方与舒尔补分解，核验残差协方差与舒尔补的恒等关系，并代入具体数字与单帧快照复算。

**参考答案**：

1. **核验配方恒等式与残差协方差**：在正文式(7-31)的分块记号下，$\mathbf G=\mathbf C^{-1}\mathbf B^H$ 正是式(7-14)的多通道 WPE 预测矩阵。将 $\vec u=\vec h+\mathbf G\vec w$ 代入 $\vec u^H\mathbf C\vec u$ 展开，多出的 $\vec w^H\mathbf B\mathbf C^{-1}\mathbf B^H\vec w$ 与 $\vec w^H\mathbf S\vec w$ 中的减项精确抵消。将 WPE 残差 $\vec z_t=\vec x_t-\mathbf G^H\vec q_t$ 代入同权协方差定义并利用 $\mathbf C\mathbf G=\mathbf B^H$ 化简：

    $$\sum_t\frac{\vec z_t\vec z_t^H}{\lambda_t}
    =\mathbf A-\mathbf B\mathbf G-\mathbf G^H\mathbf B^H
    +\mathbf G^H\mathbf C\mathbf G
    =\mathbf A-\mathbf B\mathbf C^{-1}\mathbf B^H=\mathbf S.$$

    由于无失真约束 $\vec w^H\vec v=1$ 不限制 $\vec h$，令 $\vec u=\vec 0$ 便得出 $\vec h_\star=-\mathbf G\vec w_\star$，余下目标即以 $\mathbf S$ 为协方差的加权 MPDR。

2. **代入 E07-05 数值复算**：给定 $\mathbf A=\operatorname{diag}(2,1)$、$\mathbf B=\operatorname{diag}(1,0)$、$\mathbf C=\operatorname{diag}(2,1)$、$\vec v=[1,1]^\top$：

    | 分步中间量 | 代数表达式 | 手算结果 |
    |---|---|---|
    | 第一级 MIMO-WPE 矩阵 $\mathbf G$ | 解 $\mathbf C\mathbf G=\mathbf B^\top$ | $\operatorname{diag}(1/2,\ 0)$ |
    | 残差加权协方差（舒尔补）$\mathbf S$ | $\mathbf A-\mathbf B\mathbf G$ | $\operatorname{diag}(3/2,\ 1)$ |
    | 未归一化空间波束方向 | $\mathbf S^{-1}\vec v$ | $[2/3,\ 1]^\top$ |
    | 无失真归一化分母 | $\vec v^\top \mathbf S^{-1}\vec v$ | $5/3$ |
    | 最优当前空间权重与历史权重 | $\vec w_\star,\ \vec h_\star=-\mathbf G\vec w_\star$ | $[2/5,\ 3/5]^\top,\ [-1/5,\ 0]^\top$ |

    取快照 $\vec x=[2,1]^\top,\vec q=[2,3]^\top$ 核对：先算 WPE 残差 $\vec z=\vec x-\mathbf G^\top\vec q=[1,1]^\top$，再经 $\vec w_\star$ 输出 $2/5+3/5=1$，与四维权重 $[0.4,0.6,-0.2,0]^\top$ 直接内积结果 $1$ 及最小目标功率 $0.6$ 完全一致（验证见 [Boeddeker 等，ICASSP 2020，§4 与附录](https://arxiv.org/pdf/1910.13707)；独立加载偏差见练习 [E07-12](#e07-12)）。

<a id="e07-08"></a>

#### E07-08：复数加权求解与加载后的正交性

本题及后续 E07-09～E07-21 统一通过 `.venv/bin/python -m codes.chapters.ch07.chapter07_experiments` 运行，实现见[第 7 章实验脚本](../codes/chapters/ch07/chapter07_experiments.py)。

两麦、单抽头 $K=1$、$\Delta=3$，共六帧（$n=0,\dots,5$）。前 $3$ 帧两麦观测依次为 $[1,0]^\top$、$[0,1]^\top$、$[1,\mathrm{j}]^\top$；有效帧 $n=3,4,5$ 第 $1$ 麦观测依次为 $0$、$-\mathrm{j}/2$、$3$（第 $2$ 麦全为 $0$）。固定逆功率权重 $w=[1,2,1]$，求解预测第 $1$ 麦的两维滤波器 $\vec g$，并比较无加载与绝对加载 $\varepsilon=1$ 的残差及正交性。

**参考答案**：

1. **构造复数正规方程**：有效帧 $3,4,5$ 读取的历史向量恰为第 $0,1,2$ 帧。按式(7-8)累加加权外积与互相关，注意第 $4$ 帧当前观测取共轭 $(-\mathrm{j}/2)^*=+\mathrm{j}/2$，乘权重 $2$ 与 $[0,1]^\top$ 得 $[0,\mathrm{j}]^\top$：

    $$\mathbf R=\begin{bmatrix}
    2&-\mathrm{j}\\
    \mathrm{j}&3
    \end{bmatrix},\qquad
    \vec r=\begin{bmatrix}
    3\\
    4\mathrm{j}
    \end{bmatrix}.$$

2. **无加载求解与正交性检验**：联立 $2g_1-\mathrm{j}g_2=3$ 与 $\mathrm{j}g_1+3g_2=4\mathrm{j}$ 解得 $\vec g=[1,\mathrm{j}]^\top$。用 $\vec g^H\vec q_n=[1,-\mathrm{j}]\vec q_n$ 算出三帧预测值为 $1,-\mathrm{j},2$，残差 $E_1(n)$ 依次为 $-1,\mathrm{j}/2,1$，加权残差平方和为

    $$\begin{aligned}
    J(\vec g)&=1\times|-1|^2+2\times|\mathrm{j}/2|^2+1\times|1|^2\\
    &=1+2\times\frac{1}{4}+1=\frac{5}{2}=2.5.
    \end{aligned}$$

    累加 $\sum w_n\vec q_n E_1^*(n)=[-1,0]^\top+[0,-\mathrm{j}]^\top+[1,\mathrm{j}]^\top=[0,0]^\top$，验证无加载解满足残差与回归空间严格正交。

3. **加入绝对对角加载 $\varepsilon=1$**：改解 $(\mathbf R+\mathbf I_2)\vec g_\varepsilon=\vec r$，解得

    $$\vec g_\varepsilon=\begin{bmatrix}
    8/11\\
    9\mathrm{j}/11
    \end{bmatrix},\qquad
    \vec e_\varepsilon=\begin{bmatrix}
    -8/11\\
    7\mathrm{j}/22\\
    16/11
    \end{bmatrix}.$$

    此时原无加载误差升至 $J(\vec g_\varepsilon)=689/242\approx2.8471>2.5$，且 $\vec r-\mathbf R\vec g_\varepsilon=\varepsilon\vec g_\varepsilon\ne\vec 0$；但在惩罚目标 $J(\cdot)+\varepsilon\|\cdot\|_2^2$ 下，$\vec g_\varepsilon$ 取得最小值 $89/22\approx4.0455$，低于无加载解的 $4.5$（此处 $\varepsilon=1$ 为绝对加载，区别于比例 $\alpha_{\mathrm{dl}}$）。

<a id="e07-09"></a>

#### E07-09：功率地板和平滑是否仍在最小化原目标？

固定两帧残差能量 $a=[1,9]$，考察式(7-6)的功率子目标 $\mathcal J(\lambda)=\sum_{n=1}^2(a_n/\lambda_n+\ln\lambda_n)$ 在无约束更新、功率地板 $\lambda_{\min}=2$ 与跨帧均值平滑下的取值，并检验 $a_1=0$ 时的发散行为。

**参考答案**：

1. **无约束更新**：取 $\lambda=[1,9]$，得全局最小值 $2+\ln 9\approx4.197225$；
2. **功率地板 $\lambda_{\min}=2$**：第 $1$ 帧钳位到边界，取 $\lambda=[2,9]$，得受约束最优值 $1/2+1+\ln 18\approx4.390372$；
3. **跨帧均值平滑**：两帧取均值 $\lambda=[5,5]$，原自由方差目标升至 $1/5+9/5+2\ln 5\approx5.218876$（仅在捆绑两帧方差的受限模型下最优）。

若 $a_1=0$，代入 $\lambda_1=1,0.1,0.01$ 得单帧目标 $0,-2.302585,-4.605170$，随 $\lambda_1\downarrow 0^+$ 发散至 $-\infty$，可见正数功率地板不可或缺。

<a id="e07-10"></a>

#### E07-10：换了历史顺序，为什么矩阵尺寸仍对而结果错了？

两通道采用零起始编号 $m=0,1$，构造标签观测 $X_m(t)=10m+t$。在 $t=5$、$\Delta=2,K=3$ 下，给定滞后帧优先的系数向量 $\vec g=[1,\ \mathrm{j},\ 2,\ -\mathrm{j},\ 0,\ 1]^\top$。对比滞后优先、历史与系数同步重排为通道优先，以及仅重排历史而沿用旧系数三种结果。

**参考答案**：按滞后优先展开的历史向量为 $\vec q=[3,13,2,12,1,11]^\top$，内积预测值为

$$\vec g^H\vec q=3-13\mathrm{j}+4+12\mathrm{j}+0+11=18-\mathrm{j}.$$

改为通道优先排列（下标 $[0,2,4,1,3,5]$）时，历史变为 $\vec q'=[3,2,1,13,12,11]^\top$。若将系数同步按同一置换矩阵 $\mathbf\Pi$ 重排为 $\vec g'=[1,\ 2,\ 0,\ \mathrm{j},\ -\mathrm{j},\ 1]^\top$，由酉性 $\mathbf\Pi^H\mathbf\Pi=\mathbf I$ 知内积恒等于 $18-\mathrm{j}$；若仅重排历史却沿用旧系数 $\vec g$，尺寸虽仍为 $6\times 1$，预测值却错为 $16+11\mathrm{j}$。

<a id="e07-11"></a>

#### E07-11：递推统计等价于哪一个批量问题？

沿用 §7.4 的三帧序列 $q=[1,2,1]$、$X=[0.8,1.6,1]$、$\lambda_t=1$、$\alpha=1/2$、无加载，但改为非零初始先验 $R_0=2,r_0=1$（初始抽头 $g_0=1/2$）。求第 $3$ 步等价批量统计量、三步先验输出，以及两帧零历史下继续遗忘与冻结统计的差异。

**参考答案**：

1. **展开等价批量形式**：第 $3$ 步递推统计量等于指数衰减先验加上三帧指数加权和（权重 $[1/4,1/2,1]$）：

    $$\begin{aligned}
    R_3&=\alpha^3R_0+\sum_{i=1}^3\alpha^{3-i}q_i^2\\
    &=\frac{2}{8}+\frac{1}{4}+\frac{4}{2}+1=\frac{7}{2},\\
    r_3&=\alpha^3r_0+\sum_{i=1}^3\alpha^{3-i}q_iX_i\\
    &=\frac{1}{8}+\frac{0.8}{4}+\frac{3.2}{2}+1
    =\frac{117}{40},
    \end{aligned}$$

    故 $g_3=r_3/R_3=117/140\approx0.835714$（不可遗漏 $\alpha^3 R_0$ 与 $\alpha^3 r_0$）。

2. **先验输出时序**：三次更新后的新系数为 $0.65,0.77,0.835714$，式(7-19)依次读取旧系数 $0.5,0.65,0.77$，先验残差依次为 $0.3$、$0.3$ 与 $0.23$。

3. **静音遗忘与逆矩阵发散**：后续两帧零历史下，继续遗忘使 $(R,r)$ 缩为 $(7/8,117/160)$，冻结则保持 $(7/2,117/40)$；若使用式(7-20)的 RLS 逆矩阵递推，连续零输入在 $\alpha=0.95$ 下第 $13838$ 步、$\alpha=0.5$ 下第 $1024$ 步即溢出双精度上限（验证脚本见[静音边界示例](../codes/chapters/ch07/examples/wpe_silence_boundary.py)，门控详算见 [E07-20](#e07-20)）。

<a id="e07-12"></a>

#### E07-12：整块加载后，后级协方差少了哪一项？

沿用 [E07-07](#e07-07) 的 $\mathbf A=\mathbf C=\operatorname{diag}(2,1)$、$\mathbf B=\operatorname{diag}(1,0)$、$\vec v=[1,1]^\top$，对四维联合矩阵整块施加对角加载 $\bar{\mathbf R}+\varepsilon\mathbf I_4$（$\varepsilon=1$）。推导已加载舒尔补 $\mathbf S_\varepsilon$ 与残差经验协方差 $\mathbf R_z$ 的精确差项，并比较波束权重差异。

**参考答案**：

1. **分解已加载联合问题**：第一级带加载预测矩阵 $\mathbf G_\varepsilon=(\mathbf C+\varepsilon\mathbf I_2)^{-1}\mathbf B^H=\operatorname{diag}(1/3,0)$，已加载舒尔补 $\mathbf S_\varepsilon=\mathbf A+\varepsilon\mathbf I_2-\mathbf B\mathbf G_\varepsilon=\operatorname{diag}(8/3,2)$。
2. **对比残差经验协方差 $\mathbf R_z$**：用 $\mathbf G_\varepsilon$ 滤出残差直接算同权协方差 $\mathbf R_z$，代入 $(\mathbf C+\varepsilon\mathbf I_2)\mathbf G_\varepsilon=\mathbf B^H$ 得两者精确差值：

    $$\begin{aligned}
    \mathbf R_z&=\mathbf A-\mathbf B\mathbf G_\varepsilon
      -\mathbf G_\varepsilon^H\mathbf B^H
      +\mathbf G_\varepsilon^H\mathbf C\mathbf G_\varepsilon,\\
    \mathbf S_\varepsilon&=\mathbf R_z+\varepsilon\mathbf I
      +\varepsilon\mathbf G_\varepsilon^H\mathbf G_\varepsilon.
    \end{aligned}\tag{7-32}$$

    代入本题得 $\mathbf R_z=\operatorname{diag}(14/9,1)$，需补上修正项 $\varepsilon(\mathbf I_2+\mathbf G_\varepsilon^H\mathbf G_\varepsilon)=\operatorname{diag}(10/9,1)$ 才还原 $\mathbf S_\varepsilon=\operatorname{diag}(8/3,2)$。

3. **验证权重差异**：精确 $\mathbf S_\varepsilon$ 给出空间权重 $[3/7,4/7]^\top$ 与历史权重 $[-1/7,0]^\top$（与直接解四维方程一致，目标值 $8/7$）；若后级仅加载 $\mathbf R_z+\mathbf I_2=\operatorname{diag}(23/9,2)$ 而漏掉 $\varepsilon\mathbf G_\varepsilon^H\mathbf G_\varepsilon$，权重偏离为 $[18/41,23/41]^\top$ 与 $[-6/41,0]^\top$。

<a id="e07-13"></a>

#### E07-13：拖尾减少时，持续目标还保住了吗？

构造 $2\ \mathrm{s}$、$16\ \mathrm{kHz}$ 单声道信号：目标 $s[n]$ 为幅度 $0.12$ 的 $1\ \mathrm{kHz}$ 纯音，仅在 $[0.25,1.0)\ \mathrm{s}$ 发声（首尾 $20\ \mathrm{ms}$ 平方正弦淡入淡出）。含尾声观测 $x[n]$ 由延迟 $512$ 点（$32\ \mathrm{ms}$）的一阶反馈梳状滤波器生成：

$$\begin{aligned}
d[n]&=0.65x[n-512],\\
x[n]&=s[n]+d[n],\\
s_{\mathrm{oracle}}[n]&=x[n]-d[n].
\end{aligned}\tag{7-33}$$

采用 $512$ 点周期汉宁窗、$128$ 点帧移、`center=True`（共 $251$ 帧），设 $K=1,\Delta=4$、迭代 $3$ 次、相对加载 $10^{-6}$、地板 $10^{-5}$、无平滑，同时考核尾声衰减与稳态保真度。

**参考答案**：式(7-33)第三行给出已知反馈系数 $0.65$ 的精确逆滤波对照（可在双精度浮点舍入精度内还原 $s[n]$），盲离线 WPE 则未知该先验。四条对比音频如下（播放前请调低音量）：

- [纯音目标](../codes/chapters/ch07/audio/wpe_predictable_target.wav)
- [带反馈尾声的观测](../codes/chapters/ch07/audio/wpe_predictable_reverberant.wav)
- [已知真值逆滤波输出](../codes/chapters/ch07/audio/wpe_predictable_oracle_inverse.wav)
- [盲WPE输出](../codes/chapters/ch07/audio/wpe_predictable_output.wav)

在纯音稳态区间 $[0.4,0.9)\ \mathrm{s}$（采样 $[6400,14400)$）内，同时计算幅度投影增益 $g$ 与**不做增益补偿**的相对平方误差 $\eta$：

$$\begin{aligned}
g&=\frac{\vec s^\top\vec y}{\vec s^\top\vec s},\\
\eta&=\frac{\|\vec y-\vec s\|_2^2}{\|\vec s\|_2^2}.
\end{aligned}\tag{7-34}$$

读取导出 PCM 文件的实测结果如下：

| 待评信号 | 稳态投影增益 $g$ | 未补偿相对平方误差 $\eta$ |
|---|---:|---:|
| 含反馈尾声观测 | 2.8046 | 3.2634 |
| 已知真值逆滤波 | 1.0000 | 0.0000 |
| 盲 WPE 输出 | 0.5282 | 0.2231 |

纯音停发后的 $[1.0,2.0)\ \mathrm{s}$ 尾声区间，盲 WPE 将反馈拖尾功率压低了约 $11.66\ \mathrm{dB}$；但回看稳态发声区，盲 WPE 却将目标幅度削减至 $0.5282$ 倍，损失了近一半目标。

原因在于 $1\ \mathrm{kHz}$ 纯音在 $\Delta=4$（$32\ \mathrm{ms}$）跨度内恰好走完 $32$ 个整周期，过去帧仍能精准预测当前目标（完整细节见[练习及音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)）。这再次印证了 §7.6 的谐波自抵消边界：评测去混响必须同时核查尾声衰减与有声段目标保真度。

<a id="e07-14"></a>

#### E07-14：实倒谱相同，为什么仍不能恢复相位？

设两条因果一阶实 FIR 路径为最小相位 $h_1=[1,\ 1/2]$ 与最大相位 $h_2=[1/2,\ 1]$，各补零至 $8$ 点做 DFT。证明两者的 $8$ 点对数功率实倒谱完全相同，并核对 $\Omega_{\mathrm{d}}=0,\pi/2,\pi$ 处的复数频响差异。

**参考答案**：在数字角频率 $\Omega_{\mathrm{d}}$（$\mathrm{rad}$/采样点）下，$H_1(\Omega_{\mathrm{d}})=1+\frac{1}{2}e^{-\mathrm{j}\Omega_{\mathrm{d}}}$ 与 $H_2(\Omega_{\mathrm{d}})=\frac{1}{2}+e^{-\mathrm{j}\Omega_{\mathrm{d}}}$ 的模平方 $|H(\Omega_{\mathrm{d}})|^2$ 化简后恒同为 $\frac{5}{4}+\cos\Omega_{\mathrm{d}}$。

于是在全部 $8$ 个频点 $\Omega_{\mathrm{d},k}=2\pi k/8$（$k=0,\dots,7$）上，对数功率 $L_k=\ln|H(2\pi k/8)|^2$ 逐点相等，代入 $8$ 点逆 DFT 得到的实倒谱完全相同：

$$c_r[q]=\frac{1}{8}\sum_{k=0}^{7}
L_k\,e^{\mathrm{j}\pi kq/4}.
\tag{7-35}$$

其中 $k\in\{0,\dots,7\}$ 为 DFT 频点索引，$q$ 为倒频率索引。对比三个代表性频点的复响应：

| 数字角频率 $\Omega_{\mathrm{d}}$（$\mathrm{rad}$/采样点） | $H_1(\Omega_{\mathrm{d}})$ | $H_2(\Omega_{\mathrm{d}})$ | 共同模平方 $\lvert H\rvert^2$ |
|---|---|---|---:|
| $0$ | $3/2$ | $3/2$ | $9/4$ |
| $\pi/2$ | $1-\mathrm{j}/2$ | $1/2-\mathrm{j}$ | $5/4$ |
| $\pi$ | $1/2$ | $-1/2$ | $1/4$ |

在 $\Omega_{\mathrm{d}}=\pi/2$ 处两者幅度同为 $\sqrt{5}/2$，相角却分别为 $-0.46365\ \mathrm{rad}$ 与 $-1.10715\ \mathrm{rad}$；在 $\Omega_{\mathrm{d}}=\pi$ 处极性完全相反。实倒谱在取模时抹去了零点位于单位圆内（$z=-1/2$）还是圆外（$z=-2$）的信息，无最小相位先验时无法唯一恢复复信道相位（[Oppenheim 等，1968](https://dsp-group.mit.edu/wp-content/uploads/2024/11/nonnlinearfiltering_1968.pdf)）。

<a id="e07-15"></a>

#### E07-15：原设计满秩，为什么正规方程回退也救不回来？

给定两行等权（$w_n=1$）实数回归矩阵与目标向量，取微扰元 $\eta=10^{-9}$、零对角加载，按 §7.3 构造行 $\sqrt{w_n}\vec q_n^H$ 与目标 $\sqrt{w_n}X_n^*$：

$$\mathbf A=\begin{bmatrix}1&1\\0&\eta\end{bmatrix},\qquad
\vec b=\begin{bmatrix}0\\-\eta\end{bmatrix}.$$

在 IEEE 754 双精度运算下，对比正规方程路径 `normal` 与直接设计矩阵路径 `design_lstsq` 的求解结果。

**参考答案**：因 $\det\mathbf A=\eta\ne 0$，原设计矩阵满秩，唯一精确解为 $\vec g=[1,-1]^\top$，残差为零，二范数条件数约为 $2/\eta=2\times 10^9$。

在无限精度下构造正规方程得：

$$\mathbf A^\top\mathbf A=\begin{bmatrix}
1&1\\
1&1+10^{-18}
\end{bmatrix},\qquad
\mathbf A^\top\vec b=\begin{bmatrix}
0\\
-10^{-18}
\end{bmatrix}.$$

但双精度在 $1.0$ 附近的机器精度约为 $2.22\times 10^{-16}\gg 10^{-18}$，右下角的 $1+10^{-18}$ 存入内存即舍入为 $1.0$，令 $\mathbf A^\top\mathbf A$ 坍缩成秩 $1$ 矩阵。对比 `solve_prediction_design()` 两条路径：

| 求解器路径 | 实际分解与诊断的矩阵 | 双精度数值秩 | 二范数条件数 | 求得系数 |
|---|---|---:|---:|---|
| `normal` | 舍入后的 $\mathbf A^\top\mathbf A$ | $1$ | $\infty$ | $-2.5\times 10^{-19}$ $\cdot[1,1]^\top$ |
| `design_lstsq` | 原始设计矩阵 $\mathbf A$ | $2$ | $\approx 2\times 10^9$ | $[1,\ -1]^\top$ |

一旦平方把 $10^{-9}$ 压成 $10^{-18}$ 并被机器精度吞没，即使 `normal` 路径回退求伪逆也再找不回差模方向 $[1,-1]^\top$；而直接对 $\mathbf A$ 作 QR/SVD 分解的 `design_lstsq` 完好保留 $10^{-9}$ 信息并还原真解（求解核见[第 7 章离线 WPE 核心实现](../codes/chapters/ch07/core/dereverberation.py)）。

<a id="e07-16"></a>

#### E07-16：MINT 近似公共零点噪声放大与受限正则逆的权衡

单声源经两条已知稀疏 FIR 路径 $h_1[n]=\delta[n]+a\delta[n-L]$、$h_2[n]=\delta[n]+b\delta[n-L]$（$L>0$ 为公共反射延迟采样数）到达两支麦克风，各麦在路径之后叠加独立、方差均为 $\sigma^2$ 的底噪。限制零阶实权重满足直达无失真约束 $u_1+u_2=1$：

1. 对无正则化的精确逆（要求残留反射 $au_1+bu_2=0$），对比零点分离良好（$a=0.5,b=-0.5$）、近似公共零点（$a=0.5,b=0.49$）与精确公共零点（$a=b=0.5$）下的噪声方差放大倍数 $\|\vec u\|_2^2$ 与路径扰动敏感度；
2. 对 $a=0.5,b=0.49$ 引入正则化权重 $\varepsilon_{\mathrm{MINT}}\ge 0$ 最小化反射—噪声权衡目标，求闭式解并证明 $\varepsilon_{\mathrm{MINT}}=\sigma^2/P_s$ 时与总体均方误差（MSE）精确等价。

**参考答案**：

1. **精确逆（$\varepsilon_{\mathrm{MINT}}=0$）与近似公共零点放大**：联立 $u_1+u_2=1$ 与 $au_1+bu_2=0$，当 $a\ne b$ 时唯一解为 $u_1=-b/(a-b),\;u_2=a/(a-b)$，输出后路径底噪方差为 $(u_1^2+u_2^2)\sigma^2$：

    - **分离良好（$a=0.5,b=-0.5$）**：$u_1=u_2=1/2$，底噪方差降至 $0.5\sigma^2$（比单麦低 $3\ \mathrm{dB}$）；
    - **近似公共零点（$a=0.5,b=0.49$）**：$u_1=-49,u_2=50$，底噪方差增至 $4901\sigma^2$（约 $+36.9\ \mathrm{dB}$），且第 $1$ 路系数偏移 $0.001$ 会将残留反射放大 $49$ 倍至 $-0.049$；当 $a=b=0.5$ 时方程无解（该放大针对后路径独立传感器底噪，声源处共模噪声不被额外放大）。

2. **受限正则逆与总体均方误差对齐**：令 $u_1=t,u_2=1-t$，残余反射抽头为 $r(t)=b+dt$（$d=a-b=0.01$），噪声放大倍数为 $V(t)=t^2+(1-t)^2$。引入无量纲惩罚系数 $\varepsilon_{\mathrm{MINT}}\ge 0$（与 WPE 语音方差 $\lambda$ 明确区分），当 $d^2+2\varepsilon_{\mathrm{MINT}}>0$ 时对严格凸目标求导得唯一极小解：

    $$\begin{aligned}
    J(t)&=(b+dt)^2+\varepsilon_{\mathrm{MINT}} V(t),\\
    \frac{J'(t)}{2}&=db+(d^2+2\varepsilon_{\mathrm{MINT}})t-\varepsilon_{\mathrm{MINT}},\\
    t_\star&=\frac{\varepsilon_{\mathrm{MINT}}-db}{d^2+2\varepsilon_{\mathrm{MINT}}}.
    \end{aligned}\tag{7-36}$$

    代入 $\varepsilon_{\mathrm{MINT}}=0,10^{-4},10^{-2}$，例如 $\varepsilon_{\mathrm{MINT}}=10^{-4}$ 时得 $t_\star=-16,r=0.33$：

    | 正则系数 $\varepsilon_{\mathrm{MINT}}$ | 最优权重 $(u_1,u_2)$ | 残留反射系数 $r$ | 传感器噪声放大倍数 $\lVert\vec u\rVert_2^2$ |
    |---|---:|---:|---:|
    | $0$（精确 MINT 逆） | $(-49,\ 50)$ | $0$ | $4901$ |
    | $10^{-4}$（匹配信噪比） | $(-16,\ 17)$ | $0.33$ | $545$ |
    | $10^{-2}$（强权重惩罚） | $(17/67,\ 50/67)$ | $33/67\approx 0.4925$ | $2789/4489\approx 0.6213$ |

    设延迟源 $s[n-L]$ 均方功率为 $P_s>0$，独立后路径底噪方差为 $\sigma^2$。由 $u_1+u_2=1$，瞬时误差为 $rs[n-L]+u_1\nu_1[n]+u_2\nu_2[n]$，取总体均方期望 $\mathcal E$ 得：

    $$\begin{aligned}
    \mathcal E&=r^2P_s+\sigma^2\|\vec u\|_2^2,\\
    \varepsilon_{\mathrm{MINT}}&=\sigma^2/P_s,\\
    \mathcal E/P_s&=r^2+\varepsilon_{\mathrm{MINT}}\|\vec u\|_2^2.
    \end{aligned}\tag{7-37}$$

    取 $\varepsilon_{\mathrm{MINT}}=\sigma^2/P_s$ 时，式(7-36)最小化的正是真实总体 MSE。在 $P_s=0.005,\;\sigma^2=5\times 10^{-7}$（$\varepsilon_{\mathrm{MINT}}=10^{-4}$）下，精确逆总 MSE 为 $0.0024505$，而正则逆将反射项 $0.0005445$ 与噪声项 $0.0002725$ 折中至 $0.0008170$，总误差削减三分之二。完整反射—噪声权衡曲线与量化音频误差对比参见正文 [§7.6 图 54](#sec-7-6)。

<a id="e07-17"></a>

#### E07-17：精确逆与受限正则逆的六个PCM文件

将 [E07-16](#e07-16) 的双麦模型落到可听的 $16\ \mathrm{kHz}$ 合成音频：干净源 $s[n]$ 长 $32000$ 点（$2.0\ \mathrm{s}$），由四个零初相余弦音（$200,500,900,1200\ \mathrm{Hz}$，幅度各 $0.05$）叠加而成，首尾 $320$ 点加平方正弦淡入淡出，末尾补 $512$ 点零以容纳完整反射尾（总长 $32512$ 点）。两麦反射位于延迟 $512$ 点处（$a=0.5$，$b=-0.5$ 或 $0.49$），路径后叠加独立等概取 $\pm\sqrt{5\times 10^{-7}}$ 的双极性拉德马赫底噪：

$$\begin{aligned}
x_1[n]&=s[n]+0.5s[n-512]+\nu_1[n],\\
x_2[n]&=s[n]+b s[n-512]+\nu_2[n],\\
y[n]&=u_1x_1[n]+u_2x_2[n],\\
u_1+u_2&=1.
\end{aligned}\tag{7-38}$$

在稳态窗口 $[2400,29600)$（$27200$ 点，不做增益或时移拟合）上对比总体理论 MSE、有限样本浮点 MSE 与实际读回的 16 位量化音频（PCM）MSE。

**参考答案**：六条 WAV 统一以增益 $1$ 导出，其中两路阵列观测为双声道，其余四条为单声道（播放前请先调低音量）：

- [源参考](../codes/chapters/ch07/mint_audio/mint_reference.wav)
- [反射系数差为1的双麦观测](../codes/chapters/ch07/mint_audio/mint_well_array.wav)
- [反射系数差为0.01的双麦观测](../codes/chapters/ch07/mint_audio/mint_near_array.wav)
- [差为1的精确逆输出](../codes/chapters/ch07/mint_audio/mint_well_exact.wav)
- [差为0.01的精确逆输出](../codes/chapters/ch07/mint_audio/mint_near_exact.wav)
- [差为0.01的受限正则输出](../codes/chapters/ch07/mint_audio/mint_near_regularized.wav)

重读正式发布的 16 位量化音频（PCM）样本后（数值记录见[音频清单](../codes/chapters/ch07/mint_audio/MANIFEST.json)），三组配置的误差如下：

| 已知路径滤波配置 | 总体理论 MSE | 有限样本浮点 MSE | 实际读回 PCM MSE | 相对平方误差（NMSE） |
|---|---:|---:|---:|---:|
| $b=-0.5$，精确逆 $(0.5,0.5)$ | $2.5000\times10^{-7}$ | $2.4849\times10^{-7}$ | $2.4732\times10^{-7}$ | $0.000049$ |
| $b=0.49$，精确逆 $(-49,50)$ | $0.0024505$ | $0.0024653$ | $0.0024653$ | $0.493080$ |
| $b=0.49$，正则逆 $\varepsilon_{\mathrm{MINT}}=10^{-4}$ | $0.0008170$ | $0.0008199$ | $0.0008199$ | $0.163986$ |

试听对照能直接感受到差异：在 $|a-b|=0.01$ 时，`mint_near_exact.wav` 虽消除了回声，但被放大 $4901$ 倍的底噪几乎淹没乐音；`mint_near_regularized.wav` 留有轻微回声，底噪则明显回落。有限样本浮点 MSE（$0.0008199$）与总体理论值（$0.0008170$）的微小差异源于有限长样本交叉均值不为零（实现见[MINT 教学实现](../codes/chapters/ch07/core/mint_teaching.py)，核验命令见 §7.7）。

<a id="e07-18"></a>

#### E07-18：0.6 s的T60如何换成8 ms的功率衰减？

固定混响时间 $T_{60}=0.6\ \mathrm{s}$、采样率 $f_s=16000\ \mathrm{Hz}$、帧移 $128$ 点，初始归一化晚期谱方差取 $1$，计算声源停止后的单帧及第 $10,25,75$ 帧自由指数功率衰减与幅度衰减。

**参考答案**：

1. **统一时间单位**：单帧帧移 $H=128/16000=0.008\ \mathrm{s}$。由式(7-27)，每帧电平变化为 $-60\times 0.008/0.6=-0.8\ \mathrm{dB}$；
2. **区分功率与幅度因子**：单帧功率衰减比为 $\rho=10^{-0.08}\approx0.8317637711$，单帧幅度衰减比为 $\sqrt{\rho}=10^{-0.04}\approx0.9120108394$；
3. **跨多帧累积对比**：推进 $j$ 帧后，功率比为 $\rho^j$、幅度比为 $\rho^{j/2}$、电平变化为 $-0.8j\ \mathrm{dB}$：

| 推进帧数 $j$ | 经过物理时间（$\mathrm{s}$） | 晚期功率比 $\rho^j$ | 幅度包络比 $\rho^{j/2}$ | 电平变化（$\mathrm{dB}$） |
|---:|---:|---:|---:|---:|
| $10$ | $0.080$ | $0.1584893192$ | $0.3981071706$ | $-8$ |
| $25$ | $0.200$ | $0.01$ | $0.1$ | $-20$ |
| $75$ | $0.600$ | $10^{-6}$ | $10^{-3}$ | $-60$ |

到第 $75$ 帧（恰满 $0.6\ \mathrm{s}$）时，功率降为 $10^{-6}$、幅度降为 $10^{-3}$；若误将幅度因子 $0.9120$ 代入功率递推，$75$ 帧后“功率”仅降到 $10^{-3}$（$-30\ \mathrm{dB}$），衰减斜率慢了一半。

<a id="e07-19"></a>

#### E07-19：分布式传播时差下的源时刻对齐与六个 PCM 波形对照

本题分两步剖析分布式阵列中“接收时钟同步 $\ne$ 源时刻对齐”的机理：

1. **离散帧索引手算**：沿用 §7.6 式(7-23)，设脉冲源仅在 $s[0]=s[4]=1$ 非零，远场参考麦 $d_{\mathrm{ref}}=3$、近讲辅助麦 $d_m=0$、期望源间隔 $\Delta_0=3$。在有效帧 $t=6,7,8,9$ 上对比统一延迟 $\Delta_m=3$ 与修正延迟 $\Delta_m=6$ 的单抽头拟合残差；
2. **连续脉冲串波形核验**：构造 $16\ \mathrm{kHz}$ 脉冲串，周期 $1536$ 点（$96\ \mathrm{ms}$），每周期在 $[0,128)$ 与 $[512,640)$ 放置 $500\ \mathrm{Hz}$ 平方正弦包络脉冲，共 $21$ 周期；参考远麦晚到 $384$ 点（$24\ \mathrm{ms}$）。对比统一历史 $q_{\mathrm c}[n]=x_m[n-384]$ 与修正历史 $q_{\mathrm a}[n]=x_m[n-768]$ 的实测误差。

**参考答案**：

**第一部分（离散帧索引与单参数拟合）**：固定单位权重与零加载，求解单参数系数 $g$ 与残差 $e_t$：

$$\begin{aligned}
R&=\sum_{t=6}^{9}q_t^2,&
r&=\sum_{t=6}^{9}q_ty_t,\\
g&=r/R\quad(R>0),&
e_t&=y_t-gq_t.
\end{aligned}\tag{7-39}$$

逐帧列出参考当前目标 $y_t=s[t-3]$ 与两种辅助历史回归量：

| 接收帧 $t$ | 参考源时刻 $t-3$ | 参考当前目标 $y_t$ | 统一延迟历史 $s[t-3]$ | 修正延迟历史 $s[t-6]$ |
|---:|---:|---:|---:|---:|
| $6$ | $3$ | $0$ | $0$ | $1$ |
| $7$ | $4$ | $1$ | $1$ | $0$ |
| $8$ | $5$ | $0$ | $0$ | $0$ |
| $9$ | $6$ | $0$ | $0$ | $0$ |

- **统一延迟（$\Delta_m=3$）**：真实源间隔 $b_m=0$，辅助历史 $\vec q=[0,1,0,0]^\top$ 与目标 $\vec y$ 重合，代入式(7-39)得 $R=1,r=1,g=1$，四帧残差全归零，直达声被完全抹除；
- **修正延迟（$\Delta_m=6$）**：恢复 $b_m=3$，历史移至 $\vec q=[1,0,0,0]^\top$，算得 $R=1,r=0,g=0$，完好保留目标 $[0,1,0,0]^\top$（若目标改为周期等于保护间隔的纯音仍会发生自抵消；代码见[分布式延迟教学实现](../codes/chapters/ch07/core/prediction_delays.py)）。

**第二部分（六个 PCM 波形对照）**：单脉冲长 $128$ 点（$8\ \mathrm{ms}$，$0\le j<128$）定义为

$$\begin{aligned}
p[j]&=0.1\cos(\pi j/16)\,e[j],\\
e[j]&=\sin^2(\pi j/127).
\end{aligned}\tag{7-40}$$

六条文件补齐尾部至 $33024$ 点（$2.064\ \mathrm{s}$），以共同增益 $1$ 导出（`delay_array.wav` 为双声道，其余五个为单声道；播放前请调低音量）：

- [接收时轴上的参考目标](../codes/chapters/ch07/delay_audio/delay_reference.wav)
- [双通道观测：参考在前、辅助在后](../codes/chapters/ch07/delay_audio/delay_array.wav)
- [统一延迟的辅助历史](../codes/chapters/ch07/delay_audio/delay_common_history.wav)
- [修正延迟的辅助历史](../codes/chapters/ch07/delay_audio/delay_aligned_history.wav)
- [统一延迟的一参数拟合残差](../codes/chapters/ch07/delay_audio/delay_common_residual.wav)
- [修正延迟的一参数拟合残差](../codes/chapters/ch07/delay_audio/delay_aligned_residual.wav)

在稳态窗口 $[1536,30720)$（$19$ 个完整周期、共 $29184$ 点）上按式(7-39)拟合单标量 $g$：单脉冲浮点能量约 $0.238123$，$38$ 个脉冲总能量约 $9.048674$（PCM 参考均方功率约 $3.1004\times 10^{-4}$）。统一延迟下 $q_{\mathrm c}$ 与 $x_{\mathrm{ref}}$ 重合得 $g=1$、残差归零；修正延迟下脉冲支撑错开得 $g=0$、完好保留目标（完整记录见[延迟音频清单](../codes/chapters/ch07/delay_audio/MANIFEST.json)）：

| 实际 PCM 残差文件 | 拟合系数 $g$ | 实际 PCM 输出均方功率 | 实际 PCM 相对平方误差（NMSE） |
|---|---:|---:|---:|
| 统一延迟（`delay_common_residual`） | $1$ | $0$ | $1$ |
| 修正延迟（`delay_aligned_residual`） | $0$ | $3.1004\times 10^{-4}$ | $0$ |

三联图源时刻对齐、接收波形与目标误消对比参见正文 [§7.8 图 70](#sec-7-8)（只读核验命令见 §7.7 提示框）。

<a id="e07-20"></a>

#### E07-20：长静音下在线 RLS-WPE 逆协方差指数爆炸、首字爆音与凸对角回拉门控

沿用 §7.4 式(7-20)与式(7-21)的记号 $\mathbf\Psi_n=\mathbf R_n^{-1}$，设初值 $\mathbf\Psi_0=\mathbf I_2$、$\vec g_0=[0.5,0]^\top$、$\alpha=0.99$（代码见[第 7 章实验脚本](../codes/chapters/ch07/chapter07_experiments.py)）。

本题直接给定递推器的历史向量，以检查状态恢复时的数值敏感性。若从完全静音的单路波形按正保护延迟构造历史，首个复声帧的历史向量应为零；这里另外指定一个微弱非零历史作为扰动。

在 $8\ \mathrm{ms}$ 帧移下连续输入 $1000$ 帧（$8\ \mathrm{s}$）零静音后，第 $1001$ 帧说话人开口，取 $X_{1001}=1,\;\lambda_{1001}=1,\;\vec q_{1001}=[0.01,0]^\top$；对第 $1002$ 帧另行给定输入 $X_{1002}=1,\;\vec q_{1002}=[1,0]^\top$。手算对比无门控与凸对角回拉门控下的首字残差，并核验 $\mathbf\Psi_0=\operatorname{diag}(4,2)$ 两步收缩轨迹。

**参考答案**：

1. **无门控静音与指定非零历史下的过冲**：每帧除以 $\alpha=0.99$ 使第 $1000$ 帧末逆矩阵膨胀为：

    $$\mathbf\Psi_{1000}=0.99^{-1000}\mathbf I_2
    \approx 23\,163.565104\,\mathbf I_2.$$

    第 $1001$ 帧先验残差尚正常（$E_{1001}^{\mathrm{prior}}=0.995$），但式(7-20)卡尔曼增益第 $1$ 分量飙升至 $k_1=231.635651/(0.99+2.316357)\approx 70.0576754$，令抽头一步跳到 $g_1\approx 70.2073870$。对第 $1002$ 帧指定的历史向量，$E_{1002}^{\mathrm{prior}}=1-g_1\approx -69.2073870$，产生 $+36.80\ \mathrm{dB}$ 的首字过冲爆音。

2. **式(7-21)能量门控与凸对角回拉**：

    - **各向异性两步收缩**：取 $\mathbf\Psi_0=\operatorname{diag}(4,2)$、$\delta=0.5$（目标逆 $2\mathbf I_2$）、$\beta=0.25$，两帧静音后收缩为 $\mathbf\Psi_1=\operatorname{diag}(7/2,2)$ 与 $\mathbf\Psi_2=\operatorname{diag}(25/8,2)$，保持正定并单调靠拢 $2$；
    - **$1000$ 帧门控对比**：回到 $\mathbf\Psi_0=\mathbf I_2$，取 $\delta=1,\;\beta=0.05,\;\tau_e=10^{-4}$。静音期间 $\mathbf\Psi_{1000}=\mathbf I_2$ 与 $\vec g_{1000}=[0.5,0]^\top$ 保持不动；第 $1001$ 帧恢复递推得精确分数：

        $$\begin{aligned}
        k_1&=\frac{0.01}{0.99+0.0001}
          =\frac{100}{9901}\approx 0.0101000,\\
        g_1&=\frac{1}{2}+\frac{100}{9901}\times\frac{199}{200}
          =\frac{5050}{9901}\approx 0.5100495,\\
        E_{1002}^{\mathrm{prior}}
        &=1-\frac{5050}{9901}
          =\frac{4851}{9901}\approx 0.4899505,
        \end{aligned}$$

        彻底消除了首字过冲（工程上常把 $\tau_e$ 设在本底热噪声上方 $6$～$10\ \mathrm{dB}$）。

<a id="e07-21"></a>

#### E07-21：AEC 与 WPE 线性级联可辨识性、前置 NLP 破坏反例与分频带阶数 K(f) 预算

本题分两部分（代码见[第 7 章实验脚本](../codes/chapters/ch07/chapter07_experiments.py)的 `E07-21`）：

1. **六帧三种级联次序对比**：单频点、单通道、$\Delta=2,K=2$、$\lambda_t\equiv 1$、零加载，有效帧 $\mathcal V=\{3,4,5\}$。近端早期语音 $S_{0:5}=[1,1,0,0,0,0]$ 经真实抽头 $\vec g_{\mathrm{true}}=[1/2,1/4]^\top$ 生成 $Z_{0:5}=[1,1,1/2,3/4,1/2,1/2]$；远端播放 $U_{0:5}=[0,0,2,0,0,0]$ 经 $h_{\mathrm{aec}}=[1,1/2]$ 产生回声 $Y_{0:5}=[0,0,2,1,0,0]$，混合为 $D_{0:5}=[1,1,5/2,7/4,1/2,1/2]$。对比“线性 AEC → WPE”、“线性 AEC → NLP（$\gamma_2=0$）→ WPE”与“WPE → 线性 AEC”三种顺序的抽头与尾音残差；
2. **分频带阶数 $K(f)$ 预算**：取 $M=8$ 麦、$F=257$ 频点、`complex128`（$B_c=16\ \mathrm{B}$），对比统一 $K=12$ 与三频带阶梯阶数（低频 $65$ 点 $12$、中频 $64$ 点 $8$、高频 $128$ 点 $4$）的内存与 $O(D^3)$ 节省比例。

**参考答案**：

**第一部分（三种级联次序精确分数对比）**：记前置掩码 $\gamma_t\in[0,1]$ 与非交换缺陷项 $\Delta_{\mathrm{nlp}}[t]$ 为：

$$\begin{aligned}
\widetilde Z_t&=\gamma_t(D_t-\hat Y_t),\\
\Delta_{\mathrm{nlp}}[t]
&=\gamma_t\sum_{k=\Delta}^{\Delta+K-1}G_k^*Z_{t-k}
  -\sum_{k=\Delta}^{\Delta+K-1}
   G_k^*\bigl(\gamma_{t-k}Z_{t-k}\bigr).
\end{aligned}\tag{7-41}$$

1. **标准顺序（线性 AEC → WPE）**：理想线性 AEC 还原 $Z_t$，正规方程为

    $$\mathbf R_{\mathrm{lin}}=\begin{bmatrix}
    29/16&15/8\\
    15/8&9/4
    \end{bmatrix},\qquad
    \vec r_{\mathrm{lin}}=\begin{bmatrix}
    11/8\\
    3/2
    \end{bmatrix},$$

    行列式 $9/16>0$，精确恢复 $\hat{\vec g}_{\mathrm{lin}}=[1/2,1/4]^\top$，尾音残差为 $[0,0,0]^\top$。

2. **错误前置 NLP（线性 AEC → NLP → WPE）**：掩码 $\gamma_{0:5}=[1,1,0,1,1,1]$ 引入非交换缺陷 $\Delta_{\mathrm{nlp}}[4]=1/4$、$\Delta_{\mathrm{nlp}}[5]=1/8$，正规方程畸变为

    $$\mathbf R_{\mathrm{nlp}}=\begin{bmatrix}
    25/16&1\\
    1&2
    \end{bmatrix},\qquad
    \vec r_{\mathrm{nlp}}=\begin{bmatrix}
    9/8\\
    5/4
    \end{bmatrix},$$

    解得失真抽头 $\hat{\vec g}_{\mathrm{nlp}}=[8/17,53/136]^\top$，尾音残差为 $[-15/136,15/136,20/136]^\top$（平方和 $25/544\approx 0.045956$）。

3. **颠倒顺序（WPE → 线性 AEC）**：未消除回声 $D_{0:5}$ 直接灌入 WPE：

    $$\mathbf R_{\mathrm{rev}}=\begin{bmatrix}
    165/16&63/8\\
    63/8&33/4
    \end{bmatrix},\qquad
    \vec r_{\mathrm{rev}}=\begin{bmatrix}
    31/8\\
    7/2
    \end{bmatrix},$$

    解得跑偏抽头 $\hat{\vec g}_{\mathrm{rev}}=[47/246,119/492]^\top$，尾音残差升至 $[54/41,-9/41,-18/41]^\top$（平方和 $81/41\approx 1.975610$），同时破坏后级回声路径模型。

**第二部分（分频带阶数 $K(f)$ 预算）**：记 $D(f)=MK(f)$，全频带自相关内存 $M_{\mathrm{corr}}$ 与 $O(D^3)$ 分解代理 $C_{\mathrm{chol}}$ 为：

$$\begin{aligned}
M_{\mathrm{corr}}&=B_c\sum_{f=0}^{F-1}D(f)^2,\\
C_{\mathrm{chol}}&=\sum_{f=0}^{F-1}D(f)^3.
\end{aligned}\tag{7-42}$$

- **全频带常数 $K=12$**（$D=96$）：总内存 $37\,896\,192\ \mathrm{B}$（精确 $36.140625\ \mathrm{MiB}$），分解代理 $227\,377\,152$；
- **三频带阶梯阶数**（$65$ 低频 $D=96$、$64$ 中频 $D=64$、$128$ 高频 $D=32$）：总内存降至 $15\,876\,096\ \mathrm{B}$（精确 $15.140625\ \mathrm{MiB}$，省 $58.11\%$），分解代理降至 $78\,479\,360$（省 $65.48\%$）。

---

> 📄 本篇信息：配图 8 张 ｜ [回首页](00_overview.md)
