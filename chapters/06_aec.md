🌐 **简体中文** ｜ [English](../chapters_en/06_aec.md)

> 第 6 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 5 章](05_beamforming.md) ｜ 下一篇：[第 7 章](07_wpe-dereverberation.md)

---

## 6. 声学回声消除（Acoustic Echo Cancellation，AEC）

> **章首导航**
>
> - **按基础直跳**：**零基础读者**先花 1 分钟听完下方 v3 真实硬件全双工听诊室（G05），再按 §6.1→§6.5 顺读经典与现代神经双主干；**已掌握波束形成或自适应滤波的工程师**可直跳 [§6.2.2](#sec-6-2-2)（PBFDAF / AUMDF 重叠保留与逐频白化）、[§6.5.2](#sec-6-5-2)（NKF、DeepVQE、Align-ULCNet、EchoFree、VS-TF NLMS 与全双工大模型打断 G15）、[§6.6](#sec-6-6)（IPNLMS / APA / QR-RLS / PBFDKF 完整推导）与 [§6.8.2](#sec-6-8-2)（WebRTC AEC3 源码状态机与 SpeexDSP Valin 变步长）。
> - **三档参考耗时**：速览 **50 分钟**（听 G05 + G15 并抓主干架构与选型表）｜ 精读 **3 小时**（走通经典与神经全套推导、张量流及 3 个手算例）｜ 动手 **6 小时**（实操 `aec-lab`、`toy07 --mode real`、进阶手册与 32 道练习）。
> - **跨章接力棒**：承接[第 5 章](05_beamforming.md)用空间波束压制外部干扰的框架；本章靠已知数字参考消除设备**自身外放**钻回麦克风的回声；剥离回声后的房间长混响交棒给[第 7 章](07_wpe-dereverberation.md)，跨晶振时钟偏移则由[第 10 章](10_engineering-practice.md#sec-10-2)统一收口。

---

### 30 秒直觉钩子：为什么不能直接拿麦克风减去播放参考？

免提通话时，设备明明握有自己刚刚发给扬声器的数字参考 $x[n]$，为什么不能直接算一句 `e = d - x` 一减了之？

物理世界在这里埋了一道极其反直觉的陷阱：**只要回声副本的相位错开超过 $60^\circ$，直接相减非但消不掉回声，残余能量反而比不减还要响！** 按声速 $c=343\ \mathrm{m/s}$ 算一笔小学算术：在人声高频 $4\ \mathrm{kHz}$ 处，声波波长只有 $8.6\ \mathrm{cm}$，区区 **$60^\circ$ 相位差只相当于 $1.4\ \mathrm{cm}$ 空气传播距离**——不到一节大拇指的宽度。

一旦错位拉大到 $90^\circ$（$2.1\ \mathrm{cm}$），直接相减会让回声功率翻倍（$+3.0\ \mathrm{dB}$）；错位到 $180^\circ$（$4.3\ \mathrm{cm}$）时直接同相叠加，功率暴涨 $4$ 倍（$+6.0\ \mathrm{dB}$）。再加上播放与采集缓冲延迟、小扬声器音色染色以及桌面和墙面的上百毫秒多径反射，设备必须在线学出一条时变滤波器，才能合成幅度、相位与拖尾严丝合缝的数字回声副本。

在看任何推导之前，建议先花 1 分钟试听下面这组**真实硬件全双工主听诊台（G05，零 Oracle、零合成）**。本组直接采自 Microsoft AEC-Challenge ICASSP 2022 真机双讲原录与 NKF-AEC 官方 Demo，同组共增益导出，完整溯源见[听诊室 v3 元数据清单](../assets/real_audio_clinic_v3/MANIFEST.json)。用耳朵把经典盲滤波发散、盲双讲保护与神经卡尔曼消除一次听清：

| 试听音轨（16 kHz 真机） | 波形与语谱图 | 核心 blind 实测读数与听诊要点 |
|---|---|---|
| [G05-1 真机麦克风双讲原录](../assets/real_audio_clinic_v3/audio/g05_real_mic_doubletalk.wav) | [语谱图](../assets/real_audio_clinic_v3/plots/g05_real_mic_doubletalk.webp) | 6.0 s 真机消费终端拾音（RMS `-21.89 dBFS`），含真实长混响与功放非线性 |
| [G05-2 160 ms PBFDAF（关闭盲 DTD）](../assets/real_audio_clinic_v3/audio/g05_blind_pbfdaf_no_dtd.wav) | [语谱图](../assets/real_audio_clinic_v3/plots/g05_blind_pbfdaf_no_dtd.webp) | 盲锁播放延迟 `213.4 ms`（`3415` 采样），同参关闭双讲保护发散，盲 ERLE 仅 **`+4.88 dB`** |
| [G05-3 160 ms 盲 VSS/DTD PBFDAF + 盲 RES](../assets/real_audio_clinic_v3/audio/g05_blind_pbfdaf_vss_res.wav) | [语谱图](../assets/real_audio_clinic_v3/plots/g05_blind_pbfdaf_vss_res.webp) | 盲锁 `213.4 ms`（`3415` 采样）+ 盲互相关软节流（`9.2%` 帧）+ 盲 RES，盲 ERLE 达 **`+14.44 dB`** |
| [G05-4 NKF-AEC 官方 Demo 真实输入](../assets/real_audio_clinic_v3/audio/g05_neural_aec_demo_in.wav) | [语谱图](../assets/real_audio_clinic_v3/plots/g05_neural_aec_demo_in.webp) | AEC-Challenge 带设备移动真实双讲原录（5.0 s，SRMR 清晰度读数 **`19.85 dB`**） |
| [G05-5 NKF-AEC（5.3K）官方配对输出](../assets/real_audio_clinic_v3/audio/g05_neural_aec_demo_out.wav) | [语谱图](../assets/real_audio_clinic_v3/plots/g05_neural_aec_demo_out.webp) | 5.3K 复数 GRU 神经卡尔曼同源输出，兼顾突变重收敛与近端保真（SRMR **`19.89 dB`**） |

> **单因素隔离历史对照（兼容组）**：若需单独对比“削顶非线性”与“有无舒适噪声 CNG 的底噪抽吸”，可延伸对听下列早期单因素控制变量切片（1.45～3.15 s 叠加近端女声，共增益导出）：[麦克风原始混合（ERLE 0.00 / 0.00 dB）](../assets/real_audio_clinic/audio/g05_mic_mixed.wav)、[双讲冻结 NLMS（9.23 / 10.66 dB）](../assets/real_audio_clinic/audio/g05_aec_dt_frozen.wav)、[未冻结发散（8.22 / −14.43 dB）](../assets/real_audio_clinic/audio/g05_aec_unfrozen_diverge.wav)、[功放削顶非线性（4.58 / 7.89 dB）](../assets/real_audio_clinic/audio/g05_aec_amp_clipping.wav)、[硬门控 RES 无 CNG（21.06 / 25.80 dB）](../assets/real_audio_clinic/audio/g05_aec_res_hard_gate.wav)、[平滑 RES + CNG（17.19 / 18.93 dB）](../assets/real_audio_clinic/audio/g05_aec_res_cng_smooth.wav)。所有零 Oracle 盲测基准以主表 v3 真机听诊台为准。

> **边听边动手**：打开[声学回声消除实验室（`aec-lab.html`）](../assets/readme/lab/aec-lab.html)，一键切换双讲发散、功放削波、延迟错位与 **PBFDAF 循环混叠破坏开关**；终端运行 `.venv/bin/python micro_toys/toy07_aec_pbfdaf_doubletalk.py --mode real`（源码见 [`micro_toys/toy07_aec_pbfdaf_doubletalk.py`](../micro_toys/toy07_aec_pbfdaf_doubletalk.py)），在真实全双工波形上复现盲延迟对齐、PBFDAF 与双讲保护三大门槛。

起步前先统一五个核心术语，避免后文混淆：

| 术语 | 本章含义 |
|---|---|
| 播放参考 | 设备已知的播放数字信号 $x[n]$；取点、延迟与时钟须与播放链核对 |
| 抽头（tap） | FIR 滤波器的单个系数；$L$ 个抽头覆盖离散时延 $0$ 到 $L-1$ |
| 先验 / 后验残差 | 先验用更新前旧权重输出；后验用新权重回看同拍，仅作代数检验 |
| 双讲检测（DTD） | 判断远端外放与近端人声是否同时存在，保护路径权重不被带偏 |
| 残余抑制（RES / NLP） | 接在线性减法后的频域抑制，压制非线性与长尾，非物理建模 |

> **本章符号约定**：全章统一将 **STFT / 频域块索引**记为 $[k,\ell]$，释放 $m$ 专供**麦克风索引**，时域 FIR 滞后索引记为 $j$，NLMS 正则记为 $\varepsilon_{\mathrm{nlms}}$，优化代价记为花体 $\mathcal{J}$。为消除跨文献碰撞，**PBFDAF 分块数**统一记为 $P=\lceil L/N\rceil$（部分文献记 $B_{\mathrm{part}}$；区别于方差 $P^-$、功率 $P_x$ 与多项式 $P_1,P_3,P_5$）；**APA 仿射投影阶数**统一记为 $K$，尽管部分文献与笔记记作 $P$ 或 $P_{\mathrm{apa}}$，本章固定用 $K$ 与 PBFDAF 分块数 $P$ 隔离，并按上下文区分卡尔曼增益与子带阶数 $K$。

<a name="sec-6-1"></a>

### 6.1 回声模型与基础自适应滤波

免提通话中有一个常见的日常错位感：**外放明明开在我这台音箱或手机上，为什么抱怨“听到自己回声”的却是电话那头的对方？**

顺着跨端声学环路走一遍就明白了：远端对方说话，声音经网络传到我方扬声器外放进客厅，经桌面和墙面多次反弹钻进我方麦克风，再经网络传回对方耳朵。本地人听外放和直达声几乎同步，并不觉得异样；远端对方却在说完半个词后听到自己的声音清晰折返，对话瞬间被打断。

这条环路直接对应日常免提通话中三类最恼人的故障：**回声漏网**（对方听见自己延迟折返，本机语音助手也会误唤醒）、**双讲吃字变对讲机**（双方同时插话时近端人声被误砍或权重发散），以及**底噪真空抽吸**（静音段被后级一刀切死，一开口底噪又猛然跳起）。

![图201 跨端声学回声闭环、60°相位反增陷阱与四态控制铁律](../figures/fig201_aec_room_loop_four_states.png)

读图201可以把开篇全部物理直觉锁进三幅画面：图201(a)绘出完整的跨端回声闭环与本机数字相减位置；图201(b)定量画出直接相减残差随相位误差的曲线，跨越 $60^\circ$（$4\ \mathrm{kHz}$ 下仅 $1.4\ \mathrm{cm}$ 路程差）即进入红色反增区，至 $180^\circ$ 达 $+6\ \mathrm{dB}$；图201(c)浓缩出贯穿全章的四态控制铁律——静音态保权重、远端单讲安全更新、近端单讲冻结传人声、**双讲态必须冻结**。

<a name="sec-6-1-1"></a>

#### 6.1.1 回声从哪来：系统模型与四种场景

将参考取点之后的播放与声学传播链路近似为因果、有限长、线性时不变（LTI）系统。约定离散时间下标为 $n$，麦克风录到的离散序列 $d[n]$ 写成三项之和：

$$\begin{aligned}
d[n]&=s[n]+y[n]+v[n],\\
y[n]&=\sum_{j=0}^{L-1}h[j]x[n-j].
\end{aligned}\tag{6-1}$$

式(6-1)中，$y[n]=(x*h)[n]$ 是真实线性回声；$s[n]$ 是需要无损保留的近端人声；$x[n]$ 是设备已知的远端播放参考；$h[j]$ 是长度为 $L$ 的等效线性回声路径冲激响应（$j=0,\ldots,L-1$）；$v[n]$ 是环境背景噪声与电路底噪。

可以把式(6-1)想象成一幅因果叠加画面：此刻 $n$ 钻进麦克风的回声，等于当前刚发出的直达声，加上 $1$ 拍前、$2$ 拍前直至 $L-1$ 拍前播出的声音经墙面折返后恰好在此刻汇聚的总和。例如 $h=[0.6,0.3]$、前两拍参考 $x=[1,2]$（负时刻为零）时，第 $n=1$ 拍回声为 $y[1]=0.6\times 2+0.3\times 1=1.5$。

这里的 $h[j]$ 是从数字参考取点到麦克风输出之间的**线性等效路径**，涵盖 DAC、功放与扬声器小信号响应、房间声学传播（见[§2.4](02_basics-signal-model.md#sec-2-4)）以及麦克风频响。在 $16\ \mathrm{kHz}$ 采样率下，$1\ \mathrm{ms}$ 对应 $16$ 个抽头，$64\ \mathrm{ms}$ 对应 $1024$ 个抽头；超出 $L$ 的晚期混响拖尾交由后置残余抑制器处理。

更棘手的是，声学路径随时在变。哪怕房间空无一人，仅空调开启让室温升高 $10\ ^\circ\mathrm{C}$，空气声速 $c\approx 331+0.61\,T\ (\mathrm{m/s})$ 就会加快约 $1.8\%$；对 $1\ \mathrm{m}$ 传播路径，飞行时间提前约 $50.9\ \mu\mathrm{s}$（$16\ \mathrm{kHz}$ 下约 $0.81$ 个采样），且不同路程的反射按比例拉伸或压缩。因此，静态标定的固定滤波器注定失效，在线自适应是 AEC 的物理根基。

评估任何 AEC 指标前，先指明系统处于图201(c)中的哪一种工作状态：

1. **远端单讲（STFE）**：仅扬声器播放（$s[n]=0$），最适合驱动收敛并测量回声衰减；
2. **近端单讲（STNE）**：仅本地人说话、参考静音，AEC 应无损直通近端语音；
3. **双讲（DT）**：远端外放与本地插话同时发生，需及时冻结或缩减步长（见 §6.4）；
4. **双方沉默（idle）**：两头静音，需防止微弱底噪驱动权重随机游走。

记住两个核心功率比（完整窗口定义见式(6-15)）：**ERL** 衡量物理隔离度 $10\log_{10}(P_x/P_y)$；**ERLE** 衡量算法衰减 $10\log_{10}(P_y/P_{e_{\mathrm{echo}}})$。此外须厘清两对分野：**数字波形相减（AEC）**不同于空气声波叠加（ANC 受亚毫秒因果时延约束，见 [E06-30](#e06-30)，ICC/通透见[§11.4](11_selection-guide.md#sec-11-4)、[§14.10](14_spatial-wearable-arrays.md#sec-14-10)）；**波形减法**也不同于**谱幅度乘法**，前者握有精确相位，能在同频重叠处只剥离回声而保留语音。

![图18 声学回声形成、线性抵消结构与双讲冻结](../figures/fig18_aec.png)

对照图18把模型与波形连成一线：图18(a)为单拍因果线性 AEC 闭环；图18(b)为 $16\ \mathrm{kHz}$ 下 $256$ 抽头房间路径；图18(c)在 $50\ \mathrm{ms}$ 窗内对比 $x[n]$、$y[n]$、$s[n]$ 与混合 $d[n]$；图18(d)直观证明双讲冻结可在双讲结束后立刻恢复高 ERLE，未冻结则泄漏并二次收敛。

<a name="sec-6-1-2"></a>

#### 6.1.2 线性自适应滤波：NLMS 推导与四步手算

为在线追踪未知路径 $h[j]$，维护长度 $L$ 的实权重向量 $\hat{\vec w}[n]\in\mathbb{R}^L$，并将当前及过去 $L-1$ 个参考样本按**当前样本在前**排成 $\vec x[n]=[x[n],x[n-1],\ldots,x[n-L+1]]^\top$。每拍先用**更新前**的旧权重产出回声副本与先验残差：

$$\begin{aligned}
\hat y[n]&=\hat{\vec w}^{\top}[n]\vec x[n],\\
e[n]&=d[n]-\hat y[n].
\end{aligned}\tag{6-2}$$

**从维纳碗底到 LMS 条件数峡谷。** 若已知二阶统计量，最小化总体均方误差 $\mathcal{J}_{\mathrm{MSE}}(\vec w)=\mathbb{E}[(d[n]-\vec w^\top\vec x[n])^2]$（按[§0.4](00_math-foundations.md#sec-0-4)令梯度为零）可得维纳–霍夫正规方程 $\mathbf R_{xx}\vec w^\star=\vec r_{xd}$，其中 $\mathbf R_{xx}=\mathbb{E}[\vec x[n]\vec x^\top[n]]$、$\vec r_{xd}=\mathbb{E}[\vec x[n]d[n]]$。单讲且底噪与参考正交时，$\vec w^\star=\vec h$。

实时系统拿不到总体期望，也不能每拍做 $O(L^3)$ 求逆，于是退而用瞬时代价 $\mathcal{J}[n]=e^2[n]$ 的负梯度 $-2e[n]\vec x[n]$ 做随机梯度下降，得到 LMS 更新 $\hat{\vec w}[n+1]=\hat{\vec w}[n]+\mu'e[n]\vec x[n]$。将 $\mathbf R_{xx}=\mathbf Q\boldsymbol\Lambda\mathbf Q^\top$ 正交对角化后，各特征模态的均值衰减公比为 $1-\mu'\lambda_i$，要求 $0<\mu'<2/\lambda_{\max}(\mathbf R_{xx})$。

普通 LMS 有两大硬伤：一是**音量敏感**，播放音量放大 $10$ 倍会使 $\lambda_{\max}$ 放大 $100$ 倍导致瞬间发散；二是**条件数峡谷**，有色语音使特征值悬殊，强弱模态收敛速度相差数十至上百倍，轨迹在狭长椭圆谷壁间来回折返（见 §6.7.2 图124(a)）。

**NLMS 超平面投影与单步收缩。** 令步长按当前窗口能量自适应缩放 $\mu'=\mu/(\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{nlms}})$，便得到工业界最经典的时域基线——**归一化最小均方（NLMS）**：

$$\begin{aligned}
\Delta\vec w[n]&=\mu\frac{e[n]\vec x[n]}{\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{nlms}}},\\
\hat{\vec w}[n+1]&=\hat{\vec w}[n]+\Delta\vec w[n].
\end{aligned}\tag{6-3}$$

式(6-3)中，$\|\vec x[n]\|_2^2=\sum_{j=0}^{L-1}x^2[n-j]$ 为当前参考窗口能量，$\mu\in(0,2)$ 为无量纲步长，$\varepsilon_{\mathrm{nlms}}>0$ 为防静音除零的正则地板（与窗口能量同量纲）。

式(6-3)的几何意义极为优美：当前观测 $d[n]=\vec w^\top\vec x[n]$ 在权重空间切出一张法向量为 $\vec x[n]$ 的超平面。在无正则下最小化权重改动 $\mathcal{J}_{\mathrm{proj}}(\Delta\vec w)=\frac{1}{2}\|\Delta\vec w\|_2^2$（约束 $\vec x^\top[n]\Delta\vec w=e[n]$），构造拉格朗日函数 $\mathcal{L}(\Delta\vec w,\alpha)=\frac{1}{2}\|\Delta\vec w\|_2^2-\alpha(\vec x^\top[n]\Delta\vec w-e[n])$ 并令梯度归零：

$$\begin{aligned}
\nabla_{\Delta\vec w}\mathcal{L}&=\Delta\vec w-\alpha\vec x[n]=\vec 0
  \;\Longrightarrow\;\Delta\vec w=\alpha\vec x[n],\\
\vec x^\top[n](\alpha\vec x[n])&=e[n]
  \;\Longrightarrow\;\alpha=\frac{e[n]}{\|\vec x[n]\|_2^2},\\
\Delta\vec w_{\mathrm{proj}}&=\frac{e[n]\vec x[n]}{\|\vec x[n]\|_2^2}.
\end{aligned}$$

把新权重 $\hat{\vec w}[n+1]$ 代回**同一时刻**观测，验算后验残差 $e'[n]=d[n]-\hat{\vec w}^\top[n+1]\vec x[n]$：

$$e'[n]=e[n]\left(1-\mu\frac{\|\vec x[n]\|_2^2}{\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{nlms}}}\right)\approx(1-\mu)e[n].$$

因此 $0<\mu<2$ 保证单步后验绝对误差严格收缩；$\mu=1$ 一步垂直投影落到超平面垂足；$\mu>2$ 会越界振荡发散。实际含噪与双讲通话通常取 $\mu\in[0.1,0.6]$ 换取稳健性。

#### 算例 6-1：两抽头 NLMS 四步收敛口算

设真实两抽头回声路径 $\vec h=[1.0,\ 0.5]^\top$，初始权重 $\hat{\vec w}[0]=[0,\ 0]^\top$，步长 $\mu=1$（非零能量窗取 $\varepsilon_{\mathrm{nlms}}=0$），输入 4 拍参考 $x=[1,\ 1,\ -1,\ 1]$（负时刻 $x[-1]=0$）。真实无噪回声依次为 $d=[1.0,\ 1.5,\ -0.5,\ 0.5]$，按式(6-2)～式(6-3)逐拍口算：

| 时刻 $n$ | 回归向量 $\vec x[n]$ | 真实回声 $d[n]$ | 先验预测 $\hat y[n]$ | 先验残差 $e[n]$ | 能量 $\|\vec x\|^2$ | 更新后权重 $\hat{\vec w}[n+1]$ | 物理进展 |
|---:|---|---:|---:|---:|---:|---|---|
| $0$ | $[1,\ 0]^\top$ | $1.0$ | $0.0$ | $+1.0$ | $1$ | $[1.00,\ 0.00]^\top$ | 首抽头一步到位，次抽头尚未受激励 |
| $1$ | $[1,\ 1]^\top$ | $1.5$ | $1.0$ | $+0.5$ | $2$ | $[1.25,\ 0.25]^\top$ | 沿 $[1,1]^\top$ 迈步，拉起 $w_1$ |
| $2$ | $[-1,\ 1]^\top$ | $-0.5$ | $-1.0$ | $+0.5$ | $2$ | $[1.00,\ 0.50]^\top$ | 正交方向投影，**精确锁定真值 $\vec h$** |
| $3$ | $[1,\ -1]^\top$ | $0.5$ | $0.5$ | $0.0$ | $2$ | $[1.00,\ 0.50]^\top$ | 验证拍先验残差精确归零，权重锁死 |

观察这四拍可同时看透两条规律：第一，第 $n=1$ 拍与第 $n=2$ 拍的输入向量 $[1,1]^\top$ 与 $[-1,1]^\top$ 互相正交，联手张满二维权重空间后，NLMS 仅用 3 次更新就直达真值；第二，若换用温和步长 $\mu=0.5$，每拍后验残差精准减半（$e'[n]=0.5e[n]$），虽需更多拍收敛，但在真实底噪下稳态抖动远低于 $\mu=1$。

![图25 NLMS 自适应过程](../figures/fig25_aec_nlms.png)

读图25可把单步理论映照到多抽头曲线：图25(a)展示前 36 抽头逐步逼近真值 $h$；图25(b)对比失配与 ERLE 的反相联动；图25(c)给出四条步长曲线——无噪下 $\mu=1.0$ 快于 $\mu=0.2$，含噪时 $\mu=1.0$ 撞上失调地板，超界 $\mu=2.01$ 跌入红区发散（$\mathrm{ERLE}<0$）。

**充分激励（persistent excitation）与窄带病态边界。** NLMS 每拍只沿当前 $\vec x[n]$ 一维方向修正权重；要唯一辨识全部 $L$ 个抽头，自相关矩阵 $\mathbf R_{xx}$ 必须满秩且良态。若远端只播纯正弦单音，任意滞后组合仅张成二维子空间，只要 $L\ge 3$ 就有无穷多组假权重能把单音消到零，一换宽带人声立刻漏回声。

即便参考是半宽为 $b$ 的连续窄带过程，自相关为 $r[q]=\sin(qb)/(qb)$。对 $L=3$ 抽头，通带半宽从 $b=\pi/2$ 缩至 $\pi/8$ 再到 $\pi/32$，矩阵条件数会从 $19$ 飙升至 $8134$ 乃至 $217\text{ 万}$！因此台架排障总是先用白噪声或扫频确认通路极限，再用真实人声测收敛速度；单个脉冲能否收敛见练习 [E06-01](#e06-01)。

标定 $\varepsilon_{\mathrm{nlms}}$ 时须留意幅度尺度：从 $[-1,1)$ 浮点切换到 16 位整型 $[-32768,32767]$ 时，分母能量会放大 $32768^2\approx 1.07\times 10^9$ 倍，不应硬抄同一绝对常数，而应与平滑参考功率按比例标定。

##### 稳态失调、收敛时间常数与防漂移 Leaky NLMS

在白噪声远端激励与加性底噪 $v[n]$ 下，NLMS 稳定边界为 $0<\mu<2$，其稳态超额均方误差比（失调，Misadjustment）与权重收敛时间常数近似满足：

$$\mathcal{M}_{\mathrm{NLMS}}\approx\frac{\mu}{2-\mu},\qquad \tau_{\mathrm{NLMS}}\approx\frac{L}{2\mu}\ \text{样本}.$$

代入一组典型值就能看清“速度—精度”硬权衡：取 $\mu=1$ 时收敛最快，但稳态失调达 $100\%$（把近端底噪或微弱干扰额外放大 $+3\ \mathrm{dB}$）；取工程常用稳态步长 $\mu=0.25$ 时，失调降至 $14.3\%$（约 $+0.58\ \mathrm{dB}$），对 $L=1024$ 抽头白噪约需 $\tau_{\mathrm{NLMS}}\approx 2048$ 样本（$16\ \mathrm{kHz}$ 下约 $128\ \mathrm{ms}$），而在真实强有色语谱上耗时还要拉长数倍。面对弱激励频带，工程常在式(6-3)前乘以微弱衰减 $(1-\gamma_{\mathrm{leak}})$（$\gamma_{\mathrm{leak}}\in[0,10^{-4}]$）构成 **Leaky NLMS**：

$$\hat{\vec w}[n+1]=(1-\gamma_{\mathrm{leak}})\,\hat{\vec w}[n]+\mu\frac{e[n]\vec x[n]}{\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{nlms}}},$$

用极小的有偏收缩换取欠定零空间防漂移与定点防溢出保护。

<a name="sec-6-2"></a>

### 6.2 分区块频域自适应滤波（PBFDAF）

房间混响一旦拉长，逐样本时域 NLMS 就会撞上算力墙：每拍预测与更新至少刚性消耗 $2L$ 次实乘法（即使靠滑窗递推省去能量重算）。在高清会议 $48\ \mathrm{kHz}$、$L=4096$（约 $85\ \mathrm{ms}$）规格下，单通道核心运算即高达每秒近 $4\text{ 亿}$次实乘法，多麦并发时芯片难以承受。实时工业 AEC 几乎一致采用**分区块频域自适应滤波（PBFDAF，亦称 MDF）**化解算力与延迟的双重瓶颈。

<a name="sec-6-2-1"></a>

#### 6.2.1 重叠保存、“贪吃蛇穿墙”与逐块闭环

若把 $4096$ 抽头整条搬进单次 FFT，在 $16\ \mathrm{kHz}$ 下光凑齐一块新数据就要干等 $256\ \mathrm{ms}$，实时通话根本无法接受。PBFDAF（[Soo & Pang, 1990](https://doi.org/10.1109/29.103078)）采用分治策略：把长 $L$ 路径切成 $P=\lceil L/N\rceil$ 个长度仅 $N$ 的短分区（如 $N=64$ 或 $128$，等待仅 $4$ 或 $8\ \mathrm{ms}$；本章以 $P$ 专指分块数，与后文 APA 投影阶数 $K$ 区分），再用 $2N$ 点 FFT 做**重叠保存（Overlap-Save，OLS）**线性卷积。

为什么 FFT 必须拉长到 $2N$、而且每次算完必须扔掉前半块？记住一幅画面就永不会忘：**FFT 天生做的是首尾相连的“贪吃蛇穿墙”圆周卷积**。只要长度 $2N$ 的输入与长度 $N$ 的脉冲一相乘，超长冲出 $2N$ 边界的尾巴就会“穿墙”绕回圆盘起点，砸毁前半段的数据！

![图202 4 格圆盘“贪吃蛇穿墙”：3 秒看懂重叠保存为何扔前半块](../figures/fig202_pbfdaf_circular_snake.png)

#### 算例 6-2：4 点 FFT 重叠保存口算与 10 行微代码

紧贴图202，用最小分区 $N=2$、FFT 长度 $2N=4$ 亲手算一遍：设拼接输入窗 $u=[1,\ 2,\ 3,\ 4]$（前两点 $[1,2]$ 是上一块老样本，后两点 $[3,4]$ 是当前新块），首分区脉冲 $h_0=[1,\ 2]$（右补零为 $[1,\ 2,\ 0,\ 0]$）。

1. **真实线性卷积冲出墙**：按式(6-1)逐拍算线性卷积，完整结果有 $5$ 格：$[1,\ 4,\ 7,\ 10\mid 8]$。末格 $2\times 4=8$ 冲出了 $4$ 点边界！
2. **4 点圆盘穿墙砸毁首格**：做 4 点 FFT 相乘再 IFFT 时，出墙的尾巴 $+8$ 绕环砸回第 $0$ 号格，把 $1$ 砸成 $1+8=9$，IFFT 输出变成 $[9,\ 4,\ 7,\ 10]$。
3. **裁切铁律：扔前半、留后半**：第 $0$ 格 $9$ 被环绕污染，第 $1$ 格 $4$ 属于上一块历史时刻；扔掉前半块 $[9,\ 4]$，剩下的后半块 $[7,\ 10]$ 与真实线性卷积的新块输出完全一致！
4. **双分区接力累加**：若整条路径还有第二分区 $h_1=[3,\ 4]$（完整 $h=[1,2\mid 3,4]$），只需拿**上一块**输入 $u_0=[0,0,1,2]$ 与 $[3,4,0,0]$ 做同样 4 点 FFT，得 $[8,0,3,10]$，扔前半留后半 $[3,10]$；两支路后半块一相加，$[7,10]+[3,10]=[10,20]$，与直接时域卷积 $y[2]=1\cdot 3+2\cdot 2+3\cdot 1=10$、$y[3]=1\cdot 4+2\cdot 3+3\cdot 2+4\cdot 1=20$ 严丝合缝！

把下面这 10 行纯 NumPy 代码贴进终端，1 秒钟亲眼验证“贪吃蛇穿墙”现象：

```python
import numpy as np

x_buf = np.array([1.0, 2.0, 3.0, 4.0])        # 上一块 [1,2] + 新块 [3,4]
h_pad = np.array([1.0, 2.0, 0.0, 0.0])        # 合法抽头右补零至 2N=4
y_circ = np.fft.irfft(np.fft.rfft(x_buf) * np.fft.rfft(h_pad), n=4)
print("4点圆周卷积:", np.round(y_circ, 2))     # [9. 4. 7. 10.] -> 尾部 8 砸毁首格
print("扔前半留后半:", np.round(y_circ[2:], 2)) # [7. 10.] -> 精确线性卷积
print("误留前半块 :", np.round(y_circ[:2], 2))  # [9.  4.] -> 严重循环混叠污染
```

> **马上动手破坏它**：在终端运行 `.venv/bin/python micro_toys/toy07_aec_pbfdaf_doubletalk.py --break keep_first_half`，观察误留前半块时 `RMSE` 骤升的告警；或在[声学回声消除实验室](../assets/readme/lab/aec-lab.html)打开 **PBFDAF 破坏开关（循环混叠）**，亲耳听辨块边界循环折返制造的机械杂音与 ERLE 暴跌。

**形式化 PBFDAF 预测与更新方程。** 设第 $\ell$ 块新到 $N$ 个参考样本为 $b_\ell=[x[\ell N],\ldots,x[\ell N+N-1]]$，拼成 $2N$ 点重叠窗 $u_\ell=[b_{\ell-1},b_\ell]$，其复频谱记为 $X[k,\ell]=\operatorname{FFT}_{2N}(u_\ell)$。

第 $p$ 分区权重 $W_p[k,\ell]$ 对应时域抽头 $h[pN\ldots(p+1)N-1]$ 右补 $N$ 个零后的频谱，与 $p$ 块前的缓存谱 $X[k,\ell-p]$ 配对相乘。第 $\ell$ 块先验预测与残差写作（块内样本下标 $r=0,\ldots,N-1$）：

$$\begin{aligned}
Q[k,\ell]&=\sum_{p=0}^{P-1}W_p[k,\ell]\,X[k,\ell-p],\\
q_\ell&=\operatorname{IFFT}_{2N}\bigl(Q[\cdot,\ell]\bigr),\\
\hat y_\ell[r]&=q_\ell[N+r],\qquad
e_\ell[r]=d_\ell[r]-\hat y_\ell[r].
\end{aligned}\tag{6-4}$$

拿到有效先验残差 $e_\ell$ 后，必须在**前半块左补 $N$ 个零**构成 $[0_N,e_\ell]$ 再做 FFT 得误差谱 $E[k,\ell]=\operatorname{FFT}_{2N}([0_N,e_\ell])$。在固定频点 $k$ 上按全部 $P$ 个分区的参考功率总和归一化（$\delta>0$ 为功率地板），算出投影前候选权重：

$$\begin{aligned}
R[k,\ell]&=\delta+\sum_{q=0}^{P-1}\bigl|X[k,\ell-q]\bigr|^2,\\
\Delta W_p[k,\ell]&=\mu\frac{E[k,\ell]\,X^*[k,\ell-p]}{R[k,\ell]},\\
\widetilde W_p[k,\ell+1]&=W_p[k,\ell]+\Delta W_p[k,\ell].
\end{aligned}\tag{6-5}$$

最后执行**时域合法抽头投影**：把 $\widetilde W_p[\cdot,\ell+1]$ 做 IFFT 回到时域，将**后 $N$ 个非法延迟位置清零**，再做 FFT 提交为正式权重 $W_p[k,\ell+1]$。一句口诀统摄全流程：**前向丢前 $N$ 点滤循环，反向清后 $N$ 点防分区重叠**；双讲冻结时只停写权重，参考谱延迟线移位不要暂停。

![图34 PBFDAF 的预测、有效误差与分区更新流程](../figures/fig34_aec_pbfdaf_flow.png)

对照图34核对两处裁切职责：图34(a)前向预测支路在 IFFT 后**舍弃前 $N$ 点**，只留后 $N$ 点与 $d_\ell$ 相减；图34(b)误差更新支路先把 $e_\ell$ **左补 $0_N$** 变到频域，并在约束分支对候选权重执行**清零后 $N$ 点**投影。

**算力直降约一个数量级。** 取 $L=1024$、$N=128$（$P=8$、$2N=256$），按完整 $2N$ 点复变换 $4N\log_2(2N)=4096$ 次实乘、每次复谱相乘 $1024$ 次实乘核算（暂未折算实信号半谱省一半优化）：时域 NLMS 递推能量核心项为 $2L=2048$ 次/样本；无约束 PBFDAF 每块 $3$ 次变换加 $16$ 次复乘，折合仅 **$224$ 次/样本（约为时域的 $1/9.1$）**；每块全分区约束另加 $2P=16$ 次变换，折合 **$736$ 次/样本（约为 $1/2.8$）**。

改变块长 $N$ 是在等待延迟与分区遍历间做折中：固定 $L=4096$（$16\ \mathrm{kHz}$ 下 $256\ \mathrm{ms}$）时，$N=64/128/256$ 分别对应 $4/8/16\ \mathrm{ms}$ 新块等待与 $64/32/16$ 个分区，前半块历史已到齐，不额外增加等待延迟。

<a name="sec-6-2-2"></a>

#### 6.2.2 频域多抽头 NLMS：逐频白化与矩阵投影要点

固定频点 $k$ 看式(6-5)，每个频点都在独立运行一条 $P$ 抽头复数 NLMS。它与时域 NLMS 最大的区别在于**逐频功率归一化 $1/R[k,\ell]$**：有色语音的低频能量常高出高频数十倍，时域 NLMS 只用总能量归一化会陷入条件数峡谷，而 PBFDAF 压低强频点步长、抬高弱频点步长，天然自带“频域预白化”加速效果。

同时要牢记两条边界：第一，**不要漏掉误差左补零与权重右清零投影**，否则前半块循环混叠残值会制造假梯度把已收敛权重推偏；第二，**单音训练残差极低不等于路径辨识成功**——用周期纯音训练 9 抽头稀疏路径后，训练末残差虽低至 $1.1\times 10^{-8}$，相对路径误差仍高达 $86.8\%$，换宽带测试时残差骤升至 $0.382$。完整的伴随矩阵投影证明、单步过冲反例与普通 STFT 跨频项缺失证明，统一收录于 Layer 2 深度手册[《声学回声消除进阶》第二节](../deep-dives/aec-advanced-filters.md#二频域重叠保存矩阵伴随投影完整证明)。

##### 平滑功率分母、AUMDF 轮转投影与流式可执行伪代码

在真实语音激励下，单个块内某些弱频点的瞬时功率 $\sum_q|X[k,\ell-q]|^2$ 可能跌至接近零，直接做分母会放大误差谱引发尖刺。工程实现几乎一致对全分区参考功率做跨块指数平滑（遗忘因子 $\gamma_{\mathrm{psd}}\in[0.85,0.95]$）：

$$R_{\mathrm{psd}}[k,\ell]=\gamma_{\mathrm{psd}}R_{\mathrm{psd}}[k,\ell-1]+(1-\gamma_{\mathrm{psd}})\sum_{q=0}^{P-1}\bigl|X[k,\ell-q]\bigr|^2.$$

为了在不牺牲线性卷积严谨性的前提下省掉全分区投影的 $2P$ 次额外 FFT，**交替无约束多延迟滤波（AUMDF，SpeexDSP 核心提速方案）**仅对能量最集中的首分区 $p=0$ 每块执行“IFFT→后 $N$ 点清零→FFT”投影，其余 $P-1$ 个尾分区每块轮流投影 $1$ 个分区 $p_{\mathrm{rot}}=1+((\ell-1)\bmod(P-1))$，未轮到的分区暂做无约束频域更新，从而把反变换开销直降约 $P/2$ 倍。整套 50% 重叠保留流式闭环如下：

```text
新块 x_l (N,) + 上块 x_{l-1} (N,) ──► 拼 2N 点 u_l ──► rfft ──► X[k,l] (F,)
                                                                   │
   ┌─── 写入 P 级环形队列 X_buf: [P, F] ◄──────────────────────────┘
   ▼
频域乘累加: Q[k,l] = Σ_{p=0}^{P-1} W_p[k,l] * X_buf[p,k]   (F = N + 1)
   │
   ▼  irfft(2N) ──► 丢前 N 点防循环混叠, 取后 N 点得 y_hat_l
残差 e_l = d_l - y_hat_l ──► 左补 N 个零 [0_N, e_l] ──► rfft 得 E[k,l]
   │
   ▼  平滑全分区功率 R_psd[k,l] = γ R_psd + (1-γ) Σ |X_buf|^2
梯度更新: ΔW_p = μ * conj(X_buf[p]) * E / (R_psd + δ)
   │
   ▼  约束投影 (C-PBFDAF 全投 / AUMDF 投 p=0 与 p_rot):
      irfft(2N) ──► 后 N 点清零 ──► rfft(2N) ──► 提交 W_p[k,l+1]
```

下面给出支持全约束（`constrained=True`）与 AUMDF 轮转投影的流式可执行参考代码。需要注意一条核心物理边界：外部系统纯延迟若超过总尾长 $PN$，真实冲激响应完全落在 $P$ 个分区之外，无论如何迭代 ERLE 都为 $0\ \mathrm{dB}$，因此工业部署必须前置 §6.4 与 §6.8.2 的粗延迟估计与环形延迟缓冲：

```python
import numpy as np

class AUMDFEchoCanceller:
    """50% 重叠保留 PBFDAF / AUMDF（N=64, 2N=128, F=65, 16 kHz 下 4 ms/块）"""
    def __init__(self, N=64, P=16, mu=0.5, gamma=0.9, delta=1e-6, constrained=False):
        self.N, self.N_fft, self.F, self.P = N, 2 * N, N + 1, P
        self.mu, self.gamma, self.delta, self.constrained = mu, gamma, delta, constrained
        self.x_prev = np.zeros(N, dtype=np.float64)
        self.X_buf = np.zeros((P, self.F), dtype=np.complex128)
        self.W = np.zeros((P, self.F), dtype=np.complex128)
        self.R_psd = np.full(self.F, 1e-4, dtype=np.float64)
        self.blk_idx = 0

    def process_block(self, x_blk, d_blk, step_scale=1.0):
        N, N_fft, P = self.N, self.N_fft, self.P
        u = np.concatenate([self.x_prev, x_blk])          # (2N,) 重叠窗
        self.x_prev = x_blk.copy()
        self.X_buf[1:] = self.X_buf[:-1]
        self.X_buf[0] = np.fft.rfft(u, n=N_fft)           # (F,)
        y_hat = np.fft.irfft(np.sum(self.W * self.X_buf, axis=0), n=N_fft)[N:]
        e_blk = d_blk - y_hat                             # 扔前 N 点防混叠
        E_f = np.fft.rfft(np.concatenate([np.zeros(N), e_blk]), n=N_fft)
        inst_pow = np.sum(np.abs(self.X_buf) ** 2, axis=0)
        self.R_psd = self.gamma * self.R_psd + (1.0 - self.gamma) * inst_pow
        inv_den = (self.mu * step_scale) / (self.R_psd + self.delta)
        p_rot = 1 + (self.blk_idx % max(P - 1, 1)) if P > 1 else 0
        for p in range(P):
            grad = np.conj(self.X_buf[p]) * E_f * inv_den
            if self.constrained or p == 0 or p == p_rot:
                g_t = np.fft.irfft(grad, n=N_fft)
                g_t[N:] = 0.0                             # 后 N 点清零防重叠
                self.W[p] += np.fft.rfft(g_t, n=N_fft)
            else:
                self.W[p] += grad
        self.blk_idx += 1
        return e_blk, y_hat
```

**数值算力核验**：在 $16\ \mathrm{kHz}$、$L=1024$（$64\ \mathrm{ms}$ 尾长）、$N=64, P=16$ 配置下，时域 NLMS 需 $1024$ 乘加/样本，而 AUMDF 均摊仅约 $45$ 浮点操作/样本（算力下降超过 $20\times$），且频域预白化使真实语谱收敛提速 $3$～$5\times$；对照开篇真机听诊台 G05-2 与 G05-3，正是基于盲延迟对齐的 20 分区（$160\ \mathrm{ms}$ 尾长）PBFDAF 实跑得出。

<a name="sec-6-3"></a>

### 6.3 非线性回声与扬声器保护

线性滤波器调得再精良，大音量下仍会撞上一道水平“残差平台”。根源在于物理器件的非线性：微型扬声器的悬边刚度在大振幅下急剧变硬、音圈滑出磁隙导致力因子衰减，功放与数字限幅器在高电平时发生软饱和乃至硬削顶，塑料机壳也会产生二次叩击辐射。

式(6-2)只能合成历史参考样本的线性组合。一旦器件失真制造出落在该线性子空间之外的高次谐波与互调分量，哪怕线性抽头已达最小均方最优解，正交非线性残余也会原封不动留在 $e[n]$ 中，怎么拉长抽头 $L$ 都无济于事。

![图27 非线性平台](../figures/fig27_aec_nonlinear.png)

![图31 单频三次非线性在线性投影后的残差](../figures/fig31_nonlinear_echo.png)

将图27与图31联动阅读：图27(b)用归一化双曲正切 $y=\tanh(1.1x)/\tanh(1.1)$ 刻画对称奇次软饱和（过载 $x=1.5$ 时输出仅 $1.160$，明显低于割线 $y=x$），只要曲线弯曲，图27(a)的线性 ERLE 便迅速撞上水平平台；图31则把 $500\ \mathrm{Hz}$ 纯正弦送入三次失真 $d[n]=x[n]+2x^3[n]$，最佳线性增益抹掉全部 $500\ \mathrm{Hz}$ 基波后，残差里仍孤立耸立着一列 $1500\ \mathrm{Hz}$ 三次谐波（解析上限 $23.82\ \mathrm{dB}$ 复算见练习 [E06-06](#e06-06)）。

**显式非线性建模路线速览。** 工业界若需在残余抑制前先显式扣除部分失真，通常避开参数量 $O(L^2)$ 爆炸的二阶 Volterra，按失真前后顺序选用级联结构——静态非线性在前、房间混响在后为 **Hammerstein（$N\to L$）**，反之为 **Wiener（$L\to N$）**，三段级联为 **Wiener–Hammerstein（$L\to N\to L$）**。

其中广义 Hammerstein 模型把参考送入 $Q$ 个无记忆基函数 $\{\psi_q(x)\}$ 再接 $Q$ 路线性 PBFDAF，仅需 $QL$ 个系数。这里藏着一条数值陷阱：**不要直接用幂级数基 $\{x,x^3,x^5\}$**——在 $[-1,1]$ 上 $x$ 与 $x^3$ 高度共线（相关系数高达 $0.9165$），三支路幂基二阶矩矩阵条件数飙升至 **$849.6$**！

改用正交 **Legendre 多项式基** $P_1(x)=x$、$P_3(x)=\frac{1}{2}(5x^3-3x)$ 与 $P_5(x)=\frac{1}{8}(63x^5-70x^3+15x)$，即可扣掉高次项里的线性影子，将条件数直压至 **$3.67$**。展开前须将输入钳位在 $|x|\le 1$ 以防越界发散，精确验证见练习 [E06-29](#e06-29)。

| 非线性模型 | 结构 | 算力 | 优势与边界 |
|---|---|---|---|
| 二阶 Volterra | 线性加二次交叉乘积 | $O(L^2)$ | 可表记忆非线性，但参数爆炸且漏奇次谐波 |
| Legendre Hammerstein | $\{P_1,P_3,P_5\}$ 接 PBFDAF | $O(QL)$ | 压低条件数、易融入频域；须守 $\|x\|\le 1$ |
| 三角基（FLAF） | $\{\sin(\pi kx),\cos(\pi kx)\}$ | $O(QL)$ | 天然有界不溢出，适动态波动大场景 |
| 样条自适应（SAF） | FIR 串分段三次样条 LUT | $O(L+4)$ | 每拍仅调 4 颗控制点，贴合陡峭削顶 |
| Wiener–Hammerstein | $L\to N\to L$ 三级级联 | $O(L_1+L_2)$ | 兼顾前级滤波与混响，易陷局部极小 |

**Smart PA 扬声器保护与参考取点后移（硬件治本）。** 现代手机与智能音箱普遍内置**智能功放（Smart PA）**，通过实时回采扬声器端子电压与电流（IV-sense）估算振膜冲程与音圈温度；大音量逼近极限时会自动触发时变高通、动态压缩与削峰限幅。

如果 AEC 参考取在保护 DSP 之前，这些时变限幅全会落进未知路径侧，令大音量 ERLE 断崖下跌。最直接的治本之策有两条：一是把数字参考环回后移至保护限幅之后（§6.8.1 的 T4/T5 准则）；二是直接回采 **IV-sense 端子电压或电流**作参考（[Shah et al., 2015](https://doi.org/10.1109/TASLP.2015.2425955)），把数字限幅与模拟功放削顶一并吸收为已知输入（声学侧只剩机械悬边非线性）。

![图147 功放静态削波曲线、奇次谐波频谱壁垒与 Smart PA 功放前后取点 ERLE 对比](../figures/fig147_amp_clipping_smartpa_tap.png)

读图147把非线性壁垒与硬件取点一次看透：左列刻画硬削波（$\pm 0.8$）与软削波（$\tanh$）如何衍生出线性 FIR 无法张成的 $3f_0,5f_0,7f_0$ 奇次谐波。回听开篇 G05 单因素隔离历史对照第 4 段，功放削顶使双讲前实测 ERLE 从 $9.23\ \mathrm{dB}$ 骤降至 $4.58\ \mathrm{dB}$。右列对照功放前（取点 A）与功放后 IV-sense（取点 B）的**仿真对照曲线**——后移取点在满载过驱工况下可把线性 ERLE 天花板抬高 $+23.4\ \mathrm{dB}$。

<a name="sec-6-4"></a>

### 6.4 延迟对齐、双讲检测与主/阴影双滤波器

聊双讲保护前，先检查一道更靠前的前提：**参考 $x[n]$ 和麦克风里的真实回声 $y[n]$ 有没有对齐在因果抽头窗口里？**

设系统缓冲与声波飞行构成纯延迟 $D$ 个采样，有效混响拖尾占 $R+1$ 个采样。不做预对齐，因果 FIR 至少要长 $L\ge D+R+1$，前 $D$ 个抽头全在拟合零死区；提前把参考推迟 $D$ 点对齐为 $x_a[n]=x[n-D]$ 后，全部 $L\ge R+1$ 抽头都花在有效混响上。但补偿不要过头：因果滤波器只能看过去、不会算命，一旦参考到得**晚于**真实回声，抽头加到一万阶也消不掉一分贝（见练习 [E06-14](#e06-14)）。

工业延迟估计（如 WebRTC AEC3）不依赖易被反相和多径骗过的朴素正峰互相关，而是采用三级流水线：**先降采样缩维**（如 $16\ \mathrm{kHz}\to 2$ 或 $4\ \mathrm{kHz}$ 压缩搜索开销）→ **多窗口并行短 NLMS 匹配滤波**（兼容反相与多径，按误差下降比打分）→ **滞后直方图众数投票与迟滞提交**（滤除瞬态双讲误跳变）。

![图26 延迟对齐与双讲冻结](../figures/fig26_aec_delay_dtd.png)

看图26直击延迟与双讲两大现场痛点：图26(a)中真实纯延迟为 $300$ 采样，反相主负峰落在约 $306$ 采样（$-1.00$），而最大正峰被有色主瓣与反射推至约 $331$ 采样，提醒对齐必须搜索**幅值峰值 $|r|$** 而非仅找正峰（见练习 [E06-07](#e06-07)）；图26(b)对比 $128$ 抽头滤波器在 $300$ 点纯延迟下的表现，未对齐仅约 $2\ \mathrm{dB}$，对齐后跃升至约 $28\ \mathrm{dB}$；图26(c)展示在合成近端段继续更新如何带偏权重，造成恢复段漏回声。

#### 双讲一拍踢飞惨案：为什么必须冻结权重？

自适应滤波器本身是“色盲”，它只看得见残差数字 $e[n]=d[n]-\hat y[n]$，分不清残差暴涨是因为房间挪了杯子，还是因为近端人突然开口插话。一旦在双讲瞬间忘记冻结，仅仅 **1 拍**强近端人声就能把已经完美收敛的滤波器彻底踢飞！

#### 算例 6-3：仅 1 拍把完美权重 $w=0.5$ 踢飞到 $5.5$

设单抽头真实回声路径 $h=0.5$，滤波器已完美收敛在 $w=0.5$，步长 $\mu=1.0$（$\varepsilon_{\mathrm{nlms}}=0$）。第 $n=10$ 拍远端参考 $x=1.0$，本地用户突然插话 $s=5.0$：

1. **麦克风混合与先验残差**：真实回声 $y=0.5\times 1.0=0.5$，麦克风收到 $d=0.5+5.0=5.5$；滤波器准确预测 $\hat y=0.5\times 1.0=0.5$，先验残差 $e=5.5-0.5=5.0$（恰为干净近端语音！）。
2. **无 DTD 冻结——灾难 1 拍爆发**：若放任 NLMS 更新，权重瞬间被踢飞 $11$ 倍：

   $$w_{\mathrm{new}}=0.5+1.0\times\frac{5.0\times 1.0}{1.0^2}=5.5.$$

3. **次拍近端闭嘴——回声反向炸响 $10$ 倍**：第 $n=11$ 拍近端闭嘴（$s=0$），远端仍播 $x=1.0$，真实回声仅 $0.5$，但跑飞的滤波器却拼命减去 $\hat y=5.5$，爆出残差 $e=0.5-5.5=-5.0$，**次拍 ERLE 断崖跌至 $20\log_{10}(0.5/5.0)=-20.0\ \mathrm{dB}$**（越消越响 $10$ 倍）！而开启 DTD 冻结，权重稳锁在 $w=0.5$，次拍残差瞬间归零。

![图203 双讲踢飞效应：仅 1 拍把完美权重 w=0.5 踢飞到 5.5](../figures/fig203_aec_doubletalk_kickoff.png)

用下面这 10 行 Python 微代码亲手复现图203的 1 拍惨案：

```python
import numpy as np

h_true, w, x, s_near, mu = 0.5, 0.5, 1.0, 5.0, 1.0
d = h_true * x + s_near                         # 混合观测 5.5
e = d - w * x                                   # 先验残差 5.0（纯净近端）
w_bad = w + mu * e * x / (x ** 2)               # 无 DTD：1 拍踢飞至 5.5！
e_next = h_true * 1.0 - w_bad * 1.0             # 次拍近端闭嘴，仍炸出 -5.0
erle_bad = 20 * np.log10(abs(h_true) / abs(e_next))
print(f"权重: {w} -> {w_bad} | 次拍残差: {e_next} | ERLE: {erle_bad:.1f} dB")
```

> **一键双故障验证**：运行 `.venv/bin/python micro_toys/toy07_aec_pbfdaf_doubletalk.py --break no_dtd` 即可看到 `权重 0.50 -> 5.50 | ERLE=-20.0 dB` 的完整诊断；不带 `--break` 时则展示有 DTD 冻结锁死 `w=0.50` 的干净基线。

需要区分一个容易混淆的概念：在线性无噪模型下，只要近端与参考不相关（$\mathbb{E}[\vec x[n]s[n]]=\vec 0$），**总体**最小均方最优解依然无偏等于 $\vec h$；但**在线**更新每拍看的是瞬时梯度 $e[n]\vec x[n]$，强近端 $s[n]$ 会把瞬时梯度方差放大数十倍，有限步长下就会像上例一样剧烈冲散权重（四点对照见练习 [E06-11](#e06-11)）。

**经典双讲检测（DTD）判据。** 工程上主要演进出三代经典解析统计量：

1. **Geigel 幅度比**（[Duttweiler, 1978](https://doi.org/10.1109/TCOM.1978.1094133)）：在滑窗参考峰值 $M[n]>T_x$ 活跃时，比较麦克风瞬时幅度与参考滑窗峰值：

   $$M[n]=\max_{0\le j<L}\bigl|x_a[n-j]\bigr|,\qquad \xi[n]=\frac{|d[n]|}{M[n]}.\tag{6-6}$$

   早期电话网混合线圈假定至少有 $6\ \mathrm{dB}$ 回声损耗，故常取阈值 $T=0.5$；但房间多径同相叠加极易令纯回声突破 $0.5M$ 导致误报，仅适合极低算力粗筛；

2. **向量型 Benesty NCC 工程递推**（[Benesty et al., 2000](https://doi.org/10.1109/89.824701)）：用白化二次型 $\nu=\sqrt{\vec r_{xd}^\top\mathbf R_{xx}^{-1}\vec r_{xd}/\sigma_d^2}=\sqrt{\sigma_y^2/(\sigma_y^2+\sigma_s^2)}$ 度量纯回声占观测功率的份额——无噪远端单讲恒为 $1$，双讲介入时落入 $(0,1)$。为省去 $O(L^3)$ 矩阵求逆，巧妙借用当前已收敛权重 $\hat{\vec w}[n]\approx\mathbf R_{xx}^{-1}\vec r_{xd}$ 换成一次 $O(L)$ 内积，并加 $[0,1]$ 截断保护防冷启动或反相突变时开方出错：

   $$\begin{aligned}
   \hat{\vec r}_{xd}[n]&=\lambda_{\mathrm{dtd}}\hat{\vec r}_{xd}[n-1]+(1-\lambda_{\mathrm{dtd}})\,\vec x[n]d[n],\\
   \hat\sigma_d^2[n]&=\lambda_{\mathrm{dtd}}\hat\sigma_d^2[n-1]+(1-\lambda_{\mathrm{dtd}})\,d^2[n],\\
   \hat\nu^2[n]&=\frac{\hat{\vec r}_{xd}^\top[n]\,\hat{\vec w}[n]}{\hat\sigma_d^2[n]+\varepsilon_d},\qquad
   \tilde\nu[n]=\sqrt{\operatorname{clip}\bigl(\hat\nu^2[n],\,0,\,1\bigr)}.
   \end{aligned}\tag{6-7}$$

3. **频域幅度平方相干（MSC）与连续软步长**：在各频格 $[k,\ell]$ 估计 $\gamma_{xd}^2[k,\ell]=|\hat\Phi_{xd}[k,\ell]|^2/(\hat\Phi_{xx}[k,\ell]\hat\Phi_{dd}[k,\ell])\in[0,1]$，或用残余失配与干扰之比在 $[0,1]$ 间连续缩放步长（与 §6.6.5 频域卡尔曼软门控及 §6.8.2 SpeexDSP 连续学习率殊途同归）。

**经典硬双讲检测的四类典型失效**：第一，**低 ERL 智能音箱死锁**——麦紧贴喇叭时物理耦合损耗低至 $-12$～$-15\ \mathrm{dB}$（$|d|>4|x|$），假设 $\mathrm{ERL}\ge 6\ \mathrm{dB}$ 的 Geigel 判据会终身误报双讲；第二，**路径突变误判为双讲**——有人走过挥手令新旧路径失配，Benesty NCC 与 MSC 同样骤跌，若按双讲永久冻结会锁死滤波器；第三，**延迟未对齐与强底噪干扰**导致互相关峰值落到窗外；第四，**双讲边界抖动**——结束瞬间平滑统计尚未回弹，必须配以 $100$～$250\ \mathrm{ms}$ 挂起计时（Hangover）与双门限迟滞（Hysteresis）。

#### 工业王牌：WebRTC 主/阴影双滤波器（Foreground / Shadow）

单靠硬阈值 DTD 始终面临一对两难：门限设紧了，挪动水杯引发的路径突变会被误判成双讲而永久锁死滤波器；门限设松了，双讲又会踢飞权重。现代实时通话引擎以 **WebRTC AEC3** 为代表，上游源码已将旧称 `Main / Shadow` 演进为 `RefinedFilter / CoarseFilter`，给出了极其优雅的工业解法——**主/阴影双滤波器（Foreground / Shadow Dual-Filter）**。

它的核心思想一句话就能听懂：**让一只“替死鬼”阴影滤波器在后台大步试错探路，前台主滤波器只做稳健保底输出，绝不盲改权重；只有经连续多帧裁判确认阴影确实显著更好时，才把阴影权重安全拷贝给主滤波器！**

![图204 WebRTC 主/阴影双滤波器（Foreground / Shadow）决策流程](../figures/fig204_webrtc_dual_filter_flow.png)

对照图204，把双滤波器的三态决策法则写成清晰的数学门控。记当前评估窗内主、阴影两路残差能量分别为 $E_{\mathrm{fg}}>0$ 与 $E_{\mathrm{sh}}\ge 0$，参考—观测相干置信度为 $c_{xd}\in[0,1]$，设定拷贝增益门槛 $\eta_{\mathrm{copy}}<1$（如 $0.25$）、发散复位门槛 $\eta_{\mathrm{reset}}>1$（如 $2.0$）以及单讲相干门槛 $\tau_c$（如 $0.8$）：

$$\begin{aligned}
\text{安全拷贝 }\vec w_{\mathrm{sh}}\to\vec w_{\mathrm{fg}}
&\iff \bigl(E_{\mathrm{sh}}<\eta_{\mathrm{copy}}E_{\mathrm{fg}}\bigr)
      \land\bigl(c_{xd}\ge\tau_c\bigr),\\
\text{纠偏复位 }\vec w_{\mathrm{fg}}\to\vec w_{\mathrm{sh}}
&\iff E_{\mathrm{sh}}>\eta_{\mathrm{reset}}E_{\mathrm{fg}}.
\end{aligned}\tag{6-8}$$

把式(6-8)放到三种真实场景里检验，立刻能体会它的高明之处（数值复算见练习 [E06-30](#e06-30) 第 3 问）：

- **路径突变（水杯挪动，远端单讲）**：主滤波器残差暴涨（$E_{\mathrm{fg}}=1.28$），后台大步长阴影几拍就追上新路径（$E_{\mathrm{sh}}=0.08$），且单讲相干高（$c_{xd}=0.95\ge 0.8$）→ 触发 **Copy**，主滤波器瞬间完成安全换脑；
- **突发双讲（阴影被踢飞）**：后台阴影受激进大步长影响被近端语音一拍踢飞（$E_{\mathrm{sh}}=2.50>2.0\,E_{\mathrm{fg}}$），而前台主滤波器纹丝不动保住干净通话 → 裁判拒绝拷贝并触发 **Reset**，把稳健主系数拷回阴影复位（WebRTC AEC3 在连续 $5$ 块阴影劣于主滤波时即执行复位）；
- **双讲巧合低残差（防误拷）**：哪怕某几帧双讲恰好令 $E_{\mathrm{sh}}<0.25\,E_{\mathrm{fg}}$，但因相干度跌破门限（$c_{xd}=0.30<0.8$），条件二直接一票否决拷贝，**保持双路不动**，彻底杜绝带毒权重混入主通道！

<a name="sec-6-4-1"></a>

#### 6.4.1 自动双讲检测的四状态实验与尾声陷阱

本书配套的[双讲状态检测核](../codes/chapters/ch06/core/double_talk.py)将对齐参考 $x[n]$ 与观测 $d[n]$ 切成 $10\ \mathrm{ms}$（$B=160$ 点）短帧，先用去均值均方根判别两路是否活跃，双活跃时计算零滞后绝对互相关：

$$c_{xd}=\frac{\left|\sum_{b=0}^{B-1}\tilde x_b\tilde d_b\right|}{\sqrt{\sum_{b=0}^{B-1}\tilde x_b^2\sum_{b=0}^{B-1}\tilde d_b^2}}.\tag{6-9}$$

由此形成五分支四状态表：双静判静音、仅麦响判近端单讲、仅参响判远端单讲、双响且 $c_{xd}$ 达标判远端单讲、双响且 $c_{xd}$ 跌破门限判双讲。在零延迟占优路径 $h=[0.6,0.25]$ 上运行[双讲检测演示脚本](../codes/chapters/ch06/aec_dtd_demo.py)，五阶段共 100 帧全部命中对角线，开启帧冻结后双讲段回声残余 RMS 从 $0.1492$ 降至 $0.0812$。

同时须记住两道反例警示：第一，仅将路径改为延迟占优 $h=[0.1,0.75]$，零滞后标量 $c_{xd}$ 会暴跌至约 $0.11$，把纯远端回声全误判成双讲——印证工业检测必须跨抽头或多频带联动；第二，**停播纯回声尾声陷阱**——远端刚停播时当前帧参考归零，但房间里还飘着 $100\ \mathrm{ms}$ 历史反射回声，短窗检测器会连报 $10$ 帧“近端单讲”，此时切忌清空 FIR 历史缓存或关停线性减法（见练习 [E06-27](#e06-27)）。

<a name="sec-6-5"></a>

### 6.5 残余回声抑制（RES/CNG）与学习型混合 AEC

线性减法受限于扬声器非线性谐波、超长晚期混响与路径突变暂态，难以单独把回声压到人耳不可闻。因此工业全双工 AEC 普遍在线性减法器之后串联**残余回声抑制（RES / NLP）**与**舒适噪声生成（CNG）**，或直接换上**轻量神经混合后滤波**。

![图205 混合回声消除全景：线性 PBFDAF + 波束 + 神经 RES + 舒适噪声 CNG](../figures/fig205_aec_hybrid_cascade_res.png)

看图205一眼读懂四级现代工业流水线：图205(a)展示 **01 多路线性 PBFDAF（去 20～30 dB 线性回声并完整保留多麦相位）→ 02 多麦波束形成 → 03 神经 RES（清除非线性失真与长尾）→ 04 舒适噪声 CNG** 的黄金级联；图205(b)能量剖面清晰揭示了为何不能少了最后一步——仅有 RES 时，静音隙会被硬压成 $-80\ \mathrm{dBFS}$ 的“静音黑洞”，听起来像真空抽吸；加入 CNG 后平滑填回 $-55\ \mathrm{dBFS}$ 匹配底噪，整段通话自然平顺。

<a name="sec-6-5-1"></a>

#### 6.5.1 频域残余回声抑制（RES）与舒适噪声（CNG）

在 STFT 或频域分块时频格 $[k,\ell]$ 中，线性残差谱由近端语音、残余回声与底噪构成：$E[k,\ell]=S[k,\ell]+E_{\mathrm{res}}[k,\ell]+V[k,\ell]$。记非负功率谱密度（PSD）为 $\hat\Phi$，短时不相关假设下有 $\hat\Phi_{ee}[k,\ell]=\hat\Phi_{ss}[k,\ell]+\hat\Phi_{e_{\mathrm{res}}}[k,\ell]+\hat\Phi_{vv}[k,\ell]$。

残余回声谱 $\hat\Phi_{e_{\mathrm{res}}}[k,\ell]$ 可由副本与残差的相干度 $\gamma_{\hat ye}^2[k,\ell]\hat\Phi_{ee}[k,\ell]$，或线性功率比 $|\hat Y[k,\ell]|^2/\widehat{\mathrm{ERLE}}_{\mathrm{lin}}[k,\ell]$（注意分母必须用线性功率比 $10^{\mathrm{dB}/10}\ge 1$ 而非分贝数本身！）叠加晚期指数混响尾与饱和裕量估得。

采用带过减因子 $\alpha\ge 1$ 与最小增益地板 $G_{\min}\in(0,1)$ 的频域维纳增益 $G_{\mathrm{RES}}[k,\ell]$，并在深度抑制处通过零均值、单位功率、共轭对称随机相位谱 $U[k,\ell]$ 注入舒适噪声：

$$\begin{aligned}
G_{\mathrm{RES}}[k,\ell]
&=\max\!\left(G_{\min},\;
  1-\alpha\frac{\hat\Phi_{e_{\mathrm{res}}}[k,\ell]}{\hat\Phi_{ee}[k,\ell]}\right),\\
\hat S_{\mathrm{out}}[k,\ell]
&=G_{\mathrm{RES}}[k,\ell]\,E[k,\ell]
  +\sqrt{\max\!\bigl(0,\,1-G_{\mathrm{RES}}^2[k,\ell]\bigr)\,\hat\Phi_{vv}[k,\ell]}\,U[k,\ell].
\end{aligned}\tag{6-10}$$

读透式(6-10)的两条核心物理直觉：

- **维纳收缩与地板护栏**：当 $\hat\Phi_{vv}=0,\ \alpha=1$ 且未触地板时，式(6-10)精确化为先验信回比维纳增益 $\xi_{\mathrm{RES}}/(1+\xi_{\mathrm{RES}})$（若分子同时减去 $\hat\Phi_{vv}$ 则转为联合回声+降噪维纳增益，见练习 [E06-32](#e06-32)）。增大 $\alpha$（如 $1.2$～$2.0$）加强回声压制，设地板 $G_{\min}$（如 $0.1$ 即 $-20\ \mathrm{dB}$）防音乐噪声；
- **CNG 为何必须是 $\sqrt{1-G^2}$ 而非 $1-G$**：互不相关的噪声叠加的是**功率（幅度平方）**而非幅度！代入勾股数 $G=0.6$ 即可心算：原底噪残留功率 $0.6^2=0.36$，缺口功率 $1-0.36=0.64$，对应幅度系数恰为 $\sqrt{0.64}=0.8$（$0.6^2+0.8^2=1$）；若误用 $1-0.6=0.4$，总功率会塌陷近 $3\ \mathrm{dB}$ 造成背景呼吸感（对照开篇 G05 听诊室第 5、6 段实听体验）。

**单频点快速手算**：取 $\alpha=1.2,\ G_{\min}=0.1,\ \hat\Phi_{ee}=1.0$，暂略底噪。残余回声主导格（$\hat\Phi_{e_{\mathrm{res}}}=0.8$）算出 $1-1.2\times 0.8=0.04<0.1$，由地板钳位输出 $G_{\mathrm{RES}}=0.10$（$-20\ \mathrm{dB}$），CNG 以 $\sqrt{1-0.1^2}\approx 0.995$ 补平底噪；近端主导格（$\hat\Phi_{e_{\mathrm{res}}}=0.1$）算出 $G_{\mathrm{RES}}=0.88$（$-1.1\ \mathrm{dB}$），近端语音几乎无损直通。

调参时建议先旁路 RES 把线性底座调到最优，再在“回声泄漏—双讲保真—底噪连续”之间逐步微调 $\alpha$ 与 $G_{\min}$。

<a name="sec-6-5-2"></a>

#### 6.5.2 学习型混合 AEC 与神经卡尔曼

为什么工业界普遍偏爱**“线性 AEC + 轻量神经 RES”混合架构**，而不是一上来就拿黑盒神经网络直接吞掉麦克风和参考？用一道 $-20\ \mathrm{dB}$ 信回比（SER）算术题即可立判高下：

在该双讲频格里，回声功率是近端人声的 $100$ 倍。只要前置线性 AEC 相位对齐、哪怕仍有 $10\%$ 幅度欠估计（$\hat Y=0.9Y$），波形相减后残余回声骤降为 $0.1Y$（能量降 $99\%$），瞬间把局部 SER 从 $-20\ \mathrm{dB}$ 救回 $0\ \mathrm{dB}$，后端神经 RES 只需做轻松收尾！反之，若无线性减法而只乘实数谱增益 $g\in[0,1]$，近端 $gS$ 与强回声 $gY$ 会同比例衰减，局部 SER 纹丝不动——压回声 $40\ \mathrm{dB}$ 就等于把近端语音也砍掉 $40\ \mathrm{dB}$。

![图19 AEC 系统处理流程](../figures/fig19_aec_pipeline.png)

对照图19区分两阶段工程边界：图19(a)为延迟对齐 + 线性自适应 + 双讲控制的透明线性底座；图19(b)在线性残差 $e[n]$ 之后串接学习型残余抑制模块（或解析 RES + CNG），产线验收必须同时在“线性残差 $e[n]$”与“最终增强输出”两个节点挂表。

纵观微软 AEC Challenge 与近年工业演进，学界与产业界已形成清晰共识：**单靠 ERLE 无法刻画双讲自然度与下游 ASR 可用性**。自 2021 年至 2026 年，神经与混合 AEC 沿着三条主线持续演进：一是保留物理线性滤波结构、用极小网络取代手推步长或卡尔曼增益的**混合物理-神经路线**（NKF、Meta-AF、PercepNet、EchoFree、VS-TF NLMS）；二是把延迟对齐与非线性消除融进单网的**端到端自对齐路线**（DTLN-aec、Align-CRUSE、DeepVQE、Align-ULCNet、Mamba-Masking）；三是面向全双工原生语音大模型的**低延迟打断（Barge-in）与观测加回（OA）保真路线**。更宽泛的跨年赛历追踪仍同步索引于 Layer 4 [《麦克风阵列活体生态年鉴》§1.3](../ecosystem/frontiers.md#sec-aec-frontiers)。

| 路线 | 代表范式 | 内部可查量 | 工程风险与典型场景 |
|---|---|---|---|
| **混合物理-神经** | PBFDAF/卡尔曼 + 神经增益或轻量 RES（NKF / PercepNet / EchoFree / VS-TF NLMS） | 抽头、延迟、线性 ERLE 全透明 | 后滤波过猛伤字头；会议、音箱与低功耗端侧首选 |
| **端到端自对齐** | 双编码器 + 交叉注意力对齐 + 复掩码/CCM（DTLN-aec / DeepVQE / Align-ULCNet） | 软对齐注意力热图可见，无显式 FIR 抽头 | 超出最大滞后窗 $d_{\max}$ 时失效；PC 客户端与高非线性终端优选 |
| **全双工大模型前端** | 线性 AEC + 防自打断门控/PWF + 观测加回 OA（配合 Speech LLM） | 线性残差、门控活跃率与 OA 地板透明 | 地板过低伤神经 Codec 词元，过高漏回声引发自打断 |

##### 混合架构路线：NKF-AEC（5.3K 复数 GRU 卡尔曼）与 Meta-AF

经典频域卡尔曼滤波器（§6.6.5）的痛点在于状态协方差 $\mathbf P$、过程噪方差 $\mathbf Q$ 与双讲观测方差 $\Psi_e$ 极难在真实房间准确手估。**神经卡尔曼滤波（NKF-AEC，Yang 与 Jiang 等，[`arXiv:2207.11388`](https://arxiv.org/abs/2207.11388)）**——统一状态空间综述见 Seidel 等 [`arXiv:2501.16367`](https://arxiv.org/abs/2501.16367)——保留完整的线性频域滤波闭环，仅用一个跨全频共享的极小复数门控循环单元（KGNet）隐式追踪协方差演化并直接预测复卡尔曼增益向量 $\vec k[k,\ell]\in\mathbb C^L$：

```text
16 kHz STFT (FFT=1024, Hop=256 -> F=513, L=4 抽头)
  物理前向: E[k,l] = D[k,l] - x^T[k,l] * h_hat[k,l-1]
    │
    ▼ 拼接单频 9 维复特征: [x(4), Δh_hat(4), E(1)] -> 折入批维 [B*513, 1, 9]
  ComplexFC(9 -> 18) + PReLU
    │
    ▼ 2x ComplexGRU(hidden = L^2 + 2 = 18)  (跨频共享, 追踪协方差演化)
  ComplexFC(18 -> 18) + PReLU -> ComplexFC(18 -> 4) -> 卡尔曼增益 k[k,l]
    │
    ▼ 闭环更新: h_hat[k,l] = h_hat[k,l-1] + k[k,l] * E[k,l] -> iSTFT 输出
```

隐藏维设为 $L^2+2=18$ 并非拍脑袋凑数：对 $L$ 抽头状态空间，$L\times L$ 复误差协方差阵加上观测干扰方差与状态转移因子，理论最小充分自由度恰为 $L^2+2$。训练时用截断随时间反向传播（TBPTT）穿过权重递推步，令残差 $E[k,\ell]$ 逼近干净近端复谱 $S[k,\ell]$。

在部署账本上，NKF-AEC 堪称轻量标杆：算法延迟 **`64 ms`**（$1024$ 点窗 / $256$ 点移），全模型仅 **`5.3K` 实数参数**（FP32 权重 `20.7 KiB`，INT8 约 `5.3 KB`），单核 CPU 实测 **`RTF = 0.09`**；显式状态缓存仅含 `h_hat: [513, 4]`（`16.0 KiB`）、`x_buf: [513, 4]`（`16.0 KiB`）与 2 层复 GRU 隐状态 `gru_h: [2, 513, 18]`（`144.3 KiB`），总计 **`176.3 KiB`** 可直接塞进 DSP 片上 SRAM。在 [`arXiv:2207.11388`](https://arxiv.org/abs/2207.11388) 与[官方仓库及演示页](https://fjiang9.github.io/NKF-AEC/)（代码见 [`fjiang9/NKF-AEC`](https://github.com/fjiang9/NKF-AEC)）的真实带移动双讲盲测中，NKF 以不到 `1%` 的参数量在路径突变与双讲场景全面快于传统 TFDKF（传统基线 FST ERLE `24.50 dB`、路径突变 FST-EPC `18.62 dB`）；对照开篇主听诊台 **G05-4 与 G05-5**，同一段真实移动双讲原录经 NKF-AEC 输出后 SRMR 清晰度从 `19.85 dB` 保持并提升至 `19.89 dB`。

另一条异曲同工的路线是 **Meta-AF（Casebeer 等，[`arXiv:2204.11942`](https://arxiv.org/abs/2204.11942)，官方代码 [`adobe-research/MetaAF`](https://github.com/adobe-research/MetaAF)）**：它在底层严格保留 PBFDAF 重叠保留线性卷积（零语音伪影），将归一化物理瞬时梯度 $\nabla[k,\ell]=-X^*[k,\ell]E[k,\ell]$ 与特征喂给跨频共享的轻量 `fGRU` 元优化器预测权重增量 $\Delta W_p[k,\ell]$，经重叠保留约束投影提交新权重。凭借 TBPTT 展开，Meta-AF 既支持有监督 AEC 训练也支持无干净标签自监督学习，统一覆盖 AEC、系统辨识、去混响与波束形成五类阵列任务。**共同失效边界**：NKF 与 Meta-AF 均属线性权重更新器，受限抽头窗长与线性假设，面对强功放削顶非线性谐波仍须串联轻量后置 RES。

![图273：NKF-AEC 神经卡尔曼滤波与 Meta-AF 元学习步长架构对照](../figures/fig273_nkf_aec_and_metaaf_arch.png)

图273基于 Yang 等 2022（`arXiv:2207.11388`）与 Casebeer 等 2023（`arXiv:2204.11942`）独立重绘，对比两类物理-神经混合滤波器。上图展示 NKF-AEC 用跨频共享的 `5.3K` 复数 GRU 预测卡尔曼增益，下图展示 Meta-AF 用 `fGRU` 元优化器经重叠保留投影更新 PBFDAF 权重。

##### 经典工业神经基线：PercepNet-AEC、DTLN-aec 与 DeepVQE / DeepVQE-S

若想一并清除功放削顶、机壳共振与超长混响尾，则需神经后滤波或端到端复谱建模。三套里程碑架构奠定了工业设计蓝本：

1. **PercepNet-AEC（Valin 等，[`arXiv:2102.05245`](https://arxiv.org/abs/2102.05245)，ICASSP 2021 AEC 冠军）**：采用“低复杂度线性频域 AEC + 感知 ERB 临界带因果 Conv/GRU 后滤 + 基音梳状滤波”架构。它把 $10\ \mathrm{ms}$ 帧移（总延迟 $\le 40\ \mathrm{ms}$）的 $e,d,x$ 能量包络压入人耳 ERB 临界带，以一阶加二阶感知增益损失 $\mathcal L_g=\sum_b\mathcal D(g_b,\hat g_b)+\lambda_4\sum_b[\mathcal D(g_b,\hat g_b)]^2$ 训练，既彻底消灭逐频点音乐噪声，又利用基音梳状滤波清扫人声谐波谷底残余，单核 x86 CPU 实测仅占 **`~5.2%`**（`4%`～`5.5%`）；
2. **DTLN-aec（Westhausen & Meyer，[`arXiv:2010.14337`](https://arxiv.org/abs/2010.14337)）**：开源实现见 MIT 许可的 [`breizhn/DTLN-aec`](https://github.com/breizhn/DTLN-aec)，是端到端纯神经开山基线。Stage 1 在 $16\ \mathrm{kHz}$ STFT 幅度域（$512$ 点窗 / $128$ 点移，延迟 **`32 ms`**）拼接 `|D|` 与 `|X|` 经 2 层因果 LSTM 预测幅度掩码；Stage 2 将时域恢复帧与参考帧经 `Conv1D(512→256)` 编码再过 2 层因果 LSTM 隐式修复相位与非线性。提供 `1.8M / 3.9M / 10.4M`（隐维 $U=128/256/512$）三档 TFLite 权重，512 版在 Intel i5-6600K 实测 **`0.97 ms/帧`（`RTF ≈ 0.12`**，4 层 LSTM 缓存约 `16 KiB`）。其硬伤在于缺乏显式延迟对齐模块，声卡大延迟或延迟跳变时易漏回声；
3. **Align-CRUSE（[`arXiv:2208.11308`](https://arxiv.org/abs/2208.11308)，[官方演示](https://ristea.github.io/aec-align-cruse/)）与 DeepVQE / DeepVQE-S（Indenbom 等，[`arXiv:2306.03177`](https://arxiv.org/abs/2306.03177)，Interspeech 2023）**：为根治外部互相关延迟估计在低 SER 与多径下的崩溃，微软在双编码器 U-Net 中嵌入交叉注意力软对齐模块 **`AlignBlock`**，并用 **`3×3` 因果复数卷积掩码（CCM）**把 AEC、降噪（NS）与去混响（DR）统一进同一张网络：

```text
近端麦 d[n] -> STFT [B,2,257,T] -> Enc1..2 [B,128,F2,T] ─┐
远端参 x[n] -> STFT [B,2,257,T] -> FarEnc  [B,128,F2,T] ─┼─► AlignBlock
                                                         │ (滞后 0..d_max)
  score(t,d) = <Q(t), K(t-d)> / sqrt(d_k) -> softmax_d -> 加权对齐特征
    │
    ▼ 拼接 [X_mic_enc2, X_far_aligned] -> Enc3..5 -> 因果GRU -> 5层Decoder
  输出 3x3 因果复数卷积掩码 CCM: M_ccm(f,t,df,dt), df in [-1,1], dt in [0,2]
    │
    ▼ S_hat[k,l] = Σ_{df,dt} M_ccm * X_mic[k+df, l-dt] -> iSTFT -> 联合输出
```

DeepVQE 训练采用功率压缩复谱损失（压缩指数 $c=0.3$）叠加回声加权惩罚，算法延迟锁定 **`20 ms`**（$10\ \mathrm{ms}$ 帧移），显式状态缓存包含远端注意力键值环形队列 `far_kv_buf: [1, C', F2, d_max]`（支持高达 **`1.0 s`** 未知延迟与跳变）、因果 GRU 隐状态与过去 2 帧复谱缓冲。在 Intel i7-11370H 上，完整版（`~7.5M`）单帧耗时 `3.66 ms`，而面向 **Microsoft Teams** 亿级日活部署的裁剪版 **DeepVQE-S** 仅 **`0.59M` 参数**、单帧仅 **`0.14 ms`（`RTF ≈ 0.014`）**，并在 ICASSP 2023 AEC Challenge 盲测斩获 **`0.821`** 综合分。当真实环路延迟超过 $d_{\max}$ 时仍需外围缓冲护航。

![图274：DeepVQE 跨帧对齐块 AlignBlock 与复数卷积掩码 CCM 架构](../figures/fig274_deepvqe_alignblock_ccm_arch.png)

图274基于 Indenbom 等 2023（`arXiv:2306.03177`）独立重绘，拆解 DeepVQE 在 `20 ms` 因果预算下的端到端流式架构。图(a)–(c)依次给出双编码器缓存、覆盖 `1.0 s` 未知滞后的交叉注意力对齐块 `AlignBlock`，以及融合回声尾与早混响的 `3×3` 因果 CCM 方程与算力账本。

##### 端到端自对齐与轻量化突破：Align-ULCNet、EchoFree 与约束递归 VS-TF NLMS（2024–2026）

2024 至 2026 年的神经 AEC 聚焦于“把 1 s 软对齐、强非线性与端到端联训压缩进嵌入式亚兆级算力”：

1. **Align-ULCNet（Shetu、Habets 等，[`arXiv:2410.13620`](https://arxiv.org/abs/2410.13620)，[官方演示页](https://fhgainr.github.io/alignulcnet-aenr/)）**：在经典线性/卡尔曼前端之后接入双支路超轻量编码器，引入**通道采样特征重排（C-SamFR）**抵御窄带/带限电话频谱突变，并在潜空间部署跨滞后窗交叉注意力时间对齐（**TA**），即便前置线性滤波因延迟跳变失锁也能无缝兜底：

```text
近端麦 d[n] + 远端参 x[n] -> [线性/卡尔曼前端] -> 线性残差 e[n]
  │  低延迟 STFT (<=20 ms 预算) + 幂律幅值压缩 (c=0.3)
  ├── 近端+残差 [B,4,F,T] -> C-SamFR + 因果可分离卷积 -> Z_near [B,C,F',T]
  └── 远端参考  [B,2,F,T] -> 轻量因果卷积编码         -> Z_far  [B,C,F',T]
        │
        ▼ 潜空间时间对齐 TA (Cross-Attention over d in [0, d_max-1])
  拼接 [Z_near, Z_far_aligned] -> ULCNet 分频-时域因果 GRU -> 解码器
        │
        ▼ 预测复数比值掩码 CRM -> 逆幂律压缩 + iSTFT -> 纯净近端 s_hat[n]
```

训练采用幂律幅值压缩复谱与幅值联合损失（典型 $c=0.3$）：

$$\mathcal{L}_{\mathrm{comp}}=(1-\alpha)\,\bigl\||S|^c-|\hat S|^c\bigr\|_2^2+\alpha\,\bigl\||S|^c e^{\mathrm{j}\theta_S}-|\hat S|^c e^{\mathrm{j}\theta_{\hat S}}\bigr\|_2^2.$$

整套网络仅 **`0.69M` 参数 / `100 MMACs/s`**，严格满足 $\le 20\ \mathrm{ms}$ 实时预算，混合版实测扩展 **EMOS Echo `≈ 4.60`**、**EMOS Noise `≈ 4.77`**。结合[Align-ULCNet 官方演示页](https://fhgainr.github.io/alignulcnet-aenr/)中 `39.0 s` 真实 AEC-Challenge 困难双讲大延迟/非线性实测样例（`3b096944-fb83-4580-9eda-c903895c3c81_doubletalk`）：前置线性 AEC 残差 `err`（RMS `0.01507`）仍遗留明显未对齐远端串声；未带潜空间对齐的 `ULCNet-AENR` 仅压至低频局部残余，而启用潜空间交叉注意力对齐的 **Align-ULCNet** 在不破坏近端语音包络的前提下显著消除了未同步远端非线性回声。

![图299：Align-ULCNet 轻量化延迟对齐与联合降噪回声消除官方原图](../figures/fig299_paper_align_ulcnet.png)

图299直接援引官方原图（Shetu et al., `arXiv:2410.13620`, Fig. 1, CC BY 4.0），呈现 Align-ULCNet 的两阶段低复杂度设计。第一阶段经双路 C-SamFR 特征提取与潜空间时间对齐吸收滞后跳变，第二阶段结合原始复谱精细恢复近端语音。

2. **EchoFree（X. Li 等，[`arXiv:2508.06271`](https://arxiv.org/abs/2508.06271)）**：承接 PercepNet 的感知频带压缩思路，将线性自适应前端的输出映射至 **Bark 感知频带**，仅用一套 **`278K` 参数 / `30 MMACs/s`** 的极简因果 Bark-band U-Net 做残余抑制，并通过**两阶段自监督语音表征（SSL）蒸馏**借冻结大模型教师保住人声自然度，推理期零教师开销，在 AEC Challenge 盲测上以不到一半参数量逼近 DeepVQE-S；
3. **VS-TF NLMS 约束递归混合框架（H. Zhang、M. Yu、D. Yu 等，[`arXiv:2610.09655`](https://arxiv.org/abs/2610.09655)，IWAENC 2026）**：用同一个仅 **`~253K` 参数**的多输出轻量因果网络，同步预测时频 NLMS 的变步长 $\mu[k,\ell]$、变状态转移因子 $\alpha[k,\ell]$ 以及后置残余抑制掩码 $M_{\mathrm{res}}[k,\ell]$：

$$W_l[k,\ell]=\alpha[k,\ell]W_l[k,\ell-1]+\mu[k,\ell]\frac{X[k,\ell-l]\,E^*[k,\ell]}{\|\vec X[k,\ell]\|_2^2+\varepsilon_{\mathrm{nlms}}},\qquad \hat S[k,\ell]=M_{\mathrm{res}}[k,\ell]\,E[k,\ell].$$

以往端到端递归联训自适应滤波器与神经后滤极易因梯度走捷径把滤波权重带偏；该框架在主增强损失 $\mathcal L_{\mathrm{enh}}(\hat S,S)$ 上叠加**显式线性输出上界约束**：

$$\mathcal{L}_{\mathrm{total}}=\mathcal{L}_{\mathrm{enh}}(\hat S,S)+\lambda_{\mathrm{con}}\max\!\Bigl(0,\;\mathcal{L}_{\mathrm{lin}}(E,S_{\mathrm{lin}})-\tau_{\mathrm{ub}}\Bigr),$$

强迫线性支路守住物理收敛轨迹。同期的 **Mamba-Masking（Mishaly 等，[`arXiv:2502.01185`](https://arxiv.org/abs/2502.01185)）**则引入 $O(T)$ 线性复杂度的因果选择性状态空间块（Causal Mamba SSM）替代循环层捕获长时参考—观测相位演变。

![图275：EchoFree 超轻量 Bark 频带 AEC 与时频变步长 VS-TF NLMS 架构](../figures/fig275_echofree_and_vstfnlms_arch.png)

图275基于 Li 等 2025（`arXiv:2508.06271`）与 Zhang 等 2026（`arXiv:2610.09655`）独立重绘，对照两类超轻量混合架构。上图展示 EchoFree 借 Bark 频带 U-Net 与仅训练期启用的 SSL 蒸馏压缩至 `278K` 参数，下图展示 VS-TF NLMS 用单网同控步长、遗忘因子与残余掩码并以上界损失防发散。

##### 全双工原生语音大模型（Speech LLM）毫秒级打断与 G15 实测听诊

当免提通话的另一端换成原生全双工语音大模型——例如双轨并行的 **Moshi（[`arXiv:2410.00037`](https://arxiv.org/abs/2410.00037)）**或冻结文本底座的 **Freeze-Omni（[`arXiv:2411.00774`](https://arxiv.org/abs/2411.00774)，ICML 2025）**，并在 **Full-Duplex-Bench（Lin 等，[`arXiv:2503.04721`](https://arxiv.org/abs/2503.04721)，ASRU 2025）**下评测毫秒级插话打断（Barge-in）时，前端 AEC 面临两道前所未有的夹击：

- **夹击一：自打断死循环（Self-Interruption Loop）**：外放场景下，只要前端漏出哪怕 $-20\ \mathrm{dB}$、持续 $100\ \mathrm{ms}$ 的 AI 自身播音，下游流式 VAD 或大模型监听轨就会误判“人类开口插话”，触发立即闭嘴或自言自语死循环。针对此痛点，**移动端小足迹全双工 AEC + PWF（Jiang & Tian，[`arXiv:2508.07561`](https://arxiv.org/abs/2508.07561)，ICASSP 2025）**用渐进监督骨干配合保真约束维纳后滤 $G_{\mathrm{PWF}}[k,\ell]=\max\!\bigl(\hat\psi_s/(\hat\psi_s+\beta\hat\psi_{\mathrm{echo}}+\varepsilon_{\mathrm{reg}}),\,G_{\min}\bigr)$，将误打断率（False Alarm）压低的同时兼顾 ASR 词准确率；
- **夹击二：过激硬门控毁伤神经音频 Codec 词元**：神经语音编解码器（如 Mimi）对词首清辅音、气声与笑声等副语言线索极其敏感。若后置 RES 把增益地板拉低至 `0.02`（$-34\ \mathrm{dB}$）做硬切门控，听感上虽“回声全无”，却把人类打断时的字头辅音连根斩断，令大模型识别失准或漏检打断。工程解方是在线性减法与门控之后引入**观测加回（Observation Addition，OA）保真地板 $\gamma_{\mathrm{oa}}$**：

$$\hat S_{\mathrm{oa}}[k,\ell]=\max\!\bigl(G_{\mathrm{gate}}[k,\ell],\,\gamma_{\mathrm{oa}}\bigr)\,E[k,\ell],$$

或者在全神经输出端按 $\hat S_{\mathrm{oa}}=(1-\gamma_{\mathrm{oa}})\hat S_{\mathrm{enh}}+\gamma_{\mathrm{oa}}E$ 温和混回少量线性残差，为神经 Codec 保留完整的包络与副语言底色。

下面直接试听**全双工高重叠打断真机听诊台（G15，3 WAV + 3 WebP，零 Oracle）**。本组源自真实 AEC-Challenge 高重叠双讲录音，同组共增益导出，完整参数见[听诊室 v3 元数据清单](../assets/real_audio_clinic_v3/MANIFEST.json)，可亲耳对比 OA 地板 `0.16` 与过激硬门控 `0.02` 的差距：

| G15 真机全双工打断音轨 | 波形与语谱图 | 实测参数与听诊结论 |
|---|---|---|
| [G15-1 无 AEC 原始麦裸流](../assets/real_audio_clinic_v3/audio/g15_fullduplex_raw_mic.wav) | [语谱图](../assets/real_audio_clinic_v3/plots/g15_fullduplex_raw_mic.webp) | 6.0 s 真机高重叠双讲原录（RMS `-19.76 dBFS`），远端播报直接触发下游 VAD 自打断 |
| [G15-2 盲 AEC + 谱平度门控 + OA 保真](../assets/real_audio_clinic_v3/audio/g15_aec_plus_oa_bargein_gate.wav) | [语谱图](../assets/real_audio_clinic_v3/plots/g15_aec_plus_oa_bargein_gate.webp) | 盲 160 ms AEC + 能量/谱平坦度门控 + **OA 地板 `0.16`**（10 帧挂起），近端活跃保留 **`56.3%`**，字头自然 |
| [G15-3 过激硬门控反例（切伤词首）](../assets/real_audio_clinic_v3/audio/g15_over_aggressive_gate_hurt.wav) | [语谱图](../assets/real_audio_clinic_v3/plots/g15_over_aggressive_gate_hurt.webp) | 过激门限 + **极低地板 `0.02`**（2 帧挂起），活跃保留骤降至 **`37.4%`**，吞掉插话词首与呼吸线索 |

##### 神经 AEC 训练数据仿真链与 2021–2026 旗舰选型总表

要让神经或混合 AEC 在千万台异构消费设备上不翻车，训练数据仿真必须严丝合缝地覆写全部物理退化：首先按比例混配 **Microsoft AEC-Challenge 真实设备录音**与大规模合成集（干声近/远端语音 + 随机房间 RIR $T_{60}\in[0.1,1.0]\ \mathrm{s}$）；其次在远端参考侧串入**随机非线性失真链**（数字硬削顶、$\tanh$ / Sigmoid 软饱和、多项式奇偶次谐波与随机高通模拟微型扬声器低频滚降）；再次注入 **$0$～$1000\ \mathrm{ms}$ 随机块延迟、句中延迟跳变与微弱采样率偏移**；最后用**功率压缩复谱损失（$c=0.3$）+ 回声泄漏加权惩罚**（或混合模型的上界约束递归损失）联合优化，并在远端单讲、近端单讲、多 SER 双讲与带移动场景上按 AECMOS + ASR WER 联合挑优。

![图234：混合神经 AEC 训练数据物理仿真、多目标复合损失与因果流式推理流程](../figures/fig234_neural_aec_train_infer_flow.png)

图234串联了神经与自对齐 AEC 的离线物理仿真链与在线因果推理流。上路覆盖扬声器削波非线性、动态 RIR、随机缓冲偏移与多目标复合损失，下路并列对比保相位的混合神经卡尔曼路线与免外部时延估计的自对齐路线。

下表汇总本章经典工业标杆与 2021–2026 神经/混合旗舰模型的实测规格与工程选型坐标：

| 方案 / 模型 | 架构范式 | 因果算法延迟 | 参数量与实测算力 / 缓存 | 代表成绩（公开口径） | 首选部署场景 |
|---|---|---:|---|---|---|
| **WebRTC AEC3** | 匹配延迟 + 双 PBFDAF + RES/CNG | $4$～$10\ \mathrm{ms}$ | 纯 DSP，单核 CPU `< 2%` | 全球实时通信与浏览器工业基准 | 桌面/移动端通用通话与全双工底座 |
| **SpeexDSP AUMDF** | 交替投影 MDF + Valin 变步长 | $8$～$16\ \mathrm{ms}$ | 极低 RAM/CPU，纯定点可用 | 低 ERL 免提免硬冻结稳态运行 | 极低成本 MCU / 嵌入式终端 |
| **DTLN-aec** (`2010.14337`) | STFT + Conv1D 双级因果 LSTM | $32\ \mathrm{ms}$ | `1.8M–10.4M`；512 版 `0.97 ms/帧` (`RTF 0.12`) | TFLite 开箱即用纯神经基线 | 已知固定低延迟的轻终端原型 |
| **PercepNet-AEC** (`2102.05245`) | 线性 AEC + ERB Conv/GRU + 梳滤 | $\le 40\ \mathrm{ms}$ | 单核 x86 CPU `~5.2%` | **ICASSP 2021 AEC Challenge 冠军** | 中低算力 CPU 高自然度会议 |
| **NKF-AEC** (`2207.11388`) | 线性频域 + `5.3K` 复数 GRU 增益 | $64\ \mathrm{ms}$ | **`5.3K`** (`20.7 KiB`)；CPU `RTF 0.09`；缓存 `176.3 KiB` | 突变与双讲重收敛大幅领先 TFDKF | DSP/SRAM 极紧缺的强时变路径（需配 RES） |
| **DeepVQE-S** (`2306.03177`) | 双编码 + 1 s `AlignBlock` + 3×3 CCM | $20\ \mathrm{ms}$ | **`0.59M`**；i7 单帧 **`0.14 ms`** (`RTF 0.014`) | ICASSP 2023 盲测 **`0.821`**；Teams 部署 | 高非线性大延迟抖动 PC/手机客户端 |
| **Align-ULCNet** (`2410.13620`) | 线性前端 + C-SamFR + 潜空间 TA | $\le 20\ \mathrm{ms}$ | **`0.69M` / `100 MMACs/s`** | **EMOS Echo `4.60` / Noise `4.77`** | 嵌入式端侧与窄带带限鲁棒通信 |
| **EchoFree** (`2508.06271`) | 线性前端 + Bark U-Net + SSL 蒸馏 | $\le 20\ \mathrm{ms}$ | **`278K` / `30 MMACs/s`** | 以半数参数逼近 DeepVQE-S AECMOS | 超低功耗 IoT / 端侧 CPU 混合 AEC |
| **VS-TF NLMS** (`2610.09655`) | 多输出轻量网控 NLMS + 约束递归 | $\le 20\ \mathrm{ms}$ | **`~253K`** 参数；权重队列仅数十 KiB | IWAENC 2026，优于无约束联训基线 | 极小足迹端到端可微物理-神经闭环 |
| **AEC3 + PWF/OA** (`2508.07561`) | 线性 AEC + 保真维纳/OA 门控 | $\le 20\ \mathrm{ms}$ | 轻量级后滤（PWF 缓存 `< 3 KiB`） | G15 实测 OA 0.16 保留 `56.3%` 防自打断 | 全双工 Speech LLM 毫秒级打断前端 |

<a name="sec-6-5-3"></a>

#### 6.5.3 个性化 AEC（pAEC）与合规边界

在开放办公区或客厅，**个性化回声消除（pAEC）**进一步结合已注册主讲人的声纹嵌入 $\vec e_{\mathrm{enroll}}$，在消除扬声器回声的同时压制房间内非目标旁人干扰（与[§8.6](08_speech-separation.md#sec-8-6)及[§15.1～§15.2](15_target-extraction-diarization.md#sec-15-1)的目标说话人提取同源）。当前帧局部嵌入 $\vec e_t$ 与注册嵌入的匹配度用归一化余弦相似度度量：

$$c=\frac{\vec e_t^\top\vec e_{\mathrm{enroll}}}{\|\vec e_t\|_2\,\|\vec e_{\mathrm{enroll}}\|_2}.\tag{6-11}$$

在现代实时架构中，**Joint PSE-AEC（E3Net，Eskimez、Yoshioka 等，[`arXiv:2211.02773`](https://arxiv.org/abs/2211.02773)，ICASSP 2023）**用单模型将声纹调制与回声消除端到端联合，消除了“先 AEC 再 PSE”两级串联造成的双倍帧延迟与误差累积：

```text
近端麦 (20ms/320点, 移10ms) -> F_mic 滤波组 (2048维) ──┐
远端参 (同配置)             -> F_far 编码器 (256维)  ──┼─► 4x 因果 LSTM
目标注册音 (15~25s, 离线)   -> 冻结声纹 (128->768维) ──┘   (FiLM 条件调制)
                                                               │
      仅保留目标注册人声 (同步剥离回声 + 环境噪 + 旁人干扰) ◄──┘
```

该单模型把算法延迟控制在 $\le 20\ \mathrm{ms}$，且离线注册声纹嵌入零在线提取开销；在 ICASSP 2023 AEC Challenge Track 2（15～25 s 注册规范，总述见 [`arXiv:2309.12553`](https://arxiv.org/abs/2309.12553)）中，**ByteAudio-18** 斩获 Track 1/2 双冠，同期 **TEA-PSE 3.0（[`arXiv:2303.07704`](https://arxiv.org/abs/2303.07704)）**亦验证了联合建模在 AECMOS、DNSMOS P.835 与 ASR 词准确率上的优势。

工程上须按高、中、低三区间设置安全回退：高置信度放行目标人，低置信度压制旁人，中间模糊区、目标人感冒变声或静音无定义区则**旁路身份抑制分支**、保留常规线性回声抵消，宁可少量放过旁人也避免误砍主讲人。声纹属敏感生物特征信息，产品化必须遵守本地知情授权、加密存储、可彻底撤回删除及多人共享防串用等隐私治理规范（完整数据治理与行业合规清单见[§10.6](10_engineering-practice.md#sec-10-6)与[生态年鉴](../ecosystem/frontiers.md#三itu-t-与行业声学评测标准-2026-版次追踪)）。

<a name="sec-6-6"></a>

### 6.6 进阶线性自适应滤波全景（六代演进与深度手册导航）

前五节已经贯通单通道 AEC 的全部工程主干。面对超长稀疏路径、强有色语音或频繁路径突变，线性自适应滤波在 NLMS 与 PBFDAF 之外演化出了五条重要分支：**子带 SAF、比例更新 IPNLMS、仿射投影 APA、递推最小二乘 RLS，以及频域分块卡尔曼 PBFDKF**。

为保持主干轻盈并避免在学习[第 9 章](09_source-tracking.md)卡尔曼滤波之前提前陷入长矩阵推导，本节用一张演进路线表与核心物理直觉帮你建立全景选型坐标系；全部无跳步矩阵证明、Woodbury 递推与 6 步 PBFDKF 完整推导统一收口于 Layer 2 深度手册 [《声学回声消除进阶》](../deep-dives/aec-advanced-filters.md#一六代线性自适应滤波演进全景)。

| 演进路线 | 痛点 | 数学动作 | 收益与双讲边界 |
|---|---|---|---|
| **NLMS → SAF** | 全带长滤波算力高 | 分带降采样独立白化 | 临界采样必生跨带混叠，须用**过采样**或 **NSAF** |
| **NLMS → IPNLMS** | 稀疏主峰均分步长慢 | 用 $\kappa\in[-1,1]$ 按幅值配步长 | 稀疏冷启动快；$\kappa=+1$ 零初值卡死 |
| **NLMS → APA** | 有色相邻帧夹角极小 | 联立 $K$ 拍局部正交投影 | 加快有色收敛，但放大底噪 $1/(1-\rho^2)$ 倍，冻结后须清窗 |
| **APA → RLS** | 短窗仍有长程相关 | 全历史逆相关阵彻底白化 | 几拍直指谷底；$O(L^2)$ 算力，怕双讲与静音膨胀 |
| **PBFDAF → PBFDKF** | 硬冻结难兼顾突变与双讲 | 路径与观测双方差控增益 | 突变自动加速、双讲自动软刹车；前置第 9 章卡尔曼 |

<a name="sec-6-6-1"></a>

#### 6.6.1 子带 AEC（SAF）：跨带混叠与过采样解法

初学者常以为完美重建滤波器组配独立对角子带滤波即可无损消回声。图32用最简两点正交 Haar 分带证伪了这一直觉：临界下采样破坏移不变性，区区一拍奇数延迟就会颠倒奇偶相位并跨越块边界，导致高带输入全零时仍从低带窜出非零高带回声。因此现代工程子带 AEC 要么采用高阻带衰减的**过采样滤波器组**压低混叠，要么采用 **NSAF** 仅借子带白化误差更新单一全带时域抽头（完整多相矩阵推导见[《声学回声消除进阶》第三节](../deep-dives/aec-advanced-filters.md#三子带自适应滤波saf跨带混叠与过采样解法)）。

![图32 两带子带模型中的交叉项](../figures/fig32_aec_subband.png)

<a name="sec-6-6-2"></a>

#### 6.6.2 IPNLMS：稀疏路径的比例步长分配

房间冲激响应往往前面稀疏集中着几个强直达与早期反射主峰，其余抽头接近零。**改善比例 NLMS（IPNLMS，Benesty & Gay, 2002）**在最小扰动准则中引入对角比例步长矩阵 $\mathbf G[n]=\operatorname{diag}(g_0[n],\ldots,g_{L-1}[n])$，用平衡因子 $\kappa\in[-1,1]$ 线性混合均匀探索与按抽头幅值分配步长：

$$\begin{aligned}
g_j[n]&=\frac{1-\kappa}{2L}+(1+\kappa)\frac{\bigl|\hat w_j[n]\bigr|}{2\|\hat{\vec w}[n]\|_1+\varepsilon_g},\\
\hat{\vec w}[n+1]&=\hat{\vec w}[n]+\mu\frac{e[n]\,\mathbf G[n]\,\vec x[n]}{\vec x^\top[n]\mathbf G[n]\vec x[n]+\varepsilon_{\mathrm{ip}}}.
\end{aligned}$$

观察两个端点即可透视全部机理：当 $\kappa=-1$ 时所有 $g_j=1/L$，精确退化为标准 NLMS；当 $\kappa=+1$ 且从全零权重 $\hat{\vec w}[0]=\vec 0$ 起步时，分子 $|\hat w_j[0]|=0$ 使全部 $g_j[0]=0$，权重在首拍就被彻底卡死在零点！因此工程稳健区间取 $\kappa\in[-0.5,0]$：以 $\kappa=-0.5$ 为例，稀疏强主峰收敛速度可快于 NLMS 约 $2\times$，同时仍保留 $25\%$ 均匀步长预算防止新反射路径漏检（单步验证见练习 [E06-08](#e06-08) 与[进阶手册第四节](../deep-dives/aec-advanced-filters.md#41-ipnlms稀疏路径的加权最小扰动解)）。

<a name="sec-6-6-3"></a>

#### 6.6.3 仿射投影（APA）：多拍正交化与噪声放大代价

**仿射投影（APA，Ozeki & Umeda, 1984）**将最近 $K$ 拍回归向量与期望观测拼成数据矩阵 $\mathbf X[n]=[\vec x[n],\vec x[n-1],\ldots,\vec x[n-K+1]]\in\mathbb R^{L\times K}$ 与向量 $\vec d[n]=[d[n],\ldots,d[n-K+1]]^\top\in\mathbb R^K$（本章统一用 $K$ 记投影阶数以区别于 §6.2 的 PBFDAF 分块数 $P$）。用更新前权重算出整窗先验误差向量 $\vec e[n]=\vec d[n]-\mathbf X^\top[n]\hat{\vec w}[n]$，极小化权重扰动 $\frac{1}{2}\|\Delta\vec w\|_2^2$ 得正则化闭式更新：

$$\hat{\vec w}[n+1]=\hat{\vec w}[n]+\mu\,\mathbf X[n]\bigl(\mathbf X^\top[n]\mathbf X[n]+\delta\,\mathbf I_K\bigr)^{-1}\vec e[n].$$

其中 $K\times K$ 矩阵逆 $(\mathbf X^\top\mathbf X+\delta\mathbf I_K)^{-1}$ 对高度自相关的有色语音起到了**局部预白化**作用，扣掉相邻帧重复方向，仅沿新息方向迈步（$K=1$ 退化为 NLMS）。如图52所示，无正则 $K=2$ 一步直达两直线交点，正则 $\delta$ 平滑折中步幅与稳健性；工程上可用快速仿射投影（FAP）把 $O(K^2 L)$ 降回 $O(L+K^2)$。

![图52 仿射投影的观测约束与正则更新](../figures/fig52_affine_projection_geometry.png)

但提高阶数 $K$ 绝非免费午餐：图53揭示了强有色语音（$\rho=0.98$）下的残酷权衡——无噪时 $K=4$ 遥遥领先，一旦叠加微弱底噪，局部白化会按 $1/(1-\rho^2)$ 倍数（约 $25\times$）把底噪反向注入抽头，导致高阶 APA 含噪留出地板反劣于 NLMS！因此工程取 $K=2$～$4$ 时必须同步压低步长或抬高正则，并在双讲冻结恢复前清空残留双讲历史的观测窗（详细证明见[进阶手册第四节](../deep-dives/aec-advanced-filters.md#42-仿射投影apa核推入降维与-ar1-噪声放大证明)与练习 [E06-21](#e06-21)～[E06-25](#e06-25)）。

![图53 同源仿射投影学习与含噪留出代价](../figures/fig53_affine_projection_learning.png)

**同源有色信号 APA 试听对照**：下列六条试听音频与图53及练习 [E06-25](#e06-25) 对应，同组共用导出增益；三路 PCM16 麦克风与总残差功率比依次约 $22.05$、$21.66$ 与 $20.63\ \mathrm{dB}$，完整参数见[独立清单](../codes/chapters/ch06/apa_audio/MANIFEST.json)：

- [同源有色参考](../codes/chapters/ch06/apa_audio/apa_reference.wav)
- [已知干净回声](../codes/chapters/ch06/apa_audio/apa_true_echo.wav)
- [含噪麦克风观测](../codes/chapters/ch06/apa_audio/apa_microphone.wav)
- [NLMS 先验残差](../codes/chapters/ch06/apa_audio/apa_nlms_residual.wav)
- [APA2 先验残差](../codes/chapters/ch06/apa_audio/apa_apa2_residual.wav)
- [APA4 先验残差](../codes/chapters/ch06/apa_audio/apa_apa4_residual.wav)

<a name="sec-6-6-4"></a>

#### 6.6.4 RLS：全历史白化、QR-RLS 平方根稳定化与四道门槛

**递推最小二乘（RLS）**把记忆窗口拉展到从起点至今的全部指数加权历史 $\sum_{i=0}^{n}\lambda^{n-i}(d[i]-\vec w^\top\vec x[i])^2$（$\lambda\in[0.99,0.9999]$，稳态有效记忆 $N_{\mathrm{eff},\infty}=(1+\lambda)/(1-\lambda)$ 拍，换算秒数见练习 [E06-09](#e06-09)）。对样本相关阵秩一递推 $\mathbf R[n]=\lambda\mathbf R[n-1]+\vec x[n]\vec x^\top[n]$ 应用 Sherman–Morrison–Woodbury 矩阵求逆引理，令 $\mathbf P[n]=\mathbf R^{-1}[n]$，导出全历史白化递推：

$$\begin{aligned}
\vec k[n]&=\frac{\mathbf P[n-1]\vec x[n]}{\lambda+\vec x^\top[n]\mathbf P[n-1]\vec x[n]},\\
\mathbf P[n]&=\frac{1}{\lambda}\bigl(\mathbf P[n-1]-\vec k[n]\vec x^\top[n]\mathbf P[n-1]\bigr),\qquad
\hat{\vec w}[n+1]=\hat{\vec w}[n]+\vec k[n]\,e[n].
\end{aligned}$$

在强有色过程（$\rho=0.95,\ L=64$）上，NLMS 需约 $1500$ 样本才达 $20\ \mathrm{dB}$ ERLE，APA（$K=4$）缩至 $420$ 样本，RLS 仅需 $180$ 样本。然而全矩阵 RLS 有四道硬门槛：双讲极度脆弱、静音期逆阵按 $\lambda^{-1}$ 指数膨胀（windup）、$O(L^2)$ 算力内存（$L=4096$ 仅逆阵占 $128\ \mathrm{MiB}$），以及**有限精度下两个大数矩阵相减 $\mathbf P-\vec k\vec x^\top\mathbf P$ 极易丢失正定性而崩溃**。工业治本方案是 **QR-RLS**——不维护 $\mathbf P$，改用 Givens 旋转维护条件数开平方的上三角 Cholesky 因子 $\mathbf R^{1/2}[n]$，在数学上永不失去正定性（完整推导见[进阶手册第五节](../deep-dives/aec-advanced-filters.md#五递推最小二乘rls全历史白化与四道硬门槛)）：

```python
import numpy as np
from scipy.linalg import solve_triangular

def qr_rls_givens_step(x_vec, d_val, R_tri, u_vec, lam=0.995):
    """QR-RLS Givens 平方根单步更新：维护上三角 R_tri (L, L)，永不失正定"""
    L, sq_lam = len(x_vec), np.sqrt(lam)
    M_aug = np.zeros((L + 1, L + 1), dtype=np.float64)
    M_aug[:L, :L], M_aug[:L, L] = sq_lam * R_tri, sq_lam * u_vec
    M_aug[L, :L], M_aug[L, L] = x_vec, d_val
    gamma = 1.0
    for j in range(L):
        a, b = M_aug[j, j], M_aug[L, j]
        r = np.hypot(a, b)
        if r < 1e-15:
            continue
        c_g, s_g = a / r, b / r
        row_j, row_L = M_aug[j, j:].copy(), M_aug[L, j:].copy()
        M_aug[j, j:] = c_g * row_j + s_g * row_L
        M_aug[L, j:] = -s_g * row_j + c_g * row_L
        gamma *= c_g
    R_new, u_new = M_aug[:L, :L], M_aug[:L, L]
    e_pri = M_aug[L, L] / max(gamma, 1e-12)
    w_new = solve_triangular(R_new, u_new, lower=False)
    return w_new, R_new, u_new, e_pri
```

<a name="sec-6-6-5"></a>

#### 6.6.5 频域分块卡尔曼（PBFDKF）：状态空间方程与双不确定度自动软门控

> **跨章前置说明**：PBFDKF 是建立在[第 9 章线性卡尔曼滤波](09_source-tracking.md#sec-9-2)状态空间框架上的频域扩展。下面先给出完整的逐频对角化状态转移、过程噪、观测噪与自适应卡尔曼增益核心方程及手算机理；更深入的块矩阵伴随推导与 Joseph 稳定化桥梁可按需查阅 Layer 2 深度手册[《声学回声消除进阶》第六节](../deep-dives/aec-advanced-filters.md#六频域分块卡尔曼滤波pbfdkf完整推导)。

**频域分块卡尔曼滤波器（PBFDKF，Enzner & Vary, 2006）**将第 $p$ 分区频域回声路径权重 $W_p[k,\ell]$ 建模为一阶马尔可夫随机过程，并结合 50% 重叠保留观测模型写出四步递推：

1. **状态转移与先验方差预测**：设路径遗忘因子 $A\in(0.99,0.9999]$、过程噪声方差 $Q_p[k,\ell]=(1-A^2)|W_p[k,\ell-1]|^2+Q_{\min}$：

   $$\hat W_p^-[k,\ell]=A\,\hat W_p[k,\ell-1],\qquad P_p^-[k,\ell]=A^2 P_p[k,\ell-1]+Q_p[k,\ell].$$

2. **先验误差与观测干扰方差估计**：用重叠保留式(6-4)算出时域先验残差 $e_\ell=d_\ell-\hat y_\ell$ 并左补零得 $E[k,\ell]$。记近端语音加底噪的观测干扰方差为 $R[k,\ell]$（对应练习 [E06-31](#e06-31) 中的 $\Psi_e$），工程上由先验残差功率平滑估得 $\hat R[k,\ell]=\lambda_R\hat R[k,\ell-1]+(1-\lambda_R)|E[k,\ell]|^2$（或扣除路径失配方差的极大似然形式 $\max(0,|E|^2-\sum_q P_q^-|X_q|^2)$）；
3. **自适应卡尔曼增益（自动充当连续双讲保护！）**：在 50% 重叠保留下系数 $2N/N=2$，对角化最优卡尔曼增益为：

   $$K_p[k,\ell]=\frac{P_p^-[k,\ell]\,X^*[k,\ell-p]}{\sum_{q=0}^{P-1}P_q^-[k,\ell]\bigl|X[k,\ell-q]\bigr|^2+2\,\hat R[k,\ell]+\varepsilon_{\mathrm{kf}}}.$$

4. **状态与后验不确定度更新 + 状态空间残余回声谱（SS-RES）**：

   $$\begin{aligned}
   \hat W_p[k,\ell]&=\hat W_p^-[k,\ell]+\mathcal P_{\mathrm{zero}}\!\bigl\{K_p[k,\ell]\,E[k,\ell]\bigr\},\\
   P_p[k,\ell]&=\Bigl(1-\tfrac{1}{2}K_p[k,\ell]X[k,\ell-p]\Bigr)\,P_p^-[k,\ell].
   \end{aligned}$$

**连续双讲保护与 SS-RES 红利**：紧盯 $K_p[k,\ell]$ 的分母即可瞬间看懂它如何告别脆弱的 0/1 硬开关——**远端单讲路径突变**时，$P_p^-$ 较大而 $\hat R$ 较小，$K_p$ 自动飙升至近 $1$ 极速追赶；**强近端双讲突发**瞬间，$|E[k,\ell]|^2$ 与 $\hat R[k,\ell]$ 暴涨百倍，分母把 $K_p$ 自动压向 $0$ 完成无级软刹车！此外，状态不确定度 $P_p[k,\ell]$ 物理上正好量化了“尚未收敛的残余路径失配方差”，据此可直接写出送往后级维纳 RES 的**状态空间残余回声功率谱（SS-RES）**：

$$\hat\Phi_{e_{\mathrm{res}}}^{\mathrm{SS}}[k,\ell]=\frac{1}{2}\sum_{p=0}^{P-1}\bigl|X[k,\ell-p]\bigr|^2\,P_p[k,\ell].$$

**一条关键失效防线**：若只靠 $\hat R=\lambda_R\hat R+(1-\lambda_R)|E|^2$ 估计观测方差，房间里人走动导致真实路径突变时 $|E|^2$ 也会猛涨，容易被误认成双讲而锁死 $K_p$！工业部署须辅以快速阴影滤波器或残余能量突变比监控，一旦确认远端单讲突变即主动抬升过程噪 $Q_p$ 或重置 $P_p$。

![图232：PBFDAF 与多块状态空间卡尔曼 PBFDKF 完整数据流对照](../figures/fig232_pbfdaf_pbfdkf_aec_flow.png)

图232把经典 PBFDAF 与多块状态空间 PBFDKF 的逐块闭环上下对照。上路靠 50% 重叠保留与梯度去混叠约束在频域完成长卷积，但双讲仍依赖外挂硬冻结。下路凭先验不确定度与观测误差功率实时计算卡尔曼增益，在双讲突发时自动实现连续软刹车。

把 IPNLMS、RLS 与卡尔曼放到图33同屏对照，三类状态驱动机制一目了然：图33(a)显示 IPNLMS 按 $\kappa$ 重新切分抽头步长份额；图33(b)展示 RLS 借逆相关阵一步直指椭圆谷底、摆脱 NLMS 锯齿；图33(c)浓缩了卡尔曼最核心的软门控法则——每个频点都挂着两把尺子，**路径不确定度 $P^-$** 与**双讲观测干扰方差 $\Psi$**，增益 $K=P^-/(P^-+\Psi)$ 随二者比值连续自适应：路径突变使 $P^-$ 飙升，增益自动拉高至 $0.800$ 极速追赶；双讲突发使 $\Psi$ 飙升，增益自动缩至 $0.091$ 优雅软刹车！

![图33 IPNLMS、RLS 与 Kalman 三类方法的状态与更新控制](../figures/fig33_aec_four_methods.png)

看图148把这一机理落到动态时间轴上：第 $4\ \mathrm{s}$ 房间路径突变瞬间，PBFDKF 自动抬升有效步长 $\mu_{\mathrm{eff}}$ 实现毫秒级快重收敛（远甩小步长 NLMS）；到了 $7.5\sim 9.5\ \mathrm{s}$ 双讲窗口，无需脆弱的 0/1 硬开关，PBFDKF 自动将 $\mu_{\mathrm{eff}}$ 压至近零、稳稳锁住 $>20\ \mathrm{dB}$ 收敛度，而大步长 NLMS 则立刻发散崩盘（数值复算见练习 [E06-31](#e06-31)）。

![图148 频域卡尔曼（PBFDKF）双不确定度自控步长与重收敛](../figures/fig148_pbfdkf_step_reconvergence.png)

<a name="sec-6-7"></a>

### 6.7 阵列、多参考与立体声 AEC

从单麦单扬声器走向多麦克风阵列与立体声播放，AEC 必须回答两个系统架构问题：接收端**先做 AEC 还是先做波束**？播放端**双扬声器强相关时为何学不出唯一路径**？

<a name="sec-6-7-1"></a>

#### 6.7.1 麦克风阵列与 AEC 的三种级联顺序

多麦终端里，AEC 与空间波束形成器（第 5 章）有三种排法：

1. **AEC→BF（每通道独立线性 AEC，工业首选）**：先在全部 $M$ 路麦克风上各自剥离线性回声，再送入 DOA 与波束形成。每路滤波器紧盯物理静态路径 $h_m$，完全不受后端自适应波束跳变干扰。**一条铁律**：前置逐麦仅运行**线性减法**，绝不逐麦独立施加不同时变 RES 增益（否则会扭曲通道间相对传递函数 RTF 毁掉波束定向），单路 RES/CNG 统一放在波束形成之后（亦与[§7.6](07_wpe-dereverberation.md#sec-7-6)多通道 WPE 兼容）；
2. **BF→AEC（波束后单路 AEC）**：只跑 1 路 AEC 最省算力，但在同频窄带近似下，后置单路 AEC 看到的等效传递函数为：

   $$H_{\mathrm{eff}}[k,\ell]\approx\sum_{m=1}^{M}w_m^*[k,\ell]\,H_m[k,\ell].\tag{6-12}$$

   只要波束是固定静态透镜，LTI 卷积满足交换律，两种顺序等价；一旦波束随人声移动自适应更新权重 $w_m[k,\ell]$，即便房间纹丝不动，式(6-12)的等效路径也会瞬间跳变，迫使后置 AEC 在切换点漏出残差。四拍手算立现破绽：取 $x=[1,2,3,0]$、$h_1=[1,0]$、$h_2=[0,1/2]$，第 $n=2$ 拍由麦 1 硬切麦 2 时，停在 $h_1$ 的后置单路 AEC 会瞬间爆出残差 $[0,0,-2,3/2]$，而 `AEC→BF` 全程为零；
3. **联合优化（GEIC）**：将回声抵消与广义旁瓣相消器（GSC）联立求解，理论最优但高维协方差与门控复杂度最高。

**共享参考 FFT 的多麦算力账本。** 全部 $M$ 只麦克风面对的是同一路扬声器参考 $x[n]$，因此拼接参考窗的正 FFT 与功率谱全阵列每块**只需计算 1 次并广播共享**！

沿用算例 6-2 口径（$16\ \mathrm{kHz}$、$L=2048$、$N=128$、$P=16$），设每通道每块对 $c\in\{0,\ldots,P\}$ 个分区做约束投影，则 $M$ 通道每样本总核心实乘法为 $4\log_2(2N)+M[8(1+c)\log_2(2N)+16P]$。代入可知：六麦无约束（$c=0$）仅 $1952$ 次/样本（约 $31.2\ \mathrm{MMAC/s}$），每块轮流投影 $1$ 分区（$c=1$）为 $2336$ 次/样本，比 $M$ 路时域 NLMS 省下超过一个数量级。

<a name="sec-6-7-2"></a>

#### 6.7.2 多参考与立体声 AEC 去相关

双声道电视、笔记本或四音区座舱的播放端属于多参考（MISO）问题，架构上须先绕开两道坑：第一，不能让左右声道单路 AEC 各跑各的再相加，必须先累加全部 $R$ 路预测回声，构成**唯一共享总残差**驱动各支路联合更新：

$$\hat y[n]=\sum_{r=1}^{R}\hat{\vec h}_r^\top\vec x_r[n],\qquad e[n]=d[n]-\hat y[n].\tag{6-13}$$

第二，共享总残差还必须**共享拼接总能量分母** $\sum_{r=1}^{R}\|\vec x_r[n]\|_2^2$；若各支路只除本声道能量，有效步长放大 $R$ 倍会令单声道稳定的 $\mu=1.5$ 剧烈发散（见练习 [E06-12](#e06-12)）。

**立体声非唯一性零空间证明（Benesty、Morgan & Sondhi, 1998）。** 即使全按式(6-13)联立更新，当左右声道播放同一远端说话人 $s_{\mathrm{far}}[n]$ 经固定远端路径 $\vec g_1,\vec g_2$（长 $M_g$）录制的立体声 $x_1=g_1*s_{\mathrm{far}},\ x_2=g_2*s_{\mathrm{far}}$ 时，离散卷积交换律会产生恒等式 $(g_2*x_1)[n]-(g_1*x_2)[n]\equiv 0$。将近端失配记为 $\Delta\vec h_r=\vec h_r-\hat{\vec h}_r$，对任意非零实标量 $\alpha$，只要满足：

$$\Delta\vec h_1=+\alpha\,\vec g_2,\qquad \Delta\vec h_2=-\alpha\,\vec g_1,$$

则总回声残差 $e[n]=\Delta h_1*x_1+\Delta h_2*x_2=\alpha(g_2*g_1-g_1*g_2)*s_{\mathrm{far}}\equiv 0$！这在联合相关阵中凿出了维数高达 $L-M_g+1$ 的**零空间**：最直观的 $L=1$ 单声道播音（$x_1=x_2$）里，真实路径 $(0.8,0.2)$ 与直线 $h_1+h_2=1.0$ 上任意假权重如 $(1.3,-0.3)$ 均能算出零残差；一旦远端人换位令 $\vec g_1,\vec g_2$ 改变，假权重立刻炸出巨大回声（见练习 [E06-13](#e06-13)）。

![图124 有色激励二维 MSE 条件数峡谷、阵列级联顺序与立体声非唯一性直线](../figures/fig124_aec_mse_cascade_stereo.png)

读图124把全章三处几何病态串成一线：图124(a)呈现有色激励拉长等值椭圆引发的 LMS 之字形折返与白化直达；图124(b)同屏对照接收端 `AEC→BF` 解耦优势与播放端立体声零空间平行谷槽。

**三条互补破局路线：**

1. **多通道频域自适应滤波（MC-FDAF）**：在频点 $k$ 在线维护 $R\times R$ 跨声道互功率谱矩阵 $\mathbf S_{XX}[k,\ell]$，用对角加载正则逆 $\mu(\mathbf S_{XX}[k,\ell]+\delta\mathbf I_R)^{-1}\vec X^*[k,\ell]E[k,\ell]$ 联合白化跨声道相关性（不改动播放音质，适 $|\rho|\approx 0.7$～$0.95$；双声道 $2\times 2$ 显式伴随求逆避免循环开销，车载 $8$～$16$ 扬声器须按区合并降维防病态）；
2. **Benesty 半波整流非线性去相关**：对左右播放信号施加人耳几乎不可闻的对称半波微扰（典型 $\alpha_{\mathrm{hr}}\in[0.2,0.5]$，如 $0.35$），直接打破两路精确线性依赖，令跨声道互谱阵恢复满秩：

   $$x_1'[n]=x_1[n]+\alpha_{\mathrm{hr}}\frac{x_1[n]+|x_1[n]|}{2},\qquad x_2'[n]=x_2[n]+\alpha_{\mathrm{hr}}\frac{x_2[n]-|x_2[n]|}{2};$$

3. **播放端时变全通去相关（TV-APF）**：高保真音乐场景不宜引入半波谐波时，在左右播放通路串入幅频增益恒为 $1$、极点慢时变的一阶全通滤波器 $A_r(e^{\mathrm{j}\Omega_{\mathrm{d}}},n)=(a_r[n]+e^{-\mathrm{j}\Omega_{\mathrm{d}}})/(1+a_r[n]e^{-\mathrm{j}\Omega_{\mathrm{d}}})$，悄悄错开两路相位以打破固定线性依赖同时保持听感自然（五拍满秩复算见练习 [E06-30](#e06-30) 第 1 问）。**部署红线**：半波整流与 TV-APF 均须真正串入扬声器物理播出链路，且 AEC 参考必须取在去相关之后，不可只在内部参考私加扰动。

```python
import numpy as np

def stereo_halfwave_and_mcfdaf_2x2(x1, x2, X1, X2, E, S11, S22, S12,
                                   alpha_hr=0.35, mu=0.3, delta=1e-4):
    """Benesty 半波去相关 + 频域 2x2 立体声 MC-FDAF 显式伴随求逆更新"""
    x1_play = x1 + alpha_hr * 0.5 * (x1 + np.abs(x1))
    x2_play = x2 + alpha_hr * 0.5 * (x2 - np.abs(x2))
    a, d, b = S11 + delta, S22 + delta, S12
    det = np.maximum(np.real(a * d - np.abs(b) ** 2), delta ** 2)
    g1, g2 = np.conj(X1) * E, np.conj(X2) * E
    dW1 = mu * (d * g1 - b * g2) / det
    dW2 = mu * (-np.conj(b) * g1 + a * g2) / det
    return (x1_play, x2_play), (dW1, dW2)
```

<a name="sec-6-8"></a>

### 6.8 播放链参考取点与工业引擎闭环（WebRTC AEC3 / SpeexDSP）

大量真实终端的回声事故并非算法公式写错了，而是**参考信号取错了系统节点**、**时变增益顺序倒置**，或**异步队列欠载旁路**。

<a name="sec-6-8-1"></a>

#### 6.8.1 播放链参考取点（T1～T5）与时变增益顺序

数字音频从 App 走向扬声器振膜，依次穿过：**应用音源 → 系统混音 → EQ → DRC/AGC → Smart PA 冲程/热保护与限幅 → 重采样/编解码 → DAC → 功放与扬声器**。落在参考取点**之后**的任意非线性或时变模块，都会迫使线性 AEC 承担无法拟合的模型失配：

| 抽头点 | 位置 | 后续未包含变换 | 主要风险与检查 |
|---|---|---|---|
| T1 应用音源 | 应用输出 | 混音、音量及全部后处理 | 漏提示音与系统音量；切音源核对参考 |
| T2 混音后 | 混音器输出 | EQ、DRC、Smart PA 限幅 | 时变增益与削顶全在未知侧；逐项旁路查 |
| T3 音效后 | 均衡后 | DRC 包络与 Smart PA 保护 | 扫播放电平测削波与恢复 |
| T4 限幅后 | Smart PA 输出 | 重采样、编解码与传输 | 延迟抖动与丢帧；注入已知信号测延迟 |
| **T5 最晚数字环回** | **紧贴 DAC 前** | **仅剩 DAC、功放与声学** | **首选基线**；强模拟削顶对照 IV-sense |

架构黄金准则是：**在时钟同步且时间戳可靠前提下，优先锁定紧贴 DAC 前的 T5 硬件环回（如 I2S/TDM 环回）**，把混音、音量、EQ、DRC 与 Smart PA 保护一并收进已知参考。

![图98 回声大延迟、房间尾长与参考信号取点解剖](../figures/fig98_aec_delay_tail_tap.png)

对照图98建立端到端链路全景：图98(a)清晰标出推荐 T5 数字环回如何把 `EQ / DRC / Smart PA` 移到已知侧，再经大延迟对齐补偿接入减法器 $\Sigma$ 误差闭环（避开劣质的 T2 早取点）；图98(b)直观量化大延迟补偿的账本——前约 $80\ \mathrm{ms}$ 是纯零死区，有效房间冲激尾长约 $130\ \mathrm{ms}$，先对齐可把全部抽头预算花在真正的混响拖尾上。

**山谷喊话直觉：为什么不能“先滤波再后乘当前音量增益”？** 对着山谷先轻喊一声、一秒后再大喊一声，此刻折返耳边的仍是刚才那声轻喊的回音；若在滤波输出端统一乘此刻的新增益 $g[n]$，就错把历史轻回音也放大了！设早参考 $x[n]$、时变增益 $g[n]$、真实播出晚参考 $r[n]=g[n]x[n]$，比较真实回声 $y[n]$ 与后乘预测 $\hat y_{\mathrm{after}}[n]=g[n]\sum_j h[j]x[n-j]$，两式相减推出精确顺序误差：

$$\begin{aligned}
r[n]&=g[n]x[n],\qquad
y[n]=\sum_{j=0}^{L-1}h[j]\,r[n-j],\\
e_{\mathrm{a}}[n]&=y[n]-\hat y_{\mathrm{after}}[n]
  =\sum_{j=0}^{L-1}h[j]\bigl(g[n-j]-g[n]\bigr)x[n-j].
\end{aligned}\tag{6-14}$$

只要路径有延迟抽头（$j\ge 1$），每次音量或 DRC 变动都会在随后整整 $L-1$ 个采样的记忆期内持续泄漏回声！无损的软件补救办法是在进入滤波器**之前**逐拍拼出 $r[n]=g[n]x[n]$ 再写入历史缓存（见练习 [E06-26](#e06-26)、[E06-28](#e06-28)）。

![图69 已知增益的处理顺序与播放停止后的纯回声尾声](../figures/fig69_reference_timing.png)

图69用 $16\ \mathrm{kHz}$ 双音冻结路径实验（$h[0]=0.7,h[1600]=0.35$，第 $1\ \mathrm{s}$ 翻倍）一图验证两件事：图69(a)–(c)证实 T5 晚参考全程零残差，而后乘支路在 $1.0$～$1.1\ \mathrm{s}$ 整整 $100\ \mathrm{ms}$ 过渡窗内持续漏回声；图69(d)证实第 $2\ \mathrm{s}$ 停播后的 $100\ \mathrm{ms}$ 尾窗内，保留历史缓存的晚参考滤波器依然将纯回声尾声精准归零。

<a name="sec-6-8-2"></a>

#### 6.8.2 工业引擎闭环（WebRTC AEC3 / SpeexDSP）

把前述模块串成完整产品引擎，最值得精读的两大开源标杆是 **WebRTC AEC3** 与 **SpeexDSP**（逐文件源码走读与底层变体对照见[《声学回声消除进阶》第七节](../deep-dives/aec-advanced-filters.md#七七类线性自适应算法总选型与工业引擎对照)及[AEC 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#aec)）。下面直接拆开两套工业引擎的内部状态机、核心公式与块级伪代码。

##### WebRTC AEC3 全模块工业状态机拆解

Chromium `echo_canceller3` 外部以 $10\ \mathrm{ms}$ 帧交互（$16\ \mathrm{kHz}$ 下 $160$ 样本；$32/48\ \mathrm{kHz}$ 先经 QMF 拆分为 2～3 个 $16\ \mathrm{kHz}$ 子带，低带走全套 AEC3、高带做包络延伸），内部经 `FrameBlocker / BlockFramer` 重组为 `kBlockSize = 64`（严格 $4\ \mathrm{ms}$）、`kFftLength = 128`（有效单边 `kFftLengthBy2Plus1 = 65` 频点），由九大核心模块构成全闭环：

```text
Render  10 ms (160) ──► FrameBlocker (64/4ms) ──► MatchedFilter (4x下采4kHz)
Capture 10 ms (160) ──► FrameBlocker (64/4ms) ──► + LagAggregator 滞后众数
                                                        │ delay_blocks
                                                        ▼
                 ┌────────────────────────── RenderDelayBuffer (FIFO 环形队)
                 ▼
  Subtractor (12~13块=48~52ms 双 PBFDAF: RefinedFilter + CoarseFilter)
        │
        ▼  SubtractorOutputAnalyzer (择优拷贝 / 双讲连劣5块复位阴影)
  AecState 四态机 (Initial / UsableLinear / SaturatedEcho / TransparentMode)
        │
        ├──► Erl + Erle + ReverbModel ─► ResidualEchoEstimator (线/非线双模)
        └──► DominantNearendDetector  ─► SuppressionGain (平滑G[k]防抽吸)
                                                │
                                                ▼
             ComfortNoiseGenerator (CNG补底) -> 128-IFFT OLS -> BlockFramer
```

- **粗延迟锁定与环形缓冲**：`MatchedFilter` 按默认 `down_sampling_factor = 4` 将信号降至 $4\ \mathrm{kHz}$（每块仅 $16$ 点），并行运行多窗口短 NLMS 匹配滤波，由 `MatchedFilterLagAggregator` 统计滞后直方图众数后向 `RenderDelayBuffer` 下发 `delay_blocks`，把全部 $12$～$13$ 块（$48$～$52\ \mathrm{ms}$）滤波抽头完整留给真实声学混响（宿主延迟上报超 $0$～$500\ \mathrm{ms}$ 会截断告警）；
- **主/阴影双滤波切换**：`Subtractor` 并行驱动大步长 `CoarseFilter`（旧称 Shadow）与准卡尔曼变步长 `RefinedFilter`（旧称 Main，由 `RefinedFilterUpdateGain` 控步）。`SubtractorOutputAnalyzer` 对比两路能量：阴影连续明显胜出时拷贝至主滤波加速路径突变重收敛；阴影受双讲干扰劣于主滤波时用主滤波复位阴影；
- **线/非线双模残余回声与透明模式**：`ErlEstimator`、`ErleEstimator` 与指数衰减晚期混响 `ReverbModel` 共同喂给 `ResidualEchoEstimator`；线性可用时按 $|\hat Y|^2/\widehat{\mathrm{ERLE}}+\text{ReverbTail}$ 估残余，一旦检测到功放削顶进入 `SaturatedEcho` 状态，则切换至基于 ERL 与远端包络的保守非线性饱和模型。`AecState` 同时维护 `TransparentMode`（当长期无回声时切入透明模式减轻后滤，防止近端语音抽吸与变闷），末端由 `SuppressionGain` 结合 `DominantNearendDetector` 计算时频平滑增益并经 `ComfortNoiseGenerator` 补齐底噪。

![图233：WebRTC AEC3 九大核心模块与主阴影双滤波器四态状态机](../figures/fig233_webrtc_aec3_state_machine_flow.png)

图233按源码级三层结构展开 WebRTC AEC3 的九大模块闭环。第一层完成 `4 ms` 分块、`4 kHz` 匹配滤波粗延迟锁定与环形渲染对齐，第二与第三层串联双 PBFDAF 切换、`AecState` 四态机及线/非线双模残余抑制与 CNG 重建。

```python
import numpy as np

def webrtc_aec3_block_step(x_aligned_64, d_64, st):
    """WebRTC AEC3 64 样本块级 Subtractor + 双模残余估计 + 抑制增益 + CNG 核心逻辑"""
    e_ref, y_ref = st.refined.filter_only(x_aligned_64, d_64)
    e_crs, _ = st.coarse.process_block(x_aligned_64, d_64)
    E_ref2, E_crs2, D2 = np.sum(e_ref**2), np.sum(e_crs**2), np.sum(d_64**2) + 1e-10
    if E_crs2 < 0.7 * E_ref2 and E_crs2 < 0.5 * D2:
        st.crs_win += 1
        if st.crs_win >= 5:
            st.refined.W = st.coarse.W.copy()             # 路径突变快速接管
            st.crs_win = 0
    else:
        st.crs_win = 0
        if E_crs2 > 1.5 * E_ref2:
            st.coarse.W = st.refined.W.copy()             # 双讲发散重置阴影
    st.refined.update_quasi_kalman(x_aligned_64, e_ref, st.erle_est)
    X2 = np.abs(np.fft.rfft(x_aligned_64, n=128)) ** 2
    Y2 = np.abs(np.fft.rfft(y_ref, n=128)) ** 2
    E_spec = np.fft.rfft(e_ref, n=128)
    E2 = np.abs(E_spec) ** 2
    st.reverb_pow = st.reverb_decay * st.reverb_pow + (1.0 - st.reverb_decay) * Y2
    R2 = (2.0 * X2 * st.erl_est) if st.saturated else (Y2 / np.maximum(st.erle_est, 1.0) + st.reverb_pow)
    if st.transparent_mode:
        G = np.ones_like(E2)
    else:
        G_raw = np.clip((E2 - st.over_sub * R2) / (E2 + 1e-10), st.g_min, 1.0)
        G = 0.7 * st.G_prev + 0.3 * G_raw                 # 时频平滑防音乐噪
    st.G_prev = G
    phase = np.exp(1j * st.rng.uniform(-np.pi, np.pi, len(G)))
    S_out = G * E_spec + np.sqrt(np.maximum(1.0 - G**2, 0.0) * st.noise_psd) * phase
    return np.fft.irfft(S_out, n=128)[:64]
```

在常规笔记本 $100\ \mathrm{ms}$ 系统延迟与突然挪屏实测中，AEC3 可在 $<0.5\ \mathrm{s}$ 内锁定粗延迟、路径突变后 $<150\ \mathrm{ms}$ 触发阴影拷贝，单核 CPU 占用低于 `2%`。其边界在于廉价微型扬声器高谐波削顶（$\mathrm{THD}>15\%$）叠加低 SER 双讲时，饱和强压易引起轻微闷糊，此时应切换至 §6.5.2 的混合神经 RES。

##### SpeexDSP Valin 连续最优变步长与线性+残差公式

**SpeexDSP** 在底层以 §6.2.2 的 **AUMDF** 轮转投影大幅降低 FFT 开销，并用 **Valin（2007）连续最优变步长**彻底替代 0/1 硬双讲开关。设频点 $k$ 误差谱由残余回声 $R[k,\ell]$ 与近端语音加底噪 $V[k,\ell]$ 叠加，即 $\mathbb E[|E|^2]=\mathbb E[|R|^2]+\mathbb E[|V|^2]$；最小化下一块权重失配方差，对步长求导得理论最优逐频学习率：

$$\mu_{\mathrm{opt}}[k,\ell]=\frac{\mathbb E\!\left[|R[k,\ell]|^2\right]}{\mathbb E\!\left[|E[k,\ell]|^2\right]}\in[0,1].$$

由于真实残余回声 $|R|^2$ 未知，Valin 假定残余回声功率与已估计回声功率成比例 $|R[k,\ell]|^2\approx\eta\,|\hat Y[k,\ell]|^2$，通过跨频带递归无偏线性回归估出全局**泄漏因子（Leak Estimate）$\hat\eta[\ell]$**，同步驱动自适应步长与后端残余抑制器：

$$\begin{aligned}
R_{ey}[\ell]&=(1-\beta_a)R_{ey}[\ell-1]+\beta_a\sum_k |E[k,\ell]|^2|\hat Y[k,\ell]|^2,\\
R_{yy}[\ell]&=(1-\beta_a)R_{yy}[\ell-1]+\beta_a\sum_k |\hat Y[k,\ell]|^4,\\
\hat\eta[\ell]&=\operatorname{clip}_{[0.005,\,1.0]}\!\left(\frac{R_{ey}[\ell]}{R_{yy}[\ell]+\varepsilon_{\mathrm{reg}}}\right),\qquad
\mu[k,\ell]=\min\!\left(\frac{\hat\eta[\ell]\,|\hat Y[k,\ell]|^2}{|E[k,\ell]|^2+\varepsilon_{\mathrm{reg}}},\,1.0\right),\\
\hat\Phi_{e_{\mathrm{res}}}^{\mathrm{Speex}}[k,\ell]&=\hat\eta[\ell]\,|\hat Y[k,\ell]|^2.
\end{aligned}$$

该公式不依赖物理 ERL 门限：即便智能音箱 $\mathrm{ERL}=-12\ \mathrm{dB}$（Geigel 完全死锁），远端单讲仍能拉高 $\mu\to 0.8$ 快速收敛，双讲瞬间仅在人声共振峰频点自动把 $\mu[k,\ell]$ 压向 $0.02$ 软刹车，无声频点则照常微调！集成异步接口时须防**参考欠载（underrun）原样旁路**，且其本身不含外部大延迟搜索器、强平稳底噪会压低 $\mu[k,\ell]$ 减缓收敛。

```python
import numpy as np

def speex_valin_step_and_res(E_f, Y_f, st, beta_a=0.05, eps=1e-10):
    """SpeexDSP Valin 逐频连续学习率与残余回声功率谱估计"""
    Pe, Py = np.abs(E_f) ** 2, np.abs(Y_f) ** 2
    if np.sum(Py) > 1e-6:
        st["Sey"] = (1.0 - beta_a) * st["Sey"] + beta_a * float(np.dot(Pe, Py))
        st["Syy"] = (1.0 - beta_a) * st["Syy"] + beta_a * float(np.dot(Py, Py))
    leak = float(np.clip(st["Sey"] / (st["Syy"] + eps), 0.005, 1.0))
    mu_k = np.minimum((leak * Py) / (Pe + eps), 1.0)
    res_echo_psd = leak * Py
    return mu_k, res_echo_psd, leak
```

硬件侧还要守住采集动态底线：麦克风前级或 ADC 模拟硬削顶会永久毁掉近端峰值，应挂接削顶标志冻结更新并回退前级增益。

<a name="sec-6-9"></a>

### 6.9 全双工评测标准、验收矩阵与故障诊断

脱离场景、标准条款与双取点隔离，孤立报出的“某算法消了 30 dB”毫无选型价值。

<a name="sec-6-9-1"></a>

#### 6.9.1 客观指标、ITU-T 全双工标准与双运行探针

在同一有效统计窗口 $\mathcal W$ 内，由参考 $x[n]$、真实回声 $y[n]$、近端语音 $s[n]$ 与输出端残留回声 $e_{\mathrm{echo}}[n]$ 定义三大功率比：

$$\begin{aligned}
\mathrm{ERL}&=10\log_{10}\frac{\sum_{n\in\mathcal W}|x[n]|^2}{\sum_{n\in\mathcal W}|y[n]|^2},\\
\mathrm{ERLE}&=10\log_{10}\frac{\sum_{n\in\mathcal W}|y[n]|^2}{\sum_{n\in\mathcal W}|e_{\mathrm{echo}}[n]|^2},\\
\mathrm{SER}&=10\log_{10}\frac{\sum_{n\in\mathcal W}|s[n]|^2}{\sum_{n\in\mathcal W}|y[n]|^2}.
\end{aligned}\tag{6-15}$$

解读三项测量红线：（1）实录单讲中环境底噪会垫高分母，形成读数上限——$20\ \mathrm{dB}$ 信噪比下总功率比封顶约 $20.04\ \mathrm{dB}$（见练习 [E06-05](#e06-05)）；（2）整窗能量汇总与逐块 dB 均值可相差 $10\ \mathrm{dB}$ 以上，汇报须明示口径（见练习 [E06-18](#e06-18)）；（3）双讲期输出理应保留 $s[n]$，切忌拿双讲混合总功率比充当 ERLE。

**ITU-T 全双工通信标准与 Microsoft AEC-Challenge / AECMOS 评测体系。** 整机单讲回声衰减由加权终端耦合损耗 **TCLw** 度量（忽略频权时近似 $\mathrm{ERL}+\mathrm{ERLE}_{\mathrm{total}}$）。注意区分标准边界：**G.167**（声学回声控制）已撤销并由 **P.340** 与 **G.161** 承接，**G.168** 仅面向电信网混合电路网络回声消除，车载免提另行执行 **P.1100/P.1110**（2026 标准版次追踪见[生态年鉴](../ecosystem/frontiers.md#三itu-t-与行业声学评测标准-2026-版次追踪)）。

而在数据驱动的神经与混合 AEC 时代，[Microsoft AEC-Challenge 官方仓库](https://github.com/microsoft/AEC-Challenge) 连续三届把评测推向了真实消费电子大样本盲测：**ICASSP 2021**（Sridhar 等，[`arXiv:2009.04972`](https://arxiv.org/abs/2009.04972)，$>2500$ 台真机 $16\ \mathrm{kHz}$）实证单靠 ERLE 与 PESQ 同人类 P.808 听感相关性极低；**ICASSP 2022**（Cutler 等，[`arXiv:2202.13290`](https://arxiv.org/abs/2202.13290)，升至 $48\ \mathrm{kHz}$、$>10000$ 台真机）纳入移动端非线性与 **ASR 词准确率（WAcc）**；**ICASSP 2023**（Cutler 等，[`arXiv:2309.12553`](https://arxiv.org/abs/2309.12553)）将延迟红线收紧至总计 $\le 20\ \mathrm{ms}$ 并细分通用与个性化 Track 2。

为实现大规模研发自动打分，**AECMOS（Purin 等，[`arXiv:2110.03010`](https://arxiv.org/abs/2110.03010)，ICASSP 2022）**以三路 `(lpb, mic, enh)` 无参考 Conv+GRU 同步输出 **Echo MOS**（回声压制分）与 **Other/Deg MOS**（近端语音保真分）。工程验收须特别警惕——单用无参考降噪打分器（如 DNSMOS）无法识别清晰漏出的远端回声，必须将 **AECMOS 双分、P.340 收发衰减与下游 ASR WER** 绑定签收。

![图300：ICASSP 2023 AEC 挑战赛官方评测管线、混响分布与 P.808 MOS 统计原图](../figures/fig300_paper_aec2023_challenge.png)

图300直接援引官方原图（Cutler et al., `arXiv:2309.12553`, Figs. 1, 2, 5, CC BY 4.0），展示实测盲测集的测试协议与声学分布。图(a)标定 ITU-T P.831 传输延迟与回声路径链路，图(b)与(c)分别给出桌面与移动端实测 $T_{60}$ 分布以及 5000 条近端单讲语段的 P.808 MOS 置信区间。

下表列出 ITU-T P.340 双讲行为分档——白话理解三指标：发端衰减 $A_{H,S,\mathrm{dt}}$ 越小越不吞字、收端衰减 $A_{H,R,\mathrm{dt}}$ 越小越不发闷、双讲通话者回声响度评定 $\mathrm{TELR}_{\mathrm{dt}}$ 越大远端听自己回声越轻：

| 双讲行为档 | 发端衰减 $A_{H,S,\mathrm{dt}}$（dB） | 收端衰减 $A_{H,R,\mathrm{dt}}$（dB） | $\mathrm{TELR}_{\mathrm{dt}}$（dB） |
|---|---:|---:|---:|
| **1（全双工）** | $\le 3$ | $\le 3$ | $\ge 37$ |
| **2a（部分双工）** | $(3,6]$ | $(3,5]$ | $[33,37)$ |
| **2b（部分双工）** | $(6,9]$ | $(5,8]$ | $[27,33)$ |
| **2c（部分双工）** | $(9,12]$ | $(8,11]$ | $[21,27)$ |
| **3（半双工）** | $>12$ | $>11$ | $<21$ |

**黑盒双讲近端保真定量探针（双运行差分法）。** 对无法打开内部抽头的商业或开源 AEC 处理器 $A$，可用控制变量法做两次同初态运行：首次仅喂入纯回声基线 $d_0$ 得 $y_0=A(x,d_0)$，二次在窗 $W$ 内无削波叠加已知近端测试音 $s[n]$ 得 $y_1=A(x,d_0+s)$。先用空白参考单脉冲测出并补偿处理器固有管线延迟（如 AEC3 线性段 $64$ 样本、最终段 $128$ 样本），再算输出增量 $\Delta[n]$、投影增益 $g_\Delta$ 与相对平方误差 $E_\Delta$（复现见[双运行测试脚本](../codes/chapters/ch06/aec_controlled_doubletalk.py)）：

$$\begin{aligned}
\Delta[n]&=y_1[n]-y_0[n],\\
g_{\Delta}&=\frac{\sum_{n\in W}\Delta[n]s[n]}{\sum_{n\in W}s^2[n]},\qquad
E_{\Delta}=\frac{\sum_{n\in W}(\Delta[n]-s[n])^2}{\sum_{n\in W}s^2[n]}.
\end{aligned}\tag{6-16}$$

无损直通时严格满足 $g_\Delta=1,\ E_\Delta=0$；一般情况满足正交下界 $E_\Delta\ge(g_\Delta-1)^2$（见练习 [E06-20](#e06-20)）。

<a name="sec-6-9-2"></a>

#### 6.9.2 测试覆盖与产线回归矩阵

发版验收必须同时交出**远端单讲双取点（线性段 + 最终段）**、**路径突变重收敛**与**多 SER 双讲双向平衡**三张成绩单：

| # | 测试项 | 核心条件与记录 | 阈值来源 |
|---|---|---|---|
| C1–C2 | STFE 双取点与 TCLw | 同录音分测线性段 ERLE、最终残余、TCLw 与听测 | 线性基线与标准条款 |
| C3–C4 | 冷启动与路径突变 | 规定启动/遮挡动作，记达标耗时分布与失败率 | 交互延迟与中断上限 |
| C5–C6 | 双讲保真与回声泄漏 | 多 SER 同步测收发衰减、$\mathrm{TELR}_{\mathrm{dt}}$ 与 AECMOS | P.340 分档与听测协议 |
| C7–C8 | 近端单讲与沉默稳态 | STNE 开关对照损毁；最长空闲后复播防漂移 | 旁路基线与会话规格 |
| C9–C11 | 非线性、SRO 与切路 | 高电平 Smart PA、跨晶振漂移斜率与丢帧重搜 | 过载、晶振与连续性 |
| C12–C13 | 认证条款与下游任务 | 按认证 profile 签收；同批输入测唤醒率与 ASR WER | 目标标准与任务基线 |

日常固件构建提炼 **7 项冒烟回归（A1～A7）**：核对 T5 取点（A1）、延迟搜窗与切路裕量（A2）、单讲双取点分离评分（A3）、双讲双向回归（A4）、路径突变恢复（A5）、盲听抽检（A6）与锁定版本的自动打分监控（A7）。

<a name="sec-6-9-3"></a>

#### 6.9.3 故障诊断与工程排查顺序

现场遇到回声消不干净或双讲吞字，严守**四步排查顺序**：① 先查参考取点是否位于 EQ/DRC/Smart PA 之后（T5）；② 再查纯延迟是否落在因果抽头 $[0,L-1]$ 内且无时钟漂移；③ 再查 ADC/功放削顶与双讲权重稳定性；④ 排除系统硬伤后再同录音双取点横向比较算法。

| # | 征兆 | 首查量测与工具 | 判断与处置 |
|---|---|---|---|
| D1 | ERLE 偏低 | 查 T1～T5 取点并切音量/DRC | 参考须同步反映所有后处理与保护限幅 |
| D2 | ERLE 不上升 | 互相关幅值峰图26(a)与延迟日志 | 对齐后非零路径须完整落入 $[0,L-1]$ |
| D3 | 双讲后恢复慢 | DTD、主/阴影切换与失配日志 | 排查阈值锁死或阴影未及时复位 |
| D4 | 大音量撞平台 | 多档电平 ERLE 与谐波对比 | 降电平即改善，核查削顶与 IV-sense |
| D5 | 断续、吃字 | 旁路 RES 对比近端与盲听 | 旁路改善则抬高 $G_{\min}$ 或收紧 $\alpha$ |
| D6 | 沉默段真空抽吸 | 沉默段频谱对照真实底噪 | 核对式(6-10) $\hat\Phi_{vv}$ 与 CNG 补足 |
| D7 | 长通话越打越差 | 长会话延迟估计斜率曲线 | 跨晶振须接入 SRC 跟踪或硬件共时钟 |
| D8 | 切外设后突漏 | 切换期延迟轨迹与欠载计数 | 核对限期重搜与异步队列旁路告警 |

> **时钟偏移（SRO）跨章回调**：外接 USB 扬声器与内置麦分属独立晶振时，即使仅 $10\ \mathrm{ppm}$ 频差也会在 $1$ 小时内累积 $36\ \mathrm{ms}$ 漂移，持续旋转的相位斜率无法靠整数延迟跳变化解。硬件共主时钟（MCLK/BCLK）或软件端实时 SRO 估计与异步重采样（SRC）的完整方案见[第 10 章 §10.2](10_engineering-practice.md#sec-10-2)（相位漂移手算见练习 [E06-15](#e06-15)）。

<a name="sec-6-9-4"></a>

#### 6.9.4 代码、微玩具与开源实现指引

本章纯 NumPy 教学核集中于[第 6 章代码目录](../codes/chapters/ch06/)，涵盖[NLMS](../codes/chapters/ch06/core/aec.py)、[PBFDAF](../codes/chapters/ch06/core/aec_partitioned.py)、[子带](../codes/chapters/ch06/core/aec_subband.py)、[IPNLMS](../codes/chapters/ch06/core/aec_ipnlms.py)、[APA](../codes/chapters/ch06/core/aec_affine_projection.py)、[RLS](../codes/chapters/ch06/core/aec_rls.py)、[矩阵卡尔曼](../codes/chapters/ch06/core/aec_kalman_matrix.py)、[四状态 DTD](../codes/chapters/ch06/core/double_talk.py)、[参考时序](../codes/chapters/ch06/core/reference_timing.py)与[非线性/立体声](../codes/chapters/ch06/core/nonlinear_and_stereo.py)。编写流式分块 AEC 时须跨块保留权重及末 $L-1$ 个参考历史采样（见[流式分块演示](../codes/chapters/ch06/aec_streaming_demo.py)）。

> **本章动手实操双入口**
>
> - **微玩具**：运行 `.venv/bin/python micro_toys/toy07_aec_pbfdaf_doubletalk.py --mode real` 体验真实全双工盲延迟对齐与 PBFDAF（亦可加 `--break keep_first_half`、`--break no_dtd` 或 `--student`）；
> - **交互实验室**：打开[声学回声消除实验室（`aec-lab.html`）](../assets/readme/lab/aec-lab.html)；工业源码走读见[AEC 源码研究手册](../codes/chapters/ch00/research/02_aec_wpe_separation.md#aec)。

<a name="sec-6-10"></a>

### 6.10 概念自测与精选练习

**概念自测题**聚焦物理机理与工程架构，先合上正文自答再展开核对，定量复算见 `E06-01`～`E06-32`：

1. 默写式(6-1)，解释为何相位误差超 $60^\circ$ 直接相减更响，并区分数字 AEC 与空气声波叠加（ANC/ICC）。
2. 简述 LMS 到 NLMS 式(6-3)的超平面投影意义，并区分“先验残差”与“后验残差”。
3. 说明步长 $\mu$ 的速度—失调折中，及稳态单音为何无法唯一辨识多抽头路径。
4. 用“贪吃蛇穿墙”解释 PBFDAF 为何前向丢前 $N$ 点、反向清后 $N$ 点，且前半块历史不增等待延迟。
5. 解释临界采样子带奇数延迟为何产生跨带耦合，以及过采样或 NSAF 如何化解。
6. 对照图27与图147说明非线性平台、正交 Legendre 基为何优于幂基，及 Smart PA 为何要求晚参考。
7. 对比 Geigel 式(6-6)与 Benesty NCC 递推式(6-7)，说明为何须加 $[0,1]$ 截断保护。
8. 对比硬冻结、主/阴影双滤波器式(6-8)与频域卡尔曼连续软门控的利弊。
9. 在 $\mathrm{SER}=-20\ \mathrm{dB}$ 双讲格上，对比前置线性波形相减与实数标量增益对局部 SER 的作用。
10. 归纳 `AEC→BF`、`BF→AEC`、`GEIC` 选型准则，及立体声中 MC-FDAF 与 TV-APF 的互补性。
11. 标出播放链取点 T1～T5，由式(6-14)解释为何不能“先滤波再后乘当前音量增益”。
12. 写出 RES/CNG 方程式(6-10)，解释 CNG 系数为何是 $\sqrt{1-G^2}$ 而非 $1-G$。
13. 区分 ERLE、MOS 与 AECMOS，说明底噪上限及双讲总功率比为何不等于 ERLE。
14. 解释 ERL、TCLw、SER 与 $\mathrm{TELR}_{\mathrm{dt}}$，区分 G.167/G.168，并简述双运行探针式(6-16)。

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>查看 14 道概念自测题核对要点</summary>

1. 式(6-1)为 $d[n]=s[n]+(x*h)[n]+v[n]$；副本相位差 $\phi>60^\circ$（$4\ \mathrm{kHz}$ 仅 $1.4\ \mathrm{cm}$）时 $2(1-\cos\phi)>1$ 反而更响。AEC 在发送端数字域相减；ANC/ICC 为空气声波叠加（见 §6.1.1）。
2. LMS 负梯度除以 $\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{nlms}}$ 消去音量尺度敏感性，导出式(6-3)的超平面垂足投影。先验残差用旧权重产出；后验残差用新权重回看同拍输入（见 §6.1.2）。
3. 调大 $\mu$ 加快收敛但抬高含噪稳态失调、$\mu>2$ 发散。单音仅张成二维子空间，$L\ge 3$ 时正规方程欠定，换宽带人声即漏回声（见 §6.1.2）。
4. 凑齐 $N$ 点新采样拼上 $N$ 点历史做 $2N$ 点 FFT，等待仅 $N/f_s$。前向丢前 $N$ 点滤循环混叠，反向清后 $N$ 点防分区重叠（见 §6.2.1）。
5. 临界下采样破坏移不变性，奇数延迟产生跨带耦合；过采样滤波器组或 NSAF 规避该瓶颈（见 §6.6.1）。
6. 饱和曲率衍生线性子空间外的奇次谐波；正交 Legendre 基压低条件数；Smart PA 保护属时变非线性，需后移参考或用 IV-sense（见 §6.3）。
7. 式(6-6)房间多径易误报；式(6-7)借现成权重实现 $O(L)$ 无求逆计算，需 $[0,1]$ 钳位防冷启动或反相突变出错（见 §6.4）。
8. 硬冻结易锁死路径突变；主/阴影双滤波器式(6-8)靠阴影后台试错加连续验证拷贝/复位兼顾两者；卡尔曼靠方差比连续软门控（见 §6.4、§6.6.5）。
9. 线性波形相减在同频格只剥离回声而不伤近端，例如 $\hat Y=0.9Y$ 可把 $-20\ \mathrm{dB}$ 局部 SER 救回 $0\ \mathrm{dB}$；实数标量增益同比例压低两者，无法改善局部 SER（见 §6.5.2）。
10. `AEC→BF` 与时变波束解耦且共享参考 FFT（首选）；`BF→AEC` 波束跳变破坏等效路径；`GEIC` 最复杂。立体声用 MC-FDAF 白化互谱、TV-APF 打破零空间（见 §6.7）。
11. T1～T5 沿音源至紧贴 DAC 环回，优先选 T5；按式(6-14)，后乘当前增益 $g[n]$ 错放历史延迟项，在混响记忆期内漏回声（见 §6.8.1）。
12. 式(6-10)中互不相关噪声叠加功率而非幅度，故保留 $G^2$ 后需补 $\sqrt{1-G^2}$ 幅度维持底噪平稳；AEC3 由线性残差与在线 ERLE 共同驱动（见 §6.5.1、§6.8.2）。
13. ERLE 测纯回声衰减，MOS 测听感，AECMOS 自动打分。底噪垫高单讲上限，双讲总功率比不等于 ERLE（见 §6.9.1）。
14. 式(6-15)定义 ERL/ERLE/SER，TCLw 为频权整机损耗，$\mathrm{TELR}_{\mathrm{dt}}$ 测双讲远端回声响度；G.167 由 P.340/G.161 承接，G.168 管网络回声；双运行探针式(6-16)用差分定量测黑盒近端保真（见 §6.9.1）。
</details>

本章配有 **32 道可运行或手算的练习**（`E06-01`～`E06-32`）。初读先算 `E06-01`～`E06-05`，再按主干与进阶顺序逐批攻克：

| 练习层级 | 题号范围 | 核心训练主题 |
|---|---|---|
| **第一轨练习** | `E06-01`～`E06-07`、`E06-11`、`E06-14`～`E06-18` | 抽头和激励、双讲冻结、相位与非线性、延迟对齐、参考断流和能量评分 |
| **第二轨与综合练习** | `E06-08`～`E06-10`、`E06-12`～`E06-13`、`E06-19`～`E06-32` | 比例更新、RLS、子带、APA、多参考、近端保真探针、非线性基、卡尔曼软门控与 CNG |

配套复算脚本分布于[增强基础练习集](../codes/chapters/ch00/cross_chapter/exercises_enhancement.py)（`E06-01`～`E06-06`）、[单步与正交练习集](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py)（`E06-11`）、[极小算例脚本](../codes/chapters/ch06/aec_algorithm_minicases.py)（`E06-07`）、[进阶练习脚本](../codes/chapters/ch06/aec_advanced_exercises.py)（`E06-08`～`E06-10`）、[第 6 章综合脚本](../codes/chapters/ch06/chapter06_experiments.py)（`E06-12`～`E06-20`、`E06-26`～`E06-27`、`E06-29`～`E06-32`）和[仿射投影脚本](../codes/chapters/ch06/aec_affine_projection_demo.py)（`E06-21`～`E06-24`）；完整音频目录见[练习及音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

<a id="e06-01"></a>

#### E06-01：脉冲是否能让全部抽头收敛？

取参考序列 $x=[1,0,0]$、麦克风无噪回声 $d=[0.8,-0.2,0.1]$，设 $L=3$ 抽头、全零初值、步长 $\mu=0.5$、$\varepsilon_{\mathrm{nlms}}=0$（滑窗全零时跳过更新）。逐样本写出回归向量、先验残差与最终抽头。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-01">
<summary>查看思路提示与独立解答（卷三 · E06-01）</summary>

- **思考切入点**：先写出逐拍回归向量 $\vec x[n]$ 与能量归一化更新式，再检查单脉冲序列的激励持续时间、步长与各抽头残差收缩关系。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-01](../solutions/exercises/ch06.md#e06-01)
</details>

<a id="e06-02"></a>

#### E06-02：两点延迟能由两抽头表示吗？

取单脉冲参考 $x=[1,0,0,0]$ 与纯两拍延迟回声 $d=[0,0,1,0]$，零初值、$\mu=1$（非零能量窗取 $\varepsilon_{\mathrm{nlms}}=0$，零能量窗跳过更新）。对比 $L=2$ 抽头与 $L=3$ 抽头（均采用当前样本在前的回归向量）跑完四拍后的最终权重。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-02">
<summary>查看思路提示与独立解答（卷三 · E06-02）</summary>

- **思考切入点**：先列出每一拍的因果回归向量 $\vec x[n]$，再检查两拍纯延迟是否落在 $L=2$ 与 $L=3$ 各自的抽头覆盖窗内。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-02](../solutions/exercises/ch06.md#e06-02)
</details>

<a id="e06-03"></a>

#### E06-03：双讲冻结保护了什么？

令参考 $x=[1,1,1,1]$、麦克风观测 $d=[1,1,2,2]$（真实单抽头回声路径恒为 $1$，后两拍叠加了幅度为 $1$ 的近端信号），单抽头初值 $\hat w_0=0.9$，步长 $\mu=0.5$、$\varepsilon_{\mathrm{nlms}}=0$。对比后两拍冻结更新与继续更新的权重轨迹，并计算前两拍远端单讲段的 $\mathrm{ERLE}$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-03">
<summary>查看思路提示与独立解答（卷三 · E06-03）</summary>

- **思考切入点**：逐拍追踪权重 $\hat w[n]$ 与先验残差在有无冻结时的变化，并仅在前两拍纯净远端单讲段内计算 ERLE。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-03](../solutions/exercises/ch06.md#e06-03)
</details>

<a id="e06-04"></a>

#### E06-04：相减为什么反而更响？

在单个频点上，设真实回声为非零复数 $Y$，估计副本幅度完全准确但带有相位误差 $\phi$，即 $\hat Y=e^{\mathrm{j}\phi}Y$。分别计算 $\phi=0^\circ,60^\circ,180^\circ$ 时残余回声功率与原回声功率之比及对应理想 $\mathrm{ERLE}$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-04">
<summary>查看思路提示与独立解答（卷三 · E06-04）</summary>

- **思考切入点**：将残余回声功率比 $|Y-\hat Y|^2/|Y|^2=|1-e^{\mathrm{j}\phi}|^2$ 展开为 $\cos\phi$ 的函数，再检查比值何时跨过 $1$（即相减反而变响）。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-04](../solutions/exercises/ch06.md#e06-04)
</details>

<a id="e06-05"></a>

#### E06-05：噪声底能否掩盖继续改善的回声抵消？

取真实回声序列 $\vec y=[1,1,-1,-1]^\top/2$、正交背景底噪 $\vec v=[1,-1,1,-1]^\top/20$，麦克风混合输入为 $\vec d=\vec y+\vec v$。假设线性 AEC 已将回声 $100\%$ 完美抵消（输出仅剩底噪 $\vec e=\vec v$），求实测麦克风输入与输出总能量之比的分贝数。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-05">
<summary>查看思路提示与独立解答（卷三 · E06-05）</summary>

- **思考切入点**：利用回声与背景底噪正交 $\vec y^\top\vec v=0$ 分别算出麦克风输入与输出总能量，再把能量比换算为分贝。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-05](../solutions/exercises/ch06.md#e06-05)
</details>

<a id="e06-06"></a>

#### E06-06：纯单频参考经过三次非线性后，最佳线性副本还剩什么？

设采样率 $16\ \mathrm{kHz}$，取长度 $32000$ 点（$2\ \mathrm{s}$）、频率 $500\ \mathrm{Hz}$、幅度 $0.4$ 的单频正弦参考 $x[n]=0.4\sin\theta_n$（其中 $\theta_n=2\pi\times 500n/16000$）。设扬声器无记忆三次非线性产生的纯回声为 $d[n]=x[n]+2x^3[n]$（无近端语音与底噪）。求整段最小二乘最佳线性增益 $g=\langle x,d\rangle/\langle x,x\rangle$、线性副本 $\hat d[n]=g x[n]$、残差波形与理论 $\mathrm{ERLE}$ 上限。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-06">
<summary>查看思路提示与独立解答（卷三 · E06-06）</summary>

- **思考切入点**：用三倍角公式展开 $\sin^3\theta$，把与参考同频的基波分量和与参考正交的三次谐波平台分离开来。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-06](../solutions/exercises/ch06.md#e06-06)
</details>

<a id="e06-07"></a>

#### E06-07：负极性回声怎样骗过最大正峰？

令单脉冲参考 $x=[1,0,0,0]$，经反相扬声器或反相放大器产生纯两拍延迟负极性回声 $d=[0,0,-1,0]$。定义非负滞后互相关 $r_{xd}[k]=\sum_n x[n]d[n+k]$（$k=0,1,2,3$），对比“取最大有符号值”与“取最大绝对值”选出的延迟估计（对应[算法极小算例脚本](../codes/chapters/ch06/aec_algorithm_minicases.py)的极性测试）。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-07">
<summary>查看思路提示与独立解答（卷三 · E06-07）</summary>

- **思考切入点**：依次算出滞后 $k=0,1,2,3$ 处的有符号互相关 $r_{xd}[k]$，再对比 $\arg\max r_{xd}[k]$ 与 $\arg\max |r_{xd}[k]|$ 选出的延迟索引。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-07](../solutions/exercises/ch06.md#e06-07)
</details>

<a id="e06-08"></a>

#### E06-08：为什么不能直接从纯比例零权重起步？

设 $L=2$、全零初值 $\hat{\vec w}=[0,0]^\top$、纯比例模式 $\kappa=1$、$\varepsilon_g>0,\delta>0$，任取非零参考 $\vec x$ 与非零残差 $e$。按[进阶深度手册](../deep-dives/aec-advanced-filters.md#41-ipnlms稀疏路径的加权最小扰动解) IPNLMS 比例权重式(A-6)计算更新方向。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-08">
<summary>查看思路提示与独立解答（卷三 · E06-08）</summary>

- **思考切入点**：将纯比例参数 $\kappa=1$ 与零范数 $\|\hat{\vec w}\|_1=0$ 代入 IPNLMS 对角比例增益 $g_j$，观察第一步更新向量会退化成什么。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-08](../solutions/exercises/ch06.md#e06-08)
</details>

<a id="e06-09"></a>

#### E06-09：RLS 的“记忆长度”换成秒是多少？

在无冻结连续更新下取遗忘因子 $\lambda=0.99$，计算某次历史观测经过 $100$ 次更新后的指数权重衰减倍率；再分别按“$16\ \mathrm{kHz}$ 逐采样更新”与“每 $10\ \mathrm{ms}$ 逐帧更新”换算对应的物理秒数。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-09">
<summary>查看思路提示与独立解答（卷三 · E06-09）</summary>

- **思考切入点**：先计算权重衰减倍率 $\lambda^{100}$ 与有效记忆步数 $N_{\mathrm{eff},\infty}=(1+\lambda)/(1-\lambda)$，再分别乘以两种更新体制的单步周期换算为秒。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-09](../solutions/exercises/ch06.md#e06-09)
</details>

<a id="e06-10"></a>

#### E06-10：两带模型是否必然省抽头、省等待？

设全带物理回声路径含 $L=4$ 个非零时域抽头，若改用无结构约束的两点 Haar 全交叉子带状态精确表示该路径，求所需的最小子带块阶数 $K$、独立实权重总数，以及收到块首采样后至少还需等待几个采样才能算出当前两点块。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-10">
<summary>查看思路提示与独立解答（卷三 · E06-10）</summary>

- **思考切入点**：由 $2\times 2$ 全交叉子带块阶数关系 $K=\lfloor L/2\rfloor+1$ 计算独立实权重总数，再统计凑齐一个 $2$ 点分析块所需的缓冲等待采样数。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-10](../solutions/exercises/ch06.md#e06-10)
</details>

<a id="e06-11"></a>

#### E06-11：参考与近端正交，为什么在线系数仍会移动？

取单抽头真实路径 $h=0.8$、四点零均值参考序列 $\vec x=[1,1,-1,-1]^\top$、四点正交近端序列 $\vec s=[0.5,-0.5,0.5,-0.5]^\top$，构成麦克风混合观测 $d[n]=h x[n]+s[n]$。先求四点整段批量最小二乘解，再从已经精确收敛的真值起点 $w_{-1}=0.8$ 出发，按式(6-3)取 $\mu=0.5,\varepsilon_{\mathrm{nlms}}=0$ 逐样本在线更新（每拍 $x^2[n]=1$，分母恒为 $1$），观察在线权重为何发生移动（复算入口见[单步更新与正交练习集](../codes/chapters/ch00/cross_chapter/enhancement_step_exercises.py)）。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-11">
<summary>查看思路提示与独立解答（卷三 · E06-11）</summary>

- **思考切入点**：区分整段批量最小二乘的全局正交条件与逐拍随机梯度 $e[n]x[n]$ 的瞬时扰动，观察当 $s[n]\neq 0$ 时在线权重为何偏离真值。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-11](../solutions/exercises/ch06.md#e06-11)
</details>

<a id="e06-12"></a>

#### E06-12：共同残差为什么还需要共同归一化？

在双声道单抽头模型中，取等幅同相参考 $x_1=x_2=1$、麦克风观测 $d=1$，两支路权重初值均为零，取单通道下稳定收敛的步长 $\mu=1.5$（非零分母上取 $\varepsilon_{\mathrm{nlms}}=0$）。每拍先算式(6-13)的共享总残差 $e=1-w_1-w_2$，再同步更新两条支路，对比“除以拼接总能量 $x_1^2+x_2^2=2$”与“各除以本声道局部能量 $x_r^2=1$”的稳定性。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-12">
<summary>查看思路提示与独立解答（卷三 · E06-12）</summary>

- **思考切入点**：分别求出“除以拼接总能量”与“各除以本声道局部能量”两种归一化下的后验残差收缩因子，检查其绝对值是否小于 $1$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-12](../solutions/exercises/ch06.md#e06-12)
</details>

<a id="e06-13"></a>

#### E06-13：训练抵消正确，为什么换节目就失败？

设立体声两扬声器真实单抽头路径为 $\vec h=[1,2]^\top$，而某次单声道节目训练后停在候选权重 $\hat{\vec h}=[1.5,1.5]^\top$。训练期两拍左右声道完全相同：$x_1=x_2=[1,-1]$；随后冻结权重，换用左右反相的新节目采样 $[x_1,x_2]=[1,-1]$ 作留出检验。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-13">
<summary>查看思路提示与独立解答（卷三 · E06-13）</summary>

- **思考切入点**：分别在同相训练序列与反相留出向量上计算真实回声与预测回声，观察单声道训练隐蔽的零空间误差如何在新节目上暴露。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-13](../solutions/exercises/ch06.md#e06-13)
</details>

<a id="e06-14"></a>

#### E06-14：参考对齐后还剩多少因果时延？

设真实回声仅为纯延迟 $D=3$ 个采样，通过缓冲偏移量 $\delta$ 构造送入滤波器的对齐参考 $x_a[n]=x[n-\delta]$（本题用 $\delta$ 表示整数样本延迟补偿量，勿与频域功率地板混淆）。因果 FIR 滤波器长度为 $L=3$，覆盖非负相对时延 $\{0,1,2\}$。分别检验 $\delta=1,3,4$ 时该三抽头滤波器能否精确表达真实回声。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-14">
<summary>查看思路提示与独立解答（卷三 · E06-14）</summary>

- **思考切入点**：对每个缓冲偏移 $\delta$ 计算剩余相对延迟 $D-\delta$，检验它是否落在三抽头因果滤波器所能覆盖的 $\{0,1,2\}$ 区间内。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-14](../solutions/exercises/ch06.md#e06-14)
</details>

<a id="e06-15"></a>

#### E06-15：缓慢的时钟漂移为何会破坏相减？

设名义采样率 $f_s=16\ \mathrm{kHz}$，播放参考晶振相对采集晶振存在 $\rho=250\times 10^{-6}$（即 $250\ \mathrm{ppm}$）的速率差，使回声副本相对真实回声累积出线性增长的残余时延 $\Delta n(t)=\rho f_s t$。考察频率 $1\ \mathrm{kHz}$ 的稳态单频回声，假设副本幅度始终准确，求通话进行到 $t=1\ \mathrm{s}$ 与 $t=2\ \mathrm{s}$ 时的相位漂移幅值与残余回声功率比。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-15">
<summary>查看思路提示与独立解答（卷三 · E06-15）</summary>

- **思考切入点**：先把累积时钟漂移 $\rho t$ 换算为单频相位偏移 $\phi(t)=2\pi f\rho t$，再代入 $2(1-\cos\phi)$ 求出各时刻的残余回声功率比。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-15](../solutions/exercises/ch06.md#e06-15)
</details>

<a id="e06-16"></a>

#### E06-16：参考恢复后，为什么还有一小段残余？

设扬声器连续真实播出的序列为 $x=[1,2,3,4,5,6]$（负时刻为零），真实两抽头声学路径与已收敛冻结的滤波器权重同为 $h=[1,0.5]$。假设软件管道在零基下标 $n=2,3$ 发生短暂参考丢包置零，使送入 AEC 的参考变成 $x_a=[1,2,0,0,5,6]$（无近端与底噪）。逐拍求真实回声 $\vec y$、滤波器预测 $\hat{\vec y}$ 与残差 $\vec e$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-16">
<summary>查看思路提示与独立解答（卷三 · E06-16）</summary>

- **思考切入点**：代入 $\hat y[n]=x_a[n]+0.5x_a[n-1]$ 逐拍计算，特别关注参考恢复后的第 $n=4$ 拍，观察被置零的上一拍样本如何留在抽头记忆中。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-16](../solutions/exercises/ch06.md#e06-16)
</details>

<a id="e06-17"></a>

#### E06-17：用后验残差评分会得到什么虚假改善？

取标量 Kalman 初态 $w^-=0,P^-=1$，观测干扰方差 $\Psi=1$，当前拍参考 $x=1$、麦克风观测 $d=2$。对比真实因果输出的先验残差 $e^-$ 与更新完权重后回头重算同一观测的后验残差 $e^+$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-17">
<summary>查看思路提示与独立解答（卷三 · E06-17）</summary>

- **思考切入点**：先求出卡尔曼增益 $K=P^-x/(P^-x^2+\Psi)$ 与更新后的权重 $w^+=w^-+Ke^-$，再用分贝对比先验残差平方 $|e^-|^2$ 与后验残差平方 $|e^+|^2$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-17](../solutions/exercises/ch06.md#e06-17)
</details>

<a id="e06-18"></a>

#### E06-18：块 ERLE 的 dB 均值等于整窗 ERLE 吗？

设连续两个有效远端单讲数据块的真实回声能量分别为 $[1,100]$，消除后残余回声能量分别为 $[0.01,100]$（无底噪与近端语音）。对比“先逐块算 $\mathrm{dB}$ 再求算术平均”与“先汇总整窗总能量再按式(6-15)求 $\mathrm{dB}$”的结果差异。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-18">
<summary>查看思路提示与独立解答（卷三 · E06-18）</summary>

- **思考切入点**：分别计算两块各自的 $10\log_{10}$ 分贝 ERLE 并取算术平均，再与汇总两块总能量后按 $10\log_{10}(101/100.01)$ 算出的整窗 ERLE 对比。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-18](../solutions/exercises/ch06.md#e06-18)
</details>

<a id="e06-19"></a>

#### E06-19：参考与近端不相关，NLMS 的期望方向为何仍可能偏移？

设单抽头真实路径 $h=0.8$，观测 $d=h x+s$。假设每一拍独立等概率（各 $1/4$）抽取下表四种非零状态之一，取 $\varepsilon_{\mathrm{nlms}}=0$、固定步长 $0<\mu<2$。对比总体普通最小二乘解与**给定当前权重 $w$ 时 NLMS 一步更新的条件期望**。

| 状态 | $x$ | $s$ | $xs$ | $s/x$ |
|---|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 1 |
| 2 | −1 | −1 | 1 | 1 |
| 3 | 2 | −0.5 | −1 | −0.25 |
| 4 | −2 | 0.5 | −1 | −0.25 |

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-19">
<summary>查看思路提示与独立解答（卷三 · E06-19）</summary>

- **思考切入点**：在四种等概率状态下分别计算 $\mathbb{E}[xs]$ 与 $\mathbb{E}[s/x]$，找出使 NLMS 一步期望更新 $\mathbb{E}[\Delta w]=0$ 的稳态驻点。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-19](../solutions/exercises/ch06.md#e06-19)
</details>

<a id="e06-20"></a>

#### E06-20：注入增量误差里，增益与其他失真各占多少？

在 §6.9.1 双运行近端探针模型中，设已知近端参考为 $\vec s=[1,-1,1,-1]^\top$，垂直失真分量为 $\vec r=0.3[1,1,-1,-1]^\top$，实测输出增量为 $\vec\Delta=0.8\vec s+\vec r=[1.1,-0.5,0.5,-1.1]^\top$。按式(6-16)求投影增益 $g_\Delta$ 与相对平方误差 $E_\Delta$ 的正交分解。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-20">
<summary>查看思路提示与独立解答（卷三 · E06-20）</summary>

- **思考切入点**：先验证近端参考与失真分量正交 $\vec s^\top\vec r=0$，再按式(6-16)把总相对误差 $\|\vec\Delta-\vec s\|_2^2/\|\vec s\|_2^2$ 拆分为增益偏差 $(g_\Delta-1)^2$ 与正交失真两项。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-20](../solutions/exercises/ch06.md#e06-20)
</details>

<a id="e06-21"></a>

#### E06-21：两列仿射投影如何一步一步计算？

设两抽头真实路径 $\vec h^\star=[1/2,1/4]^\top=(0.50,0.25)$，连续无噪参考采样为 $x[-1]=0,x[0]=1,x[1]=2$，对应两条观测约束直线：第 $0$ 拍 $w_0=1/2$（$d[0]=1/2$，该拍冻结权重仅写入窗口）与第 $1$ 拍 $2w_0+w_1=5/4$（$d[1]=5/4$）。

为与 §6.6.3 图52 的非共线几何直接对齐，取非共线初始权重 $\vec w^{(0)}=[0.00,0.45]^\top=[0,9/20]^\top$、步长 $\mu=1$，在第 $1$ 拍分别计算 $1$ 步无正则 NLMS（$K=1,\delta=0$）、$1$ 步正则 APA（$K=2,\delta=1$）与 $1$ 步无正则 APA（$K=2,\delta=0$）的落点与距真值残余距离；并核对[仿射投影演示脚本](../codes/chapters/ch06/aec_affine_projection_demo.py)中零初值 $\vec w^{(0)}=\vec 0$ 的对照结果。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-21">
<summary>查看思路提示与独立解答（卷三 · E06-21）</summary>

- **思考切入点**：先用第 $0$、$1$ 拍参考拼出 $2\times 2$ 回归矩阵 $\mathbf U$ 与格拉姆矩阵 $\mathbf U^\top\mathbf U+\delta\mathbf I$，再从非共线初值 $\vec w^{(0)}$ 出发按 APA 更新式逐项求解。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-21](../solutions/exercises/ch06.md#e06-21)
</details>

<a id="e06-22"></a>

#### E06-22：为什么不能把过去输出的残差拼入新窗口？

保持 E06-21 零初值对照中的参考、真路径与 $\mu=1,\delta=1$，但第 $0$ 拍**不冻结**正常更新。对比第 $1$ 拍按[进阶深度手册](../deep-dives/aec-advanced-filters.md#42-仿射投影apa核推入降维与-ar1-噪声放大证明) APA 方程(A-7)“用最新旧权重 $\vec w_0$ 重算整窗误差”的正确做法，与“直接拿第 $0$ 拍当时输出的旧残差拼进窗口”的常见编程错误。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-22">
<summary>查看思路提示与独立解答（卷三 · E06-22）</summary>

- **思考切入点**：先算出第 $0$ 拍未冻结更新后的权重 $\vec w_0$，再把用 $\vec w_0$ 重算的整窗误差 $\vec d-\mathbf U^\top\vec w_0$ 与拼接第 $0$ 拍旧残差的错误向量对比。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-22](../solutions/exercises/ch06.md#e06-22)
</details>

<a id="e06-23"></a>

#### E06-23：秩亏的窗口能否靠正则变得可辨识？

设两抽头、全零初值、$\mu=1$，已知 $x[-1]=1$。第 $0$ 拍收到 $(x[0]=1,d[0]=1)$ 并冻结，第 $1$ 拍收到完全相同的 $(x[1]=1,d[1]=1)$ 并执行更新，使窗口矩阵退化为秩 $1$ 全 $1$ 阵 $\mathbf U=\mathbf 1\mathbf 1^\top$、$\vec e^-=[1,1]^\top$。对比 $\delta=0$ 与 $\delta=1$ 的行为；随后将参考与麦克风幅度同步放大 $10$ 倍，考察固定常数 $\delta$ 如何改变权重更新。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-23">
<summary>查看思路提示与独立解答（卷三 · E06-23）</summary>

- **思考切入点**：检查秩亏更新项 $\mathbf U(\mathbf U^\top\mathbf U+\delta\mathbf I)^{-1}\vec e^-$ 张成的子空间方向，再观察幅值放大 $10$ 倍如何改变信号能量与固定常数 $\delta$ 的相对比例。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-23](../solutions/exercises/ch06.md#e06-23)
</details>

<a id="e06-24"></a>

#### E06-24：路径先验怎样选解，为什么还需要独立留出？

设真实两抽头路径为 $\vec h=[1,2]^\top$。训练期参考恒为 $1$，两拍真实回声均为 $3$，数据矩阵同 E06-23 秩 $1$ 全 $1$ 阵；取 $\mu=1,\delta=1$，首拍冻结、次拍更新。对比分别从“正确出厂先验 $[1,2]^\top$”“错误先验 $[2,1]^\top$”与“全零初值 $[0,0]^\top$”出发的训练表现，再用一拍差模回归向量 $[1,-1]^\top$（冻结更新）做独立留出检验。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-24">
<summary>查看思路提示与独立解答（卷三 · E06-24）</summary>

- **思考切入点**：注意到秩 $1$ 训练矩阵使所有更新严格落在 $[1,1]^\top$ 方向上，而与之正交的差模分量 $[1,-1]^\top$ 完全保留初始先验，因此在独立差模留出上显出差异。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-24](../solutions/exercises/ch06.md#e06-24)
</details>

<a id="e06-25"></a>

#### E06-25：有色参考中，投影阶数增加为何也可能付出噪声代价？

以固定确定性随机种子（见配套脚本）生成 $16\ \mathrm{kHz}$、$32000$ 点强有色一阶自回归参考 $x[n]=0.98x[n-1]+\eta[n]$（$\eta[n]$ 标准差 $0.015$）；真实 $16$ 抽头稀疏路径仅在时延 $0,3,7,13$ 处取 $[0.6,-0.2,0.1,0.05]$（保留 $13$ 点卷积尾部，共 $32013$ 点），叠加标准差 $0.003$ 的独立高斯观测噪声 $v[n]$。

让时域 NLMS（$K=1$）与 $K=2,4$ 仿射投影 APA 统一取全零初值、$\mu=0.2$、$\varepsilon_{\mathrm{nlms}}=\delta=0.001$，在 `[0, 24000)` 训练后冻结，于 `[24000, 32000)` 的 $N_{\mathcal I}=8000$ 点窗口 $\mathcal I$ 上核算系数相对误差与留出功率分解：

$$\begin{aligned}
\rho_h&=\frac{\|\vec w_{\mathrm{tr}}-\vec h\|}{\|\vec h\|},\\
\varepsilon_{y,n}&=y[n]-\hat y^-[n],\qquad
e^-[n]=\varepsilon_{y,n}+v[n],\\
P_{\mathrm{clean}}&=\frac{1}{N_{\mathcal I}}\sum_{n\in\mathcal I}\varepsilon_{y,n}^2,\qquad
P_v=\frac{1}{N_{\mathcal I}}\sum_{n\in\mathcal I}v^2[n],\\
C_{\varepsilon v}&=\frac{1}{N_{\mathcal I}}\sum_{n\in\mathcal I}\varepsilon_{y,n}v[n],\\
P_{\mathrm{total}}&=\frac{1}{N_{\mathcal I}}\sum_{n\in\mathcal I}(e^-[n])^2
 =P_{\mathrm{clean}}+P_v+2C_{\varepsilon v}.
\end{aligned}\tag{6-17}$$

比较无噪对照与含噪实测中 $K=1,2,4$ 的留出误差趋势。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-25">
<summary>查看思路提示与独立解答（卷三 · E06-25）</summary>

- **思考切入点**：对比无噪对照下 $P_{\mathrm{clean}}$ 随投影阶数 $K$ 加速下降的趋势，与含噪实测下高相关性 $\rho=0.98$ 经多维投影放大抽头方差的代价。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-25](../solutions/exercises/ch06.md#e06-25)
</details>

<a id="e06-26"></a>

#### E06-26：已知当前播放增益，为什么后乘回声预测仍会错？

设音量模块前的早参考为 $x=[1,1,1,1]$（第 $4$ 点补零 $x[4]=0$ 以保留完整卷积尾，负时刻为零），固定两抽头声学路径为 $h=[1,1/2]$（全程冻结在真值上）。设数字播放增益在第 $n=2$ 点从 $1$ 阶跃翻倍到 $2$，即含尾部的增益序列为 $g=[1,1,2,2,2]$。逐点计算真实回声、早参考固定预测、先用早参考卷积再后乘当前增益 $g[n]$ 的预测，以及直接取增益后晚参考 $r[n]=g[n]x[n]$ 的预测。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-26">
<summary>查看思路提示与独立解答（卷三 · E06-26）</summary>

- **思考切入点**：把式(6-14)代入增益阶跃时刻 $n=2$，注意此时历史抽头对应的增益 $g[n-1]=1$ 仍与当前增益 $g[n]=2$ 不同，核对三种参考预测的差值。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-26](../solutions/exercises/ch06.md#e06-26)
</details>

<a id="e06-27"></a>

#### E06-27：当前参考静音，麦克风为什么仍可能只有纯回声？

将序列按每帧 $4$ 点切成三帧：第 $0$ 帧播放 $[1,-1,1,-1]$，随后两帧（共 $8$ 点）物理播放彻底停止为零。设声学路径仅含延迟 $4$ 点的单反射抽头 $h[4]=1/2$，近端语音 $s[n]\equiv 0$，底噪为零。将参考与麦克风送入 §6.4.1 的当前帧活动检测器（去均值均方根门限 $0.1$，绝对 NCC 门限 $0.8$），逐帧核对输出标签与真实物理成分。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-27">
<summary>查看思路提示与独立解答（卷三 · E06-27）</summary>

- **思考切入点**：先按 $d[n]=0.5x[n-4]$ 算出三帧各自的麦克风信号与均方根，再检查哪一帧在当前参考静音时仍被误判为“仅近端活动”。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-27](../solutions/exercises/ch06.md#e06-27)
</details>

<a id="e06-28"></a>

#### E06-28：用实际波形核对增益切换与纯回声尾声

将 E06-26 的增益切换顺序与 E06-27 的纯回声尾声合成为 $16\ \mathrm{kHz}$ 测试资产（对应 §6.8.1 图69）：双音激励源长 $32000$ 点（$2.0\ \mathrm{s}$），未加窗波形为 $0.08\cos(2\pi\cdot 500n/16000)+0.06\sin(2\pi\cdot 730n/16000)$，首尾各做 $320$ 点平方正弦淡入淡出，末尾补 $1600$ 个零以保留 $100\ \mathrm{ms}$ 混响尾，总长 $33600$ 点。

数字增益在第 $16000$ 点（$1.0\ \mathrm{s}$）由 $1$ 阶跃翻倍为 $2$（尾窗维持 $g[n]=2$），稀疏路径取 $h[0]=0.7, h[1600]=0.35$，各支路均由装入真值且全冻结的 $1601$ 抽头线性 FIR 滤波器计算：

$$\begin{gathered}
y[n]=0.7r[n]+0.35r[n-1600],\\
\hat y_{\mathrm{early}}[n]=0.7x[n]+0.35x[n-1600],\\
\hat y_{\mathrm{after}}[n]=g[n]\hat y_{\mathrm{early}}[n].
\end{gathered}\tag{6-18}$$

计算切换过渡窗 $[16000,17600)$、翻倍稳定窗 $[19200,28800)$ 与停播纯尾窗 $[32000,33600)$ 的解析均方与 16 位整型波形实测验证结果。

配套试听（随仓合成 PCM，按顺序对听）：

- [增益前的早参考](../codes/chapters/ch06/reference_audio/reference_early.wav)
- [增益后的晚参考](../codes/chapters/ch06/reference_audio/reference_late.wav)
- [包含完整尾部的真实回声](../codes/chapters/ch06/reference_audio/reference_echo.wav)
- [早参考固定预测的残差](../codes/chapters/ch06/reference_audio/reference_early_residual.wav)
- [错误后乘当前增益的残差](../codes/chapters/ch06/reference_audio/reference_wrong_gain_residual.wav)
- [晚参考固定预测的残差](../codes/chapters/ch06/reference_audio/reference_late_residual.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch06/reference_audio/MANIFEST.json)。


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-28">
<summary>查看思路提示与独立解答（卷三 · E06-28）</summary>

- **思考切入点**：先算出双音激励的解析均方功率 $P_x=(0.08^2+0.06^2)/2$，再分别在切换过渡窗、翻倍稳定窗与停播纯尾窗内套用式(6-14)核对残差均方。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-28](../solutions/exercises/ch06.md#e06-28)
</details>

<a id="e06-29"></a>

#### E06-29：奇次幂基与正交 Legendre 基的 Hammerstein 条件数及坐标解耦

设归一化参考幅度服从均匀分布 $x\sim\mathcal U(-1,1)$（偶次矩 $\mathbb{E}[x^{2k}]=1/(2k+1)$，奇次矩为 $0$）。对比三支路奇次幂基 $\vec\psi_{\mathrm{pow}}(x)=[x,x^3,x^5]^\top$ 与三支路奇次 Legendre 正交基 $\vec\psi_{\mathrm{leg}}(x)=[P_1(x),P_3(x),P_5(x)]^\top$：

$$\begin{aligned}
P_1(x)&=x,\qquad
P_3(x)=\frac{1}{2}(5x^3-3x),\\
P_5(x)&=\frac{1}{8}(63x^5-70x^3+15x).
\end{aligned}\tag{6-19}$$

给定真实无记忆三次—五次奇对称失真 $y(x)=x-0.5x^3+0.63x^5$（即幂基系数 $\vec c_{\mathrm{pow}}=[1,-0.5,0.63]^\top$），求两套基的二阶矩 Gram 矩阵条件数、Legendre 展开权重及单支路最佳线性截断增益（代码见[非线性与立体声核心模块](../codes/chapters/ch06/core/nonlinear_and_stereo.py)）。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-29">
<summary>查看思路提示与独立解答（卷三 · E06-29）</summary>

- **思考切入点**：利用偶次矩 $\mathbb{E}[x^{2k}]=1/(2k+1)$ 组装两套基的 $3\times 3$ 格拉姆矩阵，并借勒让德正交关系 $\mathbb{E}[P_m(x)P_n(x)]=\delta_{mn}/(2n+1)$ 求出展开系数与最佳线性截断增益。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-29](../solutions/exercises/ch06.md#e06-29)
</details>

<a id="e06-30"></a>

#### E06-30：立体声时变全通去相关、物理 ANC 因果期限与主从双滤波器切换

针对 §6.1、§6.4、§6.7～§6.8 的三项工程边界作精确算术复核（代码见[非线性与立体声核心模块](../codes/chapters/ch06/core/nonlinear_and_stereo.py)）：

1. **TV-APF 满秩复算**：设远端单声源 $s=[1,0,0,1,0]$（负时刻为零），左声道 $x_1[n]=s[n]$，右声道串接因果一阶全通 $x_2[n]=-a_n x_2[n-1]+a_n s[n]+s[n-1]$，每声道配两抽头路径（行向量 $[x_1[n],x_1[n-1],x_2[n],x_2[n-1]]$）。取 $n\in\{0,1,3,4\}$ 四拍快拍，证明固定 $a_n\equiv 0.5$ 秩亏，再用阶跃系数 $a=[0,0,0,0.5,0.5]$ 复算满秩恢复。

2. **物理 ANC 的亚毫秒因果时延期限**：设声速 $c=343\ \mathrm{m/s}$、采样率 $f_s=16\ \mathrm{kHz}$，主动噪声控制（ANC）要求次级扬声器发出的反相声波在噪声到达目标点之前及时抵达，其电声飞行因果不等式为：

    $$\tau_{\mathrm{elec}}\le\tau_{\mathrm{acoust}}-\tau_{\mathrm{sec}}.\tag{6-20}$$

    取主声路 $d_{\mathrm{p}}=0.12\ \mathrm{m}$、次级声路 $d_{\mathrm{s}}=0.02\ \mathrm{m}$，求出允许的最大电子处理时延 $\tau_{\mathrm{elec,max}}$（单位 $\mathrm{ms}$ 及采样点数），并与 $N=128$（$8\ \mathrm{ms}$）分块 PBFDAF 以及开环数字 AEC 对比。车载座舱通话增强（ICC）的 ITU-T P.1150 到达差与梳状陷波专题见[第 11 章 §11.4](11_selection-guide.md#sec-11-4) 与练习 [E11-22](11_selection-guide.md#e11-22)；

3. **主/阴影双滤波器三态门控**：设主/阴影窗口残差能量为 $E_{\mathrm{fg}}>0,E_{\mathrm{sh}}\ge 0$、相干度为 $c_{xd}\in[0,1]$，阈值 $\eta_{\mathrm{copy}}=0.25,\eta_{\mathrm{reset}}=2.0,\tau_c=0.8$：

    $$\begin{aligned}
    \text{Copy }\vec w_{\mathrm{sh}}\to\vec w_{\mathrm{fg}}
    &\iff (E_{\mathrm{sh}}<\eta_{\mathrm{copy}}E_{\mathrm{fg}})
          \land(c_{xd}\ge\tau_c),\\
    \text{Reset }\vec w_{\mathrm{fg}}\to\vec w_{\mathrm{sh}}
    &\iff E_{\mathrm{sh}}>\eta_{\mathrm{reset}}E_{\mathrm{fg}}.
    \end{aligned}\tag{6-21}$$

    判定三窗口动作：A（$E_{\mathrm{fg}}=1.28,E_{\mathrm{sh}}=0.08,c_{xd}=0.95$）、B（$1.00,2.50,0.25$）、C（$1.00,0.20,0.30$）。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-30">
<summary>查看思路提示与独立解答（卷三 · E06-30）</summary>

- **思考切入点**：第 1 题检查 $4\times 4$ 数据矩阵的行列式是否非零，第 2 题把声程差 $(d_{\mathrm{p}}-d_{\mathrm{s}})/c$ 换算为毫秒与采样点数，第 3 题逐项代入式(6-21)的两条逻辑判据。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-30](../solutions/exercises/ch06.md#e06-30)
</details>

<a id="e06-31"></a>

#### E06-31：PBFDKF 双讲观测方差抬升 $\Psi_e$ 与状态遗忘因子 $A$ 的稳态权衡

承接 §6.6.5 与[进阶深度手册第六节](../deep-dives/aec-advanced-filters.md#六频域分块卡尔曼滤波pbfdkf完整推导)的单频点状态空间频域卡尔曼 AEC 模型，见[第 6 章综合实验脚本](../codes/chapters/ch06/chapter06_experiments.py)中的双讲与遗忘因子复算。设状态转移方程为 $W_{\ell+1}=A W_\ell+\Delta W_\ell$；其中本题符号 $(A,\Psi_\Delta,\Psi_e)$ 与进阶手册式(A-11)中的 $(a,\Phi,\Psi)$ 一一对应，且过程噪声方差取 $\Psi_\Delta=(1-A^2)\sigma_W^2$。

取真实回声路径 $W=1.0$、第 $\ell=0$ 块先验估计 $\hat W_0^-=0.8$、先验误差方差 $P_0^-=0.04$、参考 $X=1.0$、背景底噪 $v=0$；此时初值误差 $\widetilde W_0=W-\hat W_0^-=0.2$，归一化失配为 $20\log_{10}(|\widetilde W_0|/|W|)=-13.98\ \mathrm{dB}$。

1. 对比强近端双讲突发（$s=2.0$，先验残差 $e=\widetilde W_0 X+s=2.2$）下的三种更新工况，求出各自的卡尔曼增益 $K=P_0^-X^*/(P_0^-|X|^2+\Psi_e)$、后验权重 $\hat W_1$、后验误差 $\widetilde W_1=W-\hat W_1$ 及相对初值误差的变化量 $20\log_{10}(|\widetilde W_1|/|\widetilde W_0|)$：

    - (a) **纯净远端单讲**（$s=0,e=0.2$，$\Psi_e=0.01$）；
    - (b) **无保护双讲**（$s=2.0,e=2.2$，沿用 $\Psi_e=0.01$）；
    - (c) **观测方差自适应 PBFDKF**：令 $s=2.0,e=2.2$，取瞬时残差功率估计 $\hat\Psi_e=|e|^2=4.84$，并核对扣除路径方差的极大似然估计 $\hat\Psi_e^{\mathrm{ML}}=\max(0,|e|^2-|X|^2P_0^-)=4.80$ 与反相突发 $s=-2.0$。

2. 在平稳单讲条件（$\sigma_W^2=1.0,|X|=1.0,\Psi_e=0.01$）下，求解一维离散代数 Riccati 不动点 $P_\infty^-=A^2 P_\infty+\Psi_\Delta$、$P_\infty=\Psi_e P_\infty^-/(P_\infty^-+\Psi_e)$，对比遗忘因子 $A=0.999$ 与 $A=0.99$ 的有效记忆长度、稳态跟踪增益 $K_\infty$ 与稳态过剩误差底 $P_\infty$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-31">
<summary>查看思路提示与独立解答（卷三 · E06-31）</summary>

- **思考切入点**：第 1 题将三种 $\Psi_e$ 代入标量卡尔曼增益核对双讲保护效果，第 2 题把一维代数 Riccati 不动点方程化为关于 $P_\infty^-$ 的一元二次方程求解。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-31](../solutions/exercises/ch06.md#e06-31)
</details>

<a id="e06-32"></a>

#### E06-32：残余回声抑制维纳地板增益 $G_{\min}$ 与舒适噪声（CNG）电平匹配

承接 §6.5.1 的频域残余回声抑制与舒适噪声合成模型（见[第 6 章综合实验脚本](../codes/chapters/ch06/chapter06_experiments.py)中的 RES 与 CNG 匹配复算）：在线性 AEC 输出的单个频点上，记近端语音功率谱密度为 $\hat\Phi_{ss}$、残余回声功率谱密度为 $\hat\Phi_{bb}$（对应 §6.5.1 的 $\hat\Phi_{e_{\mathrm{res}}}$）、平稳背景底噪功率谱密度为 $\hat\Phi_{vv}=0.01$（$-20.00\ \mathrm{dB}$）。采用带最小增益地板 $G_{\min}=0.1$（$-20.00\ \mathrm{dB}$）的维纳 RES 增益：

$$G_{\mathrm{RES}} = \max\!\left(G_{\min},\;\frac{\hat\Phi_{ss}}{\hat\Phi_{ss}+\hat\Phi_{bb}+\hat\Phi_{vv}}\right).$$

对以下两种典型语音帧分别计算未钳位增益、实际增益 $G_{\mathrm{RES}}$、残余回声抑制量（dB）、近端语音衰减量（dB）以及不加 CNG 时的输出背景噪声底，再按 $\Phi_{\mathrm{CNG}}=\max\bigl(0,(1-G_{\mathrm{RES}}^2)\hat\Phi_{vv}\bigr)$ 计算维持恒定背景底噪 $\Phi_{\mathrm{target}}=\hat\Phi_{vv}=0.01$ 所需的舒适噪声注入功率：

- (a) **远端单讲帧**：$\hat\Phi_{ss}=0$，$\hat\Phi_{bb}=0.25$，$\hat\Phi_{vv}=0.01$；
- (b) **双讲帧**：$\hat\Phi_{ss}=1.0$，$\hat\Phi_{bb}=0.25$，$\hat\Phi_{vv}=0.01$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch06.md#e06-32">
<summary>查看思路提示与独立解答（卷三 · E06-32）</summary>

- **思考切入点**：先算出维纳分式并对地板 $G_{\min}=0.1$ 取最大值，再由 $20\log_{10} G_{\mathrm{RES}}$ 换算抑制与衰减分贝，最后用功率缺口 $(1-G_{\mathrm{RES}}^2)\hat\Phi_{vv}$ 求出舒适噪声注入功率。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch06.md#e06-32](../solutions/exercises/ch06.md#e06-32)
</details>

<a name="sec-6-11"></a>

### 6.11 延伸阅读

1. **Hänsler & Schmidt, *Acoustic Echo and Noise Control: A Practical Approach*（Wiley, 2004）**——系统覆盖自适应滤波、子带/频域实现、双讲控制、残余抑制与免提终端工程（[Wiley 专著页](https://onlinelibrary.wiley.com/doi/book/10.1002/0471678406)）。
2. **Benesty et al., *Advances in Network and Acoustic Echo Cancellation*（Springer, 2001）**——深入剖析频域分区、比例自适应（PNLMS/IPNLMS）与立体声非唯一性理论。
3. **Enzner et al., *Acoustic Echo Control*（Elsevier, 2014）**——从状态空间频域卡尔曼（FDKF）统一贯通线性抵消、残余抑制、非线性建模与多通道扩展（[出版社章节页](https://www.sciencedirect.com/science/article/pii/B9780123965011000303)）。
4. **Breining et al., "Acoustic Echo Control: An Application of Very-High-Order Adaptive Filters," *IEEE SPM*, 1999**——系统总结长冲激响应、非线性、双讲与路径时变四大经典工程挑战。
5. **神经与混合 AEC 核心一手文献（2021–2026）**：[AECMOS (`arXiv:2110.03010`)](https://arxiv.org/abs/2110.03010)、[ICASSP 2023 AEC Challenge (`arXiv:2309.12553`)](https://arxiv.org/abs/2309.12553)、[NKF-AEC (`arXiv:2207.11388`)](https://arxiv.org/abs/2207.11388)、[状态空间与神经 AEC 综述 (`arXiv:2501.16367`)](https://arxiv.org/abs/2501.16367)、[DeepVQE (`arXiv:2306.03177`)](https://arxiv.org/abs/2306.03177)、[Align-ULCNet (`arXiv:2410.13620`)](https://arxiv.org/abs/2410.13620)、[EchoFree (`arXiv:2508.06271`)](https://arxiv.org/abs/2508.06271) 与 [VS-TF NLMS (`arXiv:2610.09655`)](https://arxiv.org/abs/2610.09655)。
6. **本教程延伸入口**：高阶矩阵推导见 Layer 2 深度手册[《声学回声消除进阶》](../deep-dives/aec-advanced-filters.md#一六代线性自适应滤波演进全景)；2021–2026 AEC 与全双工打断实证前沿、AEC Challenge 赛历及 AECMOS 见 Layer 4 [《麦克风阵列活体生态年鉴》§1.3](../ecosystem/frontiers.md#sec-aec-frontiers)，ITU-T 2026 最新标准版次见同文[第三节](../ecosystem/frontiers.md#三itu-t-与行业声学评测标准-2026-版次追踪)。

> **章尾跨章接力棒**：本章靠已知数字播放参考消除了设备自身的扬声器回声，并把线性减法与残余抑制的边界落到 T5 硬件环回与主/阴影双滤波器上。剥离回声之后，远场麦克风收到的目标人声依然拖着长长的房间混响尾巴，且没有任何已知参考信号可供直接相减。下一站[第 7 章：去混响（WPE）](07_wpe-dereverberation.md)将利用目标语音与晚期混响的时间延迟差，在不依赖外部参考的前提下盲预测并剥离晚期混响。

---

> 📄 本篇信息：配图 21 张（含 7 张原生双语教学直觉图） ｜ [回首页](00_overview.md)
