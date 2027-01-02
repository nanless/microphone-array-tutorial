🌐 **简体中文** ｜ [English](../chapters_en/09_source-tracking.md)

> **第 9 章 · 声源追踪** ｜ [导读首页](00_overview.md) ｜ 上一篇：[第 8 章](08_speech-separation.md) ｜ 下一篇：[第 10 章](10_engineering-practice.md)

---

## 9. 声源追踪

> **章首导航**
>
> - **按基础直跳**：**零基础读者**先花 1 分钟试听下方 G08 真实移动/交叉/自转多麦主听诊台，再按第一轨顺读 `§9.1 → §9.2.1～§9.2.4`（直通 `KF → 粒子滤波 → 圆周平均` 主线）与 `§9.3～§9.5`；**已熟悉状态估计的工程师**可直跳 [§9.2.1](#sec-9-2-1)（Joseph 协方差、马氏门控与高重叠相关陷阱）、[§9.2.5](#sec-9-2-5)（CV/CA/Langevin/Singer 机动模型、圆周 UKF 与 IMM）、[§9.3.2](#sec-9-3-2)（GNN/JPDA/MHT 与 GM-PHD/LMB）、[§9.4](#sec-9-4)（含过程噪声 OOSM 与双时钟闭环）以及 [§9.5](#sec-9-5) 后的 ODAS 工业 C 管线与 2020–2026 神经/视听追踪专题。
> - **三档参考耗时**：速览 **45 分钟**（听 G08 真实 LOCATA 追踪对照 + 玩转追踪实验室 + 抓核心图）｜ 精读 **3 小时**（手算 1D/2D KF、梳子重采样、UKF、JPDA 与 OSPA/GOSPA 算例）｜ 动手 **6 小时**（实操 `toy10`、第 9 章代码核、伪代码与 23 道练习）。
> - **跨章接力棒**：承接[第 4 章](04_doa-estimation.md)单帧声源定位（空间谱置信度标定观测协方差 $R_{\mathrm{obs}}(t)$）与[第 8 章](08_speech-separation.md)静态多说话人分离；本章依次打通单目标贝叶斯滤波、多目标关联与随机有限集（RFS）、ODAS/SAF 工业实时管线及现代神经/视听追踪，并为[第 15 章](15_target-extraction-diarization.md)条件目标提取提供带持续标签的 3D 方向轨迹与跨停顿声纹重连契约；下一站[第 10 章](10_engineering-practice.md)将展开实时嵌入式算力账本与全书评测体系。

> **本章一句话**：第 4 章的声源定位像“单帧拍快照”，说话人一停顿就失踪、遇墙面反射就乱跳；本章串联**经典贝叶斯滤波与随机有限集（KF/UKF/PF/JPDA/MHT/GM-PHD/LMB）**、**ODAS/SAF 工业实时管线**与**现代神经/视听追踪（IPDnet2/Attn-DPF/STNet/ROAM-ASD）**，把断续跳变的定位快照变成连续、带身份标签的平滑声源轨迹。

**学完本章你能掌握：**

1. 用“信任跷跷板”直觉手算一维与多维卡尔曼滤波，完整推导 CV/CA/Langevin/Singer 机动动力学与圆周 UKF，并用马氏门控挡住混响反射假峰；
2. 凭“四格漫画 + 等距梳子”吃透对数域圆周粒子滤波，避开 `(+179° + (-179°)) / 2 = 0°` 圆周罗盘反指陷阱；
3. 掌握多目标关联三剑客（GNN 匈牙利、JPDA 确认矩阵软关联、MHT $N$-scan 剪枝）与 RFS 家族（GM-PHD 四步闭环、LMB/$\delta$-GLMB 带标签保号），用 `OSPA / GOSPA` 与 `MOTA / MOTP / IDSW / HOTA` 拆清位置与身份指标；
4. 打通 ODAS 工业级 C 实时管线（`mod_ssl → mod_sst → mod_sss`）、含过程噪声 OOSM 视听回溯、IMU 平台自转补偿、以及 IPDnet2 / Attn-DPF / ROAM-ASD 等 2020–2026 前沿追踪范式。

**先听真声，再看公式（真实移动/交叉/自转多麦主听诊台 G08 · 零合成、零 Oracle）**：下面五段 $16\ \mathrm{kHz}$、$5.5\ \mathrm{s}$、共用导出增益 `17.11` 的真实物理多麦实录均取自公开的 **LOCATA** 真实房间语料（Tasks 3/4/5，ODC-By-1.0 许可，零代码造声、零真值先验；试听前请先调低音量），完整校验指标见[实测指标清单](../assets/real_audio_clinic_v3/MANIFEST.json)与[数据溯源说明](../assets/real_audio_clinic_v3/NOTICE.txt)：

| 试听样本（G08 真实物理移动/交叉/自转主听诊台） | 实录来源与帧数 | 盲 SRP-Kalman 实测角抖动 / 方位起止 | 听感与排错要点 |
|---|---|---|---|
| 1. [LOCATA Task 3 真人走动：固定 $0^\circ$ 波束](../assets/real_audio_clinic_v3/audio/g08_t3_walk_fixed0.wav) | Task 3 真人走动（4ch） | 固定指向 $0^\circ$ · RMS `-32.24 dBFS` · SRMR `16.45 dB` | 真人带自然停顿绕房走动，走出主瓣后人声明显发暗发闷 |
| 2. [LOCATA Task 3 真人走动：无追踪逐帧 SRP-PHAT](../assets/real_audio_clinic_v3/audio/g08_t3_walk_frame_srp.wav) | Task 3 真人走动（67 帧） | 逐帧角抖动 **`5.20°`**（起止 `-20.0° → +12.0°`） | 无状态逐帧寻峰在停顿与墙反射瞬间乱跳，空间底噪扑哧波动 |
| 3. [LOCATA Task 3 真人走动：盲 SRP-Kalman 三态追踪波束](../assets/real_audio_clinic_v3/audio/g08_t3_walk_kalman_3state.wav) | Task 3 真人走动（67 帧） | 角抖动 **`5.20° → 2.00°`**（KF 起止 `-20.0° → -4.0°`） | 恒速卡尔曼 + 三态机跨越停顿稳稳锁人，帧间抖动压低 61.5% |
| 4. [LOCATA Task 4 双人真实交叉：卡尔曼定向追踪](../assets/real_audio_clinic_v3/audio/g08_t4_crossing_track.wav) | Task 4 双人交叉（4ch 假人头，67 帧） | 角抖动 **`4.22° → 1.79°`**（KF 起止 `+2.5° → +10.0°`） | 真实双人交错走动重叠，直听多目标关联与交叉瞬间身份保持难题 |
| 5. [LOCATA Task 5 移动机器人头自转：动态追踪对照](../assets/real_audio_clinic_v3/audio/g08_t5_robot_array_motion.wav) | Task 5 机器人头自转（12ch→4ch，67 帧） | 角抖动 **`6.09° → 1.77°`**（KF 起止 `-8.9° → -25.8°`） | 机器人平台自身旋转制造强烈相对方位漂移，角抖动压低 70.9% |

![G08 样本 1：LOCATA Task 3 真人走动固定 0° 波束波形与语谱图](../assets/real_audio_clinic_v3/plots/g08_t3_walk_fixed0.webp)

![G08 样本 2：LOCATA Task 3 无追踪逐帧 SRP-PHAT 波形与语谱图](../assets/real_audio_clinic_v3/plots/g08_t3_walk_frame_srp.webp)

![G08 样本 3：LOCATA Task 3 盲 SRP-Kalman 三态追踪波束波形与语谱图](../assets/real_audio_clinic_v3/plots/g08_t3_walk_kalman_3state.webp)

![G08 样本 4：LOCATA Task 4 双人真实走动交叉追踪波形与语谱图](../assets/real_audio_clinic_v3/plots/g08_t4_crossing_track.webp)

![G08 样本 5：LOCATA Task 5 移动机器人头阵列自转追踪波形与语谱图](../assets/real_audio_clinic_v3/plots/g08_t5_robot_array_motion.webp)

> **可控信噪比辅助对照（自由场匀速横移 $-48^\circ \to +48^\circ$，$4.0\ \mathrm{s}$）**：若希望先在无复杂混响下对比偏轴衰减量，可顺手试听历史可控 SNR 参考组：[单麦移动基准](../assets/real_audio_clinic/audio/g08_single_mic_moving.wav)（`2.00 dB`）｜ [固定 $0^\circ$ 波束](../assets/real_audio_clinic/audio/g08_fixed_beam_0deg.wav)（`10.97 dB`，偏轴 `−1.01 dB`）｜ [GCC-PHAT + Kalman 锁定波束](../assets/real_audio_clinic/audio/g08_tracked_kalman_beam.wav)（`11.42 dB`，偏轴 `−0.14 dB` · `RMSE = 6.09°`）。

**零安装交互实验 & 10 行微玩具入口**：

- **交互沙盒**：立即打开[多目标声源追踪实验室](../assets/readme/lab/tracking-lab.html)（或[在线体验](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html)），实操**粒子重采样开关**（观察权重退化）、**`±179°` 圆周罗盘开关**（观察算术平均反指正前方）、$\chi^2$ 门控滑块与双源交叉 **GNN vs JPDA** 对比；
- **动手微玩具**：配套纯 NumPy 脚本 [`micro_toys/toy10_kf_pf_circular.py`](../micro_toys/toy10_kf_pf_circular.py) 既可跑基线算例，也可直接加载上方 G08 真录做跨 `±179°` 圆周粒子追踪实测。运行 `.venv/bin/python micro_toys/toy10_kf_pf_circular.py --mode real --real-wav assets/real_audio_clinic_v3/audio/g08_t3_walk_kalman_3state.wav`，实测原始 SRP-PHAT RMSE **`5.67°`** 降至 PF 追踪 **`2.71°`**，`±179°` 跨界误差仅 **`1.31°`**，末步 $N_{\mathrm{eff}}=19.5$；完整教学核见 `codes/chapters/ch09/`，开源上游审计见[空间与追踪源码研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md)。

| 阅读轨道 | 建议覆盖范围 | 本遍学习目标 |
|---|---|---|
| **第一轨 · 核心主干（首遍顺读）** | `§9.1` → `§9.2.1`～`§9.2.4`（KF 跷跷板与算例、PF 与圆周平均）→ `§9.3` 主干（GNN/JPDA/PHD/OSPA）→ `§9.4`～`§9.5` | 顺畅打通 `KF → PF → 圆周平均 → 多目标关联与 RFS → 双时钟闭环` 全主线 |
| **第二轨 · 进阶推导与现代工业/神经专题** | `§9.2.5`（CV/CA/OU/Singer、圆周 UKF、IMM、3D vMF）、`§9.3.2`（JPDA 确认矩阵、MHT、GM-PHD/LMB）、`§9.4`（含过程噪声 OOSM）及 `§9.5` 后 ODAS/SAF 管线、神经/视听追踪与基准 | 掌握工业级多目标源码契约与 2020–2026 神经/具身追踪前沿，完整证明衔接[进阶深度手册](../deep-dives/separation-tracking-advanced.md#三声源追踪进阶itô-随机微分方程ukf-四阶矩与-gm-phd--ospa) |

> **适用范围与符号约定**：本章建立全书**卡尔曼滤波与状态追踪的统一规范定义**。为与阵列空间协方差矩阵 $\mathbf R_{xx},\mathbf R_{nn}$ 严格区分，本章统一将**观测噪声协方差记为 $\mathbf R_{\mathrm{obs}}$**（标量记 $R_{\mathrm{obs}}$），过程噪声协方差记为 $\mathbf Q$，对角加载或小正数统一用 $\varepsilon$，STFT 频点—帧下标统一记 $[k,\ell]$。

<a name="sec-9-1"></a>

### 9.1 问题与声学特殊性

第 4 章的声源定位逐帧回答“这一拍声音从哪个方向来”。但在真实房间里，直接把每帧 DOA 角度送入波束形成器，往往会立刻暴露出四个声学痛点：

1. **停顿断流**：自然语音充满音节间隙与句间停顿，声源一闭嘴定位输出就归零，波束若失去记忆就会瞬间散焦；
2. **混响野点**：玻璃墙面或桌面的强早期反射经常制造偏离真方向几十度的假峰，直接跟随会让波束突然甩偏；
3. **跨缝跳变**：全向圆阵方位角通常写在 $[-180^\circ,180^\circ)$ 上，说话人绕过正后方接缝时读数从 $+179^\circ$ 跳到 $-179^\circ$，普通平滑器会误以为目标甩了一整圈；
4. **多人进出与交叉**：会议室里说话人数随时增减，两人走动交叉时，定位器不会贴标签告诉你“哪个峰属于谁”。

| 术语 | 本章含义 |
|---|---|
| 状态、观测、新息 | 待估隐变量（如角度与角速度）、定位器测量值、本帧观测减去先验预测的残差 |
| 先验、后验 | 融合本帧新观测之前与之后的状态分布 |
| 协方差矩阵 | 估计误差的二阶中心矩；对角元为各分量方差，非对角元刻画误差相关性 |
| 语音活动检测（VAD） | 判断当前帧有无语音证据，不能直接等同于“说话人已离开房间” |
| 轨迹标签（Track ID） | 追踪器维护的局部持续编号，不等同于跨时段永久说话人身份 |

#### 从直观一维移动追踪到位置可观测性

入门追踪时，先从最简单实用的**一维方位角运动状态**起步：记状态向量 $\vec s_t=[\theta_t,\dot\theta_t]^\top$，分别是当前方位角与角速度。说话人走路平缓，这一帧在 $30^\circ$、每秒向右走 $5^\circ$，哪怕下一拍刚好闭嘴没声音，我们也能靠惯性猜出他大概在 $30.5^\circ$，等重新开口再把猜想拉回实测方向。

只有当系统需要恢复平面坐标 $(x,y)$（例如多台分布式阵列协同定位）时，才把状态扩展为四维 $\vec s_t=[x_t,y_t,\dot x_t,\dot y_t]^\top$。沿用本书“以 $+y$ 轴为 $0^\circ$、向 $+x$ 轴顺时针旋转为正”的方位约定，阵心在 $(x_0,y_0)$ 时的无噪方位角为 $\theta=\operatorname{atan2}(x-x_0,y-y_0)$。注意第一自变量是 $x-x_0$，与标准极角 $\operatorname{atan2}(y-y_0,x-x_0)$ 顺序相反，全链路必须统一。

这里先立一条几何硬边界：**单个固定阵列仅靠方位角永远无法唯一确定声源距离**。设阵心在原点，匀速直线轨迹 $\vec p(t)=\vec p_0+t\vec v$ 与将其初位、初速同乘任意正倍数 $a>0$ 的轨迹 $\vec p_a(t)=a\vec p(t)$，由于正因子 $a$ 在坐标比值中完全约去，任意时刻的瞬时方位角都逐帧重合：

$$\begin{aligned}
\vec p(t)&=\vec p_0+t\vec v,\\
\vec p_a(t)&=a\vec p_0+t(a\vec v)=a\vec p(t),\\
h(\vec p_a(t))&=h(\vec p(t)).
\end{aligned}\tag{9-1}$$

哪怕攒再多帧或换用高级非线性滤波器，单固定阵仅测方位也只能压低角度噪声，无法凭空解出距离（四维零空间证明见 [E09-17](#e09-17)，几何直观见 §9.2.1 图 56(a)(b)）。要定位二维坐标，必须引入多阵交会、近场波前曲率或已知阵列自身运动（[Payne, 1989](https://doi.org/10.1080/00207178908559665)）。下面先用最直观的线性卡尔曼滤波把单目标追踪彻底打通。

<a name="sec-9-2"></a>

### 9.2 单目标追踪（卡尔曼滤波全书规范定义）

<a name="sec-9-2-1"></a>

#### 9.2.1 直觉先行：卡尔曼“信任跷跷板”与五步递推

先忘掉高维矩阵，想象你在会议室里闭眼猜一位走路发言的同事此刻站在哪个角度：手里有两条不完美的线索——

- **线索 A（预测先验）**：根据上一秒他所在的位置和步速，你心里推算他现在大约在 $2.0^\circ$，心里不太有底（方差 $P^-=4.0\ \mathrm{deg}^2$，标准差 $2.0^\circ$）；
- **线索 B（传感器观测）**：这一帧阵列定位刚刚测出他在 $7.0^\circ$，而且房间很安静，测量很准（方差 $R_{\mathrm{obs}}=1.0\ \mathrm{deg}^2$，标准差 $1.0^\circ$）。

你该信谁？卡尔曼滤波的答案朴素得像一把**信任跷跷板**：谁的方差小（更确定），融合结果就按方差反比例向谁倾斜！定义标量卡尔曼增益 $K\in[0,1]$：

$$K=\frac{P^-}{P^-+R_{\mathrm{obs}}},\qquad
\hat\theta^+=\hat\theta^-+K(z-\hat\theta^-),\qquad
P^+=(1-K)P^-.\tag{9-2}$$

**暴击口算（KF 信任跷跷板，与图 212 同组数字）**：

- **预测模糊（$P^-=4.0$）vs 观测精准（$R_{\mathrm{obs}}=1.0$）**：代入式(9-2)得 $K=4.0/(4.0+1.0)=\mathbf{0.80}$！更新后角度 $\hat\theta^+=2.0^\circ+0.80\times(7.0^\circ-2.0^\circ)=\mathbf{6.0^\circ}$（$80\%$ 听传感器），融合后方差骤降至 $P^+=(1-0.80)\times 4.0=\mathbf{0.80\ \mathrm{deg}^2}$，比预测和观测两者都更准！
- **反过来，预测精准（$P^-=1.0$）vs 观测嘈杂（$R_{\mathrm{obs}}=4.0$）**：跷跷板立刻倒向另一端，$K=1.0/(1.0+4.0)=\mathbf{0.20}$，更新后 $\hat\theta^+=2.0^\circ+0.20\times 5.0^\circ=\mathbf{3.0^\circ}$（$80\%$ 死守预测，挡住噪声抖动）！

![图212：卡尔曼增益“信任跷跷板”与高斯融合直觉](../figures/fig212_kf_trust_seesaw.png)

结合图 212 可以一眼看透这套自动分配信任的物理画面：上图 (a) 展示预测先验（$x^-=2.0, P^-=4.0$，宽橙色钟形）与精准观测（$z=7.0, R_{\mathrm{obs}}=1.0$，尖蓝色钟形）融合后，后验绿色曲线不仅均值右移 $80\%$ 落到 $\hat x=6.0$，而且变得比两条原曲线都更窄（$P^+=0.80$）；下图 (b) 的 $[0,1]$ 信任标尺直白标出两端极限——传感器太噪（$R_{\mathrm{obs}}\gg P^-$）时 $K\to 0$ 死守预测，观测极准（$P^-\gg R_{\mathrm{obs}}$）时 $K\to 1$ 紧跟新量测。

把方差的倒数 $\tau=1/\sigma^2$ 称为**精度**，一维高斯融合还有一条极其好记的**精度相加律**：两份独立高斯证据相乘，总精度直接相加，均值按精度加权：

$$\frac{1}{\sigma_{\mathrm{post}}^2}=\frac{1}{\sigma_{\mathrm{pred}}^2}+\frac{1}{\sigma_{\mathrm{meas}}^2},\qquad
\hat s^+=\sigma_{\mathrm{post}}^2\left(\frac{\hat s^-}{\sigma_{\mathrm{pred}}^2}+\frac{z}{\sigma_{\mathrm{meas}}^2}\right).$$

例如先验在 $18^\circ$（$\sigma_{\mathrm{pred}}=6^\circ$，精度 $1/36$）、观测在 $30^\circ$（$\sigma_{\mathrm{meas}}=3^\circ$，精度 $1/9$），总精度直接叠成 $5/36\approx 0.139\ \mathrm{deg}^{-2}$，后验标准差缩至 $\sigma_{\mathrm{post}}\approx 2.68^\circ$、均值落到 $27.6^\circ$（$K=0.80$），如图 155(a) 所示。

![图155：卡尔曼滤波精度相加更新直觉与二维新息马氏距离门控](../figures/fig155_kalman_precision_chi2_gate.png)

现在把一维直觉升格为通用的多维递推框架。记 $d$ 维状态列向量 $\vec s_t\in\mathbb R^d$、$p$ 维观测列向量 $\vec z_t\in\mathbb R^p$，零均值互不相关白噪声 $\vec v_t\sim(\vec 0,\mathbf Q)$ 与 $\vec w_t\sim(\vec 0,\mathbf R_{\mathrm{obs}})$，线性状态空间模型写为 $\vec s_t=\mathbf F\vec s_{t-1}+\vec v_t$ 与 $\vec z_t=\mathbf H\vec s_t+\vec w_t$。整个追踪由“**预测 → 门控 → 更新**”循环推进，图 104 先给出贝叶斯递推闭环及单峰卡尔曼与多峰粒子滤波的分工全景：

![图104：递推贝叶斯追踪（预测—门控—更新）与卡尔曼对比粒子滤波](../figures/fig104_bayesian_kf_vs_pf.png)

读图 104 可抓住全章核心脉络：在一般连续空间中，递推贝叶斯由预测积分 $p(\vec s_t\mid\vec z_{1:t-1})=\int p(\vec s_t\mid\vec s_{t-1})p(\vec s_{t-1}\mid\vec z_{1:t-1})\,\mathrm d\vec s_{t-1}$ 与观测更新 $p(\vec s_t\mid\vec z_{1:t})\propto p(\vec z_t\mid\vec s_t)p(\vec s_t\mid\vec z_{1:t-1})$ 交替驱动。当模型线性且噪声高斯时，积分具有精确闭式解，这就是**多维卡尔曼滤波五步递推**（[Kalman, 1960](https://people.duke.edu/~hpgavin/SystemID/References/Kalman-JBE-1960.pdf)；基础矩阵推导见[第 0 章 §0.5](00_math-foundations.md#sec-0-5)）：

1. **状态预测**：

$$\hat{\vec s}_t^-=\mathbf F\hat{\vec s}_{t-1}.\tag{9-3}$$

2. **协方差预测**：将先验误差 $\vec e_t^-=\mathbf F\vec e_{t-1}+\vec v_t$ 取外积期望，交叉项因独立为零：

$$\mathbf P_t^-=\mathbf F\mathbf P_{t-1}\mathbf F^\top+\mathbf Q.\tag{9-4}$$

3. **新息协方差与最优卡尔曼增益**（最小化后验误差协方差迹 $\operatorname{tr}(\mathbf P_t)$ 得到）：

$$\begin{aligned}
\mathbf S_t&=\mathbf H\mathbf P_t^-\mathbf H^\top+\mathbf R_{\mathrm{obs}},\\
\mathbf K_t&=\mathbf P_t^-\mathbf H^\top\mathbf S_t^{-1}.
\end{aligned}\tag{9-5}$$

4. **状态更新**（单标量方位观测 $p=1$ 时观测记为 $\theta_t^{\mathrm{obs}}$，新息记 $\nu_t$）：

$$\begin{aligned}
\vec\nu_t&=\vec z_t-\mathbf H\hat{\vec s}_t^-,\\
\hat{\vec s}_t&=\hat{\vec s}_t^-+\mathbf K_t\vec\nu_t.
\end{aligned}\tag{9-6}$$

5. **协方差更新**（理论简式与工程数值稳健的 **Joseph 形式**）：

$$\mathbf P_t=(\mathbf I-\mathbf K_t\mathbf H)\mathbf P_t^-.\tag{9-7}$$

在工程代码中，式(9-7) 写成大数相减，高信噪比或次优增益下容易因浮点舍入破坏对称正定性。将后验误差 $\vec e_t=(\mathbf I-\mathbf K_t\mathbf H)\vec e_t^--\mathbf K_t\vec w_t$ 直接取外积期望，便可得到对**任意**固定增益 $\mathbf K_t$ 均严格保持对称半正定的 **Joseph 协方差更新式**（令 $\mathbf A_t=\mathbf I-\mathbf K_t\mathbf H$）：

$$\mathbf P_t=\mathbf A_t\mathbf P_t^-\mathbf A_t^\top+\mathbf K_t\mathbf R_{\mathrm{obs}}\mathbf K_t^\top.\tag{9-8}$$

对任意非零向量 $\vec u$，$\vec u^\top\mathbf P_t\vec u=(\mathbf A_t^\top\vec u)^\top\mathbf P_t^-(\mathbf A_t^\top\vec u)+(\mathbf K_t^\top\vec u)^\top\mathbf R_{\mathrm{obs}}(\mathbf K_t^\top\vec u)\ge 0$ 天然成立。例如一维 $P^-=4,R_{\mathrm{obs}}=1$ 采用限幅次优增益 $k=0.5$ 时，Joseph 式算得真实方差 $1.25$，而误套简式 $(1-k)P^-$ 会虚报为 $2.0$；过冲 $k=1.2$ 时简式甚至产出荒谬的负方差 $-0.8$。

**圆周角度环绕边界。** 当全向阵列的方位角主值定在 $[-180^\circ,180^\circ)$ 时，预测 $+179^\circ$ 与实测 $-179^\circ$ 其实只隔 $+2^\circ$，直接相减却得 $-358^\circ$。因此在更新前须对角度新息施加最短圆周环绕；更新后仅对角度分量环绕，切空间角速度不做环绕，贴墙线阵 $[-90^\circ,90^\circ]$ 两端不相连，也不应套用 $360^\circ$ 环绕：

$$\operatorname{wrap}_{180}(\alpha)=\bigl((\alpha+180^\circ)\bmod 360^\circ\bigr)-180^\circ.\tag{9-9}$$

**新息门控：拦住墙面反射假峰。** 收到候选观测后，先算无量纲**归一化新息平方（NIS，即平方马氏距离）**：

$$\varepsilon_\nu=\vec\nu_t^\top\mathbf S_t^{-1}\vec\nu_t,\qquad (p=1:\ \varepsilon_\nu=\nu_t^2/S_t).\tag{9-10}$$

通过 Cholesky 白化 $\mathbf S_t=\mathbf L\mathbf L^\top$ 可知，模型一致且门控前的 $\varepsilon_\nu=\|\mathbf L^{-1}\vec\nu_t\|_2^2$ 服从卡方分布 $\chi_p^2$。如图 155(b) 所示，二维新息的 $95\%/99\%$ 门限分别为 $5.99/9.21$，落在椭圆外的墙面反射野点（红叉，$d_M^2=24.0$）在入更新前即被拒收。

一维 $p=1$ 时 $\varepsilon_\nu\le 9$ 对应 $3\sigma$ 区间。注意 $\varepsilon_\nu$ 虽无量纲，但把角度从度换为弧度时，$\mathbf P,\mathbf Q,\mathbf R_{\mathrm{obs}}$ 必须同步乘 $(\pi/180)^2$，否则门控会整体失灵。

**高重叠帧的相关观测陷阱。** STFT 常采用 $75\%$ 重叠，相邻两帧观测噪声正相关（系数 $|\rho|<1$）。若仍按独立白噪声连做两次更新，滤波器会陷入严重过度自信。对静止先验 $x\sim\mathcal N(0,1)$ 收到两条单位读数 $\vec z=[1,1]^\top$、噪声协方差 $\mathbf R_{\mathrm{obs}}=\begin{bmatrix}1&\rho\\\rho&1\end{bmatrix}$，二维联合精确解为：

$$\mathbf K=\frac{[1,\ 1]}{3+\rho},\qquad
m^+=\frac{2}{3+\rho},\qquad
P^+=\frac{1+\rho}{3+\rho}.\tag{9-11}$$

若天真地忽略相关性（误设 $\rho=0$ 固定取 $\mathbf K_{\mathrm{naive}}=[1/3,1/3]$），账面总宣称方差仅 $1/3\approx 0.333$，但代入 Joseph 式(9-8) 算出的真实均方误差实为 $(3+2\rho)/9$：在 $\rho=0.9$ 时精确方差为 $0.487$，天真融合器真实 MSE 却恶化至 $0.533$，到 $\rho\to 1$ 时升至 $5/9\approx 0.556$（比只用一条观测的 $0.5$ 还差）。图 56 把 §9.1 的仅测方位尺度歧义与式(9-11) 的相关观测退化并排呈现（完整推导见 [E09-17](#e09-17)）：

![图56 相关观测与仅测方位的尺度信息](../figures/fig56_tracking_information.png)

读图 56 三幅子图可一次收齐两条对称信息边界：左上 (a) 与右上 (b) 中，原轨 $(1+t,2)$ 与两倍轨 $(2+2t,4)$ 的方位角曲线全程完全重合，证明单固定阵仅测方位无法解出距离；下方 (c) 中，随观测相关性 $\rho$ 逼近 $1$，最优方差（蓝实线）退化回单观测极限 $0.5$，而天真独立融合器在虚报 $0.333$ 账面方差（红虚线）的同时，真实误差（橙点划线）一路攀升至 $0.556$。

<a name="sec-9-2-2"></a>

#### 9.2.2 算例 9-1：卡尔曼滤波单步复算

用一组可纸笔手算的数字，完整走通式(9-3)～式(9-7) 的五步递推。考察相对阵列平缓移动的单声源，状态 $\vec s_t=[\theta_t,\dot\theta_t]^\top$（度、度/帧）：

- 上帧后验：$\hat{\vec s}_{t-1}=[30,\ 0.5]^\top$，$\mathbf P_{t-1}=\operatorname{diag}(4,\ 0.25)$；
- 模型与观测：$\mathbf F=\begin{bmatrix}1&1\\0&1\end{bmatrix}$，$\mathbf Q=\operatorname{diag}(0.1,\ 0.01)$，$\mathbf H=[1,\ 0]$，本帧实测 $\theta_t^{\mathrm{obs}}=32^\circ$，标量观测方差 $R_{\mathrm{obs}}=25\ \mathrm{deg}^2$（标准差 $5^\circ$）。

**第 1 步（预测状态）**：$\hat{\vec s}_t^-=\mathbf F\hat{\vec s}_{t-1}=[30+0.5,\ 0.5]^\top=[30.5,\ 0.5]^\top$。

**第 2 步（预测协方差）**：按式(9-4) 计算 $\mathbf F\mathbf P_{t-1}\mathbf F^\top+\mathbf Q$：

$$\mathbf P_t^-=\begin{bmatrix}4.25&0.25\\0.25&0.25\end{bmatrix}+\begin{bmatrix}0.1&0\\0&0.01\end{bmatrix}=\begin{bmatrix}4.35&0.25\\0.25&0.26\end{bmatrix}.$$

角度方差由 $4$ 涨到 $4.35$（标准差 $2.09^\circ$），非对角元出现 $+0.25$ 正相关（速度估偏会同方向带偏下一帧角度）。

**第 3 步（卡尔曼增益）**：$\mathbf H=[1,0]$ 直接挑出左上角，$S_t=4.35+25=29.35\ \mathrm{deg}^2$，得

$$\mathbf K_t=\frac{1}{29.35}\begin{bmatrix}4.35\\0.25\end{bmatrix}\approx\begin{bmatrix}0.148\\0.0085\end{bmatrix}.$$

因观测方差（$25$）远大于预测方差（$4.35$），角度只采纳约 $14.8\%$ 的新息；虽然定位器没直接测角速度，正互协方差 $0.25$ 仍顺带微调了角速度。

**第 4 步（更新状态）**：新息 $\nu_t=32^\circ-30.5^\circ=1.5^\circ$（未跨缝），代入精确分数得

$$\hat{\vec s}_t=\begin{bmatrix}30.5\\0.5\end{bmatrix}+\frac{1.5}{29.35}\begin{bmatrix}4.35\\0.25\end{bmatrix}\approx\begin{bmatrix}30.722\\0.513\end{bmatrix}.$$

**第 5 步（更新协方差）**：代入精确分数增益避免截断误差，得

$$\mathbf P_t=(\mathbf I-\mathbf K_t\mathbf H)\mathbf P_t^-\approx\begin{bmatrix}3.705&0.213\\0.213&0.258\end{bmatrix}.$$

**解读与边界**：融合后角度标准差由 $2.09^\circ$ 收窄到 $1.92^\circ$。若下一帧说话人停顿缺测，则跳过第 3～5 步仅执行第 1、2 步外推，方差自然扩大；反之若混入 $85^\circ$ 反射假峰且未启门控，账面协方差虽照样缩小，真实轨迹却会被拖偏。（注：若初态存在负互协方差，外推一步偶尔可能使某对角方差短暂减小，常见不相关或正相关情形下则单调递增。）

下表汇总六类单目标声源追踪器的工程选型骨架：

| 方法 | 核心机理 | 优势 | 局限与适用边界 |
|---|---|---|---|
| 滑动平均 / 中值 | 窗口平滑或众数 | 无需协方差递推 | 延迟大、跟不上机动、易受多源混杂 |
| $\alpha$-$\beta$ 固定增益 | 离线定常增益替代 Riccati | 算力极低 | 帧率抖动或信噪比剧变时失配 |
| **卡尔曼滤波（KF）** | 线性高斯预测 + 不确定度加权 | 线性高斯下 LMMSE 最优 | 需配门控抗野点，单峰假设 |
| EKF / UKF | 切线线性化 / Sigma 点矩传播 | 处理位置到角度的非线性观测 | 仍限单峰近似；极近场奇点失真 |
| IMM 交互多模型 | 多运动模式每帧交互混合 | 兼顾站立平稳与起步加速 | 算力随模式数增，需标定转移矩阵 |
| **粒子滤波（PF / SIR）** | 带权随机样本云近似后验 | 天然表示非高斯与多峰后验 | 需配重采样与杂波似然防退化 |

<a name="sec-9-2-3"></a>

#### 9.2.3 粒子滤波四格漫画、等距梳子与 `±179°` 圆周平均

卡尔曼滤波族把概率分布压成单峰钟形；一旦强反射同时造出直达峰与镜像假峰，单峰椭圆就会落到两峰中间的空地上。**粒子滤波（Particle Filter，PF）**的思路出奇直白——干脆不预设任何钟形，直接往空间里撒一把带权重的“小豆子”（粒子 $\{\vec x_t^{(i)},w_t^{(i)}\}_{i=1}^N$），哪里声音像就让哪里的豆子变胖，用豆子云的形状直接描摹任意多峰后验！

![图213：粒子滤波四格漫画与 ±179° 圆周罗盘避坑图](../figures/fig213_pf_comic_and_circular_compass.png)

先看图 213(a) 的**粒子滤波四格漫画**，零公式十秒记住全流程：

1. **撒豆子（先验采样）**：按上一帧状态与运动规律把 $N$ 颗豆子往前推一拍；
2. **打分吹胖瘪（似然加权）**：用本帧 DOA 观测给每颗豆子打分——离观测近的吹胖（权重变大），离得远的压瘪（权重变小）；
3. **等距梳子复制淘汰（系统重采样）**：用一把等距梳子按体重扫一遍，胖球复制多份、瘪豆直接淘汰；
4. **加抖动散开（过程噪声）**：给复制出的等权新豆子加上微小运动扰动，防止所有豆子粘成同一个点。

最常用的 **SIR / Bootstrap 粒子滤波**直接选用状态转移密度作提议分布，使一般序贯重要性采样中的转移项与提议项精确约去，四步记为：

$$\begin{aligned}
\tilde w_t^{(i)}&=w_{t-1}^{(i)}\,g(z_t\mid x_t^{(i)}),\\
w_t^{(i)}&=\frac{\tilde w_t^{(i)}}{\sum_{j=1}^N\tilde w_t^{(j)}},\qquad
N_{\mathrm{eff}}=\frac{1}{\sum_{i=1}^N\bigl(w_t^{(i)}\bigr)^2}.
\end{aligned}\tag{9-12}$$

注意三处细节：① 若上帧未重采样，旧权重 $w_{t-1}^{(i)}$ 携带着全部历史证据，漏乘会丢掉全部历史记忆（见 [E09-07](#e09-07)）；② **有效粒子数 $N_{\mathrm{eff}}$** 度量当前豆子有多均匀——全员等权时 $N_{\mathrm{eff}}=N$，单颗豆子垄断 $100\%$ 权重时 $N_{\mathrm{eff}}=1$，工程通常在 $N_{\mathrm{eff}}<N/2$ 时才按需触发重采样；③ 粒子滤波抗野点不是自带魔力，而是靠似然函数 $g(z\mid x)$ 加入**均匀杂波底垫**或重尾学生 $t$ 分布。

**3 豆等距梳子口算例（手算秒懂重采样）**：设 $3$ 颗候选方位豆子位于 $(10^\circ,\ 20^\circ,\ 30^\circ)$，本帧打分归一化后权重为 $[0.1,\ 0.7,\ 0.2]$。把 $[0,1)$ 线段按累积和切成三段半开区间：豆 1 占 $[0,\ 0.1)$、胖豆 2 占 $[0.1,\ 0.8)$、豆 3 占 $[0.8,\ 1.0)$。现在拿一把 **$3$ 齿等距梳子**（齿距 $1/3\approx 0.333$），在 $[0,1/3)$ 内只抽一个随机起点 $u_0=0.15$，三根梳齿依次落在：

- 齿 1（$0.15$）$\to$ 落入 $[0.1,0.8)$ $\to$ 选中胖豆 **$20^\circ$**；
- 齿 2（$0.483$）$\to$ 再次落入 $[0.1,0.8)$ $\to$ 复制胖豆 **$20^\circ$**；
- 齿 3（$0.817$）$\to$ 落入 $[0.8,1.0)$ $\to$ 选中豆 3 **$30^\circ$**。

瘪豆 $10^\circ$ 被无情淘汰，胖豆 $20^\circ$ 成功繁殖两份，新粒子群 $(20^\circ,\ 20^\circ,\ 30^\circ)$ 重置等权 $[1/3,\ 1/3,\ 1/3]$！点估计务必在**重采样之前**用精确权重计算（$N=4$ 累积索引复算见 [E09-03](#e09-03)）。

**两大反例警示**：① 连续多帧不重采样会引发**权重退化**，例如 $3$ 粒子连收 $10$ 帧同观测后中央粒子独占 $98.7\%$ 权重，$N_{\mathrm{eff}}\approx 1.03$；② 重采样后若不加过程噪声抖动会引发**样本贫化**，全部粒子复制成同一值 $30^\circ$ 后失去探索能力，表面 $N_{\mathrm{eff}}=N$ 却已完全失锁。

#### 圆周罗盘避坑：为什么 `(+179° + (-179°)) / 2 = 0°` 是惨案？

点估计最致命的一脚坑在角度环绕上。盯住图 213(b) 的罗盘做一道**暴击口算**：假设说话人站在阵列正背后，两颗等权粒子分别猜在 **$+179^\circ$** 和 **$-179^\circ$**（彼此其实只隔 $2^\circ$）。

- **算术平均惨案**：直接套实数平均 $\frac{+179^\circ+(-179^\circ)}{2}=\mathbf{0^\circ}$——正后方的声源被硬生生指到正前方，误差整整半圈 **$180^\circ$**！
- **单位圆相量合向量救援**：把每颗粒子角 $\phi_i$（弧度）变成单位圆上的箭头 $(\cos\phi_i,\sin\phi_i)$ 再加权相加：

$$C=\frac{1}{2}\bigl(\cos 179^\circ+\cos(-179^\circ)\bigr)\approx -0.99985,\qquad S=\frac{1}{2}\bigl(\sin 179^\circ+\sin(-179^\circ)\bigr)=0.$$

取四象限反正切 $\bar\phi=\operatorname{atan2}(0,\ -0.99985)=\mathbf{180^\circ}$，一秒精准指回正后方！

记下圆周相量均值与集中度合向量长度 $\rho\in[0,1]$ 的通用定义（对跖双峰 $\pm 90^\circ$ 导致 $\rho=0$ 的特例见 [E09-12](#e09-12)）：

$$C=\sum_{i=1}^N w_i\cos\phi_i,\qquad
S=\sum_{i=1}^N w_i\sin\phi_i,\qquad
\bar\phi=\operatorname{atan2}(S,C),\qquad
\rho=\sqrt{C^2+S^2}.\tag{9-13}$$

**2D 圆周 von Mises 分布简明直觉。** 既然角度活在单位圆上而非实数轴上，普通高斯 $\exp(-(\theta-\mu)^2/(2\sigma^2))$ 在 $\pm 180^\circ$ 接缝处会留下截断豁口；**二维圆周 von Mises 分布**只需把指数里的二次差换成天然首尾相接的余弦，就得到圆周上的“正态分布”：

$$f_{\mathrm{vM}}(\theta;\mu,\kappa_{\mathrm{vM}})=\frac{1}{2\pi I_0(\kappa_{\mathrm{vM}})}\exp\!\bigl(\kappa_{\mathrm{vM}}\cos(\theta-\mu)\bigr),\qquad \theta\in[-\pi,\pi).\tag{9-14}$$

其中 $I_0(\cdot)$ 是零阶修正贝塞尔函数归一化常数。小偏角 $\delta=\theta-\mu$ 下 $\cos\delta\approx 1-\delta^2/2$，指数项退化为 $\exp(-\kappa_{\mathrm{vM}}\delta^2/2)$——无量纲集中度 $\kappa_{\mathrm{vM}}\ge 0$ 正好充当局部高斯精度 $1/\sigma^2$。当 $\kappa_{\mathrm{vM}}=0$ 时退化为圆周均匀分布，$\kappa_{\mathrm{vM}}$ 越大钟峰越尖，宽误差圆周粒子滤波应优先采用式(9-14) 作观测似然。

#### 10 行三合一微代码与 `toy10` 故障注入实验

把本节三大核心直觉（KF 跷跷板、3 豆等距梳子、`±179°` 圆周平均）装进 10 行纯 NumPy 代码，亲手算一遍彻底刻进肌肉记忆：

```python
import numpy as np
# 1) KF 信任跷跷板 (与图212同组): 预测2.0°(方差4.0) vs 观测7.0°(方差1.0) -> K=0.80, 后验=6.0°
K = 4.0 / (4.0 + 1.0); x_post = 2.0 + K * (7.0 - 2.0)
# 2) 3豆等距梳子重采样: 权重 [0.1, 0.7, 0.2] 经起点0.15的3齿梳子淘汰瘪豆
x3, w3 = np.array([10., 20., 30.]), np.array([0.1, 0.7, 0.2])
idx = np.searchsorted(np.cumsum(w3), 0.15 + np.arange(3) / 3.0)
# 3) +-179° 圆周平均 vs 算术平均惨案 (0° 差半圈 vs 180° 精准)
ang = np.array([179.0, -179.0]); rad = np.radians(ang)
circ = np.degrees(np.arctan2(np.sin(rad).mean(), np.cos(rad).mean())) % 360
print(f"K={K:.2f}, x+={x_post:.1f} | 梳子={x3[idx]} | 算术={ang.mean():.1f}° vs 圆周={circ:.1f}°")
```

接着在仓库根目录运行完整微玩具 [`micro_toys/toy10_kf_pf_circular.py`](../micro_toys/toy10_kf_pf_circular.py)，通过 `--break` 亲眼触发两种经典故障，并用 `--mode real` 在 G08 真实走动语音上实测跨 `±179°` 接缝追踪：

```bash
.venv/bin/python micro_toys/toy10_kf_pf_circular.py                      # 基线全部正常
.venv/bin/python micro_toys/toy10_kf_pf_circular.py --break linear_mean_179  # 算术平均 0° 误差180°
.venv/bin/python micro_toys/toy10_kf_pf_circular.py --break no_resample      # 关闭梳子重采样 N_eff 坍缩到 1
.venv/bin/python micro_toys/toy10_kf_pf_circular.py --mode real \
  --real-wav assets/real_audio_clinic_v3/audio/g08_t3_walk_kalman_3state.wav
```

##### 圆周 SIR 粒子滤波对数域防下溢与系统重采样完整伪代码

实际声学工程中，直接连乘高斯或 von Mises 似然很容易在强混响跳峰帧发生浮点下溢（权重全变成 `0.0` 引发除以零）。稳健实现须全程在**对数域**累加权重，用缩放贝塞尔函数 $I_{0e}(\kappa)=I_0(\kappa)e^{-\kappa}$ 防止大集中度溢出，并在系统重采样后加入微弱核抖动打破克隆退化：

```python
def wrap_to_pi(angle_rad):
    return (angle_rad + pi) % (2.0 * pi) - pi

def circular_sir_pf_step(particles, log_w, z_obs, dt, beta=1.5, v_bar=0.8,
                         kappa_vm=40.0, p_clutter=0.15, resample_ratio=0.5, rng=None):
    """对数域圆周 SIR 粒子滤波: particles 形状 (N_p, 2) = [theta_rad, omega_rad_s]"""
    N_p = particles.shape[0]
    a = exp(-beta * dt)
    b = v_bar * sqrt(max(1.0 - a ** 2, 0.0))

    # 1. Langevin 阻尼角速度传播 + 圆周方位环绕
    particles[:, 1] = a * particles[:, 1] + b * rng.standard_normal(N_p)
    particles[:, 0] = wrap_to_pi(particles[:, 0] + dt * particles[:, 1])

    # 2. 对数域混合似然更新 (静音缺测 z_obs is None 时跳过, 仅保留扩散)
    if z_obs is not None:
        log_vm = kappa_vm * (cos(z_obs - particles[:, 0]) - 1.0) - log(2.0 * pi * i0e(kappa_vm))
        log_unif = -log(2.0 * pi)
        ll = logaddexp(log(1.0 - p_clutter) + log_vm, log(p_clutter) + log_unif)
        log_w = log_w + ll
        log_w -= logsumexp(log_w)

    w = exp(log_w)
    # 3. 估算点估计务必在重采样之前, 采用单位圆复相量均值防 ±180° 反指
    theta_hat = float(atan2(sum(w * sin(particles[:, 0])), sum(w * cos(particles[:, 0]))))

    # 4. 有效粒子数门限检测 + O(N_p) 等距梳子系统重采样 + 微弱核抖动防贫化
    n_eff = 1.0 / max(float(sum(w ** 2)), 1e-12)
    if n_eff < resample_ratio * N_p:
        cdf = cumsum(w); cdf[-1] = 1.0
        u0 = rng.uniform(0.0, 1.0 / N_p)
        idx = searchsorted(cdf, u0 + arange(N_p) / N_p)
        particles = particles[idx].copy()
        particles[:, 0] = wrap_to_pi(particles[:, 0] + rng.normal(0.0, 0.005, N_p))
        particles[:, 1] += rng.normal(0.0, 0.02, N_p)
        log_w = full(N_p, -log(N_p))
    return particles, log_w, theta_hat, n_eff
```

失效边界提醒：标准联合粒子滤波面临维数灾难。当同时追踪超过 $3$ 名说话人且每源维护位置与速度（联合状态维数 $\ge 12$）时，数百颗粒子在高维空间几乎全落空，此时应切换至 [§9.3.2](#sec-9-3-2) 的 GM-PHD/LMB 或后文的 **RBMCDA**（仅采样离散关联，连续状态交给解析卡尔曼滤波）。

<a name="sec-9-2-4"></a>

#### 9.2.4 单目标追踪仿真与缺测边界

图 21 展示“高斯目标 + $0.1$ 均匀杂波”混合似然粒子滤波（$N=200$）在 $20\%$ 随机墙面假峰与连续 $10$ 帧（第 48～57 帧）说话停顿下的完整轨迹与有效粒子数演化：

![图21 单目标声源粒子滤波追踪与有效粒子数演化](../figures/fig21_tracking.png)

对比图 21 左右两图可得两条关键工程判据：

- **左图 (a)**：大量远离真值的灰色反射散点被混合似然的均匀杂波底垫平稳吸收，红虚线紧贴黑色正弦真值；进入紫色缺测阴影带后，粒子群靠入静默前学到的负向角速度惯性外推，恢复观测后迅速回拢。
- **右图 (b)**：每当权重退化使 $N_{\mathrm{eff}}$ 跌破 $N/2=100$ 即触发重采样；但缺测期（第 48～57 帧）因无新观测乘入，权重保持不变，$N_{\mathrm{eff}}$ 平直停在约 $169$——**不要把缺测期的高 $N_{\mathrm{eff}}$ 误判为“很有把握”**，它只代表权重没再分化，粒子空间散布其实正随过程噪声持续发散。

配套纯 NumPy 模块 [`codes/chapters/ch09/core/tracking.py`](../codes/chapters/ch09/core/tracking.py) 封装了秒单位常速度卡尔曼滤波 `ConstantVelocityKalman`（内置 Joseph 式(9-8) 与环绕）及对数域防下溢圆周粒子滤波 `CircularParticleFilter`，跨章基线入口为 `.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines`。

<a name="sec-9-2-5"></a>

#### 9.2.5 运动模型切换与非线性观测选型骨架 `[★★ 进阶选读]`

> 首遍阅读可直接进入 [§9.3 多目标追踪](#sec-9-3)；需要处理非均匀帧率、分布式坐标融合、启停机动或三维球面追踪时再深入本节。完整 Itô 随机积分推导与 UKF 四阶矩证明已收拢至[进阶深度手册 §三](../deep-dives/separation-tracking-advanced.md#三声源追踪进阶itô-随机微分方程ukf-四阶矩与-gm-phd--ospa)。

**1. 非等间隔步长与室内阻尼速度模型。** 跳帧或异步到达会产生变步长 $h>0$（$\mathrm s$）。连续白角加速度（强度 $q$，单位 $\mathrm{deg}^2/\mathrm s^3$）驱动的常速度模型满足半群自洽 $\mathbf Q(2h)=\mathbf F(h)\mathbf Q(h)\mathbf F(h)^\top+\mathbf Q(h)$（推导见 [E09-04](#e09-04)）：

$$\mathbf F(h)=\begin{bmatrix}1&h\\0&1\end{bmatrix},\qquad
\mathbf Q(h)=q\begin{bmatrix}h^3/3&h^2/2\\h^2/2&h\end{bmatrix}.\tag{9-15}$$

为避免说话人停步静默时匀速惯性把波束带跑，[Ward 等（2003）](https://doi.org/10.1109/TSA.2003.818112) 引入阻尼率 $\beta>0$、稳态速度标准差 $\bar v$ 的 **Langevin（OU）阻尼速度模型**：令 $a=e^{-\beta h}$、$b=\bar v\sqrt{1-a^2}$，离散更新为 $\dot\theta_t=a\dot\theta_{t-1}+bu_t$（$u_t\sim\mathcal N(0,1)$），静默期速度自动衰减向零。精确连续离散化 $\mathbf F_{\mathrm{OU}},\mathbf Q_{\mathrm{OU}}$ 详见[进阶深度手册 §3.1](../deep-dives/separation-tracking-advanced.md#31-非等间隔白加速度与-itô-随机微分方程精确离散化ou-过程)。

##### 运动学三剑客：CV / CA / Langevin-OU / Singer 机动模型与小步长防相消展开

真实会议室与移动机器人场景中的说话人运动横跨“原地站立、平稳踱步、突然启停与急转头”四种形态。下面把四大动力学模型放在同一坐标系下直接对照其物理方程与离散矩阵（步长记 $T>0$）：

- **恒速（CV）与恒加速（CA）**：CV 取状态 $[\theta,\dot\theta]^\top$，由式(9-15) 给出；CA 扩展为三维 $[\theta,\dot\theta,a]^\top$，在匀速段易把噪声当加速度放大，在静默段更会按二次曲线甩飞；
- **Langevin（OU）阻尼速度模型**：速度服从 $\mathrm dv=-\beta v\,\mathrm dt+\bar v\sqrt{2\beta}\,\mathrm dW(t)$，令 $a=e^{-\beta T}$，精确离散矩阵为：

$$\mathbf F_{\mathrm{OU}}=\begin{bmatrix}1&\frac{1-a}{\beta}\\0&a\end{bmatrix},\qquad
\mathbf Q_{\mathrm{OU}}=\bar v^2\begin{bmatrix}\frac{2\beta T-3+4a-a^2}{\beta^2}&\frac{(1-a)^2}{\beta}\\\frac{(1-a)^2}{\beta}&1-a^2\end{bmatrix}.$$

当停顿时长远超 $1/\beta$ 时速度自然衰减至零，因此 Langevin（OU）是室内停走说话人的默认单模型基座。

- **Singer 相关机动加速度模型**（[Singer, 1970](https://doi.org/10.1109/TAES.1970.310128)）：为了应对急转弯、突然折返或机器人急转，把加速度建模为一阶指数相关高斯—马尔可夫过程 $\dot a(t)=-\alpha a(t)+w(t)$（机动衰减率 $\alpha=1/\tau_m$，稳态加速度方差 $\sigma_m^2$，白噪声强度 $2\alpha\sigma_m^2$）。对三维状态 $[\theta,\dot\theta,a]^\top$ 令无量纲步长 $u=\alpha T$、$e_1=e^{-u}$，精确离散转移阵与噪声协方差（零跳步 Itô 积分证明及标定表见[进阶深度手册 §3.4](../deep-dives/separation-tracking-advanced.md#34-singer-机动加速度动力学模型与小步长防相消离散化)）为：

$$\mathbf F_{\mathrm{Singer}}=\begin{bmatrix}1&T&\dfrac{u-1+e_1}{\alpha^2}\\0&1&\dfrac{1-e_1}{\alpha}\\0&0&e_1\end{bmatrix},\qquad
\mathbf Q_{\mathrm{Singer}}=\begin{bmatrix}q_{11}&q_{12}&q_{13}\\q_{12}&q_{22}&q_{23}\\q_{13}&q_{23}&q_{33}\end{bmatrix},$$

其中 $q_{11}=\frac{\sigma_m^2}{\alpha^4}(1-e^{-2u}+2u+\frac{2}{3}u^3-2u^2-4ue_1)$，$q_{12}=\frac{\sigma_m^2}{\alpha^3}(e^{-2u}+1-2e_1+2ue_1-2u+u^2)$，$q_{13}=\frac{\sigma_m^2}{\alpha^2}(1-e^{-2u}-2ue_1)$，$q_{22}=\frac{\sigma_m^2}{\alpha^2}(4e_1-3-e^{-2u}+2u)$，$q_{23}=\frac{\sigma_m^2}{\alpha}(1-e_1)^2$，$q_{33}=\sigma_m^2(1-e^{-2u})$。

**小步长 $u=\alpha T<10^{-3}$ 数值防相消边界**：在 IEEE 754 双精度下，当 $u=10^{-4}$ 时直接计算 $q_{11}$ 括号内的指数减多项式会因灾难性相消翻转成负值 $-1.14\times 10^{-17}$（真值为 $+1.00\times 10^{-21}$），瞬间破坏协方差半正定性。工程代码必须在 $u<10^{-3}$ 时自动切入显式泰勒展开（将全部六个元素相对误差压至 $<4\times 10^{-10}$）：

```text
步长 T 与物理场景 ──► 运动特征判定
  ├── 平缓匀速步行 ─────────► CV (2D): 式(9-15) F_CV, Q_CV
  ├── 室内停走 (默认首选) ──► Langevin/OU (2D): 阻尼 β, 静默自动归零
  └── 急转头 / 机器人急转 ──► Singer (3D): 机动率 α=1/τ_m
                                └─ u=αT < 1e-3 时切泰勒展开防相消
        └──────────────────► 可选 IMM 交互多模型 (输入混合→并行KF→融合)
```

```python
def singer_F_Q(T, alpha, sigma_m):
    """数值安全的 Singer 机动模型精确离散 (F, Q) 构造器"""
    u = alpha * T
    c = 2.0 * alpha * (sigma_m ** 2)
    if u < 1e-3:
        # 小 u 防灾难性相消: 切换三阶显式泰勒展开 (对应 CA 极限)
        F = array([
            [1.0, T, T**2 * (0.5 - u/6.0 + u**2/24.0 - u**3/120.0)],
            [0.0, 1.0, T * (1.0 - 0.5*u + u**2/6.0 - u**3/24.0)],
            [0.0, 0.0, exp(-u)],
        ])
        q11 = c * T**5 * (1.0/20.0 - u/36.0 + 5.0*u**2/504.0)
        q12 = c * T**4 * (1.0/8.0  - u/12.0 + 5.0*u**2/144.0)
        q13 = c * T**3 * (1.0/6.0  - u/6.0  + 11.0*u**2/120.0)
        q22 = c * T**3 * (1.0/3.0  - u/4.0  + 7.0*u**2/60.0)
        q23 = c * T**2 * (0.5      - 0.5*u  + 7.0*u**2/24.0)
        q33 = c * T    * (1.0      - u      + 2.0*u**2/3.0)
        return F, array([[q11, q12, q13], [q12, q22, q23], [q13, q23, q33]])
    e1, e2 = exp(-u), exp(-2.0 * u)
    F = array([[1.0, T, (u - 1.0 + e1) / alpha**2],
               [0.0, 1.0, (1.0 - e1) / alpha],
               [0.0, 0.0, e1]])
    s2 = sigma_m ** 2
    q11 = s2 / alpha**4 * (1.0 - e2 + 2.0*u + (2.0/3.0)*u**3 - 2.0*u**2 - 4.0*u*e1)
    q12 = s2 / alpha**3 * (e2 + 1.0 - 2.0*e1 + 2.0*u*e1 - 2.0*u + u**2)
    q13 = s2 / alpha**2 * (1.0 - e2 - 2.0*u*e1)
    q22 = s2 / alpha**2 * (4.0*e1 - 3.0 - e2 + 2.0*u)
    q23 = s2 / alpha    * ((1.0 - e1) ** 2)
    q33 = s2            * (1.0 - e2)
    Q = array([[q11, q12, q13], [q12, q22, q23], [q13, q23, q33]])
    return F, 0.5 * (Q + Q.T)
```

手算与边界检验：当 $\tau_m=1\ \mathrm s$（$\alpha=1\ \mathrm s^{-1}$）、$T=0.1\ \mathrm s$（$u=0.1$）时，$e_1\approx 0.90484$，转移阵第三列为 $[0.00484,\ 0.09516,\ 0.90484]^\top$，略小于 CA 的 $[0.005,\ 0.1,\ 1.0]^\top$，体现加速度阻尼效应。需注意 Singer 仅衰减加速度而不衰减速度，长静默期仍需搭配超时冻结或与 OU 组成 IMM；若载体本身高速甩头（如 AR 眼镜或机器人转头），则须先叠加后文的 IMU 角速度前馈补偿。

**2. 非线性观测：EKF 切线雅可比 vs UKF 代表点。** 状态取平面位置 $[x,y,\dot x,\dot y]^\top$、阵心 $(x_0,y_0)$、相对位移 $(a,b)=(x-x_0,y-y_0)$、$r^2=a^2+b^2>0$ 时，对本书方位角 $h=\operatorname{atan2}(a,b)$ 求偏导得 **EKF 观测雅可比**（复算见 [E09-10](#e09-10)）：

$$\mathbf H_t=\nabla_{\vec s}h(\hat{\vec s}_t^-)=\begin{bmatrix}b/r^2&-a/r^2&0&0\end{bmatrix},\qquad
\nu_t=\operatorname{wrap}_\pi\!\bigl(z_t-h(\hat{\vec s}_t^-)\bigr).\tag{9-16}$$

EKF 只保留一阶切线，在角度误差较大时会丢掉圆弧曲率：例如 $y=r_0\cos\delta\theta$（$r_0=2\ \mathrm m,\ \sigma_\theta=0.4\ \mathrm{rad}$）精确期望为 $r_0 e^{-\sigma_\theta^2/2}\approx 1.846\ \mathrm m$，EKF 却高估为 $2.00\ \mathrm m$。

**无迹卡尔曼滤波（UKF）**（[Julier & Uhlmann, 2004](https://doi.org/10.1109/JPROC.2003.823141)）免去求导，对 $L$ 维先验 $(\vec m,\mathbf P)$ 令 $\lambda=\alpha^2(L+\kappa)-L$、$\mathbf A\mathbf A^\top=(L+\lambda)\mathbf P$，生成 $2L+1$ 个对称 Sigma 点 $\vec\chi_0=\vec m,\ \vec\chi_i=\vec m+\vec A_i,\ \vec\chi_{i+L}=\vec m-\vec A_i$。

各点权重取 $W_0^{(m)}=\lambda/(L+\lambda)$、$W_0^{(c)}=W_0^{(m)}+1-\alpha^2+\beta$、$W_i=1/[2(L+\lambda)]$，高斯先验推荐 $\beta=2$。把代表点直接穿过非线性函数 $h(\cdot)$ 加权求矩，即可将上述极坐标余弦误差从 $0.154\ \mathrm m$ 骤降至 $0.0041\ \mathrm m$。完整四阶矩展开与负权证明见[进阶深度手册 §3.2](../deep-dives/separation-tracking-advanced.md#32-ekf-曲率偏差与-ukf-四阶矩精确展开)，偶函数边界见 [E09-11](#e09-11)。

##### 完整圆周 UKF（2n+1 Sigma 点、交叉协方差与卡尔曼增益）推导与伪代码

当 UKF 用于方位角量测 $z_k=\operatorname{atan2}(x-x_0, y-y_0)+w_k$ 时，除了常规五步递推，必须解决两大工程陷阱：① **经典教材常设 $\alpha=10^{-3}$**，导致中心协方差权重 $W_0^{(c)}$ 变成极大负数，数值舍入下轻易令新息方差 $S$ 或后验协方差 $\mathbf P$ 失去正定性，声学工程建议取 $\alpha\in[0.5, 1.0],\ \kappa=0,\ \beta=2$，或改用平方根 SR-UKF（[van der Merwe & Wan, 2001](https://doi.org/10.1109/ICASSP.2001.940586)）；② **Sigma 点观测跨 $\pm\pi$ 接缝**，预测观测均值与残差必须全程执行单位圆相量均值与 `wrap_to_pi`。完整更新方程如下：

$$\begin{aligned}
\mathcal Z_i&=h(\vec\chi_i),\qquad
\hat z=\operatorname{atan2}\!\left(\sum_{i=0}^{2L}W_i^{(m)}\sin\mathcal Z_i,\ \sum_{i=0}^{2L}W_i^{(m)}\cos\mathcal Z_i\right),\\
\delta z_i&=\operatorname{wrap}_\pi(\mathcal Z_i-\hat z),\qquad
S=R_{\mathrm{obs}}+\sum_{i=0}^{2L}W_i^{(c)}\delta z_i^2,\\
\vec P_{xz}&=\sum_{i=0}^{2L}W_i^{(c)}(\vec\chi_i-\hat{\vec s}^-)\,\delta z_i,\qquad
\vec K=\vec P_{xz}S^{-1},\\
\hat{\vec s}^+&=\hat{\vec s}^-+\vec K\,\operatorname{wrap}_\pi(z_k-\hat z),\qquad
\mathbf P^+=\mathbf P^--\vec K S\vec K^\top.
\end{aligned}$$

```text
[圆周安全 UKF] Cholesky 造 2L+1 Sigma 点 (α∈[0.5,1.0])
  ──► 传播过 h(x)=atan2(x-x0, y-y0)
  ──► 复圆均值 z_hat + 残差 wrap_to_pi(Z_i - z_hat)
  ──► 算 S, 交叉协方差 P_xz, 增益 K = P_xz / S ──► 更新 (x+, P+)
```

```python
def circular_ukf_step(x_prev, P_prev, z_obs, F, Q, R_var, alpha=0.6, beta=2.0, kappa=0.0):
    """圆周安全 UKF: 2D 状态 [x, y, vx, vy], 方位量测 atan2(x, y)"""
    L = len(x_prev)
    lam = (alpha ** 2) * (L + kappa) - L
    x_pred = F @ x_prev
    P_pred = F @ P_prev @ F.T + Q
    P_pred = 0.5 * (P_pred + P_pred.T) + 1e-9 * eye(L)
    if z_obs is None:
        return x_pred, P_pred

    # 1. 构造 2L+1 个对称 Sigma 点与非对称权重 Wm / Wc
    A = cholesky((L + lam) * P_pred)
    sigmas = zeros((2 * L + 1, L), dtype=float64)
    sigmas[0] = x_pred
    for i in range(L):
        sigmas[1 + i]     = x_pred + A[:, i]
        sigmas[1 + L + i] = x_pred - A[:, i]
    Wm = full(2 * L + 1, 0.5 / (L + lam)); Wm[0] = lam / (L + lam)
    Wc = Wm.copy(); Wc[0] += (1.0 - alpha ** 2 + beta)

    # 2. 经非线性观测映射, 全程使用单位圆均值与圆周环绕残差
    Z_sig = arctan2(sigmas[:, 0], sigmas[:, 1])   # 本书约定: +y 为 0°, 向 +x 顺时针为正
    z_hat = float(atan2(sum(Wm * sin(Z_sig)), sum(Wm * cos(Z_sig))))
    dz = wrap_to_pi(Z_sig - z_hat)
    S = max(float(R_var + sum(Wc * (dz ** 2))), 1e-9)
    P_xz = sum((Wc * dz)[:, None] * (sigmas - x_pred), axis=0)
    K_g = P_xz / S

    x_post = x_pred + K_g * wrap_to_pi(z_obs - z_hat)
    P_post = P_pred - S * outer(K_g, K_g)
    return x_post, 0.5 * (P_post + P_post.T)
```

失效边界提醒：UKF 仍是单峰高斯近似，面对强墙面镜像形成的双峰分布时会落向两峰空隙，且对严格偶函数观测（如 $h(x)=x^2$，见 [E09-11](#e09-11)）交叉协方差 $P_{xz}=0$ 导致零增益。多峰场景须改用粒子滤波或高斯混合滤器。

**3. 交互多模型（IMM）与高斯混合均值扩散律。** 说话人在站立与走动间频繁切换时，**IMM**（[Blom & Bar-Shalom, 1988](https://doi.org/10.1109/9.1299)）并行维护 $M$ 个运动模式，每帧起跑前按转移矩阵 $\mathbf T$ 逆向混匀初态。这里先记牢全章复用的**引理 9-1（高斯混合均值扩散律）**：把权重 $w_i$、均值 $\vec m_i$、协方差 $\mathbf P_i$ 的多团高斯压回单高斯时，总协方差等于“各团内部方差加权平均 + 各团均值分歧外积”：

$$\bar{\vec m}=\sum_i w_i\vec m_i,\qquad
\vec\delta_i=\vec m_i-\bar{\vec m},\qquad
\bar{\mathbf P}=\sum_i w_i\bigl(\mathbf P_i+\vec\delta_i\vec\delta_i^\top\bigr).\tag{9-17}$$

IMM 每帧执行四步：

1. 逆向混合初态：由 $c_j=\sum_i\mu_i T_{ij}$ 与 $\mu_{i|j}=\mu_i T_{ij}/c_j$，代入式(9-17) 拌出 $(\hat{\vec s}_j^0,\mathbf P_j^0)$；
2. 各模式并行执行预测与更新；
3. 用含归一化系数的完整对数似然 $\ell_j=-\frac{1}{2}\ln(2\pi S_j)-\frac{\nu_j^2}{2S_j}$ 经 log-sum-exp 更新模式后验 $\mu_j^+\propto c_j e^{\ell_j}$；
4. 再次代入式(9-17) 融合输出 $(\bar{\vec s},\bar{\mathbf P})$。缺测时跳过第 3 步令 $\vec\mu^+=\vec\mu\mathbf T$，完整有理数复算见 [E09-09](#e09-09) 与 [E09-18](#e09-18)。

![图125：极坐标非线性变换中 EKF 与 UKF 对比及 IMM 四阶段交互混合闭环](../figures/fig125_ekf_ukf_imm_tracking.png)

紧对照图 125 即可把非线性与多模型两条线合成一图：左图 (a) 中 EKF 虚线椭圆中心仍滞留在切点 $y=2.0\ \mathrm m$，UKF 的 Sigma 点均值紧贴弯曲点云真实质心 $1.85\ \mathrm m$；右图 (b) 把 IMM 交互混合 → 并行滤波 → 似然更新 → 总体融合四步串成清晰闭环。

**4. 三维姿态旋转、切平面投影与球面 vMF 共轭更新 `[★★★ 专题深化]`。** 移动设备三维追踪须统一单位方向向量参考系。设水平方位 $\theta$（$+y$ 向 $+x$ 为正）、俯仰角 $\phi_{\mathrm{el}}$（朝 $+z$ 为正），阵列系到世界系旋转矩阵 $\mathbf R_{\mathrm{WA}}\in\mathrm{SO}(3)$，则单位向量转换、径向滤除切平面投影与立体角面积元（$\beta=\phi_{\mathrm{el}}$）为：

$$\begin{aligned}
\vec u_{\mathrm A}&=\begin{bmatrix}\cos\phi_{\mathrm{el}}\sin\theta\\\cos\phi_{\mathrm{el}}\cos\theta\\\sin\phi_{\mathrm{el}}\end{bmatrix},\qquad
\vec u_{\mathrm W}=\mathbf R_{\mathrm{WA}}\vec u_{\mathrm A},\qquad
\mathbf J=\frac{\mathbf I-\vec u\vec u^\top}{\|\vec v\|_2},\qquad
\mathbf C_u\approx\mathbf J\mathbf C_v\mathbf J^\top,\qquad
\mathrm d\Omega=\cos\beta\,\mathrm d\theta\,\mathrm d\beta.
\end{aligned}\tag{9-18}$$

球面 **von Mises–Fisher（vMF）分布** $f(\vec u;\vec m,k)=\frac{k}{4\pi\sinh k}e^{k\vec m^\top\vec u}$ 彻底消除天顶极点奇异。与方向似然 $\propto e^{k_y\vec y^\top\vec u}$ 相乘得闭式自然参数矢量相加更新：$\vec\eta^+=k_0\vec m_0+k_y\vec y$，$k_+=\|\vec\eta^+\|_2$，$\vec m_+=\vec\eta^+/k_+$，欧氏期望 $\mathbb E[\vec u]=(\coth k_+-1/k_+)\vec m_+$（完整复算见 [E09-20](#e09-20)）。

<a name="sec-9-3"></a>

### 9.3 多目标追踪

<a name="sec-9-3-1"></a>

#### 9.3.1 数据关联与目标数

多名说话人同时发声、轮流接话或走动交叉时，定位器每帧交出的是无标签观测集合 $Z_t=\{z_{t,1},\ldots,z_{t,m_t}\}$。因停顿漏检与反射虚警，观测数 $m_t$ 未必等于真实人数。多目标追踪因此必须同步回答两问：**数据关联**（哪条观测配哪条轨迹）与**基数估计**（场内究竟有几人）。下表梳理五类主流路线：

| 方法族 | 代表算法 | 核心思想 | 声学优势与代价 |
|---|---|---|---|
| 硬指派关联 | **GNN（匈牙利算法）** | 在马氏门控内求总代价最小的一对一硬配对 | 实现轻量、速度极快；交叉区微噪易引发 ID 互换 |
| 软关联 / 延迟判决 | **JPDA / MHT** | 枚举合法联合事件做软权重融合，或留树等后续帧裁决 | 交叉区保稳健与诚实不确定度；密集源组合数膨胀 |
| **无标签 RFS** | **PHD / GM-PHD / CPHD** | 递推一阶强度函数，面积即人数，免显式关联枚举 | 计算降为多项式级、原生处理生灭；本身无 ID 标签 |
| **带标签 RFS** | **LMB / $\delta$-GLMB** | 为每个潜在源绑定出生标签与存在概率 $r^{(i)}$ | 原生输出带持续 ID 的轨迹；需谨慎截断假设 |
| 检测前追踪 / 神经 | **TBD / 序列网络** | 跳过寻峰阈值，直接消费连续 SRP-PHAT 空间谱或端到端时序 | 保留低信噪比弱音节；要求谱尺度跨帧自洽或域匹配 |

<a name="sec-9-3-2"></a>

#### 9.3.2 硬/软数据关联与 PHD“面积数人数 + 观测分蛋糕”

先看两条传统关联路线——**GNN 硬指派**与 **JPDA 软关联**。如图 105 所示，收到无标签观测后，先用各轨迹的马氏门控椭圆 $d_{ij}^2\le\gamma_G$ 拦下远处杂波；进入门内重叠区后，两派分道扬镳：

![图105：多目标马氏门控椭圆、匈牙利硬指派与 JPDA 软权重对比](../figures/fig105_multitarget_gating_jpda.png)

- **GNN 增广代价矩阵**：对 $T$ 条轨迹与 $m$ 条观测，把 $T\times m$ 马氏代价块（超门限填 $+\infty$）与右侧 $T\times T$ 漏检对角块（对角元填门限罚值 $\gamma_G$）拼成增广阵，用匈牙利算法求总代价最小的全局 $0/1$ 一对一配对。注意“总代价最小”不等同于“配对数最大”，且交叉区硬配对容易把协方差缩得过于自信。
- **JPDA 联合概率软关联**：枚举全部合法的一对一联合事件 $A$（每轨至多配一测、每测至多归一轨；检出率 $p_D$、泊松杂波密度 $\lambda_{\mathrm c}$），按联合事件权重归一后边缘求和得软权重 $\beta_{ij}$，再代入**引理 9-1（式 9-17）**诚实加上关联分歧扩散项（双轨交叉复算见 [E09-23](#e09-23)）：

$$\begin{aligned}
L(A)&=(1-p_D)^{T-|A|}\prod_{(i,j)\in A}\frac{p_D\,\mathcal N(\vec z_j;\hat{\vec z}_i,\mathbf S_{ij})}{\lambda_{\mathrm c}},\qquad
\beta_{ij}=\sum_{A:\,(i,j)\in A}\frac{L(A)}{\sum_{A'}L(A')},\\
\bar{\vec m}_i&=\sum_j\beta_{ij}\vec m_{ij},\qquad
\bar{\mathbf P}_i=\sum_j\beta_{ij}\bigl(\mathbf P_{ij}+(\vec m_{ij}-\bar{\vec m}_i)(\vec m_{ij}-\bar{\vec m}_i)^\top\bigr).
\end{aligned}\tag{9-19}$$

当两条轨迹在交叉瞬间完全对称时，JPDA 把归属不确定度摊进协方差，但仍可能引发轨迹合并；**MHT** 则把两个分支留在假设树里，等下一帧两人拉开速度差后再剪枝裁决。

##### 多目标数据关联三剑客：GNN 匈牙利、JPDA 确认矩阵手算与 MHT $N$-scan 剪枝

把“硬配对、软加权、延迟树”三条经典关联路线一次拆透，先看整体数据流差异：

```text
无标签观测集 Z_k ──► 逐轨马氏门控 (d_jt^2 <= γ) ──► 拆连通分量集群
  ├── GNN (匈牙利): 拼 T×(m+T) 增广代价阵 ──► 唯一硬配对 (快但交叉易换号)
  ├── JPDA (软关联): 确认矩阵 Ω → 枚举可行事件 Θ → 边缘 β_jt → 含漏检更新
  └── MHT (多假说): 保留竞争分支建假设树 → 累积多帧似然 → N-scan 剪枝定稿
```

**1. JPDA 五步完整闭环与 $2\times 2$ 确认矩阵手算例**（[Fortmann 等, 1983](https://doi.org/10.1109/JOE.1983.1145560)）：设集群内有 $N_t$ 条确认轨迹与 $m_k$ 条门内量测：

- **确认矩阵 $\boldsymbol\Omega\in\{0,1\}^{m_k\times(N_t+1)}$**：第 $0$ 列全为 $1$ 表示杂波，第 $j$ 行 $t$ 列在 $d_{jt}^2\le\gamma_G$ 时置 $1$；
- **可行联合事件 $\hat{\boldsymbol\Omega}(\Theta)$**：满足“每条量测至多源于 $1$ 个真实目标”与“每个目标至多产生 $1$ 条量测”两条排斥规则；
- **含漏检项与关联膨胀项的完整后验更新**：记漏检概率 $\beta_{0t}=1-\sum_{j=1}^{m_k}\beta_{jt}$、加权新息 $\bar{\vec\nu}_t=\sum_{j=1}^{m_k}\beta_{jt}\vec\nu_{jt}$，则：

$$\hat{\vec x}_{t|k}=\hat{\vec x}_t^-+\mathbf K_t\bar{\vec\nu}_t,\qquad
\mathbf P_{t|k}=\underbrace{\beta_{0t}\mathbf P_t^-}_{\text{漏检保先验}}+\underbrace{(1-\beta_{0t})(\mathbf I-\mathbf K_t\mathbf H)\mathbf P_t^-}_{\text{检出收缩项}}+\underbrace{\mathbf K_t\!\left(\sum_{j=1}^{m_k}\beta_{jt}\vec\nu_{jt}\vec\nu_{jt}^\top-\bar{\vec\nu}_t\bar{\vec\nu}_t^\top\right)\mathbf K_t^\top}_{\text{关联分歧膨胀项 }\tilde{\mathbf P}_t}.$$

**纸笔手算例（$N_t=2$ 轨 $\times m_k=2$ 量测交叉门控）**：设轨 1 预测 $-0.5^\circ$、轨 2 预测 $+0.5^\circ$，量测 $z_1=-0.4^\circ, z_2=+0.4^\circ$，两轨均落入对方门内，确认矩阵 $\boldsymbol\Omega=\begin{bmatrix}1&1&1\\1&1&1\end{bmatrix}$。取 $P^-=R_{\mathrm{obs}}=2.0\ \mathrm{deg}^2$（$S=4.0, K=0.5$）、$P_D=0.9, P_G=1, \lambda_{\mathrm c}=0.02$，共可列举 $7$ 个可行联合事件（全杂波 $1$ 个、单检出 $4$ 个、双检出顺接 $\Theta_{\mathrm{str}}$ 与交叉 $\Theta_{\mathrm{swp}}$ 共 $2$ 个）。

计算似然：顺接残差均为 $0.1^\circ$，单目标高斯密度 $g_{\mathrm{near}}\approx 0.1992$；交叉残差均为 $0.9^\circ$，$g_{\mathrm{far}}\approx 0.1803$。由于 $P_D g/\lambda_{\mathrm c}\approx 8.1\sim 9.0$ 远大于漏检因子 $1-P_D=0.1$，双检出主导全局：权重比 $w_{\mathrm{str}}:w_{\mathrm{swp}}=(0.1992)^2:(0.1803)^2\approx 1.22:1$，归一得 $\beta_{11}\approx 0.542$、$\beta_{21}\approx 0.443$、$\beta_{01}\approx 0.015$。轨 1 的软组合新息为 $\bar\nu_1=0.542\times(+0.1^\circ)+0.443\times(+0.9^\circ)=+0.453^\circ$，关联分歧项自动把方差额外抬高 $\tilde P_1\approx 0.040\ \mathrm{deg}^2$，避免了 GNN 硬指派在交叉瞬间盲目收紧协方差。

```python
def jpda_cluster_update(tracks, z_list, H, R, P_D=0.85, P_G=0.99, lam_c=0.05, gate_gamma=9.21):
    """JPDA 核心五步: 确认矩阵 Ω -> 枚举可行联合事件 -> 边缘概率 β_jt -> 含漏检更新"""
    N_t, m_k = len(tracks), len(z_list)
    S_l, K_l, val, like_mat = [], [], zeros((m_k, N_t), dtype=bool), zeros((m_k, N_t))
    nu_mat = zeros((m_k, N_t, H.shape[0]))
    for t, trk in enumerate(tracks):
        S = 0.5 * (H @ trk["P"] @ H.T + R + (H @ trk["P"] @ H.T + R).T)
        S_l.append(S); K_l.append(trk["P"] @ H.T @ inv(S))
        for j, z in enumerate(z_list):
            nu = wrap_angle_vec(z - H @ trk["m"]); nu_mat[j, t] = nu
            d2 = float(nu @ solve(S, nu))
            if d2 <= gate_gamma:
                val[j, t] = True
                like_mat[j, t] = exp(-0.5 * d2) / sqrt(max(det(2.0 * pi * S), 1e-18))

    beta = zeros((m_k, N_t)); p_total = 0.0; assign = []
    def dfs(j, used_t, prob):
        nonlocal p_total
        if j == m_k:
            miss = N_t - len(used_t)
            w_ev = prob * ((1.0 - P_D * P_G) ** miss)
            p_total += w_ev
            for jj, tt in assign: beta[jj, tt] += w_ev
            return
        dfs(j + 1, used_t, prob * lam_c)  # 量测 j 判为杂波
        for t in range(N_t):
            if val[j, t] and t not in used_t:
                assign.append((j, t)); used_t.add(t)
                dfs(j + 1, used_t, prob * P_D * like_mat[j, t])
                used_t.remove(t); assign.pop()
    dfs(0, set(), 1.0)
    beta /= max(p_total, 1e-30)

    for t, trk in enumerate(tracks):
        b0 = max(1.0 - float(sum(beta[:, t])), 0.0)
        nu_bar = sum(beta[j, t] * nu_mat[j, t] for j in range(m_k))
        P_spr = sum(beta[j, t] * outer(nu_mat[j, t], nu_mat[j, t]) for j in range(m_k)) - outer(nu_bar, nu_bar)
        trk["m"] = trk["m"] + K_l[t] @ nu_bar
        P_det = (eye(len(trk["m"])) - K_l[t] @ H) @ trk["P"]
        P_new = b0 * trk["P"] + (1.0 - b0) * P_det + K_l[t] @ P_spr @ K_l[t].T
        trk["P"] = 0.5 * (P_new + P_new.T)
    return tracks, beta
```

**2. MHT 多假说追踪与 $N$-scan 剪枝**（[Reid, 1979](https://doi.org/10.1109/TAC.1979.1102177)）：JPDA 每帧都会把多条分支压回单高斯，双人紧贴同行时容易出现轨迹粘连合并（coalescence）。**面向轨迹的多假说追踪（TOMHT）**为每条轨迹维护一棵分支假设树，每帧累积对数似然比得分 $\Delta L=\ln\frac{P_D\,\mathcal N(\vec\nu;\vec 0,\mathbf S)}{\lambda_{\mathrm c}}$（漏检记 $\ln(1-P_D)$），通过求解最大权独立集选出全局最优无冲突假设集合，再执行 **$N$-scan 剪枝**（回溯 $N$ 帧，如 $N=3\sim 5$，只保留当前最优路径的祖先根节点，剪掉全部竞争子树），以 $N$ 帧延迟换取交叉场景极低的身份切换率。失效边界：当密集杂波令集群规模超过 6～8 个目标时，JPDA 与 MHT 的枚举复杂度均急剧上升，须配合 Murty Top-$K$ 近似或转向随机有限集（RFS）。

![图240：圆周 UKF、对数域粒子滤波与 GNN、JPDA、MHT 多目标关联追踪流程](../figures/fig240_ukf_pf_jpda_mht_tracking_flow.png)

图 240 把单目标非线性圆周滤波与多目标经典关联闭环合为一图。上排对照圆周 UKF 与对数域 SIR 粒子滤波，下排并列给出 GNN 硬指派、JPDA 软加权与 MHT $N$-scan 剪枝闭环。

#### 绕开 $N!$ 关联爆炸：PHD“曲线下面积数人数 + 观测分蛋糕”

一旦会议室进出四五个人，枚举全部一对一合法事件很快面临 $N!$ 组合爆炸。**概率假设密度（PHD）滤波**换了一个天才视角：不再给每个人单独排号，而是直接维护一条铺在方向轴上的“人数密度曲线”——强度函数 $D_t(\theta)$！先看图 214 的两幅漫画直觉：

![图214：PHD 多目标追踪直觉：曲线下面积数人数 + 观测分蛋糕免关联](../figures/fig214_phd_area_cake_intuition.png)

- **图 214(a)（曲线下面积 = 期望人数）**：曲线在 $-35^\circ$ 和 $+40^\circ$ 鼓起两座山峰，各自面积约为 $1.0$，总积分 $\int D(\theta)\,\mathrm d\theta = 2.0$，一眼读出“场内期望有 $2$ 位说话人、分别在 $-35^\circ$ 与 $+40^\circ$”；有人闭嘴离开，对应山峰自动矮下去消亡；有人新开口，新生底峰立刻拔地而起。
- **图 214(b)（“观测分蛋糕”免关联更新）**：本帧新到一条 DOA 观测 $z=-32^\circ$，把它当成“$1$ 份观测蛋糕”，不用纠结“它究竟绝对属于谁”，而是按距离似然软切分——近邻峰 1（$-35^\circ$）拿走 $82\%$ 权重瞬间长高确认，远端峰 2（$+40^\circ$）只分得 $8\%$ 几无变化，杂波项 $\kappa(z)$ 兜底 $10\%$ 吸收误检！这就把阶乘级配对一举降为多项式级运算。

在独立点目标、存活率 $p_S$、检出率 $p_D$、新生强度 $\gamma_{\mathrm b,t}$ 与泊松杂波 $\kappa_t$ 下，PHD 递推（**GM-PHD** 即以高斯混合闭式实现，[Vo & Ma, 2006](https://doi.org/10.1109/TSP.2006.881190)；完整推导见[进阶深度手册 §3.3](../deep-dives/separation-tracking-advanced.md#33-多目标递推gm-phd-lmb-与-ospa--gospa--mota)）简明写为“预测（存活 + 新生）”与“更新（漏检留存 + 观测分蛋糕）”两拍：

$$\begin{aligned}
D_{t|t-1}(\vec x)&=\gamma_{\mathrm b,t}(\vec x)+\int f_t(\vec x\mid\vec\xi)p_S(\vec\xi)D_{t-1}(\vec\xi)\,\mathrm d\vec\xi,\\
D_t(\vec x)&=(1-p_D)D_{t|t-1}(\vec x)+\sum_{\vec z\in Z_t}\frac{p_D\,g_t(\vec z\mid\vec x)D_{t|t-1}(\vec x)}{\kappa_t(\vec z)+\int p_D\,g_t(\vec z\mid\vec\xi)D_{t|t-1}(\vec\xi)\,\mathrm d\vec\xi}.
\end{aligned}\tag{9-20}$$

**1 峰裂变 2 峰速算（对齐图 156(a) 的 `2.08`）**：上帧 $1$ 人在 $-20^\circ$（权 $1.0, p_S=0.95$），新生探索底峰在 $+26^\circ$（权 $w_{\mathrm b}=0.30$）。本帧收到 $\{-20^\circ,+26^\circ\}$，设 $p_D=0.9,\ \kappa=0.001,\ q=0.10$。

两观测分别激活存续峰 $0.988$ 与新生峰 $0.964$，加上漏检留存 $0.095$ 与 $0.030$ 同位合并，两峰精确权重为 **$1.083$** 与 **$0.994$**（均远超 $0.5$ 提取门限），总期望人数 $\int D(\theta)\,\mathrm d\theta = 1.083+0.994\approx\mathbf{2.08}$。存续峰权略超 $1$ 是因 PHD 权代表泊松期望人数而非 $[0,1]$ 存在概率。

![图156：多目标 GM-PHD 强度函数演化与 OSPA/GOSPA 误差三项直观分解](../figures/fig156_gmphd_intensity_ospa_gospa.png)

紧对照图 156：(a) 完整再现了上述“预测 $0.95$ + 新生 $0.30$ $\to$ 更新后裂变两主峰（$-20^\circ$ 权 $1.08$、$+26^\circ$ 权 $0.99$，总积分 **$2.08$**）+ 失联旧峰低于 $0.5$ 剪枝消亡”的生灭演化；(b) 则拆清下一节 **OSPA 与 GOSPA** 对定位、漏检与虚警的差异。

**带标签单伯努利空观测更新与检测前追踪（TBD） `[★★★ 专题深化]`。** PHD / CPHD 本身无身份标签；**LMB / $\delta$-GLMB** 为每个潜在目标绑定唯一出生标签 $\ell^{(i)}=(t_b,k)$ 与存在概率 $r^{(i)}\in[0,1]$。对单候选声源收到空观测 $Z=\varnothing$，贝叶斯存在更新式为（[E09-13](#e09-13)、[E09-22](#e09-22) 直接复算）：

$$r^+=\Pr(\text{存在}\mid Z=\varnothing)=\frac{r(1-p_D)}{1-rp_D}.\tag{9-21}$$

例如 $r=0.8$ 时，高检出率 $p_D=0.9$ 下 $r^+$ 骤降至 $0.286$，停顿期低检出率 $p_D=0.1$ 下稳在 $0.783$。**检测前追踪（TBD）**则免寻峰直接把连续空间谱送入粒子似然 $g_{\mathrm{TBD}}\propto[\max(P_{\mathrm{SRP}},0)]^\zeta+\varepsilon_0$（杂波底垫 $\varepsilon_0>0$，高阶推导见[进阶深度手册 §3.3](../deep-dives/separation-tracking-advanced.md#33-多目标递推gm-phd-lmb-与-ospa--gospa--mota)）。

##### 随机有限集（RFS）闭环：GM-PHD 四步伪代码与 LMB / $\delta$-GLMB 带标签防换号

把无标签 **GM-PHD** 与带出生标签 **LMB / $\delta$-GLMB** 并排拆解，看清二者在“算力、基数稳定性与交叉身份保持”上的核心分工：

```text
[GM-PHD (无关联, 多项式复杂度)]
  预测(存活 P_S·w + 新生 γ) ──► 更新((1-P_D)w 漏检 + 每观测分蛋糕)
  ──► 剪枝(w<T_p) → 马氏合并(d^2<=U) → 截断(J_max) ──► 提取 w>0.5

[LMB / δ-GLMB (原生带出生标签 ℓ=(k_b,i))]
  LMB 预测 {(r^ℓ, p^ℓ)} ──► 展开至 δ-GLMB 联合更新 (Gibbs/Murty Top-K)
  ──► 按最小 KL 散度投影回 LMB ──► 直接输出带稳定 ID 连续轨迹
```

在 GM-PHD 中，每步更新会把高斯分量数从 $J_{k|k-1}$ 乘增为 $(1+|Z_k|)J_{k|k-1}$；若不做**剪枝、马氏距离矩匹配合并（复用引理 9-1 式 9-17）与 $J_{\max}$ 截断**，几帧之内内存即告耗尽。完整四步工程实现如下：

```python
def gm_phd_step(comps, z_list, F, Q, H, R, birth_comps,
                P_S=0.98, P_D=0.75, kappa_c=0.1, T_prune=1e-5, U_merge=4.0, J_max=100):
    """完整 GM-PHD 四步闭环 (纯音频因词间停顿, P_D 宜取 0.65~0.80 而非雷达 0.98)"""
    # 1. 预测: 存活分量推进 + 新生高斯分量拼入
    pred = [{"w": P_S * c["w"], "m": F @ c["m"], "P": F @ c["P"] @ F.T + Q} for c in comps]
    pred += [{"w": b["w"], "m": b["m"].copy(), "P": b["P"].copy()} for b in birth_comps]

    z_hat, S_l, K_l, P_upd = [], [], [], []
    for c in pred:
        S = 0.5 * (H @ c["P"] @ H.T + R + (H @ c["P"] @ H.T + R).T) + 1e-9 * eye(H.shape[0])
        K_g = c["P"] @ H.T @ inv(S)
        I_KH = eye(len(c["m"])) - K_g @ H
        z_hat.append(H @ c["m"]); S_l.append(S); K_l.append(K_g)
        P_upd.append(I_KH @ c["P"] @ I_KH.T + K_g @ R @ K_g.T)

    # 2. 更新: (1 - P_D) 漏检留存 + 每观测 z 在全体预测分量间按似然分蛋糕
    updated = [{"w": (1.0 - P_D) * c["w"], "m": c["m"].copy(), "P": c["P"].copy()} for c in pred]
    for z in z_list:
        q_vals = zeros(len(pred))
        for j, c in enumerate(pred):
            nu = wrap_angle_vec(z - z_hat[j])
            d2 = float(nu @ solve(S_l[j], nu))
            q_vals[j] = exp(-0.5 * d2) / sqrt(max(det(2.0 * pi * S_l[j]), 1e-18)) if d2 < 25.0 else 0.0
        denom = kappa_c + float(sum(P_D * array([c["w"] for c in pred]) * q_vals))
        for j, c in enumerate(pred):
            w_new = (P_D * c["w"] * q_vals[j]) / max(denom, 1e-18)
            if w_new >= T_prune:
                nu = wrap_angle_vec(z - z_hat[j])
                updated.append({"w": w_new, "m": c["m"] + K_l[j] @ nu, "P": P_upd[j].copy()})

    # 3. 剪枝 + 马氏距离矩匹配合并 (引理 9-1) + 上限 J_max 截断
    pool = [c for c in updated if c["w"] >= T_prune]
    merged = []
    while pool:
        j_star = int(argmax([c["w"] for c in pool]))
        m_star = pool[j_star]["m"]
        close, rest = [], []
        for c in pool:
            dm = c["m"] - m_star
            d2 = float(dm @ solve(c["P"] + 1e-9 * eye(len(dm)), dm))
            (close if d2 <= U_merge else rest).append(c)
        w_tot = sum(c["w"] for c in close)
        m_bar = sum(c["w"] * c["m"] for c in close) / w_tot
        P_bar = sum(c["w"] * (c["P"] + outer(m_bar - c["m"], m_bar - c["m"])) for c in close) / w_tot
        merged.append({"w": w_tot, "m": m_bar, "P": 0.5 * (P_bar + P_bar.T)})
        pool = rest
    merged = sorted(merged, key=lambda c: c["w"], reverse=True)[:J_max]

    # 4. 权重阈值提取多目标状态
    est_states = [c["m"] for c in merged if c["w"] > 0.5]
    return merged, est_states
```

**从无标签 GM-PHD 到带标签 LMB / $\delta$-GLMB**：无标签 PHD 存在两大固疾——① 缺少原生身份标签，双人交叉后无法区分归属；② **幽灵效应（spooky effect）**，某位说话人短暂停顿漏检时，其权重可能被相邻正在说话的目标“吸走”，引起基数抖动。**$\delta$-GLMB** 为每个新生声源赋予唯一不可变出生标签 $\ell=(k_b, i)$，在标准生灭观测模型下构成闭式共轭先验，工程上借助 Gibbs 采样或 Murty Top-$K$ 截断维持高权重关联假设；**LMB（带标签多伯努利）**进一步把每条轨压成独立的 $(r^{(\ell)}, p^{(\ell)}(\vec x))$，仅在更新步临时展开至 $\delta$-GLMB 再按最小 KL 散度投影回 LMB，兼顾线性内存与交叉零换号（如结合视觉高检出率的 [AV-GLMB, Lin & Qian, 2020](https://doi.org/10.21437/Interspeech.2020-1969)）。

**纯音频失效边界**：切忌把雷达领域的 $P_D=0.98$ 直接照搬到语音追踪——自然讲话 $0.3\ \mathrm s$ 换气停顿即可让 $(1-0.98)^6=6.4\times 10^{-11}$ 瞬间清零轨迹！音频场景宜设 $P_D\in[0.65, 0.80]$ 或按实时 VAD 语音活动概率动态调制 $P_D(\mathrm{VAD})$。

<a name="sec-9-3-3"></a>

#### 9.3.3 双目标交叉实验与多目标评测（OSPA / GOSPA / MOTA）

下面通过可手算的双目标交叉演示（衔接 [E09-06](#e09-06)），看清“位置全对、身份互换”的典型陷阱；复现入口为 `.venv/bin/python -m codes.chapters.ch09.tracking_crossing_dropout_demo`。

取步长 $\Delta t=1\ \mathrm s$，轨迹 A 从 $20^\circ$ 以 $+10^\circ/\mathrm s$ 右行，轨迹 B 从 $60^\circ$ 以 $-10^\circ/\mathrm s$ 左行；$\mathbf P_0=\mathbf I,\ \mathbf Q=\operatorname{diag}(0.1,0.01),\ R_{\mathrm{obs}}=1\ \mathrm{deg}^2$。四帧中 $t=2\ \mathrm s$ 两轨在 $40^\circ$ 正面交叉（真值 A=$41^\circ$, B=$39^\circ$），$t=3\ \mathrm s$ 时 A 短暂停顿缺测：

| $t$（s） | 真值 A/B | 观测与真标签 | 硬指派分配 A/B | 错配数 | 硬关联角误差 A/B | 理想关联角误差 A/B | A 角度方差（$\mathrm{deg}^2$） |
|---|---|---|---|---:|---:|---:|---:|
| 1 | 30° / 50° | 30°(A), 50°(B) | A / B | 0 | 0.00° / 0.00° | 0.00° / 0.00° | 0.68 |
| 2 | 41° / 39° | 39°(B), 41°(A) | **B / A** | **2** | **1.68° / 1.68°** | 0.32° / 0.32° | 0.68 |
| 3 | 50° / 30° | 30°(B)，A 静默 | 缺测 / B | 0 | 1.00° / 0.36° | 1.00° / 0.36° | 1.80 |
| 4 | 60° / 20° | 60°(A), 20°(B) | A / B | 0 | 0.28° / 0.18° | 0.28° / 0.18° | 0.79 |

第 $2\ \mathrm s$ 交叉平局让硬关联把观测错派，角误差瞬间放大 $5$ 倍，而抹掉标签只看点集 $\{39^\circ,41^\circ\}$ 竟毫无偏差！第 $3\ \mathrm s$ 说话人 A 静默时，正向速度惯性稳稳推着 A 避开 B，并在 $t=4\ \mathrm s$ 重获锁定。若下游波束限速 $5^\circ/\mathrm s$，连续两秒缺测外推还会带来 $5^\circ$ 与 $10^\circ$ 的确定性转向滞后。

**多目标三大评测指标**（对照图 156(b)，复算见 [E09-14](#e09-14) 与 [E09-22](#e09-22)）：设真值集 $X$（$m$ 点）、估计集 $Y$（$n\ge m$ 点，反向对调对称）、截断距 $c>0$、阶数 $p\ge 1$，单点圆周截断距 $d_c(x,y)=\min(c,d(x,y))$：

$$\begin{aligned}
d_p^{(c)}(X,Y)&=\left[\frac{1}{n}\left(\min_{\pi}\sum_{i=1}^m d_c(x_i,y_{\pi(i)})^p+c^p(n-m)\right)\right]^{1/p}&&\text{OSPA},\\
D_{\mathrm G}^p(X,Y)&=\min_{\mathcal M}\left[\sum_{(i,j)\in\mathcal M}d(x_i,y_j)^p+\frac{c^p}{2}(m+n-2|\mathcal M|)\right]&&\text{GOSPA},\ \alpha=2,\\
\mathrm{MOTA}&=1-\frac{\sum_t(\mathrm{FN}_t+\mathrm{FP}_t+\mathrm{IDSW}_t)}{\sum_t g_t}&&\text{含身份切换}.
\end{aligned}\tag{9-22}$$

**三行手算对齐图 156(b)**：取 $X=\{10^\circ,50^\circ\},\ Y=\{12^\circ,90^\circ\}$（$p=1,c=10^\circ$）：定位距 $2^\circ$，$90^\circ$ 与 $50^\circ$ 超距 $40^\circ>10^\circ$。**OSPA**（[Schuhmacher 等, 2008](https://doi.org/10.1109/TSP.2008.920469)）按人数归一得 $(2+10)/2=\mathbf{6.0^\circ}$，容易被大量易测静态目标稀释；**GOSPA**（[Rahmathullah 等, 2017](https://arxiv.org/abs/1601.05585)）放弃超距配对，精确拆成定位 $2^\circ$ + 漏检 $5^\circ$ + 虚警 $5^\circ=\mathbf{12.0^\circ}$。

二者都在单帧无标签集合上评分：两帧 ID 互换时逐帧 OSPA/GOSPA 仍为 $0^\circ$，必须并联 **MOTA / IDSW**（[Bernardin & Stiefelhagen, 2008](https://doi.org/10.1155/2008/246309)）或 [HOTA](https://doi.org/10.1007/s11263-020-01375-2) 考核身份连续性。例如两帧各 $g_t=2$、第 2 帧两轨互换 $\mathrm{IDSW}_2=2$ 时，`MOTA` 便从 $1.0$ 跌至 $0.50$。开源追踪库接口差异详录于[追踪研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md#tracking-upstream-audit)。

<a name="sec-9-4"></a>

### 9.4 定位、追踪与波束形成的接口

把追踪器装进真实设备时，核心难点不在滤波公式本身，而在**双时钟对齐、回声禁区门控、视听延迟回溯与轨迹生命周期**四道系统接口。

#### 滤波、预测与在线固定滞后平滑

记 $\hat{\vec s}_{u|t}$ 为基于截至 $t$ 帧观测对时刻 $u$ 的状态估计：$u=t$ 是**因果滤波**，$u>t$ 是供实时波束使用的**前向预测**，$u<t$ 是供离线或字幕分段回修的**状态平滑**。线性高斯下，经典的 **Rauch–Tung–Striebel（RTS）一步回修**与一元线性回归同形（[E09-15](#e09-15) 逐步复算）：

$$\begin{aligned}
\mathbf C_t&=\mathbf P_{t|t}\mathbf F_{t+1}^\top(\mathbf P_{t+1|t})^{-1},\\
\vec m_{t|t+1}&=\vec m_{t|t}+\mathbf C_t(\vec m_{t+1|t+1}-\vec m_{t+1|t}),\\
\mathbf P_{t|t+1}&=\mathbf P_{t|t}+\mathbf C_t(\mathbf P_{t+1|t+1}-\mathbf P_{t+1|t})\mathbf C_t^\top.
\end{aligned}\tag{9-23}$$

#### 扬声器回声禁区与视听延迟回溯

在带外放的智能音箱或带摄像头的会议条上，定位支路需在全链路（[第 10 章 §10.1 图 22](10_engineering-practice.md#sec-10-1)）的线性 AEC 之后或 WPE 之后抽头，并加装两道保护门：

1. **本机扬声器残余回声禁区门控**：远端大音量播放时，残余非线性回声常在扬声器固定方向 $\theta_{\mathrm{spk}}$ 反复冒出假峰；单靠 NIS 门控虽能护住旧轨，却会放任假峰在新生池孵化出锁定音箱的“幽灵轨迹”。联合远端标志 $I_{\mathrm{far}}$、双讲标志 $I_{\mathrm{dt}}$ 与排斥半宽 $\tau_{\mathrm{spk}}$，记圆周角距 $\delta(z)=|\operatorname{wrap}_{180}(z-\theta_{\mathrm{spk}})|$，在关联与新生前执行扇区过滤（见 [E09-21](#e09-21)）：

$$\widetilde Z_t=\begin{cases}
\{z\in Z_t:\ \delta(z)>\tau_{\mathrm{spk}}\},& I_{\mathrm{far}}=1,\ I_{\mathrm{dt}}=0,\\
Z_t,& \text{其他情形}.
\end{cases}\tag{9-24}$$

纯远端播报清空喇叭扇区；一旦双讲激活（$I_{\mathrm{dt}}=1$）立刻解除屏蔽，不误伤站在音箱前方的用户。

2. **视听异构延迟回溯与视场接管**：摄像头人脸/唇动检测常比音频慢 $\Delta t_{\mathrm{lag}}\in[30,150]\ \mathrm{ms}$，且近场存在相机—阵列基线视差（$15\ \mathrm{cm}$ 基线在 $1\ \mathrm m$ 处达 $8.53^\circ$）。说话人走出镜头视场时，视觉检出率 $p_{D,v}=0$ 代入式(9-21) 保持 $r^+=r$，由声学无缝接管。

对滞后视觉角 $z_v(t_1)$（$t_1=t-\Delta t_{\mathrm{lag}}$），若有短窗缓存可按时间戳重排回放，等价于联合高斯条件更新 $\mathbf K_Z=\mathbf C\mathbf S_Z^{-1}$、$m_{t|Z}=m_t^{\mathrm{prior}}+\mathbf K_Z(\vec Z-\bar{\vec Z})$、$P_{t|Z}=P_t^{\mathrm{prior}}-\mathbf C\mathbf S_Z^{-1}\mathbf C^\top$。若来不及回放，可在匀速短窗下用**一步回溯观测矩阵**把当前状态映射回曝光瞬间再算新息，不宜篡改时间戳硬套 $\mathbf H=[1,0]$（复算见 [E09-15](#e09-15)、[E09-22](#e09-22)）：

$$\mathbf H_{\mathrm{retro}}=\mathbf H\mathbf F(-\Delta t_{\mathrm{lag}})=\begin{bmatrix}1&-\Delta t_{\mathrm{lag}}\end{bmatrix},\qquad
\nu_{\mathrm{retro}}=\operatorname{wrap}_{180}\!\bigl(z_v(t_1)-\mathbf H_{\mathrm{retro}}\hat{\vec s}_t^a\bigr).\tag{9-25}$$

##### 含过程噪声的 Bar-Shalom 一步乱序量测（OOSM）回溯更新与上下游契约

当视觉检测滞后 $\Delta t_{\mathrm{lag}}=60\sim 150\ \mathrm{ms}$ 且说话人在此期间存在不可忽略的过程噪声 $\mathbf Q_{k,d}$ 时，无噪退化映射式(9-25) 会低估回溯不确定度。利用前向模型 $\vec s_k=\mathbf F_{k,d}\vec s_d+\vec v_{k,d}$（$d<k$），**Bar-Shalom 精确一步 OOSM** 同时重构过去时刻的过程噪声条件均值 $\hat{\vec v}_{k,d|k}$ 与当前态—过程噪声交叉协方差 $\mathbf P_{sv|k}$：

$$\begin{aligned}
\hat{\vec v}_{k,d|k}&=\mathbf Q_{k,d}\mathbf H_k^\top\mathbf S_k^{-1}\vec\nu_k,\qquad
\hat{\vec s}_{d|k}=\mathbf F_{k,d}^{-1}\bigl(\hat{\vec s}_{k|k}-\hat{\vec v}_{k,d|k}\bigr),\\
\mathbf P_{sv|k}&=(\mathbf I-\mathbf K_k\mathbf H_k)\mathbf Q_{k,d},\qquad
\mathbf P_{vv|k}=\mathbf Q_{k,d}-\mathbf Q_{k,d}\mathbf H_k^\top\mathbf S_k^{-1}\mathbf H_k\mathbf Q_{k,d},\\
\mathbf P_{dd|k}&=\mathbf F_{k,d}^{-1}\bigl(\mathbf P_{k|k}+\mathbf P_{vv|k}-\mathbf P_{sv|k}-\mathbf P_{sv|k}^\top\bigr)\mathbf F_{k,d}^{-\top},\\
\mathbf S_d&=\mathbf H_d\mathbf P_{dd|k}\mathbf H_d^\top+\mathbf R_d,\qquad
\mathbf W_{\mathrm{oosm}}=\bigl(\mathbf P_{k|k}-\mathbf P_{sv|k}\bigr)\mathbf F_{k,d}^{-\top}\mathbf H_d^\top\mathbf S_d^{-1}.
\end{aligned}$$

随后直接用 $\hat{\vec s}_{k|k}^{\mathrm{new}}=\hat{\vec s}_{k|k}+\mathbf W_{\mathrm{oosm}}(\vec z_d-\mathbf H_d\hat{\vec s}_{d|k})$ 与 $\mathbf P_{k|k}^{\mathrm{new}}=\mathbf P_{k|k}-\mathbf W_{\mathrm{oosm}}\mathbf S_d\mathbf W_{\mathrm{oosm}}^\top$ 完成无偏融合，在一步滞后范围内与保留全历史队列重放的增广卡尔曼滤波严格等价。

**跨章系统接口契约（上游 Ch04 → 本章三态生命周期 → 下游 Ch15）**：

- **上游 Ch04 DOA 观测契约**：每帧不应只传递裸角度 $\hat\theta_k$，还应输出空间谱峰锐度或相干比 $c_k\in[0,1]$，按 $R_{\mathrm{obs}}(k)=R_{\min}+(1-c_k)^2 R_{\max}$ 动态标定观测方差，弱混响峰自动获小权重、强直达峰紧锁轨迹；
- **三态生命周期状态机**：在核心流式实现中，轨迹在 `Tentative（候选试用）`、`Confirmed（确认锁定）` 与 `Coasting（滑行保持）` 三态间流转（超时后进入回收销毁，见图 157），分别负责滤除单帧拍手虚警、向波束输出平滑指向以及在 $0.2\sim 2.0\ \mathrm s$ 停顿窗内保号；
- **下游 Ch15 目标提取与声纹重连契约**：追踪器向[第 15 章](15_target-extraction-diarization.md)输出 `(track_id, t_state, θ̂, P_θ, state_flag)`。一旦说话人长停顿超过保号窗口重新开口，纯声学轨迹会分配新局部 `track_id`，需由下游说话人声纹注册模块（Speaker Re-ID）接力完成跨停顿永久身份对齐。

![图241：GM-PHD 与 LMB 随机有限集追踪、Bar-Shalom 一步乱序量测 OOSM 与三态生命周期管理](../figures/fig241_gmphd_lmb_oosm_lifecycle_flow.png)

图 241 汇总了多目标随机有限集滤波与系统级异步接口三大核心闭环。顶层对照无标签 GM-PHD 四步递推与带出生标签的 LMB 升级，左下与右下分别给出含过程噪声的 Bar-Shalom 一步 OOSM 回溯和轨迹三态生命周期状态机。

#### 状态时间、观测龄期与双时钟闭环

异步线程交互中，最常踩的雷是把“消息发布时刻 $t_{\mathrm{pub}}$”错当成“状态所属时刻 $t_{\mathrm{state}}$”，或把“剩余外推步长”与“真实观测龄期”混为一谈。下表以 $16\ \mathrm{kHz}$、$512$ 点窗（半窗 $16\ \mathrm{ms}$）、最近有效观测在 $1.000\ \mathrm s$ 为例一次排清五个时间刻度：

| 时间刻度 | 示例读数 | 物理意义与消费方检查要点 |
|---|---|---|
| 最近有效观测时刻 $t_{\mathrm{last}}$ | $1.000\ \mathrm s$ | 最近一次通过门控的定位窗中心时刻；缺测帧不刷新 |
| 整窗收齐时刻 $t_{\mathrm{avail}}$ | $1.016\ \mathrm s$ | 采齐后半窗音频、最早可触发因果运算的时刻 |
| 当前状态时刻 $t_{\mathrm{state}}$ | $1.100\ \mathrm s$ | 追踪器已外推到的状态历元；波束再外推从此时刻起算（[E09-08](#e09-08)） |
| 消息发布时刻 $t_{\mathrm{pub}}$ | $1.105\ \mathrm s$ | 完成运算写入总线的系统时刻，仅测计算与调度延迟 |
| 波束生效时刻 $t_{\mathrm{apply}}$ | $1.115\ \mathrm s$ | 剩余外推仅 $15\ \mathrm{ms}$，但**观测龄期** $t_{\mathrm{apply}}-t_{\mathrm{last}}=115\ \mathrm{ms}$ 已超限 |

时间戳错算 $40\ \mathrm{ms}$ 代价有多大？以 $3\ \mathrm{kHz}$ 下 $8$ 麦半波长线阵面对 $250^\circ/\mathrm s$ 移动目标为例：设 $t_{\mathrm{state}}$ 在 $30^\circ$，经 $80\ \mathrm{ms}$ 生效时真方位已达 $50^\circ$。

准确外推增益为 $0\ \mathrm{dB}$；错从 $t_{\mathrm{pub}}$ 少推 $40\ \mathrm{ms}$ 指向 $40^\circ$ 会跌到 $-3.75\ \mathrm{dB}$（跌出半功率主瓣）；完全不外推更直接掉入 $-24.20\ \mathrm{dB}$ 旁瓣深谷。一般须满足滞后容限 $\omega_{\max}\Delta t_{\mathrm{ctrl}}\ll \theta_{\mathrm{HPBW}}/2\approx 0.443\lambda/(Md\cos\theta_0)$。

![图157：定位—追踪—波束双时钟闭环架构、轨迹四态状态机与角速度限速防跳变](../figures/fig157_doa_track_beam_dual_clock.png)

结合图 157 可以看清工业会议条的双时钟闭环与四态保护：

- **左图 (a)**：上方 $100\ \mathrm{Hz}$（$10\ \mathrm{ms}$）快时钟音频主路逐帧输出增强语音，下方 $10\ \mathrm{Hz}$（$100\ \mathrm{ms}$）慢时钟分块完成 DOA 估计、门控滤波与状态机管理，再经角速度限幅与快帧插值送回平滑指向 $\hat\theta(t)$。
- **右图 (b)**：顶部纯中文四态机（**`候选 → 确认锁定 ↔ 滑行保持 → 终止`**）滤除单帧瞬态杂波并在缺测超时后退役轨迹；下方曲线中，面对 $2.2$～$3.0\ \mathrm s$ 瞬态反射脉冲，无限速波束瞬间甩偏近 $50^\circ$，叠加门控与角速度限幅（$\omega_{\max}$）后的绿色实线稳稳贴合真声源。

此外，概率模型还应区分三种无观测原因：音频块丢包（无检测机会，仅预测不乘似然）、正常处理但未检出（按 $1-p_D$ 扣减存在概率）、以及检出但被门控拒绝。

<a id="same-recording-front-end"></a>

#### 定位取点对照：线性 AEC 后 vs WPE 去混响后

追踪器究竟该从“线性 AEC 后”还是“多通道 WPE 去混响后”取多通道复谱？下面用两组互补对照给出实证答案：

1. **双麦稀疏反射合成对照**：可运行 `.venv/bin/python -m codes.chapters.ch00.cross_chapter.front_end_recording` 复现。$8\ \mathrm{kHz}$ 双麦同时含回声、三条稀疏反射与右侧移动目标（$18^\circ\to 42^\circ$）。线性 AEC 压低回声 $38.49\ \mathrm{dB}$；再接双麦 WPE 后，右侧追踪波束波形 SI-SDR 由 $-1.83\ \mathrm{dB}$ 升至 $-0.72\ \mathrm{dB}$（加活动导引分离更达 $+0.54\ \mathrm{dB}$），但方向定位 RMSE 却从仅 AEC 时的 $15.94^\circ$（追踪 $16.17^\circ$）微升至 $17.86^\circ$（追踪 $18.06^\circ$）。可见阵元很少时，WPE 在改善波形的同时可能轻微扰动跨麦相位。

<a id="locata-dicit-front-end"></a>

2. **十五麦真实房间 LOCATA 实录对照**：采用 DICIT 任务 2 第 1 条双扬声器实录，近端 A 在 $33.64^\circ$、远端播放 B 在 $17.70^\circ$，对照[第 5 章实录](05_beamforming.md#locata-estimated-steering)与源码 `codes.chapters.ch00.cross_chapter.locata_dicit_front_end`。在双讲窗 $[4.90,5.70)\ \mathrm s$ 内对比四条前端路线，结果呈现强烈反差：

| 前端预处理路线 | 扇区峰角误差 | 卡尔曼追踪误差 | 按追踪角波束 SI-SDR（dB） | 叠加盲分离掩码后追踪误差 / SI-SDR |
|---|---:|---:|---:|---|
| 原始混合 | $16.98^\circ$ | $15.32^\circ$ | $-0.98$ | $16.17^\circ$ / $-1.18\ \mathrm{dB}$ |
| 仅线性 AEC | $8.54^\circ$ | $5.25^\circ$ | $+1.03$ | $2.10^\circ$ / $-5.16\ \mathrm{dB}$ |
| 仅 15 麦 WPE | $15.77^\circ$ | $13.27^\circ$ | $+1.32$ | $4.61^\circ$ / $-5.03\ \mathrm{dB}$ |
| **线性 AEC + 15 麦 WPE** | **$3.85^\circ$** | **$2.13^\circ$** | **$+4.39$** | $2.02^\circ$ / $+4.02\ \mathrm{dB}$ |

读表立见两条规律：① 在 15 麦真实强混响房间中，先做线性 AEC 再叠加多通道 WPE 把方向误差再砍一半至 $2.13^\circ$，同时把追踪波束 SI-SDR 抬到 $+4.39\ \mathrm{dB}$；② 盲分离掩码可小幅帮定位降误差，但若波束主路直接乘掩码易因置换漂移损伤波形（仅 AEC 路线 SI-SDR 从 $+1.03$ 跌至 $-5.16\ \mathrm{dB}$）。因此项目定型时须同时评测角度与波形，再决定定位支路放在 AEC 后还是 WPE 后。

<a name="sec-9-5"></a>

### 9.5 自由场移动声源的双麦音频与传播真值

> **复现提示**：本节两套双麦合成样本基于确定性球面波传播方程生成，用于核对迟滞发射时间、GCC-PHAT 符号翻转、卡尔曼缺测外推与半采样时钟生命周期（试听前请先调低音量；参数档案与复现入口见[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)）。

#### 发射时刻与接收时刻（闭式迟滞方程）

两只全向麦置于 $(-0.05,0)\ \mathrm m$ 与 $(+0.05,0)\ \mathrm m$，声源从 $(-0.8,1.5)\ \mathrm m$ 以 $\vec v=(0.8,0)\ \mathrm{m/s}$ 平行阵列匀速右行 $2\ \mathrm s$（$f_s=16\ \mathrm{kHz}$、$c=343\ \mathrm{m/s}$）。试听对照：[声像平移示意](../codes/chapters/ch09/audio/tracking_pan.wav) ｜ [两音调原声](../codes/chapters/ch09/moving_audio/source.wav) ｜ [静止双麦](../codes/chapters/ch09/moving_audio/static_array.wav) ｜ [运动双麦](../codes/chapters/ch09/moving_audio/moving_array.wav)。

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch09/moving_audio/MANIFEST.json)。

移动声源必须区分**声波发射时刻 $u$** 与**麦克风接收时刻 $t$**：设 $\vec d_m=\vec p_0-\vec m_m$，由因果性 $u\le t$ 展开 $c(t-u)=\|\vec d_m+\vec v u\|$，令 $A=c^2-\|\vec v\|^2,\ B=c^2 t+\vec d_m^\top\vec v,\ C=c^2 t^2-\|\vec d_m\|^2$，亚音速下唯一因果解与瞬时多普勒时间伸缩为：

$$\begin{aligned}
u&=\frac{B-\sqrt{B^2-AC}}{A},\qquad
x_m(t)=\frac{1\ \mathrm m}{r_m(u)}s(u),\\
\frac{\mathrm du}{\mathrm dt}&=\frac{1}{1+\vec n_m(u)^\top\vec v/c},\qquad
f_{\mathrm{rx}}(t)=f_0\,\frac{\mathrm du}{\mathrm dt}.
\end{aligned}\tag{9-26}$$

声源从左前 $-28.07^\circ$ 掠过正前至右前 $+27.83^\circ$，双麦时差 $\tau_{1-0}$ 从 $+2.19$ 点平滑翻转至 $-2.18$ 点，前半程靠近阵列时多普勒微升调、后半程远离时微降调。

#### 带噪双麦波形定位、追踪与半采样生命周期时钟

将源换成 $300$～$3400\ \mathrm{Hz}$ 宽带 $32$ 音调并中途插入 $0.82$～$1.08\ \mathrm s$ 静默段，叠加双路独立白噪声量化为 16 位 PCM（试听：[宽带原声](../codes/chapters/ch09/tracking_audio/source.wav) ｜ [带噪双麦](../codes/chapters/ch09/tracking_audio/array_noisy.wav)）。以 $N_w=512$ 点窗、$160$ 点帧移（$10\ \mathrm{ms}$）切出 $197$ 个完整帧，全程从解码 PCM 出发依次运行 RMS 能量门控、GCC-PHAT 亚采样定向与常速度卡尔曼滤波（完整指标复算见 [E09-16](#e09-16)）。

对于起点为 $n_0$ 的偶数点分析窗，其几何中心位于第 $n_0+(N_w-1)/2=n_0+255.5$ 点，整窗收齐最早可用时刻位于第 $n_0+512$ 点，两者天然相差 $16.03125\ \mathrm{ms}$。为消除 `.5` 半采样浮点尾数歧义，将采样序号统一**乘 $2$** 建成每秒 $2f_s=32\,000$ 刻度的**半采样整数时钟**。设最近有效帧起点 $n_\ell$、超时上限 $T_{\max}=0.20\ \mathrm s$ 对应 $a_{\max}=6400$ 刻度（逐刻度手算见 [E09-19](#e09-19)）：

$$\begin{aligned}
k_{\mathrm{state}}&=2n_0+N_w-1,\qquad
k_{\mathrm{avail}}=2(n_0+N_w),\\
k_{\mathrm{last}}&=2n_\ell+N_w-1,\qquad
a_k=k_{\mathrm{avail}}-k_{\mathrm{last}}>a_{\max}\ \text{超时退役}.
\end{aligned}\tag{9-27}$$

![图39 带噪移动源的波形定位与追踪](../figures/fig39_tracking_audio.png)

读图 39 可验证整个闭环：$173$ 个有效帧上，卡尔曼滤波将原始 GCC-PHAT 的圆周角均方根误差 $\mathrm{RMSE}=\sqrt{\frac{1}{|\mathcal I|}\sum_{k\in\mathcal I}\operatorname{wrap}_{180}(\hat\theta_k-\theta_k)^2}$ 从 $2.82^\circ$ 压至 $1.15^\circ$；中部 $24$ 帧灰带静默期凭借入静默前速度惯性外推（RMSE $0.35^\circ$），同时图 39(b) 角度方差近似二次上扬诚实预警，图 39(c) 亚采样时差平滑过零。

将单槽四态状态机（连中 $3$ 帧确认、超时 $0.20\ \mathrm s$ 退役、每帧先判过期再理新峰、ID 单调不复用）接入同一段 197 帧双麦 PCM，结果如图 72 所示：

![图72：实际双麦PCM检测及两个时钟下的单槽候选、确认与退役](../figures/fig72_tracking_lifecycle.png)

图 72(b) 清晰展示单槽先后经历 `候选 ID 1 → 确认 ID 1 → 无轨迹 → 候选 ID 2 → 确认 ID 2`——同一声源停顿 $0.26\ \mathrm s$ 后复出，仅凭角度的单槽状态机也会分配新局部 ID；图 72(c) 则把实时整窗可用时钟（第 100 帧退役）与离线窗中心时钟（第 102 帧退役）同屏对比，直观露出 $16\ \mathrm{ms}$ 半窗采集等待带来的 $2$ 帧退役时差。

##### 工业级 C 实时追踪管线深潜：ODAS（`mod_ssl` → `mod_sst` → `mod_sss`）与 SAF RBMCDA

把前文经典算法落进树莓派或嵌入式机器人主控，最具代表性的开源工业 C 引擎是 **ODAS（Open embeddeD Audition System）**（[Grondin 等, 2022](https://doi.org/10.3389/frobt.2022.854444)；预印本 [arXiv:2103.03954](https://arxiv.org/abs/2103.03954)；[官方仓库](https://github.com/introlab/odas)）。ODAS 在 $16\ \mathrm{kHz}$、帧移 $128$ 点（$8\ \mathrm{ms}$）下用纯 C 零动态分配串联三大模块：

```text
16kHz M麦 PCM (hop=128, 8ms)
  ├──► mod_ssl: 正二十面体层级 SRP-PHAT (L=2 162点 → L=4 2562点)
  │             贪婪去峰输出最多 nPots=4 个 3D 候选势能源 (x,y,z,E)
  ├──► mod_sst: 单位球面 6D Kalman/Particle 混合追踪 + 3 态生灭池
  │             Probation(N_prob=5) → Active ↔ Inactive(150~250帧保号)
  └──► mod_sss: DGSS 几何约束分离 (mu=0.01, lambda=0.5) + MS 后滤波
                ──► 4 路并发分离流 + Socket JSON 3D 轨迹
```

**1. `mod_ssl`（多级正二十面体 3D 球面网格 SRP-PHAT）**：为消除经纬网格在天顶两极的密度畸变，ODAS 从正二十面体（$\mathcal L=0$，12 顶点）递归四分三角形细化球面，第 $\mathcal L$ 级顶点数为：

$$V(\mathcal L)=10\cdot 4^{\mathcal L}+2\qquad(\mathcal L=2\to 162,\ \mathcal L=4\to 2562).\tag{9-28}$$

离线把每对麦克风在各顶点上的整数 TDOA 存成查表（LUT）；在线先在粗网格 $\mathcal L=2$ 查表寻峰，仅在峰邻域展开至精网格 $\mathcal L=4$（角分辨率约 $2.5^\circ$），再迭代扣除主瓣相关性输出最多 `nPots = 4` 个 3D 候选点。

**2. `mod_sst`（卡尔曼/粒子混合追踪与活动/非活动双池生命周期）**：维护单位球面 6D 状态 $[x,y,z,\dot x,\dot y,\dot z]^\top$，软关联先验默认取 `Pfalse = 0.1`、`Pnew = 0.1`、`Ptrack = 0.8`，过程噪声 `sigmaQ = 0.001`，球面量测方差分档取 `0.0025`（试用/目标）与 `0.0225`（活跃）。其核心亮点在于**三态生灭与双池保号**：

- **试用池（`Probation`）**：未关联强候选点存在概率超过 `0.9` 时建槽，须在连续 `N_prob = 5` 帧（$40\ \mathrm{ms}$）内维持存在概率 $>0.8$ 才晋升为活跃轨，滤除绝大部分拍手与关门误触发；
- **活跃池（`Active`）与休眠池（`Inactive`）**：活跃轨闭嘴停顿后不立刻销毁，而是转入非活动池，按累计活跃时长分四档保号 `150 / 200 / 250 / 250` 帧（$8\ \mathrm{ms}$/帧对应 $1.2\sim 2.0\ \mathrm s$），期间再开口立即复用原 ID。工程复现时需注意一处数值修正：球面位置重归一化 $\vec u\leftarrow\vec u/\|\vec u\|_2$ 后，应同步将位置协方差经式(9-18) 切平面投影 $(\mathbf I-\vec u\vec u^\top)\mathbf P(\mathbf I-\vec u\vec u^\top)$ 滤除径向泄漏。

**3. `mod_sss`（DGSS 几何约束分离与 MS 后滤）**：接收锁定导向矩阵 $\mathbf A[k]\in\mathbb C^{M\times K}$，在线迭代去通道相关梯度与几何无失真软约束：

$$\mathbf W[k,\ell+1]=\mathbf W[k,\ell]-\mu_{\mathrm{dgss}}\Bigl[\alpha_{\mathrm{sep}}\mathbf E_{\mathrm{off}}[k,\ell]\mathbf W[k,\ell]\mathbf R_{xx}[k,\ell]+\bigl(\mathbf W[k,\ell]\mathbf A[k]-\mathbf I_K\bigr)\mathbf A^{\mathsf H}[k]\Bigr],\tag{9-29}$$

其中 $\mathbf E_{\mathrm{off}}=\mathbf R_{yy}-\operatorname{diag}(\mathbf R_{yy})$ 惩罚输出串话（逐帧随机梯度可用瞬时外积 $\vec y\vec x^{\mathsf H}$ 替代），后端接最小统计（MS）维纳后滤。在树莓派 4B + ReSpeaker 6+1 圆阵实测中，整条纯 C 管线单核 CPU 占用 $<25\%$、常驻内存仅数 MiB 级。

```python
def odas_3state_track_step(tracks, pots, dt=0.008, N_prob=5,
                           theta_new=0.9, theta_prob=0.8,
                           N_inact_table=(150, 200, 250, 250), sigmaQ=0.001, sigmaR2=0.0025):
    """ODAS mod_sst 3 态生灭机 + 球面切空间协方差投影核心步"""
    for trk in tracks:
        trk.predict_cv(dt, sigmaQ)
    assoc = compute_odas_soft_assoc(tracks, pots, sigmaR2)
    surviving = []
    for i, trk in enumerate(tracks):
        p_hit = assoc["track_hit"][i]
        if p_hit > 0.5:
            trk.kalman_update(assoc["matched_u"][i], sigmaR2)
            u = trk.u_pos / max(norm(trk.u_pos), 1e-12)
            P_tan = eye(3) - outer(u, u)
            trk.u_pos = u
            trk.P[:3, :3] = P_tan @ trk.P[:3, :3] @ P_tan  # 球面切空间投影修正
            trk.inact_cnt = 0
            if trk.state == "PROB":
                trk.prob_cnt += 1
                if trk.prob_cnt >= N_prob and p_hit >= theta_prob:
                    trk.state = "ACTIVE"
            else:
                trk.state = "ACTIVE"; trk.age_active += 1
        else:
            if trk.state == "PROB":
                trk.prob_cnt -= 1
                if trk.prob_cnt < 0: continue
            else:
                trk.state = "INACTIVE"; trk.inact_cnt += 1
                tier = min(trk.age_active // 100, len(N_inact_table) - 1)
                if trk.inact_cnt > N_inact_table[tier]: continue
        surviving.append(trk)
    for j, pot in enumerate(pots):
        if assoc["new_prob"][j] >= theta_new and len(surviving) < 4:
            surviving.append(Track.create_probation(pot["u"]))
    return surviving
```

**对比 SAF（Spatial Audio Framework）的 RBMCDA 追踪器**：与面向嵌入式整机 C 管线的 ODAS 不同，SAF 生态（[McCormack 等, 2021](https://doi.org/10.23919/EUSIPCO54536.2021.9616095)）将空间声场分析模块化，其多源追踪器采用 **Rao-Blackwellized 蒙特卡洛数据关联（RBMCDA）**——仅用 $50\sim 200$ 颗粒子采样“归属旧轨 / 触发新生 / 判为杂波”的离散关联树，每条轨迹的连续 3D 方向与速度则严格交由条件线性高斯卡尔曼滤波解析更新，并辅以 Gamma 分布静默寿命死亡模型。实现时务必确保在**无量测空帧**仍对全部粒子内所有存活 KF 执行一步预测，防止协方差在停顿期停滞。

| 工业开源框架 | 定位与语言 | 追踪核心算法 | 生命周期与多源上限 | 典型硬件与算力定位 |
|---|---|---|---|---|
| **ODAS** | 端到端 C 实时听觉引擎（MIT） | `mod_ssl` 二十面体 SRP → `mod_sst` 6D KF/PF → `mod_sss` DGSS | `Probation / Active / Inactive` 双池，默认 4 源 | 树莓派 / ARM 嵌入式单核 CPU $<25\%$、数 MiB RAM |
| **SAF (`saf_tracker`)** | 空间音频 C 库模块（ISC） | RBMCDA 关联树粒子采样 + 解析 KF + Gamma 死亡模型 | 动态变源数，原生抗交叉换号 | PC / 空间音频插件 / 球谐（Ambisonics）实时渲染工作站 |

![图242：ODAS 工业级实时 3D 追踪管线与移动机器人 IMU 自转前馈补偿闭环](../figures/fig242_odas_pipeline_and_imu_tracking_flow.png)

图 242 上路拆解 ODAS 纯 C 实时引擎的 `mod_ssl` 二十面体查表、`mod_sst` 双池追踪与 `mod_sss` 几何分离三级流水线。下路给出移动机器人板载 IMU 陀螺仪自转前馈扣除与世界系 3D 融合闭环，用于消除载体转头引发的表观漂移。

##### 现代神经时序声源追踪：Track-wise SELD、IPDnet / IPDnet2 与 Attn-DPF（2020–2026）

2020 年以来，声源追踪逐步突破“手工寻峰 + 线性高斯滤波”两段式瓶颈，演化出四条互补的神经时序路线：

```text
多通道 STFT / 球面空间谱
  ├─ [1. Track-wise SELD]: EINV2 / Multi-ACCDOA / SELD-Mamba → K 轨连续 DOA
  ├─ [2. 球面等变 CNN]:    Cross3D → icoDOA (5图块 + 60重等变 + soft-argmax)
  ├─ [3. 因果隐态追踪]:    FN-SSL → IPDnet → IPDnet2 (池化 + oSpatialNet)
  │                        输出 DP-IPD [B,K,2N_p,F,T] → 任意阵列内积寻峰
  └─ [4. 可微粒子滤波]:    Attn-DPF (Self-Attn转移 + Cross-Attn + 软重采样)
```

**1. Track-wise SELD 多轨连续输出**：以 [EINV2（2020）](https://arxiv.org/abs/2010.13092)、[Multi-ACCDOA（2021）](https://arxiv.org/abs/2110.07124) 与线性复杂度的 [SELD-Mamba（2024）](https://arxiv.org/abs/2408.05057)（`75.14M` 参数 / `6.35 G MACs/s`，较 Conformer-EINV2 提速约 $5.4\times$）为代表，网络直接输出固定 $N$ 条轨迹槽位的事件类别、3D 单位方向向量与距离估计；配合排列不变训练（PIT）与跨窗轨迹缝合，在 STARSS23 真实多事件声景中同时完成定位、分类与短时追踪。

**2. 球面等变神经追踪（Cross3D → icoDOA）**：[Cross3D（2021）](https://arxiv.org/abs/2006.09006) 用全因果 3D 卷积滤波 SRP-PHAT 空间谱序列，纯仿真训练即可零样本迁入 LOCATA 真实录音；后继 [icoDOA（2023）](https://doi.org/10.1109/TASLP.2022.3224282)（[arXiv:2203.16940](https://arxiv.org/abs/2203.16940)）将正二十面体球面无缝展开为 $5$ 张 2D 菱形图块并保留 60 重三维旋转等变性，以可微 `soft-argmax` 替代全连接头回归 3D 单位方向：

$$\hat{\vec y}_t=\frac{\sum_i p_t(v_i)\,\vec v_i}{\left\|\sum_i p_t(v_i)\,\vec v_i\right\|_2}.\tag{9-30}$$

该设计彻底消除经纬极点畸变与 $\pm 180^\circ$ 跳变，在极端混响 $T_{60}=1.5\ \mathrm s$ 下仍将均方根误差控制在 $<10^\circ$；分布式无线阵拓扑则可采用成对聚合的 [Neural-SRP（2024）](https://arxiv.org/abs/2403.09455)。

**3. IPDnet / IPDnet2 流式因果多目标连续追踪**：传统黑盒角度回归换阵即失效。从 [FN-SSL（2023）](https://arxiv.org/abs/2305.19610) 到 [IPDnet（2024）](https://arxiv.org/abs/2405.07021) 再到 [IPDnet2（2025）](https://arxiv.org/abs/2509.21900)，该系列改而回归物理可迁移的**多轨干净直达路径相位差（DP-IPD）**，后端再与任意真实阵列的理论导向相位做内积寻峰。在追踪机制上，**IPDnet2** 通过频时池化与 8 层因果 `oSpatialNet`（交替跨带与窄带因果状态块），依靠**隐状态天然维持跨帧说话人轨迹连贯性**，无需外挂显式关联挂钩即可在 $16\ \mathrm{ms}$ 帧移、零未来前瞻下稳定输出多源轨迹，同时将算力由原 IPDnet 的 `54.4 GFLOPs/s` 骤降至不足 **`2%`**（`IPDnet2-Small` 约 `<1.1 GFLOPs/s`），在 LOCATA 与 RealMAN 刷新流式多源定位追踪基线。失效边界：后端几何查表仍依赖精确已知的麦克风坐标，若机身强散射导致实测流形偏离自由场模型，会产生系统性偏角。

**4. Attn-DPF（端到端可微粒子滤波）**：[Attn-DPF（Zhao 等, *IEEE OJSP* 2024，CC BY 4.0）](https://doi.org/10.1109/OJSP.2024.3363649) 保留贝叶斯粒子滤波的多峰抗混响骨架，将最难手工标定的三步全部神经化并端到端反传梯度：① 用 **Self-Attention** 沿粒子历史学习非刚性运动转移，替代固定参数 CV/Langevin 方程；② 用 **Cross-Attention** 将预测粒子作为 Query 查询声学 GCC-PHAT/GCF 嵌入计算似然权重；③ 用**可微软重采样**构造混合提议分布，打破离散重采样梯度断裂：

$$q_{\mathrm{soft}}^{(i)}=\alpha\,w_t^{(i)}+\frac{1-\alpha}{N_p},\qquad \tilde w_t^{(i)}\propto \frac{w_t^{(i)}}{q_{\mathrm{soft}}^{(i)}},\qquad \alpha\in(0,1].\tag{9-31}$$

在 AV16.3 真实会议室实录中，Attn-DPF 较传统手工 Langevin PF 显著压低追踪 MAE；其边界在于说话人长静默时单模态音频仍缺空间锚点，需引入视觉与声纹。

![图281：icoDOA 球面旋转等变追踪与 Attn-DPF 注意力可微粒子滤波架构](../figures/fig281_icodoa_and_attndpf_arch.png)

图 281 对比两条神经追踪路线：上方 icoDOA 以 5 张等变图块配 `soft-argmax` 回归球面方向，下方 Attn-DPF 以注意力与软重采样实现可微粒子滤波。本图基于 Díaz-Guerra 等 2023/2024 `arXiv:2203.16940` 与 Zhao 等 *IEEE OJSP* 2024 独立重绘。

| 代表神经追踪模型 | 年份 | 追踪与身份维持机制 | 流式因果性 | 阵列通用性与主要边界 |
|---|---|---|---|---|
| **Cross3D / icoDOA** | 2021/2023 | 因果 3D-CNN / 60 重旋转等变 IcoCNN + `soft-argmax` | 原生因果 | 强抗混响（$T_{60}=1.5\ \mathrm s$ 下 $<10^\circ$）；原生偏重单源 |
| **SELD-Mamba** | 2024 | 三分支软共享 + 线性复杂度状态空间多轨输出 | 改单向后 $O(1)$ 缓存 | `6.35 G MACs/s`（提速 $5.4\times$）；绑定 4ch FOA 特征 |
| **IPDnet2** | 2025 | 频时池化 + 8 层因果 `oSpatialNet` 隐态维持多轨连贯 | 16 ms 移、零前瞻 | 任意已知几何通用，算力 `<2%` 原 IPDnet；依赖坐标标定 |
| **Attn-DPF** | 2024 | Self-Attn 转移 + Cross-Attn 似然 + 软重采样 | 逐帧递归因果 | 端到端优化粒子滤波；长停顿纯音频仍易漂移 |

##### 视听多模态与移动机器人具身追踪（2024–2026）：STNet、ROAM-ASD、RoboHEARD 与 IMU 自转补偿

真实会议室与移动服务机器人同时面临“说话人闭嘴（纯声学失明）、人物遮挡出画（纯视觉失明）、平台自转与近场电机自噪”三大复合难题。2024–2026 年的音视频与具身听觉系统形成了清晰的“视觉 + 声学 + 声纹 + IMU”四维协同闭环：

```text
RGB 同步相机 ──► 视觉人脸/唇动编码 ──► 视觉引导声学增强 (VGA)
                                           │
多麦阵列 ────► 空间特征 / GCC-PHAT ────────┼─► 弹性跨模态注意力
                                           │   (STNet / ROAM-ASD)
声纹注册嵌入 (Speaker Re-ID) ──────────────┘          ▼
IMU 角速度 ω_ego / R_WA(t) ────────► 世界系补偿 ──► 抗自转 3D 轨迹
```

**1. 质量感知深度音视频融合（STNet）**：在传统多模态基线 [AV3T / CAV3D（2019）](https://doi.org/10.1109/TMM.2019.2902489) 基础上，[STNet（Li 等, 2024）](https://arxiv.org/abs/2410.05964) 设计了视觉引导声学测量（VGA，将 3D 视觉候选反投影增强声学空间谱信噪比）、跨模态双向注意力（CMA）以及逐帧评估遮挡与混响的**质量感知权重模块**，在 AV16.3 与 CAV3D 的 MAE 与 MOTA 上全面领先静态加权融合；其边界是依赖相机—阵列联合外参标定。

**2. 开放世界弹性融合与跨遮挡声纹保号（2026 双前沿预印本）**：[ROAM-ASD（2026-09，预印本）](https://arxiv.org/abs/2609.26648) 引入模态无关查询令牌（modality-agnostic query tokens），允许任意传感器子集（视频、单麦或多麦空间流）在黑屏、遮挡或通道失效时平滑降级而不崩溃；同系 [Beyond Visible Speakers（2026-10，预印本）](https://arxiv.org/abs/2610.33127) 将可见人脸轨迹候选与说话人声纹注册嵌入联合推理，使目标移出相机视野（off-screen）或完全被遮挡后重入画面时仍锚定同一身份，补齐“视觉补停顿、声学补出画、声纹补交叉掉号”的终局闭环（注：极短 $<1\ \mathrm s$ 发言的在线声纹注册仍易受噪声污染）。

**3. 移动机器人自转 IMU 前馈补偿与具身听觉（LOCATA Task 5/6 & RoboHEARD）**：当阵列装在转头的机器人或可穿戴眼镜上时，阵列自身以偏航角速度 $\omega_{\mathrm{ego},k-1}$ 旋转，即便空间中说话人纹丝不动，阵列系下的相对方位角也会出现 $-\omega_{\mathrm{ego},k-1}\Delta t$ 的表观漂移——这正是首屏 G08 样本 5（LOCATA Task 5）中原始 SRP 方位角在 67 帧内剧烈摆动、帧间抖动高达 `6.09°` 的物理根源。引入板载 IMU 陀螺仪读数作为已知控制输入，一维水平面自转前馈预测与三维姿态复合分别为：

$$\theta_{k|k-1}=\operatorname{wrap}_{180}\!\bigl(\theta_{k-1}+\dot\theta_{k-1}\Delta t-\omega_{\mathrm{ego},k-1}\Delta t\bigr),\qquad
\vec u_{\mathrm W,k}=\mathbf R_{\mathrm{WA}}(t_k)\,\vec u_{\mathrm A,k}.\tag{9-32}$$

在预测步先扣除平台自身转角，卡尔曼滤波仅需追踪目标真实的物理运动，彻底消除机器人转头引发的“假移动漂移”与马氏门控误拒。截至 2026 年底，具身多说话人听觉正沿着真实基准与主动物理重构双线推进：[RoboHEARD（2026-12，预印本）](https://arxiv.org/abs/2612.40614) 建立了含本体电机/风扇强自噪与 6-DoF 自运动的真实服务机器人多说话人视听追踪与 ASR 基准；[Lend me an Ear（2026-02，预印本）](https://arxiv.org/abs/2602.17818) 将 16 麦阵列装于 7-DOF 机械臂末端主动逼近说话人突破小孔径物理上限；[RecurGraph + Transfer-DiT（2026-09，预印本）](https://arxiv.org/abs/2609.07440) 则利用足式机器人步态周期图实现免人工标注的开放集近场自噪声分离。

![图282：ROAM-ASD 开放世界声纹保号追踪与 RoboHEARD 具身机器人主动听觉追踪架构](../figures/fig282_roamasd_and_roboheard_arch.png)

图 282 展示两套多模态与具身追踪架构：上方 ROAM-ASD 联合视听与在线声纹记忆库应对遮挡出画，下方 RoboHEARD 融合本体位姿与头部多麦抑制近场自噪。本图基于 Wang 等 2026 `arXiv:2609.26648`/`2610.33127` 与 RoboHEARD 2026 `arXiv:2612.40614` 独立重绘。

##### 国际多声源追踪基准体系、LOCATA Task 3–6 口径与多目标评测全景

评测声源追踪器切忌只报单一“平均角度误差”。下面先汇总六大国际真实多麦追踪基准的核心口径，特别是 **LOCATA**（[Zenodo ODC-By-1.0](https://doi.org/10.5281/zenodo.3630471)）的 6 项任务分层：Task 1/2 为静态单/多源，**Task 3** 为单移动源，**Task 4** 为多移动交叉源，**Task 5** 为单移动源加移动机器人阵列，**Task 6** 为多移动源加移动阵列：

| 国际基准 | 阵列与传感器构型 | 真实属性与真值精度 | 核心追踪任务与常见评测陷阱 | 截至 2026-12-25 代表基线 |
|---|---|---|---|---|
| **LOCATA**（Tasks 1–6） | DICIT 15 麦、Eigenmike 32 麦、NAO 12 麦机器人头、4 麦假人头（48 kHz） | 纯真实实录（$T_{60}\approx 0.55\ \mathrm s$），OptiTrack 亚毫米 6-DoF 真值 | Task 3–6 专测行走、交叉与阵列自转；**陷阱**：是否计入静音帧可令 MAE 差 $2\sim 3\times$ | IPDnet2（[2509.21900](https://arxiv.org/abs/2509.21900)）、Cross3D / icoDOA（活跃段 MAE $3^\circ\sim 5^\circ$） |
| **AV16.3** | 双 8 麦圆阵（16ch，16 kHz）+ 3 标定相机（25 fps） | 纯真实会议室，3D 嘴部真值精度 $\sim 1.2\ \mathrm{cm}$ | 单/双/三说话人走动、交叉与语音重叠 | AV-GLMB、Attn-DPF（[OJSP 2024](https://doi.org/10.1109/OJSP.2024.3363649)）、STNet（[2410.05964](https://arxiv.org/abs/2410.05964)） |
| **CAV3D** | 8 麦圆阵（96 kHz）+ 共置单目相机（15 fps） | 纯真实会议室，强混响、频繁遮挡与出画（out-of-FOV） | 20 条 SOT/SOT2/MOT 标定序列，专考相机盲区接管 | AV3T → STNet（全面刷新 3D MAE 与 MOTA） |
| **STARSS22 / STARSS23** | 4ch FOA + 4ch 四面体麦 + 360° 视频（24 kHz） | 纯真实多房间（[Zenodo MIT](https://doi.org/10.5281/zenodo.7880637)），动捕 + 厘米级距离 | 13 类 3D SELD 定位、事件检测与距离追踪 | SELD-Mamba（[2408.05057](https://arxiv.org/abs/2408.05057)）、多轨 Multi-ACCDOA |
| **RealMAN** | 32 麦高保真复合阵（48 kHz）+ 360° 鱼眼 3D 标注 | 228.2 h 纯真实 32 场景（含 35.4 h 移动普通话，[2406.19959](https://arxiv.org/abs/2406.19959)） | 大规模真实跨场景移动 SSL/追踪；纯仿真训练直迁退化严重 | IPDnet2 刷新多场景真实 SSL/追踪基线 |
| **RoboHEARD**（2026-12） | 移动服务机器人本体多麦阵 + 多视角相机 | 纯真实人机交互（含近场电机/风扇自噪与 6-DoF 自运动） | 端到端串联 3D 音视频追踪、自噪抑制与远场多说话人 ASR | 2026 年底最新具身多说话人追踪评测标尺（[2612.40614](https://arxiv.org/abs/2612.40614)） |

**集合距离 vs 轨迹身份指标精确区分**：式(9-22) 给出了无标签集合距离 **OSPA / GOSPA**（量化定位误差与漏检/虚警基数惩罚）以及综合准确度 **MOTA**。工程验收还须并列报告反映已匹配目标平均定位精度的 **MOTP**，以及均衡衡量检测（$\mathrm{DetA}$）与跨帧关联（$\mathrm{AssA}$）的 **HOTA**（[Luiten 等, 2021](https://doi.org/10.1007/s11263-020-01375-2)）：

$$\mathrm{MOTP}=\frac{\sum_{t,i} d_{t,i}}{\sum_t c_t},\qquad
\mathrm{HOTA}=\sqrt{\mathrm{DetA}\cdot\mathrm{AssA}}.\tag{9-33}$$

其中 $c_t$ 为第 $t$ 帧成功匹配对数，$d_{t,i}$ 为匹配定位误差。实务口径须做到“双表并行”：用 **GOSPA** 拆出定位、漏检、虚警三本独立账（避开 OSPA 人数稀释），再用 **MOTA / MOTP / IDSW / HOTA** 锁定交叉场景的长期身份连贯性。

##### 参考文献（经典奠基与 2020–2026 前沿）

- **单目标滤波与机动动力学**：Kalman (1960), *J. Basic Eng.* ([PDF](https://people.duke.edu/~hpgavin/SystemID/References/Kalman-JBE-1960.pdf)); Singer (1970), *IEEE TAES* ([DOI](https://doi.org/10.1109/TAES.1970.310128)); Blom & Bar-Shalom (1988), IMM, *IEEE TAC* ([DOI](https://doi.org/10.1109/9.1299)); Payne (1989), bearings-only observability, *Int. J. Control* ([DOI](https://doi.org/10.1080/00207178908559665)); van der Merwe & Wan (2001), SR-UKF, *ICASSP* ([DOI](https://doi.org/10.1109/ICASSP.2001.940586)); Ward, Lehmann & Williamson (2003), Langevin PF, *IEEE TSAP* ([DOI](https://doi.org/10.1109/TSA.2003.818112)); Julier & Uhlmann (2004), UKF, *Proc. IEEE* ([DOI](https://doi.org/10.1109/JPROC.2003.823141)).
- **多目标数据关联、RFS 与评测指标**：Reid (1979), MHT, *IEEE TAC* ([DOI](https://doi.org/10.1109/TAC.1979.1102177)); Fortmann, Bar-Shalom & Scheffe (1983), JPDA, *IEEE JOE* ([DOI](https://doi.org/10.1109/JOE.1983.1145560)); Vo & Ma (2006), GM-PHD, *IEEE TSP* ([DOI](https://doi.org/10.1109/TSP.2006.881190)); Bernardin & Stiefelhagen (2008), CLEAR MOT / MOTA, *EURASIP JIVP* ([DOI](https://doi.org/10.1155/2008/246309)); Schuhmacher, Vo & Vo (2008), OSPA, *IEEE TSP* ([DOI](https://doi.org/10.1109/TSP.2008.920469)); Rahmathullah et al. (2017), GOSPA ([arXiv:1601.05585](https://arxiv.org/abs/1601.05585)); Luiten et al. (2021), HOTA, *IJCV* ([DOI](https://doi.org/10.1007/s11263-020-01375-2)).
- **工业开源追踪引擎**：Grondin et al. (2022), ODAS, *Front. Robot. AI* ([DOI](https://doi.org/10.3389/frobt.2022.854444), [arXiv:2103.03954](https://arxiv.org/abs/2103.03954), [GitHub](https://github.com/introlab/odas)); McCormack, Politis, Särkkä & Pulkki (2021), SAF RBMCDA, *EUSIPCO* ([DOI](https://doi.org/10.23919/EUSIPCO54536.2021.9616095)).
- **神经时序与空间追踪（2020–2026）**：Cao et al. (2020), EINV2 ([arXiv:2010.13092](https://arxiv.org/abs/2010.13092)); Shimada et al. (2021), Multi-ACCDOA ([arXiv:2110.07124](https://arxiv.org/abs/2110.07124)); Díaz-Guerra et al. (2021), Cross3D ([arXiv:2006.09006](https://arxiv.org/abs/2006.09006)); Díaz-Guerra et al. (2023), icoDOA, *IEEE/ACM TASLP* ([DOI](https://doi.org/10.1109/TASLP.2022.3224282), [arXiv:2203.16940](https://arxiv.org/abs/2203.16940)); Wang, Yang & Li, FN-SSL ([arXiv:2305.19610](https://arxiv.org/abs/2305.19610)), IPDnet ([arXiv:2405.07021](https://arxiv.org/abs/2405.07021)), IPDnet2 ([arXiv:2509.21900](https://arxiv.org/abs/2509.21900)); Grinstein et al. (2024), Neural-SRP ([arXiv:2403.09455](https://arxiv.org/abs/2403.09455)); Mu et al. (2024), SELD-Mamba ([arXiv:2408.05057](https://arxiv.org/abs/2408.05057)); Zhao et al. (2024), Attn-DPF, *IEEE OJSP* ([DOI](https://doi.org/10.1109/OJSP.2024.3363649)).
- **视听多模态、具身机器人与国际基准（2019–2026）**：Qian et al. (2019), AV3T/CAV3D, *IEEE TMM* ([DOI](https://doi.org/10.1109/TMM.2019.2902489)); Lin & Qian (2020), AV-GLMB, *Interspeech* ([DOI](https://doi.org/10.21437/Interspeech.2020-1969)); LOCATA Corpus ([Zenodo](https://doi.org/10.5281/zenodo.3630471)); STARSS23 ([Zenodo](https://doi.org/10.5281/zenodo.7880637)); Yang et al. (2024), RealMAN ([arXiv:2406.19959](https://arxiv.org/abs/2406.19959)); Li, Liu & Yang (2024), STNet ([arXiv:2410.05964](https://arxiv.org/abs/2410.05964)); Turcotte & Grondin (2026), Lend me an Ear ([arXiv:2602.17818](https://arxiv.org/abs/2602.17818)); Open-Set Ego-Noise Separation (2026, [arXiv:2609.07440](https://arxiv.org/abs/2609.07440)); Wang et al. (2026), ROAM-ASD ([arXiv:2609.26648](https://arxiv.org/abs/2609.26648)); Wang & Van hamme (2026), Beyond Visible Speakers ([arXiv:2610.33127](https://arxiv.org/abs/2610.33127)); RoboHEARD (2026, [arXiv:2612.40614](https://arxiv.org/abs/2612.40614)).

<a name="sec-9-6"></a>

### 9.6 本章练习

本章共设 $23$ 道可复算练习（`E09-01`～`E09-23`），文末另附 $4$ 道跨模块概念自测。为兼顾循序渐进与深入钻研，下表按难度将全部练习分为两层：

| 分层 | 题号范围 | 核心训练主题 |
|---|---|---|
| **第一层 · 基础巩固与核心推导** | [E09-01](#e09-01)～[E09-09](#e09-09) | 秒单位时间步长、跨 $\pm 180^\circ$ 环绕与门控、粒子权重与系统重采样、连续/离散过程噪声、双轨交叉、发布时刻与状态时刻、IMM 均值扩散 |
| **第二层 · ★ 进阶推导、实测波形与跨章延伸** | [E09-10](#e09-10)～[E09-23](#e09-23) + 进阶自测 | EKF/UKF 边界、圆周对跖与对数权重、PHD 与单伯努利、OSPA/GOSPA、RTS 平滑与乱序观测、双麦 PCM 帧时钟与生命周期、相关观测与尺度零空间、完整对数似然 IMM、三维球面 vMF、残余回声门控、视听延迟回溯、JPDA vs GNN |

#### 练习实现说明与复现边界

第一层练习分别归口于 `codes.chapters.ch00.cross_chapter.exercises_enhancement`（E09-01～E09-05）、`codes.chapters.ch09.tracking_crossing_dropout_demo`（E09-06）、[追踪时序练习模块](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py)（E09-07～E09-08）与[增强结构练习模块](../codes/chapters/ch00/cross_chapter/enhancement_structure_exercises.py)（E09-09）。

第二层 E09-10～E09-23 统一由 `.venv/bin/python -m codes.chapters.ch09.chapter09_experiments` 运行复算；其中 E09-16 与 E09-19 直接读取配套双麦 PCM 波形，全部练习均基于物理方位或真实传播时延，完整索引见[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

<a id="e09-01"></a>

#### E09-01：把“每帧”改为“每秒”

初态 $[30^\circ,5^\circ/\mathrm{s}]^\top$，$\mathbf{P}_0=\operatorname{diag}(4,1)$；每 $0.1\ \mathrm{s}$ 预测一次，采用已为此步长离散化的 $\mathbf{Q}=\operatorname{diag}(0.1,0.01)$。连续两次缺测，求状态和协方差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-01">
<summary>查看思路提示与独立解答（卷三 · E09-01）</summary>

- **思考切入点**：先用 $\Delta t=0.1\ \mathrm{s}$ 写出秒单位转移矩阵 $\mathbf{F}(\Delta t)$，再连续两步执行纯预测 $\mathbf{F}\mathbf{P}\mathbf{F}^\top+\mathbf{Q}$ 并观察角度方差加速扩张。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-01](../solutions/exercises/ch09.md#e09-01)
</details>

<a id="e09-02"></a>

#### E09-02：跨越 ±180° 时朝哪边更新？

当前预测方位为 $+179^\circ$，本帧观测为 $-179^\circ$，预测角度方差与观测方差均为 $1\ \mathrm{deg}^2$，角度与角速度互协方差为 $0$。求一次观测更新后的角度与方差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-02">
<summary>查看思路提示与独立解答（卷三 · E09-02）</summary>

- **思考切入点**：先用式(9-9)把原始差值 $-358^\circ$ 环绕到最短圆弧新息 $+2^\circ$，再算标量卡尔曼增益并将后验角归回 $(-180^\circ,+180^\circ]$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-02](../solutions/exercises/ch09.md#e09-02)
</details>

<a id="e09-03"></a>

#### E09-03：有效粒子数与 CDF 索引

四个粒子的归一化权重为 $[0.1,\ 0.2,\ 0.6,\ 0.1]$，重采样门限取 $N/2=2$。判断阈值规则是否触发重采样；再人为执行一次系统重采样，取起点 $u_0\approx 0.159240$、梳齿步长 $0.25$，写出选出的零起始祖先索引。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-03">
<summary>查看思路提示与独立解答（卷三 · E09-03）</summary>

- **思考切入点**：先由权重平方和倒数算出 $N_{\mathrm{eff}}$ 并与 $N/2$ 比较，再构造累积分布 CDF 并把四根等距梳齿逐一落入对应区间。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-03](../solutions/exercises/ch09.md#e09-03)
</details>

<a id="e09-04"></a>

#### E09-04：同样叫“白噪声”，为什么 $Q$ 不同？

状态为 $[\theta,\dot{\theta}]^\top$（$\mathrm{deg}$、$\mathrm{deg/s}$），步长 $\Delta t=0.1\ \mathrm{s}$。分别推导并数值对比：（1）功率谱密度（强度）$q=2\ \mathrm{deg}^2/\mathrm{s}^3$ 的连续时间白角加速度模型；（2）每帧内保持恒定、跨帧独立的分段常值随机角加速度模型（方差 $\sigma_a^2=4\ \mathrm{deg}^2/\mathrm{s}^4$）。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-04">
<summary>查看思路提示与独立解答（卷三 · E09-04）</summary>

- **思考切入点**：连续模型将冲激传播向量 $[u,1]^\top$ 外积在 $[0,\Delta t]$ 积分得满秩阵；离散分段模型则是 $[\Delta t^2/2,\Delta t]^\top$ 的秩一外积。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-04](../solutions/exercises/ch09.md#e09-04)
</details>

<a id="e09-05"></a>

#### E09-05：环绕新息怎样影响门控？

预测角 $+179^\circ$、观测角 $-179^\circ$，新息总方差 $S=4\ \mathrm{deg}^2$。设 NIS 门控阈值为 $9$，比较直接相减与圆周环绕后的门控判决。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-05">
<summary>查看思路提示与独立解答（卷三 · E09-05）</summary>

- **思考切入点**：将未环绕差值 $-358^\circ$ 与式(9-9)环绕新息 $+2^\circ$ 分别代入式(9-10)计算 $\varepsilon_\nu=\nu^2/S$，再对照阈值 $9$ 判决。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-05](../solutions/exercises/ch09.md#e09-05)
</details>

<a id="e09-06"></a>

#### E09-06：交叉时为什么位置对了，身份仍可能错？

两轨先验预测均为 $40^\circ$，本帧依次收到属于 B 的 $39^\circ$ 与属于 A 的 $41^\circ$。按 §9.3.3 最小代价一对一分配与并列平局规则，求两种配对的残差平方和、身份错配数及未滤波观测集相对真值集的 OSPA；再对初态 $[20^\circ,10^\circ/\mathrm{s}]^\top$、$\mathbf{P}_0=\mathbf{I}$、$\mathbf{Q}=\operatorname{diag}(0.1,0.01)$、$\Delta t=1\ \mathrm{s}$ 的轨迹连续做两步缺测外推，写出角度方差及限速 $5^\circ/\mathrm{s}$ 下的波束指向。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-06">
<summary>查看思路提示与独立解答（卷三 · E09-06）</summary>

- **思考切入点**：先比对顺接与交叉两种一对一配对的残差平方和及 OSPA 集合距，再对单轨做两步缺测外推并施加 $5^\circ/\mathrm{s}$ 转向限速。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-06](../solutions/exercises/ch09.md#e09-06)
</details>

<a id="e09-07"></a>

#### E09-07：第二次观测为什么还要乘旧权重？

两个静止粒子位于 $0^\circ$ 与 $10^\circ$，初始等权 $[0.5,\ 0.5]$。连续两帧收到条件独立的观测 $z_1=0^\circ,z_2=0^\circ$（高斯噪声标准差均为 $\sigma=10^\circ$，中间不重采样、无过程噪声与杂波）。计算正确递推的两次后验权重，并与“每帧丢弃旧权重直接用当帧似然覆盖”的做法对比。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-07">
<summary>查看思路提示与独立解答（卷三 · E09-07）</summary>

- **思考切入点**：按式(9-12)把两帧高斯相对似然连乘并归一化，再对比丢弃历史权重仅用当帧似然覆盖时为何会丢失首帧证据。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-07](../solutions/exercises/ch09.md#e09-07)
</details>

<a id="e09-08"></a>

#### E09-08：发布时刻不是状态所属时刻

某方向状态所属采样时刻为 $t_{\mathrm{state}}=1.00\ \mathrm{s}$，定位与追踪处理完于 $t_{\mathrm{pub}}=1.05\ \mathrm{s}$ 发布消息，波束形成器在 $t_{\mathrm{apply}}=1.08\ \mathrm{s}$ 将其作用于音频帧（有效期 $0.10\ \mathrm{s}$）。

已知该状态为 $[30^\circ,30^\circ/\mathrm{s}]^\top$，协方差 $\mathbf{P}=\begin{bmatrix}4&1\\1&9\end{bmatrix}$，元素单位依次为 $\mathrm{deg}^2$、$\mathrm{deg}^2/\mathrm{s}$ 与 $\mathrm{deg}^2/\mathrm{s}^2$；采用 [E09-04](#e09-04) 的连续白角加速度模型（$q=2\ \mathrm{deg}^2/\mathrm{s}^3$），求 $1.08\ \mathrm{s}$ 生效时的外推状态与协方差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-08">
<summary>查看思路提示与独立解答（卷三 · E09-08）</summary>

- **思考切入点**：先明确外推步长须取 $h=t_{\mathrm{apply}}-t_{\mathrm{state}}$ 而非传输耗时，确认未超有效期后再代入式(9-15)外推状态与协方差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-08](../solutions/exercises/ch09.md#e09-08)
</details>

<a id="e09-09"></a>

#### E09-09：IMM 为什么不能只平均两个模型的方差？

为单独检验引理 9-1（式(9-17)）与 IMM 交互混合步，设两模式共享标量角度状态，上帧模式后验 $\vec{\mu}=[3/4,\ 1/4]$，模式均值 $\hat{s}_1=0^\circ,\hat{s}_2=10^\circ$，模式内方差 $P_1=1\ \mathrm{deg}^2,P_2=4\ \mathrm{deg}^2$，行随机转移矩阵 $\mathbf{T}=\begin{bmatrix}0.9&0.1\\0.2&0.8\end{bmatrix}$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-09">
<summary>查看思路提示与独立解答（卷三 · E09-09）</summary>

- **思考切入点**：先由 $\vec{\mu}\mathbf{T}$ 求新模式先验与按列归一权重 $\mu_{i|j}$，再代入引理 9-1（式(9-17)）核对均值分歧外积贡献的额外方差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-09](../solutions/exercises/ch09.md#e09-09)
</details>

<a id="e09-10"></a>

#### E09-10：方位观测的 EKF 一步更新

取二维平面位置状态，阵列中心在原点 $(0,0)$，先验预测位置 $\vec{m}^-=[1,\ 2]^\top\ \mathrm{m}$，先验协方差 $\mathbf{P}^-=\frac{1}{4}\mathbf{I}\ \mathrm{m}^2$。采用本书约定 $h(x,y)=\operatorname{atan2}(x,y)$，观测方差 $R_{\mathrm{obs}}=0.01\ \mathrm{rad}^2$，本帧测得 $z=h(\vec{m}^-)+0.1\ \mathrm{rad}$。求观测雅可比、卡尔曼增益与后验，并验证径向距离为何未被约束。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-10">
<summary>查看思路提示与独立解答（卷三 · E09-10）</summary>

- **思考切入点**：先按式(9-16)求切线雅可比 $\mathbf{H}$ 并完成一步卡尔曼更新，再检验 $\mathbf{H}\vec{m}^-=0$ 如何使径向距离方差丝毫未缩。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-10](../solutions/exercises/ch09.md#e09-10)
</details>

<a id="e09-11"></a>

#### E09-11：无迹变换能恢复什么，不能恢复什么

标量高斯先验 $x\sim\mathcal{N}(0,1)$，偶函数观测 $h(x)=x^2$；取缩放 UT 参数 $\alpha=1,\kappa=0,\beta=2$，测量噪声为零。对比 UT 与 EKF 给出的预测观测均值与方差，并计算线性更新互协方差 $P_{xy}$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-11">
<summary>查看思路提示与独立解答（卷三 · E09-11）</summary>

- **思考切入点**：构造 $3$ 个对称 Sigma 点穿过 $h(x)=x^2$ 对比 EKF 的零梯度切线，再由偶函数对称性检验互协方差 $P_{xy}$ 为何恒为零。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-11](../solutions/exercises/ch09.md#e09-11)
</details>

<a id="e09-12"></a>

#### E09-12：圆周均值、对跖歧义与先验支持

（1）两个等权粒子位于 $+179^\circ$ 与 $-179^\circ$，求算术均值、式(9-13)圆周均值、合向量长度 $\rho$ 与 $N_{\mathrm{eff}}$；改为 $+90^\circ$ 与 $-90^\circ$ 重算。（2）两静止粒子位于 $0^\circ$ 与 $10^\circ$、初始等权 $[0.5,\ 0.5]$，两帧独立观测标准差 $\sigma=0.01^\circ$（第 1 帧测 $10^\circ$、第 2 帧测 $0^\circ$），对比“对数域保留正先验支撑”与“显式赋零先验”。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-12">
<summary>查看思路提示与独立解答（卷三 · E09-12）</summary>

- **思考切入点**：第 1 问用式(9-13)复相量和检验 $\pm 90^\circ$ 对跖抵消导致的 $\rho=0$ 奇异；第 2 问对比对数域防下溢与硬赋零权重的恢复能力。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-12](../solutions/exercises/ch09.md#e09-12)
</details>

<a id="e09-13"></a>

#### E09-13：PHD 人数方差与伯努利空观测存在更新

（1）离散空间仅含互斥格点 $\{a,b\}$：模型 A 恒有 $1$ 人，落在 $a$ 或 $b$ 概率各 $0.5$；模型 B 要么无人（概率 $0.5$），要么两处各站 $1$ 人（概率 $0.5$）。比较两模型的 PHD 强度、总人数均值与方差，并对 $\vec{D}^-=[0.5,\ 0.5]$、$p_D=0.8$ 做一次泊松 PHD 空观测更新。

（2）改用“至多 $1$ 人”的单伯努利模型（先验 $r=0.8$），收到 $Z=\varnothing$ 时分别按 $p_D=0.9$ 与 $p_D=0.1$ 用式(9-21)求后验 $r^+$，并与期望人数同为 $0.8$ 的泊松 PHD 对照。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-13">
<summary>查看思路提示与独立解答（卷三 · E09-13）</summary>

- **思考切入点**：第 1 问比较同强度不同基数方差的两模型并算泊松空观测衰减；第 2 问代入式(9-21)对照高、低检出率下的单伯努利存在概率。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-13](../solutions/exercises/ch09.md#e09-13)
</details>

<a id="e09-14"></a>

#### E09-14：OSPA 与 GOSPA 的归一化差别及度量边界

初始真值集 $X=\{32^\circ\}$，估计集 $Y=\{30^\circ,70^\circ\}$，取 $p=1$、$c=10^\circ$（GOSPA 取 $\alpha=2$）。分别计算两项距离；再向 $X,Y$ 同时添入完全测准的目标 $100^\circ$ 观察变化；最后用 $A=\{0^\circ,10^\circ\},B=\{0^\circ,11^\circ\},C=\{1^\circ,11^\circ\}$（$c=100^\circ$）验证违规取 $p=0.5<1$ 为何破坏三角不等式。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-14">
<summary>查看思路提示与独立解答（卷三 · E09-14）</summary>

- **思考切入点**：按式(9-22)分别算出添入完美目标前后的 OSPA 稀释效应与 GOSPA 三项拆解，再用三点集验证 $p=0.5$ 违背三角不等式。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-14](../solutions/exercises/ch09.md#e09-14)
</details>

<a id="e09-15"></a>

#### E09-15：随机游走的固定滞后 RTS 平滑与乱序观测融合

标量随机游走 $x_t=x_{t-1}+v_t,\ z_t=x_t+w_t$，初态 $x_0\sim\mathcal{N}(0,1)$，$Q=R_{\mathrm{obs}}=1$（相互独立零均值高斯）。（1）顺序收到 $z_1=1,z_2=0$，完成两步前向 KF，并在时刻 $2$ 用式(9-23) RTS 回修时刻 $1$；（2）另取 $z_1=2,z_2=-1$ 但先到 $z_2$、后到迟到的 $z_1$，对比原时刻回放（联合高斯条件更新）、丢弃迟到观测及错把 $z_1$ 当时刻 $2$ 新观测三种策略。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-15">
<summary>查看思路提示与独立解答（卷三 · E09-15）</summary>

- **思考切入点**：第 1 问先跑两步前向 KF 再按式(9-23)求平滑增益 $C_1$ 回修时刻 1；第 2 问对比乱序观测回放、丢弃与错置三种口径。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-15](../solutions/exercises/ch09.md#e09-15)
</details>

<a id="e09-16"></a>

#### E09-16：实际双麦 PCM 波形链的时间轴与评分分母

复核 §9.5 配套的双麦 16 位 PCM 实验（校验清单与 [`array_noisy.wav`](../codes/chapters/ch09/tracking_audio/array_noisy.wav) 后重跑 RMS 门控、GCC-PHAT 与卡尔曼滤波）：推导完整帧数 $197$、首末帧状态时刻与整窗可用时刻，并核对有效帧与缺测帧的分组 RMSE 聚合方式。

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch09/tracking_audio/MANIFEST.json)。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-16">
<summary>查看思路提示与独立解答（卷三 · E09-16）</summary>

- **思考切入点**：先由总采样点、窗长 $512$ 与帧移 $160$ 算出完整帧数与双时间戳，再区分有效帧与缺测帧的 RMSE 评分分母。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-16](../solutions/exercises/ch09.md#e09-16)
</details>

<a id="e09-17"></a>

#### E09-17：图 56 两条信息边界——相关观测与仅测方位尺度歧义

结合 §9.1 式(9-1)、§9.2.1 式(9-11)与图 56 完成两项推导：

1. 标量静止先验 $x\sim\mathcal{N}(0,1)$ 收到两条强相关观测 $\vec{z}=[1,\ 1]^\top$，噪声协方差 $\mathbf{R}_{\mathrm{obs}}=[1,\rho;\ \rho,1]$（$\rho=0.9$），推导式(9-11)精确后验并与误设 $\rho=0$ 对比（含天真融合器的真实均方误差）；
2. 固定阵列在原点，常速度目标初位 $\vec{p}_0=[1,\ 2]^\top\ \mathrm{m}$、速度 $\vec{v}=[1,\ 0]^\top\ \mathrm{m/s}$，对照两倍轨迹列出 $t=0,1,2\ \mathrm{s}$ 的方位与距离，并写出四维初态雅可比零空间证明。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-17">
<summary>查看思路提示与独立解答（卷三 · E09-17）</summary>

- **思考切入点**：第 1 问将 $\rho=0.9$ 代入式(9-11)并用 Joseph 真方差核对误设 $\rho=0$ 的过度自信；第 2 问检验整倍缩放位于方位雅可比零空间。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-17](../solutions/exercises/ch09.md#e09-17)
</details>

<a id="e09-18"></a>

#### E09-18：完整对数似然与连续缺测的 IMM 递推

两个同坐标系标量随机游走模式（步长 $1\ \mathrm{s}$），$Q_1=0$、$Q_2=4\ \mathrm{deg}^2$，$R_{\mathrm{obs}}=1\ \mathrm{deg}^2$，初态均值 $0^\circ$、方差 $1\ \mathrm{deg}^2$，初始模式概率 $(0.8,\ 0.2)$，转移矩阵 $\mathbf{T}=[0.9,0.1;\ 0.2,0.8]$。时刻 $1$ 测得 $z_1=3^\circ$，时刻 $2,3$ 连续缺测，按 §9.2.5 IMM 四步与式(9-17)逐步复算。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-18">
<summary>查看思路提示与独立解答（卷三 · E09-18）</summary>

- **思考切入点**：时刻 1 模式似然须保留 $-\frac{1}{2}\ln(2\pi S_j)$ 归一项；随后两步缺测跳过似然更新，仅右乘 $\mathbf{T}$ 并按式(9-17)混匀。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-18](../solutions/exercises/ch09.md#e09-18)
</details>

<a id="e09-19"></a>

#### E09-19：双麦 PCM 半采样整数时钟与 2 帧退役边界复算

沿用 §9.5 生命周期状态机与图 72 的双麦 PCM 设置：$N_w=512$、帧移 $160$，第 $81$ 帧为静默前末有效帧，$T_{\max}=0.20\ \mathrm{s}$ 对应 $a_{\max}=6400$ 刻度。用式(9-27)逐项手算第 99～102 帧观测龄期，证明实时整窗可用时钟与离线窗中心状态时钟为何在退役帧号与累计确认发布帧数（$187$ 帧 vs $189$ 帧）上相差 $2$ 帧。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-19">
<summary>查看思路提示与独立解答（卷三 · E09-19）</summary>

- **思考切入点**：先用式(9-27)把第 81 帧和第 99～102 帧换算成半采样整数刻度，再比对 $k_{\mathrm{avail}}$ 与 $k_{\mathrm{state}}$ 跨过 $a_{\max}=6400$ 的帧差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-19](../solutions/exercises/ch09.md#e09-19)
</details>

<a id="e09-20"></a>

#### E09-20：三维姿态转换、切平面投影与球面 vMF 更新

沿用 §9.2.5 三维约定——方位角 $\theta$ 从 $+y$ 朝 $+x$ 为正，俯仰角 $\phi_{\mathrm{el}}$ 朝 $+z$ 为正——设阵列相对世界系绕 $+z$ 轴右手正转 $+90^\circ$（式(9-18)中 $\mathbf{R}_{\mathrm{WA}}=[0,-1,0;\ 1,0,0;\ 0,0,1]$）。

依次完成四项复算：

1. 将阵列系方向 $(\theta_{\mathrm{A}},\phi_{\mathrm{el}})=(30^\circ,0^\circ)$ 转入世界系；
2. 对 $\vec{v}=[0,\ 2,\ 0]^\top$、$\mathbf{C}_v=0.04\mathbf{I}$ 用式(9-18)求切平面协方差 $\mathbf{C}_u$；
3. 用式(9-18)求俯仰 $80^\circ$ 处等经纬网格密度畸变倍数与半锥角 $10^\circ$ 天顶球冠均匀概率；
4. 给定先验 $\mathrm{vMF}([0,1,0]^\top,\ 3)$ 与似然方向 $\vec{y}=[1,0,0]^\top,\ k_y=4$，按 §9.2.5 球面 vMF 共轭更新求后验与期望 $\mathbb{E}[\vec{u}]$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-20">
<summary>查看思路提示与独立解答（卷三 · E09-20）</summary>

- **思考切入点**：先将方位与俯仰转为单位向量并代入式(9-18)算旋转、切平面投影与立体角畸变，最后直接相加 vMF 自然参数求后验。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-20](../solutions/exercises/ch09.md#e09-20)
</details>

<a id="e09-21"></a>

#### E09-21：本机扬声器残余回声杂波扇区门控

某近端已确认轨迹在 $t=0$ 状态为 $\hat{\vec{s}}_0=[20^\circ,\ 0^\circ/\mathrm{s}]^\top$，$\mathbf{P}_0=\operatorname{diag}(4,1)$，$\Delta t=1\ \mathrm{s}$，$\mathbf{Q}=\operatorname{diag}(1,0)$，$R_{\mathrm{obs}}=4\ \mathrm{deg}^2$。本机扬声器在 $\theta_{\mathrm{spk}}=-45^\circ$，排斥半宽 $\tau_{\mathrm{spk}}=10^\circ$。

近端静默而远端播报时，残余回声每帧在 $z=-45^\circ$ 产生伪峰。依次复算：（1）无门控下两步被劫持的后验；（2）仅启 $\varepsilon_\nu\le 9$ NIS 门控却不启式(9-24)时为何仍孵化假轨；（3）启用式(9-24)在纯远端播放期与双讲期（$I_{\mathrm{dt}}=1,\ Z_1=\{-45^\circ,\ 22^\circ\}$）的表现。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-21">
<summary>查看思路提示与独立解答（卷三 · E09-21）</summary>

- **思考切入点**：先算无门控两步被回声拉偏的后验及单靠 NIS 却放任新轨孵化的漏洞，再检验式(9-24)在纯播报与双讲下的开关逻辑。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-21](../solutions/exercises/ch09.md#e09-21)
</details>

<a id="e09-22"></a>

#### E09-22：视听异构延迟回溯、视场盲区与身份指标

完成三项连贯复算：

1. 音频追踪器在 $t_4=0.04\ \mathrm{s}$ 状态为 $\hat{\vec{s}}_4^a=[13,\ 100]^\top$（$13^\circ,100^\circ/\mathrm{s}$）、$\mathbf{P}_4^a=[9,20;\ 20,100]$（短窗过程噪声近似为零），此时收到曝光在 $t_1=0.01\ \mathrm{s}$（滞后 $0.03\ \mathrm{s}$）的人脸角 $z_v(t_1)=10^\circ$（$R_v=1\ \mathrm{deg}^2$）。对比错当当前更新（$\mathbf{H}=[1,\ 0]$）、式(9-25)一步回溯与历史重放；
2. 摄像头水平视场 $[-45^\circ,+45^\circ]$、视场内 $p_{D,v}^{\mathrm{in}}=0.95$，对位于 $+60^\circ$、先验 $r=0.8$ 的声学轨迹收到空视觉帧，对比视场感知与盲套 $p_{D,v}=0.95$ 的式(9-21)结果；
3. 两帧真值均为 $\{\text{GT1}:-20^\circ,\ \text{GT2}:+20^\circ\}$，对比“第 2 帧两轨互换 ID”与“互换 ID 同时多出 $-45^\circ$ 假轨”下的式(9-22) `OSPA`（$p=1,c=10^\circ$）与 `MOTA`（门限 $10^\circ$）。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-22">
<summary>查看思路提示与独立解答（卷三 · E09-22）</summary>

- **思考切入点**：第 1 问用式(9-25)按 $-\Delta t_{\mathrm{lag}}$ 回溯当前态；第 2 问对视场外目标令 $p_{D,v}=0$ 代入式(9-21)；第 3 问并联算 OSPA 与 MOTA。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-22](../solutions/exercises/ch09.md#e09-22)
</details>

<a id="e09-23"></a>

#### E09-23：对称交叉轨迹上的 JPDA 边缘关联概率与硬指派 GNN 对照

考察 §9.3.1～§9.3.2 的一维双轨双观测对称交叉单帧更新：两轨共享 $P^-=2.0\ \mathrm{deg}^2$、$R_{\mathrm{obs}}=2.0\ \mathrm{deg}^2$，故 $S=4.0\ \mathrm{deg}^2$、$K=0.5$。设 $P_D=1$ 且无杂波，合法联合事件仅有顺接 $\Theta_1=\{(1\to 1),(2\to 2)\}$ 与交叉 $\Theta_2=\{(2\to 1),(1\to 2)\}$。完成两项复算：

1. **相向逼近情形**：预测 $\hat\theta_1^-=-2.0^\circ,\hat\theta_2^-=+2.0^\circ$，观测 $z_1=-1.5^\circ,z_2=+1.5^\circ$，求联合权重、JPDA 边缘概率 $\beta_{jt}$ 及后验均值与方差；
2. **近交叉模糊情形**：预测 $\hat\theta_1^-=-0.5^\circ,\hat\theta_2^-=+0.5^\circ$，观测 $z_1=-0.4^\circ,z_2=+0.4^\circ$，对比硬指派 **GNN** 与 **JPDA** 软组合新息 $\bar\nu_1$ 及均值扩散方差增量 $\tilde P_1=K^2\bigl(\sum_j\beta_{j1}\nu_{j1}^2-\bar\nu_1^2\bigr)$。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch09.md#e09-23">
<summary>查看思路提示与独立解答（卷三 · E09-23）</summary>

- **思考切入点**：先由高斯似然比算出顺接 $\Theta_1$ 与交叉 $\Theta_2$ 的边缘权重 $\beta_{jt}$，再按式(9-19)和引理 9-1 核对近交叉区的软新息与扩散方差增量。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch09.md#e09-23](../solutions/exercises/ch09.md#e09-23)
</details>

#### 进阶概念自测

完成上面可运行练习后，可用以下四道综合思考题检验对跨模块联动的掌握程度：

**1.** **KF 手算＋静默外推**：沿用算例 9-1 的末态（$[30.72,\ 0.513]^{\top}$，角度方差 $3.705$）。若接下来两帧静默无观测，只预测不更新，手算两帧后的角度与方差，并说明波束转向限速如何整定。

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>查看核对要点</summary>

**核对要点**：每帧角度外推 $+0.513^\circ$，两帧后达约 $31.75^\circ$；角度方差按 $3.705\to 4.49\to 5.80$ 增长，完整协方差依次约为

$$\begin{aligned}
\mathbf{P}_1^-
&\approx\begin{bmatrix}4.49&0.47\\0.47&0.27\end{bmatrix},\qquad
\mathbf{P}_2^-
\approx\begin{bmatrix}5.80&0.74\\0.74&0.28\end{bmatrix}.
\end{aligned}$$

短时静默期间波束沿用外推方向；单帧波束转角上限应按最大物理角速度与帧移之积 $\omega_{\max}\Delta t$ 整定，而不应脱离帧率硬写固定的“3°～5°/帧”。
</details>

**2.** **数据关联二选一**：两条轨迹（A 在 $20^\circ$、B 在 $60^\circ$），收到观测 $\{22^\circ,58^\circ\}$，JPDA 与最近邻如何处理？再混入一个 $19^\circ$ 假峰，比较两者差异。

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>查看核对要点</summary>

**核对要点**：无杂波时两者都将 $22^\circ$ 配 A、$58^\circ$ 配 B。混入 $19^\circ$ 假峰后，硬最近邻把离 A 仅 $1^\circ$ 的假峰派给 A 而丢弃真观测 $22^\circ$；JPDA 枚举全部一对一合法事件，用 $19^\circ$、$22^\circ$ 与漏检条件的概率加权更新 A。若杂波强度 $\kappa$ 标定过低，JPDA 同样会偏向更近的 $19^\circ$，软关联不能替代合理的 $p_D$ 与 $\kappa$ 标定（见 [Fortmann 等 1983](https://doi.org/10.1109/JOE.1983.1145560)）。
</details>

**3.** **PHD＋OSPA**：某帧从 PHD 强度提取出 $28^\circ$ 与 $-40^\circ$ 两个目标，真值为 $25^\circ$ 处一人。人数估对了吗？取 $p=1,c=10^\circ$ 计算 OSPA。

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>查看核对要点</summary>

**核对要点**：多估了 $1$ 个虚警目标。最优配对将 $28^\circ$ 配 $25^\circ$（误差 $3^\circ$），未配对的 $-40^\circ$ 罚 $c=10^\circ$，除以较大基数 $n=2$ 得 $\mathrm{OSPA}=(3^\circ+10^\circ)/2=6.5^\circ$。
</details>

**4.** **VAD 门控＋波束限速**：说话人突然静默 $5$ 帧，追踪仅做预测。第 1 问：WPE、空间噪声协方差与单通道降噪器噪声功率各应怎样更新？第 2 问：$5$ 帧内转角限值及超时后如何处理？

<details class="tutorial-details is-hint" data-pdf="expand">
<summary>查看核对要点</summary>

**核对要点**：静默期延迟缓冲能量过低导致相关矩阵病态时，冻结 WPE 系数更新（刚停声头几帧延迟抽头内仍含混响能量，需综合回归能量与功率下限判断）；确认无目标语音且无双讲时，更新空间噪声协方差与单通道降噪器的噪声功率谱。$5$ 帧累计最大转角约为 $5\omega_{\max}\Delta t$；超出保持门限或预测方差超限时停止外推，冻结波束或退回宽主瓣监听模式。
</details>

<a name="sec-9-7"></a>

### 9.7 本章小结

1. **单目标贝叶斯滤波与圆周基座**：用方差比例“信任跷跷板”与 Joseph 形式打通线性卡尔曼滤波，以 CV / CA / Langevin-OU / Singer（含小步长防相消展开）刻画不同运动形态，配合圆周安全 UKF（$2L+1$ Sigma 点）与对数域 SIR 粒子滤波避开 `±179° → 0°` 反指惨案；同时警惕单阵仅测方位尺度歧义与高重叠帧相关观测引发的过度自信。
2. **多目标数据关联与 RFS 家族**：从 GNN 匈牙利硬指派、JPDA 确认矩阵软关联（含漏检与分歧膨胀项）与 MHT $N$-scan 剪枝，演进到免关联爆炸的 GM-PHD 四步闭环与带出生标签的 LMB / $\delta$-GLMB；验收须并行报告集合距离（`OSPA / GOSPA`）与轨迹身份连续性（`MOTA / MOTP / IDSW / HOTA`）。
3. **系统闭环与工业开源实时引擎**：在快慢双时钟下严格区分状态时刻、发布时刻与观测龄期，结合本机扬声器回声禁区、含过程噪声 Bar-Shalom 一步 OOSM 视听回溯与三态/四态生命周期；对照 ODAS 纯 C 实时 3D 管线（`mod_ssl → mod_sst → mod_sss`）与 SAF RBMCDA 完成工程选型。
4. **2020–2026 神经与具身音视频追踪前沿**：以 Track-wise SELD、icoDOA（60 重球面旋转等变）、IPDnet2（因果 `oSpatialNet` 隐态维持多源连贯且算力 $<2\%$）与 Attn-DPF（端到端可微粒子滤波）突破纯声学瓶颈，再借 STNet、ROAM-ASD、Beyond Visible Speakers 声纹保号与 IMU 自转前馈补偿，打通 LOCATA Task 3–6 与 RoboHEARD 真实机器人交互闭环。

> **章尾跨章接力棒**：本章完成了全书定位、波束、回声消除、去混响、分离与追踪六大核心算法拼图的最后一块，把摇摆断续的单帧定位快照平滑成连贯的多目标轨迹，并打通工业 C 管线、神经/视听追踪与[第 15 章](15_target-extraction-diarization.md)目标提取接口。算法在离线电脑上跑通只是起点，一旦搬进真实嵌入式芯片，WOLA 整窗延迟、SRO 晶振漂移与模块级联错位会瞬间放大故障。下一站[第 10 章：工程实现、评测与产业实践](10_engineering-practice.md)将直面实时落地硬账本与全书统一评测体系。

---

> 📄 本篇信息：配图 18 张（含 13 张编号插图与 5 张 G08 真实物理移动/交叉/自转波形语谱图，另跨章引用第 10 章图 22） ｜ [回首页](00_overview.md)
