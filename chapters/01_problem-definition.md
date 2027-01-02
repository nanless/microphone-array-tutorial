🌐 **简体中文** ｜ [English](../chapters_en/01_problem-definition.md)

> 第 1 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 0 章](00_math-foundations.md) ｜ 下一篇：[第 2 章](02_basics-signal-model.md) · 数学预备：[第 0 章关卡 1A](00_math-foundations.md#sec-0-1)

---

## 1. 从一个生活场景出发：问题定义

> **章首导航**
> - **按基础直跳**：**零基础读者**请先花 30 秒听完下方 G01 听诊室样本，再顺读 §1.1～§1.2（标 `[★★ 进阶选读]` 的 §1.1.5 首遍可跳过）；**语音 / DSP 邻域工程师**可直跳 [§1.1.5](#sec-1-1-5)（硅麦 `dB(A)` 低频盲区）、[§1.1.6](#sec-1-1-6)（四麦 +6 dB 与微玩具）与 [§1.2.2](#sec-1-2-2)（双耳绕圈歧义）。
> - **三档参考耗时**：速览 **15 分钟**（听 G01/G02 + 抓核心图与结论）｜ 精读 **45 分钟**（手算全部算例与公式）｜ 动手 **75 分钟**（跑通 Toy 01 与基础习题 `E01-01`～`E01-09`）。
> - **跨章接力棒**：承接[入门前哨](00a_quickstart.md)的两麦直觉与[第 0 章关卡 1A](00_math-foundations.md#sec-0-1)的分贝/方差预备；本章讲透多麦对齐降噪的物理账本与人类双耳定位机制；下一站[第 2 章](02_basics-signal-model.md)将把“到达有先有后”正式写成频域导向矢量与 STFT 信号模型。

### 开篇 30 秒实听：先用耳朵听懂“为什么要对齐”

在看任何公式前，先戴上耳机调低音量，按顺序对比下面三段 16 kHz 普通话男声 4 麦加噪实声测试样本（**真实音频听诊室 G01**，同组共用同一导出增益）。本组样本由真实单麦人声经几何时延传播并混合真实环境与房间底噪构成，数据署名与许可见[听诊室数据说明](../assets/real_audio_clinic/NOTICE.txt)：

| 试听音频（G01 · 同组共增益） | 实测 SNR | 2～6 kHz 目标高频变化 | 直观听感与物理对照 |
|---|---:|---:|---|
| 1. [单麦原始混合（+2.5 dB）](../assets/real_audio_clinic/audio/g01_single_mic.wav) | `+2.50 dB` | `0.00 dB`（基准） | 普通话男声混入稳态房间与宽带环境嘶声，背景底噪清晰可闻 |
| 2. [未对齐 4 麦直接相加（高频发闷）](../assets/real_audio_clinic/audio/g01_unaligned_4mic.wav) | `+6.63 dB` | **`-12.58 dB`** | 未补偿 48° 斜入射到达时差直接相加，底噪略降，但 2～6 kHz 齿音相消发闷 |
| 3. [精确对齐 4 麦相加（清晰降噪）](../assets/real_audio_clinic/audio/g01_aligned_4mic.wav) | **`+7.32 dB`** | `0.00 dB`（保真） | 先补偿各路几何时延再平均，人声高频完整保真，整体信噪比净增 `+4.82 dB` |

把第 2 段和第 3 段来回切换，一耳朵就能听出核心规律：不先对齐时间差就直接把多只麦克风相加，人声高频会像蒙了一层厚布（损失 $12.58\ \mathrm{dB}$）；先对齐再平均，才能在压低环境底噪的同时保住清晰咬字。整章内容就围绕这 30 秒听感展开，把背后的功率账本、器件标尺与双耳机理一步步算明白。

<a name="sec-1-1"></a>

### 1.1 任务定义与理想阵列收益

<a name="sec-1-1-1"></a>

#### 1.1.1 客厅里的远距离语音问题

想象你坐在客厅沙发上，对 3 米外的智能音箱说“今天天气怎么样”。近讲通话时嘴唇离手机麦克风只有几厘米，直达语音远强于周围杂音；拉开到 3 米后，直达声明显衰减，音箱必须同时面对五类性质不同的干扰：

1. **环境背景噪声**：空调风声、窗外车流或冰箱嗡鸣，从四面八方持续进入麦克风。
2. **房间混响**：每个音节经墙面、地板和天花板反复反射后分批到达，长尾音叠在后续音节上使咬字变糊。
3. **旁向干扰说话人**：家人交谈或电视新闻播报。它们同样具备自然语音的谐波与共振峰，仅靠“检测有没有人声”无法分辨谁是唤醒者。
4. **麦克风自噪声**：传感器振膜热运动与前置电路产生的电子底噪。即便放进消声室依然存在，若算法用大幅值正负权重相减，还会把这层底噪显著放大。
5. **设备自身播放回声**：音箱播歌时扬声器声音灌入自身麦克风，强度常比远方人声高十几到几十分贝；但音箱内部握有即将播放的数字参考信号。

下图把这五类干扰与全书后续章节的前端任务放进同一张客厅平面图（窄屏设备可点击[查看图 90 原图](../figures/fig90_cocktail_party_tasks.png)）：

![图90：客厅远场语音交互场景与五大前端处理任务](../figures/fig90_cocktail_party_tasks.png)

顺着图 90 的编号框就能对上全书路线：锁定目标直达声来向与轨迹，对应框 ① **声源定位与追踪（第 4、9 章）**；定向拾取目标并压制旁侧干扰，对应框 ② **波束形成（第 5 章）**与框 ④ **语音分离（第 8 章）**；削弱晚期混响拖尾，对应框 ③ **去混响 WPE（第 7 章）**；抵消本机回放泄漏，对应框 ⑤ **回声消除 AEC（第 6 章）**。传感器自噪声与多路同步失配则贯穿第 3、10、11 章。

单只麦克风只能记录空间中一个点的声压变化，把四面八方的声音叠成一条一维波形。受人类双耳启发，机器改用**一组同步采样的麦克风**在空间不同位置同时观测：同一声源到达各阵元的传播时间、幅度衰减和散射响应都会随方向规律变化（3 米处球面波能否近似为平面波，见[第 2 章 §2.2](02_basics-signal-model.md#sec-2-2)）。

这里特意强调**同步采样**，是因为空间时差极其细微。室温声速约 $343\ \mathrm{m/s}$，声波走过 $2.14\ \mathrm{cm}$ 只需 $62.5\ \mu\mathrm{s}$，恰好等于 $16\ \mathrm{kHz}$ 采样率下的 1 个采样点间隔。只有所有麦克风共享同一采样时钟、相同下标对应同一物理时刻，通道错位才真实反映路程差；未校准的时钟漂移或缓冲错位会直接污染方向估计，甚至在相加时抵消高频语音（见练习 [E01-05](#e01-05)）。

<a name="sec-1-1-2"></a>

#### 1.1.2 空间处理的三项任务

拿到同步多通道录音后，围绕“空间方向”通常分工完成三项任务：

| 任务 | 生活类比 | 输入 → 输出 | 核心评价焦点 |
|---|---|---|---|
| **声源定位** | 闭眼听是谁在哪个方位喊你 | 多路音频 → 候选方向角（或空间坐标） | 角度误差；空间谱峰高只反映相位吻合度，并非真实概率 |
| **波束形成** | 把听觉注意力对准目标说话人 | 多路音频 + 目标角 → 单路（或双耳）增强音频 | 目标保真度与旁向噪声压制量 |
| **声源追踪** | 边听边转头跟随走动的人 | 逐帧方向观测 → 连续平滑轨迹与速度 | 漏跟率、轨迹平滑度与多人身份切换 |

实际系统中，定位与追踪常为波束形成提供实时指向角，但三者验收必须分开考核：波束输出声音更响，并不说明定位找得更准。

单纯依靠空间方向选择也有明确边界。若目标说话人与电视恰好排在相对阵列的同一条视线上，两者到达各麦的时差几乎相同，远场方向波束无法拆开它们；而且任何有限尺寸阵列都像手电筒一样有一定主瓣张角（见[第 2 章 §2.6](02_basics-signal-model.md#sec-2-6)），紧挨目标角度的邻近干扰仍会漏进一部分。本机播放回声、晚期混响与同向多人重叠语音，则分别交由第 6～8 章处理。

<a name="sec-1-1-3"></a>

#### 1.1.3 先分清音量、功率与信噪比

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
> - **背下四个锚点**：功率 $\times 2 \approx +3.01\ \mathrm{dB}$，功率 $\times 4 \approx +6.02\ \mathrm{dB}$；幅度 $\times 2 \Rightarrow$ 功率 $\times 4 \approx +6.02\ \mathrm{dB}$；功率 $\times 10 = +10\ \mathrm{dB}$。
> - **独立噪声方差相加法则**：两路零均值、互不相关的噪声 $v_1,v_2$ 相加，交叉项平均抵消，**方差（功率）直接相加**：$\operatorname{Var}(v_1+v_2)=\sigma_1^2+\sigma_2^2$；幅度乘常数 $c$ 时，方差乘 $c^2$。
> - **10 秒口算检验**：4 路独立噪声每路方差为 $1$，直接相加总方差为 $1+1+1+1=4$（$+6.02\ \mathrm{dB}$）；再除以 $4$ 取等权平均，每路乘 $1/4$ 使方差乘 $(1/4)^2=1/16$，总方差缩为 $4/16 = 0.25$（降为四分之一，$-6.02\ \mathrm{dB}$）！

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

#### 1.1.4 传声器物理特性与人声语音频带

**1. 全向（声压型）与指向性（声压梯度型）传声器**

消费电子里最常见的 MEMS 硅麦属于**声压型传声器**：振膜背面是密闭背腔（仅留微小静压平衡孔），正面感应单点标量声压。只要封装尺寸远小于波长，它对四面八方几乎等灵敏，呈**全向**响应；正因单颗硅麦不挑方向，设备才需要把多颗硅麦拉开间距组成阵列。

另一类**声压梯度型传声器**让声波同时作用于振膜前后两面，驱动力来自两侧声压差。就像海面上的小浮标感受浪面坡度：低频长波跨越毫米级振膜时坡度平缓、压差极小，高频短波坡度陡峭、压差增大。设波长 $\lambda=c/f$ 的余弦波以与振膜法线夹角 $\theta$ 入射，两面声程差 $\Delta s=\Delta x\cos\theta$、相位差 $\Delta\phi=2\pi(\Delta x/\lambda)\cos\theta$。在 $\Delta x\ll\lambda$ 下展开两面声压之差并取小角近似 $\sin(\Delta\phi/2)\approx\Delta\phi/2$：

$$
\begin{aligned}
\Delta p(t) &= p_0\cos(\omega t) - p_0\cos(\omega t - \Delta\phi) \\
&= -2p_0\sin\!\left(\frac{\Delta\phi}{2}\right)\sin\!\left(\omega t - \frac{\Delta\phi}{2}\right) \\
&\approx -p_0\,\frac{2\pi\Delta x}{\lambda}\cos\theta\;\sin\!\left(\omega t - \frac{\Delta\phi}{2}\right).
\end{aligned}
$$

压差幅值满足 $\Delta p \propto (\Delta x/\lambda)\cos\theta \propto f\cos\theta$，这造就了天然的 $\cos\theta$ “8 字形”双向指向，也带来低频随频率滚降的代价。把全向声压响应（$1$）与均衡后的梯度响应（$\cos\theta$）等比相加，就得到经典的**心形（cardioid）**指向 $1+\cos\theta$：前方 $0^\circ$ 相加得 $2$ 最响，侧面 $90^\circ$ 得 $1$，后方 $180^\circ$ 得 $0$ 抵消。不过双面开口易受风噪和近讲低频隆起影响，紧凑阵列仍以全向硅麦为主。

**2. 声压标尺加减法：灵敏度、dBFS 与过载点（AOP）**

声学以人耳听阈 $p_0=20\ \mu\mathrm{Pa}$ 为 $0\ \mathrm{dB\ SPL}$：安静卧室约 $30\ \mathrm{dB\ SPL}$，正常交谈约 $60\ \mathrm{dB\ SPL}$，有效声压 $1\ \mathrm{Pa}$ 对应约 **$94\ \mathrm{dB\ SPL}$**（行业通用校准基准），$120\ \mathrm{dB\ SPL}$ 逼近人耳痛阈。数字端则以 **$0\ \mathrm{dBFS}$** 为不削波天花板，正常数字电平全为负数。

读硅麦规格书不必死背公式，在脑海里竖起声压标尺做三步加减即可。以一款常见数字硅麦为例，其灵敏度为 $-26\ \mathrm{dBFS}\ @\ 94\ \mathrm{dB\ SPL}$、信噪比为 $65\ \mathrm{dB(A)}$：

1. **钉基准**：外界 $94\ \mathrm{dB\ SPL}$ 对应数字 $-26\ \mathrm{dBFS}$；
2. **找天花板**：往上还有 $26\ \mathrm{dB}$ 余量撞到 $0\ \mathrm{dBFS}$，故满刻度声压为 $94 + 26 = 120\ \mathrm{dB\ SPL}$；
3. **找噪声底**：从 $94\ \mathrm{dB\ SPL}$ 往下扣 $65\ \mathrm{dB(A)}$，等效输入自噪声底（EIN）为 $94 - 65 = 29\ \mathrm{dB(A)\ SPL}$。

写成通用线性标尺即 $L_{\mathrm{dBFS}} = L_{\mathrm{SPL}} - 94 + S_{\mathrm{dBFS}}$、$L_{\mathrm{SPL,FS}} = 94 - S_{\mathrm{dBFS}}$。硬件选型还要核对**声学过载点（AOP）**——波形削顶导致总谐波失真（THD）达到 $10\%$ 时的声压上限，常见于 $120$～$135\ \mathrm{dB\ SPL}$。音箱大音量播歌时若声压逼近 AOP，振膜和前放会剧烈非线性削波，导致第 6 章的线性回声消除失效。

**3. 人声语音频带与采样率基准**

成人浊音基频 $F_0$ 约在 $85$～$255\ \mathrm{Hz}$；决定元音和主要可懂度的声道共振峰集中在 $0.3$～$3.4\ \mathrm{kHz}$；区分“s/sh/f”等清辅音的能量延伸至 $4$～$8\ \mathrm{kHz}$。按奈奎斯特采样定理，采样率 $f_s$ 最高无失真覆盖 $f_s/2$：电话语音用 $8\ \mathrm{kHz}$（至 $4\ \mathrm{kHz}$），语音识别前端与本书多数算例用 **$16\ \mathrm{kHz}$**（至 $8\ \mathrm{kHz}$），视频会议与空间音频常用 $48\ \mathrm{kHz}$。

<a name="sec-1-1-5"></a>

#### 1.1.5 器件手册的 dBA 信噪比与低频自噪声陷阱 [★★ 进阶选读]

> **选读导引**：初次阅读可先跳至 [§1.1.6](#sec-1-1-6) 看四麦同相叠加 +6 dB 的核心机理；做硅麦选型或小孔径差分低频底噪预算时再回读本节。

硅麦规格书常标称“$\mathrm{SNR}=65\ \mathrm{dB(A)}$”，其分母是把自噪声功率谱先乘上 IEC 61672-1 的 **A 计权**曲线再在 $20\ \mathrm{Hz}$～$20\ \mathrm{kHz}$ 积分。A 计权模仿人耳安静等响度曲线，以 $1\ \mathrm{kHz}$ 为 $0\ \mathrm{dB}$ 基准，对低频施加了很深的衰减：

| 频率 $f$ | A 计权相对增益 $A(f)$ | 线性功率权重 $g_{\mathrm{A}}^2(f)$ | 计入标称底噪的功率比例 |
|---|---|---|---|
| $50\ \mathrm{Hz}$ | $-30.27\ \mathrm{dB}$ | $0.000939$ | 约 $0.094\%$ |
| $100\ \mathrm{Hz}$ | $-19.14\ \mathrm{dB}$ | $0.012182$ | 约 $1.22\%$ |
| $200\ \mathrm{Hz}$ | $-10.85\ \mathrm{dB}$ | $0.082298$ | 约 $8.23\%$ |
| $500\ \mathrm{Hz}$ | $-3.25\ \mathrm{dB}$ | $0.473405$ | 约 $47.3\%$ |
| $1000\ \mathrm{Hz}$ | $0.00\ \mathrm{dB}$ | $1.000000$ | $100\%$（归一化基准） |
| $2500\ \mathrm{Hz}$ | $+1.27\ \mathrm{dB}$ | $1.339883$ | 约 $134\%$ |

下图把人声长时谱（LTASS）、硅麦自噪声谱与 A 计权曲线画在一起，一眼看清低频盲区（窄屏设备可点击[查看图 134 原图](../figures/fig134_speech_band_mems_aweight.png)）：

![图134：人声语音频带、MEMS 底噪谱与 A 计权低频盲区对照](../figures/fig134_speech_band_mems_aweight.png)

读图 134 时对照左右两图：左图 `(a)` 中蓝色人声长时谱（LTASS）在 $80\ \mathrm{Hz}$ 以下向 $20\ \mathrm{Hz}$ 自然滚降，清晰分出基频 $F_0$、元音共振峰与清辅音三段；红色硅麦未计权自噪声因电路 $1/f$ 闪烁噪声与背腔热噪声（[Kim 与 Hall，2014](https://doi.org/10.1121/1.4871181)）在低频持续抬升，却被绿色虚线 A 计权压成“表观很安静”。右图 `(b)` 给出准确衰减刻度：$100\ \mathrm{Hz}$ 跌至 $-19.1\ \mathrm{dB}$（仅计入 $1.2\%$ 功率），$50\ \mathrm{Hz}$ 更跌至 $-30.3\ \mathrm{dB}$。

单麦直录给人耳听时，A 计权排序大致贴合主观感受；但装进小孔径差分阵列后，后端均衡器必须大幅拉升低频，原本被 $\mathrm{dB(A)}$ 藏住的低频 $1/f$ 底噪会被急剧放大。以练习 [E01-11](#e01-11) 为例：乙款硅麦手册读数领先甲款 $+1.91\ \mathrm{dB(A)}$，装进 $1\ \mathrm{cm}$ 端射一阶差分阵后，$100$～$4000\ \mathrm{Hz}$ 语音频带输出底噪反而比甲款恶化 $+5.02\ \mathrm{dB}$，里外反转近 $7\ \mathrm{dB}$。选型时建议直接向厂商索取未计权底噪谱曲线。

<a name="sec-1-1-6"></a>

#### 1.1.6 从求和到平均：四麦的 6 dB 怎样得到

现在亲手算清开篇听诊室 G01 背后的账：把四只麦克风对齐再相加平均，为什么能在理想独立底噪下净赚 $+6\ \mathrm{dB}$？先看两个生活画面：一是**合唱团齐唱**，四位歌手卡准同一节拍时歌声叠成 4 倍响，各自零星的换气杂音彼此错开不会同步叠高；二是**手机夜景多帧降噪**，连拍照片对齐建筑后取平均，静止楼房保持锐利，各帧随机跳动的噪点互相抵消。

先看下面这张直觉图，把“4 倍人声 vs 2 倍底噪”的波形落差直接印在脑海里（窄屏设备可点击[查看图 184 原图](../figures/fig184_four_mic_snr_intuition.png)）：

![图184：为什么 4 麦叠加能赚 +6 dB：同相人声 4 倍幅值对照独立底噪仅 2 倍幅值](../figures/fig184_four_mic_snr_intuition.png)

顺着图 184 上下两排对比：左上 `(a)` 的 4 路对齐人声步调完全一致，相加后在左下 `(c)` 叠成 $4\times$ 幅值（功率暴涨 $16\times$）；右上 `(b)` 的 4 路独立底噪正负随机打架，相加后在右下 `(d)` 均方根幅值仅涨到约 $2\times$（功率仅涨 $4\times$）。信号功率涨 $16$ 倍、噪声功率只涨 $4$ 倍，一除净赚 $4$ 倍信噪比，即 $10\log_{10}4 \approx +6.02\ \mathrm{dB}$。

展开一般 $M$ 通道公式前，先拿两条 4 点序列手算一次，亲眼看见“交叉项抵消”怎么发生：设两路独立噪声为 $v_1=[1,1,-1,-1]$、$v_2=[1,-1,1,-1]$，单路均方功率都是 $(1+1+1+1)/4=1$。直接相加得 $v_1+v_2=[2,0,0,-2]$，均方功率为 $(4+0+0+4)/4=2$，正好等于两路功率相加 $1+1=2$——因为逐点交叉乘积 $v_1[n]v_2[n]=[1,-1,-1,1]$ 两正两负恰好归零。

下面用数学期望 $\mathbb{E}[\cdot]$ 写一般 $M$ 通道规律。假设目标声源处在远场、各麦灵敏度一致且已精确补偿时差，第 $m$ 路（$m=1,\dots,M$）对齐信号写作 $x_m[n] = s[n] + v_m[n]$，其中目标功率 $P_s=\mathbb{E}[s[n]^2]>0$，各路噪声零均值、等功率 $P_v>0$ 且跨通道互不相关（$m\ne\ell$ 时 $\mathbb{E}[v_m[n]v_\ell[n]]=0$），单麦输入信噪比 $\mathrm{SNR}_{\mathrm{in}}=P_s/P_v$。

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

**第二步：除以 $M$ 取等权平均。** $z[n]$ 整体除以 $M$，目标与噪声功率同步除以 $M^2$：输出目标功率回到单麦尺度 $P_s$，输出噪声功率缩为 $P_v/M$。代入式(1-2)便可得到理论信噪比改善量：

$$
\begin{aligned}
\mathrm{SNR}_{\mathrm{out}} &= \frac{P_s}{P_v/M} = M\,\mathrm{SNR}_{\mathrm{in}}, &
G_{\mathrm{dB}} &= 10\log_{10}M.
\end{aligned} \tag{1-4}
$$

做一次极限自检：$M=1$ 时 $G=1$（$0\ \mathrm{dB}$），退化为单麦本身。$M=4$ 时净赚 $+6.02\ \mathrm{dB}$，$M=8$ 时净赚 $+9.03\ \mathrm{dB}$——**麦数每翻一倍，理想独立底噪下的 SNR 固定增加约 $3.01\ \mathrm{dB}$**。下图把四通道波形叠加与单麦、直接求和、等权平均三档功率账本并排对照（窄屏设备可点击[查看图 135 原图](../figures/fig135_four_mic_coherent_6db.png)）：

![图135：四麦对齐波形叠加、独立底噪互抵与 +6.02 dB 功率账本](../figures/fig135_four_mic_coherent_6db.png)

读图 135 时先看左图 `(a)`：上排 4 路对齐人声波峰重合、平均波形幅度保持 $1\times$；下排 4 路独立底噪互相抵消、平均后均方根减半（功率降为 $1/4$）。再看右图 `(b)` 柱状账本：直接求和（$16\times / 4\times$）与等权平均（$1\times / 0.25\times$）的**输出 SNR 完全相同（均为 $4$，即 $+6.02\ \mathrm{dB}$）**，工程一律选等权平均（权重 $1/M$），既保持原语音响度便于试听对比，又能避免定点加法溢出。

**第三步：为什么等权平均已经是独立底噪下的理论最优？** 对任意满足无失真约束 $\sum_{m=1}^M w_m=1$ 的实权重，单位方差独立噪声的输出功率为 $\sum_{m=1}^M w_m^2$。考察各权重偏离均值 $1/M$ 的平方和：

$$
0 \le \sum_{m=1}^{M}\left(w_m-\frac{1}{M}\right)^2
= \sum_{m=1}^{M}w_m^2 - \frac{2}{M}\sum_{m=1}^{M}w_m + \frac{1}{M}
= \sum_{m=1}^{M}w_m^2 - \frac{1}{M},
$$

移项可得 $\sum_{m=1}^M w_m^2 \ge 1/M$，仅当全部权重取 $w_m=1/M$ 时取等号。

**动手验证（1 分钟微玩具）**：打开仓库自带的 [Toy 01 两麦对齐微玩具](../micro_toys/toy01_two_mic_align.py)，用三条命令亲眼看清“正常对齐赚 $+3.01\ \mathrm{dB}$”、“反号偏移触发目标自消”与“低频相关嗡声令降噪失效”三种场景（也可追加 `--student` 亲自补全 2 行核心代码再跑 `--verify` 验收）：

```bash
.venv/bin/python micro_toys/toy01_two_mic_align.py --mode baseline
.venv/bin/python micro_toys/toy01_two_mic_align.py --break wrong_sign
.venv/bin/python micro_toys/toy01_two_mic_align.py --break correlated_noise
.venv/bin/python micro_toys/toy01_two_mic_align.py --verify
```

**失效边界**：$10\log_{10}M$ 收益依赖三条前提同时成立——目标各路时延精确对齐、各路噪声互不相关且等方差、未采用大幅值正负相减权重。任何一条被打破（如差 1 个采样点见 [E01-05](#e01-05)、噪声相关见 [E01-01](#e01-01)、用 $(2,-1)$ 相减权重见 [E01-09](#e01-09)），增益都会缩水甚至跌成负值。

<a name="sec-1-1-7"></a>

#### 1.1.7 为什么四麦有时拿不到 +6 dB：相关性与后文路标

刚才在开篇 G01 听诊室测试里，你可能已经注意到一个细节：4 麦精确对齐后，在这组 4 麦加噪实声测试中净增的是 $+4.82\ \mathrm{dB}$，而不是理想的 $+6.02\ \mathrm{dB}$；在刚才跑完的 Toy 01 里，把随机白噪换成 150 Hz 低频空调嗡声后，降噪收益甚至直接归零。

原因用生活直觉一句话就能说透：**四麦同相相加能赚 $+6\ \mathrm{dB}$，靠的是“四只麦各自的底噪各跳各的、互相抵消”**。如果四只麦克风听到的是同一股高度相似的环境噪声（例如从同一个方向灌进来的低频空调嗡声，或波长很长的室内混响），四路噪声也跟着一起同相叠加，平均自然就抵消不了。

定量来看，设四路等功率噪声的两两相关系数为 $\rho$，等权平均后的输出噪声功率变为 $(1+3\rho)/4$：完全独立（$\rho=0$）时净赚 $+6.02\ \mathrm{dB}$；相关系数升到 $\rho=0.5$ 时收益腰斩至 $+2.04\ \mathrm{dB}$；四路完全一致（$\rho=1$）时收益彻底归零（$0.00\ \mathrm{dB}$）。顺带一提，四路等相关系数存在物理下界 $\rho\ge -1/3$——就像四个人站在一起，不可能两两之间全都唱反调（详细配方法验算见练习 [E01-01](#e01-01)）。

因此，工程上会针对不同声场把阵列增益拆成几把独立尺子：监控传感器独立电路底噪是否被放大的**白噪声增益（WNG）**，以及衡量压制四面八方房间混响能力的**指向性指数（DI）**（图 135 底部已标出分工）。我们不在第 1 章堆砌复杂的矩阵定义，这两把尺子的完整数学表达将在[第 2 章 §2.6](02_basics-signal-model.md#sec-2-6)建立，而如何在紧凑阵列上权衡 WNG 与 DI、设计超指向与自适应波束，将在[第 5 章 §5.3–§5.4](05_beamforming.md#sec-5-3)展开。

<a name="sec-1-2"></a>

### 1.2 双耳听觉的三类定位线索

把目光从机器麦克风暂转回大自然演化出的“双通道接收机”——人类左右双耳。双耳好比架在约 $17\ \mathrm{cm}$ 刚性球头两侧、外加不对称耳廓波导的两只传感器。先看下面这张直观示意图，一秒抓住人类听觉低频与高频的接力分工（窄屏设备可点击[查看图 185 原图](../figures/fig185_binaural_itd_ild_head.png)）：

![图185：人头 17 cm 双耳听觉分工：低频靠时间差 ITD，高频靠头影声强差 ILD](../figures/fig185_binaural_itd_ild_head.png)

读图 185 时看准左右两幅对照：左图 `(a)` 中右前方 $+45^\circ$ 来声直击右耳；低频声波波长远大于 $17\ \mathrm{cm}$ 人头，能轻松绕过前额到达左耳，留下约 $0.37\ \mathrm{ms}$ 的**双耳时间差（ITD）**；高频声波波长短、被脑袋挡出明显“头影区”，让左耳明显变轻，形成**双耳声级差（ILD）**。右图 `(b)` 画出两者以约 $1.5\ \mathrm{kHz}$ 为界的接力分工——这正是瑞利勋爵（1907）经典的**双工理论（Duplex Theory）**。

接下来再对照图 1，把双耳的几何绕射公式、量化曲线与耳廓频谱线索完整展开（窄屏设备可点击[打开图 1 原图](../figures/fig01_binaural.png)）：

![图1 人类双耳听觉的定位线索](../figures/fig01_binaural.png)

顺着图 1 的 `(a) → (b) → (c)` 细读：`(a)` 将右前方 $+30^\circ$ 声波多走的路程拆成橙色直线段 $a\sin\theta$ 与紫色贴球弧长 $a\theta$；`(b)` 对比等效头半径 $a=8.75\ \mathrm{cm}$ 的刚性球头绕射（蓝实线，正侧 $90^\circ$ 达约 $656\ \mu\mathrm{s}$）与无遮挡自由场双点（橙虚线，正侧停在约 $510\ \mu\mathrm{s}$），正前方附近每偏 $1^\circ$ 约差 $9\ \mu\mathrm{s}$。

图 `(c)` 进一步在 $100\ \mathrm{Hz}$～$16\ \mathrm{kHz}$ 上标出细结构 ITD、头影 ILD、高频慢包络 ITD 以及 $5$～$12\ \mathrm{kHz}$ 耳廓谱凹口四条主作用带。

<a name="sec-1-2-1"></a>

#### 1.2.1 双耳时间差：把几何模型算清楚

按图 1(a) 约定，正前方 $+y$ 为 $\theta=0^\circ$、向右偏转为正，定义**双耳时间差（ITD）**为左耳减右耳到达时刻 $\tau = t_L - t_R$：右侧声源（$\theta>0^\circ$）先到右耳、后到左耳，故 $\tau>0$；左侧声源则 $\tau<0$。

为什么球头遮挡下多走的路程是 $a\sin\theta + a\theta$？对照图 1(a) 看 **Woodworth 刚性球头高频射线模型**（Woodworth，1938）：右耳 $R=(a,0)$ 面对声源 $\vec u=(\sin\theta,\cos\theta)$，过球心 $O$ 的波前落在左耳侧切点 $T$ 上。

波前先压过 $R$，再沿切线到 $T$ 多走直线段 $\overrightarrow{OR}\cdot\vec u = a\sin\theta$；随后声波绕过圆心角 $\angle TOL=\theta$ 贴球面爬行到左耳 $L$，多走弧长 $a\theta$。两段相加除以声速 $c$，得到 Woodworth 球头时差公式（$-\pi/2\le\theta\le\pi/2$）：

$$
\tau_{\mathrm{sphere}}(\theta)
= \frac{a}{c}\bigl(\theta+\sin\theta\bigr). \tag{1-5}
$$

若声源在后半平面，由前后对称性先折回前半平面 $\theta_{\mathrm f}=\arcsin(\sin\theta)$ 再代入式(1-5)。手算时切记统一单位：$a$ 取米、$c$ 取 $\mathrm{m/s}$，括号里单独的 $\theta$ **必须换算为弧度**。取成人等效头半径 $a=8.75\ \mathrm{cm}$（$0.0875\ \mathrm{m}$）、声速 $c=343\ \mathrm{m/s}$ 复算两处刻度：

- **正右方极值（$\theta=90^\circ=\pi/2\ \mathrm{rad}$）**：$\tau_{\mathrm{sphere}}(90^\circ)=\frac{0.0875}{343}\bigl(\frac{\pi}{2}+1\bigr)\approx 656\ \mu\mathrm{s}$；
- **正前方微偏 $1^\circ$（$\theta=\pi/180\approx 0.0175\ \mathrm{rad}$）**：代入式(1-5)得约 $8.90\ \mu\mathrm{s}$（图 1(b) 标注的约 $9\ \mu\mathrm{s}$）。

拿掉头部，只在自由空间留两只相距 $d=2a=17.5\ \mathrm{cm}$ 的无遮挡麦克风，贴球弧长 $a\theta$ 变回直线投影 $a\sin\theta$，得到自由场双点时差公式：

$$
\tau_{\mathrm{free}}(\theta) = \frac{2a}{c}\sin\theta. \tag{1-6}
$$

自由场 $90^\circ$ 最大时差仅约 $510\ \mu\mathrm{s}$，比球头绕射少约 $146\ \mu\mathrm{s}$；正前方小角度下 $\sin\theta\approx\theta$ 使两式重合。而在约 $f\lesssim 500\ \mathrm{Hz}$ 的低频长波区，头周长 $2\pi a\approx 55\ \mathrm{cm}$ 远小于波长，声波像溪水绕过圆石般加速绕流。Kuhn（1977）证明此时有效时差收敛于 $\tau_{\mathrm{LF}}(\theta)\approx\frac{3a}{c}\sin\theta$（$90^\circ$ 可达约 $765\ \mu\mathrm{s}$，详见[第 3 章 E03-17](03_array-geometry.md#e03-17)）。

<a name="sec-1-2-2"></a>

#### 1.2.2 声级差、细结构与包络要分别判断

**双耳声级差（ILD）**度量两耳声压级之差，远场双耳 ILD 主要来自中高频的头部声影遮挡。本书统一取**右耳减左耳**（$\mathrm{ILD}=L_R-L_L$），于是右侧声源（$\theta>0^\circ$）同时对应正的 $\mathrm{ITD}$、正的 $\mathrm{ILD}$ 与正的右减左相位差 $\mathrm{IPD}(f)=2\pi f\,\mathrm{ITD}$。过渡到[第 2 章 §2.1.1](02_basics-signal-model.md#sec-2-1-1) 时，以左麦（麦 1）为参考，右麦（麦 2）相对时延为 $\tau_{21}=t_2-t_1=-\mathrm{ITD}<0$（右麦更早到达）。

解读双工理论时要区分声波的两种时间尺度：**细结构**好比吉他琴弦本身的快速振动，**包络**好比拨弦带出的慢速强弱节奏。受控心理声学实验（[Brughera 等，2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3663869/)；[Bernstein 与 Trahiotis，2003](https://doi.org/10.1121/1.1570431)）证实：人类对纯音逐周期细结构 ITD 的辨别上限接近 $1.4\ \mathrm{kHz}$（超过 $1.45\ \mathrm{kHz}$ 后听神经无法逐周期锁相），但在 $4\ \mathrm{kHz}$ 等高频载波上仍能借助慢包络时差清晰辨别左右；而近距离声源在低频也能产生可观的 ILD。

**双耳真实音频听诊室（G02 · 请佩戴区分左右的耳机试听）**

用真实女声卷积人工头（KU100）实测右前方 $60^\circ$ 的头相关冲激响应（HRIR），再拆开重组时间差与声级差，即可亲耳感受两类线索的协同与拉扯（同组共增益，数据说明见[听诊室说明](../assets/real_audio_clinic/NOTICE.txt)）：

| 双耳立体声样本（G02 · 需戴耳机） | 实测 ITD（右耳领先） | 实测 ILD（右减左） | 佩戴耳机可听到的空间现象 |
|---|---:|---:|---|
| 1. [仅双耳时间差 ITD](../assets/real_audio_clinic/audio/g02_itd_only.wav) | `+0.526 ms` | `0.00 dB` | 双耳一样响，仅靠半毫秒右耳领先就把声像拉向右侧 |
| 2. [仅双耳声级差 ILD](../assets/real_audio_clinic/audio/g02_ild_only.wav) | `0.000 ms` | `+5.40 dB` | 消除时差，仅靠人工头阴影造成右强左弱，高频齿音明显偏右 |
| 3. [完整真实 HRIR（ITD + ILD 协同）](../assets/real_audio_clinic/audio/g02_synergy_right.wav) | `+0.526 ms` | `+5.44 dB` | 时间与响度一致，声像自然外部化并锁定右前方 $60^\circ$ |
| 4. [线索冲突（ITD 偏右、ILD 偏左）](../assets/real_audio_clinic/audio/g02_conflict.wav) | `+0.526 ms` | `-5.40 dB` | 低频时间差往右拉、高频响度往左扯，声像明显分裂拉扯 |

**机器阵列不受听神经 $1.4\ \mathrm{kHz}$ 上限限制，却会在高频遭遇相位绕圈歧义（空间混叠）**。以 $f=2\ \mathrm{kHz}$ 持续纯音为例，周期 $T=500\ \mu\mathrm{s}$；在间距 $17.5\ \mathrm{cm}$ 的自由场双麦上，物理时差范围是 $[-510,+510]\ \mu\mathrm{s}$。

比较 **$\tau_1=+450\ \mu\mathrm{s}$（右大角）与 $\tau_2=-50\ \mu\mathrm{s}$（左小角）**：两者都在合法范围内，却相差整整一个周期 $500\ \mu\mathrm{s}$，算出的相位差分别为 $+324^\circ$ 与 $-36^\circ$——恰好差一圈 $360^\circ$，单频根本分不清左右！只有叠加宽带低频分量（如 $1\ \mathrm{kHz}$ 下两者分别为 $+162^\circ$ 与 $-18^\circ$）、缩小麦距或用非均匀排布才能解开（详见[第 3 章 §3.2](03_array-geometry.md#sec-3-2)）。

<a name="sec-1-2-3"></a>

#### 1.2.3 方向相关频谱与头相关传递函数

只靠左右两耳的一维时间差和声级差，在任意偏侧角都会出现**混淆锥（cone of confusion）**——绕双耳连线旋转的圆锥面上所有方向到双耳的 ITD 相同、ILD 也几乎一致，分不清前方、头顶与脑后。

人类破解前后与俯仰模糊靠的是外耳耳廓褶皱和头肩反射。当反射声比直达声多走半个波长（$\Delta l=\lambda/2$）时发生反相抵消，在频谱上切出尖锐的**谱谷（凹口）**，中心频率满足 $f_{\mathrm{notch}} = c/(2\Delta l)$。例如正前方 $\Delta l=2.1\ \mathrm{cm}$ 时凹口落在约 $8.17\ \mathrm{kHz}$，声源抬高至 $\Delta l=1.7\ \mathrm{cm}$ 时凹口上移至约 $10.1\ \mathrm{kHz}$（图 91，窄屏可[查看原图](../figures/fig91_cone_of_confusion_pinna.png)）：

![图91：双耳等时差混淆锥与耳廓谱形俯仰线索](../figures/fig91_cone_of_confusion_pinna.png)

读图 91 时左右对照：左图 `(a)` 的等 ITD 圆锥面上 `A（前方）`、`B（上方）` 与 `C（后方）` 程差相同，须靠微幅转头或频谱线索打破对称；右图 `(b)` 中俯仰角从 $-30^\circ$ 升至 $+30^\circ$，耳廓谱凹口随之从约 $6.2\ \mathrm{kHz}$ 移至 $10.2\ \mathrm{kHz}$。

声学上用**头相关传递函数（HRTF）**统一刻画上述全部效应：把声源传到耳道口的复频响除以移走人体后头心参考点的自由场复频响，约掉扬声器偏音与公共距离衰减，只留下头部、躯干与耳廓的方向指纹。ITD、ILD 和耳廓谱凹口其实是同一对复传递函数的三个切面（实测 HRTF 坐标系换算见[第 3 章 §3.1.1](03_array-geometry.md#sec-3-1-1)，综述见 [Middlebrooks 与 Green，1991](https://doi.org/10.1146/annurev.ps.42.020191.001031)）。单一纯音只占一根谱线、看不出凹口形状，只有宽带声源或逐频复谱比值才能约去未知源谱（见练习 [E01-10](#e01-10)）。

<a name="sec-1-2-4"></a>

#### 1.2.4 双耳线索怎样对应机器阵列

在混响房间里，直达声后几毫秒到几十毫秒内墙壁反射接踵而至，人耳仍把声源定位在最先到达的直达方向，这称为**优先效应**（[Wallach 等，1949](https://doi.org/10.2307/1418275)；[Brown 等，2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4310855/)）。把双耳五大现象一一映射到机器阵列，正好串起全书主线：

| 双耳听觉现象 | 机器麦克风阵列中的对应问题 | 对应章节 |
|---|---|---|
| 双耳到达时间差（ITD） | 估计任意麦对的到达时间差（TDOA）并解算方向 | [§4.2](04_doa-estimation.md#sec-4-2) |
| 头部与耳廓散射遮挡 | 音箱圆柱壳体、屏幕边框与桌面反射改变幅相响应 | [§3.2](03_array-geometry.md#sec-3-2) |
| 头相关传递函数（HRTF） | 用统一坐标与实测/模型流形描述各阵元复响应 | [§3.1.1](03_array-geometry.md#sec-3-1-1)、[§14.5](14_spatial-wearable-arrays.md#sec-14-5) |
| 短延迟反射的优先效应 | 区分直达/早期反射与晚期混响尾，设计保护延迟 | [§2.4](02_basics-signal-model.md#sec-2-4)、[§7.1](07_wpe-dereverberation.md#sec-7-1) |
| 鸡尾酒会效应 | 融合空域自适应波束与时频语音分离提取目标人声 | 第 5 章、[§8.1](08_speech-separation.md#sec-8-1)、第 15 章 |

最后还要明确“输出给机器听还是给人耳听”：语音识别前端通常输出单声道；助听器、智能眼镜等穿戴设备必须交付左右双耳两路输出，否则把同一路单声道灌进双耳会让耳间线索坍缩为零（双耳保线索波束详见[第 5 章 §5.5](05_beamforming.md#sec-5-5)与[第 14 章 §14.5](14_spatial-wearable-arrays.md#sec-14-5)）。下一章我们将从声传播时延出发，正式建立全书通用的阵列信号数学模型。

<a name="sec-1-3"></a>

### 1.3 本章练习

本章练习 `E01-01`～`E01-03` 对应[跨章空间练习脚本](../codes/chapters/ch00/cross_chapter/exercises_spatial.py)，`E01-04`～`E01-11` 对应[第 1 章配套实验脚本](../codes/chapters/ch01/chapter01_experiments.py)。两条命令均无需联网，在仓库根目录直接运行即可：

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_spatial
.venv/bin/python -m codes.chapters.ch01.chapter01_experiments
```

> **适用范围与复现提示**：本章配套合成音频（统一增益 $1$）用于隔离时延错位与双耳线索机理，通用试听与复现约定见[15 分钟入门指南](00a_quickstart.md)，详细参数见[音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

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

- **思考切入点**：将四路等权平均的噪声总方差展开为 $4$ 个对角自方差项与 $12$ 个跨通道协方差项（得 $(1+3\rho)/4$），再依次代入 $\rho=0,0.5,1$ 对比输出底噪与 SNR 增益。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-01](../solutions/exercises/ch01.md#e01-01)
</details>

<a id="e01-02"></a>

#### E01-02：更轻的声音是否一定更干净

对长度为 4 的序列 $[0,1,0,-1]$ 整体乘以缩放系数 $0.5$，计算缩放前后的均方功率比与电平变化（dB）。如果一段带噪语音里的目标分量与噪声分量同时乘以 $0.5$，信噪比会提高吗？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-02">
<summary>查看思路提示与独立解答（卷三 · E01-02）</summary>

- **思考切入点**：先用式(1-1)算出缩放前后的均方功率并按 $10\log_{10}$ 换算电平变化，再把公共因子 $0.5^2$ 代入信噪比分子分母检验是否约消。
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

- **思考切入点**：先计算单采样点时延在不同频率上对应的相位差 $2\pi f\Delta t$，再看同相叠加随频率的衰减。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-05](../solutions/exercises/ch01.md#e01-05)
</details>

<a id="e01-06"></a>

#### E01-06：有头部与没有头部，时差能差多少

利用式(1-5)球头模型与式(1-6)自由场无遮挡双点模型，取 $a=0.0875\ \mathrm{m}$（双点间距 $2a=0.175\ \mathrm{m}$）、声速 $c=343\ \mathrm{m/s}$，分别计算方位角 $0^\circ$、$1^\circ$、$30^\circ$、$90^\circ$ 处的理论 ITD，说明左侧负角度的符号规律，并换算球头正侧面最大时差在 $16\ \mathrm{kHz}$ 采样率下折合多少个采样点间隔。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-06">
<summary>查看思路提示与独立解答（卷三 · E01-06）</summary>

- **思考切入点**：先将角度换算为弧度分别代入球头绕射式(1-5)与自由场式(1-6)对比时差增量，再乘以 $16\ \mathrm{kHz}$ 采样率折算采样点间隔。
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

采用本章“右耳减左耳”的符号约定。在同一时间窗口和同一幅度标定下，测得右通道均方根幅度为 $A_R = 0.4$，左通道均方根幅度为 $A_L = 0.2$。先分别从幅度比和功率比两条路径计算 ILD；再计算两路同时乘以 $0.5$、以及仅将右通道乘以 $0.5$ 后的 ILD；最后结合随仓五条合成双声道音频检验：右耳先听到与右耳更响必须同时出现吗？

配套试听（随仓合成 PCM，按顺序对听）：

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

配套试听（随仓合成 PCM，按顺序对听）：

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

> **[★★ 进阶选读]**：本题连接了[§1.1.5](#sec-1-1-5)的 A 计权表与小孔径差分均衡，建议读完[第 3 章算例 3-3](03_array-geometry.md#sec-3-2-2)与[第 5 章 §5.4.1](05_beamforming.md#sec-5-4-1)后再回做。

硬件选型常遇到“标称 $\mathrm{dB(A)}$ 更高的硅麦装上小孔径阵列反而更吵”的反转现象，参考实现见[空间相干与 A 计权核心模块](../codes/chapters/ch01/core/spatial_coherence_and_dba.py)中的 `iec61672_a_weighting` 与 `differential_1f_noise_budget`。

设甲款硅麦（`Mic A`）的未计权自噪声功率谱平坦，为 $S_A(f) = S_0$；乙款硅麦（`Mic B`）高频热噪声减半，但带有拐点 $f_{\mathrm{c}} = 1000\ \mathrm{Hz}$ 的 $1/f$ 闪烁噪声，即 $S_B(f) = 0.5\,S_0(1 + 1000/f)$。请完成三项核算：

1. 计算两款硅麦在 $100\ \mathrm{Hz}$ 处的未计权底噪比；
2. 在 $[50, 8000]\ \mathrm{Hz}$ 宽带语音网格（步长 $10\ \mathrm{Hz}$，共 $796$ 点）上计算两款的 A 计权总底噪功率比，并与 IEC 61672-1 的 $[20, 20000]\ \mathrm{Hz}$ 全音频带结果对照；
3. 将两只同类硅麦组成间距 $d = 1\ \mathrm{cm}$ 的端射一阶差分阵（$c = 343\ \mathrm{m/s}$），推导无失真均衡后的输出自噪声谱，并比较 $[100, 4000]\ \mathrm{Hz}$ 内连续渐近积分与 $10\ \mathrm{Hz}$ 离散求和下的乙款相对甲款底噪代价。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch01.md#e01-11">
<summary>查看思路提示与独立解答（卷三 · E01-11）</summary>

- **思考切入点**：先按 IEC 61672-1 曲线对两款硅麦自噪声谱做 A 计权积分，再乘以一阶差分均衡器的低频 $1/f^2$ 功率放大因子（使 $1/f$ 闪烁噪声变为 $1/f^3$）核算语音频带总底噪。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch01.md#e01-11](../solutions/exercises/ch01.md#e01-11)
</details>

---

> 📄 本篇信息：配图 7 张 ｜ [回首页](00_overview.md)
