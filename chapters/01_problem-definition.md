🌐 **简体中文** ｜ [English](../chapters_en/01_problem-definition.md)

> 第 1 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 0 章](00_math-foundations.md) ｜ 下一篇：[第 2 章](02_basics-signal-model.md) · 数学预备：[第 0 章关卡 1A](00_math-foundations.md#sec-0-1)

---

## 1. 从一个生活场景出发：问题定义

> **章首导航**
> - **按基础直跳**：**零基础读者**可先花 30 秒听完下方真实物理录音 G01，再按序通读 §1.1～§1.2（标 `[★★ 进阶选读]` 的 §1.1.7 首遍可跳过）；**语音或 DSP 邻域工程师**可直跳 [§1.1.4](#sec-1-1-4)（多麦增益边界与实录微玩具）、[§1.1.6](#sec-1-1-6)（MEMS 声-电-数完整链路与电平预算）与 [§1.2.1](#sec-1-2-1)（Kuhn 刚性球头绕射与 HRTF 分解）。
> - **三档参考耗时**：速览 **20 分钟**（听 G01/G02 真实听诊台 + 抓核心图谱与场景表）｜ 精读 **55 分钟**（手算全部算例与式(1-1)～式(1-14)）｜ 动手 **85 分钟**（跑通 Toy 01 真实录音模式与习题 `E01-01`～`E01-09`）。
> - **跨章接力棒**：在[入门前哨](00a_quickstart.md)完成两麦直觉体验与[第 0 章关卡 1A](00_math-foundations.md#sec-0-1)分贝预备后，本章从真实远场录音出发，依次打通「远场问题 → 多麦增益物理边界 → MEMS 硅麦硬件链路 → 人类双耳声学物理 → 多场景工程指标路由」；下一站[第 2 章](02_basics-signal-model.md)将把传播时延正式写成频域导向矢量与 STFT 信号模型。

### 开篇 30 秒实听：从真实物理录音听懂“为什么要对齐”

在看任何公式之前，先戴上耳机并调低音量，按顺序对比下面三段 16 kHz **真实物理多麦现场直录**样本（**真实音频听诊室 v3 · G01**，A 层物理实录）。本组数据直接取自 [LOCATA Challenge](https://doi.org/10.5281/zenodo.3630471) Task 1 单静态声源在真实混响房间中由 DICIT 阵列录得的 4 个物理通道，时长 `3.23 s`，三段共用同一导出增益 `22.39`，数据来源与许可（`ODC-By-1.0`）见[真实音频听诊室 v3 数据说明](../assets/real_audio_clinic_v3/NOTICE.txt)：

| 真实物理录音试听（G01 · A 层实录 · 同组共增益） | 2～6 kHz 相对单麦 | SRMR 清晰度 | 电平 RMS | 直观听感与物理对照 |
|---|---:|---:|---:|---|
| 1. [单麦原始物理直录（DICIT 参考麦）](../assets/real_audio_clinic_v3/audio/g01_single_mic.wav) | `0.00 dB`（基准） | `13.85 dB` | `-15.77 dBFS` | 真实房间单麦直录，清晰可闻房间混响与环境底噪 |
| 2. [未对齐 4 麦直接相加（高频梳状发闷）](../assets/real_audio_clinic_v3/audio/g01_unaligned_4mic.wav) | **`-3.69 dB`** | `13.95 dB` | `-17.87 dBFS` | 不补偿斜入射到达时差直接平均，2～6 kHz 齿音相消发闷 |
| 3. [盲 GCC-PHAT 对齐 4 麦相加（真实房间增益）](../assets/real_audio_clinic_v3/audio/g01_aligned_4mic.wav) | **`-1.20 dB`** | `13.80 dB` | `-17.56 dBFS` | 仅凭观测波形盲估时延 `[0.00, 13.19, 26.86, 32.92]` 样本并经 31 抽头 Sinc 对齐，高频相对未对齐净拉回 **`+2.49 dB`** |

对照下方三张由同一组真实录音直接绘制的同步波形与语谱图，可以一眼看清 2～6 kHz 齿音带在“未对齐塌陷”与“盲对齐恢复”之间的能量落差：

![G01 单麦原始物理直录波形与语谱图](../assets/real_audio_clinic_v3/plots/g01_single_mic.webp)

![G01 未对齐 4 麦直接相加波形与语谱图](../assets/real_audio_clinic_v3/plots/g01_unaligned_4mic.webp)

![G01 盲 GCC-PHAT 对齐 4 麦相加波形与语谱图](../assets/real_audio_clinic_v3/plots/g01_aligned_4mic.webp)

请特别留意第 3 段的两个真实物理事实，不要被纯白噪声仿真的“$+6\ \mathrm{dB}$ 神话”误导：第一，不对齐时斜入射直达声在 4 个物理通道之间错开了 `13.19`、`26.86`、`32.92` 个采样点，直接相加形成梳状滤波，把 `2～6 kHz` 高频硬生生压低了 `-3.69 dB`；第二，仅靠观测波形做盲 GCC-PHAT 时延估计并经 31 抽头加窗 Sinc 对齐后，`2～6 kHz` 高频立即回升至 `-1.20 dB`（相对未对齐拉回 `+2.49 dB`）。之所以对齐后仍比单麦略低 `-1.20 dB` 而非理想 `0.00 dB`，恰恰因为真实房间里的多径墙壁反射与散射场并不沿直达声方向同相到达，对齐直达声的同时也削弱了部分非同向高频反射能量。这正是物理真录与自由场理想仿真的分水岭。

> **受控数值复算对照（旧版模拟 G01）**：若希望把上述真实房间现象与自由场几何延迟平移的理论上限并排比对，可试听单麦干声经几何时延平移叠加环境噪声构造的对照组——[单麦对照](../assets/real_audio_clinic/audio/g01_single_mic.wav)、[未对齐对照](../assets/real_audio_clinic/audio/g01_unaligned_4mic.wav)与[精确对齐对照](../assets/real_audio_clinic/audio/g01_aligned_4mic.wav)（数据口径见[对照组说明](../assets/real_audio_clinic/NOTICE.txt)）。该对照组用于隔离纯几何时延下的高频衰减规律，不代表真实多麦房间直录。

<a name="sec-1-1"></a>

### 1.1 任务定义与理想阵列收益

<a name="sec-1-1-1"></a>

#### 1.1.1 客厅里的远距离语音问题与全书前端路线

想象你坐在客厅沙发上，对 3 米外的智能音箱说“今天天气怎么样”。近讲通话时嘴唇离手机麦克风只有几厘米，直达语音远强于周围杂音；拉开到 3 米后，直达声按距离反比大幅衰减，音箱必须同时面对五类性质不同的声学干扰：

1. **环境背景噪声**：空调风声、窗外车流或冰箱嗡鸣，从四面八方持续进入麦克风。
2. **房间混响**：每个音节经墙面、地板和天花板反复反射后分批到达，长尾音叠在后续音节上使咬字变糊。
3. **旁向干扰说话人**：家人交谈或电视新闻播报。它们同样具备自然语音的谐波与共振峰，仅靠“检测有没有人声”无法分辨谁是唤醒者。
4. **麦克风自噪声**：传感器振膜热运动与前置电路产生的电子底噪。即便放进消声室依然存在，若算法用大幅值正负权重相减，还会把这层底噪显著放大。
5. **设备自身播放回声**：音箱播歌时扬声器声音灌入自身麦克风，强度常比远方人声高十几到几十分贝；但音箱内部握有即将播放的数字参考信号。

下图把这五类干扰与全书后续章节的前端任务放进同一张客厅平面图（窄屏设备可点击[查看图 90 原图](../figures/fig90_cocktail_party_tasks.png)）：

![图90：客厅远场语音交互场景与五大前端处理任务](../figures/fig90_cocktail_party_tasks.png)

顺着图 90 的编号框就能对上全书路线：锁定目标直达声来向与轨迹，对应框 ① **声源定位与追踪（第 4、9 章）**；定向拾取目标并压制旁侧干扰，对应框 ② **波束形成（第 5 章）**与框 ④ **语音分离（第 8 章）**；削弱晚期混响拖尾，对应框 ③ **去混响 WPE（第 7 章）**；抵消本机回放泄漏，对应框 ⑤ **回声消除 AEC（第 6 章）**。传感器自噪声、产线标定与端侧同步失配则贯穿第 3、10、11 章。

单只麦克风只能记录空间中一个点的声压变化，把四面八方的声音叠成一条一维波形。受人类双耳启发，机器改用**一组同步采样的麦克风**在空间不同位置同时观测：同一声源到达各阵元的传播时间、幅度衰减和散射响应都会随方向规律变化（3 米处球面波能否近似为平面波，见[第 2 章 §2.2](02_basics-signal-model.md#sec-2-2)）。

这里特意强调**同步采样**，是因为空间时差极其细微。室温声速约 $343\ \mathrm{m/s}$，声波走过 $2.14\ \mathrm{cm}$ 只需 $62.5\ \mu\mathrm{s}$，恰好等于 $16\ \mathrm{kHz}$ 采样率下的 1 个采样点间隔。只有所有麦克风共享同一采样时钟、相同下标对应同一物理时刻，通道错位才真实反映路程差；未校准的时钟漂移或缓冲错位会直接污染方向估计，甚至在相加时抵消高频语音（见练习 [E01-05](#e01-05)）。

<a name="sec-1-1-2"></a>

#### 1.1.2 空间处理的三项任务与物理局限

拿到同步多通道录音后，围绕“空间方向”通常分工完成三项任务：

| 任务 | 生活类比 | 输入 → 输出 | 核心评价焦点 |
|---|---|---|---|
| **声源定位** | 闭眼听是谁在哪个方位喊你 | 多路音频 → 候选方向角（或空间坐标） | 角度误差；空间谱峰高只反映相位吻合度，并非真实概率 |
| **波束形成** | 把听觉注意力对准目标说话人 | 多路音频 + 目标角 → 单路（或双耳）增强音频 | 目标保真度与旁向噪声压制量 |
| **声源追踪** | 边听边转头跟随走动的人 | 逐帧方向观测 → 连续平滑轨迹与速度 | 漏跟率、轨迹平滑度与多人身份切换 |

实际系统中，定位与追踪常为波束形成提供实时指向角，但三者验收必须分开考核：波束输出声音更响，并不说明定位找得更准。

单纯依靠空间方向选择也有明确物理边界。若目标说话人与电视恰好排在相对阵列的同一条视线上，两者到达各麦的时差几乎相同，远场方向波束无法拆开它们；而且任何有限尺寸阵列都像手电筒一样有一定主瓣张角（见[第 2 章 §2.6](02_basics-signal-model.md#sec-2-6)），紧挨目标角度的邻近干扰仍会漏进一部分。本机播放回声、晚期混响与同向多人重叠语音，则分别交由第 6～8 章处理。

<a name="sec-1-1-3"></a>

#### 1.1.3 先分清音量、功率、信噪比与独立噪声账本

讨论阵列“降了多少分贝噪声”之前，先要把幅度、均方功率、分贝与信噪比的账算清。本书在数字时域统一用序列的**均方值（mean square）**度量信号平均功率：对长度为 $N$ 的实采样序列 $u[0],\dots,u[N-1]$，逐点平方再取平均：

$$
P_u = \frac{1}{N}\sum_{n=0}^{N-1}u[n]^2. \tag{1-1}
$$

声音波形绕零线正负对称摆动，直接相加几乎抵消为零；平方后每项非负且与物理声能成正比。记样本均值 $\bar u = \frac{1}{N}\sum_{n=0}^{N-1}u[n]$，按相同分母 $N$ 定义中心化样本方差 $V_N = \frac{1}{N}\sum_{n=0}^{N-1}(u[n]-\bar u)^2$，展开平方项可得：

$$
V_N = \frac{1}{N}\sum_{n=0}^{N-1}\bigl(u[n]^2 - 2\bar u\,u[n] + \bar u^2\bigr) = P_u - \bar u^2.
$$

恒等式 $P_u = V_N + \bar u^2$ 提醒两件事：第一，恒定不变的直流偏置（DC offset）不引起鼓膜振动、人耳听不见，测量底噪前应先去均值或过隔直高通滤波，否则 $\bar u^2$ 会虚增底噪读数；第二，即便随机噪声总体期望为零，有限长短窗的样本均值 $\bar u$ 通常仍不为零（见 [E01-04](#e01-04)）。

> **随读微卡片：分贝与独立方差（10 秒口算）**
> - **两条分贝标尺**：声学功率正比于幅度平方（$P \propto |A|^2$），故比较**功率 / 能量 / 方差**用 $10\log_{10}(P_2/P_1)$，比较**声压 / 电压 / 幅度**用 $20\log_{10}(|A_2|/|A_1|)$。
> - **四个常用锚点**：功率 $\times 2 \approx +3.01\ \mathrm{dB}$，功率 $\times 4 \approx +6.02\ \mathrm{dB}$；幅度 $\times 2 \Rightarrow$ 功率 $\times 4 \approx +6.02\ \mathrm{dB}$；功率 $\times 10 = +10\ \mathrm{dB}$。
> - **独立噪声方差相加法则**：两路零均值、互不相关的噪声 $v_1,v_2$ 相加，交叉项平均抵消，**方差（功率）直接相加**：$\operatorname{Var}(v_1+v_2)=\sigma_1^2+\sigma_2^2$；幅度乘常数 $c$ 时，方差乘 $c^2$。
> - **口算检验**：4 路独立噪声每路方差为 $1$，直接相加总方差为 $4$（$+6.02\ \mathrm{dB}$）；除以 $4$ 取等权平均，每路乘 $1/4$ 使方差乘 $1/16$，总方差缩为 $4/16 = 0.25$（$-6.02\ \mathrm{dB}$）。

在受控仿真里，可将干净目标 $s[n]$ 与加性噪声 $v[n]$ 分开记录，按式(1-1)算出同一窗内的目标功率 $P_s$ 与噪声功率 $P_v$，定义功率意义下的**信噪比（SNR）**与处理后的信噪比改善倍数 $G$：

$$
\begin{aligned}
\mathrm{SNR} &= \frac{P_s}{P_v}, &
\mathrm{SNR}_{\mathrm{dB}} &= 10\log_{10}\frac{P_s}{P_v}, \\
G &= \frac{\mathrm{SNR}_{\mathrm{out}}}{\mathrm{SNR}_{\mathrm{in}}}, &
G_{\mathrm{dB}} &= 10\log_{10}G.
\end{aligned} \tag{1-2}
$$

套用式(1-2)前先核对分母为正：纯静音段（$P_{s,\mathrm{in}}=0$）不能充当改善倍数分母；目标反相抵消（$P_{s,\mathrm{out}}=0,P_{v,\mathrm{out}}>0$）对应 $-\infty\ \mathrm{dB}$；无噪对齐检验（$P_v=0$）应直接比较目标幅度或功率保留率（见 [E01-05](#e01-05)）。

拧小音量旋钮把目标和噪声幅度同乘 $0.5$ 时，两者功率同缩为四分之一，整体变轻 $6.02\ \mathrm{dB}$，但比值 $\mathrm{SNR}$ 分毫未变。真实混合录音 $x[n]=s[n]+v[n]$ 里，单看总功率 $P_x$ 也不能唯一拆出 $P_s$ 和 $P_v$（见 [E01-07](#e01-07)）。

<a name="sec-1-1-4"></a>

#### 1.1.4 从求和到平均：多麦的 10 log10 M 增益推导与微玩具实战

有了功率与方差标尺，现在直接建立多麦对齐降噪的理论天花板：把 $M$ 只麦克风对齐再相加平均，为什么在理想独立底噪下能净赚 $10\log_{10}M$（四麦 $+6.02\ \mathrm{dB}$）？两个生活画面最直观：一是**合唱团齐唱**，四位歌手卡准同一节拍时歌声叠成 4 倍响，各自零星的换气杂音彼此错开不会同步叠高；二是**手机夜景多帧降噪**，连拍照片对齐建筑后取平均，静止楼房保持锐利，各帧随机跳动的噪点互相抵消。

先看图 184，把“4 倍人声 vs 2 倍底噪”的波形落差直接印在脑海里（窄屏设备可点击[查看图 184 原图](../figures/fig184_four_mic_snr_intuition.png)）：

![图184：为什么 4 麦叠加能赚 +6 dB：同相人声 4 倍幅值对照独立底噪仅 2 倍幅值](../figures/fig184_four_mic_snr_intuition.png)

顺着图 184 上下两排对比：左上 `(a)` 的 4 路对齐人声步调一致，相加后在左下 `(c)` 叠成 $4\times$ 幅值（功率涨 $16\times$）；右上 `(b)` 的 4 路独立底噪正负随机抵消，相加后在右下 `(d)` 均方根幅值仅涨到约 $2\times$（功率仅涨 $4\times$）。信号功率涨 $16$ 倍、噪声功率只涨 $4$ 倍，一除净赚 $4$ 倍信噪比，即 $10\log_{10}4 \approx +6.02\ \mathrm{dB}$。

展开一般 $M$ 通道公式前，先拿两条 4 点序列手算一次，亲眼看见“交叉项抵消”如何发生：设两路独立噪声为 $v_1=[1,1,-1,-1]$、$v_2=[1,-1,1,-1]$，单路均方功率都是 $(1+1+1+1)/4=1$。直接相加得 $v_1+v_2=[2,0,0,-2]$，均方功率为 $(4+0+0+4)/4=2$，恰好等于两路功率相加 $1+1=2$——因为逐点交叉乘积 $v_1[n]v_2[n]=[1,-1,-1,1]$ 两正两负恰好归零。

下面用数学期望 $\mathbb{E}[\cdot]$ 写一般 $M$ 通道规律（阵元按全局符号宪章采用 1-based 编号 $m=1,\dots,M$）。假设目标声源处在远场、各麦灵敏度一致且已精确补偿时差，第 $m$ 路对齐信号写作 $x_m[n] = s[n] + v_m[n]$，其中目标功率 $P_s=\mathbb{E}[s[n]^2]>0$，各路噪声零均值、等功率 $P_v>0$ 且跨通道互不相关（$m\ne\ell$ 时 $\mathbb{E}[v_m[n]v_\ell[n]]=0$），单麦输入信噪比 $\mathrm{SNR}_{\mathrm{in}}=P_s/P_v$。

**第一步：先直接求和 $z[n]$，再除以 $M$ 取等权平均 $y[n]$。**

$$
\begin{aligned}
z[n] &= \sum_{m=1}^{M}x_m[n] = M s[n] + \sum_{m=1}^{M}v_m[n], \\
y[n] &= \frac{z[n]}{M} = s[n] + \frac{1}{M}\sum_{m=1}^{M}v_m[n].
\end{aligned} \tag{1-3}
$$

算直接求和 $z[n]$ 的功率账：目标 $Ms[n]$ 平方后功率升至 $M^2 P_s$；把噪声和平方拆成两个相同括号相乘，对角平方项有 $M$ 个、跨通道交叉项有 $M(M-1)$ 个，取期望后交叉项全归零：

$$
\mathbb{E}\!\left[\left(\sum_{m=1}^{M}v_m[n]\right)^2\right]
= \sum_{m=1}^{M}\mathbb{E}\bigl[v_m[n]^2\bigr]
+ \sum_{m=1}^{M}\sum_{\substack{\ell=1\\\ell\ne m}}^{M}\mathbb{E}\bigl[v_m[n]v_\ell[n]\bigr]
= M P_v + 0 = M P_v.
$$

**第二步：除以 $M$ 取等权平均。** $z[n]$ 整体除以 $M$，目标与噪声功率同步除以 $M^2$：输出目标功率回到单麦尺度 $P_s$，输出噪声功率缩为 $P_v/M$。代入式(1-2)得到理论信噪比改善量：

$$
\begin{aligned}
\mathrm{SNR}_{\mathrm{out}} &= \frac{P_s}{P_v/M} = M\,\mathrm{SNR}_{\mathrm{in}}, &
G_{\mathrm{dB}} &= 10\log_{10}M.
\end{aligned} \tag{1-4}
$$

做一次退化自检：$M=1$ 时 $G=1$（$0\ \mathrm{dB}$），退化为单麦本身。$M=4$ 时净赚 $+6.02\ \mathrm{dB}$，$M=8$ 时净赚 $+9.03\ \mathrm{dB}$——**麦数每翻一倍，理想独立底噪下的 SNR 固定增加约 $3.01\ \mathrm{dB}$**。图 135 把四通道波形叠加与单麦、直接求和、等权平均三档功率账本并排对照（窄屏设备可点击[查看图 135 原图](../figures/fig135_four_mic_coherent_6db.png)）：

![图135：四麦对齐波形叠加、独立底噪互抵与 +6.02 dB 功率账本](../figures/fig135_four_mic_coherent_6db.png)

读图 135 时先看左图 `(a)`：上排 4 路对齐人声波峰重合、平均波形幅度保持 $1\times$；下排 4 路独立底噪互相抵消、平均后均方根减半（功率降为 $1/4$）。再看右图 `(b)` 柱状账本：直接求和（$16\times / 4\times$）与等权平均（$1\times / 0.25\times$）的**输出 SNR 完全相同（均为 $4$，即 $+6.02\ \mathrm{dB}$）**，工程一律选等权平均（权重 $1/M$），既保持原语音响度便于对比，又能避免定点加法溢出。

**第三步：为什么等权平均已经是独立底噪下的理论最优？** 对任意满足无失真约束 $\sum_{m=1}^M w_m=1$ 的实权重，单位方差独立噪声的输出功率为 $\sum_{m=1}^M w_m^2$。考察各权重偏离均值 $1/M$ 的平方和：

$$
0 \le \sum_{m=1}^{M}\left(w_m-\frac{1}{M}\right)^2
= \sum_{m=1}^{M}w_m^2 - \frac{2}{M}\sum_{m=1}^{M}w_m + \frac{1}{M}
= \sum_{m=1}^{M}w_m^2 - \frac{1}{M},
$$

移项可得 $\sum_{m=1}^M w_m^2 \ge 1/M$，仅当全部权重取 $w_m=1/M$ 时取等号。

**动手验证（真实录音模式微玩具 + 浏览器实验室）**：打开 [Toy 01 两麦对齐微玩具](../micro_toys/toy01_two_mic_align.py)，使用 `--mode real` 直接加载随仓真实人声录音验证对齐收益与反号破坏对照，再分别触发两类典型失效并运行自动验收：

```bash
.venv/bin/python micro_toys/toy01_two_mic_align.py --mode real
.venv/bin/python micro_toys/toy01_two_mic_align.py --break wrong_sign
.venv/bin/python micro_toys/toy01_two_mic_align.py --break correlated_noise
.venv/bin/python micro_toys/toy01_two_mic_align.py --verify
```

在 `--mode real` 下，脚本自动载入 16 kHz 真实人声段（`1.00 s`），精确对齐后目标功率稳守 `1.0012`、独立白噪压至 `0.4972`（SNR 净赚 **`+3.04 dB`**）；而将移位符号写反（`sign=+1`）时，目标功率当即跌至 `0.5973`、增益滑落至 `+0.77 dB`。若想直观拖动声源角度观察四麦主瓣、低频边界与栅瓣，也可直接打开浏览器交互[四麦波束形成实验室](../assets/readme/lab/array-lab.html)。

**失效边界**：式(1-4)的 $10\log_{10}M$ 收益依赖三条前提同时成立——目标各路时延精确对齐、各路噪声互不相关且等方差、未采用大幅值正负相减权重。任何一条被打破（差 1 个采样点见 [E01-05](#e01-05)、噪声相关见 [E01-01](#e01-01)、用 $(2,-1)$ 相减权重见 [E01-09](#e01-09)），增益都会缩水甚至跌成负值。

<a name="sec-1-1-5"></a>

#### 1.1.5 为什么真实房间拿不到 +6 dB：相关性与 WNG/DI 物理边界

回到开篇的 LOCATA 真实录音 G01：既然四麦理论上限是 `+6.02 dB`，为什么真实混响房间里往往只能拿到 `+2.5～+4.0 dB`，而在 Toy 01 里把白噪换成 150 Hz 低频空调嗡声后，降噪收益甚至直接归零？

物理根源一句话就能点透：**多麦同相叠加能降噪，靠的是各通道噪声“各跳各的、交叉项抵消”**。一旦所有麦克风听到的是同一股高度相关的声场（例如同一台空调的低频嗡鸣，或波长远大于麦距的弥散混响），噪声也会跟着一起同相叠加，平均自然抵消不了。

定量推导一般 $M$ 通道等方差均匀相关模型：设每路噪声零均值、方差为 $P_v$，任意两路不同通道相关系数均为 $\rho$（$m\ne\ell$ 时 $\mathbb{E}[v_m v_\ell] = \rho P_v$）。展开等权平均噪声的均方功率，共有 $M$ 个对角项与 $M(M-1)$ 个跨通道交叉项：

$$
P_{v,\mathrm{out}}
= \frac{1}{M^2}\Bigl(M P_v + M(M-1)\rho P_v\Bigr)
= \frac{1 + (M-1)\rho}{M}\,P_v,
\qquad
\rho \ge -\frac{1}{M-1}. \tag{1-5}
$$

式(1-5)同时给出了两条关键规律。第一，代入 $M=4$ 得输出噪声功率比 $(1+3\rho)/4$：完全独立（$\rho=0$）时净赚 $+6.02\ \mathrm{dB}$；相关系数升到 $\rho=0.5$ 时收益腰斩至 $+2.04\ \mathrm{dB}$；四路完全一致（$\rho=1$）时收益彻底归零（$0.00\ \mathrm{dB}$）。第二，因为输出功率 $P_{v,\mathrm{out}}$ 必须非负，相关系数受限于物理下界 $\rho \ge -\frac{1}{M-1}$（四麦时 $\rho \ge -1/3$）——就像四个人站在一起，不可能两两之间全都完全唱反调（详细配方法验算见练习 [E01-01](#e01-01)）。

因此，工程上针对不同噪声场把阵列增益拆成两把独立尺子：监控传感器独立电路底噪是否被放大的**白噪声增益（WNG）**，以及衡量压制四面八方房间弥散混响能力的**指向性指数（DI）**（图 135 底部已标出分工）。这两把尺子的完整矩阵表达将在[第 2 章 §2.6](02_basics-signal-model.md#sec-2-6)建立，而如何在紧凑阵列上权衡 WNG 与 DI、设计超指向与自适应波束，将在[第 5 章 §5.3–§5.4](05_beamforming.md#sec-5-3)展开。

<a name="sec-1-1-6"></a>

#### 1.1.6 MEMS 硅麦声-电-数完整链路、近讲效应与电平预算

理解了多麦算法如何处理数字样本 $x_m[n]$ 之后，我们把镜头拉回到最前端的物理硬件：空气里微弱的帕斯卡级声压，究竟怎样经过一颗毫米级 MEMS 硅麦，变成处理器读到的 24-bit 数字流？这一段硬件链路决定了整个阵列系统的底噪天花板与削波红线。

下面这张信号流框图概括了消费电子中最常见的数字 PDM 与 I2S MEMS 声-电-数完整通路：

```text
声压 p(t) [Pa]          MEMS 振膜与声学腔体            ASIC 模拟前端
(29 dB EIN ~ 120 AOP)   ΔC(t) + 声孔/背腔谐振          电荷放大(热噪+1/f)
        |                       |                             |
        +---------------------->+---------------------------->+
                                                              |
      24-bit I2S/TDM PCM    下垂补偿 FIR + 高通      N阶 CIC 抽取(÷R) & ΣΔ
      float32 [-1, +1]      (f_hp = 50~80 Hz)        1-bit PDM @ 3.072 MHz
             ^                      ^                         |
             +<---------------------+<------------------------+
```

**1. 全向声压型、声压梯度型与近讲效应严格推导**

消费电子阵列绝大多数选用**全向声压型 MEMS 硅麦**：振膜背面是密闭背腔（仅留微小静压平衡孔），正面感应单点标量声压。只要封装尺寸远小于波长，它对四面八方几乎等灵敏；正因单颗硅麦不挑方向，设备才需要拉开多颗硅麦间距组成阵列。

另一类**声压梯度型传声器**让声波同时作用于振膜前后两面，驱动力来自两侧声压差。在远场平面波下，设波长 $\lambda=c/f$ 的余弦波以与振膜法线夹角 $\theta$ 入射，两面声程差 $\Delta s=\Delta x\cos\theta$、相位差 $\Delta\phi=2\pi(\Delta x/\lambda)\cos\theta$。在 $\Delta x\ll\lambda$ 下展开声压差并取小角近似 $\sin(\Delta\phi/2)\approx\Delta\phi/2$：

$$
\begin{aligned}
\Delta p(t) &= p_0\cos(\omega t) - p_0\cos(\omega t - \Delta\phi) \\
&= -2p_0\sin\!\left(\frac{\Delta\phi}{2}\right)\sin\!\left(\omega t - \frac{\Delta\phi}{2}\right) \\
&\approx -p_0\,\frac{2\pi\Delta x}{\lambda}\cos\theta\;\sin\!\left(\omega t - \frac{\Delta\phi}{2}\right).
\end{aligned}
$$

压差幅值满足 $\Delta p \propto f\cos\theta$，形成天然的 $\cos\theta$ “8 字形”双向指向；将全向响应（$1$）与均衡后的梯度响应（$\cos\theta$）等比相加，便得到经典的**心形（cardioid）**指向 $1+\cos\theta$。但声压梯度传声器在近距离会产生强烈的低频抬升——**近讲效应（Proximity Effect）**。设点声源在距阵元 $r$ 处激发球面波声压 $p(r,t) = \frac{A}{r}e^{\mathrm{j}(\omega t - \kappa r)}$（波数 $\kappa = 2\pi f/c$），对径向距离 $r$ 求偏导：

$$
\frac{\partial p}{\partial r}
= \frac{\partial}{\partial r}\!\left(\frac{A e^{-\mathrm{j}\kappa r}}{r}\right)e^{\mathrm{j}\omega t}
= -\frac{A e^{\mathrm{j}(\omega t - \kappa r)}}{r}\left(\mathrm{j}\kappa + \frac{1}{r}\right)
= -\mathrm{j}\kappa\,p(r,t)\left(1 + \frac{1}{\mathrm{j}\kappa r}\right). \tag{1-6}
$$

式(1-6)相对远场平面波梯度（$-\mathrm{j}\kappa p$）多出幅值因子 $\sqrt{1 + 1/(\kappa r)^2}$。当嘴唇贴近至 $r = 3\ \mathrm{cm}$ 时，对于 $f = 150\ \mathrm{Hz}$ 男声基频，波数 $\kappa = 2\pi \times 150 / 343 \approx 2.75\ \mathrm{rad/m}$，乘积 $\kappa r \approx 0.0824$，低频相对远场被抬升 $20\log_{10}\sqrt{1 + 1/0.0824^2} \approx +21.7\ \mathrm{dB}$！双全向 MEMS 电子差分（DMA）在数字域求差时同样服从这一球面波规律，而全向声压麦则只感测 $|p|\propto 1/r$、频响平坦且更抗风噪。

**2. 声-电-数电平预算公式（Pa → dB SPL → dBV / dBFS）**

声学以人耳听阈 $p_0 = 20\ \mu\mathrm{Pa}$ 为 $0\ \mathrm{dB\ SPL}$，有效声压 $p_{\mathrm{rms}} = 1\ \mathrm{Pa}$ 对应行业通用校准点 **$94\ \mathrm{dB\ SPL}$**（精确 $93.98\ \mathrm{dB\ SPL}$）；安静卧室约 $30\ \mathrm{dB\ SPL}$，正常交谈约 $60\ \mathrm{dB\ SPL}$，$120\ \mathrm{dB\ SPL}$ 逼近痛阈。数字域以 **$0\ \mathrm{dBFS}$** 为不削波满刻度上限，故正常数字读数皆为负数。

给定数字硅麦的标称灵敏度 $S_{\mathrm{dig}}$（单位 $\mathrm{dBFS\ @\ 94\ dB\ SPL}$）、信噪比 $\mathrm{SNR}_{\mathrm{mic}}$ 与**声学过载点（AOP，总谐波失真 THD 达 $10\%$ 时的声压上限）**，或模拟硅麦的灵敏度 $S_{\mathrm{ana}}$（单位 $\mathrm{dBV/Pa}$）、前置可编程增益 $G_{\mathrm{PGA}}$（$\mathrm{dB}$）与 ADC 满幅有效电压 $V_{\mathrm{FS,rms}}$，完整电平换算如下：

$$
\begin{aligned}
L_p &= 20\log_{10}\frac{p_{\mathrm{rms}}}{p_0}, &
\mathrm{EIN} &= 94 - \mathrm{SNR}_{\mathrm{mic}}, &
L_{\mathrm{SPL,FS}} &= 94 - S_{\mathrm{dig}}, \\
L_{\mathrm{dBFS}}^{\mathrm{dig}} &= (L_p - 94) + S_{\mathrm{dig}}, &
\mathrm{NoiseFloor}_{\mathrm{dBFS}} &= S_{\mathrm{dig}} - \mathrm{SNR}_{\mathrm{mic}}, \\
L_{\mathrm{dBFS}}^{\mathrm{ana}} &= (L_p - 94) + S_{\mathrm{ana}} + G_{\mathrm{PGA}} - 20\log_{10}V_{\mathrm{FS,rms}}.
\end{aligned} \tag{1-7}
$$

**3. PDM $\Sigma\Delta$ 调制、CIC 抽取与 24-bit I2S 定点量化动态范围**

数字 PDM 硅麦内部用 4 阶 $\Sigma\Delta$ 调制器以高速时钟 $f_{\mathrm{PDM}} = R_{\mathrm{OSR}} f_s$（例如过采样率 $R_{\mathrm{OSR}}=64$、$f_s=48\ \mathrm{kHz}$ 时 $f_{\mathrm{PDM}}=3.072\ \mathrm{MHz}$）输出 1-bit 脉冲密度流，将量化噪声推向人耳听不见的超声带。两颗硅麦常共用一条 `DATA` 线，分别在 `CLK` 上升沿（L）和下降沿（R）锁存，天然引入半个 PDM 周期的采样偏斜 $\Delta t_{\mathrm{LR}} = 1/(2 f_{\mathrm{PDM}}) \approx 0.163\ \mu\mathrm{s}$（对 $16\ \mathrm{kHz}$ 语音可忽略；但若驱动误把左右沿极性反配，会造成全频段 $180^\circ$ 反相）。

进入 SoC 或 DSP 后，先经无乘法器的 $N_{\mathrm{cic}}$ 阶、微分延迟为 1、抽取比为 $R$ 的**级联积分梳状（CIC）滤波器**降采样（[Hogenauer，1981](https://doi.org/10.1109/TASSP.1981.1163535)），再级联半带滤波器、通带下垂补偿 FIR 与 $50\text{–}80\ \mathrm{Hz}$ 隔直高通，最终输出 $B$-bit I2S/TDM 定点 PCM。CIC 传递函数、幅频响应及满幅正弦下的 $B$-bit 理想量化信噪比（SQNR）为：

$$
\begin{aligned}
H_{\mathrm{CIC}}(z) &= \left(\frac{1 - z^{-R}}{1 - z^{-1}}\right)^{N_{\mathrm{cic}}}, &
\left|H_{\mathrm{CIC}}\bigl(e^{\mathrm{j}\omega}\bigr)\right| &= \left|\frac{\sin(\omega R/2)}{\sin(\omega/2)}\right|^{N_{\mathrm{cic}}}, \\
\mathrm{SQNR}_{\max}(B) &\approx 6.02\,B + 1.76\ \mathrm{dB}.
\end{aligned} \tag{1-8}
$$

工程实现 CIC 须守住一条数值铁律：**积分器必须使用位宽至少为 $B_{\mathrm{in}} + N_{\mathrm{cic}}\lceil\log_2 R\rceil$ 的补码定点数**（如 $R=64, N_{\mathrm{cic}}=4$ 需至少 24 bit 额外裕量），利用模回绕特性保证末级差分精确还原；不可用单精度浮点直接无限累加，否则尾数舍入会迅速引发低频漂移崩溃。此外，式(1-8)表明 16-bit 量化动态范围约 `98.1 dB`、24-bit 理论上限达 `146.2 dB`；但实际有效动态范围受硅麦模拟前端限制（`AOP - EIN` 仅约 `91～105 dB`），因此 24-bit I2S 的真正价值是为多麦累加与数字增益预留充足防溢出余量，而不是把模拟底噪凭空变低。

**4. 锚点手算例：94 dB SPL 标定与 120 dB SPL 削波预算**

以消费级数字硅麦典型参数（$S_{\mathrm{dig}} = -26\ \mathrm{dBFS\ @\ 94\ dB\ SPL}$、$\mathrm{SNR}_{\mathrm{mic}} = 65\ \mathrm{dB(A)}$、$\mathrm{AOP} = 120\ \mathrm{dB\ SPL}$）为例，按式(1-7)逐步核算客厅智能音箱全工况电平：

1. **94 dB SPL 校准点与本底噪声**：$1\ \mathrm{Pa}$ 校准声压精准落在 `-26.0 dBFS`；等效输入自噪声 $\mathrm{EIN} = 94 - 65 = 29\ \mathrm{dB(A)\ SPL}$，对应数字底噪 $\mathrm{NoiseFloor}_{\mathrm{dBFS}} = -26 - 65 = -91\ \mathrm{dBFS}$。
2. **3 米远场正常人声（60 dB SPL）**：代入式(1-7)得 $L_{\mathrm{dBFS}} = (60 - 94) + (-26) = -60\ \mathrm{dBFS}$，仍高出数字底噪 `-91 dBFS` 整整 `31 dB`，远高于 24-bit 量化底噪（`-146 dBFS`），不会淹没在量化台阶中。
3. **音箱大音量外放（108 dB SPL）**：麦口强回声落于 $(108 - 94) - 26 = -12\ \mathrm{dBFS}$，距 `0 dBFS` 数字满幅与 `120 dB SPL` 过载点均留有 `12 dB` 峰值余量，声电通路保持线性，第 6 章线性 AEC 可稳定工作。
4. **120 dB SPL 削波红线与失效反例**：若音箱满功率播爆音或模拟麦前放 $G_{\mathrm{PGA}}$ 调得过大，使麦口触及 `120 dB SPL`，此时既撞上数字满幅 $L_{\mathrm{SPL,FS}} = 94 - (-26) = 120\ \mathrm{dB\ SPL}$（`0 dBFS` 硬截断），又触达振膜 `10% THD` 声学过载点；波形削顶瞬间产生大量奇次谐波，会将后级线性 AEC 的回声回损增强（ERLE）从 $20\ \mathrm{dB}$ 以上直接拉垮到不足 $6\ \mathrm{dB}$。

![图221：MEMS 麦克风声压级→dBFS 电平预算与链前饱和门禁流程](../figures/fig221_mems_level_budget_flow.png)

图 221 将上述六级声-电-数硬件通路与电平预算标尺合绘于一图。上方 `01–06` 级标出声压经 $\Sigma\Delta$ 调制与 CIC 抽取进入 24-bit PCM 的链路，下方标尺对应 `29 dB EIN` 到 `120 dB AOP` 的线性工作窗与削波门禁。

<a name="sec-1-1-7"></a>

#### 1.1.7 器件手册的 dB(A) 陷阱、1/f³ 差分底噪与人声语音频带 [★★ 进阶选读]

> **选读导引**：初次阅读可先跳至 [§1.2](#sec-1-2) 了解人类双耳声学物理；进行硅麦选型或小孔径差分阵列低频底噪预算时再精读本节。

硅麦规格书常标称“$\mathrm{SNR}=65\ \mathrm{dB(A)}$”，其分母是把自噪声功率谱先乘上 IEC 61672-1 的 **A 计权**曲线再在 $20\ \mathrm{Hz}$～$20\ \mathrm{kHz}$ 积分。A 计权模仿人耳安静等响度曲线，以 $1\ \mathrm{kHz}$ 为 $0\ \mathrm{dB}$ 基准，对低频施加了很深的衰减：

| 频率 $f$ | A 计权相对增益 $A(f)$ | 线性功率权重 $g_{\mathrm{A}}^2(f)$ | 计入标称底噪的功率比例 |
|---|---|---|---|
| $50\ \mathrm{Hz}$ | $-30.27\ \mathrm{dB}$ | $0.000939$ | 约 $0.094\%$ |
| $100\ \mathrm{Hz}$ | $-19.14\ \mathrm{dB}$ | $0.012182$ | 约 $1.22\%$ |
| $200\ \mathrm{Hz}$ | $-10.85\ \mathrm{dB}$ | $0.082298$ | 约 $8.23\%$ |
| $500\ \mathrm{Hz}$ | $-3.25\ \mathrm{dB}$ | $0.473405$ | 约 $47.3\%$ |
| $1000\ \mathrm{Hz}$ | $0.00\ \mathrm{dB}$ | $1.000000$ | $100\%$（归一化基准） |
| $2500\ \mathrm{Hz}$ | $+1.27\ \mathrm{dB}$ | $1.339883$ | 约 $134\%$ |

IEC 61672-1 连续 A 计权传递函数 $R_A(f)$ 与硅麦 $1/f$ 闪烁噪声（$S_v(f) = S_0(1 + f_c/f)$，拐点 $f_c \approx 100\text{–}300\ \mathrm{Hz}$）经过一阶差分均衡器（低频功率增益 $|H_{\mathrm{eq}}(f)|^2 \approx C_0/f^2$）后的输出底噪积分如下：

$$
\begin{aligned}
R_A(f) &= \frac{12194^2 f^4}{(f^2 + 20.6^2)\sqrt{(f^2 + 107.7^2)(f^2 + 737.9^2)}(f^2 + 12194^2)}, &
A(f) &= 20\log_{10}\frac{R_A(f)}{R_A(1000)}, \\
P_{n,\mathrm{out}} &= \int_{f_{\min}}^{f_{\max}} S_0\left(1 + \frac{f_c}{f}\right)\frac{C_0}{f^2}\,\mathrm{d}f
= S_0 C_0\left[\frac{1}{f_{\min}} - \frac{1}{f_{\max}} + \frac{f_c}{2}\left(\frac{1}{f_{\min}^2} - \frac{1}{f_{\max}^2}\right)\right].
\end{aligned} \tag{1-9}
$$

留意式(1-9)被积函数中的 $f_c/f^3$ 项：低频截断下限 $f_{\min}$ 每减半一次，闪烁噪积分能量就暴涨 **4 倍（$+6\ \mathrm{dB}$）**！图 134 把人声长时谱（LTASS）、硅麦自噪声谱与 A 计权曲线画在一起，一眼看清低频盲区（窄屏设备可点击[查看图 134 原图](../figures/fig134_speech_band_mems_aweight.png)）：

![图134：人声语音频带、MEMS 底噪谱与 A 计权低频盲区对照](../figures/fig134_speech_band_mems_aweight.png)

读图 134 时对照左右两图：左图 `(a)` 中蓝色人声长时谱（LTASS）清晰分出基频 $F_0$（$85$～$255\ \mathrm{Hz}$）、元音共振峰（$0.3$～$3.4\ \mathrm{kHz}$）与清辅音（$4$～$8\ \mathrm{kHz}$）三段，并在 $80\ \mathrm{Hz}$ 以下自然滚降；红色硅麦未计权自噪声因电路 $1/f$ 闪烁噪声与背腔热噪声（[Kim 与 Hall，2014](https://doi.org/10.1121/1.4871181)）在低频持续抬升，却被绿色虚线 A 计权压成“表观很安静”。右图 `(b)` 标出准确衰减：$100\ \mathrm{Hz}$ 跌至 $-19.1\ \mathrm{dB}$（仅计入 $1.2\%$ 功率），$50\ \mathrm{Hz}$ 更跌至 $-30.3\ \mathrm{dB}$。

单麦直录时 A 计权排序大致贴合主观听感；但装进小孔径差分阵列后，后端均衡器必须按式(1-9)拉升低频，原本被 $\mathrm{dB(A)}$ 遮住的低频 $1/f$ 底噪会被急剧放大。以练习 [E01-11](#e01-11) 为例：乙款硅麦手册读数领先甲款 $+1.91\ \mathrm{dB(A)}$，装进 $1\ \mathrm{cm}$ 端射一阶差分阵后，$100$～$4000\ \mathrm{Hz}$ 语音频带输出底噪反而比甲款恶化 $+5.02\ \mathrm{dB}$，里外反转近 $7\ \mathrm{dB}$。器件选型时建议直接向厂商索取未计权自噪声谱曲线，同时按应用带宽定采样率：电话窄带用 $8\ \mathrm{kHz}$（覆盖至 $4\ \mathrm{kHz}$），语音识别前端与本书多数算例用 **$16\ \mathrm{kHz}$**（覆盖至 $8\ \mathrm{kHz}$ 清辅音带），视频会议与空间音频常用 $48\ \mathrm{kHz}$。

<a name="sec-1-2"></a>

### 1.2 人类双耳声学物理与多场景工程实战导览

把目光从机器麦克风暂转回大自然演化出的“双通道接收机”——人类左右双耳。双耳好比架在约 $17.5\ \mathrm{cm}$ 刚性球头两侧、外加不对称耳廓波导的两只传感器。先看图 185，一秒抓住人类听觉低频与高频的接力分工（窄屏设备可点击[查看图 185 原图](../figures/fig185_binaural_itd_ild_head.png)）：

![图185：人头 17 cm 双耳听觉分工：低频靠时间差 ITD，高频靠头影声强差 ILD](../figures/fig185_binaural_itd_ild_head.png)

读图 185 时看准左右两幅对照：左图 `(a)` 中右前方 $+45^\circ$ 来声直击右耳；低频声波波长远大于 $17.5\ \mathrm{cm}$ 人头，能轻松绕过前额到达左耳，留下约 $0.37\ \mathrm{ms}$ 的**双耳时间差（ITD）**；高频声波波长短、被脑袋挡出明显“头影区”，让左耳明显变轻，形成**双耳声级差（ILD）**。右图 `(b)` 画出两者以约 $1.5\ \mathrm{kHz}$ 为界的接力分工——这正是瑞利勋爵（1907）经典的**双工理论（Duplex Theory）**。

接下来再对照图 1，把双耳的几何绕射公式、量化曲线与耳廓频谱线索完整展开（窄屏设备可点击[打开图 1 原图](../figures/fig01_binaural.png)）：

![图1 人类双耳听觉的定位线索](../figures/fig01_binaural.png)

顺着图 1 的 `(a) → (b) → (c)` 细读：`(a)` 将右前方 $+30^\circ$ 声波多走的路程拆成橙色直线段 $a\sin\theta$ 与紫色贴球弧长 $a\theta$；`(b)` 对比等效头半径 $a=8.75\ \mathrm{cm}$ 的刚性球头绕射（蓝实线，正侧 $90^\circ$ 达约 $656\ \mu\mathrm{s}$）与无遮挡自由场双点（橙虚线，正侧停在约 $510\ \mu\mathrm{s}$），正前方附近每偏 $1^\circ$ 约差 $9\ \mu\mathrm{s}$；`(c)` 进一步在 $100\ \mathrm{Hz}$～$16\ \mathrm{kHz}$ 上标出细结构 ITD、头影 ILD、高频慢包络 ITD 以及 $5$～$12\ \mathrm{kHz}$ 耳廓谱凹口四条主作用带。

<a name="sec-1-2-1"></a>

#### 1.2.1 双耳时间差与 Kuhn 刚性球头绕射推导

按图 1(a) 约定，正前方 $+y$ 为 $\theta=0^\circ$、向右偏转为正，定义**双耳时间差（ITD）**为左耳减右耳到达时刻 $\tau = t_L - t_R$：右侧声源（$\theta>0^\circ$）先到右耳、后到左耳，故 $\tau>0$；左侧声源则 $\tau<0$。

**1. Kuhn 低频刚性球头绕射推导（$\kappa a \ll 1$）**

在约 $f \lesssim 500\ \mathrm{Hz}$ 的低频长波区，头周长 $2\pi a \approx 55\ \mathrm{cm}$ 远小于波长，几何射线不再成立，必须回到波动方程。设半径为 $a$ 的刚性球置于单位平面波 $p_{\mathrm{inc}} = e^{\mathrm{j}\kappa r\cos\psi}$ 中（$\psi$ 为球心到耳位与来波方向 $\vec u$ 的夹角，水平面右耳 $\cos\psi_R = +\sin\theta$，左耳 $\cos\psi_L = -\sin\theta$）。在球坐标下将入射波与外行散射波按球谐函数展开，施加刚性球面法向振速为零条件 $\left.\frac{\partial(p_{\mathrm{inc}}+p_{\mathrm{scat}})}{\partial r}\right|_{r=a}=0$，结合球贝塞尔函数 $j_l$ 与第二类球汉克尔函数 $h_l^{(2)}$ 的朗斯基恒等式 $j_l(x)h_l^{(2)\prime}(x) - j_l'(x)h_l^{(2)}(x) = -\mathrm{j}/x^2$，得球表面总声压：

$$
p(a,\psi) = \frac{1}{(\kappa a)^2}\sum_{l=0}^{\infty}\frac{\mathrm{j}^{l-1}(2l+1)P_l(\cos\psi)}{h_l^{(2)\prime}(\kappa a)}.
$$

当 $\kappa a \ll 1$ 时仅需保留 $l=0$（单极子）与 $l=1$（偶极子）两项主导阶：由 $h_0^{(2)}(x) = \frac{\mathrm{j}}{x}e^{-\mathrm{j}x}$ 得 $h_0^{(2)\prime}(x) \approx -\frac{\mathrm{j}}{x^2}$，故 $l=0$ 项为 $+1$；由 $h_1^{(2)}(x) = -\bigl(\frac{1}{x}-\frac{\mathrm{j}}{x^2}\bigr)e^{-\mathrm{j}x}$ 得 $h_1^{(2)\prime}(x) \approx -\frac{2\mathrm{j}}{x^3}$，故 $l=1$ 项为 $\frac{3\cos\psi}{x^2(-2\mathrm{j}/x^3)} = +\mathrm{j}\frac{3}{2}\kappa a\cos\psi$。于是球面总声压低频近似为 $p(a,\psi) \approx 1 + \mathrm{j}\frac{3}{2}\kappa a\cos\psi \approx \exp\!\left(\mathrm{j}\frac{3}{2}\kappa a\cos\psi\right)$。右耳超前左耳的相位差为 $\Delta\phi_{\mathrm{LF}} = 3\kappa a\sin\theta$，除以角频率 $2\pi f = \kappa c$ 便得到 **Kuhn 低频 ITD 公式**（Kuhn，1977）：

$$
\tau_{\mathrm{ITD,LF}}(\theta) = \frac{\Delta\phi_{\mathrm{LF}}}{2\pi f} = \frac{3a}{c}\sin\theta. \tag{1-10}
$$

对比无遮挡双点 $\frac{2a}{c}\sin\theta$，刚性头部的偶极子绕射使低频有效声学直径凭空放大了 **$1.5$ 倍**！

**2. Woodworth 高频射线球头模型与自由场极限（$\kappa a \gg 1$）**

在高频短波区（$f > 2\ \mathrm{kHz}$），声波退化为贴着球面爬行的射线（Woodworth，1938）。对照图 1(a)：波前先压过右耳 $R=(a,0)$，再沿切线到切点 $T$ 多走直线段 $\overrightarrow{OR}\cdot\vec u = a\sin\theta$，随后绕过圆心角 $\angle TOL=\theta$ 贴球面爬行到左耳 $L$ 多走弧长 $a\theta$。两段相加除以声速 $c$，得到 **Woodworth 高频球头时差公式**（$-\pi/2 \le \theta \le \pi/2$）：

$$
\tau_{\mathrm{sphere}}(\theta) = \frac{a}{c}\bigl(\theta+\sin\theta\bigr). \tag{1-11}
$$

若声源在后半平面，由前后对称性先折回前半平面 $\theta_{\mathrm f}=\arcsin(\sin\theta)$ 再代入式(1-11)；手算时 $a$ 取米、$c$ 取 $\mathrm{m/s}$，括号内单独的 $\theta$ 须换算为弧度。若拿掉头部，只在自由空间保留相距 $d=2a=17.5\ \mathrm{cm}$ 的无遮挡双麦，爬行弧长 $a\theta$ 变回直线投影 $a\sin\theta$，从而得到**自由场双点时差公式**：

$$
\tau_{\mathrm{free}}(\theta) = \frac{2a}{c}\sin\theta. \tag{1-12}
$$

**3. 过渡频段 $\kappa a \approx 1$ 数值算例与失效边界**

取成人等效头半径 $a = 8.75\ \mathrm{cm}$（$0.0875\ \mathrm{m}$）、声速 $c = 343\ \mathrm{m/s}$，由 $\kappa a = 1$ 算出刚性球头的特征过渡频率 $f_0 = \frac{c}{2\pi a} \approx 624\ \mathrm{Hz}$——这正是 $500\ \mathrm{Hz}\text{–}2\ \mathrm{kHz}$ 色散过渡带的中心。将三种模型在关键方位角上逐一复算对照：

| 声源方位角 $\theta$ | Kuhn 低频绕射式(1-10) | Woodworth 高频射线式(1-11) | 自由场双点式(1-12) | 物理差异解读 |
|---|---:|---:|---:|---|
| $1^\circ$（正前方微偏） | `13.36 μs` | `8.90 μs` | `8.90 μs` | 高频与自由场重合（图 1(b) 约 `9 μs`），低频放大 1.5 倍 |
| $60^\circ$（右前方斜入射） | `662.8 μs` | `488.1 μs` | `441.9 μs` | 低高频色散落差达 `175 μs`（约 `26%`），对照下节 KU100 实测 `505 μs` |
| $90^\circ$（正右方极值） | `765.3 μs` | `655.8 μs` | `510.2 μs` | 球头绕射比自由场多出 `146～255 μs`（详见[第 3 章 E03-17](03_array-geometry.md#e03-17)） |

![图263：Kuhn 刚性球频散 ITD 与 Woodworth 高频模型对比](../figures/fig263_kuhn_woodworth_itd_dispersion.png)

图 263 基于 Kuhn (1977) 独立重绘，由刚性球精确球谐散射级数复算。左图 `(a)` 展示相延迟在 $\kappa a\approx 1$（$624\ \mathrm{Hz}$）附近从低频极限 `3.0` 跌向高频极限 `2.0`，右图 `(b)` 给出全方位角曲线与 $60^\circ$ 处 `663 → 488 μs` 的频散落差。

**失效边界**：式(1-10)与式(1-11)均建立在远场平面波与光滑刚性球假设上。一旦声源进入近场（$r < 0.5\ \mathrm{m}$），球面波曲率不仅改变双耳到达时差，还因两耳距离比 $(r_L/r_R)$ 在低频激发显著声级差；此外，真实人体肩部反射与非对称耳廓也会在 $1\ \mathrm{kHz}$ 以上引入额外相位扰动。

<a name="sec-1-2-2"></a>

#### 1.2.2 声级差、细结构与包络、相位绕圈与真实双耳听诊

**双耳声级差（ILD）**度量两耳声压级之差，远场双耳 ILD 主要来自中高频的头部声影遮挡。本书统一取**右耳减左耳**（$\mathrm{ILD}=L_R-L_L$），于是右侧声源（$\theta>0^\circ$）同时对应正的 $\mathrm{ITD}$、正的 $\mathrm{ILD}$ 与正的右减左相位差 $\mathrm{IPD}(f)=2\pi f\,\mathrm{ITD}$。过渡到[第 2 章 §2.1.1](02_basics-signal-model.md#sec-2-1-1) 时，以左麦（麦 1）为参考，右麦（麦 2）相对时延为 $\tau_{21}=t_2-t_1=-\mathrm{ITD}<0$（右麦更早到达）。

解读双工理论时要区分声波的两种时间尺度：**细结构**好比吉他琴弦本身的快速振动，**包络**好比拨弦带出的慢速强弱节奏。受控心理声学实验（[Brughera 等，2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3663869/)；[Bernstein 与 Trahiotis，2003](https://doi.org/10.1121/1.1570431)）证实：人类对纯音逐周期细结构 ITD 的辨别上限接近 $1.4\ \mathrm{kHz}$（超过 $1.45\ \mathrm{kHz}$ 后听神经无法逐周期锁相），但在 $4\ \mathrm{kHz}$ 等高频载波上仍能借助慢包络时差清晰辨别左右；而近距离声源在低频也能产生可观的 ILD。

**真实双耳听诊台（v3 · G02 · 物理实测 HRIR 渲染 · B 层真实测量响应 · 请戴区分左右的耳机试听）**

下面四段 16 kHz 双声道音频属于 **B 层物理实测响应渲染**：采用 LibriSpeech `test-clean` 真实英文男声干声（`CC-BY-4.0`）卷积 [SADIE II](https://doi.org/10.5281/zenodo.12542676)（Subject D2 Neumann KU100 人工头消声室实测，方位角 $60^\circ$、俯仰角 $0^\circ$，`Apache-2.0`）真实 HRIR，并拆解重构时间差与声级差。四段时长均为 `4.00 s`、共用导出增益 `6.33`，署名与许可见[真实音频听诊室 v3 数据说明](../assets/real_audio_clinic_v3/NOTICE.txt)：

| 双耳立体声样本（G02 · 物理实测 HRIR 渲染 · 需戴耳机） | 实测 ITD（右耳领先） | 实测 ILD（右减左） | 佩戴耳机可听到的空间现象与物理对照 |
|---|---:|---:|---|
| 1. [仅双耳时间差 ITD（右耳领先）](../assets/real_audio_clinic_v3/audio/g02_itd_only.wav) | **`+0.505 ms`** | `0.00 dB` | 双耳响度完全一致，仅凭半毫秒实测领先就把基频与人声主体拉向右耳 |
| 2. [仅双耳声级差 ILD（头影衰减）](../assets/real_audio_clinic_v3/audio/g02_ild_only.wav) | `0.000 ms` | **`+4.43 dB`** | 消除几何时延，仅靠 KU100 实测头影造成右强左弱，高频齿音明显偏右 |
| 3. [ITD + ILD 一致协同（完整 60° HRIR）](../assets/real_audio_clinic_v3/audio/g02_synergy_right.wav) | **`+0.505 ms`** | **`+4.42 dB`** | 完整实测 HRIR 卷积，时间与声级一致协同，人声自然外部化锁定右前方 $60^\circ$ |
| 4. [ITD 与 ILD 线索冲突（右时差 vs 左声级）](../assets/real_audio_clinic_v3/audio/g02_conflict.wav) | **`+0.505 ms`** | **`-4.43 dB`** | 低频时间差往右拉、高频头影声级差反转往左扯，大脑无法融合成单一点声源而呈现明显分裂撕裂 |

对照下方四张实测波形与语谱图，并核对刚才 §1.2.1 的手算结果：KU100 在 $60^\circ$ 处的实测宽带 ITD 为 **`0.505 ms`**（折合 `8.08` 样本 @ 16 kHz），恰好落在 Woodworth 高频射线理论（`0.488 ms`）与 Kuhn 低频绕射理论（`0.663 ms`）之间，直接印证了刚性头部的频变绕射色散！

![G02 仅双耳时间差 ITD 波形与语谱图](../assets/real_audio_clinic_v3/plots/g02_itd_only.webp)

![G02 仅双耳声级差 ILD 波形与语谱图](../assets/real_audio_clinic_v3/plots/g02_ild_only.webp)

![G02 ITD 与 ILD 一致协同完整 HRIR 波形与语谱图](../assets/real_audio_clinic_v3/plots/g02_synergy_right.webp)

![G02 ITD 与 ILD 线索冲突波形与语谱图](../assets/real_audio_clinic_v3/plots/g02_conflict.webp)

> **受控数值复算对照（旧版女声 G02）**：若需比对另一位女声说话人在同一人工头 $60^\circ$ 方位下的 ITD/ILD 拆解，可试听旧版对照组——[仅 ITD](../assets/real_audio_clinic/audio/g02_itd_only.wav)、[仅 ILD](../assets/real_audio_clinic/audio/g02_ild_only.wav)、[完整协同](../assets/real_audio_clinic/audio/g02_synergy_right.wav)与[线索冲突](../assets/real_audio_clinic/audio/g02_conflict.wav)（口径说明见[对照组说明](../assets/real_audio_clinic/NOTICE.txt)）。

**机器阵列不受听神经 $1.4\ \mathrm{kHz}$ 上限限制，却会在高频遭遇相位绕圈歧义（空间混叠）**。以 $f=2\ \mathrm{kHz}$ 持续纯音为例，周期 $T=500\ \mu\mathrm{s}$；在间距 $17.5\ \mathrm{cm}$ 的自由场双麦上，物理时差范围是 $[-510,+510]\ \mu\mathrm{s}$。

比较 **$\tau_1=+450\ \mu\mathrm{s}$（右大角）与 $\tau_2=-50\ \mu\mathrm{s}$（左小角）**：两者都在合法范围内，却相差整整一个周期 $500\ \mu\mathrm{s}$，算出的相位差分别为 $+324^\circ$ 与 $-36^\circ$——恰好差一圈 $360^\circ$，单频根本分不清左右！只有叠加宽带低频分量（如 $1\ \mathrm{kHz}$ 下两者分别为 $+162^\circ$ 与 $-18^\circ$）、缩小麦距或用非均匀排布才能解开（详见[第 3 章 §3.2](03_array-geometry.md#sec-3-2)）。

<a name="sec-1-2-3"></a>

#### 1.2.3 方向谱凹口与 HRTF 测量分解（CTF、DTF 与最小相位）

只靠左右两耳的一维时间差和声级差，在任意偏侧角都会出现**混淆锥（cone of confusion）**——绕双耳连线旋转的圆锥面上所有方向到双耳的 ITD 相同、ILD 也几乎一致，分不清前方、头顶与脑后。

人类破解前后与俯仰模糊靠的是外耳耳廓褶皱和头肩反射。当耳廓反射声比直达声多走半个波长（$\Delta l=\lambda/2$）时发生反相抵消，在 $6$～$10\ \mathrm{kHz}$ 频谱上切出随俯仰角移动的尖锐**谱谷（凹口）**（图 91，窄屏可[查看原图](../figures/fig91_cone_of_confusion_pinna.png)）：

![图91：双耳等时差混淆锥与耳廓谱形俯仰线索](../figures/fig91_cone_of_confusion_pinna.png)

读图 91 时左右对照：左图 `(a)` 的等 ITD 圆锥面上 `A（前方）`、`B（上方）` 与 `C（后方）` 程差相同，须靠微幅转头或频谱线索打破对称；右图 `(b)` 中俯仰角从 $-30^\circ$ 升至 $+30^\circ$，耳廓谱凹口随之从约 $6.2\ \mathrm{kHz}$ 移至 $10.2\ \mathrm{kHz}$。

**1. HRTF 测量归一化与公共/方向传递函数分解（CTF vs DTF）**

声学上用**头相关传递函数（HRTF）**统一封装头部、躯干与耳廓的复频域指纹：把声源位于方向 $(\theta,\phi)$ 时耳道口测得的复频响 $P_{L/R}(f,\theta,\phi)$ 除以移走人体后头心参考点的自由场复频响 $P_{\mathrm{ref}}(f)$，先约去扬声器偏音与公共距离衰减。但在不同方向实测的 $H_{L/R}(f,\theta,\phi)$ 中，仍混杂着与方向无关的耳道谐振与测量传声器染色。工程上跨全空间 $Q$ 个测量方向对对数幅度谱取平均，把 HRTF 进一步拆成**公共传递函数（CTF）**与**方向传递函数（DTF）**（综述见 [Middlebrooks 与 Green，1991](https://doi.org/10.1146/annurev.ps.42.020191.001031)）：

$$
\begin{aligned}
H_{L/R}(f,\theta,\phi) &= \frac{P_{L/R}(f,\theta,\phi)}{P_{\mathrm{ref}}(f)}, \\
\ln\left|H_{\mathrm{CTF},L/R}(f)\right| &= \frac{1}{Q}\sum_{q=1}^{Q}\ln\left|H_{L/R}(f,\theta_q,\phi_q)\right|, \\
H_{\mathrm{DTF},L/R}(f,\theta,\phi) &= \frac{H_{L/R}(f,\theta,\phi)}{H_{\mathrm{CTF},L/R}(f)}.
\end{aligned} \tag{1-13}
$$

剥离公共色彩 $H_{\mathrm{CTF}}$ 后，DTF 只保留纯方向相关的头影与耳廓谱形，在空间音频渲染与耳机均衡时能显著避免过度染色。

**2. 最小相位 + 纯延时分解与耳廓单反射凹口**

任何因果稳定的 HRIR 均可分解为**最小相位分量**（承载全部幅度、ILD 与耳廓谱凹口）与**全通纯延时分量**（承载宽带群延迟 ITD）之积；其中最小相位谱的相位由对数幅度谱的 **Hilbert 变换** $\mathcal{H}\{\cdot\}$（实倒谱因果加窗）唯一决定。若将耳廓高阶散射简化为幅度 $\alpha \in (-1,1)$、额外声程 $\Delta l$ 的单反射梳状滤波 $H_{\mathrm{pinna}}(f) = 1 + \alpha e^{-\mathrm{j}2\pi f\Delta l/c}$，则当 $\alpha > 0$（同相反射）时会在半波长奇数倍处切出谷深 $20\log_{10}(1-\alpha)$ 的谱凹口：

$$
\begin{aligned}
H_{L/R}(f,\theta,\phi) &\approx H_{\min,L/R}(f,\theta,\phi)\,e^{-\mathrm{j}2\pi f\,\tau_{L/R}(\theta,\phi)}, \\
\angle H_{\min,L/R}(f) &= -\mathcal{H}\!\left\{\ln\left|H_{L/R}(f)\right|\right\}, \qquad
\mathrm{ITD}(\theta,\phi) = \tau_L(\theta,\phi) - \tau_R(\theta,\phi), \\
f_m &= \frac{(2m+1)c}{2\Delta l}\quad(m = 0,1,2,\dots).
\end{aligned} \tag{1-14}
$$

例如正前方耳廓反射多走 $\Delta l = 2.1\ \mathrm{cm}$ 时，基阶凹口（$m=0$）落在 $f_0 = 343 / (2 \times 0.021) \approx 8.17\ \mathrm{kHz}$；声源抬高至 $\Delta l = 1.7\ \mathrm{cm}$ 时，凹口上移至约 $10.09\ \mathrm{kHz}$，与图 91(b) 的 $6$～$10\ \mathrm{kHz}$ 俯仰角移动规律一致。下面这张处理流程图总结了本节 G02 听诊台如何把实测 HRIR 拆成独立可调的最小相位与 ITD 通路：

```text
实测 HRIR_L,R --> 补零 FFT --> ln max(|H|,ε) --> IFFT 实倒谱加窗
(SADIE II 48k)    H_L, H_R     (防深凹口 log0)   w[0]=1, w[1..N/2-1]=2
                                                       |
 独立双耳听诊  <-- 最小相位 H_min_L/R (ILD & 耳廓凹口) <--+
 (ITD/ILD/冲突)<-- 超额相位 H/H_min 16x 互相关 (求 τ_L, τ_R)
```

![图222：HRTF 分解为 CTF、DTF 与最小相位加纯延时流程](../figures/fig222_hrtf_ctf_dtf_minphase_flow.png)

图 222 汇总了本节 HRTF 分解与双耳可调合成的两阶段流程。左侧剥离方向无关的公共传递函数 CTF 以保留纯方位线索 DTF，右侧经对数幅度 Hilbert 变换与超额相位互相关拆出最小相位滤波器和纯分数延时。

**失效边界**：单一纯音只占一根谱线、看不出凹口形状，必须依赖宽带声源或逐频复谱比值才能约去未知源谱（见练习 [E01-10](#e01-10)）。此外，在谷深超过 $20\ \mathrm{dB}$ 的极深耳廓凹口附近，真实 HRIR 可能存在单位圆外的非最小相位零点，导致超额相位略微偏离严格常数时延（实测 HRTF 坐标系换算见[第 3 章 §3.1.1](03_array-geometry.md#sec-3-1-1)）。

<a name="sec-1-2-4"></a>

#### 1.2.4 双耳映射到机器阵列与五大真实应用场景指标路由

在混响房间里，直达声后几毫秒到几十毫秒内墙壁反射接踵而至，人耳仍把声源定位在最先到达的直达方向，这称为**优先效应（Haas Effect）**（[Wallach 等，1949](https://doi.org/10.2307/1418275)；[Brown 等，2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4310855/)）。心理声学按反射滞后划分为三个经典时窗：小于 $1\ \mathrm{ms}$ 为**求和融合区**（两声合成偏移的单一虚像）；$1$～$35\ \mathrm{ms}$ 为**抑制主导区**（定位锁定先到直达声，反射仅增加丰满度与空间感）；超过 $50\ \mathrm{ms}$ 进入**分离回声区**（人耳听出独立回声）。把双耳五大物理现象一一映射到机器阵列，正好串起全书核心技术线：

| 双耳听觉现象 | 机器麦克风阵列中的对应问题 | 对应章节 |
|---|---|---|
| 双耳到达时间差（ITD） | 估计任意麦对的到达时间差（TDOA）并解算方向 | [§4.2](04_doa-estimation.md#sec-4-2) |
| 头部与耳廓散射遮挡 | 音箱圆柱壳体、屏幕边框与桌面反射改变幅相响应 | [§3.2](03_array-geometry.md#sec-3-2) |
| 头相关传递函数（HRTF） | 用统一坐标与实测/模型流形描述各阵元复响应 | [§3.1.1](03_array-geometry.md#sec-3-1-1)、[§14.5](14_spatial-wearable-arrays.md#sec-14-5) |
| 短延迟反射的优先效应 | 区分直达/早期反射与晚期混响尾，设计保护延迟 | [§2.4](02_basics-signal-model.md#sec-2-4)、[§7.1](07_wpe-dereverberation.md#sec-7-1) |
| 鸡尾酒会效应 | 融合空域自适应波束与时频语音分离提取目标人声 | 第 5 章、[§8.1](08_speech-separation.md#sec-8-1)、第 15 章 |

最后，不同真实终端对阵列通道数、噪声环境、混响时长与延迟预算的要求天差地别。下表汇总了五类代表性工业场景的典型工况与全书章节路由，方便你带着具体目标向下阅读：

| 真实应用场景 | 典型输入 SNR | 典型 $T_{60}$ | 常见通道数与形态 | 端到端延迟预算 | 核心物理与工程瓶颈 | 重点后续章节路由 |
|---|---|---|---|---|---|---|
| **智能音箱远场唤醒** | `-5～+15 dB`（含强外放回声） | `0.3～0.8 s` | 4～6 麦环形阵（直径 `6～9 cm`） | `30～100 ms` | 扬声器近距强回声（SER 可达 `-20 dB`）、360° 全向拾音与打断唤醒 | 第 4、5、6、7、10 章 |
| **会议室长桌拾音** | `0～+15 dB` | `0.4～1.2 s` | 6～16 麦线阵/圆阵或分布式多终端 | `50～200 ms`（离线转写可放宽） | 远距强混响、多人自然重叠发言、跨设备时钟频偏（SRO） | 第 5、7、8、13、15 章 |
| **车载座舱强噪语音** | `-10～+10 dB` | `0.05～0.15 s` | 2～8 麦顶棚/音区阵 | `15～40 ms` | 胎噪/风噪强低频相关噪、多音区串音隔离、车窗震动与强回声 | 第 3、5、6、10、11 章 |
| **AR 眼镜与 TWS 穿戴** | `-5～+15 dB` | `0.2～0.7 s` | 2～5 麦超小孔径 + 骨导/耳内麦 | **`4～12 ms`**（助听/通透红线） | 极小间距低频 $1/f^3$ 底噪、风噪、开放耳道梳状延迟与双耳线索坍缩 | 第 3、5、10、14 章 |
| **具身人形机器人自噪声** | **`-25～0 dB`** | `0.3～1.0 s` | 4～12 麦头部/躯干共形阵 | `20～50 ms` | 关节电机/风扇近距非平稳强自噪声、头部自转姿态变化与外壳散射 | 第 3、4、5、9、10、11 章 |

还要时刻确认最终交付对象是“机器识别器”还是“人类双耳”：语音识别前端通常输出单声道；助听器、智能眼镜等穿戴设备必须交付左右双耳两路输出，否则把同一路单声道灌进双耳会让耳间线索坍缩为零（双耳保线索波束详见[第 5 章 §5.5](05_beamforming.md#sec-5-5)与[第 14 章 §14.5](14_spatial-wearable-arrays.md#sec-14-5)）。下一章我们将从声传播时延出发，正式建立全书通用的阵列信号数学模型。

<a name="sec-1-3"></a>

### 1.3 本章练习

本章练习 `E01-01`～`E01-03` 对应[跨章空间练习脚本](../codes/chapters/ch00/cross_chapter/exercises_spatial.py)，`E01-04`～`E01-11` 对应[第 1 章配套实验脚本](../codes/chapters/ch01/chapter01_experiments.py)。两条命令均无需联网，在仓库根目录直接运行即可：

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_spatial
.venv/bin/python -m codes.chapters.ch01.chapter01_experiments
```

> **适用范围与复现提示**：下方习题附带的随仓合成 WAV（统一导出增益 `1`）仅作**受控数值复算对照**，用于隔离单变量时延错位、纯数字 ILD/ITD 标定与两抽头 FIR 谱形效应；真实物理录音主听诊请以本章开篇 G01 与 §1.2.2 G02 为准，详细实验参数见[音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

全部 11 道练习按先修门槛分为两层，初学者可先完成基础与核心练习，进阶题按对应跨章节点回做：

| 练习分层 | 题号范围 | 建议先修与定位 |
|---|---|---|
| **基础与核心练习** | `E01-01`～`E01-09` | 仅需[第 0 章关卡 1A](00_math-foundations.md#sec-0-1)，读完本章正文即可逐题手算并运行核验 |
| **★★ 进阶与跨章延伸练习** | `E01-10`、`E01-11` | `E01-10`（双抽头 FIR 方向谱形）需[第 0 章关卡 1B](00_math-foundations.md#sec-0-2-2)复相量基础；`E01-11`（硅麦 dBA 陷阱与 $1/f^3$ 差分低频预算）建议读完[第 3 章算例 3-3](03_array-geometry.md#sec-3-2-2)与[第 5 章 §5.4.1](05_beamforming.md#sec-5-4-1)后回做 |

<a id="e01-01"></a>

#### E01-01：四只麦不一定得到 6 dB

目标分量已经等幅对齐，四路零均值噪声的功率均为 $\mathbb{E}[v_m^2]=1$，任意两路不同通道噪声的相关系数均为 $\rho$（当 $m\ne\ell$ 时 $\mathbb{E}[v_m v_\ell]=\rho$）。对四路观测信号取等权平均，分别计算 $\rho=0$、$0.5$、$1$ 时的输出噪声功率与相对单麦的 SNR 改善量，并解释为什么四路完全相同的噪声无法靠平均消除。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-01">
<summary>查看思路提示与独立解答（卷三 · E01-01）</summary>

- **思考切入点**：将四路等权平均的噪声总方差按式(1-5)展开为 $4$ 个对角自方差项与 $12$ 个跨通道协方差项（得 $(1+3\rho)/4$），再依次代入 $\rho=0,0.5,1$ 对比输出底噪与 SNR 增益。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-01](../solutions/exercises/ch01.md#e01-01)
</details>

<a id="e01-02"></a>

#### E01-02：更轻的声音是否一定更干净

对长度为 4 的序列 $[0,1,0,-1]$ 整体乘以缩放系数 $0.5$，计算缩放前后的均方功率比与电平变化（dB）。如果一段带噪语音里的目标分量与噪声分量同时乘以 $0.5$，信噪比会提高吗？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-02">
<summary>查看思路提示与独立解答（卷三 · E01-02）</summary>

- **思考切入点**：先用式(1-1)算出缩放前后的均方功率并按 $10\log_{10}$ 换算电平变化，再把公共因子 $0.5^2$ 代入式(1-2)分子分母检验是否约消。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-02](../solutions/exercises/ch01.md#e01-02)
</details>

<a id="e01-03"></a>

#### E01-03：噪声较大的麦应当占多少权重

两路信号中的目标分量已经对齐且幅度相同，零均值加性噪声跨通道互不相关，噪声均方功率分别为 $P_{v_1}=1$ 与 $P_{v_2}=4$。现用实权重 $w_1, w_2$ 作线性组合 $y = w_1 x_1 + w_2 x_2$，并施加目标无失真约束 $w_1 + w_2 = 1$。先计算等权平均（$w_1=w_2=0.5$）时的输出噪声功率，再求使输出噪声功率达到最小的权重分配。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-03">
<summary>查看思路提示与独立解答（卷三 · E01-03）</summary>

- **思考切入点**：由 $w_2=1-w_1$ 将输出噪声功率 $w_1^2 P_{v_1}+w_2^2 P_{v_2}$ 化为关于 $w_1$ 的一元二次函数，对 $w_1$ 求导（或配方）即可得到反比于噪声功率的最优权重。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-03](../solutions/exercises/ch01.md#e01-03)
</details>

<a id="e01-04"></a>

#### E01-04：短记录里的交叉项为什么不能丢

给定两路长度为 4 的确定性序列 $v_1=[1,1,-1,-1]$、$v_2=[1,-1,1,-1]$。先取全部 4 个样本，再只截取前 3 个样本，分别按式(1-1)直接计算（不减样本均值）各路均方 $P_1, P_2$、逐样本乘积均值 $C_{12}$ 以及两路等权平均序列的输出均方。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-04">
<summary>查看思路提示与独立解答（卷三 · E01-04）</summary>

- **思考切入点**：按恒等式 $P_{(v_1+v_2)/2}=\frac{1}{4}(P_1+P_2+2C_{12})$ 分别核算 $4$ 点与前 $3$ 点样本，观察截断后有限样本交叉乘积均值 $C_{12}$ 为何不再为零。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-04](../solutions/exercises/ch01.md#e01-04)
</details>

<a id="e01-05"></a>

#### E01-05：差一个采样点，为什么高频损失更大

设采样率 $f_s = 16000\ \mathrm{Hz}$，两路无噪等幅正弦目标信号分别为 $s[n]$ 和晚到 1 个采样点的 $s[n-1]$（残余未对齐时差 $1/f_s = 62.5\ \mu\mathrm{s}$）。若不做时延补偿直接将两路等权平均，分别计算频率 $f = 1\ \mathrm{kHz}$ 和 $f = 4\ \mathrm{kHz}$ 时目标幅度与均方功率的变化。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-05">
<summary>查看思路提示与独立解答（卷三 · E01-05）</summary>

- **思考切入点**：先计算单采样点时延在不同频率上对应的相位差 $2\pi f\Delta t$，再看同相叠加因子 $\cos(\pi f\Delta t)$ 随频率的衰减。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-05](../solutions/exercises/ch01.md#e01-05)
</details>

<a id="e01-06"></a>

#### E01-06：有头部与没有头部，时差能差多少

利用式(1-11) Woodworth 高频球头模型与式(1-12)自由场无遮挡双点模型（可对照式(1-10) Kuhn 低频模型），取 $a=0.0875\ \mathrm{m}$（双点间距 $2a=0.175\ \mathrm{m}$）、声速 $c=343\ \mathrm{m/s}$，分别计算方位角 $0^\circ$、$1^\circ$、$30^\circ$、$90^\circ$ 处的理论 ITD，说明左侧负角度的符号规律，并换算球头正侧面最大时差在 $16\ \mathrm{kHz}$ 采样率下折合多少个采样点间隔。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-06">
<summary>查看思路提示与独立解答（卷三 · E01-06）</summary>

- **思考切入点**：先将角度换算为弧度分别代入 Woodworth 球头绕射式(1-11)与自由场式(1-12)对比时差增量（并与 Kuhn 低频式(1-10)比较），再乘以 $16\ \mathrm{kHz}$ 采样率折算采样点间隔。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-06](../solutions/exercises/ch01.md#e01-06)
</details>

<a id="e01-07"></a>

#### E01-07：混合总功率能告诉我们多少信噪比

先固定长度为 4 的目标序列 $s=[1,-1,1,-1]$，分别叠加三种已知的干扰序列：$v=[1,1,-1,-1]$、$v=s$、$v=-s$。对每种组合计算 $P_s$、$P_v$、逐点乘积均值 $C_{sv}$ 与混合波形 $x=s+v$ 的总均方功率 $P_x$：当三种情况的分量信噪比都是 $0\ \mathrm{dB}$ 时，混合波形的总功率一定相同吗？

反过来，如果只给你观测到的混合波形 $x=[2,0,-2,0]$，甲方案声明 $s=x/2$、$v=x/2$，乙方案声明 $s=3x/4$、$v=x/4$：两种分解相加都能还原出同一个 $x$ 吗？它们算出的信噪比一样吗？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-07">
<summary>查看思路提示与独立解答（卷三 · E01-07）</summary>

- **思考切入点**：展开混合功率 $P_x=P_s+P_v+2C_{sv}$ 核对三种干扰的交叉项差异，再反向检验由单一混合波形 $x=s+v$ 拆分出 $(s,v)$ 时存在无穷多组解。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-07](../solutions/exercises/ch01.md#e01-07)
</details>

<a id="e01-08"></a>

#### E01-08：左右相差一半幅度，ILD 是多少

采用本章“右耳减左耳”的符号约定。在同一时间窗口和同一幅度标定下，测得右通道均方根幅度为 $A_R = 0.4$，左通道均方根幅度为 $A_L = 0.2$。先分别从幅度比和功率比两条路径计算 ILD；再计算两路同时乘以 $0.5$、以及仅将右通道乘以 $0.5$ 后的 ILD；最后结合下方五条受控数值复算对照音频检验：右耳先听到与右耳更响必须同时出现吗？

受控数值复算对照（随仓合成 PCM，按顺序对听）：

- [参考：同相同幅](../codes/chapters/ch01/binaural_audio/reference.wav)
- [仅改变时间差](../codes/chapters/ch01/binaural_audio/itd_only.wav)
- [仅改变声级差](../codes/chapters/ch01/binaural_audio/ild_only.wav)
- [两种线索同向](../codes/chapters/ch01/binaural_audio/consistent.wav)
- [两种线索相反](../codes/chapters/ch01/binaural_audio/conflicting.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch01/binaural_audio/MANIFEST.json)。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-08">
<summary>查看思路提示与独立解答（卷三 · E01-08）</summary>

- **思考切入点**：按右减左约定分别用幅度比 $20\log_{10}(A_R/A_L)$ 与功率比 $10\log_{10}(A_R^2/A_L^2)$ 核算 ILD，再对照两路同步缩放与仅缩放右路的结果，并结合五段双声道音频检验时间差与声级差的独立性。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-08](../solutions/exercises/ch01.md#e01-08)
</details>

<a id="e01-09"></a>

#### E01-09：保持目标不变，为什么自噪声还会被放大

设双麦已对齐输入为 $x_1 = s + v_1$、$x_2 = s + v_2$，目标功率 $P_s > 0$；两路自噪声零均值、跨通道互不相关（$\mathbb{E}[v_1 v_2]=0$）且均为单位功率（$\mathbb{E}[v_1^2]=\mathbb{E}[v_2^2]=1$）。分别采用两组实权重 $(w_1, w_2) = (0.5, 0.5)$ 与 $(w_1, w_2) = (2, -1)$ 作加权求和，计算各自的目标响应、输出噪声功率、线性 WNG 与对数 $\mathrm{WNG}_{\mathrm{dB}}$，并解释为什么引入负权重不会让噪声功率相减变小。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-09">
<summary>查看思路提示与独立解答（卷三 · E01-09）</summary>

- **思考切入点**：分别核算两组权重的目标和 $w_1+w_2$ 与独立底噪输出功率 $w_1^2+w_2^2$，注意负权重取平方后仍贡献正功率，从而导出 $\mathrm{WNG}=|w_1+w_2|^2/(w_1^2+w_2^2)$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-09](../solutions/exercises/ch01.md#e01-09)
</details>

<a id="e01-10"></a>

#### E01-10：源谱改变，双耳声级差会怎样改变

> **[★★ 进阶选读]**：本题用到复数相量与频域响应，建议配合[第 0 章 §0.2.2（关卡 1B）](00_math-foundations.md#sec-0-2-2)阅读。

与 E01-08 的平坦增益不同，现于 $f_s = 16000\ \mathrm{Hz}$ 下固定左右通道的一对两抽头有限冲激响应（FIR）滤波器 $h_L=[1, 0.5]$、$h_R=[1, -0.5]$，即 $y_L[n]=s[n]+0.5s[n-1]$ 与 $y_R[n]=s[n]-0.5s[n-1]$，先后输入两条 $1\ \mathrm{kHz} + 7\ \mathrm{kHz}$ 双音源：

- **等幅源谱 `flat`**：$1\ \mathrm{kHz}$ 与 $7\ \mathrm{kHz}$ 正弦峰值幅度均为 $(0.1, 0.1)$；
- **倾斜源谱 `tilted`**：两音峰值幅度改为 $(0.12, 0.04)$（低频更强、高频更弱）。

请完成三项求解：（1）推导 $H_L(f), H_R(f)$，并计算 $1\ \mathrm{kHz}$ 与 $7\ \mathrm{kHz}$ 两处的逐频右减左 $\mathrm{ILD}(f)$ 与 $\mathrm{IPD}(f)$；（2）分别计算 `flat` 与 `tilted` 的全频带均方功率与全带总 $\mathrm{ILD}$，说明为何逐频线索不变而全带总 $\mathrm{ILD}$ 显著偏移；（3）指出逐频复比约去源谱时的两类零点失效边界。

受控数值复算对照（随仓合成 PCM，按顺序对听）：

- [等幅源谱单声道输入](../codes/chapters/ch01/spectral_audio/flat_source.wav)
- [等幅源谱双声道滤波输出](../codes/chapters/ch01/spectral_audio/flat_stereo.wav)
- [倾斜源谱单声道输入](../codes/chapters/ch01/spectral_audio/tilted_source.wav)
- [倾斜源谱双声道滤波输出](../codes/chapters/ch01/spectral_audio/tilted_stereo.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch01/spectral_audio/MANIFEST.json)。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-10">
<summary>查看思路提示与独立解答（卷三 · E01-10）</summary>

- **思考切入点**：先写出两抽头 FIR 复频响 $H_{L,R}(f)=1\pm 0.5e^{-\mathrm{j}2\pi f/f_s}$ 求出 $1\ \mathrm{kHz}$ 与 $7\ \mathrm{kHz}$ 的逐频 ILD/IPD，再将两频分量按各自源谱功率加权求和比较全带 ILD，并排查 $S(f)=0$ 或 $H_L(f)=0$ 的除零边界。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-10](../solutions/exercises/ch01.md#e01-10)
</details>

<a id="e01-11"></a>

#### E01-11：硅麦 dBA 信噪比陷阱与差分低频自噪声预算

> **[★★ 进阶选读]**：本题连接了[§1.1.7](#sec-1-1-7)的 A 计权表与小孔径差分均衡，建议读完[第 3 章算例 3-3](03_array-geometry.md#sec-3-2-2)与[第 5 章 §5.4.1](05_beamforming.md#sec-5-4-1)后再回做。

硬件选型常遇到“标称 $\mathrm{dB(A)}$ 更高的硅麦装上小孔径阵列反而更吵”的反转现象，参考实现见[空间相干与 A 计权核心模块](../codes/chapters/ch01/core/spatial_coherence_and_dba.py)中的 `iec61672_a_weighting` 与 `differential_1f_noise_budget`。

设甲款硅麦（`Mic A`）的未计权自噪声功率谱平坦，为 $S_A(f) = S_0$；乙款硅麦（`Mic B`）高频热噪声减半，但带有拐点 $f_{\mathrm{c}} = 1000\ \mathrm{Hz}$ 的 $1/f$ 闪烁噪声，即 $S_B(f) = 0.5\,S_0(1 + 1000/f)$。请完成三项核算：

1. 计算两款硅麦在 $100\ \mathrm{Hz}$ 处的未计权底噪比；
2. 在 $[50, 8000]\ \mathrm{Hz}$ 宽带语音网格（步长 $10\ \mathrm{Hz}$，共 $796$ 点）上计算两款的 A 计权总底噪功率比，并与 IEC 61672-1 的 $[20, 20000]\ \mathrm{Hz}$ 全音频带结果对照；
3. 将两只同类硅麦组成间距 $d = 1\ \mathrm{cm}$ 的端射一阶差分阵（$c = 343\ \mathrm{m/s}$），推导无失真均衡后的输出自噪声谱，并比较 $[100, 4000]\ \mathrm{Hz}$ 内连续渐近积分与 $10\ \mathrm{Hz}$ 离散求和下的乙款相对甲款底噪代价。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-11">
<summary>查看思路提示与独立解答（卷三 · E01-11）</summary>

- **思考切入点**：先按式(1-9)的 IEC 61672-1 曲线对两款硅麦自噪声谱做 A 计权积分，再乘以一阶差分均衡器的低频 $1/f^2$ 功率放大因子（使 $1/f$ 闪烁噪声变为 $1/f^3$）核算语音频带总底噪。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-11](../solutions/exercises/ch01.md#e01-11)
</details>

---

> 📄 本篇信息：编号配图 7 张 + 听诊室实测图谱 7 张 ｜ [回首页](00_overview.md)
