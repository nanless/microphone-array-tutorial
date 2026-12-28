🌐 **简体中文** ｜ [English](../chapters_en/06_aec.md)

> 第 6 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 5 章](05_beamforming.md) ｜ 下一篇：[第 7 章](07_wpe-dereverberation.md)

---

## 6. 声学回声消除（Acoustic Echo Cancellation，AEC）

第 4、5 章和第 9 章讨论声源方向、波束和轨迹。本章转向设备自身播放声返回麦克风所形成的声学回声；混响拖尾和多说话人混合分别见第 7、8 章。

本章覆盖从基础原理到工业闭环的完整知识面。为避免初读时被长推导分散注意力，全章采用**单文件双轨导航**，你可以按学习阶段分两遍阅读：

| 阅读轨道 | 对应章节 | 本遍学习目标 |
|---|---|---|
| **第一轨 · 核心主干（初读顺读）** | `§6.1` → `§6.2` → `§6.3`（非线性平台与 Smart PA 取点）→ `§6.4` → `§6.5.1–6.5.2` → `§6.7.1` → `§6.8` → `§6.9` | 顺畅走通线性回声、NLMS 与 PBFDAF 主线，掌握功放削顶平台与 Smart PA 取点、大延迟对齐、双讲控制、RES/CNG 与混合 AEC、AEC→BF 级联、T1–T5 参考取点、工业闭环及全双工验收排障 |
| **第二轨 · `[★★ 进阶选读]`（首遍可跳过）** | `§6.3`（显式非线性建模）、`§6.5.3`、`§6.6`（`§6.6.1–6.6.5`）、`§6.7.2` | 深入显式 Volterra/Legendre/样条非线性、个性化 pAEC 隐私合规，子带 Haar 交叉项、IPNLMS 稀疏加速、仿射投影 APA、RLS 与频域卡尔曼 PBFDKF，以及立体声 MC-FDAF 与时变全通去相关 |

> **阅读与复现提示**：本章开篇已接入真实双讲听诊音频与浏览器交互实验室（[打开 AEC 交互实验室](../assets/readme/lab/aec-lab.html)），建议边听边调参数建立直觉。正文手算与单元测试采用固定种子的确定性序列以隔离单一物理机理，全部纯 NumPy 教学代码位于[第 6 章代码目录](../codes/chapters/ch06/)；WebRTC AEC3、SpeexDSP 与前沿开源仓库的逐文件源码走读、完整接口细节与复现命令，集中收录于[AEC 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#aec)与[练习及音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

起步前先区分三个信号量：**真实回声**是播放参考经物理声学与器件链路在麦克风处产生的分量；**估计回声**是自适应滤波器由参考信号生成的数字副本；**残差**是麦克风观测减去估计回声后的输出，其中还包含需要保留的近端语音与环境底噪。下表列出入门阶段的核心术语，频域与学习型概念在后续小节展开。

| 术语 | 本章含义 |
|---|---|
| 参考（reference） | 设备已知的播放数字信号；取点位置、纯延迟和采样时钟均须与实际播放链路核对 |
| 抽头（tap） | 有限冲激响应（Finite Impulse Response，FIR）滤波器的一个系数；$L$ 个抽头覆盖离散时延 $0$ 到 $L-1$ |
| 先验残差 | 用本次系数更新前的旧权重预测回声并相减得到的因果实际输出 |
| 后验残差 | 用本次更新后的新权重回看同一观测重算的拟合差，仅用于代数检查，不能替代已输出的先验残差 |
| 冻结 | 按接口约定暂停滤波器权重更新；参考历史缓存与预测协方差是否继续推进须按具体算法分别说明 |
| 双讲检测（DTD） | Double-Talk Detection；判断远端播放与近端人声是否同时存在，用于保护路径估计不被近端语音带偏 |
| 残余回声抑制（RES / NLP） | Residual Echo Suppression / Nonlinear Processing；接在线性抵消之后的频域残余回声抑制模块，不等同于物理扬声器非线性辨识 |

<a name="sec-6-1"></a>

### 6.1 回声模型与基础自适应滤波

开免提打电话或视频会议时，许多初学者会先遇到一个日常错位感：**免提外放明明开在我这台手机或音箱上，为什么在电话里抱怨“听到自己回声”的却是那头的对方？**

顺着跨端通话环路走一遍，原因就一目了然：远端对方说出一句话，声音经网络传到我方设备，从扬声器外放进客厅，经桌面与墙面多次反弹钻进我方麦克风，再经网络延迟几十到几百毫秒传回对方耳朵。本地房间里，外放和直达声几乎同时响起，我方自己并不觉得异常；远端听众却在说完半个词后听到自己的声音清晰折返，对话节奏立刻被打乱。

顺着这条环路，日常免提通话中几乎所有让人烦躁的毛病都对应三类真实可听的故障：

1. **回声漏网**：远端对方说完一句话，总能听见自己慢半拍的延迟回声，本机语音助手也会被自己的播报声误唤醒；
2. **双讲吃字变对讲机**：双方同时开口插话时，系统把近端人声当成干扰一起压掉或把滤波器系数冲散，对话退化成“你说完我才能说”的半双工对讲机；
3. **后置切过猛底噪抽吸**：后级开关在单讲段把房间背景一刀切成绝对死寂，一开口底噪又猛然跳起，听起来像信号忽断忽续的真空抽吸。

在看任何公式之前，建议先花一分钟试听下面这组**全双工真实双讲听诊室（G05，16 kHz 真实人声 + 真实小房间 RIR，1.45～3.15 s 叠加近端中文女声双讲，同组共增益导出）**，用耳朵把上面几种故障一次对号入座：

- [麦克风原始混合：远端回声 + 中段近端双讲（前/后段实测 ERLE 0.00 / 0.00 dB）](../assets/real_audio_clinic/audio/g05_mic_mixed.wav)
- [双讲冻结 NLMS 干净输出（前/后段实测 ERLE 9.23 / 10.66 dB）](../assets/real_audio_clinic/audio/g05_aec_dt_frozen.wav)
- [未冻结双讲：滤波器发散啃字 + 后段漏回声（前/后段实测 ERLE 8.22 / −14.43 dB）](../assets/real_audio_clinic/audio/g05_aec_unfrozen_diverge.wav)
- [功放削顶非线性：线性 AEC 漏出嘶哑谐波残余（前/后段实测 ERLE 4.58 / 7.89 dB）](../assets/real_audio_clinic/audio/g05_aec_amp_clipping.wav)
- [硬门控 RES（无 CNG）：明显真空抽吸感（前/后段实测 ERLE 21.06 / 25.80 dB）](../assets/real_audio_clinic/audio/g05_aec_res_hard_gate.wav)
- [平滑 RES + 舒适噪声 CNG：自然过渡（前/后段实测 ERLE 17.19 / 18.93 dB）](../assets/real_audio_clinic/audio/g05_aec_res_cng_smooth.wav)

试听完 6 段真实对照后，还可以直接打开零安装交互页——[声学回声消除实验室](../assets/readme/lab/aec-lab.html)，一键切换“关闭 DTD：双讲权重发散”“功放削波：ERLE 触顶失效”“参考延迟错位：非因果截断”三组经典预设，或手动调节双讲冻结、削波上限与参考延迟，即时观察残差波形与 ERLE 的变化。

与未知环境噪声不同，回声消除握有一项关键先验：设备自己保存着即将播放的数字参考信号 $x[n]$。那为什么不能拿麦克风信号 $d[n]$ 直接减去 $x[n]$ 一减了之？物理世界在这里设了三道关：一是**纯延迟**，播放缓冲、声波飞行与采集缓冲让回声晚到几十毫秒，直接相减只会导致相位错位；二是**器件与房体音色染色**，功放、小腔体扬声器与麦克风把不同频率的幅度和相位都改了样；三是**多径反射拖尾**，桌面、墙面和天花板把同一个字拉成上百毫秒的重叠回波。

更棘手的是，这条声学路径随时在动：顺手调一下手机音量、把水杯摆在音箱前面，或者同事从桌边走过，反射声的强弱与到达时刻就会随之变化。设备真正需要在线学习的，正是把已知 $x[n]$ 变成麦克风里真实回声的那套时变变换。

本节先建立线性离散卷积模型与基础自适应更新，后续小节依次展开分区块频域自适应（§6.2）、扬声器非线性与保护（§6.3）、延迟与双讲控制（§6.4）、残余抑制与学习型混合结构（§6.5）、进阶线性自适应路线（§6.6）、阵列与多参考（§6.7）、参考取点与工业闭环（§6.8），以及评测与故障诊断（§6.9）。

<a name="sec-6-1-1"></a>

#### 6.1.1 回声从哪来：系统模型与四种场景

先把参考取点之后的播放与声学传播链路近似为因果、有限长、线性时不变（LTI）系统。约定离散时间下标为 $n$，信号延迟为减号，麦克风在第 $n$ 个采样时刻录到的离散序列 $d[n]$ 可写成三项之和：

$$\begin{aligned}
d[n]&=s[n]+y[n]+v[n],\\
y[n]&=\sum_{\ell=0}^{L-1}h[\ell]x[n-\ell].
\end{aligned}\tag{6-1}$$

式(6-1)中，$y[n]=(x*h)[n]$ 是真实回声分量，$*$ 表示离散线性卷积；$s[n]$ 是需要无损保留的近端说话人语音；$x[n]$ 是设备保存的远端播放参考序列；$h[\ell]$ 是长度为 $L$ 的线性回声路径冲激响应，$\ell=0,\ldots,L-1$ 为离散抽头时延索引；$v[n]$ 是环境背景噪声与电路底噪。

可以把式(6-1)的卷积和理解为一幅因果物理画面：此刻 $n$ 钻进麦克风的回声，等于当前刚发出的直达声，加上 $1$ 拍前、$2$ 拍前直至 $L-1$ 拍前播出的声音经墙面折返后恰好在此刻汇聚的总和；声音不会倒流，所以索引只取过去的 $x[n-\ell]$。举个两抽头小例子：设 $h=[0.6,0.3]$，前两拍播放参考 $x=[1,2]$（负时刻为零），则第 $n=1$ 拍听到的回声就是当前直达项与前一拍反射项之和 $y[1]=0.6\times 2+0.3\times 1=1.5$。

这里 $h[\ell]$ 表示从数字参考取点到麦克风输出之间的**线性等效路径**，涵盖数模转换器、功放与扬声器的小信号线性响应、房间声学传播（见 §2.4）以及麦克风频响，因此不能直接等同于纯空气房间冲激响应。滤波器需要覆盖的时长取决于实测回声衰减：在 $16\ \mathrm{kHz}$ 采样率下，$1\ \mathrm{ms}$ 对应 $16$ 个抽头，$64\ \mathrm{ms}$ 对应 $1024$ 个抽头；超出 $L$ 个抽头的晚期混响拖尾会留在残差中，交由后置残余抑制器处理。

实际物理器件在大音量下会产生微型扬声器削顶、功放动态压缩、智能功放限幅与壳体非线性谐振，难以由单一线性卷积表达。同时，人员走动、设备挪动与室温起伏又会让路径随时间变化（显式标出时变可记为 $h_n[\ell]$）。因此，工程系统把 $h[\ell]$ 视作短时局部有效的线性近似，用在线自适应持续跟踪慢变，并由 §6.3 和 §6.5 的模块协同处理非线性与快变残余。

谈论任何 AEC 指标前，必须先指明系统处于哪一种通话活动场景，脱离场景孤立报出的衰减分贝数没有物理意义：

1. **远端单讲（Single-Talk Far-End，STFE）**：只有扬声器播放远端信号，$s[n]=0$，此时麦克风能量主要由回声构成，适合驱动滤波器收敛并测量回声衰减量；
2. **近端单讲（Single-Talk Near-End，STNE）**：只有本地用户在说话，远端参考静音，理想 AEC 应保持近端语音无损通过；
3. **双讲（Double-Talk，DT）**：远端播放与本地说话同时发生。残差 $e[n]$ 中包含强近端语音 $s[n]$，若滤波器继续大步更新，系数就会被 $s[n]$ 带偏，后置抑制器也容易误伤近端字头，控制策略见 §6.4；
4. **双方沉默（idle）**：远端与近端均无有效活动。滤波器不应在微弱底噪激励下发生随机游走漂移，后置抑制与舒适噪声模块也不应制造突兀的静音切换（见 §6.5、§6.9）。

免提全双工通话要求同时压低远端单讲时的残余回声，并限制双讲时的近端语音失真。定量衡量回声强弱与抵消效果前，先明确两个常用功率比指标的符号约定（完整窗口公式与双讲口径见 §6.9.1 式(6-35)）：

- **回声返回损耗（Echo Return Loss，ERL）**：衡量扬声器到麦克风之间的物理声学隔离度，在有效窗口内由参考功率 $P_x$ 与进入 AEC 前的真实回声功率 $P_y$ 之比定义为 $\mathrm{ERL}=10\log_{10}(P_x/P_y)$（单位 $\mathrm{dB}$）。正值越大代表物理耦合越弱；若紧凑音箱里扬声器紧挨高增益麦克风导致 $P_y>P_x$，对数比就会呈现负值（如 $-3\ \mathrm{dB}$）。在零均值白噪声参考激励下，展开 $\mathbb{E}[y^2[n]]=\sum_{\ell,k}h[\ell]h[k]\mathbb{E}[x[n-\ell]x[n-k]]$ 时，不同滞后（$\ell\neq k$）的不相关交叉项全部归零，只剩对角平方和 $P_y=\|\vec h\|_2^2 P_x$，因此 $\mathrm{ERL}=-10\log_{10}\|\vec h\|_2^2$；
- **回声返回损失增强（Echo Return Loss Enhancement，ERLE）**：衡量 AEC 算法自身额外贡献的回声衰减量，由抵消前真实回声功率 $P_y$ 与输出端残余回声功率 $P_{e_{\mathrm{echo}}}$ 之比定义为 $\mathrm{ERLE}=10\log_{10}(P_y/P_{e_{\mathrm{echo}}})$（单位 $\mathrm{dB}$）；在远端单讲且底噪远低于回声时，工程上常用麦克风输入与输出总功率之比近似。

围绕上述模型，[Breining et al.（IEEE Signal Processing Magazine, 1999）](https://doi.org/10.1109/79.774933)将声学回声消除的工程挑战归纳为四点：

1. **冲激响应长**：会议室混响拖尾可达上百毫秒，时域 FIR 需要数千个抽头，乘加运算量随 $L$ 增长，有色语音激励下的收敛速度也会明显变慢（§6.2 引入分区频域结构化解算力瓶颈）；
2. **器件非线性**：小型腔体扬声器与功放在高音量下产生谐波与互调失真，超出线性 FIR 的表达空间（见 §6.3）；
3. **双讲干扰**：近端语音 $s[n]$ 直接混入误差信号，既会放大在线更新的瞬时梯度波动，又会在与参考存在相关性时改变总体最优解（见 §6.4 与练习 [E06-11](#e06-11)）；
4. **声学路径时变**：人员走动、房门开合与室温变化都会持续改变等效路径 $h_n[\ell]$，要求算法在保护双讲的同时保持敏捷的跟踪能力。

**室温变化如何悄悄搬动回声抽头。** 干燥空气中的声速随摄氏温度 $T$ 近似按 $c\approx 331+0.61\,T\ (\mathrm{m/s})$ 变化。室温每升高 $1\ ^\circ\mathrm{C}$，声速加快约 $0.18\%$；升高 $10\ ^\circ\mathrm{C}$（如空调开启或机身发热），声速改变约 $1.8\%$。

对一条 $1\ \mathrm{m}$ 传播路径，飞行时间会从 $20\ ^\circ\mathrm{C}$ 时的 $2.914\ \mathrm{ms}$ 缩短为 $30\ ^\circ\mathrm{C}$ 时的 $2.863\ \mathrm{ms}$，提前约 $50.9\ \mu\mathrm{s}$，在 $16\ \mathrm{kHz}$ 下相当于移动了 $0.81$ 个采样间隔。

更棘手的是，直达声与各阶墙面反射的几何路程各不相同：路程越长的晚期反射，绝对时延漂移越大，整条冲激响应发生的是“时间轴拉伸或压缩”而非整体平移。[Elko, Diethorn & Gänsler（IWAENC 2003）](https://www.iwaenc.org/proceedings/2003/data/0025.pdf)与 [Frontiers in Signal Processing（2024）](https://www.frontiersin.org/journals/signal-processing/articles/10.3389/frsip.2024.1426082/full)的实测均表明，这种热漂移足以让静态标定的固定滤波器失效，说明在线自适应是 AEC 不可省略的根基。

在进入推导前，先厘清两对容易混淆的物理概念。

第一对是**数字域波形相减（AEC）与空气中声波叠加（ANC / 车载 ICC / 耳机通透）的本质分野**。AEC 在数字处理器内部用麦克风采样 $d[n]$ 减去估计副本 $\hat y[n]$，阻止本机播放声传回远端，房间里的本地听众仍能听到扬声器外放；副本相位误差一旦超过 $60^\circ$，复数减法甚至会令残余能量反超原回声（见练习 [E06-04](#e06-04)）。

相比之下，以下三类系统都涉及声波在空气中直接进入人耳的物理叠加，无法靠发送端数字 AEC 事后抹除：主动噪声控制（Active Noise Control，ANC）通过次级扬声器辐射反相声波，要求电子时延严格小于主次声路飞行时差（常为亚毫秒级，算术边界见 §6.8.1 与练习 [E06-30](#e06-30) 第 2 问）；车载座舱通话增强（In-Car Communication，ICC）受 **ITU-T P.1150** 到达差上限 $\Delta_{\mathrm{Rx}}<15\ \mathrm{ms}$ 约束（详析见[第 11 章 §11.4](11_selection-guide.md#sec-11-4) 与 [E11-22](11_selection-guide.md#e11-22)）；入耳式耳机通透模式（Hear-Through）的被动漏声与主动声双路径梳状响应详见[第 14 章 §14.10](14_spatial-wearable-arrays.md#sec-14-10)。

第二对是**波形减法与谱幅度乘法的分工**。线性 AEC 握有参考波形 $x[n]$，能同时估计回声的幅度与相位并作波形相减，即便近端语音与回声同频重叠，也能只剥离回声而保留语音。

当缺少精确波形参考时（例如抑制未建模非线性残余或未知背景噪声），经典后置滤波（如 §5.7 维纳后置滤波与 §6.5.1 的频域 RES）会退而估计功率谱，再对混合时频系数乘以 $[0,1]$ 内的实数增益——这会把同一时频格内的回声与语音按相同比例一并压低。至于多通道复数滤波、复数掩码或深度滤波（§6.5.2），则引入了跨通道或跨帧复数自由度，应按各自的数学算子加以区分。

![图18 声学回声形成、线性抵消结构与双讲冻结](../figures/fig18_aec.png)

观察图18的四个面板，可以把式(6-1)的物理形成机制、单通道线性 AEC 信号流与双讲冻结保护串联起来：

- **图18(a)**：按单拍因果顺序绘出线性 AEC 基本结构——已时间对齐的参考 $x[n]$ 一路经扬声器与房间物理路径成为麦克风观测 $d[n]$ 的回声分量，另一路送入旧权重 $\hat{\vec w}[n]$ 合成回声副本 $\hat y[n]$；加法器计算先验残差 $e[n]=d[n]-\hat y[n]$ 输出，双讲检测（DTD）或更新控制开关决定是否允许 $e[n]$ 驱动权重更新；
- **图18(b)**：横轴为延迟时间，单位 $\mathrm{ms}$（$16\ \mathrm{kHz}$、$256$ 抽头共 $16\ \mathrm{ms}$），纵轴为归一化路径抽头幅度（$\|h\|_2=0.70$，对应 $\mathrm{ERL}\approx +3.1\ \mathrm{dB}$），依次呈现直达耦合主峰、三条早期反射峰与指数衰减的混响尾声；
- **图18(c)**：在 $50\ \mathrm{ms}$ 短时窗内以分泳道形式展开远端参考 $x[n]$、经路径卷积拉长尾部的真实回声 $y[n]$、需要保护的合成近端测试信号 $s[n]$ 以及麦克风拾音 $d[n]=y+s$，直观呈现 AEC“利用已知 $x[n]$ 剥离 $y[n]$、无损保留 $s[n]$”的物理目标；
- **图18(d)**：横轴为时间（单位 $\mathrm{s}$），纵轴为远端单讲区间的分块 $\mathrm{ERLE}$（单位 $\mathrm{dB}$），对比“双讲区间冻结更新”与“双讲区间继续更新”两条曲线。阴影区间注入了合成近端信号 $s[n]$，残差理应保留 $s[n]$，故该区间留空不按总功率比计算 $\mathrm{ERLE}$；冻结支路在双讲结束后立即恢复高抵消深度，未冻结支路则因权重被带偏而出现回声泄漏与二次重收敛（逐块 $\mathrm{dB}$ 均值与整窗能量比的区别见练习 [E06-18](#e06-18)）。

<a name="sec-6-1-2"></a>

#### 6.1.2 线性自适应滤波：NLMS 回顾

为了在线追踪未知的 $h[\ell]$，我们维护一个长度为 $L$ 的实数自适应滤波器权重列向量 $\hat{\vec w}[n]\in\mathbb{R}^L$，其分量为 $\hat w_0[n],\ldots,\hat w_{L-1}[n]$。同时把当前时刻及过去 $L-1$ 个参考样本按**当前样本在前**的顺序排成列向量 $\vec x[n]=[x[n],x[n-1],\ldots,x[n-L+1]]^\top$，使第 $0$ 个抽头恰好乘在最新样本 $x[n]$ 上，与式(6-1)索引严格对齐。每一拍采样到来时，先用**更新前**的旧权重计算回声预测与先验残差：

$$\begin{aligned}
\hat y[n]&=\hat{\vec w}^{\top}[n]\vec x[n],\\
e[n]&=d[n]-\hat y[n].
\end{aligned}\tag{6-2}$$

在远端单讲（$s[n]=0$）、底噪微弱且参考信号频谱充分激励的前提下，$e[n]$ 直接反映了路径失配 $(\vec h-\hat{\vec w}[n])^\top\vec x[n]$，压低残差功率即可推动 $\hat{\vec w}[n]$ 逼近真实路径 $\vec h$。反之，若只在孤立采样或单一频率参考上看到 $e[n]$ 很小，并不能证明全部 $L$ 个抽头都已收敛到真值。

记号方面，后文在推导分区权重 $\vec w_p$、仿射投影与 RLS 权重 $\vec w_n$ 时，会沿用文献习惯省略帽号简记为 $\vec w$；而在式(6-2)～式(6-3)及系统框图中则加帽记作 $\hat{\vec w}[n]$、$\hat y[n]$，以与式(6-1)的真实路径 $\vec h$、真实回声 $y[n]$ 相区分。

#### 维纳–霍夫正规方程：在线追踪的统计目标

在推导在线迭代算法前，先明确一个基准问题：若已知信号全部二阶统计量，均方误差最优权重 $\vec w^\star$ 应落在何处？这一步只用到多元微积分的极值条件（令梯度为零）及向量二次型求导法则 $\nabla_{\vec w}(\vec w^\top\mathbf R\vec w)=2\mathbf R\vec w$、$\nabla_{\vec w}(\vec w^\top\vec r)=\vec r$（详见[第 0 章 §0.4](00_math-foundations.md#sec-0-4)）。

从几何上看，对固定权重 $\vec w\in\mathbb{R}^L$，总体均方误差 $J_{\mathrm{MSE}}(\vec w)=\mathbb{E}[e^2[n]]$ 是一张开口向上的高维抛物“碗面”；令碗面坡度为零，就能定位唯一谷底 $\vec w^\star$，后续在线算法的任务就是逐步滑向这个谷底。

将 $e[n]=d[n]-\vec w^\top\vec x[n]$ 平方展开，把确定性权重 $\vec w$ 移出期望算子，再对 $\vec w$ 求梯度并令其为零：

$$\begin{aligned}
J_{\mathrm{MSE}}(\vec w)
&=\mathbb{E}\bigl[(d[n]-\vec w^\top\vec x[n])^2\bigr]\\
&=\mathbb{E}[d^2[n]]-2\vec w^\top\vec r_{xd}
  +\vec w^\top\mathbf R_{xx}\vec w,\\
\nabla_{\vec w}J_{\mathrm{MSE}}(\vec w)
&=-2\vec r_{xd}+2\mathbf R_{xx}\vec w=\vec 0\\
&\Longrightarrow\quad
  \mathbf R_{xx}\vec w^\star=\vec r_{xd}.
\end{aligned}$$

逐项代读各项含义、维度与量纲：$\mathbf R_{xx}\triangleq\mathbb{E}[\vec x[n]\vec x^\top[n]]\in\mathbb{R}^{L\times L}$ 是参考向量的对称半正定自相关矩阵（量纲为信号幅度平方）；$\vec r_{xd}\triangleq\mathbb{E}[\vec x[n]d[n]]\in\mathbb{R}^L$ 是参考向量与麦克风观测的互相关列向量（量纲同为信号幅度平方）；$\vec w^\star\in\mathbb{R}^L$ 是无量纲维纳最优权重。

当 $\mathbf R_{xx}$ 正定可逆时，$\vec w^\star=\mathbf R_{xx}^{-1}\vec r_{xd}$ 唯一存在。在远端单讲 $d[n]=\vec x^\top[n]\vec h+v[n]$ 且底噪与参考正交（$\mathbb{E}[\vec x[n]v[n]]=\vec 0$）时，$\vec r_{xd}=\mathbf R_{xx}\vec h$，最优解精确等于真实路径 $\vec w^\star=\vec h$。

此时代价函数可配方写成 $J_{\mathrm{MSE}}(\vec w)=J_{\min}+(\vec w-\vec w^\star)^\top\mathbf R_{xx}(\vec w-\vec w^\star)$，其等值面是以 $\vec w^\star$ 为中心的椭球。

用二抽头小例复算一遍：取 $L=2$、$\mathbf R_{xx}=\begin{bmatrix}1&0.5\\0.5&1\end{bmatrix}$、真实路径 $\vec h=[1,0.4]^\top$，算得 $\vec r_{xd}=\mathbf R_{xx}\vec h=[1.2,0.9]^\top$；由 $\det\mathbf R_{xx}=3/4$ 得逆矩阵 $\mathbf R_{xx}^{-1}=\frac{4}{3}\begin{bmatrix}1&-0.5\\-0.5&1\end{bmatrix}$，代回解出 $\vec w^\star=\frac{4}{3}[0.75,0.3]^\top=[1,0.4]^\top=\vec h$。

失效边界在于：实时通话拿不到总体期望 $\mathbf R_{xx}$ 与 $\vec r_{xd}$，每拍直接求逆还需 $O(L^3)$ 运算量；若参考为窄带信号使 $\mathbf R_{xx}$ 奇异，正规方程更会存在无穷多解。因此工程上转向逐拍迭代的随机梯度下降。

#### LMS 梯度下降与条件数峡谷

最小均方（Least Mean Squares，LMS）算法用当前单拍的瞬时平方误差梯度代替总体期望梯度，沿最陡下坡方向迈进。分析其收敛速度只需两条线性代数事实：实对称正定矩阵可正交对角化为 $\mathbf R_{xx}=\mathbf Q\boldsymbol\Lambda\mathbf Q^\top$（$\mathbf Q^\top\mathbf Q=\mathbf I_L$，特征值 $\lambda_i>0$），且一阶标量递推 $\eta[n+1]=r\eta[n]$ 收敛至零当且仅当 $|r|<1$。

从几何上看，把误差坐标旋转到 $\mathbf R_{xx}$ 的特征主轴后，原本耦合的 $L$ 维递推会拆解为 $L$ 条独立的一维衰减滑道，每条滑道的快慢直接由对应特征值决定。

取瞬时代价 $J[n]=e^2[n]=(d[n]-\hat{\vec w}^\top[n]\vec x[n])^2$，对 $\hat{\vec w}[n]$ 求梯度得 $\nabla_{\hat{\vec w}}J[n]=-2e[n]\vec x[n]$；把因子 $2$ 并入正步长 $\mu'$，写出 LMS 更新 $\hat{\vec w}[n+1]=\hat{\vec w}[n]+\mu'e[n]\vec x[n]$。

定义权重误差 $\tilde{\vec w}[n]=\vec h-\hat{\vec w}[n]$，在远端单讲 $d[n]=\vec x^\top[n]\vec h+v[n]$ 下有 $e[n]=\vec x^\top[n]\tilde{\vec w}[n]+v[n]$。

用 $\vec h$ 减去更新式两端，结合 $\vec x[n](\vec x^\top[n]\tilde{\vec w}[n])=(\vec x[n]\vec x^\top[n])\tilde{\vec w}[n]$，在经典独立性假设与零均值不相关噪声条件下取期望，再左乘 $\mathbf Q^\top$ 引入旋转误差 $\vec\eta[n]\triangleq\mathbf Q^\top\mathbb{E}[\tilde{\vec w}[n]]$（避开噪声符号 $v[n]$）。所谓经典独立性假设，是指近似认为当前输入 $\vec x[n]$ 与旧权重误差 $\tilde{\vec w}[n]$ 统计独立，以便把乘积期望拆成 $\mathbf R_{xx}\mathbb{E}[\tilde{\vec w}[n]]$（小步长下与实测吻合）：

$$\begin{aligned}
\tilde{\vec w}[n+1]
&=\bigl(\mathbf I_L-\mu'\vec x[n]\vec x^\top[n]\bigr)\tilde{\vec w}[n]
  -\mu'v[n]\vec x[n],\\
\mathbb{E}[\tilde{\vec w}[n+1]]
&=(\mathbf I_L-\mu'\mathbf R_{xx})\,\mathbb{E}[\tilde{\vec w}[n]],\\
\vec\eta[n+1]
&=\mathbf Q^\top(\mathbf I_L-\mu'\mathbf Q\boldsymbol\Lambda\mathbf Q^\top)
  \mathbb{E}[\tilde{\vec w}[n]]
 =(\mathbf I_L-\mu'\boldsymbol\Lambda)\vec\eta[n],\\
\eta_i[n+1]&=(1-\mu'\lambda_i)\,\eta_i[n],\qquad i=1,\ldots,L.
\end{aligned}$$

逐项代读：$\mu'$ 的量纲是信号幅度平方的倒数；$\lambda_i>0$ 是第 $i$ 条主轴方向的输入能量（幅度平方）；无量纲公比 $1-\mu'\lambda_i$ 控制第 $i$ 模态的收敛速度。全部模态均值收敛当且仅当 $|1-\mu'\lambda_i|<1$，即**步长均值稳定区间为 $0<\mu'<2/\lambda_{\max}(\mathbf R_{xx})$**。

实际通话很难实时求解最大特征值；因为 $\lambda_{\max}(\mathbf R_{xx})\le\sum_{i=1}^L\lambda_i=\operatorname{tr}(\mathbf R_{xx})=L\sigma_x^2$，工程上常用更保守、只算总能量即可落地的充分条件 $0<\mu'<2/\operatorname{tr}(\mathbf R_{xx})$。

令 $r_i=|1-\mu'\lambda_i|$。当 $0<r_i<1$ 时，包络时间常数为 $\tau_i=-1/\ln r_i$。若所有模态均满足 $\mu'\lambda_i\ll1$，则 $\tau_i\approx1/(\mu'\lambda_i)$，时间常数的最大值与最小值之比才近似等于条件数。

看一个强有色的 $2\times 2$ 例子：取自相关矩阵 $\mathbf R_{xx}=\begin{bmatrix}1&0.9\\0.9&1\end{bmatrix}$，其特征值为 $\lambda_{\max}=1.9$（和模方向 $[1,1]^\top/\sqrt{2}$）与 $\lambda_{\min}=0.1$（差模方向 $[1,-1]^\top/\sqrt{2}$），条件数 $\kappa_2=1.9/0.1=19$，稳定步长上限为 $2/1.9\approx 1.053$。

若取稳健步长 $\mu'=0.5$，快模态公比为 $1-0.5\times 1.9=0.05$（单步缩掉 $95\%$），慢模态公比却高达 $1-0.5\times 0.1=0.95$（需 $\ln(0.01)/\ln(0.95)\approx 90$ 步才缩到 $1\%$）；若把步长拉高到 $\mu'=1.0$ 试图加快慢模态，快模态公比变为 $1-1.9=-0.9$，每拍正负振荡，在狭长的二维均方误差椭圆峡谷两壁来回“之字形”折返，轨迹形态见选读 §6.7.2 的图124(a)。在 $\mu'=0.5$ 的例子中，两个包络时间常数之比为 $\ln(0.05)/\ln(0.95)\approx58.4$。

此外，普通 LMS 对播放音量极度敏感：音量放大 $10$ 倍，$\lambda_{\max}(\mathbf R_{xx})$ 放大 $100$ 倍就会瞬间越界发散；音量调小时收敛又近乎停滞。

#### NLMS 超平面投影与单步收缩

令步长按当前窗口能量自适应缩放 $\mu'=\mu/(\|\vec x[n]\|^2+\varepsilon)$，即可消去输入尺度的二阶变化，得到工业界最常用的时域基线——**归一化最小均方（Normalized Least Mean Squares，NLMS）**算法：

$$\begin{aligned}
\Delta\vec w[n]
&=\mu\frac{e[n]\vec x[n]}
          {\|\vec x[n]\|^2+\varepsilon},\\
\hat{\vec w}[n+1]&=\hat{\vec w}[n]+\Delta\vec w[n].
\end{aligned}\tag{6-3}$$

式(6-3)中，$\|\vec x[n]\|^2=\vec x^\top[n]\vec x[n]=\sum_{\ell=0}^{L-1}x^2[n-\ell]$ 是当前参考滑窗的瞬时能量，$\mu$ 是无量纲步长因子，$\varepsilon>0$ 是防止参考静音时分母趋零的正向正则地板（量纲与 $\|\vec x[n]\|^2$ 同为幅度平方）。手算例题若为简化算术而取 $\varepsilon=0$，则在 $\|\vec x[n]\|^2=0$ 时需显式跳过更新以避免 $0/0$。

除了抵消音量尺度变化，NLMS 还具有清晰的几何意义：当前一拍观测 $d[n]=\vec w^\top\vec x[n]$ 在 $L$ 维权重空间切出一张法向量为 $\vec x[n]$ 的超平面。由解析几何可知，点到超平面的垂足正是满足该方程的最短位移点，这类等式约束二次优化可用拉格朗日乘数法求解（[第 0 章 §0.4](00_math-foundations.md#sec-0-4)）。

当 $\mu=1,\varepsilon=0$ 时，NLMS 把旧权重 $\hat{\vec w}[n]$ 沿法向垂直投影到该超平面上，以“最小欧氏改动”一步消除当前样本误差，再由 $\mu\in(0,2)$ 缩放迈出的垂线比例。

下面给出完整推导：设 $\|\vec x[n]\|_2^2>0$，求满足后验零误差 $\hat{\vec w}^\top[n+1]\vec x[n]=d[n]$（等价于 $\vec x^\top[n]\Delta\vec w=e[n]$）的最小范数增量 $\Delta\vec w=\hat{\vec w}[n+1]-\hat{\vec w}[n]$。构造拉格朗日函数 $\mathcal L(\Delta\vec w,\alpha)$ 并分步求驻点：

$$\begin{aligned}
\mathcal L(\Delta\vec w,\alpha)
&=\frac{1}{2}\|\Delta\vec w\|_2^2
  -\alpha\bigl(\vec x^\top[n]\Delta\vec w-e[n]\bigr),\\
\nabla_{\Delta\vec w}\mathcal L
&=\Delta\vec w-\alpha\vec x[n]=\vec 0
  \Longrightarrow\Delta\vec w=\alpha\vec x[n],\\
\vec x^\top[n](\alpha\vec x[n])
&=\alpha\|\vec x[n]\|_2^2=e[n]
  \Longrightarrow\alpha=\frac{e[n]}{\|\vec x[n]\|_2^2},\\
\Delta\vec w_{\mathrm{proj}}
&=\frac{e[n]\vec x[n]}{\|\vec x[n]\|_2^2}.
\end{aligned}$$

逐项代读：标量拉格朗日乘子 $\alpha$ 等于先验误差除以窗口能量；最小扰动增量 $\Delta\vec w_{\mathrm{proj}}$ 严格平行于超平面法向 $\vec x[n]$，长度恰等于旧权重到超平面的垂直距离 $|e[n]|/\|\vec x[n]\|_2$（后续进阶路线中的多约束仿射投影正是把这一投影推广到多拍窗口）。

再加入正则项 $\varepsilon$ 与步长 $\mu$，将式(6-3)的新权重 $\hat{\vec w}[n+1]$ 代回**同一时刻**观测，验算后验残差 $e'[n]$：

$$\begin{aligned}
e'[n]&=d[n]-\bigl(\hat{\vec w}[n]+\Delta\vec w[n]\bigr)^\top\vec x[n]\\
&=e[n]-\mu\,e[n]
  \frac{\|\vec x[n]\|_2^2}{\|\vec x[n]\|_2^2+\varepsilon}\\
&=e[n]\left(1-\mu
  \frac{\|\vec x[n]\|_2^2}{\|\vec x[n]\|_2^2+\varepsilon}\right).
\end{aligned}$$

当 $\|\vec x[n]\|_2^2\gg\varepsilon$ 时，$e'[n]\approx(1-\mu)e[n]$：由此可知 $0<\mu<2$ 保证单步后验误差绝对值严格收缩（$|1-\mu|<1$）；$\mu=1$ 一步落到垂足将后验误差归零；$\mu=1.8$ 越过超平面变号并保留 $80\%$ 幅度；$\mu=2$ 为振幅不衰减边界。

紧接下方的算例 6-1 将用三抽头具体数字复算这一单步后验减半规律。不过，NLMS 的局限也同样明确：NLMS 每拍只消除沿 $\vec x[n]$ 一维法向的分量，面对强有色语音仍会在近似平行的超平面间反复折返；且含底噪或双讲时取 $\mu=1$ 会把干扰全盘写进抽头，因此实际语音通信通常把工程步长标定在 $0.1$～$0.6$ 之间并配合双讲控制。

#### 算例 6-1：NLMS 的一步手算

**输入与口径**：设 $L=3$ 抽头滤波器，当前参考回归向量 $\vec x[n]=[1,\ 0.5,\ -0.5]^\top$，初始权重全零 $\hat{\vec w}[n]=[0,\ 0,\ 0]^\top$，麦克风当前采样 $d[n]=0.8$，步长 $\mu=0.5$，在非零能量窗口上忽略极小正则项（取 $\varepsilon=0$）。按式(6-2)～式(6-3)逐步复算：

1. **计算先验预测与先验残差**：因初值为零，回声副本 $\hat y[n]=\hat{\vec w}^\top[n]\vec x[n]$ 展开为 $0\times 1+0\times 0.5+0\times(-0.5)=0$，因果输出的先验残差 $e[n]=d[n]-\hat y[n]=0.8$。
2. **计算窗口能量分母**：$\|\vec x[n]\|^2=1^2+0.5^2+(-0.5)^2=1+0.25+0.25=1.5$。
3. **计算权重增量并更新系数**：代入式(6-3)，更新方向严格平行于当前输入向量 $\vec x[n]$：

    $$\begin{aligned}
    \Delta\vec w[n]
    &=\frac{0.5\times 0.8}{1.5}\begin{bmatrix}1\\0.5\\-0.5\end{bmatrix}
    =\frac{4}{15}\begin{bmatrix}1\\0.5\\-0.5\end{bmatrix}
    \approx\begin{bmatrix}0.267\\0.133\\-0.133\end{bmatrix},\\
    \hat{\vec w}[n+1]&=\hat{\vec w}[n]+\Delta\vec w[n]
    =\begin{bmatrix}4/15\\2/15\\-2/15\end{bmatrix}
    \approx\begin{bmatrix}0.267\\0.133\\-0.133\end{bmatrix}.
    \end{aligned}$$

4. **回看同一观测的后验残差**：用精确分数代入检验后验预测：

    $$\begin{aligned}
    \hat y'[n]&=\hat{\vec w}^\top[n+1]\vec x[n]\\
    &=\frac{4}{15}\times 1+\frac{2}{15}\times 0.5
      +\left(-\frac{2}{15}\right)\times(-0.5)\\
    &=\frac{4+1+1}{15}=\frac{6}{15}=0.4,
    \end{aligned}$$

    故后验残差 $e'[n]=0.8-0.4=0.4=(1-0.5)\,e[n]$，恰好减半。

**换一组输入再验“减半”规律**：改取 $\vec x[n]=[0.8,-0.4,0.4]^\top$、$d[n]=0.6$、$\hat{\vec w}[n]=\vec 0$、$\mu=0.5$。此时窗口能量 $\|\vec x[n]\|^2=0.64+0.16+0.16=0.96$，权重增量为 $(0.5\times 0.6/0.96)\,\vec x[n]=0.3125\,\vec x[n]=[0.25,-0.125,0.125]^\top$。代回同一输入得

$$\begin{aligned}
\hat y'[n]&=0.25\times 0.8+(-0.125)\times(-0.4)+0.125\times 0.4\\
&=0.2+0.05+0.05=0.3,
\end{aligned}$$

后验残差 $e'[n]=0.6-0.3=0.3$，依然精确等于 $(1-\mu)\,e[n]$。这说明单步后验缩放因子 $1-\mu$ 由正交投影结构决定，不依赖具体数字。但也要清醒看到：一步更新只消除了沿 $\vec x[n]$ 这一个一维方向上的误差分量，与 $\vec x[n]$ 正交的另外 $L-1$ 个子空间方向尚未修正，必须靠后续不同方向的输入向量继续提供梯度才能辨识整条路径。

![图25 NLMS 自适应过程](../figures/fig25_aec_nlms.png)

结合图18(d)与图25，可以把 NLMS 的系数逼近过程、失配与能量衰减的加权关系以及步长权衡读透。看图25（无噪、无近端干扰的纯线性路径匹配实验）：

- **图25(a)**：横轴为抽头索引 $\ell$，纵轴为无量纲滤波器系数，依次截取早期递增快照（$0$ 步、$300$ 步、$1200$ 步与 $6000$ 步），直观呈现 $\hat{\vec w}[n]$ 从全零初值出发逐步抬升主峰、补全反射抽头并贴合灰色真实响应 $h[\ell]$ 的渐进过程；
- **图25(b)**：采用双纵轴同时绘制**归一化系数失配分贝值** $10\log_{10}(\lVert\hat{\vec w}[n]-\vec h\rVert_2^2 / \lVert\vec h\rVert_2^2)$（左纵轴红色实线）与 $\mathrm{ERLE}$（右纵轴蓝色虚线，单位 $\mathrm{dB}$）。两条曲线整体趋势相反，但并非严格的等量镜像换算：记抽头误差向量为 $\tilde{\vec w}[n]=\vec h-\hat{\vec w}[n]$，在有色参考激励下，残余回声功率等于 $\tilde{\vec w}^\top[n]\mathbf R_{xx}\tilde{\vec w}[n]$，即由输入相关矩阵 $\mathbf R_{xx}$ 加权。举一个二抽头最小例子即可看明：设零均值回归向量的协方差矩阵为 $\mathbf R_{xx}=\operatorname{diag}(100,1)$，现有两组路径误差向量 $[0.1,0]^\top$ 与 $[0,0.1]^\top$；两者的欧氏范数同为 $0.1$，相对失配分贝值完全相同，但前者落在高能量方向上，产生的残余回声功率为 $100\times 0.1^2=1$，后者落在弱能量方向上，残余功率仅为 $1\times 0.1^2=0.01$，两者相差 $20\ \mathrm{dB}$；
- **图25(c)**：对比不同步长 $\mu$ 在有限观测时段内的收敛轨迹：无观测噪声时 $\mu$ 越接近 $1$ 下降越陡；但在真实含噪系统中，过大的 $\mu$ 会把底噪持续折算进权重，抬高**稳态失调（misadjustment）**——即权重在真值附近随机抖动所额外付出的残余回声功率与理论最小误差底之比。

#### 步长、正则项与充分激励

工程调参中，$\mu$、$\varepsilon$ 与参考信号的频谱跨度共同决定了 NLMS 能否稳定收敛到真实物理路径。

步长 $\mu$ 控制“收敛速度”与“抗噪稳健性”的折中：调大 $\mu$ 能加快冷启动与路径突变后的重收敛，但观测含底噪或双讲漏检尚未冻结时，大步长会把更多干扰写进抽头。

正则项 $\varepsilon$ 在物理量纲上必须与分母的窗口能量 $\|\vec x[n]\|^2$ 一致，均为信号幅度的平方。它可以取固定绝对能量地板，也可以写成随平滑参考能量 $P_x$ 浮动的 $\varepsilon=\eta P_x$，此时比例系数 $\eta$ 才是无量纲数。

需要注意：若信号从 $[-1,1)$ 浮点切换为 16 位有符号整数 $[-32768,32767]$，能量尺度会放大 $32768^2\approx 1.07\times 10^9$ 倍，不应原封不动沿用同一个绝对常数 $\varepsilon$。标定时建议依次扫描全零静音、低电平底噪播放与正常音量外放三档信号，确保静音期不除零、弱播放期有效步长又不被过度压低。

**为什么窄带参考会让多抽头滤波器“学不全”路径？** 先建立一个直观画面：窄带低频波变化非常平缓，相邻几拍的采样值 $x[n],x[n-1],x[n-2]$ 几乎一模一样。把它们排成回归向量送进滤波器时，滤波器只能分清这几个抽头之和是多少，却很难拆清哪一拍各自占多少权重。

回到代数上，从算例 6-1 第 3 步已知，NLMS 每一拍只沿当前 $\vec x[n]$ 方向修正权重。要在长时平均意义下唯一确定全部 $L$ 个抽头，正规方程 $\mathbf R_{xx}\vec w=\vec r_{xd}$（其中 $\mathbf R_{xx}=\mathbb{E}[\vec x[n]\vec x^\top[n]]$）必须满秩且良态，这一条件称为**充分激励（persistent excitation）**。

如果远端只播放一个频率不在 $0$ 或 $\pi$ 的稳态实正弦单音 $x[n]=A\cos(\Omega_0 n+\varphi)$，它在任意时刻的滞后序列都只能由 $\cos(\Omega_0 n)$ 和 $\sin(\Omega_0 n)$ 两个基函数线性张成，因此 $\operatorname{rank}(\mathbf R_{xx})=2$。一旦滤波器长度 $L\ge 3$，相关矩阵严格奇异，存在无穷多组抽头都能把这条单音抵消为零，待远端换成宽带人声就会立刻漏出回声（见算例 6-5）。

即便参考不是离散纯单音，而是在一段连续窄带数字角频率区间 $[-b,b]\subset[-\pi,\pi]$（$b>0$）内具有平坦功率谱密度、带外功率严格为零的带限随机过程，相关矩阵虽然在数学上满秩，也会随着带宽变窄而迅速病态化。我们可以把这个经典的傅里叶对偶关系完整推出来：

设零均值平稳实过程 $x[n]$ 的方差归一化为 $r[0]=\mathbb{E}[x^2[n]]=1$。为了使逆离散时间傅里叶变换（IDTFT）在零滞后处积分为 $1$，其在通带 $\Omega_{\mathrm{d}}\in[-b,b]$ 上的常数功率谱密度须取 $S_{xx}(\Omega_{\mathrm{d}})=\pi/b$，带外 $b<|\Omega_{\mathrm{d}}|\le\pi$ 处取 $0$。按维纳—辛钦定理计算整数滞后 $k$ 处的自相关序列 $r[k]=\mathbb{E}[x[n]x[n-k]]$：

$$\begin{aligned}
r[k]&=\frac{1}{2\pi}\int_{-\pi}^{\pi}
      S_{xx}(\Omega_{\mathrm{d}})\,
      e^{\mathrm{j}\Omega_{\mathrm{d}} k}\,\mathrm{d}\Omega_{\mathrm{d}}\\
&=\frac{1}{2\pi}\int_{-b}^{b}\frac{\pi}{b}
  e^{\mathrm{j}\Omega_{\mathrm{d}} k}\,\mathrm{d}\Omega_{\mathrm{d}}\\
&=\frac{e^{\mathrm{j}kb}-e^{-\mathrm{j}kb}}{\mathrm{j}2kb}
=\frac{\sin(kb)}{kb}
=\operatorname{sinc}\!\left(\frac{kb}{\pi}\right),\quad k\neq 0,
\end{aligned}$$

且连续极限给出 $r[0]=1$。于是，一个 $L=3$ 抽头回归向量 $\vec x[n]=[x[n],x[n-1],x[n-2]]^\top$ 的 $3\times 3$ 实对称 Toeplitz 自相关矩阵（第 $(i,j)$ 元为 $r[i-j]$）显式写为：

$$\mathbf R_{xx}=\begin{bmatrix}
1 & \dfrac{\sin b}{b} & \dfrac{\sin(2b)}{2b} \\
\dfrac{\sin b}{b} & 1 & \dfrac{\sin b}{b} \\
\dfrac{\sin(2b)}{2b} & \dfrac{\sin b}{b} & 1
\end{bmatrix}.$$

从这个 $3\times 3$ 矩阵能直观看出窄带病态的根源：当通带半宽 $b$ 越缩越窄时，$\sin(kb)/(kb)\approx 1-(kb)^2/6$ 越来越逼近 $1$，矩阵的三列几乎退化成一模一样的 $[1,1,1]^\top$，相邻采样高度共线。具体代入三组带宽计算特征值：

- 宽带半带激励 $b=\pi/2$：$r[1]=2/\pi\approx 0.6366$，$r[2]=0$，最小特征值 $\lambda_{\min}\approx 0.0997$，二范数条件数 $\kappa_2(\mathbf R_{xx})=\lambda_{\max}/\lambda_{\min}$ 约为 $19$，三个特征方向都能顺畅收敛；
- 窄带激励 $b=\pi/8$：$r[1]\approx 0.9745$，$r[2]\approx 0.9003$，最小特征值骤降到 $\lambda_{\min}\approx 3.57\times 10^{-4}$，条件数升至约 $8134$；
- 极窄带激励 $b=\pi/32$：$r[1]\approx 0.9984$，$r[2]\approx 0.9936$，最小特征值仅剩 $\lambda_{\min}\approx 1.38\times 10^{-6}$，条件数高达约 $217\text{ 万}$。

虽然这三组矩阵的行列式都严格大于零（理论上可逆），但在条件数高达百万量级时，小步长下最慢与最快模态的时间常数相差约百万倍，有限长语音片段上的微小观测噪声也会在高频差模方向上被剧烈放大。工程排障时先用白噪声或扫频宽带信号确认硬件通路与最大可达 ERLE，再换真实节目源检验收敛速度（见练习 [E06-23](#e06-23)、[E06-24](#e06-24)），依据正在于此。

最后留一道直观辨析：**单个单位脉冲 $x=[1,0,0,\ldots]$ 算不算充分激励？** 脉冲滑过 $L$ 个抽头位置时虽依次取遍全部标准正交基方向（样本外积和恰为 $\mathbf I_L$），但每个方向在整个时间轴上只出现一次；在 $0<\mu<1$ 的在线迭代下，仅凭单次扫过无法把初始失配收敛到零（完整三拍手算与结论留待练习 [E06-01](#e06-01) 独立验算）。

<a name="sec-6-2"></a>

### 6.2 分区块频域自适应滤波（PBFDAF）

当房间混响较长或采样率升至 $48\ \mathrm{kHz}$ 时，直接运行逐样本时域 NLMS 会同时撞上两道墙：乘加计算量过高，以及有色语音激励下收敛偏慢。

本节聚焦实时工业 AEC 最核心的线性加速底座——**分区块频域自适应滤波（PBFDAF）**：§6.2.1 建立逐块重叠保存卷积与更新闭环，§6.2.2 用矩阵算子拆解频域多抽头 NLMS 与时域投影约束；其余五类高阶线性自适应路线（子带、IPNLMS、APA、RLS 与频域卡尔曼）统一集中到 §6.6，以便初学者先顺畅走通整条 AEC 主线。

先算一笔时域基线的乘加账。对长度 $L$ 的时域 NLMS，每一拍卷积预测 $\hat{\vec w}^\top[n]\vec x[n]$ 与权重更新 $\Delta\vec w[n]$ 各需 $L$ 次乘法；若朴素重算 $\|\vec x[n]\|^2$ 则再加 $L$ 次，合计约 $3L$ 次乘法/样本。

利用滑窗移位关系 $p_n=p_{n-1}+x^2[n]-x^2[n-L]$ 递推分母能量，可把能量项降为常数次运算（长时浮点运行需定期重算真实平方和以防舍入漂移）。但滤波与更新两项仍刚性消耗 $2L$ 次乘法：例如 $L=3$、输入 $1,2,3,4$ 时，前窗能量 $14$ 经移位更新为 $14+16-1=29$，与直接重算一致，但核心 $2L$ 次乘加并未减少。

换成具体设备规格：窄带 $8\ \mathrm{kHz}$、$L=1024$（覆盖 $128\ \mathrm{ms}$）时，朴素口径约需 $2458\text{ 万}$次乘法/秒，递推能量核心项也需约 $1638\text{ 万}$次/秒；到了高清会议常用的 $48\ \mathrm{kHz}$、$L=4096$（约 $85.3\ \mathrm{ms}$），单声道时域核心乘加就升至每秒近 $4\text{ 亿}$次，多麦克风并发时难以承受。这正是工业界转向分区频域架构的直接动因。

<a name="sec-6-2-1"></a>

#### 6.2.1 PBFDAF：从长回声路径到逐块更新

如果直接用单块频域自适应滤波（FDAF）把一条 $4096$ 抽头路径一次性变到频域，就必须攒够 $4096$ 个新采样才做一次块卷积，仅成块等待时间在 $16\ \mathrm{kHz}$ 下就高达 $256\ \mathrm{ms}$，实时通话无法接受。

**分区块频域自适应滤波（Partitioned-Block Frequency-Domain Adaptive Filtering，PBFDAF）**沿用多延迟块频域（MDF；[Soo & Pang, 1990](https://doi.org/10.1109/29.103078)）的分治思想：把总长 $L$ 的抽头切成 $P=\lceil L/N\rceil$ 个长度为 $N$ 的短分区，每次只等 $N$ 个新采样（如 $N=64$ 或 $128$，仅 $4$ 或 $8\ \mathrm{ms}$），再用长度 $2N$ 的快速傅里叶变换（FFT）完成重叠保存（overlap-save）线性卷积。若 $L$ 不是 $N$ 的整数倍，末分区尾部空位固定补零，不代表新增可学习的物理抽头。

进入符号前，先用三幅物理动作记住整套机制：第一，**切分区降延迟**——例如把 $32\ \mathrm{ms}$ 房间路径切成 $4$ 个 $8\ \mathrm{ms}$ 短块，每凑齐 $8\ \mathrm{ms}$ 新音频就能立刻运算，四个分区各自接管对应时刻的历史反射；第二，**双倍长防撞缓冲**——FFT 天生做的是首尾相连的“贪吃蛇穿墙”式循环卷积，把窗口拉长到 $2N$ 并在前半段塞进上一块老样本，正是给尾部折回的污染专门垫出一块防撞缓冲垫；第三，**统一前后补零方向**——新样本与有效误差始终住在 $2N$ 数组的后半段，所以算误差谱前必须把有效误差**左补零**，而抽头按相对滞后 $0$ 到 $N-1$ 住在前半段，所以权重始终**右补零**并在更新后清零后 $N$ 点。

先把块号、分区号与频点索引定准。设负时间采样全为零，第 $m$ 块新到达的 $N$ 个参考样本记为 $b_m=[x[mN],\ldots,x[mN+N-1]]$。把上一块末尾的 $N$ 个历史样本拼在新块前面，组成长度 $2N$ 的重叠输入窗 $u_m=[b_{m-1},b_m]$，作 $2N$ 点正变换得复频谱 $X(k,m)=\operatorname{FFT}_{2N}(u_m)$（$k=0,\ldots,2N-1$）。

与此同时，把第 $p$ 段路径抽头 $h_p=[h[pN],\ldots,h[pN+N-1]]$（$p=0,\ldots,P-1$）在末尾补 $N$ 个零扩成 $[h_p,0_N]$，对应的频域自适应权重记为 $W_p(k,m)$。各分区与历史参考谱的配对关系如下表所示：

| 时域路径的位置 | 使用的参考谱 | 它在本块输出中代表什么 |
|---|---|---|
| $p=0$，抽头 $0,\ldots,N-1$ | $X(k,m)$ | 当前及紧邻的参考样本产生的直达与早反射回声 |
| $p=1$，抽头 $N,\ldots,2N-1$ | $X(k,m-1)$ | 延迟 $1$ 个分区的参考历史产生的回声 |
| $p=P-1$，最后 $N$ 个位置 | $X(k,m-P+1)$ | 长混响尾部；末分区不足 $N$ 处固定为零 |

这张表揭示了分区加速的核心机制：“第 $p$ 个频域分区”对应时域脉冲响应的第 $p$ 段抽头，与之相乘的恰好是 $p$ 块之前已算好并缓存在延迟线里的参考频谱 $X(k,m-p)$。每来一块新数据，系统只需对最新拼接窗 $u_m$ 计算 $1$ 次 FFT，把旧谱沿延迟线平移一格即可复用。这也带来一条硬性状态纪律：**即使双讲期间冻结权重更新，参考频谱历史移位也不可暂停**，否则下一块的回声预测就会与真实播放时间轴错位。

**先预测有效半块，再形成先验残差。** 第 $m$ 块到来时，先用更新前的旧权重在每个频点累加 $P$ 个分区的频域乘积 $Q_m(k)=\sum_{p=0}^{P-1}W_p(k,m)X(k,m-p)$，再经 $2N$ 点逆快速傅里叶变换（IFFT）回到时域得到长度 $2N$ 的循环卷积序列 $q_m$。

根据重叠保存原理，若每个分区的时域抽头只占前 $N$ 个位置，分区线性卷积的尾部最多有 $N-1$ 点折回块首，索引 $N-1$ 虽未折回但仍属上一块末尾。把前 $N$ 点一并舍弃，后 $N$ 点才是当前块的精确线性卷积输出 $\hat y_m$。用块内局部下标 $r=0,\ldots,N-1$ 写出因果预测流程（固定频点省略 $k$，简写 $W_{p,m}$ 与 $X_{m-p}$）：

$$\begin{aligned}
Q_m&=\sum_{p=0}^{P-1}W_{p,m}X_{m-p},\\
q_m&=\operatorname{IFFT}_{2N}(Q_m),\\
\hat y_m[r]&=q_m[N+r],\\
e_m[r]&=d_m[r]-\hat y_m[r].
\end{aligned}\tag{6-4}$$

只要每个分区的频域权重 $W_p(k,m)$ 确实由“前 $N$ 点合法抽头、后半段补零”的时域序列变换而来（末短分区仅占前 $L-(P-1)N$ 点），式(6-4)取出的后半块 $\hat y_m$ 在代数上就与长度 $L$ 的直接时域 FIR 卷积严格相等。

**构造误差谱时同样必须在前半块补零。** 拿到长度 $N$ 的有效先验残差 $e_m$ 后，必须在前 $N$ 个位置填零排成 $[0_N,e_m]$，再作变换得到 $E(k,m)=\operatorname{FFT}_{2N}([0_N,e_m])$。若直接拿观测谱减去完整循环卷积谱 $Q_m$，被舍弃的前半块就会溜进频域误差并污染梯度（§6.2.2 将给出完整矩阵证明，各类变体对照见 [Shynk, *IEEE SPM*, 1992, §IV](https://course.ece.cmu.edu/~ece792/handouts/Shynk92.pdf)）。

从渐近复杂度看，每块预测与相关运算都要遍历全部 $P=\lceil L/N\rceil$ 个分区：无时域梯度约束时，平均到每个新采样的核心运算量约为 $O(\log N + L/N)$；若每块对全部 $P$ 个分区执行一次合法抽头投影（IFFT 清零后半段再 FFT），会额外增加约 $O((L/N)\log N)$ 的变换开销。实际常数因子还受实数半谱共轭对称复用与约束周期影响（参见 [KU Leuven DSP-CIS 第 13 章](https://homes.esat.kuleuven.be/~dspuser/DSP-CIS/2018-2019/material/chapter13.pdf)）。

#### 算例 6-2：PBFDAF 选定核心算子的乘法计数

**输入与口径**：取滤波器总长 $L=1024$、块长 $N=128$、采样率 $8\ \mathrm{kHz}$，比较逐样本时域 NLMS 与分区数 $P=L/N=8$、FFT 长度 $2N=256$ 的 PBFDAF 在**选定核心算子**上的实数乘法次数。此计数用于展示分块降阶的数量级原理，不等同于特定 FFT 库的实测耗时。

**时域 NLMS 基准**：每样本滤波 $L$ 次、更新 $L$ 次；朴素重算窗口能量再加 $L$ 次，共 $3L=3072$ 次实乘法/样本；采用滑窗递推能量时核心项为 $2L=2048$ 次实乘法/样本。

**PBFDAF 逐块分解**：每攒齐 $N=128$ 个新参考样本，每块依次执行：

1. 对拼接参考块 $u_m$ 作 $1$ 次 $256$ 点正变换，此前 $7$ 个历史分区的频谱沿缓存移位复用；
2. 对 $8$ 个分区各做一次长度 $256$ 的逐频点复数乘法并累加，随后作 $1$ 次 $256$ 点 IFFT 取出后半块预测 $\hat y_m$；
3. 对零填充有效误差 $[0_{128},e_m]$ 作 $1$ 次 $256$ 点 FFT，再与 $8$ 个分区的共轭参考谱各做一次长度 $256$ 的逐点复乘形成频域更新方向；
4. 若启用逐分区严格时域梯度约束，每个分区还需作 $1$ 次 IFFT 清零后 $128$ 个非法位置、再作 $1$ 次 FFT 回到频域（共增加 $2P=16$ 次变换）；无约束版省去此步，轮流间歇约束版按执行比例折算。

为使纸面算术透明可复核，暂不折算实信号半谱共轭对称（工业实数 FFT 仅存 $N+1=129$ 个独立频点，乘法约省一半），统一按完整 $2N=256$ 点复数变换 $4N\log_2(2N)=4096$ 次实乘法、每次 $256$ 点复乘 $1024$ 次实乘法核算：

- **无梯度约束核心项**：每块含 $3$ 次变换与 $16$ 次复谱相乘，共 $3\times 4096 + 16\times 1024 = 28672$ 次/块，折合每样本 $224$ 次；
- **每块全分区约束核心项**：再加 $16$ 次变换 $65536$ 次/块，合计 $94208$ 次/块，折合每样本 $736$ 次。

若每块显式重算全部 $8$ 个分区的 $|X|^2=(\operatorname{Re} X)^2+(\operatorname{Im} X)^2$，会再增 $4096$ 次实乘法/块（$32$ 次/样本），两项分别升至 $256$ 与 $768$ 次/样本（不含求和、除法与步长缩放）。

按实乘法统一比较。若省去能量计算，只对照滤波与更新的核心项，则 PBFDAF 的 $224$ 与 $736$ 分别约为逐样本时域 NLMS 的 $2048$ 次的 $1/9.1$ 和 $1/2.8$，后者只计用滑窗递推能量时的核心项。两侧都显式重算能量时，则比较 $256$ 与 $768$ 对 $3072$，分别为 $1/12$ 和 $1/4$。

上述计数以**逐样本时域 NLMS**为基准。若对照的是采用相同块长、分区数与约束安排的频域多抽头 NLMS，二者执行同一频域算子（分类见 [MathWorks 频域自适应滤波文档](https://www.mathworks.com/help/dsp/ref/dsp.frequencydomainadaptivefilter-system-object.html)）。

**块长与等待延迟的折中**。在 $N=128$、采样率 $8\ \mathrm{kHz}$ 下，凑齐一块新采样需 $16\ \mathrm{ms}$；注意 $2N=256$ 点 FFT 的前半段取自已到齐的上一块历史，**并不需要额外再等 $16\ \mathrm{ms}$ 未来数据**。端到端延迟还叠加了声卡缓冲与调度开销。固定 $L=4096$、$16\ \mathrm{kHz}$（总覆盖 $256\ \mathrm{ms}$），调整新块长度 $N$ 只改变等待时长与分区遍历次数的权衡：

| 新块 $N$（样本） | 分区 $P$ | FFT 点数 $2N$ | 每块新数据时长 | 状态/延迟解释 |
|---:|---:|---:|---:|---|
| 64 | 64 | 128 | 4 ms | 新数据凑块等待短，但需遍历 64 个分区的乘加与缓存 |
| 128 | 32 | 256 | 8 ms | 实时语音通信常用的延迟与算力折中点 |
| 256 | 16 | 512 | 16 ms | 分区数减半，但凑块等待拉长至 16 ms |

实际选型需把凑块时长放进整机声学环路延迟预算中实测，并非 $N$ 越大总耗时就一定越低。

#### 算例 6-3：两个样本一块，为什么要丢掉前半块

**输入与口径**：取最小分区尺寸 $N=2$、$P=2$（总长 $L=4$），固定路径 $h=[1,2\mid 3,4]$（竖线标出分区边界），输入参考 $x=[1,2,3,4]$，负时刻采样为零。先按式(6-1)直接做时域线性卷积作为真值基准：

- $y[0]=1\times 1=1$；
- $y[1]=1\times 2+2\times 1=4$；
- $y[2]=1\times 3+2\times 2+3\times 1=10$；
- $y[3]=1\times 4+2\times 3+3\times 2+4\times 1=20$，即前四拍真值输出为 $[1,4,10,20]$。

现在用重叠保存分区卷积逐块复算：

1. **第 $m=0$ 块（输出时刻 $n=0,1$）**：将两点历史零与新块 $[1,2]$ 拼成 $u_0=[0,0,1,2]$，与补零后的首分区 $[1,2,0,0]$ 作四点循环卷积得 $[4,0,1,4]$（末尾 $2\times 2=4$ 折回第 $0$ 点）；历史谱 $X_{-1}$ 为零，丢弃前两点 $[4,0]$，保留后两点得 $\hat y_0=[1,4]$，与真值前两拍完全吻合。
2. **第 $m=1$ 块（输出时刻 $n=2,3$）**：将上块 $[1,2]$ 与新块 $[3,4]$ 拼成 $u_1=[1,2,3,4]$。

    - 首分区支路（$p=0$）：$u_1$ 与 $[1,2]$ 的完整五点线性卷积为 $[1,4,7,10,8]$；在长度 $4$ 上循环卷积时，第 $5$ 点 $8$ 折回加到第 $0$ 点（$1+8=9$），变成 $[9,4,7,10]$。第 $0$ 点受循环混叠污染，第 $1$ 点属上一块时刻，舍弃前两点 $[9,4]$ 后，保留的后两点 $[7,10]$ 干净无损。
    - 第二分区支路（$p=1$）：读取**上一块**输入 $u_0=[0,0,1,2]$ 与 $[3,4,0,0]$ 作四点循环卷积得 $[8,0,3,10]$（末尾 $2\times 4=8$ 折回第 $0$ 点），舍弃前两点 $[8,0]$，取出有效后两点 $[3,10]$。
    - 两支路有效半块相加：$[7,10]+[3,10]=[10,20]$，与时域直接卷积真值完全一致。倘若第二分区误读当前块 $u_1$，或者把循环卷积前两点留作输出，结果都会出错。

**PBFDAF 的频域更新式。** 记第 $m$ 块、频点 $k$ 处由零填充有效残差 $[0_N,e_m]$ 变换得到的先验误差谱为 $E_m=E(k,m)$，$\mu$ 为块步长，$\delta>0$ 为防止静音除零的功率地板。在固定频点 $k$ 上按全部 $P$ 个分区的参考功率总和归一化，得到**投影前候选权重**更新式：

$$\begin{aligned}
R_m&=\delta+\sum_{q=0}^{P-1}|X_{m-q}|^2,\\
\Delta W_{p,m}&=\mu\frac{E_mX_{m-p}^*}{R_m},\\
\widetilde W_{p,m+1}&=W_{p,m}+\Delta W_{p,m}.
\end{aligned}\tag{6-5}$$

式(6-5)中，预测谱为 $\sum_p W_{p,m}X_{m-p}$，因此第 $p$ 分区权重对误差的敏感方向由其配对输入 $X_{m-p}$ 的复共轭 $X_{m-p}^*$ 决定。分母 $R_m$ 汇总了参与当前频点预测的全部 $P$ 个历史块能量；工业实现常对功率谱做跨块指数平滑，以抑制突发语音起始帧造成的分母剧烈跳变。§6.2.2 将比较同一块在频域更新前后的有效误差，再检查合法抽头约束对结果的影响。

拿到式(6-5)的候选谱 $\widetilde W_{p,m+1}$ 后，无约束版本直接令 $W_{p,m+1}=\widetilde W_{p,m+1}$；严格受约束版本则对每个分区执行一次跨频点投影：将 $2N$ 个频点的 $\widetilde W_{p,m+1}(k)$ 作 IFFT 回到时域，把后 $N$ 个循环相关非法位置（及末短分区的补零位）置零，再作 FFT 得到下一块权重 $W_{p,m+1}(k)$。单块完整闭环归纳为六步：

1. 拼接上一块参考与当前新块形成 $u_m$，计算 $X_m$ 并压入 $P$ 级参考谱延迟线；
2. 用**本块更新前**的旧权重 $W_{p,m}$ 与 $X_m,\ldots,X_{m-P+1}$ 逐频相乘求和，经 IFFT 取出后半块作为回声预测 $\hat y_m$；
3. 计算有效先验残差 $e_m=d_m-\hat y_m$ 作为本块音频输出；
4. 在前半块补零构造 $[0_N,e_m]$ 并做 FFT 得 $E_m$，按式(6-5)算出各分区候选谱 $\widetilde W_{p,m+1}$；
5. 按所选策略执行（或轮流执行）时域合法抽头清零投影，提交为新权重 $W_{p,m+1}$；
6. 缓存当前时域参考块 $b_m$ 供下一块拼接使用（双讲冻结时仅跳过第 4、5 步，第 1～3 与第 6 步照常运行）。

![图34 PBFDAF 的预测、有效误差与分区更新流程](../figures/fig34_aec_pbfdaf_flow.png)

对照图34的两个子图，可以把“两处截断/补零”的位置与职责分清：

- **图34(a)**：上半部为真实声学回声叠加近端与噪声的物理通道，下半部为 PBFDAF 的数字预测通道：参考谱历史 $X_m,\ldots,X_{m-P+1}$ 逐块右移，与旧权重 $W_p(m)$ 相乘累加并做 IFFT 后，在预测支路执行第一次裁剪——**丢弃不属于当前块的前 $N$ 点**，只拿后 $N$ 点去减 $d_m$；
- **图34(b)**：展示误差回传与权重更新支路：有效残差 $e_m$ 先在前半块补 $0_N$ 再做 FFT 生成候选增量，若走梯度约束支路，则在时域执行第二次裁剪——**将候选权重后 $N$ 点非法抽头清零**后再变回频域；紫色虚线代表双讲冻结控制，它只切断权重写入，不阻断(a)中的参考移位与先验预测。

<a name="sec-6-2-2"></a>

#### 6.2.2 频域多抽头 NLMS：抽头是什么，何时等于 PBFDAF

文献与开源讨论中常把某类频域算法称作“频域多抽头 NLMS”。遇到这个名称时，第一件事是追问：**它的“多抽头”究竟沿哪个维度排列？** 记忆重叠保存全部矩阵投影的一句口诀是：**前向丢前 $N$ 点滤循环，反向清后 $N$ 点防分区重叠**。下面把最常见的两种数学结构拆开对比，并用矩阵代数导出重叠保存块梯度与无投影更新的同块残差近似式。

**第一种结构：固定频点上沿 $P$ 个参考块延迟排列。** 固定频点 $k$，把当前至过去 $P-1$ 块的参考谱排成 $P\times 1$ 复列向量 $\vec X_m(k)=[X(k,m),X(k,m-1),\ldots,X(k,m-P+1)]^\top$，把 $P$ 个分区的频域权重排成 $\vec W_m(k)=[W_0(k,m),\ldots,W_{P-1}(k,m)]^\top$。这里采用实转置 $^\top$ 而非共轭转置 $^H$，使频域预测内积直接写成 $\vec W_m^\top(k)\vec X_m(k)$。于是式(6-5)在单频点上合并为向量形式：

$$\begin{aligned}
\Delta\vec W_m(k)
&=\mu\frac{\vec X_m^*(k)E(k,m)}
          {\|\vec X_m(k)\|_2^2+\delta},\\
\widetilde{\vec W}_{m+1}(k)
&=\vec W_m(k)+\Delta\vec W_m(k),
\end{aligned}$$

其中上标 $*$ 表示逐元素复共轭。例如在某频点取 $P=2$、$\vec X=[1,2]^\top$、$E=0.3$、$\mu=0.5$、$\delta=1$，分母为 $1^2+2^2+1=6$，两个分区的候选增量即为 $0.5\times 0.3\times[1,2]^\top/6=[0.025,0.05]^\top$。

表面看，它像“每个频点各自跑一条 $P$ 抽头复数 NLMS”。但它为何能优化时域有效残差，又为何不能省掉前半块补零和时域投影？下面借助矩阵共轭转置反转律 $(\mathbf A\mathbf B)^H=\mathbf B^H\mathbf A^H$、DFT 将循环卷积化为逐点乘法的性质，以及正交缩放关系 $\mathbf F^H\mathbf F=2N\,\mathbf I_{2N}$（[第 0 章 §0.2](00_math-foundations.md#sec-0-2)），把重叠保存写成矩阵算子拆解清楚。

重叠保存的核心是两张位置严格互补的时域掩膜：合法滤波器权重必须住在 $2N$ 点数组的前半段（**权重右补零**），而有效输出与有效误差必须住在后半段（**残差左补零**）。为避开后文新息协方差 $\mathbf S_m$ 与功率谱 $\mathbf S_{XX}$，本书将后半块选择矩阵记为 $\mathbf J_{\mathrm{os}}$（下标 $\mathrm{os}$ 指 overlap-save）：

| 算子与转置 | 矩阵定义与维度 | 物理职责（补零 / 截取位置） | 对应频域投影阵 |
|---|---|---|---|
| **权重掩膜** $\mathbf U,\ \mathbf U^\top$ | $\mathbf U=[\mathbf I_N\ \mathbf 0_{N\times N}]^\top\in\mathbb{R}^{2N\times N}$ | $\mathbf U$ 将合法抽头**右补零**；$\mathbf U^\top$ 截前 $N$ 个合法抽头 | $\mathbf G=\mathbf F\mathbf U\mathbf U^\top\mathbf F^{-1}$（清零后 $N$ 位） |
| **残差掩膜** $\mathbf J_{\mathrm{os}},\ \mathbf J_{\mathrm{os}}^\top$ | $\mathbf J_{\mathrm{os}}=[\mathbf 0_{N\times N}\ \mathbf I_N]\in\mathbb{R}^{N\times 2N}$ | $\mathbf J_{\mathrm{os}}$ 截后 $N$ 个有效预测；$\mathbf J_{\mathrm{os}}^\top$ 将残差**左补零** | $\mathbf C=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}$（清零前 $N$ 位） |
| **互补正交性** | $\mathbf U\mathbf U^\top+\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}=\mathbf I_{2N}$ | 两段时域区间互斥互补，$\mathbf U^\top\mathbf U=\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top=\mathbf I_N$ | $\mathbf G+\mathbf C=\mathbf I_{2N}$，且 $\mathbf G\mathbf C=\mathbf 0$ |

拿最小尺寸 $N=2$（$2N=4$）把这两个矩阵写出来，就能看出它们其实是两个极简的零一乘法开关：

$$\mathbf U=\begin{bmatrix}1&0\\0&1\\0&0\\0&0\end{bmatrix},\qquad
\mathbf J_{\mathrm{os}}=\begin{bmatrix}0&0&1&0\\0&0&0&1\end{bmatrix}.$$

拿 $\mathbf U$ 去乘两抽头权重 $[w_0,w_1]^\top$，立刻右补两个零变成 $[w_0,w_1,0,0]^\top$；拿 $\mathbf J_{\mathrm{os}}$ 去乘四点循环卷积输出 $[q_0,q_1,q_2,q_3]^\top$，直接丢掉前两点只留后两点 $[q_2,q_3]^\top$；反过来拿 $\mathbf J_{\mathrm{os}}^\top$ 去乘有效残差 $[e_0,e_1]^\top$，便左补两个零变成 $[0,0,e_0,e_1]^\top$。

记 $\mathbf F\in\mathbb{C}^{2N\times 2N}$ 为正向 DFT 矩阵（第 $(k,r)$ 元为 $e^{-\mathrm{j}2\pi kr/(2N)}$），由正交关系 $\mathbf F^H\mathbf F=2N\,\mathbf I_{2N}$ 得到逆变换及其共轭转置恒等式：

$$\begin{aligned}
\mathbf F^{-1}&=\frac{1}{2N}\mathbf F^H,\\
\mathbf F^H&=2N\,\mathbf F^{-1},\qquad
(\mathbf F^{-1})^H=\frac{1}{2N}\mathbf F.
\end{aligned}$$

跨频点推导中，把沿全部 $2N$ 个频点竖排的整块复列向量记作不带 $(k)$ 的 $\vec W_{p,m},\vec X_{m-p},\vec Q_m,\vec D_m,\vec E_m\in\mathbb{C}^{2N}$，以区别于单频点的 $P$ 维向量 $\vec X_m(k)$。

令总频域预测为 $\vec Q_m=\sum_{p=0}^{P-1}\vec W_{p,m}\odot\vec X_{m-p}$（$\odot$ 为逐元素 Hadamard 积），经 $\mathbf F^{-1}$ 回到时域并用 $\mathbf J_{\mathrm{os}}$ 取出后半块有效预测 $\hat{\vec y}_m=\mathbf J_{\mathrm{os}}\mathbf F^{-1}\vec Q_m$。将有效残差 $\vec e_m=\vec d_m-\hat{\vec y}_m\in\mathbb{R}^N$ 经 $\mathbf J_{\mathrm{os}}^\top$ 左补零再变到频域，得到误差谱列向量：

$$\begin{aligned}
\vec D_m&=\mathbf F\mathbf J_{\mathrm{os}}^\top\vec d_m,\\
\mathbf C&=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1},\\
\vec E_m&=\mathbf F\mathbf J_{\mathrm{os}}^\top(\vec d_m-\mathbf J_{\mathrm{os}}\mathbf F^{-1}\vec Q_m)\\
&=\vec D_m-\mathbf C\vec Q_m.
\end{aligned}\tag{6-6}$$

逐项代读式(6-6)：$\vec D_m\in\mathbb{C}^{2N}$ 是左补零后的麦克风观测谱；$\mathbf C\in\mathbb{C}^{2N\times 2N}$ 是频域有效区投影算子。因 $\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}=\operatorname{diag}(\mathbf 0_N,\mathbf I_N)\neq\mathbf I_{2N}$，$\mathbf C$ 是耦合全部频点的非对角循环阵，故 $\vec E_m$ 一般不等于 $\vec D_m-\vec Q_m$。

再把合法时域抽头 $\vec w_p\in\mathbb{R}^N$ 经 $\mathbf U$ 右补零变到频域 $\vec W_{p,m}=\mathbf F\mathbf U\vec w_p$，与参考谱 $\vec X_{m-p}$ 逐点相乘即左乘对角阵 $\operatorname{diag}(\vec X_{m-p})$，再经 $\mathbf F^{-1}$ 与 $\mathbf J_{\mathrm{os}}$ 截出有效后半块，构成第 $p$ 分区的 $N\times N$ 时域线性卷积算子：

$$\mathbf A_{p,m}=\mathbf J_{\mathrm{os}}\mathbf F^{-1}
\operatorname{diag}(\vec X_{m-p})\mathbf F\mathbf U.$$

定义本块有效残差平方和目标 $J_m=\frac{1}{2}\|\vec e_m\|_2^2$，对实向量 $\vec w_p\in\mathbb{R}^N$ 求负梯度：

$$\begin{aligned}
\vec e_m&=\vec d_m-\sum_{p=0}^{P-1}\mathbf A_{p,m}\vec w_p,\\
J_m&=\frac{1}{2}\|\vec e_m\|_2^2,\\
-\nabla_{\vec w_p}J_m&=\mathbf A_{p,m}^H\vec e_m.
\end{aligned}\tag{6-7}$$

有读者可能会问：$\mathbf A_{p,m}$ 描述的是实数时域卷积，本身是实矩阵，为什么式(6-7)不写成实转置 $\mathbf A_{p,m}^\top$ 而写成共轭转置 $\mathbf A_{p,m}^H$？因为对实矩阵两者严格相等（$\mathbf A_{p,m}^\top=\mathbf A_{p,m}^H$），而写成 $^H$ 方便直接对内部包含的复数傅里叶因子 $\mathbf F,\mathbf F^{-1},\operatorname{diag}(\vec X_{m-p})$ 统一使用反转律，自然把共轭参考谱 $\vec X_{m-p}^*$ 翻出来。

逐项展开式(6-7)最后一行的伴随算子 $\mathbf A_{p,m}^H\vec e_m$：依次应用 $(\mathbf A\mathbf B)^H=\mathbf B^H\mathbf A^H$、实矩阵 $\mathbf J_{\mathrm{os}},\mathbf U$ 的共轭转置等于实转置，以及 $\mathbf F^H=2N\,\mathbf F^{-1}$ 与 $(\mathbf F^{-1})^H=\frac{1}{2N}\mathbf F$：

$$\begin{aligned}
\mathbf A_{p,m}^H\vec e_m
&=\bigl(\mathbf J_{\mathrm{os}}\mathbf F^{-1}
  \operatorname{diag}(\vec X_{m-p})\mathbf F\mathbf U\bigr)^H\vec e_m\\
&=\mathbf U^\top\mathbf F^H
  \operatorname{diag}(\vec X_{m-p}^*)\,
  (\mathbf F^{-1})^H\mathbf J_{\mathrm{os}}^\top\vec e_m\\
&=\mathbf U^\top\bigl(2N\,\mathbf F^{-1}\bigr)
  \operatorname{diag}(\vec X_{m-p}^*)
  \left(\frac{1}{2N}\mathbf F\right)\mathbf J_{\mathrm{os}}^\top\vec e_m\\
&=\mathbf U^\top\mathbf F^{-1}
  \bigl(\vec X_{m-p}^*\odot(\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m)\bigr)\\
&=\mathbf U^\top\operatorname{IFFT}_{2N}(\vec X_{m-p}^*\odot\vec E_m).
\end{aligned}$$

逐项代读上式算子分工：因子 $2N$ 与 $\frac{1}{2N}$ 精确抵消；最右端的 $\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m$ 恰好生成左补零有效误差谱 $\vec E_m$；中间 $\vec X_{m-p}^*\odot\vec E_m$ 完成频域互相关；最左端的 $\mathbf U^\top\operatorname{IFFT}_{2N}(\cdot)$ 回到时域并只截取前 $N$ 个合法抽头位置（实输入与实误差下虚部严格抵消为零），再左乘 $\mathbf F\mathbf U$ 变回频域即等价于施加投影阵 $\mathbf G=\mathbf F\mathbf U\mathbf U^\top\mathbf F^{-1}$。

**同块后验误差的计算。** 利用 $\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top=\mathbf I_N$，先验证投影阵 $\mathbf C$ 作用在补零误差谱 $\vec E_m=\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m$ 上保持不变：

$$\begin{aligned}
\mathbf C\vec E_m
&=\bigl(\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}\bigr)
  \bigl(\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m\bigr)\\
&=\mathbf F\mathbf J_{\mathrm{os}}^\top
  (\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top)\vec e_m
 =\vec E_m.
\end{aligned}$$

暂不施加时域梯度约束且在 $\delta\ll\sum_{q=0}^{P-1}|X_{m-q}|^2$ 时，将式(6-5)候选增量 $\Delta W_{p,m}$ 代回预测谱得 $\Delta Q_m=\sum_{p=0}^{P-1}\Delta W_{p,m}X_{m-p}\approx\mu E_m$。结合式(6-6)与 $\mathbf C\vec E_m=\vec E_m$，本块后验有效误差谱收缩为：

$$\begin{aligned}
\vec E_m^+
&=\vec D_m-\mathbf C(\vec Q_m+\Delta\vec Q_m)\\
&=\vec E_m-\mathbf C\Delta\vec Q_m
\approx \vec E_m-\mu\mathbf C\vec E_m=(1-\mu)\vec E_m,
\end{aligned}$$

在上述无投影近似下，当前块的误差幅度缩小要求 $|1-\mu|<1$，即 $0<\mu<2$。加上合法抽头投影 $\mathbf G$ 后，只有当候选更新的能量均匀撒在 $2N$ 个时域位置、没有任何方向偏心（统计上称为各向同性）时，截去后半段才恰好平均保留一半能量；若更新增量全部落在前 $N$ 个合法位置，就会被 $100\%$ 保留，反之若全部落在后 $N$ 个非法位置，就会被整段清零。

因此，加上投影 $\mathbf G$ 后，个别单块甚至可能出现后验残差反而略高于先验残差的过冲。用一个最小受约束反例逐步验算：取单分区 $P=1$、单抽头 $N=1$（$2N=2$）、$\mu=\delta=1$。先冻结第 $0$ 块，存入参考样本 $2$ 与零权重；第 $1$ 块收到参考 $x[1]=1$ 与观测 $d[1]=1$。

1. 拼接重叠输入窗为 $u=[2,1]$，两点 DFT 为 $X=(2+1,\,2-1)=(3,1)$；旧权重为零，先验残差 $e=1$，左补零得 $[0,1]$，两点 DFT 为 $E=(0+1,\,0-1)=(1,-1)$；
2. 两频点分母 $|X(k)|^2+\delta$ 分别为 $3^2+1=10$ 与 $1^2+1=2$，按式(6-5)得候选频域增量 $\Delta\widetilde W=(3\times 1/10,\,1\times(-1)/2)=(3/10,\,-1/2)$；
3. 做两点 IFFT 回时域得首抽头增量 $\Delta w_0=\frac{1}{2}(3/10-1/2)=-0.1$，后半非法位 $\frac{1}{2}(3/10+1/2)=+0.4$ 被投影 $\mathbf G$ 裁掉；
4. 用更新后的权重 $w^+=-0.1$ 回算同一块后验残差，得 $e^+=1-(-0.1)\times 1=1.1$，反而略高于更新前的先验残差 $1$。

这里先给初学者吃一颗定心丸：这个单步反例并不意味着受约束 PBFDAF 会发散，它只是提醒我们“加了投影以后，不再保证每一块单步都严格单调缩小”；实际系统依靠适中步长与跨多块的持续宽带激励，在统计平均意义下稳步收敛。

用算例 6-3 的四点数据可直接检验式(6-6)中投影阵 $\mathbf C$ 的必要性：设单分区真实抽头为 $[1,2]$ 且权重已完全收敛，输入 $u_1=[1,2,3,4]$ 的四点循环卷积为 $q=[9,4,7,10]$，麦克风有效输出为 $\vec d=[7,10]^\top$。按式(6-6)算得有效误差 $\vec e=[0,0]^\top$、$\vec E_m=\vec 0$，抽头纹丝不动；若漏掉左补零投影 $\mathbf C$，错误计算

$$\vec D_m-\vec Q_m=\mathbf F[0,0,7,10]^\top-\mathbf F[9,4,7,10]^\top
=\mathbf F[-9,-4,0,0]^\top\neq\vec 0,$$

原本应舍弃的前半块 $[-9,-4]$ 便在完美匹配时制造假梯度把抽头推偏。失效边界在于：式(6-5)的逐频预条件 $\operatorname{diag}(\vec R_m)^{-1}$ 与投影阵 $\mathbf G$ 一般不可交换，故受约束 PBFDAF 并非 $2N$ 条互不干扰的独立复数 NLMS（若省去逐频除法仅留 $\mathbf U^\top$，则严格等价于时域块 LMS 梯度）。

下表汇总了五种易混叫法的模型结构与等价条件：

| 叫法或实现 | “抽头”与更新时刻 | 与本书 PBFDAF 的关系 |
|---|---|---|
| 逐样本时域 NLMS | $L$ 个样本级时延；每个样本的先验误差后立即更新 | 拟合同一条时域 FIR，但块内逐步改变权重，更新轨迹不同 |
| 时域块 LMS／共同标量归一变体 | $L$ 个样本级时延；整块误差由同一旧权重生成，块末更新 | 不做逐频预条件、保留时域投影的 FFT 实现精确计算同一块梯度 |
| 单分区频域块滤波（FDAF） | $P=1$；用单次长 FFT 覆盖整条路径 | 分区结构的 $P=1$ 特例；长路径时新样本凑块等待过长 |
| 分区重叠保存的频域多抽头 NLMS | 每频点含 $P$ 个参考**块**历史；按式(6-5)生成候选并投影 | 块长、FFT 缩放、有效区补零、分母与投影均一致时，逐块严格等价 |
| 普通加窗 STFT 同频跨帧滤波 | 每频点含多个分析**帧**历史；分析/合成窗与帧移另定 | 更新式外形相似，但忽略跨带项时一般不精确等于时域线性卷积 |

**接续算例 6-3：两块自适应更新如何剔除非法抽头。** 取 $N=P=2$（$L=4$）、$\mu=0.5$、$\delta=1$，初始权重与负时刻参考全零，给定测试序列 $x=[1,0,0,0]$、$d=[1,0,2,0]$（配套代码见[分区频域演示脚本](../codes/chapters/ch06/aec_partitioned_demo.py)）：

1. **第 $m=0$ 块**：重叠输入 $u_0=[0,0,1,0]$ 的四点 FFT 为 $X_0=[1,-1,1,-1]$；旧权重为零，有效误差 $e_0=[1,0]$ 补零变换得 $E_0=[1,-1,1,-1]=X_0$，各频点分母 $|X_0|^2+\delta=2$。按式(6-5)得首分区频域增量 $\Delta W_{0,0}=0.5\times X_0^*\odot E_0/2=[0.25,0.25,0.25,0.25]$，IFFT 回时域恰为 $[0.25,0,0,0]$；第二分区因 $X_{-1}=\vec 0$ 保持全零。
2. **第 $m=1$ 块**：新采样全零，拼接输入 $u_1=[1,0,0,0]$ 给出 $X_1=[1,1,1,1]$，历史谱 $X_0=[1,-1,1,-1]$ 仍在缓存中。先验预测为零，有效误差 $e_1=[2,0]$ 补零变换得 $E_1=[2,-2,2,-2]$，各频点分母为 $|X_1|^2+|X_0|^2+\delta=3$。

    - 首分区（$p=0$）：$X_1^*\odot E_1=[2,-2,2,-2]$，乘 $\mu/3=1/6$ 得增量 $[1/3,-1/3,1/3,-1/3]$，其四点 IFFT 为 $[0,0,1/3,0]$；叠加上一块的 $[0.25,0,0,0]$ 后，首分区候选时域序列变为 $[0.25,0,1/3,0]$；
    - 第二分区（$p=1$）：$X_0^*\odot E_1=[2,2,2,2]$，乘 $1/6$ 后作四点 IFFT 得候选序列 $[1/3,0,0,0]$。

3. **为什么要清零后半段？** 看首分区候选 $[0.25,0,1/3,0]$ 的第 $2$ 号位置（从 $0$ 起计，值为 $1/3$）：它代表首分区内的滞后 $2$，而第二分区的合法首抽头 $[1/3,0,0,0]$ 同样代表整条路径的滞后 $2$。若不清零首分区后两点，同一个物理滞后就会被两分区重复表达，且首分区的非法第 $2$ 号位在下一次循环卷积中还会破坏重叠保存假设。执行逐分区后 $N$ 点清零后，两分区合法抽头拼为 $[0.25,0\mid 1/3,0]$，恢复唯一的四抽头 FIR 物理含义。

#### 算例 6-4：逐频归一化为什么不等于时域 NLMS

**输入与口径**：取单分区 $N=2$、$P=1$、零初值、$\mu=\delta=1$，重叠保存输入 $u=[0,0,1,2]$，有效麦克风块 $d=[1,0]$（有效先验误差 $e=[1,0]$，补零后为 $[0,0,1,0]$）。按正向 DFT 负指数 $e^{-\mathrm{j}2\pi kr/4}$、逆变换除以 $4$ 的约定，逐频点计算 $X(k)$、$E(k)$、分母 $|X(k)|^2+1$ 与候选增量 $\Delta W(k)=X^*(k)E(k)/(|X(k)|^2+1)$：

| $k$ | $X(k)$ | $E(k)$ | $\lvert X(k)\rvert^2+1$ | 候选更新量 $\Delta W(k)$ |
|---:|---:|---:|---:|---:|
| 0 | $3$ | $1$ | $10$ | $3/10$ |
| 1 | $-1+2\mathrm{j}$ | $-1$ | $6$ | $(1+2\mathrm{j})/6$ |
| 2 | $-1$ | $1$ | $2$ | $-1/2$ |
| 3 | $-1-2\mathrm{j}$ | $-1$ | $6$ | $(1-2\mathrm{j})/6$ |

以 $k=1$ 行复核共轭符号：四点加权和 $X(1)=1e^{-\mathrm{j}\pi}+2e^{-\mathrm{j}3\pi/2}=-1+2\mathrm{j}$，取共轭得 $X^*(1)=-1-2\mathrm{j}$，乘以 $E(1)=-1$ 得 $1+2\mathrm{j}$，再除以 $|{-1+2\mathrm{j}}|^2+1=6$，即 $(1+2\mathrm{j})/6$。

把最后一列四个频点作四点 IFFT：第 $0$ 点为 $\frac{1}{4}(3/10 + 1/6 - 1/2 + 1/6)=1/30$；第 $1$ 点乘相位 $[1,\mathrm{j},-1,-\mathrm{j}]$ 后共轭虚部相消，实部求和 $\frac{1}{4}(3/10-2/6+1/2-2/6)=1/30$。完整四点候选序列为 $[1/30,1/30,-2/15,11/30]$，清零后两点非法区后得到合法两抽头更新 $[1/30,\ 1/30]^\top$。

**对比时域块梯度**：如果不做逐频点分母除法，直接算 $\operatorname{IFFT}(X^*\odot E)$，结果是 $[1,0,0,2]$，截取前两点合法抽头为 $[1,0]^\top$——无论外层再除以哪一个公共标量能量，第二个抽头的更新量都恒为 $0$。逐频功率预条件压低了强频点 $k=0$（除以 $10$）、放大了弱频点 $k=2$（除以 $2$），经时域投影耦合后旋转了参数空间的更新方向，激活了第 $1$ 号抽头。这正是频域预条件加速有色信号收敛的代数本质，也说明它与时域 NLMS 具有不同的更新轨迹。

#### 算例 6-5：预测残差很小，不一定辨识了路径

在[分区频域演示脚本](../codes/chapters/ch06/aec_partitioned_demo.py)中采用固定确定性随机种子（见配套脚本），设真实九抽头稀疏路径为 $h=[0,0,0.7,-0.2,0.08,0,0,0,0.05]$，以无噪直接线性卷积生成麦克风观测；教学 PBFDAF 配置为 $N=16$、$L=9$、$\mu=0.3$、$\delta=0.05$。分别用“标准正态宽带白噪声”与“周期为 $8$ 点的单音正弦”各训练 $4096$ 点，随后冻结权重，换用**同一段** $1024$ 点独立宽带白噪声作留出测试：

| 训练参考 | 训练末 1024 点先验残差均方 | 训练后相对路径误差 $\lVert\hat h-h\rVert_2/\lVert h\rVert_2$ | 冻结宽带留出残差均方 |
|---|---:|---:|---:|
| 宽带白噪声 | $4.03\times10^{-27}$ | $3.27\times10^{-16}$ | $7.52\times10^{-32}$ |
| 周期 8 点纯音 | $1.11\times10^{-8}$ | $0.868$ | $0.382$ |

看第二行数字：纯音训练末尾的先验残差均方已经压到 $1.11\times 10^{-8}$（换算成训练段功率比超过 $70\ \mathrm{dB}$），看似收敛充分；然而此时相对系数误差高达 $86.8\%$，冻结后换上宽带新信号，留出残差均方立刻升至 $0.382$。原因与 §6.1.2 呼应：周期 $8$ 点的单音只激励了二维频率子空间，其余正交方向未被观测约束。因此验收自适应滤波器时，不能只看窄带训练段的残差下降，建议加入宽带激励或跨节目源的留出检验。

**第二种易混结构：普通加窗 STFT 域的同频跨帧滤波（CTF）。** 语音增强与神经前端常在常规加窗重叠短时傅里叶变换（STFT）域工作。若在每个 STFT 频点上仅用该频点自身过去若干帧的复谱做线性组合（跨帧卷积传递函数近似，Convolutive Transfer Function，CTF），其更新式形似式(6-5)，但由于分析窗、合成窗与帧移下采样的存在，精确表示任意时域 FIR 通常还包含相邻频点之间的**跨频带耦合项**（推导见 [Avargel & Cohen, *IEEE TASLP*, 2007, §II](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/TASL_May2007.pdf)）。

用最简单的两点无重叠矩形窗 DFT 就能算出这个跨频带项：设真实回声路径仅为一拍延迟 $y[n]=x[n-1]$，记第 $m$ 帧（采样 $2m$ 与 $2m+1$）的两个频点为 $X_{0,m}=x[2m]+x[2m+1]$ 与 $X_{1,m}=x[2m]-x[2m+1]$。反解出帧末与帧首样本 $x[2m-1]=\frac{1}{2}(X_{0,m-1}-X_{1,m-1})$、$x[2m]=\frac{1}{2}(X_{0,m}+X_{1,m})$，则当前帧真实输出 $[x[2m-1],x[2m]]$ 的零频点 $Y_{0,m}=x[2m-1]+x[2m]$ 精确等于：

$$\begin{aligned}
Y_{0,m}&=\frac{1}{2}(X_{0,m-1}-X_{1,m-1})
         +\frac{1}{2}(X_{0,m}+X_{1,m}).
\end{aligned}$$

可见输出零频点 $Y_{0,m}$ 一半来自零频点输入 $X_0$，另一半来自高频点输入 $X_1$；只用同频点历史 $X_{0,m},X_{0,m-1}$ 无论如何调参都会漏掉 $X_1$ 的贡献（除非时域路径恰好只在整帧延迟 $2q$ 处非零）。

工业开源引擎中有两项常见的加速与稳健技巧：一是 [SpeexDSP](https://gitlab.xiph.org/xiph/speexdsp) 的交替无约束多延迟块频域滤波（AUMDF），每块更新全部 $P$ 个分区，在 $P>1$ 时固定投影能量最集中、变化最快的首分区 $p=0$，再让能量较弱的其余混响尾部区间每块轮流投影一个（既防止非法尾部长期累积，又将约束变换对数压缩至全投影的 $2/P$；$P=1$ 时只投影唯一分区）；二是 [WebRTC AEC3](https://webrtc.googlesource.com/src/+/refs/heads/main/modules/audio_processing/aec3/) 在分区滤波上叠加了由误差谱、激励门限与功放饱和标志共同驱动的逐频动态步长。需要对照具体 C/C++ 文件、版本锁定哈希与行级实现细节时，请参阅[AEC 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#aec)。

至此已打通实时线性回声抵消的时域与分区频域主干。接下来 §6.3～§6.5 依次展开扬声器非线性保护、延迟对齐与双讲控制以及残余抑制；若想深入子带、比例更新、仿射投影、RLS 与频域卡尔曼等进阶线性算法，可在走完主线后直接阅读 §6.6。

<a name="sec-6-3"></a>

### 6.3 非线性回声与扬声器保护

**非线性从哪来**。微型扬声器的折环悬边与磁路在大振幅驱动下会偏离胡克定律与匀强磁场假设：悬边刚度随位移急剧变硬，音圈部分滑出磁隙导致力因子下降；功放或数字播放链在高音量下会发生软饱和乃至硬削顶；轻薄塑料机壳与按键也会在强声压下产生非线性叩击与二次辐射。Birkett & Goubran（WASPAA 1995）实测展示了免提终端中的非线性回声特性，Klippel（JAES 2006）则系统建立了动圈扬声器的大信号机电非线性模型。

**残差平台从哪里来**。式(6-2)的线性横向滤波器只能合成历史参考样本 $x[n],\ldots,x[n-L+1]$ 的线性组合。一旦功放或扬声器失真制造出该线性子空间无法张成的谐波与互调分量，哪怕线性抽头已收敛到最小均方最优解，正交于参考子空间的非线性失真仍会原封不动留在残差 $e[n]$ 中，使 $\mathrm{ERLE}$ 曲线卡在一道水平“残差平台”上。

非线性失配是否产生残余也取决于激励信号的取值集合：例如双极性二值序列 $x[n]\in\{-1,+1\}$ 恒满足 $x^3[n]=x[n]$，三次多项式退化为恒等线性映射，线性抽头仍可抵消；但在连续幅度的语音与音乐激励下，高次谐波与互调项便会充分暴露。

**`tanh` 软饱和映射的最小手算。** 图27采用归一化双曲正切映射 $y=\tanh(1.1x)/\tanh(1.1)$ 模拟功放与扬声器的对称奇次软饱和，分母归一化保证在 $x=1$ 处恰好输出 $y=1$。代入两个代表幅度复算：小幅度 $x=0.3$ 时，$y=\tanh(0.33)/\tanh(1.1)\approx 0.398$，高于割线 $y=x$ 约 $+0.098$；大幅度过载 $x=1.5$ 时，$y=\tanh(1.65)/\tanh(1.1)\approx 1.160$，低于线性参考约 $-0.340$。

在原点求导可知小信号切线斜率为 $1.1/\tanh(1.1)\approx 1.374$，因此图中虚线 $y=x$ 是连接 $(0,0)$ 与 $(1,1)$ 的割线参考，而非原点切线。线性滤波器在连续语音下会自动寻找最佳等效线性斜率，但只要曲线存在非零曲率，弯曲偏差就会化作无法靠加长抽头 $L$ 消除的残差。

![图27 非线性平台](../figures/fig27_aec_nonlinear.png)

读图27时将左右两幅子图联动观察：图27(a)在 $3\ \mathrm{s}$ 激励、$256$ 抽头、$\mu=0.3$ 与驱动系数 $1.1$ 下，对比纯线性路径与串入归一化 $\tanh$ 非线性后的 $\mathrm{ERLE}$ 轨迹——线性路径持续攀升，非线性路径迅速撞上水平残差平台；图27(b)画出该 $\tanh$ 曲线相对割线 $y=x$ 的曲率，建立起“静态曲率 → 线性抵消上限”的因果链条。

为了从频谱角度看清这个残差平台里究竟剩下什么，图31展示了一个最简三次非线性反例（完整三倍角推导与理论极限 $23.82\ \mathrm{dB}$ 复算见练习 [E06-06](#e06-06)）：

![图31 单频三次非线性在线性投影后的残差](../figures/fig31_nonlinear_echo.png)

- **图31(a)**：将 $500\ \mathrm{Hz}$ 纯正弦送入无记忆三次非线性 $d[n]=x[n]+2x^3[n]$，在局部时域窗口对比失真回声 $d[n]$、最佳标量线性拟合 $\hat d[n]$ 与残差 $e[n]$——线性增益把 $500\ \mathrm{Hz}$ 基波主体贴合掉后，残差里仍留下一列频率翻三倍的 $1500\ \mathrm{Hz}$ 细密正弦波；
- **图31(b)**：对整段导出信号作 DFT 幅度谱分析，清晰标出 $500\ \mathrm{Hz}$ 基波归零后孤立耸立的 $1500\ \mathrm{Hz}$ 三次谐波峰，直观展示了为何线性时不变系统无法跨频抵消非线性谐波。

#### 显式建模非线性 [★★ 进阶选读]

既然线性组合不够用，第一条技术路线是把已知播放参考的非线性基展开并入自适应预测器。最一般的无反馈截断展开是**二阶 Volterra（沃尔泰拉）滤波器**——可以把它理解成面向历史采样序列的二阶多元泰勒展开，在线性卷积之外补进各拍采样的平方项与跨时延两两乘积项。利用实数乘积对称性 $x[n-i]x[n-j]=x[n-j]x[n-i]$ 只保留上三角索引 $0\le i\le j<L$，并在固定时刻 $n$ 简记 $t_i=x[n-i]$，预测回声写为：

$$\begin{aligned}
\hat y[n]&=\sum_{i=0}^{L-1}w_i t_i\\
&\quad+\sum_{0\le i\le j<L}q_{ij} t_i t_j.
\end{aligned}\tag{6-8}$$

**极小 $L=2$ 展开与对称因子核对。** 取最小记忆长度 $L=2$（即 $t_0=x[n],\,t_1=x[n-1]$），把式(6-8)逐项拆开为“线性项 $+$ 对角二次项 $+$ 跨时延交叉项”：

$$\begin{aligned}
\hat y[n]
&=\underbrace{w_0 x[n]+w_1 x[n-1]}_{\text{线性项(2 个参数)}}\\
&\quad+\underbrace{q_{00}x^2[n]+q_{11}x^2[n-1]}_{\text{对角二次项(2 个参数)}}\\
&\quad+\underbrace{q_{01}x[n]x[n-1]}_{\text{跨时延交叉项(1 个参数)}}.
\end{aligned}$$

若二阶核原本写成对称阵 $\mathbf H=\begin{bmatrix}H_{00}&H_{01}\\H_{10}&H_{11}\end{bmatrix}$（$H_{01}=H_{10}$），则展开二次型 $[t_0,t_1]\mathbf H[t_0,t_1]^\top=H_{00}t_0^2+(H_{01}+H_{10})t_0 t_1+H_{11}t_1^2$，故合并为上三角索引时须取 $q_{01}=2H_{01}$，不能直接丢弃下三角而漏乘因子 $2$。代入 $x[n]=1,x[n-1]=2$、$w=[1,0.5]$ 与 $q_{00}=0.2,q_{11}=0.1,q_{01}=-0.3$，三项依次贡献 $2$、$0.6$ 与 $-0.6$，总预测为 $2.0$。

式(6-8)关于待估参数 $\{w_i,q_{ij}\}$ 虽仍是线性的，但参数规模呈平方级膨胀：线性核占 $L$ 个抽头，上三角二阶核占 $L(L+1)/2$ 个系数。当房间路径取 $L=256$ 时，仅二阶核就高达 $32896$ 个自适应权重，算力与双讲过拟合风险剧增；更关键的是，二次型对单频正弦仅衍生直流与二次谐波，面对对称削顶主导的三次谐波（如前文 $\tanh$ 与图31）依然无能为力（见 [Stenger & Rabenstein, NSIP 1999](https://www.eurasip.org/Proceedings/Ext/NSIP99/Nsip99/papers/146.pdf)）。

为避开跨时延交叉乘积的维数灾难，工程上常按物理器件的前后顺序采用**结构化级联模型**：静态非线性在前、线性动态在后的 $N\to L$ 结构称为 **Hammerstein 模型**，对应“功放或小扬声器先削顶失真，再经房间线性混响传播”；线性在前、非线性在后的 $L\to N$ 结构称为 **Wiener 模型**，对应“声音先经房间线性混响，再在接收端撑爆麦克风前级放大器”；功放前级滤波、非线性限幅加房间传播则构成 $L\to N\to L$ 的 **Wiener–Hammerstein 模型**。

以紧凑免提设备常用的广义 Hammerstein（记忆多项式）模型为例：先用 $Q$ 个已知无记忆非线性基 $\{\psi_q(\cdot)\}_{q=1}^{Q}$ 变换参考 $x[n]$，再让各支路通过各自的 $L$ 抽头因果线性路径 $h_q[\ell]$ 求和输出：

$$\begin{aligned}
\hat y[n]&=\sum_{q=1}^{Q}\sum_{\ell=0}^{L-1}
           h_q[\ell]\,\psi_q(x[n-\ell]).
\end{aligned}$$

当功放无记忆失真 $g(x)=\sum_{q=1}^{Q}c_q\psi_q(x)$ 全部发生在同一房间路径 $h[\ell]$ 之前时，上式退化为秩 $1$ 特例 $h_q[\ell]=c_q h[\ell]$；保留独立的 $h_q[\ell]$ 则将问题化为总参数量仅 $QL$ 的 $Q$ 通道多参考线性自适应滤波（取 $Q=3,L=256$ 仅需 $768$ 个系数），可直接复用 §6.2 的分区频域框架求解。

**为什么非线性支路要选正交 Legendre 基，而不能直接用幂级数基 $\{x,x^2,x^3,\ldots\}$？** 症结在于多支路之间的**强共线性与病态条件数**。不妨在归一化幅度区间 $x\in[-1,1]$ 上假设均匀分布 $x\sim\mathcal U(-1,1)$，手算对比最常用的两路奇次幂基 $\psi_1(x)=x$ 与 $\psi_3(x)=x^3$。

由于 $x$ 与 $x^3$ 在 $[-1,1]$ 上处处同号且在满幅附近同步增大，利用偶次矩 $\mathbb{E}[x^{2k}]=\frac{1}{2}\int_{-1}^{1}x^{2k}\,\mathrm{d}x=\frac{1}{2k+1}$，可得 $\mathbb{E}[x^2]=1/3$、$\mathbb{E}[x^6]=1/7$，跨支路互相关高达 $\mathbb{E}[x\cdot x^3]=\mathbb{E}[x^4]=1/5$。两支路的归一化相关系数为：

$$\begin{aligned}
\rho_{1,3}
&=\frac{\mathbb{E}[x^4]}
       {\sqrt{\mathbb{E}[x^2]\,\mathbb{E}[x^6]}}
 =\frac{1/5}{\sqrt{(1/3)(1/7)}}
 =\frac{\sqrt{21}}{5}\approx 0.9165.
\end{aligned}$$

即便先把两支路各自归一化为单位方差，$2\times 2$ 相关矩阵条件数 $(1+\rho_{1,3})/(1-\rho_{1,3})$ 仍高达约 $22.96$（未缩放原矩阵条件数约 $27.73$）。更一般地，奇次幂基二阶矩矩阵 $\mathbf R_{\mathrm{pow}}$ 的元素为 $\mathbb{E}[x^{p+q}]=\frac{1}{p+q+1}$，是一张奇下标 Hilbert 型病态子矩阵。

一旦再并入五次支路扩成 $\{x,x^3,x^5\}$，原始矩阵条件数便跃升至 **$849.58$**，单位方差归一化后也高达 **$567.45$**，使各阶谐波支路的自适应梯度相互牵制、收敛缓慢（精确特征多项式与坐标解耦见练习 [E06-29](#e06-29)）。

改用 $[-1,1]$ 上的**正交 Legendre 多项式基**（奇次失真取 $P_1,P_3,P_5,\ldots$，含偶次失真再并入 $P_2,P_4,\ldots$）即可把高次项里自带的“线性影子”干净扣掉——例如 $x^3$ 在 $[-1,1]$ 上与 $x$ 同向起伏，而 $P_3(x)=\frac{1}{2}(5x^3-3x)$ 专门减去了它的线性投影，只留纯粹的三次弯曲分量：

$$\begin{aligned}
P_1(x)&=x,\qquad
P_2(x)=\frac{1}{2}(3x^2-1),\\
P_3(x)&=\frac{1}{2}(5x^3-3x),\qquad
P_5(x)=\frac{1}{8}(63x^5-70x^3+15x).
\end{aligned}$$

它们满足严格正交积分 $\int_{-1}^{1}P_p P_q\,\mathrm{d}x=\frac{2}{2q+1}\delta_{pq}$。在 $x\sim\mathcal U(-1,1)$ 下，$\mathbb{E}[P_1(x)P_3(x)]=(5/2)(1/5)-(3/2)(1/3)=0$，三支路未缩放相关矩阵对角化为 $\operatorname{diag}(1/3,1/7,1/11)$（条件数骤降至 $3.67$），再乘 $\sqrt{2q+1}$ 即为单位阵。

真实语音幅度近似超高斯分布且存在时间相关性，Legendre 基并非绝对零相关，但仍能显著压低多支路条件数（Kuech & Kellermann, *Signal Processing*, 2006）。使用 Legendre 基必须守住 **$|x|\le 1$ 定义域护栏**：一旦输入越界就会剧烈发散（例如 $P_5(1.5)\approx 33.08$），因此展开前需先归一化或硬钳位。

对于功放前级滤波不可忽略的硬件，[Nollett & Jones（NSIP 1997）](https://www.iwaenc.org/proceedings/1997/nsip97/pdf/author/ns970521.pdf)在硬削顶 PC 扬声器上用合成元音验证了 $L\to N\to L$ Wiener–Hammerstein 结构：相比 $230$ 抽头线性 NLMS，$30+200$ 抽头级联结构将稳态 $\mathrm{ERLE}$ 从 $11.1\ \mathrm{dB}$ 提至 $19.5\ \mathrm{dB}$；由于该实验使用合成元音且未报采样率，选型时仍须在目标扬声器与实录双讲上复测。

若要从根源规避高阶多项式越界溢出，还可采用**样条自适应滤波器（Spline Adaptive Filter，SAF）**，其 Wiener $L\to N$ 结构见 [Scarpiniti et al.（*Signal Processing*, 2013）](https://doi.org/10.1016/j.sigpro.2012.09.021)，Hammerstein $N\to L$ 扩展见 [2014 论文](https://www.sciencedirect.com/science/article/pii/S0165168414000371)。为避开近端语音 $s[n]$、投影阵 $\mathbf C$ 与支路数 $Q$ 的符号碰撞，下文将线性支路输出记作 $z_{\mathrm{lin}}[n]$、样条基矩阵记作 $\mathbf B_{\mathrm{sp}}$、控制点总数记作 $N_q$。

SAF 的结构非常直观：把 $L$ 抽头线性 FIR 与由 $N_q$ 个控制点 $\vec q\in\mathbb{R}^{N_q}$ 撑起的分段三次样条查找表串联起来。不妨把这条非线性曲线想象成一根被 $N_q$ 颗钉子固定住的弹性铁丝：每拍输入只落进其中一小段，只需微调离它最近的 $4$ 颗钉子就能光滑贴合陡峭削顶拐点，既不会牵动远端，又彻底避免高阶多项式越界发散；梯度更新直接按复合函数链式法则 $\nabla_{\vec w}J=\frac{\partial J}{\partial\hat y}\frac{\partial\hat y}{\partial z_{\mathrm{lin}}}\nabla_{\vec w}z_{\mathrm{lin}}$ 展开。

在 Wiener $L\to N$ 结构中，参考先经线性滤波得中间量 $z_{\mathrm{lin}}[n]=\vec w^\top[n]\vec x[n]$。设节点步长 $\Delta x>0$，由 $z_{\mathrm{lin}}[n]$ 定位区段索引 $i$ 与归一化局部坐标 $u\in[0,1)$（满足 $\partial u/\partial z_{\mathrm{lin}}=1/\Delta x$）。

记三次基向量 $\vec u=[u^3,u^2,u,1]^\top$、其导数 $\dot{\vec u}=[3u^2,2u,1,0]^\top$，以及当前激活的 $4$ 个相邻控制点 $\vec q_{i:i+3}=[q_i,q_{i+1},q_{i+2},q_{i+3}]^\top$。取瞬时误差 $e[n]=d[n]-\hat y[n]$ 与代价 $J[n]=\frac{1}{2}e^2[n]$，按链式法则同步写出样条控制点与线性抽头的梯度：

$$\begin{aligned}
\hat y[n]&=\vec u^\top\mathbf B_{\mathrm{sp}}\vec q_{i:i+3},\\
\frac{\partial\hat y[n]}{\partial\vec q_{i:i+3}}
&=\mathbf B_{\mathrm{sp}}^\top\vec u,\\
\frac{\partial\hat y[n]}{\partial z_{\mathrm{lin}}[n]}
&=\frac{1}{\Delta x}\,\dot{\vec u}^\top\mathbf B_{\mathrm{sp}}\vec q_{i:i+3},\\
\nabla_{\vec q_{i:i+3}}J[n]
&=-e[n]\,\mathbf B_{\mathrm{sp}}^\top\vec u,\\
\nabla_{\vec w}J[n]
&=-e[n]\,\frac{\partial\hat y[n]}{\partial z_{\mathrm{lin}}[n]}\,\vec x[n]\\
&=-\frac{e[n]}{\Delta x}\bigl(\dot{\vec u}^\top
  \mathbf B_{\mathrm{sp}}\vec q_{i:i+3}\bigr)\vec x[n].
\end{aligned}$$

逐项代读：$\mathbf B_{\mathrm{sp}}\in\mathbb{R}^{4\times 4}$ 是固定的无量纲 Catmull–Rom 或均匀 B 样条基矩阵；$1/\Delta x$ 将局部无量纲坐标导数换回信号幅度的物理斜率。

沿两式负梯度更新，便得到每拍 $O(L+4)$ 的双支路规则：$\vec q_{i:i+3}[n+1]=\vec q_{i:i+3}[n]+\mu_q e[n]\mathbf B_{\mathrm{sp}}^\top\vec u$ 与 $\vec w[n+1]=\vec w[n]+\mu_w e[n]\frac{\dot{\vec u}^\top\mathbf B_{\mathrm{sp}}\vec q_{i:i+3}}{\Delta x}\vec x[n]$。

用恒等直线初始化检验这一梯度结构：取 Catmull–Rom 基矩阵与控制点 $\vec q_{i:i+3}=[-1,0,1,2]^\top\Delta x$：

$$\mathbf B_{\mathrm{sp}}\vec q_{i:i+3}
=\frac{1}{2}\begin{bmatrix}
-1&3&-3&1\\
2&-5&4&-1\\
-1&0&1&0\\
0&2&0&0
\end{bmatrix}
\begin{bmatrix}-1\\0\\1\\2\end{bmatrix}\Delta x
=\begin{bmatrix}0\\0\\\Delta x\\0\end{bmatrix}.$$

于是对任意 $u\in[0,1)$ 均有 $\hat y=\Delta x\cdot u$ 且斜率 $\frac{\partial\hat y}{\partial z_{\mathrm{lin}}}=\frac{1}{\Delta x}(1\cdot\Delta x)=1$，链式梯度精确退化为标准线性 LMS。

失效边界有两点：若改用 Hammerstein（$N\to L$）结构，样条之后还有后级 FIR，控制点梯度须累加经 FIR 加权的历史样条贡献；此外线性支路与样条查找表之间存在整体尺度模糊（$\vec w$ 放大 $c$ 倍且节点缩为 $1/c$ 输出不变），工程上常固定首抽头 $w_0=1$ 或约束 $\|\vec w\|_2$。

下表横向对比五类显式非线性 AEC 结构，便于按硬件算力与失真形态选型：

| 非线性模型 | 展开结构与代表文献 | 每拍参数与算力规模 | 核心优势与适用边界 |
|---|---|---|---|
| 二阶 Volterra | 线性卷积加全对角/上三角交叉项（Stenger & Rabenstein, 1999） | 约 $O(L^2)$ | 可表达跨时延记忆非线性，但参数爆炸且无法覆盖奇对称三次谐波 |
| 正交 Legendre Hammerstein | $\{P_1,P_3,P_5\}$ 无记忆展开接各支路 FIR（Kuech & Kellermann, 2006） | $O(QL)$ | 显著压低 Hilbert 条件数并可直接复用 PBFDAF；输入必须钳位在 $[-1,1]$ 内 |
| 三角函数链路（FLAF / FLANN） | $\{\sin(\pi k x),\cos(\pi k x)\}$ 有界展开（Comminiello et al., 2013/2015） | $O(QL)$ | 展开基天然有界不溢出，适合动态范围波动大的场景 |
| 样条自适应（SAF） | 线性 FIR 串联分段三次样条 LUT（Scarpiniti et al., 2013/2014） | $O(L+4)$ | 每次仅更新 4 个局部控制点，光滑贴合陡峭削顶拐点；单级不表达跨时延交叉记忆 |
| Wiener–Hammerstein | $L\to N\to L$ 三级级联（Nollett & Jones, 1997） | $O(L_1+L_2)$ | 兼顾功放前级滤波与房间声学传播，但联立梯度更易陷入局部极小 |

总结选型原则：当扬声器呈现典型对称软饱和且已归一化幅度时，正交 Legendre Hammerstein 易于与现有 PBFDAF 融合；若存在陡峭硬削顶且算力受限，SAF 的 $O(L+4)$ 局部更新优势明显；更复杂的机电耦合非线性则往往交给 §6.5.2 的混合神经后滤波协同抑制。

#### Smart PA 扬声器保护与参考取点后移

除了微型扬声器本体的机械失真，现代智能手机、智能音箱与便携会议终端普遍内置了**智能功放（Smart PA）保护算法**，成为线性 AEC 在大音量下发散的另一大隐形源头：

- **振膜冲程与音圈热保护限幅**：Smart PA 实时监测功放输出端电压与电流（IV-sense），在线估算振膜位移与音圈温度。当强低频或高音量迫近冲程上限 $X_{\max}$ 或最高耐温时，保护环路会动态触发**时变高通截止频率上移**、**多频带动态压缩**及**软/硬削峰限幅**。若参考信号取在保护 DSP 之前（如宿主机混音出口），这些时变滤波与限幅就会全部落入未知回声路径侧，压低线性 $\mathrm{ERLE}$ 并在强音瞬态冲击权重导致发散；
- **将参考取点移至保护之后或改用 IV-sense 环回**：直接的工程方案有两条——一是将数字参考环回设在 Smart PA 保护限幅**之后**的最晚同步节点（对应 §6.8.1 的 T4/T5 晚参考准则），把时变增益与削波纳入已知参考；二是直接利用 **IV-sense ADC 通道**回采扬声器端子电压或音圈电流作为参考（[Shah et al., *IEEE/ACM TASLP*, 2015](https://doi.org/10.1109/TASLP.2015.2425955)），将数字限幅与模拟功放削顶一并吸收进已知参考（音圈电—机换能之后的悬边机械非线性仍留在声学侧）；
- **机械振动参考**：在盆架或外壳贴装加速度计拾取结构振动，但需承担新增传感器、同步采集与底噪开销。

软硬件协同设计中，晚参考取点、正交基显式非线性抵消与 §6.5 的残余抑制按成本与算力分层组合；验收时始终分开记录线性段输出与后置抑制最终输出。

![图147 功放静态削波曲线、奇次谐波频谱壁垒与 Smart PA 功放前后取点 ERLE 对比](../figures/fig147_amp_clipping_smartpa_tap.png)

结合图147的三个面板把非线性机理与硬件参考取点落到同一张直观对照里：

- **静态削波曲线**：左上面板对比理想线性、软削波（$\tanh$）与硬削波（$\pm 0.8$）的输入—输出传输特性，清晰标出大驱动电平进入饱和拐点后的顶部压平；
- **奇次谐波频谱壁垒**：右上面板对比线性基频与硬削波输出频谱，削顶衍生出的奇次谐波落在任何线性 FIR 张成空间之外，构成线性 AEC 无法逾越的拟合壁垒；回顾 §6.1 真实双讲听诊室的第 4 段（功放削顶非线性），相同线性 NLMS 在引入削顶后，双讲前实测 ERLE 从 $9.23\ \mathrm{dB}$ 骤降至 $4.58\ \mathrm{dB}$，静音隙清晰漏出嘶哑谐波残余；
- **Smart PA 功放前 vs 功放后 IV-sense 取点与 ERLE 增益**：下半部对比取点 A（功放前纯数字参考）与取点 B（功放后 IV-sense 参考）并给出随功放驱动电平变化的线性 ERLE 上限曲线——将参考环回后移至功放之后，数字限幅与功放削顶随即被吸收为已知输入，显著抬高大音量下的线性 ERLE 天花板。

若受硬件布局或成本约束无法将参考取点后移至功放之后，再配合上文的广义 Hammerstein 正交基支路对主要奇次非线性失真做显式补偿。

<a name="sec-6-4"></a>

### 6.4 延迟对齐、双讲检测与自适应控制

在讨论双讲保护之前，先要确认一个更靠前的前提：**播放参考 $x[n]$ 与麦克风里的真实回声 $y[n]$ 是否对齐在因果滤波器的抽头窗口内？** 操作系统播放缓冲、声卡采集缓冲与空气声波飞行时间共同构成了一段总纯延迟 $D$。

**覆盖跨度的硬性几何条件。** 设参考到麦克风的纯固定延迟为 $D$ 个采样，纯延迟之后的非零混响尾声跨越相对索引 $0$ 到 $R$。若不做预对齐，因果 FIR 要覆盖完整回声必须满足 $L\ge D+R+1$；提前将参考延迟 $D$ 点对齐为 $x_a[n]=x[n-D]$ 后，仅需 $L\ge R+1$ 就能把全部抽头用于拟合混响拖尾。

反之，因果滤波器只能翻看已经播过的“过去答案”、不会算命预知未来：若调度错误或过度延迟补偿导致参考到达 AEC **晚于**真实回声（剩余时延 $r<0$，落入非因果区），哪怕把因果抽头加到一万阶也无法预测尚未进入缓存的未来样本，此时只能减小参考缓冲推迟量（见练习 [E06-14](#e06-14)）。

长时通话诊断中还要分清三种延迟异常：固定管线偏移表现为相关峰恒定平移；独立晶振引起的采样率偏移（Sample Rate Offset，SRO）表现为延迟随时间呈线性斜率爬升（见练习 [E06-15](#e06-15) 与 §6.9.3）；蓝牙重连、声卡欠载或路由切换则表现为延迟阶跃突跳。三者需分别依靠初始缓冲对齐、异步重采样跟踪（SRC）与突变重搜化解。

**工程实用延迟估计：降采样匹配滤波与滞后直方图聚合。** 朴素有符号互相关容易受有色语音宽主瓣与多径正负反射干扰，甚至在反相路径下找错峰（见练习 [E06-07](#e06-07)）；白化的 GCC-PHAT 在剧烈双讲或周期性音乐下也易单帧跳变。工业引擎（以 [WebRTC AEC3](https://webrtc.googlesource.com/src/+/refs/heads/main/modules/audio_processing/aec3/) 为代表，具体 C++ 文件与实现细节见[AEC 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#aec)）为此构建三级抗干扰流水线：

1. **降采样缩维**：先对远端参考与麦克风低通滤波并做 $M_{\mathrm{dec}}$ 倍抽取（如从 $16\ \mathrm{kHz}$ 降至 $2$ 或 $4\ \mathrm{kHz}$），将数百毫秒宏观搜索跨度缩短 $M_{\mathrm{dec}}$ 倍、乘加开销压缩约 $M_{\mathrm{dec}}^2$ 倍；
2. **多窗口并行短 NLMS 匹配滤波器**：在降采样率下沿不同滞后偏移拼接若干短时域 NLMS 滤波器（如覆盖 $0$～$500\ \mathrm{ms}$）。仅当远端能量高于门限时更新，并以各段预测误差相对麦克风能量的下降比 $\eta_j=E_{e,j}/E_d$ 度量匹配置信度——短 FIR 天然兼容反相路径与多径反射；
3. **滞后直方图聚合与门控提交**：仅当最优滞后窗口的误差下降显著达标时才计入滑动直方图投票；待直方图众数连续积累足够帧数、且偏离当前偏移超出迟滞带时，才更新环形参考缓冲的读取偏移并留出前置因果裕量。这一机制能有效滤除短暂双讲与环境撞击引起的误跳变。

完成宏观对齐后，一旦本地说话人与远端播放同时发声（双讲），先验残差 $e[n]=d[n]-\hat y[n]$ 里便混入强近端语音 $s[n]$。自适应滤波器本身是“色盲”，它只看见一个混合残差数字，分不清残差突然暴涨究竟是水杯挪动引起的房间路径突变，还是本地用户突然插话。

若此时不加拦截让滤波器照常大步更新，它就会把本地人声误当成路径突变，拼命扭曲抽头去拟合 $s[n]$，把好不容易收敛的路径冲散。**双讲检测（Double-Talk Detection，DTD）**的任务正是实时感知双讲并降低步长或冻结更新：门限过敏感会把路径突变误判为双讲而锁死滤波器；过迟钝则会在双讲初期漏检，引发系数污染与近端吞字。

这里先分清“**单次在线更新的瞬时漂移**”与“**总体均方最优解的统计无偏性**”。在线性零噪声模型 $d[n]=\vec x^\top[n]\vec h+s[n]$ 下，只要参考二阶矩矩阵 $\mathbf R_{xx}=\mathbb{E}[\vec x[n]\vec x^\top[n]]$ 可逆，且近端语音与整个参考回归向量满足正交条件 $\mathbb{E}[\vec x[n]s[n]]=\vec 0$（对零均值信号即不相关），总体最小均方最优解依然精确等于真实路径 $\vec h$。

然而在线算法每拍只看瞬时梯度 $e[n]\vec x[n]$，强近端语音 $s[n]$ 会把瞬时梯度方差放大数十乃至上百倍，有限步长下权重就会剧烈震荡偏离 $\vec h$；若近端与参考存在相关性（$\mathbb{E}[\vec x[n]s[n]]\neq\vec 0$），连总体最优解本身也会有偏。相关理论见 [Benesty & Gänsler（IWAENC 2001）](https://www.iwaenc.org/proceedings/2001/main/data/benesty.pdf)，四点批量与在线漂移复算见练习 [E06-11](#e06-11)，归一化分母引发的条件期望偏移见练习 [E06-19](#e06-19)。

**常见 DTD 方法**（NCC = 归一化互相关，normalized cross-correlation）：

1. **Geigel 幅度比较**：设 $x_a[n]$ 为已补偿纯延迟、送入长度 $L$ 滤波器的参考序列。先检查滑窗峰值 $M[n]=\max_{0\le\ell<L}|x_a[n-\ell]|$ 是否高于参考活动门限 $T_x>0$；仅当 $M[n]>T_x$ 时才计算幅度比 $\xi[n]=|d[n]|/M[n]$，高于判决阈值 $T$ 时判为双讲。当 $M[n]=0$ 时不可相除，也不能把静音帧当成双讲证据。在满足 $M[n]>T_x$ 的时刻 $n$，简记 $M$、$\xi$ 为：

    $$\begin{aligned}
    M&=\max_{0\le\ell<L}|x_a[n-\ell]|,\\
    \xi&=\frac{|d[n]|}{M}.
    \end{aligned}\tag{6-9}$$

    经典示例阈值 $T=0.5$ 源自早年电话网混合线圈“至少提供 $6\ \mathrm{dB}$ 回声损耗”（$20\log_{10}(1/0.5)\approx 6.02\ \mathrm{dB}$）的硬件假设，并非房间免提设备的普适常数。真实房间多径同相叠加很容易令纯单讲回声突破 $0.5M$（如 $h=[0.4,0.4]$、参考 $[1,1]$ 时纯回声 $d=0.8$、$\xi=0.8>0.5$ 而持续误报），隔音极佳时轻声插话又易漏检。因此 Geigel 法（[Duttweiler, *IEEE TCOM*, 1978](https://doi.org/10.1109/TCOM.1978.1094133)）仅适合极低算力的粗筛辅助；

2. **向量型 Benesty NCC 及其工程递推形式**（[Benesty, Morgan & Cho, *IEEE TSAP*, 2000](https://doi.org/10.1109/89.824701)；[IWAENC 2001](https://www.iwaenc.org/proceedings/2001/main/data/benesty.pdf)）：原方法用播放参考回归向量 $\vec x[n]$ 与**麦克风观测 $d[n]$**（不是残差 $e[n]$）构造二阶归一化统计量——因为滤波器收敛到 $\hat{\vec w}\approx\vec h$ 后，无论远端单讲还是不相关双讲都有 $\mathbb{E}[\vec x[n]e[n]]\approx\vec 0$，$\vec x$ 与 $e$ 相关性升高提示的是“路径失配”，单凭它无法在已收敛的双讲期及时报警。

    设计动机分三步：量出纯回声占比 $\sigma_y^2/\sigma_d^2$，借维纳方程还原 $\sigma_y^2$，落地时借现成权重 $\hat{\vec w}[n]$ 零求逆复用。设零均值 $d=\vec h^\top\vec x+s$（$s\perp\vec x$），记 $\mathbf R_{xx}=\mathbb{E}[\vec x\vec x^\top]$、$\vec r_{xd}=\mathbf R_{xx}\vec h$、$\sigma_d^2=\sigma_y^2+\sigma_s^2$，其中 $\sigma_y^2=\vec h^\top\mathbf R_{xx}\vec h$。

    利用 $\mathbf R_{xx}^{-1}$ 构造白化二次型 $\vec r_{xd}^\top\mathbf R_{xx}^{-1}\vec r_{xd}=(\mathbf R_{xx}\vec h)^\top\mathbf R_{xx}^{-1}(\mathbf R_{xx}\vec h)=\sigma_y^2$，精确还原未知回声功率；除以 $\sigma_d^2$ 并开方就得到理想向量型 Benesty NCC：

    $$\begin{aligned}
    \nu&=\sqrt{\frac{\vec r_{xd}^\top\mathbf R_{xx}^{-1}\vec r_{xd}}
                    {\sigma_d^2}}
        =\sqrt{\frac{\sigma_y^2}{\sigma_y^2+\sigma_s^2}}.
    \end{aligned}$$

    无论路径 $\vec h$ 有多少抽头或增益大小，无底噪远端单讲（$\sigma_s^2=0$）时恒有理论值 $\nu=1$；近端发声使 $\sigma_s^2>0$ 时 $\nu$ 严格落入 $(0,1)$。退化至单抽头 $L=1$ 时化为 $|\rho_{xd}|=|h|\sigma_x/\sqrt{h^2\sigma_x^2+\sigma_s^2}$，例如 $h=0.5,\sigma_x^2=1,\sigma_s^2=0.25$ 时 $\nu\approx 0.707$。

    在线求逆 $\mathbf R_{xx}$ 开销高达 $O(L^3)$，Benesty 等巧妙借用 AEC 已经在维护的收敛权重 $\hat{\vec w}[n]\approx\mathbf R_{xx}^{-1}\vec r_{xd}$ 替换其中一项，把大矩阵求逆省成一次零求逆成本的 $O(L)$ 内积，再配指数平滑因子 $\lambda_{\mathrm{dtd}}\in(0,1)$ 构造出工程递推与截断保护：

    $$\begin{aligned}
    \hat{\vec r}_{xd}[n]&=\lambda_{\mathrm{dtd}}\hat{\vec r}_{xd}[n-1]
                         +(1-\lambda_{\mathrm{dtd}})\,\vec x[n]d[n],\\
    \hat\sigma_d^2[n]&=\lambda_{\mathrm{dtd}}\hat\sigma_d^2[n-1]
                       +(1-\lambda_{\mathrm{dtd}})\,d^2[n],\\
    \hat\nu^2[n]&=\frac{\hat{\vec r}_{xd}^\top[n]\,\hat{\vec w}[n]}
                       {\hat\sigma_d^2[n]+\varepsilon_d},\\
    \tilde\nu[n]&=\sqrt{\operatorname{clip}\bigl(\hat\nu^2[n],\,0,\,1\bigr)}.
    \end{aligned}\tag{6-10}$$

    式(6-10)第四行的截断保护 `clip` 不可省略：唯有 $\hat{\vec w}[n]$ 接近真实维纳解 $\mathbf R_{xx}^{-1}\vec r_{xd}$ 时，$\hat{\vec r}_{xd}^\top\hat{\vec w}$ 才近似非负二次型 $\sigma_y^2\in[0,\sigma_d^2]$；冷启动未收敛或路径反相突变时，$\hat\nu^2[n]$ 可能超过 $1$ 甚至为负。

    用单抽头 $L=1$ 反例一看便明：设单位方差参考 $x[n]\in\{\pm 1\}$ 下原路径为 $h_{\mathrm{old}}=+0.8$（已收敛 $\hat w=+0.8$），若路径反相为 $h_{\mathrm{new}}=-0.8$ 且平滑器先跟到 $\hat r_{xd}=-0.8$、$\hat\sigma_d^2=0.64$，则分子 $\hat r_{xd}\hat w=-0.64<0$、$\hat\nu^2\approx -1.0$。不加 `clip(0, 1)`，开平方就会产出复数或 `NaN`。工程上还须配合参考能量门限、冷启动免冻结期与尾音保持计数器，防止启动或突变期锁死；

3. **频域 NCC**（Gänsler & Benesty, *Signal Processing*, 2001）：把向量互相关搬到频域逐频点或分频带平滑估计，直接复用 PBFDAF 现成的参考谱与麦克风谱，省去时域大矩阵运算；
4. **相干函数法**：在各频点 $(k,m)$ 估计观测 $d$ 与参考 $x$ 的短时幅度平方相干（MSC）$\gamma_{xd}^2(k,m)=\frac{|\hat\Phi_{xd}(k,m)|^2}{\hat\Phi_{xx}(k,m)\hat\Phi_{dd}(k,m)}\in[0,1]$（由递归平滑互功率谱与自功率谱求得）并跨带聚合判决，物理本质与频域 NCC 同源：单讲线性回声接近 $1$，双讲或强噪声介入时明显下降；
5. **双滤波器法（主/阴影滤波器）**：前台主滤波器采用保守步长稳定输出残差，后台阴影滤波器采用较大步长持续探索新路径。一种基于相干度的教学控制策略是让阴影滤波器在单讲保持期内持续达到更低的残差，并通过相干度门限后，再把阴影权重交给主滤波器。三窗口复算见 [E06-30](#e06-30) 第 3 问。WebRTC AEC3 的残差选择和权重复位见 §6.8.2。

**从二值硬冻结走向连续软步长**。二值冻结相当于非 $0$ 即 $1$ 的硬开关，判决稍有迟滞就会带来突变顿挫。Mäder、Puder & Schmidt（*Signal Processing*, 2000）从最小化后验系数失配出发，推导出随各频带“残余路径失配回声功率”与“近端语音加底噪功率”之比在 $[0,1]$ 间平滑缩放的最优步长因子 $\alpha(k,m)$——这一思想与后续进阶路线中频域卡尔曼软门控殊途同归，能够在双讲保护与慢变跟踪之间平稳过渡。

![图26 延迟对齐与双讲冻结](../figures/fig26_aec_delay_dtd.png)

下面逐个子图拆读图26的时序对齐与双讲冻结仿真：

- **图26（a）**：横轴为滞后索引（单位：采样），纵轴为前 $4000$ 点参考与麦克风信号的**归一化有符号样本互相关**。仿真预设的真实纯传播延迟为 $300$ 个采样（图中竖线标出），滞后约 $306$ 采样处存在幅值达 $-1.00$ 的强主负峰，最大正相关峰却被有色参考宽主瓣与多径正负反射推到了约 $331$ 采样处——若仅搜最大正峰就会产生延迟偏差（反相单脉冲反例见练习 [E06-07](#e06-07)）；
- **图26（b）**：使用已知纯延迟真值 $300$ 点补偿参考时轴，与“不做延迟补偿”同图比较 $128$ 抽头 NLMS 的远端单讲 $\mathrm{ERLE}$：因 $300$ 点纯延迟超出 $128$ 抽头跨度，未对齐支路仅约 $2\ \mathrm{dB}$，对齐后全部 $128$ 抽头有效拟合多径冲激响应，$\mathrm{ERLE}$ 跃升至约 $28\ \mathrm{dB}$；
- **图26（c）**：在收敛后的区间注入白高斯合成近端信号，对比“双讲期冻结权重”与“双讲区间继续更新”两条残差轨迹：继续更新支路把近端信号写进抽头，导致双讲结束后的远端恢复段出现明显的残余回声回升与二次收敛拖尾。

<a name="sec-6-4-1"></a>

#### 6.4.1 自动双讲检测的四状态实验

图26(c)使用的是已知区间真值硬冻结；评估真实自动双讲检测器时，检测器**只读取**对齐参考 $x[n]$ 与麦克风观测 $d[n]$，真实声源活动标签严格隔离在评分侧。本书的[双讲状态检测核](../codes/chapters/ch06/core/double_talk.py)将 $x[n]$ 与 $d[n]$ 切成互不重叠的 $B=160$ 点短帧（$16\ \mathrm{kHz}$ 下 $10\ \mathrm{ms}$），先用帧内去均值均方根判断两路是否活跃，再按如下决策表输出四类运行标签：

| 参考活动 | 麦克风活动 | 相关条件 | 基线判决 |
|---|---|---|---|
| 否 | 否 | 不计算判决比值 | 静音 |
| 否 | 是 | 不计算双讲比值 | 近端单讲 |
| 是 | 否 | 不要求相关证据 | 远端单讲 |
| 是 | 是 | 绝对 NCC 不低于门限 | 远端单讲 |
| 是 | 是 | 绝对 NCC 低于门限 | 双讲 |

读这张五分支状态表时，特别留意第 2、3 行的边界语义：第 3 行“参考活跃但麦克风低于门限”对应音量极小或隔绝极佳，归入“远端单讲”可避免误标全局静音；第 2 行“当前帧参考不活跃但麦克风活跃”仅反映当前 $10\ \mathrm{ms}$ 短窗内的即时对比。

远端播放刚停止时，此前播出的声音仍会经房间延迟抽头继续到达麦克风形成“纯回声尾声”。例如在一条 $100\ \mathrm{ms}$ 房间尾长上，停播后的整整 $10$ 个 $10\ \mathrm{ms}$ 帧内参考已归零而麦克风仍响着纯回声，短窗检测器会连续输出“仅近端”操作标签，但房间里并无真实近端人声。若工程代码一见当前参考归零就清空 FIR 历史缓存或关停线性减法，就会把这 $100\ \mathrm{ms}$ 尾声原样放回远端（逐帧手算与实测详见练习 [E06-27](#e06-27) 与 [E06-28](#e06-28)）。

在参考与麦克风双双活跃的帧内，记去均值样本为 $\tilde x_b=x_b-\bar x$、$\tilde d_b=d_b-\bar d$（$b=0,\ldots,B-1$），本书教学基线采用零滞后标量绝对互相关 $c_{xd}$：

$$\begin{aligned}
P_x&=\sum_{b=0}^{B-1}\tilde x_b^2,\\
P_d&=\sum_{b=0}^{B-1}\tilde d_b^2,\\
c_{xd}&=\frac{\left|\sum_{b=0}^{B-1}\tilde x_b\tilde d_b\right|}
             {\sqrt{P_x P_d}}.
\end{aligned}\tag{6-11}$$

式(6-11)仅在 $P_x P_d>0$ 时计算，取绝对值保证了反相单抽头比例回声 $d_b=-h_0 x_b$ 同样给出 $c_{xd}=1$。将式(6-11)与前文的向量型 Benesty NCC 对照即可预判其局限：式(6-11)只统计零滞后内积，未汇总延迟抽头 $\ell\ge 1$ 的能量，只要回声主峰落在非零滞后，零滞后标量 $c_{xd}$ 就会跌落。

用可运行的[双讲检测演示脚本](../codes/chapters/ch06/aec_dtd_demo.py)验证正反两面：在 $16\ \mathrm{kHz}$、固定确定性随机种子（见配套脚本）下生成独立高斯序列，设零延迟占优路径 $h=[0.6,0.25]$，拼接静音、远端单讲、近端单讲、双讲、远端恢复五个 $20$ 帧阶段共 $100$ 帧；参考与近端幅度系数取 $0.3$ 与 $0.22$，RMS 门限 $0.02$，$c_{xd}$ 门限 $0.85$：

| 真值状态 | 预测静音 | 预测远端单讲 | 预测近端单讲 | 预测双讲 |
|---|---:|---:|---:|---:|
| 静音 | 20 | 0 | 0 | 0 |
| 远端单讲（含恢复段） | 0 | 40 | 0 | 0 |
| 近端单讲 | 0 | 0 | 20 | 0 |
| 双讲 | 0 | 0 | 0 | 20 |

在这条零延迟占优路径上，$100$ 帧分类全部落入对角线；将该帧级判决展开为同帧 $160$ 采样冻结控制（需整帧 $10\ \mathrm{ms}$ 缓冲回填），双讲段已知回声残余 RMS 由不冻结时的 $0.1492$ 压低至 $0.0812$。反之，保持纯远端单讲仅将路径改为延迟占优的 $h=[0.1,0.75]$，同一个零滞后检测器会把 $20$ 帧纯回声全部误判为双讲，帧平均 $c_{xd}$ 跌至约 $0.1105$（理论值 $0.1/\sqrt{0.1^2+0.75^2}\approx 0.132$）——印证了工业双讲控制必须跨抽头、跨频带并结合路径突变监测联合判决。

**学习型步长控制。** 除解析统计量外，也可训练轻量神经网络根据参考谱、麦克风谱与新息谱在线预测逐帧逐频步长。例如 [Ivry et al.（ICASSP 2022）](https://israelcohen.com/wp-content/uploads/2022/04/Deep_Adaptation_Control_for_Acoustic_Echo_Cancellation.pdf)提出的深度变步长（Deep Variable Step-Size，DVSS），在原文 $16\ \mathrm{kHz}$、$150\ \mathrm{ms}$ 路径与 $100\ \mathrm{h}$ 语料设定下令路径每 $4.5$～$5.5\ \mathrm{s}$ 随机突变，并以归一化失配降至 $-10\ \mathrm{dB}$ 以下并保持作为成功判据。

在该对照中，DVSS 将突变后的平均重收敛时间从固定微步长 NLMS 基线（$\mu=3\times 10^{-5}$，无经典 DTD）的 $7.9\ \mathrm{s}$ 缩短至 $3.4\ \mathrm{s}$，达标率由 $58\%$ 升至 $95\%$。

解读此类结果时需区分“路径重收敛达标率”与“双讲检出率”，工程选型仍应以“线性滤波 + 双滤波器或卡尔曼门控”作为公平基线在目标硬件上实测。

<a name="sec-6-5"></a>

### 6.5 残余回声抑制（RES/CNG）与学习型混合 AEC

线性自适应滤波即便调校到极致，仍会受限于扬声器非线性谐波（§6.3）、超出抽头长度 $L$ 的晚期混响拖尾以及路径突变暂态而留下可闻残余回声。现代全双工 AEC 因此普遍在线性减法器之后串联**残余回声抑制（Residual Echo Suppression，RES；工程界亦称非线性处理 NLP）**、**舒适噪声生成（Comfort Noise Generation，CNG）**或**学习型混合网络**。

<a name="sec-6-5-1"></a>

#### 6.5.1 频域残余回声抑制（RES）与舒适噪声生成（CNG）

在频域分块或 STFT 时频格 $(k,m)$ 中，线性 AEC 输出的先验残差谱可拆分为近端语音、残余回声与环境底噪三项之和：$E(k,m)=S(k,m)+E_{\mathrm{res}}(k,m)+V(k,m)$。

为与复数频谱 $S(k,m)$ 及后文输出谱 $\hat S_{\mathrm{out}}(k,m)$ 区分，本文沿用 §5.7 与[附录 A](16_appendix-symbols-math.md) 的记号约定，将非负实功率谱密度（PSD）统一记作 $\hat\Phi$。假设三项在短时统计意义下互不相关，则线性残差功率谱满足 $\hat\Phi_{ee}(k,m)=\hat\Phi_{ss}(k,m)+\hat\Phi_{e_{\mathrm{res}}}(k,m)+\hat\Phi_{vv}(k,m)$。

在第一轨主干里，最直接的残余回声功率谱估计利用线性副本 $\hat Y(k,m)$ 与残差 $E(k,m)$ 的幅度平方相干 $\gamma_{\hat y e}^2$ 或实时 $\widehat{\mathrm{ERLE}}_{\mathrm{lin}}(k,m)$ 缩放得到：

$$\begin{aligned}
\hat\Phi_{e_{\mathrm{res}}}^{\mathrm{coh/ERLE}}(k,m)
&=\gamma_{\hat y e}^2(k,m)\,\hat\Phi_{ee}(k,m)
 \quad\text{或}\quad
 \frac{|\hat Y(k,m)|^2}{\widehat{\mathrm{ERLE}}(k,m)}.
\end{aligned}$$

工业引擎（如 WebRTC AEC3）还会在此基础上叠加指数衰减晚期混响尾模型与饱和非线性裕量因子（见 §6.8.2）；若进阶采用 §6.6.5 的状态空间频域卡尔曼滤波器（[Enzner & Vary, 2006](https://doi.org/10.1016/j.sigpro.2005.09.013)），则可直接由其先验路径误差方差 $P_{p,m}^-(k)$ 给出解析估计 $\hat\Phi_{e_{\mathrm{res}}}^{\mathrm{FDKF}}(k,m)=\frac{N}{2N}\sum_{p=0}^{P-1}|X_{m-p}(k)|^2 P_{p,m}^-(k)$（初读第一轨时可先跳过此式，待学完 §6.6.5 再回头对照）。

使用分式 $|\hat Y(k,m)|^2/\widehat{\mathrm{ERLE}}(k,m)$ 时须留意量纲边界：分母必须代入**线性功率比** $\widehat{\mathrm{ERLE}}_{\mathrm{lin}}=10^{\widehat{\mathrm{ERLE}}_{\mathrm{dB}}/10}\ge 1$，而非分贝数本身——若误将 $20\ \mathrm{dB}$ 直接充当分母（正确线性比应为 $100$），残余回声功率会被高估 $5$ 倍（$+7\ \mathrm{dB}$）而导致近端过度压制；同时应给分母设正下限（如不低于 $1$），防止收敛初期分母趋零。

遵循 Gustafsson, Martin & Vary（*IEEE TSAP*, 1998）、[Enzner & Vary（2006）](https://doi.org/10.1016/j.sigpro.2005.09.013)与 Hänsler & Schmidt（2004）建立的频域维纳后置滤波框架，构造带过减因子 $\alpha\ge 1$ 与最小增益地板 $G_{\min}\in(0,1)$ 的实数增益 $G_{\mathrm{RES}}(k,m)$，并在远端单讲深度压制时通过**舒适噪声生成（CNG）**按谱包络补足被抽空的环境底噪：

$$\begin{aligned}
G_{\mathrm{RES}}(k,m)
&=\max\!\left(G_{\min},\;
  1-\alpha\frac{\hat\Phi_{e_{\mathrm{res}}}(k,m)}
               {\hat\Phi_{ee}(k,m)}\right),\\
\hat S_{\mathrm{out}}(k,m)
&=G_{\mathrm{RES}}(k,m)\,E(k,m)\\
&\quad+\sqrt{\max\!\bigl(0,\,1-G_{\mathrm{RES}}^2(k,m)\bigr)\,
             \hat\Phi_{vv}(k,m)}\,U(k,m).
\end{aligned}\tag{6-12}$$

式(6-12)中，$\hat\Phi_{vv}(k,m)$ 是沉默帧平滑得到的环境底噪功率谱估计，$U(k,m)$ 是零均值、单位功率且沿频点共轭对称的随机相位谱，专门用来把舒适噪声按底噪包络重新“吹”出来；第一行的功率比要求 $\hat\Phi_{ee}>0$，若总功率为零可直接旁路该零能量频格并冻结相关统计。

解读式(6-12)的三层物理机理：

- **与先验信回比维纳增益的等价关系**：在背景底噪可忽略（$\hat\Phi_{vv}=0$）、无过减 $\alpha=1$、地板未激活且总功率为正时，定义局部先验信回比 $\xi_{\mathrm{RES}}(k,m)=\hat\Phi_{ss}(k,m)/\hat\Phi_{e_{\mathrm{res}}}(k,m)$，第一行严格化简为维纳增益 $G_{\mathrm{Wiener}}(k,m)=\frac{\hat\Phi_{ss}}{\hat\Phi_{ss}+\hat\Phi_{e_{\mathrm{res}}}}=\frac{\xi_{\mathrm{RES}}}{1+\xi_{\mathrm{RES}}}$。增大过减因子 $\alpha>1$（如 $1.2$～$2.0$）可在估计偏保守时加强压制，设定地板 $G_{\min}$（如 $-15$～$-25\ \mathrm{dB}$）则能防止增益归零引发音乐噪声；
- **纯回声 RES 与联合“回声+降噪”维纳增益的区分**：当存在非零背景底噪 $\hat\Phi_{vv}>0$ 且 $\alpha=1$ 时，式(6-12)未钳位增益等于 $1-\frac{\hat\Phi_{e_{\mathrm{res}}}}{\hat\Phi_{ee}}=\frac{\hat\Phi_{ss}+\hat\Phi_{vv}}{\hat\Phi_{ss}+\hat\Phi_{e_{\mathrm{res}}}+\hat\Phi_{vv}}$，目标是仅抑制残余回声、同时放行近端语音与背景底噪；若要把背景底噪也并入分子扣除，即令分母减项改为 $\hat\Phi_{e_{\mathrm{res}}}+\hat\Phi_{vv}$，便化为**联合回声与降噪维纳增益** $\frac{\hat\Phi_{ss}}{\hat\Phi_{ss}+\hat\Phi_{e_{\mathrm{res}}}+\hat\Phi_{vv}}$（见练习 [E06-32](#e06-32) 的联合维纳与 CNG 电平匹配手算）；
- **CNG 的条件功率平衡**：第二行中 $\hat\Phi_{vv}(k,m)$ 是沉默帧递归平滑得到的底噪功率谱估计；新生成的随机相位谱 $U(k,m)$ 取零均值、单位功率，独立于当前底噪与增益，且沿频点保持共轭对称以保证逆变换输出为实序列。
  
  在远端单讲时，把该格增益 $G=G_{\mathrm{RES}}$ 与底噪统计视为给定；若当前底噪满足 $\mathbb{E}[|V|^2\mid G,\hat\Phi_{vv}]=\hat\Phi_{vv}$，则噪声分量的条件输出功率恰好为 $G^2\hat\Phi_{vv}+(1-G^2)\hat\Phi_{vv}=\hat\Phi_{vv}$。

  为什么幅度系数必须是平方根 $\sqrt{1-G^2}$ 而不是直观的 $1-G$？因为互不相关的噪声叠加的是**功率（幅度的平方）**而非幅度本身：代入勾股数 $G=0.6$ 即可心算，原有底噪保留下来的功率是 $0.6^2=0.36$，需补回的功率缺口是 $1-0.36=0.64$，对应幅度系数恰为 $\sqrt{0.64}=0.8$（$0.6^2+0.8^2=1$）；若误用 $1-0.6=0.4$，合成总功率会跌到 $0.36+0.16=0.52$（塌陷近 $3\ \mathrm{dB}$）。

  回到 §6.1 听诊室的第 5、6 段真实录音对照，就能直观听出硬门控无 CNG（实测 ERLE $21.06/25.80\ \mathrm{dB}$）的真空抽吸感，以及平滑 RES 加 CNG（实测 ERLE $17.19/18.93\ \mathrm{dB}$）如何消除背景断层。实际系统中增益仍会随残差波动，因此仍需按实测噪声谱与电平微调，以减轻底噪起伏抽吸（noise pumping）。

**单频点手算检验。** 取过减因子 $\alpha=1.2$、最小增益地板 $G_{\min}=0.1$（$-20.0\ \mathrm{dB}$），观察两个典型时频格（设 $\hat\Phi_{ee}=1.0$，底噪暂略）：

1. **残余回声主导格**：设 $\hat\Phi_{e_{\mathrm{res}}}=0.8,\ \hat\Phi_{ss}=0.2$，先验信回比 $\xi_{\mathrm{RES}}=0.25$（$-6.02\ \mathrm{dB}$）。纯维纳增益给出 $0.25/1.25=0.20$（$-13.98\ \mathrm{dB}$）；代入式(6-12)得 $1-1.2\times 0.8/1.0=0.04<G_{\min}$，由地板钳位输出 $G_{\mathrm{RES}}=0.10$（$-20.00\ \mathrm{dB}$），同时 CNG 支路以 $\sqrt{1-0.1^2}\approx 0.995$ 的幅度系数补回平滑环境底噪；
2. **近端语音主导格**：设 $\hat\Phi_{ss}=0.9,\ \hat\Phi_{e_{\mathrm{res}}}=0.1$，先验信回比 $\xi_{\mathrm{RES}}=9$（$+9.54\ \mathrm{dB}$）。纯维纳增益为 $9/10=0.90$（$-0.92\ \mathrm{dB}$），式(6-12)给出 $G_{\mathrm{RES}}=1-1.2\times 0.1=0.88$（$-1.11\ \mathrm{dB}$），近端语音几乎无损通过。

工程标定 RES/NLP 工作点不能只填一个固定抑制深度，而需在“残余回声泄漏—双讲近端保真—背景噪声连续性”之间按以下四个维度协同调校：

| 调节方向 | 需要控制的量 | 同时观察 | 回退条件 |
|---|---|---|---|
| 近端保护优先 | 提高增益地板 $G_{\min}$，减慢或限制双讲期抑制 | 近端频谱、下游识别、双讲听感 | 仍有回声时再逐步增强抑制，而不是一次设置固定档位 |
| 回声抑制优先 | 在远端单讲置信度高的频带提高 $\alpha$ 或降低 $G_{\min}$ | 残余回声、音乐噪声和背景连续性 | 出现近端内容丢失、抽动或背景突变 |
| 状态自适应 | 用远端活动、双讲置信度和残余估计连续控制增益 | 状态切换时的暂态和恢复时间 | 置信度不足或切换产生可闻伪影 |
| 舒适噪声配合 | 根据真实底噪估计 CNG 频谱 $\hat\Phi_{vv}$ 与电平 | 沉默段的连续性与噪声颜色 | CNG 可单独辨认或掩盖近端弱语音 |

实操标定时，应先旁路 RES 确认线性段底座已调到最优，再逐步下调增益地板，在帕累托折中曲线上选定目标工作点。

<a name="sec-6-5-2"></a>

#### 6.5.2 学习型混合 AEC 与神经卡尔曼

**从微软 AEC Challenge 看评测与范式演进**。传统通信评测曾长期偏重远端单讲 $\mathrm{ERLE}$，但工业双讲体验往往坏在“回声压住了、近端人声也出现截断或断续”。微软自 2021 年起组织的公开 AEC Challenge 将大规模真实消费终端配对录音与众包双盲主观听测引入基准对比（各届规则与延迟上限互不相同，复现时应核对对应报告）：

| 报告 | 可复核的设置 | 读取时的限定 |
|---|---|---|
| [ICASSP 2021 挑战报告（Sridhar et al.）](https://arxiv.org/pdf/2009.04972.pdf) | 公开真实多元设备播放环回与麦克风配对录音，引入 ITU-T P.808 众包主观听测 | 样本规模、参赛系统排名与分项得分须结合原文实验表按同届口径读取 |
| [2023 挑战报告（Cutler et al., *IEEE OJSP* 2024）](https://doi.org/10.1109/OJSP.2024.3376289) | 同时设立通用 AEC 与个性化 pAEC 赛道，联合考核主观语音质量与下游语音识别词错率 | 注册语音时长、帧级延迟预算与综合排名公式仅代表当届赛制约定 |

两届赛事呈现出一条清晰的工程共识：单靠能量衰减比 $\mathrm{ERLE}$ 远不足以刻画双讲语音自然度或下游识别可用性；在架构上，“解析线性滤波 + 轻量神经网络残余抑制”的混合式方案与纯端到端深度网络并存。为便于读者全局把握本章四类技术路线的定位，下表按表达空间、处理对象与可解释性做横向对照：

| 方法族 | 代表方案 | 模型假设与处理对象 | 可检查的内部量与典型部署场景 |
|---|---|---|---|
| 时域线性自适应 | NLMS、IPNLMS、APA、RLS | 样本级线性 FIR 波形相减 | 抽头权重与先验残差透明；短路径、教学验证或低阶模块 |
| 分区块频域与状态空间 | PBFDAF/MDF、过采样子带、FDKF/PBFDKF | 长路径分块线性卷积与逐频二阶方差门控 | 延迟偏移、分区抽头与方差轨迹可查；实时语音通信线性主干 |
| 显式非线性建模 | Volterra、Legendre Hammerstein、Wiener–Hammerstein | 已知参考的确定性多项式/级联非线性映射 | 各阶非线性支路权重可查；大音量扬声器失真显著且硬件算力受控场景 |
| 残余抑制与学习型 AEC | 维纳 RES/CNG、混合式（线性+DNN）、神经卡尔曼、端到端网络 | 时频谱增益/复数掩码或数据驱动状态增益 | 混合式与神经卡尔曼保留显式线性残差探针；纯端到端须重点核查低 SER 泛化与排障 |

**混合式结构的物理根基：为何要先做线性减法，再做谱增益抑制？** 考察一个信号回声比（SER）低至 $-20\ \mathrm{dB}$ 的双讲时频格——该格内回声功率是近端人声的 $100$ 倍，幅度为 $10$ 倍。假设前置线性 AEC 相位对齐、仅存在 $10\%$ 幅度欠估计（真实回声 $Y$、线性副本 $\hat Y=0.9Y$），复数波形相减后残余回声降为 $0.1Y$，能量骤降至原回声的 $1\%$。

这相当于线性段先承担了 $20\ \mathrm{dB}$ 衰减，把送入后滤波器的局部 $\mathrm{SER}$ 从 $-20\ \mathrm{dB}$ 拉回 $0\ \mathrm{dB}$；若副本同时带相位误差 $\phi$ 与幅度比 $\alpha$，残余能量比为 $|1-\alpha e^{\mathrm{j}\phi}|^2=1+\alpha^2-2\alpha\cos\phi$。

用一组最小数字即可看出波形相减对相位的高度敏感性：即使幅度完全准确（$\alpha=1$），相位误差 $\phi=10^\circ$ 时残余能量比为 $2(1-\cos 10^\circ)\approx 0.0304$（$\mathrm{ERLE}\approx 15.2\ \mathrm{dB}$）；误差扩到 $\phi=30^\circ$ 时骤升至 $2-\sqrt{3}\approx 0.2679$（仅剩 $5.7\ \mathrm{dB}$）。

到达 $\phi=60^\circ$ 时残余比变为 $1$（$0\ \mathrm{dB}$，超过 $60^\circ$ 反而越减越响，见练习 [E06-04](#e06-04)）。若在前述 $\alpha=0.9$ 的基础上叠加 $\phi=30^\circ$，残余比会从 $0.01$（$20\ \mathrm{dB}$）恶化至 $0.251$（$6.0\ \mathrm{dB}$），一次性损失 $14\ \mathrm{dB}$ 抵消深度。

反之，如果不做前置减法，直接用实数标量增益 $g\in[0,1]$ 乘以混合频谱 $S+Y$，近端语音 $gS$ 与强回声 $gY$ 会按同比例衰减，该格内的信回比 $|gS|^2/|gY|^2=|S|^2/|Y|^2$ 毫无改善——要把回声压掉 $40\ \mathrm{dB}$，近端语音也会同步被压掉 $40\ \mathrm{dB}$。

![图19 AEC 系统处理流程](../figures/fig19_aec_pipeline.png)

对照图19的两个子图理清工程管线与混合架构的模块边界：

- **图19(a)**：绘出工业全双工 AEC 的标准前端管线——上方实线框表示功放、扬声器、房间混响与麦克风构成的等效线性物理链路 $h$，下方数字支路先对播放参考做延迟对齐得到 $x_a[n]$，再由自适应滤波器 $\hat{\vec w}$ 与双讲控制生成回声副本并相减输出线性残差 $e[n]$；
- **图19(b)**：在图(a)线性段之后串接学习型残余抑制模块（或 §6.5.1 的解析 RES + CNG），由线性残差 $e[n]$ 与可选参考（图中自原参考 $x$ 引出，工程上也可改用对齐参考 $x_a$）联合压制非线性谐波、长尾残余与环境噪声。工程验收时应在“线性残差 $e[n]$”与“最终增强输出”两个节点分别挂表测量。

在具体网络设计上，三类有代表性的公开混合与联合结构各有侧重：

- **PercepNet 混合后置抑制**（[Valin et al., ICASSP 2021](https://doi.org/10.1109/ICASSP39728.2021.9414140)）：在线性抵消之后，由轻量循环卷积网络预测 $32$ 个等效矩形带宽（ERB）三角频带的包络增益与基音梳状滤波强度，联合压制残余回声与背景噪声（两帧前视，总算法延迟 $40\ \mathrm{ms}$）；
- **MDF + GRU 残余抑制**（[Ma et al., arXiv:2005.09237](https://arxiv.org/abs/2005.09237)）：前端运行多延迟块频域滤波（MDF）剥离线性回声，后端以门控循环单元（GRU）读取线性残差与参考特征估计残余掩码，体现低算力嵌入式端的两段解耦设计；
- **Align-CRUSE 与 DeepVQE 联合增强架构**：[Align-CRUSE（Indenbom et al., arXiv:2208.11308）](https://arxiv.org/abs/2208.11308)将交叉注意力（cross-attention）内置于卷积循环 AEC 网络，在参考帧与麦克风帧之间实现端到端软延迟对齐，减轻前端硬延迟跳变压力；后续 **DeepVQE**（[Ristea et al., Interspeech 2023](https://doi.org/10.21437/Interspeech.2023-1028)）将其推广至单一网络内的回声消除、降噪与去混响联合增强。

与混合式相对，**纯端到端神经 AEC** 直接以原始麦克风信号和播放参考作为双路输入，输出复数时频掩码或跨帧深度滤波（Deep Filtering）系数。经典轻量基线 **DTLN-aec**（[Westhausen & Meyer, ICASSP 2021](https://doi.org/10.1109/ICASSP39728.2021.9413510)）采用“STFT 幅度域 + 可学习一维卷积时域编码/解码”双信号变换堆叠 LSTM 结构，以极小参数量在端侧实时完成残余抑制与相位重建（源码入口见 §6.9.4）。

纯端到端路线省去了显式线性滤波与双讲门控，但在极低 $\mathrm{SER}$、未见扬声器失真以及线上排障（缺少显式抽头和收敛探针）上挑战更大。构建训练数据时，常先用 §2.4 镜像源法合成多样 $T_{60}$ 脉冲响应并串联随机 Wiener–Hammerstein 非线性曲线预训练，再采集目标硬件真实外放录音微调，并在未参与训练的同机型留出录音上验证域泛化。

**神经卡尔曼：学习递推中的未知部分。** 进阶选读 §6.6.5 将展开经典状态空间频域卡尔曼滤波器（FDKF），它的核心瓶颈在于非平稳语音下的“路径自身变化方差 $\Phi_m$”与“双讲观测干扰方差 $\Psi_m$”难以精准解析估计。**神经卡尔曼（Neural Kalman）**保留同一状态空间递推骨架，改用轻量网络从观测特征中在线推算未知统计量或卡尔曼增益——阅读文献时可对照辨明网络替换了哪一环节：

- **直接学习频域卡尔曼增益（NKF）**（[Yang et al., ICASSP 2023](https://arxiv.org/pdf/2207.11388)，`arXiv:2207.11388`）：保留线性重叠保存回声状态更新，由小型循环网络读取新息与参考历史直接输出复数卡尔曼增益，跳过显式噪声方差平滑公式；
- **联合学习非线性参考映射与状态演化（NeuralKalman）**（[Zhang et al., IEEE ASRU 2023](https://doi.org/10.1109/ASRU57964.2023.10389780)，预印本 [arXiv:2301.12363](https://arxiv.org/pdf/2301.12363) 第 2.2 节）：用神经网络对播放参考做非线性特征变换以吸收扬声器失真，并同时预测状态转移因子与噪声统计量；
- **可微自适应滤波层（Deep Adaptive AEC）**（[Zhang et al., ICASSP 2022](https://doi.org/10.1109/ICASSP43922.2022.9746039)）：将频域自适应更新写成端到端可反向传播的计算图层，通过近端干净语音重建损失直接监督时变步长与非线性参考编码器（综述见 [Seidel et al., *IEEE SPM*, 2024](https://doi.org/10.1109/MSP.2024.3449557)）。

下表从可检查诊断量、失效风险与资源核算三个维度汇总三类学习型路线的差异：

| 路线 | 代表方案 | 可检查的内部量 | 主要风险 | 资源验证 |
|---|---|---|---|---|
| 混合式 | 线性 AEC 加学习型残余抑制 | 线性段路径、残差和 ERLE | 后滤波可能损伤近端语音 | 按频带数、模型版本和目标硬件测量 |
| 端到端 | 以麦克风信号和播放参考直接估计近端语音 | 通常缺少显式路径估计 | 域外设备、低 SER 和故障定位 | 按模型、上下文和目标硬件测量 |
| 神经卡尔曼 | 保留状态递推并学习增益或统计量 | 递推增益、状态估计和残差 | 统计量估计失配、模型计算量 | 同时报递推部分与网络部分 |

**多麦扩展、唤醒打断与终端选型。** 向多麦克风扩展时，可针对固定阵列端到端训练或用跨通道注意力保持置换等变，但在嵌入式产品中常优先采用“逐麦线性 AEC → 经典波束形成 → 单路轻量神经后滤波”，既省算力又便于跨机型迁移。

在智能音箱与车载语音助手的唤醒打断（barge-in）链路中，通常由前置线性 AEC 将本机播报压低 $15$～$25\ \mathrm{dB}$ 后直接送入唤醒/ASR 前端，避免激进非线性后滤波削弱字头辅音导致召回率下降。按硬件资源选型：耳机和手表优先比较轻量端侧模型与传统频域方案；音箱和会议终端可评估 PBFDAF/FDKF 加神经后滤波或神经卡尔曼；仅在需要锁定注册用户时再引入下文个性化 AEC。

<a name="sec-6-5-3"></a>

#### 6.5.3 个性化 AEC（pAEC）与隐私合规 [★★ 进阶选读]

在开放办公区或家庭客厅开免提会议时，通用 AEC 会把房间里所有非回声人声都当作“近端目标”原样保留；而**个性化回声消除（personalized AEC，pAEC；参见 [Cutler et al., *IEEE OJSP*, 2024](https://doi.org/10.1109/OJSP.2024.3376289)）**则要求在消除扬声器回声的同时，只保留已注册主讲人的声音，将旁人干扰人声一并压制。

其架构与目标说话人提取（TSE，见 [§8.6](08_speech-separation.md#sec-8-6)、[第 15 章 §15.1～§15.2](15_target-extraction-diarization.md#sec-15-1) 与[附录 B §17.3](17_appendix-guide.md#sec-17-3)）一脉相承，代表结构如 [GTCNN（Interspeech 2022）](https://www.isca-archive.org/interspeech_2022/zhang22t_interspeech.pdf)：先从用户数秒注册语音中提取固定维度声纹嵌入 $\vec e_{\mathrm{enroll}}$，再通过特征线性调制（FiLM）或注意力层注入残余抑制网络。

**pAEC 声纹门限与三区间回退。** 设非零实数注册声纹向量为 $\vec e_{\mathrm{enroll}}$，当前帧提取的非零局部声纹向量为 $\vec e_t$，用归一化余弦相似度衡量声纹匹配程度：

$$\begin{aligned}
c&=\frac{\vec e_t^\top\vec e_{\mathrm{enroll}}}
        {\|\vec e_t\|_2\,\|\vec e_{\mathrm{enroll}}\|_2}.
\end{aligned}\tag{6-13}$$

当静音或强噪导致任一嵌入范数趋零时，式(6-13)无定义，系统应直接回退到通用无条件模式。在双讲重叠帧中，局部嵌入 $\vec e_t$ 易受回声残余或旁人语音污染，工程上常在目标硬件上标定高、中、低三个区间：高置信度放行目标人，低置信度压制旁人，中间模糊区间则主动减弱或旁路**身份条件抑制分支**（维持常规线性回声抵消），宁可少量放过旁人背景声，也避免误砍主讲人语音。

由于声纹嵌入属于可识别自然人身份的生物特征敏感信息，pAEC 产品化部署除满足声学延迟与双讲指标外，还应与[第 10 章 §10.6](10_engineering-practice.md#sec-10-6)的数据采集、留存与合规治理流程联动，逐项核查以下隐私与异常降级条款（P1～P8）：

| # | 检查项 | 需要明确的设计 | 不满足的后果 |
|---|---|---|---|
| P1 | 注册数据量与质量 | 在目标距离、噪声和说话变化下绘制注册数据量与错误率曲线 | 嵌入不可靠，双讲时误压目标用户 |
| P2 | 告知与授权 | 按适用法律和产品政策说明用途、处理位置、保留期与删除方式 | 用户无法判断数据怎样使用 |
| P3 | 嵌入存储 | 明确端侧或云侧位置、访问控制、加密和备份范围 | 未授权访问或数据范围扩张 |
| P4 | 首帧可用性 | 若要求从开头保护目标用户，应在首个处理帧前准备嵌入；延迟计入系统关键路径 | 开场语音可能未受个性化条件保护 |
| P5 | 删除与退出 | 定义删除入口、传播范围、完成时间和退出后的普通 AEC 行为 | 用户无法撤回个性化处理 |
| P6 | 低置信度处理 | 规定无注册、低置信度和多人混淆时的旁路、回退或提示 | 误抑制非注册说话人或目标用户 |
| P7 | 共享设备 | 明确多用户配置、权限、切换和未成年人场景的授权流程 | 配置串用或家庭成员被误抑制 |
| P8 | 验收加测 | 在常规双讲验收基础上加入目标用户、非目标用户及多人双讲组合 | 普通双讲测试无法覆盖身份条件错误 |

<a name="sec-6-6"></a>

### 6.6 进阶自适应滤波路线（子带、比例、仿射投影、RLS 与频域卡尔曼）[★★ 进阶选读]

前五节已经贯通单通道回声消除的核心工程主干：线性模型与 NLMS（§6.1）、分区块频域 PBFDAF（§6.2）、扬声器非线性保护（§6.3）、延迟对齐与双讲控制（§6.4）以及残余抑制与混合 AEC（§6.5）。初读本章时可直接跳往 §6.7 继续主线。

在深入各节数学推导之前，先用一张演进对照表把 `NLMS → IPNLMS → APA → RLS → PBFDAF → PBFDKF` 六代线性自适应算法串成一条清晰脉络：

| 演进步骤 | 处理前痛点 | 数学改动 | 处理后效果 | 直观解释 |
|---|---|---|---|---|
| **NLMS → IPNLMS** | 稀疏主峰路径上所有抽头平分步长，强抽头慢吞吞 | 乘以按权重绝对值分配的对角加权阵 $\mathbf G$ | 稀疏路径冷启动与主峰重收敛明显加速 | 把有限的更新预算优先投给已经显形的大抽头 |
| **NLMS → APA** | 有色语音相邻帧夹角极小，单方向投影来回折返 | 联立最近 $K$ 拍方程，用 $(\mathbf G_n+\delta\mathbf I)^{-1}$ 局部正交化 | 削平短期频谱斜坡，加快有色语音收敛 | 先扣掉和上一拍重复的成分，再沿真正的新方向迈步 |
| **APA → RLS** | 只看 $K$ 拍短窗，长程相关性仍残留 | 对全部指数加权历史用 Woodbury 维护逆相关阵 $\mathbf P_n$ | 彻底白化输入谱条件数，几拍即逼近最优解 | 记住从开头到现在的全部方向账本，代价是 $O(L^2)$ 算力与内存 |
| **NLMS → PBFDAF** | 长混响 $L$ 达数千抽头，时域 $2L$ 乘加爆表 | 切分为 $P$ 个 $N$ 点分区，做 $2N$ 点重叠保存逐频归一 | 算力直降约一个数量级且天然逐频预白化 | 把一条长卷尺拆成几段短尺，在频域逐格独立缩放 |
| **PBFDAF → PBFDKF** | 固定步长与 0/1 硬冻结难兼顾路径突变与双讲 | 引入路径误差方差 $P_{p,m}^-$ 与双讲观测方差 $\Psi_m^{\mathrm{DFT}}$ | 自动实现逐频连续软门控，突变放大、双讲收缩 | 给每个频点配两把尺子：不信旧路径就加速，不信当前麦克风就刹车 |

下面依次展开子带跨带耦合（§6.6.1）、比例稀疏加速 IPNLMS（§6.6.2）、仿射投影 APA（§6.6.3）、全历史递归最小二乘 RLS（§6.6.4）与频域状态空间卡尔曼 PBFDKF（§6.6.5），并在节末汇总全章七类线性算法的选型坐标。

<a name="sec-6-6-1"></a>

#### 6.6.1 子带 AEC：分带、交叉项与可辨识性 [★★ 进阶选读]

除了重叠保存 FFT，降低长回声路径计算量并改善有色语音条件数的另一条经典路线是**子带自适应滤波（Subband AEC）**：先用分析滤波器组把全带参考 $x[n]$ 和麦克风信号 $d[n]$ 拆成若干窄通带并抽取降采样，在低采样率子带上运行短滤波器，最后经合成滤波器组拼回全带（评估总开销须计入滤波器组的乘加与群延迟）。

初学者容易产生一个直觉误区：“只要分析—合成滤波器组满足完美重建（Perfect Reconstruction，PR），在每个子带放一个独立自适应滤波器就能无损抵消全带回声。”下面用可完整手算的两点正交 Haar 滤波器组证明：**临界采样（抽取倍数等于子带数）下，哪怕仅有 $1$ 个采样点的奇数延迟，也会立刻引发跨子带混叠耦合。**

设块索引为 $m$，每块包含偶采样 $x[2m]$ 与奇采样 $x[2m+1]$，在子带速率上等价于 $2$ 倍抽取的两路多相分量 $x_0[m]=x[2m]$ 与 $x_1[m]=x[2m+1]$。定义两点正交 Haar 分析变换：

$$\begin{aligned}
u_0[m]&=\frac{x[2m]+x[2m+1]}{\sqrt{2}},\\
u_1[m]&=\frac{x[2m]-x[2m+1]}{\sqrt{2}}.
\end{aligned}\tag{6-14}$$

式(6-14)中，$u_0[m]$ 是两点局部低通和，$u_1[m]$ 是两点局部高通差。二阶 Haar 矩阵 $\mathbf H$（首行 $[1,1]/\sqrt{2}$、次行 $[1,-1]/\sqrt{2}$）满足正交对称性 $\mathbf H^\top=\mathbf H$ 且 $\mathbf H^2=\mathbf I_2$。不做中间修改时，合成公式 $[x[2m],x[2m+1]]^\top=\mathbf H[u_0[m],u_1[m]]^\top$ 能够逐块完美重建原信号。

**用两行多相分解看清跨带耦合从何而来。** 先建立一个直观画面：两点 Haar 变换把输入硬按奇偶两两配对成固定小包 $(x[0],x[1]),\,(x[2],x[3])$ 再求“和”与“差”；只要回声路径存在 $1$ 拍奇数延迟，整个序列向右挪动一格，原本配对的一家人被强行拆散，分别和隔壁块的成员重新凑成 $(x[-1],x[0]),\,(x[1],x[2])$。正是这种跨块拆散重组，把低频“和”支路的能量漏进了高频“差”支路。

用代数核实这一直觉：设全带因果回声路径为长度 $L$ 的 FIR 滤波器 $d[n]=\sum_{\ell=0}^{L-1}h[\ell]x[n-\ell]$。把求和下标按偶数延迟 $\ell=2r$ 与奇数延迟 $\ell=2r+1$ 拆成两半，写出麦克风偶采样 $d[2m]$ 与奇采样 $d[2m+1]$ 的多相分解：

$$\begin{aligned}
d[2m]&=\sum_{r\ge 0}h[2r]\,x[2(m-r)]\\
     &\quad+\sum_{r\ge 0}h[2r+1]\,x[2(m-r-1)+1],\\
d[2m+1]&=\sum_{r\ge 0}h[2r]\,x[2(m-r)+1]\\
       &\quad+\sum_{r\ge 0}h[2r+1]\,x[2(m-r)].
\end{aligned}$$

观察这两行多相结构：

- 所有**偶数抽头** $h[2r]$ 把偶输入映射到偶输出、奇输入映射到奇输出，在两点块向量上对应标量单位阵 $h[2r]\mathbf I_2$，正交夹乘 $\mathbf H(h[2r]\mathbf I_2)\mathbf H^\top=h[2r]\mathbf I_2$，不会产生跨子带泄漏；
- 所有**奇数抽头** $h[2r+1]$ 颠倒了奇偶相位，第一行中的 $x[2(m-r-1)+1]$ 还跨过了两点块边界，读取上一块 $m-r-1$ 的奇采样。以最简单的一拍纯延迟 $d[n]=x[n-1]$（仅 $h[1]=1$）为例，多相式化为 $d[2m]=x[2m-1]$、$d[2m+1]=x[2m]$，写成块矩阵映射：

$$\begin{aligned}
\begin{bmatrix}d[2m]\\d[2m+1]\end{bmatrix}
&=\underbrace{\begin{bmatrix}0&0\\1&0\end{bmatrix}}_{\mathbf P_0}
  \begin{bmatrix}x[2m]\\x[2m+1]\end{bmatrix}
 +\underbrace{\begin{bmatrix}0&1\\0&0\end{bmatrix}}_{\mathbf P_1}
  \begin{bmatrix}x[2m-2]\\x[2m-1]\end{bmatrix},
\end{aligned}$$

其中右侧第二项列向量 $[x[2m-2],x[2m-1]]^\top$ 是上一块 $m-1$ 的输入块（$\mathbf P_1$ 选出其奇采样 $x[2m-1]$）。为避免与噪声符号 $v[n]$ 混淆，记子带输出向量为 $\vec d_{\mathrm{sb},m}=\mathbf H[d[2m],d[2m+1]]^\top=[d_{\mathrm{sb},0}[m],d_{\mathrm{sb},1}[m]]^\top$；两边左乘 $\mathbf H$ 并插入 $\mathbf H^\top\mathbf H=\mathbf I_2$ 引入子带输入 $\vec u_m=\mathbf H[x[2m],x[2m+1]]^\top$，算出当前块与前一拍块的子带传递矩阵：

$$\mathbf G_0=\mathbf H\mathbf P_0\mathbf H^\top
=\frac{1}{2}\begin{bmatrix}1&1\\-1&-1\end{bmatrix},\qquad
\mathbf G_1=\mathbf H\mathbf P_1\mathbf H^\top
=\frac{1}{2}\begin{bmatrix}1&-1\\1&-1\end{bmatrix}.$$

按分量展开就是时域两带全交叉传递方程：

$$\begin{aligned}
d_{\mathrm{sb},0}[m]&=\frac{u_0[m-1]-u_1[m-1]}{2}
+\frac{u_0[m]+u_1[m]}{2},\\
d_{\mathrm{sb},1}[m]&=\frac{u_0[m-1]-u_1[m-1]}{2}
-\frac{u_0[m]+u_1[m]}{2}.
\end{aligned}\tag{6-15}$$

为与图32(a)的 $z$ 域框图直接对应，对块递推 $\vec d_{\mathrm{sb},m}=\mathbf G_0\vec u_m+\mathbf G_1\vec u_{m-1}$ 取子带速率下的块 $z$ 变换——记子带一步延迟算子为 $z_b^{-1}=z_{\mathrm{full}}^{-2}$（对应一个两样本块延迟，区别于全带单样本延迟 $z_{\mathrm{full}}^{-1}$），将 $\mathbf G_0$ 与 $z_b^{-1}\mathbf G_1$ 相加：

$$\begin{aligned}
\mathbf G(z_b)
&=\mathbf G_0+z_b^{-1}\mathbf G_1
 =\frac{1}{2}\begin{bmatrix}1&1\\-1&-1\end{bmatrix}
 +\frac{z_b^{-1}}{2}\begin{bmatrix}1&-1\\1&-1\end{bmatrix}\\
&=\frac{1}{2}\begin{bmatrix}
  1+z_b^{-1} & 1-z_b^{-1}\\
  z_b^{-1}-1 & -(1+z_b^{-1})
 \end{bmatrix}.
\end{aligned}$$

读取矩阵的非对角元，可以看到两条跨带传递函数 $G_{01}(z_b)=(1-z_b^{-1})/2$ 与 $G_{10}(z_b)=(z_b^{-1}-1)/2$ 一般均不为零。如果强行采用只让 $d_{\mathrm{sb},0}$ 读 $u_0$、$d_{\mathrm{sb},1}$ 读 $u_1$ 的**对角子带模型**，一拍延迟路径就无法精确表达。这一经典现象由 [Gilloire & Vetterli（*IEEE TSP*, 1992）](https://doi.org/10.1109/78.149989)在临界采样子带理论中阐明：抽取产生的混叠在直通时可由合成组抵消，但各子带乘上不同系数或漏掉跨带支路后，混叠抵消条件就会破裂。

**用四点序列手算验证跨带耦合。** 取两块分段常数输入 $x=[1,1\mid 0,0]$：第 $0$ 块两点相等，故 $u_0[0]=\sqrt{2}$、$u_1[0]=0$；第 $1$ 块全零，$u_0[1]=u_1[1]=0$。经一拍延迟后麦克风收到 $d=[0,1\mid 1,0]$，按式(6-14)算出高带输出依次为 $d_{\mathrm{sb},1}[0]=-1/\sqrt{2}$、$d_{\mathrm{sb},1}[1]=+1/\sqrt{2}$。

此时输入高带 $u_1[m]$ 恒等于 $0$。对角模型的高带滤波器面对全零输入只能输出全零，漏掉两拍高带回声；而全交叉模型经由 $u_0\to d_{\mathrm{sb},1}$ 交叉支路，按式(6-15)算出 $\frac{1}{2}(0-\sqrt{2})=-1/\sqrt{2}$ 与 $\frac{1}{2}(\sqrt{2}-0)=+1/\sqrt{2}$，精确重构了全部高带回声。

**未知路径下的两带全交叉自适应更新。** 一般地，任意长度 $L$ 的时域因果 FIR 均可按多相夹乘 $\mathbf H,\mathbf H^\top$ 映射为 $K=\lfloor L/2\rfloor+1$ 个 $2\times 2$ 子带矩阵卷积 $\vec d_{\mathrm{sb},m}=\sum_{k=0}^{K-1}\mathbf G_k\vec u_{m-k}$（见[两带子带交叉核](../codes/chapters/ch06/core/aec_subband.py)）。

当路径未知时，设待学习的 $2\times 2\times K$ 实数权重张量为 $W_{i,j,k}$（$i\in\{0,1\}$ 为输出带，$j\in\{0,1\}$ 为输入带，$k=0,\ldots,K-1$ 为块延迟），简记 $U_{j,k}=u_j[m-k]$ 与 $d_{\mathrm{sb},i}=d_{\mathrm{sb},i}[m]$。每到一块新数据，先用旧权重算出两路输出预测与先验误差，再除以**汇总两输入带全部 $K$ 拍历史的公共能量分母 $D$** 同步更新四条支路（$0\le\mu<2$，$\varepsilon>0$）：

$$\begin{aligned}
\hat d_{\mathrm{sb},i}&=\sum_{j=0}^{1}\sum_{k=0}^{K-1}W_{i,j,k}U_{j,k},\\
e_i&=d_{\mathrm{sb},i}-\hat d_{\mathrm{sb},i},\\
D&=\varepsilon+\sum_{j=0}^{1}\sum_{k=0}^{K-1}U_{j,k}^2,\\
\Delta W_{i,j,k}&=\mu\frac{e_iU_{j,k}}{D},\\
W_{i,j,k}^{+}&=W_{i,j,k}+\Delta W_{i,j,k}.
\end{aligned}\tag{6-16}$$

接着刚才的 $x=[1,1\mid 0,0]$、$d=[0,1\mid 1,0]$ 手算式(6-16)，取 $K=2$、零初值、$\mu=1$、$\varepsilon=1$。第 $0$ 块唯一非零输入为 $U_{0,0}=\sqrt{2}$，分母 $D=1+2=3$，先验误差 $\vec e=[1/\sqrt{2},-1/\sqrt{2}]^\top$，代入更新式可得同带权重 $W_{0,0,0}=1/3$ 与**跨带权重** $W_{1,0,0}=-1/3$。

第 $1$ 块历史项 $U_{0,1}=\sqrt{2}$ 非零，分母仍为 $3$，代入同样算出 $W_{0,0,1}=W_{1,0,1}=1/3$，验证了高输出带能从低输入带在线学出跨带耦合（代码见[两带交叉耦合演示脚本](../codes/chapters/ch06/aec_crossband_demo.py)）。

在该脚本的固定种子留出对照中，用每值重复两次的分段常数高斯序列激励一拍延迟 $h=[0,1]$，训练 $1500$ 块后冻结测试 $500$ 块：真实回声均方约 $0.989$，全交叉模型残差均方收敛至 $0$，而砍掉非对角项的对角模型残差均方停在约 $0.490$，恰好漏掉一半高带能量。

![图32 两带子带模型中的交叉项](../figures/fig32_aec_subband.png)

结合图32可把子带表示能力与工程折中做一收束：

- **图32(a)**：按横向五框链路画出“播放参考 $x[n]$ → 两带 Haar 分析 + $\downarrow 2$ → 全带一拍延迟 $z_{\mathrm{full}}^{-1}$ 的子带映射 $\mathbf G(z_b)$ → 两带 Haar 合成 + $\uparrow 2$ → 回声 $y[n]$”，图中沿用传统简记将子带输出 $d_{\mathrm{sb},0},d_{\mathrm{sb},1}$ 标作 $v_0,v_1$；标出的交叉项 $G_{01}=(1-z_b^{-1})/2$ 与 $G_{10}=(z_b^{-1}-1)/2$ 正来自前文块 $z$ 变换，说明插入一拍延迟后不能只保留同带对角项 $G_{00},G_{11}$；
- **图32(b)**：横轴为输出采样索引 $n$，纵轴为无量纲幅度，对比单位脉冲 $x=[1,0,0,0]$ 经一拍延迟路径的输出：保留完整四路子带矩阵精确合成 $[0,1,0,0]$，强行删去交叉项仅留对角项则合成失真序列 $[0,0.5,0,0.5]$（试听见[两带 Haar 交叉项合成 WAV](../codes/chapters/ch00/research/05_exercises_and_audio.md#91-线性-aec-冻结三次非线性与四算法短路径对比主清单-20-wav)）。

无约束全交叉矩阵含 $4K$ 个实参数，反而多于原时域 $L$ 个抽头（见练习 [E06-10](#e06-10)）。因此现代工业子带 AEC 通常走两条改进路线：一是设计高阻带衰减的**过采样（oversampled）滤波器组**，令抽取率小于子带数，把相邻通带交叠混叠压到噪声底以下，从而安全退回对角逐带更新；二是采用归一化子带自适应滤波（NSAF；[Lee & Gan, *IEEE SPL*, 2004](https://doi.org/10.1109/LSP.2004.833445)；[EUSIPCO 2004](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2004/defevent/papers/cr1587.pdf)），仅用子带白化误差去更新单一一条**全带时域抽头向量**，从根源避开合成混叠与参数膨胀。

<a name="sec-6-6-2"></a>

#### 6.6.2 IPNLMS：均匀更新与比例更新如何混合 [★★ 进阶选读]

回声路径若只有少数明显非零的主峰抽头（如直达声与一两次强桌面反射），其余大量位置几乎为零，采用“扶强策略”把步长预算优先分给已经显现出大幅度的抽头，往往比让几百个零抽头平均瓜分预算更快收敛；但在全零初值起步阶段，算法尚不知道强抽头落在何处，仍需保留均匀探索底座。

比例归一化最小均方（PNLMS；[Duttweiler, *IEEE TSAP*, 2000](https://doi.org/10.1109/89.861368)）与改进比例归一化最小均方（IPNLMS；[Benesty & Gay, ICASSP 2002](https://cris.technion.ac.il/en/publications/an-improved-pnlms-algorithm/)）通过在更新方向上乘以依赖当前权重幅度的对角矩阵来实现这一思想。这一加速建立在路径稀疏前提之上；若房间混响稠密平缓，比例分配未必优于均匀 NLMS。

本书采用 [Benesty 等（EUSIPCO 2004，表 1）](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2004/defevent/papers/cr1026.pdf)的线性混合参数化：用 $\kappa\in[-1,1]$ 控制“均匀更新”与“按权重绝对值比例更新”的配比（部分文献记作 $\alpha$，本书为避开 §6.5.1 过减因子统一记为 $\kappa$），$\delta>0$ 防止加权能量分母为零，$\varepsilon_g>0$ 防止全零权重时比例项分母为零：

$$\begin{aligned}
g_l&=\frac{1-\kappa}{2L}
    +\frac{(1+\kappa)|\hat w_l|}
           {2\|\hat{\vec w}\|_1+\varepsilon_g},\\
\hat{\vec w}^{+}
   &=\hat{\vec w}
     +\mu\frac{e\mathbf G\vec x}
                {\vec x^{\top}\mathbf G\vec x+\delta}.
\end{aligned}\tag{6-17}$$

这里 $g_l$ 是第 $l$ 个抽头的非负比例权重，$\mathbf G=\operatorname{diag}(g_0,\ldots,g_{L-1})$ 为本节局部对角加权阵。分母的因子 $2$ 用于凸组合映射：令 $\beta=(1+\kappa)/2\in[0,1]$，当 $\varepsilon_g\to 0$ 时式(6-17)化为 $g_l=(1-\beta)/L+\beta|\hat w_l|/\|\hat{\vec w}\|_1$，保 $\sum_l g_l=1$；$\mathbf G$ 只旋更新方向，不改式(6-2)预测。

从约束优化视角看，当 $g_l>0$ 且忽略极小正则 $\delta$、取 $\mu=1$ 时，式(6-17)正是加权最小扰动问题 $\min_{\Delta\vec w}\frac{1}{2}\Delta\vec w^\top\mathbf G^{-1}\Delta\vec w$（约束 $\vec x^\top\Delta\vec w=e$）的拉格朗日唯一解：幅值越大的抽头对应越小的惩罚权重 $g_l^{-1}$，因而允许迈出更大步幅。

将其代回同一观测可得单步后验残差 $e^+=\bigl(1-\mu\frac{\vec x^\top\mathbf G\vec x}{\vec x^\top\mathbf G\vec x+\delta}\bigr)e$，故同样要求 $0<\mu<2$ 以保证单步收缩。

逐样本实现的计算顺序不可颠倒：先用更新前的旧权重 $\hat{\vec w}[n]$ 与 $\vec x[n]$ 算出先验回声与先验残差 $e[n]$；再由旧权重的 $\ell_1$ 范数 $\|\hat{\vec w}[n]\|_1=\sum_{l=0}^{L-1}|\hat w_l[n]|$ 算出全部 $g_l$；接着求加权能量分母 $\vec x^\top[n]\mathbf G\vec x[n]+\delta$；最后一次性同步更新全部 $L$ 个抽头。双讲冻结时，仅将最新参考样本移入滑窗并输出先验残差，不写入新系数。

当 $\kappa=-1$ 时，比例项消失，各抽头均分 $g_l=1/L$，将式(6-17)分子分母同乘 $L$ 后正则项变为 $L\delta$，故在 $\varepsilon_{\mathrm{NLMS}}=L\delta_{\mathrm{IPNLMS}}$ 时与式(6-3)逐拍等价。当 $\kappa=1$ 时退化为纯比例项，若从全零初值起步会因分子 $|\hat w_l|=0$ 而卡死在零点（见练习 [E06-08](#e06-08)），工程上常取 $\kappa\in[-0.5,0]$ 兼顾冷启动与稀疏跟踪。

**两抽头手算。** 设当前权重 $\hat{\vec w}=[0.8,0.2]^\top$、参考向量 $\vec x=[1,1]^\top$、麦克风采样 $d=1.2$、步长 $\mu=1$，先验残差为 $e=1.2-(0.8+0.2)=0.2$。

先看忽略极小正则项（$\varepsilon_g\to 0,\delta\to 0$）的理想分配：取 $\kappa=0$ 时，$g_0=\frac{1}{4}+\frac{0.8}{2}=0.65$，$g_1=\frac{1}{4}+\frac{0.2}{2}=0.35$，加权分母为 $1$，强弱两抽头增量为 $[0.13,0.07]^\top$；而取均匀模式 $\kappa=-1$ 时，$g=[0.5,0.5]$，两抽头平分 $[0.10,0.10]^\top$。

**保留非零正则项的精确核对。** 保持同一组 $\hat{\vec w},\vec x,d,\mu$，显式计入 $\varepsilon_g=2$、$\delta=0.25$：

- 当 $\kappa=0$ 时，均匀项为 $0.25$，比例项分母为 $2(0.8+0.2)+2=4$，故 $g_0=0.25+0.8/4=0.45$、$g_1=0.25+0.2/4=0.30$。注意 $g_0+g_1=0.75\neq 1$（式(6-17)不强行二次归一）；更新分母为 $0.45+0.30+0.25=1.0$，权重增量为 $0.2\times[0.45,0.30]^\top=[0.09,0.06]^\top$；
- 当 $\kappa=-1$ 时，$g=[0.5,0.5]$，分母为 $1.25$，增量为 $0.2\times[0.5,0.5]^\top/1.25=[0.08,0.08]^\top$，与取 $\varepsilon=L\delta=0.5$ 的标准 NLMS 完全一致。

配套的[比例更新核心实现](../codes/chapters/ch06/core/aec_ipnlms.py)提供了流式状态管理，图33将在 §6.6.5 把 IPNLMS、RLS 与 Kalman 三类调控机制同屏对比。

<a name="sec-6-6-3"></a>

#### 6.6.3 仿射投影（APA）：用最近多个观测改变更新方向 [★★ 进阶选读]

理解单方向 NLMS 之后，再看有色语音激励缓慢的几何症结：相邻采样高度相关时，连续几拍的回归向量 $\vec x[n],\vec x[n-1],\ldots$ 夹角很小，单步 NLMS 在两条近似平行的超平面之间来回“之字形”折返，垂直于主特征方向的弱分量推进很慢。

**仿射投影算法（Affine Projection Algorithm，APA）**（[Ozeki & Umeda, 1984](https://doi.org/10.1002/ecja.4400670503)；正则化形式见 [Rey et al., EUSIPCO 2004](https://www.eurasip.org/Proceedings/Eusipco/Eusipco2004/defevent/papers/cr1033.pdf)）在每次更新中联立最近 $K_n$ 个观测方程（$K_n\le K$，启动初期只取已到达的真实采样数），一次性求出与这 $K_n$ 个局部方向同时相容的最小范数权重增量。

把这一过程落成三句几何画面：每一拍观测方程都在权重空间里切出一张平坦的**仿射超平面**（二维里就是一条不一定要过原点的直线）；面对几乎平行的相邻直线，每拍只看一条的 NLMS 就像窄道里反复碰壁的乒乓球，来回弹跳却前进极慢；APA 一次同时拉出最近 $K$ 条直线，一脚直接踩上它们的公共交线，绕开“之字形”弯路。

沿用当前样本在前的约定，记第 $i$ 拍回归列向量为 $\vec x_i=[x[i],x[i-1],\ldots,x[i-L+1]]^\top\in\mathbb{R}^L$，窗口最早观测时刻为 $i_{\mathrm{min}}=n-K_n+1$。把当前到过去的 $K_n$ 个回归列拼成 $L\times K_n$ 数据矩阵 $\mathbf U_n$，麦克风采样排成 $\vec d_n$，并用本次更新前的**同一套旧权重** $\vec w_{n-1}$ 计算整窗误差向量 $\vec e_n^-$ 与 $K_n\times K_n$ 格拉姆（Gram）内积矩阵 $\mathbf G_n$：

$$\begin{gathered}
\mathbf U_n=[\vec x_n,\ldots,\vec x_{i_{\mathrm{min}}}],\\
\vec d_n=[d[n],d[n-1],\ldots,d[i_{\mathrm{min}}]]^\top,\\
\vec e_n^-=\vec d_n-\mathbf U_n^\top\vec w_{n-1},\\
\mathbf G_n=\mathbf U_n^\top\mathbf U_n.
\end{gathered}\tag{6-18}$$

这里有一处容易写错的实现细节：式(6-18)第 3 行里的 $\vec e_n^-$ 只有第 $0$ 个分量 $d[n]-\vec x_n^\top\vec w_{n-1}$ 是当前因果先验残差，其余 $K_n-1$ 个历史分量都必须拿**当前最新旧权重 $\vec w_{n-1}$** 重新计算，不能直接拿过去几拍输出过的旧残差拼进窗口（手算对比见练习 [E06-22](#e06-22)）。

**先推导无正则完全投影（最小范数约束解）。** 当 $K_n\le L$ 且 $\mathbf U_n$ 满列秩时，满足全部 $K_n$ 个窗口观测 $\mathbf U_n^\top(\vec w_{n-1}+\Delta\vec w)=\vec d_n$（即 $\mathbf U_n^\top\Delta\vec w=\vec e_n^-$）的增量 $\Delta\vec w$ 构成维数为 $L-K_n$ 的仿射集合：$K_n<L$ 时有无穷多个，$K_n=L$ 时解唯一。APA 选择对旧权重改动最小的那一个：

$$\begin{aligned}
\min_{\Delta\vec w}\quad&\frac{1}{2}\|\Delta\vec w\|_2^2,\\
\text{满足}\quad&\mathbf U_n^\top\Delta\vec w=\vec e_n^-.
\end{aligned}\tag{6-19}$$

引入拉格朗日乘子向量 $\vec\alpha\in\mathbb{R}^{K_n}$，构造拉格朗日函数：

$$\mathcal L(\Delta\vec w,\vec\alpha)
=\frac{1}{2}\|\Delta\vec w\|_2^2
-\vec\alpha^\top(\mathbf U_n^\top\Delta\vec w-\vec e_n^-).$$

对 $\Delta\vec w$ 求梯度并令其为零，有 $\Delta\vec w-\mathbf U_n\vec\alpha=\vec 0$，因此 $\Delta\vec w=\mathbf U_n\vec\alpha$。几何上，最小范数增量必然落在 $K_n$ 个回归列张成的子空间内。

将 $\Delta\vec w=\mathbf U_n\vec\alpha$ 代回约束 $\mathbf U_n^\top(\mathbf U_n\vec\alpha)=\vec e_n^-$：因 $\mathbf U_n$ 满列秩，$\mathbf G_n=\mathbf U_n^\top\mathbf U_n$ 正定可逆，解出 $\vec\alpha=\mathbf G_n^{-1}\vec e_n^-$，从而得到精确投影增量 $\Delta\vec w=\mathbf U_n\mathbf G_n^{-1}\vec e_n^-$。

**再推导对角加载正则化与核恒等式降维。** 真实有色语音的相邻回归列高度近似共线，$\mathbf G_n$ 接近奇异，直接求逆会剧烈放大观测底噪或近端干扰。引入与 $\mathbf G_n$ 同量纲（信号幅度平方）的正则常数 $\delta>0$ 与无量纲步长 $\mu$，将硬约束松弛为无约束岭回归目标：

$$\begin{gathered}
\begin{aligned}
J_\delta(\Delta\vec w)
&=\|\mathbf U_n^\top\Delta\vec w-\vec e_n^-\|_2^2\\
&\quad+\delta\|\Delta\vec w\|_2^2,
\end{aligned}\\
\Delta\vec w_\delta
=\arg\min_{\Delta\vec w}J_\delta(\Delta\vec w),\\
(\mathbf G_n+\delta\mathbf I_{K_n})\vec\alpha_{\delta,n}
=\vec e_n^-,\\
\vec w_n=\vec w_{n-1}+\mu\mathbf U_n\vec\alpha_{\delta,n}.
\end{gathered}\tag{6-20}$$

对第一行目标 $J_\delta(\Delta\vec w)$ 求梯度并令为零：

$$\begin{aligned}
\nabla_{\Delta\vec w}J_\delta
&=2\mathbf U_n(\mathbf U_n^\top\Delta\vec w_\delta-\vec e_n^-)
  +2\delta\Delta\vec w_\delta=\vec 0,\\
(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)
  \Delta\vec w_\delta&=\mathbf U_n\vec e_n^-.
\end{aligned}$$

左边是 $L\times L$ 的大矩阵（如 $1024\times 1024$）。之所以能把它压缩成 $K_n\times K_n$ 小方程，几何直觉在于最优增量 $\Delta\vec w_\delta$ 必然落在最近 $K_n$ 个输入列张成的 $K_n$ 维子平面内，只需在这张小平面里确定 $K_n$ 个坐标系数。利用矩阵乘法结合律即可导出**核推入恒等式（push-through identity）**：

$$\begin{aligned}
(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)\mathbf U_n
&=\mathbf U_n(\mathbf U_n^\top\mathbf U_n)+\delta\mathbf U_n\\
&=\mathbf U_n(\mathbf G_n+\delta\mathbf I_{K_n}).
\end{aligned}$$

因 $\delta>0$，对称半正定阵加上正对角阵严格正定，左右两边的 $L\times L$ 阵与 $K_n\times K_n$ 阵都严格可逆。将上式左乘 $(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)^{-1}$、右乘 $(\mathbf G_n+\delta\mathbf I_{K_n})^{-1}$，移项得到：

$$(\mathbf U_n\mathbf U_n^\top+\delta\mathbf I_L)^{-1}\mathbf U_n
=\mathbf U_n(\mathbf G_n+\delta\mathbf I_{K_n})^{-1}.$$

两边同时右乘 $\vec e_n^-$，左边恰为 $\Delta\vec w_\delta$，右边恰为 $\mathbf U_n\vec\alpha_{\delta,n}$。借此恒等式，每拍求解复杂度从 $O(L^3)$ 降至 $O(LK_n^2+K_n^3)$。检验退化极限：当 $K_n=1$ 时，$\mathbf G_n=\|\vec x_n\|_2^2$ 为标量，式(6-20)严格退化为 $\varepsilon=\delta$ 的时域 NLMS。

把更新后的 $\vec w_n$ 代回同一窗口计算后验误差向量 $\vec e_n^+=\vec d_n-\mathbf U_n^\top\vec w_n$：

$$\begin{aligned}
\vec e_n^+&=\vec e_n^--\mu\mathbf G_n\vec\alpha_{\delta,n}\\
&=\bigl[\mathbf I_{K_n}-\mu\mathbf G_n
  (\mathbf G_n+\delta\mathbf I_{K_n})^{-1}\bigr]\vec e_n^-.
\end{aligned}\tag{6-21}$$

设对称半正定阵 $\mathbf G_n$ 的特征值为 $\lambda_i\ge 0$，则沿第 $i$ 个特征向量的误差缩放倍率为 $1-\mu\lambda_i/(\lambda_i+\delta)$：当 $\lambda_i>0$、$\delta>0$ 且 $0<\mu<2$ 时倍率绝对值小于 $1$；而若回归列线性相关导致某个 $\lambda_i=0$，该方向倍率为 $1$，说明正则化 $\delta>0$ 只保证数值可解，并不会替秩亏数据补出新信息（见练习 [E06-23](#e06-23)）。

高阶 APA（$K>1$）还存在双讲窗口记忆效应：双讲冻结期间虽跳过权重更新，但含近端语音的麦克风采样若继续写入长度 $K$ 的观测滑窗，恢复瞬间残留的几拍双讲观测仍会通过 $\vec e_n^-$ 拉偏权重。因此双讲恢复时应清空历史投影观测窗（保留权重与 FIR 参考历史），或逐拍门控观测对。

![图52 仿射投影的观测约束与正则更新](../figures/fig52_affine_projection_geometry.png)

结合图52（对应练习 [E06-21](#e06-21) 的两抽头无噪非共线算例），可以在二维权重平面 $(w_0,w_1)$ 上直观看到三种更新的轨迹差异：

- 两条约束直线分别是当前观测超平面 $2w_0+w_1=5/4$ 与上一拍观测超平面 $w_0=1/2$，唯一交点为真实路径 $\vec h^\star=(0.50,0.25)$；
- 从非共线起点 $\vec w^{(0)}=(0.00,0.45)$ 出发，$1$ 步无正则 NLMS（$K=1,\delta=0,\mu=1$）只沿垂直于当前直线的法向作正交投影（图中直角标记处），落在 $(0.32,0.61)$，距真值仍留有残余欧氏距离 $\sqrt{0.18^2+0.36^2}=\frac{9\sqrt{5}}{50}\approx 0.4025$；
- $1$ 步无正则 APA（$K=2,\delta=0,\mu=1$）联立两条直线，一步直达交点 $\vec h^\star=(0.50,0.25)$；加入正则阻尼（$K=2,\delta=1,\mu=1$）后落在 $(0.325,0.525)$（图例四舍五入标作 $(0.33,0.53)$），距真值残余距离为 $\sqrt{0.175^2+0.275^2}=\frac{\sqrt{170}}{40}\approx 0.3260$，以略微放缓单步推进换取含噪时的抗放大能力。

**为什么 $K=2$ 的 APA 能给有色语音预白化，又为何会按 $1/(1-\rho^2)$ 放大噪声？**

相邻两拍有色语音 $\vec x_n$ 与 $\vec x_{n-1}$ 夹角很小，能量几乎都堆在旧方向上。借用格拉姆—施密特（Gram–Schmidt）正交化思想，从 $\vec x_n$ 中减去它在 $\vec x_{n-1}$ 方向上的投影，就得到严格正交于 $\vec x_{n-1}$ 的剩余新息方向 $\vec\phi_n$。

考虑一阶自回归过程 AR(1) 模型 $x[n]=\rho x[n-1]+u_{\mathrm{in}}[n]$，其中 $|\rho|<1$，白噪声激励方差满足 $\sigma_{\mathrm{in}}^2=(1-\rho^2)\sigma_x^2$。在此模型下，$K=2$ 的 APA 相当于先剔除与旧方向重复的成分，再沿垂直新息方向 $\vec\phi_n$ 推进；这虽然抹平了有色频谱斜坡，却也把分母能量压缩到原来的 $1-\rho^2$ 倍，使观测噪声被同比例放大。

下面考察无正则两列窗口 $\mathbf U_n=[\vec x_n,\vec x_{n-1}]$，定义经验投影系数 $\hat\rho_n\triangleq(\vec x_n^\top\vec x_{n-1})/\|\vec x_{n-1}\|_2^2$ 与正交化新方向 $\vec\phi_n\triangleq\vec x_n-\hat\rho_n\vec x_{n-1}$（满足 $\vec\phi_n^\top\vec x_{n-1}=0$）。

据此将两列矩阵改写为 $\mathbf U_n=[\vec\phi_n,\vec x_{n-1}]\mathbf T_n$，其中下三角变换阵 $\mathbf T_n=\begin{bmatrix}1&0\\\hat\rho_n&1\end{bmatrix}$，其逆为 $\mathbf T_n^{-1}=\begin{bmatrix}1&0\\-\hat\rho_n&1\end{bmatrix}$。

因为 $\vec\phi_n\perp\vec x_{n-1}$，Gram 矩阵对角化为 $\mathbf G_n=\mathbf T_n^\top\operatorname{diag}(\|\vec\phi_n\|_2^2,\|\vec x_{n-1}\|_2^2)\mathbf T_n$，取逆得：

$$\begin{aligned}
\mathbf G_n^{-1}
&=\mathbf T_n^{-1}\operatorname{diag}\!\bigl(\|\vec\phi_n\|_2^{-2},\,\|\vec x_{n-1}\|_2^{-2}\bigr)(\mathbf T_n^\top)^{-1},\\
(\mathbf T_n^\top)^{-1}
&=(\mathbf T_n^{-1})^\top=\begin{bmatrix}1&-\hat\rho_n\\0&1\end{bmatrix}.
\end{aligned}$$

将其代回 $\Delta\vec w_n=\mu\mathbf U_n\mathbf G_n^{-1}\vec e_n^-$（记 $\vec e_n^-=[e_0^-,e_1^-]^\top$），约去 $\mathbf T_n\mathbf T_n^{-1}=\mathbf I_2$ 并算出 $(\mathbf T_n^\top)^{-1}\vec e_n^-=[e_0^--\hat\rho_n e_1^-,\;e_1^-]^\top$：

$$\begin{aligned}
\Delta\vec w_n
&=\mu[\vec\phi_n,\vec x_{n-1}]
  \begin{bmatrix}
  \|\vec\phi_n\|_2^{-2}&0\\
  0&\|\vec x_{n-1}\|_2^{-2}
  \end{bmatrix}
  (\mathbf T_n^\top)^{-1}\vec e_n^-\\
&=\mu\frac{e_0^--\hat\rho_n e_1^-}{\|\vec\phi_n\|_2^2}\,\vec\phi_n
  +\mu\frac{e_1^-}{\|\vec x_{n-1}\|_2^2}\,\vec x_{n-1}.
\end{aligned}$$

逐项代读：在长滤波器（$L\gg 1$）与 AR(1) 激励下，$\hat\rho_n\approx\rho$，于是正交方向 $\vec\phi_n\approx\vec x_n-\rho\vec x_{n-1}=\vec u_{\mathrm{in},n}$ 恰好充当一阶预白化滤波器 $(1-\rho z^{-1})$，把有色输入拉成近似白噪声从而大幅加快收敛；与此同时，它的能量骤缩为 $\|\vec\phi_n\|_2^2=\|\vec x_n\|_2^2-\hat\rho_n^2\|\vec x_{n-1}\|_2^2\approx(1-\rho^2)L\sigma_x^2$。

再核对收敛到真值 $\vec w_{n-1}\approx\vec h$ 附近、由独立白观测噪声 $v[n]$（方差 $\sigma_v^2$）注入权重的单步均方扰动。对比单列 NLMS（$K=1$）与两列 APA（$K=2$）：

$$\begin{aligned}
\mathbb{E}\!\left[\|\Delta\vec w_n^{(1)}\|_2^2\;\middle|\;\mathbf U_n\right]
&=\frac{\mu^2\sigma_v^2}{\|\vec x_n\|_2^2}
  \approx\frac{\mu^2\sigma_v^2}{L\sigma_x^2},\\
\mathbb{E}\!\left[\|\Delta\vec w_{\perp}^{(2)}\|_2^2\;\middle|\;\mathbf U_n\right]
&=\frac{\mu^2\sigma_v^2}{\|\vec\phi_n\|_2^2}
  \approx\frac{1}{1-\rho^2}\cdot\frac{\mu^2\sigma_v^2}{L\sigma_x^2},\\
\mathbb{E}\!\left[\|\Delta\vec w_n^{(2)}\|_2^2\;\middle|\;\mathbf U_n\right]
&=\mu^2\sigma_v^2\operatorname{tr}(\mathbf G_n^{-1})
  \approx\frac{2}{1-\rho^2}\cdot\frac{\mu^2\sigma_v^2}{L\sigma_x^2}.
\end{aligned}$$

其中第二行对应上一拍已将历史残差压零（$e_1^-=0$）时沿正交方向 $\vec\phi_n$ 的单点噪声注入，直接比 NLMS 放大了 $\frac{1}{1-\rho^2}$ 倍；第三行则计入两拍独立白噪声 $\vec e_n^-=[v[n],v[n-1]]^\top$，由 $\operatorname{tr}(\mathbf G_n^{-1})=\frac{\|\vec x_n\|_2^2+\|\vec x_{n-1}\|_2^2}{\|\vec x_n\|_2^2\|\vec x_{n-1}\|_2^2-(\vec x_n^\top\vec x_{n-1})^2}$ 得出同源的 $\frac{2}{1-\rho^2}$ 放大系数。

代入下方图53与练习 [E06-25](#e06-25) 采用的强有色系数 $\rho=0.98$ 可以看清这一放大效应：算得 $1-\rho^2=1-0.9604=0.0396$，仅沿正交新息方向的噪声方差放大倍率就高达 $1/0.0396\approx 25.25$（约 $+14.0\ \mathrm{dB}$），两拍噪声总注入更达约 $50.5$ 倍。失效边界在于：在含底噪或双讲的真实终端中，若把投影阶数 $K$ 从 $1$ 提到 $2$ 或 $4$ 却不相应调小步长 $\mu$ 或抬高正则 $\delta$，稳态失调地板反而会劣于 NLMS。

图53直接用强有色参考下 $K=1,2,4$ 的学习曲线与冻结留出代价验证了这一正反两面（完整参数与音频试听见练习 [E06-25](#e06-25)）：

![图53 同源仿射投影学习与含噪留出代价](../figures/fig53_affine_projection_learning.png)

- **图53(a)**：无观测噪声时，强有色一阶自回归参考下 $K=2,4$ 的 APA 凭借局部去相关迅速下探至机器精度，远快于单列 NLMS（$K=1$）；
- **图53(b)**：加入标准差 $\sigma=0.003$ 的独立观测噪声后，固定相同 $(\mu=0.2,\delta=0.001)$ 时，高阶 APA 虽在初期下降很快，但对病态小矩阵 $(\mathbf G_n+\delta\mathbf I)^{-1}$ 求逆放大了差模方向上的噪声，稳态失调地板反而高于 $K=1$；
- **图53(c)**：在 $1.5\ \mathrm{s}$ 后冻结权重的 $8000$ 点留出窗上，干净回声预测误差与总先验残差均随 $K$ 增大而抬升。这一对照表明：工程中使用高阶 APA 时须同步减小稳态步长或增大对角加载 $\delta$，不能直接沿用 $K=1$ 的步长配置。

<a name="sec-6-6-4"></a>

#### 6.6.4 RLS：用参考相关矩阵改变更新方向 [★★ 进阶选读]

NLMS 只看最近 $1$ 拍，APA 只看最近 $K$ 拍短窗，而**递归最小二乘（Recursive Least Squares，RLS）**把从 $i=0$ 到当前时刻 $n$ 的全部历史观测按遗忘因子 $0<\lambda\le 1$ 作指数加权，每拍精确求解整段加权历史的最小二乘解。它等价于用历史样本相关矩阵的逆对梯度做完全白化，摆脱了输入谱条件数对收敛方向的束缚。

限于实数、已对齐单参考长度 $L$ 的因果 FIR 模型，为保证启动初期正规方程严格正定可逆，在加权残差平方和外显式加上对初始先验权重 $\vec w_{-1}$ 的二次惩罚项（$\delta>0$，与 [MathWorks `dsp.RLSFilter`](https://www.mathworks.com/help/dsp/ref/dsp.rlsfilter-system-object.html) 的初始逆协方差约定一致）：

$$\begin{aligned}
J_n(\vec w)={}&\sum_{i=0}^{n}\lambda^{n-i}
  (d[i]-\vec w^\top\vec x_i)^2\\
&+\lambda^{n+1}\delta\|\vec w-\vec w_{-1}\|_2^2.
\end{aligned}\tag{6-22}$$

为什么先验惩罚项的遗忘幂次是 $\lambda^{n+1}$？可以把初始猜测 $\vec w_{-1}$ 看作开机前第 $i=-1$ 拍注入的一条虚拟先验观测：到了第 $n$ 拍，它恰好比当下早了 $n-(-1)=n+1$ 拍，于是与真实观测 $\lambda^{n-i}$ 按同一衰减规律乘上 $\lambda^{n+1}$，使后续每拍递推都保持统一格式。

对式(6-22)关于 $\vec w$ 求梯度并令 $\nabla_{\vec w}J_n(\vec w_n)=\vec 0$，整理出正规方程 $\mathbf R_n\vec w_n=\vec p_n$。将指数加权和拆为上一拍乘 $\lambda$ 再加上第 $n$ 拍的新观测项，样本相关矩阵 $\mathbf R_n\in\mathbb{R}^{L\times L}$ 与互相关向量 $\vec p_n\in\mathbb{R}^L$ 满足秩 1 递推：

$$\begin{aligned}
\mathbf R_{-1}&=\delta\mathbf I_L,\\
\vec p_{-1}&=\delta\vec w_{-1},\\
\mathbf R_n&=\lambda\mathbf R_{n-1}+\vec x_n\vec x_n^\top,\\
\vec p_n&=\lambda\vec p_{n-1}+\vec x_n d[n],\\
\mathbf P_n&=\mathbf R_n^{-1},\\
\vec w_n&=\mathbf P_n\vec p_n.
\end{aligned}\tag{6-23}$$

若每拍对 $\mathbf R_n$ 直接求逆需 $O(L^3)$ 次运算。由于式(6-23)第 3 行是在可逆矩阵 $\mathbf A=\lambda\mathbf R_{n-1}$（其逆为 $\mathbf A^{-1}=\lambda^{-1}\mathbf P_{n-1}$）上叠加秩 1 外积 $\vec x_n\vec x_n^\top$，可以直接应用[第 0 章 §0.3](00_math-foundations.md#sec-0-3) 与[附录 A](16_appendix-symbols-math.md) 的 **Woodbury（Sherman–Morrison）矩阵求逆引理**：

$$(\mathbf A+\vec u\vec v^\top)^{-1}
=\mathbf A^{-1}
-\frac{\mathbf A^{-1}\vec u\vec v^\top\mathbf A^{-1}}
      {1+\vec v^\top\mathbf A^{-1}\vec u}.$$

令 $\vec u=\vec v=\vec x_n$，记中间向量 $\vec q_n=\mathbf P_{n-1}\vec x_n$；由于 $\mathbf P_{n-1}$ 对称，有 $\vec x_n^\top\mathbf P_{n-1}=\vec q_n^\top$。逐步化简 $\mathbf P_n=\mathbf R_n^{-1}$：

$$\begin{aligned}
\mathbf P_n
&=(\lambda\mathbf R_{n-1}+\vec x_n\vec x_n^\top)^{-1}\\
&=\lambda^{-1}\mathbf P_{n-1}
  -\frac{\lambda^{-2}\vec q_n\vec q_n^\top}
        {1+\lambda^{-1}\vec x_n^\top\vec q_n}\\
&=\lambda^{-1}\left(\mathbf P_{n-1}
  -\frac{\vec q_n\vec q_n^\top}
        {\lambda+\vec x_n^\top\vec q_n}\right)\\
&=\lambda^{-1}(\mathbf P_{n-1}-\vec K_n\vec q_n^\top),
\end{aligned}$$

其中第三行把分式分子分母同乘 $\lambda$ 消去繁分数，第四行定义了 $L\times 1$ 增益向量 $\vec K_n=\vec q_n/(\lambda+\vec x_n^\top\vec q_n)$。右乘 $\vec x_n$ 并通分消去分子里的 $\vec x_n^\top\vec q_n$，可逐步验证恒等式 $\mathbf P_n\vec x_n=\vec K_n$：

$$\begin{aligned}
\mathbf P_n\vec x_n
&=\lambda^{-1}\left[\vec q_n
  -\vec q_n\frac{\vec x_n^\top\vec q_n}
                {\lambda+\vec x_n^\top\vec q_n}\right]
 =\lambda^{-1}\vec q_n\frac{(\lambda+\vec x_n^\top\vec q_n)-\vec x_n^\top\vec q_n}
                           {\lambda+\vec x_n^\top\vec q_n}\\
&=\lambda^{-1}\vec q_n\frac{\lambda}{\lambda+\vec x_n^\top\vec q_n}
 =\frac{\vec q_n}{\lambda+\vec x_n^\top\vec q_n}
 =\vec K_n.
\end{aligned}$$

将 $\mathbf P_n\vec x_n=\vec K_n$ 与 $\vec p_n=\lambda\vec p_{n-1}+\vec x_n d[n]$ 代入 $\vec w_n=\mathbf P_n\vec p_n$，逐步展开便可导出权重递推：

$$\begin{aligned}
\vec w_n
&=\mathbf P_n(\lambda\vec p_{n-1}+\vec x_n d[n])\\
&=(\mathbf P_{n-1}-\vec K_n\vec q_n^\top)\vec p_{n-1}
  +\vec K_n d[n]\\
&=\vec w_{n-1}
  -\vec K_n\vec x_n^\top(\mathbf P_{n-1}\vec p_{n-1})
  +\vec K_n d[n]\\
&=\vec w_{n-1}+\vec K_n(d[n]-\vec w_{n-1}^\top\vec x_n).
\end{aligned}$$

把整套因果计算顺序汇总，就得到每样本计算量与存储量均为 $O(L^2)$ 的标准 RLS 递推方程（教学代码见[标准 RLS 核心实现](../codes/chapters/ch06/core/aec_rls.py)；复数频域推广须先统一共轭内积约定）：

$$\begin{aligned}
\vec q_n&=\mathbf P_{n-1}\vec x_n,\\
\vec K_n&=\frac{\vec q_n}{\lambda+\vec x_n^\top\vec q_n},\\
\hat y_n^-&=\vec w_{n-1}^\top\vec x_n,\\
e_n^-&=d[n]-\hat y_n^-,\\
\vec w_n&=\vec w_{n-1}+\vec K_n e_n^-,\\
\mathbf P_n&=\lambda^{-1}(\mathbf P_{n-1}-\vec K_n\vec q_n^\top).
\end{aligned}\tag{6-24}$$

**两抽头锚点手算（递推路线与批量正规方程双路互验）。** 取 $L=2$、遗忘因子 $\lambda=1/2$、初始正则 $\delta=1$、零初值 $\vec w_{-1}=\vec 0$（故 $\mathbf P_{-1}=\mathbf I_2$）。依次送入两拍观测：$n=0$ 时 $\vec x_0=[1,0]^\top,d[0]=1$；$n=1$ 时 $\vec x_1=[1,1]^\top,d[1]=2$（对应参考采样 $x[-1]=0,x[0]=1,x[1]=1$）：

1. **第 $n=0$ 步递推**：$\vec q_0=\mathbf I_2[1,0]^\top=[1,0]^\top$，分母 $1/2+1=3/2$，增益 $\vec K_0=[2/3,0]^\top$；先验预测 $\hat y_0^-=0$、残差 $e_0^-=1$，故 $\vec w_0=[2/3,0]^\top$，逆相关阵由 $2\operatorname{diag}(1-2/3,1)$ 更新为 $\mathbf P_0=\operatorname{diag}(2/3,2)$。第二个对角元从 $1$ 膨胀到了 $2$——这是因为第 $0$ 拍参考没有激励第 $1$ 号抽头，而旧先验约束被遗忘因子 $\lambda=1/2$ 削弱了一半，不确定度随之翻倍。
2. **第 $n=1$ 步递推**：$\vec q_1=\mathbf P_0[1,1]^\top=[2/3,2]^\top$，分母 $1/2+(2/3+2)=19/6$，增益 $\vec K_1=[2/3,2]^\top/(19/6)=[4/19,12/19]^\top$，于是外积 $\vec K_1\vec q_1^\top=\frac{1}{57}\begin{bmatrix}8&24\\24&72\end{bmatrix}$；先验预测 $\hat y_1^-=2/3$、先验残差 $e_1^-=2-2/3=4/3$，更新权重与逆相关阵为：

    $$\begin{aligned}
    \vec w_1
    &=\begin{bmatrix}2/3\\0\end{bmatrix}
      +\frac{4}{3}\begin{bmatrix}4/19\\12/19\end{bmatrix}
    =\begin{bmatrix}18/19\\16/19\end{bmatrix},\\
    \mathbf P_1
    &=2\left(\operatorname{diag}(2/3,2)
      -\frac{1}{57}\begin{bmatrix}8&24\\24&72\end{bmatrix}\right)
    =\frac{1}{19}\begin{bmatrix}20&-16\\-16&28\end{bmatrix}.
    \end{aligned}$$

3. **独立批量正规方程复核**：回到式(6-23)直接按遗忘因子累加两拍历史与先验项，$\vec p_1=\frac{1}{2}[1,0]^\top+[2,2]^\top=[5/2,2]^\top$，且

    $$\begin{aligned}
    \mathbf R_1
    &=\frac{1}{4}\mathbf I_2
      +\frac{1}{2}\begin{bmatrix}1&0\\0&0\end{bmatrix}
      +\begin{bmatrix}1&1\\1&1\end{bmatrix}
    =\begin{bmatrix}7/4&1\\1&5/4\end{bmatrix},\\
    \mathbf R_1^{-1}
    &=\frac{16}{19}\begin{bmatrix}5/4&-1\\-1&7/4\end{bmatrix}
    =\frac{1}{19}\begin{bmatrix}20&-16\\-16&28\end{bmatrix}
    =\mathbf P_1,
    \end{aligned}$$

    其中行列式 $\det\mathbf R_1=\frac{35}{16}-1=\frac{19}{16}$，解出 $\mathbf R_1^{-1}\vec p_1=[18/19,16/19]^\top=\vec w_1$，两条路线精确吻合（见[两抽头 RLS 验证脚本](../codes/chapters/ch06/aec_rls_demo.py)）。

#### RLS 的遗忘、双讲与工程边界 [★★ 进阶选读]

为了量化遗忘因子 $\lambda$ 的时间跨度，考察已接纳的最近 $J$ 次更新，由新到旧第 $j$ 个样本的权重为 $a_j=\lambda^j$（$j=0,\ldots,J-1$）。定义权重总和 $A_J$ 与基于平方和集中度的有效记忆样本数 $N_{\mathrm{eff},J}$（时间尺度说明见 [MathWorks 在线递归估计文档](https://www.mathworks.com/help/ident/ref/recursiveleastsquaresestimator.html)）：

$$\begin{aligned}
A_J&=\sum_{j=0}^{J-1}a_j,\\
N_{\mathrm{eff},J}&=\frac{A_J^2}{\sum_{j=0}^{J-1}a_j^2},\\
A_\infty&=\frac{1}{1-\lambda},\\
N_{\mathrm{eff},\infty}&=\frac{1+\lambda}{1-\lambda}.
\end{aligned}\tag{6-25}$$

当 $0<\lambda<1$ 且持续更新无穷多步时，等比级数求和给出后两行闭式极限：例如 $\lambda=0.99$ 时，$A_\infty=100$、$N_{\mathrm{eff},\infty}=199$；换算成物理秒数时必须乘上实际更新间隔（具体换算对比见练习 [E06-09](#e06-09)）。用最简单的等权情形即可校验 $N_{\mathrm{eff},J}=A_J^2/\sum a_j^2$ 的物理直觉：若 $M$ 个样本平分相同权重 $a_j=c>0$，则 $A_M=Mc$、$\sum a_j^2=Mc^2$，比值恰好还原出精确样本数 $(Mc)^2/(Mc^2)=M$；当 $\lambda=1$ 无遗忘时，有限步下同样有 $A_J=N_{\mathrm{eff},J}=J$。

直接把标准全矩阵 RLS 搬进真实回声消除会遇到四道硬门槛：

- **双讲脆弱性**：近端语音 $s[n]$ 进入 $e_n^-$ 后会被 $\vec K_n$ 高效拟合进路径，必须搭配严密的双讲冻结；
- **静音协方差爆炸（windup）**：当远端静音 $\vec x_n=\vec 0$ 时，虽然 $\vec K_n=\vec 0$ 不改权重，但 $\mathbf P_n=\lambda^{-1}\mathbf P_{n-1}$ 每拍都被除以 $\lambda<1$ 呈指数膨胀，一旦重新出声就会产生剧烈超调，因此静音期必须暂停遗忘或给 $\mathbf P_n$ 设上界；
- **有限精度失正定**：式(6-24)最后一行是两个半正定矩阵相减，长时浮点舍入可能破坏对称性或产生负特征值（工程稳健变体需改用平方根 QR / Householder 分解递推）；
- **平方级内存与算力墙**：若 $L=4096$，单是一个双精度矩阵 $\mathbf P_n$ 就占 $4096^2\times 8=128\ \mathrm{MiB}$ 内存且每拍需上千万次乘加，因此全矩阵 RLS 仅适合短阶模块或离线对照，长路径高阶统计跟踪需转向下一小节的频域卡尔曼结构。

<a name="sec-6-6-5"></a>

#### 6.6.5 卡尔曼滤波与 PBFDKF：同时描述路径变化与观测不确定度 [★★ 进阶选读]

前面的 NLMS、APA 和 RLS 都缺少一个区分“路径自己变了”与“近端有人说话了”的内生旋钮：步长或遗忘因子一旦调大以跟踪路径突变，双讲时就会被近端语音带偏；一旦调小以抵抗双讲，路径变化时又跟不上。

**频域卡尔曼滤波（Frequency-Domain Kalman Filter，FDKF）**（[Enzner & Vary, *Signal Processing*, 2006](https://doi.org/10.1016/j.sigpro.2005.09.013)；[作者状态空间 FDAF 综述](https://homepages.ruhr-uni-bochum.de/gerald.enzner/StateSpaceFDAF.html)）把未知回声抽头建模为随机状态过程，用两套独立二阶统计量把“路径自身漂移不确定度”与“麦克风观测干扰不确定度”彻底解耦。

可以把频域卡尔曼滤波器想象成给每个频点装了**两块“怀疑度仪表盘”**：一块叫路径不确定度 $P_m^-$，指针越高代表“越不信任旧权重，怀疑房间路径变了”；另一块叫观测干扰方差 $\Psi_m$，指针越高代表“越不信任当前麦克风，怀疑本地人正在开口”。卡尔曼增益就像由两块表比值自动控制的连续油门：双讲时 $\Psi_m$ 指针骤升，油门瞬间收紧完成软双讲冻结；路径突变时 $P_m^-$ 抬高，油门随即加大快速重收敛。

为看清这两个噪声源的分工，先写出已对齐、实数、长度 $L$ 的时域状态空间方程：记 $\vec h_n\in\mathbb{R}^L$ 为第 $n$ 拍的真实回声路径，$a$ 为状态转移阻尼因子（常取 $a\lesssim 1$ 或 $a=1$），$\Delta\vec h_n$ 为零均值过程扰动向量，$s[n]$ 与 $v[n]$ 分别为近端语音与环境底噪：

$$\begin{aligned}
\vec h_n&=a\vec h_{n-1}+\Delta\vec h_n,\\
d[n]&=\vec x_n^\top\vec h_n+s[n]+v[n].
\end{aligned}\tag{6-26}$$

第一行描述路径的漂移或突变；第二行指出麦克风观测为何不等于回声副本。过程协方差 $\mathbf Q=\operatorname{Cov}(\Delta\vec h_n)$ 与观测干扰方差 $\Psi=\operatorname{Var}(s[n]+v[n])$ 刻画两个不同的物理量，注意不要把 $\Psi$ 与 RLS 的参考自相关矩阵 $\mathbf R_n$ 混淆。

增大 $\mathbf Q$ 表示更不信任旧路径估计（如设备挪动或房门开合，需要放大步长快速重收敛）；增大 $\Psi$ 表示更不信任当前麦克风观测（如近端开口双讲，自动收紧步长保护已有路径）。真实语音存在强短时相关性、人员走动也并非平稳高斯白过程，式(6-26)是估计器用于分配二阶权重的工程工作模型（实数短 FIR 代码见[矩阵卡尔曼核心实现](../codes/chapters/ch06/core/aec_kalman_matrix.py)）。

下式是便于复算的逐频点**标量对角近似**递推：省略频点下标 $k$，记第 $m$ 块复路径估计为 $W_m$、误差方差为 $P_m\ge 0$、过程方差为 $\Phi_m\ge 0$、观测干扰方差为 $\Psi_m>0$。假定已对齐参考谱 $X_m$ 已知，过程扰动与观测干扰均零均值且彼此及与先验误差不相关；在此二阶矩条件下，$K_m$ 是仅用当前复新息 $E_m$（不含共轭 $E_m^*$）的最小均方误差复线性增益。若变量进一步服从联合圆对称复高斯分布，则同时达到条件均方最优（非圆对称广义增强滤波边界见 [Dini & Mandic, SSPD 2010](https://www.commsp.ee.ic.ac.uk/~mandic/research/WL_Complex_Stuff/Dini_Mandic_Augmented_Kalman_Filter_Analysis_SSPD_2010.pdf)）：

$$\begin{aligned}
\hat W_m^-&=aW_{m-1},\\
P_m^-&=|a|^2P_{m-1}+\Phi_m,\\
E_m&=D_m-X_m\hat W_m^-,\\
K_m&=\frac{P_m^-X_m^*}{|X_m|^2P_m^-+\Psi_m},\\
W_m&=\hat W_m^-+K_mE_m,\\
P_m&=(1-K_mX_m)P_m^-.
\end{aligned}\tag{6-27}$$

逐行细读式(6-27)的物理闭环：前两行是**时间预测步**，误差方差乘 $|a|^2$ 并叠加过程方差 $\Phi_m$ 得到先验不确定度 $P_m^-$；第 3 行算出复数新息 $E_m$，总新息方差为 $S_m=|X_m|^2P_m^-+\Psi_m$。

第 4 行卡尔曼增益 $K_m$ 可由复变 Wirtinger 求导（[第 0 章 §0.4](00_math-foundations.md#sec-0-4)）逐步导出：记先验路径误差 $\widetilde W_m^-=W_{\mathrm{true}}-\hat W_m^-$ 与总观测干扰 $U_m=S_m^{\mathrm{near}}+V_m$（零均值且不相关），把 $E_m=X_m\widetilde W_m^-+U_m$ 代入后验误差 $\widetilde W_m=(1-K_mX_m)\widetilde W_m^--K_mU_m$，对模平方取期望得到后验均方误差：

$$P_m(K_m)=|1-K_mX_m|^2P_m^-+|K_m|^2\Psi_m.$$

固定 $K_m$ 对共轭变量 $K_m^*$ 求偏导并令为零：

$$\begin{aligned}
\frac{\partial P_m}{\partial K_m^*}
&=-(1-K_mX_m)X_m^*P_m^-+K_m\Psi_m=0\\
\Longrightarrow\quad
K_m\bigl(|X_m|^2P_m^-+\Psi_m\bigr)&=P_m^-X_m^*.
\end{aligned}$$

两边同除以正实数 $S_m=|X_m|^2P_m^-+\Psi_m$，便导出式(6-27)第 4 行增益 $K_m=P_m^-X_m^*/S_m$（即 $K_m S_m=P_m^-X_m^*$）。将其代回 $P_m(K_m)$ 逐项展开：

$$\begin{aligned}
P_m(K_m)
&=P_m^--K_m X_m P_m^--K_m^* X_m^* P_m^-+|K_m|^2 S_m\\
&=P_m^--K_m X_m P_m^--K_m^*\bigl(X_m^* P_m^--K_m S_m\bigr)\\
&=(1-K_m X_m)P_m^-.
\end{aligned}$$

可见 $|K_m|^2 S_m=K_m^*(K_m S_m)$ 精确抵消的是共轭交叉项 $-K_m^* X_m^* P_m^-$，留下 $P_m^--K_m X_m P_m^-$，从而得到第 6 行。把分子分母同乘 $X_m$ 可见 $K_m X_m=|X_m|^2P_m^-/S_m\in[0,1)$，恰等于路径误差贡献方差占总新息方差的份额。

检视两个极限工况：远端单讲且底噪极小时（$\Psi_m\ll |X_m|^2P_m^-$），$K_m\approx X_m^*/|X_m|^2=1/X_m$，对应步长 $\mu\to 1$ 的频域归一化更新；双讲发生使 $\Psi_m\gg |X_m|^2P_m^-$ 时，$K_m\to 0$，更新自动软门控收缩，后验方差按比例 $(1-K_mX_m)$ 缩减。

反之，路径突变虽令先验残差骤升，但式(6-27)的 $K_m$ 表达式并不直接含 $E_m$，必须配合 $\Phi_m$ 抬升或协方差重置才能迅速拉高增益。在一阶马尔可夫转移 $W_m=aW_{m-1}+\Delta W_m$（$|a|<1$）下，由稳态方差恒等式 $\mathbb{E}[|W_m|^2]=|a|^2\mathbb{E}[|W_{m-1}|^2]+\Phi_m$ 可得 [Enzner & Vary (2006)](https://doi.org/10.1016/j.sigpro.2005.09.013) 的过程噪声估计律：

$$\hat\Phi_m(k)=(1-|a|^2)\,\mathbb{E}[|W_m(k)|^2]
\approx(1-|a|^2)\,|W_m(k)|^2,$$

工程上常取阻尼因子 $a\in[0.99,0.9999]$ 平衡慢变跟踪与稳态方差。

**为什么不能直接拿当前帧残差模平方 $|E_m|^2$ 当作观测方差 $\Psi_m$？** 记路径先验误差 $\widetilde W_m^-=W_{\mathrm{true}}-\hat W_m^-$，由于新息 $E_m=X_m\widetilde W_m^-+S_m^{\mathrm{near}}+V_m$ 的总方差是 $S_m=|X_m|^2P_m^-+\Psi_m$，它把“路径未收敛失配 $|X_m|^2P_m^-$”与“近端语音加底噪 $\Psi_m$”混在了一起。

即便在已知 $P_m^-$ 与 $X_m$ 的单帧圆对称复高斯似然 $\ln S_m+|E_m|^2/S_m$ 下对 $\Psi_m\ge 0$ 求受限极大似然估计，解也是 $\hat\Psi_m=\max(0,|E_m|^2-|X_m|^2P_m^-)$——必须先扣掉路径不确定度贡献的底项，再结合跨帧平滑、双讲相干度与路径突变判据稳健估计 $\Phi_m$ 与 $\Psi_m$。

这里顺便厘清一个常见疑问：后文练习 [E06-31](#e06-31) 中用瞬时 $|e|^2$ 替代观测方差为什么又能生效？边界就在“是否已收敛且突发强双讲”：当路径基本收敛（$|X_m|^2P_m^-$ 很小）且强双讲瞬间爆发时，$|E_m|^2$ 与扣减后的 $|E_m|^2-|X_m|^2P_m^-$ 数值几乎无差；只有在冷启动或单讲路径突变时，$|X_m|^2P_m^-$ 占大头，此时直接拿 $|E_m|^2$ 当 $\Psi_m$ 才会把路径失配误判成双讲而锁死滤波器。用两组极简数字一看便明：

- 固定 $X=1$、$P^-=1$：远端单讲设 $\Psi=0.01$ 时，$K=1/1.01\approx 0.990$，几乎全速吸收新息修正路径；双讲设 $\Psi=10$ 时，$K=1/11\approx 0.091$，增益自动压低到单讲时的约 $9.2\%$；
- 固定 $X=1$、$P^-=1$、$\Psi=1$：无论新息 $E$ 是 $0$ 还是突跳到 $10$，式(6-27)算出的 $K$ 恒为 $1/2$；只有外部检测到路径突变并将先验方差调大至 $P^-=4$ 时，增益才升至 $K=4/5=0.8$。

**完整一轮标量与复数共轭手算。** 取实数参数 $W_{m-1}=0.2$、$P_{m-1}=0.5$、$a=1$、$\Phi_m=0.1$、$X_m=2$、$D_m=1.4$、$\Psi_m=0.4$（可运行[标量卡尔曼演示脚本](../codes/chapters/ch06/aec_kalman_scalar_demo.py)逐项核对）：

1. **预测与新息**：$\hat W_m^-=0.2$，$P_m^-=0.5+0.1=0.6=3/5$；新息 $E_m=1.4-2\times 0.2=1.0$，新息方差 $S_m=2^2\times 0.6+0.4=2.8=14/5$；
2. **增益与后验状态**：

    $$\begin{aligned}
    K_m&=\frac{0.6\times 2}{2.8}
       =\frac{3}{7}\approx 0.4286,\\
    W_m&=0.2+\frac{3}{7}\times 1.0
       =\frac{22}{35}\approx 0.6286,\\
    P_m&=\left(1-\frac{6}{7}\right)\frac{3}{5}
       =\frac{3}{35}\approx 0.0857.
    \end{aligned}$$

    不提前舍入时，上例的精确分数使同一观测的后验残差降为 $1.4-2\times(22/35)=1/7\approx 0.1429$。若在双讲假设下把 $\Psi_m$ 从 $0.4$ 调高为 $4$，增益便从 $3/7$ 收缩至 $3/16$，后验权重仅微调至 $31/80$。

    另需留意两个极端边界：若误把初值不确定度设为 $P_0^-=0$ 且 $\Phi_m=0$，则对任意 $\Psi_m>0$ 都有 $K_m\equiv 0$，滤波器无法修正错误初值；在复数频点取纯虚参考 $X=\mathrm{j}$、$P^-=\Psi=1$ 时，因分子含共轭 $X^*=-\mathrm{j}$，式(6-27)给出 $K=(-\mathrm{j})/2$（保证 $K X=+1/2>0$），一旦漏写共轭就会得出符号全反的 $+\mathrm{j}/2$ 导致发散。

![图33 IPNLMS、RLS 与 Kalman 三类方法的状态与更新控制](../figures/fig33_aec_four_methods.png)

回看图33的三个子图，可以把 IPNLMS、RLS 与 Kalman 改变自适应更新的三条路线同屏对比：

- **图33(a)**：对应 §6.6.2 忽略正则项的两抽头 IPNLMS 手算（$\hat{\vec w}=[0.8,0.2]^\top$），展示 $\kappa$ 从 $-1$（等分 $[0.5,0.5]$）经 $0$（折中 $[0.65,0.35]$）到 $+1$（纯比例 $[0.8,0.2]$）时各抽头分得的更新份额 $g_l$；
- **图33(b)**：对应 §6.6.4 两抽头 RLS 手算，绘出逆相关矩阵从对角阵 $\mathbf P_0=\operatorname{diag}(2/3,2)$ 演化到含负非对角耦合项（$-16/19$）矩阵 $\mathbf P_1$ 的全过程；
- **图33(c)**：在固定标量参考 $X=1$ 下，用三根柱状图对比三组给定工况下的卡尔曼增益 $K=P^-/(P^-+\Psi)$（贝叶斯状态空间基础见[第 0 章 §0.5](00_math-foundations.md#sec-0-5)）：“基准”（$P^-=1,\Psi=1$）得 $K=0.500$，“假定双讲”（$P^-=1,\Psi=10$）收缩至 $K\approx 0.091$，“假定突变”（$P^-=4,\Psi=1$）放大至 $K=0.800$。

**从标量走向矩阵状态：对角近似丢掉了什么？为什么要用 Joseph 协方差更新式？** 在时域全矩阵模型下，设状态转移矩阵为 $\mathbf A\in\mathbb{R}^{L\times L}$、过程协方差为 $\mathbf Q$、标量观测干扰方差为 $\Psi$，记路径估计误差为 $\vec\delta_n=\vec h_n-\hat{\vec h}_n$，其误差协方差矩阵为 $\mathbf P_n=\mathbb{E}[\vec\delta_n\vec\delta_n^\top]$。注意此处的 $\mathbf P_n$ 与 RLS 中的逆相关阵 $\mathbf R_n^{-1}$ 含义不同，与式(6-27)的标量方差 $P_m$ 维度也不同。完整实数卡尔曼递推写为：

$$\begin{aligned}
\hat{\vec h}_n^-&=\mathbf A\hat{\vec h}_{n-1},\\
\mathbf P_n^-&=\mathbf A\mathbf P_{n-1}\mathbf A^\top+\mathbf Q,\\
S_n&=\vec x_n^\top\mathbf P_n^-\vec x_n+\Psi,\\
\vec K_n&=\mathbf P_n^-\vec x_n/S_n,\\
e_n^-&=d[n]-\vec x_n^\top\hat{\vec h}_n^-,\\
\hat{\vec h}_n&=\hat{\vec h}_n^-+\vec K_n e_n^-,\\
\mathbf B_n&=\mathbf I_L-\vec K_n\vec x_n^\top,\\
\mathbf P_n&=\mathbf B_n\mathbf P_n^-\mathbf B_n^\top\\
           &\quad+\vec K_n\Psi\vec K_n^\top.
\end{aligned}\tag{6-28}$$

仔细看式(6-28)最后两行的 **Joseph 稳定协方差形式**。记先验误差 $\vec\delta_n^-=\vec h_n-\hat{\vec h}_n^-$、后验误差 $\vec\delta_n=\vec h_n-\hat{\vec h}_n$ 与总观测干扰 $u_n=s[n]+v[n]$，把 $e_n^-=\vec x_n^\top\vec\delta_n^-+u_n$ 代入 $\vec\delta_n=\vec\delta_n^--\vec K_n e_n^-$，合并同类项后写作 $\vec\delta_n=\mathbf B_n\vec\delta_n^--\vec K_n u_n$。

若在同一更新前信息条件下把 $\vec K_n$ 视为固定量，且先验误差与当前干扰零均值不相关（条件协方差分别为 $\mathbf P_n^-$ 与 $\Psi$），则后验误差协方差等于两项半正定二次型之和：第一项 $\mathbf B_n\mathbf P_n^-\mathbf B_n^\top$ 是观测后剩余的路径不确定度，第二项 $\vec K_n\Psi\vec K_n^\top$ 是经由 $\vec K_n$ 注入权重的观测干扰方差。

若双讲门控或方差估计使用了当前残差，$\vec K_n$ 就与本轮误差和干扰相关，求期望时不能再把它当常数提出去。此时 Joseph 形式仍提供由半正定矩阵组成的名义协方差递推，但是否吻合真实误差协方差需另行验证。

当 $\vec K_n$ 取理论最优值 $\mathbf P_n^-\vec x_n/S_n$ 时，精确算术下展开二次型可消去交叉项，化为简写式 $(\mathbf I_L-\vec K_n\vec x_n^\top)\mathbf P_n^-$。有限精度下简写式的减法易破坏对称性或生出负特征值，而 Joseph 形式在精确算术下是两项半正定合同二次型之和，显著降低数值风险（但并非任意浮点舍入下都绝对保半正定）。

用两抽头手算（见[两抽头矩阵卡尔曼演示脚本](../codes/chapters/ch06/aec_kalman_matrix_demo.py)）看明跨抽头非对角协方差的作用：设 $\mathbf A=\mathbf I_2,\mathbf Q=\mathbf 0,\Psi=1$，初态 $\hat{\vec h}^-=\vec 0$、$\mathbf P^-=\operatorname{diag}(1,4)$，首拍输入 $\vec x=[1,1]^\top,d=3$。

代入式(6-28)算得 $S=6$、$\vec K=[1/6,2/3]^\top$、$\hat{\vec h}=[1/2,2]^\top$，Joseph 更新给出 $\mathbf P$ 的对角元为 $5/6$ 与 $4/3$、非对角元为 $-2/3$。观测 $h_0+h_1\approx 3$ 把两抽头之和绑在一起，使后验立刻生出负相关非对角元。

若下一拍输入变为差模方向 $\vec x_{\mathrm{next}}=[-1,1]^\top$，完整矩阵算出的新息方差为 $[-1,1]\mathbf P[-1,1]^\top+1=9/2=4.5$，如实反映差模方向此前未被观测约束；若砍掉非对角元作对角近似，算出的新息方差仅剩 $(5/6+4/3)+1=19/6\approx 3.167$，低估了差模不确定度。

顺便指出 **RLS 与时域矩阵 Kalman 的精确代数桥梁**：在式(6-28)中令 $\mathbf A=\mathbf I_L$、$\Psi=1$，并按 $\mathbf P_n^-=\lambda^{-1}\mathbf P_{n-1}$ 膨胀先验协方差（等价于取自适应过程噪声 $\mathbf Q_n=(\lambda^{-1}-1)\mathbf P_{n-1}$），卡尔曼增益化为：

$$\begin{aligned}
\vec K_n
&=\frac{\lambda^{-1}\mathbf P_{n-1}\vec x_n}
       {1+\lambda^{-1}\vec x_n^\top\mathbf P_{n-1}\vec x_n}
=\frac{\mathbf P_{n-1}\vec x_n}
      {\lambda+\vec x_n^\top\mathbf P_{n-1}\vec x_n},
\end{aligned}$$

分子分母同乘 $\lambda$ 后与式(6-24)的 RLS 增益完全合一。

**分区块频域卡尔曼滤波（PBFDKF）：从密集母式到实用递推的完整拆解。**

直接把时域矩阵卡尔曼搬到长混响路径需要维护 $O(L^2)$ 协方差阵，实时系统算力难以承受。把路径切成 $P$ 个频域分区后（架构见 [Kuech, Mabande & Enzner, ICASSP 2014](https://doi.org/10.1109/ICASSP.2014.6853806)），不妨把精确的 $2NP\times 2NP$ 先验协方差阵 $\mathbf P_m^-$ 想象成一张 $P\times P$ 的大棋盘，每个棋盘格本身又是一块 $2N\times 2N$ 的频点相关方阵。

全棋盘求逆需要 $O((2NP)^2)$ 存储与高维分解；PBFDKF 的工程破局正是只保留棋盘主对角线上每个分区、每个频点的标量先验方差 $P_{p,m}^-(k)$，再用重叠保存比例 $\frac{N}{2N}=\frac{1}{2}$ 折算时域截取效应，把高维矩阵求逆化为逐分区、逐频点的标量算术。

下文推导沿用 §6.2.2 的重叠保存选择阵 $\mathbf J_{\mathrm{os}}=[\mathbf 0_{N\times N}\ \mathbf I_N]$、DFT 矩阵正交恒等式 $\mathbf F^H=2N\,\mathbf F^{-1}$、频域有效区投影阵 $\mathbf C=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}$ 及帕塞瓦尔（Parseval）能量关系（[第 0 章 §0.2](00_math-foundations.md#sec-0-2)）。

先将各分区频域权重拼成总状态列向量 $\vec w_m=[\vec W_{0,m}^\top,\ldots,\vec W_{P-1,m}^\top]^\top\in\mathbb{C}^{2NP}$。

定义第 $p$ 分块观测算子 $\mathbf H_{p,m}=\mathbf J_{\mathrm{os}}\mathbf F^{-1}\operatorname{diag}(\vec X_{m-p})\in\mathbb{C}^{N\times 2N}$，拼成总观测阵 $\mathbf H_m=[\mathbf H_{0,m},\ldots,\mathbf H_{P-1,m}]\in\mathbb{C}^{N\times 2NP}$ 映射到有效时域块 $\vec d_m\in\mathbb{R}^N$。设时域干扰协方差为 $\mathbf\Psi_m\succ\mathbf 0$，密集矩阵母式（含完整后验协方差更新）写作：

$$\begin{aligned}
\hat{\vec w}_m^-&=\mathbf A\hat{\vec w}_{m-1},\\
\mathbf P_m^-&=\mathbf A\mathbf P_{m-1}\mathbf A^H+\mathbf Q,\\
\vec e_m^-&=\vec d_m-\mathbf H_m\hat{\vec w}_m^-,\\
\mathbf S_m&=\mathbf H_m\mathbf P_m^-\mathbf H_m^H+\mathbf\Psi_m,\\
\mathbf K_m&=\mathbf P_m^-\mathbf H_m^H\mathbf S_m^{-1},\\
\hat{\vec w}_m&=\hat{\vec w}_m^-+\mathbf K_m\vec e_m^-,\\
\mathbf P_m&=(\mathbf I_{2NP}-\mathbf K_m\mathbf H_m)\mathbf P_m^-.
\end{aligned}\tag{6-29}$$

逐项代读式(6-29)维度与性质：状态转移阵 $\mathbf A$ 与误差协方差 $\mathbf P_m^-,\mathbf P_m$ 均为 $2NP\times 2NP$；时域新息协方差 $\mathbf S_m$ 为 $N\times N$ 正定实对称阵；增益阵 $\mathbf K_m$ 为 $2NP\times N$；第 7 行在有限精度下亦可写为厄米 Joseph 形式 $\mathbf P_m=(\mathbf I-\mathbf K_m\mathbf H_m)\mathbf P_m^-(\mathbf I-\mathbf K_m\mathbf H_m)^H+\mathbf K_m\mathbf\Psi_m\mathbf K_m^H$。

下面按 [Enzner & Vary (2006)](https://doi.org/10.1016/j.sigpro.2005.09.013) 与 [Kuech et al. (2014)](https://doi.org/10.1109/ICASSP.2014.6853806) 的路线，令先验协方差取分块对角近似，只保留第 $p$ 分区、第 $k$ 频点的标量先验方差 $P_{p,m}^-(k)=|a|^2 P_{p,m-1}(k)+\Phi_{p,m}(k)$，并将有效残差左补零变到频域 $\vec E_m^-=\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m^-$，分四步完成化简：

1. **投影阵 $\mathbf C$ 的幂等性与伴随观测算子**：复用 $\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top=\mathbf I_N$、$(\mathbf F^{-1})^H=\frac{1}{2N}\mathbf F$ 与 $\mathbf F^H=2N\,\mathbf F^{-1}$，验证频域有效区投影阵 $\mathbf C=\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}$ 满足幂等与厄米对称，且主对角元恒为 $C_{kk}=\frac{1}{2N}\sum_{r=N}^{2N-1}1=\frac{N}{2N}$；在一般帧移 $R_{\mathrm{hop}}$、点长 $M_{\mathrm{DFT}}$ 配置下，该比例为 $R_{\mathrm{hop}}/M_{\mathrm{DFT}}$：

    $$\begin{aligned}
    \mathbf C^2&=\mathbf F\mathbf J_{\mathrm{os}}^\top
      (\mathbf J_{\mathrm{os}}\mathbf J_{\mathrm{os}}^\top)
      \mathbf J_{\mathrm{os}}\mathbf F^{-1}=\mathbf C=\mathbf C^H,\\
    \mathbf H_{p,m}^H&=\operatorname{diag}(\vec X_{m-p}^*)\,
      (\mathbf F^{-1})^H\mathbf J_{\mathrm{os}}^\top\\
      &=\frac{1}{2N}\operatorname{diag}(\vec X_{m-p}^*)\mathbf F\mathbf J_{\mathrm{os}}^\top,\\
    \mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf H_{p,m}
      &=\mathbf C\operatorname{diag}(\vec X_{m-p}),\\
    \mathbf H_{p,m}^H\mathbf J_{\mathrm{os}}\mathbf F^H
      &=\operatorname{diag}(\vec X_{m-p}^*)\mathbf C.
    \end{aligned}$$

2. **证明 $\mathbf C\mathbf D\mathbf C\approx\mathbf D\mathbf C^2$ 并变换新息协方差**：定义左补零 DFT 域新息协方差 $\mathbf S_m^{\mathrm{DFT}}\triangleq\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf S_m\mathbf J_{\mathrm{os}}\mathbf F^H$，记对角功率阵 $\mathbf D\triangleq\operatorname{diag}(d_0,\ldots,d_{2N-1})$，其中 $d_k=\sum_{q=0}^{P-1}|X_{m-q}(k)|^2 P_{q,m}^-(k)$。在分块对角近似下，$\mathbf H_m\mathbf P_m^-\mathbf H_m^H=\sum_{q=0}^{P-1}\mathbf H_{q,m}\operatorname{diag}(\vec P_{q,m}^-)\mathbf H_{q,m}^H$；左右夹乘 $\mathbf F\mathbf J_{\mathrm{os}}^\top$ 与 $\mathbf J_{\mathrm{os}}\mathbf F^H$ 并代入第 1 步的后两条恒等式，每一分区都化成 $\mathbf C\operatorname{diag}(|\vec X_{m-q}|^2\odot\vec P_{q,m}^-)\mathbf C$，跨 $q$ 求和恰好把全部对角项并入 $\mathbf D$，于是式(6-29)第 4 行变为：

    $$\mathbf S_m^{\mathrm{DFT}}
    =\mathbf C\mathbf D\mathbf C
      +\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf\Psi_m\mathbf J_{\mathrm{os}}\mathbf F^H.$$

    因为 $\mathbf C=\mathbf C^H$ 是能量集中在主对角附近的循环核矩阵，在核主瓣邻域内作平滑谱近似 $d_j\approx d_k$，等价于近似交换律 $\mathbf C\mathbf D\mathbf C\approx\mathbf D\mathbf C^2=\mathbf D\mathbf C$；严格写出 $\mathbf C\mathbf D\mathbf C$ 的第 $(k,k)$ 对角元：

    $$\begin{aligned}
    (\mathbf C\mathbf D\mathbf C)_{kk}
    &=\sum_{j=0}^{2N-1}C_{kj}\,d_j\,C_{jk}
     =\sum_{j=0}^{2N-1}|C_{kj}|^2\,d_j\\
    &\approx d_k\sum_{j=0}^{2N-1}|C_{kj}|^2
     =d_k\,(\mathbf C^2)_{kk}
     =d_k\,C_{kk}
     =\frac{N}{2N}\,d_k.
    \end{aligned}$$

    这一步解释了为何比例系数是 $\frac{N}{2N}$ 而非 $(\frac{N}{2N})^2$：两个 $\mathbf C$ 在相乘求和时由幂等性 $\mathbf C^2=\mathbf C$ 合并成了一次 $\frac{N}{2N}$。于是主对角元为 $S_m^{\mathrm{DFT}}(k)\approx\frac{N}{2N}d_k+\Psi_m^{\mathrm{DFT}}(k)$。

3. **证明 DFT 帕塞瓦尔缩放因子 $N$ 与分区卡尔曼增益**：为何将时域求逆 $\mathbf S_m^{-1}$ 近似到 DFT 域时会出现因子 $N$？先检验白噪声情形 $\mathbf S_m=\sigma_S^2\mathbf I_N$：由 $\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^H=2N\,\mathbf C$ 得 $S_m^{\mathrm{DFT}}(k)=2N\sigma_S^2 C_{kk}=N\sigma_S^2$（按未归一化 DFT 的帕塞瓦尔求和，$N$ 个独立采样经模为 $1$ 的旋转因子累加，频点方差恰放大 $N$ 倍）。

    因此反求 $\mathbf S_m^{-1}=\sigma_S^{-2}\mathbf I_N$ 时，须乘回因子 $N$ 以抵消 $S_m^{\mathrm{DFT}}(k)=N\sigma_S^2$ 中的 $N$，即 $\mathbf F\mathbf J_{\mathrm{os}}^\top(\sigma_S^{-2}\mathbf I_N)\vec e_m^-=\frac{N}{N\sigma_S^2}\vec E_m^-=N\operatorname{diag}(\vec S_m^{\mathrm{DFT}})^{-1}\vec E_m^-$。

    对平稳缓变谱同理有 $S_m^{\mathrm{DFT}}(k)\approx N S_e(k)$（$S_e(k)$ 为单采样功率谱密度），从而给出对角求逆近似 $\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf S_m^{-1}\vec e_m^-\approx N\operatorname{diag}(\vec S_m^{\mathrm{DFT}})^{-1}\vec E_m^-$。

    从式(6-29)第 5 行取第 $p$ 分区 $\mathbf K_{p,m}=\operatorname{diag}(\vec P_{p,m}^-)\mathbf H_{p,m}^H\mathbf S_m^{-1}$，代入第 1 步的 $\mathbf H_{p,m}^H=\frac{1}{2N}\operatorname{diag}(\vec X_{m-p}^*)\mathbf F\mathbf J_{\mathrm{os}}^\top$，则 $\frac{1}{2N}$ 与 $N$ 恰好合成 $\frac{N}{2N}$：

    $$\begin{aligned}
    \mathbf K_{p,m}\vec e_m^-
    &=\frac{1}{2N}\operatorname{diag}\!\bigl(\vec P_{p,m}^-\odot\vec X_{m-p}^*\bigr)
      \bigl(\mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf S_m^{-1}\vec e_m^-\bigr)\\
    &\approx\operatorname{diag}\!\left(
      \frac{\frac{N}{2N}\,\vec P_{p,m}^-\odot\vec X_{m-p}^*}
           {\vec S_m^{\mathrm{DFT}}}\right)\vec E_m^-\\
    &=\operatorname{diag}(\vec K_{p,m})\vec E_m^-.
    \end{aligned}$$

4. **后验方差收缩与实用闭环递推**：由上式得 $\mathbf K_{p,m}\approx\operatorname{diag}(\vec K_{p,m})\mathbf F\mathbf J_{\mathrm{os}}^\top$，取式(6-29)第 7 行的第 $p$ 对角块 $(\mathbf I_{2N}-\mathbf K_{p,m}\mathbf H_{p,m})\mathbf P_{p,m}^-$，并对 $\mathbf C$ 取主对角近似 $C_{kk}=\frac{N}{2N}$：

    $$\begin{aligned}
    \mathbf K_{p,m}\mathbf H_{p,m}
    &\approx\operatorname{diag}(\vec K_{p,m})\,
      \mathbf F\mathbf J_{\mathrm{os}}^\top\mathbf J_{\mathrm{os}}\mathbf F^{-1}
      \operatorname{diag}(\vec X_{m-p})\\
    &=\operatorname{diag}(\vec K_{p,m})\,\mathbf C\,\operatorname{diag}(\vec X_{m-p})\\
    &\approx\frac{N}{2N}\operatorname{diag}\!\bigl(\vec K_{p,m}\odot\vec X_{m-p}\bigr).
    \end{aligned}$$

    细心的读者会发现这里刻意把 $\frac{N}{2N}$ 保留未约分为 $\frac{1}{2}$：这是因为在更一般的重叠保存配置（新块帧移 $R_{\mathrm{hop}}$、变换点长 $M_{\mathrm{DFT}}$）中，该比例是 $R_{\mathrm{hop}}/M_{\mathrm{DFT}}$；保留 $\frac{N}{2N}$ 的原貌，一眼就能看出它代表“有效新采样占比”，方便直接推广到非 $50\%$ 重叠。

汇总以上四步，导出逐分区、逐频点的实用 PBFDKF 核心更新式（固定频点省略 $k$）：

$$\begin{aligned}
S_m^{\mathrm{DFT}}&=\frac{N}{2N}\sum_{q=0}^{P-1}|X_{m-q}|^2 P_{q,m}^- + \Psi_m^{\mathrm{DFT}},\\
K_{p,m}&=\frac{\frac{N}{2N}\,P_{p,m}^- X_{m-p}^*}{S_m^{\mathrm{DFT}}},\\
\widetilde W_{p,m}&=\hat W_{p,m}^-+K_{p,m}E_m^-,\\
P_{p,m}&=\left(1-\frac{N}{2N}\,K_{p,m}X_{m-p}\right)P_{p,m}^-.
\end{aligned}\tag{6-30}$$

把式(6-30)放回完整逐块闭环，第 $m$ 块按以下六步顺序推进：

- **① 时间预测**：$\hat W_{p,m}^-=aW_{p,m-1}$，$P_{p,m}^-=|a|^2P_{p,m-1}+\Phi_{p,m}$；
- **② 重叠保存先验残差**：算先验预测 $\hat{\vec y}_m^-=\mathbf J_{\mathrm{os}}\mathbf F^{-1}\sum_p\hat{\vec W}_{p,m}^-\odot\vec X_{m-p}$、残差 $\vec e_m^-=\vec d_m-\hat{\vec y}_m^-$ 及左补零误差谱 $\vec E_m^-=\mathbf F\mathbf J_{\mathrm{os}}^\top\vec e_m^-$；
- **③ 统计量估计**：更新观测干扰方差 $\Psi_m^{\mathrm{DFT}}$ 与过程方差 $\Phi_{p,m}$；
- **④ 状态更新**：按式(6-30)算候选权重 $\widetilde W_{p,m}$ 与后验方差 $P_{p,m}$；
- **⑤ 合法抽头投影**：施加时域清零投影 $\vec W_{p,m}=\mathbf G\widetilde{\vec W}_{p,m}$ 提交正式后验权重；
- **⑥ 缓存右移**：推进参考谱延迟线进入第 $m+1$ 块。

检验无噪单分区极限（$P=1,\Psi_m^{\mathrm{DFT}}\to 0$）：式(6-30)分子分母的 $\frac{N}{2N}$ 精确约去，给出 $K_{0,m}\to X_m^*/|X_m|^2=1/X_m$（对应步长 $\mu=1$ 的频域归一化更新），同时后验方差按 $1-\frac{N}{2N}=\frac{1}{2}$ 收缩——如实反映单块 $N$ 个有效时域观测只约束了 $2N$ 维未投影频谱自由度的一半。

用最小块长 $N=2$、单分区 $P=1$（$2N=4$，$\frac{N}{2N}=\frac{1}{2}$）把整套闭环算一遍：取真实路径 $h=[1,0]$，设 $a=1,\Phi_m=0$，初值 $W_{0,-1}(k)=0$、$P_{0,-1}(k)=2$，连续走完两块（首块单讲、次块双讲）：

1. **第 $m=0$ 块（远端单讲，$\Psi_0^{\mathrm{DFT}}=1/2$）**：输入窗 $u_0=[0,0,1,0]$ 得 $\vec X_0=[1,-1,1,-1]^\top$（各频点 $|X_0(k)|^2=1$）；观测 $\vec d_0=[1,0]^\top$，先验残差 $\vec e_0^-=[1,0]^\top$、左补零谱 $\vec E_0^-=\vec X_0$。代入式(6-30)得全频点 $S_0^{\mathrm{DFT}}=\frac{1}{2}\cdot 1\cdot 2+\frac{1}{2}=\frac{3}{2}$、$K_{0,0}=\frac{2}{3}X_0^*$、$\widetilde W_{0,0}=\frac{2}{3}$；经 IFFT 得 $[2/3,0,0,0]$ 已落在合法前两点，投影 $\mathbf G$ 保持 $\vec w_{0,0}=[2/3,0]^\top$，后验方差收缩至 $P_{0,0}=(1-\frac{1}{2}\cdot\frac{2}{3})\cdot 2=\frac{4}{3}$；
2. **第 $m=1$ 块（双讲突发，近端 $\vec s_1=[2,0]^\top$）**：新块 $b_1=[1,0]$ 拼成 $u_1=[1,0,1,0]$，得 $\vec X_1=[2,0,2,0]^\top$；旧权重先验预测 $\hat{\vec y}_1^-=[2/3,0]^\top$，观测 $\vec d_1=[3,0]^\top$ 得残差 $\vec e_1^-=[7/3,0]^\top$、左补零谱 $\vec E_1^-=[7/3,-7/3,7/3,-7/3]^\top$。零能量频点 $k\in\{1,3\}$ 增益为零（$P_{0,1}=4/3$ 不变）；活跃频点 $k\in\{0,2\}$ 上 $\frac{1}{2}|X_1|^2 P_{0,1}^-=\frac{8}{3}$：

    - 若漏检双讲（沿用 $\Psi_1^{\mathrm{DFT}}=1/2$）：$S_1^{\mathrm{DFT}}=19/6$、$K_{0,1}=8/19$、候选增量 $\Delta\widetilde{\vec W}=[56/57,0,56/57,0]^\top$，IFFT 为 $[28/57,0,28/57,0]^\top$，经 $\mathbf G$ 清零后两点后第 $0$ 抽头冲过真值 $1$ 偏至 $22/19\approx 1.158$（$P_{0,1}=44/57$）；
    - 若抬升观测方差（$\Psi_1^{\mathrm{DFT}}=10$）：$S_1^{\mathrm{DFT}}=38/3$、$K_{0,1}=2/19$，经 $\mathbf G$ 投影后第 $0$ 抽头仅微调至 $15/19\approx 0.789$（$P_{0,1}=68/57\approx 1.193$），自动借软门控挡住近端冲击。

失效边界在于：式(6-30)舍弃了跨频点与跨分区相关性；当立体声多路播放高度相关时，对角近似会丢失声道间耦合，需在同分区内保留 $2\times 2$ 跨声道协方差块（如 [Zhu et al., Interspeech 2021](https://www.isca-archive.org/interspeech_2021/zhu21d_interspeech.pdf) 的 SD-PBFDKF，开源走读见[研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#aec)）。

最后用单抽头双讲受控手算总结统计量失配的后果：设初态 $w^-=0,P^-=1,x=1,\Psi=0.1$，首拍单讲观测 $d[0]=1$ 给出 $K_0=10/11$、$w_0=10/11\approx 0.909$、$P_0=1/11$。第二拍真实路径仍为 $1$，叠加幅度 $2$ 的近端语音使 $d[1]=3$（新息 $e_1^-=23/11$）：

- 若观测方差估计漏检双讲、仍停在 $\Psi=0.1$，则增益高达 $K_1=10/21$，权重一步被拉偏至 $40/21\approx 1.905$；
- 若准确捕获双讲能量将 $\Psi$ 抬升至 $10$，增益骤降为 $1/111$，后验权重稳在 $103/111\approx 0.928$（理想硬冻结保持 $10/11\approx 0.909$）。在[RLS 与卡尔曼对比脚本](../codes/chapters/ch06/aec_rls_kalman_comparison.py)的两抽头仿真中，双讲段固定低 $\Psi$ 时先验均方误差达 $0.1341$，抬升 $\Psi$ 与理想冻结则分别压低至 $1.57\times 10^{-5}$ 与 $9.83\times 10^{-6}$（四法短路径试听见[合成音频说明](../codes/chapters/ch00/research/05_exercises_and_audio.md#91-线性-aec-冻结三次非线性与四算法短路径对比主清单-20-wav)）。

![图148 频域卡尔曼（PBFDKF）双不确定度自控步长与重收敛](../figures/fig148_pbfdkf_step_reconvergence.png)

结合图148可以把“路径不确定度 $P_m^-$”与“观测干扰方差 $\Psi_m$”这对双旋钮的动态博弈看清楚。图中以 $\Psi_m$（原简记 $\Psi_s$，对应练习 [E06-31](#e06-31) 的 $\Psi_e$）表示双讲观测干扰方差，以 $\mu_{\mathrm{eff}}(t)$ 表示卡尔曼增益折算的等效步长：

- **双讲期免硬切软刹车**：在图中 $7.5$～$9.5\ \mathrm{s}$ 的双讲窗口内，强近端语音突发瞬间抬高观测干扰方差估计 $\hat\Psi_m$（对应 E06-31 中的 $\hat\Psi_e$），等效步长 $\mu_{\mathrm{eff}}(t)$ 自动骤降近百倍完成软冻结，无须依赖脆弱的 0/1 二值开关，与固定大步长 NLMS 的权重发散形成鲜明对照。例如在练习 [E06-31](#e06-31) 的精确复算中，启用 $\hat\Psi_e=|e|^2=4.84$ 使增益从 $0.80$ 压低至 $0.0082$，把无保护双讲 $+17.84\ \mathrm{dB}$ 的权重发散化为 $-0.82\ \mathrm{dB}$ 的温和收敛；
- **路径突变与遗忘因子权衡**：当水杯遮挡或人影走动改变真实路径时，过程方差 $\Phi_m$（或状态遗忘因子 $A$）推高先验不确定度 $P_m^-$，增益随之上扬实现快速重收敛；把遗忘因子从 $A=0.999$ 放宽到 $A=0.99$ 会把记忆窗口从约 $1000$ 块缩至 $100$ 块、稳态跟踪增益翻倍，代价是稳态误差底抬高 $+3.10\ \mathrm{dB}$（完整代数 Riccati 求解见练习 [E06-31](#e06-31)）。

下表将 §6.1～§6.2 与 §6.6 全部七类线性自适应结构放在同一张工程坐标系中做选型总结：

| 算法 | 每样本主要计算 | 收敛受什么影响 | 双讲更新控制 | 适用条件 |
|---|---|---|---|---|
| 时域 NLMS | $O(L)$；朴素约 $3L$，能量递推主要项约 $2L$ | 输入谱条件数、步长、路径变化 | 需外部冻结或连续步长控制 | 路径很短，或教学/极简验证 |
| 比例更新 | IPNLMS：$O(L)$，另有比例权重计算 | 稀疏路径初期更快；稠密尾声收益有限 | 仍需外部双讲控制 | 冲激响应具有显著稀疏主峰 |
| 仿射投影 APA | 直接实现约 $O(LK^2+K^3)$；小阶窗口解 | 投影阶数 $K$、列相关性、正则 $\delta$ 与噪声 | 冻结后窗口仍留双讲历史，需配清窗策略 | 小阶数（$K=2$～$4$）改善有色语音收敛 |
| 分区频域 | PBFDAF：无约束约 $O(\log N+L/N)$；逐分区约束另加 $O((L/N)\log N)$ | 逐频功率归一化、块长 $N$ 与梯度约束周期 | 需外部二值冻结或连续步长调节 | 中长混响路径且允许分块缓冲的实时设备 |
| 子带自适应 | 滤波器组分带/合成加低速短滤波 | 子带内谱平坦度、过采样率或跨带耦合 | 仍需双讲控制 | 前端已有现成过采样分析—合成滤波器组 |
| RLS | 标准全矩阵实现 $O(L^2)$（存储亦 $O(L^2)$） | 遗忘因子 $\lambda$、初始正则与静音保护 | 对双讲和静音极敏感，须严密门控 | 极低阶自适应模块或离线最小二乘基准 |
| 频域卡尔曼 FDKF / PBFDKF | 频域分区滤波外另维护误差与噪声方差 | 过程方差 $\mathbf Q$ 与观测方差 $\mathbf \Psi$ 估计准确度 | 通过抬升 $\mathbf \Psi$ 天然支持逐频软门控 | 路径时变频繁、需精细平衡双讲与重收敛的终端 |

读这张总表可把握两条主线：在**计算架构横轴**上，长路径实时产品几乎都在“分区块频域（MDF / PBFDAF）”与“过采样子带”二者中择一部署；在**参数更新纵轴**上，则从固定步长逐频归一化一路演进到由过程方差与双讲观测方差联合驱动的频域卡尔曼软门控（FDKF / PBFDKF）。至此单通道线性自适应的完整谱系已全部铺通；接下来 §6.7 将单麦单扬声器扩展至多麦克风阵列与立体声多参考系统。

<a name="sec-6-7"></a>

### 6.7 阵列、多参考与立体声 AEC

当终端从单麦单扬声器扩展为多麦克风阵列与多扬声器（如双声道电视、立体声笔记本或四音区车载座舱）时，AEC 需要同时处理接收端的**空间波束级联顺序**与播放端的**多参考声道相关性**两大架构问题。

<a name="sec-6-7-1"></a>

#### 6.7.1 麦克风阵列与 AEC 的三种级联顺序

多麦克风终端同时拥有空间波束形成器（第 5 章）与回声消除器时，“先做 AEC 还是先做波束形成”共有三种经典级联排法：

1. **AEC→BF（每通道独立 AEC）**：在全部 $M$ 个麦克风原始通道上各自运行一套线性 AEC，将回声剥离后再送入后续 DOA 定位与波束形成。最大优势是第 $m$ 路声学回声路径 $h_m[\ell]$ 只取决于扬声器与房间物理环境，不受后端自适应波束权重跳变的干扰；代价是运算量与历史缓存随麦克风数 $M$ 增长（共享参考 FFT 优化见下文）。只要 DSP 资源允许且后端使用自适应时变波束，这是工业首选的稳健结构。

    接入一体化商业或开源 AEC 引擎（如 WebRTC AEC3 或 SpeexDSP）并串联在多通道 WPE 或波束形成上游时，应向前级馈送线性残差输出而非 RES/NLP 后处理输出，并将残余回声功率谱估计旁路送至波束形成之后的单路 RES/NLP，以免时变增益破坏 WPE 跨帧预测；逐通道不同的增益处理也会改动空间 RTF。在同一时频格，各通道若乘同一个非零复增益，该因子会在通道比中约去，保留已定义的通道比和相对相位。跨帧变化仍可能影响 WPE 的预测，见[第 7 章 §7.6](07_wpe-dereverberation.md#sec-7-6)。

2. **BF→AEC（波束后单 AEC）**：先将 $M$ 路麦克风合成为单路波束输出，再只运行一套单通道线性 AEC。在忽略跨频带耦合的同频带窄带近似下，设频点 $k$、帧 $\ell$ 处第 $m$ 路麦克风的回声传递函数为 $H_m(k,\ell)$，频域波束权重为 $w_m(k,\ell)$（按第 5 章共轭内积 $\sum_m w_m^* D_m$ 合成），则后置单路 AEC 看到的等效回声传递函数 $H_{\mathrm{eff}}(k,\ell)$ 写作（固定频点与帧省略自变量）：

    $$H_{\mathrm{eff}}\approx\sum_{m=1}^{M}w_m^*H_m.\tag{6-31}$$

    严格而言，一般加窗重叠 STFT 会引入跨频带耦合项（参见 [Avargel & Cohen, *IEEE TASLP*, 2007](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/TASL_May2007.pdf) 第 II 节），唯有固定时域 FIR 波束器才精确满足各路线性卷积求和的 LTI 关系。式(6-31)清楚指出了症结所在：哪怕房间物理路径 $H_m$ 纹丝不动，只要说话人换位或噪声协方差更新导致波束权重 $w_m(k,\ell)$ 改变，等效路径 $H_{\mathrm{eff}}$ 就会瞬间突变，迫使后置 AEC 重新收敛并在暂态期漏出回声；

3. **联合优化（GEIC，广义回声与干扰对消，Generalized Echo and Interference Canceller）**：Herbordt 与 Kellermann（Kellermann, ICASSP 1997；Brandstein & Ward, 2001, 第 13 章）将多通道回声抵消支路与广义旁瓣相消器（GSC）的阻塞矩阵、自适应干扰对消支路纳入同一约束最优化目标联合求解，理论上能联合利用空间零陷与参考相关性压制强非线性/混响回声，但高维时空协方差维护与双讲门控复杂度最高。

**波束切换残差手算。** [Schwartz et al.（Interspeech 2024）](https://www.isca-archive.org/interspeech_2024/schwartz24_interspeech.pdf)在多通道维纳滤波（MCWF）模型下进一步对比了级联顺序的稳态与暂态表现。用最小四拍手算即可直观看到“固定多波束切换 + 波束后单路 AEC”在切换瞬间的记忆错位：

设公共参考 $x=[1,2,3,0]$（负时刻为零），$1$ 号麦真实路径 $h_1=[1,0]$（回声 $y_1=[1,2,3,0]$），$2$ 号麦真实路径 $h_2=[0,1/2]$（回声 $y_2=[0,1/2,1,3/2]$）。若波束选择器在前两拍（$n=0,1$）选 $1$ 号麦、从第 $n=2$ 拍起硬切到 $2$ 号麦，则波束输出回声拼成了 $[1,2,1,3/2]$；若后置单路 AEC 权重仍停在切换前学好的 $\hat h=h_1=[1,0]$（预测 $[1,2,3,0]$），切换点 $n=2,3$ 便立刻爆出残差 $[0,0,-2,3/2]$。

反之，采用 **AEC→BF** 先各自减完回声再切换（或在 BF→AEC 中为每个预设波束维护专属回声权重库并同步切换），四拍残差便处处为零。注意区分两种时变位置：此处的波束切换改变的是**输出合成时刻**的空间组合系数，而下文 §6.8.1 与练习 [E06-26](#e06-26) 讨论的播放音量调节改变的则是**输入扬声器时刻**的历史激励幅度。

**为什么固定波束下 `AEC→BF` 与 `BF→AEC` 可交换，而自适应波束会打破交换律？**

当波束器像固定指向的静态透镜一样不随时间改变时，离散线性时不变（LTI）系统的卷积满足结合律与分配律 $(b*h)*x=b*(h*x)$ 及 $\sum_m b_m*(h_m*x)=\bigl(\sum_m b_m*h_m\bigr)*x$，先消每路回声再空间合成，与先空间合成再消等效回声完全等价；但只要波束权重随人声走动或噪声更新而时变，卷积算子与时变乘法就不再可交换。

设 $M$ 路麦克风的线性回声分别为 $h_m*x$，静态时域 FIR 波束权重为 $b_m[\ell]$（频域对应式(6-31)中的固定 $w_m^*(k)$）。展开两种级联的回声残差项：

$$\begin{aligned}
e_{\mathrm{AEC\to BF}}[n]
&=\sum_{m=1}^{M}b_m*\bigl(h_m*x-\hat h_m*x\bigr)[n]\\
&=\left[\left(\sum_{m=1}^{M}b_m*h_m
  -\sum_{m=1}^{M}b_m*\hat h_m\right)*x\right]\![n],\\
e_{\mathrm{BF\to AEC}}[n]
&=\left[\left(\sum_{m=1}^{M}b_m*h_m
  -\hat h_{\mathrm{eff}}\right)*x\right]\![n].
\end{aligned}$$

逐项代读：$h_m,\hat h_m$ 为第 $m$ 通道真实与估计回声路径，$b_m$ 为静态波束滤波，$\hat h_{\mathrm{eff}}$ 为后置单路估计的等效路径。当 $b_m$ 严格 LTI 时，只需 $\hat h_{\mathrm{eff}}=\sum_{m=1}^M b_m*\hat h_m$，两条链路严格等价。一旦波束变为时变自适应权重 $b_m[n,\ell]$，`BF→AEC` 的等效回声 $\sum_m (b_m[n,\cdot]*(h_m*x))[n]$ 随权重跳变而打破 LTI，迫使后置单路 AEC 反复重收敛；而 `AEC→BF` 让每路滤波器紧盯静态物理路径 $h_m$，只要 $\hat h_m\to h_m$，后端任意时变波束作用在零残差上仍为零。

上方“波束切换残差手算”正是时变开关破坏交换律的四拍反例（`BF→AEC` 爆出残差 $[-2,3/2]$，`AEC→BF` 全程为零）。失效边界在于：`AEC→BF` 前级只能放线性减法，若逐麦运行各自独立的非线性 RES 增益（如同一频格里 $1$ 号麦乘 $0.8$、$2$ 号麦乘 $0.4$），就会强行把两路幅度比扭曲成原来的两倍，破坏波束形成器赖以定向的空间相对传递函数（RTF），因此单路 RES 仍应置于波束形成之后。

**多麦克风 AEC→BF 的算力账本与参考 FFT 共享。** 沿用算例 6-2 的核心算子口径。采样率 $16\ \mathrm{kHz}$、$L=2048$（$128\ \mathrm{ms}$）、PBFDAF 块长 $N=128$、$P=16$ 分区；$2N=256$ 点复变换按 $4096$ 次实乘法计，每次 $256$ 点复乘按 $1024$ 次实乘法计。

单通道的朴素时域 NLMS 用 $L$ 次实乘法预测回声、$L$ 次更新系数，核心共 $2L=4096$ 次/样本。无约束 PBFDAF 的核心项为 $(3\times 4096+32\times 1024)/128=352$ 次/样本，每块全约束再增 $2\times 16\times 4096/128=1024$ 次/样本，合计 $1376$ 次/样本。表中前三行都以每样本次数乘 $16000$ 样本/s，并按各麦独立计算表中 $M$ 通道关系。若计入参考能量重算，NLMS 的全窗重算增加 $L$ 次/样本至 $6144$，PBFDAF 每块重算 $16$ 个分区的 $|X|^2$ 增加 $64$ 次/样本至 $416$ 或 $1440$。

| 算法 | 单通道核心实乘法（百万次/s） | $M$ 通道独立计算（百万次/s） | 仍需实测的资源 |
|---|---:|---:|---|
| 时域 NLMS | $65.536$ | $65.536M$ | 功率估计、指令数、内存带宽、系数与历史缓冲 |
| PBFDAF，无逐分区梯度约束 | $5.632$ | $5.632M$ | FFT 实现、功率估计、约束频率与缓冲 |
| PBFDAF，每块逐分区梯度约束 | $22.016$ | $22.016M$ | FFT 实现、功率估计、约束调度与缓冲。核心计数已含逐分区约束变换 |
| FDKF 或神经后滤波 | 不给固定倍数 | 由状态维度或模型结构决定 | 目标实现的算子、线程、内存和实时因子 |

在同一块 DSP 上，全部 $M$ 只麦克风面对的是**同一个扬声器播放参考 $x[n]$**。采用公共预延迟对齐与统一块边界时，拼接参考窗 $u_m$ 的 $2N$ 点正变换（每样本 $4N\log_2(2N)/N=4\log_2(2N)$ 次实乘法）与参考功率谱全阵列每块**只需计算一次**并广播共享。

设每块每个通道对 $c\in\{0,1,\ldots,P\}$ 个分区执行一对合法抽头约束变换（$c=0$ 为无约束，$c=1$ 为每块轮流投影一个分区的教学策略，$c=P$ 为全约束），每通道还需 $1$ 次预测 IFFT、$1$ 次误差 FFT 与 $2P$ 次复谱相乘（每样本 $8\log_2(2N)+16P$ 次实乘法），因此 $M$ 通道共享参考 FFT 时，每样本的核心实乘法次数为：

$$\begin{aligned}
C_{\mathrm{shared}}(M,P,N,c)
&=\underbrace{4\log_2(2N)}_{\text{全阵共享参考 FFT}}\\
&\quad+M\bigl[8(1+c)\log_2(2N)+16P\bigr].
\end{aligned}$$

代入本节参数（$N=128,\,2N=256,\,P=16$，共享参考 FFT 为 $4\times 8=32$ 次/样本）核对：无约束核心项（$c=0$）从 $352M$ 降为 $32+320M$（六麦阵列由 $2112$ 降至 $1952$ 次/样本）；全约束版（$c=16$）从 $1376M$ 降为 $32+1344M$（六麦由 $8256$ 降至 $8096$ 次/样本）；每块投影一个分区（$c=1$）时为 $32+384M$（六麦 $2336$ 次/样本）。将 SpeexDSP 的两分区调度代入同一计数模型（$c=2$），得到 $32+448M$，六麦为 $2720$ 次/样本。硬件参考回路的时钟同步与系统集成详见 §10.1 及图22。

<a name="sec-6-7-2"></a>

#### 6.7.2 多参考与立体声 AEC 去相关 [★★ 进阶选读]

从单扬声器走向双声道电视、立体声笔记本或四音区车载座舱，回声消除便升级为**多参考（多声道播放）问题**。工程代码组织多参考 AEC 主要有三种方式（前两行属于同一物理多声道声场下的不同更新算子）：

| 模型 | 结构 | 可辨识性 | 资源关系 | 适用条件 |
|---|---|---|---|---|
| 逐参考分支、共享总残差 | 各分支预测先相加，再以同一个 $e=d-\sum_r\hat y_r$ 更新；归一化须联合核定步长与稳定性 | 忽略跨参考统计量时，强相关输入仍会使路径估计病态 | 滤波与状态近似随参考路数增加 | 单麦克风接收多路播放，需核对总残差与联合更新控制 |
| 联合 MISO（多输入单输出，Multiple-Input Single-Output） | 拼接多路参考回归向量，以总预测与共同残差联合估计多条路径 | 仍受拼接参考相关矩阵条件数限制 | 同时维护多组路径；频域/矩阵方法还维护交叉统计量 | 需要显式处理参考间相关性时 |
| MIMO 阵列联合 | 多参考和多麦克风联合估计，例如 GEIC 和扩展多通道维纳滤波（MWFext） | 可联合利用跨通道统计量，但仍需满秩激励 | 随参考数、麦克风数和状态维度增加 | 需要联合回声与空间干扰处理 |

先把多参考更新的两个常见陷阱厘清。**第一，不能直接让两个单声道 AEC 各跑各的再相加**：设左右声道播放同一信号 $x_1[n]=x_2[n]=x[n]$、真实总回声 $d[n]=x[n]$，若两个独立滤波器都以完整 $d[n]$ 为目标，各收敛到抽头 $1$ 后合计预测 $2x[n]$，相减反成 $-x[n]$。正确结构必须先将全部 $R$ 路预测回声累加，形成**唯一一个共享总残差**驱动各支路联合更新（[Gilloire, IWAENC 1997](https://www.iwaenc.org/proceedings/1997/iwaenc97/pdf/scan/ae970002.pdf)）：

$$\begin{aligned}
\hat y[n]&=\sum_{r=1}^{R}\hat{\vec h}_r^\top\vec x_r[n],\\
e[n]&=d[n]-\hat y[n].
\end{aligned}\tag{6-32}$$

**第二，共享了总残差还必须共享归一化分母**：在式(6-32)下，若 $R$ 个分支同时向同一个 $e[n]$ 修正却各自只除以本声道能量 $\|\vec x_r[n]\|^2$，总预测改变量会放大 $R$ 倍，单声道稳定的 $\mu=1.5$ 在双声道下会按公比 $-2$ 发散（手算证明见练习 [E06-12](#e06-12)）。

#### 立体声回声非唯一性与零空间证明 [★★ 进阶选读]

先看一个单抽头 $L=1$ 的平面直线直觉：假设左右两只扬声器到麦克风的真实增益是 $(h_1,h_2)=(0.8,0.2)$，此时两路恰好播放同一段单声道音频 $x_1[n]=x_2[n]=x[n]$，麦克风听到的总回声就是 $(0.8+0.2)x[n]=1.0\,x[n]$。站在二维平面 $(h_1,h_2)$ 上，斜率为 $-1$ 的整条直线 $h_1+h_2=1.0$ 上的任意一对假权重——例如 $(1.3,-0.3)$ 或 $(0.5,0.5)$——都能给出完全相同的零训练残差！一旦远端说话人换了位置或节目左右声道分开，这对假权重就会立刻暴露出大幅回声泄漏（详见练习 [E06-13](#e06-13)）。

把这条 $L=1$ 直线推广到一般的多抽头长路径：即使完全做对了式(6-32)与联合归一化，当左右扬声器播放的立体声信号源自远端房间里的**同一个说话人**经两条固定远端路径 $\vec g_1,\vec g_2\in\mathbb{R}^{M_g}$ 拾音传回时，两路参考之间仍会被一条固定卷积恒等式锁死。

由离散卷积的结合律、交换律与移不变性（恒等式沿时间轴右移 $d$ 拍仍成立）可知，近端滤波器长度 $L$ 越长（$L\ge M_g$），能在窗口内平移安放这条恒等式的空位就越多；这些线性无关的移位向量共同张成一个 $(L-M_g+1)$ 维零空间（零空间维数基础见[第 0 章 §0.3](00_math-foundations.md#sec-0-3)），令无穷多组假路径都能给出零训练残差。

下面给出完整推导：设远端两路因果 FIR 长度为 $M_g$（首抽头不全为零，即 $[g_1[0],g_2[0]]\neq[0,0]$），播放参考为 $x_1=g_1*s_{\mathrm{far}}$ 与 $x_2=g_2*s_{\mathrm{far}}$。由线性卷积的结合律与交换律，对任意时刻 $n$ 与任意整数移位 $d\in\{0,1,\ldots,L-M_g\}$ 均成立：

$$\begin{aligned}
(g_2*x_1)[n-d]-(g_1*x_2)[n-d]
&=\bigl(g_2*(g_1*s_{\mathrm{far}})\bigr)[n-d]\\
&\quad-\bigl(g_1*(g_2*s_{\mathrm{far}})\bigr)[n-d]\equiv 0.
\end{aligned}$$

读者可在[第 7 章 §7.6 交叉关系盲通道辨识](07_wpe-dereverberation.md#sec-7-6)中再次见到这条一模一样的代数恒等式：在多通道盲辨识里人们借它反推房间响应，在立体声 AEC 里它恰恰制造了不可辨识的零空间。设近端双通道拼接回归向量为 $\vec x[n]=[\vec x_1^\top[n],\vec x_2^\top[n]]^\top\in\mathbb{R}^{2L}$；为避免与采样索引 $n$ 混淆，对每个移位 $d\in\{0,1,\ldots,L-M_g\}$（共 $L-M_g+1$ 个），构造非零 $2L$ 维零空间基向量 $\vec\zeta^{(d)}\in\mathbb{R}^{2L}$：

$$\begin{aligned}
\vec\zeta^{(d)}
=\bigl[&\vec 0_d^\top,\;\vec g_2^\top,\;\vec 0_{L-M_g-d}^\top,\\
       &\vec 0_d^\top,\;-\vec g_1^\top,\;\vec 0_{L-M_g-d}^\top\bigr]^\top.
\end{aligned}$$

将其与 $\vec x[n]$ 作内积，逐项展开恰好还原出移位 $d$ 拍后的交叉恒等式：

$$\begin{aligned}
\vec x^\top[n]\,\vec\zeta^{(d)}
&=\sum_{k=0}^{M_g-1}g_2[k]\,x_1[n-d-k]\\
&\quad-\sum_{k=0}^{M_g-1}g_1[k]\,x_2[n-d-k]\\
&=(g_2*x_1)[n-d]-(g_1*x_2)[n-d]\equiv 0.
\end{aligned}$$

两边左乘 $\vec x[n]$ 并取期望得 $\mathbf R_{xx}\vec\zeta^{(d)}=\vec 0$。逐项代读：因 $[g_1[0],g_2[0]]\neq[0,0]$，将这 $L-M_g+1$ 个向量按列排列后，第 $d$ 列的上半段（或下半段）首非零元严格落在行索引 $d$，构成阶梯形列结构，故 $\vec\zeta^{(0)},\ldots,\vec\zeta^{(L-M_g)}$ 线性无关。

由此证明双通道自相关矩阵的零空间维数至少为 $\dim\ker(\mathbf R_{xx})\ge L-M_g+1$（当 $G_1(z),G_2(z)$ 互素且 $s_{\mathrm{far}}$ 充分激励时精确取等号）；任意沿该子空间的平移 $\vec h+\sum_{d=0}^{L-M_g}\alpha_d\vec\zeta^{(d)}$ 都给出零训练残差。

以单声道直传 $M_g=1$（$g_1=[1],g_2=[1]$，即 $x_1=x_2$）为例检验零空间维数：若近端每声道长 $L=2$，零空间维数为 $2-1+1=2$，两条基向量为 $\vec\zeta^{(0)}=[1,0,-1,0]^\top$ 与 $\vec\zeta^{(1)}=[0,1,0,-1]^\top$；退化到 $L=1$ 时维数为 $1$，就是平面 $(h_1,h_2)$ 上斜率为 $-1$ 的等残差直线 $h_1+h_2=\text{常数}$，例如真实路径 $(0.8,0.2)$ 与假路径 $(1.3,-0.3)$ 产生完全相同的总回声 $x$，一旦远端换位发言便立刻失效（见练习 [E06-13](#e06-13)）。

再看一个非平凡的“积木滑槽”手算例：取远端两抽头路径 $M_g=2$，$\vec g_1=[1,0.5]^\top$、$\vec g_2=[1,-0.5]^\top$，近端每声道长 $L=3$。把长 $2$ 的积木放进长 $3$ 的滑槽里，共有 $L-M_g+1=2$ 种摆法（靠左 $d=0$ 与靠右 $d=1$），对应两条 $6$ 维零空间基向量：

$$\begin{aligned}
\vec\zeta^{(0)}&=[1,\,-0.5,\,0,\;-1,\,-0.5,\,0]^\top,\\
\vec\zeta^{(1)}&=[0,\,1,\,-0.5,\;0,\,-1,\,-0.5]^\top.
\end{aligned}$$

任取远端源 $s_{\mathrm{far}}=[1,2,0]$（负时刻为零），得 $x_1=[1,2.5,1]$、$x_2=[1,1.5,-1]$。第 $n=2$ 拍拼接向量 $\vec x[2]=[1,2.5,1,\;-1,1.5,1]^\top$ 与 $\vec\zeta^{(0)}$ 内积为 $1-1.25+0+1-0.75+0=0$；第 $n=3$ 拍 $\vec x[3]=[0,1,2.5,\;0,-1,1.5]^\top$ 与 $\vec\zeta^{(1)}$ 内积同样精确归零，说明沿这两条方向加减假抽头都不会惊动训练残差。

定量上看，设两路等方差归一化参考的 $2\times 2$ 厄米相关矩阵为 $\mathbf R=\begin{bmatrix}1&\rho\\\rho^*&1\end{bmatrix}$（$|\rho|<1$），其特征值为 $1\pm|\rho|$、二范数条件数 $\kappa_2(\mathbf R)=\frac{1+|\rho|}{1-|\rho|}$：当 $|\rho|=0.99$ 时 $\kappa_2=199$；$|\rho|=0.95$ 时 $\kappa_2=39$；压低至 $|\rho|=0.6$ 时 $\kappa_2$ 才降至 $4$。

失效边界在于：即便远端混响很长使 $L<M_g$（代数上不再存在严格零向量 $\vec\zeta^{(d)}$），截断在 $L$ 之后的远端尾声能量微弱，仍会使 $\mathbf R_{xx}$ 极度病态（Sondhi, Morgan & Hall, *IEEE SPL*, 1995）。

![图124 有色激励二维 MSE 条件数峡谷、阵列级联顺序与立体声非唯一性直线](../figures/fig124_aec_mse_cascade_stereo.png)

结合图124的左右两幅子图，可以把贯穿 §6.1.2 与本节的病态收敛与多通道架构几何主线一次串联起来：

- **图124(a)**：把 §6.1.2 的特征对角化落在二维权重平面 $(w_0,w_1)$ 上——等值椭圆的长短半轴之比等于 $\sqrt{\kappa_2(\mathbf R_{xx})}$。当 $\kappa_2(\mathbf R_{xx})\gg 1$ 时，均方误差等值线拉成狭长椭圆峡谷，负梯度几乎指向对侧峭壁而非谷底，迫使普通 LMS 来回“之字形”折返、沿弱特征轴推进缓慢；施加输入协方差逆矩阵预白化（如 RLS 或 MC-FDAF）后，等值椭圆被拉圆，更新路径直奔谷底最优解 $\vec w^\star$；
- **图124(b)**：将 §6.7.1 的阵列级联与 §6.7.2 的立体声病态同屏对照——接收端把自适应波束放在 AEC 前（`BF→AEC`）会把权重跳变耦合进后置等效路径 $H_{\mathrm{eff}}$，前置逐麦 `AEC→BF` 则将物理路径与空间滤波解耦；播放端在同源立体声且左右参考完全相关（$|\rho|\to 1$）时，二维等值椭圆拉成无限长的平行谷槽，整条零空间直线 $\vec h+\alpha\vec\zeta$（如上例的 $h_1+h_2=\text{常数}$）都给出零训练残差，需借下文 MC-FDAF 与时变去相关破局。

#### 多通道频域自适应滤波（MC-FDAF）与去相关预处理 [★★ 进阶选读]

在自适应求解器内部应对跨声道相关性，核心路线是 Benesty, Gänsler & Morgan（2001）与 Buchner, Benesty & Kellermann（*IEEE TSAP*, 2005）提出的**多通道频域自适应滤波（MC-FDAF）**。

在每个频点 $k$（以单分区记法说明，多分区则沿 $PR$ 维堆叠），将 $R$ 路播放参考频谱排成列向量 $\vec X_m(k)\in\mathbb{C}^R$，在线维护平滑的 $R\times R$ 跨声道互功率谱矩阵 $\mathbf S_{XX}(k,m)=\lambda_s\mathbf S_{XX}(k,m-1)+(1-\lambda_s)\vec X_m^*(k)\vec X_m^\top(k)$。

为何这里出现 $\vec X^*\vec X^\top$ 而非第 5 章常见的 $\vec x\vec x^H$？因为预测式写作非共轭 $\hat Y=\vec W^\top\vec X=\vec X^\top\vec W$，对 $\mathbb{E}[|D-\vec X^\top\vec W|^2]$ 关于 $\vec W^*$ 求 Wirtinger 梯度并令为零，便可写出正规方程 $\mathbb{E}[\vec X^*\vec X^\top]\vec W^\star=\mathbb{E}[\vec X^*D]$，正好是 $\vec x\vec x^H$ 的转置；随后用对角加载正则逆白化跨声道梯度方向：

$$\Delta\vec W_m(k)=\mu\bigl(\mathbf S_{XX}(k,m)+\delta\mathbf I_R\bigr)^{-1}\vec X_m^*(k)E(k,m).$$

MC-FDAF 的突出优势是**不改动扬声器播放音质**。在双声道互相关处于中等偏高（如 $|\rho|\approx 0.7$～$0.95$、矩阵满秩但病态）时，跨声道逆矩阵白化能显著加速多参考收敛，克服逐声道独立归一化停滞的问题。当归一化双声道互谱矩阵满足 $|\rho|=1$ 时，有一个方向失去激励。对角加载 $\delta\mathbf I_R$ 使求解保持有定义，但此时仍缺少辨识路径所需的信息，可进一步试验播放端去相关。

**播放端去相关预处理与时变全通滤波（TV-APF）。** 为在扬声器播出前主动打破跨声道线性依赖同时保持听感自然，工业界发展了四类预处理路线：

| 方法 | 做法 | 可能的副作用 | 验证方法 |
|---|---|---|---|
| 半波整流（half-wave rectification） | 各声道施加不同的轻微非线性（[Benesty et al., ICASSP 1997](https://www2.spsc.tugraz.at/people/franklyn/ICASSP97/pdf/scan/ic970303.pdf)） | 偶次谐波失真、音乐毛刺、声像偏移 | 同测参考相关矩阵条件数、单讲残余与主观音质 |
| 时变全通相位调制（TV-APF） | 各声道施加独立的慢变全通相位 | 调制过深时音乐长音出现颤音或声像游移 | 在语音与音乐材料上盲听，并检查跨节目留出残余 |
| 独立小频移 | 各声道施加方向或大小不同的微小频移 | 音乐和弦拍频或音高扰动 | 扫描移频量，比较可辨识性与可闻失真 |
| 心理声学掩蔽 / 低电平噪声注入 | 借助听觉掩蔽阈值叠加独立整形微噪或感知相位扰动 | 过量时安静段底噪抬升 | 按目标播放电平测条件数、底噪与盲听透明度 |

在兼顾高保真音乐的现代智能音箱与座舱系统中，**时变全通滤波（Time-Varying All-Pass Filtering，TV-APF；Ali, ICASSP 1998）**与结合人耳掩蔽特性的感知去相关（**Herre, Buchner & Kellermann, IEEE ICASSP 2007**）极具代表性。可以把全通滤波器想象成一只不改音量的“隐形移相器”：它对所有频率的幅度增益都严格等于 $1$，只悄悄转动相位；让左右声道各自的移相旋钮按不同节奏缓慢晃动，就能在不明显改变音色的前提下悄悄拆散两路参考的刚性绑定。

当左右声道满足固定卷积关系 $G_2(z)X_1(z)-G_1(z)X_2(z)=0$ 时，串入固定 LTI 全通滤波器 $A_1(z),A_2(z)$ 后，新参考 $\tilde X_r=A_r X_r$ 仍满足 $(G_2 A_2)\tilde X_1-(G_1 A_1)\tilde X_2=0$。如果该关系可由 AEC 的有限抽头表示，回归矩阵仍然秩亏。

反例取两路原本均为单位冲激，只给右路加固定全通延时 $z^{-2}$，AEC 每路仅用两个抽头。取 $n=0,1,2,3$，由当前和前一采样组成的四列 $[x_1[n],x_1[n-1],x_2[n],x_2[n-1]]$ 恰组成 $\mathbf I_4$。固定关系 $x_2[n]=x_1[n-2]$ 仍成立，但用到了两抽头模型之外的滞后。要判断可辨识性，应检查实际抽头数和回归矩阵。

将第 $r$ 声道的一阶实全通节系数缓慢调制为 $a_r[n]=a_{r,0}+\delta_r\sin(\Omega_{\mathrm{mod},r}n+\phi_r)\in(-1,1)$，其中 $\phi_r$ 是调制初相。两声道可以选用不同的调制频率，也可以采用相同频率并将调制相位差设为 $\pi$。固定该时刻系数时，极点为 $z=-a_r[n]$，频率响应为

$$\begin{aligned}
A_r(e^{\mathrm{j}\Omega_{\mathrm{d}}},n)
&=\frac{a_r[n]+e^{-\mathrm{j}\Omega_{\mathrm{d}}}}
       {1+a_r[n]e^{-\mathrm{j}\Omega_{\mathrm{d}}}},\\
\left|A_r(e^{\mathrm{j}\Omega_{\mathrm{d}}},n)\right|
&\equiv 1.
\end{aligned}$$

按标准 $z$ 变换记号令单位延迟算子 $u=z^{-1}=e^{-\mathrm{j}\Omega_{\mathrm{d}}}$（满足 $|u|=1$、$u^*=e^{+\mathrm{j}\Omega_{\mathrm{d}}}$），因实系数 $a_r[n]$ 满足 $|a_r+u|=|u(a_r u^*+1)|=|1+a_r u^*|=|1+a_r u|$，冻结系数后的幅频增益恒等于 $1$。

实际系数随时间变化时，系统不再具有单一 LTI 频响，仍可能产生调制侧带或声像微移，须控制调制速率和深度并试听。慢变系数 $a_r[n]$ 使左右声道相位差随时间滑移，能够打破固定 LTI 共线关系；是否形成**线性时变（LTV）满秩激励**仍须检查实际回归矩阵（五采样满秩复算见练习 [E06-30](#e06-30) 第 1 问）。

工程部署须守住一条基本原则：**去相关模块必须真正串入扬声器物理播放通路，且 AEC 参考取点必须设在去相关处理之后**。用四点正交序列即可验证反例：取 $\vec x=[1,1,-1,-1]^\top$ 与正交微扰 $\vec a=[1,-1,1,-1]^\top$，设真实路径为 $(0.8,0.2)$。

若左右扬声器真实播出 $\vec x$ 与 $\vec x+\vec a$，物理回声为 $\vec x+0.2\vec a$，满秩正规方程唯一解出真值 $(0.8,0.2)$；反之若扬声器仍播原始 $\vec x$、只在 AEC 内部参考私加 $\vec a$，物理回声实为 $\vec x$，同一个满秩矩阵虽算出零训练残差，解出的却是假路径 $(1,0)$，一换左右分离的节目便全盘漏出右声道回声。

<a name="sec-6-8"></a>

### 6.8 播放链参考取点与工业引擎闭环（WebRTC AEC3 / SpeexDSP）

前七节解决了“给定理想对齐参考后如何建模、更新与抑制回声”的算法核心；而在真实消费电子终端中，大量线上故障并非源于滤波公式本身，而是源于参考信号取错了系统节点、播放链增益与卷积顺序倒置，或异步缓冲队列欠载。本节把数字播放链取点规律与工业开源引擎（WebRTC AEC3、SpeexDSP）的协作闭环打通。

<a name="sec-6-8-1"></a>

#### 6.8.1 播放链参考取点（T1～T5）与时变增益顺序

在真实智能终端操作系统中，数字音频从应用程序生成到最终推动扬声器振膜，中间串着一条长长的音频渲染管线：

$$\begin{aligned}
&\text{应用音源}\longrightarrow\text{系统混音}
 \longrightarrow\text{均衡(EQ)}\\
&\quad\longrightarrow\text{动态压缩(DRC/AGC)}\\
&\quad\longrightarrow\text{Smart PA 冲程/热保护与防削顶限幅}\\
&\quad\longrightarrow\text{重采样/编解码}\longrightarrow\text{DAC}
 \longrightarrow\text{功放与扬声器}.
\end{aligned}$$

参考抽头（loopback tap）插在这条管线的哪一节，直接决定了自适应滤波器需要额外承担多少未知失配。凡是落在参考取点**之后**的固定、因果、线性时不变（LTI）且与麦克风处于同一同步采样时钟域的短滤波，理论上都可并入式(6-1)的等效线性路径 $h[\ell]$，尽管极端低音增强仍会恶化谱条件数。

但一旦取点之后还隔着其他应用提示音混音、DRC/AGC 时变增益包络、§6.3 讨论的 Smart PA 冲程/热保护限幅、数字硬削顶或异步蓝牙重采样，这些时变与非线性变换就会全部变成线性 FIR 无法拟合的模型失配。下表按从早到晚顺序对比五个典型取点节点（T1～T5）：

| 抽头点 | 位置 | 抽头之后的变换 | 主要风险 | 检查方法 |
|---|---|---|---|---|
| T1 应用层原始音源 | 应用输出 | 混音、系统音量及全部后处理 | 参考可能缺少其他应用声音和时变处理 | 切换音源、通知音和音量，观察参考是否同步变化 |
| T2 混音后、音效前 | 混音器输出 | EQ、AGC/DRC、Smart PA 保护限幅及后续处理 | 时变增益、保护滤波或限幅造成失配 | 分别旁路后处理，比较残余与路径估计 |
| T3 音效后、AGC 前 | 均衡后 | AGC/DRC 增益包络、Smart PA 保护与限幅 | 增益变化、冲程限幅和削波未进入参考 | 扫描播放电平并记录残余、削波和恢复过程 |
| T4 限幅后、编解码前 | Smart PA 保护与限幅器输出 | 重采样、编解码和传输链路 | 延迟抖动、丢帧或编码伪影 | 注入已知信号并记录端到端延迟分布和残余 |
| T5 最晚可用数字参考 | DAC 前的可访问节点 | DAC、功放、扬声器和声学路径 | 模拟与声学非线性仍不在参考中 | 作为候选基线，与 IV-sense 电压/电流参考及更早抽头对照 |

由此可得架构设计的优先准则：**在时钟同步且时间戳可靠的前提下，优先选择紧靠 DAC 之前的 T5（如芯片 I2S/TDM 硬件环回通道）作为 AEC 参考取点**，把混音、系统音量、EQ、DRC/AGC 与 Smart PA 保护限幅全部纳入已知参考；若模拟功放削顶显著，可进一步配合 §6.3 的 IV-sense 端子电压/电流环回。

图98把“参考取点早晚”与“大延迟预处理节省抽头预算”两件系统级大事画在同一张解剖图里：

![图98 回声大延迟、房间尾长与参考信号取点解剖](../figures/fig98_aec_delay_tail_tap.png)

结合图98的两个子图建立端到端链路直觉：

- **图98(a)**：对照物理播放—声学—采集链路上的两处取点——T2 / 取点 A 落在 `EQ / DRC / Smart PA` 之前，把非线性与时变增益全部推给自适应滤波器，容易导致收敛变差；T5 / 取点 B（推荐数字环回）位于 `EQ / DRC / Smart PA` 之后、`DAC + 功放` 之前，把数字后处理与保护限幅一并纳入已知参考，先经大延迟对齐补偿再送入自适应 AEC 滤波器；
- **图98(b)**：将等效回声路径冲激响应拆为两段——前约 $80\ \mathrm{ms}$ 为纯零死区（大延迟 $\tau_{\mathrm{bulk}}$），其后约 $130\ \mathrm{ms}$ 才是房间有效混响尾长 $L_{\mathrm{tail}}$。若不提前对齐，滤波器需消耗 $210\ \mathrm{ms}$ 抽头且前 $80\ \mathrm{ms}$ 白白浪费；完成大延迟补偿后，只需 $130\ \mathrm{ms}$ 抽头即可把全部算力花在真正的混响拖尾上。

**时变增益为何必须先进入参考，再经过声学路径？** 经常有工程师设想：“如果只能在音量滑块或 DRC 之前的 T2/T3 取早参考 $x[n]$，但系统能实时读到当前数字增益 $g[n]$，直接把早参考算出的回声预测 $\hat y_x[n]$ 在输出端乘上当前增益 $g[n]$，是否等价于晚参考？”

对着山谷喊两声就能想明白：先轻喊一声，一秒后再大喊一声，此刻从远处山崖折返到耳朵里的，仍是刚才那声轻喊的回音，而不是此刻大喊的音量；如果在滤波后统一乘上此刻的新增益，就等于强行把上一秒的轻回音也放大了。

用两步卷积代数就能算出精确偏差：**只要声学路径含非零延迟抽头且增益刚刚发生变化，“先滤波后乘当前增益”就会在每次音量变化边界处算错历史混响尾声。** 设同一采样时钟下，增益前的早参考为 $x[n]$，时变乘法增益为 $g[n]$，真正送往扬声器的晚参考为 $r[n]=g[n]x[n]$，固定因果 FIR 路径为 $h[\ell]$（$\ell=0,\ldots,L-1$）。真实回声 $y[n]$ 与“先滤波再后乘当前增益”的预测 $\hat y_{\mathrm{after}}[n]$ 写作：

$$\begin{gathered}
r[n]=g[n]x[n],\\
y[n]=\sum_{\ell=0}^{L-1}h[\ell]r[n-\ell],\\
\hat y_{\mathrm{after}}[n]=g[n]\hat y_x[n],\\
\hat y_x[n]=\sum_{\ell=0}^{L-1}h[\ell]x[n-\ell].
\end{gathered}\tag{6-33}$$

用式(6-33)第 2 行的真实回声减去第 3 行的后乘预测，逐延迟项合并同类项，便得到后乘支路的精确顺序残差 $e_{\mathrm{a}}[n]=y[n]-\hat y_{\mathrm{after}}[n]$：

$$\begin{aligned}
e_{\mathrm{a}}[n]
&=\sum_{\ell=0}^{L-1}h[\ell]\Delta g_{n,\ell}\,x[n-\ell],\\
\Delta g_{n,\ell}&=g[n-\ell]-g[n].
\end{aligned}\tag{6-34}$$

式(6-34)中的差值因子 $\Delta g_{n,\ell}=g[n-\ell]-g[n]$ 揭示了误差来源：零延迟直通项（$\ell=0$）满足 $\Delta g_{n,0}=0$，精确抵消；但所有延迟反射项（$\ell\ge 1$）在空气中传播的是 $\ell$ 拍之前以**旧增益 $g[n-\ell]$** 播出的声波，而后乘支路却一律拿**当前新增益 $g[n]$** 缩放。

因此每当音量滑块移动、DRC 起伏或 Smart PA 触发瞬态限幅改变 $g[n]$ 时，式(6-34)都会在随后整整 $L-1$ 个采样的混响记忆跨度内持续漏出非零残差（唯有增益恒定或 $L=1$ 无记忆单抽头时才为零）。

例如在一条 $100\ \mathrm{ms}$ 房间尾长上将音量翻倍，后乘支路会在切换后的整整 $100\ \mathrm{ms}$ 内持续泄漏回声；而播放停止后，未走完的 $100\ \mathrm{ms}$ 空气尾声又会令短窗检测器连续 $10$ 帧误报“仅近端”。真正无损的软件补偿应在进入自适应滤波器**之前**逐拍还原晚参考 $r[n]=g[n]x[n]$ 再写入卷积历史缓存，且停播后不宜提前清空历史缓存（五点手算见练习 [E06-26](#e06-26)，$16\ \mathrm{kHz}$ PCM 实测见练习 [E06-28](#e06-28)）。

为了用完整波形同时验证式(6-34)的增益顺序误差与 §6.4.1 的停播纯回声尾声，图69构造了一组 $16\ \mathrm{kHz}$ 冻结路径对照实验（完整解析均方与 PCM 核验见练习 [E06-28](#e06-28)）。

该实验以 $500\ \mathrm{Hz}$ 与 $730\ \mathrm{Hz}$ 双音为源，时长 $2.0\ \mathrm{s}$（$32000$ 点）并补 $100\ \mathrm{ms}$（$1600$ 点）静音尾；稀疏路径取 $h[0]=0.7,\,h[1600]=0.35$ 且全程冻结在真值；数字增益 $g[n]$ 在第 $1.0\ \mathrm{s}$（第 $16000$ 点）处由 $1$ 翻倍为 $2$。

![图69 已知增益的处理顺序与播放停止后的纯回声尾声](../figures/fig69_reference_timing.png)

结合图69的四个面板逐项对照上述机制：图69(a)画出当前增益 $g[n]$ 与延迟项增益 $g[n-1600]$ 在 $1.0$～$1.1\ \mathrm{s}$ 之间错开的 $100\ \mathrm{ms}$ 过渡带；图69(b)(c)对比切换窗（$100\ \mathrm{ms}$）与稳态窗（$600\ \mathrm{ms}$）的残差波形及均方功率——T5 晚参考残差恒为零，早参考因漏掉翻倍增益持续残留大误差，后乘支路则如式(6-34)预言在 $100\ \mathrm{ms}$ 记忆期内发生过渡泄漏、待两项增益齐平后才归零。

到 $2.0$～$2.1\ \mathrm{s}$ 停播尾窗内，图69(d)横轴标出十个 $10\ \mathrm{ms}$ 帧中心 $5$～$95\ \mathrm{ms}$（对应帧末样本 $32160$～$33600$）：虽然当前参考归零使短窗检测器连续十帧误判为“仅近端”（对应 §6.4.1 的帧级操作标签），保留完整历史缓存的晚参考滤波器仍将纯回声尾声精准抵消为零。

最后从端到端时延角度厘清两类系统边界：

- **远程全双工通话（端侧 AEC vs 云端 AES）**：AEC 在上行发送链路内部作数字波形相减；若外接无线音箱、HDMI 电视或云端服务器拿不到与本地麦克风同源时钟对齐的 T5 参考流，云端无法运行高精度线性自适应滤波，应在端侧就近完成硬件环回线性 AEC，云端仅补充声学回声抑制（AES）；
- **物理声波叠加的亚毫秒/短时延边界（ANC、ICC 与开放通透）**：主动噪声控制（ANC）依赖空气中反相声波实时抵消，受限于电子处理时延 $\tau_{\mathrm{elec}}\le\tau_{\mathrm{acoust}}-\tau_{\mathrm{sec}}$（通常仅亚毫秒级，与 $8\ \mathrm{ms}$ 分块 PBFDAF 的定量对比见练习 [E06-30](#e06-30) 第 2 问）；车载座舱通话增强（ICC）的 ITU-T P.1150 到达差与梳状陷波详见[第 11 章 §11.4](11_selection-guide.md#sec-11-4)，开放耳机通透（Hear-Through）的声学耦合分析详见[第 14 章 §14.10](14_spatial-wearable-arrays.md#sec-14-10)。

<a name="sec-6-8-2"></a>

#### 6.8.2 工业引擎闭环（WebRTC AEC3 / SpeexDSP）

回看 §6.5.2 中的图19(a)(b)，工业级全双工 AEC 围绕核心线性减法器串联了四项系统级模块：宏观纯延迟对齐（§6.4）、双讲与路径突变自适应控制（§6.4）、频域残余抑制 RES/NLP 与舒适噪声 CNG（§6.5.1）。硬件调校还应守住采集动态余量底线：若**采集侧**麦克风前置放大器或 ADC 因声压过大发生硬削顶（clipping），叠加在回声上的近端人声峰值已永久丢失，事后任何 RES 都无法恢复，应在软件侧挂接削顶标志以冻结更新并回退前端增益。

**WebRTC AEC3 核心架构与主/阴影双滤波器闭环。** 以公开的 WebRTC AEC3 架构为蓝本，外部宿主以 $10\ \mathrm{ms}$ 为单位送入音频，内部把连续样本重组为 $64$ 点块——之所以专门改成 $64$ 点而非直接用 $10\ \mathrm{ms}$ 的 $160$ 点，是因为 $64=2^6$ 为 $2$ 的整数次幂，对应的 $2N=128$ 点基-2 FFT 运算最快、内存对齐最规整。在 $16\ \mathrm{kHz}$ 最低子带上，每个处理块是 $4\ \mathrm{ms}$，两帧共 $320$ 点跨帧组成五个处理块。整套引擎围绕四组协同模块运转：

- **环形参考缓冲与两级延迟跟踪**：远端流先写入环形参考缓冲。外部延迟估计器运行 §6.4 所述的降采样匹配滤波器与滞后直方图聚合，动态校准缓冲读取偏移；内部滤波器分析器则追踪各采集通道主滤波器高通后冲激响应的主峰，将样本位置向下取整为 $64$ 样本块索引，用以按块对齐参考并辅助残余回声建模。
- **主滤波器与阴影滤波器的输出选择与复位**：主滤波器与阴影滤波器共用同一对齐参考，并行处理各采集通道的最低子带（$16\ \mathrm{kHz}$ 采样、名义带宽 $0$～$8\ \mathrm{kHz}$），按三条规则协作：

    1. **快慢增益分工**：前台主滤波器采用保守的误差谱受控步长，双讲期严密压低更新以保护近端语音；后台阴影滤波器采用激进类 NLMS 大步长，专门探测路径突变；
    2. **动态择优切换**：启用阴影输出时，引擎依据两路残差功率、采集功率与回声估计功率在主、阴影两路间择优输出，并用短交叉淡化消除切换咔哒声；
    3. **阴影纠偏复位**：当阴影滤波器的残差功率连续五块高于主滤波器时，系统直接把主滤波器系数拷回阴影滤波器，防止阴影在双讲期彻底跑飞（基于相干度的双向教学控制器复算见练习 [E06-30](#e06-30) 第 3 问）。

- **残余估计联动与双取点调试**：线性减法之后，引擎同时在线追踪子带与全带的线性抵消深度，并送入残余回声功率谱估计器——该估计综合了线性缩放 $|\hat Y|^2/\widehat{\mathrm{ERLE}}$、指数衰减晚期混响尾模型与播放饱和裕量，再驱动频域抑制增益与舒适噪声生成。

    工程集成时，播放帧与采集帧按各自到达时序送入引擎，宿主在采集处理前向引擎报告两侧缓冲总延迟，即播放提交到实际出声的等待时间加上采集到提交处理的等待时间；若超出 $0$～$500\ \mathrm{ms}$ 范围会被截断并告警。引擎默认使用内部估计对齐参考，仅在显式配置时才改用外部延迟。

    联调时建议同时导出线性段残差与后置抑制最终输出两个观测点，避免只盯着后置抑制压完后的波形调参；若接入多通道波束形成或 WPE 上游，同样遵循 §6.7.1 与[第 7 章 §7.6](07_wpe-dereverberation.md#sec-7-6) 的线性残差馈送与残余谱旁路原则。

**SpeexDSP 的学习率与异步欠载。** [SpeexDSP](https://gitlab.xiph.org/xiph/speexdsp) 采用交替无约束多延迟块频域滤波（AUMDF），通过对输出与估计回声功率谱变化的线性回归来估计回声泄漏，再用估计残余回声功率与总误差功率之比连续调节学习率，并由独立预处理器承接后置残余抑制（原理见 [Valin, 2007, §III-A](https://jmvalin.ca/papers/valin_tasl2007.pdf)）。

工程集成其异步播放/采集接口时常见一类假故障：若采集回调早于播放回调启动，或播放线程抖动导致参考队列欠载（underrun），异步封装会直接把未抵消的原始麦克风帧原样旁路吐出，且按单声道帧长排队、不适用于多通道交织流。上机联调前应先核对回调先后顺序、欠载计数，并向各物理声道注入**错开时刻**的单脉冲验证通道映射。需要查阅 WebRTC AEC3 与 SpeexDSP 的具体 C/C++ 文件路径、内部类名、API 签名与版本锚点时，请直接前往[AEC 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#aec)。

<a name="sec-6-9"></a>

### 6.9 全双工评测标准、验收矩阵与故障诊断

脱离通话状态、标准口径与双取点隔离，孤立报出的“某算法消了多少分贝”无法指导工程选型。本节统一建立 ITU-T 通信评测指标、双运行黑盒探针、产线验收矩阵与系统排障流程。

<a name="sec-6-9-1"></a>

#### 6.9.1 客观指标、ITU-T 全双工标准与双运行探针

**三大核心功率比指标：ERL、ERLE 与 SER。** 在同一有效统计窗口 $\mathcal W$ 内，分别用播放参考 $x[n]$、进入 AEC 前的真实回声分量 $y[n]$、近端目标语音 $s[n]$ 以及 AEC 输出端残留回声分量 $e_{\mathrm{echo}}[n]$ 定义三项基本物理指标：

$$\begin{aligned}
\mathrm{ERL}&=10\log_{10}\frac{\sum_{n\in\mathcal W}|x[n]|^2}
                            {\sum_{n\in\mathcal W}|y[n]|^2},\\
\mathrm{ERLE}&=10\log_{10}\frac{\sum_{n\in\mathcal W}|y[n]|^2}
                             {\sum_{n\in\mathcal W}|e_{\mathrm{echo}}[n]|^2},\\
\mathrm{SER}&=10\log_{10}\frac{\sum_{n\in\mathcal W}|s[n]|^2}
                            {\sum_{n\in\mathcal W}|y[n]|^2}.
\end{aligned}\tag{6-35}$$

逐项读清式(6-35)的工程含义与边界：

- **ERL（回声返回损耗，Echo Return Loss）**：衡量扬声器到麦克风的**物理声学隔离度**，在算法介入前就已决定。ERL 越高物理耦合越弱；紧凑智能音箱或手机免提在高音量下 ERL 可低至 $0$～$6\ \mathrm{dB}$ 甚至为负值，给后端算法留下极高压力；
- **ERLE（回声返回损失增强，Echo Return Loss Enhancement）**：衡量 AEC 算法自身贡献的回声衰减增益（分子须满足 $E_y>0$，静音窗不能强加小常数充数）。快速换算标尺：残余能量降至 $0.0063$ 对应 $\mathrm{ERLE}\approx 22.0\ \mathrm{dB}$，降至 $10^{-4}$（幅度 $1\%$）对应 $40\ \mathrm{dB}$。

    实录远端单讲（STFE）中环境底噪功率 $E_v$ 会垫高输出分母，形成实测读数的环境底噪上限；例如 $20\ \mathrm{dB}$ 信噪比下总功率比封顶约 $20.04\ \mathrm{dB}$（见练习 [E06-05](#e06-05)）。

    汇报时还须注明是整窗能量汇总还是逐块 $\mathrm{dB}$ 均值（两者差异可达 $10\ \mathrm{dB}$ 以上，见练习 [E06-18](#e06-18)）；在双讲（DT）区间，总输出理应保留近端人声 $s[n]$，混合输入与总输出的功率比并不等于 $\mathrm{ERLE}$；

- **SER（信号回声比，Signal-to-Echo Ratio）**：衡量双讲期间近端语音与进入 AEC 前真实回声的强弱比，越低（如 $-10$～$-20\ \mathrm{dB}$）代表近端越容易被强回声淹没。

**免提终端的回声损耗与双讲能力。** 远端单讲时，测量终端返回了多少播放回声。双讲时，还要分别测量发端、收端的话音衰减，以及远端听见的回声。工程评测流程见[第 10 章 §10.5](10_engineering-practice.md#sec-10-5)。

**加权终端耦合损耗（TCLw）**按 ITU-T G.122 的频率权重，衡量接收网络接口至发送网络接口的回声损耗。若参考取点、评分窗和信号增益一致，且忽略频率权重，整机回声损耗可用 $\mathrm{ERL}+\mathrm{ERLE}_{\mathrm{total}}$ 近似。远端单讲的限值随终端、频带和测量条件而定。例如 ITU-T P.1110（03/2017）第 11.11.1.1 条 中标称音量下的 $46\ \mathrm{dB}$ 是未加权 TCL 的要求。[P.340（05/2000）第 10.3.2.1 条](https://www.itu.int/rec/T-REC-P.340-200005-S) · [P.1110（03/2017）](https://www.itu.int/rec/T-REC-P.1110-201703-S)

**G.167 与 G.168 的适用范围。** G.167 曾规范声学回声控制器，撤销后第 1～5 条由 P.340（2000）承接，第 6 节由 G.161（2002）承接。G.168 面向数字网络回声消除器，例如电信网混合电路的阻抗失配所产生的回声。车载免提另有 P.1100、P.1110 等终端规范。[ITU-T G.167 撤销说明](https://www.itu.int/rec/T-REC-G.167) · [ITU-T G.168](https://www.itu.int/rec/T-REC-G.168)

下表按 P.340（05/2000）第 8.1 条表 4 和第 8.2 条，列出三个指标的独立分档。用大白话理解这三个数：$A_{H,S,\mathrm{dt}}$ 是我方插话时对方听我声音被误压轻了多少（越小越不吞字）；$A_{H,R,\mathrm{dt}}$ 是双讲时我方外放对方声音被连带压低了多少（越小越不发闷）；$\mathrm{TELR}_{\mathrm{dt}}$ 是双讲通话者回声响度评定值，数值越大，远端听见自己回声越轻。表中圆括号为开端点，方括号为闭端点。

| 双讲行为档 | 发端衰减范围（dB） | 收端衰减范围（dB） | $\mathrm{TELR}_{\mathrm{dt}}$（dB） |
|---|---:|---:|---:|
| 1（全双工） | $\le 3$ | $\le 3$ | $\ge 37$ |
| 2a（部分双工） | $(3,6]$ | $(3,5]$ | $[33,37)$ |
| 2b（部分双工） | $(6,9]$ | $(5,8]$ | $[27,33)$ |
| 2c（部分双工） | $(9,12]$ | $(8,10]$ | $[21,27)$ |
| 3（无双工能力） | $>12$ | $>10$ | $<21$ |

例如，关闭 AEC 时，收发电平可能几乎不变，但返回远端的回声仍很明显。项目验收应记录三个读数和规定测量条件，再按所选语音终端标准判定。ITU 已将 P.340（07/2026）列为现行预发布版，产品验收需核对适用版本的条文。[P.340（05/2000）第 8 条](https://www.itu.int/rec/T-REC-P.340-200005-S) · [P.340（07/2026）状态页](https://www.itu.int/rec/T-REC-P.340-202607-P)

**主观听测、POLQA 与 AECMOS。** 功率比无法反映音乐噪声或吞字。P.800 和 P.808 分别提供通用听测与众包听测方法。P.831 针对网络回声消除器，给出对话、边说边听与第三方监听等协议。P.832 描述免提终端的主观评估。房间免提测试应选用适用终端规范的工况。[ITU-T P.831](https://www.itu.int/rec/T-REC-P.831/en) · [ITU-T P.832](https://www.itu.int/rec/T-REC-P.832/en) · [第 10 章 §10.5](10_engineering-practice.md#sec-10-5)

另请注意，**ITU-T 已于 2024 年 1 月 5 日废止 P.862 系列（PESQ）**，并指向替代标准 **P.863 系列（POLQA）**（见 [ITU-T P.862 状态页](https://www.itu.int/rec/T-REC-P.862) 与 [ITU-T P.863](https://www.itu.int/rec/T-REC-P.863-201803-I)）。[ITU-T P.863.1](https://www.itu.int/rec/T-REC-P.863.1-201906-I) 要求具备时间匹配的独立干净参考语音，不能直接对无干净近端真值的实录双讲打分。没有独立干净近端参考时，仍可用 [AECMOS（Purin 等，ICASSP 2022，特征一节）](https://arxiv.org/html/2110.03010v3#S4.SS1) 估计质量。该模型输入远端播放参考、近端麦克风混合信号和回声消除后的输出，分别预测 $1$～$5$ 分的**回声退化维（Echo DMOS）**与**其他退化维（Other DMOS）**，发版签收再叠加真人双盲听测与下游 ASR 词错率（WER）。

**黑盒双讲近端保真度的定量测试：双运行差分增量探针。** 当无法打开商业/开源黑盒处理器 $A$ 的内部抽头、又要定量衡量它在双讲中是否损伤了近端语音时，可采用物理实验常用的“控制变量法”——**双运行差分增量检验**（见[双运行双讲保真测试脚本](../codes/chapters/ch06/aec_controlled_doubletalk.py)）：两次输入一模一样的回声基线，只改变“是否叠加已知近端语音 $s[n]$”这一个变量，再把两次输出相减，抵消掉公共背景后，剩下的差值就忠实暴露出近端语音被保留或损伤的程度。

具体操作分两步：固定同一播放参考 $x[n]$ 与仅含回声（及底噪）的基线麦克风输入 $d_0[n]$，两次均从全新初始状态启动处理器 $A$——首次输入 $d_0$ 得基线输出 $y_0=A(x,d_0)$，二次在固定区间 $W$ 内无削波叠加逐样本已知的近端测试波形 $s[n]$（$\sum_{n\in W}s^2[n]>0$）得 $y_1=A(x,d_0+s)$（此处 $y_0,y_1$ 为黑盒处理器输出，区别于式(6-1)的真实回声 $y[n]$）。

先用独立的全零参考单样本脉冲测出并补偿处理器 $A$ 的**固有分块管线延迟**——例如 WebRTC AEC3 导出线性段固有延迟 $64$ 样本、最终段 $128$ 样本，漏补延迟会让无损信号因错位点积算出接近零的虚假增益——再按原下标定义输出增量 $\Delta[n]$、投影增益 $g_\Delta$ 与相对平方误差 $E_\Delta$：

$$\begin{aligned}
\Delta[n]&=y_1[n]-y_0[n],\\
g_{\Delta}
&=\frac{\sum_{n\in W}\Delta[n]s[n]}
       {\sum_{n\in W}s^2[n]},\\
E_{\Delta}
&=\frac{\sum_{n\in W}(\Delta[n]-s[n])^2}
       {\sum_{n\in W}s^2[n]}.
\end{aligned}\tag{6-36}$$

若处理器在 $W$ 内对近端严格直通且自适应轨迹未受 $s[n]$ 扰动，则 $\Delta[n]\equiv s[n]$，即 $g_\Delta=1, E_\Delta=0$；一般情形下满足毕达哥拉斯正交下界 $E_\Delta\ge(g_\Delta-1)^2$（推导见练习 [E06-20](#e06-20)）。评估时应将 $(g_\Delta,E_\Delta)$ 成对读取，并补做“全零参考空白对照”以剥离内置直流高通或预加重带来的固定形变。

<a name="sec-6-9-2"></a>

#### 6.9.2 测试覆盖与产线回归矩阵

一套严谨的产品级 AEC 验收报告须同时交出三张成绩单：**远端单讲双取点分离汇报**（同时测线性段与最终输出，防止激进静音掩盖线性失配）、**路径突变重收敛动态**（规定物理扰动动作，记录恢复时长与达标率），以及**多 SER 梯度双讲双向平衡**（同步考核回声泄漏、近端保真与 $A_{H,S,\mathrm{dt}}$）。下表给出覆盖全场景的验收矩阵（C1～C13）：

| # | 测试项 | 条件 | 记录结果 | 阈值来源 |
|---|---|---|---|---|
| C1 | STFE 收敛后线性段 ERLE | 远端单讲，排除初始收敛段 | 均值或分位数、统计窗口、输入与线性输出取点 | 目标设备线性段基线 |
| C2 | STFE 最终输出与 TCLw | 与 C1 使用同一录音 | 最终残余、TCLw、AECMOS 回声维和听测结果 | 目标终端标准的适用版本和测量条款，或项目目标 |
| C3 | 初始收敛 | 规定冷启动状态和播放材料 | 从播放开始到达到项目基线的时间分布 | 交互延迟与任务要求 |
| C4 | 路径突变重收敛 | 规定移动、遮挡或设备切换动作 | 恢复时间、成功比例和暂态最大残余 | 目标场景允许的中断时间 |
| C5 | 双讲语音质量与收发衰减 | 规定 SER、说话人和双讲序列 | 近端质量、收发双讲衰减、$\mathrm{TELR}_{\mathrm{dt}}$ 与内容保持 | 所选标准的测量条款或听测基线 |
| C6 | 双讲回声泄漏 | 与 C5 同一批样本 | AECMOS 回声维及真人听测 | 固定模型版本和听测协议 |
| C7 | STNE 近端损伤 | 近端单讲，AEC 开关对照 | 频谱、客观质量、下游任务与听测差异 | 旁路基线和允许损伤 |
| C8 | 沉默期稳定性 | 覆盖项目最长空闲段并在期间改变路径 | 系数漂移及重新播放后的恢复过程 | 最长会话和使用状态 |
| C9 | 非线性与 Smart PA 播放 | 覆盖高播放电平、低频冲程与保护限幅（含双讲） | 线性段残余、最终残余和近端损伤 | 设备声学过载与音质要求 |
| C10 | 时钟偏移（SRO） | 覆盖实际播放与采集时钟域及最长会话 | 延迟漂移、重采样状态和残余趋势 | 时钟规格和最长运行时间 |
| C11 | 输出切换与丢帧 | 执行目标系统支持的切换和故障注入 | 延迟重搜、恢复时间和音频连续性 | 交互与通话连续性要求 |
| C12 | 行业认证条款 | 按所选标准及 profile 生成条件 | 标准要求的指标和统计过程 | 所选标准的明确版本与条款 |
| C13 | 下游任务 | AEC 旁路与启用使用同一批输入 | 唤醒、识别或通信任务的差异 | 任务基线与允许退化 |

针对固件每日构建与产线抽检，可从 C1～C13 中提炼七项快速冒烟回归（A1～A7）：

| # | 回归项 | 快速方法（对应全量项） | 判定依据 |
|---|---|---|---|
| A1 | 参考取点核查 | 切音源/音量/DRC/Smart PA 核对信号图（对应 C9） | 锁定 T5 晚节点并同步反映播放变化 |
| A2 | 延迟与切换覆盖 | 查延迟日志并注入抖动/切路（对应 C10–C11） | 搜窗与抽头跨度留有因果裕量 |
| A3 | STFE 双取点 | 固定单讲录音分别测线性段与最终输出（对应 C1–C2） | 两节点分别达基线与 TCLw 门槛 |
| A4 | 双讲双向回归 | 版本化双讲集同测近端与回声（对应 C5–C6） | 衰减分级、泄漏与权重稳定均达标 |
| A5 | 路径突变恢复 | 执行可重复遮挡或移动动作（对应 C4） | 限期内恢复至基线并报失败率 |
| A6 | 真人盲听抽检 | 按预定义样本量与随机化协议盲听（对应 C12） | 按协议统计判据签收 |
| A7 | 自动指标趋势 | 固定模型、二进制与语料集（对应 C13） | 仅作版本回归，阈值由人工复核标定 |

<a name="sec-6-9-3"></a>

#### 6.9.3 故障诊断与常见工程误区

现场遇到“回声消不干净或双讲吞字”，先执行**四步排查顺序**：（1）核查参考取点是否位于混音、EQ、DRC 与 Smart PA 保护之后（T5 原则）；（2）注入延迟阶跃核查纯延迟是否落在因果抽头 $[0,L-1]$ 内且长通话无 SRO 漂移；（3）检查 ADC/功放是否削顶并核对双讲期线性抽头稳定性；（4）排除上述系统硬伤后，再锁定同录音与双取点横向比较算法。下表汇总八类典型故障（D1～D8）：

| # | 征兆 | 量测 | 工具/信号 | 判断依据 |
|---|---|---|---|---|
| D1 | ERLE 低于项目基线 | 参考与真实播放是否一致 | 对比参考与实际播放内容；查 T1～T5 取点 | 改变音源、音量、DRC 或 Smart PA 保护时参考须同步反映 |
| D2 | ERLE 不再上升 | 延迟失配或非因果 | 互相关峰、图26(a)与延迟估计日志 | 先核总延迟搜窗与参考缓存，再核对齐后完整路径非零区间落在 $[0,L-1]$ |
| D3 | 双讲后恢复慢 | 自适应控制与门控 | DTD 判决、步长、主/阴影切换与路径失配日志 | 恢复过程相对同设备单讲基线无异常停滞或锁死 |
| D4 | ERLE 随播放电平出现平台 | 非线性占比 | 多档播放电平的 ERLE 与谐波失真对比 | 电平降低后残余非线性同步减小，对照图27机制 |
| D5 | 断续/闷罐/背景声消失 | RES/NLP 过度抑制 | 旁路 RES；有干净近端参考时测 P.863，无真值时看 AECMOS Other 维、盲听与任务指标 | 旁路后近端改善 → 抬高增益地板 $G_{\min}$ 或收紧过减因子 $\alpha$ |
| D6 | 沉默段背景突变 | CNG 频谱与电平 | 沉默段频谱与真实底噪对照 | 按式(6-12)核对 $\hat\Phi_{vv}$ 跟踪速度与频带颜色，结合盲听调节 |
| D7 | 长通话逐渐变差 | 采样率偏移（SRO）累积漂移 | 覆盖最长目标会话的延迟估计曲线 | 残余速率差须经 SRC 跟踪消除，满足相干性与任务要求 |
| D8 | 切歌或切设备后失效 | 延迟突变或异步欠载 | 对齐切换事件的 ERLE、延迟轨迹与队列欠载计数 | 在规定时间内完成延迟重搜并确认无异步旁路欠载 |

**采样率偏移（SRO）的累积账本。** 当外接 USB 扬声器与内置麦克风分属两颗独立晶振、存在 $10\ \mathrm{ppm}$（$10^{-5}$）频差时，在 $16\ \mathrm{kHz}$ 采样率下每秒错开 $0.16$ 个采样，持续开会 $1$ 小时累积滑移高达 $576$ 个采样（$36\ \mathrm{ms}$）。整数延迟跳跃重搜无法消除帧内持续旋转的相位斜率（见练习 [E06-15](#e06-15)），跨时钟域长通话须在软件层实时估计 SRO 并驱动分数延迟异步重采样（SRC）；硬件设计让 DAC 与 ADC 共用同一主时钟（MCLK/BCLK）则可从物理源头根除 SRO。

结合 D1～D8，工程联调中最需警惕**六项跨节高频误区**：早取参考绕开后处理与 Smart PA 保护（§6.8.1 / D1）、拿双讲期总功率比充当 $\mathrm{ERLE}$（§6.9.1）、远端静音期不加门控诱发权重游走与协方差膨胀（§6.6.4 / C8）、在高速切换的自适应波束后放单路 AEC（§6.7.1）、面对扬声器削顶平台盲目拉长线性抽头（§6.3 / D4），以及发版签收脱离 A3/A4 双取点与 A6 盲听仅看自动均分。

<a name="sec-6-9-4"></a>

#### 6.9.4 代码与开源实现指引

本仓库以纯 NumPy 提供了与本章推导一一对应的透明教学实现，均位于[第 6 章代码目录](../codes/chapters/ch06/)。

核心数值核按主题分模块组织，涵盖基础时域与频域滤波：[时域 NLMS 与 ERLE 核](../codes/chapters/ch06/core/aec.py)、[分区频域 PBFDAF 核](../codes/chapters/ch06/core/aec_partitioned.py)、[两带 Haar 子带核](../codes/chapters/ch06/core/aec_subband.py)、[比例更新 IPNLMS 核](../codes/chapters/ch06/core/aec_ipnlms.py)以及[仿射投影 APA 核](../codes/chapters/ch06/core/aec_affine_projection.py)。

进阶状态估计与工程组件包括[全矩阵 RLS 核](../codes/chapters/ch06/core/aec_rls.py)、[Joseph 形式矩阵卡尔曼核](../codes/chapters/ch06/core/aec_kalman_matrix.py)、[四状态 NCC 双讲检测核](../codes/chapters/ch06/core/double_talk.py)、[参考增益与尾声模型核](../codes/chapters/ch06/core/reference_timing.py)以及[Legendre 非线性与 TV-APF 核](../codes/chapters/ch06/core/nonlinear_and_stereo.py)。

编写流式分块 AEC 时需要遵守一条基本状态纪律：**跨块续算不能只保存滤波器权重，还必须同步保留上一块末尾的 $L-1$ 个参考历史采样**。以[流式分块一致性演示](../codes/chapters/ch06/aec_streaming_demo.py)的两抽头冻结验证（$h=[0.5,0.25]$、$x=[1,2,3,4]$、$\mu=0$）为例：在第 $n=2$ 拍，真实回声为 $y[2]=0.5\times 3+0.25\times 2=2.0$。

若在两块边界处只继承权重而将参考历史清零，第二块首拍预测值会变成 $\hat y[2]=0.5\times 3=1.5$，因漏算历史项 $h[1]x[1]=0.25\times 2=0.5$ 而产生 $0.5$ 的虚假残差。完整维护滤波器的参考历史缓存即可保证任意切块与整段处理逐位一致。

关于第三方工业开源实现——包括 SpeexDSP、WebRTC AEC3 实录对比实验，以及 DTLN-aec、NKF、Meta-AF 与端到端神经自适应控制等前沿仓库的逐文件源码导航、接口差异与复现命令——请集中查阅[AEC 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#aec)与[工业部署研究手册](../codes/chapters/ch00/research/03_industrial_deployment.md)。

对任何待接入实机的 AEC 模块，高效的台架准入测试是锁定同一配对语料，依次扫过**正常配对、固定延迟注入、参考短暂丢块、声学路径突变**四种工况，同步落盘线性回声副本、线性残差、后置抑制最终输出与门控日志四条轨迹。

**本章小结与插图索引。** 本章先沿主干贯通线性回声模型、NLMS/PBFDAF、扬声器非线性与 Smart PA 取点、延迟对齐与双讲控制、RES/CNG 与学习型混合 AEC（§6.1～§6.5），再展开高阶线性自适应、阵列/立体声去相关、播放链取点与工业闭环及全双工验收排障（§6.6～§6.9）。全章 16 幅插图的集中索引与配套音频目录请见[导读首页插图地图](00_overview.md)与[练习及音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

<a name="sec-6-10"></a>

### 6.10 概念自测与精选练习

**概念自测题**聚焦物理机理与工程架构辨析；建议先合上正文独立作答，再对照下方解析逐题自检，定量数值复算见后文 `E06-01`～`E06-32`：

1. 默写麦克风观测三项模型式(6-1)，说明每个符号的物理含义、AEC 的核心目标，以及数字波形相减（AEC）与空气中的声波叠加（ANC / 车载 ICC）的本质差异。

2. 简述从瞬时平方误差 LMS 到能量归一化 NLMS 式(6-3)的三步物理思路，并区分因果系统中的“先验残差”与代数检验用的“后验残差”。

3. 阐述步长 $\mu$ 的速度—稳态失调折中及充分激励（persistent excitation）的物理含义：为何稳态单音参考无法唯一辨识多抽头回声路径？

4. 说明分区块频域自适应滤波（PBFDAF）中路径总长 $L$、新块长度 $N$、分区数 $P=L/N$ 与 FFT 点数 $2N$ 的配合关系：为何前半块来自历史缓存不增加凑块等待延迟，且必须区分“预测端舍弃不属于当前块的前半块”与“梯度约束端将候选权重后半块清零”？

5. 解释为何临界采样子带（或无重叠短窗变换）中的单拍奇数延迟路径会产生跨子带耦合项，以及现代子带 AEC 如何通过过采样滤波器组或 NSAF 规避该瓶颈。

6. 对照图27(a)(b)，用子空间正交直觉解释扬声器非线性残差平台从何而来，并说明广义 Hammerstein 模型为何优先选用正交 Legendre 多项式基而非原始幂级数基 $\{x, x^3, x^5\}$，以及 Smart PA 冲程与热保护限幅为何要求参考取点后移。

7. 写出 Geigel 双讲判据的参考滑窗峰值定义式(6-9)，解释为何 $T=0.5$ 的电话线路假设不能照搬到房间声学免提终端，并说明向量型 Benesty NCC 及其工程递推式(6-10)为何需要截断保护。

8. 对比双讲期“二值硬冻结”“连续软步长缩减（如频域卡尔曼增益门控）”与“主/阴影双滤波器协同”各自的利弊。

9. 在极低信回比（如 $\mathrm{SER}=-20\ \mathrm{dB}$）的双讲时频格上，对比“前置线性回声波形相减”与“混合信号乘实数标量增益”对局部信回比的不同物理作用。

10. 针对多麦克风阵列与 AEC 的三种级联顺序（AEC→BF、BF→AEC、GEIC）各归纳一句核心选型准则，并解释立体声多参考 AEC 中频域正则化（MC-FDAF）与时变全通去相关（TV-APF）的互补关系。

11. 在数字播放链路上依次标出抽头点 T1～T5，说明为何优先锁定紧靠 DAC 之前的 T5 晚参考，并从卷积记忆角度解释为何“先对早参考滤波、再在输出端乘当前音量增益 $g[n]$”会在音量变化边界处产生过渡泄漏。

12. 写出频域残余回声抑制（RES）的维纳增益与舒适噪声生成（CNG）谱整形合成方程式(6-12)，说明过减因子 $\alpha$、最小增益地板 $G_{\min}$ 与 CNG 功率连续性项各自的作用，并简述它们如何与工业引擎的环形参考缓冲、匹配滤波延迟估计及主/阴影双滤波器协同工作。

13. 区分客观 $\mathrm{ERLE}$、真人主观 MOS 与自动打分器 AECMOS 各自衡量的维度，说明为何环境底噪会限制单讲实测读数上限、而双讲总输出功率比并不等于 $\mathrm{ERLE}$。

14. 分别解释 $\mathrm{ERL}$、$\mathrm{TCLw}$ 和 $\mathrm{SER}$ 的测量对象。只看收发衰减会漏掉哪种双讲问题？$\mathrm{TELR}_{\mathrm{dt}}$ 可补充什么证据？说明 G.167 与 G.168 的适用范围，以及回归 A3 的线性段和最终段取点与 A4 的双向测试各检查什么。

以下为上述 14 道**概念自测题的参考解析**：

1. 式(6-1)写作 $d[n]=s[n]+(x*h)[n]+v[n]$：$d[n]$ 为麦克风混合采样，$s[n]$ 为待无损保留的近端人声，$x[n]$ 为已知播放参考，$h[\ell]$ 为等效线性回声路径，$v[n]$ 为环境与电路底噪。AEC 在上行数字链路内减除估计副本 $\hat y[n]$ 以阻止回声传回远端，不会消除本地空气中的外放声波；ANC 通过空气中的声波叠加抑制噪声，ICC 则通过叠加强化语音；前者受主次声路飞行时差制约，后者须控制监听位置强化首波与自然直达首波的到达差（ITU-T P.1150 要求小于 $15\ \mathrm{ms}$，见 §6.1.1）。

2. 先对瞬时平方误差 $J[n]=e^2[n]$ 关于权重求负梯度得 LMS 更新方向 $e[n]\vec x[n]$；再引入步长推进系数；最后除以当前参考滑窗能量 $\|\vec x[n]\|^2+\varepsilon$ 抵消输入幅度平方的尺度敏感性，从而导出式(6-3)。先验残差用更新前旧权重计算，是实时系统真正送往下游的因果输出；后验残差用更新后新权重回看同一拍输入，仅用于检验单步一维正交投影的收缩幅度（见 §6.1.2）。

3. 调大 $\mu$ 可缩短冷启动与路径突变重收敛时间，但会把更多观测底噪与双讲漏检语音写进权重、抬高稳态失调。单拍更新仅修正沿当前 $\vec x[n]$ 的一维分量；稳态实正弦单音的任意滞后序列仅张成二维子空间（$\operatorname{rank}(\mathbf R_{xx})=2$），当 $L\ge 3$ 时正规方程欠定奇异，零空间内隐藏的抽头误差一旦遇到宽带语音激励便会暴露为严重回声泄漏（见 §6.1.2、算例 6-5）。

4. 将长 $L$ 路径均分为 $P=L/N$ 个长度为 $N$ 的分区，每次凑齐 $N$ 个新采样即与已到齐的上一块 $N$ 点历史拼成 $2N$ 点做 FFT，因此算法凑块等待仅由新块长 $N/f_s$ 决定。前向预测时，前 $N$ 点对应历史半块，其中一部分还可能带有折回项。舍弃这半块，只留后 $N$ 点计算有效残差（计算误差谱前再给前半块补零）；反向更新时，若采用严格受约束 PBFDAF，还须将候选权重 IFFT 回时域并把后 $N$ 个非法延迟位清零，防止相邻分区重复表达同一物理时延（见 §6.2.1～§6.2.2）。

5. 临界下采样破坏了移不变性，奇数样本延迟会颠倒多相奇偶对齐并跨越块边界，使输出子带同时依赖同带与邻带输入；强行丢弃非对角交叉项会导致混叠无法抵消。现代工程方案或采用阻带高衰减的过采样滤波器组压低交叠混叠，或采用 NSAF 仅借子带白化误差更新单一全带时域抽头向量（见 §6.6.1）。

6. 图27(b)中的 $\tanh$ 饱和曲线相对线性割线具有非零曲率，对连续语音激励会产生正交于历史参考线性张成空间的高次谐波与互调分量，故线性抽头即使收敛到最优投影也无法消除该正交残差，形成图27(a)的水平平台。广义 Hammerstein 模型中原始奇次幂基 $\{x,x^3,x^5\}$ 在 $[-1,1]$ 上呈 Hilbert 型病态，改用正交 Legendre 多项式可剥离低阶共线投影、大幅压低条件数。Smart PA 的振膜冲程与音圈热保护限幅会实时引入时变高通与非线性削峰，唯有将参考取点移至保护之后（或采用 IV-sense 端子电压/电流环回）才能防止线性路径失配发散（见 §6.3）。

7. 参考滑窗峰值为 $M[n]=\max_{0\le\ell<L}|x_a[n-\ell]|$。电话网混合线圈通常提供至少 $6\ \mathrm{dB}$ 回声损耗，但房间多径同相叠加易令单讲 $|d|/M>0.5$ 误报冻结，强隔音下轻声插话又易漏检。向量型 Benesty NCC 利用白化二次型汇总整条多抽头路径的真实回声功率；其工程递推式(6-10)用当前权重 $\hat{\vec w}[n]$ 替代 $\mathbf R_{xx}^{-1}\vec r_{xd}$，在冷启动未收敛或路径反相突变时 $\hat{\vec r}_{xd}^\top\hat{\vec w}$ 可能越出 $[0,\hat\sigma_d^2]$ 甚至为负，故须施加 $[0,1]$ 钳位保护与能量门控（见 §6.4）。

8. 二值硬冻结能干脆切断已检出双讲期的梯度污染，但把路径突变误判为双讲时会锁死滤波器；连续软步长（如频域卡尔曼增益随 $\Psi_m$ 抬升自动收缩）过渡平滑，但依赖噪声方差估计精度；工业系统常叠加保守主滤波器与激进阴影滤波器双向择优协同，兼顾双讲稳健性与突变快速重捕获（见 §6.4、§6.8.2）。

9. $\mathrm{SER}=-20\ \mathrm{dB}$ 时回声功率是近端人声的 $100$ 倍。相位对齐的线性波形减法（如 $\hat Y=0.9Y$ 留下 $0.1Y$）直接剥离绝大部分回声波形而不触碰近端语音 $S$，将该格局部信回比提升 $20\ \mathrm{dB}$ 至 $0\ \mathrm{dB}$；而无波形参考的实数标量增益乘法 $g(S+Y)$ 会将同一时频格内的语音与回声按同比例衰减，无法改善该格内部的局部信回比（见 §6.5.2）。

10. **AEC→BF** 让每麦物理路径与后端自适应波束解耦，算力允许时优先采用且全阵列共享参考 FFT。**BF→AEC** 仅跑单路滤波，但波束跳变会令等效路径 $H_{\mathrm{eff}}$ 突变。**GEIC** 联合优化，状态维度最高。立体声中，MC-FDAF 可正则化病态的跨声道互谱矩阵。回归矩阵秩亏时，可试验播放端去相关，包括时变全通，随后按实际抽头数检查秩（见 §6.7）。

11. T1 位于应用音源出口，T2 位于混音后、EQ 前，T3 位于 EQ 后、DRC/AGC 前，T4 位于 Smart PA 保护与防削顶限幅后、编解码前，T5 位于紧贴 DAC 前的最晚同步数字环回节点。优先选 T5 可将混音、音量、DRC 与 Smart PA 保护全部纳入已知参考；若只在早参考滤波输出端后乘当前增益 $g[n]$，延迟抽头（$\ell\ge 1$）本应携带历史增益 $g[n-\ell]$ 却被错乘 $g[n]$，必在混响记忆跨度内漏出式(6-34)的差值残差（见 §6.8.1）。

12. 式(6-12)给出 $G_{\mathrm{RES}}(k,m)=\max\bigl(G_{\min},\,1-\alpha\hat\Phi_{e_{\mathrm{res}}}/\hat\Phi_{ee}\bigr)$ 与 $\hat S_{\mathrm{out}}=G_{\mathrm{RES}}E+\sqrt{\max(0,1-G_{\mathrm{RES}}^2)\hat\Phi_{vv}}\,U$。过减因子 $\alpha\ge 1$ 加强保守估计下的残余压制，地板 $G_{\min}$ 防止过度裁剪与音乐噪声，CNG 项按 $1-G_{\mathrm{RES}}^2$ 补足被压低的平稳底噪以保持输出背景功率连续。在 WebRTC AEC3 闭环中，远端经环形参考缓冲与降采样匹配滤波完成宏观延迟对齐，由主/阴影双滤波器产出线性残差后，再交由在线 ERLE 与晚期混响残余估计器驱动频域抑制增益与 CNG 输出平滑全双工语音（见 §6.5.1、§6.8.2）。

13. $\mathrm{ERLE}$ 度量单讲回声分量的客观能量衰减比；主观 MOS 度量真人双盲听感自然度；AECMOS 由远端播放参考、近端麦克风混合信号和增强输出预测两个退化维度的分数。实录远端单讲中环境底噪 $E_v$ 垫高输出分母，形成实测读数的环境底噪上限；而双讲期总输出理应保留近端语音，混合输入与总输出功率比并不等于 $\mathrm{ERLE}$（见 §6.9.1）。

14. 式(6-35)中的 $\mathrm{ERL}$、$\mathrm{ERLE}$、$\mathrm{SER}$ 分别衡量通路隔离、回声消除增量、近端与回声的功率比。$\mathrm{TCLw}$ 是频率加权的终端损耗，单讲要求取决于目标终端。双讲需检查收发话音衰减和 $\mathrm{TELR}_{\mathrm{dt}}$。G.167 原属声学回声控制器，已由 P.340 与 G.161 承接相关条款。G.168 面向数字网络回声消除器。A3 复核远端单讲的线性段和最终段，A4 检查双讲时的衰减、回声泄漏和权重稳定性。详见 [§6.9.1](#sec-6-9-1) 和 [§6.9.2](#sec-6-9-2)。

本章有 **32 道可运行或手算的练习**（E06-01～E06-32）。初读时先算 E06-01～E06-05，核对路径长度、冻结和回声测量。学到相应段落后，再做第一轨的其余题目。

| 练习层级 | 题号范围 | 核心训练主题 |
|---|---|---|
| **第一轨练习** | `E06-01`～`E06-07`、`E06-11`、`E06-14`～`E06-18` | 抽头和激励、双讲冻结、相位与非线性、延迟、参考断流和能量评分 |
| **第二轨与综合练习** | `E06-08`～`E06-10`、`E06-12`～`E06-13`、`E06-19`～`E06-32` | 比例更新、RLS、子带和多参考用到 [§6.6](#sec-6-6) 或 [§6.7.2](#sec-6-7-2)。其余题涵盖 APA、近端保真、非线性基函数、卡尔曼软门控与舒适噪声 |

配套复算脚本分布于跨章入口的[增强基础练习集](../codes/chapters/ch00/cross_chapter/exercises_enhancement.py)（`E06-01`～`E06-06`）、[单步更新与正交练习集](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py)（`E06-11`），以及本章的[算法极小算例脚本](../codes/chapters/ch06/aec_algorithm_minicases.py)（`E06-07`）与[进阶自适应练习脚本](../codes/chapters/ch06/aec_advanced_exercises.py)（`E06-08`～`E06-10`）。

其余进阶题由[第 6 章综合实验脚本](../codes/chapters/ch06/chapter06_experiments.py)（`E06-12`～`E06-20`、`E06-26`～`E06-27`、`E06-29`～`E06-32`）、[仿射投影演示脚本](../codes/chapters/ch06/aec_affine_projection_demo.py)（`E06-21`～`E06-24`）及音频生成脚本（`E06-25`、`E06-28`）复核；完整音频目录见[练习及音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

<a id="e06-01"></a>

#### E06-01：脉冲是否能让全部抽头收敛？

取参考序列 $x=[1,0,0]$、麦克风无噪回声 $d=[0.8,-0.2,0.1]$，设 $L=3$ 抽头、全零初值、步长 $\mu=0.5$、$\varepsilon=0$（滑窗全零时跳过更新）。逐样本写出回归向量、先验残差与最终抽头。

**参考答案**：三拍回归向量依次扫过三个标准正交基 $[1,0,0]^\top,[0,1,0]^\top,[0,0,1]^\top$；由于每一拍更新只改刚滑过的那一个抽头，不影响后续抽头的初值零，三拍先验残差依次仍为 $0.8,-0.2,0.1$，跑完三拍后的最终抽头停在 $[0.4,-0.1,0.05]^\top$，恰好只有真实路径的一半。注意第 $1,2$ 拍当前参考采样虽已为零，但历史滑窗非零故更新照常推进；直至第 $3$ 拍起整个回归向量归零才停更。这说明自适应收敛不仅要求输入张满全部抽头方向，还要求各方向持续重复激励。

<a id="e06-02"></a>

#### E06-02：两点延迟能由两抽头表示吗？

取单脉冲参考 $x=[1,0,0,0]$ 与纯两拍延迟回声 $d=[0,0,1,0]$，零初值、$\mu=1$（非零能量窗取 $\varepsilon=0$，零能量窗跳过更新）。对比 $L=2$ 抽头与 $L=3$ 抽头（均采用当前样本在前的回归向量）跑完四拍后的最终权重。

**参考答案**：$L=2$ 抽头仅覆盖时延 $0$ 和 $1$；当第 $n=2$ 拍真实回声 $d[2]=1$ 终于到达时，两抽头参考窗 $[x[2],x[1]]^\top=[0,0]^\top$ 已经滑空归零，全程零更新，残差原封不动漏出 $[0,0,1,0]$。

改用 $L=3$ 抽头后，$n=2$ 时的回归向量 $[0,0,1]^\top$ 恰好接住延迟脉冲，一步更新学出真值 $[0,0,1]^\top$。因为因果算法先输出先验残差、后更新权重，首次脉冲当拍的先验残差仍为 $1$，下一拍起再有脉冲到来才能完全抵消（相关排障另见 [Speex 手册](https://www.speex.org/docs/manual/speex-manual/node7.html)）。

<a id="e06-03"></a>

#### E06-03：双讲冻结保护了什么？

令参考 $x=[1,1,1,1]$、麦克风观测 $d=[1,1,2,2]$（真实单抽头回声路径恒为 $1$，后两拍叠加了幅度为 $1$ 的近端信号），单抽头初值 $\hat w_0=0.9$，步长 $\mu=0.5$、$\varepsilon=0$。对比后两拍冻结更新与继续更新的权重轨迹，并计算前两拍远端单讲段的 $\mathrm{ERLE}$。

**参考答案**：前两拍单讲更新依次将权重从 $0.9$ 推向 $0.95$ 与 $0.975$（先验残差分别为 $0.1$ 与 $0.05$）。后两拍若启动双讲冻结，权重稳在 $0.975$，双讲期输出残差 $[1.025,1.025]$ 完好保留了幅度为 $1$ 的近端信号；若失控继续更新，后两拍权重会被近端信号拉偏至 $1.4875$ 与 $1.74375$，严重偏离真值 $1$。仅在单讲前两拍统计能量：回声均方为 $1$，先验残差均方为 $(0.1^2+0.05^2)/2=0.00625$，得 $\mathrm{ERLE}=10\log_{10}(1/0.00625)\approx 22.04\ \mathrm{dB}$。

<a id="e06-04"></a>

#### E06-04：相减为什么反而更响？

在单个频点上，设真实回声为非零复数 $Y$，估计副本幅度完全准确但带有相位误差 $\phi$，即 $\hat Y=e^{\mathrm{j}\phi}Y$。分别计算 $\phi=0^\circ,60^\circ,180^\circ$ 时残余回声功率与原回声功率之比及对应理想 $\mathrm{ERLE}$。

**参考答案**：由复数模平方展开得功率比 $|Y-\hat Y|^2/|Y|^2=|1-e^{\mathrm{j}\phi}|^2=(1-\cos\phi)^2+\sin^2\phi=2-2\cos\phi$。

代入三个角度核对：$\phi=0^\circ$ 时比值为 $0$（理想完全抵消，对应 $+\infty\ \mathrm{dB}$，脚本中以 `null` 占位）；$\phi=60^\circ$ 时 $\cos 60^\circ=0.5$，比值为 $1$，即 $\mathrm{ERLE}=0\ \mathrm{dB}$ 不增不减，这便是相位误差须小于 $60^\circ$ 才产生衰减的几何边界；$\phi=180^\circ$ 时副本反相变成 $-Y$，相减变成同相叠加 $Y-(-Y)=2Y$，残余功率增至原回声的 $4$ 倍，$\mathrm{ERLE}=10\log_{10}(1/4)\approx -6.02\ \mathrm{dB}$，越减反而越响。

<a id="e06-05"></a>

#### E06-05：噪声底能否掩盖继续改善的回声抵消？

取真实回声序列 $\vec y=[1,1,-1,-1]^\top/2$、正交背景底噪 $\vec v=[1,-1,1,-1]^\top/20$，麦克风混合输入为 $\vec d=\vec y+\vec v$。假设线性 AEC 已将回声 $100\%$ 完美抵消（输出仅剩底噪 $\vec e=\vec v$），求实测麦克风输入与输出总能量之比的分贝数。

**参考答案**：由于 $\vec y^\top\vec v=0$，总输入能量为 $\|\vec y\|^2+\|\vec v\|^2=1+0.01=1.01$，完美抵消后的输出能量为 $\|\vec v\|^2=0.01$，总能量比为 $10\log_{10}(1.01/0.01)=10\log_{10}(101)\approx 20.04\ \mathrm{dB}$。明明回声残余已经降到绝对零（真实分量 $\mathrm{ERLE}=\infty$），但受 $20\ \mathrm{dB}$ 环境信噪比封顶，外部输入/输出功率表最高只能读出约 $20.04\ \mathrm{dB}$——在嘈杂房间录单讲测试时，需要注意区分环境底噪封顶与算法抵消能力不足。

<a id="e06-06"></a>

#### E06-06：纯单频参考经过三次非线性后，最佳线性副本还剩什么？

设采样率 $16\ \mathrm{kHz}$，取长度 $32000$ 点（$2\ \mathrm{s}$）、频率 $500\ \mathrm{Hz}$、幅度 $0.4$ 的单频正弦参考 $x[n]=0.4\sin\theta_n$（其中 $\theta_n=2\pi\times 500n/16000$）。设扬声器无记忆三次非线性产生的纯回声为 $d[n]=x[n]+2x^3[n]$（无近端语音与底噪）。求整段最小二乘最佳线性增益 $g=\langle x,d\rangle/\langle x,x\rangle$、线性副本 $\hat d[n]=g x[n]$、残差波形与理论 $\mathrm{ERLE}$ 上限。

**参考答案**：利用三倍角恒等式 $\sin^3\theta=\frac{3\sin\theta-\sin(3\theta)}{4}$，把 $x^3[n]=0.064\sin^3\theta_n$ 拆成基波压缩/膨胀项与三次谐波项：

$$\begin{aligned}
d[n]&=0.4\sin\theta_n
      +2\times 0.064\times\frac{3\sin\theta_n-\sin(3\theta_n)}{4}\\
&=0.496\sin\theta_n-0.032\sin(3\theta_n).
\end{aligned}$$

由于 $2\ \mathrm{s}$ 窗口恰好容纳整数个（$1000$ 个）$500\ \mathrm{Hz}$ 基波周期，$\sin\theta_n$ 与三次谐波 $\sin(3\theta_n)$（$1500\ \mathrm{Hz}$）在窗内严格正交（内积为零）。因此最小二乘投影把全部基波分量完全吸收：$g=0.496/0.4=1.24$，$\hat d[n]=0.496\sin\theta_n$，而三次谐波原封不动留在残差中：$e[n]=-0.032\sin(3\theta_n)$。计算平均功率得 $P_d=(0.496^2+0.032^2)/2=0.12352$，$P_e=0.032^2/2=0.000512$，故所有线性时不变滤波器在此激励下的理论极限为：

$$\begin{aligned}
\mathrm{ERLE}&=10\log_{10}\frac{P_d}{P_e}
=10\log_{10}(241.25)
\approx 23.8247\ \mathrm{dB}.
\end{aligned}$$

该反例的时域局部残差波形与 $1500\ \mathrm{Hz}$ 孤立三次谐波 DFT 幅度谱参见正文 §6.3 图31，直观印证了线性时不变滤波器无法跨频抵消非线性谐波。

<a id="e06-07"></a>

#### E06-07：负极性回声怎样骗过最大正峰？

令单脉冲参考 $x=[1,0,0,0]$，经反相扬声器或反相放大器产生纯两拍延迟负极性回声 $d=[0,0,-1,0]$。定义非负滞后互相关 $r_{xd}[k]=\sum_n x[n]d[n+k]$（$k=0,1,2,3$），对比“取最大有符号值”与“取最大绝对值”选出的延迟估计（对应[算法极小算例脚本](../codes/chapters/ch06/aec_algorithm_minicases.py)的极性测试）。

**参考答案**：四点互相关序列算得 $[0,0,-1,0]$。若代码写成 `argmax(r_xd)` 只找最大有符号正值，真实延迟 $k=2$ 处的负峰 $-1$ 反倒成了最小值，算法会在并列最大值 $0$ 中错误挑出首下标 $k=0$（偏差 $2$ 拍）；改取绝对值峰值 `argmax(abs(r_xd))` 才能准确命中真实纯延迟 $k=2$。

<a id="e06-08"></a>

#### E06-08：为什么不能直接从纯比例零权重起步？

设 $L=2$、全零初值 $\hat{\vec w}=[0,0]^\top$、纯比例模式 $\kappa=1$、$\varepsilon_g>0,\delta>0$，任取非零参考 $\vec x$ 与非零残差 $e$。按式(6-17)计算更新方向。

**参考答案**：代入 $\kappa=1$ 使均匀探索项 $(1-\kappa)/(2L)=0$，而全零初值又使比例项分子 $(1+\kappa)|\hat w_l|=0$（正数 $\varepsilon_g>0$ 虽保住了分母不除零，却救不了分子为零），导致对角阵 $\mathbf G=\mathbf 0$、更新方向 $\mathbf G\vec x=\vec 0$，两抽头永久卡死在零点。因此实用比例算法必须取 $\kappa<1$ 保留均匀底座（或如原始 PNLMS 那样给 $|\hat w_l|$ 设定正的下限地板）。

<a id="e06-09"></a>

#### E06-09：RLS 的“记忆长度”换成秒是多少？

在无冻结连续更新下取遗忘因子 $\lambda=0.99$，计算某次历史观测经过 $100$ 次更新后的指数权重衰减倍率；再分别按“$16\ \mathrm{kHz}$ 逐采样更新”与“每 $10\ \mathrm{ms}$ 逐帧更新”换算对应的物理秒数。

**参考答案**：经过 $100$ 次更新后的相对权重为 $0.99^{100}\approx 0.3660$（近似 $e^{-1}\approx 0.3679$）。若每采样更新一次，$100$ 步仅走过 $100/16000=0.00625\ \mathrm{s}$（$6.25\ \mathrm{ms}$）；若每 $10\ \mathrm{ms}$ 分帧更新一次，$100$ 步则跨越整整 $1.0\ \mathrm{s}$。可见脱离更新周期空谈“$\lambda=0.99$ 记忆多长”没有物理意义。

<a id="e06-10"></a>

#### E06-10：两带模型是否必然省抽头、省等待？

设全带物理回声路径含 $L=4$ 个非零时域抽头，若改用无结构约束的两点 Haar 全交叉子带状态精确表示该路径，求所需的最小子带块阶数 $K$、独立实权重总数，以及收到块首采样后至少还需等待几个采样才能算出当前两点块。

**参考答案**：把 $L=4$ 的全带 FIR 在第 $m$ 块的偶采样 $2m$ 与奇采样 $2m+1$ 处展开，并按两点输入块 $\vec x_{\mathrm{blk}}[m]=[x[2m],x[2m+1]]^\top$ 分组：

$$\begin{aligned}
d[2m]&=h[0]x[2m]+h[1]x[2m-1]\\
     &\quad+h[2]x[2m-2]+h[3]x[2m-3],\\
d[2m+1]&=h[0]x[2m+1]+h[1]x[2m]\\
       &\quad+h[2]x[2m-1]+h[3]x[2m-2],\\
\begin{bmatrix}d[2m]\\d[2m+1]\end{bmatrix}
&=\underbrace{\begin{bmatrix}h[0]&0\\h[1]&h[0]\end{bmatrix}}_{\mathbf P_0}\vec x_{\mathrm{blk}}[m]
 +\underbrace{\begin{bmatrix}h[2]&h[1]\\h[3]&h[2]\end{bmatrix}}_{\mathbf P_1}\vec x_{\mathrm{blk}}[m-1]\\
&\quad+\underbrace{\begin{bmatrix}0&h[3]\\0&0\end{bmatrix}}_{\mathbf P_2}\vec x_{\mathrm{blk}}[m-2].
\end{aligned}$$

由于奇延迟抽头 $h[3]$ 读取了上两块 $m-2$ 的奇采样 $x[2m-3]$，使 $\mathbf P_2\neq\mathbf 0$，最小子带块阶数被迫增至 $K=\lfloor 4/2\rfloor+1=3$。左乘 $\mathbf H$ 并插入 $\mathbf H^\top\mathbf H=\mathbf I_2$ 得三个 $2\times 2$ 子带矩阵 $\mathbf G_k=\mathbf H\mathbf P_k\mathbf H^\top$（$k=0,1,2$），无结构约束时独立实权重总数膨胀至 $4K=12$ 个（是原时域 FIR 的 $3$ 倍）。

同时，收到偶采样 $x[2m]$ 后必须再等 $1$ 个采样收齐奇采样 $x[2m+1]$ 才能执行式(6-14)分析变换。这印证了 §6.6.1 的选型结论：临界采样全交叉结构用于揭示混叠耦合机理，工业降维加速则常转向过采样对角子带或 NSAF 结构。

<a id="e06-11"></a>

#### E06-11：参考与近端正交，为什么在线系数仍会移动？

取单抽头真实路径 $h=0.8$、四点零均值参考序列 $\vec x=[1,1,-1,-1]^\top$、四点正交近端序列 $\vec s=[0.5,-0.5,0.5,-0.5]^\top$，构成麦克风混合观测 $d[n]=h x[n]+s[n]$。先求四点整段批量最小二乘解，再从已经精确收敛的真值起点 $w_{-1}=0.8$ 出发，按式(6-3)取 $\mu=0.5,\varepsilon=0$ 逐样本在线更新（每拍 $x^2[n]=1$，分母恒为 $1$），观察在线权重为何发生移动（复算入口见[单步更新与正交练习集](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py)）。

**参考答案**：

1. **总体正规方程**：在路径恒定、二阶矩存在且 $\mathbf R_{xx}=\mathbb{E}[\vec x\vec x^\top]$ 正定可逆的条件下，将 $d=\vec x^\top\vec h+s$ 代入均方误差最小化的正规方程：

    $$\begin{aligned}
    \mathbf R_{xx}\vec w_\star&=\mathbb{E}[\vec x d]\\
    &=\mathbf R_{xx}\vec h+\mathbb{E}[\vec x s],\\
    \vec w_\star&=\vec h+\mathbf R_{xx}^{-1}\mathbb{E}[\vec x s].
    \end{aligned}\tag{6-37}$$

    当信号已去均值且不相关时 $\mathbb{E}[\vec x s]=\vec 0$，总体最优解无偏 $\vec w_\star=\vec h$；

2. **四点有限批量解**：逐点内积 $\vec x^\top\vec s=0.5-0.5-0.5+0.5=0$，$\vec x^\top\vec x=4$，混合序列为 $\vec d=[1.3,0.3,-0.3,-1.3]^\top$，故整批最小二乘解为 $w_{\mathrm{batch}}=\vec x^\top\vec d/4=3.2/4=0.8=h$；若改为共线近端 $\vec s=0.25\vec x$，批量解便有偏地移到 $1.05$；
3. **逐样本在线递推**：每一拍先算先验残差 $e[n]=d[n]-w_{n-1}x[n]$，再更新 $w_n=w_{n-1}+0.5x[n]e[n]$：

| 样本 $n$ | 先验误差 $e[n]$ | 权重改变量 | 更新后 $w_n$ |
|---|---:|---:|---:|
| 0 | 0.50000 | 0.25000 | 1.05000 |
| 1 | −0.75000 | −0.37500 | 0.67500 |
| 2 | 0.37500 | −0.18750 | 0.48750 |
| 3 | −0.81250 | 0.40625 | 0.89375 |

原因由此清晰呈现：整窗和 $\sum_n x[n]s[n]=0$ 不等于每一拍瞬时乘积 $x[n]s[n]$ 为零。在线算法在 $n=0$ 即被瞬时项 $x[0]s[0]=+0.5$ 推离 $0.8$，随后三拍权重一边改变一边耦合后续观测，跑完四拍停在 $0.89375\neq 0.8$，说明即使近端与远端统计独立，双讲期不收紧步长仍会令在线权重剧烈抖动。

<a id="e06-12"></a>

#### E06-12：共同残差为什么还需要共同归一化？

在双声道单抽头模型中，取等幅同相参考 $x_1=x_2=1$、麦克风观测 $d=1$，两支路权重初值均为零，取单通道下稳定收敛的步长 $\mu=1.5$（非零分母上取 $\varepsilon=0$）。每拍先算式(6-32)的共享总残差 $e=1-w_1-w_2$，再同步更新两条支路，对比“除以拼接总能量 $x_1^2+x_2^2=2$”与“各除以本声道局部能量 $x_r^2=1$”的稳定性。

**参考答案**：采用拼接共同分母时，每条支路分得增量 $\mu e/2$，两路预测改变量合计为 $\mu e$；若各自使用局部分母，每条支路都迈出完整 $\mu e$，两路合计改变量翻倍成 $2\mu e$。代回同一观测算后验残差：

$$\begin{aligned}
e^+_{\mathrm{joint}}&=(1-\mu)e=-\tfrac{1}{2}e,\\
e^+_{\mathrm{local}}&=(1-2\mu)e=-2e.
\end{aligned}$$

连续送入三次相同观测，共同分母下的先验残差序列按公比 $-1/2$ 几何收敛为 $[1,-0.5,0.25]$（首步 $w_1=w_2=0.75$）；局部分母下则按公比 $-2$ 交替变号爆炸为 $[1,-2,4]$（首步 $w_1=w_2=1.5$）。可见多参考系统仅有共享总残差还不够，归一化能量分母必须汇总所有同步更新支路的总激励功率。

<a id="e06-13"></a>

#### E06-13：训练抵消正确，为什么换节目就失败？

设立体声两扬声器真实单抽头路径为 $\vec h=[1,2]^\top$，而某次单声道节目训练后停在候选权重 $\hat{\vec h}=[1.5,1.5]^\top$。训练期两拍左右声道完全相同：$x_1=x_2=[1,-1]$；随后冻结权重，换用左右反相的新节目采样 $[x_1,x_2]=[1,-1]$ 作留出检验。

**参考答案**：训练期两组权重的抽头和同为 $1+2=1.5+1.5=3$，故真实回声与预测回声同为 $[3,-3]$，训练残差恒等于 $0$（双通道参考矩阵秩为 $1$，差模方向 $[1,-1]^\top$ 落入零空间）。一旦换上留出新观测 $[1,-1]$，真实物理回声变为 $1\times 1+2\times(-1)=-1$，而假权重预测出 $1.5\times 1+1.5\times(-1)=0$，立即漏出残差 $-1$。这正是 §6.7.2 强调立体声去相关与跨节目留出验收的直观缩影。

<a id="e06-14"></a>

#### E06-14：参考对齐后还剩多少因果时延？

设真实回声仅为纯延迟 $D=3$ 个采样，通过缓冲偏移量 $\delta$ 构造送入滤波器的对齐参考 $x_a[n]=x[n-\delta]$（本题用 $\delta$ 表示整数样本延迟补偿量，勿与频域功率地板混淆）。因果 FIR 滤波器长度为 $L=3$，覆盖非负相对时延 $\{0,1,2\}$。分别检验 $\delta=1,3,4$ 时该三抽头滤波器能否精确表达真实回声。

**参考答案**：令 $x[n-D]=x_a[n-r]=x[n-\delta-r]$，得对齐后剩余相对时延 $r=D-\delta$，必须满足因果支撑区间 $0\le r\le L-1=2$：

| 补偿量 $\delta$ | 剩余时延 $r$ | 三抽头表示 |
|---:|---:|---|
| 1 | 2 | 可表示，抽头 $[0,0,1]$ |
| 3 | 0 | 可表示，抽头 $[1,0,0]$ |
| 4 | −1 | 不可由该因果 FIR 表示 |

当过度推迟参考使 $\delta=4$ 时，$r=-1$ 意味着当前麦克风里的回声对应下一拍才会送进滤波器的“未来参考” $x_a[n+1]$——此时把因果抽头 $L$ 拉得再长也只往过去延展，唯有减小参考缓冲推迟量才能恢复因果性。

<a id="e06-15"></a>

#### E06-15：缓慢的时钟漂移为何会破坏相减？

设名义采样率 $f_s=16\ \mathrm{kHz}$，播放参考晶振相对采集晶振存在 $\rho=250\times 10^{-6}$（即 $250\ \mathrm{ppm}$）的速率差，使回声副本相对真实回声累积出线性增长的残余时延 $\Delta n(t)=\rho f_s t$。考察频率 $1\ \mathrm{kHz}$ 的稳态单频回声，假设副本幅度始终准确，求通话进行到 $t=1\ \mathrm{s}$ 与 $t=2\ \mathrm{s}$ 时的相位漂移幅值与残余回声功率比。

**参考答案**：$t=1\ \mathrm{s}$ 时累积滑移 $\Delta n(1)=250\times 10^{-6}\times 16000=4$ 个采样；$t=2\ \mathrm{s}$ 时滑移 $\Delta n(2)=8$ 个采样。折算为 $1\ \mathrm{kHz}$ 处的相位差与归一化残余功率比：

$$\begin{aligned}
|\phi(t)|&=2\pi\frac{1000}{16000}\Delta n(t),\\
R(t)&=\left|1-e^{-\mathrm{j}\phi(t)}\right|^2
=2-2\cos\phi(t).
\end{aligned}$$

在 $t=1\ \mathrm{s}$ 与 $2\ \mathrm{s}$ 处，相位偏差分别达 $\pi/2$（$90^\circ$）与 $\pi$（$180^\circ$ 反相），使残余功率比升至 $R(1)=2$（比不消还响 $+3.01\ \mathrm{dB}$）与 $R(2)=4$（反相叠加响 $+6.02\ \mathrm{dB}$）。短短一两秒内的微小晶振频差就能瓦解高频相位对齐，说明跨时钟域硬件必须引入异步重采样跟踪（SRC）。

<a id="e06-16"></a>

#### E06-16：参考恢复后，为什么还有一小段残余？

设扬声器连续真实播出的序列为 $x=[1,2,3,4,5,6]$（负时刻为零），真实两抽头声学路径与已收敛冻结的滤波器权重同为 $h=[1,0.5]$。假设软件管道在零基下标 $n=2,3$ 发生短暂参考丢包置零，使送入 AEC 的参考变成 $x_a=[1,2,0,0,5,6]$（无近端与底噪）。逐拍求真实回声 $\vec y$、滤波器预测 $\hat{\vec y}$ 与残差 $\vec e$。

**参考答案**：每拍回声由“当前样本 $+0.5\times$ 上一拍样本”给出：

$$\begin{aligned}
\vec y&=[1,\ 2.5,\ 4,\ 5.5,\ 7,\ 8.5]^\top,\\
\hat{\vec y}&=[1,\ 2.5,\ 1,\ 0,\ 5,\ 8.5]^\top,\\
\vec e&=\vec y-\hat{\vec y}=[0,\ 0,\ 3,\ 5.5,\ 2,\ 0]^\top.
\end{aligned}$$

第 $n=4$ 拍参考流虽已恢复正常（$x_a[4]=x[4]=5$），残差里仍冒出 $2$，因为 FIR 滑动窗口里的前一拍历史位置装的仍是丢包留下的假零（漏算了 $0.5\times x[3]=2$），直至第 $n=5$ 拍全部非零抽头跨度内的历史样本刷成真值，残差才归零。一般地，参考缺口残差满足 $h*(x-x_a)$，污染持续时长等于“丢包时长 $+$ 路径非零抽头尾长”。

本仓库配套提供了展示这一参考断流尾迹的[四条 $16\ \mathrm{kHz}$、$2\ \mathrm{s}$ 数学合成音频](../codes/chapters/ch00/research/05_exercises_and_audio.md#apa-reference-dropout)：固定 $256$ 抽头稀疏路径仅在滞后 $0,80,240$ 点取 $[0.7,-0.3,0.15]$，算法参考在 $[12000,16000)$ 置零，恢复后须排空 $240$ 点记忆至索引 $16240$：

- [近端目标：评分参考](../codes/chapters/ch06/audio/aec_dropout_target.wav)
- [麦克风混合：近端加真实回声](../codes/chapters/ch06/audio/aec_dropout_microphone.wav)
- [参考完整的残差：用真值冻结路径抵消](../codes/chapters/ch06/audio/aec_dropout_complete_reference_residual.wav)
- [参考丢块的残差：相同路径，算法参考被置零](../codes/chapters/ch06/audio/aec_dropout_missing_reference_residual.wav)

实测 16 位 PCM 与近端目标轨逐点比对相对平方误差：参考完整对照轨在丢块期 `[12000, 16000)`、排空恢复尾 `[16000, 16240)` 与完全恢复区 `[16240, 30000)` 均为 $0$；而丢块轨依次录得约 $0.7740$、$0.06483$ 与 $0$，听感与算术双重印证了 $240$ 点历史尾的排空延迟。

<a id="e06-17"></a>

#### E06-17：用后验残差评分会得到什么虚假改善？

取标量 Kalman 初态 $w^-=0,P^-=1$，观测干扰方差 $\Psi=1$，当前拍参考 $x=1$、麦克风观测 $d=2$。对比真实因果输出的先验残差 $e^-$ 与更新完权重后回头重算同一观测的后验残差 $e^+$。

**参考答案**：卡尔曼增益 $K=1/(1+1)=1/2$；因果先验残差为 $e^-=2-0=2$，更新后权重升至 $w^+=0+(1/2)\times 2=1$，若违规拿 $w^+$ 回头重算当前拍残差则得 $e^+=2-1\times 1=1$，二者平方比凭空多出：

$$10\log_{10}\frac{(e^-)^2}{(e^+)^2}
=10\log_{10}4\approx 6.02\ \mathrm{dB}.$$

这整整 $6.02\ \mathrm{dB}$ 的“改善”纯粹来自拿刚刚参与拟合的同一个数据点自我打分（数据泄漏），实时因果流不可能在收到 $d[n]$ 之前预知 $w^+$。因此自适应滤波评测必须严格绑定更新前的先验残差 $e^-$。

<a id="e06-18"></a>

#### E06-18：块 ERLE 的 dB 均值等于整窗 ERLE 吗？

设连续两个有效远端单讲数据块的真实回声能量分别为 $[1,100]$，消除后残余回声能量分别为 $[0.01,100]$（无底噪与近端语音）。对比“先逐块算 $\mathrm{dB}$ 再求算术平均”与“先汇总整窗总能量再按式(6-35)求 $\mathrm{dB}$”的结果差异。

**参考答案**：逐块计算时，第 $1$ 块（弱音段）为 $10\log_{10}(1/0.01)=20\ \mathrm{dB}$，第 $2$ 块（强音失配段）为 $10\log_{10}(100/100)=0\ \mathrm{dB}$，算术均值给出 **$10\ \mathrm{dB}$**；而按式(6-35)汇总整窗总能量再取对数，结果为：

$$\begin{aligned}
\mathrm{ERLE}_{\mathrm{all}}
&=10\log_{10}\frac{1+100}{0.01+100}
=10\log_{10}\frac{101}{100.01}
\approx 0.04278\ \mathrm{dB}.
\end{aligned}$$

整窗总能量比几乎为 **$0\ \mathrm{dB}$**。对数算术平均本质上是能量比的几何平均，给微弱尾音块与响亮元音块赋予了同等话语权；而整窗汇总能量则如实反映占总能量 $99\%$ 的响亮块未被抵消的事实。对比论文或竞品指标时，必须核清采用的是逐帧 $\mathrm{dB}$ 均值还是整段能量比。

<a id="e06-19"></a>

#### E06-19：参考与近端不相关，NLMS 的期望方向为何仍可能偏移？

设单抽头真实路径 $h=0.8$，观测 $d=h x+s$。假设每一拍独立等概率（各 $1/4$）抽取下表四种非零状态之一，取 $\varepsilon=0$、固定步长 $0<\mu<2$。对比总体普通最小二乘解与**给定当前权重 $w$ 时 NLMS 一步更新的条件期望**。

| 状态 | $x$ | $s$ | $xs$ | $s/x$ |
|---|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 1 |
| 2 | −1 | −1 | 1 | 1 |
| 3 | 2 | −0.5 | −1 | −0.25 |
| 4 | −2 | 0.5 | −1 | −0.25 |

**参考答案**：四态等概下，$\mathbb{E}[x]=\mathbb{E}[s]=0$，交叉二阶矩 $\mathbb{E}[x s]=(1+1-1-1)/4=0$，$\mathbb{E}[x^2]=(1+1+4+4)/4=5/2$，故式(6-37)给出普通最小二乘最优解精确等于真值 $w_{\mathrm{LS}}=h=0.8$。然而在单抽头无地板 NLMS 中，分母 $x^2$ 把每拍梯度重加权成了 $s/x$：

$$\begin{aligned}
w^+&=w+\mu\frac{(h x+s-w x)x}{x^2}
    =(1-\mu)w+\mu\left(h+\frac{s}{x}\right),\\
\mathbb{E}\!\left[\frac{s}{x}\right]
   &=\frac{1+1-0.25-0.25}{4}
    =\frac{3}{8}=0.375\neq 0.
\end{aligned}$$

于是条件期望变为 $\mathbb{E}[w^+\mid w]=(1-\mu)w+\mu(0.8+0.375)$：即使当前已处在真值 $w=0.8$（取 $\mu=0.5$），下一步权重的期望也会漂向 $0.9875$，长期均值不动点偏到 $47/40=1.175$。原因在于 $x$ 与 $s$ 虽**线性不相关**（$\mathbb{E}[xs]=0$），却**并非统计独立**：小幅度 $|x|=1$ 时两者同号、大幅度 $|x|=2$ 时异号，条件期望 $\mathbb{E}[s\mid x]\neq 0$；除以 $x^2$ 放大了小幅度同号样本的权重，打破了正交平衡。

在真实通话中，完全独立的近端与远端不会出现这种刻意配对，但若出现“远端音量大时本地人本能提高嗓门，或专门挑远端轻声气口插话”的幅度相关情形，NLMS 的能量归一化分母同样会放大弱参考帧上的双讲扰动，提示工程上须配齐参考静音门限与双讲冻结。

<a id="e06-20"></a>

#### E06-20：注入增量误差里，增益与其他失真各占多少？

在 §6.9.1 双运行近端探针模型中，设已知近端参考为 $\vec s=[1,-1,1,-1]^\top$，垂直失真分量为 $\vec r=0.3[1,1,-1,-1]^\top$，实测输出增量为 $\vec\Delta=0.8\vec s+\vec r=[1.1,-0.5,0.5,-1.1]^\top$。按式(6-36)求投影增益 $g_\Delta$ 与相对平方误差 $E_\Delta$ 的正交分解。

**参考答案**：因 $\vec s^\top\vec r=0$ 且 $\|\vec s\|^2=4$，投影增益为 $g_\Delta=\vec s^\top\vec\Delta/\|\vec s\|^2=0.8$。将增量偏差改写为 $\vec\Delta-\vec s=(g_\Delta-1)\vec s+\vec r$，两正交项平方和直接相加：

$$\begin{aligned}
E_\Delta
&=(g_\Delta-1)^2+\frac{\|\vec r\|^2}{\|\vec s\|^2}
=(-0.2)^2+0.3^2=0.04+0.09=0.13.
\end{aligned}$$

这一分解给出不等式下界 $E_\Delta\ge(g_\Delta-1)^2$：单看 $g_\Delta=0.8$ 只反映了近端整体幅度衰减 $20\%$（贡献 $0.04$ 误差），唯有联合查看超出 $(g_\Delta-1)^2$ 的剩余份额 $0.09$，才能定位非线性谐波畸变或自适应状态分岔引入的正交波形失真。

<a id="e06-21"></a>

#### E06-21：两列仿射投影如何一步一步计算？

设两抽头真实路径 $\vec h^\star=[1/2,1/4]^\top=(0.50,0.25)$，连续无噪参考采样为 $x[-1]=0,x[0]=1,x[1]=2$，对应两条观测约束直线：第 $0$ 拍 $w_0=1/2$（$d[0]=1/2$，该拍冻结权重仅写入窗口）与第 $1$ 拍 $2w_0+w_1=5/4$（$d[1]=5/4$）。

为与 §6.6.3 图52 的非共线几何直接对齐，取非共线初始权重 $\vec w^{(0)}=[0.00,0.45]^\top=[0,9/20]^\top$、步长 $\mu=1$，在第 $1$ 拍分别计算 $1$ 步无正则 NLMS（$K=1,\delta=0$）、$1$ 步正则 APA（$K=2,\delta=1$）与 $1$ 步无正则 APA（$K=2,\delta=0$）的落点与距真值残余距离；并核对[仿射投影演示脚本](../codes/chapters/ch06/aec_affine_projection_demo.py)中零初值 $\vec w^{(0)}=\vec 0$ 的对照结果。

**参考答案**：

1. **拼装数据矩阵与同权重误差向量**：第 $1$ 拍与第 $0$ 拍的回归列分别为 $[2,1]^\top$ 与 $[1,0]^\top$；由共同旧权重 $\vec w^{(0)}=[0,9/20]^\top$ 算出整窗先验误差向量：

    $$\mathbf U=\begin{bmatrix}2&1\\1&0\end{bmatrix},\qquad
    \vec e^-=\vec d-\mathbf U^\top\vec w^{(0)}
    =\begin{bmatrix}5/4-9/20\\1/2-0\end{bmatrix}
    =\begin{bmatrix}4/5\\1/2\end{bmatrix}.$$

2. **计算 $2\times 2$ Gram 矩阵及加载逆矩阵**：

    $$\begin{aligned}
    \mathbf G&=\mathbf U^\top\mathbf U
              =\begin{bmatrix}5&2\\2&1\end{bmatrix},\qquad
    \mathbf G^{-1}=\begin{bmatrix}1&-2\\-2&5\end{bmatrix},\\
    \mathbf G+\mathbf I
             &=\begin{bmatrix}6&2\\2&2\end{bmatrix},\qquad
    (\mathbf G+\mathbf I)^{-1}
             =\frac{1}{8}\begin{bmatrix}2&-2\\-2&6\end{bmatrix}.
    \end{aligned}$$

3. **比较三条更新轨迹（对照图52）**：

    - **$1$ 步无正则 NLMS（$K=1,\delta=0$）**：仅沿当前列 $[2,1]^\top$ 正交投影，增量 $\Delta\vec w=\frac{4/5}{5}[2,1]^\top=[0.32,0.16]^\top$，落于 $(0.32,0.61)$，距真值 $\vec h^\star=(0.50,0.25)$ 的残余欧氏距离为 $\sqrt{(-0.18)^2+0.36^2}=\frac{9\sqrt{5}}{50}\approx 0.4025$；
    - **$1$ 步正则 APA（$K=2,\delta=1$）**：代入式(6-20)算得 $\vec\alpha=(\mathbf G+\mathbf I)^{-1}\vec e^-=[3/40,7/40]^\top=[0.075,0.175]^\top$，增量 $\Delta\vec w=\mathbf U\vec\alpha=[13/40,3/40]^\top=[0.325,0.075]^\top$，落于 $(0.325,0.525)$（图52 图例四舍五入标作 $(0.33,0.53)$），距真值残余距离缩至 $\sqrt{(-0.175)^2+0.275^2}=\frac{\sqrt{170}}{40}\approx 0.3260$；
    - **$1$ 步无正则 APA（$K=2,\delta=0$）**：由 $\vec\alpha=\mathbf G^{-1}\vec e^-=[-1/5,9/10]^\top$ 得增量 $\Delta\vec w=[0.50,-0.20]^\top$，一步直达交点 $\vec w_1=(0.50,0.25)=\vec h^\star$，残余距离归零。

4. **零初值对照复核**：若改为零初值 $\vec w^{(0)}=\vec 0$（配套脚本默认值），则 $\vec e^-=[5/4,1/2]^\top$，同样用上述逆矩阵算得正则 APA（$\delta=1$）落于 $[7/16,3/16]^\top$（后验窗误差 $[3/16,1/16]^\top$）、无正则 APA（$\delta=0$）仍一步直达 $[1/2,1/4]^\top$，而正则单列 NLMS（$K=1,\delta=1$）落于 $[5/12,5/24]^\top$。

<a id="e06-22"></a>

#### E06-22：为什么不能把过去输出的残差拼入新窗口？

保持 E06-21 零初值对照中的参考、真路径与 $\mu=1,\delta=1$，但第 $0$ 拍**不冻结**正常更新。对比第 $1$ 拍按式(6-18)“用最新旧权重 $\vec w_0$ 重算整窗误差”的正确做法，与“直接拿第 $0$ 拍当时输出的旧残差拼进窗口”的常见编程错误。

**参考答案**：第 $0$ 拍仅有一列 $[1,0]^\top$、先验残差 $1/2$，更新后权重已变为 $\vec w_0=(1/2)/(1+1)[1,0]^\top=[1/4,0]^\top$。到了第 $1$ 拍，必须拿同一个 $\vec w_0=[1/4,0]^\top$ 统一评估窗口内两拍观测：当前拍先验误差为 $5/4-2(1/4)=3/4$，旧观测在新权重 $\vec w_0$ 下的拟合差已缩减为 $1/2-1(1/4)=1/4$。

正确的同权重误差向量为 $\vec e^-=[3/4,1/4]^\top$，左乘 $(\mathbf G+\mathbf I)^{-1}$ 得 $\vec\alpha=[1/8,0]^\top$、$\Delta\vec w=[1/4,1/8]^\top$，新权重稳步推进至 $\vec w_1=[1/2,1/8]^\top$（后验误差 $[1/8,0]^\top$）。倘若把第 $0$ 拍旧残差 $1/2$ 原样塞进窗口凑成 $[3/4,1/2]^\top$，则算出 $\vec\alpha=[1/16,3/16]^\top$、新权重跑偏到 $[9/16,1/16]^\top$，相当于把已消掉一半的旧误差重复算了一遍。

<a id="e06-23"></a>

#### E06-23：秩亏的窗口能否靠正则变得可辨识？

设两抽头、全零初值、$\mu=1$，已知 $x[-1]=1$。第 $0$ 拍收到 $(x[0]=1,d[0]=1)$ 并冻结，第 $1$ 拍收到完全相同的 $(x[1]=1,d[1]=1)$ 并执行更新，使窗口矩阵退化为秩 $1$ 全 $1$ 阵 $\mathbf U=\mathbf 1\mathbf 1^\top$、$\vec e^-=[1,1]^\top$。对比 $\delta=0$ 与 $\delta=1$ 的行为；随后将参考与麦克风幅度同步放大 $10$ 倍，考察固定常数 $\delta$ 如何改变权重更新。

**参考答案**：

1. **奇异拦截与岭回归选解**：$\mathbf U$ 两列完全重合（秩为 $1$），$\mathbf G=2\mathbf 1\mathbf 1^\top$ 奇异。$\delta=0$ 时逆不存在，接口拒绝更新；$\delta=1$ 时 $\mathbf G+\mathbf I$（对角元 $3$、非对角元 $2$）正定，逆矩阵（对角元 $3/5$、非对角元 $-2/5$）乘 $[1,1]^\top$ 得 $\vec\alpha=[1/5,1/5]^\top$、$\vec w=[2/5,2/5]^\top$（后验误差均为 $1/5$）。物理可辨识性并未恢复：对任意 $t$，路径 $[t,1-t]^\top$ 产生完全相同的观测，差模方向 $[1,-1]^\top$ 仍在 $\mathbf U^\top$ 零空间内，正则项只是在无穷多解中选出最小范数阻尼方向；
2. **信号幅度缩放的量纲检验**：将 $x$ 与 $d$ 同乘 $10$ 后，$\mathbf U$ 乘 $10$、$\mathbf G$ 乘 $100$、$\vec e^-$ 乘 $10$。唯有把能量量纲的正则项 $\delta$ 同步乘 $100$（从 $1$ 调至 $100$），式(6-20)分子分母尺度因子才精确抵消，保持 $\vec w=[2/5,2/5]^\top$ 不变；死守固定 $\delta=1$ 会使有效阻尼缩小百倍，权重漂向 $[200/401,200/401]^\top\approx[0.49875,0.49875]^\top$，印证了 §6.1.2 关于正则项须随能量量纲同步缩放的准则。

<a id="e06-24"></a>

#### E06-24：路径先验怎样选解，为什么还需要独立留出？

设真实两抽头路径为 $\vec h=[1,2]^\top$。训练期参考恒为 $1$，两拍真实回声均为 $3$，数据矩阵同 E06-23 秩 $1$ 全 $1$ 阵；取 $\mu=1,\delta=1$，首拍冻结、次拍更新。对比分别从“正确出厂先验 $[1,2]^\top$”“错误先验 $[2,1]^\top$”与“全零初值 $[0,0]^\top$”出发的训练表现，再用一拍差模回归向量 $[1,-1]^\top$（冻结更新）做独立留出检验。

**参考答案**：训练期正确先验 $[1,2]^\top$ 与错误先验 $[2,1]^\top$ 的抽头之和同为 $3$，两者的训练先验误差与 APA 改变量恒为 $\vec 0$，单看训练零残差根本无法分辨优劣；全零初值经一步正则更新后停在 $[6/5,6/5]^\top$。送入差模留出测试点 $[1,-1]^\top$（真实回声 $1-2=-1$）后，三者差异立即显露：

| 训练初值/先验 | 训练后权重 | 留出预测 | 留出先验误差 |
|---|---|---:|---:|
| 正确先验 | $[1,2]^\top$ | −1 | 0 |
| 错误先验 | $[2,1]^\top$ | 1 | −2 |
| 零先验，一次更新 | $[6/5,6/5]^\top$ | 0 | −1 |

可见预校准先验或神经初始化虽能填补当前窄带激励的零空间盲区，但先验本身失配时窄带训练残差会给出虚假零误差，唯有宽带多方向留出测试才能暴露零空间误差。

<a id="e06-25"></a>

#### E06-25：有色参考中，投影阶数增加为何也可能付出噪声代价？

以固定确定性随机种子（见配套脚本）生成 $16\ \mathrm{kHz}$、$32000$ 点强有色一阶自回归参考 $x[n]=0.98x[n-1]+\eta[n]$（$\eta[n]$ 标准差 $0.015$）；真实 $16$ 抽头稀疏路径仅在时延 $0,3,7,13$ 处取 $[0.6,-0.2,0.1,0.05]$（保留 $13$ 点卷积尾部，共 $32013$ 点），叠加标准差 $0.003$ 的独立高斯观测噪声 $v[n]$。

让 `NLMSState`（$K=1$）与 $K=2,4$ 的 `APAState` 统一取全零初值、$\mu=0.2$、$\varepsilon=\delta=0.001$，在 `[0, 24000)` 训练后冻结，于 `[24000, 32000)` 的 $N_{\mathcal I}=8000$ 点窗口 $\mathcal I$ 上核算系数相对误差与留出功率分解：

$$\begin{aligned}
\rho_h&=\frac{\|\vec w_{\mathrm{tr}}-\vec h\|}
             {\|\vec h\|},\\
\epsilon_{y,n}&=y[n]-\hat y^-[n],\qquad
e^-[n]=\epsilon_{y,n}+v[n],\\
P_{\mathrm{clean}}
&=\frac{1}{N_{\mathcal I}}
  \sum_{n\in\mathcal I}\epsilon_{y,n}^2,\qquad
P_v=\frac{1}{N_{\mathcal I}}
     \sum_{n\in\mathcal I}v^2[n],\\
C_{\epsilon v}
&=\frac{1}{N_{\mathcal I}}
  \sum_{n\in\mathcal I}\epsilon_{y,n}v[n],\\
P_{\mathrm{total}}
&=\frac{1}{N_{\mathcal I}}\sum_{n\in\mathcal I}(e^-[n])^2
 =P_{\mathrm{clean}}+P_v+2C_{\epsilon v}.
\end{aligned}\tag{6-38}$$

比较无噪对照与含噪实测中 $K=1,2,4$ 的留出误差趋势。

**参考答案**：在无观测噪声（$v[n]\equiv 0$）的内存对照中，训练结束时单列 NLMS 的相对路径误差尚余 $\rho_h\approx 8.14\times 10^{-7}$，而 $K=2,4$ 的 APA 凭借局部去相关双双逼近双精度机器精度极限。但在标准差 $0.003$ 的含噪实测中（窗口噪声均方 $P_v\approx 8.85524\times 10^{-6}$），固定同一对 $(\mu=0.2,\delta=0.001)$ 时名次发生反转：

| 方法 | 训练结束 $\rho_h$ | 浮点干净回声预测 MSE | 浮点总残差 MSE | PCM16 总残差 MSE |
|---|---:|---:|---:|---:|
| NLMS，$K=1$ | 0.059331 | $1.84160\times10^{-6}$ | $1.07079\times10^{-5}$ | $1.07073\times10^{-5}$ |
| APA，$K=2$ | 0.130719 | $2.94649\times10^{-6}$ | $1.16993\times10^{-5}$ | $1.16991\times10^{-5}$ |
| APA，$K=4$ | 0.210347 | $6.13290\times10^{-6}$ | $1.48440\times10^{-5}$ | $1.48440\times10^{-5}$ |

三组阶数在无噪/含噪学习曲线与冻结留出代价上的可视化对比参见正文 §6.6.3 图53：三路导出 PCM16 麦克风与总残差功率比依次约 $22.05$、$21.66$ 与 $20.63\ \mathrm{dB}$。工程中使用高阶 APA 时须同步减小稳态步长或增大对角加载，不可照搬 $K=1$ 的激进步长。完整 PCM16 整数能量清单与只读校验入口见[仿射投影音频生成脚本](../codes/chapters/ch06/examples/generate_apa_audio.py)与[独立清单](../codes/chapters/ch06/apa_audio/MANIFEST.json)，六条试听音频如下：

- [同源有色参考](../codes/chapters/ch06/apa_audio/apa_reference.wav)
- [已知干净回声](../codes/chapters/ch06/apa_audio/apa_true_echo.wav)
- [含噪麦克风观测](../codes/chapters/ch06/apa_audio/apa_microphone.wav)
- [NLMS 先验残差](../codes/chapters/ch06/apa_audio/apa_nlms_residual.wav)
- [APA2 先验残差](../codes/chapters/ch06/apa_audio/apa_apa2_residual.wav)
- [APA4 先验残差](../codes/chapters/ch06/apa_audio/apa_apa4_residual.wav)

<a id="e06-26"></a>

#### E06-26：已知当前播放增益，为什么后乘回声预测仍会错？

设音量模块前的早参考为 $x=[1,1,1,1]$（第 $4$ 点补零 $x[4]=0$ 以保留完整卷积尾，负时刻为零），固定两抽头声学路径为 $h=[1,1/2]$（全程冻结在真值上）。设数字播放增益在第 $n=2$ 点从 $1$ 阶跃翻倍到 $2$，即含尾部的增益序列为 $g=[1,1,2,2,2]$。逐点计算真实回声、早参考固定预测、先用早参考卷积再后乘当前增益 $g[n]$ 的预测，以及直接取增益后晚参考 $r[n]=g[n]x[n]$ 的预测。

**参考答案**：含尾部的早参考为 $[1,1,1,1,0]$，晚参考为 $[1,1,2,2,0]$。按 $y[n]=r[n]+\frac{1}{2}r[n-1]$、$\hat y_x[n]=x[n]+\frac{1}{2}x[n-1]$ 与 $g[n]\hat y_x[n]$ 逐点核对：

| 点 $n$ | 真实回声 | 早参考预测 | 错误后乘预测 | 晚参考预测 |
|---|---:|---:|---:|---:|
| 0 | 1 | 1 | 1 | 1 |
| 1 | $3/2$ | $3/2$ | $3/2$ | $3/2$ |
| 2 | $5/2$ | $3/2$ | 3 | $5/2$ |
| 3 | 3 | $3/2$ | 3 | 3 |
| 4，完整尾部 | 1 | $1/2$ | 1 | 1 |

用真实回声减各支路预测得有符号残差：早参考残差为 $[0,0,1,3/2,1/2]$，错误后乘残差为 $[0,0,-1/2,0,0]$，晚参考残差恒为 $[0,0,0,0,0]$。第 $n=2$ 点的延迟反射声 $\frac{1}{2}r[1]=\frac{1}{2}$ 在上一拍播出时只乘过旧增益 $g[1]=1$，后乘支路却拿当前新增益 $g[2]=2$ 将其放大为 $1$，产生恰好等于式(6-34)预言的 $\frac{1}{2}(g[1]-g[2])x[1]=-1/2$ 过渡误差（代码见[参考增益与尾声模型核](../codes/chapters/ch06/core/reference_timing.py)）。

<a id="e06-27"></a>

#### E06-27：当前参考静音，麦克风为什么仍可能只有纯回声？

将序列按每帧 $4$ 点切成三帧：第 $0$ 帧播放 $[1,-1,1,-1]$，随后两帧（共 $8$ 点）物理播放彻底停止为零。设声学路径仅含延迟 $4$ 点的单反射抽头 $h[4]=1/2$，近端语音 $s[n]\equiv 0$，底噪为零。将参考与麦克风送入 §6.4.1 的当前帧活动检测器（去均值均方根门限 $0.1$，绝对 NCC 门限 $0.8$），逐帧核对输出标签与真实物理成分。

**参考答案**：由 $y[n]=\frac{1}{2}x[n-4]$ 可知，第 $0$ 帧播出的声音要到第 $1$ 帧 $[4,8)$ 才传到麦克风，三帧均方根与基线输出如下：

| 帧，样本区间 | 当前参考 RMS | 麦克风 RMS | 基线标签 | 实际分量 |
|---|---:|---:|---|---|
| 0，$[0,4)$ | 1 | 0 | 仅远端 | 播放活动，回声尚未到达 |
| 1，$[4,8)$ | 0 | $1/2$ | 仅近端 | 只有过去播放的纯回声尾声 |
| 2，$[8,12)$ | 0 | 0 | 静音 | 无回声、近端或噪声 |

每一帧均有至少一路信号能量为零（式(6-11)分母不成立），全部走幅度活动分支：第 $1$ 帧 $[4,8)$ 内短窗检测器虽打出“仅近端”标签，但房间内并无任何近端人声。将该序列送入装有真值 $h$、正常推进参考历史的全冻结 NLMS 滤波器，全部 $12$ 点先验残差精确归零（代码见[参考增益与尾声模型核](../codes/chapters/ch06/core/reference_timing.py)），提醒工程师切忌一见当前参考帧静音就贸然清空 FIR 参考历史或关停线性减法。

<a id="e06-28"></a>

#### E06-28：用实际 PCM 核对增益切换与纯回声尾声

将 E06-26 的增益切换顺序与 E06-27 的纯回声尾声合成为 $16\ \mathrm{kHz}$ 测试资产（对应 §6.8.1 图69）：双音激励源长 $32000$ 点（$2.0\ \mathrm{s}$），未加窗波形为 $0.08\cos(2\pi\cdot 500n/16000)+0.06\sin(2\pi\cdot 730n/16000)$，首尾各做 $320$ 点平方正弦淡入淡出，末尾补 $1600$ 个零以保留 $100\ \mathrm{ms}$ 混响尾，总长 $33600$ 点。

数字增益在第 $16000$ 点（$1.0\ \mathrm{s}$）由 $1$ 阶跃翻倍为 $2$（尾窗维持 $g[n]=2$），稀疏路径取 $h[0]=0.7, h[1600]=0.35$，各支路均由装入真值且全冻结的 $1601$ 抽头 `NLMSState` 计算：

$$\begin{gathered}
y[n]=0.7r[n]+0.35r[n-1600],\\
\hat y_{\mathrm{early}}[n]=0.7x[n]+0.35x[n-1600],\\
\hat y_{\mathrm{after}}[n]=g[n]\hat y_{\mathrm{early}}[n].
\end{gathered}\tag{6-39}$$

计算切换过渡窗 $[16000,17600)$、翻倍稳定窗 $[19200,28800)$ 与停播纯尾窗 $[32000,33600)$ 的解析均方与 PCM16 实测验证结果。

**参考答案**：$500\ \mathrm{Hz}$ 与 $730\ \mathrm{Hz}$ 在 $1600$ 点（$0.1\ \mathrm{s}$）内恰好完成 $50$ 个与 $73$ 个整数周期（且避开首尾淡入淡出），故切换窗与稳定窗内恒有 $x[n-1600]=x[n]$，两正交谱线满足帕塞瓦尔（Parseval）定理：

$$\begin{aligned}
P_x&=\frac{0.08^2+0.06^2}{2}=0.005,\\
P_{c x}&=c^2 P_x.
\end{aligned}\tag{6-40}$$

在切换窗内，真实回声等效系数 $c=0.7\times 2+0.35\times 1=1.75$，早参考残差系数 $0.7$，错误后乘残差系数 $1.75-2\times 1.05=-0.35$；稳定窗内三者依次为 $2.1$、$1.05$ 与 $0$。代入式(6-40)得解析均方表：

| 分量 | 切换窗解析均方 | 稳定窗解析均方 |
|---|---:|---:|
| 真实回声 | 0.0153125 | 0.02205 |
| 早参考固定残差 | 0.00245 | 0.0055125 |
| 错误后乘残差 | 0.0006125 | 0 |
| 晚参考固定残差 | 0 | 0 |

停播纯尾窗 $[32000,33600)$ 读取源末尾含 $320$ 点淡出包络的延迟样本，真实回声与早参考残差浮点均方分别约为 $0.002163$ 与 $0.000541$（后乘与晚参考残差均为 $0$）。经共同增益 $1$ 量化导出 16 位 PCM 后，切换窗错误后乘残差实际 PCM 均方约为 $0.00061252$，与解析值 $0.0006125$ 在 16 位量化精度内高度吻合。

将尾窗 $1600$ 点解码送入 §6.4.1 活动检测基线（$160$ 点帧，RMS 门限 $0.001$，绝对 NCC 门限 $0.85$），十个 $10\ \mathrm{ms}$ 帧全部误判为“仅近端”操作标签，对应图69(d)帧中心 $5$～$95\ \mathrm{ms}$ 与帧末样本 $32160$～$33600$，印证停播纯回声尾声不可误作近端语音真值。

完整 PCM 整数能量账本与只读校验脚本见[参考时序音频生成脚本](../codes/chapters/ch06/examples/generate_reference_audio.py)与[独立清单](../codes/chapters/ch06/reference_audio/MANIFEST.json)，六条试听音频如下：

- [增益前的早参考](../codes/chapters/ch06/reference_audio/reference_early.wav)
- [增益后的晚参考](../codes/chapters/ch06/reference_audio/reference_late.wav)
- [包含完整尾部的真实回声](../codes/chapters/ch06/reference_audio/reference_echo.wav)
- [早参考固定预测的残差](../codes/chapters/ch06/reference_audio/reference_early_residual.wav)
- [错误后乘当前增益的残差](../codes/chapters/ch06/reference_audio/reference_wrong_gain_residual.wav)
- [晚参考固定预测的残差](../codes/chapters/ch06/reference_audio/reference_late_residual.wav)

<a id="e06-29"></a>

#### E06-29：奇次幂基与正交 Legendre 基的 Hammerstein 条件数及坐标解耦

设归一化参考幅度服从均匀分布 $x\sim\mathcal U(-1,1)$（偶次矩 $\mathbb{E}[x^{2k}]=1/(2k+1)$，奇次矩为 $0$）。对比三支路奇次幂基 $\vec\psi_{\mathrm{pow}}(x)=[x,x^3,x^5]^\top$ 与三支路奇次 Legendre 正交基 $\vec\psi_{\mathrm{leg}}(x)=[P_1(x),P_3(x),P_5(x)]^\top$：

$$\begin{aligned}
P_1(x)&=x,\qquad
P_3(x)=\frac{1}{2}(5x^3-3x),\\
P_5(x)&=\frac{1}{8}(63x^5-70x^3+15x).
\end{aligned}\tag{6-41}$$

给定真实无记忆三次—五次奇对称失真 $y(x)=x-0.5x^3+0.63x^5$（即幂基系数 $\vec c_{\mathrm{pow}}=[1,-0.5,0.63]^\top$），求两套基的二阶矩 Gram 矩阵条件数、Legendre 展开权重及单支路最佳线性截断增益（代码见[非线性与立体声核心模块](../codes/chapters/ch06/core/nonlinear_and_stereo.py)）。

**参考答案**：

1. **奇次幂基与单位方差归一化幂基的条件数**：对 $p,q\in\{1,3,5\}$，原始幂基相关矩阵元素为 $1/(p+q+1)$：

    $$\mathbf R_{\mathrm{pow}}=\begin{bmatrix}
    1/3&1/5&1/7\\
    1/5&1/7&1/9\\
    1/7&1/9&1/11
    \end{bmatrix},\qquad
    \det\mathbf R_{\mathrm{pow}}=\frac{256}{22\,920\,975}.$$

    其特征多项式为 $\mu^3-\frac{131}{231}\mu^2+\frac{19\,816}{1\,091\,475}\mu-\frac{256}{22\,920\,975}=0$，三特征值依次约 $0.5330817, 0.0333904, 6.27468\times 10^{-4}$，条件数高达 $\kappa_2(\mathbf R_{\mathrm{pow}})\approx 849.58$。

    作为对照，两支路 $\{x,x^3\}$ 的 $2\times 2$ 子阵迹 $T=\frac{1}{3}+\frac{1}{7}=\frac{10}{21}$、行列式 $D=\frac{1}{21}-\frac{1}{25}=\frac{4}{525}$，解二次方程得 $\lambda_\pm=\frac{25\pm\sqrt{541}}{105}$，故条件数为 $\frac{25+\sqrt{541}}{25-\sqrt{541}}\approx 27.73$。

    左右同乘 $\mathbf D_s=\operatorname{diag}(\sqrt{3},\sqrt{7},\sqrt{11})$ 化为单位方差相关阵 $\widetilde{\mathbf R}_{\mathrm{pow}}=\mathbf D_s\mathbf R_{\mathrm{pow}}\mathbf D_s$，非对角互相关依次为 $\rho_{13}=\frac{\sqrt{21}}{5}\approx 0.9165$、$\rho_{15}=\frac{\sqrt{33}}{7}\approx 0.8207$、$\rho_{35}=\frac{\sqrt{77}}{9}\approx 0.9750$。

    其单位方差特征方程为 $\lambda^3-3\lambda^2+\frac{53\,176}{99\,225}\lambda-\frac{256}{99\,225}=0$，三特征值约 $2.8095820, 0.1854668, 0.0049512$，条件数仍高达 $\kappa_2(\widetilde{\mathbf R}_{\mathrm{pow}})\approx 567.45$（两支路为 $(1+\rho_{13})/(1-\rho_{13})\approx 22.96$）；

2. **Legendre 正交基与坐标解耦**：在 $\mathcal U(-1,1)$ 上，未缩放 Legendre 基二阶矩矩阵严格对角化为 $\operatorname{diag}(1/3,1/7,1/11)$（条件数骤降至 $11/3\approx 3.6667$）；乘 $[\sqrt{3},\sqrt{7},\sqrt{11}]$ 标准正交化后条件数精确等于 $1$。由式(6-41)逐阶反解出幂基关于 Legendre 基的表达式：

    $$\begin{aligned}
    x&=P_1,\qquad
    2P_3=5x^3-3x\Longrightarrow x^3=\frac{3}{5}P_1+\frac{2}{5}P_3,\\
    8P_5&=63x^5-70\left(\frac{3}{5}P_1+\frac{2}{5}P_3\right)+15P_1
         =63x^5-27P_1-28P_3\\
    &\Longrightarrow x^5=\frac{27}{63}P_1+\frac{28}{63}P_3+\frac{8}{63}P_5
                        =\frac{3}{7}P_1+\frac{4}{9}P_3+\frac{8}{63}P_5.
    \end{aligned}$$

    将上三角变换矩阵左乘幂基系数 $\vec c_{\mathrm{pow}}$ 得精确 Legendre 权重：

    $$\begin{aligned}
    \vec w_{\mathrm{leg}}
    &=\begin{bmatrix}
      1&3/5&3/7\\
      0&2/5&4/9\\
      0&0&8/63
      \end{bmatrix}
      \begin{bmatrix}1\\-0.5\\0.63\end{bmatrix}
     =\begin{bmatrix}97/100\\2/25\\2/25\end{bmatrix}
     =\begin{bmatrix}0.97\\0.08\\0.08\end{bmatrix}.
    \end{aligned}$$

    因各阶正交解耦（$\mathbb{E}[P_p P_q]=\frac{1}{2q+1}\delta_{pq}$），截断为纯线性单支路时的最小均方最优线性增益 $\mathbb{E}[x y(x)]/\mathbb{E}[x^2]=3(\frac{1}{3}-\frac{0.5}{5}+\frac{0.63}{7})=0.97$，直接等于首项权重 $w_{\mathrm{leg},1}$，增删高阶项不推翻已学线性支路。总二阶矩亦按正交平方和无交叉项拆解：

    $$\begin{aligned}
    \mathbb{E}[y^2(x)]
    &=\frac{w_{\mathrm{leg},1}^2}{3}
      +\frac{w_{\mathrm{leg},3}^2}{7}
      +\frac{w_{\mathrm{leg},5}^2}{11}\\
    &=\frac{9409}{30000}+\frac{4}{4375}+\frac{4}{6875}\\
    &=\frac{9409}{30000}+\frac{72}{48125}
     =\frac{727\,949}{2\,310\,000}\approx 0.315129,
    \end{aligned}$$

    其中线性解释方差约 $0.313633$，三五次残余非线性方差约 $0.0014961$。

<a id="e06-30"></a>

#### E06-30：立体声时变全通去相关、物理 ANC 因果期限与主从双滤波器切换

针对 §6.1、§6.4、§6.7～§6.8 的三项工程边界作精确算术复核（代码见[非线性与立体声核心模块](../codes/chapters/ch06/core/nonlinear_and_stereo.py)）：

1. **TV-APF 满秩复算**：设远端单声源 $s=[1,0,0,1,0]$（负时刻为零），左声道 $x_1[n]=s[n]$，右声道串接因果一阶全通 $x_2[n]=-a_n x_2[n-1]+a_n s[n]+s[n-1]$，每声道配两抽头路径（行向量 $[x_1[n],x_1[n-1],x_2[n],x_2[n-1]]$）。取 $n\in\{0,1,3,4\}$ 四拍快拍，证明固定 $a_n\equiv 0.5$ 秩亏，再用阶跃系数 $a=[0,0,0,0.5,0.5]$ 复算满秩恢复。

2. **物理 ANC 的亚毫秒因果时延期限**：设声速 $c=343\ \mathrm{m/s}$、采样率 $f_s=16\ \mathrm{kHz}$，主动噪声控制（ANC）要求次级扬声器发出的反相声波在噪声到达目标点之前及时抵达，其电声飞行因果不等式为：

    $$\tau_{\mathrm{elec}}\le\tau_{\mathrm{acoust}}-\tau_{\mathrm{sec}}.\tag{6-42}$$

    取主声路 $d_{\mathrm{p}}=0.12\ \mathrm{m}$、次级声路 $d_{\mathrm{s}}=0.02\ \mathrm{m}$，求出允许的最大电子处理时延 $\tau_{\mathrm{elec,max}}$（单位 $\mathrm{ms}$ 及采样点数），并与 $N=128$（$8\ \mathrm{ms}$）分块 PBFDAF 以及开环数字 AEC 对比。车载座舱通话增强（ICC）的 ITU-T P.1150 到达差与梳状陷波专题见[第 11 章 §11.4](11_selection-guide.md#sec-11-4) 与练习 [E11-22](11_selection-guide.md#e11-22)；

3. **主/阴影双滤波器三态门控**：设主/阴影窗口残差能量为 $E_{\mathrm{fg}}>0,E_{\mathrm{sh}}\ge 0$、相干度为 $c_{xd}\in[0,1]$，阈值 $\eta_{\mathrm{copy}}=0.25,\eta_{\mathrm{reset}}=2.0,\tau_c=0.8$：

    $$\begin{aligned}
    \text{Copy }\vec w_{\mathrm{sh}}\to\vec w_{\mathrm{fg}}
    &\iff (E_{\mathrm{sh}}<\eta_{\mathrm{copy}}E_{\mathrm{fg}})
          \land(c_{xd}\ge\tau_c),\\
    \text{Reset }\vec w_{\mathrm{fg}}\to\vec w_{\mathrm{sh}}
    &\iff E_{\mathrm{sh}}>\eta_{\mathrm{reset}}E_{\mathrm{fg}}.
    \end{aligned}\tag{6-43}$$

    判定三窗口动作：A（$E_{\mathrm{fg}}=1.28,E_{\mathrm{sh}}=0.08,c_{xd}=0.95$）、B（$1.00,2.50,0.25$）、C（$1.00,0.20,0.30$）。

**参考答案**：

1. **LTI 秩亏 vs TV-APF 满秩**：固定 $a_n\equiv a$ 时恒满足 $(x_2[n]+ax_2[n-1])-(ax_1[n]+x_1[n-1])=0$，非零向量 $[-a,-1,1,a]^\top$ 落入零空间；取 $a\equiv 0.5$ 得 $x_2=[1/2,3/4,-3/8,11/16,21/32]$，$\det\mathbf U_{\mathrm{lti}}=0$（秩 $3<4$）。改用阶跃系数 $a=[0,0,0,0.5,0.5]$ 后得 $x_2=[0,1,0,0.5,0.75]$：

    $$\mathbf U_{\mathrm{tv}}=\begin{bmatrix}
    1&0&0&0\\
    0&1&1&0\\
    1&0&0.5&0\\
    0&1&0.75&0.5
    \end{bmatrix},\qquad
    \det\mathbf U_{\mathrm{tv}}=0.25\neq 0.$$

    对真实立体声路径 $\vec h_{\mathrm{true}}=[0.8,0.2,0.4,0.1]^\top$（四拍回声 $[0.8,0.6,1.0,0.55]^\top$），$\mathbf U_{\mathrm{tv}}^{-1}\vec y$ 唯一精确恢复 $\vec h_{\mathrm{true}}$；

2. **ANC 亚毫秒因果期限**：主次声路飞行时差给出允许的最大电子处理时延仅为 $\tau_{\mathrm{elec,max}}=(0.12-0.02)/343\ \mathrm{s}\approx 0.2915\ \mathrm{ms}$（约 $4.66$ 个采样）。$N=128$（$8\ \mathrm{ms}$）分块 PBFDAF 仅凑块等待便超标约 $27.44$ 倍，无法用于宽带因果物理 ANC；而数字开环 AEC 是在上行发送侧对内存缓冲做波形相减，对齐 $50\ \mathrm{ms}$ 乃至更长环路延迟仍可正常运行；

3. **双滤波器三态判定**：窗口 A 为单讲突变，$E_{\mathrm{sh}}/E_{\mathrm{fg}}=0.0625<0.25$ 且 $c_{xd}=0.95\ge 0.8$，触发正向扶正拷贝 `copy_shadow_to_foreground`；窗口 B 为双讲阴影发散，比值 $2.5>2.0$，触发反向纠偏重置 `reset_shadow_from_foreground`；窗口 C 中阴影滤波器在双讲期过拟合压低近端使比值降至 $0.20<0.25$，但相干度仅 $c_{xd}=0.30<0.8$，被相干门限拦截，输出 `hold` 保护主滤波器不被污染。

<a id="e06-31"></a>

#### E06-31：PBFDKF 双讲观测方差抬升 $\Psi_e$ 与状态遗忘因子 $A$ 的稳态权衡

承接 §6.6.5 的单频点状态空间频域卡尔曼 AEC 模型，见[第 6 章综合实验脚本](../codes/chapters/ch06/chapter06_experiments.py)中的双讲与遗忘因子复算。为避免时间下标与全章频点下标 $k$ 撞车，本题统一沿用块下标 $m$，设状态转移方程为 $W_{m+1}=A W_m+\Delta W_m$；其中本题符号 $(A,\Psi_\Delta,\Psi_e)$ 与 §6.6.5 式(6-27)中的 $(a,\Phi_m,\Psi_m)$ 一一对应，且过程噪声方差取 $\Psi_\Delta=(1-A^2)\sigma_W^2$。

取真实回声路径 $W=1.0$、第 $m=0$ 块先验估计 $\hat W_0^-=0.8$、先验误差方差 $P_0^-=0.04$、参考 $X=1.0$、背景底噪 $v=0$；此时初值误差 $\widetilde W_0=W-\hat W_0^-=0.2$，归一化失配为 $20\log_{10}(|\widetilde W_0|/|W|)=-13.98\ \mathrm{dB}$。

1. 对比强近端双讲突发（$s=2.0$，先验残差 $e=\widetilde W_0 X+s=2.2$）下的三种更新工况，求出各自的卡尔曼增益 $K=P_0^-X^*/(P_0^-|X|^2+\Psi_e)$、后验权重 $\hat W_1$、后验误差 $\widetilde W_1=W-\hat W_1$ 及相对初值误差的变化量 $20\log_{10}(|\widetilde W_1|/|\widetilde W_0|)$：

    - (a) **纯净远端单讲**（$s=0,e=0.2$，$\Psi_e=0.01$）；
    - (b) **无保护双讲**（$s=2.0,e=2.2$，沿用 $\Psi_e=0.01$）；
    - (c) **观测方差自适应 PBFDKF**：令 $s=2.0,e=2.2$，取瞬时残差功率估计 $\hat\Psi_e=|e|^2=4.84$，并核对扣除路径方差的极大似然估计 $\hat\Psi_e^{\mathrm{ML}}=\max(0,|e|^2-|X|^2P_0^-)=4.80$ 与反相突发 $s=-2.0$。

2. 在平稳单讲条件（$\sigma_W^2=1.0,|X|=1.0,\Psi_e=0.01$）下，求解一维离散代数 Riccati 不动点 $P_\infty^-=A^2 P_\infty+\Psi_\Delta$、$P_\infty=\Psi_e P_\infty^-/(P_\infty^-+\Psi_e)$，对比遗忘因子 $A=0.999$ 与 $A=0.99$ 的有效记忆长度、稳态跟踪增益 $K_\infty$ 与稳态过剩误差底 $P_\infty$。

**参考答案**：

1. **三种更新工况精确对照**：

| 更新工况 | 残差 $e$ | 观测方差 $\Psi_e$ | 卡尔曼增益 $K$ | 后验权重 $\hat W_1$ | 后验误差 $\widetilde W_1$ | 相对初值误差变化（dB） | 归一化失配（dB） |
|---|---:|---:|---:|---:|---:|---:|---:|
| (a) 纯净远端单讲 | $0.20$ | $0.01$ | $0.800000$ | $0.960000$ | $+0.040000$ | $-13.98$ | $-27.96$ |
| (b) 无保护双讲 | $2.20$ | $0.01$ | $0.800000$ | $2.560000$ | $-1.560000$ | $+17.84$ | $+3.86$ |
| (c) 自适应 PBFDKF（$\hat\Psi_e=\lvert e\rvert^2$） | $2.20$ | $4.84$ | $0.008197$ | $0.818033$ | $+0.181967$ | $-0.82$ | $-14.80$ |

解析核对如下：(a) 单讲时 $K=0.04/0.05=4/5=0.80$，权重推进至 $\hat W_1=0.96$，误差由 $0.20$ 缩减至 $0.04$（下降 $-13.98\ \mathrm{dB}$，后验方差 $P_1=0.008$）。(b) 双讲期若漏抬 $\Psi_e$，$K=0.80$ 把强近端直接灌入权重，使 $\hat W_1=0.80+0.80\times 2.20=2.56$，误差由 $0.20$ 暴涨至 $-1.56$（发散 $+17.84\ \mathrm{dB}$）。

(c) 启用瞬时方差 $\hat\Psi_e=4.84$ 后，增益自动压低近百倍至 $K=0.04/4.88=1/122\approx 0.008197$，权重位移仅 $+11/610\approx +0.018033$，后验误差 $|\widetilde W_1|=111/610\approx 0.181967<0.20$，$P_1\approx 0.039672$。

若改用扣除路径项的 $\hat\Psi_e^{\mathrm{ML}}=4.80$，得 $K=1/121\approx 0.008264$、$\widetilde W_1=2/11\approx 0.181818$；即便遇最不利反相双讲 $s=-2.0$（$e=-1.8,\hat\Psi_e=3.24$），$K=1/82\approx 0.012195$ 亦将权重漂移限制在 $-0.021951$（误差仅微增 $+0.90\ \mathrm{dB}$），定量表明在线 $\hat\Psi_e$ 估计如何以连续软门控取代脆弱的二值硬冻结。

呼应 §6.6.5 的边界说明：此处 $|e|^2=4.84$ 与扣减路径方差后的 $\hat\Psi_e^{\mathrm{ML}}=4.80$ 效果几乎一致，是因为滤波器已经基本收敛（$|X|^2P_0^-=0.04$ 很小）且遭遇突发强双讲；若换成冷启动或单讲路径突变工况，直接把 $|e|^2$ 当成观测方差就会把路径误差误判为双讲并误锁死权重，必须先扣除 $|X|^2P_m^-$ 并结合路径突变检测。

2. **状态遗忘因子 $A=0.999$ 对 $A=0.99$ 的稳态权衡**：在 $|X|=1$ 下，由 $K_\infty=P_\infty^-/(P_\infty^-+\Psi_e)$ 与 $P_\infty=(1-K_\infty)P_\infty^-=\Psi_e P_\infty^-/(P_\infty^-+\Psi_e)$ 立即核验不动点恒等式 $P_\infty=K_\infty\Psi_e$。将 $P_\infty$ 代入时间预测 $P_\infty^-=A^2 P_\infty+\Psi_\Delta$ 并两边同乘正分母 $P_\infty^-+\Psi_e$ 整理成一元二次方程：

    $$\begin{aligned}
    P_\infty^-(P_\infty^-+\Psi_e)
    &=A^2\Psi_e P_\infty^-+\Psi_\Delta(P_\infty^-+\Psi_e),\\
    (P_\infty^-)^2+b\,P_\infty^--\Psi_\Delta\Psi_e&=0,
    \qquad b\triangleq\Psi_e(1-A^2)-\Psi_\Delta,\\
    P_\infty^-&=\frac{-b+\sqrt{b^2+4\Psi_\Delta\Psi_e}}{2}.
    \end{aligned}$$

    因常数项 $-\Psi_\Delta\Psi_e<0$，求根公式给出唯一正不动点；另由衰减至 $e^{-1}$ 的条件 $A^\tau=e^{-1}$ 取自然对数得有效记忆时间常数 $\tau=-1/\ln A$。分别代入两组遗忘因子：

    - **$A=0.999$**：过程噪声 $\Psi_\Delta=1-0.999^2=0.001999$，$b=0.01\times 0.001999-0.001999\approx -0.00197901$，时间常数 $\tau=-1/\ln(0.999)\approx 999.50$ 块，求得 $P_\infty^-\approx 0.005569$、稳态增益 $K_\infty\approx 0.357686$、稳态后验误差方差 $P_\infty=K_\infty\Psi_e\approx 0.003577$（$-24.46\ \mathrm{dB}$）；
    - **$A=0.99$**：过程噪声放大近 $10$ 倍至 $\Psi_\Delta=1-0.99^2=0.019900$，$b=-0.019701$，时间常数缩短 $10$ 倍至 $\tau\approx 99.50$ 块，求得 $P_\infty^-\approx 0.027056$、稳态跟踪增益升至 $K_\infty\approx 0.730139$（为 $A=0.999$ 的 $2.04$ 倍），但稳态过剩误差底同步抬高 $+3.10\ \mathrm{dB}$ 至 $P_\infty\approx 0.007301$（$-21.37\ \mathrm{dB}$）。

<a id="e06-32"></a>

#### E06-32：残余回声抑制维纳地板增益 $G_{\min}$ 与舒适噪声（CNG）电平匹配

承接 §6.5.1 的频域残余回声抑制与舒适噪声合成模型（见[第 6 章综合实验脚本](../codes/chapters/ch06/chapter06_experiments.py)中的 RES 与 CNG 匹配复算）：在线性 AEC 输出的单个频点上，记近端语音功率谱密度为 $\hat\Phi_{ss}$、残余回声功率谱密度为 $\hat\Phi_{bb}$（对应 §6.5.1 的 $\hat\Phi_{e_{\mathrm{res}}}$）、平稳背景底噪功率谱密度为 $\hat\Phi_{vv}=0.01$（$-20.00\ \mathrm{dB}$）。采用带最小增益地板 $G_{\min}=0.1$（$-20.00\ \mathrm{dB}$）的维纳 RES 增益：

$$G_{\mathrm{RES}} = \max\!\left(G_{\min},\;\frac{\hat\Phi_{ss}}{\hat\Phi_{ss}+\hat\Phi_{bb}+\hat\Phi_{vv}}\right).$$

对以下两种典型语音帧分别计算未钳位增益、实际增益 $G_{\mathrm{RES}}$、残余回声抑制量（dB）、近端语音衰减量（dB）以及不加 CNG 时的输出背景噪声底，再按 $\Phi_{\mathrm{CNG}}=\max\bigl(0,(1-G_{\mathrm{RES}}^2)\hat\Phi_{vv}\bigr)$ 计算维持恒定背景底噪 $\Phi_{\mathrm{target}}=\hat\Phi_{vv}=0.01$ 所需的舒适噪声注入功率：

- (a) **远端单讲帧**：$\hat\Phi_{ss}=0$，$\hat\Phi_{bb}=0.25$，$\hat\Phi_{vv}=0.01$；
- (b) **双讲帧**：$\hat\Phi_{ss}=1.0$，$\hat\Phi_{bb}=0.25$，$\hat\Phi_{vv}=0.01$。

**参考答案**：

| 帧类型 | 未钳位增益 | 实际 $G_{\mathrm{RES}}$ | 回声抑制 / 语音衰减 | 无 CNG 输出底噪（跌落） | 注入 $\Phi_{\mathrm{CNG}}$（幅度系数） | 加 CNG 后输出底噪（起伏） |
|---|---:|---:|---:|---:|---:|---:|
| (a) 远端单讲 | $0.000000$ | $0.100000$（钳位） | $20.00\ \mathrm{dB}$ / $-20.00\ \mathrm{dB}$ | $1.00\times 10^{-4}$（$-40.00\ \mathrm{dB}$，跌 $-20.00\ \mathrm{dB}$） | $0.009900$（$0.994987$） | $0.010000$（$0.00\ \mathrm{dB}$） |
| (b) 双讲 | $0.793651$ | $0.793651$（未钳位） | $2.01\ \mathrm{dB}$ / $-2.01\ \mathrm{dB}$ | $0.006299$（$-22.01\ \mathrm{dB}$，跌 $-2.01\ \mathrm{dB}$） | $0.003701$（$0.608374$） | $0.010000$（$0.00\ \mathrm{dB}$） |

逐项核对如下：(a) 远端单讲帧无近端语音，未钳位维纳增益归零，地板钳位输出 $G_{\mathrm{RES}}=G_{\min}=0.1$（$-20.00\ \mathrm{dB}$），将残余回声功率由 $0.25$ 压低 $20.00\ \mathrm{dB}$ 至 $0.0025$；但若不补舒适噪声，平稳底噪会被同步压低 $20.00\ \mathrm{dB}$ 至 $0.1^2\times 0.01=10^{-4}$（$-40.00\ \mathrm{dB}$），在单讲与沉默切换处制造明显的“死寂抽吸（dead-air pumping）”。

(b) 双讲帧中 $G_{\mathrm{RES}}=1.0/(1.0+0.25+0.01)=50/63\approx 0.793651>G_{\min}$，近端语音仅衰减 $20\log_{10}(50/63)\approx -2.01\ \mathrm{dB}$（残余回声同步衰减 $2.01\ \mathrm{dB}$ 至 $0.157470$），无 CNG 时输出底噪为 $(50/63)^2\times 0.01=25/3969\approx 0.006299$（$-22.01\ \mathrm{dB}$）。

(c) 注入互不相关舒适噪声后，单讲帧补入 $\Phi_{\mathrm{CNG}}=0.99\times 0.01=0.009900$（幅度系数 $\sqrt{0.99}\approx 0.994987$），双讲帧补入 $\Phi_{\mathrm{CNG}}=(1-(50/63)^2)\times 0.01=1469/396900\approx 0.003701$（幅度系数 $\approx 0.608374$），两帧合成总背景噪声均精确等于 $G_{\mathrm{RES}}^2\hat\Phi_{vv}+\Phi_{\mathrm{CNG}}=0.010000$（$-20.00\ \mathrm{dB}$，起伏 $0.00\ \mathrm{dB}$）。

注：本题采用的是 §6.5.1 说明的**联合回声与降噪维纳增益**（把残余回声 $\hat\Phi_{bb}$ 与底噪 $\hat\Phi_{vv}$ 一并压制），因此在无近端语音的(a)帧中未钳位增益直接归零，这也更凸显了 CNG 在联合抑制架构下填平背景抽吸的必要性。

<a name="sec-6-11"></a>

### 6.11 延伸阅读

纵观近年学术与工业演进，声学回声消除的前沿探索主要聚焦在四条脉络上：以轻量深度网络在线估计自适应步长或卡尔曼状态空间噪声协方差、在多麦克风多扬声器阵列中联合优化回声抵消与空间干扰抑制、融合低延迟声纹条件实现个性化全双工拾音，以及构建契合人耳双讲听感的非侵入式可微评价指标。研读新文献时，养成先核查“是否严格因果、总帧级延迟多少毫秒、参考取自播放链何处、双讲信回比分布如何”四个前提的习惯，有助于看清算法的真实工程边界。

1. **Hänsler & Schmidt, *Acoustic Echo and Noise Control: A Practical Approach*（Wiley, 2004）**——系统涵盖自适应滤波理论、子带/频域实现、双讲控制、残余抑制与免提通信整机工程（[Wiley 在线专著页](https://onlinelibrary.wiley.com/doi/book/10.1002/0471678406)）。
2. **Benesty et al., *Advances in Network and Acoustic Echo Cancellation*（Springer, 2001）**——深入阐述频域分区、比例自适应（PNLMS/IPNLMS）与立体声非唯一性理论。
3. **Enzner et al., *Acoustic Echo Control*（收录于 *Academic Press Library in Signal Processing*, vol. 4, ch. 30, pp. 807–877, Elsevier, 2014）**——从状态空间频域卡尔曼滤波（FDKF）视角贯通线性抵消、残余后置滤波、非线性建模与多通道扩展（[出版社章节页](https://www.sciencedirect.com/science/article/pii/B9780123965011000303)）。
4. **Breining et al., "Acoustic Echo Control: An Application of Very-High-Order Adaptive Filters," *IEEE Signal Processing Magazine*, 1999**——梳理长冲激响应、非线性、双讲与路径时变四大经典工程挑战（链接见 §6.1.1）。
5. **中文工程参考**：《语音识别服务实战》第 3.4 节，结合远场语音交互前端介绍系统接入要点。

---

> 📄 本篇信息：配图 16 张（另引用第 10 章图 22） ｜ [回首页](00_overview.md)
