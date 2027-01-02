🌐 **简体中文** ｜ [English](../chapters_en/10_engineering-practice.md)

> **第 10 章 · 工程实现、评测与产业实践** ｜ [导读首页](00_overview.md) ｜ 上一篇：[第 9 章](09_source-tracking.md) ｜ 下一篇：[第 11 章](11_selection-guide.md)

---

## 10. 工程实现、评测与产业实践

> **章首导航**
>
> - **按基础直跳**：**零基础读者**先花 1 分钟试听下方 G09 工程故障听诊室，打开管线实验室体验“假绿灯陷阱”，再按第一轨顺读 `§10.1→§10.7`（标 `[★★ 进阶选读]` 的有状态 Farrow 内插与 `Q1.15` 宽累加器首遍可跳过）；**已熟悉嵌入式 DSP 的工程师**可直跳 [§10.1.1](#sec-10-1-1)（WOLA 整窗延迟与 DAG 账本）、[§10.2.1](#sec-10-2-1)（SRO $1.25\ \mathrm s$ 反相倒计时与 Farrow）、[§10.4](#sec-10-4)（`Q1.15` 平方下溢与 $\mathrm{RTF}_{\mathrm{cpu}}$ 排队违约）、[§10.5](#sec-10-5)（全书评测规范与多人 WER）及 [§10.7](#sec-10-7)（坏麦盲诊与子阵重算）。
> - **三档参考耗时**：速览 **45 分钟**（听 G09 + 拆穿实时三大杀手与评测矩阵）｜ 精读 **2.5 小时**（手算增益树、CIC 位宽、SRO 倒计时、排队截止期与坏麦反例）｜ 动手 **5 小时**（实操 `pipeline-lab`、`toy11` 与 28 道练习）。
> - **跨章接力棒**：承接[第 6–9 章](09_source-tracking.md)已打通的 AEC、WPE、分离与追踪核心算法；本章把离线算法装进真实嵌入式芯片，统一收口实时三大杀手、硬件时钟同步、定点算力预算、全书评测体系与坏麦自愈闭环；下一站[第 11 章](11_selection-guide.md)将把全部算法模块与工程约束汇成全场景产品选型与验收总指南。

> **本章一句话**：实验室离线跑分再漂亮的阵列算法，装进真实芯片后常被**实时三大杀手（WOLA 整窗延迟、SRO 晶振漂移、级联顺序错位）**瞬间击穿；本章打通全链路架构、**SRO 时钟同步（全书规范定义）**、定点算力预算、**全书评测指标体系（全书规范定义）**与坏麦自愈闭环。

**学完本章你能掌握：**

1. 拆穿实时三大杀手：用“四层 Hann² 彩带叠罗汉”看懂 WOLA 结构延迟为何等于整窗 $N$，用 $t_{\mathrm{null}}=1/(2f\rho_{\mathrm{sro}})$ 算出 $100\ \mathrm{ppm}$ 晶振频偏在 $4\ \mathrm{kHz}$ 下仅 **`1.25 s`** 就会反相静音，并手算 `BF → AEC` 切波束残差爆炸；
2. 掌握全双工 DMA 乒乓双缓冲与 Cache 一致性、电声增益树与亥姆霍兹谐振、PDM 抽取位宽与 ASRC/Farrow 跨块同步；
3. 精准核算 `Q1.15 / Q1.31 / FP32` 真实动态范围、单帧截止期违约与实时因子 $\mathrm{RTF}_{\mathrm{cpu}}$（避免“假绿灯陷阱”）；
4. 建立全书统一评测口径——覆盖 `SI-SDR / POLQA / STOI / P.340 / P.835` 与多人会议 `cpWER / tcpWER / ORC-WER / sa-WER`——以及坏麦在线盲诊与子阵重算。

<a id="clinic-g09"></a>

**先听真声，再看公式（真实人声工程故障听诊室 G09）**：下面五段 $16\ \mathrm{kHz}$、$3.6\ \mathrm s$、共用导出增益的真实男声对照，把前端最常见的三类工程灾难（音乐噪声、ADC 削波与 **`100 ppm` 晶振漂移扫频发闷**）摆到同一基准上盲听（试听前请先调低音量）：

| 听诊组 G09 成员 | 工程故障与条件 | 实测指标 | 听感指纹 |
|---|---|---|---|
| 1. [干净真实人声参考](../assets/real_audio_clinic/audio/g09_clean_ref.wav) | 未受链路污染的原声 | 基准参考 | 清晰自然，作为下方四段对照基准 |
| 2. [过减谱减法（音乐噪声）](../assets/real_audio_clinic/audio/g09_specsub_musical_noise.wav) | 含噪人声经 $\alpha=2.6$ 谱减 | SI-SDR `4.44 dB` | 背景闪烁短促“水滴叮咚”纯音斑点 |
| 3. [ADC 前置过载削波](../assets/real_audio_clinic/audio/g09_adc_clipping.wav) | 前端模拟增益过高削平波峰 | SI-SDR `2.02 dB` | 刺耳奇次谐波破音，后级 32 位浮点也救不回 |
| 4. [100 ppm SRO 漂移双麦相加](../assets/real_audio_clinic/audio/g09_sro_100ppm_drift.wav) | 两麦时钟差 $100\ \mathrm{ppm}$（$3.6\ \mathrm s$ 漂 $5.8$ 点） | 末段高频 `−2.90 dB` | 随播放推进高频周期性扫频发闷凹陷 |
| 5. [SRO 估计与重采样补偿恢复](../assets/real_audio_clinic/audio/g09_sro_compensated.wav) | 滑窗斜率估得 `100.04 ppm` 并重采样 | 末段恢复至 `−1.43 dB` | 消除相位渐闷，全程高频清亮稳定 |

**零安装交互实验 & 12 行微玩具入口**：

- **交互沙盒**：立即打开[端到端管线与实时延迟实验室](../assets/readme/lab/pipeline-lab.html)（或[在线体验](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html)），实操 **SRO 频偏滑块**、窗长 $N$/帧移 $H$ 瀑布，以及一键切换 **“假绿灯陷阱”预设**（看平均 $\mathrm{RTF}_{\mathrm{cpu}}<1$ 却连续掉帧爆音）；
- **动手微玩具**：配套脚本 [`micro_toys/toy11_realtime_three_killers.py`](../micro_toys/toy11_realtime_three_killers.py) 一键复现 WOLA 延迟 $=N$、SRO $100\ \mathrm{ppm}$ $1.25\ \mathrm s$ 反相死谷与 `BF → AEC` 切波束爆残差。器件料号、标准版次与 BOM 参考归档于[活体生态年鉴](../ecosystem/frontiers.md#二典型硬件料号总线规格与美元-bom-参考表)，源码审计见[工业部署研究手册](../codes/chapters/ch00/research/03_industrial_deployment.md)。

| 阅读轨道 | 建议覆盖范围 | 本遍学习目标 |
|---|---|---|
| **第一轨 · 核心主干（首遍顺读）** | `§10.1` → `§10.2`（增益树、谐振、SRO 主线与三杀手微玩具）→ `§10.3` 精要 → `§10.4`（`Q1.15/FP32`、$\mathrm{RTF}_{\mathrm{cpu}}$ 与排队）→ `§10.5`（全书评测规范）→ `§10.6`～`§10.7` | 彻底掌握实时三大杀手、硬件同步与内存期限预算、全书评测体系与坏麦自愈 |
| **第二轨 · `[★★ 进阶选读]`** | `§10.2.1` 有状态 Farrow 重采样与分布式节点、`§10.4.1` `Q1.15` 宽累加器细节 | 落地嵌入式定点算子与多设备 ASRC 闭环时按需精读 |

> **全书符号约定（N1–N10）**：本章严格确立两项全书唯一权威记号——**采样率相对频偏统一记为 $\rho_{\mathrm{sro}}$**（彻底区别于对角加载 $\varepsilon$），**实时因子统一记为 $\mathrm{RTF}_{\mathrm{cpu}}$**（彻底区别于相对传递函数 $\vec h_{\mathrm{rtf}}$）；噪声功率谱估计统一记为 $\hat\lambda_d$，STFT 频点—帧下标统一记 $[k,\ell]$。

<a name="sec-10-1"></a>

### 10.1 参考链路、实时三大杀手与端到端延迟

工业语音前端没有放之四海而皆准的单一流水线。图 22 展示了一套清晰的模块化架构，用于梳理核心信号流、物理回声闭环、三条可选扩展支路与两处高频失效红框：

![图22 远场语音前端：闭环声学回声、线性 AEC / RES 拆分与条件支路](../figures/fig22_pipeline.png)

沿图 22 自上而下读懂整条链路的因果逻辑：

- **核心实时主链**：`多麦同步采集 → 线性 AEC（逐麦消线性回声）→ WPE 去混响 → 解析波束形成（MVDR / GEV）→ 单路后处理（残余回声 + 降噪 + AGC）→ 唤醒与识别（KWS / ASR）`。播放参考须在混音、时变均衡与音量调节之后、DAC 与功放之前抽取；线性 AEC 只在波束前做线性减法，再经底部紫色虚线把残余回声谱与相干度旁路交给波束后的非线性抑制，避免提前破坏阵元间幅相结构。
- **两条红框关键失效点**：失效点 ① 指向时钟漂移（SRO）或扬声器非线性削顶，导致线性 AEC 失配；失效点 ② 指向方向偏差或掩码出错，导致自适应波束把目标语音当干扰误消。
- **三条可选扩展支路与底部协同门控**：移动单人走“AEC/WPE 后多通道抽头 → 声源定位 → 连续追踪 → 引导波束转向”；多人会议离线/分块转写走“活动标注 → 导引空间聚类（GSS）→ 空间协方差 → 解析波束”；高重叠场景则可用“去混响多通道特征 → 神经分离 / CSS → 逐流后处理 → 多路并行识别”替代解析波束；底部“双讲与语音活动门控”按实时状态统一协调 AEC 冻结、WPE 更新与波束统计。无外放设备可省去 AEC，近讲低混响设备可省去 WPE，固定方向座舱可省去实时追踪。

#### 杀手一：级联顺序错位（为什么必须是 `AEC → BF` 而非 `BF → AEC`？）

很多新手为了省 $M$ 倍算力，想把 $M$ 路麦克风先合成 1 路波束再做单路 AEC（`BF → AEC`）。仅当波束权重 $w_m$ **绝对固定不变**时，线性卷积交换律 $\sum_m w_m(h_m*x)=(\sum_m w_m h_m)*x$ 才成立；一旦自适应波束因说话人移动切换指向，等效回声路径瞬间突变，旧回声滤波器立刻彻底失配！

**2 抽头极简口算（切波束爆残差）**：设两只麦的真实房间回声路径分别为 $h_1=[1.0,\ 0.5]$、$h_2=[-1.0,\ 2.0]$。原本波束指向麦 1（权 $[1,0]$），某拍突然切换指向麦 2（权 $[0,1]$）：

- **正确顺序 `AEC → BF`**：每支麦各自用已收敛的独立线性滤波器把 $h_1,h_2$ 提前减干净，切波束瞬间合并残差为 $0\cdot(h_1-h_1)+1\cdot(h_2-h_2)=\mathbf{[0.0,\ 0.0]}$，丝滑无爆音；
- **错误顺序 `BF → AEC`**：后级单路 AEC 还记着旧路径 $\hat h=h_1=[1.0,0.5]$，切波束瞬间真实回声突变为 $h_2=[-1.0,2.0]$，瞬间爆出巨大残差脉冲 $h_2-h_1=\mathbf{[-2.0,\ 1.5]}$，必须重新收敛数百毫秒！

因此自适应多麦阵列普遍宁愿多付 $M$ 倍线性 AEC 算力，也要坚持 **`AEC → WPE → BF → 非线性 RES/NS/AGC`** 级联铁律（实测见下文 `toy11`）。

<a name="sec-10-1-1"></a>

#### 10.1.1 杀手二（WOLA 四层彩带叠罗汉）与 DAG 关键路径延迟

端到端延迟不能把各模块窗长或耗时简单相加，而应按五类物理等待（前瞻、缓冲、计算、调度、后端解码）沿关键路径核算。工程中第一大误算正是 **STFT / WOLA 的结构延迟**：在 $f_s=16\ \mathrm{kHz}$、窗长 $N=512$（$32\ \mathrm{ms}$）、帧移 $H=128$（$8\ \mathrm{ms}$，$75\%$ 重叠）下，很多人以为每 $8\ \mathrm{ms}$ 算一帧，延迟就是 $8\ \mathrm{ms}$——**大错特错！**

![图215：WOLA 四层半透明 Hann² 彩带叠罗汉：为何 32 ms = N 才准放行输出](../figures/fig215_wola_four_layer_hann.png)

盯住图 215 即可看清，标准对称 WOLA 采用 $\sqrt{\mathrm{Hann}/2}$ 分析与合成窗（乘积为 $0.5\operatorname{Hann}[n]$），为何必须等满整窗 **$N=512$ 点（$32\ \mathrm{ms}$）**才准放行输出：

- **图 215(a)** 中，四条错开 $8\ \mathrm{ms}$ 的半透明彩带（帧 0～3）像“四层叠罗汉”覆盖在稳态输出块（`24–32 ms`）上，四层权重叠加才精准凑满黑色虚线 `1.000`；
- **图 215(b)** 逐帧追踪该稳态输出块**块后沿（最晚收敛点）**的累计权重：第 1 帧到达（$8\ \mathrm{ms}$）时仅累计 `0.000019`（振幅几乎为零，不宜放行）；第 2 帧到达（$16\ \mathrm{ms}$）仅 `0.2531`；第 3 帧到达（$24\ \mathrm{ms}$）仅 `0.7531`；直到第 4 帧到达（$32\ \mathrm{ms} = N/f_s$）才精准凑满 **`1.0000`** 准予放行！

因此对称 WOLA 的稳态结构延迟恒为 $T_{\mathrm{WOLA}}=H/f_s+(N-H)/f_s=N/f_s$（另加未来前瞻 $K_{\mathrm{look}}H/f_s$）。想把分块等待压低到接近单帧移 $H$，必须换用三类非对称机制之一：① 后端只取频谱特征（DOA / VAD / KWS，无需逆变换）；② 线性 FIR 改用[重叠保留法 OLS](06_aec.md#sec-6-2-1)（满足 $H\le N-L+1$，直接截取逆变换末尾 $H$ 个无混叠点）；③ 采用短合成窗（$M_s\ll N$）的非对称低延迟窗对（延迟降至 $M_s/f_s$）。若声卡 DMA 周期与 $H$ 不整除（如 $160$ 点 vs $128$ 点），中间环形缓冲还会产生凑帧等待（推演见 [E10-08](#e10-08)）。

对于多分支并行有向无环图（DAG），设节点 $v$ 的前驱集合为 $\mathcal P(v)$、就绪时刻 $r_v$、完成时刻 $c_v$、自身耗时 $s_v$，系统总延迟由最慢的关键路径决定：

$$\begin{aligned}
r_v&=\max_{u\in\mathcal P(v)}c_u,\qquad c_v=r_v+s_v,
\end{aligned}\tag{10-1}$$

$$\begin{aligned}
L_p&=L_{p,\mathrm{look}}+L_{p,\mathrm{buf}}+L_{p,\mathrm{comp}}+L_{p,\mathrm{sched}}+L_{p,\mathrm{decode}},\\
L_{\mathrm{e2e}}&=\max_p L_p.
\end{aligned}\tag{10-2}$$

![图24 并行 DAG 关键路径与系统端到端延迟预算](../figures/fig24_latency_budget.png)

对齐图 24 两栏即可一眼掌握记账规则：

- **图 24(a)** 展示共享缓冲只计一次、并行分支取最大值：$32\ \mathrm{ms}$ 分帧缓冲后，分支 A（$4\ \mathrm{ms}$）与关键分支 B（$7\ \mathrm{ms}$）硬件并行再经 $3\ \mathrm{ms}$ 汇合，总耗时 $32+\max(4,7)+3=\mathbf{42\ \mathrm{ms}}$（若挤在单核串行则延至 $46\ \mathrm{ms}$）。
- **图 24(b)** 区分两类交付出口：采集/分帧 $32+$ 前瞻 $16+$ 计算 $14+$ 调度 $6=\mathbf{68\ \mathrm{ms}}$ 是连续音频输出延迟；再叠 $25\ \mathrm{ms}$ 判决确认窗得 **关键词决策延迟 $93\ \mathrm{ms}$**。底部灰条明确提醒：WPE、协方差平滑与卡尔曼滤波只读过去帧，属**因果历史**，不阻塞关键路径；VAD 尾音保持（hangover）同样只推迟句末事件，不推迟连续语音播放。

下表汇总 $16\ \mathrm{kHz}$、$N=512$、$H=128$（$8.00\ \mathrm{ms}$）、单帧计算 $3.50\ \mathrm{ms}$ 对称 WOLA 前端的硬件加算法延迟账本。口到耳通话一般目标 $<150\ \mathrm{ms}$（[ITU-T G.114](https://www.itu.int/rec/T-REC-G.114/en)），助听通透区间 $5$～$10\ \mathrm{ms}$，具体转换器群延迟与法规红线详见[活体生态年鉴](../ecosystem/frontiers.md#二典型硬件料号总线规格与美元-bom-参考表)：

| 延迟环节 | 异步上行（ms） | 同步乒乓回放（ms） | 物理来源与防重算说明 |
|---|---:|---:|---|
| ADC 抽取群延迟 | $0.98$ | $0.98$ | 典型线性相位约 $15.7/f_s$（低延迟模式约 $0.48\ \mathrm{ms}$） |
| 输入 DMA 攒帧 + OLA 后续等待 | $8.00 + 24.00$ | $8.00 + 24.00$ | 合为对称 WOLA 整窗延迟 $T_{\mathrm{WOLA}}=32.00\ \mathrm{ms}$，不重算首帧移 |
| DSP 计算 / 输出乒乓窗 | $+3.50$ | $+8.00$ | 异步直接加耗时；同步由 $8.00\ \mathrm{ms}$ 输出乒乓窗吸收，不重复相加 |
| DAC 滤波群延迟 | — | $0.22$ | 典型低延迟模式约 $3.5/f_s$ |
| **端到端总延迟** | **$36.48$** | **$41.20$** | 正式验收须报冷启动与稳态 $\mathrm{p50/p95/p99}$ 分位数 |

<a name="sec-10-1-2"></a>

#### 10.1.2 实时回调、无锁管线与全双工 DMA 乒乓双缓冲

实时音频回调线程由硬件时钟硬节拍触发，回调内不得调用 `malloc`、争用阻塞锁、写磁盘或直接运行波动剧烈的神经网络推理（参考 [PortAudio 回调准则](https://portaudio.com/docs/v19-doxydocs/writing_a_callback.html)）。工业软件统一采用**高优先级 ISR/回调搬运 + SPSC 无锁环形队列 + 实时 DSP 工作线程 + 低优先级异步遥测**架构。

在带 L1 写回缓存（Write-Back Cache）的嵌入式 DSP/MCU 上，最隐蔽的“周期卡带杂音”来自缓存一致性断层：**DMA 硬件搬运工只认主内存，看不见 CPU 手边的高速缓存草稿本**。

![图106：实时音频无锁管线与全双工 DMA 乒乓双缓冲架构](../figures/fig106_realtime_lockfree_dma.png)

沿全双工图 106 核对上下两条对称通路（硬件 DMA 中断域 → SPSC 无锁队列 → 用户态实时 DSP 与异步遥测）：

- **上路采集通路（RX Ping/Pong → RX SPSC）**：DMA 往 RX Ping 写新样时，DSP 读取已就绪的 RX Pong 之前必须执行 **`RX: Cache Invalidate`（读前失效）**，迫使 CPU 弃掉旧草稿从主内存取新声；否则会反复读出上一帧旧数据。
- **下路回放通路（TX SPSC → TX Ping/Pong）**：DSP 算好回放帧写入后、交付 DMA 放音前必须执行 **`TX: Cache Clean`（放前回写）**，把草稿本里的最新波形刷回主内存；否则 DAC 会重复播旧帧。
- **缓存行对齐与治本方案**：乒乓区首址与半块字节长须按 $32/64\ \mathrm B$ 缓存行对齐，或干脆在 MPU 中将该区域划为 **Non-Cacheable SRAM**（或紧耦合内存 DTCM）。

变长回调、缓冲满溢出语义（[`RingBuffer`](../codes/chapters/ch10/core/engineering.py) 与 [E10-03](#e10-03)、[E10-16](#e10-16)）、以及 Linux ALSA 故障恢复（`-EPIPE` 上下溢、`-ESTRPIPE` 挂起唤醒、`-ENODEV` 拔出）均须遵守一条底线：**驱动恢复成功不等于时间轴无丢样**；无法确证缺口长度时应标为未知并通知 AEC/ASRC/WPE 重对齐。真机校准延迟时，可采用**交替插入两档已知软件延迟（如 $60\ \mathrm{ms}$ vs $100\ \mathrm{ms}$）差分消偏法**，相减抵消固定声学环回与驱动偏置后独立核验时间戳增量精度（算术配对见 [E10-17](#e10-17)）。

**移动端 Android 采集直通防坑**：选用 `VOICE_COMMUNICATION` 时系统 HAL 会悄悄挂载单麦降噪与 AGC，一旦两路通道增益失配 $20\%$ 即可毁掉心形阵后方零陷（[E10-27](#e10-27)）。开发原生多麦算法时须查询 `PROPERTY_SUPPORT_AUDIO_SOURCE_UNPROCESSED`，以 Oboe/AAudio 显式请求 `InputPreset::Unprocessed` + 低延迟独占模式，并用静音与扫频自检确认未污染 PCM。

<a name="sec-10-2"></a>

### 10.2 拾音、SRO 时钟同步（全书规范定义）与增益标定

硬件拾音链决定了多麦前端的物理上限。首先须将麦克风本底噪声（EIN）、前置增益（PGA）、ADC 有效位数（ENOB）与声学过载点（AOP）放到同一声压标尺上算清**串联增益树**；其中满幅正弦 $\mathrm{SINAD}\approx 6.02\,\mathrm{ENOB}+1.76\ \mathrm{dB}$。

以灵敏度 $-38\ \mathrm{dBV/Pa}$、$\mathrm{EIN}=28\ \mathrm{dB\ SPL}$、$\mathrm{AOP}=126\ \mathrm{dB\ SPL}$ 的硅麦为例，接入 $0\ \mathrm{dBV}$ 满幅、$\mathrm{ENOB}=14.5$（底噪 $-89.05\ \mathrm{dBFS}$）的 ADC：

- PGA 设 $+6\ \mathrm{dB}$ 保住了 $126\ \mathrm{dB\ SPL}$ 不削波，但麦底噪 $-98\ \mathrm{dBFS}$ 被 ADC 底噪淹没，系统等效底噪恶化 $9.5\ \mathrm{dB}$ 至 **$37.5\ \mathrm{dB\ SPL}$**；
- PGA 抬到 $+18\ \mathrm{dB}$ 把系统底噪拉回 **$29.7\ \mathrm{dB\ SPL}$**，但满幅天花板掉到 $114\ \mathrm{dB\ SPL}$，近讲大喊立刻触发不可逆模拟削波！想两头兼顾，必须选用动态范围 $\ge 104\ \mathrm{dB}$ 的高动态 ADC 或双增益通路（器件参考见[活体生态年鉴](../ecosystem/frontiers.md#21-代表性电声器件总线与-dsp-生态参考)）。

**声腔亥姆霍兹谐振（全书主讲处）与机壳前驱波。** 外壳导音孔（截面积 $S=\pi d^2/4$、有效长 $L_{\mathrm{eff}}$）与振膜前死腔（容积 $V$）构成微型“空瓶口”亥姆霍兹共鸣器：

$$f_H=\frac{c}{2\pi}\sqrt{\frac{S}{V L_{\mathrm{eff}}}}.\tag{10-3}$$

取短粗直孔 $d=1\ \mathrm{mm},\ L_{\mathrm{eff}}=1.8\ \mathrm{mm},\ V=1.5\ \mathrm{mm}^3$，谐振高达 $29.4\ \mathrm{kHz}$（一般短孔在 $8$～$15\ \mathrm{kHz}$ 以上）；若改用细长导音管或硅胶靴，取 $d=0.8\ \mathrm{mm},\ L_{\mathrm{eff}}=5\ \mathrm{mm},\ V=10\ \mathrm{mm}^3$，谐振会被拉低至 **$5.47\ \mathrm{kHz}$**，直接落进语音频带诱发增益尖峰与陡峭相移。

另需注意两项结构隐患：防水 ePTFE 膜的张力离散会破坏高频相干性；壳体固体弹性波速（$2000$～$5000\ \mathrm{m/s}$）比空气快 $6$～$15$ 倍，会在空气直达声之前把机械振动抢先送进硅麦形成“前驱回声”，高功率外放设备必须做好 FPC 软板与硅胶隔振。

**多麦数字总线与 PDM 抽取位宽。** 板级互连按通道数与距离在 PDM（2 线复用 2 麦）、I²S（2 路/线）、TDM（单线 4/8/16 路）、MIPI SoundWire（区分物理规范与 DisCo 配置）、车载两线 A²B 及外置 USB UAC2 间选型，规格见[活体生态年鉴](../ecosystem/frontiers.md#21-代表性电声器件总线与-dsp-生态参考)。

数字 PDM 麦采用无乘法器 $N$ 阶 **CIC 滤波器**降采样（位时钟 $f_{\mathrm{PDM}}$、抽取比 $R$、微分延迟 $M$），借助模 $2^B$ 补码回绕消除积分溢出（[Hogenauer, 1981](https://doi.org/10.1109/TASSP.1981.1163535)）。例如 8 位补码 $[-128,127]$ 下初值 $+100$ 连加四个 $+20$，虽中途回绕为 $-76$，末级差分 $(-76)-(+100)=-176\equiv +80\pmod{256}$ 仍精确还原真和：

$$\begin{aligned}
H_{\mathrm{CIC}}(z)&=\left(\frac{1-z^{-RM}}{1-z^{-1}}\right)^N,\qquad
B_{\max}=B_{\mathrm{in}}+\left\lceil N\log_2(RM)\right\rceil,\\
\left|\widetilde H_{\mathrm{CIC}}(f)\right|&=\left|\frac{\sin(\pi fRM/f_{\mathrm{PDM}})}{RM\sin(\pi f/f_{\mathrm{PDM}})}\right|^N,\qquad
\tau_g=\frac{N(RM-1)}{2f_{\mathrm{PDM}}}.
\end{aligned}\tag{10-4}$$

配置 PDM 须盯住三点（完整复算见 [E10-27](#e10-27)）：

1. 单极性无符号 $\{0,1\}$（$B_{\mathrm{in}}=1$）与双极性有符号补码 $\{-1,+1\}$（$B_{\mathrm{in}}=2$）的无溢出位宽相差 $1\ \mathrm{bit}$（四阶 $R=64$ 分别为 $25\ \mathrm{bit}$ 与 $26\ \mathrm{bit}$）；
2. 高抽取比会带来显著通带滚降，如 $1.024\ \mathrm{MHz},R=64$ 在 $7\ \mathrm{kHz}$ 滚降 $-11.72\ \mathrm{dB}$，需分级抽取配补偿 FIR；
3. 左右双麦复用单根数据线分占上升/下降沿，存在半个位时钟周期偏斜 $\Delta t_{\mathrm{PDM}}=1/(2f_{\mathrm{PDM}})$，未补偿会把紧凑端射心形阵后方零陷拉偏逾 $5.5^\circ$。

<a name="sec-10-2-1"></a>

#### 10.2.1 杀手三：SRO 时钟漂移死亡倒计时与补偿（全书规范定义）

> **全书规范口径说明**：本节统一定义采样率相对频偏 $\rho_{\mathrm{sro}}$、累积漂移、反相静音倒计时及有状态 ASRC 补偿；第 6 章 AEC 与第 13 章分布式协同阵列均直接回链本节口径。

当两支麦克风（或 USB 麦与蓝牙/HDMI 音箱）各用一颗独立石英晶振时，即使标称同为 $16\ \mathrm{kHz}$，实际采样率仍存在微小偏差 $f_d=f_s(1+\rho_{\mathrm{sro}})$。令两设备在 $n=0$ 对齐，参考时间 $T=n/f_s$ 下的累积时间漂移 $\Delta t(T)$ 与两路同相叠加在频率 $f$ 首次漂满 $180^\circ$ 的**反相静音死亡倒计时 $t_{\mathrm{null}}$** 分别为：

$$\begin{aligned}
\Delta t(T)&=\frac{n}{f_s}-\frac{n}{f_d}=\frac{\rho_{\mathrm{sro}}}{1+\rho_{\mathrm{sro}}}\,T\approx\rho_{\mathrm{sro}}T\qquad(|\rho_{\mathrm{sro}}|\ll 1),\\
t_{\mathrm{null}}&=\frac{1}{2f\,|\rho_{\mathrm{sro}}|}.
\end{aligned}\tag{10-5}$$

普通消费级晶振的 $\rho_{\mathrm{sro}}=100\ \mathrm{ppm}=10^{-4}$ 听起来像万分之一的芝麻误差，却能在一眨眼间毁掉宽带波束与线性 AEC：

- **两麦叠加死亡倒计时**：代入式(10-5)，在语音频带高频 $f=4\ \mathrm{kHz}$、$\rho_{\mathrm{sro}}=100\ \mathrm{ppm}$ 下，只需
  $$t_{\mathrm{null}}=\frac{1}{2\times 4000\times 10^{-4}}=\mathbf{1.25\ \mathrm s}$$
  两路原本同相的声音就漂满半周期（$\Delta\phi=180^\circ$），直接**反相相消归零**！到了 $8\ \mathrm{kHz}$ 甚至只需 **`0.625 s`**！这正是首屏听诊组 G09 第 4 段高频周期发闷的真凶。
- **线性 AEC 与 SCM 崩溃**：$16\ \mathrm{kHz}$ 下 $100\ \mathrm{ppm}$ 每秒滑移 $1.6$ 样点（$10\ \mathrm{min}$ 漂移 $60\ \mathrm{ms}$ 把回声峰推出窗外），且在平均窗 $T_{\mathrm{avg}}$ 内空间协方差非对角元被乘上 $\operatorname{sinc}(f\rho_{\mathrm{sro}}T_{\mathrm{avg}})$——$4\ \mathrm{kHz}$ 下仅 $2.5\ \mathrm s$ 就把跨麦互相关直接归零，让 MVDR/GEV 先于延迟求和彻底失明！

![图216：采样率偏移 (SRO 100 ppm) 相位滑移与反相静音死亡倒计时](../figures/fig216_sro_100ppm_countdown.png)

盯紧图 216：(a) 画出 $4\ \mathrm{kHz}$ @ $100\ \mathrm{ppm}$ 两麦叠加增益在 **$t=1.25\ \mathrm s$** 骤降入深谷；(b) 的对数倒计时曲线直观揭示**频率越高死得越快**（红实线 $100\ \mathrm{ppm}$ 对比蓝虚线高精度 $10\ \mathrm{ppm}$ 晶振）。

#### 12 行三杀手微代码与 `toy11` 故障注入实验

把本章**实时三大杀手**——WOLA 延迟 $=N$、SRO $100\ \mathrm{ppm}$ 仅 $1.25\ \mathrm s$ 反相死谷、`BF → AEC` 切波束爆残差——浓缩进 12 行纯 NumPy 代码，一行行亲自验穿：

```python
import numpy as np
# 1) WOLA 4层 Hann^2 叠罗汉 (稳态输出块 24-32 ms 块后沿最晚收敛点): [0.000019, 0.2531, 0.7531, 1.0000]
N, H = 512, 128; w2 = 0.25 * (1 - np.cos(2 * np.pi * np.arange(N) / N))
cum = np.cumsum([w2[N - 1 - k * H] for k in range(4)])
# 2) SRO 100ppm @ 4kHz 在 t_null = 1/(2*f*rho) = 1.25s 反相静音
f, rho = 4000.0, 100e-6; t = np.linspace(1.245, 1.255, 400)
sro_amp = np.sqrt(2 * np.mean((np.cos(2*np.pi*f*t) + np.cos(2*np.pi*f*(1+rho)*t))**2))
# 3) 级联顺序: 切波束 [1,0]->[0,1], AEC->BF 残差[0,0], BF->AEC 爆 h2-h1=[-2.0, 1.5]
h1, h2 = np.array([1.0, 0.5]), np.array([-1.0, 2.0])
res_bad = h2 - h1
print(f"WOLA={np.round(cum, 6)} | SRO@1.25s amp={sro_amp:.3f} | BF->AEC={res_bad}")
```

接着运行完整微玩具 [`micro_toys/toy11_realtime_three_killers.py`](../micro_toys/toy11_realtime_three_killers.py) 亲眼触发两种线上灾难：

```bash
.venv/bin/python micro_toys/toy11_realtime_three_killers.py                       # 基线全通过
.venv/bin/python micro_toys/toy11_realtime_three_killers.py --break sro_100ppm    # 4 kHz 1.25s 坠入反相死谷
.venv/bin/python micro_toys/toy11_realtime_three_killers.py --break bf_before_aec # 切波束瞬间爆 [-2.0, 1.5]
```

**硬件同源同步与跨晶振斜率辨识。** 机壳内所有 ADC 与播放 DAC 应尽量共享同一主时钟（`MCLK/BCLK`），从根源保证 $\rho_{\mathrm{sro}}=0$；见图 107(a) 上栏，图中沿用历史记号 $\varepsilon$ 对应正文 $\rho_{\mathrm{sro}}$。无法共钟的 USB/蓝牙/无线多设备则须走在线 SRO 估计与 ASRC 补偿（图 107(a) 下栏），图 107(b) 同步预告 §10.4.1 的真实定点与浮点动态范围标尺：

![图107：多麦硬件时钟同步拓扑与定点 / 浮点动态范围](../figures/fig107_clock_sync_fixedpoint.png)

图 35 展示了 $16\ \mathrm{kHz}$、$100\ \mathrm{ppm}$、$8\ \mathrm s$ 累积漂移 $12.8$ 样点的实测波形，其中高频 $1500\ \mathrm{Hz}$ 早于 $500\ \mathrm{Hz}$ 在 $3.33\ \mathrm s$ 率先坠入反相谷底。诊断实录异常时，须在“时间—延迟”图上拆清三件事：**固定初始时差（截距 $b$）**、**恒定频偏（斜率 $\widehat s$）**与**驱动丢样阶跃（垂直跳变）**。剔除丢样阶跃段拟合 $\widehat d(T)=b+\widehat s T$ 后，精确反解频偏与单设备对主机时钟的不可辨识边界为（复算见 [E10-01](#e10-01)、[E10-12](#e10-12)、[E10-24](#e10-24)）：

$$\widehat\rho_{\mathrm{sro}}=\frac{\widehat s}{1-\widehat s},\qquad
\mathrm{ppm}_{\mathrm{exact}}=10^6\widehat\rho_{\mathrm{sro}},\qquad
\mathrm{ppm}_{\mathrm{first}}=10^6\widehat s,\tag{10-6}$$

$$\widetilde t_n=\frac{(1+\eta)n}{f_0(1+\rho_{\mathrm{sro}})},\qquad
r=\frac{n/\widetilde t_n}{f_0}=\frac{1+\rho_{\mathrm{sro}}}{1+\eta},\qquad
s=1-\frac{1}{r}.\tag{10-7}$$

式(10-7) 表明：单凭一台设备计数比对未校准主机计时器（偏差 $\eta$）只能测出 $(1+\rho_{\mathrm{sro}})/(1+\eta)$，必须用同一主机计时器同时读两台设备的样本增量，才能消去 $1+\eta$ 测出真实相对 SRO。

![图35：采样率偏移的时间漂移与未同步求平均](../figures/fig35_clock_drift.png)

#### 专题：有状态 ASRC、Farrow 分数内插与分布式扩展 `[★★ 进阶选读]`

流式重采样必须在连续分块间无缝保持亚采样分数相位。图 158 与下方公式采用同一套符号（$q_k,\ \eta_k,\ v_p[q_k]$）：左图 (a) 用比例—积分（PI）闭环把环形缓冲水位稳稳锁在 $50\%$ 中线（比例项纠瞬时偏差、积分项消 $100\ \mathrm{ppm}$ 稳态静差），防上溢爆音或下溢断流；右图 (b) 用 4 点三次 Farrow 多项式沿输入整数格点 $[q_k-1,q_k,q_k+1,q_k+2]$ 平滑插出逐帧递增的分数相位 $\eta_k\in[0,1)$。

![图158 有状态异步重采样（ASRC）：环形缓冲 PI 闭环与 Farrow 分数内插](../figures/fig158_asrc_ring_buffer_farrow.png)

设输入首点时刻 $t_0$、输入率 $f_d$、目标率 $f_s$，第 $k$ 输出点映射至连续输入索引 $u_k=f_d(k/f_s-t_0)$、整数基点 $q_k=\lfloor u_k\rfloor$ 与分数余量 $\eta_k=u_k-q_k$。

基础两点线性插值与 $P$ 阶 **Farrow 多项式结构**（[Farrow, 1988](https://doi.org/10.1109/ISCAS.1988.15483)）把变分数延迟 $\eta_k$ 剥到外层，内层仅用固化常量系数 $c_{p,m}$ 算支路 $v_p[q_k]$，外层用 Horner 嵌套 $P$ 次乘加即可平滑追踪连续频偏。以 $P=3$ 四点三次拉格朗日为例，输入取 $[x[q_k+2],x[q_k+1],x[q_k],x[q_k-1]]^\top$，中点 $\eta_k=0.5$ 对应经典半采样核 $[-1/16,9/16,9/16,-1/16]$：

$$y_{\mathrm{lin}}[k]=(1-\eta_k)x[q_k]+\eta_k x[q_k+1],\tag{10-8}$$

$$v_p[q_k]=\sum_{m=0}^{M_{\mathrm{fd}}-1}c_{p,m}x[q_k+D_0-m],\qquad
y[k]=\sum_{p=0}^{P}v_p[q_k]\,\eta_k^p.\tag{10-9}$$

降采样前须配抗混叠低通（反例见 [E10-19](#e10-19)）；调用开源 SRC 时务必核对比率定义方向：`libsamplerate` 为“输出率/输入率”，`libsoxr` 恰好相反为“输入率/输出率”，详见[工业部署研究手册](../codes/chapters/ch00/research/03_industrial_deployment.md)。当阵列进一步扩展为无线分布式多节点时，还需结合动态盲协方差（如 DANSE）与带宽融合权衡，详见[第 13 章](13_distributed-enhancement.md)。

<a name="sec-10-2-2"></a>

#### 10.2.2 增益变化、麦位公差与产线标定

位于播放参考取点上游的音量调节无需改写 AEC；位于下游的模拟功放/PGA 档位跳变则会改变等效回声路径。排障时须把削波（停更新并降限幅）、双讲（抑步长保近端）与真实路径突变（放开步长或切影子滤波器）三者分开控制。

阵列标定方面，阵元位置误差 $\Delta\vec r\in\mathbb R^3$ 在频率 $f$、远场单位方向 $\vec u$ 上产生的导向相位误差与 WNG 放大界为（复算见 [E10-11](#e10-11)）：

$$\Delta\phi=\frac{2\pi f}{c}\Delta\vec r^\top\vec u,\qquad
|\Delta\phi|\le\frac{2\pi f}{c}\|\Delta\vec r\|,\qquad
|\vec w^H\Delta\vec d|\le\frac{\|\Delta\vec d\|_2}{\sqrt{\mathrm{WNG}}}.\tag{10-10}$$

$0.5\ \mathrm{mm}$ 结构公差在 $4\ \mathrm{kHz}$ 平行入射时带来 $2.1^\circ$ 相偏，对宽主瓣延迟求和无碍，却会被低 WNG 的超指向差分阵急剧放大。量产工程通常分两步标定：研发期在消声转台完成孔位映射、多角度扫频标定与留出方向复验；产线下线（EOL）则在 $5$～$30\ \mathrm s$ 耦合声学盒内全检底噪、极性、高频滚降与通道容差，并每班用**黄金样机（Golden Unit）**稽核治具漂移。

<a name="sec-10-3"></a>

### 10.3 单通道后处理、多状态联动与唤醒分支

> 本节聚焦单通道降噪（NS）、VAD 与 AGC 在多麦前端中的**位置边界、音乐噪声直觉与多模块控制联动**；详细语音增强算法与工业库源码拆解归档于[工业部署研究手册](../codes/chapters/ch00/research/03_industrial_deployment.md)。

<a name="sec-10-3-1"></a>

#### 10.3.1 单通道 NS 的位置边界与 ASR 观测加回

单通道 NS 应置于波束形成之后的单声道通路上——既将算力压至 $1/M$，又避免逐麦非线性增益提前破坏阵元间空间相位。常见路线从经典**谱减 / 维纳 / MMSE-STSA / MMSE-LSA**（对数谱更贴合人耳响度感知，[Ephraim & Malah, 1985](https://doi.org/10.1109/TASSP.1985.1164550)）演进到 Bark 频带轻量混合 **RNNoise**（[Valin, 2018](https://web.jmvalin.ca/papers/rnnoise_mmsp2018.pdf)）及深度复谱映射网络。

接入语音识别（ASR）时须警惕**“ASR 伪影悖论”**（[Iwamoto 等, 2022](https://www.isca-archive.org/interspeech_2022/iwamoto22_interspeech.pdf)）：重度神经降噪虽能把人耳听感分拉高，却常因削掉弱清辅音或制造频谱空洞反而抬高词错误率。无需重训的实用缓解手段是**观测加回（OA）**：按实测比例 $\alpha\in[0,1]$ 把少量原始带噪输入混回增强输出 $\hat s_{\mathrm{OA}}[n]=(1-\alpha)\hat s_{\mathrm{SE}}[n]+\alpha y[n]$，或在波束后将通话支路与识别支路分开调参。

<a name="sec-10-3-2"></a>

#### 10.3.2 频谱减音乐噪声直觉与 MCRA 软噪声更新

设单通道含噪观测 STFT 为 $Y[k,\ell]=S[k,\ell]+V[k,\ell]$，噪声功率谱估计记为 $\hat\lambda_d[k,\ell]$（平稳前奏估计简记 $D_k=\hat\lambda_d[k]$）。即使平均噪声功率估得完全准确，单帧展开式

$$|Y[k,\ell]|^2=|S[k,\ell]|^2+|V[k,\ell]|^2+2\operatorname{Re}\!\bigl(S[k,\ell]V^*[k,\ell]\bigr)\tag{10-11}$$

中的瞬时噪声 $|V|^2$ 与交叉项仍在剧烈起伏。直接做硬半波截断 $\max(|Y|^2-\hat\lambda_d,0)$ 会把低于均值处一刀削死、却把零星冲高的随机毛刺孤立留存，逆 STFT 还原成一段段随机跳动的短正弦纯音——这就是刺耳的**“水滴状音乐噪声”**（也是无偏功率差经截断产生正偏置的根源，见 [E10-18](#e10-18)）。

引入过减因子 $\alpha\ge 1$ 与谱下限比例 $0\le\beta\le 1$，简写 $P=|Y[k,\ell]|^2$、$D=\hat\lambda_d[k]$（复算见 [E10-13](#e10-13)）。配套试听对比：[带噪输入](../codes/chapters/ch10/audio/spectral_noisy.wav) ｜ [$\beta=0.04$ 有地板](../codes/chapters/ch10/audio/spectral_floor04.wav) ｜ [$\beta=0$ 零地板](../codes/chapters/ch10/audio/spectral_floor00.wav)。

$$\widehat P=\max(P-\alpha D,\ \beta P),\qquad
G=\begin{cases}\sqrt{\widehat P/P},&P>0,\\0,&P=0,\end{cases}\qquad
\widehat X[k,\ell]=G\,Y[k,\ell].\tag{10-12}$$

![图159 功率谱减法的“音乐噪声”成因与过减因子/谱下限协同抑制](../figures/fig159_spectral_sub_musical_noise.png)

对齐图 159（采用全书噪声谱记号 $D_f=\hat\lambda_d(f)$）：(a) 纯噪区瞬时功率频频冲破均值 $\hat\lambda_d(f)$；(b) 硬半波（红线）留下一串孤立随机窄带残峰，而叠加过减与平坦微底噪的绿线按 [Berouti 等（1979）](https://doi.org/10.1109/ICASSP.1979.1170788) 口径设定（$\alpha=2.4,\ \beta=0.06$，谱下限为 $0.06\hat\lambda_d(f)$），既压矮毛刺又自然掩蔽水滴听感。

工程上存在两种常见谱下限写法：式(10-12) 以观测功率比例 $\beta P$ 为地板（便于保持最小增益下限 $\sqrt{\beta}$），而 Berouti 原式（图 159(b)）以估计噪声谱比例 $\beta\hat\lambda_d$ 为地板（纯噪段地板更平稳），两者仅差参考基准选择、防音乐噪声机理一致。

面对非平稳背景，固定前奏模板会漏噪、含语音更新又会吃掉人声。**最小值控制递归平均（MCRA）**（[Cohen & Berdugo, 2002](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/SPL_Jan2002.pdf)）跟踪约 $1\ \mathrm s$ 滑窗内平滑功率的局部谷底，按当前平滑功率与谷底之比 $r_\ell$ 生成软控制概率 $p'_\ell$，自动调节噪声谱保留系数 $\widetilde\alpha_{d,\ell}$（三步手算见 [E10-21](#e10-21)）：

$$\begin{aligned}
I_\ell&=\mathbf 1\{r_\ell>\delta\},\qquad
p'_\ell=\alpha_p p'_{\ell-1}+(1-\alpha_p)I_\ell,\\
\widetilde\alpha_{d,\ell}&=\alpha_d+(1-\alpha_d)p'_\ell,\qquad
\hat\lambda_d[k,\ell]=\widetilde\alpha_{d,\ell}\hat\lambda_d[k,\ell-1]+(1-\widetilde\alpha_{d,\ell})P[k,\ell].
\end{aligned}\tag{10-13}$$

纯噪时 $p'_\ell\to 0$ 正常追踪环境变化，语音出现时 $p'_\ell\to 1$ 自动锁住旧模板（代价是背景突增时需约一个滑窗长度追赶）。在噪声方差于 $1.2\ \mathrm s$ 突增 $16$ 倍的失配对照中（图 58），模板混入语音谐波会使总误差比未处理恶化逾 $7$ 倍，而固定旧模板在阶跃后近乎失效。

第 $\ell$ 帧窗函数 $g[m]$ 下的逐帧理论期望噪声谱功率见式(10-14)，浮点误差拆为目标损伤 $P_d$、残噪 $P_v$ 与交叉项 $C_{dv}$ 之和见式(10-15)，复算见 [E10-25](#e10-25)。试听对照：[混合输入](../codes/chapters/ch10/noise_audio/noise_mixture.wav) ｜ [固定前奏](../codes/chapters/ch10/noise_audio/noise_fixed.wav) ｜ [目标污染](../codes/chapters/ch10/noise_audio/noise_polluted.wav) ｜ [已知方差](../codes/chapters/ch10/noise_audio/noise_known_variance.wav)。

- [干净数学参考](../codes/chapters/ch10/noise_audio/noise_reference.wav)
- [噪声分量](../codes/chapters/ch10/noise_audio/noise_component.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch10/noise_audio/MANIFEST.json)。

$$D_\ell^{\mathrm{known}}=\mathbb E\bigl[|V[k,\ell]|^2\bigr]=\sum_{m=0}^{N-1}\sigma_\ell^2[m]\,g^2[m],\tag{10-14}$$

$$P_e=P_d+P_v+C_{dv}=\frac{1}{N_W}\sum_{n\in W}\bigl(d[n]+v_G[n]\bigr)^2.\tag{10-15}$$

![图58 固定、污染与已知方差统计的同源噪声失配对照](../figures/fig58_noise_mismatch.png)

<a name="sec-10-3-3"></a>

#### 10.3.3 核心工程联动：多状态控制不能只靠一颗 VAD 比特

整机前端不宜用一颗近端 VAD 开关去统管所有模块，而应联合**近端语音、远端播放历史能量与双讲状态**建立四态控制矩阵（注意：即使当前播放样本归零，只要房间回声路径长度内的历史抽头仍有能量，回声尾音尚未排空）：

| 系统通话状态 | 线性 AEC 更新 | NS 噪声谱更新 | 波束 / 空间统计 | WPE 去混响更新 | KWS / ASR |
|---|---|---|---|---|---|
| 仅远端播放 | 参考有效无削波时更新 | 残余回声未污染时更新 | 屏蔽回声方位，防当目标 | 视残余回声而定 | 外放打断时监听 AEC 后 |
| 仅近端语音 | 参考历史归零时保持 | 软门控慢更新或保持 | 更新目标统计，慎更噪声 | 正常功率加权更新 | 送入识别后端 |
| 双讲 | DTD 降步长或冻结 | 软门控慢更新或保持 | 分离目标与干扰统计 | 勿仅因“有话”冻结 | 保近端无截断 |
| 双方静默 | 保持防随机游走 | 正常更新背景模板 | 更新纯噪声协方差 | 按门控冻结防病态 | 后端休眠 / 低功耗 KWS |

<a name="sec-10-3-4"></a>

#### 10.3.4 迟滞 VAD 与分贝域 AGC 精要

**迟滞 VAD**（[`HysteresisVAD`](../codes/chapters/ch10/core/engineering.py)，复算见 [E10-02](#e10-02)、[E10-15](#e10-15)）基于帧均方能量 $E_\ell=\frac{1}{B}\sum_{n=0}^{B-1}x_\ell[n]^2$ 与 $\mathrm{RMS}_\ell=\sqrt{E_\ell}$ 协同三机制：**双门限迟滞**（启动门限 $>$ 继续门限防抖动）、**尾音保持（hangover）**（保住句尾弱辅音）与**词首预卷缓存（pre-roll）**（补齐触发前数帧字头）。接入循环网络型 VAD 时须按其固定窗长适配分块并按会话隔离隐状态。

**峰值保护与分贝域 AGC**（[`PeakProtectAGC`](../codes/chapters/ch10/core/engineering.py)，复算见 [E10-06](#e10-06)、[E10-10](#e10-10)、[E10-20](#e10-20)）：整块峰值保护先扫描块峰值 $p_\ell=\max_n|x_\ell[n]|$，以非对称攻击/释放系数一阶平滑并受硬上限 $1/p_\ell$ 钳位防削波；跨更新周期 $\Delta t$ 迁移时须按物理时间常数 $\tau_g$ 换算步进系数：

$$\begin{aligned}
E_\ell&=\frac{1}{B}\sum_{n=0}^{B-1}x_\ell[n]^2,\qquad \mathrm{RMS}_\ell=\sqrt{E_\ell},\\
g_\ell^\star&=\min(g_{\max},p_\star/p_\ell),\qquad
g_\ell=\min\bigl((1-\alpha_\ell)g_{\ell-1}+\alpha_\ell g_\ell^\star,\ 1/p_\ell,\ g_{\max}\bigr),\qquad
\alpha_g=1-e^{-\Delta t/\tau_g}.
\end{aligned}\tag{10-16}$$

如图 40 所示，大块长会令块末尖峰提前压低整块前段，错把 $10\ \mathrm{ms}$ 系数照搬到 $100\ \mathrm{ms}$ 块则会把恢复时间拉慢 $10$ 倍。配套试听：[输入](../codes/chapters/ch10/audio/agc_blocks_input.wav) ｜ [10 ms 块](../codes/chapters/ch10/audio/agc_blocks_10ms.wav) ｜ [100 ms 块](../codes/chapters/ch10/audio/agc_blocks_100ms.wav) ｜ [错用短块系数](../codes/chapters/ch10/audio/agc_blocks_100ms_wrong_alpha.wav)。

工业通信栈普遍改在**对数分贝域**划分四区（底噪冻结门限防停顿期“增益喘息”、线性补足放大、软拐点动态压缩、末端 $1$～$5\ \mathrm{ms}$ 前瞻限幅），并同时监控过采样**真峰值（True Peak）**与 **LUFS 综合响度**。例如 $48\ \mathrm{kHz}$ 下 $12\ \mathrm{kHz}$ 信号采样点全踩半山腰，离散采样峰仅 $0.672$ 而 DAC 重建连续真峰高达 $0.95$，稍加增益就会在模拟端削波。

![图40 整块峰值 AGC 的分块、增益与输出对照](../figures/fig40_agc_blocks.png)

<a name="sec-10-4"></a>

### 10.4 定点化、算力与功耗预算

<a name="sec-10-4-1"></a>

#### 10.4.1 从浮点原型到芯片：真实动态范围标尺与定点量化

把算法搬进 MCU、蓝牙耳机 DSP 或 NPU 须过四关：动态范围定标、宽累加器防溢出、非线性查表与神经量化。先对齐 §10.2.1 的**图 107(b) 真实断轴动态范围标尺**：

| 数值格式 | 满幅 / 最小步阶动态范围 | 关键精度结构与音频工程含义 |
|---|---:|---|
| 典型声学场景 | $\sim 100\ \mathrm{dB}$ | 覆盖安静房间底噪至近讲高声压 |
| **`Q1.15`（16 位定点）** | **$90.3\ \mathrm{dB}$** | 1 符号 + 15 小数位，步阶 $2^{-15}$；满幅正弦 $\mathrm{SQNR}=98.1\ \mathrm{dB}$（恒高 $10\log_{10}6\approx 7.78\ \mathrm{dB}$），易溢出或平方下溢 |
| **`Q1.31`（32 位定点）** | **$186.6\ \mathrm{dB}$** | 1 符号 + 31 小数位，足以无损承载常规协方差与滤波中间量 |
| **`FP32`（32 位浮点）** | **$\sim 1528\ \mathrm{dB}$**（断轴右段） | 内部 **24-bit 尾数**提供 $144.5\ \mathrm{dB}$ 局部精度，**8-bit 指数**撑起约 $1528\ \mathrm{dB}$ 跨度，几乎免定标 |

`Q1.15` 直接算功率谱或空间协方差有一个致命下溢门槛：在最近偶数舍入（$\operatorname{rne}$）下，码字 $|X|\le 128$ 满足 $128^2/2^{15}=0.5\to 0$，对应幅度 **$-48.2\ \mathrm{dBFS}$**（向下截断则提前到 $-45.2\ \mathrm{dBFS}$）以下的频点平方后全部归零，直接导致协方差矩阵秩亏！无浮点单元的 DSP 因此广泛采用**块浮点（BFP）**：让一整帧 $N$ 个频点共享一个整型指数 $e_{\mathrm{blk}}$，运算前整体左移挤掉冗余前导符号位（保留保护位），将 $-42\ \mathrm{dBFS}$ 弱块的平方步长缩小 $4096$ 倍。

在神经网络端侧部署中，权重压缩 $4\times$ 的 `INT8` 静态量化常因频带跨度悬殊令 SI-SDR 下滑，且推理提速取决于芯片是否具备 `INT8` 点积指令（并不自动快 $4\times$）。语音前端通常组合**权重逐通道对称量化 + 量化感知训练（QAT）+ 首尾复谱层与循环门控保留 `W8A16` 混合精度**（详见[ONNX Runtime 量化指南](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html)）。

**`Q1.15` 宽累加器乘加规则与饱和取整** `[★★ 进阶选读]`（衔接 [E10-05](#e10-05)）：两列 `Q1.15` 码字 $X_i,H_i\in[-32768,32767]$ 做内积时，单乘积 $X_iH_i$ 属 `Q2.30`，须在 64 位宽累加器中无损求和，仅在末尾右移 15 位做一次最近偶数舍入与 16 位饱和：

$$A=\sum_i X_i H_i,\qquad y_{\mathrm{real}}=A/2^{30},\qquad Y=\operatorname{sat}_{16}\!\bigl(\operatorname{rne}(A/2^{15})\bigr).\tag{10-17}$$

逐项提前舍入会把微小信号全压成 $0$，仅用 32 位累加器则在两项 $(-32768)^2=2^{30}$ 相加时即发生符号翻转；CMSIS-DSP 等库末尾截断与最近偶数舍入至多差 $1\ \mathrm{LSB}$。

<a name="sec-10-4-2"></a>

#### 10.4.2 算力指标分工、$\mathrm{RTF}_{\mathrm{cpu}}$ 铁律与两级唤醒功耗

评估芯片负载须区分理论算术量（**MMAC/s**）、架构相关指令数（**MIPS**，不可跨芯片直比）与实测时间比——**实时因子 $\mathrm{RTF}_{\mathrm{cpu}}$**。设第 $i$ 次流式调用新推进 $H_i$ 点音频（增量时长 $T_i=H_i/f_s$）、服务耗时 $s_i$，则单帧负载与累计实时因子定义为：

$$T_i=\frac{H_i}{f_s},\qquad
\mathrm{RTF}_{\mathrm{cpu},i}=\frac{s_i}{T_i},\qquad
\mathrm{RTF}_{\mathrm{cpu,all}}=\frac{\sum_i s_i}{\sum_i T_i}.\tag{10-18}$$

算对 $\mathrm{RTF}_{\mathrm{cpu}}$ 必须守住四条分母铁律：① **重叠分析窗按帧移 $H$ 计分母**——$32\ \mathrm{ms}$ 窗、$8\ \mathrm{ms}$ 帧移耗时 $4\ \mathrm{ms}$ 时真实 $\mathrm{RTF}_{\mathrm{cpu}}=4/8=0.50$，误除窗长 $32\ \mathrm{ms}$ 会假报成 $0.125$ 低估 $4$ 倍；② **多通道同步时长不乘麦数 $M$**；③ **不等长语段按总耗时除以总时长加权汇总**；④ **剔除凑整补零样本**。

下面给出 $4$ 麦、$16\ \mathrm{kHz}$、$N=512$、$H=128$（$125\ \mathrm{帧/s}$）经典 `FP32` 前端的可复算算力与片上 SRAM 总账（1 复 MAC = 4 实 MAC，RFFT 计 $1.25N\log_2 N$ 实 MAC）：

| 前端模块 | 配置要点 | 算力（MMAC/s） | SRAM（KiB） |
|---|---|---:|---:|
| STFT / iSTFT | 4 路分析 + 1 路合成（512 点 RFFT + 加窗） | $3.92$ | $24.0$ |
| 线性 PBFDAF AEC | $M=4$、$128\ \mathrm{ms}$ 尾长（16 分块、256 点） | $11.14$ | $86.1$ |
| MVDR / GEV 波束 | $M=4$、厄米压缩双 SCM + 逐帧 $4\times 4$ 求解 | $13.36$ | $48.2$ |
| 单通道后处理 | RES/NLP + MCRA + 时域 AGC | $0.84$ | $8.3$ |
| **前端合计** | 若波束每 4 帧求解一次降至 $\approx 23.5\ \mathrm{MMAC/s}$ | **$29.26$** | **$166.6$** |

线性 AEC 与波束占去逾八成算力与内存；若引入轻量双层 GRU 神经后滤波，通常再增 $5$～$15\ \mathrm{MMAC/s}$ 与 $40$～$120\ \mathrm{KiB}$ 张量池。

对电池穿戴设备（标称能量 $E=VC_{\mathrm{Ah}}$、可用效率 $\eta$），续航 $t\approx E\eta/P_{\mathrm{avg}}$。因此普遍采用**两级级联唤醒**：常驻微瓦域仅保留单麦、轻量 VAD/Stage-1 KWS 与 $500$～$800\ \mathrm{ms}$ 预卷缓冲（$P_{\mathrm{aon}}=1.5\ \mathrm{mW}$），检出后才唤醒全阵列主域（$P_{\mathrm{active}}=180\ \mathrm{mW}$、日活跃占空比 $d=2\%$），将平均功耗压低逾 $35$ 倍：

$$t\approx\frac{E\,\eta}{P_{\mathrm{avg}}},\qquad
P_{\mathrm{avg}}=P_{\mathrm{aon}}+d\cdot P_{\mathrm{active}}.\tag{10-19}$$

<a name="sec-10-4-3"></a>

#### 10.4.3 “假绿灯陷阱”：把吞吐、排队、并发内存与续航放进同一账本

平均 $\mathrm{RTF}_{\mathrm{cpu}}<1$ 是一盏极易骗人的**假绿灯**。考察 6 帧串行队列：$4$ 麦 $16\ \mathrm{kHz}$ `float32` 每 $10\ \mathrm{ms}$ 到一帧（$2.5\ \mathrm{KiB}$），单帧截止期 $10\ \mathrm{ms}$，总容量 $3$ 帧，第 2 帧因偶发求逆或缓存未命中耗时飙至 $25\ \mathrm{ms}$，其余 $4\ \mathrm{ms}$（衔接 [E10-04](#e10-04)、[E10-14](#e10-14)、[E10-23](#e10-23)）：

$$\begin{aligned}
b_i&=\max(a_i,c_{i-1}),\qquad c_i=b_i+s_i,\qquad \ell_i=c_i-a_i,\\
M_{\mathrm{peak}}&=M_0+\max_t\sum_{j\in\mathcal A(t)}m_j.
\end{aligned}\tag{10-20}$$

| 帧号 | 到达（ms） | 开始（ms） | 完成（ms） | 响应 $\ell_i$（ms） | 是否违约（$>10\ \mathrm{ms}$） |
|---:|---:|---:|---:|---:|---|
| 0 / 1 | 0 / 10 | 0 / 10 | 4 / 14 | 4 / 4 | 否 / 否 |
| **2** | **20** | **20** | **45** | **25** | **是（尖峰源头）** |
| **3 / 4** | 30 / 40 | 45 / 49 | 49 / 53 | **19 / 13** | **是 / 是（连带积压）** |
| 5 | 50 | 53 | 57 | 7 | 否（积压消化完毕） |

尽管平均 $\mathrm{RTF}_{\mathrm{cpu}}=45/60=0.75<1$、并发 SRAM 峰值 $667.5\ \mathrm{KiB}$、电池续航 $6.23\ \mathrm h$ 统统亮绿灯，仍有连续 $3$ 帧越过 $10\ \mathrm{ms}$ 截止期触发声卡爆音！图 160 把“误除窗长 $N$ 掩盖过载”与“不可抢占低优后台任务阻塞高优音频帧”两类实时违约同屏拆穿：

![图160 实时音频帧移截止期、RTF 误算陷阱与线程调度甘特图](../figures/fig160_realtime_frame_rtf_gantt.png)

边缘神经网络上板实测时，还须同步核清三件事：① 预热（warm-up）后分离冷启动与稳态分位数延迟；② 限制多推理会话线程池（`intra_op`/`inter_op`）忙等自旋争抢音频核心；③ 区分权重文件体积与真实片上 RAM `tensor arena` 峰值（需含持久隐状态、激活与临时工作区）。

<a name="sec-10-5"></a>

### 10.5 全书评测指标体系（全书规范定义）

> **全书规范口径说明**：本节统一收口全书客观/主观语音质量标准、**多人重叠转写词错误率（`cpWER / tcpWER / ORC-WER / sa-WER`）**及客观评分器的有效取点与四大盲区；第 8、11、15 章均直接回链本节口径。各标准最新修订版次与挑战赛动态追踪详见[活体生态年鉴 §三](../ecosystem/frontiers.md#三itu-t-与行业声学评测标准-2026-版次追踪)。

没有任何单一分数能独自代表多麦前端的成败，整机验收必须建立**任务识别 + 通信听音 + 空间连续性 + 实时资源**多维矩阵：

| 评测对象 | 核心指标 | 单一指标不能说明什么 |
|---|---|---|
| AEC | `ERLE`、双讲衰减与 $\mathrm{TELR}_{\mathrm{dt}}$、恢复时间 | 单讲 ERLE 高不代表双讲不吃字 |
| 定位 / 追踪 | 角误差 RMSE、`OSPA / GOSPA`、`MOTA / IDSW` | 无标签 OSPA 看不出跨帧身份互换（见 §9.3.3） |
| 波束 / 分离 | [SI-SDR / CI-SDR](08_speech-separation.md#sec-8-5)、`cpWER / tcpWER / ORC-WER / sa-WER` | SI-SDR 对 $1$～$2$ 点时移敏感且忽略极性反相 |
| 说话人日志 | `DER`、`JER`（须锁边界容差与重叠规则） | 日志切对不代表语音内容转写正确 |
| 增强 / 通信 | `STOI / ESTOI`、**POLQA（P.863）**、P.835 / P.808 主观听测 | `PESQ（P.862）` 已退役仅作旧文献对照；无参考分不替真人签收 |
| 系统实时性 | 关键路径 $\mathrm{p50/p99}$、$\mathrm{RTF}_{\mathrm{cpu}}$、丢帧、功耗 | 平均 $\mathrm{RTF}_{\mathrm{cpu}}<1$ 不保证零爆音 |

#### 多人重叠会议 WER 口径：“春夏秋冬”4 词一口算透

多人重叠对话场景中，“词错误率是多少”绝不单义。先用一道**“春夏秋冬”4 词极简口算**瞬间分清四大指标：

> 假设甲说 **“春天、秋天”**，乙同时说 **“夏天、冬天”**——共 4 个词（每人各说 2 条独立短句，共 $U=4$ 条参考话段）。系统把 4 个词一词不错全听出来了，但在后半段把两人的输出槽位装反：
>
> - **槽 1 输出**：“春天、**冬天**” ｜ **槽 2 输出**：“夏天、**秋天**”。
>
> 同样这 4 个全对的词，四套指标给出截然不同的分数：
>
> 1. **`ORC-WER`（最优参考组合词错率）= $0\%$**：允许把 $U=4$ 条独立参考话段自由指派给任意输出槽位，只考核“词有没有漏”，不管中途换槽（注：若将每人两词各合并为 1 条参考话段、令 $U=2$，则整句不可拆换槽，`ORC-WER` 也升至 $50\%$）；
> 2. **`cpWER`（拼接最小排列词错率）= $50\%$**：先把每人全会话话段按时间拼成一条参考，再对整场只许做**唯一一次**全局槽位排列，因此严厉惩罚中途换人（4 词错 2 词）；
> 3. **`tcpWER`（时间约束 `cpWER`）**：在 `cpWER` 基础上叠加时间窗容差，防止“把 5 分钟前说的词错配到现在”的幻觉对齐（CHiME-8 会议基准主口径）；
> 4. **`sa-WER`（说话人实名归属词错率）= $50\%$（若声纹库甲乙录反更飙至 $100\%$！）**：直接按固定实名标签一一对齐，不许任何跨人重排。

设单场会话有 $S$ 名真实说话人，参考序列为 $\{R_s\}_{s=1}^S$、总词数 $N_{\mathrm{ref}}=\sum_{s=1}^S|R_s|>0$；系统输出 $K$ 条匿名流 $\{H_k\}_{k=1}^K$（短侧补空至 $M=\max(S,K)$，排列集 $\mathcal P_M$）或实名流 $\{\hat H_s\}$（标签并集 $\mathcal S_{\mathrm{all}}$）。以 $\mathcal D(\cdot,\cdot)$ 记词级最小编辑距离，三者数学定义统一为：

$$\begin{aligned}
\mathrm{cpWER}&=\frac{1}{N_{\mathrm{ref}}}\min_{\pi\in\mathcal P_M}\sum_{s=1}^M\mathcal D\!\bigl(R_s,\,H_{\pi(s)}\bigr),\\
\mathrm{ORC\text{-}WER}&=\frac{1}{N_{\mathrm{ref}}}\min_{\vec z\in\{1,\dots,K\}^U}\sum_{k=1}^K\mathcal D\!\bigl(R_k^{\mathrm{orc}}(\vec z),\,H_k\bigr),\\
\mathrm{sa\text{-}WER}&=\frac{1}{N_{\mathrm{ref}}}\sum_{s\in\mathcal S_{\mathrm{all}}}\mathcal D\!\bigl(R_s,\,\hat H_s\bigr).
\end{aligned}\tag{10-21}$$

#### 通信验收标准矩阵与客观打分四大盲区

全双工免提与通信终端依托 ITU-T 标准矩阵堵住单指标漏洞（详细版次追踪见[活体生态年鉴 §三](../ecosystem/frontiers.md#三itu-t-与行业声学评测标准-2026-版次追踪)）：

- **ITU-T P.340（双讲全双工分级）**：联查发送/接收双讲衰减与双讲回声响度评定值 $\mathrm{TELR}_{\mathrm{dt}}$（见 [E10-28](#e10-28)）。教学整段近似见式(10-22)，按历史分档 Type 1/2a/2b/2c 发送上限为 $3/6/9/12\ \mathrm{dB}$、接收上限为 $3/5/8/10\ \mathrm{dB}$：

$$A_{\mathrm{H,S,dt}}=20\log_{10}\!\left(\frac{u_{\mathrm{S,st}}}{u_{\mathrm{S,dt}}}\right),\qquad
A_{\mathrm{H,R,dt}}=20\log_{10}\!\left(\frac{u_{\mathrm{R,st}}}{u_{\mathrm{R,dt}}}\right).\tag{10-22}$$

- **ITU-T P.501 / P.57 / P.58**：P.501 复合源信号（$350\ \mathrm{ms}$ 周期，含拟浊音、确定性伪随机噪声与静音，区别于连续语音分离 CSS）用于稳定激发 AEC 与 AGC；P.58 人工头（HATS）与 P.57 人工耳统一声学工装。
- **ITU-T P.835 / P.808 / P.863**：P.835 分三次独立聆听评 `SIG / BAK / OVRL`；P.808 用黄金锚点题与陷阱题质控众包听测（[E10-28](#e10-28)）；全参考客观标准已由 **P.863（POLQA）**接替已撤销的 P.862（PESQ）。

把 `POLQA`、`ViSQOL v3`、`STOI/ESTOI`、`DNSMOS`、`AECMOS`、`NISQA`、`UTMOS`、`SCOREQ`、`SigMOS` 等自动化打分器接入回归流水线时，必须守住**有效取点规则与四大固有盲区**：

1. **有效输入取点边界**：全零静音或有效语音帧过短会导致可懂度工具报错或返回极小哨兵值；竞赛脚本（如 `AECMOS`）常硬编码跳过收敛段切片，自采语料须重标有效评估窗。
2. **内部对齐掩盖实时延迟**：POLQA 与 ViSQOL 内置时间对齐，无法检出排队积压导致的 $300\ \mathrm{ms}$ 卡顿，延迟须靠时间戳或硬件环回直测。
3. **单声道下混抹除空间线索**：多数客观分默认下混单声道，测不出波束偏轴或双耳 ITD/ILD 畸变。
4. **生成式“音素幻觉”与单独峰值归一化**：扩散/生成增强器在极低信噪比下可能编造出高 `DNSMOS` 却读错字的幻觉语音（须配 ASR 词错率交叉验）；人工试听对照组必须共用**同一固定线性导出增益**，逐条峰值归一化会把压低 $20\ \mathrm{dB}$ 的残余回声重新拉满。

<a name="sec-10-6"></a>

### 10.6 数据、仿真与复现

训练、验证与测试集须按**物理房间与说话人身份严格互斥**防止泄漏；真实用户语音及注册声纹嵌入向量均属生物识别特征，须分级加密隔离并支持授权撤回。

使用镜像源法（如 `pyroomacoustics`）生成仿真房间冲激响应 $h[n]$ 时，目标 $T_{60}$ 设定不等于实测衰减，应按 [Schroeder（1965）](https://labrosa.ee.columbia.edu/~dpwe/papers/Schro65-reverb.pdf)反向积分在直线段（如 $-5$～$-25\ \mathrm{dB}$）反测实际 $\widehat T_{60}$：

$$E[n]=\sum_{k=n}^{L-1}|h[k]|^2,\qquad
D[n]=10\log_{10}\frac{E[n]}{E[0]}\approx a+b\frac{n}{f_s},\qquad
\widehat T_{60}=-\frac{60}{b}\quad(b<0).\tag{10-23}$$

如图 57 所示（对照 [E10-21](#e10-21) 与 [E10-22](#e10-22)），截断 RIR 尾部会同时拉低 $E[0]$ 与反向积分，造成末端急坠并显著低估 $T_{60}$（补零亦无法找回丢失反射能），正如无门控噪声递归会迅速被语音污染一样，统计截断与递推边界都必须显式校验。

![图57 声学统计工程边界：噪声递推门控与有限尾部截断误差](../figures/fig57_engineering_limits.png)

<a name="sec-10-6-1"></a>

#### 10.6.1 开源实现怎样用作工程对照

WebRTC AEC3、PortAudio、`pyroomacoustics`、`nara_wpe`、ONNX Runtime、ALSA/PipeWire、`libsamplerate`/`libsoxr`、XMOS `lib_voice`、TFLite Micro 等成熟开源框架适合作为逐层对标基线，但仿真跑通绝不替代目标硬件实测。接入前须核清源码与预训练权重/硬件绑定许可，以及底层读写计数单位（如 `libsndfile` 区分多声道帧数与展开标量数）。完整工具链清单与源码审计见[活体生态年鉴 §四](../ecosystem/frontiers.md#四开源工具链与上游-129-仓维护契约)与[工业部署研究手册](../codes/chapters/ch00/research/03_industrial_deployment.md)。

<a name="sec-10-7"></a>

### 10.7 联调、遥测与坏麦在线自愈

系统联调按因果链从采集、线性 AEC、WPE、定位追踪、波束/分离、后处理、KWS/ASR 到整机实时压力**逐级立桩放行**，每项规格门限须绑定工况、分位数与样本量。上线后为兼顾隐私合规与可观测性，设备不回传原始音频，只上报四维无隐私结构化遥测：

| 遥测维度 | 核心诊断量与计数口径 |
|---|---|
| 时序与队列 | 单调采集时钟首样本时间戳、帧序号、等待队列深度（不含正在执行帧） |
| 断流与丢样 | 驱动 `xrun` 次数、已知丢样数（按时间样本计不乘通道数；缺口未知须记空值而非 `0`） |
| 失真与同步 | 削波样本比例、相对参考时钟的窗口 SRO 估计（ppm）、AGC 增益 |
| 实时与版本 | 区间累计 $\mathrm{RTF}_{\mathrm{cpu}}$（分子分母分别累加再除）与单帧违约标志、有序模型链版本号 |

日常现场排错速查：外放回声突增先查参考取点、总延迟、削波与前置增益；人声发闷查 NS/WPE 延迟与 AGC 喘息；定位慢漂查时钟域与 SRO；平均 $\mathrm{RTF}_{\mathrm{cpu}}<1$ 仍爆音查逐帧尖峰、非抢占阻塞与 `xrun`。上线前须对参考跳变、单麦反相、丢样/SRO 混合、CPU 抢占与 `NaN` 注入逐项验收自愈闭环。

#### 坏麦在线盲诊断与健康子阵重算

长周期服役中堵孔、受潮或静电击穿会令单麦恒零或爆噪。无标准声源时，守护进程交叉核验四项低算力盲诊判据：① 长时电平离群（高频跌 $15$～$25\ \mathrm{dB}$ 多为堵孔，静默底噪高 $20\ \mathrm{dB}$ 多为击穿）；② 削波率与直流偏置漂移；③ 本机外放提示音回声主峰一致性；④ **低频跨通道幅度平方相干性（MSC）**：利用 $K_{\mathrm{snap}}\ge 2$（工程常取 $16$～$32$）帧无重叠快拍计算互谱 $\widehat S_{mk}$ 与自谱 $\widehat S_{mm}$，

$$\gamma_{mk}^2[k]=\frac{\bigl|\widehat S_{mk}[k]\bigr|^2}{\widehat S_{mm}[k]\,\widehat S_{kk}[k]}.\tag{10-24}$$

务必跨多帧平均——单帧（$K_{\mathrm{snap}}=1$）会令分子分母精确约去而恒得 $\gamma^2\equiv 1$，彻底漏报独立坏麦！紧凑阵列低频健康相邻麦高度同相（$\gamma^2\to 1$），独立坏麦噪声则在 $K_{\mathrm{snap}}$ 维复空间近乎正交（$\gamma^2\to 0$），在无重叠复高斯零相干下服从 $\mathrm{Beta}(1,K_{\mathrm{snap}}-1)$，漏检率 $(1-\tau)^{K_{\mathrm{snap}}-1}$（$K_{\mathrm{snap}}=20,\tau=0.3$ 时仅 $1.1\times 10^{-3}$）。

**核心警示：确诊坏麦后，不宜仅把坏麦通道清零而继续沿用旧权重。** 原 $M$ 麦权重靠跨通道正反相消凑出 $\vec w^H\vec d=1$，少了一支麦后剩余反号权重可能把近端目标彻底清零。正确做法是用实选择矩阵 $\mathbf S\in\mathbb R^{K\times M}$ 同步抽取有序健康子集 $\mathcal I$ 的观测、导向矢量与主子协方差矩阵并重解子阵 MVDR（帧边界原子切换快照，复算与对角加载延伸见 [E10-26](#e10-26)）：

$$\begin{aligned}
\vec x_{\mathcal I}&=\mathbf S\vec x,\qquad
\vec d_{\mathcal I}=\mathbf S\vec d,\qquad
\mathbf R_{nn,\mathcal I}=\mathbf S\mathbf R_{nn}\mathbf S^\top,\\
\mathbf R_{nn,\mathcal I}\vec q_{\mathcal I}&=\vec d_{\mathcal I},\qquad
\vec w_{\mathcal I}=\frac{\vec q_{\mathcal I}}{\vec d_{\mathcal I}^H\vec q_{\mathcal I}},\qquad
Y_{\mathcal I}=\vec w_{\mathcal I}^H\vec x_{\mathcal I}.
\end{aligned}\tag{10-25}$$

**三麦坏麦零目标反例（对齐图 73）**：设目标功率 $P_s=0.005$、导向矢量 $\vec d=[1,1,1]^\top$、噪声物理协方差 $\mathbf R_{nn}=\sigma_n^2\mathbf B\mathbf B^\top$，其中 $\sigma_n^2=0.005$，$\mathbf B=\begin{bmatrix}1&0&0\\1&1&0\\0&1&1\end{bmatrix}$，结构阵 $\mathbf B\mathbf B^\top=\begin{bmatrix}1&1&0\\1&2&1\\0&1&2\end{bmatrix}$。

据此算出健康三麦最优权重为 $(+1.0,-0.5,+0.5)$，目标增益为 $1$、残噪 $\vec w^H\mathbf R_{nn}\vec w=0.0025$。一旦通道 0 损坏置零：

- **沿用旧权重** $(0,-0.5,+0.5)$：作用在健康子向量 $[1,1]^\top$ 上目标增益崩塌为 $-0.5+0.5=\mathbf 0$（目标全毁！），目标损伤 $0.0050$ + 残噪 $0.0025$，总 NMSE = **$1.50$**；
- **重算健康二麦子阵** $(0,+0.5,+0.5)$：恢复目标增益 $\mathbf 1$（目标零损！），残噪 $0.0075$，总 NMSE 同样是 **$1.50$**！

由目标—噪声正交误差分解

$$e=(g-1)s+n_y,\qquad
P_e=|g-1|^2P_s+P_{n_y}+2\operatorname{Re}\mathbb E\bigl[(g-1)s\,n_y^*\bigr]\tag{10-26}$$

一眼看穿总误差盲区：两者总 NMSE 几乎完全相同（$1.50$），一者话音完整清晰、另一者目标已归零！试听对照：[目标参考](../codes/chapters/ch10/channel_audio/channel_reference.wav) ｜ [健康输出](../codes/chapters/ch10/channel_audio/channel_healthy_output.wav) ｜ [沿用旧权重（目标消失）](../codes/chapters/ch10/channel_audio/channel_stale_output.wav) ｜ [重算子阵输出（目标恢复）](../codes/chapters/ch10/channel_audio/channel_recomputed_output.wav)。

- [故障前完整阵列输入](../codes/chapters/ch10/channel_audio/channel_healthy_array.wav)
- [通道0置零后的阵列输入](../codes/chapters/ch10/channel_audio/channel_faulty_array.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch10/channel_audio/MANIFEST.json)。

![图73 通道 0 失效后：旧权重失效与子阵重算对比](../figures/fig73_channel_failure.png)

<a name="sec-10-8"></a>

### 10.8 本章练习

本章共设 $28$ 道可复算工程练习（`E10-01`～`E10-28`），全部保留原编号。建议读者先在纸上手算中间量与物理单位，再按难度分层选做并运行脚本逐项核对：

| 难度分层 | 题号范围 | 核心训练内容 | 核对脚本模块 |
|---|---|---|---|
| **基础巩固（15 题）** | `E10-01`～`E10-13`、`E10-15`、`E10-16` | 时钟初偏与 SRO、VAD 迟滞/预卷、环形缓冲、队列截止期、Q1.15 取整、峰值 AGC、帧字节与异块长、极性反相、时间常数换算、麦位误差、丢样误拟、单频点谱减 | 跨章工程练习、单频谱减演示、追踪与时间练习、工程边界练习 |
| **进阶与系统综合（13 题）** | `E10-14`、`E10-17`～`E10-28` | 突发尖峰下的 SRAM/续航联动、全双工三时间戳与变长回调、谱减截断偏置、无预滤混叠、分块 AGC、MCRA 软更新、RIR 截尾、非抢占阻塞、时钟不可辨识、非平稳噪声三分量、坏麦子阵与对角加载、PDM 位宽与偏斜、P.340/P.808 筛查 | 跨章工程练习、工程边界练习、第 10 章综合实验脚本 |

脚本统一在仓库根目录运行：

- **E10-01～E10-12 与 E10-14**：运行[跨章工程练习脚本](../codes/chapters/ch00/cross_chapter/exercises_engineering.py)：

        .venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_engineering

- **E10-13、E10-15 与 E10-16～E10-17**：E10-13 运行[单频谱减演示脚本](../codes/chapters/ch10/spectral_subtraction_demo.py)；E10-15 运行[追踪与时间练习脚本](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py)；E10-16～E10-17 运行[工程边界练习脚本](../codes/chapters/ch00/cross_chapter/engineering_boundary_exercises.py)。

- **E10-18～E10-28**：统一运行[第 10 章综合实验脚本](../codes/chapters/ch10/chapter10_experiments.py)：

        .venv/bin/python -m codes.chapters.ch10.chapter10_experiments

<a id="e10-01"></a>

#### E10-01：把初始错位与 SRO 分开

在参考时间 $[0,10,20]\ \mathrm{s}$ 测得相对延迟 $[2,3,4]\ \mathrm{ms}$。按 §10.2.1 式(10-5)的一阶线性模型求初始截距、相对频偏 $\mathrm{ppm}$、$600\ \mathrm{s}$ 累积漂移量，以及将设备流重采样对齐到参考时钟所需的“输出采样率 / 输入采样率”比例。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-01">
<summary>查看思路提示与独立解答（卷三 · E10-01）</summary>

- **思考切入点**：先将 $t=0$ 处的常数截距与线性漂移斜率分离，求出相对频偏 $\rho_{\mathrm{sro}}$，再核对重采样比“输出/输入”的方向。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-01](../solutions/exercises/ch10.md#e10-01)
</details>

<a id="e10-02"></a>

#### E10-02：VAD 的迟滞与两帧尾音保持

帧长 $160$ 点、采样率 $16\ \mathrm{kHz}$，启动/继续能量门限分别为 $0.08/0.03$（按式(10-16)均方能量口径），尾音保持（hangover）设为 $2$ 帧，初始处于非活动态。连续六帧的均方能量依次为 $[0,0.09,0.04,0,0,0]$。写出六帧的活动标志与尾音保持时长。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-02">
<summary>查看思路提示与独立解答（卷三 · E10-02）</summary>

- **思考切入点**：逐帧对照启动门限、继续门限与两帧尾音保持倒计时，依次跟踪活动状态跳变。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-02](../solutions/exercises/ch10.md#e10-02)
</details>

<a id="e10-03"></a>

#### E10-03：环形缓冲满了以后留下什么

容量为 $4$ 个时间样本的环形缓冲依次写入 $[1,2,3]$ 和 $[4,5]$，其间不读取；满缓冲溢出策略设为“丢弃最旧未读样本”。求最终读取结果与累计丢样数；若该缓冲向线性 FIR 自适应滤波器供数，下游应如何处置历史状态？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-03">
<summary>查看思路提示与独立解答（卷三 · E10-03）</summary>

- **思考切入点**：沿两次写入逐步追踪写指针绕回位置，统计被覆盖的未读样点数，并检查对线性 FIR 时间连续性的破坏。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-03](../solutions/exercises/ch10.md#e10-03)
</details>

<a id="e10-04"></a>

#### E10-04：平均处理量够，为什么还会丢帧

每 $10\ \mathrm{ms}$ 到达一块不重叠的 $10\ \mathrm{ms}$ 新音频，共六块（总源时长 $60\ \mathrm{ms}$），各块处理耗时依次为 $[2,18,18,2,2,2]\ \mathrm{ms}$。单条不可抢占串行工作线程总容量上限为 $2$ 帧（含正在执行的帧），满队时丢弃新到达帧，每帧截止期为到达后 $10\ \mathrm{ms}$。逐帧推演接纳、完工、违约与丢帧结果。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-04">
<summary>查看思路提示与独立解答（卷三 · E10-04）</summary>

- **思考切入点**：在每个 $10\ \mathrm{ms}$ 到达时刻逐帧记录到达、开始、完成时刻与队列占用数，观察突发长帧如何占满 2 帧上限。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-04](../solutions/exercises/ch10.md#e10-04)
</details>

<a id="e10-05"></a>

#### E10-05：半个量化级怎样取整

将归一化实数序列 $[-1,-0.5/32768,0.5/32768,1.5/32768,1]$ 编码为有符号 `Q1.15` 整数，采用最近偶数舍入与 16 位有符号饱和规则。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-05">
<summary>查看思路提示与独立解答（卷三 · E10-05）</summary>

- **思考切入点**：先将各实数输入乘以 $2^{15}=32768$，对半整数执行最近偶数舍入，再按 $[-32768,32767]$ 做有符号饱和截断。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-05](../solutions/exercises/ch10.md#e10-05)
</details>

<a id="e10-06"></a>

#### E10-06：峰值保护与目标电平不是一回事

设 `PeakProtectAGC` 初始增益为 $1$，目标峰值 $p_\star=0.8$，最大增益 $g_{\max}=4$，攻击与释放单次平滑系数均取 $0.5$。连续送入两块样本 $[-0.2,0.2]$ 与 $[-2,2]$，按式(10-16)逐步计算平滑增益、防削波安全上限与实际输出峰值。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-06">
<summary>查看思路提示与独立解答（卷三 · E10-06）</summary>

- **思考切入点**：对两块分别计算目标增益 $g_\ell^\star$、一阶指数平滑增益与硬防削波上限 $1/p_\ell$，取两者较小值后再核对输出峰值。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-06](../solutions/exercises/ch10.md#e10-06)
</details>

<a id="e10-07"></a>

#### E10-07：一帧音频占多少字节

$16\ \mathrm{kHz}$、$4$ 通道、`PCM16` 交织采集接口每次回调交付 $160$ 个时间帧（frames）。不计文件头与协议包头，求单块内的标量样本数、字节数、物理音频时长以及连续采集 $1\ \mathrm{s}$ 的总字节吞吐量。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-07">
<summary>查看思路提示与独立解答（卷三 · E10-07）</summary>

- **思考切入点**：用时间帧数乘通道数与每样本 $2$ 字节求块字节数，而物理时长仅由时间帧数除以采样率 $f_s$ 决定。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-07](../solutions/exercises/ch10.md#e10-07)
</details>

<a id="e10-08"></a>

#### E10-08：块长不同要等到最小公倍数吗

从 $t=0$ 起每 $10\ \mathrm{ms}$ 准时交付 $160$ 个时间样本。两条互不串联的独立下游模块分别需要连续 $240$ 点与 $512$ 点块，规定缓冲一凑够所需点数便立即触发消费并保留剩余尾部样本（设模块自身计算耗时为零）。求两条支路的首次触发时刻、$480\ \mathrm{ms}$ 内的总调用次数与期末余量。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-08">
<summary>查看思路提示与独立解答（卷三 · E10-08）</summary>

- **思考切入点**：在每个 $10\ \mathrm{ms}$ 周期累计已到达样本数，记录凑够 $240$ 点与 $512$ 点的首次触发时刻，并用 $480\ \mathrm{ms}$ 总样本数整除各自块长。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-08](../solutions/exercises/ch10.md#e10-08)
</details>

<a id="e10-09"></a>

#### E10-09：通道极性接反能否靠平均修好

设双麦对正前方目标声源已精确对齐时延且无加性噪声，两路接收信号分别为 $s$ 与 $0.9s$。对比正常同相平均与第二路极性接反（反相）后的平均输出，求两者的目标幅度增益及分贝差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-09">
<summary>查看思路提示与独立解答（卷三 · E10-09）</summary>

- **思考切入点**：分别计算同相平均 $(1+0.9)/2$ 与反相平均 $(1-0.9)/2$，再用 $20\log_{10}(\cdot)$ 换算两者的幅度分贝差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-09](../solutions/exercises/ch10.md#e10-09)
</details>

<a id="e10-10"></a>

#### E10-10：同一个平滑系数为何不能跨块长照搬

设目标增益恒为 $g_\star$ 且未触发峰值限幅，增益按式(10-16)一阶指数平滑逼近目标，物理时间常数定为 $\tau_g=100\ \mathrm{ms}$。求更新周期分别为 $\Delta t=10\ \mathrm{ms}$ 与 $\Delta t=32\ \mathrm{ms}$ 时各自应配的单步平滑系数 $\alpha_g$，并核验运行 $320\ \mathrm{ms}$ 后的剩余误差比例。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-10">
<summary>查看思路提示与独立解答（卷三 · E10-10）</summary>

- **思考切入点**：按 $\alpha_g=1-e^{-\Delta t/\tau_g}$ 分别求出 $\Delta t=10\ \mathrm{ms}$ 与 $32\ \mathrm{ms}$ 的平滑系数，并在 $320\ \mathrm{ms}$ 处验证 $(1-\alpha_g)^K=e^{-K\Delta t/\tau_g}$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-10](../solutions/exercises/ch10.md#e10-10)
</details>

<a id="e10-11"></a>

#### E10-11：同样的麦位误差为何有不同相位误差

给定工作频率 $f=4\ \mathrm{kHz}$、声速 $c=343\ \mathrm{m/s}$，远场声源位于 $+x$ 方向 $\vec{u}=[1,0,0]^\top$。考察模长同为 $0.5\ \mathrm{mm}$ 的两种阵元安装位置偏差 $\Delta\vec{r}_1=[0.0005,0,0]^\top\ \mathrm{m}$ 与 $\Delta\vec{r}_2=[0,0.0005,0]^\top\ \mathrm{m}$，按式(10-10)分别计算导向相位误差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-11">
<summary>查看思路提示与独立解答（卷三 · E10-11）</summary>

- **思考切入点**：先算安装误差与来波方向的内积 $\Delta\vec r^\top\vec u$，观察横向误差为何在一阶远场相位项中为零。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-11](../solutions/exercises/ch10.md#e10-11)
</details>

<a id="e10-12"></a>

#### E10-12：把一次跳变拟合成 SRO 会怎样

在参考时间 $T=[0,1,2,3,4,5]\ \mathrm{s}$ 测得六次相对延迟依次为 $[0,0.1,0.2,1.3,1.4,1.5]\ \mathrm{ms}$：已知设备真实恒定 SRO 为 $100\ \mathrm{ppm}$（每秒漂移 $0.1\ \mathrm{ms}$），但在 $t=3\ \mathrm{s}$ 前夕因一次驱动丢样并紧排缓冲区额外引入了 $+1\ \mathrm{ms}$ 固定阶跃。按 §10.2.1 式(10-6)对比直接用全部六点做最小二乘直线拟合与先剥离已知 $1\ \mathrm{ms}$ 阶跃后再拟合的结果。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-12">
<summary>查看思路提示与独立解答（卷三 · E10-12）</summary>

- **思考切入点**：先对全部 6 个观测点做普通最小二乘斜率拟合，再对 $t\ge 3\ \mathrm{s}$ 扣除 $+1\ \mathrm{ms}$ 阶跃跳变后重新拟合相对频偏 $\rho_{\mathrm{sro}}$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-12](../solutions/exercises/ch10.md#e10-12)
</details>

<a id="e10-13"></a>

#### E10-13：功率谱减与地板

某频点在已知纯噪声帧测得复系数为 $2$，后续两帧带噪复系数依次为 $3$ 和 $1$。按式(10-12)取 $\alpha=1$、$\beta=0.04$，求噪声功率估计 $D$、两帧输出功率与幅度；再将谱地板改为 $\beta=0$ 重算第二帧输出，说明观测复系数恰为 $0$ 时的处理规则，以及该计算与 MMSE-STSA 的本质区别。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-13">
<summary>查看思路提示与独立解答（卷三 · E10-13）</summary>

- **思考切入点**：先由纯噪声帧算出 $D=|2|^2=4$，再按式(10-12)对两帧计算 $\max(P-\alpha D,\beta P)$，并与 $\beta=0$ 及零观测情形对照。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-13](../solutions/exercises/ch10.md#e10-13)
</details>

<a id="e10-14"></a>

#### E10-14：平均算得过来，六帧为何仍错过期限？

本题承接 [E10-04](#e10-04) 的突发尖峰违约与丢帧机理，进一步核算并发 SRAM 峰值、平均功耗与电池续航。沿用 §10.4.3 的六帧串行队列配置，周期为 $10\ \mathrm{ms}$、耗时 $[4,4,25,4,4,4]\ \mathrm{ms}$、容量 $3$ 及该节内存与功率参数。请用式(10-18)～式(10-20)汇总逐帧调度时刻、$\mathrm{RTF}_{\mathrm{cpu}}$、截止期违约、内存峰值与续航；若将总容量缩减为 $2$ 帧且满时丢新帧，哪些指标必须重算？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-14">
<summary>查看思路提示与独立解答（卷三 · E10-14）</summary>

- **思考切入点**：沿 6 帧逐一写出到达、起算、完工时间与队列内滞留帧数，再将队列容量压至 $2$ 重新统计丢帧与超时。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-14](../solutions/exercises/ch10.md#e10-14)
</details>

<a id="e10-15"></a>

#### E10-15：预卷、触发帧和结束保持怎样拼成一个片段？

$16\ \mathrm{kHz}$ 音频每帧 $160$ 点（$10\ \mathrm{ms}$），启动/继续能量门限为 $0.08/0.03$，尾音保持（hangover）为 $2$ 帧，词首预卷缓存保留触发前最近的 $2$ 帧。编号 $0$～$9$ 的十帧均方能量依次为 $[0,0.01,0.04,0.09,0.04,0,0,0,0,0]$（每帧用对应常数幅度构造）。求逐帧 VAD 活动标志、最终切出的完整语音片段半开采样区间、触发事件可用时刻与结束事件可用时刻。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-15">
<summary>查看思路提示与独立解答（卷三 · E10-15）</summary>

- **思考切入点**：先找出越过启动门限的触发帧，向前拼接 $2$ 帧预卷确定起止边界，再追踪最后 $1$ 帧尾音保持的结束时刻。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-15](../solutions/exercises/ch10.md#e10-15)
</details>

<a id="e10-16"></a>

#### E10-16：恰好在下一帧到达时完成，算不算丢帧？

单条不可抢占线程每 $0.1\ \mathrm{ms}$ 到达一帧，共 $30$ 帧；总容量仅为 $1$ 帧（含正在执行的帧，无额外排队槽位），满时丢新帧，每帧截止期为到达后 $0.1\ \mathrm{ms}$。对比单帧服务耗时恒为 $0.1\ \mathrm{ms}$ 与恒为 $0.11\ \mathrm{ms}$ 两种情形下的接纳帧数、丢帧数与超期违约数。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-16">
<summary>查看思路提示与独立解答（卷三 · E10-16）</summary>

- **思考切入点**：应用“完工时刻恰好重合到达时刻时先释放槽位再判入队”的边界规则，对比 $0.1\ \mathrm{ms}$ 与 $0.1001\ \mathrm{ms}$ 两种耗时。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-16](../solutions/exercises/ch10.md#e10-16)
</details>

<a id="e10-17"></a>

#### E10-17：三个时间戳为什么不等于三段算法耗时？

（1）设同一条 $16\ \mathrm{kHz}$ 全双工音频流的硬件时间戳准确可信。某次回调收到 $160$ 个输入样本并直接原样拷入本次 $160$ 点输出缓冲，无算法附加缓冲。输入块首样本的 ADC 物理采样时刻为 $5.000\ \mathrm{s}$，回调唤醒时刻为 $5.015\ \mathrm{s}$，输出块首样本预定送达 DAC 播放时刻为 $5.045\ \mathrm{s}$，本次回调拷贝耗时 $3\ \mathrm{ms}$ 且按期返回。求输入首样本的数据龄期、播放缓冲排队提前量，以及首样本从 ADC 到 DAC 的真实总延迟。

（2）再追踪下表五次变长回调（每样本 $0.0625\ \mathrm{ms}$，回调只读启动时刻及之前已发布结果），核算三枚探测标签的命运与延迟：标签 A（输入索引 $120$、$122\ \mathrm{ms}$ 发布至输出索引 $180$）、标签 B（输入索引 $200$、$133\ \mathrm{ms}$ 发布），以及索引 $480$、$150\ \mathrm{ms}$ 发布的标签 C（回调 4 报 `paInputOverflow`），真机实测对照见 §10.1.2。

| 回调 | 点数 | 输入范围 | 输出范围 | ADC 首点（ms） | 回调起点（ms） | DAC 首点（ms） |
|---:|---:|---|---|---:|---:|---:|
| 0 | 160 | `[0,160)` | `[0,160)` | 100 | 116 | 130 |
| 1 | 80 | `[160,240)` | `[160,240)` | 110 | 124 | 140 |
| 2 | 160 | `[240,400)` | `[240,400)` | 115 | 132 | 145 |
| 3 | 160 | `[400,560)` | `[400,560)` | 125 | 144 | 155 |
| 4 | 80 | 连续索引未知 | `[560,640)` | 137 | 154 | 165 |

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-17">
<summary>查看思路提示与独立解答（卷三 · E10-17）</summary>

- **思考切入点**：由回调起始时间戳按每样本 $0.0625\ \mathrm{ms}$ 线性推算输入采集与输出播放时刻，同时排查溢出标志对连续性的破坏。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-17](../solutions/exercises/ch10.md#e10-17)
</details>

<a id="e10-18"></a>

#### E10-18：无偏功率差经过截断后还无偏吗

考察单个实数频点：干净目标系数固定为 $S=1$，零均值噪声 $V$ 以等概率 $0.5$ 取 $+1$ 或 $-1$（真实噪声方差 $D=\mathbb{E}[V^2]=1$）。按式(10-11)、式(10-12)取谱减参数 $\alpha=1$、零地板 $\beta=0$，枚举两种噪声状态下的带噪观测、未截断功率差与非负截断后功率，并比较它们的数学期望。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-18">
<summary>查看思路提示与独立解答（卷三 · E10-18）</summary>

- **思考切入点**：直接枚举 $V=+1$ 与 $V=-1$ 两种等概率样本，分别对截断前的 $|Y|^2-D$ 与截断后的 $\max(|Y|^2-D,0)$ 求期望。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-18](../solutions/exercises/ch10.md#e10-18)
</details>

<a id="e10-19"></a>

#### E10-19：精确插值为什么仍会混叠

给定 $8\ \mathrm{kHz}$ 采样的 $17$ 点余弦序列 $x[n]=\cos(2\pi\times 3000n/8000)$（$n=0,\dots,16$）。若省去抗混叠低通滤波，直接抽取偶数索引 $0,2,\dots,16$ 降采样为 $4\ \mathrm{kHz}$ 输出，求输出序列长度、混叠后的表观频率，并说明为何改用高精度分数插值对此毫无帮助。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-19">
<summary>查看思路提示与独立解答（卷三 · E10-19）</summary>

- **思考切入点**：将偶采样索引 $n=2m$ 直接代入余弦相位，把 $3000\ \mathrm{Hz}$ 折叠回 $4\ \mathrm{kHz}$ 采样率的 $2\ \mathrm{kHz}$ 奈奎斯特带内。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-19](../solutions/exercises/ch10.md#e10-19)
</details>

<a id="e10-20"></a>

#### E10-20：相同时间常数为何仍产生不同分块 AGC 输出

沿用 §10.3.4 图 40 的 $2\ \mathrm{s}$、$16\ \mathrm{kHz}$ 分段调幅 $500\ \mathrm{Hz}$ 正弦：包络在 $[0,0.525)$、$[0.525,0.8)$、$[0.8,1.2)$、$[1.2,2)\ \mathrm{s}$ 依次取 $0.1,0.9,0.03,0.25$。`PeakProtectAGC` 参数取 $p_\star=0.8$、$g_{\max}=8$、$g_0=1$、$\tau_{\mathrm{att}}=20\ \mathrm{ms}$、$\tau_{\mathrm{rel}}=200\ \mathrm{ms}$。

按式(10-16)对比支路 A（$10\ \mathrm{ms}$ 块、换算系数）、支路 B（$100\ \mathrm{ms}$ 块、换算系数）与支路 C（$100\ \mathrm{ms}$ 块、错误复用 $10\ \mathrm{ms}$ 系数），求各组单步系数、首块可用时刻，并手算支路 B 第 6 块 $[0.5,0.6)\ \mathrm{s}$ 的提前压低增益。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-20">
<summary>查看思路提示与独立解答（卷三 · E10-20）</summary>

- **思考切入点**：先分别换算两种块长对应的 $\alpha_{\mathrm{att}}$ 与 $\alpha_{\mathrm{rel}}$，再留意 $100\ \mathrm{ms}$ 分块的第 6 块 $[0.5,0.6)\ \mathrm{s}$ 已提前包含 $0.9$ 突发峰值。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-20](../solutions/exercises/ch10.md#e10-20)
</details>

<a id="e10-21"></a>

#### E10-21：MCRA 软控制怎样减慢噪声递归的污染

考察单个频点的式(10-13) MCRA 噪声更新子链：设连续三次观测功率恒为 $P_\ell=9$，局部平滑功率与最小值之比依次为 $r_\ell=[9,9,1]$，判别门限 $\delta=2$，控制概率平滑保留系数 $\alpha_p=1/2$，基础噪声保留系数 $\alpha_d=4/5$，初值 $p'_0=0$、$D_0=1$。逐步手算三次精确分数结果，并与无门控固定系数（恒取 $\alpha_d=4/5$）递归平均对照（对应 §10.6 图 57(a)）。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-21">
<summary>查看思路提示与独立解答（卷三 · E10-21）</summary>

- **思考切入点**：按式(10-13)跨三帧依次更新硬指示 $I_\ell$、软存在概率 $p'_\ell$、自适应保持系数 $\widetilde\alpha_{d,\ell}$ 与噪声谱估计 $\hat\lambda_d$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-21](../solutions/exercises/ch10.md#e10-21)
</details>

<a id="e10-22"></a>

#### E10-22：有限 RIR 尾部怎样改变 Schroeder 衰减外推

给定解析指数衰减冲激响应 $h[n]=2^{-n/2}$（$n\ge 0$），每步能量减半即 $3.01\ \mathrm{dB/step}$，教学手算采样率设为 $f_s=10\ \mathrm{Hz}$。先求无限完整尾部的 Schroeder 衰减曲线与真实 $T_{60,\infty}$，再截断仅保留前 $4$ 点（$n=0,1,2,3$），按式(10-23)用 $t=0$ 与 $t=0.3\ \mathrm{s}$ 两端点斜率外推 $\widehat{T}_{60,4}$（对应 §10.6 图 57(b)）。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-22">
<summary>查看思路提示与独立解答（卷三 · E10-22）</summary>

- **思考切入点**：先用无穷等比级数求精确后向积分曲线 $E[n]$，再重算 4 样点截断后的倒向累加值与末段斜率偏差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-22](../solutions/exercises/ch10.md#e10-22)
</details>

<a id="e10-23"></a>

#### E10-23：低平均负载为何仍被不可抢占任务阻塞

同一工作线程采用不可抢占（non-preemptive）固定优先级调度运行高优先级音频任务 A（周期与截止期均 $10\ \mathrm{ms}$、耗时 $2\ \mathrm{ms}$）与低优先级后台任务 B（周期 $100\ \mathrm{ms}$、耗时 $15\ \mathrm{ms}$）。若 B 在 $t=-1\ \mathrm{ms}$ 启动，A 在 $t=0$ 释放，求线程平均利用率、本次 A 的实际响应时间以及任意释放相位的最坏响应上确界（对应 §10.4.3 图 160(b)）。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-23">
<summary>查看思路提示与独立解答（卷三 · E10-23）</summary>

- **思考切入点**：先求各任务 CPU 利用率 $s/T$ 之和，再把低优先级任务 B 不可抢占的剩余执行时间叠加到任务 A 的 $2\ \mathrm{ms}$ 耗时上。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-23](../solutions/exercises/ch10.md#e10-23)
</details>

<a id="e10-24"></a>

#### E10-24：单设备计数与外部计时能辨别哪个时钟

设采集设备真实采样率 $f_d=f_0(1+\rho_{\mathrm{sro}})$、未校准主机计时器读数 $\widetilde{t}=(1+\eta)t$（$t=0$ 归零）。按 §10.2.1 式(10-7)对比两组单边观测 $(n,\widetilde{t}_n)$：方案 A 取 $\rho_{\mathrm{sro,A}}=100\ \mathrm{ppm},\ \eta_{\mathrm{A}}=0$；方案 B 取 $\rho_{\mathrm{sro,B}}=200.01\ \mathrm{ppm},\ \eta_{\mathrm{B}}=100\ \mathrm{ppm}$。验证二者为何不可区分，并说明解除方法。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-24">
<summary>查看思路提示与独立解答（卷三 · E10-24）</summary>

- **思考切入点**：将方案 A 与方案 B 分别代入比值 $(1+\rho_{\mathrm{sro}})/(1+\eta)$，验证单边观测 $(n,\widetilde t_n)$ 完全一致并指出双流共计时消元法。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-24](../solutions/exercises/ch10.md#e10-24)
</details>

<a id="e10-25"></a>

#### E10-25：非平稳噪声统计失配的期望功率与三分量分解复算

沿用 §10.3.2 图 58 的非平稳噪声失配设置：采用 $512$ 点周期 Hann 窗与 $128$ 点帧移，噪声在样本 $19\,200$ 处由 $\sigma=0.03$ 阶跃至 $\sigma=0.12$。复算：（1）由式(10-14)推导阶跃前、阶跃后稳态及跨越阶跃点的第 $\ell=150$ 帧（中心 $c_{150}=19\,200$）的期望噪声谱功率；（2）结合式(10-15)三分量分解说明阶跃前目标污染支路与阶跃后固定前奏支路各自的主导误差项。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-25">
<summary>查看思路提示与独立解答（卷三 · E10-25）</summary>

- **思考切入点**：第一问分别对样点 $19{,}200$ 两侧的周期 Hann 窗平方权重求和，第二问将输出误差拆为目标失真 $P_d$ 与残余噪声 $P_v$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-25](../solutions/exercises/ch10.md#e10-25)
</details>

<a id="e10-26"></a>

#### E10-26：坏麦置零后为何必须按子阵重算 MVDR（含对角加载延伸）

承接 §10.7 图 73 的三麦克风算例：$\vec{d}=[1,1,1]^\top$，归一化噪声协方差 $\mathbf{R}_{nn}=\mathbf{B}\mathbf{B}^\top$（$\mathbf{B}$ 见 §10.7），通道 $0$ 损坏置零。

请完成以下两项验证：

1. 复核 §10.7 中健康三麦权重 $\vec{w}$、旧权重目标抵消与健康子阵 $\mathcal{I}=(1,2)$ 重算权重 $\vec{w}_{\mathcal{I}}$，并用式(10-26)解释两故障支路总 NMSE 同为 $1.5$ 的盲区；
2. 延伸考察子阵对角加载 $\mathbf{R}_{nn,\mathcal{I}}+\varepsilon\mathbf{I}$（取 $\varepsilon=0.5$），分别在对称导向矢量 $\vec{d}_{\mathcal{I}}=[1,1]^\top$ 与非对称导向矢量 $\vec{d}_{\mathcal{I}}=[1,0.5]^\top$ 下比较加载前后的权重、归一化噪声功率与白噪声增益 $\mathrm{WNG}=1/\|\vec{w}_{\mathcal{I}}\|_2^2$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-26">
<summary>查看思路提示与独立解答（卷三 · E10-26）</summary>

- **思考切入点**：直接求解 $2\times 2$ 子阵线性方程 $\mathbf R_{nn,\mathcal I}\vec q_{\mathcal I}=\vec d_{\mathcal I}$，并对比加入对角加载 $+\varepsilon\mathbf I$ 前后的权重与白噪声增益。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-26](../solutions/exercises/ch10.md#e10-26)
</details>

<a id="e10-27"></a>

#### E10-27：PDM 抽取有符号/无符号位宽、通带滚降与双麦边沿偏斜

两颗数字 MEMS 麦克风共用同一根 `PDM_CLK`：$f_{\mathrm{PDM}}=3.072\ \mathrm{MHz}$，目标 $f_s=48\ \mathrm{kHz}$（总抽取 $64$），四阶 CIC（$N=4,M=1$），声速 $c=343\ \mathrm{m/s}$，构成间距 $d=12\ \mathrm{mm}$ 的一阶端射心形差分阵（第 1 麦上升沿锁存、第 2 麦下降沿锁存）。

按式(10-4)逐项复算以下四问：

1. 两级首级 $R_1=16$ 与单级直抽 $R_2=64$ 在**单极性无符号 $\{0,1\}$（$B_{\mathrm{in}}=1$）**与**双极性有符号补码 $\{-1,+1\}$（$B_{\mathrm{in}}=2$）**下的最小无溢出位宽及 24 位有符号寄存器余量；
2. 两者在 $f=7\ \mathrm{kHz}$ 的四阶滚降与群延迟（对照 $f_{\mathrm{PDM}}=1.024\ \mathrm{MHz},R=64$）；
3. 半周期边沿偏斜导致的端射零陷漂移角；
4. 系统 HAL 误启 `VOICE_COMMUNICATION` 引入单路增益失配 $(1.0,0.8)$ 时，$1\ \mathrm{kHz}$ 处 $180^\circ$ 相对 $0^\circ$ 的残余响应。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-27">
<summary>查看思路提示与独立解答（卷三 · E10-27）</summary>

- **思考切入点**：将 $B_{\mathrm{in}}=1$ 与 $2$ 代入式(10-4)核对寄存器位宽，再把半时钟周期边沿偏斜 $\Delta t_{\mathrm{PDM}}$ 与麦间传播时延 $d/c$ 做量级对比。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-27](../solutions/exercises/ch10.md#e10-27)
</details>

<a id="e10-28"></a>

#### E10-28：P.340 双讲双工分级与 P.808 众包听测筛查

在这个教学算例中，发送与接收的单讲整段有效值同为 $u_{\mathrm{S,st}}=u_{\mathrm{R,st}}=0.20$。三套候选方案单讲 ERLE 与双讲整段有效值 $(u_{\mathrm{S,dt}},u_{\mathrm{R,dt}})$ 依次为：候选 A（$48\ \mathrm{dB}$，$0.04,0.20$）、候选 B（$35\ \mathrm{dB}$，$0.08,0.10$）、候选 C（$32\ \mathrm{dB}$，$0.16,0.18$）。

用下表模拟 P.808 的众包质控。每名受试者对候选 C 的四条样本、一道口头指令要求打 $1$ 分的陷阱题及两道黄金锚点题，各投一张 $1$～$5$ 的整数票。黄金锚点由先前听测得到的平均分分别为 $4.8$ 和 $1.4$；本题要求两项绝对偏差均不超过 $1.0$，且 $r_{\mathrm{clean}}>r_{\mathrm{deg}}$。请完成 P.340 分档并计算筛查前后的均分。参见 [P.808 附录 A 的五级量表](https://www.itu.int/rec/T-REC-P.808-202106-I/en)。

| 受试者 | 陷阱题得分 | 黄金锚点（净，退） | 候选 C 四条样本打分 |
|---|---:|---|---:|
| w1 | 1 | (5, 1) | 4, 5, 4, 5 |
| w2 | 1 | (4, 2) | 4, 4, 5, 4 |
| w3 | 1 | (5, 2) | 5, 4, 4, 4 |
| w4 | 1 | (5, 1) | 4, 4, 4, 5 |
| w5 | 3 | (3, 3) | 3, 3, 3, 3 |
| w6 | 1 | (2, 4) | 1, 2, 1, 2 |

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch10.md#e10-28">
<summary>查看思路提示与独立解答（卷三 · E10-28）</summary>

- **思考切入点**：先按式(10-22)计算发端与收端双讲衰减量判定 P.340 等级，再依据陷阱题与金标准音频规则筛除不合格听测员。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch10.md#e10-28](../solutions/exercises/ch10.md#e10-28)
</details>

<a name="sec-10-9"></a>

### 10.9 本章小结

1. **参考链路与实时三大杀手**：自适应前端必须守住 `AEC → WPE → BF → 非线性后处理` 级联铁律，对称 WOLA 必须预留整窗结构延迟 $N$，全双工 DMA 乒乓双缓冲须落实 `RX Cache Invalidate` 与 `TX Cache Clean`，并沿 DAG 关键路径核算端到端延迟。
2. **拾音、SRO 同步（全书规范定义）与标定**：联合核算 EIN–PGA–ADC–AOP 增益树、亥姆霍兹谐振与 PDM CIC 补码位宽；独立晶振 $100\ \mathrm{ppm}$ 频偏在 $4\ \mathrm{kHz}$ 下仅 $1.25\ \mathrm s$ 即反相归零，须分离截距、丢样与斜率并以有状态 Farrow/ASRC 闭环补偿。
3. **单通道联动、定点与实时预算**：用四态控制矩阵协调 AEC/WPE/波束/NS/AGC，避开谱减音乐噪声与停顿期增益喘息；理解 `Q1.15`（$90.3\ \mathrm{dB}$）、`Q1.31`（$186.6\ \mathrm{dB}$）与 `FP32`（$\sim 1528\ \mathrm{dB}$）真实标尺，并用单帧截止期违约与队列高水位拆穿“平均 $\mathrm{RTF}_{\mathrm{cpu}}<1$”假绿灯。
4. **全书评测体系（全书规范定义）与坏麦自愈**：统一收口 `SI-SDR / POLQA / P.340 / P.835` 与多人会议 `cpWER / tcpWER / ORC-WER / sa-WER`；通过低频多帧 MSC 与电平/回声交叉盲诊坏麦，并同步收缩观测、导向与协方差重算健康子阵。

> **章尾跨章接力棒**：本章把多麦阵列从离线仿真带上了真实硬件流水线，厘清了实时三大杀手、硬件时钟同步、定点算力账本、全书统一评测体系与坏麦在线自愈。然而不同产品形态（智能音箱、会议条形机、手机、耳机、车载座舱）在孔径、功耗、延迟和噪声谱上的边界截然不同。下一站[第 11 章：全场景阵列系统选型与验收压轴总指南](11_selection-guide.md)将把前十章全部工具与指标收束为一整套端到端系统选型、统计门禁与 OTA 验收方法论。

---

> 📄 本篇信息：配图 14 张（含 2 张原生双语教学直觉图） ｜ [回首页](00_overview.md)
