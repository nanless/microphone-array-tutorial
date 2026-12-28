🌐 **简体中文** ｜ [English](../chapters_en/05_beamforming.md)

> 第 5 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 4 章](04_doa-estimation.md) ｜ 下一篇：[第 6 章](06_aec.md)

---

## 5. 波束形成（Beamforming）

| 阅读轨道 | 对应小节 | 本遍学习目标 |
|---|---|---|
| **第一轨 · 核心主干（首遍顺读）** | `§5.1` → `§5.2` → `§5.3`（不含高阶差分细节）→ `§5.4` → `§5.5`（LCMV 与 SDW-MWF 拆解）→ `§5.6` → `§5.7` → `§5.9` → `§5.10` | 建立 DSB、超指向与 MVDR/MPDR 主线，掌握对角加载与失配保护、GSC 结构、单通道后置滤波与神经掩码混合波束选型 |
| **第二轨 · `[★★ 进阶选读]`（首遍可跳过）** | `§5.3.1`（高阶 DMA 均衡与滚降）、`§5.5.2`（时域 Frost）、`§5.8`（球谐域三维波束与刚性球散射）、`§5.9`（GEV/BAN 广义特征值） | 深入紧致差分阵列白噪极限、时域约束投影更新、三维球谐展开及广义特征值无参考缩放校准 |

<a name="sec-5-1"></a>

### 5.1 统一问题表述

先建立一幅直观的声学画面：把麦克风阵列想象成一盏可调角度的**“声学手电筒”**。同一句话到达不同麦克风的时刻略有先后，如果先把各通道的传播时差补齐再相加，正前方目标方向就会汇聚成一道高亮的**主瓣（mainlobe）**，把目标语音完整保留下来；偏离该方向的房间反射与环境吵声因相位未能对齐，被压低成周围较弱的**旁瓣（sidelobe）**；更进一步，自适应波束还能在强干扰说话人方向专门挖出一道黑暗缝隙——**零陷（null）**，把干扰精准挡在门外。

在短时傅里叶变换（STFT）频域中，把第 $\ell$ 帧、第 $k$ 个频点的 $M$ 路麦克风复数谱排成列向量 $\vec x(k,\ell)\in\mathbb C^{M\times1}$，同样长度的滤波器复权重列向量记为 $\vec w(k,\ell)\in\mathbb C^{M\times1}$。上标 $H$ 表示厄米共轭转置（复内积与柯西—施瓦茨不等式见[第 0 章 §0.2.5](00_math-foundations.md#sec-0-2-5)），波束形成在该时频点的输出是一个标量复数谱值：

$$y(k,\ell) = \vec{w}^H(k,\ell)\,\vec{x}(k,\ell).\tag{5-1}$$

本章沿用第 2 章的几何与相位符号约定：均匀线阵的麦 1 位于左端原点 $x_1=0$，后续阵元沿 $+x$ 轴等距排列，相邻间距为 $d$；方位角 $\theta$ 从正横 $+y$ 轴向 $+x$ 轴顺时针量起，正角声源位于 $+x$ 一侧，单位方向向量 $\vec u$ 从阵列指向声源。定义到达时刻差 $\tau_{ij}=t_i-t_j$，则正角远场平面波先到达右侧阵元，$\tau_{21}=-d\sin\theta/c$；以麦 1 为相位参考时，第 $m$ 支麦克风（$m=1,\ldots,M$）的自由场导向矢量分量为

$$a_m(f,\theta)=e^{+\mathrm{j}2\pi f(m-1)d\sin\theta/c}.\tag{5-2}$$

后文固定单个时频点推导时省略 $(k,\ell)$ 或 $f$ 参数。由于式(5-1)固定写成共轭内积 $y=\vec w^H\vec x$，真正乘到第 $m$ 路观测谱 $x_m$ 上的复系数是 $w_m^*$：例如等权延迟求和取 $\vec w=\vec a/M$ 时，$w_m^*=a_m^*/M$ 恰好抵消 $a_m$ 的传播超前相位。本章全部正负号与共轭方向均严格遵循这一约定。

把复乘子 $w_m^*$ 写成极坐标 $w_m^*=|w_m|e^{-\mathrm j\angle w_m}$，式(5-1)的每一次复数乘法就对应直白的物理操作：幅度 $|w_m|$ 给第 $m$ 路麦克风调音量大小，相角 $-\angle w_m$ 把这一路波形向前或向后移相，最后把 $M$ 路调完音量、拨准相位的声音直接相加。目标方向上各路波形峰对峰对齐，叠加后完整保留；干扰方向上若两路被移成相差 $180^\circ$ 的反相，峰对谷相撞就会彼此抵消。后文凡出现复权重向量 $\vec w$，都可以直接按这套“调音量 $|w_m|$ + 移相 $-\angle w_m$ 再相加”的画面来读。

本章前半部分（§5.2～§5.5）围绕约束最小方差展开：先由延迟求和（DSB）、超指向（Superdirective）与最小方差无失真响应（MVDR）建立统一框架，再在 §5.5 扩展至多约束 LCMV，并在 §5.5.1 与 §5.5.2 衔接语音失真加权多通道维纳滤波（SDW-MWF）和时域 Frost 更新。后半部分（§5.6～§5.9）依次讨论广义旁瓣对消器（GSC）、单通道后置滤波、球谐域三维波束，以及结合广义特征值（GEV）与神经网络掩码的现代混合架构。

第一次读本章，可以先打开零安装交互页[四麦波束形成实验室](../assets/readme/lab/array-lab.html)，拖动指向角、阵元间距与对角加载，或一键切换“空间混叠栅瓣警戒”与“超指向高加载”预设，直观感受主瓣、栅瓣、白噪代价与听感变化；再完成[§5.2](#sec-5-2)的双麦手算，并在[§5.4](#sec-5-4)对照算例 5-2、图 16 与真实双人声听诊组核对目标响应、干扰衰减和底噪变化。需要指定多方向硬零陷时，再顺读[§5.5](#sec-5-5)。

| 缩写 | 英文全称 | 本章用途 |
|---|---|---|
| SCM | Spatial Covariance Matrix | 描述各通道功率与通道间相关性的空间协方差矩阵 |
| RTF | Relative Transfer Function | 各麦克风相对于参考麦克风的目标传递函数比值 |
| MPDR / MVDR | Minimum Power / Minimum Variance Distortionless Response | 分别基于总观测 $\mathbf R_{xx}$ 与纯噪声 $\mathbf R_{nn}$ 的无失真波束 |
| VAD / SPP | Voice Activity Detection / Speech Presence Probability | 帧级语音活动判决／逐时频点语音存在概率 |
| INR | Interference-to-Noise Ratio | 定向干扰功率与单麦非相关背景白噪声功率之比 |
| LMS / NLMS / RLS | Least Mean Squares / Normalized LMS / Recursive Least Squares | 无约束自适应滤波递推更新算法 |
| ABM | Adaptive Blocking Matrix | 随观测统计在线调整的目标阻塞矩阵 |

> **适用范围与复现提示**：本章正文试听包含公开真实多麦录音（LOCATA 15 麦实录）与真实中文男女声合成的 4 麦听诊组（详见 §5.4），其余数理核验练习仍保留可控合成音频，通用口径见[15 分钟入门指南](00a_quickstart.md)；纯 NumPy 求解核位于 `codes/chapters/ch05/`，开源库接口差异见[空间处理研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md)。

工程声场中的干扰与背景通常拆解为三类空间相关模型：

- **空间白噪声**：麦克风或前置放大器的底噪在各通道等功率、互不相关时，协方差为 $\mathbf R_{vv}=\phi_v\mathbf I$。若底噪是唯一的非目标成分，则总干扰加噪声协方差 $\mathbf R_{nn}=\mathbf R_{vv}$。白噪声增益（WNG）衡量波束对这类底噪的敏感程度。风噪来自局部气压波动，相近麦克风之间仍可能相关，相关程度随间距和频率变化，见[第 14 章 §14.8](14_spatial-wearable-arrays.md#sec-14-8)。
- **各向同性弥散噪声**：指封闭房间内经多次壁面反射后方向均匀混合的晚期混响或环境底噪，协方差为 $\mathbf R_{\mathrm{diff}}=\phi_d\mathbf\Gamma$。如[第 0 章 §0.5.4](00_math-foundations.md#sec-0-5-4) 式(0-44) 球面积分所证，三维球面各向同性弥散场的归一化空间相干矩阵元素为 $[\mathbf\Gamma]_{ij}=\operatorname{sinc}(2fd_{ij}/c)$，其中采用归一化定义 $\operatorname{sinc}(x)=\sin(\pi x)/(\pi x)$。低频小间距时 $[\mathbf\Gamma]_{ij}\to 1$，各麦高度同相并构成紧凑阵列差分消噪的物理基础；间距为半波长整数倍时 $[\mathbf\Gamma]_{ij}=0$；高频大间距时 $\mathbf\Gamma\to\mathbf I$。若声场限于水平面（二维柱面弥散场），相干系数换为第一类零阶柱贝塞尔函数 $J_0(2\pi fd_{ij}/c)$（[Habets & Gannot, *JASA*, 2008](https://israelcohen.com/wp-content/uploads/2018/05/JASA_Nov2008.pdf)）。
- **定向点干扰**：指竞争说话人或局部声源。单点干扰贡献秩一协方差项 $\phi_i\vec a(\theta_i)\vec a^H(\theta_i)$：以两麦为例，记干扰到达两麦的相位差为 $\psi_i=2\pi f d\sin\theta_i/c$，其外积矩阵具体展开为 $\phi_i\begin{bmatrix}1&e^{-\mathrm j\psi_i}\\e^{+\mathrm j\psi_i}&1\end{bmatrix}$。第二行只是第一行乘以常数 $e^{+\mathrm j\psi_i}$，矩阵秩为 $1$，说明两路干扰波形之间锁定着固定相位关系，只要把第二路旋转相应相角后相减就能把干扰完全抹平；相比之下，空间白噪声协方差 $\phi_v\mathbf I_2=\begin{bmatrix}\phi_v&0\\0&\phi_v\end{bmatrix}$ 的非对角元素全为 $0$、矩阵满秩，两路起伏互不相干，怎么旋转加减都消不掉。在有限干噪比下，MVDR 可能在干扰方向保留小幅响应，见[练习 E05-02](#e05-02)。

沿用[第 2 章 §2.6.3～§2.6.4](02_basics-signal-model.md#sec-2-6-3) 的定义，任意权重 $\vec w$ 在期望导向 $\vec a$ 上的白噪声增益（WNG）与弥散场指向因数 $Q$（及指向性指数 DI）为

$$\begin{aligned}
G_{\mathrm{WNG}}&=\frac{|\vec{w}^H\vec{a}|^2}{\vec{w}^H\vec{w}},\qquad
\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}G_{\mathrm{WNG}},\\
Q&=\frac{|\vec{w}^H\vec{a}|^2}{\vec{w}^H\mathbf{\Gamma}\vec{w}},\qquad
\mathrm{DI}=10\log_{10}Q.
\end{aligned}\tag{5-3}$$

为何弥散场输出功率恰为二次型 $\vec w^H\mathbf\Gamma\vec w$？设单位幅度平面波从立体角 $\Omega$ 入射，波束复响应为 $B(\Omega)=\vec w^H\vec a(\Omega)$。将 $|B(\Omega)|^2=\vec w^H\vec a(\Omega)\vec a^H(\Omega)\vec w$ 在整个球面 $4\pi$ 上均匀求平均，由于权重 $\vec w$ 与来波方向无关，可直接提到积分号外：

$$\begin{aligned}
&\frac{1}{4\pi}\int_{4\pi}|B(\Omega)|^2\,\mathrm{d}\Omega\\
&\qquad=\vec w^H\!\left[\frac{1}{4\pi}\int_{4\pi}\vec a(\Omega)\vec a^H(\Omega)\,\mathrm{d}\Omega\right]\!\vec w\\
&\qquad=\vec w^H\mathbf\Gamma\vec w,
\end{aligned}$$

方括号内第 $(i,j)$ 项恰为 $\frac{1}{4\pi}\int_{4\pi}e^{\mathrm j\kappa\vec u(\Omega)^\top(\vec r_i-\vec r_j)}\,\mathrm{d}\Omega=\operatorname{sinc}(2fd_{ij}/c)=[\mathbf\Gamma]_{ij}$（[第 0 章 §0.5.4](00_math-foundations.md#sec-0-5-4) 式(0-44)），其中 $\kappa=2\pi f/c=2\pi/\lambda$ 为声学角波数，$\vec r_i,\vec r_j\in\mathbb R^3$ 为第 $i,j$ 支麦克风的空间位置向量，阵元间距 $d_{ij}=\|\vec r_i-\vec r_j\|_2$。

**公式逐项代读（式 5-3）**：

- **分子 $|\vec w^H\vec a|^2$**：波束在目标方向上的无量纲功率增益；施加无失真约束 $\vec w^H\vec a=1$ 时恒等于 $1$；
- **分母 $\vec w^H\vec w=\|\vec w\|_2^2$ 与 $\vec w^H\mathbf\Gamma\vec w$**：分别衡量等方差空间白噪声与三维各向同性弥散噪声经波束加权后的归一化输出功率。两者相除得到的 $G_{\mathrm{WNG}}$ 与 $Q$ 均为无量纲线性信噪比提升因子，满足 $\vec w^H\vec a=1$ 时 $G_{\mathrm{WNG}}=1/\|\vec w\|_2^2$——权重模长越大，电子底噪和通道失配就被放大得越厉害。

**用一组极简数字看透 WNG 的物理威力**：设正横双麦目标导向 $\vec a=[1,1]^\top$、每路独立底噪方差为 $1$。等权平均 $\vec w=[0.5,0.5]^\top$ 保持目标增益为 $1$，输出白噪功率降为 $0.5^2+0.5^2=0.5$（$\mathrm{WNG}_{\mathrm{dB}}=+3.01\ \mathrm{dB}$）。

若为了强行抠出低频指向性而采用大数反相权重 $\vec w=[+5,-4]^\top$，虽然正横目标仍精确等于 $5\times 1+(-4)\times 1=1$，但两路不相关底噪无法抵消反而平方叠加，输出白噪功率暴涨至 $5^2+(-4)^2=41$ 倍。这相对单麦恶化 $+16.13\ \mathrm{dB}$（$\mathrm{WNG}_{\mathrm{dB}}=-16.13\ \mathrm{dB}$），相对同阵 DSB 更暴涨 $41/0.5=82$ 倍（相差 $19.14\ \mathrm{dB}$），因此实用波束设计都必须盯紧 WNG。

#### 时域滤波与频域权重

本章核心推导写在窄带频域。处理宽带语音时，工程既可用 STFT 逐频点加权再重叠相加（[§2.5](02_basics-signal-model.md#sec-2-5)），也可在时域令每路通过多抽头 FIR 滤波器后相加，即**滤波求和（filter-and-sum）**结构（典型代表如 §5.5.2 的 [Frost, *Proc. IEEE*, 1972](https://doi.org/10.1109/PROC.1972.8817)）。

从逐频复权重回到可实现时域因果系统须满足三项物理约束：一是实脉冲响应要求正负频权重共轭对称；二是有限 DFT 点乘须满足线性卷积无圆周混叠（见[第 2 章 E02-14](02_basics-signal-model.md#e02-14)）；三是补偿传播滞后须引入统一的**因果建模基准延迟**（[Grimm 等, *EURASIP JASP*, 2016, §5.1](https://doi.org/10.1186/s13634-016-0375-6)）。

例如在 $f_s=16\ \mathrm{kHz}$ 下，若 $x_1[n]=s[n]$、$x_2[n]=s[n-8]$，预留 $8$ 点（$0.5\ \mathrm{ms}$）基准延迟即可因果算出 $y[n]=(x_1[n-8]+x_2[n])/2=s[n-8]$。在离散频率域这等价于乘线性相位 $e^{-\mathrm{j}8\Omega_{\mathrm{d}}}$（$\Omega_{\mathrm{d}}=2\pi f/f_s$），不改变稳态幅频响应但整体平移波形，评测波形 MSE 前应明确是否已扣除该固定延迟。

此外，真实斜入射角度往往对应非整数采样时差，宽带时域滤波求和在预对齐阶段通常采用**分数延迟 FIR 滤波器**（如加窗 $\operatorname{sinc}$ 或 Farrow 多项式插值结构），以避免整数取整或两点线性插值引发的高频相消（见[第 2 章 E02-20](02_basics-signal-model.md#e02-20)）。也可在各子带协同设计波束宽度随频率保持稳定的**恒定束宽（frequency-invariant）**滤波器组（见 §5.4.2），防止偏轴声染色。

<a name="sec-5-2"></a>

### 5.2 延迟求和波束形成器（Delay-and-Sum Beamformer，简称 DSB）：“合唱前先把大家对齐”

延迟求和波束形成器不依赖在线噪声统计，按期望导向 $\vec a(\theta_0)$ 对齐相位后等权平均：

$$\vec{w}_{\mathrm{DSB}} = \frac{1}{M}\vec{a}(\theta_0).\tag{5-4}$$

在[第 4 章 E04-07](04_doa-estimation.md#e04-07) 中，$\theta_0$ 取四麦录音的 SRP-PHAT 谱峰。练习在时域把各路补到麦 1 的到达时刻再相加，本节的 $a_m^*$ 对应同一步相位补偿。读者可先复算估计角和反向角的两组结果，再看下文的方向图。

在单位模导向（$|a_m|=1$）下式(5-4)满足 $\vec w_{\mathrm{DSB}}^H\vec a(\theta_0)=1$；若存在近场衰减或不等通道增益（$|a_m|\ne 1$），则单位无失真空间匹配权重应写为更一般的 $\vec a/\|\vec a\|_2^2$。

#### 双麦延迟求和手算

设两全向麦相距 $d=4\ \mathrm{cm}$，$f=1\ \mathrm{kHz}$，$\theta_0=30^\circ$，$c=343\ \mathrm{m/s}$：

1. 几何时延差 $\Delta\tau=d\sin 30^\circ/c=0.02/343\approx 58.3\ \mu\mathrm{s}$，传播相位差 $\Delta\phi=2\pi f\Delta\tau\approx 0.366\ \mathrm{rad}$（$21.0^\circ$）；
2. 麦 2 先到，$\tau_{21}=-58.3\ \mu\mathrm{s}$，导向矢量 $\vec a=[1,\,e^{+\mathrm{j}0.366}]^\top$；DSB 权重 $\vec w_{\mathrm{DSB}}=\vec a/2$，验证 $\vec w_{\mathrm{DSB}}^H\vec a=1$；
3. 在 $y=\vec w^H\vec x$ 中，麦 2 乘上 $w_2^*=0.5e^{-\mathrm{j}0.366}$（等效推迟 $58.3\ \mu\mathrm{s}$）实现两路同相相加；在两路独立同方差白噪声下，目标功率保持 $1$、噪声功率减半为 $0.5^2+0.5^2=0.5$，输出信噪比提升 $10\log_{10}2\approx 3.01\ \mathrm{dB}$；
4. **侧面来的声音凭什么变小？** 假设有另一路 $1\ \mathrm{kHz}$ 声音从另一端射方向 $\theta=-90^\circ$ 传来（波长 $\lambda=c/f=0.343\ \mathrm{m}$），声波先到麦 1、再晚到麦 2，传播相位差为 $2\pi d\sin(-90^\circ)/\lambda\approx -0.733\ \mathrm{rad}$（$-42.0^\circ$）。再叠加上麦 2 的固定权重相移 $-0.366\ \mathrm{rad}$，两路合成前的残余相位夹角拉大到 $-1.099\ \mathrm{rad}$（$-63.0^\circ$），两根长 $0.5$ 的相量斜向相加，合成长度缩至 $|0.5+0.5e^{-\mathrm j 1.099}|=\cos(1.099/2)\approx 0.853$（$-1.38\ \mathrm{dB}$）。衰减之所以不大，是因为 $d=4\ \mathrm{cm}$ 远小于半波长（$17.15\ \mathrm{cm}$），两路相位拉不开；若把间距放宽到半波长 $d=\lambda/2$ 且波束正横对准 $0^\circ$（$\vec w=[0.5,0.5]^\top$），端射 $+90^\circ$ 干扰到达两麦恰好反相 $180^\circ$（$\vec a=[1,-1]^\top$），等权相加直接抵消归零。

#### 阵因子、旁瓣与白噪声增益上限

记波长为 $\lambda=c/f$、相邻阵元残余相位差 $\psi=(2\pi d/\lambda)(\sin\theta-\sin\theta_0)$，如[第 2 章 §2.6.1～§2.6.5](02_basics-signal-model.md#sec-2-6-1) 有限等比级数所推，单位响应 DSB 的离散均匀线阵方向图为

$$B_{\mathrm{DSB}}(\psi)=e^{\mathrm{j}(M-1)\psi/2}\frac{\sin(M\psi/2)}{M\sin(\psi/2)}.\tag{5-5}$$

式(5-5)的核心工程特性汇总如下（详细推导与几何证明见[第 2 章 §2.6](02_basics-signal-model.md#sec-2-6)）：

- **主瓣与栅瓣**：首零点在 $\psi=2\pi/M$，大阵正横半功率波束宽度 $\Delta\theta_{3\mathrm{dB}}\approx 0.886\lambda/(Md\cos\theta_0)$；当 $d>\lambda/2$ 使 $\psi=2\pi l$（$l\ne 0$）落入可见角域时，出现幅度回到 $1$ 的空间混叠栅瓣。小间距小阵元时应直接反解 $|B_{\mathrm{DSB}}(\psi)|^2=1/2$：例如正横双麦取 $d=\lambda/8$ 时，全空间 $|\theta|\le 90^\circ$ 最小归一化功率仍有 $\cos^2(\pi/8)\approx 0.854$（$-0.69\ \mathrm{dB}$），既无零点也无 $-3\ \mathrm{dB}$ 点。
- **有限 $M$ 第一旁瓣电平与窗函数加权**：仅当 $M\to\infty$ 时均匀加权第一旁瓣才趋近 $-13.26\ \mathrm{dB}$；对常见中小线阵直接按式(5-5)复算，$M=3,4,8,16$ 的第一旁瓣峰值依次为 $-9.54\ \mathrm{dB}$、$-11.30\ \mathrm{dB}$、$-12.80\ \mathrm{dB}$ 与 $-13.15\ \mathrm{dB}$（$M=2$ 无旁瓣峰）。若需压低旁瓣，可采用汉宁窗或等波纹最优主瓣的 **Dolph–Chebyshev 窗**（[Dolph, *Proc. IRE*, 1946](https://doi.org/10.1109/JRPROC.1946.225956)）；调用 [SciPy `chebwin`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.windows.chebwin.html) 时应将默认峰值归一化的窗系数再除以系数和 $\sum w_m$，以保持目标单位响应。
- **白噪声增益硬上限 $G_{\mathrm{WNG}}\le M$**：对单位模导向（$\|\vec a\|_2^2=M$）与任意满足 $\vec w^H\vec a=1$ 的线性权重，应用柯西—施瓦茨不等式得 $1=|\vec w^H\vec a|^2\le\|\vec w\|_2^2\|\vec a\|_2^2=M\|\vec w\|_2^2$；两边除以 $M\|\vec w\|_2^2$ 并取倒数，得出 $G_{\mathrm{WNG}}=1/\|\vec w\|_2^2\le M$，当且仅当 $\vec w=\vec w_{\mathrm{DSB}}$ 取等号（见[第 2 章 §2.6.4](02_basics-signal-model.md#sec-2-6-4)）。任何试图挖零陷或收窄低频主瓣的算法，都必然以让渡一部分 $G_{\mathrm{WNG}}$ 为代价。

上述 $3.01\ \mathrm{dB}$ 增益的前提是**通道噪声互不相关**。读者可按序试听四份 $16\ \mathrm{kHz}$、$2\ \mathrm{s}$、同增益合成对照音频（目标已对齐、单通道噪声标准差 $0.07$，请先调低音量）：

- [对齐目标参考](../codes/chapters/ch05/audio/correlation_reference.wav) ｜ [单麦含噪观测](../codes/chapters/ch05/audio/correlation_single.wav) ｜ [独立噪声两麦平均（降噪 $3.01\ \mathrm{dB}$）](../codes/chapters/ch05/audio/correlation_independent.wav) ｜ [完全相同噪声两麦平均（改善 $0\ \mathrm{dB}$）](../codes/chapters/ch05/audio/correlation_common.wav)

总结 DSB 定位：在精确导向与空间白噪声下达最高 WNG 上限、零病态风险、算力极省，适合作为系统稳健保底基线；但低频孔径远小于波长时趋近全向，且无法针对未知强干扰放置零陷。

<a name="sec-5-3"></a>

### 5.3 超指向的白噪声增益—指向性权衡

既然低频段弥散噪声在相邻麦克风间高度相关（$[\mathbf\Gamma]_{ij}\to 1$），在无失真约束 $\vec w^H\vec a=1$ 下直接最小化球面弥散场输出噪声功率 $\vec w^H\mathbf\Gamma\vec w$，就能最大化指向因数 $Q$（即最大化 DI）。这就是**超指向（Superdirective）波束形成**——公式由 §5.4 的一般 MVDR 推导统一给出，这里先直接取噪声协方差 $\mathbf R_{nn}=\mathbf\Gamma$ 来考察它的物理权衡：

$$\begin{aligned}
\min_{\vec w}\;&\vec w^H\mathbf\Gamma\vec w,\qquad
\text{s.t.}\;\vec w^H\vec a=1,\\
\vec w_{\mathrm{SD}}&=(\vec a^H\mathbf\Gamma^{-1}\vec a)^{-1}
\mathbf\Gamma^{-1}\vec a.
\end{aligned}\tag{5-6}$$

式(5-6)背后的物理直觉可以浓缩成三句话：低频波长远大于阵元间距，弥散噪声到达相邻两支麦克风时几乎同相起伏；超指向波束给两路施加近乎反相的大权重直接相减，把同相弥散噪声大幅抹去，同时靠目标声波在端射方向残留的微小时差拼回单位响应；但两路麦克风各自的电子白噪声互不相关，大权重反相相减不但消不掉它们，反而按权重平方剧烈放大底噪。

在零频率极限 $f\to 0$ 或阵元重合时，$\mathbf\Gamma\to\vec 1\vec 1^\top$ 退化为秩一奇异阵。在低频小间距极限 $d/\lambda\to 0$ 下，经典 **Uzkov 定理（1946）**证明：$M$ 元等距各向同性均匀线阵在三维球面弥散场**端射方向**（$\theta_0=\pm 90^\circ$）的最大可达指向因数趋近于 $Q_{\max}=M^2$，对应 $\mathrm{DI}_{\max}=20\log_{10}M\ \mathrm{dB}$。例如双麦端射超心形可达 $Q_{\max}=4$，即 $6.02\ \mathrm{dB}$。

**[★★★ 专题深化]** Uzkov 上限的勒让德正交展开：定义声源与端射主轴的夹角为端射轴向角 $\varphi\in[0,\pi]$（$\varphi=0$ 为期望端射方向，$\varphi=\pi$ 为正后方）。小间距下 $M$ 元端射线阵的各阶差分可合成关于 $\cos\varphi$ 的至多 $M-1$ 次多项式方向图，从而展开为前 $M$ 阶勒让德多项式 $D(\varphi)=\sum_{l=0}^{M-1}c_l P_l(\cos\varphi)$（球面正交性见[附录 C §18.6.2～§18.6.3](18_appendix-advanced-math.md#sec-18-6-2)）。

利用端射值 $P_l(1)=1$ 与球面正交性 $\frac{1}{2}\int_{-1}^1 P_l(u)P_p(u)\,\mathrm{d}u=\frac{1}{2l+1}\delta_{lp}$（换元 $u=\cos\varphi$），将方向图球面平均功率展开为对角和，再对分子 $\sum c_l=\sum\bigl(\frac{c_l}{\sqrt{2l+1}}\bigr)\sqrt{2l+1}$ 套用柯西—施瓦茨不等式：

$$\begin{aligned}
&\frac{1}{2}\int_0^\pi |D(\varphi)|^2\sin\varphi\,\mathrm{d}\varphi\\
&\quad=\sum_{l=0}^{M-1}\sum_{p=0}^{M-1}c_l c_p^*\\
&\qquad\times\frac{1}{2}\int_{-1}^1 P_l(u)P_p(u)\,\mathrm{d}u\\
&\quad=\sum_{l=0}^{M-1}\frac{|c_l|^2}{2l+1},\\
Q&=\frac{\left|\sum_{l=0}^{M-1}c_l\right|^2}{\sum_{l=0}^{M-1}\frac{|c_l|^2}{2l+1}}\\
&\le\sum_{l=0}^{M-1}(2l+1)=M^2.
\end{aligned}$$

需要注意的是，**正横方向的极限远低于 $M^2$**（对称双麦正横甚至只有 $Q=1$，见下方算例 5-1 第 2 步）。获取低频额外指向性的代价是相邻通道剧烈反相相减，使权重范数暴涨、$G_{\mathrm{WNG}}$ 跌成深负分贝，因此实用系统通常会施加对角加载或 WNG 下限约束。

#### 算例 5-1：超指向权重与白噪声增益

**输入与口径**：双麦小间距线阵 $d=0.05\lambda$，三维球面弥散相干系数 $\rho=\operatorname{sinc}(0.1)\approx 0.9836316$，中间量保留双精度、展示四位小数。

1. **检查 $\mathbf\Gamma$ 病态程度**：$\det\mathbf\Gamma=1-\rho^2\approx 0.0325$，特征值 $1.9836$ 与 $0.0164$（条件数 $\kappa_2\approx 121$），$\mathbf\Gamma^{-1}\approx\begin{bmatrix}30.80&-30.29\\-30.29&30.80\end{bmatrix}$。
2. **正横指向（$\theta_0=0^\circ$）退化**：正横方向的目标同时到达两支麦克风（$\vec a_0=[1,1]^\top$），与低频同相弥散噪声的相位特征完全重叠；若强行做反相相减，会把目标连同噪声一起抵消，因此求解器无法靠差分抠出额外指向性。代数上，$\vec a_0$ 恰为 $\mathbf\Gamma$ 的对称特征向量，$\vec w_{\mathrm{SD}}=[0.5,0.5]^\top=\vec w_{\mathrm{DSB}}$，$\mathrm{WNG}_{\mathrm{dB}}\approx +3.01\ \mathrm{dB}$，$Q=2/(1+\rho)\approx 1.008$（$\mathrm{DI}\approx +0.04\ \mathrm{dB}$）。
3. **端射指向（$\theta_0=90^\circ$）求解**：$\psi=0.1\pi\approx 0.3142\ \mathrm{rad}$，$\vec a=[1,\,0.9511+0.3090\mathrm{j}]^\top$；先算中间向量 $\vec v=\mathbf\Gamma^{-1}\vec a\approx[1.9869-9.3616\mathrm j,\,-1.0033+9.5174\mathrm j]^\top$，再算归一化分母 $Q=\vec a^H\vec v\approx 3.9737$，相除得权重 $\vec w_{\mathrm{SD}}=\vec v/Q\approx[0.5000-2.3559\mathrm{j},\,-0.2525+2.3951\mathrm{j}]^\top$（$|w_1|=|w_2|\approx 2.41$）。
4. **大数相减机理**：$w_1^*a_1\approx 0.5000+2.3559\mathrm{j}$ 与 $w_2^*a_2\approx 0.5000-2.3559\mathrm{j}$ 靠正负大虚部精确对消拼出单位响应 $1$。
5. **核算 $\mathrm{WNG}_{\mathrm{dB}}$ 与 $\mathrm{DI}$**：$\|\vec w_{\mathrm{SD}}\|_2^2\approx 11.60\implies\mathrm{WNG}_{\mathrm{dB}}\approx\mathbf{-10.6\ dB}$，换得 $Q\approx 3.9737\implies\mathrm{DI}\approx +5.99\ \mathrm{dB}$（紧贴双麦极限 $6.02\ \mathrm{dB}$）。对照同一端射指向下的 DSB：$\mathrm{WNG}_{\mathrm{dB}}=+3.01\ \mathrm{dB}$，$\vec w_{\mathrm{DSB}}^H\mathbf\Gamma\vec w_{\mathrm{DSB}}=(1+\rho\cos 0.1\pi)/2\approx 0.9677\implies Q\approx 1.033$，即 **$\mathrm{DI}\approx +0.14\ \mathrm{dB}$**。
6. **通道增益失配放大**：若麦 2 存在 $1\%$ 幅度正偏差（$\vec a_{\mathrm{mis}}=[1,1.01e^{+\mathrm{j}0.3142}]^\top$），超指向输出响应变为 $1.0050-0.0236\mathrm{j}$，偏离 $1$ 达 $2.41\%$，是 DSB 偏差 $0.5\%$ 的近 $5$ 倍（严格上界见 [E05-03](#e05-03)）。
7. **扫描 $d/\lambda$（固定端射 $90^\circ$）**：

| 阵元间距 $d$ | $0.5\lambda$ | $0.1\lambda$ | $0.05\lambda$ | $0.02\lambda$ | $0.01\lambda$ |
|---|---|---|---|---|---|
| 单通道权重模长 $\lvert w_i\rvert$ | $0.50$ | $1.24$ | $2.41$ | $5.98$ | $11.94$ |
| $\mathrm{WNG}_{\mathrm{dB}}$ | $+3.0\ \mathrm{dB}$ | $-4.9\ \mathrm{dB}$ | $-10.6\ \mathrm{dB}$ | $-18.5\ \mathrm{dB}$ | $-24.6\ \mathrm{dB}$ |
| $\mathrm{DI}$ | $+3.0\ \mathrm{dB}$ | $+5.9\ \mathrm{dB}$ | $+6.0\ \mathrm{dB}$ | $+6.0\ \mathrm{dB}$ | $+6.0\ \mathrm{dB}$ |

间距低于 $0.05\lambda$ 后 DI 已被 $6.02\ \mathrm{dB}$ 封顶，而间距每减半（或频率每降一倍频程），$\mathrm{WNG}_{\mathrm{dB}}$ 再下降约 $6\ \mathrm{dB}$。

![图15 WNG–DI 权衡](../figures/fig15_wng_di.png)

**怎么读图 15**：图 15 以 $6$ 麦均匀圆阵为对象，阵半径与相邻弦长均为 $4\ \mathrm{cm}$，波束朝 $+x$ 方向（$\theta_0=90^\circ$，$c=343\ \mathrm{m/s}$）。横轴为 $100$～$8000\ \mathrm{Hz}$ 对数频率，蓝实线为 DSB，红虚线为施加 $10^{-6}$ 相对对角加载的超指向波束（评分代回未加载真实 $\mathbf\Gamma$）。所谓对角加载，就是向 $\mathbf\Gamma$ 主对角线补入微小正数以托住近零特征值，正式公式见 §5.4 式(5-10)：

- **左子图 `(a) 空间白噪声`**：DSB 笔直保持在 $10\log_{10}6\approx 7.78\ \mathrm{dB}$；红虚线在 $100\ \mathrm{Hz}$ 深跌至 $-43.72\ \mathrm{dB}$。在 $300$～$400\ \mathrm{Hz}$ 附近，因相对加载量跨过 $\mathbf\Gamma$ 高阶小特征值量级而出现拐点；随后红虚线一路爬升，在约 **$2.37\ \mathrm{kHz}$（约 $2.4\ \mathrm{kHz}$）**跨过 $0\ \mathrm{dB}$ 单麦基准线，在 $4\ \mathrm{kHz}$ 以上贴近 DSB。
- **右子图 `(b) 三维各向同性弥散噪声`**：DSB 在 $100\ \mathrm{Hz}$ 仅 $0.02\ \mathrm{dB}$，至约 $4.27\ \mathrm{kHz}$ 达峰值约 $8.20\ \mathrm{dB}$ 后因空间旁瓣回落；超指向在 $100\ \mathrm{Hz}$ 即达 $8.62\ \mathrm{dB}$，在 $400$～$1500\ \mathrm{Hz}$ 语音核心区维持超 $10.5\ \mathrm{dB}$ 的高指向性平台，高频自然汇合于 DSB。

上线前建议对求出的权重做四项核查：① 白噪声增益余量 $\mathrm{WNG}_{\mathrm{dB}}$；② 待求逆矩阵二范数条件数 $\kappa_2=\lambda_{\max}/\lambda_{\min}$；③ 高声压下的峰值动态范围与削波率；④ 按器件与结构公差注入随机幅相失配，扫描响应偏差与零陷漂移。

<a name="sec-5-3-1"></a>

#### 5.3.1 差分麦克风：从一阶心形到高阶设计

在耳机、眼镜与小型音箱上，常采用**差分麦克风阵列（Differential Microphone Array，DMA）**直接利用近距阵元相减、内部延迟与频响均衡合成空间梯度方向图。考察沿 $x$ 轴间距为 $d$ 的端射双麦：前端麦 1 在 $x=0$，后端麦 2 在 $x=d$，**正前拾音方向指向 $-x$ 轴**（声波先到麦 1、再经传播滞后到达麦 2）。记声源与 $-x$ 前向轴的夹角为端射轴向角 $\varphi\in[0,\pi]$（正前 $\varphi=0$，正后 $+x$ 方向 $\varphi=180^\circ$），它与 §5.1 的正横方位角 $\theta\in[-90^\circ,+90^\circ]$ 之间满足线性换算 $\varphi=90^\circ+\theta$，从而 $\cos\varphi=-\sin\theta$，麦 2 相对麦 1 的传播延迟为 $\tau_p(\varphi)=(d/c)\cos\varphi=-d\sin\theta/c$，与前文到达时差 $\tau_{21}$ 符号完全一致。

**时域波包直觉（为什么把后麦延迟 $44\ \mu\mathrm s$ 再相减就能“挡住身后噪声”）**：以 TWS 耳机典型的 $d=1.5\ \mathrm{cm}$ 双麦为例，$c=343\ \mathrm{m/s}$ 时声波跨过两麦的传播时间恰好是 $T=d/c\approx 43.7\ \mu\mathrm s$（约 $44\ \mu\mathrm s$）。一阶心形结构令输出 $y(t)=x_1(t)-x_2(t-T)$，即把后麦人为再延迟 $44\ \mu\mathrm s$ 后从前麦里减掉：

- **正后方噪声（$\varphi=180^\circ$）**：声波先到后麦，晚 $44\ \mu\mathrm s$ 才到前麦；经内部再延迟 $44\ \mu\mathrm s$ 后，两路波包在相减点严格重合，相减归零，天然挖出正后方零陷；
- **正前方人声（$\varphi=0^\circ$）**：声波先到前麦，晚 $44\ \mu\mathrm s$ 到后麦，再叠加内部 $44\ \mu\mathrm s$ 延迟，两路波包错开整整 $2T\approx 87.5\ \mu\mathrm s$，相减后留下清晰的波形差分，从而保留前方语音。

将这一结构推广到一般延迟比：令输出 $y(t)=x_1(t)-g\,x_2(t-\tau)$，取增益 $g=1$ 与内部延迟 $\tau=\alpha T$（其中 $T=d/c$，无量纲延迟比 $\alpha\in[0,1]$），并记声学角波数 $\kappa=\omega/c=2\pi f/c=2\pi/\lambda$（$\omega=2\pi f$）。

在低频小间距 $\kappa d\ll 1$ 下，对小相角 $x=\omega[\tau+\tau_p(\varphi)]=\kappa d(\alpha+\cos\varphi)$ 作一阶泰勒展开 $e^{-\mathrm jx}=1-\mathrm jx+\mathcal O(x^2)$，移项立即可见 $1-e^{-\mathrm jx}\approx +\mathrm jx$，由此代入再按正前方 $\varphi=0$ 响应归一化，整理得到一阶 DMA 的频率响应、低频频不变方向图及球面弥散指向因数闭式通式（[Elko & Pong, *ICASSP*, 1997](https://doi.org/10.1109/ICASSP.1997.599609)）：

$$\begin{aligned}
H(\omega,\varphi)&=1-g\,e^{-\mathrm{j}\omega[\tau+\tau_p(\varphi)]}\\
&\approx\mathrm{j}\kappa d(\alpha+\cos\varphi)\quad(g=1,\,\kappa d\ll 1),\\
D(\varphi)&=\frac{\alpha+\cos\varphi}{\alpha+1},\\
\varphi_{\mathrm{null}}&=\arccos(-\alpha),\\
Q(\alpha)&=\frac{(\alpha+1)^2}{\alpha^2+1/3}.
\end{aligned}\tag{5-7}$$

其中指向因数 $Q(\alpha)$ 由轴对称球面平均功率积分求倒数得到，令 $u=\cos\varphi$、$\mathrm{d}u=-\sin\varphi\,\mathrm{d}\varphi$ 即可化简积分：

$$\begin{aligned}
&\frac{1}{2}\int_0^\pi D^2(\varphi)\sin\varphi\,\mathrm{d}\varphi\\
&\quad=\frac{1}{2(\alpha+1)^2}\int_{-1}^{1}(\alpha+u)^2\,\mathrm{d}u\\
&\quad=\frac{\alpha^2+1/3}{(\alpha+1)^2},\\
Q(\alpha)&=\frac{(\alpha+1)^2}{\alpha^2+1/3}.
\end{aligned}$$

对 $Q(\alpha)$ 求导令零，分子 $2(\alpha+1)(\alpha^2+1/3)-2\alpha(\alpha+1)^2=2(\alpha+1)(1/3-\alpha)=0$ 给出**超心形**最优延迟比 $\alpha=1/3$，正好达到双麦 Uzkov 上限 $Q_{\max}=4$。

若改为最大化前后半球功率比（FBR）：

$$\begin{aligned}
\mathrm{FBR}
&=\frac{\int_0^{\pi/2}D^2(\varphi)\sin\varphi\,\mathrm{d}\varphi}
{\int_{\pi/2}^\pi D^2(\varphi)\sin\varphi\,\mathrm{d}\varphi}\\
&=\frac{\alpha^2+\alpha+1/3}{\alpha^2-\alpha+1/3},
\end{aligned}$$

对 $\alpha$ 按商法则求导，分子展开为 $(2\alpha+1)(\alpha^2-\alpha+1/3)-(\alpha^2+\alpha+1/3)(2\alpha-1)=2(1/3-\alpha^2)=0$，解出**超级心形** $\alpha=1/\sqrt 3$，线性前后功率比达 $7+4\sqrt 3\approx13.928$（$11.44\ \mathrm{dB}$）。四类经典一阶模式的参数对照如下：

| 一阶模式名称 | 延迟比 $\alpha$ | 零陷轴向角 $\varphi_{\mathrm{null}}$ | 球面指向因数 $Q$ | 指向性指数 $\mathrm{DI}$ | 核心优化准则 |
|---|---:|---:|---:|---:|---|
| 偶极子（Dipole） | $0$ | $90.00^\circ$ | $3$ | $4.77\ \mathrm{dB}$ | 纯压力梯度，侧向零陷 |
| 超心形（Hypercardioid） | $1/3$ | $109.47^\circ$ | **$4$** | **$6.02\ \mathrm{dB}$** | 最大化三维球面弥散指向因数 $Q$ |
| 超级心形（Supercardioid） | $1/\sqrt 3$ | $125.26^\circ$ | $2+\sqrt 3\approx 3.732$ | $5.72\ \mathrm{dB}$ | 最大化前后半球功率比（FBR） |
| 心形（Cardioid） | $1$ | $180.00^\circ$ | $3$ | $4.77\ \mathrm{dB}$ | 正后方宽零陷（单向拾音） |

![图145：一阶与二阶差分麦克风极坐标方向图族及低频均衡白噪声代价](../figures/fig145_dma_patterns_eq_cost.png)

**怎么读图 145**：左子图 `(a)` 在极坐标下并排展示偶极、一阶超心形/超级心形/心形与二阶心形方向图；图例将方向图改写为全向分量与偶极分量的凸组合 $D(\varphi)=\alpha_1+(1-\alpha_1)\cos\varphi$，其中归一化全向权重 $\alpha_1=\alpha/(1+\alpha)$ 对应上表延迟比 $\alpha=0,1/3,1/\sqrt 3,1$（即 $\alpha_1=0,0.25,0.366,0.50$），零陷依次在 $90^\circ,109.47^\circ,125.26^\circ,180^\circ$。

右子图 `(b)` 以 $d=1.5\ \mathrm{cm}$ 量化低频均衡代价：把一阶 $+6\ \mathrm{dB/oct}$ 与二阶 $+12\ \mathrm{dB/oct}$ 高通滚降拉平后，$200\ \mathrm{Hz}$ 处一阶心形 WNG 跌至 $-22.8\ \mathrm{dB}$，二阶更深跌至 $-47.4\ \mathrm{dB}$，远低于 $-10\ \mathrm{dB}$ 警戒线与 $+3.0\ \mathrm{dB}$ 的双麦 DSB 基准。

拆解一阶 DMA 工程落地的四项核心物理效应：

1. **$+6\ \mathrm{dB/oct}$ 高通斜率、均衡器底噪放大与 $1/f^3$ 硅麦反转预算**：因式(5-1)按共轭内积 $y=w_1^*x_1+w_2^*x_2$ 运算，令 $x_2$ 乘上 $-e^{-\mathrm{j}\omega\tau}$ 对应取共轭权重 $w_2=(-e^{-\mathrm{j}\omega\tau})^*=-e^{+\mathrm{j}\omega\tau}$。由此未均衡一阶权重 $\vec w_{\mathrm{raw}}=[1,\,-e^{+\mathrm{j}\omega\tau}]^\top$ 的范数平方恒为 $\|\vec w_{\mathrm{raw}}\|_2^2=2$，而前向响应 $H(\omega,0)\approx\mathrm{j}\kappa d(1+\alpha)$ 与频率成正比（$+6.02\ \mathrm{dB/oct}$）。代入式(5-3)得低频白噪声增益

    $$\begin{aligned}
    G_{\mathrm{WNG}}&=\frac{|H(\omega,0)|^2}{2}\approx\frac{1}{2}(1+\alpha)^2(\kappa d)^2\\
    &=2\pi^2(1+\alpha)^2\left(\frac{d}{\lambda}\right)^2.
    \end{aligned}$$

    配套 $1/(\mathrm{j}\omega)$ 低频积分均衡器将前向增益拉平为 $1$ 时，非相关自噪声输出功率按 $1/G_{\mathrm{WNG}}\propto 1/f^2$ 增长——频率每降一个倍频程，白噪声功率放大 $4$ 倍（$+6\ \mathrm{dB}$），因此在语音下限（约 $100$～$150\ \mathrm{Hz}$）需要设置增益封顶与高通滚降。需要点破的是，**白噪声信噪比在进入均衡器之前就已经跌进低谷**：小间距差分把两路几乎同相的低频人声抵消得只剩微小幅度（$\propto f$），却把两路互不相关的本底白噪声完整保留下来；均衡器对同频点的人声和底噪同倍数放大，只是把压小的人声连同底噪一起拽回平直，才让听感上的低频“嘶嘶”噪声彻底浮现。

    更关键的是，这会与[第 1 章 §1.1.5](01_problem-definition.md#sec-1-1-5) 指出的硅麦低频 $1/f$ 闪烁噪声发生叠加放大：小间距差分先把低频语音幅度衰减为 $\propto f$，低频均衡把输出功率抬升 $\propto 1/f^2$，乘上 MEMS 自身的 $1/f$ 底噪后，均衡端输出自噪声功率谱按 **$1/f^3$** 急剧攀升。

    按[第 1 章 E01-11](01_problem-definition.md#e01-11) 的定量预算对比两款硅麦：带有 $f_c=1\ \mathrm{kHz}$ 闪烁拐点、高频热噪声减半的 MEMS 硅麦，按 A 计权在 $50\ \mathrm{Hz}$～$8\ \mathrm{kHz}$ 语音频带领先平坦热噪硅麦 **$1.59\ \mathrm{dB}$**，在 $20\ \mathrm{Hz}$～$20\ \mathrm{kHz}$ 全带领先 **$1.91\ \mathrm{dB}$**。

    但装入 $d=1\ \mathrm{cm}$ 端射一阶差分阵后，其在 $100$～$4000\ \mathrm{Hz}$ 的均衡输出底噪反恶化约 **$5\ \mathrm{dB}$**（连续渐近 $+4.86\ \mathrm{dB}$，离散精确求和 $+5.02\ \mathrm{dB}$），里外反转近 $7\ \mathrm{dB}$。因此面向紧凑差分阵列的硅麦选型，应结合未计权低频底噪谱与[第 10 章](10_engineering-practice.md#sec-10-4)动态范围预算共同评估。

2. **近场效应（Proximity Effect）与混响房间 DI 退化**：上述推导假定远场平面波。当人嘴靠近耳机或手持麦克风（$r\sim 10$～$20\ \mathrm{cm}$ 且 $\kappa r\lesssim 1$）时，球面波声压梯度满足

    $$\frac{\partial}{\partial r}\!\left(\frac{e^{-\mathrm{j}\kappa r}}{r}\right)
    =-\left(\mathrm{j}\kappa+\frac{1}{r}\right)\frac{e^{-\mathrm{j}\kappa r}}{r}.$$

    对轴向声源，设人嘴距前端麦 1 为 $r$、距后端麦 2 为 $r+d$，以近端麦 1 处声压为参考，则后麦相对前麦的球面波传递比为 $\frac{r}{r+d}e^{-\mathrm j\kappa d}=\frac{1}{1+d/r}e^{-\mathrm j\kappa d}$。叠加内部延迟 $\tau=\alpha d/c$ 后相减，并在 $d\ll r$、$\kappa d\ll 1$ 下作一阶展开 $\frac{1}{1+d/r}\approx 1-d/r$ 与 $e^{-\mathrm j\kappa d(1+\alpha)}\approx 1-\mathrm j\kappa d(1+\alpha)$：

    $$\begin{aligned}
    H_{\mathrm{near}}
    &=1-\frac{1}{1+d/r}e^{-\mathrm j\kappa d(1+\alpha)}\\
    &\approx 1-\!\left(1-\frac{d}{r}\right)\!\bigl(1-\mathrm j\kappa d(1+\alpha)\bigr)\\
    &\approx d\!\left[\mathrm j\kappa(1+\alpha)+\frac{1}{r}\right].
    \end{aligned}$$

    由此可见，内部延迟 $\tau=\alpha d/c$ 只给后麦增加相位滞后（形成 $\mathrm j\kappa(1+\alpha)$），却不改变球面波随距离扩散的幅度衰减 $1/(1+d/r)$，因此实部衰减项 $1/r$ 不含 $1+\alpha$。与远场响应 $H_{\mathrm{far}}\approx\mathrm{j}\kappa d(1+\alpha)$ 相比，近场幅度抬升比约为 $\sqrt{1+1/[\kappa r(1+\alpha)]^2}$。

    取 $f=100\ \mathrm{Hz}$、$r=0.1\ \mathrm m$，偶极子（$\alpha=0$）抬升约 $14.89\ \mathrm{dB}$，心形（$\alpha=1$）约 $9.27\ \mathrm{dB}$。

    近讲效应能抵消部分 $+6\ \mathrm{dB/oct}$ 高通滚降，但嘴距改变也会影响低频音色。在强混响房间内，若早期强反射从主瓣方向进入，实测有效指向性指数还可能低于自由场理论值。

3. **MEMS 密封垫圈漏气崩坏心形零陷（量产高频雷区）**：在 $d=1\ \mathrm{cm}$ 紧凑耳机上，$200\ \mathrm{Hz}$ 的真实声程相位差 $\kappa d$ 只有 $2.10^\circ$。一旦装配中某支麦的硅胶密封垫圈出现微米级漏气，漏气声腔等效成一阶高通滤波器，轻易引入 $3^\circ$～$15^\circ$ 寄生相移——比真实声程差还大数倍。以 $\delta\phi=+5^\circ$ 漏气为例，后向 $180^\circ$ 残留幅度不仅彻底填平零陷，还反超名义前向单位响应达 $1.19$ 倍（$+1.52\ \mathrm{dB}$）；同时实际前向幅度被削至 $0.191$，导致**后向比前向响出 $15.90\ \mathrm{dB}$**，原本挡身后噪声的心形麦瞬间倒挂成“只拾身后噪声、削掉嘴边人声”的废阵（完整解析式与手算见 [E05-16](#e05-16)）。因此紧凑 DMA 量产必须做全检气密性与低频相位配对。

4. **单频手算核验与高阶权衡**：取 $d=2\ \mathrm{cm}$、$c=343\ \mathrm{m/s}$、心形 $\alpha=1$（$T\approx 58.31\ \mu\mathrm{s}$），由正前未均衡响应 $H_f=H(\omega,0)=1-e^{-\mathrm j 2\kappa d}=2\mathrm j e^{-\mathrm j\kappa d}\sin(\kappa d)$ 得精确幅度 $|H_f|=2|\sin(\kappa d)|$；在 $500\ \mathrm{Hz}$ 处 $\kappa d\approx 0.1832\ \mathrm{rad}$，算得 $|H_f|\approx 0.3643$，均衡后 $\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}(|H_f|^2/2)\approx -11.78\ \mathrm{dB}$，$1\%$ 增益失配使后向零陷抬至 $-31.23\ \mathrm{dB}$（按名义前向增益归一）；至 $\kappa d=\pi$（约 $8.58\ \mathrm{kHz}$）前向出现梳状相消，决定高频上限。

    级联 $N$ 阶差分（如二阶超心形 $Q_{\max}=9\leftrightarrow 9.54\ \mathrm{dB}$）使低频前向幅度降为 $\mathcal O((\kappa d)^N)$，均衡为 $1$ 后白噪声输出功率按 $(\lambda/d)^{2N}$（$+6N\ \mathrm{dB/oct}$）急剧放大（矩阵与正则化设计见 [Elko, 2004](https://doi.org/10.1007/1-4020-7769-6_2) 与 [Benesty & Chen, Springer, 2013](https://doi.org/10.1007/978-3-642-33753-6)）。因此实用紧凑阵列普遍采用分频策略：极低频退回一阶或 DSB，中频启用高阶差分，高频切回常规波束。

<a name="sec-5-4"></a>

### 5.4 最小方差无失真响应（MVDR 与 MPDR）

DSB 和超指向只看阵列几何，并不知道房间里此刻哪个方向正在吵。**最小方差无失真响应（MVDR / Capon 波束形成器）**直接从噪声片段统计出各通道噪声的功率与相关结构 $\mathbf R_{nn}=\mathbb{E}[\vec n\vec n^H]$，从而算出任意权重下的输出噪声功率：

$$\mathbb{E}\!\left[|\vec w^H\vec n|^2\right]=\mathbb{E}\!\left[(\vec w^H\vec n)(\vec w^H\vec n)^H\right]=\vec w^H\mathbb{E}[\vec n\vec n^H]\vec w=\vec w^H\mathbf R_{nn}\vec w.$$

MVDR 在保证期望目标方向原样通过（$\vec w^H\vec a(\theta_0)=1$）的前提下，自动压低所有实际存在强噪声的方向，把输出噪声功率压到最低：

$$\min_{\vec w}\;\vec w^H\mathbf R_{nn}\vec w,\qquad \text{s.t.}\;\vec w^H\vec a(\theta_0)=1.\tag{5-8}$$

**复向量 Wirtinger 偏导要点**

在实数微积分里，对二次型 $ax^2$ 求极值直接令导数 $2ax=0$；但在复域里，实值输出功率 $J(\vec w)=\vec w^H\mathbf R_{nn}\vec w$ 同时依赖 $\vec w$ 和共轭 $\vec w^*$，不满足复变解析条件，无法直接套用复变求导。

Wirtinger 微积分（详见[第 0 章 §0.4.1](00_math-foundations.md#sec-0-4-1)，几何直观见[第 0 章 §0.4.2 图 120](00_math-foundations.md#sec-0-4-2)）把 $\vec w$ 与 $\vec w^*$ 形式上看作独立变量，令共轭梯度 $\partial L/\partial\vec w^*=\tfrac{1}{2}(\nabla_{\vec w_{\mathrm R}}L+\mathrm j\nabla_{\vec w_{\mathrm I}}L)=\vec 0$，等价于同时令实部与虚部偏导全部归零。

初学者常遇两处困惑，在此一次讲透：

- **为何约束项写成 $2\operatorname{Re}[\lambda(1-\vec w^H\vec a)]=\lambda(1-\vec w^H\vec a)+\lambda^*(1-\vec a^H\vec w)$？** 单项复数 $\lambda(1-\vec w^H\vec a)$ 不是实数；把复约束与它的共轭成对相加，才保证拉格朗日函数 $L(\vec w,\lambda)\in\mathbb R$ 恒为实值，等价于用实乘子同时固定 $\operatorname{Re}(\vec w^H\vec a)=1$ 与 $\operatorname{Im}(\vec w^H\vec a)=0$。
- **为何 $\partial(\vec w^H\mathbf R_{nn}\vec w)/\partial\vec w^*=\mathbf R_{nn}\vec w$ 前面没有系数 $2$？** 对 $\vec w^*$ 求偏导时，另一侧的 $\vec w$ 被当作常数固定不动，因此二次型对 $\vec w^*$ 只是**一次线性项**；从实分量视角看，$\partial(w_{\mathrm R}^2+w_{\mathrm I}^2)/\partial w_{\mathrm R}=2w_{\mathrm R}$ 产生的因子 $2$，恰好被定义式里的 $\tfrac{1}{2}$ 抵消干净。同样地，$\partial(\vec w^H\vec a)/\partial\vec w^*=\vec a$，而仅含 $\vec w$ 的 $\partial(\vec a^H\vec w)/\partial\vec w^*=\vec 0$。

**拉格朗日乘子法推导**：以下假设 $\mathbf R_{nn}$ 为厄米正定矩阵，且 $\vec a\ne\vec 0$，因此 $q=\vec a^H\mathbf R_{nn}^{-1}\vec a>0$。构造实值拉格朗日函数 $L(\vec w,\lambda)$，求共轭梯度置零，再代入约束 $\vec w^H\vec a=1$：

$$\begin{aligned}
L(\vec w,\lambda)
&=\vec w^H\mathbf R_{nn}\vec w+\lambda(1-\vec w^H\vec a)+\lambda^*(1-\vec a^H\vec w),\\
\frac{\partial L}{\partial\vec w^*}
&=\mathbf R_{nn}\vec w-\lambda\vec a=\vec 0
\implies\vec w=\lambda\mathbf R_{nn}^{-1}\vec a,\\
1&=\vec w^H\vec a=\lambda^*(\vec a^H\mathbf R_{nn}^{-1}\vec a)=\lambda^* q
\implies\lambda=\frac{1}{q}.
\end{aligned}$$

若快拍数 $L<M$ 导致估计协方差奇异，不宜直接套用 Moore–Penrose 伪逆（原因见[附录 A E16-05](16_appendix-symbols-math.md#e16-05)）。将实乘子 $\lambda=1/q$ 代回 $\vec w=\lambda\mathbf R_{nn}^{-1}\vec a$，得到 MVDR 闭式权重，最小残留噪声功率恰为 $P_{n,\min}=\vec w_{\mathrm{MVDR}}^H\mathbf R_{nn}\vec w_{\mathrm{MVDR}}=1/q$：

$$\vec w_{\mathrm{MVDR}}=\frac{\mathbf R_{nn}^{-1}\vec a}{\vec a^H\mathbf R_{nn}^{-1}\vec a}.\tag{5-9}$$

**配方法核验全局最小**：任取满足 $\vec w^H\vec a=1$ 的可行权重，记偏差 $\Delta\vec w=\vec w-\vec w_{\mathrm{MVDR}}$，则 $\Delta\vec w^H\vec a=0$。因交叉项 $\Delta\vec w^H\mathbf R_{nn}\vec w_{\mathrm{MVDR}}=\frac{1}{q}\Delta\vec w^H\vec a=0$ 精确消去，展开得

$$\begin{aligned}
\vec w^H\mathbf R_{nn}\vec w
&=(\vec w_{\mathrm{MVDR}}+\Delta\vec w)^H\mathbf R_{nn}(\vec w_{\mathrm{MVDR}}+\Delta\vec w)\\
&=\frac{1}{q}+\Delta\vec w^H\mathbf R_{nn}\Delta\vec w\ge\frac{1}{q}.
\end{aligned}$$

因 $\mathbf R_{nn}\succ\mathbf 0$，仅当 $\Delta\vec w=\vec 0$ 时取等号，说明式(5-9)确为唯一**全局最小值**而非普通驻点。

**反变白化几何证明**：先用日常“汇率换算”建立直觉——若把账单金额（观测 $\vec x$）乘上汇率矩阵 $\mathbf R_{nn}^{-1/2}$ 换算成新币种，对应的商品单价权重（$\vec w$）就必须反向乘上逆变换 $\mathbf R_{nn}^{+1/2}$，总花销 $y=\vec w^H\vec x$ 才保持不变。

具体而言，对厄米正定矩阵 $\mathbf R_{nn}=\mathbf U\mathbf\Lambda\mathbf U^H$（特征值全正），定义其厄米正定平方根 $\mathbf R_{nn}^{1/2}=\mathbf U\mathbf\Lambda^{1/2}\mathbf U^H$ 与逆平方根 $\mathbf R_{nn}^{-1/2}=\mathbf U\mathbf\Lambda^{-1/2}\mathbf U^H$（满足 $\mathbf R_{nn}^{1/2}\mathbf R_{nn}^{1/2}=\mathbf R_{nn}$）。定义白化观测 $\tilde{\vec x}=\mathbf R_{nn}^{-1/2}\vec x$、白化导向 $\tilde{\vec a}=\mathbf R_{nn}^{-1/2}\vec a$，以及随观测**反变**的权重 $\tilde{\vec w}=\mathbf R_{nn}^{+1/2}\vec w$。经白化变换后，噪声协方差精确化为单位阵 $\mathbb E[\tilde{\vec n}\tilde{\vec n}^H]=\mathbf R_{nn}^{-1/2}\mathbf R_{nn}\mathbf R_{nn}^{-1/2}=\mathbf I$，原问题化为在 $\tilde{\vec w}^H\tilde{\vec a}=\vec w^H\vec a=1$ 下极小化 $\|\tilde{\vec w}\|_2^2$；由柯西—施瓦茨不等式 $1=|\tilde{\vec w}^H\tilde{\vec a}|^2\le\|\tilde{\vec w}\|_2^2\|\tilde{\vec a}\|_2^2$，最小范数当且仅当 $\tilde{\vec w}\propto\tilde{\vec a}$ 时取到：

$$\begin{aligned}
y&=\vec w^H\vec x=(\mathbf R_{nn}^{+1/2}\vec w)^H(\mathbf R_{nn}^{-1/2}\vec x)
=\tilde{\vec w}^H\tilde{\vec x},\\
\tilde{\vec w}\propto\tilde{\vec a}
&\iff \mathbf R_{nn}^{+1/2}\vec w\propto\mathbf R_{nn}^{-1/2}\vec a
\iff \vec w\propto\mathbf R_{nn}^{-1}\vec a.
\end{aligned}$$

白化后最优权重沿白化导向 $\tilde{\vec a}$ 做普通匹配滤波，映回原空间恰好得到 $\vec w\propto\mathbf R_{nn}^{-1}\vec a$（几何示意见下方图 96(a)）。

**公式逐项代读（式 5-9）**：

- **分子 $\mathbf R_{nn}^{-1}\vec a\in\mathbb C^{M\times 1}$**：完成“白化有色噪声—沿目标方向匹配—映回原阵元空间”三步合体，量纲为噪声功率的倒数；
- **分母 $q=\vec a^H\mathbf R_{nn}^{-1}\vec a>0$**：同量纲正实标量归一化常数，将波束在目标方向上的复响应严格钉死为无量纲 $1$，其倒数 $1/q$ 即最小残留噪声功率。

空间白噪声 $\mathbf R_{nn}=\sigma_n^2\mathbf I$（$\sigma_n^2>0$）时，式(5-9)化为归一化匹配滤波 $\vec a/\|\vec a\|_2^2$。常规远场导向的各分量模长都为 $1$，故 $\|\vec a\|_2^2=M$，此时即为等权 DSB。球面弥散场中，若 $\mathbf R_{nn}=\phi_d\mathbf\Gamma$、$\phi_d>0$ 且 $\mathbf\Gamma$ 可逆，则得到式(5-6)的超指向波束。多麦阵列在零频处的 $\mathbf\Gamma$ 秩为一，应用逆矩阵公式前需要正则化。

**核心区分：MPDR 与 MVDR 及失配目标自消（Van Trees, *Optimum Array Processing*, 2002）**

当系统难以获取纯净静音段、直接拿含目标语音的**总观测协方差 $\mathbf R_{xx}$** 替换式(5-9)中的 $\mathbf R_{nn}$ 时，所得波束称为**最小功率无失真响应（MPDR）**，即 $\vec w_{\mathrm{MPDR}}=\frac{\mathbf R_{xx}^{-1}\vec a}{\vec a^H\mathbf R_{xx}^{-1}\vec a}$。

在展开公式前，先用大白话看透 MPDR 最危险的失效现象：假设目标说话人实际站在 $+3^\circ$，而系统只把无失真约束钉死在 $0^\circ$（$\vec w^H\vec a(0^\circ)=1$），那么 $0^\circ$ 只是一个没人的空位。此时算法在总观测 $\mathbf R_{xx}$ 上追求最小总输出功率，站在 $+3^\circ$ 的目标说话人嗓门越大，在算法眼里就越像挡路的头号强干扰；波束形成器为了压低总功率，会保住 $0^\circ$ 空位为 $1$，反手在 $+3^\circ$ 的真说话人头上挖出一道深零陷，这就是**目标自消**。下面用代数精确算出这一现象的触发条件。

设目标与噪声零均值不相关，真实目标导向为 $\vec a_{\mathrm{true}}$、功率为 $\phi_s$，则 $\mathbf R_{xx}=\mathbf R_{nn}+\phi_s\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H$。利用 Sherman–Morrison 秩一求逆引理（[第 0 章 §0.3.4](00_math-foundations.md#sec-0-3-4)）先展开 $\mathbf R_{xx}^{-1}$，再记 $q_0=\vec a^H\mathbf R_{nn}^{-1}\vec a$、$q_t=\vec a_{\mathrm{true}}^H\mathbf R_{nn}^{-1}\vec a_{\mathrm{true}}$、$r=\vec a^H\mathbf R_{nn}^{-1}\vec a_{\mathrm{true}}$（因 $\mathbf R_{nn}^{-1}$ 为厄米矩阵，反向内积满足 $\vec a_{\mathrm{true}}^H\mathbf R_{nn}^{-1}\vec a=r^*$），逐行化简分子与分母：

$$\begin{aligned}
\mathbf R_{xx}^{-1}
&=\mathbf R_{nn}^{-1}
-\frac{\phi_s}{1+\phi_s q_t}\\
&\quad\times\mathbf R_{nn}^{-1}\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H\mathbf R_{nn}^{-1},\\
\mathbf R_{xx}^{-1}\vec a
&=\mathbf R_{nn}^{-1}\vec a\\
&\quad-\frac{\phi_s r^*}{1+\phi_s q_t}\,\mathbf R_{nn}^{-1}\vec a_{\mathrm{true}},\\
\vec a^H\mathbf R_{xx}^{-1}\vec a
&=q_0-\frac{\phi_s |r|^2}{1+\phi_s q_t}\\
&=\frac{q_0+\phi_s(q_0 q_t-|r|^2)}{1+\phi_s q_t},\\
\vec a^H\mathbf R_{xx}^{-1}\vec a_{\mathrm{true}}
&=r-\frac{\phi_s r q_t}{1+\phi_s q_t}\\
&=\frac{r}{1+\phi_s q_t},\\
\vec w_{\mathrm{MPDR}}^H\vec a_{\mathrm{true}}&\\
&=\frac{\vec a^H\mathbf R_{xx}^{-1}\vec a_{\mathrm{true}}}{\vec a^H\mathbf R_{xx}^{-1}\vec a}\\
&=\frac{r}{q_0+\phi_s\bigl(q_0 q_t-|r|^2\bigr)}.
\end{aligned}$$

分子分母中的公共因子 $(1+\phi_s q_t)$ 精确约去。令白化向量 $\tilde{\vec a}=\mathbf R_{nn}^{-1/2}\vec a$、$\tilde{\vec a}_{\mathrm{true}}=\mathbf R_{nn}^{-1/2}\vec a_{\mathrm{true}}$，由柯西—施瓦茨不等式，分母差项满足

$$\begin{aligned}
\Delta_{\mathrm{CS}}
&\triangleq q_0 q_t-|r|^2\\
&=\|\tilde{\vec a}\|_2^2\|\tilde{\vec a}_{\mathrm{true}}\|_2^2\\
&\quad-|\tilde{\vec a}^H\tilde{\vec a}_{\mathrm{true}}|^2\ge 0,
\end{aligned}$$

取等号当且仅当 $\vec a_{\mathrm{true}}=c\vec a$：

- **导向精确匹配或仅差公共复尺度（$\Delta_{\mathrm{CS}}=0$）**：$\phi_s$ 项彻底消失，$\mathbf R_{xx}^{-1}\vec a=(1+\phi_s q_t)^{-1}\mathbf R_{nn}^{-1}\vec a$，正标量在分子分母精确约去，故 $\vec w_{\mathrm{MPDR}}=\vec w_{\mathrm{MVDR}}$ 且真实响应恒定为 $c$；
- **非共线形状失配（$\Delta_{\mathrm{CS}}>0$）**：MPDR 把 $\mathbf R_{xx}$ 中偏离约束方向的目标项 $\phi_s\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H$ 视作待压制的干扰。当 $r\ne0$ 时，随着目标功率 $\phi_s$ 增大，真实目标响应的幅值渐近于 $|r|/(\phi_s\Delta_{\mathrm{CS}})$。[E05-08](#e05-08) 复算了这种非共线失配。若 $r=0$，真实目标方向在任意 $\phi_s$ 下都是精确零陷。用 VAD/SPP 或 DNN 掩码估计不含目标的 $\hat{\mathbf R}_{nn}$，可避免目标项进入这一步求解。

**算例检验：仅 $3^\circ$ 指向误差如何在高信噪比下引发 MPDR 自消**

取半波长双麦线阵（$d=\lambda/2$）、白噪声 $\mathbf R_{nn}=\mathbf I_2$，名义指向 $0^\circ$（$\vec a=[1,1]^\top$），真实说话人仅偏离 **$3^\circ$**，对应相位差 $\phi_3=\pi\sin 3^\circ\approx 0.1644\ \mathrm{rad}$ 与导向 $\vec a_{\mathrm{true}}=[1,e^{+\mathrm j\phi_3}]^\top$。代入得 $q_0=q_t=2$，利用半角提取 $r=1+e^{+\mathrm j\phi_3}=2e^{+\mathrm j\phi_3/2}\cos(\phi_3/2)$ 得 $|r|=2\cos(\phi_3/2)\approx 1.9932$，进而 $\Delta_{\mathrm{CS}}=4-4\cos^2(\phi_3/2)=4\sin^2(\phi_3/2)\approx 0.0270$：

- **输入 $\mathrm{SNR}=0\ \mathrm{dB}$（$\phi_s=1$）**：$|\vec w_{\mathrm{MPDR}}^H\vec a_{\mathrm{true}}|=1.9932/(2+0.0270)\approx 0.983$（仅衰减 $0.15\ \mathrm{dB}$，几乎无感）；
- **输入 $\mathrm{SNR}=30\ \mathrm{dB}$（$\phi_s=1000$）**：$|\vec w_{\mathrm{MPDR}}^H\vec a_{\mathrm{true}}|=1.9932/(2+26.97)\approx 0.0688$（**$-23.25\ \mathrm{dB}$**）——仅仅 $3^\circ$ 微小偏角，在安静高信噪比环境下就触发超过 $23\ \mathrm{dB}$ 的剧烈目标自消！

#### 算例 5-2：2 麦 MVDR 数值推导

**输入与口径**：半波长双麦线阵（$d=\lambda/2$），目标 $0^\circ$（$\vec a_0=[1,1]^\top$），干扰 $+30^\circ$（相邻相位差 $\pi\sin 30^\circ=\pi/2$，故 $\vec a_i=[1,e^{+\mathrm j\pi/2}]^\top=[1,+\mathrm{j}]^\top$，功率 $10$），单麦白噪声方差 $1$（$\mathrm{INR}=10\ \mathrm{dB}$）。

1. **构造协方差与求逆**：由 $10\vec a_i\vec a_i^H=10\begin{bmatrix}1&-\mathrm j\\+\mathrm j&1\end{bmatrix}$ 叠加白噪得 $\mathbf R_{nn}=10\vec a_i\vec a_i^H+\mathbf I=\begin{bmatrix}11&-10\mathrm{j}\\+10\mathrm{j}&11\end{bmatrix}$，$\det\mathbf R_{nn}=121-100=21$（特征值 $21,1$，条件数 $21$），$\mathbf R_{nn}^{-1}=\frac{1}{21}\begin{bmatrix}11&+10\mathrm{j}\\-10\mathrm{j}&11\end{bmatrix}$。
2. **求解复权重**：$\mathbf R_{nn}^{-1}\vec a_0=\frac{1}{21}[11+10\mathrm{j},\,11-10\mathrm{j}]^\top$，分母 $q=22/21$（最小残留总噪功率 $1/q=21/22\approx 0.9545$），得

$$\begin{aligned}
\vec w_{\mathrm{MVDR}}
&=\frac{1}{22}\begin{bmatrix}11+10\mathrm{j}\\11-10\mathrm{j}\end{bmatrix}\\
&\approx\begin{bmatrix}0.5000+0.4545\mathrm{j}\\0.5000-0.4545\mathrm{j}\end{bmatrix}.
\end{aligned}$$

3. **把复权重翻译成物理缩放与旋转（防共轭坑）**：输出定义为共轭内积 $y=w_1^*x_1+w_2^*x_2$，真正乘到两支麦克风信号上的是共轭乘子——麦 1 乘 $w_1^*=0.5000-0.4545\mathrm{j}$（幅度缩放 $\sqrt{221}/22\approx 0.6757$ 倍、顺时针旋转 $-42.27^\circ$），麦 2 乘 $w_2^*=0.5000+0.4545\mathrm{j}$（同样缩放 $0.6757$ 倍、逆时针旋转 $+42.27^\circ$）。下表并排展示三个关键方向上两根相量箭头怎样叠加对撞：

| 来波方向与导向矢量 | 麦 1 乘 $w_1^*$ 后相量 | 麦 2 乘 $w_2^*$ 后相量 | 两相量夹角 | 合成复响应与幅度 | 物理画面 |
|---|---|---|---|---|---|
| $0^\circ$ 目标（$[1,\,1]^\top$） | $0.6757\angle -42.27^\circ$ | $0.6757\angle +42.27^\circ$ | $84.55^\circ$ | $1.0000$（$0.00\ \mathrm{dB}$） | 虚部 $\mp 0.4545\mathrm j$ 对消，合成纯实数 $1$ |
| $+30^\circ$ 干扰（$[1,\,+\mathrm j]^\top$） | $0.6757\angle -42.27^\circ$ | 自带 $+90^\circ$ 再转 $+42.27^\circ\to 0.6757\angle +132.27^\circ$ | **$174.55^\circ$** | $\frac{1+\mathrm j}{22}\approx 0.0643$（**$-23.84\ \mathrm{dB}$**） | 两等长箭头近乎反向相冲，深度压制干扰 |
| $-30^\circ$ 侧向（$[1,\,-\mathrm j]^\top$） | $0.6757\angle -42.27^\circ$ | 自带 $-90^\circ$ 再转 $+42.27^\circ\to 0.6757\angle -47.73^\circ$ | **$5.45^\circ$** | $\frac{21-21\mathrm j}{22}\approx 1.350$（**$+2.61\ \mathrm{dB}$**） | 几乎同向叠加，无干扰一侧出现小幅超调 |

4. **为什么 MVDR 在 $+30^\circ$ 故意“少拧 $2.73^\circ$”？**：核验功率账本——输出残余干扰功率 $10\times(\sqrt 2/22)^2\approx 0.0413$，加上输出白噪功率 $\|\vec w\|_2^2=221/242\approx 0.9132$，总噪声恰为 $0.9545=1/q$；此时 $G_{\mathrm{WNG}}=242/221\approx 1.095$，即 $+0.39\ \mathrm{dB}$，比 DSB 让出 $2.62\ \mathrm{dB}$。若强行把旋转角从 $\pm 42.27^\circ$ 多拧 $2.73^\circ$ 到硬零陷 $\pm 45^\circ$，取 $\vec w_{\mathrm{null}}=[0.5+0.5\mathrm j,\,0.5-0.5\mathrm j]^\top$，则 $+30^\circ$ 夹角拉满 $180^\circ$ 使干扰清零，但每路模长涨至 $0.7071$，把白噪声推高到 $0.5+0.5=1.0000$，总输出噪声反从 $0.9545$ 恶化至 $1.0000$。MVDR 精确权衡两笔账后故意少拧 $2.73^\circ$，将真实零点留在 $+32.03^\circ$（漂移规律见 [E05-02](#e05-02)）；此外，$+15^\circ$ 与 $+45^\circ$ 响应分别为 $-5.05\ \mathrm{dB}$ 与 $-8.62\ \mathrm{dB}$。

![图16 波束图对比](../figures/fig16_beampattern.png)

**怎么读图 16**：两幅子图各自在相同的 $8$ 麦均匀线阵上比较两种算法。图以 $0^\circ$ 为归一化基准，低于 $-40\ \mathrm{dB}$ 的响应画在同一个下限。窄屏设备可[打开图 16 原图](../figures/fig16_beampattern.png)核对角度标注和线型。

- **左子图 (a) $d = 0.5\lambda$**：DSB（蓝实线）左右对称，第一旁瓣约为 $-12.8\ \mathrm{dB}$。MVDR（红虚线）在协方差 $\mathbf R_{nn}=\mathbf I+10\vec a_{20^\circ}\vec a_{20^\circ}^H$ 下对 $+20^\circ$ 干扰的响应为 **$-50.7\ \mathrm{dB}$**，左侧无干扰区的部分旁瓣则抬高约 $1$～$3\ \mathrm{dB}$。
- **右子图 (b) $d = 0.2\lambda$**：在相同紧凑物理孔径下，DSB（蓝实线）主瓣显著变宽，而超指向（绿点划线，相对对角加载 $10^{-6}$）把主瓣明显收窄，直观印证了小孔径下“以 WNG 换指向性”的物理收益。

#### 对角加载、WNG 约束与 LOCATA 实录对照

为了在自适应压噪的同时守住稳健性，可在无失真约束 $\vec w^H\vec a=1$ 下附加白噪声增益下限 $G_{\mathrm{WNG}}\ge G_{\mathrm{WNG},\min}$（此处记为 $G_{\mathrm{WNG},\min}$ 以区别于 §5.7 的后置滤波增益地板 $G_{\min}$），等价于权重范数上界 $\|\vec w\|_2^2\le\delta=1/G_{\mathrm{WNG},\min}$。对于一般导向，可行域要求 $\delta\ge 1/\|\vec a\|_2^2$（单位模导向 $\|\vec a\|_2^2=M$ 时即 $\delta\ge 1/M$）。

最常用的工程实现是**对角加载**，即把估计协方差替换为 $\hat{\mathbf R}_{nn}+\varepsilon\mathbf I$。它在物理上等价于告诉求解器：“假想每支麦克风额外叠了一层方差为 $\varepsilon$、彼此互不相关的虚拟电子白噪声。”这样求解器就不敢为了抠出极端深零陷而把权重拉得很大——因为大权重会立刻被这层虚拟白噪声重罚，从而自动在零陷深度与稳健性之间拉住缰绳。

**Cox 对偶等价的四步证明（[Cox, Zeskind & Owen, *IEEE TASSP*, 1987](https://doi.org/10.1109/TASSP.1987.1165054)）**：直观上，不等式约束 $\|\vec w\|_2^2\le\delta$ 像一堵“弹簧限位墙”，非负乘子 $\varepsilon\ge 0$ 就是墙的反推力——未碰墙时墙不受力（$\varepsilon=0$），欲越界时墙便自动施加恰到好处的对角加载阻力 $\varepsilon^\star>0$ 将权重顶回边界。

1. **拉格朗日函数与 KKT 条件**：对不等式 $\|\vec w\|_2^2-\delta\le 0$ 引入非负乘子 $\varepsilon\ge 0$，构造

   $$\begin{aligned}
   \mathcal L(\vec w,\lambda,\varepsilon)
   &=\vec w^H(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)\vec w-\varepsilon\delta\\
   &\quad+\lambda(1-\vec w^H\vec a)+\lambda^*(1-\vec a^H\vec w).
   \end{aligned}$$

   令 $\partial\mathcal L/\partial\vec w^*=\vec 0$ 得

   $$\vec w(\varepsilon)=\frac{(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a}{\vec a^H(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a},$$

   这表明 **WNG 约束的对偶解严格等价于对角加载 MVDR**。

2. **互补松弛分类**：由 KKT 条件 $\varepsilon(\|\vec w(\varepsilon)\|_2^2-\delta)=0$，若未加载解已满足 $\|\vec w(0)\|_2^2\le\delta$，则约束未激活，取 $\varepsilon^\star=0$ 即可；否则必有 $\varepsilon^\star>0$ 且解恰好落在边界 $\|\vec w(\varepsilon^\star)\|_2^2=\delta$。

3. **权重范数关于 $\varepsilon$ 单调递减**：作特征分解 $\hat{\mathbf R}_{nn}=\sum_{m=1}^M\lambda_m\vec u_m\vec u_m^H$（厄米矩阵的特征向量彼此标准正交，满足 $\vec u_i^H\vec u_j=\delta_{ij}$），记投影能量 $\alpha_m=|\vec u_m^H\vec a|^2\ge 0$ 与和式 $S_k(\varepsilon)=\sum_{m=1}^M\alpha_m(\lambda_m+\varepsilon)^{-k}$。把 $(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a=\sum_{m=1}^M\frac{\vec u_m^H\vec a}{\lambda_m+\varepsilon}\vec u_m$ 代入分子分母，由正交向量范数平方等于各分量模平方之和得 $\|(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a\|_2^2=S_2(\varepsilon)$、$\vec a^H(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a=S_1(\varepsilon)$，再由 $S_k'(\varepsilon)=-kS_{k+1}(\varepsilon)$ 对 $\varepsilon$ 求导：

   $$\begin{aligned}
   \|\vec w(\varepsilon)\|_2^2
   &=\|(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a\|_2^2\\
   &\quad\times\bigl(\vec a^H(\hat{\mathbf R}_{nn}+\varepsilon\mathbf I)^{-1}\vec a\bigr)^{-2}\\
   &=\frac{S_2(\varepsilon)}{S_1(\varepsilon)^2},\\
   \frac{\mathrm{d}}{\mathrm{d}\varepsilon}\!\left(\frac{S_2}{S_1^2}\right)&\\
   &=\frac{-2S_3 S_1^2-S_2\cdot 2S_1(-S_2)}{S_1^4}\\
   &=\frac{2(S_2^2-S_1 S_3)}{S_1^3}\le 0.
   \end{aligned}$$

   令 $p_m=\sqrt{\alpha_m}(\lambda_m+\varepsilon)^{-1/2}$、$q_m=\sqrt{\alpha_m}(\lambda_m+\varepsilon)^{-3/2}$，由柯西—施瓦茨不等式 $(\sum p_m q_m)^2\le(\sum p_m^2)(\sum q_m^2)$ 得 $S_2^2\le S_1 S_3$。只要 $\vec a$ 在至少两个不同特征值上投影非零，导数严格为负，范数平方严格单调递减并趋于 $1/\|\vec a\|_2^2$。

4. **可行与边界情形**：当 $\delta<1/\|\vec a\|_2^2$ 时问题不可行；当 $\delta=1/\|\vec a\|_2^2$ 时唯一可行解为 $\vec a/\|\vec a\|_2^2$，一般仅在 $\varepsilon\to\infty$ 极限取到，例如双麦算例 $\|\vec w(\varepsilon)\|_2^2=1/2+50/(11+\varepsilon)^2$ 始终严格大于 $1/2$。对严格内部预算 $\delta>1/\|\vec a\|_2^2$ 且约束激活时，存在唯一有限正根 $\varepsilon^\star>0$（闭式反推见 [E05-04](#e05-04)）。

为保证尺度不变性，本书统一用 $\varepsilon$ 表示绝对加载量，用无量纲系数 $\alpha_{\mathrm{dl}}\ge 0$ 表示相对对角加载（与第 4 章 Capon 谱记号一致，并与 DMA 延迟比 $\alpha$ 区分）：

$$\hat{\mathbf R}_{nn,\mathrm{load}}=\hat{\mathbf R}_{nn}+\alpha_{\mathrm{dl}}\,\frac{\operatorname{tr}(\hat{\mathbf R}_{nn})}{M}\mathbf I.\tag{5-10}$$

![图96：MVDR 几何直觉——噪声白化椭圆与对角加载连续谱](../figures/fig96_mvdr_whitening_loading.png)

**怎么读图 96**：两幅子图把 MVDR 的空间几何与加载权衡连成一条直觉主线：

- **左子图 `(a) 噪声白化与权重偏转`**：在原空间中，有色强干扰对应一个沿干扰主轴被拉长的**噪声空间协方差椭圆**，白化 $\tilde{\vec x}=\mathbf R_{nn}^{-1/2}\vec x$ 将其压回各向同性单位圆；MVDR 权重 $\vec w_{\mathrm{MVDR}}$ 在原空间主动偏离干扰主轴以压低总噪声并保住目标投影，而在白化空间中反变权重 $\tilde{\vec w}=\mathbf R_{nn}^{+1/2}\vec w$ 自动与白化导向 $\tilde{\vec a}=\mathbf R_{nn}^{-1/2}\vec a$ 共线。
- **右子图 `(b) 对角加载连续权衡`**：在 $6$ 麦端射线阵（$d=2.5\ \mathrm{cm}$、$f=1\ \mathrm{kHz}$、球面弥散场）上，将 $\alpha_{\mathrm{dl}}$ 从 $10^{-4}$ 增至 $40$。图左端的 DI 为 $11.86\ \mathrm{dB}$，WNG 为 $-18.30\ \mathrm{dB}$；图右端接近 DSB，WNG 为 $7.77\ \mathrm{dB}$，DI 为 $3.10\ \mathrm{dB}$。绿色区间约为 $0.05$～$0.6$，WNG 在 $0.05$ 时约为 $-0.04\ \mathrm{dB}$、到 $0.051$ 时转正，继续增加加载可提高 WNG，但会损失部分 DI。两项增益都用设计后的权重在**未加载的物理协方差**上评分，WNG 采用独立等方差白噪声，DI 采用弥散噪声。

**真实人声听诊室（G04 双人声 4 麦对照）**：为了让“深零陷压干扰”和“导向失配目标自消”不只停留在曲线上，下面这组 $16\ \mathrm{kHz}$、$3.6\ \mathrm{s}$、共用导出增益的真实人声听诊样本（源自 AISHELL-3 真实中文男女声与 OpenSLR SLR28 / REVERB 2014 真实房间环境噪声）把 $0^\circ$ 目标男声与 $+55^\circ$ 干扰女声等响叠在一起，建议先调低耳机音量按序盲听对照（在线交互调参可同步打开[四麦波束形成实验室](../assets/readme/lab/array-lab.html)，并切换“空间混叠栅瓣警戒”与“超指向高加载”预设观察边界）：

| 试听成员 | 处理算法与条件 | 实测输出 SINR | 实测目标增益 | 听感要点 |
|---|---|---:|---:|---|
| 1. [单麦原始混合](../assets/real_audio_clinic/audio/g04_single_mic.wav) | 原始单麦拾音 | $-0.04\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | 男声与 $+55^\circ$ 女声等响重叠，难以专注听清男声 |
| 2. [4 麦延迟求和 DSB](../assets/real_audio_clinic/audio/g04_dsb.wav) | 4 麦对准 $0^\circ$ 固定相加 | $+0.77\ \mathrm{dB}$ | $0.00\ \mathrm{dB}$ | 主瓣较宽，女声干扰仅略减，清晰残留 |
| 3. [纯噪协方差 $\mathbf R_{nn}$ 精准 MVDR](../assets/real_audio_clinic/audio/g04_mvdr.wav) | 纯噪协方差 $\mathbf R_{nn}$ 精准 MVDR（$+55^\circ$ 深零陷） | **$+26.18\ \mathrm{dB}$** | $0.00\ \mathrm{dB}$ | 女声被强力压净，目标男声干净浮现（净升 $26.22\ \mathrm{dB}$） |
| 4. [总观测协方差 $\mathbf R_{xx}$ 失配 $12^\circ$ MPDR](../assets/real_audio_clinic/audio/g04_mvdr_mismatch_12deg.wav) | 总观测协方差 $\mathbf R_{xx}$ 失配 $12^\circ$ MPDR（加载极小） | $+6.54\ \mathrm{dB}$ | **$-5.92\ \mathrm{dB}$** | 含目标协方差下误把 $0^\circ$ 目标当干扰压制，男声明显凹陷发虚 |

**真实多麦房间录音对照（LOCATA 公开数据集）。** 取 [LOCATA 开发集](https://zenodo.org/records/3630471)任务 2 第 1 条 $15$ 麦 $48\ \mathrm{kHz}$ DICIT 阵列实录，A 为目标，B 为竞争干扰，第 $7$ 麦为参考。用动捕实测的扬声器坐标和阵元位置，按球面波模型计算各路传播时差。

用 B 单讲的 $3.48$～$3.94\ \mathrm{s}$（$41$ 帧）估计 $\hat{\mathbf R}_{nn}$，取 $\alpha_{\mathrm{dl}}=0.1$，在 $250$～$6000\ \mathrm{Hz}$ 应用加载 MVDR。过渡带用升余弦平滑至 DSB，最低 WNG 约 $4.14\ \mathrm{dB}$。表中列出两段独立单讲测试窗内 $300$～$3400\ \mathrm{Hz}$ 的带内功率，以第 $7$ 麦为 $0\ \mathrm{dB}$。

| 单讲评分窗 | 对齐相加相对第 7 路 | MVDR 相对第 7 路 | MVDR 相对对齐相加 |
|---|---:|---:|---:|
| A（目标），$2.65$～$3.10\ \mathrm{s}$ | $-2.42\ \mathrm{dB}$ | $-3.28\ \mathrm{dB}$ | $-0.86\ \mathrm{dB}$ |
| B（干扰），$4.08$～$4.68\ \mathrm{s}$ | $-8.96\ \mathrm{dB}$ | $-16.38\ \mathrm{dB}$ | $-7.42\ \mathrm{dB}$ |

在这两个单讲评分窗内，MVDR 相对 DSB 的带内总功率在 B 窗下降 $7.42\ \mathrm{dB}$，在 A 窗下降 $0.86\ \mathrm{dB}$。由于单讲实录同时包含直达声、房间反射与环境底噪，仅凭总功率尚不足以拆分干净目标损失与去混响降噪贡献，细粒度分量评估需要额外干净参考。可直接按序试听四段共用增益 $48\ \mathrm{kHz}$ LOCATA 15 麦实录：

- [单麦原始第 7 路](../assets/readme/cases/locata/before.wav) ｜ [15 麦延迟求和 DSB](../assets/readme/cases/locata/after.wav) ｜ [15 麦加载 MVDR](../assets/readme/cases/locata/mvdr.wav) ｜ [MVDR + 后置滤波](../assets/readme/cases/locata/focus.wav)（数据说明与电平图见[LOCATA 数据说明](../assets/readme/cases/locata/NOTICE.txt)与[电平对比图](../assets/readme/cases/locata/levels.svg)）。

<a id="locata-estimated-steering"></a>

#### 把实录估出的方向交给波束

用[第 4 章 §4.3](04_doa-estimation.md#sec-4-3)从 $[2.59,2.82)\ \mathrm{s}$ 得到的 $+34^\circ$，按平面波模型计算相对第 7 麦的时差，并换成逐频导向矢量分别送入 DSB 与加载 MVDR。再换用动捕方位 $+33.64^\circ$ 复算一遍，可单独隔离角度估计误差的影响；改用动捕三维位置计算球面波时差，则可观察传播模型差异带来的变化。四组 MVDR 共享同一份 B 单讲协方差、加载量与频带过渡。

评分取 A 单讲的另一段 $[2.86,3.10)\ \mathrm{s}$ 和原 B 单讲窗 $[4.08,4.68)\ \mathrm{s}$。各路按统一增益导出后，用相同 Hann 窗积分 $300$～$3400\ \mathrm{Hz}$ 功率；表中数字均相对同一窗内的原始第 7 麦（单位 dB）。最后一行刻意把估计角减去 $20^\circ$，用于检验显著指偏时的变化。

| 导向取法 | DSB，A 窗 | DSB，B 窗 | MVDR，A 窗 | MVDR，B 窗 |
|---|---:|---:|---:|---:|
| 录音估计方位，平面波 | −5.87 | −6.13 | −5.26 | −15.39 |
| 动捕方位，平面波 | −5.88 | −6.09 | −5.24 | −15.31 |
| 动捕位置，球面波 | −3.55 | −8.96 | −4.87 | −16.38 |
| 估计方位减 $20^\circ$，平面波 | −5.00 | −7.01 | −6.00 | −15.42 |

在同一平面波模型下，两种方位得到的四个功率变化相差均不到 $0.08\ \mathrm{dB}$。DSB 改用实测距离的球面波时差后，A 窗高出约 $2.32\ \mathrm{dB}$、B 窗再低约 $2.83\ \mathrm{dB}$，可见角度准确后距离曲率仍值得核验。刻意指偏 $20^\circ$ 时，MVDR 的 B 窗仅再降 $0.03\ \mathrm{dB}$，A 窗却再跌 $0.74\ \mathrm{dB}$——只盯干扰窗会漏掉目标受损。两窗统计均为含反射与底噪的总功率。

复算可将 [LOCATA 开发集](https://zenodo.org/records/3630471)的 `dev.zip` 中 `dev/task2/recording1/` 解压至保留 `dev/` 的目录，安装 FFmpeg 后从仓库根目录运行[实录复算脚本](../codes/chapters/ch05/examples/locata_estimated_steering.py)：

```bash
.venv/bin/python -m codes.chapters.ch05.examples.locata_estimated_steering \
    /path/to/locata
```

若要观察 A、B 双讲重叠时的处理表现，可对照[第 9 章同场实录](09_source-tracking.md#locata-dicit-front-end)，该节具备 A 的原始播放参考轨，可直接比对波形。

<a name="sec-5-4-1"></a>

#### 5.4.1 稳健波束形成方法 [★★ 进阶选读]

本小节与 §5.4.2 涉及凸二阶锥优化与特征子空间投影，初次阅读可先跳过、直奔 §5.5 多约束 LCMV 与 §5.6 广义旁瓣对消主线，待上手工程抗失配调优时再精读此处工具。

工程失配归结为四类根源：**A 导向矢量失配**、**B 有限快拍协方差误差**、**C 相干干扰/强早反射**、**D 目标泄漏进 $\hat{\mathbf R}_{nn}$ 引发自消**。除固定对角加载外，四条经典加固路线如下：

1. **最差情况范数球优化（SOCP）与稳健 Capon 波束形成（RCB）**：设真实目标导向落在以名义导向 $\vec a_0$ 为球心的欧氏球 $\mathcal U=\{\vec a_0+\vec e:\|\vec e\|_2\le\epsilon_a\}$ 内（不确定半径记为 $\epsilon_a$ 以与对角加载量 $\varepsilon$ 区分），要求球内所有可能方向的最坏幅度响应都不低于 $1$（[Vorobyov, Gershman & Luo, *IEEE TSP*, 2003](https://doi.org/10.1109/TSP.2002.806865)）。该无限条非凸约束经三步等价化为凸二阶锥规划：

    第一步，把名义复响应记为 $z=\vec w^H\vec a_0$。当 $\vec w\ne\vec 0$ 时，允许的响应改变量 $\vec w^H\vec e$ 填满半径 $\epsilon_a\|\vec w\|_2$ 的复圆盘。若 $z\ne 0$，沿 $-z$ 方向移动长度 $\rho=\min(|z|,\epsilon_a\|\vec w\|_2)$ 就到达离原点最近的点；取 $\vec e=-(z/|z|)\rho\,\vec w/\|\vec w\|_2^2$ 即可实现。若 $z=0$（包括 $\vec w=\vec 0$），取 $\vec e=\vec 0$ 已达到最小幅值 $0$。因此最坏响应约束为：

    $$\begin{aligned}
    &\min_{\|\vec e\|_2\le\epsilon_a}|\vec w^H(\vec a_0+\vec e)|\\
    &\qquad=\max\!\bigl(0,\,|\vec w^H\vec a_0|-\epsilon_a\|\vec w\|_2\bigr)\ge 1.
    \end{aligned}$$

    第二步利用**相位旋转不变性**：将 $\vec w$ 整体乘任意单位相位 $e^{\mathrm j\phi}$ 不改变目标 $\vec w^H\hat{\mathbf R}_{nn}\vec w$ 和范数 $\|\vec w\|_2$，因此总可旋转 $\vec w$ 使 $\vec w^H\vec a_0$ 为非负实数，从而把非凸模长 $|\vec w^H\vec a_0|$ 换成线性实部 $\operatorname{Re}(\vec w^H\vec a_0)$，导出标准凸 SOCP（名义响应须垫高至 $>1$，手算见 [E05-13](#e05-13)）：

    $$\min_{\vec w}\;\vec w^H\hat{\mathbf R}_{nn}\vec w,\qquad
    \text{s.t.}\;\operatorname{Re}(\vec w^H\vec a_0)\ge 1+\epsilon_a\|\vec w\|_2.$$

    第三步对照 **RCB 直觉**（[Li, Stoica & Wang, *IEEE TSP*, 2003](https://doi.org/10.1109/TSP.2003.812831)）：RCB 在同一不确定球 $\mathcal U$ 内求解 $\min_{\vec a}\ \vec a^H\hat{\mathbf R}_{nn}^{-1}\vec a\ \text{s.t.}\ \|\vec a-\vec a_0\|_2\le\epsilon_a$，从而找到令 Capon 功率估计 $(\vec a^H\hat{\mathbf R}_{nn}^{-1}\vec a)^{-1}$ 最大的修正导向 $\hat{\vec a}$，其 KKT 解自动导出自适应对角加载，并与最差情况 SOCP 权重仅差正标量（归一化方向图与输出 SINR 相同）。

2. **特征空间投影波束形成（[Chang & Yeh, *IEEE TAP*, 1992](https://doi.org/10.1109/8.202711)）**：对观测协方差作特征分解，取前 $P$ 个最大特征值（对应信号加主导干扰子空间，$P<M$）的标准正交特征向量按列组成矩阵 $\mathbf U_s\in\mathbb C^{M\times P}$（$\mathbf U_s^H\mathbf U_s=\mathbf I_P$），将名义导向正交投影到该主导子空间 $\tilde{\vec a}=\mathbf U_s\mathbf U_s^H\vec a_0$ 再求权重，抑制噪声子空间抖动与小角度自消；风险在于低信噪比下目标特征值可能被误裁入噪声子空间。
3. **空间谱积分协方差重构（[Gu & Leshem, *IEEE TSP*, 2012](https://doi.org/10.1109/TSP.2012.2194289)）**：在全空间计算 Capon 谱 $\hat P(\theta)=[\vec a^H(\theta)\hat{\mathbf R}_{xx}^{-1}\vec a(\theta)]^{-1}$，挖除目标扇区 $\Theta_{\mathrm{tar}}$ 后，仅在补集 $\bar\Theta=\Theta\setminus\Theta_{\mathrm{tar}}$ 上积分重构纯净 $\hat{\mathbf R}_{nn}=\int_{\bar\Theta}\hat P(\theta)\vec a(\theta)\vec a^H(\theta)\,\mathrm{d}\theta$，并配合二次约束二次规划（QCQP）在线校正目标导向；离散网格实现时需对齐角步长 $\Delta\theta$ 缩放与白噪底噪项。
4. **前后向空间平滑（FBSS）**：对均匀线阵上的 C 类相干干扰，按[第 4 章 §4.6.1](04_doa-estimation.md#sec-4-6-1) 式(4-18)切分子阵作前后向平滑恢复满秩（[Pillai & Kwon, 1989](https://doi.org/10.1109/29.17496)），代价是孔径缩减且权重须作用在子阵结构上；在语音增强中，更常优先用 RTF 将有益早期反射并入目标约束向量。

排障对照表如下。每次调参都建议同时验收目标失真、输出 SINR 与 $\mathrm{WNG}_{\mathrm{dB}}$：

| 观测症状 | 主因 | 首选方案 | 备选/联合 |
|---|---|---|---|
| DOA 偏差导致目标明显衰减 | A 导向失配 | 最差情况 SOCP / RCB（按误差分布定 $\epsilon_a$） | 导数约束 LCMV（§5.5）展宽平顶 |
| 换麦克风批次性能波动大 | A 通道失配 | 通道标定 + SOCP / RCB | 提高对角加载 |
| 噪声段混入目标后语音变闷自消 | D 目标泄漏 | 改进 VAD/SPP 与噪声估计 | 特征空间投影 / 谱积分重构 |
| 少快拍矩阵求逆病态 | B 估计误差 | 相对对角加载 + 协方差平滑 | 降阶或减少硬约束 |
| 低频 WNG 深负、底噪发响 | 超指向固有 | WNG 下限约束与分频加载 | 降阶 DMA |

<a name="sec-5-4-2"></a>

#### 5.4.2 宽带频率不变波束形成（FIB）与凸二阶锥综合 [★★ 进阶选读]

固定物理孔径 $D$ 的阵列在处理宽带语音时，正横半功率波束宽度 $\theta_{\mathrm{HPBW}}(f)\approx 0.886\,\lambda/(D\cos\theta_0)\propto c/(fD)$ 随频率升高成反比收窄。虽然正对 $\theta_0$ 的直达目标响应恒为 $1$，落在主瓣边缘或旁瓣区的偏轴声源与混响却会在低频被宽主瓣放过、在高频被窄主瓣压低，等效于经历了一级随角度变化的**低通声染色滤波器**。

为了消除偏轴声染色，需要综合波束宽度随频率稳定的**宽带频率不变波束形成器（Frequency-Invariant Beamforming，FIB）**，主要有两条经典路径：

1. **连续孔径缩放与孔径加权（Ward–Kennedy–Williamson 原理，*JASA* 97(2):1023–1034, 1995）**：要令自由场方向图与频率无关，须保持各频点的有效电孔径乘积 $f\cdot D_{\mathrm{eff}}(f)=f_0 D_0$ 为常数。对沿 $x$ 轴分布的连续线孔径，取参考频率 $f_0$ 下的原型窗函数 $g(u)$（支撑于 $\lvert u\rvert\le D_0/2$）并按频率伸缩空间加权 $w(x,f)$，作变量代换 $u=(f/f_0)x$（满足 $\mathrm{d}u=(f/f_0)\,\mathrm{d}x$），频率因子便从积分中精确消去：

    $$\begin{aligned}
    w(x,f)&=\frac{f}{f_0}\,g\!\left(\frac{f}{f_0}x\right),\\
    B(\theta,f)&=\int w^*(x,f)\,e^{+\mathrm{j}\frac{2\pi f}{c}x\sin\theta}\,\mathrm{d}x\\
    &=\int g^*(u)\,e^{+\mathrm{j}\frac{2\pi f_0}{c}u\sin\theta}\,\mathrm{d}u.
    \end{aligned}$$

    离散到物理麦克风上时，该原理导出两类常见实现：一是**时域 FIR 滤波求和**，在阵元坐标 $x_m$ 处采样 $w(x_m,f)$，使外侧阵元自动呈较低低通截止、在高频退出工作，等效孔径随频率连续收缩；二是按倍频程划分并共享中心阵元的**谐波嵌套子阵**（参见[第 3 章 §3.3.3](03_array-geometry.md#sec-3-3-3)）。

2. **带白噪声增益下限的凸二阶锥规划（SOCP）方向图匹配**：面向任意离散或不规则阵元几何，可在每个离散频点 $f_k$ 与角度网格 $\Theta$ 上，极小化复方向图相对目标原型 $B_{\mathrm{des}}(\theta)$ 的最大误差，同时显式约束无失真响应与白噪声增益下限 $G_{\mathrm{WNG},\min}$：

    $$\begin{aligned}
    \min_{\vec w(f_k)}\;&\max_{\theta\in\Theta}\;\lvert\vec w^H(f_k)\vec a(\theta,f_k)-B_{\mathrm{des}}(\theta)\rvert\\
    \text{s.t.}\;&\vec w^H(f_k)\vec a(\theta_0,f_k)=1,\\
    &\lVert\vec w(f_k)\rVert_2^2\le\frac{1}{G_{\mathrm{WNG},\min}}.
    \end{aligned}$$

    引入一个标量“天花板”变量 $t$（优化中称为上镜图变量，epigraph variable），把“极小化全角域最大误差”等价改写成“压低天花板 $t$，同时要求每个角度误差都不超过 $t$”：逐角点约束 $\lvert\vec w^H(f_k)\vec a(\theta,f_k)-B_{\mathrm{des}}(\theta)\rvert\le t$ 与权重范数上界 $\lVert\vec w(f_k)\rVert_2\le 1/\sqrt{G_{\mathrm{WNG},\min}}$ 均化为标准二阶锥约束，可在多项式时间内求得全局最优解（凸锥优化见[附录 C §18.4.2](18_appendix-advanced-math.md#sec-18-4-2)，与 §5.4.1 共享求解框架）。

需要看清 FIB 的**低频物理孔径边界**：有效电孔径不可能超过阵列的真实物理尺寸 $D$。当低频段电尺寸跌至 $D/\lambda\lesssim 0.5$ 以下时，物理孔径无法自然支撑窄主瓣 $B_{\mathrm{des}}(\theta)$；若强行逼近窄波束，求解器会自动滑向 §5.3 的超指向大数相减并令 WNG 急剧恶化。因此在 $D/\lambda\lesssim 0.5$ 以下，可行 FIB 必须在“放宽低频主瓣宽度”与“让渡 WNG 余量”之间显式折中。

<a name="sec-5-5"></a>

### 5.5 线性约束最小方差（LCMV）：多约束、导数平坦与双耳保真

当需要同时固定多个方向响应（例如目标保真、已知强干扰硬零陷或主瓣平坦度）时，将 $K_c$ 条线性约束按列拼成满列秩矩阵 $\mathbf C=[\vec c_1,\ldots,\vec c_{K_c}]\in\mathbb C^{M\times K_c}$，把共轭期望响应排成 $\vec f\in\mathbb C^{K_c\times 1}$，在 $\mathbf C^H\vec w=\vec f$ 下最小化 $\vec w^H\mathbf R_{nn}\vec w$。

引入向量拉格朗日乘子 $\vec\lambda\in\mathbb C^{K_c\times 1}$，构造实值拉格朗日函数并对 $\vec w^*$ 求 Wirtinger 梯度置零，再左乘 $\mathbf C^H\mathbf R_{nn}^{-1}$ 代入约束 $\mathbf C^H\vec w=\vec f$：

$$\begin{aligned}
L(\vec w,\vec\lambda)
&=\vec w^H\mathbf R_{nn}\vec w+\vec\lambda^H(\vec f-\mathbf C^H\vec w)\\
&\quad+(\vec f-\mathbf C^H\vec w)^H\vec\lambda,\\
\frac{\partial L}{\partial\vec w^*}
&=\mathbf R_{nn}\vec w-\mathbf C\vec\lambda=\vec 0
\implies\vec w=\mathbf R_{nn}^{-1}\mathbf C\vec\lambda,\\
\vec f&=\mathbf C^H\vec w=(\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C)\vec\lambda
\implies\vec\lambda=\mathbf G^{-1}\vec f.
\end{aligned}$$

将 $\vec\lambda$ 代回驻点方程，得到 **LCMV 闭式解**：

$$\begin{aligned}
\mathbf G&=\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C,\\
\vec w_{\mathrm{LCMV}}&=\mathbf R_{nn}^{-1}\mathbf C\mathbf G^{-1}\vec f.
\end{aligned}\tag{5-11}$$

**公式逐项代读（式 5-11）**：$\mathbf C\in\mathbb C^{M\times K_c}$ 的每列对应一条空间约束，$\vec f\in\mathbb C^{K_c\times 1}$ 是对应期望复响应的共轭；$\mathbf G=\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C$ 是白化空间内的约束格拉姆矩阵，$\mathbf G^{-1}$ 协调多约束耦合，再经 $\mathbf R_{nn}^{-1}\mathbf C$ 映回权重。当 $K_c=1,\ \mathbf C=\vec a,\ \vec f=1$ 时精确退化为式(5-9) MVDR。

**共轭约定与自由度账本**：由于实际输出复响应为 $\vec w^H\vec c_k=f_k^*$，指定非实数复响应 $g_k$ 时传入 $\vec f$ 须先取共轭 $f_k=g_k^*$（专项核验见 [E05-01](#e05-01)）。每增加一条独立约束就消耗 $1$ 个复自由度，留给自适应压噪的零空间维数降为 $M-K_c$；当 $K_c=M$ 时 $\vec w=(\mathbf C^H)^{-1}\vec f$ 退化为与 $\mathbf R_{nn}$ 无关的固定滤波器。

例如沿用算例 5-2 双麦阵施加双约束 $\mathbf C=[\vec a_0,\vec a_i]$、$\vec f=[1,0]^\top$，无论 $\mathbf R_{nn}$ 取何正定阵，权重均锁死为 $\vec w_{\mathrm{LCMV}}=[0.5+0.5\mathrm{j},\,0.5-0.5\mathrm{j}]^\top$，在 $+30^\circ$ 打出 $-\infty\ \mathrm{dB}$ 绝对零陷，但 $\mathrm{WNG}_{\mathrm{dB}}$ 降至 $0\ \mathrm{dB}$（低于算例 5-2 MVDR 的 $+0.39\ \mathrm{dB}$）。

**对比 3 麦双约束（留 1 个自由度压噪）**：把阵列增至半波长 $3$ 麦线阵，施加相同的双约束——$0^\circ$ 目标 $\vec a_0=[1,1,1]^\top$ 响应为 $1$、$+30^\circ$ 干扰（三支麦相邻相位步进 $\pi/2$，依次为 $0,\pi/2,\pi$）$\vec a_i=[1,+\mathrm j,-1]^\top$ 响应为 $0$。此时消耗 $K_c=2$ 个自由度后仍剩 $M-K_c=1$ 个复自由度用于自适应压噪：

- 等方差白噪 $\mathbf R_{nn}=\mathbf I_3$ 时，LCMV 解得 $\vec w=[0.375+0.125\mathrm j,\,0.25,\,0.375-0.125\mathrm j]^\top$，输出噪声仅 $0.375$（比双麦硬零陷的 $1.000$ 低 $4.26\ \mathrm{dB}$）；
- 若第 3 支麦自噪飙升为 $\mathbf R_{nn}=\operatorname{diag}(1,1,9)$，沿用固定权重会让输出噪声涨到 $1.625$；而 3 麦 LCMV 动用这最后 $1$ 个自由度得到 $\vec w\approx[0.4583+0.3750\mathrm j,\,0.4167-0.3333\mathrm j,\,0.1250-0.0417\mathrm j]^\top$，把第 3 麦权重模长压至 $|w_3|\approx 0.132$，仍严守目标为 $1$、$+30^\circ$ 为 $0$，却将输出噪声砍半至 **$0.7917$**（直降 $3.12\ \mathrm{dB}$）。

**一阶导数平坦约束与局部复响应权衡（含图 50）**：为抵御小角度 DOA 晃动，工程常把单位响应与**主瓣一阶导数为零约束** $\dot{\vec a}_0^H\vec w=0$ 组合进 $\mathbf C$。从几何上看，尖顶山丘状的主瓣只要说话人偏开几度就会立刻掉增益，而令一阶导数在目标方向归零，相当于把主瓣尖顶削成一段水平的“平顶台地”，说话人小幅转头时增益和相位都几乎不动。

取对称三麦线阵 $[-d,0,d]$（中心麦为相位原点），记空间相位步长 $\phi=2\pi fd\sin\theta/c$，导向矢量 $\vec a(\phi)=[e^{-\mathrm{j}\phi},1,e^{+\mathrm{j}\phi}]^\top$ 在正横 $\phi=0$ 处的一阶导数列为 $\vec a'(0)=[-\mathrm{j},0,+\mathrm{j}]^\top$。

为何相位原点必须选在阵列中心？若把原点放在左端麦 1（$[0,d,2d]$），复方向图会额外乘上随偏角变化的线性相位 $e^{+\mathrm j\phi}$，即使幅频响应左右对称，复一阶导数也恒不为零；只有选在几何中心，对称实权重才产生纯实数方向图，一次压平幅度与相位。设不等噪声 $\mathbf R_{nn}=\operatorname{diag}(1,2,4)$：

- 单约束 MVDR 为避开高噪声第 $3$ 麦给出非对称权重 $\vec w_V=[4,2,1]^\top/7$，输出噪声压至最低 $4/7\approx 0.5714$；将 $\vec w_V$ 代入复响应 $B_V(\phi)=\vec w_V^H\vec a(\phi)=\frac{1}{7}(4e^{-\mathrm j\phi}+2+e^{+\mathrm j\phi})$ 并按欧拉公式展开，得 $B_V(\phi)=(2+5\cos\phi-3\mathrm{j}\sin\phi)/7$，在 $\phi=0$ 处留有非零一阶虚部导数 $B'_V(0)=-3\mathrm{j}/7$，引起随偏角变化的群延迟色散，复响应误差 $|B_V(\phi)-1|^2$ 按 $\mathcal O(\phi^2)$ 增长。
- 附加零导数约束 $\mathbf C=[\vec a(0),\vec a'(0)]$、$\vec f=[1,0]^\top$：取共轭转置时虚部翻号得 $\vec a'(0)^H=[+\mathrm j,0,-\mathrm j]$，因此 $\vec a'(0)^H\vec w=\mathrm j(w_1-w_3)=0$ 迫使 $w_1=w_3$，再由 $2w_1+w_2=1$ 得 $w_2=1-2w_1$。代入噪声功率 $J(w_1)=|w_1|^2+2|1-2w_1|^2+4|w_1|^2=13|w_1|^2-8\operatorname{Re}(w_1)+2$，令 $\partial J/\partial w_1^*=13w_1-4=0$ 解得 $w_1=w_3=4/13$、$w_2=5/13$，即 $\vec w_D=[4,5,4]^\top/13$。代入 $B_D(\phi)=\vec w_D^H\vec a(\phi)=\frac{1}{13}(4e^{-\mathrm j\phi}+5+4e^{+\mathrm j\phi})$ 后虚部精确抵消，复响应变为纯实数 $B_D(\phi)=(5+8\cos\phi)/13$，一阶导数精确归零、复响应平方误差压低至 $\mathcal O(\phi^4)$；代价是输出噪声升至 $10/13\approx 0.7692$（名义 $G_{\mathrm{WNG}}$ 反因权重变匀从 $2.333$ 升至 $2.965$）。

![图50：导数约束的局部复响应与噪声代价](../figures/fig50_derivative_constraints.png)

**怎么读图 50**：左上子图 `(a)` 在复平面追踪随偏角 $\phi$ 变化的复响应（绿星为理想 $(1,0)$）：橙色零导数曲线紧贴实轴平缓左移，蓝色单约束 MVDR 一离开 $(1,0)$ 便因 $-\frac{3}{7}\mathrm{j}\phi$ 向下弯曲，$1\ \mathrm{kHz}$（$\phi=0.1$）与 $3\ \mathrm{kHz}$（$\phi=0.3$）两圆点明显偏离。

右上子图 `(b)` 在对数纵轴上印证：小偏角下零导数误差比单约束低两到三个数量级（$\phi^4$ 对 $\phi^2$）。底部堆叠柱状图对比含噪双音总均方误差（配套音频见 [E05-14](#e05-14)）：零导数约束将紫色目标波形失真压低近 $25$ 倍，却因灰色噪声柱垫高使总期望 MSE 从 $2.8906\times 10^{-4}$ 略升至 $3.1014\times 10^{-4}$，呈现“局部目标音色保真”与“含噪总 MSE”之间的真实权衡。

**[★★ 进阶选读]** **平面阵克罗内克可分离分解**：对于 $M_x\times M_y$ 均匀矩形平面阵，导向矢量按行列分解为克罗内克积 $\vec a(\psi_x,\psi_y)=\vec a_x(\psi_x)\otimes\vec a_y(\psi_y)$（混合乘积律见[附录 C §18.3.3](18_appendix-advanced-math.md#sec-18-3-3)）。

当噪声协方差同样可分离（$\mathbf R_{nn}=\mathbf R_x\otimes\mathbf R_y$）时，利用 $(\mathbf R_x\otimes\mathbf R_y)^{-1}=\mathbf R_x^{-1}\otimes\mathbf R_y^{-1}$ 与混合乘积律，全阵联合 MVDR 精确分解为两个一维 MVDR 之积（即 [E05-17](#e05-17) 式(5-33)）：

$$\begin{aligned}
\mathbf R_{nn}^{-1}\vec a
&=(\mathbf R_x^{-1}\otimes\mathbf R_y^{-1})(\vec a_x\otimes\vec a_y)\\
&=(\mathbf R_x^{-1}\vec a_x)\otimes(\mathbf R_y^{-1}\vec a_y),\\
\vec w_{\mathrm{joint}}
&=\frac{(\mathbf R_x^{-1}\vec a_x)\otimes(\mathbf R_y^{-1}\vec a_y)}{q_x q_y}\\
&=\vec w_x\otimes\vec w_y,
\end{aligned}$$

其中 $q_x=\vec a_x^H\mathbf R_x^{-1}\vec a_x$、$q_y=\vec a_y^H\mathbf R_y^{-1}\vec a_y$，求逆复杂度由 $O((M_x M_y)^3)$ 降至 $O(M_x^3+M_y^3)$。但面对斜向点干扰 $(\psi_{xi},\psi_{yi})$ 时，可分离方向图必为乘积 $B_x(\psi_x)B_y(\psi_y)$，置零只能令 $B_x(\psi_{xi})=0$ 或 $B_y(\psi_{yi})=0$，形成贯穿整列或整行的“十字零陷槽”，连带衰减旁向（手算见 [E05-17](#e05-17)）。

**[★★ 进阶选读]** **双耳波束形成（BMVDR 坍缩与 BLCMV）**：智能眼镜与助听器需输出左右两耳复谱 $Y_{\mathrm{L}}=\vec w_{\mathrm{L}}^H\vec x$、$Y_{\mathrm{R}}=\vec w_{\mathrm{R}}^H\vec x$。人脑靠左右耳之间的时间差与响度差判断声源方位；一旦处理把来自四周的声音全都压成和前方目标相同的双耳比例，整个听觉世界就会塌缩成挤在头顶正中的扁平单声道，这就是**双耳空间线索坍缩**。

若只保住目标在两耳的声像 $\vec w_e^H\vec a=a_e$（$e\in\{\mathrm{L},\mathrm{R}\}$），在共享同一 $\mathbf R_{nn}$ 下，单约束 **BMVDR** 解必然共线于 $\vec w_0=\frac{\mathbf R_{nn}^{-1}\vec a}{\vec a^H\mathbf R_{nn}^{-1}\vec a}$，即 $\vec w_{\mathrm{L}}=a_{\mathrm{L}}^*\vec w_0$、$\vec w_{\mathrm{R}}=a_{\mathrm{R}}^*\vec w_0$。验算共轭缩放：对标量取共轭转置得 $(a_e^*\vec w_0)^H\vec a=(a_e^*)^*(\vec w_0^H\vec a)=a_e\cdot 1=a_e$，正合约束。

由此立刻看出双耳空间线索坍缩的根源：对任意输入分量 $\vec x$，两耳输出的耳间传递函数（ITF）恒等于目标的耳间比值：

$$\begin{aligned}
\mathrm{ITF}_{\mathrm{out}}
&=\frac{Y_{\mathrm{R}}}{Y_{\mathrm{L}}}
=\frac{\vec w_{\mathrm{R}}^H\vec x}{\vec w_{\mathrm{L}}^H\vec x}\\
&=\frac{a_{\mathrm{R}}\,\vec w_0^H\vec x}{a_{\mathrm{L}}\,\vec w_0^H\vec x}
=\frac{a_{\mathrm{R}}}{a_{\mathrm{L}}}.
\end{aligned}$$

记两耳残留背景噪声为 $v_e=\vec w_e^H\vec n$，背景噪声耳间模平方相干度（Magnitude-Squared Coherence）定义为 $\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}\triangleq\frac{|\mathbb E[v_{\mathrm{L}}v_{\mathrm{R}}^*]|^2}{\mathbb E[|v_{\mathrm{L}}|^2]\,\mathbb E[|v_{\mathrm{R}}|^2]}$。代入共线权重后分子与分母精确相等：

$$\begin{aligned}
\mathrm{MSC}_{v_{\mathrm{L}}v_{\mathrm{R}}}
&=|\vec w_{\mathrm{L}}^H\mathbf R_{nn}\vec w_{\mathrm{R}}|^2\\
&\quad\times\bigl[(\vec w_{\mathrm{L}}^H\mathbf R_{nn}\vec w_{\mathrm{L}})(\vec w_{\mathrm{R}}^H\mathbf R_{nn}\vec w_{\mathrm{R}})\bigr]^{-1}\\
&=|a_{\mathrm{L}}a_{\mathrm{R}}^*|^2(\vec w_0^H\mathbf R_{nn}\vec w_0)^2\\
&\quad\times\bigl[|a_{\mathrm{L}}|^2|a_{\mathrm{R}}|^2(\vec w_0^H\mathbf R_{nn}\vec w_0)^2\bigr]^{-1}\\
&\equiv 1,
\end{aligned}$$

全部干扰与残留环境声都被拉进目标同一方位。

设强干扰的导向矢量（或 RTF）为 $\vec b\in\mathbb C^{M\times 1}$，其在左右参考耳的分量分别为 $b_{\mathrm{L}},b_{\mathrm{R}}$。为在压低干扰的同时保留干扰方位感，**双耳 LCMV（BLCMV，[Hadad, Doclo & Gannot, *IEEE/ACM TASLP*, 2016](https://sharongannot.group/wp-content/uploads/2021/04/2016030110.pdf)）**给定缩放因子 $\eta\in(0,1)$ 附加第二条线性约束：

$$\vec w_e^H\vec a=a_e,\qquad \vec w_e^H\vec b=\eta b_e\qquad (e\in\{\mathrm{L},\mathrm{R}\}).\tag{5-12}$$

以 $\mathbf C=[\vec a,\vec b]$ 求解本章的 $\mathbf C^H\vec w_e=\vec f_e$ 时，右端写作 $\vec f_e=[a_e^*,\eta b_e^*]^\top$。式(5-12)从输出一侧写约束，求解式从约束矩阵一侧写，两者互为共轭。例如 $b_{\mathrm L}=1$、$b_{\mathrm R}=-\mathrm{j}$ 时，两耳干扰输出为 $\eta$ 与 $-\mathrm{j}\eta$，右/左复比仍是 $-\mathrm{j}$。

当 $\eta>0$ 且 $b_{\mathrm{L}},b_{\mathrm{R}}\ne 0$ 时，干扰衰减 $20\log_{10}(1/\eta)\ \mathrm{dB}$ 的同时精确保留双耳右/左复比 $b_{\mathrm{R}}/b_{\mathrm{L}}$（手算与试听见 [E05-18](#e05-18)～[E05-20](#e05-20)；穿戴阵双耳信号匹配 BSM 见[第 14 章 §14.5～§14.7](14_spatial-wearable-arrays.md#sec-14-5)）。若改用均方误差准则，**双耳多通道维纳滤波（BMWF）**与部分噪声估计扩展（MWF-N）也在目标项中混入部分参考耳噪声，连续权衡降噪与空间线索保真（详见 [Doclo 等, 2007](https://hal.science/hal-00499178v1/document) 与 [Cornelis 等, 2010](https://doi.org/10.1109/TASL.2009.2028374)）。

<a name="sec-5-5-1"></a>

#### 5.5.1 多通道维纳滤波与秩一目标模型

当强噪声频点允许轻微语音衰减以换取更大总误差下降时，**语音失真加权多通道维纳滤波（SDW-MWF，[Doclo 等, *Speech Communication*, 2007](https://hal.science/hal-00499178v1/document)）**无需显式导向矢量，直接用参考麦选择向量 $\vec e_r\in\mathbb R^{M\times 1}$（第 $r$ 个分量为 $1$、其余全为 $0$）提取第 $r$ 支麦的干净目标声像 $s_{\mathrm{ref}}=\vec e_r^H\vec s$ 作为逼近目标。

将总输出拆为目标与噪声两项 $\vec w^H\vec x=\vec w^H\vec s+\vec w^H\vec n$，目标波形失真为 $\vec w^H\vec s-\vec e_r^H\vec s=(\vec w-\vec e_r)^H\vec s$，取数学期望展开得目标失真功率 $J_s$ 与输出噪声功率 $J_n$：

$$\begin{aligned}
J_s&=\mathbb E\!\left[\bigl|(\vec w-\vec e_r)^H\vec s\bigr|^2\right]\\
&=(\vec w-\vec e_r)^H\mathbf R_{ss}(\vec w-\vec e_r),\\
J_n&=\mathbb E\!\left[|\vec w^H\vec n|^2\right]
=\vec w^H\mathbf R_{nn}\vec w.
\end{aligned}$$

最小化标准加权代价 $J(\vec w)=J_s+\mu J_n$，其中 $\mu>0$。对 $\vec w^*$ 取 Wirtinger 梯度置零，得到 $\mathbf R_{ss}(\vec w-\vec e_r)+\mu\mathbf R_{nn}\vec w=\vec 0$。当 $\mathbf R_{ss}+\mu\mathbf R_{nn}$ 可逆时，得到唯一闭式解

$$\begin{aligned}
J(\vec w)&=J_s+\mu J_n,\\
\vec w_{\mathrm{SDW}}&=(\mathbf R_{ss}+\mu\mathbf R_{nn})^{-1}\mathbf R_{ss}\vec e_r.
\end{aligned}\tag{5-13}$$

当 $\mu=1$ 且 $\mathbb{E}[\vec s\vec n^H]=\mathbf 0$ 时，式(5-13)退化为标准 MMSE MWF。$\mu>1$ 偏重降噪，$\mu<1$ 偏重保真。若 $\mathbf R_{nn}\succ\mathbf 0$，则 $\mu\to\infty$ 时 $\vec w_{\mathrm{SDW}}\to\vec 0$。若 $\mathbf R_{nn}$ 奇异，即使式(5-13)中的总矩阵可逆，目标在噪声零空间中的分量仍可能保留，见[附录 A E16-08](16_appendix-symbols-math.md#e16-08)。

若目标满足**秩一模型** $\mathbf R_{ss}=\phi_s\vec a\vec a^H$，且参考麦归一 $a_r=1$，则 $\mathbf R_{ss}\vec e_r=\phi_s\vec a$。下面的 MVDR 分解进一步要求 $\mathbf R_{nn}\succ\mathbf 0$。

此时对 $(\mu\mathbf R_{nn}+\phi_s\vec a\vec a^H)^{-1}$ 应用 Sherman–Morrison 引理（[第 0 章 §0.3.4](00_math-foundations.md#sec-0-3-4)），可将式(5-13)分解为 MVDR 波束串联单通道标量维纳后滤（[Grimm 等, 2016](https://doi.org/10.1186/s13634-016-0375-6)）：

$$\begin{aligned}
&(\mu\mathbf R_{nn}+\phi_s\vec a\vec a^H)^{-1}\phi_s\vec a\\
&\quad=\Biggl(\frac{1}{\mu}\mathbf R_{nn}^{-1}\\
&\qquad-\frac{\frac{\phi_s}{\mu^2}\mathbf R_{nn}^{-1}\vec a\vec a^H\mathbf R_{nn}^{-1}}{1+\frac{\phi_s}{\mu}q}\Biggr)\phi_s\vec a\\
&\quad=\left(\frac{\phi_s}{\mu}-\frac{\frac{\phi_s^2}{\mu^2}q}{1+\frac{\phi_s}{\mu}q}\right)\mathbf R_{nn}^{-1}\vec a\\
&\quad=\frac{\phi_s}{\mu}\!\left(1-\frac{\phi_s q}{\mu+\phi_s q}\right)\mathbf R_{nn}^{-1}\vec a\\
&\quad=\frac{\phi_s}{\mu+\phi_s q}\mathbf R_{nn}^{-1}\vec a\\
&\quad=\frac{\phi_s q}{\mu+\phi_s q}\cdot\frac{\mathbf R_{nn}^{-1}\vec a}{q},
\end{aligned}$$

即

$$\begin{aligned}
q&=\vec a^H\mathbf R_{nn}^{-1}\vec a,\qquad
G_\mu=\frac{\phi_s q}{\mu+\phi_s q},\\
\vec w_{\mathrm{SDW}}&=G_\mu\vec w_{\mathrm{MVDR}}.
\end{aligned}\tag{5-14}$$

其中，由于 MVDR 保持目标输出功率为 $\phi_s|\vec w_{\mathrm{MVDR}}^H\vec a|^2=\phi_s$、同时将残留噪声功率压到 $1/q$，两者相除恰得 MVDR 输出端先验信噪比 $\xi_{\mathrm{out}}=\phi_s/(1/q)=\phi_s q$；令 $\mu\to 0^+$ 得 $G_\mu\to 1$ 平滑收敛回无失真 MVDR。如果强混响使目标协方差的秩大于一，式(5-14)的标量分解和秩一迹化简便失去了秩一前提，应使用式(5-13)的一般形式（见 [E05-11](#e05-11)）。

![图146：SDW-MWF 分解为 MVDR 级联单通道维纳后滤及失真权重 μ 权衡](../figures/fig146_sdw_mwf_decomposition.png)

**怎么读图 146 与 $\mu=0.1/1/10$ 数值对照**：左子图 `(a)` 沿用式(5-1)输入 $\vec x(k,\ell)$ 与式(5-14)标量增益 $G_\mu$，把秩一目标下的 SDW-MWF 拆成“级 1 无失真 MVDR 空域波束”串联“级 2 单通道维纳后置 $G_\mu=\xi_{\mathrm{out}}/(\mu+\xi_{\mathrm{out}})$”。

右子图 `(b)` 在横轴语音失真指数（以百分比 `%` 显示，即 $100\times|1-G_\mu|^2\%$）与纵轴总噪声抑制量之间绘出帕累托权衡曲线，标出 $\mu=0,0.1,1,10$ 四个工作点。下表在 $\xi_{\mathrm{out}}=1$（$0\ \mathrm{dB}$）与 $\xi_{\mathrm{out}}=4$（$+6.02\ \mathrm{dB}$）两处定量对照三档 $\mu$：

| 失真权重 $\mu$ | $\xi_{\mathrm{out}}=1$（$0\ \mathrm{dB}$）处增益 $G_\mu$ | $\xi_{\mathrm{out}}=4$（$+6\ \mathrm{dB}$）处增益 $G_\mu$ | 目标衰减 / 残噪压制风格 |
|---:|---:|---:|---|
| $0.1$ | $0.9091$（$-0.83\ \mathrm{dB}$） | $0.9756$（$-0.21\ \mathrm{dB}$） | 偏向保真，紧贴无失真 MVDR，仅微调低信噪比频点 |
| $1.0$ | $0.5000$（$-6.02\ \mathrm{dB}$） | $0.8000$（$-1.94\ \mathrm{dB}$） | 标准 MMSE MWF，在目标失真与残余噪声之间居中折中 |
| $10.0$ | $0.0909$（$-20.83\ \mathrm{dB}$） | $0.2857$（$-10.88\ \mathrm{dB}$） | 强力压噪，低信噪比频点大幅衰减，人声易显发干或发闷 |

<a name="sec-5-5-2"></a>

#### 5.5.2 Frost 波束形成器：时域约束更新 [★★ 进阶选读]

若硬件不允许长窗 STFT 帧延迟，**Frost 算法（[Frost, *Proc. IEEE*, 1972](https://doi.org/10.1109/PROC.1972.8817)）**直接在时域对每路 $J$ 抽头 FIR 滤波器在线求解 LCMV。原始 Frost 针对实数时域信号，此处统一用复共轭记法以兼顾复基带/子带推广：将 $M$ 通道 $J$ 抽头按时刻分块排成 $\vec w[l],\vec x[l]\in\mathbb C^{MJ}$，输出 $y[l]=\vec w^H[l]\vec x[l]$。

前端先对各通道做粗延迟与宽带分数延迟预对齐（Farrow 或加窗 $\operatorname{sinc}$ FIR）使期望目标同相到达。由于预对齐后目标波形在每支麦克风上同一时刻都等于相同的 $s[l-j]$，第 $j$ 组抽头 $M$ 路加权相加恰为 $\bigl(\sum_{m=1}^M w_{m,j}^*\bigr)s[l-j]=f_j^* s[l-j]$——只要把第 $j$ 组抽头系数和锁死为 $f_j$，整个阵列对目标就等效成一个冲激响应固定的单通道 FIR 滤波器，各通道内部权重可自由调整压噪而不改变目标频响。对应的 $MJ\times J$ 块对角约束矩阵为

$$\begin{aligned}
\mathbf C&=\operatorname{blockdiag}(\vec 1_M,\ldots,\vec 1_M)
=\mathbf I_J\otimes\vec 1_M\in\mathbb R^{MJ\times J},\\
\mathbf C^H\vec w&=\vec f.
\end{aligned}$$

定义最小范数静态特解 $\vec w_q=\mathbf C(\mathbf C^H\mathbf C)^{-1}\vec f$ 与约束零空间正交投影阵 $\mathbf P=\mathbf I_{MJ}-\mathbf C(\mathbf C^H\mathbf C)^{-1}\mathbf C^H$，它们满足 $\mathbf P^H=\mathbf P$、$\mathbf P^2=\mathbf P$、$\mathbf C^H\mathbf P=\mathbf 0$ 与 $\mathbf C^H\vec w_q=\vec f$。

Frost 每步先走无约束梯度、再完整重投影以防有限字长舍入漂移。为区别于 §5.5.1 的失真权重 $\mu$，自适应步长记为 $\mu_{\mathrm{step}}>0$：

$$\begin{aligned}
\vec v[l]&=\vec w[l]-\mu_{\mathrm{step}}\vec x[l]y^*[l],\\
\vec w[l+1]&=\mathbf P\vec v[l]+\vec w_q.
\end{aligned}\tag{5-15}$$

**均值收敛步长上界**：记 LCMV 最优解为 $\vec w_{\mathrm{opt}}$，其满足可行分解 $\mathbf P\vec w_{\mathrm{opt}}+\vec w_q=\vec w_{\mathrm{opt}}$ 与最优化条件 $\mathbf P\mathbf R_{xx}\vec w_{\mathrm{opt}}=\mathbf P\mathbf C\vec\lambda=\vec 0$。

定义均值权重误差 $\vec v_e[l]=\mathbb{E}[\vec w[l]]-\vec w_{\mathrm{opt}}$（落在零空间内，满足 $\mathbf P\vec v_e[l]=\vec v_e[l]$）。在标准独立假设下对式(5-15)取期望并代入 $\mathbb{E}[\vec w[l]]=\vec w_{\mathrm{opt}}+\vec v_e[l]$，消去 $\mathbf P\mathbf R_{xx}\vec w_{\mathrm{opt}}=\vec 0$ 得：

$$\begin{aligned}
\vec v_e[l+1]&=\mathbf P(\mathbf I-\mu_{\mathrm{step}}\mathbf R_{xx})\vec v_e[l]\\
&=(\mathbf P-\mu_{\mathrm{step}}\mathbf P\mathbf R_{xx}\mathbf P)\vec v_e[l],\\
0&<\mu_{\mathrm{step}}<\frac{2}{\lambda_{\max}(\mathbf P\mathbf R_{xx}\mathbf P)}.
\end{aligned}$$

在 $\mathbf R_{xx}\succ\mathbf 0$ 的前提下，约束零空间内的全部特征模态均满足 $\lambda_k(\mathbf P\mathbf R_{xx}\mathbf P)>0$，并按 $(1-\mu_{\mathrm{step}}\lambda_k)^l$ 衰减；因此保证全部零空间模态均值收敛（$|1-\mu_{\mathrm{step}}\lambda_k|<1$）的充要条件正是上式给出的步长上界。

单步实/复约束手算核验见 [E05-06](#e05-06)。下表对照 Frost 投影与下一节广义旁瓣对消器（GSC）：

| 维度 | Frost（1972） | GSC |
|---|---|---|
| 工作域与约束实现 | 时域 FIR（或复子带），每步用 $\mathbf P$ 投影回可行超平面 | 频域或时域皆可，用固定上支路 + 阻塞矩阵降维为无约束 |
| 自适应算法 | 投影 LMS（步长受限于 $2/\lambda_{\max}(\mathbf P\mathbf R_{xx}\mathbf P)$） | 下支路可任意复用 NLMS、APA、RLS |
| 失配风险 | 目标偏离预对齐后泄漏进 LMS | 目标泄漏进阻塞下支路触发目标自消 |
| 延迟构成 | 无 STFT 帧等待，但含预对齐、FIR 群延迟与硬件缓冲 | 频域版另含 STFT 窗与帧移延迟 |

<a name="sec-5-6"></a>

### 5.6 广义旁瓣对消器（GSC）：约束下的自适应对消

**广义旁瓣对消器（Generalized Sidelobe Canceller，GSC）**由 [Griffiths & Jim（*IEEE TAP*, 1982）](https://doi.org/10.1109/TAP.1982.1142739)提出，把 Frost 的正交分解显式拆为上下两条并行支路。可以把 GSC 想象成一副“空间版主动降噪耳机”：上支路充当主麦通道，把目标人声连同漏进来的旁瓣干扰一并拾入；下支路类似耳罩外侧采集环境声的参考麦，经阻塞矩阵先把目标人声挡在门外，只留下一份纯净干扰样本，再由自适应滤波器调成与上支路完全匹配的干扰副本后精准相减，留下干净语音。

![图17 GSC 结构](../figures/fig17_gsc.png)

**怎么读图 17**：黑色实线为第 $\ell$ 帧的实时音频通路。输入 $\vec x[\ell]$ 上路经固定主支路 $\vec w_q^H$（$\vec w_q^H\vec a=1$）输出含旁瓣干扰的目标参考 $d[\ell]$（含目标与干扰 $s+i$）；下路经阻塞矩阵 $\mathbf B^H$（$\mathbf B^H\vec a=\vec 0$）挡掉目标、生成 $(M-K_c)$ 维纯干扰参考 $\vec u[\ell]$（纯 $i$），再经自适应权重 $\vec h^H[\ell]$ 合成对消量 $z[\ell]$，在相减节点输出先验残差 $e[\ell]=d[\ell]-z[\ell]\approx s$。

左上橙虚线表示几何先验配置流，底部紫虚线则表示“先输出 $e[\ell]$、后更新 $\vec h[\ell+1]$”的因果反馈流。

**结构无失真代数恒等式与三种阻塞矩阵构造**：对满列秩 $\mathbf C\in\mathbb C^{M\times K_c}$、满足 $\mathbf C^H\vec w_q=\vec f$ 与 $\mathbf C^H\mathbf B=\mathbf 0$（$\mathbf B\in\mathbb C^{M\times(M-K_c)}$ 满列秩）的 GSC，总等效权重对**任意有限** $\vec h$ 恒满足约束：

$$\begin{aligned}
d&=\vec w_q^H\vec x,\qquad \vec u=\mathbf B^H\vec x,\\
e&=d-\vec h^H\vec u=(\vec w_q-\mathbf B\vec h)^H\vec x,\\
\vec w&=\vec w_q-\mathbf B\vec h,\\
\mathbf C^H\vec w&=\mathbf C^H\vec w_q-(\mathbf C^H\mathbf B)\vec h=\vec f.
\end{aligned}\tag{5-16}$$

工程构造 $\mathbf B$ 常用三类方案：① **预对齐相邻差分矩阵 $\mathbf B_{\mathrm{diff}}$**，为双对角 $\pm 1$ 实矩阵、零复数乘法，但列非正交会略增下支路条件数；② **完整酉 QR 分解后 $M-K_c$ 列**（$\mathbf B=\mathbf Q_2$），适用任意多约束且满足 $\mathbf B^H\mathbf B=\mathbf I$，可加速收敛；③ **自适应阻塞矩阵（ABM）**，在目标主导高 SPP 时段慢速追踪房间真实 RTF 扣净早期反射，在干扰时段冻结 ABM 并放开 $\vec h$ 更新。

#### 算例 5-3：GSC 怎样减掉一份干扰副本

**输入与口径**：半波长双麦线阵，目标 $0^\circ$（$\vec a_0=[1,1]^\top$），干扰 $60^\circ$ 对应相位差 $\psi_{60}=\frac{\sqrt 3}{2}\pi\approx 2.7207\ \mathrm{rad}$ 与导向矢量 $\vec a_{60}\approx[1,-0.9127+0.4086\mathrm{j}]^\top$。取 $\vec w_q=[0.5,0.5]^\top$、$\mathbf B=[1,-1]^\top$，下支路退化为单标量复系数 $h$。

1. **上支路干扰泄漏**：$g_u=\vec w_q^H\vec a_{60}\approx 0.0436+0.2043\mathrm{j}$（$|g_u|\approx 0.2089\leftrightarrow -13.60\ \mathrm{dB}$）。
2. **下支路目标阻塞与干扰提取**：$\mathbf B^H\vec a_0=0$，而 $g_\ell=\mathbf B^H\vec a_{60}\approx 1.9127-0.4086\mathrm{j}$（$|g_\ell|\approx 1.9559$，提供纯净高信干比干扰参考）。
3. **单帧账本（$s=1,i=1$）**：$\vec x\approx[2.0000,\,0.0873+0.4086\mathrm{j}]^\top$，得 $d\approx 1.0436+0.2043\mathrm{j}$、$u\approx 1.9127-0.4086\mathrm{j}$。
4. **总体最小均方最优解**：在完美阻塞前提（$\mathbf B^H\vec a_0=0$）下，下支路仅含干扰 $u=g_\ell i$，而上支路为 $d=s+g_u i$；当目标与干扰零均值不相关（$\mathbb{E}[is^*]=0$）时，互相关 $\mathbb E[ud^*]=g_\ell g_u^*\mathbb E[|i|^2]$、自相关 $\mathbb E[|u|^2]=|g_\ell|^2\mathbb E[|i|^2]$。维纳正规方程相除得 $h_{\mathrm{opt}}=g_\ell g_u^*/|g_\ell|^2=g_u^*/g_\ell^*$，两边取共轭即得 $h_{\mathrm{opt}}^*=g_u/g_\ell$：

$$\begin{aligned}
h_{\mathrm{opt}}&=\frac{\mathbb{E}[ud^*]}{\mathbb{E}[|u|^2]}=\frac{g_u^*}{g_\ell^*},\\
h_{\mathrm{opt}}^*&=\frac{g_u}{g_\ell}\approx +0.1068\mathrm{j}\\
&\implies h_{\mathrm{opt}}\approx -0.1068\mathrm{j}.
\end{aligned}\tag{5-17}$$

验证对消：$h_{\mathrm{opt}}^*u\approx 0.0436+0.2043\mathrm{j}\implies e=d-h_{\mathrm{opt}}^*u=1.0000=s$。注意不应拿单帧强算 $h^*=d/u$，因为单帧清零会把目标一并抹杀（见 [E05-05](#e05-05)）。

5. **在线复数 NLMS 逼近**：第 $l$ 帧先算先验残差 $e_l=d_l-h_l^*u_l$，再做无约束步进（步长 $0<\mu_{\mathrm{step}}<2$）：

$$\Delta h_l=\mu_{\mathrm{step}}\frac{u_l e_l^*}{|u_l|^2+\varepsilon},\qquad h_{l+1}=h_l+\Delta h_l.\tag{5-18}$$

核对共轭位置：展开 $|e_l|^2=(d_l-h_l^*u_l)(d_l^*-h_l u_l^*)$，按 Wirtinger 法则（[第 0 章 §0.4.1](00_math-foundations.md#sec-0-4-1)）有 $\partial|e_l|^2/\partial h_l^*=-u_l e_l^*$，故最速下降负共轭梯度增量正是 $+u_l e_l^*$。

6. **定量诊断目标泄漏**：若说话人偏到 $\theta=2^\circ$，下支路漏入 $\mathbf B^H\vec a(2^\circ)=1-e^{+\mathrm{j}\pi\sin 2^\circ}\approx 0.0060-0.1094\mathrm{j}$（功率比约 $1.2\%$）。若目标发声段未冻结更新，NLMS 会把 $|h|$ 拉高到约 $9.1$，将主语音抵消成静音（试听对比见 [E05-10](#e05-10)）。实用 GSC 通常配置三道保护：① 按高 SPP 冻结或缩步长；② 权重范数限幅（leaky NLMS 或球面投影）；③ 引入 ABM。

**GSC 与 LCMV / MVDR 的前向等价证明**（[Breed & Strauss, *IEEE SPL*, 2002](https://doi.org/10.1109/LSP.2002.800506)）：分三步看清 GSC 为何能把带约束优化无损转化为无约束维纳滤波，并与式(5-11)逐元素相等。

**第一步：仿射子空间满射性与无约束维纳方程**。任取满足 $\mathbf C^H\vec w=\vec f$ 的可行权重，差向量 $\vec w_q-\vec w$ 满足 $\mathbf C^H(\vec w_q-\vec w)=\vec 0$，落在 $(M-K_c)$ 维零空间 $\mathcal N(\mathbf C^H)$ 内。只要列满秩阻塞阵 $\mathbf B$ 满足 $\mathbf C^H\mathbf B=\mathbf 0$，其列张满整个零空间，必存在唯一无约束 $\vec h\in\mathbb C^{M-K_c}$ 使 $\vec w=\vec w_q-\mathbf B\vec h$。

记 $\mathbf R_{uu}=\mathbf B^H\mathbf R_{nn}\mathbf B$ 与 $\vec r_{ud}=\mathbf B^H\mathbf R_{nn}\vec w_q$，对下支路残差功率求无约束 Wirtinger 梯度置零：

$$\begin{aligned}
\mathbf C^H(\vec w_q-\vec w)&=\vec 0
\iff \exists!\,\vec h\in\mathbb C^{M-K_c}:\;\vec w=\vec w_q-\mathbf B\vec h,\\
J(\vec h)&=\mathbb E[|d-\vec h^H\vec u|^2]\\
&=\mathbb E[|d|^2]-\vec h^H\vec r_{ud}-\vec r_{ud}^H\vec h+\vec h^H\mathbf R_{uu}\vec h,\\
\frac{\partial J}{\partial\vec h^*}&=\mathbf R_{uu}\vec h-\vec r_{ud}=\vec 0
\implies\vec h_{\mathrm{opt}}=\mathbf R_{uu}^{-1}\vec r_{ud}.
\end{aligned}$$

**第二步：前向核验两条投影恒等式**。在 $\mathbf R_{nn}\succ\mathbf 0$ 下，将 $\vec h_{\mathrm{opt}}=\mathbf R_{uu}^{-1}\vec r_{ud}$ 代回 $\vec w_{\mathrm{GSC}}=\vec w_q-\mathbf B\vec h_{\mathrm{opt}}$，并与式(5-11) $\vec w_{\mathrm{LCMV}}=\mathbf R_{nn}^{-1}\mathbf C\mathbf G^{-1}\vec f$ 分别左乘 $\mathbf C^H$ 和 $\mathbf B^H\mathbf R_{nn}$：

$$\begin{aligned}
\mathbf C^H\vec w_{\mathrm{GSC}}
&=\mathbf C^H\vec w_q-(\mathbf C^H\mathbf B)\vec h_{\mathrm{opt}}\\
&=\vec f=\mathbf C^H\vec w_{\mathrm{LCMV}},\\
\mathbf B^H\mathbf R_{nn}\vec w_{\mathrm{GSC}}
&=\vec r_{ud}-\mathbf R_{uu}\mathbf R_{uu}^{-1}\vec r_{ud}=\vec 0,\\
\mathbf B^H\mathbf R_{nn}\vec w_{\mathrm{LCMV}}
&=(\mathbf B^H\mathbf C)\mathbf G^{-1}\vec f=\vec 0.
\end{aligned}$$

**第三步：满秩消去与 MVDR 特例**。两条恒等式合写为 $[\mathbf C,\,\mathbf R_{nn}\mathbf B]^H(\vec w_{\mathrm{GSC}}-\vec w_{\mathrm{LCMV}})=\vec 0$。若 $\mathbf C\vec\alpha+\mathbf R_{nn}\mathbf B\vec\beta=\vec 0$，左乘 $\mathbf B^H$ 并用 $\mathbf B^H\mathbf C=\mathbf 0$ 得 $(\mathbf B^H\mathbf R_{nn}\mathbf B)\vec\beta=\vec 0$。

因 $\mathbf B^H\mathbf R_{nn}\mathbf B\succ\mathbf 0$ 必有 $\vec\beta=\vec 0$，进而由 $\mathbf C$ 列满秩得 $\vec\alpha=\vec 0$，说明方阵 $[\mathbf C,\,\mathbf R_{nn}\mathbf B]$ 可逆，证得 $\vec w_{\mathrm{GSC}}=\vec w_{\mathrm{LCMV}}$。特别地，单条目标约束（$K_c=1,\ \mathbf C=\vec a,\ \vec f=1$）时式(5-11)退化为式(5-9)，故单约束满零空间 GSC 收敛后的稳态权重与 **MVDR 逐元素完全相等**。

<a name="sec-5-7"></a>

### 5.7 后置滤波

空间波束形成受限于阵元数与低频孔径，输出端往往仍残留弥散噪声、晚期混响与旁瓣干扰。**后置滤波（Post-filtering）**接在波束输出之后，在每个时频点估计残留噪声功率谱并乘以实数非负增益，三类经典路线按噪声相关性与感知准则依次演进：

| 经典路线 | 代表文献 | 核心假设与噪声估计 | 典型优势与失效边界 |
|---|---|---|---|
| **Zelinski 多通道互谱** | [Zelinski, *ICASSP*, 1988](https://doi.org/10.1109/ICASSP.1988.197172)；[Li & Akagi, *IWAENC*, 2005](https://www.iwaenc.org/proceedings/2005/papers/S02-05.pdf) | 预对齐通道、噪声互不相关，用自谱减互谱 $A-C$ 估噪声并按 $\|\vec w\|_2^2$ 换算到输出 | 同权平均下 $A-C\ge 0$（见 [E05-07](#e05-07)）；低频弥散正相关会低估噪声，前端失配会误杀目标 |
| **McCowan 相干修正** | [McCowan & Bourlard, *IEEE TSAP*, 2003](https://doi.org/10.1109/TSA.2003.818212) | 引入已知弥散相干 $\Gamma_{ij}$ 联立消元，剥离相关弥散噪声 | 修正低中频低估偏差；极低频 $\Gamma_{ij}\to 1$ 时分母 $1-\Gamma_{ij}\to 0$ 失稳，须设下限保护（见 [E05-07](#e05-07)） |
| **LSA / OM-LSA** | [Ephraim & Malah, *TASSP*, 1985](https://doi.org/10.1109/TASSP.1985.1164550)；[Cohen & Berdugo, *SP*, 2001](https://israelcohen.com/wp-content/uploads/2018/05/sp_Nov2001.pdf)；[Habets & Cohen, 2006](https://webee.technion.ac.il/Sites/People/IsraelCohen/Publications/IWAENC2006_Habets.pdf) | 最小化对数谱幅度 MSE，并引入逐时频点语音存在概率 $p_s$ 做几何组合 | 贴合人耳对数响度，大幅减轻音乐噪声；需准确配合 MCRA 底噪跟踪与先验信噪比平滑 |

其中现代工程校正后的 Zelinski 输出残留噪声功率估计公式如下（原论文直接用输入谱比 $C/A$ 未计入 $\|\vec w\|_2^2$，容易过度抑制语音；下式要求 $M\ge 2$）：

$$\begin{aligned}
A&=\frac{1}{M}\sum_{i=1}^M\Phi_{ii},\qquad
C=\frac{2}{M(M-1)}\sum_{1\le i<j\le M}\operatorname{Re}\Phi_{ij},\\
\hat\phi_{n,\mathrm{in}}&=A-C,\qquad
\hat\Phi_{n,\mathrm{out}}=\hat\phi_{n,\mathrm{in}}\|\vec w\|_2^2.
\end{aligned}\tag{5-19}$$

式(5-19)的物理机理很直接：设预对齐后第 $i$ 路观测满足 $x_i=s+n_i$，且目标 $s$ 与各路互不相关的等方差噪声（功率 $\phi_n$）零均值不相关，则单路自谱为 $\Phi_{ii}=\mathbb E[|x_i|^2]=\phi_s+\phi_n$，异路互谱为 $\Phi_{ij}=\mathbb E[x_i x_j^*]=\phi_s$（$i\ne j$）；两式相减直接消掉未知目标功率 $\phi_s$，得到 $\Phi_{ii}-\Phi_{ij}=\phi_n$，对全部通道和通道对求平均即得 $\hat\phi_{n,\mathrm{in}}=A-C$，再乘上波束对不相关噪声的功率因子 $\|\vec w\|_2^2$ 便换算至波束输出端。若噪声在两麦间存在已知实弥散相干系数 $\Gamma_{12}=\rho$，则 $\Phi_{ii}=\phi_s+\phi_n$、$\operatorname{Re}\Phi_{12}=\phi_s+\rho\phi_n$，联立消去 $\phi_s$ 即得 McCowan 两麦修正公式 $\hat\phi_{n,\mathrm{in}}=(A-C)/(1-\rho)$（完整推导与 $\rho\to 1$ 失稳边界见 [E05-07](#e05-07)）。

<a name="sec-5-7-1"></a>

#### 5.7.1 逐时频点语音存在概率（SPP）与 MCRA

传统帧级 VAD 只能输出整帧 $0/1$ 硬判决，而**语音存在概率（SPP）**在每个时频格 $(k,\ell)$ 给出连续软概率。编写代码时需区分两类不同概率：控制噪声谱递归更新的概率 $p_n(k,\ell)$，以及合成对数域增益的后验概率 $p_s(k,\ell)$。特别需要注意：**$p_n(k,\ell)$ 仍是语音存在概率（不是噪声存在概率！）**——下标 $n$ 仅表示它用于门控噪声模板更新，说话越强 $p_n$ 越接近 $1$，纯噪声时 $p_n$ 越接近 $0$，实现时避免把 $p_n$ 和 $1-p_n$ 写反。

为在连续说话期间无需长静音段即可跟踪缓变底噪，**最小值控制递归平均（MCRA，[Cohen & Berdugo, *IEEE SPL*, 2002](https://israelcohen.com/wp-content/uploads/2018/05/SPL_Jan2002.pdf)）**在每个频点追踪滑窗平滑功率的局部最小值，由当前平滑功率与最小值的比值导出更新概率 $p_n(k,\ell)$，再用时变遗忘因子 $\tilde\alpha_d(k,\ell)$ 软调节波束输出端的残留噪声功率谱估计 $\hat\lambda_d(k,\ell)$（[§5.4](#sec-5-4) 的 $\sigma_n^2$ 表示单麦输入的空间白噪声方差）：

$$\begin{aligned}
\tilde\alpha_d(k,\ell)&=\alpha_d+(1-\alpha_d)\,p_n(k,\ell),\\
\hat\lambda_d(k,\ell+1)&=\tilde\alpha_d(k,\ell)\hat\lambda_d(k,\ell)\\
&\quad+\big(1-\tilde\alpha_d(k,\ell)\big)|Y(k,\ell)|^2.
\end{aligned}\tag{5-20}$$

式中 $\alpha_d\in(0,1)$ 为基准平滑系数：语音活跃（$p_n\to 1$）时 $\tilde\alpha_d\to 1$ 自动冻结噪声模板，噪声主导（$p_n\to 0$）时 $\tilde\alpha_d\to\alpha_d$ 快速跟踪新底噪。后续 **IMCRA（[Cohen, *IEEE TSAP*, 2003](https://israelcohen.com/wp-content/uploads/2018/05/SAP_Sep2003.pdf)）**引入两轮粗筛进一步提升了弱语音边缘跟踪精度。经过帧对齐的 $1-p_n(k,\ell)$ 还可反哺前级 GSC 步长门控与 MVDR 噪声协方差更新。

<a name="sec-5-7-2"></a>

#### 5.7.2 Wiener、LSA 与 OM-LSA 后置滤波（含图 51）

得到波束输出 $Y(k,\ell)=\vec w^H\vec x=S+N$（假设 $S$ 与 $N$ 零均值不相关）的残留噪声功率谱估计 $\hat\lambda_d$（可取前级波束推算值 $\vec w^H\hat{\mathbf R}_{nn}\vec w$ 或 MCRA 跟踪值）与总功率谱 $\Phi_{yy}=\phi_s+\hat\lambda_d$ 后，对单通道实增益 $G$ 最小化均方误差 $\mathbb E[|S-GY|^2]=\phi_s(1-G)^2+\hat\lambda_d G^2$ 并令导数为零，得理想 Wiener 增益 $G=\frac{\phi_s}{\phi_s+\hat\lambda_d}=1-\frac{\hat\lambda_d}{\Phi_{yy}}$。附加增益地板 $G_{\min}\in(0,1)$ 后，单通道实数 Wiener 后置滤波为

$$\begin{aligned}
r&=\hat\lambda_d/\Phi_{yy},\qquad
G=\max(1-r,G_{\min}),\qquad
\hat S=GY.
\end{aligned}\tag{5-21}$$

当 $\Phi_{yy}$ 可能为零时，先用正的功率下限保护分母。例如本书的 [Wiener 增益实现](../codes/chapters/ch05/core/beamforming.py) 用 $\max(\Phi_{yy},\varepsilon)$ 计算比值。$G_{\min}$ 约束的是计算所得增益，静音时仅设 $G_{\min}$ 仍会遇到 $0/0$。

在理想秩一目标、统计量一致且功率与增益下限均未生效时，MVDR 串联式(5-21)的 Wiener 后滤精确等于式(5-14)中 $\mu=1$ 的标准 MWF。例如波束输出总功率为 $0.505$、噪声功率为 $0.5$，原 Wiener 增益约为 $0.00990$。若取 $G_{\min}=0.1$，级联就会使用 $0.1$，高于标准 MWF 对应的增益。工程中级联架构便于分别调参，满秩 SDW-MWF 无需显式导向矢量。

转向对数谱幅度准则时，定义单时频点的**先验信噪比** $\xi(k,\ell)=\phi_s(k,\ell)/\hat\lambda_d(k,\ell)$、**后验信噪比** $\gamma(k,\ell)=|Y(k,\ell)|^2/\hat\lambda_d(k,\ell)$ 与组合变量 $\nu=\frac{\xi}{1+\xi}\gamma$。两者含义截然不同：后验信噪比 $\gamma$ 是当前帧直接测得的“含噪总能量与底噪之比”，反映眼下这一格有多响；先验信噪比 $\xi$ 是“真实干净语音功率与底噪之比”，无法直接观测，需通过下方判决引导递推结合上一帧结果来平滑估计。

在圆对称复高斯语音存在假设（$H_1$）下，Ephraim–Malah（1985）最小化 $\mathbb{E}[(\ln|S|-\ln|\hat S|)^2\mid Y,H_1]$ 给出 **LSA 条件增益 $G_{H_1}$**，并配合**判决引导（DD）递推**（典型 $\alpha_{\mathrm{DD}}\in[0.95,0.98]$）抑制波动：

$$\begin{aligned}
G_{H_1}&=\frac{\xi}{1+\xi}\exp\!\left(\frac{1}{2}E_1(\nu)\right),\\
E_1(\nu)&=\int_\nu^\infty\frac{e^{-t}}{t}\,\mathrm{d}t,\\
\hat\xi(k,\ell)&=\alpha_{\mathrm{DD}}\frac{|G(k,\ell-1)Y(k,\ell-1)|^2}{\hat\lambda_d(k,\ell-1)}\\
&\quad +(1-\alpha_{\mathrm{DD}})\max\!\big(\gamma(k,\ell)-1,\,0\big).
\end{aligned}\tag{5-22}$$

计算 $E_1(\nu)$ 需要 $\nu>0$，各信噪比的噪声功率分母也需要正下限。数值实现应显式处理零输入，或在计算指数积分前保护零及极小的信噪比。图 51 的 $\gamma=0$ 点使用预先给定的 $G_{H_1}$，展示的是后验概率的边界。

进一步结合无语音假设 $H_0: Y\sim\mathcal{CN}(0,\hat\lambda_d)$（先验无语音概率 $q_0=P(H_0)\in(0,1)$，赋地板增益 $G_{\min}$）与语音存在假设 $H_1: Y\sim\mathcal{CN}(0,\hat\lambda_d+\phi_s)$（条件增益 $G_{H_1}$）。代入圆对称复高斯概率密度 $f(Y;\sigma^2)=\frac{1}{\pi\sigma^2}\exp(-|Y|^2/\sigma^2)$，似然比 $\Lambda=f_0(Y)/f_1(Y)$ 化简为

$$\begin{aligned}
\Lambda=\frac{f_0(Y)}{f_1(Y)}
&=\frac{\hat\lambda_d+\phi_s}{\hat\lambda_d}\\
&\quad\times\exp\!\left[-|Y|^2\left(\frac{1}{\hat\lambda_d}-\frac{1}{\hat\lambda_d+\phi_s}\right)\right]\\
&=(1+\xi)\exp\!\left(-\gamma\frac{\xi}{1+\xi}\right).
\end{aligned}$$

再由贝叶斯公式，把分子分母同除以 $(1-q_0)f_1(Y)$ 即得后验存在概率 $p_s=P(H_1\mid Y)=\frac{(1-q_0)f_1(Y)}{(1-q_0)f_1(Y)+q_0 f_0(Y)}=\left[1+\frac{q_0}{1-q_0}\Lambda\right]^{-1}$。最小化全概率对数幅度均方误差 $\mathbb{E}[(\ln|S|-\ln|\hat S|)^2\mid Y]$ 形式上对应后验期望 $p_s\mathbb{E}[\ln|S|\mid Y,H_1]+(1-p_s)\mathbb{E}[\ln|S|\mid Y,H_0]$。

由于 $H_0$ 下 $S=0$ 会令无约束 $\ln|S|$ 发散至 $-\infty$，OM-LSA 在 $H_0$ 下施加地板增益 $G_{H_0}=G_{\min}$，以 $\ln(G_{\min}|Y|)$ 替代 $H_0$ 条件项。整理得 $\ln G=p_s\ln G_{H_1}+(1-p_s)\ln G_{\min}$，两边取指数给出 **OM-LSA 几何组合增益**（Cohen & Berdugo, 2001）：

$$\begin{aligned}
\Lambda&=(1+\xi)\exp\!\left(-\frac{\gamma\xi}{1+\xi}\right),\qquad
p_s=\left[1+\frac{q_0}{1-q_0}\Lambda\right]^{-1},\\
G&=G_{H_1}^{p_s}G_{\min}^{1-p_s}.
\end{aligned}\tag{5-23}$$

**手算检验与图 51 解读**：取 $\xi=3$、$\gamma=4$，则 $\nu=3$、似然比 $\Lambda=4e^{-3}\approx 0.199148$，按式(5-22)算得 $E_1(3)\approx 0.01305\implies G_{H_1}\approx 0.7549$。

为纯粹隔离概率与几何组合行为，图 51 固定条件增益 $G_{H_1}=0.8$、地板 $G_{\min}=0.1$：当 $q_0=0.5$ 时 $p_s\approx 0.833925$、$G\approx 0.566382$；当先验偏向有语音（$q_0=0.2$）时，同一观测 $\gamma=4$ 下后验升至 $p_s\approx 0.952574$、$G\approx 0.724870$。

![图51：先验、语音存在后验与给定条件增益的组合](../figures/fig51_omlsa_probability.png)

**怎么读图 51**：横轴为后验信噪比 $\gamma=|Y|^2/\hat\lambda_d\in[0,10]$，竖直点线与圆点精确标出上述 $\gamma=4$ 手算点。左子图 `(a)` 表明即便 $\gamma=0$ 后验也不归零（复高斯语音包络存在过零小幅概率），而在 $\gamma>6$ 后迅速趋近 $1$。

右子图 `(b)` 将式(5-23)几何组合（实线与点划线）与同权重算术平均 $p_s G_{H_1}+(1-p_s)G_{\min}$（蓝虚线）对照。由加权 AM–GM 不等式，几何组合始终不高于同权重算术平均（在 $0<p_s<1$ 且 $G_{H_1}\ne G_{\min}$ 时严格更低，端点平滑汇合），使中低信噪比过渡区向 $G_{\min}$ 收拢更柔和，从而减轻底噪毛刺（实机 OM-LSA 中 $G_{H_1}(\xi,\gamma)$ 亦随 $\gamma$ 动态变化）。

<a name="sec-5-7-3"></a>

#### 5.7.3 音乐噪声与三项调节参数

随机噪声的短时周期图方差很大，导致相邻时频格的瞬时增益忽高忽低，孤立留下的窄带谱峰逆变换后化作刺耳闪烁的水泡音，即**音乐噪声（musical noise）**。工程调音主要围绕三枚旋钮权衡：

- **适度抬高增益地板 $G_{\min}$**（如 $-12\ \mathrm{dB}$）：以柔和均匀底噪掩蔽孤立毛刺；
- **判决引导平滑 $\alpha_{\mathrm{DD}}$**（式 5-22）：平滑先验信噪比波动，但过大会拖慢清音起振；
- **过减因子 $\alpha_{\mathrm{os}}>1$**：将式(5-21)改为 $1-\alpha_{\mathrm{os}}r$，压噪更猛但易削弱轻辅音。

#### 算例 5-4：残留噪声谱估计与逐点增益

**输入与口径**：三麦已对齐，目标功率 $\phi_s=3$，真实噪声协方差 $\mathbf R_{nn}=0.7\mathbf I+0.3\vec 1\vec 1^\top$，波束为等权平均 $\vec w=\vec 1/3$，$G_{\min}=0$。

1. **真实波束输出与理想 Wiener 增益**：输入自谱 $\Phi_{ii}=4$、互谱 $\Phi_{ij}=3.3$；真实输出噪声 $\Phi_{n,\mathrm{out}}=\vec w^H\mathbf R_{nn}\vec w=(3+6\times 0.3)/9=8/15\approx 0.5333$，输出总功率 $\Phi_{yy}=3+8/15=53/15$，故真实最优增益 $G_{\mathrm{true}}=1-(8/15)/(53/15)=45/53\approx 0.8491$。
2. **忽略相干性的 Zelinski 偏差**：套用式(5-19)得 $\hat\phi_{n,\mathrm{in}}=4-3.3=0.7$（正相关噪声被误判为目标），换算输出噪声仅 $0.7/3=7/30\approx 0.2333$（不到真实值的一半），算出偏高增益 $\hat G=1-(7/30)/(53/15)=99/106\approx 0.9340$，噪声抑制明显不足。

需要补充的是：单个时频点乘以实标量 $G$ 不改变该点自身的窄带信噪比；但给高信噪比谐波赋近 $1$、给低信噪比谱谷赋近 $G_{\min}$ 后，跨频点与跨帧汇总的宽带总信噪比因此显著提升。

<a name="sec-5-8"></a>

### 5.8 球谐域波束形成：以球阵为例 [★★★ 专题深化]

本节介绍球形阵列的三维球谐波束形成，初学者首遍通读可先跳过、直奔 §5.9 神经网络掩码波束，待接触球阵或第 14 章空间可穿戴音频时再回看。把球谐函数理解成**“球面上的傅里叶级数”**就很容易建立直觉：一维圆周上的周期曲线可按频率拆成不同阶次的正弦余弦波，包裹在球面上的声压分布则可按空间起伏快慢拆成阶次 $l=0,1,2,\ldots$ 的球面正交模态。其中 $l=0$ 阶是全向单极子，$l=1$ 阶是沿 $x,y,z$ 三轴的三个偶极子，阶次 $l$ 越高，球面瓣叶越细密，能分辨的方向也越精细。

线阵与平面阵在朝端射或大俯仰角偏转时，有效投影孔径都会缩水，主瓣随之展宽，平面阵还会面临上下或前后镜像模糊。要在三维全空间实现“指向任意立体角都保持相同主瓣宽度、零前后镜像”的全向转向，最自然的工具是将球面声压场投影到**球谐函数（Spherical Harmonics，SH）**正交基上。

**坐标系精确换算桥**（与[附录 C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1) 式(18-1) 一致）：标准正交复球谐基 $Y_l^m(\Omega)$ 使用余纬角 $\vartheta\in[0,\pi]$（自 $+z$ 轴向下）与数学方位角 $\alpha\in[0,2\pi)$（自 $+x$ 轴逆时针朝 $+y$）。

本书平面阵采用方位角 $\theta$（自 $+y$ 顺时针朝 $+x$）与俯仰角 $\phi_{\mathrm{el}}$，换算关系为 $\alpha=(\pi/2-\theta)\bmod 2\pi$ 与 $\vartheta=\pi/2-\phi_{\mathrm{el}}$。调用 [SciPy `sph_harm_y(n, m, theta, phi)`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.special.sph_harm_y.html) 时，第一个参数 `n` 对应本节阶次 $l$，且 `theta` 实为余纬角 $\vartheta$、`phi` 实为方位角 $\alpha$，避免同名传反。

**球面展开与刚性球去零陷**：设球阵半径为 **$R$**（径向坐标记为 $r$ 以区分球半径 $R$），波数 $\kappa=2\pi f/c$。对立体角 $\Omega_s$ 入射的单位平面波，引用数学物理中的平面波球谐恒等式（**Jacobi–Anger 展开**，推导见[附录 C §18.6.2](18_appendix-advanced-math.md#sec-18-6-2)），在截断阶数 $N$ 下球面声压的球谐展开为

$$\begin{aligned}
\int_{S^2} Y_l^{m*}(\Omega)Y_p^q(\Omega)\,\mathrm{d}\Omega&=\delta_{lp}\delta_{mq},\\
p(\Omega)&\approx\sum_{l=0}^N\sum_{m=-l}^l p_{lm}Y_l^m(\Omega),\\
p_{lm}&=b_l(\kappa R)Y_l^{m*}(\Omega_s),\\
b_l^{\mathrm{open}}(\kappa R)&=4\pi\mathrm{j}^l j_l(\kappa R).
\end{aligned}\tag{5-24}$$

**公式逐项代读（式 5-24）**：

- **$Y_l^m(\Omega)$**（阶次 $l=0,\ldots,N$，度数 $m=-l,\ldots,+l$）：单位球面上的标准正交复基函数，第 $l$ 阶有 $2l+1$ 个模态，截断至 $N$ 阶共 $(N+1)^2$ 个基；
- **$p_{lm}$**：球面声压 $p(\Omega)$ 投影到基 $Y_l^m$ 得到的复模态系数，将“频率与球半径因子 $b_l(\kappa R)$”和“纯声源方向因子 $Y_l^{m*}(\Omega_s)$”乘积分离；
- **$j_l(\kappa R)$**：$l$ 阶第一类球贝塞尔函数，刻画平面波在无遮挡开放球面上激发出的径向驻波幅度。

剥离频率与半径依赖的纯方向系数为 $\varphi_{lm}=p_{lm}/b_l(\kappa R)\approx Y_l^{m*}(\Omega_s)$。如[附录 C §18.6.2](18_appendix-advanced-math.md#sec-18-6-2) 式(18-20) 朗斯基行列式（Wronskian）所证（直观曲线对比见[附录 C §18.6.3 图 89](18_appendix-advanced-math.md#sec-18-6-3)），悬空**开放球**会在球贝塞尔零点 $j_l(\kappa R)=0$ 处出现声压驻波盲区——例如半径 $R=4.2\ \mathrm{cm}$ 的零阶零点落在 $\kappa R=\pi$，即 $f=c/(2R)\approx 4083\ \mathrm{Hz}$。

商用球阵（如 $32$ 麦 Eigenmike）将麦克风齐平嵌在实心**刚性球壳**表面。在 $e^{+\mathrm{j}\omega t}$ 时间约定下，向外散射波取 $l$ 阶第二类球汉克尔函数 $h_l^{(2)}$，施加硬边界条件 $\left.\frac{\partial p}{\partial r}\right|_{r=R}=0$ 导出径向权重，式中撇号表示对无量纲自变量求导 $h_l^{(2)\prime}(\kappa R)\triangleq\left.\frac{\mathrm d h_l^{(2)}(z)}{\mathrm d z}\right|_{z=\kappa R}$：

$$b_l^{\mathrm{rigid}}(\kappa R)=\frac{4\pi\mathrm{j}^{l-1}}{(\kappa R)^2 h_l^{(2)\prime}(\kappa R)}.$$

它的模长在全部正频率上严格大于零，彻底根除了开球内部特征零点，并在高频提供最高约 $+6\ \mathrm{dB}$ 的表面反射增益。二维均匀圆阵的平行工具为相位模式处理，单环开放圆阵的柱贝塞尔零点则可通过刚性圆柱障板或同心多环圆阵（CCMA，[Huang, Chen & Benesty, *IEEE/ACM TASLP*, 2018](https://doi.org/10.1109/TASLP.2018.2862826)）规避。

**轴对称球谐波束与三维旋转不变性**：拿到径向均衡后的方向模态 $\varphi_{lm}=Y_l^{m*}(\Omega_s)$ 后，为任意期望立体角 $\Omega_0$ 赋予阶次实权重 $c_l$ 与共轭匹配权重 $w_{lm}^*=c_l Y_l^m(\Omega_0)$。将各阶求和并代入[附录 C §18.6.3 式(18-21)](18_appendix-advanced-math.md#sec-18-6-3) 的**球谐函数加法定理**，得到波束响应：

$$\begin{aligned}
y(\Omega_0,\Omega_s)
&=\sum_{l=0}^{N}\sum_{m=-l}^{l} w_{lm}^*\,\varphi_{lm}\\
&=\sum_{l=0}^{N} c_l\sum_{m=-l}^{l} Y_l^m(\Omega_0)\,Y_l^{m*}(\Omega_s)\\
&=\sum_{l=0}^{N} c_l\,\frac{2l+1}{4\pi}\,P_l(\cos\Theta)\qquad
\bigl(\cos\Theta=\vec u_0^\top\vec u_s\bigr).
\end{aligned}$$

这一结果只取决于入射方向 $\Omega_s$ 与期望指向 $\Omega_0$ 的空间夹角 $\Theta$，与绝对方位角和俯仰角完全无关——这就是球阵**三维旋转不变性**的代数根源。由 $\sum_{l=0}^N(2l+1)=(N+1)^2$ 与 $P_l(1)=1$，取等阶正则权重 $c_l=\frac{4\pi}{(N+1)^2}$ 既保证目标方向 $y(0)=1$，又达到 $N$ 阶三维弥散场最大指向因数 $Q_{\max}=(N+1)^2$。这与 §5.3 的 Uzkov 定理完全同源：将截断阶数 $N$ 对应成 $M=N+1$ 元线阵的最高多项式阶次 $M-1$，两者共享同一勒让德权重和 $\sum_{l=0}^N(2l+1)=(N+1)^2$，区别在于球阵在三维全空间任意指向都能达到该上限，而线阵只在端射方向才能取到。

代算最低非平凡阶 $N=1$：此时 $c_0=c_1=4\pi/4=\pi$，把 $P_0(\cos\Theta)=1$、$P_1(\cos\Theta)=\cos\Theta$ 逐项代入求和式得 $y(\Theta)=\pi\cdot\frac{1}{4\pi}\cdot 1+\pi\cdot\frac{3}{4\pi}\cos\Theta=\frac{1}{4}(1+3\cos\Theta)$。它与 §5.3.1 式(5-7) 中 $\alpha=1/3$ 的一阶超心形完全一致，零陷位于 $109.47^\circ$、指向因数 $Q=(1+1)^2=4$（$6.02\ \mathrm{dB}$），且朝天顶、水平或任意斜角转向时波束形状丝毫不变（印证 §5.10.1 中刚性球阵优于长线阵端射的实测结果）。

**最小 $N=1$（4 麦）球谐采样矩阵手算锚点**：实际球阵只有离散的 $M$ 支麦克风，满足 $\vec p=\mathbf Y\vec p_{\mathrm{lm}}$。将 $l=1$ 阶复共轭对 $Y_1^{\pm 1}$ 经 $(Y_1^{-1}-Y_1^1)/\sqrt 2$ 与 $\mathrm j(Y_1^{-1}+Y_1^1)/\sqrt 2$ 线性重组，可换成纯实数标准正交基 $\bigl[\frac{1}{\sqrt{4\pi}},\,\sqrt{\frac{3}{4\pi}}x,\,\sqrt{\frac{3}{4\pi}}y,\,\sqrt{\frac{3}{4\pi}}z\bigr]$，其中 $(x,y,z)$ 为单位球面上阵元方向向量的直角坐标。

在一阶全景声（FOA，[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)）的 **ACN 通道序**中，这四个模态按 $(l,m)=(0,0),(1,-1),(1,0),(1,+1)$ 排成 `[W, Y, Z, X]`，列置换不改变正交性与条件数。将 $4$ 支全向麦置于单位球内接正四面体顶点 $\vec u_q=(x_q,y_q,z_q)\in\frac{1}{\sqrt 3}\{(1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)\}$ 时，代入各列后 $\sqrt 3$ 与 $1/\sqrt 3$ 精确抵消，全部元素均化为 $\pm\frac{1}{\sqrt{4\pi}}$，写出 $4\times 4$ 采样矩阵及其 Gram 矩阵：

$$\begin{aligned}
\mathbf Y_{\mathrm{tet}}
&=\frac{1}{\sqrt{4\pi}}
\begin{bmatrix}
1 & 1 & 1 & 1\\
1 & 1 & -1 & -1\\
1 & -1 & 1 & -1\\
1 & -1 & -1 & 1
\end{bmatrix},\\
\mathbf Y_{\mathrm{tet}}^\top\mathbf Y_{\mathrm{tet}}
&=\frac{1}{\pi}\mathbf I_4.
\end{aligned}$$

四列彼此严格正交且范数相等，矩阵二范数条件数达到理论最优值 $\kappa_2(\mathbf Y_{\mathrm{tet}})=1$，单次转置缩放 $\hat{\vec p}_{\mathrm{lm}}=\pi\mathbf Y_{\mathrm{tet}}^\top\vec p$ 即可无失真分离 $4$ 个一阶模态。反观若把 $4$ 支麦全摆在水平赤道（$z_q\equiv 0$），第 $4$ 列恒为零，秩跌为 $3$ 而彻底失去垂直分辨力（完整奇异值对照见 [E05-09](#e05-09)）。

**低频模态 WNG 悬崖与 Tikhonov 径向正则化**：在低频 $\kappa R\ll 1$ 处，球贝塞尔渐近式为 $j_l(\kappa R)\sim\frac{(\kappa R)^l}{(2l+1)!!}$，双阶乘 $(2l+1)!!=1\cdot 3\cdot 5\cdots(2l+1)$。开球与刚性球第 $l$ 阶径向权重模长均按 $\lvert b_l(\kappa R)\rvert\propto(\kappa R)^l$ 衰减（刚性球对 $l\ge 1$ 仅提供 $\frac{2l+1}{l+1}$ 倍常数增益）。若直接用 $1/b_l(\kappa R)$ 做无正则径向逆滤波，第 $l$ 阶白噪声功率按

$$\frac{1}{\lvert b_l(\kappa R)\rvert^2}=\mathcal O\!\left((\kappa R)^{-2l}\right)$$

急剧放大——频率每降低一个倍频程，白噪声放大 **$+6l\ \mathrm{dB}$**，例如 $l=3$ 达 $+18\ \mathrm{dB/oct}$、$l=4$ 达 $+24\ \mathrm{dB/oct}$，与 §5.3.1 的 $N$ 阶差分噪声悬崖完全同源。工程上采用 **Tikhonov 正则化逆径向滤波器**（[第 0 章 §0.3.3](00_math-foundations.md#sec-0-3-3)）：

$$\begin{aligned}
d_l(\kappa R)&=\frac{b_l^*(\kappa R)}{\lvert b_l(\kappa R)\rvert^2+\beta^2},\\
|d_l(\kappa R)|&=\frac{|b_l|}{|b_l|^2+\beta^2}\le\frac{1}{2\beta}.
\end{aligned}$$

上述放大上限由均值不等式 $|b_l|^2+\beta^2\ge 2\beta|b_l|$ 导出：峰值 $1/(2\beta)$ 恰在 $|b_l(\kappa R)|=\beta$ 处取到，极低频时增益平滑回落至 $0$。因此选定正则化参数 $\beta$ 就直接封死了单模态最大白噪声放大倍数（例如封顶 $20\ \mathrm{dB}$ 即 $10$ 倍对应 $\beta=0.05$），并可配合频带策略在 $\kappa R\gtrsim l$ 后逐阶解锁第 $l$ 阶模态。

完整球谐波束形成按五步实现：

1. **选定阶数与阵元数**：由上限频率定阶数 $N\approx\lceil\kappa_{\max}R\rceil$ 并配足 $M\ge(N+1)^2$ 麦；例如 $R=4.2\ \mathrm{cm}$ 在 $4\ \mathrm{kHz}$ 处 $\kappa R\approx 3.08$，取 $N=4$ 需至少 $25$ 麦；
2. **核验采样条件数**：检查离散采样矩阵 $\mathbf Y$ 的条件数（见 [E05-09](#e05-09)）；
3. **正则化径向逆滤波**：用 $d_l(\kappa R)$ 抑制低频白噪声放大并守住 WNG；
4. **模态域波束合成**：在 $\varphi_{lm}$ 域配合 Wigner-$D$ 旋转或模态 MVDR 合成目标波束；
5. **端到端符号核验**：用合成平面波检查 Condon–Shortley 符号与 $(\vartheta,\alpha)$ 坐标映射。

需要注意一条硬物理边界：一旦高频超过 $\kappa R>N$，高于 $N$ 阶的未采样空间谐波会混叠折返进低阶通道，破坏模态正交性与零陷深度。一阶全景声（FOA）ACN/SN3D 标准、A-to-B 编码与头部追踪逆旋转详见[第 14 章 §14.2～§14.4](14_spatial-wearable-arrays.md#sec-14-2)。

<a name="sec-5-9"></a>

### 5.9 深度神经网络（DNN）波束形成

传统自适应波束在非平稳强噪声与重叠语音下最难稳定估计 $\mathbf R_{nn}$ 与 $\mathbf R_{ss}$。**掩码统计混合波束形成（Mask-based Beamforming）**采用清晰分工来解决这一难题：不让神经网络直接改写波形以免引入非线性畸变或伤害后端语音识别，而是让网络只充当“智能时频标注员”，预测实数非负时频掩码 $m_s(k,\ell), m_n(k,\ell)\in[0,1]$ 来标出每个时频点更偏人声还是更偏噪声；随后用这些掩码对多麦快拍加权估计空间协方差，交由线性 MVDR 等解析波束完成空间降噪以兼顾跟踪能力与低失真。MVDR 的单位响应约束仅针对指定导向；若实际目标的传递函数与之失配，输出中的目标仍可能被削弱。

![图97：神经时频掩码导引解析波束形成（混合架构桥）](../figures/fig97_mask_guided_beamforming.png)

**怎么读图 97**：全图分上下两条清晰支路。上方蓝虚线框为**非线性统计旁路**：网络从多通道 STFT 特征 $\vec x(k,\ell)$ 预测目标与噪声掩码 $m_s(k,\ell), m_n(k,\ell)$，加权汇总空间协方差 $\hat{\mathbf R}_{ss}(k),\hat{\mathbf R}_{nn}(k)$，再由解析层求解复权重 $\vec w(k)$。

下方绿实线框把解析层给出的权重应用于原始多通道复谱，再经逆 STFT 得到输出估计 $\hat s[n]$。固定权重时，内积 $\vec w^H\vec x$ 对输入是线性的。如果用当前录音估计掩码，更换输入也会改变权重，整个系统一般不满足线性叠加。评价目标语音保真度时，应在同一段录音上分别核对目标响应、听感和后端识别错误率。

固定频点 $k$，记类别 $c\in\{s,n\}$ 的掩码权重和 $W_c=\sum_\ell m_{c,\ell}$ 及保护地板 $\epsilon>0$，批处理掩码加权空间协方差矩阵（SCM）为

$$\begin{aligned}
D_c&=\max(W_c,\epsilon),\\
\mathbf Q_c&=\sum_\ell m_{c,\ell}\vec x_\ell\vec x_\ell^H,\qquad
\hat{\mathbf R}_{cc}=\mathbf Q_c/D_c.
\end{aligned}\tag{5-25}$$

掩码须为实数非负标量以保证 $\hat{\mathbf R}_{cc}$ 厄米半正定（[E05-12](#e05-12) 验证负掩码与有效样本量 $N_{\mathrm{eff}}$ 边界）。实时流式通话将批求和改为带遗忘因子 $\lambda_{\mathrm{f}}\in(0,1)$ 的因果递推：

$$\begin{aligned}
\hat{\mathbf R}_{cc}[\ell]
&=\lambda_{\mathrm{f}}\hat{\mathbf R}_{cc}[\ell-1]\\
&\quad+(1-\lambda_{\mathrm{f}})m_{c,\ell}\vec x_\ell\vec x_\ell^H,
\end{aligned}$$

空掩码或矩阵病态时平滑回退至上一组有效权重、DSB 或参考麦直通。

<a name="sec-5-9-1"></a>

#### 5.9.1 实用 RTF 估计（CS vs CW）与掩码波束的代数统一 [★★ 进阶选读]

拿到 $\hat{\mathbf R}_{xx},\hat{\mathbf R}_{ss},\hat{\mathbf R}_{nn}$ 后，混响房间中 MVDR 能否不自消的关键是**实用相对传递函数（RTF）估计**，核心路线有两条：

1. **协方差相减（Covariance Subtraction，CS）**：构造目标协方差 $\hat{\mathbf R}_{ss}^{\mathrm{CS}}=\hat{\mathbf R}_{xx}-\hat{\mathbf R}_{nn}$，提取其最大特征向量 $\vec v_{\max}$ 并除以第 $r$ 参考通道分量得 $\hat{\vec a}_{\mathrm{CS}}=\vec v_{\max}/v_{\max,r}$。理想秩一模型 $\mathbf R_{ss}=\phi_s\vec b\vec b^H$ 下，验算 $\mathbf R_{ss}\vec b=\phi_s(\vec b^H\vec b)\vec b=(\phi_s\|\vec b\|_2^2)\vec b$，可见 $\vec b$ 恰为唯一非零特征值的主特征向量，因此 $\vec v_{\max}$ 与 $\vec b$ 严格共线。不过有限快拍下相减结果可能失去半正定性，且若 $\hat{\mathbf R}_{nn}$ 残留有色误差，会直接偏置主特征向量。
2. **协方差白化（CW / GEV-RTF）**：由 [Markovich-Golan & Gannot（*ICASSP*, 2015）](https://doi.org/10.1109/ICASSP.2015.7178028) 与 [Gannot 等（*IEEE/ACM TASLP*, 2017）](https://doi.org/10.1109/TASLP.2016.2647702)系统化，先用噪声协方差的厄米平方根逆 $\hat{\mathbf R}_{nn}^{-1/2}$ 白化总观测协方差（或 $\hat{\mathbf R}_{ss}$），在白化域提取主特征向量 $\vec v_{\max}=\operatorname{PEV}(\cdot)$，再反白化回阵元域并按参考通道归一化：

$$\begin{aligned}
\tilde{\mathbf R}_{xx}&=\hat{\mathbf R}_{nn}^{-1/2}\hat{\mathbf R}_{xx}\hat{\mathbf R}_{nn}^{-H/2},\\
\vec v_{\max}&=\operatorname{PEV}(\tilde{\mathbf R}_{xx}),\\
\hat{\vec d}&=\hat{\mathbf R}_{nn}^{1/2}\vec v_{\max},\qquad
\hat{\vec a}_{\mathrm{CW}}=\hat{\vec d}/\hat d_r.
\end{aligned}\tag{5-26}$$

验证白化域机理：当 $\mathbf R_{xx}=\phi_s\vec b\vec b^H+\mathbf R_{nn}$ 时，$\tilde{\mathbf R}_{xx}=\phi_s(\mathbf R_{nn}^{-1/2}\vec b)(\mathbf R_{nn}^{-1/2}\vec b)^H+\mathbf I_M$。任意空间有色噪声 $\mathbf R_{nn}$ 都被精准拉平为单位白底 $\mathbf I_M$，唯一主特征向量严格共线于 $\mathbf R_{nn}^{-1/2}\vec b$，左乘 $\mathbf R_{nn}^{1/2}$ 即无偏复原 $\vec b$，全程只在正定矩阵上运算，避免了 CS 相减非半正定的问题。

除了显式先估 RTF 再代式(5-9)，另外两条掩码波束主力路线是**广义特征值（GEV）+ 盲解析归一化（BAN，[Warsitz & Haeb-Umbach, *IEEE TASLP*, 2007](https://doi.org/10.1109/TASL.2007.898454)）**与 **Souden 迹归一化 MVDR（[Souden, Benesty & Affes, *IEEE TASLP*, 2010](https://doi.org/10.1109/TASL.2009.2025790)）**。

**从最大输出信噪比瑞利商导出 GEV**：不设参考通道约束，直接寻找令窄带输出信噪比 $\mathrm{SNR}_{\mathrm{out}}(\vec v)=\frac{\vec v^H\hat{\mathbf R}_{ss}\vec v}{\vec v^H\hat{\mathbf R}_{nn}\vec v}$ 最大的复权重 $\vec v$。对广义瑞利商（[第 0 章 §0.3.6 式(0-28)](00_math-foundations.md#sec-0-3-6)）按商法则求 Wirtinger 共轭梯度置零：

$$\begin{aligned}
&\frac{\partial}{\partial\vec v^*}\!\left(\frac{\vec v^H\hat{\mathbf R}_{ss}\vec v}{\vec v^H\hat{\mathbf R}_{nn}\vec v}\right)\\
&\quad=\frac{1}{(\vec v^H\hat{\mathbf R}_{nn}\vec v)^2}
\Bigl[\hat{\mathbf R}_{ss}\vec v\,(\vec v^H\hat{\mathbf R}_{nn}\vec v)\\
&\qquad-(\vec v^H\hat{\mathbf R}_{ss}\vec v)\,\hat{\mathbf R}_{nn}\vec v\Bigr]=\vec 0,\\
&\iff \hat{\mathbf R}_{ss}\vec v=\lambda\hat{\mathbf R}_{nn}\vec v,\\
&\lambda=\frac{\vec v^H\hat{\mathbf R}_{ss}\vec v}{\vec v^H\hat{\mathbf R}_{nn}\vec v}
=\mathrm{SNR}_{\mathrm{out}}(\vec v).
\end{aligned}$$

因此最大输出信噪比恰为最大广义特征值 $\lambda_{\max}$，对应的广义特征向量 $\vec v$ 即裸 GEV 权重。需要注意，若把 $\vec v$ 乘上任意非零复标量 $c(k)=|c(k)|e^{\mathrm j\varphi_c(k)}$，分子分母同乘 $|c(k)|^2$ 精确约去，广义特征方程与窄带输出 SNR 纹丝不动。

**“同步秒表”直觉——为何 Souden MVDR 保波形而 GEV 会错相？** 把每个频点的波束输出想成一位乐手，逆 STFT 合成时域语音就像数百位乐手合奏。**Souden MVDR**（及 CW-RTF MVDR）给所有频点绑定了同一只“参考麦秒表”（第 $r$ 支麦的到达相位 $b_r$），所有频点按同一时间零点起拍，波形包络完好无损；而**裸 GEV** 与 **GEV-BAN** 在各频点独立求解特征方程，相当于让每位乐手各拿一只起点乱拨的秒表演奏——即便每个频点的响度（幅度）和窄带 SNR 都完全准确，合奏时波峰波谷彼此错位，仍会造成剧烈的时域波形畸变。因此实用系统常配合归一化后滤（如 BAN）或直接改用 Souden MVDR：

$$\begin{aligned}
\hat{\mathbf R}_{ss}\vec v&=\lambda_{\max}\hat{\mathbf R}_{nn}\vec v,\\
g_{\mathrm{BAN}}&=\frac{\sqrt{\|\hat{\mathbf R}_{nn}\vec v\|_2^2/M}}{\vec v^H\hat{\mathbf R}_{nn}\vec v},\\
\vec w_{S,r}&=\frac{\hat{\mathbf R}_{nn}^{-1}\hat{\mathbf R}_{ss}\vec e_r}
{\operatorname{tr}(\hat{\mathbf R}_{nn}^{-1}\hat{\mathbf R}_{ss})}.
\end{aligned}\tag{5-27}$$

**五路波束形成器的代数统一（秩一目标下相差标量后滤）**：设目标满足秩一模型 $\mathbf R_{ss}=\phi_s\vec b\vec b^H$、参考麦归一 RTF 为 $\vec a=\vec b/b_r$、$\mathbf R_{xx}=\mathbf R_{nn}+\mathbf R_{ss}$ 且记 $q_b=\vec b^H\mathbf R_{nn}^{-1}\vec b$。

全章五类主流波束 **MVDR、MPDR、GSC、GEV 与秩一 SDW-MWF** 全部共线于同一最优空间方向 $\mathbf R_{nn}^{-1}\vec b$，拥有相同最大输出信噪比 $\phi_s q_b$，仅相差逐频复标量后滤；下式利用了迹的循环不变性 $\operatorname{tr}(\mathbf R_{nn}^{-1}\vec b\vec b^H)=\vec b^H\mathbf R_{nn}^{-1}\vec b=q_b$，并在 GEV 行把方程两边左乘 $\mathbf R_{nn}^{-1}$ 所得未知复标量 $\frac{\phi_s(\vec b^H\vec v)}{\lambda}$ 统记为 $c$：

$$\begin{aligned}
&\text{MPDR / GSC:}\\
&\quad\vec w_{\mathrm{MPDR}}=\vec w_{\mathrm{GSC}}=\vec w_{\mathrm{MVDR}}
=\frac{b_r^*\mathbf R_{nn}^{-1}\vec b}{q_b},\\
&\text{GEV:}\\
&\quad\phi_s(\vec b^H\vec v)\vec b=\lambda\mathbf R_{nn}\vec v
\implies\vec v=c\,\mathbf R_{nn}^{-1}\vec b,\\
&\text{Souden:}\\
&\quad\operatorname{tr}(\mathbf R_{nn}^{-1}\mathbf R_{ss})
=\phi_s\operatorname{tr}(\mathbf R_{nn}^{-1}\vec b\vec b^H)\\
&\qquad=\phi_s q_b,\\
&\quad\vec w_{S,r}=\frac{\phi_s b_r^*\mathbf R_{nn}^{-1}\vec b}{\phi_s q_b}
=\vec w_{\mathrm{MVDR}},\\
&\text{SDW-MWF:}\\
&\quad\vec w_{\mathrm{SDW}}=\frac{\phi_s q_b}{\mu+\phi_s q_b}\,\vec w_{\mathrm{MVDR}}
\quad\text{(见式 5-14).}
\end{aligned}$$

**$g_{\mathrm{BAN}}$ 的三步正向盲推导**：裸 GEV 没有指定参考麦，也不知道未知的 $\vec b$ 与任意复因子 $c=|c|e^{\mathrm j\varphi_c}\ne 0$。BAN 的目标是盲恢复阵列均方根幅频增益，即希望缩放后满足 $|\vec w_{\mathrm{BAN}}^H\vec b|=\|\vec b\|_2/\sqrt M$（各麦等幅时模为 $1$）：

1. **盲复原带尺度的 $\vec b$**：由 $\vec v=c\mathbf R_{nn}^{-1}\vec b$ 左乘已知的 $\mathbf R_{nn}$，得 $\mathbf R_{nn}\vec v=c\vec b$，取二范数除以 $\sqrt M$ 得到分子 $\|\mathbf R_{nn}\vec v\|_2/\sqrt M=|c|\|\vec b\|_2/\sqrt M$；
2. **用可观测二次型替代未知内积**：分母直接计算可观测标量 $\vec v^H\mathbf R_{nn}\vec v=|c|^2\vec b^H\mathbf R_{nn}^{-1}\vec b=|c|^2 q_b$；
3. **两式相除消去 $|c|$**：实正因子 $g_{\mathrm{BAN}}>0$ 把未知模长 $|c|$ 精准消成 $1/|c|$，从而给出式(5-27)的闭式表达式：

$$\begin{aligned}
g_{\mathrm{BAN}}
&=\frac{\|\mathbf R_{nn}\vec v\|_2/\sqrt M}{\vec v^H\mathbf R_{nn}\vec v}\\
&=\frac{|c|\|\vec b\|_2/\sqrt M}{|c|^2 q_b}
=\frac{\|\vec b\|_2/\sqrt M}{|c|q_b},\\
\vec w_{\mathrm{BAN}}
&=g_{\mathrm{BAN}}\vec v
=e^{\mathrm j\varphi_c}\frac{\mathbf R_{nn}^{-1}\vec b}{q_b}\cdot\frac{\|\vec b\|_2}{\sqrt M},\\
\vec w_{\mathrm{BAN}}^H\vec b
&=e^{-\mathrm j\varphi_c}\frac{\|\vec b\|_2}{\sqrt M}.
\end{aligned}$$

因 $g_{\mathrm{BAN}}>0$ 是实数，它只能抵消模长 $|c|$ 而无法校正特征向量的任意相位 $e^{\mathrm j\varphi_c}$，经共轭内积后对参考麦声像 $b_r S$ 留下复响应 $e^{-\mathrm j\varphi_c}\frac{\|\vec b\|_2/\sqrt M}{b_r}$。五种掩码波束形态对照如下：

| 波束形成方法 | 闭式权重表达式（秩一 $\mathbf R_{ss}=\phi_s\vec b\vec b^H$） | 对参考声像 $b_r S$ 的复响应 | 跨频幅度与相位特性 |
|---|---|---|---|
| 裸 GEV（式 5-27） | $c\,\mathbf R_{nn}^{-1}\vec b$（任意非零复数 $c$） | 任意复数 | 幅度与相位均逐频失真 |
| GEV-BAN（式 5-27） | $e^{\mathrm{j}\varphi_c}\frac{\mathbf R_{nn}^{-1}\vec b}{q_b}\cdot\frac{\lVert\vec b\rVert_2}{\sqrt M}$ | $e^{-\mathrm{j}\varphi_c}\frac{\lVert\vec b\rVert_2/\sqrt M}{b_r}$（阵列均方根归一，各麦等幅时模为 $1$） | 盲恢复幅频响应，但不恢复参考麦相位 |
| CW-RTF MVDR（式 5-26 + 5-9） | $\frac{b_r^*\mathbf R_{nn}^{-1}\vec b}{q_b}$ | 精确为 $1$（对齐至 $b_r S$） | 保留参考麦完整幅度与相位 |
| Souden MVDR（式 5-27） | $\frac{b_r^*\mathbf R_{nn}^{-1}\vec b}{q_b}$ | 精确为 $1$（无需先算 $\vec b/b_r$ 除法） | 精确保留参考麦复声像（满秩时失效） |
| 秩一 SDW-MWF（式 5-13/5-14） | $\frac{\phi_s q_b}{\mu+\phi_s q_b}\cdot\frac{b_r^*\mathbf R_{nn}^{-1}\vec b}{q_b}$ | 实数维纳收缩 $G_\mu\in(0,1)$ | 无额外相位畸变，最小化加权参考 MSE |

注意 Souden 公式的妙处：因为 $\mathbf R_{ss}=\phi_s\vec b\vec b^H$ 右乘单位选择向量 $\vec e_r$ 恰好抽取行向量 $\vec b^H=[b_1^*,\ldots,b_M^*]$ 的第 $r$ 个元素 $b_r^*$，所以 $\mathbf R_{ss}\vec e_r=\phi_s\vec b(\vec b^H\vec e_r)=\phi_s b_r^*\vec b$ 自动把参考麦共轭因子 $b_r^*$ 挂到权重上，避免参考麦在个别频点遇零陷时直接除 $b_r$ 引发数值爆炸，且经 $\vec w_{S,r}^H\vec b=b_r$ 精确还原参考麦声像 $b_r S$（数值对照与满秩边界见 [E05-11](#e05-11)）。

> **延伸视角：发射端声学互易对偶——声对比度控制（ACC）**
> 式(5-27)的广义特征值问题在扬声器发射端有一条完全同构的声学互易镜像，即车载或个人声区的**声对比度控制（ACC，[Choi & Kim, *JASA*, 2002](https://doi.org/10.1121/1.1456926)）**。ACC 调整 $M$ 个扬声器权重 $\vec q$ 最大化亮区与暗区声势能比 $\frac{\vec q^H\mathbf R_B\vec q}{\vec q^H\mathbf R_D\vec q}\iff\mathbf R_B\vec q=\lambda_{\max}\mathbf R_D\vec q$，其中亮区阵 $\mathbf R_B$ 对应 $\hat{\mathbf R}_{ss}$、暗区阵 $\mathbf R_D$ 对应 $\hat{\mathbf R}_{nn}$。当亮区退化为单个远场点（$\mathbf R_B=\vec a\vec a^H$）、暗区为全向球面（$\mathbf R_D=\mathbf\Gamma$）时，ACC 退化为式(5-6)超指向权重；发射端低频驱动功耗（array effort $\|\vec q\|_2^2$）与对角加载约束，正是接收端低频 WNG 恶化的互易镜像。

**最小手算与掩码尺度边界**：

- **不等噪双麦加权**：设 $\hat{\mathbf R}_{nn}=\operatorname{diag}(2,1)$、$\hat{\vec a}=[1,1]^\top$，式(5-9)得 $\vec w_{\mathrm{MVDR}}=[1/3,2/3]^\top$，自动给低噪第 $2$ 麦双倍权重，输出噪声压至 $2/3$（低于 DSB 的 $3/4$）；
- **掩码尺度不变性与空掩码回退**：在两组正交双麦快拍（各两帧：$[1,1]^\top,[1,1]^\top,[1,-1]^\top,[1,-1]^\top$）上，只要掩码总和高于保护地板（$W_c>\epsilon$），将非零目标掩码整体缩放 $10^{-3}$ 倍不改变权重（工程可在累加前除以帧间峰值防下溢）；而全零掩码必须触发安全回退直通参考麦。

**神经空间滤波架构演进对照**：从“掩码 + 解析波束”到全神经端到端空谱滤波，核心取舍始终是“可证的线性物理边界”与“强混响/非高斯上限”的权衡。下表浓缩五条主流演进路线（多说话人分离详见第 8 章）：

| 演进路线 | 代表架构与文献 | 核心机制与主要突破 | 主要工程约束 |
|---|---|---|---|
| 掩码 + 解析波束混合 | [Heymann 等, *ICASSP*, 2016](https://doi.org/10.1109/ICASSP.2016.7471664)；[Erdogan 等, *Interspeech*, 2016](https://doi.org/10.21437/Interspeech.2016-552)；[Beamnet, 2017](https://doi.org/10.1109/ICASSP.2017.7953173)；[Boeddeker 等, 2017](https://doi.org/10.1109/ICASSP.2017.7952140) | 网络估掩码、解析层求 MVDR/GEV，支持与后端 ASR 可微联合训练 | 受限于二阶平稳与秩一模型；掩码泄漏会引发目标自消 |
| 神经滤波求和与权重预测 | **FaSNet**（[Luo 等, *ASRU*, 2019](https://doi.org/10.1109/ASRU46091.2019.9003849)）；**EaBNet**（[Li 等, *ICASSP*, 2022](https://doi.org/10.1109/ICASSP43922.2022.9746432)）；[Gu 等, *TASLP*, 2023](https://doi.org/10.1109/TASLP.2022.3229261) | 在时域或因果时频域直接由网络预测复波束权重或通道滤波器 | 无硬性无失真与 WNG 解析界；跨阵列几何泛化受限 |
| 频时联合非线性空间滤波 | **FT-JNF**（[Tesch & Gerkmann, *TASLP*, 2023](https://doi.org/10.1109/TASLP.2022.3221046)） | 沿频率轴与时间轴交替扫描双路径循环层，直接非线性空谱滤波 | 突破线性自由度限制，但推理算力与前瞻延迟高于线性波束 |
| 全带—子带复谱映射 | **TF-GridNet**（[Wang 等, *TASLP*, 2023](https://doi.org/10.1109/TASLP.2023.3304482)） | 结合频内、时内与跨帧注意力/循环模块，常再串联多帧维纳或 MVDR | 模型参数量与内存带宽需求高，多用于离线或高算力场景 |
| 窄带—跨带与流式状态空间 | **SpatialNet**（[Quan & Li, *TASLP*, 2024](https://doi.org/10.1109/TASLP.2024.3357036)）；McNet 及 Retention / Mamba 因果流式变体 | 窄带层独立提取空间线索、跨带层整合全频语义，逐步走向低延迟因果流式 | 需针对目标端侧 NPU 核算帧前瞻、缓存与跨几何校准成本 |

总体而言，全神经空谱架构摆脱了二阶平稳与秩一假设，在强混响与非高斯干扰下具有更高的上限，但也放弃了硬性无失真与 WNG 解析边界。因此面向工业远场语音识别与实时会议，跨阵列几何泛化、前瞻延迟与端侧 NPU 预算往往成为决定采用“混合解析波束”还是“全神经滤波”的关键门槛。

#### 从逐频信噪比到复数波形参考（含图 68）

承接上文的“同步秒表”直觉：GEV-BAN 虽能盲恢复各频点的幅频响度，却仍留着逐频任意相位 $e^{\mathrm{j}\varphi_c}$。将某频点权重乘非零复数 $c$ 时，因共轭内积，输出谱实际乘的是共轭 $c^*$（$\widetilde{\vec w}=c\vec w\implies\widetilde Y=c^*Y$）。

当 $|c|=1$ 时，逐频功率与逐频 SNR 分毫不差，但跨频不一致的相位旋转会毁掉时域波形——**而且这种跨频相位错位永远无法靠整体平移一个固定延迟 $\tau$ 来补偿**。以 $500\ \mathrm{Hz}$ 与 $1500\ \mathrm{Hz}$ 两个谐波为例：要让 $500\ \mathrm{Hz}$ 保持同相，平移量必须满足 $500\tau=l\in\mathbb Z$，这会自动锁死 $1500\tau=3l\in\mathbb Z$，根本不可能凑出反号所需的半周期或正交所需的四分之一周期（完整证明与听感样本见 [E05-15](#e05-15)）。

图 68 在无噪 $500\ \mathrm{Hz}+1500\ \mathrm{Hz}$ 双余弦（幅度各 $0.1$）上保持 $500\ \mathrm{Hz}$ 不动，仅将 $1500\ \mathrm{Hz}$ 权重分别乘 $-1$ 与 $+\mathrm{j}$，直接量化了这种“同功率、同 SNR 却彻底毁波形”的现象：

![图68：同功率的两频分量与参考波形](../figures/fig68_phase_reference.png)

**怎么读图 68**：`(a)` 展示同钟同增益解码波形，蓝色原相位参考在 $t=0$ 同相冲上 $+0.20$，红色**高频反号**波（权重乘 $-1$）从 $0$ 起步峰谷错开，绿色高频正交波（权重乘 $+\mathrm{j}$、输出乘 $-\mathrm{j}$）呈现不对称斜峰。`(b)` 提取 $1500\ \mathrm{Hz}$ 相对参考相角，分别为 $0^\circ$、$+180^\circ$ 与 $-90^\circ$，印证权重乘 $+\mathrm{j}$ 输出滞后 $90^\circ$ 的共轭律。

`(c)` 并排对比稳态平均功率与相对参考波形 MSE，给出三位小数标注：三种波形的平均功率均为 $0.010$，但相对参考的波形 MSE 分别为 $0.000$、$0.020$（$\mathrm{NMSE}=2$）与 $0.010$（$\mathrm{NMSE}=1$），图中 PCM 实测值与解析值吻合（量化后功率略有微小差别）。

因此只要已知可靠 RTF $\vec a$ 且 $g=\vec w^H\vec a\ne 0$，应除以共轭 $\vec w_{\mathrm{cal}}=\vec w/g^*$ 拉回零相参考——直接验算可得 $\vec w_{\mathrm{cal}}^H\vec a=(\vec w/g^*)^H\vec a=\frac{1}{(g^*)^*}\vec w^H\vec a=g/g=1$；若误除以未共轭的 $g$，响应反会变成 $g/g^*=e^{+\mathrm j 2\angle g}$，把相偏翻倍。此外，式(5-25)要求全通道共享标量掩码；若改做逐通道平方根掩码预滤波，通道幅度比会改变，掩码随帧变化时还可能抬高目标协方差的秩（见 [E05-12](#e05-12)）。

<a name="sec-5-9-2"></a>

#### 5.9.2 可执行基线与上线检查

本书[波束形成核心教学模块](../codes/chapters/ch05/core/beamforming.py)提供 DSB、球面相干矩阵、相对加载超指向/MVDR、LCMV、GSC 正交阻塞与单通道 Wiener 后滤的纯 NumPy 实现。模块统一约定 $Y=\vec w^H\vec x$ 与 STFT 轴序 `(通道, 频点, 帧)`，对接第 8 章 `(频点, 通道, 帧)` 接口前先调用 `swapaxes(0, 1)`，内部全部采用 `np.linalg.solve` 求解并拦截奇异或非厄米输入。

实时上线状态机应固定记录窗长、帧移、参考通道、遗忘因子与更新周期，持续监控条件数、$\mathrm{WNG}_{\mathrm{dB}}$ 与输出峰值，并在空掩码或双讲时平滑冻结或无咔嗒声退回 DSB。

复用第三方开源波束形成库时（接口差异汇总见[空间处理与追踪研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md)），上线前建议核对三处常见接口语义差异：

1. **核验 BAN 尺度与 RTF 归一化口径**：部分开源库的盲解析归一化省略了式(5-27)根号内的 $/M$ 因子（使输出幅度相差 $\sqrt M$ 倍），而部分 RTF 估计函数内部并未除以参考通道分量，调用方须自行完成参考归一并防范参考通道零点；
2. **核验 SDW-MWF 是否写死秩一迹简化**：一般满秩目标须按式(5-13)求解线性方程组 $(\mathbf R_{ss}+\mu\mathbf R_{nn})\vec w=\mathbf R_{ss}\vec e_r$；若底层函数用秩一迹分母 $\mu+\operatorname{tr}(\mathbf R_{nn}^{-1}\mathbf R_{ss})$ 替代，在强混响满秩声场下会产生系统性权重偏差（[E05-11](#e05-11) 给出精确反例）；
3. **区分语音增强波形输出与声学成像功率图**：球谐音频框架（如 `sound_field_analysis`、SAF）面向模态编码，声学成像库（如第 12 章的 Acoular DAMAS/CLEAN-SC）输出的是空间声功率热力图而非可播放增强语音，而实时通话库中的分位数噪声跟踪多为低复杂度近似而非完整 IMCRA/OM-LSA 复刻。

<a name="sec-5-10"></a>

### 5.10 波束形成算法总对比

先用一张**四列演进对照表**贯通本章最核心的五步主线（`DSB → MVDR → LCMV → GSC → SDW-MWF`），看清每一步究竟解决了前一代什么痛点、改了哪一行数学、又付出了什么代价：

| 演进阶段与解决的痛点 | 核心数学改动 | 处理后获得的新能力 | 直观物理画面与代价 |
|---|---|---|---|
| **DSB**（起步：先对齐再叠加） | $\vec w=\vec a/M$，仅补偿传播时差 | 达到白噪声增益理论上限 $G_{\mathrm{WNG}}=M$，零收敛延迟 | 像固定手电筒，低频变宽且无法针对未知强干扰挖零陷 |
| **→ MVDR**（痛点：压不住强定向干扰） | 引入 $\mathbf R_{nn}^{-1}$ 在 $\vec w^H\vec a=1$ 下极小化 $\vec w^H\mathbf R_{nn}\vec w$ | 先白化有色干扰再匹配目标，自动在干扰方向挖深零陷 | 导向失配或目标漏进 $\hat{\mathbf R}_{nn}$ 会触发目标自消，需对角加载兜稳 |
| **→ LCMV**（痛点：单约束控不住多方向/主瓣平坦） | 标量约束升为多列矩阵 $\mathbf C^H\vec w=\vec f$ | 同时钉死目标、硬零陷、零导数平坦或双耳方向复比 | 每加 1 条约束耗 1 个复自由度，剩余 $M-K_c$ 维才用于压噪 |
| **→ GSC**（痛点：矩阵求逆难做低延迟在线跟踪） | 拆为固定主支路 $\vec w_q$ + 阻塞阵 $\mathbf B$ 下支路无约束 $\vec h$ | 零空间内直接跑 NLMS/RLS 在线追踪，稳态与 LCMV/MVDR 等价 | 目标一旦漏进下支路就会迅速自消，必须配合 SPP 冻结与 ABM |
| **→ SDW-MWF**（痛点：极低信噪比硬保真导致残噪过高） | 改极小化 $J_s+\mu J_n$，无需显式导向矢量 | 秩一下化为 MVDR 串联单通道维纳后滤 $G_\mu$，按 $\mu$ 连续调音 | 以可控轻微语音衰减换更低总均方误差，满秩混响下须解全矩阵式(5-13) |

下表进一步将全章十种代表性方法从优化准则、统计先验、目标保真、相位与流式延迟、主要失败模式及计算量六个维度统一对比：

| 方法 | 优化目标或固定规则 | 需要先验/统计量 | 目标保持条件 | 相位保真与流式延迟 | 主要失败模式 | 主要计算 |
|---|---|---|---|---|---|---|
| DSB | 导向后等权平均 | 导向矢量或时延 | 导向匹配 | 线性相位保真；零收敛延迟 | 分辨率低、混叠、导向误差 | 延迟/相移与求和 |
| 超指向 | 弥散场下最大化 DI | 几何与 $\mathbf\Gamma$ | 模型与单位响应准确 | 精确保相；可离线预计算权重 | 低频 WNG 恶化、阵元失配 | 每频点线性求解 |
| DMA | 小间距差分合成梯度图 | 间距、内部延迟、均衡 | $\kappa d\ll 1$ 与气密标定 | 一阶 $+90^\circ$ 可均衡；亚毫秒低延迟 | 自噪声与垫圈漏气放大 | 时域延迟、短 FIR |
| MVDR | 无失真下最小输出噪声 | 纯噪声 $\mathbf R_{nn}$、导向/RTF | 约束等于真实 RTF | 保参考麦相位；需滑窗/递推延迟 | 协方差误差、目标泄漏、失配 | SCM 估计与求解 |
| LCMV | 多约束下最小输出功率 | SCM、约束阵 $\mathbf C,\vec f$ | 约束模型匹配可行 | 可控多方向复相位；同 MVDR | 约束耗尽自由度、失配 | MVDR + 小阵求逆 |
| GSC | 零空间无约束自适应对消 | 固定支路、阻塞阵 $\mathbf B$ | 精确阻塞无泄漏 | 线性约束保相；时域可低延迟 | 目标泄漏进下支路自消 | 阻塞变换 + NLMS |
| MWF | 最小化参考目标 MSE | $\mathbf R_{ss},\mathbf R_{nn}$、参考麦 | 允许目标轻微衰减 | 秩一实缩放保相；同 MVDR | 统计失配、参考麦选错 | 二阶矩与线性求解 |
| SDW-MWF | 最小化 $J_s+\mu J_n$ | $\mathbf R_{ss},\mathbf R_{nn}$、$\mu>0$ | $\mu$ 连续折中失真 | 秩一实缩放保相；同 MVDR | 统计失配、$\mu$ 设定不当 | 二阶矩与线性求解 |
| 掩码 + MVDR/GEV | 网络估 SCM，解析层求权 | 多通道谱与训练掩码 | CW/Souden 保相；GEV-BAN 留相偏 | 批处理高延迟，因果流式中等延迟 | 掩码泄漏、域外阵列失配 | 网络推理 + 求解 |
| 端到端全神经滤波 | 损失驱动直接输出复谱/波形 | 训练数据与固定几何 | 由损失决定，无硬保证 | 复谱/时域网络直接建模相位；视帧前瞻 | 域外几何泛化、NPU 开销 | 深度网络前向推理 |

**工程选型三台阶**：第一台阶（DSB/超指向/DMA）纯几何无收敛延迟，按孔径与 WNG 余量取舍；第二台阶（MVDR/LCMV/GSC/MWF/SDW-MWF）靠在线二阶统计追打未知干扰，首要工程约束是防止目标泄漏；第三台阶（掩码解析混合 / 全神经空谱滤波）解决非平稳干扰与重叠语音下的统计估计难题，工业高可靠远场识别与会议仍广泛首选“因果掩码 + CW/Souden MVDR + WNG 保护”。

以参考麦 $\vec e_r$ 为基准，线性波束的**噪声降低量**定义为

$$\mathrm{NR}_{\mathrm{ref}}=10\log_{10}\frac{\vec e_r^H\mathbf R_{nn}\vec e_r}{\vec w^H\mathbf R_{nn}\vec w}.\tag{5-28}$$

汇报 $\mathrm{NR}_{\mathrm{ref}}$ 时应同时给出真实目标增益 $20\log_{10}|\vec w^H\vec a_{\mathrm{true}}|$ 与输出 SINR，防止靠整体缩小权重虚抬降噪分贝。

#### 同输入算例：零陷、WNG 与目标损伤

取四麦 ULA，阵元坐标为 $x=[0,0.04,0.08,0.12]\ \mathrm{m}$，声速 $c=343\ \mathrm{m/s}$，频率 $f=2\ \mathrm{kHz}$。名义设计指向 $0^\circ$、**真实目标偏至 $10^\circ$**（功率 $1$），点干扰位于 $40^\circ$（功率 $10$），单麦白噪方差 $1$，单麦输入 SINR 约 $-10.41\ \mathrm{dB}$。

四种方法共享精确 $\mathbf R_{in}=10\vec a_{40}\vec a_{40}^H+\mathbf I$ 与名义 $\vec a_0$，其中 LCMV 增加 $40^\circ$ 硬零陷，加载 MVDR 按式(5-10)取 $\alpha_{\mathrm{dl}}=1$ 并代回未加载 $\mathbf R_{in}$ 统一评分（复算入口见[同输入波束对照示例](../codes/chapters/ch05/beamformer_common_input_demo.py)）：

$$\begin{aligned}
P_s&=|\vec w^H\vec a_{10}|^2,\qquad
P_i=10|\vec w^H\vec a_{40}|^2,\\
P_{in}&=P_i+\|\vec w\|_2^2,\qquad
\mathrm{SINR}_{\mathrm{out}}=10\log_{10}(P_s/P_{in}).
\end{aligned}\tag{5-29}$$

| 方法 | 真实目标增益（dB） | 干扰幅度响应 $\lvert\vec w^H\vec a_{40}\rvert$ | 名义 WNG（dB） | 输出 SINR（dB） |
|---|---:|---:|---:|---:|
| DSB | $-0.35$ | $0.5241$ | $6.02$ | $-5.12$ |
| MVDR | $-1.90$ | $0.0175$ | $4.70$ | $2.76$ |
| 加载 MVDR（$\alpha_{\mathrm{dl}}=1$） | $-1.46$ | $0.1534$ | $5.27$ | $1.28$ |
| LCMV（$40^\circ$ 零陷） | $-1.96$ | $0$（解析约束） | $4.63$ | $2.66$ |

四组数字浓缩了全章核心权衡：MVDR 将输出 SINR 提升超 $13\ \mathrm{dB}$ 至 $+2.76\ \mathrm{dB}$，但陡峭主瓣使 $10^\circ$ 失配目标衰减 $1.90\ \mathrm{dB}$；LCMV 硬置零多耗了白噪与目标余量，输出 SINR（$2.66\ \mathrm{dB}$）反略逊于 MVDR；加载 MVDR 换回更高 WNG（$5.27\ \mathrm{dB}$）与更轻目标损伤（$-1.46\ \mathrm{dB}$），代价是干扰零陷变浅。

<a name="sec-5-10-1"></a>

#### 5.10.1 延伸阅读：Kumatani 等的远场语音阵列处理综述

推荐精读 Kumatani、McDonough 与 Raj 的综述（*IEEE SPM*, 2012, 29(6):127–140，[DOI](https://doi.org/10.1109/MSP.2012.2205285)，[托管 PDF](https://course.ece.cmu.edu/~ece792/handouts/KumataniEtAl12.pdf)）。该文表 4、5 报告了 $T_{60}\approx 525\ \mathrm{ms}$ 房间重放 TIMIT 语料（$37$ 人 $3241$ 词）在声学模型自适应后第 4 次解码的结果，生动印证了 §5.3 与 §5.8 的物理结论。

具体而言，直径仅 $8.4\ \mathrm{cm}$ 的 $32$ 麦 Eigenmike 刚性球阵采用球谐超指向，在 $28^\circ$ 与 $68^\circ$ 的识别 WER 稳稳维持在 $10.2\%$ 与 $9.7\%$，优于同阵 DSB 的 $12.0\%/13.5\%$；而 $1.26\ \mathrm{m}$ 的 $64$ 麦大线阵虽在 $28^\circ$ 达到 $9.3\%$，一到近端射 $68^\circ$ 就因投影孔径缩水退化至 $12.8\%$。同时需要注意，前端客观 SNR 提升并不自动等价于后端 ASR 识别率改善，前后端应联合验收。

> **本章小结**：DSB 守住白噪声增益上限 $M$；超指向与 DMA 在低频拿 WNG 换取指向性并受制于气密配对；MVDR/MPDR、LCMV、Frost 与 GSC 从不同结构求解约束最小方差，SDW-MWF 以加权 MSE 统一空间与频谱权衡；MCRA、LSA 与 OM-LSA 负责抑制残余底噪；刚性球谐域赋予三维全向转向；掩码统计（CS/CW/Souden/GEV）与全神经空谱滤波把波束形成推向强混响非平稳场景。验收任何波束形成器，都应同时汇报目标失真、$\mathrm{WNG}_{\mathrm{dB}}$、噪声抑制量、延迟与下游任务指标。

<a name="sec-5-11"></a>

### 5.11 本章练习

本节汇集全章 20 道可复算练习（`E05-01`～`E05-20`），各题保持原有编号与锚点不变。对应复算入口分为五组：`E05-01`～`E05-02` 见[空间约束练习集](../codes/chapters/ch00/cross_chapter/exercises_spatial.py)，`E05-03` 见[空间精度练习集](../codes/chapters/ch00/cross_chapter/spatial_precision_exercises.py)，`E05-04` 见[空间模型练习集](../codes/chapters/ch00/cross_chapter/spatial_model_exercises.py)，`E05-05`～`E05-17` 统一见[第 5 章实验总入口](../codes/chapters/ch05/chapter05_experiments.py)，`E05-18`～`E05-20` 见[双耳波束示例](../codes/chapters/ch05/examples/binaural_beamforming_demo.py)（完整命令行见[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)）。

下表按学习进阶将全部 20 题分为三级，初学可先完成基础巩固与核心推导两级，再按专题选做星标进阶题：

| 层级 | 建议题号 | 核心主题与对应小节 |
|---|---|---|
| **基础巩固** | [E05-01](#e05-01)～[E05-04](#e05-04)、[E05-16](#e05-16) | 复约束共轭（§5.5）、MVDR 零点漂移与 WNG 误差界（§5.4）、最小对角加载（§5.4）、一阶 DMA 低频 WNG 与垫圈漏气（§5.3.1） |
| **核心推导** | [E05-05](#e05-05)～[E05-08](#e05-08)、[E05-10](#e05-10)、[E05-11](#e05-11)、[E05-15](#e05-15) | GSC 零空间等价与冻结（§5.6）、Frost 投影（§5.5.2）、后置滤波（§5.7）、MPDR 自消（§5.4）、GEV/Souden/MWF 统一与跨频相位畸变（§5.9） |
| **★ 进阶与跨章延伸** | [E05-09](#e05-09)、[E05-12](#e05-12)～[E05-14](#e05-14)、[E05-17](#e05-17)～[E05-20](#e05-20) | 一阶球谐四面体采样（§5.8）、掩码非负性与秩跳变（§5.9）、SOCP 范数球最坏约束（§5.4.1）、导数约束双音 MSE（§5.5）、平面阵克罗内克分解（§5.5）、双耳 BMVDR/BLCMV 线索（§5.5） |

> **跨章联动练习**：本章推导与以下三道前章练习互为印证，建议对照完成——
>
> - [第 1 章 E01-11](01_problem-definition.md#e01-11)：MEMS 与 ECM 麦克风的 $1/f^3$ 差分底噪预算反转（衔接 §5.3.1）；
> - [第 2 章 E02-19](02_basics-signal-model.md#e02-19)：3D 球面与 2D 柱面弥散相干失配对超指向权重的影响（衔接 §5.1、§5.3）；
> - [第 3 章 E03-17](03_array-geometry.md#e03-17)：刚性球体散射在低频带来的 $1.5\times$ 等效孔径增益（衔接 §5.8）。

<a id="e05-01"></a>

#### E05-01：复数约束为何要先取共轭？

取 $\mathbf R_{nn}=\mathbf I_2$、约束矩阵 $\mathbf C=\mathbf I_2$，希望波束对两列基向量的实际输出复响应 $\vec w^H\mathbf C$ 恰好等于 $[1,\ +\mathrm{j}]$。分别计算将 $[1,\ +\mathrm{j}]^\top$ 原样作为 $\vec f$ 传入式(5-11)与先取共轭 $[1,\ -\mathrm{j}]^\top$ 传入时的权重及实际输出响应。

**参考答案**：因 $\mathbf C=\mathbf I_2$，式(5-11)直接得 $\vec w=\vec f$。若原样传入 $[1,+\mathrm{j}]^\top$，按 $y=\vec w^H\vec x$ 算出的实际输出响应为 $\vec w^H\mathbf C=[1,-\mathrm{j}]$，虚部反号；唯有先取共轭传入 $\vec f=[1,-\mathrm{j}]^\top$，实际输出响应才准确等于 $[1,+\mathrm{j}]$。编写双耳 BLCMV 或复 RTF 约束单元测试时应包含非实数约束值以防漏写共轭。

<a id="e05-02"></a>

#### E05-02：干扰方向的抑制为何不等于精确零陷？

沿用算例 5-2 半波长双麦：目标 $0^\circ$ 导向为 $\vec a_0=[1,1]^\top$，干扰 $30^\circ$ 导向为 $\vec a_i=[1,+\mathrm{j}]^\top$，单麦白噪方差为 $1$。设线性干噪比 $\beta>0$，即 $\mathbf R_{nn}=\beta\vec a_i\vec a_i^H+\mathbf I_2$，推导一般 $\beta$ 下的 MVDR 权重、$30^\circ$ 干扰复响应及 $[-90^\circ,90^\circ]$ 内精确零点随 $\beta=1,10,100$ 的漂移轨迹。

**参考答案**：展开协方差 $\mathbf R_{nn}=\begin{bmatrix}1+\beta&-\mathrm j\beta\\+\mathrm j\beta&1+\beta\end{bmatrix}$，行列式 $\det\mathbf R_{nn}=1+2\beta$，故 $\mathbf R_{nn}^{-1}\vec a_0=\frac{1}{1+2\beta}[1+\beta+\mathrm j\beta,\,1+\beta-\mathrm j\beta]^\top$、$q=\frac{2(1+\beta)}{1+2\beta}$。

两式相除约去 $1+2\beta$，记 $\gamma_\beta=\frac{\beta}{2(\beta+1)}$ 得 $\vec w(\beta)=[1/2+\mathrm{j}\gamma_\beta,\ 1/2-\mathrm{j}\gamma_\beta]^\top$，干扰响应 $B(30^\circ)=w_1^*+\mathrm j w_2^*=\frac{1+\mathrm{j}}{2(\beta+1)}\ne 0$。

令 $w_1^*+w_2^*e^{\mathrm{j}\pi\sin\theta}=0$ 得 $e^{\mathrm j\pi\sin\theta}=-w_1^*/w_2^*=e^{\mathrm j(\pi-2\arctan 2\gamma_\beta)}$，即精确零点 $\theta_{\mathrm{null}}=\arcsin\!\big(1-\frac{2}{\pi}\arctan\frac{\beta}{\beta+1}\big)$：

| 线性干噪比 $\beta$ | $30^\circ$ 干扰幅度响应（dB） | 真实精确零点位置 $\theta_{\mathrm{null}}$ |
|---:|---:|---:|
| $1$ | $-9.03$ | $44.82^\circ$ |
| $10$ | $-23.84$ | $32.03^\circ$ |
| $100$ | $-43.10$ | $30.21^\circ$ |

低干噪比时 MVDR 优先保白噪声余量，零点偏在 $44.82^\circ$；随 $\beta\to\infty$ 零点渐近移向 $30^\circ$ 并收敛为 LCMV 硬零陷。

<a id="e05-03"></a>

#### E05-03：白噪声增益如何限制最坏导向误差？

双麦名义导向 $\vec a_0=[1,1]^\top$，对比等权平均 $\vec w_A=[0.5,0.5]^\top$ 与差分权重 $\vec w_B=[2,-1]^\top$。若真实导向满足 $\|\vec a_{\mathrm{true}}-\vec a_0\|_2\le\epsilon_a=0.02$，推导复响应偏差 $|\vec w^H\vec a_{\mathrm{true}}-1|$ 的精确上界，并构造达到上界的最坏扰动向量。

**参考答案**：由 $\vec w^H\vec a_0=1$ 与柯西—施瓦茨不等式得 $|\vec w^H\vec e|\le\epsilon_a\|\vec w\|_2=\epsilon_a/\sqrt{G_{\mathrm{WNG}}}$，最坏幅度下界为 $\max(0,1-\epsilon_a/\sqrt{G_{\mathrm{WNG}}})$，且当且仅当取反共线扰动 $\vec e_{\mathrm{worst}}=-\epsilon_a\vec w/\|\vec w\|_2$ 时取等号：

| 权重 | 线性 WNG | WNG（dB） | 复响应误差上界 | 响应幅度下界 | 最坏扰动 $\vec e_{\mathrm{worst}}$ |
|---|---:|---:|---:|---:|---|
| $\vec w_A=[0.5,0.5]^\top$ | $2.0$ | $3.0103$ | $0.014142$ | $0.985858$ | $[-0.014142,$ $-0.014142]^\top$ |
| $\vec w_B=[2,-1]^\top$ | $0.2$ | $-6.9897$ | $0.044721$ | $0.955279$ | $[-0.017889,$ $+0.008944]^\top$ |

$G_{\mathrm{WNG}}$ 不仅是抗电子底噪的指标，更是波束对流形失配敏感度的精确几何标尺。

<a id="e05-04"></a>

#### E05-04：给定白噪声增益要求，加载量至少应取多少？

双麦名义目标 $\vec a=[1,1]^\top$、干扰 $\vec b=[1,+\mathrm{j}]^\top$，未加载协方差 $\mathbf R_{nn}=\mathbf I_2+10\vec b\vec b^H=\begin{bmatrix}11&-10\mathrm{j}\\+10\mathrm{j}&11\end{bmatrix}$，施加绝对加载 $\mathbf R_\varepsilon=\mathbf R_{nn}+\varepsilon\mathbf I_2$（$\varepsilon\ge 0$）。

若硬件规格要求线性白噪声增益 $G_{\mathrm{WNG}}\ge 1.6$（$2.0412\ \mathrm{dB}$），解析求出最小绝对加载量 $\varepsilon^\star$、对应式(5-10)的相对加载系数 $\alpha_{\mathrm{dl}}^\star$，以及在未加载原始协方差下的干扰代价。

**参考答案**：记 $h=11+\varepsilon$，有 $\mathbf R_\varepsilon=\begin{bmatrix}h&-10\mathrm j\\+10\mathrm j&h\end{bmatrix}$、$\det\mathbf R_\varepsilon=h^2-100$，得 $\mathbf R_\varepsilon^{-1}\vec a=\frac{1}{h^2-100}[h+10\mathrm j,\,h-10\mathrm j]^\top$ 与 $q=\frac{2h}{h^2-100}$。代入式(5-9)约去行列式并算 $\|\vec w_\varepsilon\|_2^2=1/2+50/h^2$，得闭式解：

$$\begin{aligned}
\vec w_\varepsilon&=\big[\tfrac12+5\mathrm{j}/h,\ \tfrac12-5\mathrm{j}/h\big]^\top,\\
G_{\mathrm{WNG}}(\varepsilon)&=\frac{1}{1/2+50/(11+\varepsilon)^2}.
\end{aligned}\tag{5-30}$$

要求 $\|\vec w_\varepsilon\|_2^2\le 1/1.6=5/8\iff 50/h^2\le 1/8\iff h^2\ge 400\iff h\ge 20$，故最小绝对加载量 $\varepsilon^\star=20-11=9$。因 $\operatorname{tr}(\mathbf R_{nn})/2=11$，相对加载 $\alpha_{\mathrm{dl}}^\star=9/11\approx 0.818182$，下表四组加载均代回未加载 $\mathbf R_{nn}$ 核算：

| 绝对加载 $\varepsilon$ | 相对加载 $\alpha_{\mathrm{dl}}=\varepsilon/11$ | 线性 WNG | 干扰功率增益 $\lvert\vec w^H\vec b\rvert^2$ | 原协方差输出噪声功率 |
|---:|---:|---:|---:|---:|
| $0$ | $0.000000$ | $1.095023$ | $0.004132$ | $0.954545$ |
| $9$ | $0.818182$ | $1.600000$ | $0.125000$ | $1.875000$ |
| $11$ | $1.000000$ | $1.657534$ | $0.148760$ | $2.090909$ |
| $20$ | $1.818182$ | $1.811499$ | $0.229448$ | $2.846514$ |

当 $\varepsilon\to\infty$ 时 $G_{\mathrm{WNG}}\to 2$，若误设指标 $G_{\mathrm{WNG}}\ge 2.1$ 则严格无解。

<a id="e05-05"></a>

#### E05-05：GSC 零空间等价 LCMV 与单快拍／相干相消边界

分两部分核验 GSC 的代数等价与统计边界：

1. **非正交阻塞阵的零空间等价性**：三麦目标 $\vec a=\vec 1$，$\mathbf R_{nn}=\operatorname{diag}(1,2,4)$，取 $\vec w_q=\vec 1/3$ 与非正交阻塞阵 $\mathbf B=\begin{bmatrix}1&1\\-1&0\\0&-1\end{bmatrix}$。求维纳最优 $\vec h_{\mathrm{opt}}$ 并验证合成权重与 MVDR/LCMV 相等；再随意改填 $\vec h=[1+2\mathrm{j},-3\mathrm{j}]^\top$ 检验目标响应。
2. **单快拍清零与相关干扰相消**：在算例 5-3 单帧（$s=i=1$）上对比总体传递比 $h_{\mathrm{opt}}$ 与令单帧 $|e|^2=0$ 的 $h_{\mathrm{single}}=(d/u)^*$；再设正交模型 $\vec a=[1,1]^\top,\ \vec b=\mathbf B=[1,-1]^\top,\ \mathbb{E}[|s|^2]=\mathbb{E}[|i|^2]=1,\ \mathbb{E}[is^*]=\rho\in[0,1]$，求总体最优 $h_{\mathrm{opt}}$ 与输出总功率 $\mathbb{E}[|e|^2]$。

**参考答案**：

1. $\mathbf B^H\vec a=\vec 0$ 保证对任意 $\vec h$（含 $[1+2\mathrm{j},-3\mathrm{j}]^\top$）恒有 $\vec w^H\vec a=1$。直接乘出 $\mathbf R_{uu}=\mathbf B^H\mathbf R_{nn}\mathbf B=\begin{bmatrix}3&1\\1&5\end{bmatrix}$（$\det=14$）与 $\vec r_{ud}=\mathbf B^H\mathbf R_{nn}\vec w_q=[-1/3,-1]^\top$，求逆解得 $\vec h_{\mathrm{opt}}=\frac{1}{14}\begin{bmatrix}5&-1\\-1&3\end{bmatrix}\begin{bmatrix}-1/3\\-1\end{bmatrix}=[-1/21,\,-4/21]^\top$，合成权重 $\vec w=\vec w_q-\mathbf B\vec h_{\mathrm{opt}}=[4/7,\,2/7,\,1/7]^\top$（输出噪声 $4/7$），与式(5-9)完全一致，可见 $\mathbf B$ 只需满列秩张满零空间而不必正交。
2. 算例 5-3 单帧强令 $e=0$ 得 $h_{\mathrm{single}}\approx 0.5-0.213610\mathrm{j}$，利用该帧偶发相位把目标与干扰同归于尽；在相关干扰模型下，$d=s,\ u=2i$，得 $\mathbb E[|u|^2]=4$、$\mathbb E[ud^*]=2\mathbb E[is^*]=2\rho$，式(5-17)给出 $h_{\mathrm{opt}}=2\rho/4=\rho/2$、$e=s-\rho i$、$\mathbb{E}[|e|^2]=1-2\rho^2+\rho^2=1-\rho^2$。当 $\rho=1$（完全相干早反射 $i=s$）时，虽仍满足 $\vec w^H\vec a=1$，但等效权重在镜像方向打出 $-1$ 响应使输出归零，证实无门控 GSC 会把相干早反射与直达声一起抵消。

<a id="e05-06"></a>

#### E05-06：Frost 的一次投影究竟修正了什么？

双麦两抽头（$M=2,J=2$）时域 Frost 波束形成器，按“当前两路、前一时刻两路”排列，取 §5.5.2 块对角约束阵 $\mathbf C=\mathbf I_2\otimes\vec 1_2$、$\vec f=[1,0]^\top$、初值 $\vec w_0=[0.5,0.5,0,0]^\top$、输入 $\vec x=[1,3,2,0]^\top$、步长 $\mu_{\mathrm{step}}=0.1$，对比一步无约束 LMS 与式(5-15) Frost 投影结果。

再另取复约束列 $\mathbf C=[1,+\mathrm{j},0]^\top,\ f=1,\ \vec w_0=\mathbf C/2,\ \vec x=[1,2\mathrm{j},1-\mathrm{j}]^\top$ 核验复共轭投影。

**参考答案**：实数情形当前输出 $y=2$，无约束 LMS 得 $\vec v=[0.3,-0.1,-0.4,0]^\top$（两抽头和分别为 $0.2,-0.4$，破坏约束）；经 $\mathbf P=\mathbf I_4-\frac{1}{2}\mathbf C\mathbf C^\top$ 投影并加回 $\vec w_q=\vec w_0$ 得 $\vec w_1=[0.7,\,0.3,\,-0.2,\,0.2]^\top$，精确恢复 $\mathbf C^\top\vec w_1=[1,0]^\top$。

复数情形输出 $y=1.5$，无约束中间向量 $\vec v=[0.35,0.2\mathrm{j},-0.15+0.15\mathrm{j}]^\top$（$\mathbf C^H\vec v=0.55$），投影加回得 $\vec w_1=[0.575,\,0.425\mathrm{j},\,-0.15+0.15\mathrm{j}]^\top$，精确满足 $\mathbf C^H\vec w_1=1$。

<a id="e05-07"></a>

#### E05-07：Zelinski 非负恒等式、McCowan 相干边界与 OM-LSA 概率增益组合

分三问剖析 §5.7 多通道后置滤波噪声估计与概率增益组合的代数性质与数值边界：

1. **Zelinski 非负性与失配偏差**：给定三麦三快拍 $\mathbf X=\begin{bmatrix}1&\mathrm{j}&2\\2\mathrm{j}&1&0\\-1&2&\mathrm{j}\end{bmatrix}$、$\mathbf\Phi=\frac{1}{3}\mathbf X\mathbf X^H$，求式(5-19)的 $\hat\phi_{n,\mathrm{in}}=A-C$，证明其恒等于成对通道差分均方的平均值（故必然非负），再构造无噪双麦失配反例 $[1,0.8]^\top$ 与 $[1,+\mathrm{j}]^\top$ 检验其有偏性。
2. **McCowan 相干修正与 $\rho\to 1$ 放大**：双麦对齐模型满足 $A=\phi_s+\sigma_n^2,\ C=\phi_s+\rho\sigma_n^2$（已知弥散相干 $\rho$）。反解 $(\sigma_n^2,\phi_s)$，在 $\phi_s=3,\sigma_n^2=1,\rho=0.3$ 上计算准确等权输出端 Wiener 增益，并比较互谱产生 $+0.01$ 扰动时 $\rho=0.3$ 与 $\rho=0.99$ 的噪声估计误差。
3. **OM-LSA 贝叶斯后验与几何／算术增益对比**：沿用 §5.7.2 式(5-23)与图 51 设定，取线性先验信噪比 $\xi=3$、后验信噪比 $\gamma=4$、给定条件增益 $G_{H_1}=0.8$ 与地板 $G_{\min}=0.1$，对四组先验无语音概率 $q_0\in\{0.5,\,0.2,\,0,\,1\}$ 分别计算语音存在后验 $p_s$、OM-LSA 几何组合增益 $G_{\mathrm{geo}}=G_{H_1}^{p_s}G_{\min}^{1-p_s}$ 与同权重算术混合 $G_{\mathrm{arith}}=p_s G_{H_1}+(1-p_s)G_{\min}$，并结合 AM–GM 不等式说明退化端点与内部区间的差异。

**参考答案**：

1. 自谱均值 $A=(2+5/3+2)/3=17/9$，互谱实部均值 $C=(0-1/3+2/3)/3=1/9$，得 $\hat\phi_{n,\mathrm{in}}=16/9$。将全部 $M(M-1)/2$ 对差分均方展开求和（每支麦的自谱 $\Phi_{ii}$ 恰好与其余 $M-1$ 支麦各配对一次）：

    $$\begin{aligned}
    &\sum_{1\le i<j\le M}\hat{\mathbb E}[|x_i-x_j|^2]\\
    &\quad=\sum_{1\le i<j\le M}\bigl(\Phi_{ii}+\Phi_{jj}-2\operatorname{Re}\Phi_{ij}\bigr)\\
    &\quad=(M-1)\sum_{i=1}^M\Phi_{ii}
      -2\sum_{1\le i<j\le M}\operatorname{Re}\Phi_{ij}\\
    &\quad=M(M-1)(A-C).
    \end{aligned}$$

    两边除以 $M(M-1)$ 得 $A-C=\frac{1}{M(M-1)}\sum_{i<j}\hat{\mathbb{E}}[\lvert x_i-x_j\rvert^2]\ge 0$（本题三对差分均方为 $11/3,14/3,7/3$，除以 $6$ 恰为 $16/9$），保证同权平滑下非负；但无噪失配 $[1,0.8]^\top$ 与未对齐 $[1,+\mathrm{j}]^\top$ 分别产生虚假噪声估计 $0.02$ 与 $1$。

2. 联立消元得 $\sigma_n^2=\frac{A-C}{1-\rho}$、$\phi_s=\frac{C-\rho A}{1-\rho}$。代入 $\rho=0.3$（$A=4,C=3.3$）精准还原 $\sigma_n^2=1,\phi_s=3$，等权输出噪声 $(1+0.3)/2=0.65$，输出 Wiener 增益 $3/3.65=60/73\approx 0.8219$。互谱扰动 $+0.01$ 造成 $\Delta\widehat{\sigma_n^2}=-0.01/(1-\rho)$：$\rho=0.3$ 时仅 $-0.0143$，而 $\rho=0.99$ 时放大 $100$ 倍达 $-1.0$（噪声估计直接归零）；$\rho=1$ 时方程退化不可辨识。
3. 组合变量 $\nu=\gamma\xi/(1+\xi)=3$，似然比 $\Lambda=(1+\xi)e^{-\nu}=4e^{-3}\approx 0.199148$。代回式(5-23)得下表结果，可由本章实验脚本的概率组合核验函数复算（直接给定 $G_{H_1}=0.8$ 以隔离概率组合，不含完整 LSA 积分或 MCRA 递推）：

| 先验无语音概率 $q_0$ | 语音存在后验 $p_s$ | OM-LSA 几何增益 $G_{\mathrm{geo}}$ | 同权重算术混合 $G_{\mathrm{arith}}$ |
|---:|---:|---:|---:|
| $0.5$ | $0.833925$ | $0.566382$ | $0.683748$ |
| $0.2$ | $0.952574$ | $0.724870$ | $0.766802$ |
| $0$ | $1.000000$ | $0.800000$ | $0.800000$ |
| $1$ | $0.000000$ | $0.100000$ | $0.100000$ |

由加权 AM–GM 不等式，在内部区间 $0<p_s<1$（如 $q_0=0.5,0.2$）恒有严格不等式 $G_{\mathrm{geo}}<G_{\mathrm{arith}}$，使过渡区增益更柔和地向地板 $G_{\min}$ 收拢以抑制音乐噪声；仅在退化先验端点 $q_0=0$（$p_s=1$）与 $q_0=1$（$p_s=0$）处两者相等，分别锁死为 $G_{H_1}=0.8$ 与 $G_{\min}=0.1$。

<a id="e05-08"></a>

#### E05-08：MPDR 协方差混入目标为何在导向失配时触发自消？

设真实空间白噪声为 $\mathbf I_2$，约束固定为 $\vec a=[1,1]^\top$，按 §5.4 MPDR 形式把含目标矩阵 $\mathbf I_2+\eta\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H$（目标信噪比 $\eta\in\{0,1,10,100\}$）代入式(5-9)。对比导向精确匹配（$\vec a_{\mathrm{true}}=\vec a$）与失配（$\vec a_{\mathrm{true}}=\vec b=[1,+\mathrm{j}]^\top$）两种情形下的权重、真实目标响应与输出白噪声功率。

**参考答案**：匹配时目标功率对可行权重仅平移常数 $\eta$，权重恒为 DSB $[0.5,0.5]^\top$，白噪声功率恒为 $0.5$。失配时矩阵变为 $\mathbf I_2+\eta\vec b\vec b^H$，与 E05-02 干扰模型代数完全同构：$\vec w(\eta)=[1/2+\mathrm{j}\frac{\eta}{2(\eta+1)},\ 1/2-\mathrm{j}\frac{\eta}{2(\eta+1)}]^\top$，真实目标复响应 $\vec w^H\vec b=\frac{1+\mathrm{j}}{2(\eta+1)}$：

| 目标信噪比 $\eta$ | 真实目标复响应 $\vec w^H\vec b$ | 真实白噪声输出功率 $\lVert\vec w\rVert_2^2$ |
|---:|---:|---:|
| $0$ | $0.5+0.5\mathrm{j}$ | $0.500000$ |
| $1$ | $0.25+0.25\mathrm{j}$ | $0.625000$ |
| $10$ | $(1+\mathrm{j})/22$ | $0.913223$ |
| $100$ | $(1+\mathrm{j})/202$ | $0.990148$ |

输入信噪比越高（$\eta=100$），MPDR 导致的失配目标自消越严重（衰减超 $43\ \mathrm{dB}$），同时白噪声反升近一倍。

<a id="e05-09"></a>

#### E05-09：四支麦克风为何未必能采样四个一阶球谐模式？

选用与式(5-24) $l=0,1$ 张成相同四维空间的未归一化实基 $[1,x,y,z]$，对比“赤道均匀四点”$(\pm 1,0,0),(0,\pm 1,0)$ 与“正四面体四顶点”$\frac{1}{\sqrt 3}(\pm 1,\pm 1,\pm 1)$（偶次负号）的 $4\times 4$ 采样矩阵 $\mathbf A$ 的 Gram 矩阵、秩、奇异值与条件数。

**参考答案**：赤道四点全部 $z=0$，第 $4$ 列全零，$\mathbf A_{\mathrm{eq}}^\top\mathbf A_{\mathrm{eq}}=\operatorname{diag}(4,2,2,0)$，奇异值 $[2,\sqrt 2,\sqrt 2,0]$，秩仅 $3$（条件数无穷大），存在彻底的垂直偶极盲区。

正四面体四顶点满秩 $4$，$\mathbf A_{\mathrm{tet}}^\top\mathbf A_{\mathrm{tet}}=\operatorname{diag}(4,4/3,4/3,4/3)$，奇异值 $[2,2/\sqrt 3,2/\sqrt 3,2/\sqrt 3]$，在此实基尺度下条件数为 $\sqrt 3$；若按式(5-24)标准正交球谐基缩放则条件数达最优值 $1$。这正是 FOA 胶囊阵列普遍采用正四面体布局的几何原因（衔接[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)）。

<a id="e05-10"></a>

#### E05-10：逐样本更新的 GSC 为什么需要冻结目标泄漏？

在 $16\ \mathrm{kHz}$、$2\ \mathrm{s}$（$32000$ 点）时域 GSC 链路中：目标 $s[n]$ 仅在 $[0.6,2.0)\ \mathrm{s}$ 发声，干扰 $i[n]$ 仅在 $[0,0.5)\ \mathrm{s}$ 发声；麦 2 存在 $4\%$ 目标增益负偏差，使 $d=0.98s+0.75i$、阻塞输出 $u=0.02s+0.25i$。

按式(5-18)逐样本执行实数 NLMS（初值 $h=0,\ \mu_{\mathrm{step}}=0.1,\ \varepsilon=10^{-8}$），预测并借助下方四段合成 WAV 在稳态窗 $[16000,30000)$ 上对比“全时段更新”与“干扰段后冻结”的投影增益 $g_p$ 与归一化均方根误差：

- [目标参考](../codes/chapters/ch05/audio/gsc_reference.wav) ｜ [双麦输入](../codes/chapters/ch05/audio/gsc_array.wav) ｜ [始终更新输出](../codes/chapters/ch05/audio/gsc_always_adapt.wav) ｜ [门控冻结输出](../codes/chapters/ch05/audio/gsc_gate_frozen.wav)

**参考答案**：前 $0.5\ \mathrm{s}$ 仅干扰时 $h$ 收敛至 $0.75/0.25=3$ 消除干扰；进入 $0.6\ \mathrm{s}$ 目标段后，冻结链保留 $0.98s-3(0.02s)=0.92s$，而始终更新链向 $0.98/0.02=49$ 迅速增至高增益并将目标几乎完全抵消。稳态窗 `PCM16` 实测结果（详见[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md#81-相关噪声平均与-gsc-目标泄漏冻结主清单-8-wav关联-e01-03e05-10) §8.1）：始终更新链 $g_p=0.0000$、归一化误差 $1.0000$；门控冻结链 $g_p=0.9200$、归一化误差 $0.0800$。

<a id="e05-11"></a>

#### E05-11：GEV、Souden MVDR 与 MWF 的参考声像、尺度失真与满秩边界

固定 $\mathbf R_{nn}=\operatorname{diag}(2,1)$ 与源功率 $\phi_s=3$，分两步核验 §5.9.1 的统一关系：

1. **尺度与总 MSE**：设 $\vec a=[1,1]^\top$、$\mathbf R_{ss}=3\vec a\vec a^H$（以第 $1$ 麦为参考），对比按第 $2$ 分量定标为 $1$ 的 GEV 特征向量 $\vec v$、$2\vec v$、MVDR 与普通 MWF（$\mu=1$）的输出 SNR 与参考 MSE。
2. **Souden 复数参考声像与满秩边界**：改设未归一化物理传递向量 $\vec b=[2,1+\mathrm{j}]^\top$（$\mathbf R_{ss}=3\vec b\vec b^H$），按式(5-27)分别求选第 $1,2$ 麦为参考的 Souden 权重 $\vec w_{S,r}$ 并与第 $2$ 麦普通 MWF 对照；最后改设满秩目标 $\mathbf R_{ss}=\operatorname{diag}(2,1)$、$\mathbf R_{nn}=\mathbf I_2$（参考麦 $1$），检验一般式(5-13)与秩一迹公式（及 Souden 迹归一）的差异。

**参考答案**：

1. 先算 $\mathbf R_{nn}^{-1}\vec a=[1/2,1]^\top$、$q=\vec a^H\mathbf R_{nn}^{-1}\vec a=3/2$，故最大广义特征值（最大线性输出 SNR）均为 $\lambda_{\max}=\phi_s q=3\times\frac{3}{2}=4.5$；MVDR 权重为 $\frac{2}{3}[1/2,1]^\top=[1/3,2/3]^\top$，普通 MWF（$\mu=1$）再乘标量 $G_1=\frac{4.5}{1+4.5}=9/11$ 得 $[3/11,6/11]^\top$，不同尺度的总均方误差 $J_s+J_n$ 悬殊：

| 权重方案 | 目标响应 $g$ | 输出噪声 $J_n$ | 目标失真 $J_s$ | 总 MSE $J_s+J_n$ |
|---|---:|---:|---:|---:|
| GEV $\vec v=[1/2,1]^\top$ | $3/2$ | $3/2$ | $3/4$ | $9/4\ (2.25)$ |
| $2\vec v=[1,2]^\top$ | $3$ | $6$ | $12$ | $18$ |
| MVDR $[1/3,2/3]^\top$ | $1$ | $2/3$ | $0$ | $2/3\ (\approx 0.6667)$ |
| MWF $[3/11,6/11]^\top$ | $9/11$ | $54/121$ | $12/121$ | $6/11\ (\approx 0.5455)$ |

2. 在 $\vec b=[2,1+\mathrm{j}]^\top$ 下，$\mathbf R_{nn}^{-1}\vec b=[1,\,1+\mathrm j]^\top$，故 $q_b=2\cdot 1+|1+\mathrm j|^2=4$、$\operatorname{tr}(\mathbf R_{nn}^{-1}\mathbf R_{ss})=\phi_s q_b=12$，代入 $\vec w_{S,r}=b_r^*\mathbf R_{nn}^{-1}\vec b/4$：选第 $1$ 麦得 $\vec w_{S,1}=[1/2,(1+\mathrm{j})/2]^\top$（目标响应 $2$，输出噪声 $1$）；选第 $2$ 麦得 $\vec w_{S,2}=[(1-\mathrm{j})/4,1/2]^\top$（目标响应精确保住复声像 $1+\mathrm{j}$，输出噪声 $1/2$），同参考 MWF 乘以 $12/13$ 得总 MSE $6/13<1/2$。改用满秩目标 $\mathbf R_{ss}=\operatorname{diag}(2,1),\ \mathbf R_{nn}=\mathbf I_2$ 时，式(5-13)直接算得 $\operatorname{diag}(3,2)^{-1}[2,0]^\top=[2/3,0]^\top$，而误套秩一迹分母 $1+\operatorname{tr}\mathbf R_{ss}=4$ 会错算出 $[1/2,0]^\top$；同时 Souden 迹归一算出 $[2,0]^\top/3=[2/3,0]^\top$，带来 $(2/3-1)^2\cdot 2=2/9$ 的参考麦失真，失去无失真性。

<a id="e05-12"></a>

#### E05-12：掩码非负性、有效样本量与逐通道预滤波导致的秩跳变

分两步核验 §5.9 掩码统计的数学边界：

1. **掩码非负性与 Kish $N_{\mathrm{eff}}$**：对两帧正交观测 $\vec x_1=[1,0]^\top,\vec x_2=[0,1]^\top$ 代入式(5-25)（$\epsilon=10^{-12}$），说明为何拒绝负掩码 $[2,-1]$，并对比 $[1,1]$、$[1,0]$ 与极小等权掩码 $[c,c]$（取 $0<c\ll\epsilon$）的权重总和 $W$、非零帧数与有效样本量 $N_{\mathrm{eff}}=(\sum_\ell m_\ell)^2/\sum_\ell m_\ell^2$。
2. **逐通道掩码平方根预滤波**：对两帧相同观测 $\vec x_1=\vec x_2=[1,1]^\top$（原秩 $1$），先做 $\vec z_\ell=\sqrt{\vec m_\ell}\odot\vec x_\ell$ 再求两帧平均外积：对比固定不等通道掩码 $\vec m_1=\vec m_2=[1,1/4]^\top$ 与随帧交替掩码 $\vec m_1=[1,1/4]^\top,\vec m_2=[1/4,1]^\top$ 对 RTF 与矩阵秩的破坏（参见 [Middelberg 等, 2026 预印本 §3.1](https://arxiv.org/pdf/2607.26623)）。

**参考答案**：

1. 负掩码 $[2,-1]$ 产生不定矩阵 $\operatorname{diag}(2,-1)$，违背功率非负公理导致求解崩溃；三组非负掩码对比中，$[1,0]$ 秩亏为 $\operatorname{diag}(1,0)$，而极小等权掩码 $[c,c]$ 虽然非零帧数与 $N_{\mathrm{eff}}$ 均为 $2$，但权重和 $W=2c\ll\epsilon$ 触发分母地板 $D=\epsilon$，使输出协方差由 $\frac{1}{2}\mathbf I_2$ 缩为 $(c/\epsilon)\mathbf I_2$（固定分母地板破坏了标量尺度不变性）。统一正缩放本应保持归一化协方差与 Kish 有效样本量不变，因此 $W$ 小不能单独解释为缺乏统计证据，活动证据须结合掩码标定与 $N_{\mathrm{eff}}$ 判断。
2. 固定不等通道掩码给出伪 RTF $\widetilde{\vec a}=[1,1/2]^\top$；若据此设计 MVDR $[4/5,2/5]^\top$ 作用回原始观测 $[1,1]^\top$，会带来 $6/5=1.2$ 的 $20\%$ 增益失真。随帧交替掩码得出 $\mathbf R_{\mathrm{alt}}=\begin{bmatrix}5/8&1/2\\1/2&5/8\end{bmatrix}$，降序特征值为 $[9/8,1/8]$，**矩阵秩由 $1$ 增至 $2$**；而共享标量掩码（均值 $5/8$）始终保持秩 $1$ 并忠实还原原 RTF $[1,1]^\top$。

<a id="e05-13"></a>

#### E05-13：最坏范数球约束为什么不保持名义单位响应？

双麦名义导向 $\vec a_0=[1,1]^\top$，白噪声 $\mathbf R_{nn}=\mathbf I_2$，不确定球 $\|\vec e\|_2\le\epsilon_a=0.2$。不用凸优化求解器，解析求解 §5.4.1 的最差情况优化问题并核验名义响应与真实 $G_{\mathrm{WNG}}$。

**参考答案**：球内最坏幅度响应为 $\max(0,|\vec w^H\vec a_0|-\epsilon_a\|\vec w\|_2)$，原问题化为

$$\min_{\vec w}\;\|\vec w\|_2^2,\qquad \text{s.t.}\;|\vec w^H\vec a_0|-\epsilon_a\|\vec w\|_2\ge 1.\tag{5-31}$$

由柯西—施瓦茨不等式 $|\vec w^H\vec a_0|\le\sqrt 2\|\vec w\|_2$，约束要求 $(\sqrt 2-\epsilon_a)\|\vec w\|_2\ge 1$，故 $\epsilon_a<\sqrt 2$ 时范数下界为 $\|\vec w\|_2\ge 1/(\sqrt 2-\epsilon_a)$。取共线实权重 $\vec w=[t,t]^\top$（$\|\vec w\|_2=\sqrt 2 t$）使不等式取等，解得 $t=1/(2-\sqrt 2\epsilon_a)\approx 0.582358$。

此时名义响应 $2t\approx 1.164716>1$，因为必须先把名义响应垫高，扣掉误差圆盘半径 $\epsilon_a\|\vec w\|_2\approx 0.164716$ 后最坏点才卡在 $1$。

当 $\epsilon_a\ge\sqrt 2$ 时误差球包含零向量而无解。计算名义 WNG 须回到式(5-3)完整定义 $G_{\mathrm{WNG}}=(2t)^2/(2t^2)=2$，不应误套 $1/\|\vec w\|_2^2\approx 1.4743$。

<a id="e05-14"></a>

#### E05-14：导数约束局部复响应与双音合成总波形误差权衡

沿用 §5.5 图 50 的三麦阵（$[-0.04,0,0.04]\ \mathrm{m},\ f_s=16\ \mathrm{kHz}$）与 $\mathbf R_{nn}=\operatorname{diag}(1,2,4)$，比较单约束 MVDR $\vec w_V=[4,2,1]^\top/7$ 与零导数 LCMV $\vec w_D=[4,5,4]^\top/13$。

测试信号为偏角 $\theta_s\approx 7.8439^\circ$ 的双音余弦，$1\ \mathrm{kHz}$ 与 $3\ \mathrm{kHz}$ 分别对应 $\phi=0.1,0.3\ \mathrm{rad}$，每频幅度 $0.08$，叠加方差 $0.02^2\operatorname{diag}(1,2,4)$ 白噪。验证 $\phi=0.2\ \mathrm{rad}$ 处两法复响应，并对照稳态窗 $[2400,29600)$ 内的解析期望与配套合成 WAV 实测总 MSE：

- [共同参考](../codes/chapters/ch05/derivative_audio/derivative_reference.wav) ｜ [三麦观测](../codes/chapters/ch05/derivative_audio/derivative_array.wav) ｜ [单约束输出](../codes/chapters/ch05/derivative_audio/derivative_single.wav) ｜ [导数约束输出](../codes/chapters/ch05/derivative_audio/derivative_constrained.wav) ｜ [独立音频清单](../codes/chapters/ch05/derivative_audio/MANIFEST.json) ｜ [参数与复现说明](../codes/chapters/ch00/research/05_exercises_and_audio.md)

**参考答案**：在 $\phi=0.2\ \mathrm{rad}$ 处，$B_V(0.2)\approx 0.985762-0.085144\mathrm{j}$（带显著虚部相位偏置），而 $B_D(0.2)\approx 0.987733$（纯实数）。按每频稳态功率 $0.0032$ 计算干净失真 $P_{\mathrm{err},s}=0.0032(|B(0.1)-1|^2+|B(0.3)-1|^2)$ 并加期望噪声功率，与单次浮点及 `PCM16` 读回总 MSE 对比如下：

| 固定权重方案 | 期望目标失真均方 | 期望输出噪声功率 | 期望总 MSE | 浮点实际总 MSE | 实际 `PCM16` 总 MSE |
|---|---:|---:|---:|---:|---:|
| 单约束 MVDR $[4,2,1]^\top/7$ | $6.0486\times 10^{-5}$ | $2.2857\times 10^{-4}$ | $2.8906\times 10^{-4}$ | $2.8562\times 10^{-4}$ | $2.8563\times 10^{-4}$ |
| 零导数 LCMV $[4,5,4]^\top/13$ | $2.4476\times 10^{-6}$ | $3.0769\times 10^{-4}$ | $3.1014\times 10^{-4}$ | $3.0708\times 10^{-4}$ | $3.0709\times 10^{-4}$ |

零导数约束将目标复失真压低近 $25$ 倍，但因放进更多第 $3$ 麦高方差噪声，在此噪声强度下总 MSE 反略高约 $7.3\%$（浮点与期望的微差来自有限 $27200$ 点样本噪声实现及非零样本交叉项）。

<a id="e05-15"></a>

#### E05-15：逐频信噪比相同，为何跨频相位旋转仍会破坏波形？

沿用 §5.9 图 68 的双音对照模型，即幅度各为 $0.1$ 的 $500\ \mathrm{Hz}$ 与 $1500\ \mathrm{Hz}$ 余弦（稳态窗 $[2400,29600)$ 共 $27200$ 点）。保持 $500\ \mathrm{Hz}$ 权重不动，将 $1500\ \mathrm{Hz}$ 权重分别乘 $c=-1$（**高频反号**）与 $c=+\mathrm{j}$（**高频正交相位**），计算三条波形稳态功率、相对参考的误差均方 $P_e$ 与 NMSE，证明该畸变不能由任意全局纯延迟 $\tau$ 补偿，并试听三段合成 WAV：

- [原相位参考](../codes/chapters/ch05/phase_audio/phase_reference.wav) ｜ [高频反号](../codes/chapters/ch05/phase_audio/phase_flip.wav) ｜ [高频正交相位](../codes/chapters/ch05/phase_audio/phase_quadrature.wav) ｜ [独立音频清单](../codes/chapters/ch05/phase_audio/MANIFEST.json) ｜ [参数与复现说明](../codes/chapters/ch00/research/05_exercises_and_audio.md)

**参考答案**：因输出取共轭 $\widetilde Y=c^*Y$，乘 $c=-1$ 得 $y_F=0.1(C_{500}-C_{1500})$，乘 $c=+\mathrm{j}$ 得输出乘 $-\mathrm{j}$ 使余弦变正弦 $y_Q=0.1(C_{500}+S_{1500})$。三条波形解析稳态功率同为 $0.01$，但误差均方与 `PCM16` 实测 NMSE 如下：

| 合成信号 | 解析稳态功率 | 解析误差均方 $P_e$ | 解析 NMSE | 实际 `PCM16` NMSE |
|---|---:|---:|---:|---:|
| 原相位参考 $s$ | $0.01$ | $0$ | $0$ | $0$ |
| 高频反号 $y_F$ | $0.01$ | $0.02$ | $2$ | $2.000030$ |
| 高频正交相位 $y_Q$ | $0.01$ | $0.01$ | $1$ | $1.000036$ |

**不可全局延迟补偿证明**：若存在常数时延 $\tau$ 使 $y(t)=s(t-\tau)$，保持 $500\ \mathrm{Hz}$ 零相移要求 $500\tau=l\in\mathbb Z$，从而 $1500\tau=3l$ 必为整数，绝不可能等于反号所需的半整数 $m+1/2$ 或正交所需的 $m+1/4$，证毕。

<a id="e05-16"></a>

#### E05-16：一阶差分阵低频白噪声放大与 $5^\circ$ 密封垫圈漏气量化

取紧凑端射双麦 $d=1\ \mathrm{cm}$、$c=343\ \mathrm{m/s}$ 的标准一阶心形 DMA（$\alpha=1$，均衡前向精确单位响应）。推导均衡后的精确线性白噪声增益公式，分别手算 $200\ \mathrm{Hz}$ 与 $100\ \mathrm{Hz}$ 的 $\mathrm{WNG}_{\mathrm{dB}}$，并计算 $200\ \mathrm{Hz}$ 处麦 2 存在 $\delta\phi=+5^\circ$ 密封垫圈漏气相移时的后向 $180^\circ$ 残留幅度增益。

**参考答案**：心形（$\alpha=1$）未均衡前向响应为 $B_{\mathrm{raw}}(f,0^\circ)=1-e^{-\mathrm j 2\kappa d}=2\mathrm j e^{-\mathrm j\kappa d}\sin(\kappa d)$，幅度 $2|\sin(\kappa d)|$、$\|\vec w_{\mathrm{raw}}\|_2^2=2$，除以名义前向响应后得精确白噪声增益；当麦 2 叠加漏气相移 $e^{+\mathrm j\delta\phi}$ 时，后向 $180^\circ$ 未均衡响应为 $1-e^{+\mathrm j\delta\phi}$（幅度 $2\sin(\delta\phi/2)$），两者相除得

$$\begin{aligned}
G_{\mathrm{WNG}}(f)&=2\sin^2(\kappa d),\\
|B_{\mathrm{leak}}(f,180^\circ)|&=\frac{\sin(\delta\phi/2)}{\sin(\kappa d)}.
\end{aligned}\tag{5-32}$$

- **$200\ \mathrm{Hz}$**（$\kappa_1 d\approx 0.036637\ \mathrm{rad}\approx 2.10^\circ$）：$G_{\mathrm{WNG}}\approx 2.6833\times 10^{-3}\implies\mathrm{WNG}_{\mathrm{dB}}\approx -25.71\ \mathrm{dB}$；
- **$100\ \mathrm{Hz}$**（$\kappa_2 d\approx 0.018318\ \mathrm{rad}$）：$G_{\mathrm{WNG}}\approx 6.7105\times 10^{-4}\implies\mathrm{WNG}_{\mathrm{dB}}\approx -31.73\ \mathrm{dB}$（频率减半再跌 $6.02\ \mathrm{dB}$）；
- **$5^\circ$ 垫圈漏气（$200\ \mathrm{Hz}$）**：$|B_{\mathrm{leak}}|=\sin(2.5^\circ)/\sin(0.036637)\approx\mathbf{1.1909}$（相对名义前向单位响应为 $+1.52\ \mathrm{dB}$）；同一失配下前向未均衡响应变为 $1-e^{\mathrm j(\delta\phi-2\kappa d)}$，实际前向幅度为 $|B_{\mathrm{mis}}(0^\circ)|=|\sin(\delta\phi/2-\kappa d)|/\sin(\kappa d)\approx 0.191$，故实际后向/前向比达 $20\log_{10}(1.1909/0.1910)\approx 15.90\ \mathrm{dB}$，因为 $5^\circ$ 寄生相移已是真实声程差 $2.10^\circ$ 的两倍多（纯 NumPy 核见[差分阵与克罗内克模块](../codes/chapters/ch05/core/dma_kronecker.py)）。

<a id="e05-17"></a>

#### E05-17：平面阵克罗内克分解何时精确最优、何时“十字连坐”误伤旁向？

考察 $2\times 2$ 均匀矩形平面阵，导向 $\vec a(\psi_x,\psi_y)=\vec a_x(\psi_x)\otimes\vec a_y(\psi_y)$，正横目标位于 $(0,0)$：

1. **可分离噪声下的精确等价**：设噪声协方差为 $\mathbf R_{nn}=\mathbf R_x\otimes\mathbf R_y$，其中

    $$\mathbf R_x=\begin{bmatrix}2&-\mathrm{j}\\\mathrm{j}&2\end{bmatrix},\qquad
    \mathbf R_y=\operatorname{diag}(1,3).$$

    证明克罗内克 MVDR 与联合 $4\times 4$ MVDR 精确等价并手算复权重。

2. **斜向点干扰下的十字零陷**：改设白噪 $\mathbf I_4$ 加单个斜向点干扰 $(\pi/2,\pi/2)$，对比可分离置零波束与联合 $4\times 4$ LCMV 的 $G_{\mathrm{WNG}}$ 及旁观方向 $(\pi/2,0)$ 保留功率。

**参考答案**：

1. 利用 $(\mathbf A\otimes\mathbf B)^{-1}=\mathbf A^{-1}\otimes\mathbf B^{-1}$ 与混合乘积律，在可分离噪声下联合 MVDR 严格分解为两个一维 MVDR 之张量积。对 $8\times 8$ 阵这一分解把 $O(M^3)$ 求逆量压低 $256$ 倍，详见 [Yang 等, *ICASSP*, 2019](https://doi.org/10.1109/ICASSP.2019.8683768)、[Cohen、Benesty 与 Chen, *IEEE/ACM TASLP*, 2019](https://doi.org/10.1109/TASLP.2019.2895241) 与专著 J. Benesty、I. Cohen 与 J. Chen 的 *Array Processing: Kronecker Product Beamforming*（Springer, 2019）：

    $$\begin{aligned}
    \vec w_{\mathrm{joint}}
    &=\frac{(\mathbf R_x^{-1}\vec a_x)\otimes(\mathbf R_y^{-1}\vec a_y)}{q_x q_y}\\
    &=\vec w_x\otimes\vec w_y=\vec w_{\mathrm{kron}}.
    \end{aligned}\tag{5-33}$$

    手算两维逆矩阵：$\mathbf R_x^{-1}=\frac{1}{3}\begin{bmatrix}2&\mathrm j\\-\mathrm j&2\end{bmatrix}$ 与 $q_x=4/3$ 得 $\vec w_x=\frac{1}{4}[2+\mathrm{j},2-\mathrm{j}]^\top$；$\mathbf R_y^{-1}=\operatorname{diag}(1,1/3)$ 与 $q_y=4/3$ 得 $\vec w_y=\frac{1}{4}[3,1]^\top$。

    两者张量积给出 $\vec w_{\mathrm{kron}}=\frac{1}{16}[6+3\mathrm{j},\,2+\mathrm{j},\,6-3\mathrm{j},\,2-\mathrm{j}]^\top$，最小输出噪声同为 $1/(q_x q_y)=9/16$。

2. 面对单个斜向点干扰 $\vec a_i=[1,\mathrm{j},\mathrm{j},-1]^\top$，协方差不再可分离。可分离波束因 $B(\psi_x,\psi_y)=B_x(\psi_x)B_y(\psi_y)$ 只能形成贯穿整行或整列的“十字零陷槽”；联合 $4\times 4$ LCMV 记 $\mathbf C=[\vec a_0,\vec a_i]$，写出 $2\times 2$ Gram 矩阵 $\mathbf G=\mathbf C^H\mathbf C=\begin{bmatrix}4&2\mathrm j\\-2\mathrm j&4\end{bmatrix}$，行列式为 $12$、逆为 $\mathbf G^{-1}=\frac{1}{12}\begin{bmatrix}4&-2\mathrm j\\2\mathrm j&4\end{bmatrix}$，解得 $\vec w_{\mathrm{joint}}=\mathbf C\mathbf G^{-1}[1,0]^\top=\frac{1}{6}(2\vec a_0+\mathrm j\vec a_i)=\frac{1}{6}[2+\mathrm{j},1,1,2-\mathrm{j}]^\top$ 精准定点打零陷。检验旁观方向 $(\pi/2,0)$ 的导向 $\vec a_{\mathrm{by}}=[1,\mathrm j]^\top\otimes[1,1]^\top=[1,1,\mathrm j,\mathrm j]^\top$，联合响应为 $\vec w_{\mathrm{joint}}^H\vec a_{\mathrm{by}}=\frac{1}{6}[(2-\mathrm j)+1+\mathrm j+(2+\mathrm j)\mathrm j]=\frac{1+\mathrm j}{3}$，保留功率为 $|\frac{1+\mathrm j}{3}|^2=2/9\approx 0.222$：

| 波束设计方案 | $(0,0)$ 目标 | $(\pi/2,\pi/2)$ 干扰 | 线性 $G_{\mathrm{WNG}}$ | 旁观角 $(\pi/2,0)$ 保留功率 |
|---|---:|---:|---:|---:|
| 双子阵置零克罗内克 | $1$ | $0$ | $1.00$（$0.00\ \mathrm{dB}$） | **$0$（完全衰减）** |
| 仅 $x$ 子阵置零克罗内克 | $1$ | $0$ | $2.00$（$3.01\ \mathrm{dB}$） | **$0$（整列连带衰减）** |
| **联合 $4\times 4$ LCMV** | **$1$** | **$0$** | **$3.00$（$4.77\ \mathrm{dB}$）** | $2/9\approx 0.222$（非零透射，约衰减 $6.53\ \mathrm{dB}$） |

<a id="e05-18"></a>

#### E05-18：两耳都保留了目标，干扰的位置线索还在吗？

三麦目标导向 $\vec a=[1,1,1]^\top$、干扰导向 $\vec b=[1,-1,1]^\top$，左、右耳参考选第 $1,2$ 麦（原始干扰右/左复比 $b_{\mathrm{R}}/b_{\mathrm{L}}=-1$，反相），背景白噪 $\mathbf R_{nn}=\mathbf I_3$。分别手算双耳 BMVDR 与式(5-12)取 $\eta=1/3$ 的双耳 BLCMV 权重，比较干扰的左右耳输出与复比。

**参考答案**：BMVDR 左右耳解重合为 $[1,1,1]^\top/3$，两耳干扰输出同为 $+1/3$，右/左复比从 $-1$ 坍缩为 $+1$（干扰缩至正中与目标叠合）。

BLCMV 记 $\mathbf C=[\vec a,\vec b]$，先求 $\mathbf G=\mathbf C^H\mathbf C=\begin{bmatrix}3&1\\1&3\end{bmatrix}$ 与 $\mathbf G^{-1}=\frac{1}{8}\begin{bmatrix}3&-1\\-1&3\end{bmatrix}$。

代回 $\vec w_e=\mathbf C\mathbf G^{-1}[1,\eta b_e^*]^\top$：左耳（$b_{\mathrm L}=1$）得 $\mathbf G^{-1}[1,1/3]^\top=[1/3,0]^\top\implies\vec w_{\mathrm L}=[1,1,1]^\top/3$，右耳（$b_{\mathrm R}=-1$）得 $\mathbf G^{-1}[1,-1/3]^\top=[5/12,-1/4]^\top\implies\vec w_{\mathrm R}=[1,4,1]^\top/6$：

| 双耳方案 | 左耳权重 $\vec w_{\mathrm{L}}$ | 右耳权重 $\vec w_{\mathrm{R}}$ | 干扰输出 $(Y_{\mathrm{L}},Y_{\mathrm{R}})$ | 干扰右/左复比 |
|---|---|---|---|---|
| 原始参考麦直通 | $[1,0,0]^\top$ | $[0,1,0]^\top$ | $(1,\ -1)$ | $-1$（反相） |
| 双耳 BMVDR | $[1,1,1]^\top/3$ | $[1,1,1]^\top/3$ | $(1/3,\ +1/3)$ | $+1$（坍缩至目标同相） |
| 双耳 BLCMV（$\eta=1/3$） | $[1,1,1]^\top/3$ | $[1,4,1]^\top/6$ | $(1/3,\ -1/3)$ | $-1$（精确保留反相） |

<a id="e05-19"></a>

#### E05-19：一个方向的复比保住了，背景也保住了吗？

沿用 E05-18 三组双耳权重，在三通道单位白噪背景 $\mathbf R_{vv}=\mathbf I_3$ 下，计算各耳背景功率 $P_e=\|\vec w_e\|_2^2$、双耳互功率 $C_{\mathrm{LR}}=\vec w_{\mathrm{L}}^H\vec w_{\mathrm{R}}$ 与归一化耳间相干模长 $|C_{\mathrm{LR}}|/\sqrt{P_{\mathrm{L}}P_{\mathrm{R}}}$。

**参考答案**：参考直通给出 $P_{\mathrm{L}}=P_{\mathrm{R}}=1,C_{\mathrm{LR}}=0$，相干模为 $0$，保留了本例参考背景的零相干结构（自然感仍须听测）；BMVDR 给出 $P_{\mathrm{L}}=P_{\mathrm{R}}=C_{\mathrm{LR}}=1/3$，相干模坍缩为 $1$。

BLCMV 左耳 $P_{\mathrm{L}}=1/3$、右耳 $P_{\mathrm{R}}=1/2$、互功率 $C_{\mathrm{LR}}=1/3$，相干模为 $(1/3)/\sqrt{(1/3)(1/2)}=\sqrt{2/3}\approx 0.8165$（$\mathrm{MSC}=2/3$）。三麦阵加上干扰约束后自由度仅剩 $1$，保住点干扰线索的同时仍付出了一定右耳底噪与背景相关性代价。

<a id="e05-20"></a>

#### E05-20：把干扰完全消掉，还能评估干扰相位吗？

在 E05-18 中完成三项检验：

1. 将干扰缩放改为硬零陷 $\eta=0$，求权重并检视右/左复比；
2. 将干扰导向换为复向量 $\vec b=[1,+\mathrm{j},1]^\top$、恢复 $\eta=1/3$，指出右耳传入式(5-11)的共轭符号；
3. 戴上耳机试听下方四段同增益双声道合成音频，其包含 $500\ \mathrm{Hz}$ 目标、$1500\ \mathrm{Hz}$ 反相干扰以及 $750/1000/1250\ \mathrm{Hz}$ 正交背景：

- [原始参考直通](../codes/chapters/ch05/binaural_beamforming_audio/binaural_input.wav) ｜ [BMVDR](../codes/chapters/ch05/binaural_beamforming_audio/binaural_bmvdr.wav) ｜ [BLCMV（$\eta=1/3$）](../codes/chapters/ch05/binaural_beamforming_audio/binaural_blcmv.wav) ｜ [干扰置零（$\eta=0$）](../codes/chapters/ch05/binaural_beamforming_audio/binaural_null.wav) ｜ [独立音频清单](../codes/chapters/ch05/binaural_beamforming_audio/MANIFEST.json) ｜ [参数与复现说明](../codes/chapters/ch00/research/05_exercises_and_audio.md)

**参考答案**：

1. $\eta=0$ 时复用 E05-18 的 $\mathbf G=\begin{bmatrix}3&1\\1&3\end{bmatrix}$，解 $\mathbf G^{-1}[1,0]^\top=[3/8,-1/8]^\top$ 得两耳同解 $[1,2,1]^\top/4$，两耳干扰输出归零使复比呈 $0/0$ 无定义，评估 IPD 前应设残留能量门限。
2. 当 $b_{\mathrm{R}}=+\mathrm{j}$ 时，期望右耳输出 $\vec w_{\mathrm{R}}^H\vec b=+\mathrm{j}/3$，传入式(5-11)须取共轭 $f_{2,\mathrm{R}}=-\mathrm{j}/3$。
3. 稳态窗 `PCM16` 实测 $1500\ \mathrm{Hz}$ 有符号余弦幅度：BMVDR 左右耳同为约 $+0.04000$（同相缩中），BLCMV 为 $+0.04000$ 与 $-0.04000$（精准反相），置零样本仅剩约 $2.8\times 10^{-7}$ 量化底噪。

---

> 📄 本篇信息：配图 10 张 ｜ [回首页](00_overview.md)
