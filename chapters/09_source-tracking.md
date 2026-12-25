🌐 **简体中文** ｜ [English](../chapters_en/09_source-tracking.md)

> **第 9 章 · 声源追踪** ｜ [导读首页](00_overview.md) ｜ 上一篇：[第 8 章](08_speech-separation.md) ｜ 下一篇：[第 10 章](10_engineering-practice.md)

---

## 9. 声源追踪

<a name="sec-9-1"></a>

### 9.1 问题与声学特殊性

#### 本章最小术语与阅读顺序

第 4 章的声源定位回答“这一帧声音从哪里来”，本章的声源追踪则回答“结合此前积累的观测，当前声源位于哪个方向或位置，不确定度有多大”。

初读先打开零安装[多目标声源追踪实验室](../assets/readme/lab/tracking-lab.html)（或[在线体验](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html)），亲手拖动 $\chi^2$ 门控阈值并切换双源交叉的 GNN 与 JPDA；接着用[§9.2](#sec-9-2) 的算例 9-1 分清两步：运动模型给出先验方向，新观测再修正方向与不确定度，再做 [E09-05](#e09-05) 看角度接缝怎样影响门控。要把追踪结果交给波束形成器时，顺读[§9.4](#sec-9-4) 的双时钟与真实移动人声听诊；处理多峰或多人场景时，再深入粒子滤波与[§9.3](#sec-9-3) 的多目标关联。标有 `[★★ 进阶选读]` 或 `[★★★ 专题深化]` 的小节可在首遍跳读，待需要非线性位置融合或多目标随机有限集时再回查。

| 术语 | 本章含义 |
|---|---|
| 波达方向（Direction of Arrival，DOA） | 相对指定阵列坐标系的声源方向 |
| 语音活动检测（Voice Activity Detection，VAD） | 判断当前帧是否存在语音活动证据，不等于判断说话人是否离场 |
| 状态、观测、新息 | 待估计的隐变量、定位器输出的测量量、当前观测减去预测观测的残差 |
| 先验、后验 | 本帧观测更新之前与更新之后的状态概率分布 |
| 协方差 | 估计误差的二阶中心矩；对角元为各分量方差，非对角元刻画误差间的线性相关性 |
| 轨迹标签 | 追踪器维护的局部持续标识，不自动等同于永久说话人身份 |

#### 方向状态、位置状态与可观测性

声源追踪把含噪、且常因说话停顿而中断的逐帧定位结果融合为平滑轨迹，为自适应波束形成提供低抖动的因果方向估计。

状态向量的设计取决于观测类型与下游需求：

- 仅跟踪水平方位角时，常取两维状态 $\vec{s}_t=[\theta_t,\dot{\theta}_t]^\top$，分量依次为角度与角速度；
- 面对急转弯或频繁启停时，可增广角加速度 $\ddot{\theta}_t$；
- 需要联合跟踪平面位置时，取四维状态 $\vec{s}_t=[x_t,y_t,\dot{x}_t,\dot{y}_t]^\top$，并事先固定阵列参考原点、坐标轴朝向及长度与时间单位。

[LOCATA](https://www.locata.lms.tf.fau.de/tasks/) 的六类任务分别组合单源或多源、固定或移动声源与阵列。2018 年挑战赛期间，开发集提供声源位置等真值，评测集的声源位置和语音活动标注对参赛者保密。最终公开版已为两套数据提供录音、阵列与声源位置、源信号和语音活动标注。复算逐帧误差时，应说明采用的划分、任务编号和活动区间。[LOCATA 最终发布手册 §2、§5～§6](https://www.locata.lms.tf.fau.de/files/2020/01/Documentation_LOCATA_final_release_V1.pdf)

与雷达或视觉目标跟踪相比，室内声源追踪面临四项突出的物理难点：

- 自然语音包含大量音节间隙与句间停顿，观测呈间歇到达，需要借助语音活动检测（VAD）做观测门控并在短暂停顿时维持轨迹外推；
- 房间混响的强早期反射会引发严重的非高斯偏差与角度野点（假峰）；
- 会议与家庭场景中同时发声的人数随时间动态增减；
- 阵列测得的波达方向（DOA）与声源笛卡尔坐标之间呈强非线性映射。

设平面状态包含位置与速度 $[x,y,\dot{x},\dot{y}]^\top$，阵列几何中心位于 $(x_0,y_0)$。沿用第 2～5 章“以 $+y$ 轴为 $0^\circ$、向 $+x$ 轴顺时针旋转为正”的方位角约定，无噪方位观测函数写为 $\theta=\operatorname{atan2}(x-x_0,y-y_0)$（四象限反正切与圆周环绕性质见[第 0 章 §0.1](00_math-foundations.md#sec-0-1)）。

需要注意 `atan2` 的参数次序：这里的第一个自变量是横轴分量 $x-x_0$（对应 $\sin\theta$），第二个自变量是纵轴分量 $y-y_0$（对应 $\cos\theta$），应注意区分标准数学极角 $\operatorname{atan2}(y-y_0,x-x_0)$ 的写法。

以阵列中心在原点 $(0,0)$、声源在 $(1\ \mathrm{m},2\ \mathrm{m})$ 为例，本书约定给出 $\operatorname{atan2}(1,2)\approx 26.565^\circ$；若两参数颠倒，算出的 $\operatorname{atan2}(2,1)\approx 63.435^\circ$ 实际是以 $+x$ 轴为零点的极角。两套角度本身都合法，但定位模块、追踪器与波束形成器的导向矢量必须共用同一套约定，混传会直接让波束偏离目标。

从几何可观测性看，单个固定阵列仅凭方位角无法唯一确定声源距离。仍以原点处的阵列为例，位于 $(1\ \mathrm{m},1\ \mathrm{m})$ 与 $(2\ \mathrm{m},2\ \mathrm{m})$ 的两个声源处在同一条射线上，$\operatorname{atan2}$ 均输出 $45^\circ$，沿径向按任意正比例缩放坐标完全不改变方位读数。

即便把多帧方位角串联起来，只要阵列静止在原点且声源做未知常速度直线运动 $\vec{p}(t)=\vec{p}_0+t\vec{v}$（暂忽略传播时延），将初位与初速同时乘以任意正比例因子 $a>0$，对每个时刻 $t$ 都有 $\vec{p}_a(t)=a\vec{p}(t)$。由于正因子 $a$ 在两坐标比值中被完全约去，四象限反正切满足正齐次性 $\operatorname{atan2}(ax,ay)=\operatorname{atan2}(x,y)$，于是：

$$\begin{aligned}
\vec{p}(t)&=\vec{p}_0+t\vec{v},\\
\vec{p}_a(t)&=a\vec{p}_0+t(a\vec{v})=a\vec{p}(t),\\
h(\vec{p}_a(t))&=h(\vec{p}(t)).
\end{aligned}\tag{9-1}$$

整条轨迹在任意时刻的瞬时方位角都逐帧重合（四维初态雅可比零空间证明见练习 [E09-17](#e09-17)，几何图示见下文图 56(a)(b)）。多攒几帧观测只能压低切向上的角度噪声，无法凭空消除径向尺度歧义；即便把线性卡尔曼滤波换成扩展卡尔曼滤波（Extended Kalman Filter，EKF）或无迹卡尔曼滤波（Unscented Kalman Filter，UKF），滤波器也无法从仅测方位数据中还原真实距离。

恢复声源的二维或三维位置需要额外的距离信息，例如空间分离子阵的方位交会、近场到达时间差（Time Difference of Arrival，TDOA）所包含的波前曲率，或阵列运动带来的观测几何变化。对二维匀速目标，[Payne（1989）](https://doi.org/10.1080/00207178908559665) 给出了移动观察者仅测方位时的可观测性条件。

当多阵列或已知阵列机动使位置可观测后，还需处理 $\operatorname{atan2}$ 的非线性。工程上常用两条思路：EKF 在当前预测均值处用一阶泰勒切线做“以直代曲”的局部线性化；UKF 则免去求导，在预测均值附近按协方差确定性地挑选少量代表点（例如二维状态取 $5$ 个点、四维状态取 $9$ 个点，并非额外物理声源），把这些点直接送进原非线性观测函数再加权求均值与协方差（具体构造方法见 §9.2.3）。

当声源靠近阵列或从近旁快速掠过时，方位角随位置变化剧烈，UKF 或粒子滤波比一阶线性化的 EKF 更稳健；但若声源恰好穿过阵列中心 $(x_0,y_0)$，方位角在几何上本身无定义，任何滤波器都无法绕开这一物理奇点。下面先从最基础的线性卡尔曼滤波（Kalman Filter，KF）讲起，再逐步扩展到非线性观测与多运动模型。

<a name="sec-9-2"></a>

### 9.2 单目标追踪

<a name="sec-9-2-1"></a>

#### 9.2.1 卡尔曼预测、观测更新与角度边界

设离散时间帧索引为 $t$，待估计的 $d$ 维状态列向量为 $\vec{s}_t\in\mathbb{R}^d$，定位器提供的 $p$ 维观测列向量为 $\vec{z}_t\in\mathbb{R}^p$。线性状态空间模型写为

$$\begin{aligned}
\vec{s}_t&=\mathbf{F}\vec{s}_{t-1}+\vec{v}_t,\\
\vec{z}_t&=\mathbf{H}\vec{s}_t+\vec{w}_t.
\end{aligned}\tag{9-2}$$

其中 $\mathbf{F}\in\mathbb{R}^{d\times d}$ 为状态转移矩阵，刻画相邻两帧间的确定性运动规律；$\mathbf{H}\in\mathbb{R}^{p\times d}$ 为观测矩阵，把 $d$ 维内部状态映射到 $p$ 维观测量；$\vec{v}_t\in\mathbb{R}^d$ 与 $\vec{w}_t\in\mathbb{R}^p$ 分别表示过程噪声（未建模的加减速或转身扰动）与观测噪声（单帧 DOA 估计误差）。

标准卡尔曼推导假定 $\vec{v}_t$ 与 $\vec{w}_t$ 均为零均值白噪声序列，彼此互不相关且均与初始状态估计误差正交。由此定义过程噪声协方差 $\mathbf{Q}=\mathbb{E}[\vec{v}_t\vec{v}_t^\top]$（$d\times d$）与观测噪声协方差 $\mathbf{R}=\mathbb{E}[\vec{w}_t\vec{w}_t^\top]$（$p\times p$），两者对称半正定，且通常要求 $\mathbf{R}$ 正定以保证求逆良态。

实际部署时，若定位器存在系统性安装角偏置（噪声均值非零），需先行校准或将偏置增广进状态；若高重叠分析窗导致观测噪声跨帧强相关，则需恢复交叉协方差或做状态增广。

记利用截至 $t-1$ 帧观测所得的本帧先验预测均值为 $\hat{\vec{s}}_t^-$，先验误差为 $\vec{e}_t^-=\vec{s}_t-\hat{\vec{s}}_t^-$，先验误差协方差为 $\mathbf{P}_t^-=\mathbb{E}[\vec{e}_t^-(\vec{e}_t^-)^\top]$；融入本帧观测 $\vec{z}_t$ 后的后验均值、误差协方差与卡尔曼增益分别记为 $\hat{\vec{s}}_t$、$\mathbf{P}_t$ 与 $\mathbf{K}_t\in\mathbb{R}^{d\times p}$。

只要上述零均值与不相关二阶统计条件成立，卡尔曼递推在所有线性无偏估计器中达到最小均方误差（LMMSE）；若初态与噪声进一步服从联合高斯分布，后验保持高斯并由 $(\hat{\vec{s}}_t,\mathbf{P}_t)$ 完整刻画，递推给出精确贝叶斯条件均值（基础推导见[第 0 章 §0.5](00_math-foundations.md#sec-0-5) 与 [Kalman 1960 奠基论文](https://people.duke.edu/~hpgavin/SystemID/References/Kalman-JBE-1960.pdf)）。

核对矩阵量纲时，协方差矩阵第 $(i,j)$ 个元素的单位等于第 $i$ 与第 $j$ 个状态分量单位的乘积。例如两维角运动状态 $\vec{s}_t=[\theta_t,\dot{\theta}_t]^\top$（度、度/帧）的 $\mathbf{P}_t$ 主对角元单位分别是 $\mathrm{deg}^2$ 与 $(\mathrm{deg/frame})^2$，非对角元单位是 $\mathrm{deg}^2/\mathrm{frame}$，观测矩阵 $\mathbf{H}=[1,\ 0]$。若引入角加速度组成三维状态 $[\theta,\dot{\theta},\ddot{\theta}]^\top$，则 $\mathbf{H}=[1,\ 0,\ 0]$，不要将其误当作三维空间坐标。

当定位器每帧只输出单个方位角时（$p=1$），观测退化为标量 $\theta_t^{\mathrm{obs}}$，$\mathbf{R}$ 与新息协方差 $\mathbf{S}_t$ 均退化为 $1\times 1$ 标量方差，下文标量情形记作 $R$ 与 $S_t$，一般多维推导保留粗体 $\mathbf{R}$ 与 $\mathbf{S}_t$。

整个递推贝叶斯追踪由“预测—门控—更新”闭环交替推进，图 104 先给出这一闭环的直观全貌，并预览单高斯卡尔曼滤波与多峰粒子滤波在后验表示上的分工：

![图104：递推贝叶斯追踪（预测—门控—更新）与卡尔曼对比粒子滤波](../figures/fig104_bayesian_kf_vs_pf.png)

读图 104 可以先把全节脉络装进脑中：每一帧先用运动模型把上一帧后验外推为先验（**预测**），再用统计门限筛除明显离群的混响假峰（**门控**），最后把通过检验的观测与先验按各自不确定度融合成新的后验（**更新**）。当后验近似单峰对称时，卡尔曼滤波只需递推一个均值向量和一个协方差椭圆；当强反射或非线性映射使后验出现双峰或偏斜时，则改由 §9.2.4 的粒子滤波用一组带权样本云来刻画分布形状。

在推导具体算法之前，先用三条概率基础把整个递推追踪框架统一起来：全概率公式 $p(x)=\int p(x\mid y)p(y)\,\mathrm{d}y$、贝叶斯定理 $p(x\mid z)\propto p(z\mid x)p(x)$，以及一阶马尔可夫假设（当前状态只依赖上一帧状态，当前观测在给定当前状态后与其他帧条件独立）。

从直觉上看，单目标追踪就像一场“反复搬运再削尖概率云”的两拍循环：预测步把上一帧的后验概率云按运动规律推向下一帧，同时因运动扰动自然变宽；更新步则用本帧定位似然给每个候选状态打分，相符处抬高、不符处压平，再重新归一化为新后验。

记截至第 $t$ 帧的观测序列为 $\vec{z}_{1:t}=(\vec{z}_1,\ldots,\vec{z}_t)$。假设已经掌握上一帧后验 $p(\vec{s}_{t-1}\mid\vec{z}_{1:t-1})$，利用马尔可夫转移密度 $p(\vec{s}_t\mid\vec{s}_{t-1})$ 对上一帧状态积分，便得到 **Chapman–Kolmogorov 预测方程**：

$$\begin{aligned}
p(\vec{s}_t\mid\vec{z}_{1:t-1})
&=\int p(\vec{s}_t\mid\vec{s}_{t-1})\,
p(\vec{s}_{t-1}\mid\vec{z}_{1:t-1})\,\mathrm{d}\vec{s}_{t-1}.
\end{aligned}$$

收到本帧观测 $\vec{z}_t$ 后，用观测似然 $p(\vec{z}_t\mid\vec{s}_t)$ 对预测先验逐点加权并归一化，得到**贝叶斯观测更新方程**：

$$\begin{aligned}
p(\vec{s}_t\mid\vec{z}_{1:t})
&=\frac{p(\vec{z}_t\mid\vec{s}_t)\,p(\vec{s}_t\mid\vec{z}_{1:t-1})}
{p(\vec{z}_t\mid\vec{z}_{1:t-1})},\\
p(\vec{z}_t\mid\vec{z}_{1:t-1})
&=\int p(\vec{z}_t\mid\vec{s}_t)\,
p(\vec{s}_t\mid\vec{z}_{1:t-1})\,\mathrm{d}\vec{s}_t.
\end{aligned}$$

两式中，$\vec{s}_t\in\mathbb{R}^d$ 为待估状态，$p(\vec{s}_t\mid\vec{s}_{t-1})$ 编码运动规律，$p(\vec{z}_t\mid\vec{s}_t)$ 编码定位器误差特性；分母 $p(\vec{z}_t\mid\vec{z}_{1:t-1})$ 是边缘似然（归一化常数），保证后验密度全空间积分为 $1$（对一维角度状态，概率密度单位为 $\mathrm{deg}^{-1}$ 或 $\mathrm{rad}^{-1}$）。

本章后续出现的四大滤波器并非四套孤立公式，而是针对同一对积分方程的四种求解路线：

- **KF**：线性高斯模型下两重积分有精确闭式解，后验保持单高斯，只需递推均值与协方差；
- **EKF**：在预测均值处用一阶泰勒切平面把非线性函数局部线性化，再套用高斯解析更新；
- **UKF**：免去求导，挑选少量确定性 Sigma 点直接穿过原非线性函数，近似恢复积分的前两阶矩；
- **PF**：放弃单高斯形态假设，用大量随机带权样本做蒙特卡洛数值积分，可刻画偏斜与多峰后验。

不妨用仅含两格 $\{0^\circ,10^\circ\}$ 的离散方位模型走通一拍：上帧后验为 $[0.8,\ 0.2]$，转移规则为“$0.75$ 留原格、$0.25$ 跳邻格”。预测步按离散求和得先验 $[0.8\times 0.75+0.2\times 0.25,\ 0.8\times 0.25+0.2\times 0.75]=[0.65,\ 0.35]$，分布变平。

本帧收到观测后两格似然为 $[0.2,\ 0.6]$，逐格相乘得 $[0.13,\ 0.21]$，归一化分母为 $0.34$，更新后验变为 $[13/34,\ 21/34]\approx[0.382,\ 0.618]$，重心被新观测拉向 $10^\circ$。在连续高维非高斯场景中，上述积分通常没有闭式解，网格数值积分的开销又随状态维数指数增长，因此实际追踪必须按问题特性选用 KF、EKF、UKF 或 PF 近似求解。

**直觉先行：一维卡尔曼的“精度相加”律。** 在写出多维矩阵递推之前，先用一维标量看透卡尔曼更新的本质。把方差的倒数 $\tau=1/\sigma^2$ 称为**精度**（单位 $\mathrm{deg}^{-2}$）：方差越小，钟形曲线越尖锐，精度越高。设先验预测为高斯 $\mathcal{N}(\hat{s}^-,\sigma_{\mathrm{pred}}^2)$，独立新观测似然为 $\mathcal{N}(s,\sigma_{\mathrm{meas}}^2)$。把两高斯密度相乘时，指数里的二次项直接相加并按 $s$ 整理：

$$\frac{(s-\hat{s}^-)^2}{\sigma_{\mathrm{pred}}^2}+\frac{(z-s)^2}{\sigma_{\mathrm{meas}}^2}
=\left(\frac{1}{\sigma_{\mathrm{pred}}^2}+\frac{1}{\sigma_{\mathrm{meas}}^2}\right)s^2
-2\left(\frac{\hat{s}^-}{\sigma_{\mathrm{pred}}^2}+\frac{z}{\sigma_{\mathrm{meas}}^2}\right)s+C_0.$$

其中 $C_0$ 与 $s$ 无关。对照标准高斯二次型 $(s-\hat{s}^+)^2/\sigma_{\mathrm{post}}^2$ 的二次项与一次项系数，立刻读出**精度相加律**与精度加权均值：

$$\begin{aligned}
\frac{1}{\sigma_{\mathrm{post}}^2}&=\frac{1}{\sigma_{\mathrm{pred}}^2}+\frac{1}{\sigma_{\mathrm{meas}}^2},\\
\hat{s}^+&=\sigma_{\mathrm{post}}^2\left(\frac{\hat{s}^-}{\sigma_{\mathrm{pred}}^2}+\frac{z}{\sigma_{\mathrm{meas}}^2}\right)
=\hat{s}^-+\frac{\sigma_{\mathrm{pred}}^2}{\sigma_{\mathrm{pred}}^2+\sigma_{\mathrm{meas}}^2}(z-\hat{s}^-).
\end{aligned}$$

用一组可心算的数字体验这一机制：假设先验预测在 $18^\circ$、标准差 $\sigma_{\mathrm{pred}}=6.0^\circ$，对应精度 $1/36\approx 0.028\ \mathrm{deg}^{-2}$；当前定位在 $30^\circ$、标准差 $\sigma_{\mathrm{meas}}=3.0^\circ$，对应精度 $1/9\approx 0.111\ \mathrm{deg}^{-2}$。

两份独立证据精度直接相加得 $5/36\approx 0.139\ \mathrm{deg}^{-2}$，后验标准差收窄到 $\sigma_{\mathrm{post}}=\sqrt{36/5}\approx 2.68^\circ$，比先验和观测都准；新息前的权重 $K=36/(36+9)=0.80$ 正是标量卡尔曼增益，把后验均值拉到 $18^\circ+0.80\times(30^\circ-18^\circ)=27.6^\circ$，自然偏向精度高四倍的观测一侧（见下文图 155(a)）。

把上述“先外推、再按不确定度加权融合”的标量直觉推广到多维向量与矩阵，便得到**卡尔曼滤波（KF）的五步递推**（以 `[角度, 角速度]` 状态为例）：

1. **预测状态**：

    $$\hat{\vec{s}}^-_t = \mathbf{F}\hat{\vec{s}}_{t-1}.\tag{9-3}$$

2. **预测协方差**：

    $$\begin{aligned}
    \mathbf{P}^-_t&=\mathbf{F}\mathbf{P}_{t-1}\mathbf{F}^\top
    +\mathbf{Q}.
    \end{aligned}\tag{9-4}$$

    为什么预测协方差要在 $\mathbf{P}_{t-1}$ 左右夹乘 $\mathbf{F}$ 与 $\mathbf{F}^\top$？把状态方程式(9-2)减去预测式(9-3)，得先验预测误差 $\vec{e}_t^-=\vec{s}_t-\hat{\vec{s}}_t^-=\mathbf{F}\vec{e}_{t-1}+\vec{v}_t$。因为上帧误差 $\vec{e}_{t-1}$ 与本帧过程噪声 $\vec{v}_t$ 零均值且互不相关，取外积期望时交叉项消失，展开得到 $\mathbf{P}_t^-=\mathbb{E}[(\mathbf{F}\vec{e}_{t-1}+\vec{v}_t)(\mathbf{F}\vec{e}_{t-1}+\vec{v}_t)^\top]=\mathbf{F}\mathbb{E}[\vec{e}_{t-1}\vec{e}_{t-1}^\top]\mathbf{F}^\top+\mathbb{E}[\vec{v}_t\vec{v}_t^\top]=\mathbf{F}\mathbf{P}_{t-1}\mathbf{F}^\top+\mathbf{Q}$。可见 $\mathbf{F}$ 先把上一帧误差协方差映射并耦合到当前帧，$\mathbf{Q}$ 再叠加未建模运动的过程噪声。在初态误差不相关或同号互协方差的匀速外推下，角度方差会随缺测帧数持续增长（关于负互协方差的特殊反例见算例 9-1 后的易错辨析）。

3. **计算卡尔曼增益**：

    $$\begin{aligned}
    \mathbf{S}_t&=\mathbf{H}\mathbf{P}_t^-\mathbf{H}^\top+\mathbf{R},\\
    \mathbf{K}_t&=\mathbf{P}_t^-\mathbf{H}^\top\mathbf{S}_t^{-1}.
    \end{aligned}\tag{9-5}$$

    同理，把观测方程代入新息得 $\vec{\nu}_t=\vec{z}_t-\mathbf{H}\hat{\vec{s}}_t^-=\mathbf{H}\vec{e}_t^-+\vec{w}_t$，因先验误差 $\vec{e}_t^-$ 与本帧观测噪声 $\vec{w}_t$ 互不相关，取外积期望展开后同样在 $\mathbf{P}_t^-$ 两侧夹乘 $\mathbf{H}$ 与 $\mathbf{H}^\top$，得到总新息协方差 $\mathbf{S}_t=\mathbb{E}[\vec{\nu}_t\vec{\nu}_t^\top]=\mathbf{H}\mathbf{P}_t^-\mathbf{H}^\top+\mathbf{R}$。对标量方位观测（$p=1$），固定另一项时，较小的观测方差会增大角度增益，较小的预测角度方差会减小角度增益；这一标量单调直觉不能直接套用到一般多维矩阵增益的每个分量上。

4. **更新状态**：

    $$\begin{aligned}
    \nu_t&=\theta_t^{\mathrm{obs}}-\mathbf{H}\hat{\vec{s}}_t^-,\\
    \hat{\vec{s}}_t&=\hat{\vec{s}}_t^-+\mathbf{K}_t\nu_t.
    \end{aligned}\tag{9-6}$$

    第一行的差称为新息（innovation），度量本帧观测带来了多少超出先验预测的新信息；多维观测写作 $\vec{\nu}_t=\vec{z}_t-\mathbf{H}\hat{\vec{s}}_t^-$，其协方差正是第 3 步的 $\mathbf{S}_t$。

5. **更新协方差**：

    $$\begin{aligned}
    \mathbf{P}_t&=(\mathbf{I}-\mathbf{K}_t\mathbf{H})\mathbf{P}^-_t.
    \end{aligned}\tag{9-7}$$

方位角跨越表示区间边界时，式(9-6)的角度新息不能直接做普通实数减法。若系统将水平方位角主值固定在半开区间 $[-180^\circ,180^\circ)$，可定义最短圆周角环绕算子：

$$\begin{aligned}
b&=\alpha+180^\circ,\\
r&=b\bmod 360^\circ,\\
\operatorname{wrap}_{180}(\alpha)&=r-180^\circ.
\end{aligned}\tag{9-8}$$

这里 $\bmod$ 取与正除数同号的非负余数 $r\in[0^\circ,360^\circ)$。第 4 步先对原始角差 $\Delta\theta_t=\theta_t^{\mathrm{obs}}-\mathbf{H}\hat{\vec{s}}_t^-$ 施加环绕，即 $\nu_t=\operatorname{wrap}_{180}(\Delta\theta_t)$。

预测与更新结束后，也需把状态中的角度分量按式(9-8)规范回 $[-180^\circ,180^\circ)$；但角速度 $\dot{\theta}_t$ 属于切空间实数，不应做角度环绕。数值实现时宜保证输入角已处于主值区间附近再做差环绕，减少浮点尾数损失。

看一个直观例子：预测方位为 $+179^\circ$，本帧实测为 $-179^\circ$。在圆周上声源其实只跨过背向接缝顺时针走了 $+2^\circ$，直接相减却得 $-358^\circ$。如果不做环绕，滤波器会误以为目标向反方向转了近一整圈而把状态拉偏，后续新息门控也会把这条准确观测误判为野点。

当预测与观测恰好相差 $180^\circ$（对跖方向）时，顺逆时针弧长相等，式(9-8)按半开区间约定统一返回 $-180^\circ$，单靠当前新息符号无法判断真实转向。

此外，环绕算子只解决单峰局部高斯跨越人为接缝的问题：若真实后验横跨宽扇区或呈前后双峰，应改用圆周统计或粒子滤波；反之，贴墙线阵只在 $[-90^\circ,90^\circ]$ 有限扇区工作，两端并非物理相邻，不应套用 $360^\circ$ 环绕。

<a name="sec-9-2-2"></a>

#### 9.2.2 算例 9-1：卡尔曼滤波单步复算

在深入证明最优增益与统计门控之前，先用一组完整的手算数字，从头到尾走通式(9-3)～式(9-7)的一次预测与更新，把抽象矩阵“算活”。

**输入与模型口径。** 考察相对阵列方位平缓移动的单个声源（说话人原地仅转头通常不改变声源空间位置）。取两维状态 $\vec{s}_t=[\theta_t,\dot{\theta}_t]^\top$，单位分别为度（$\mathrm{deg}$）与度/帧（$\mathrm{deg/frame}$）。本步输入如下：

- 上一帧后验均值：$\hat{\vec{s}}_{t-1}=[30,\ 0.5]^\top$（方位 $30^\circ$，角速度 $+0.5^\circ/\mathrm{frame}$）；
- 上一帧后验协方差：$\mathbf{P}_{t-1}=\operatorname{diag}(4,0.25)$（角度标准差 $2^\circ$，角速度标准差 $0.5\ \mathrm{deg/frame}$，初始不相关）；
- 状态转移矩阵（$1$ 帧匀速外推）：$\mathbf{F}=\begin{bmatrix}1&1\\0&1\end{bmatrix}$；
- 过程噪声协方差：$\mathbf{Q}=\begin{bmatrix}0.1&0\\0&0.01\end{bmatrix}$（$\mathbf{Q}$ 越大代表运动先验越宽松）；
- 观测模型与读数：$\mathbf{H}=[1,\ 0]$，本帧测得 $\theta_t^{\mathrm{obs}}=32^\circ$，标量观测方差 $R=25\ \mathrm{deg}^2$（对应单帧标准差 $5^\circ$，比先验预测粗糙）。

**第 1 步：状态预测** $\hat{\vec{s}}_t^-=\mathbf{F}\hat{\vec{s}}_{t-1}$。把上一帧角速度累加到角度上：

$$\begin{aligned}
\hat{\vec{s}}_t^-&=\begin{bmatrix}1&1\\0&1\end{bmatrix}
\begin{bmatrix}30\\0.5\end{bmatrix}
=\begin{bmatrix}30+0.5\\0.5\end{bmatrix}
=\begin{bmatrix}30.5\\0.5\end{bmatrix}.
\end{aligned}$$

尚未看新观测前，模型外推声源到达 $30.5^\circ$，角速度维持 $0.5^\circ/\mathrm{frame}$。

**第 2 步：协方差预测**（按式(9-4)计算 $\mathbf{P}_t^-$）。先算 $\mathbf{F}\mathbf{P}_{t-1}$，再右乘 $\mathbf{F}^\top=\begin{bmatrix}1&0\\1&1\end{bmatrix}$：

$$\begin{aligned}
\mathbf{F}\mathbf{P}_{t-1}
&=\begin{bmatrix}1&1\\0&1\end{bmatrix}
\begin{bmatrix}4&0\\0&0.25\end{bmatrix}
=\begin{bmatrix}4&0.25\\0&0.25\end{bmatrix},\\
\mathbf{F}\mathbf{P}_{t-1}\mathbf{F}^\top
&=\begin{bmatrix}4+0.25&0.25\\0.25&0.25\end{bmatrix}
=\begin{bmatrix}4.25&0.25\\0.25&0.25\end{bmatrix}.
\end{aligned}$$

即便尚未加上 $\mathbf{Q}$，左上角角度方差已从 $4$ 涨到 $4.25$，非对角元也出现 $+0.25$ 的正相关——角速度原本存在 $0.25$ 的方差，外推一帧后，速度估偏多少就会同方向带偏角度预测。接着加上过程噪声 $\mathbf{Q}$：

$$\begin{aligned}
\mathbf{P}_t^-&=\begin{bmatrix}4.25&0.25\\0.25&0.25\end{bmatrix}
+\begin{bmatrix}0.1&0\\0&0.01\end{bmatrix}
=\begin{bmatrix}4.35&0.25\\0.25&0.26\end{bmatrix}.
\end{aligned}$$

此时预测角度标准差为 $\sqrt{4.35}\approx 2.09^\circ$。

**第 3 步：计算卡尔曼增益** $\mathbf{K}_t=\mathbf{P}_t^-\mathbf{H}^\top S_t^{-1}$。由于 $\mathbf{H}=[1,\ 0]$ 只提取角度维，$\mathbf{H}\mathbf{P}_t^-\mathbf{H}^\top$ 直接挑出左上角元素 $4.35$，标量新息方差为

$$\begin{aligned}
S_t&=\mathbf{H}\mathbf{P}_t^-\mathbf{H}^\top+R
=4.35+25=29.35\ \mathrm{deg}^2.
\end{aligned}$$

分子 $\mathbf{P}_t^-\mathbf{H}^\top=[4.35,\ 0.25]^\top$ 恰好是 $\mathbf{P}_t^-$ 的第一列，除以 $S_t$ 得 $2\times 1$ 增益向量：

$$\begin{aligned}
\mathbf{K}_t&=\frac{1}{29.35}\begin{bmatrix}4.35\\0.25\end{bmatrix}
\approx\begin{bmatrix}0.148\\0.0085\end{bmatrix}.
\end{aligned}$$

未截断的六位小数依次为 $K_1\approx 0.148211$ 与 $K_2\approx 0.008518$。这两个分量物理意义非常直观：由于观测方差（$25$）远大于预测角度方差（$4.35$），角度只采纳约 $14.8\%$ 的本帧新息；而定位器虽未测角速度，却借助正互协方差 $P_{21}^-=0.25>0$ 顺带把角速度上调了 $K_2\approx 0.0085\ (\mathrm{frame})^{-1}$。

**第 4 步：状态更新** $\hat{\vec{s}}_t=\hat{\vec{s}}_t^-+\mathbf{K}_t\nu_t$。本帧角度新息为 $\nu_t=32^\circ-30.5^\circ=1.5^\circ$（未跨越 $\pm 180^\circ$），代入精确分数增益得

$$\begin{aligned}
\hat{\vec{s}}_t&=\begin{bmatrix}30.5\\0.5\end{bmatrix}
+\frac{1.5}{29.35}\begin{bmatrix}4.35\\0.25\end{bmatrix}
\approx\begin{bmatrix}30.722317\\0.512777\end{bmatrix}.
\end{aligned}$$

更新后方位角为 $30.72^\circ$，落在预测 $30.5^\circ$ 与粗糙观测 $32^\circ$ 之间并偏向更可信的预测一侧；角速度同步微调至 $0.513^\circ/\mathrm{frame}$。

**第 5 步：协方差更新**（按式(9-7)计算 $\mathbf{P}_t$）。手算时应代入未舍入的精确分数增益 $\mathbf{K}_t=[4.35,\ 0.25]^\top/29.35$，避免中途截断导致末位失真或破坏矩阵对称性：

$$\begin{aligned}
\mathbf{I}-\mathbf{K}_t\mathbf{H}
&=\begin{bmatrix}1-4.35/29.35&0\\-0.25/29.35&1\end{bmatrix}
=\begin{bmatrix}25/29.35&0\\-0.25/29.35&1\end{bmatrix},\\
\mathbf{P}_t&=(\mathbf{I}-\mathbf{K}_t\mathbf{H})\mathbf{P}_t^-
\approx\begin{bmatrix}3.705&0.213\\0.213&0.258\end{bmatrix}.
\end{aligned}$$

逐项核对精确分数：$P_{11}=25\times 4.35/29.35\approx 3.705281$，$P_{12}=P_{21}=25\times 0.25/29.35\approx 0.212947$，$P_{22}=0.26-0.25^2/29.35\approx 0.257871$，全算完后再统一保留三位小数。

**结果解读与失效边界。** 融合观测后，角度方差从 $4.35\ \mathrm{deg}^2$ 降至 $3.705\ \mathrm{deg}^2$（标准差从 $2.09^\circ$ 收窄到约 $1.92^\circ$）。可见只要单帧观测无偏且方差标定准确，即便标准差高达 $5^\circ$，融合后依然比单靠预测或单靠观测更准。

若下一帧说话人停顿而无有效观测，则跳过第 3～5 步，只执行第 1、2 步外推状态并让方差自然增大，这正是 §9.4“静默保持”的数学机制。反之，若声源突然急停转向，或本帧 $32^\circ$ 换成 $85^\circ$ 的墙面反射假峰且未加门控，账面协方差虽照样缩小，真实误差却会显著恶化。

> **易错辨析：预测步的每个方差分量一定会增大吗？**
>
> 在算例 9-1 中，初态误差不相关（非对角元为 $0$），角度方差由 $4$ 涨到 $4.35$。但“式(9-4)叠加半正定项 $\mathbf{Q}$”并不等价于“每个对角元必大于上一帧”。例如取对称正定初态 $\mathbf{P}=\begin{bmatrix}4&-1\\-1&1\end{bmatrix}$（行列式 $3>0$）与 $\mathbf{Q}=\mathbf{0}$，经 $\mathbf{F}=\begin{bmatrix}1&1\\0&1\end{bmatrix}$ 外推一步后，负互协方差引起的误差抵消反而使左上角角度方差由 $4$ 降至 $3$：$\mathbf{P}^-=\begin{bmatrix}3&0\\0&1\end{bmatrix}$。只是在常见的不相关或正相关匀速外推情形下，角度方差才会随缺测帧数单调递增。

#### 增益为什么按不确定度加权

走通了算例 9-1，我们顺着 §9.2.1 的一维“精度相加”直觉，进一步回答两个基础问题：不依赖高斯假设时，多维矩阵增益式(9-5)为什么同样是最优的？工程代码又为什么常把式(9-7)换成更长一截的 **Joseph 稳定形式**？下面借助半正定矩阵定义与矩阵迹求导规则（见[附录 C §18.4.1](18_appendix-advanced-math.md#sec-18-4-1)）完成一般多维证明。

![图155：卡尔曼滤波精度相加更新直觉与二维新息马氏距离门控](../figures/fig155_kalman_precision_chi2_gate.png)

先借图 155 把本节的“更新”与下一节的“门控”放在同一视野里对照：

- **左图 (a)** 完整复现了 §9.2.1 的精度相加示例：宽先验（$18^\circ,\ \sigma_{\mathrm{pred}}=6.0^\circ$）与较尖观测（$30^\circ,\ \sigma_{\mathrm{meas}}=3.0^\circ$）相乘后，总精度叠至 $0.139\ \mathrm{deg}^{-2}$，绿色后验钟形更尖（$\sigma_{\mathrm{post}}=2.68^\circ$），中心 $27.6^\circ$ 偏向高精观测（$K=0.80$）。
- **右图 (b)** 展示二维观测新息平面（$p=2$，$(\nu_\theta,\nu_{\dot\theta})$）上的 $\chi_2^2$ 门控椭圆（$95\%$ 门限 $5.99$ 与 $99\%$ 门限 $9.21$）：正常量测（蓝点）落在椭圆内被接收，右下角平方马氏距离高达 $d_M^2=24.0>9.21$ 的墙面反射野点（红叉）在进入更新前即被拦截；当系统仅观测单一水平方位角（$p=1$）时，这一二维椭圆门控退化为 $\chi_1^2$ 一维新息区间（$95\%$ 门限 $3.84$、$99\%$ 门限 $6.63$）。

现在将标量精度加权推广到一般多维矩阵，且不依赖高斯分布假设。对**任意**给定的线性增益矩阵 $\mathbf{K}_t\in\mathbb{R}^{d\times p}$，将观测方程 $\vec{z}_t=\mathbf{H}\vec{s}_t+\vec{w}_t$ 代入更新量 $\mathbf{K}_t(\vec{z}_t-\mathbf{H}\hat{\vec{s}}_t^-)$，后验估计误差 $\vec{e}_t=\vec{s}_t-\hat{\vec{s}}_t$ 可写成先验误差 $\vec{e}_t^-=\vec{s}_t-\hat{\vec{s}}_t^-$ 与观测噪声 $\vec{w}_t$ 的线性组合：

$$\begin{aligned}
\vec{e}_t
&=\vec{s}_t-\hat{\vec{s}}_t^-
-\mathbf{K}_t(\mathbf{H}\vec{e}_t^-+\vec{w}_t)\\
&=(\mathbf{I}-\mathbf{K}_t\mathbf{H})\vec{e}_t^-
-\mathbf{K}_t\vec{w}_t.
\end{aligned}$$

在给定更新前历史信息的条件下，先验误差 $\vec{e}_t^-$ 与观测噪声 $\vec{w}_t$ 零均值且互不相关，协方差分别为 $\mathbf{P}_t^-$ 与 $\mathbf{R}$。只要增益 $\mathbf{K}_t$ 在该条件下固定（即便它并非最优），计算条件外积期望时交叉项为零，便得到 **Joseph 协方差更新式**：

$$\begin{aligned}
\mathbf{A}_t&=\mathbf{I}-\mathbf{K}_t\mathbf{H},\\
\mathbf{P}_t&=\mathbf{A}_t\mathbf{P}_t^-\mathbf{A}_t^\top
+\mathbf{K}_t\mathbf{R}\mathbf{K}_t^\top.
\end{aligned}\tag{9-9}$$

若门控或增益还依赖本轮新息，就不能直接把它提到期望外面；此时式(9-9)仍可作为保持半正定的名义协方差递推，真实误差协方差需另行验证（详见[第 6 章卡尔曼 AEC 推导](06_aec.md)）。

有了式(9-9)，求最优增益就变成一道极值题：挑选 $\mathbf{K}_t$ 使后验均方误差总和——即协方差的迹 $J(\mathbf{K}_t)=\operatorname{tr}(\mathbf{P}_t)$——最小。先核对一维标量情形（$d=p=1,H=1$）：后验误差为 $e^+=(1-k)e^--kw$，对 $k$ 求导令其为零：

$$\begin{aligned}
J(k)&=\mathbb{E}[(s-\hat{s}^+)^2]=(1-k)^2P^-+k^2R,\\
J'(k)&=-2(1-k)P^-+2kR=0,\\
k_*&=\frac{P^-}{P^-+R}.
\end{aligned}\tag{9-10}$$

代入 $P^-=4\ \mathrm{deg}^2,R=1\ \mathrm{deg}^2$ 核对精度相加律与式(9-10)：先验精度 $1/4$ 加观测精度 $1$ 得总精度 $5/4$，故 $P^+=4/5\ \mathrm{deg}^2$；式(9-10)同样给出 $k_*=4/5$ 与 $P^+=(1/5)^2\times 4+(4/5)^2\times 1=4/5\ \mathrm{deg}^2$。反过来，若观测带有未建模的混响固定偏置，盲目调小 $R$ 反而会把状态拉向偏置方向。

把同样的求导推广到多维矩阵：记 $\mathbf{S}_t=\mathbf{H}\mathbf{P}_t^-\mathbf{H}^\top+\mathbf{R}$，将式(9-9)展开得

$$\begin{aligned}
\mathbf{P}_t
&=\mathbf{P}_t^--\mathbf{K}_t\mathbf{H}\mathbf{P}_t^-
-\mathbf{P}_t^-\mathbf{H}^\top\mathbf{K}_t^\top
+\mathbf{K}_t\mathbf{S}_t\mathbf{K}_t^\top.
\end{aligned}$$

由矩阵迹的性质可知，转置不改变方阵对角线之和（$\operatorname{tr}(\mathbf{M}^\top)=\operatorname{tr}(\mathbf{M})$）；结合 $\mathbf{P}_t^-$ 对称，式中的两个交叉线性项互为转置，因而迹完全相等：$\operatorname{tr}(\mathbf{P}_t^-\mathbf{H}^\top\mathbf{K}_t^\top)=\operatorname{tr}\bigl((\mathbf{K}_t\mathbf{H}\mathbf{P}_t^-)^\top\bigr)=\operatorname{tr}(\mathbf{K}_t\mathbf{H}\mathbf{P}_t^-)$，合并后恰好带出系数 $-2$，即 $\operatorname{tr}(\mathbf{P}_t)=\operatorname{tr}(\mathbf{P}_t^-)-2\operatorname{tr}(\mathbf{K}_t\mathbf{H}\mathbf{P}_t^-)+\operatorname{tr}(\mathbf{K}_t\mathbf{S}_t\mathbf{K}_t^\top)$。再套用矩阵迹梯度规则——线性项 $\operatorname{tr}(\mathbf{K}\mathbf{B})$ 对 $\mathbf{K}$ 的梯度为 $\mathbf{B}^\top$、对称二次项 $\operatorname{tr}(\mathbf{K}\mathbf{S}\mathbf{K}^\top)$ 的梯度为 $2\mathbf{K}\mathbf{S}$——结合 $\mathbf{P}_t^-$ 与 $\mathbf{S}_t$ 的对称性，对 $\mathbf{K}_t$ 求偏导并令其为零：

$$\begin{aligned}
\frac{\partial\operatorname{tr}(\mathbf{P}_t)}{\partial\mathbf{K}_t}
&=-2(\mathbf{H}\mathbf{P}_t^-)^\top
+2\mathbf{K}_t\mathbf{S}_t
=-2\mathbf{P}_t^-\mathbf{H}^\top
+2\mathbf{K}_t\mathbf{S}_t=\mathbf{0},\\
\mathbf{K}_t&=\mathbf{P}_t^-\mathbf{H}^\top\mathbf{S}_t^{-1}.
\end{aligned}$$

这正是式(9-5)的最优卡尔曼增益。把 $\mathbf{K}_t\mathbf{S}_t=\mathbf{P}_t^-\mathbf{H}^\top$ 代回上面 $\mathbf{P}_t$ 展开式的末项，正负两项直接抵消，剩下式(9-7)的简写：

$$\begin{aligned}
\mathbf{P}_t&=\mathbf{P}_t^--\mathbf{K}_t\mathbf{H}\mathbf{P}_t^--\mathbf{P}_t^-\mathbf{H}^\top\mathbf{K}_t^\top+(\mathbf{P}_t^-\mathbf{H}^\top)\mathbf{K}_t^\top\\
&=\mathbf{P}_t^--\mathbf{K}_t\mathbf{H}\mathbf{P}_t^-=(\mathbf{I}-\mathbf{K}_t\mathbf{H})\mathbf{P}_t^-.
\end{aligned}$$

**Joseph 形式对称半正定性的直接证明。** 对任意非零向量 $\vec{u}\in\mathbb{R}^d$，左右乘到式(9-9)两侧，并记辅助向量 $\vec{v}=\mathbf{A}_t^\top\vec{u}\in\mathbb{R}^d$ 与 $\vec{y}=\mathbf{K}_t^\top\vec{u}\in\mathbb{R}^p$：

$$\begin{aligned}
\vec{u}^\top\mathbf{P}_t\vec{u}
&=\vec{u}^\top\mathbf{A}_t\mathbf{P}_t^-\mathbf{A}_t^\top\vec{u}
+\vec{u}^\top\mathbf{K}_t\mathbf{R}\mathbf{K}_t^\top\vec{u}\\
&=\vec{v}^\top\mathbf{P}_t^-\vec{v}
+\vec{y}^\top\mathbf{R}\vec{y}\ge 0.
\end{aligned}$$

逐项代读：只要输入协方差满足 $\mathbf{P}_t^-\succeq\mathbf{0}$ 且 $\mathbf{R}\succeq\mathbf{0}$，右端两个二次型各自非负，其和必非负，故 $\mathbf{P}_t\succeq\mathbf{0}$；同时每项在转置下不变，天然保持对称。相比之下，简式(9-7)写成大数相减 $\mathbf{P}_t^--\mathbf{K}_t\mathbf{H}\mathbf{P}_t^-$，在高信噪比（$\mathbf{K}_t\mathbf{H}\approx\mathbf{I}$）或次优增益下容易因舍入破坏对称性甚至出现负方差。

用一个极简手算例验证这一差别：仍取 $P^-=4\ \mathrm{deg}^2,R=1\ \mathrm{deg}^2,H=1$，假设工程上对增益做了限幅，采用次优增益 $k=1/2$（而非最优 $4/5$）。Joseph 式(9-9)算出真实的后验方差 $(1-1/2)^2\cdot 4+(1/2)^2\cdot 1=1.25\ \mathrm{deg}^2$；若误套仅对最优增益成立的简式 $(1-k)P^-$，则会错得 $2.0\ \mathrm{deg}^2$。

若进一步取过冲增益 $k=1.2$，简式甚至给出荒谬的负方差 $-0.8\ \mathrm{deg}^2$，而 Joseph 式仍准确给出 $(-0.2)^2\cdot 4+1.2^2\cdot 1=1.60\ \mathrm{deg}^2>0$。

失效边界：Joseph 形式的半正定保证依赖输入 $\mathbf{P}_t^-\succeq\mathbf{0}$ 与 $\mathbf{R}\succeq\mathbf{0}$ 自身无误；若上游协方差已被非法修改为不定矩阵（存在负特征值），式(9-9)无法自动修复，工程实现前仍应校验输入矩阵的对称性与半正定性。

#### 新息门控与协方差有效性

房间强反射常在远离真实声源的方位产生瞬态假峰，送入更新步前需检验新息相对于预测不确定度是否合理。令 $\vec{\nu}_t\in\mathbb{R}^p$ 为新息向量、$\mathbf{S}_t$ 为新息协方差，归一化新息平方（Normalized Innovation Squared，NIS，又称平方马氏距离）定义为

$$\begin{aligned}
\epsilon_\nu&=\vec{\nu}_t^\top\mathbf{S}_t^{-1}\vec{\nu}_t,\\
p=1:\quad\epsilon_\nu&=\nu_t^2/S_t.
\end{aligned}\tag{9-11}$$

在线性高斯模型一致、数据关联无误且 $\mathbf{S}_t$ 正定的前提下，**门控筛选之前**的 $\epsilon_\nu$ 服从自由度为 $p$ 的卡方分布 $\chi_p^2$。这一结论借助 Cholesky 分解（见[第 0 章 §0.3](00_math-foundations.md#sec-0-3)）四步即可看清：因 $\mathbf{S}_t$ 对称正定，存在下三角矩阵 $\mathbf{L}$ 使 $\mathbf{S}_t=\mathbf{L}\mathbf{L}^\top$，定义白化新息向量 $\tilde{\vec{\nu}}_t=\mathbf{L}^{-1}\vec{\nu}_t$，则

$$\begin{aligned}
\mathbb{E}[\tilde{\vec{\nu}}_t]&=\mathbf{L}^{-1}\mathbb{E}[\vec{\nu}_t]=\vec{0},\\
\mathbb{E}[\tilde{\vec{\nu}}_t\tilde{\vec{\nu}}_t^\top]&=\mathbf{L}^{-1}\mathbf{S}_t\mathbf{L}^{-\top}=\mathbf{L}^{-1}(\mathbf{L}\mathbf{L}^\top)\mathbf{L}^{-\top}=\mathbf{I}_p,\\
\epsilon_\nu&=\vec{\nu}_t^\top(\mathbf{L}\mathbf{L}^\top)^{-1}\vec{\nu}_t=(\mathbf{L}^{-1}\vec{\nu}_t)^\top(\mathbf{L}^{-1}\vec{\nu}_t)\\
&=\|\tilde{\vec{\nu}}_t\|_2^2=\sum_{i=1}^p \tilde{\nu}_{t,i}^2.
\end{aligned}$$

高斯向量经线性变换仍是高斯向量，协方差化为单位阵 $\mathbf{I}_p$ 意味着白化后的 $p$ 个分量相互独立且各自服从标准正态分布 $\mathcal{N}(0,1)$，它们的平方和按定义正好服从 $\chi_p^2$。用一组二维对角手算感受白化的尺度归一：若二维不相关新息 $\vec{\nu}=[4^\circ,\ 1^\circ/\mathrm{frame}]^\top$、$\mathbf{S}=\operatorname{diag}(4,\ 0.25)$（标准差 $2^\circ$ 与 $0.5^\circ/\mathrm{frame}$），白化后变成各自除以标准差的无量纲向量 $[4/2,\ 1/0.5]^\top=[2,\ 2]^\top$，平方马氏距离 $\epsilon_\nu=2^2+2^2=8$，落入图 155(b) 的 $95\%$ 门限（$5.99$）之外、$99\%$ 门限（$9.21$）之内；一维 $p=1$ 时，$\epsilon_\nu\le 9$ 对应正态 $3\sigma$ 区间，理论拒真率约 $0.27\%$（滤波器一致性检验框架详见 Bar-Shalom、Li 与 Kirubarajan 2001）。

工程上用式(9-11)剔除异常野点时，需要注意四条边界：

1. 观测落入门内并不等于“该观测来自目标的后验概率为 $99.7\%$”；
2. 剔除超门限样本后，留存新息服从截断分布，不能再直接套用未截断的 $\chi_p^2$ 检验；
3. 圆周角高斯近似只在误差集中于窄角区时有效（跨 $\pm 180^\circ$ 环绕对门控的影响见练习 [E09-05](#e09-05)）；
4. NIS 无量纲：把角度从度换算为弧度（乘 $a=\pi/180$）时，协方差 $\mathbf{P},\mathbf{Q},\mathbf{R}$ 必须同步乘 $a^2$ 才能保持 $\epsilon_\nu$ 不变，漏改协方差会让 $\epsilon_\nu$ 虚缩约 $3.05\times 10^{-4}$ 倍而使门控失效。

除了单帧野点，高重叠 STFT 帧（如 $75\%$ 重叠）还会带来相邻观测噪声的强时间相关性。如果仍套用白噪声独立更新，就会造成严重的账面过度自信，甚至让真实均方误差变差。

考察一个最小解析对照：标量静止先验 $x\sim\mathcal{N}(0,1)$ 连续收到两条单位读数 $z_1=1,z_2=1$，但两帧噪声相关系数为 $\rho$（$|\rho|<1$）。若把两帧拆成两次标量更新，标准白噪声方程里无处安放跨帧相关 $\rho$；只有把两帧打包成一次二维联合观测 $\vec{z}=[1,\ 1]^\top=\begin{bmatrix}1\\1\end{bmatrix}x+\vec{w}$（于是观测矩阵为两行一列 $\mathbf{H}=[1,\ 1]^\top$），才能用 $2\times 2$ 噪声协方差 $\mathbf{R}=\begin{bmatrix}1&\rho\\\rho&1\end{bmatrix}$ 如实表达相关性。由于共享先验方差 $P^-=1$ 进入两条观测，联合新息协方差为 $\mathbf{S}=\mathbf{H}P^-\mathbf{H}^\top+\mathbf{R}=\begin{bmatrix}2&1+\rho\\1+\rho&2\end{bmatrix}$。

写出 $2\times 2$ 矩阵的行列式 $\det(\mathbf{S})=4-(1+\rho)^2=(1-\rho)(3+\rho)$，求逆后再按行向量 $\mathbf{H}^\top=[1,\ 1]$ 左乘矩阵，可以看到分子公因子 $1-\rho$ 如何精确约去：

$$\begin{aligned}
\mathbf{S}^{-1}&=\frac{1}{(1-\rho)(3+\rho)}
\begin{bmatrix}2&-(1+\rho)\\-(1+\rho)&2\end{bmatrix},\\
\mathbf{H}^\top\mathbf{S}^{-1}&=\frac{[1,\ 1]}{(1-\rho)(3+\rho)}
\begin{bmatrix}2&-(1+\rho)\\-(1+\rho)&2\end{bmatrix}
=\frac{[2-(1+\rho),\ -(1+\rho)+2]}{(1-\rho)(3+\rho)}
=\frac{[1-\rho,\ 1-\rho]}{(1-\rho)(3+\rho)},\\
\mathbf{K}&=P^-\mathbf{H}^\top\mathbf{S}^{-1}
=\frac{[1,\ 1]}{3+\rho}.
\end{aligned}$$

再代入状态更新 $m^+=\mathbf{K}\vec{z}$ 与协方差更新 $P^+=P^--\mathbf{K}\mathbf{H}P^-$，得到精确后验：

$$\begin{aligned}
\mathbf{K}&=\frac{[1,\ 1]}{3+\rho},\\
m^+&=\frac{2}{3+\rho},\\
P^+&=1-\mathbf{K}\mathbf{H}=\frac{1+\rho}{3+\rho}.
\end{aligned}\tag{9-12}$$

现在对比忽略相关性的“天真独立融合器”：它误设 $\rho=0$，固定采用次优增益 $\mathbf{K}_{\mathrm{naive}}=[1/3,\ 1/3]$，账面始终声称后验方差为 $1/3$。将 $\mathbf{K}_{\mathrm{naive}}$ 与真实噪声协方差 $\mathbf{R}$ 代入 Joseph 式(9-9)，可算出该天真融合器的**真实均方误差**：

$$\begin{aligned}
\mathrm{MSE}_{\mathrm{naive}}
&=\bigl(1-\mathbf{K}_{\mathrm{naive}}\mathbf{H}\bigr)^2 P^-
+\mathbf{K}_{\mathrm{naive}}\mathbf{R}\mathbf{K}_{\mathrm{naive}}^\top\\
&=\left(\frac{1}{3}\right)^2\cdot 1
+\frac{1+1+2\rho}{9}
=\frac{3+2\rho}{9}.
\end{aligned}$$

代入 $\rho=0.9$ 可以看清三组数字的落差：精确最优后验方差为 $19/39\approx 0.487$；天真独立融合器的账面方差虚报为 $1/3\approx 0.333$，但它的真实均方误差其实高达 $(3+1.8)/9=8/15\approx 0.533$，比最优值还差。当 $\rho\to 1$ 时，最优方差退化为单次观测极限 $1/2$，而天真融合器的真实均方误差升至 $5/9\approx 0.556$，反而比只用一条观测更差。

图 56 集中展示了 §9.1 式(9-1)的仅测方位尺度歧义与式(9-12)的相关观测信息衰减（完整复算见练习 [E09-17](#e09-17)）：

![图56 相关观测与仅测方位的尺度信息](../figures/fig56_tracking_information.png)

读图 56 的三幅子图可以对照信息不足与信息重复两条对称边界：

- **左上子图 (a)** 在平面坐标 $(x,y)$（$\mathrm{m}$）下画出基准轨迹 $\vec{p}(t)=(1+t,2)$ 与两倍轨迹 $2\vec{p}(t)=(2+2t,4)$，原点处固定阵列在 $t=0,1,2\ \mathrm{s}$ 发出的射线同时穿过两轨对应点；
- **右上子图 (b)** 显示两轨瞬时方位角曲线全时段精确重合，直观印证单个固定阵列仅测方位无法解耦距离与速度尺度；
- **下方通栏子图 (c)** 横轴为两次观测噪声的相关系数 $\rho\in[0,1)$、纵轴为后验方差 / 真实 MSE：蓝色实线 $P^+=(1+\rho)/(3+\rho)$ 随相关性升高从 $1/3$ 退化至单观测极限 $1/2$；红色虚线始终停在误报的账面方差 $1/3$；而橙色点划线标出的天真估计器真实均方误差 $(3+2\rho)/9$ 从 $1/3$ 线性攀升至 $\rho\to 1$ 处的 $5/9\approx 0.56$，远高于账面读数。

#### 固定增益与单目标方法的选择

走通了线性卡尔曼递推，下面横向对比六类单目标声源追踪方法的核心假设、优缺点与适用场景。

其中 $\alpha$-$\beta$ / $\alpha$-$\beta$-$\gamma$ 滤波器用离线选定的常系数替代式(9-5)的时变增益，省去了每帧协方差递推。当采样间隔、运动模型与噪声方差长期恒定，且常系数恰好取代数 Riccati 方程稳态解时，它与稳态 KF 等价；一旦帧率抖动或信噪比剧变，固定增益便无法自动重配权重（详见 [Ekstrand 2012, §9.1](https://doi.org/10.1155/2012/870890) 与 [Kosuge 与 Ito 2002](https://doi.org/10.9746/sicetr1965.38.361)）。

| 方法 | 原理 | 优点 | 缺点 | 适用 |
|---|---|---|---|---|
| 滑动平均/中值/直方图众数 | 平均为线性平滑；中值/众数为非线性汇总 | 结构简单，不需递推协方差 | 隐含局部平稳假设；延迟大、跟不上机动、多源混杂 | 目标缓慢、观测较密时的基线 |
| α-β / α-β-γ | 用固定增益修正位置、速度（及加速度）预测 | 在线不必反复求 Riccati 递推 | 经验增益未必最优；统计条件变化时不能自行适配 | 采样周期和运动条件较稳定、资源受限的单目标追踪 |
| **卡尔曼滤波 KF** | 高斯线性贝叶斯递推（预测+新息加权更新） | 在线性高斯模型正确时得到最小均方误差估计 | 稠密实现随状态维数 $d$、观测维数 $p$ 约为 $O(d^3+p^3)$；标量 DOA 更新可更低，但仍需在目标硬件计时；抗野点差、需调 $\mathbf{Q}/\mathbf{R}$ | 观测质量较好且模型近似成立 |
| EKF（扩展卡尔曼滤波）/UKF（无迹卡尔曼滤波） | 一阶线性化/无迹变换处理非线性 | 可处理位置到角度的非线性观测 | EKF 对线性化误差敏感；标准对称/缩放 UKF 常传播 $2L+1$ 个 Sigma 点，其他变体点数不同 | 分布式阵列位置级追踪 |
| IMM 交互多模型 | 按模式转移概率混合各模型初始状态，再分别预测、更新，以新息似然更新模式权重并融合 | 可在多个预设运动模式之间平滑切换 | 计算量随模型数增加；未包含的运动模式仍会失配，且需标定模型转移概率 | 包含启动、停止和匀速段的机动场景 |
| **粒子滤波（Particle Filter，PF）/序贯重要性重采样（Sequential Importance Resampling，SIR）** | 带权粒子近似后验；预测、加权、按需重采样 | 能表示非线性、非高斯和多峰后验 | 鲁棒性取决于似然与杂波模型；会权重退化和样本贫化 | 观测多峰或运动模型明显非线性 |

阅读上表做选型时，可沿两条主轴逐级升级：第一条轴看**运动规律是否单一**——平缓单源用两维常速度 KF 即可（$d=2,p=1$ 时每帧仅需十余次标量乘加），若在站立与快走间频繁切换则升级为 IMM；第二条轴看**观测映射与噪声分布**——单阵远场纯角度追踪属线性观测，多阵列位置融合走 EKF/UKF，强混响下直达峰与反射峰并存时则适合带杂波混合似然的圆周粒子滤波。

<a name="sec-9-2-3"></a>

#### 9.2.3 运动模型切换与非线性观测

初读追踪文献时容易把两类正交设计混在一起：匀速、阻尼速度与停走切换回答“声源随时间遵循什么运动规律”，而 EKF、UKF 与粒子滤波回答“非线性函数怎样传播概率分布或二阶矩”。两者可以自由组合——例如在分布式阵列位置追踪中，IMM 的每个运动模式内部都可各自运行一个 EKF 或 UKF。

#### 非等间隔运动与过程噪声 [★★ 进阶选读]

**（1）非均匀步长下的连续白加速度积分。** 算例 9-1 把帧率藏进了“每帧”单位里；真实嵌入式系统中，跳帧、语音门控或跨传感器异步到达都会产生非均匀时间步长 $h>0$（$\mathrm{s}$）。以秒计时，取角运动状态 $\vec{s}=[\theta,\dot{\theta}]^\top$（$\mathrm{deg}$、$\mathrm{deg/s}$）。若角速度受功率谱密度（连续强度）为 $q$ 的连续时间零均值白角加速度驱动，距本步终点还剩时长 $u\in[0,h]$ 的一次微小加速度冲激，会让终点角速度变化 $1$ 份、角度经时长 $u$ 累积变化 $u$ 份，其终点误差外积核为 $\begin{bmatrix}u\\1\end{bmatrix}[u,\ 1]=\begin{bmatrix}u^2&u\\u&1\end{bmatrix}$。逐项在 $[0,h]$ 上积分（$\int_0^h u^2\mathrm{d}u=h^3/3$、$\int_0^h u\,\mathrm{d}u=h^2/2$、$\int_0^h 1\,\mathrm{d}u=h$，完整推导见练习 [E09-04](#e09-04)），便得到时间自洽的转移矩阵与过程噪声协方差：

$$\mathbf{F}(h)=\begin{bmatrix}1&h\\0&1\end{bmatrix},\qquad
\mathbf{Q}(h)=q\begin{bmatrix}h^3/3&h^2/2\\h^2/2&h\end{bmatrix}.\tag{9-13}$$

当角度取 $\mathrm{deg}$ 时，$q$ 的量纲为 $\mathrm{deg}^2/\mathrm{s}^3$，矩阵三类元素量纲依次为 $\mathrm{deg}^2$、$\mathrm{deg}^2/\mathrm{s}$ 与 $\mathrm{deg}^2/\mathrm{s}^2$。

按传播律验证 $\mathbf{Q}(2h)=\mathbf{F}(h)\mathbf{Q}(h)\mathbf{F}(h)^\top+\mathbf{Q}(h)$ 可知，走两个半步 $h$ 与走一整步 $2h$ 给出完全一致的总协方差；若误写成 $2\mathbf{Q}(h)$，左上角角度方差会漏掉四分之三。工程代码更改帧移（如从 $10\ \mathrm{ms}$ 改为 $20\ \mathrm{ms}$）时，应同步按式(9-13)重算 $\mathbf{Q}(h)$。

**（2）室内人声阻尼速度模型：Langevin（OU）过程。** 常速度（CV）模型假定速度做无界随机游走，说话人一旦停步静默超过一两秒，带着速度惯性的外推就会让波束滑出目标区。为此，室内声源追踪奠基文献 [Ward、Lehmann 与 Williamson 2003（*IEEE TSAP*）](https://doi.org/10.1109/TSA.2003.818112)引入了一阶 **Langevin（Ornstein–Uhlenbeck，OU）阻尼速度过程**：给速度施加阻尼率 $\beta>0$（$\mathrm{s}^{-1}$）与稳态速度标准差 $\bar{v}$，在步长 $h$ 下令 $a=e^{-\beta h}$、$b=\bar{v}\sqrt{1-a^2}$，常用离散近似演进写为

$$\dot{\theta}_t=a\,\dot{\theta}_{t-1}+b\,u_t\quad(u_t\sim\mathcal{N}(0,1)),\qquad
\theta_t=\theta_{t-1}+h\,\dot{\theta}_{t-1}.\tag{9-14}$$

驱动系数之所以恰好取 $b=\bar{v}\sqrt{1-a^2}$，源于一步方差平衡：因为 $u_t$ 与 $\dot{\theta}_{t-1}$ 独立且方差为 $1$，当上帧已处稳态方差 $\operatorname{Var}(\dot{\theta}_{t-1})=\bar{v}^2$ 时，两边取方差得 $\operatorname{Var}(\dot{\theta}_t)=a^2\bar{v}^2+b^2=a^2\bar{v}^2+(1-a^2)\bar{v}^2=\bar{v}^2$——阻尼每步衰减掉的方差份额 $(1-a^2)\bar{v}^2$ 正好由新注入白噪声补回，使稳态速度方差恒定守恒在 $\bar{v}^2$。

**（3）连续时间 OU 过程的精确离散化。** 当步长 $h$ 随跳帧变化且需要两步 $h$ 与一步 $2h$ 保持严格半群自洽时，可对连续时间 OU 随机微分方程直接积分。**初次阅读只需记住下方的离散转移矩阵 $\mathbf{F}_{\mathrm{OU}}(h)$ 与过程噪声协方差 $\mathbf{Q}_{\mathrm{OU}}(h)$ 结论，以下随机积分推导可先跳过。**

物理上，速度受到向零拉回的黏性阻尼 $-\beta\dot{\theta}$ 与白噪声扰动 $\sqrt{2\beta}\bar{v}\,\mathrm{d}W_t$ 的共同作用，而角度是速度在时间上的积分。

- **步骤 1**：对 $\mathrm{d}\dot{\theta}+\beta\dot{\theta}\,\mathrm{d}t=\sqrt{2\beta}\bar{v}\,\mathrm{d}W_t$ 乘积分因子 $e^{\beta t}$，在 $[0,h]$ 上积分并乘 $e^{-\beta h}$，得 $\dot{\theta}(h)=e^{-\beta h}\dot{\theta}(0)+\sqrt{2\beta}\bar{v}\int_0^h e^{-\beta(h-s)}\,\mathrm{d}W_s$；
- **步骤 2**：代入 $\theta(h)=\theta(0)+\int_0^h\dot{\theta}(\tau)\,\mathrm{d}\tau$，交换积分次序先对 $\tau\in[s,h]$ 积分得 $[1-e^{-\beta(h-s)}]/\beta$，得 $\theta(h)=\theta(0)+\frac{1-e^{-\beta h}}{\beta}\dot{\theta}(0)+\sqrt{2\beta}\bar{v}\int_0^h\frac{1-e^{-\beta(h-s)}}{\beta}\,\mathrm{d}W_s$；
- **步骤 3**：令 $u=h-s$、$a=e^{-\beta h}$，由 Itô 等距 $\mathbb{E}[\int_0^h f\,\mathrm{d}W\int_0^h g\,\mathrm{d}W]=\int_0^h fg\,\mathrm{d}u$ 算出普通定积分 $Q_{22},Q_{12},Q_{11}$，汇总为闭式矩阵：

$$\mathbf{F}_{\mathrm{OU}}(h)=\begin{bmatrix}1&(1-a)/\beta\\0&a\end{bmatrix},\qquad
\mathbf{Q}_{\mathrm{OU}}(h)=\bar{v}^2\begin{bmatrix}\dfrac{2\beta h-3+4a-a^2}{\beta^2}&\dfrac{(1-a)^2}{\beta}\\\dfrac{(1-a)^2}{\beta}&1-a^2\end{bmatrix}.$$

极限与数值自检：当 $\beta h\ll 1$ 时 $(1-a)/\beta\approx h$；例如 $\beta=1\ \mathrm{s}^{-1},h=0.01\ \mathrm{s}$ 时，$a\approx 0.99005$ 且 $(1-a)/\beta\approx 0.00995\ \mathrm{s}$。双精度下 $x=\beta h<10^{-2}$ 时左上分子易发生大数相减抵消，应改用泰勒展开 $\frac{2}{3}x^3-\frac{1}{2}x^4$。

保持扩散强度 $q=2\beta\bar{v}^2$ 不变令 $\beta\to 0$，精确退化为式(9-13)的常速度随机加速度模型；若固定 $\bar{v}$ 令 $\beta\to 0$，则退化为无噪声匀速运动。只要 $\beta>0$，静默期间速度按 $e^{-\beta t}$ 衰减向零、稳态速度方差锁定在 $\bar{v}^2$，从物理根源抑制长停顿漂移。

**（4）四类单运动模型横向对照与 Singer 转移阵。** 下表对比室内与机器人声源追踪中最常用的四类单运动模型：

| 运动模型 | 状态向量 | 核心动态机制 | 典型适用场景与边界 |
|---|---|---|---|
| 常速度（CV） | $[\theta,\dot{\theta}]^\top$ 或 $[x,y,\dot{x},\dot{y}]^\top$ | 速度做无阻尼随机游走，见式(9-13) | 短时平缓走动；长静默易速度漂移 |
| **Langevin 阻尼速度** | $[\theta,\dot{\theta}]^\top$ 或位置—速度 | 速度按 $e^{-\beta h}$ 衰减向零，见式(9-14) | 会议室与家庭启停说话人（室内声学首选单模型） |
| Singer 相关加速度（Singer 1970） | $[x,\dot{x},\ddot{x}]^\top$（各轴独立） | 加速度服从一阶马尔可夫阻尼 $\ddot{x}_t=e^{-\alpha_{\mathrm{s}}h}\ddot{x}_{t-1}+w_{a,t}$ | 频繁加减速机动，衔接 CV 与常加速度（CA） |
| 恒定转弯率（CTR） | $[x,y,v_x,v_y,\omega]^\top$ | 速度矢量以角速率 $\omega$ 绕圆弧旋转（非线性转移） | 绕会议桌转弯行走或车载/机器人转弯；需配 EKF/UKF |

其中 Singer 模型（[Singer 1970, *IEEE TAES* AES-6(4):473–483](https://doi.org/10.1109/TAES.1970.310128)）的单轴三维转移矩阵如下，机动衰减率 $\alpha_{\mathrm{s}}>0$ 在 $\alpha_{\mathrm{s}}\to 0$ 时趋近常加速度、在 $\alpha_{\mathrm{s}}\to\infty$ 时退回常速度：

$$\mathbf{F}_{\mathrm{Singer}}(h)=\begin{bmatrix}1&h&(e^{-\alpha_{\mathrm{s}}h}+\alpha_{\mathrm{s}}h-1)/\alpha_{\mathrm{s}}^2\\0&1&(1-e^{-\alpha_{\mathrm{s}}h})/\alpha_{\mathrm{s}}\\0&0&e^{-\alpha_{\mathrm{s}}h}\end{bmatrix}.$$

#### EKF：对本书方位约定求导 [★★ 进阶选读]

**（1）局部切平面线性化与本书方位角雅可比。** 当状态取平面坐标 $[x,y,\dot{x},\dot{y}]^\top$ 而阵列测得方位角 $\theta=\operatorname{atan2}(x-x_0,y-y_0)$ 时，直角坐标网格映射到极坐标呈扇形弯曲。

EKF 采用“以直代曲”的思路：在先验预测均值 $\hat{\vec{s}}_t^-$ 处对非线性观测 $z_t=h(\vec{s}_t)+w_t$ 做一阶泰勒展开 $h(\vec{s}_t)\approx h(\hat{\vec{s}}_t^-)+\mathbf{H}_t(\vec{s}_t-\hat{\vec{s}}_t^-)$，其中雅可比 $\mathbf{H}_t=\partial h/\partial\vec{s}^\top\big|_{\hat{\vec{s}}_t^-}$。

移项得近似线性残差 $z_t-h(\hat{\vec{s}}_t^-)\approx\mathbf{H}_t(\vec{s}_t-\hat{\vec{s}}_t^-)+w_t$，随后借用式(9-5)与式(9-9)即可算出新息方差 $S_t$、增益 $\mathbf{K}_t$ 与后验协方差。

设阵列中心位于 $(x_0,y_0)$，相对位移 $a=x-x_0$、$b=y-y_0$，距离平方 $r^2=a^2+b^2>0$。沿用本书“$+y$ 轴为 $0\ \mathrm{rad}$、向 $+x$ 轴顺时针为正”的约定，有极坐标关系 $a=r\sin\theta$、$b=r\cos\theta$。对两式分别取全微分得 $\mathrm{d}a=\sin\theta\,\mathrm{d}r+r\cos\theta\,\mathrm{d}\theta$ 与 $\mathrm{d}b=\cos\theta\,\mathrm{d}r-r\sin\theta\,\mathrm{d}\theta$，两式分别乘 $\cos\theta$ 与 $-\sin\theta$ 再相加消去 $\mathrm{d}r$（因 $\mathrm{d}a=\mathrm{d}x,\mathrm{d}b=\mathrm{d}y$，且全程不除以 $b$，在横轴 $b=0,r>0$ 处同样光滑成立）：

$$\begin{aligned}
\cos\theta\,\mathrm{d}a-\sin\theta\,\mathrm{d}b&=r(\cos^2\theta+\sin^2\theta)\,\mathrm{d}\theta=r\,\mathrm{d}\theta,\\
\mathrm{d}\theta&=\frac{\cos\theta}{r}\,\mathrm{d}a-\frac{\sin\theta}{r}\,\mathrm{d}b=\frac{b}{r^2}\,\mathrm{d}x-\frac{a}{r^2}\,\mathrm{d}y.
\end{aligned}$$

直接读出位置偏导 $\partial h/\partial x=+b/r^2$、$\partial h/\partial y=-a/r^2$（速度偏导为 $0$）。在预测均值 $\hat{\vec{s}}_t^-$ 处求值，得到 $1\times 4$ 观测雅可比与环绕新息：

$$\mathbf{H}_t=\nabla_{\vec{s}}h(\hat{\vec{s}}_t^-)=\begin{bmatrix}b/r^2&-a/r^2&0&0\end{bmatrix},\qquad
\nu_t=\operatorname{wrap}_{\pi}\!\bigl(z_t-h(\hat{\vec{s}}_t^-)\bigr).\tag{9-15}$$

量纲与符号自检：$\mathbf{H}_t$ 前两元单位为 $\mathrm{rad/m}$，与标准数学极角 $\varphi=\operatorname{atan2}(y-y_0,x-x_0)$ 的梯度 $[-b/r^2,+a/r^2]$ 恰好反号。以声源在正前偏右 $(a,b)=(1,2)\ \mathrm{m}$（$r^2=5\ \mathrm{m}^2$）为例：向右移使顺时针方位增大（$\partial h/\partial x=+0.4\ \mathrm{rad/m}>0$），向前远离使方位向 $0^\circ$ 回缩，对应 $\partial h/\partial y=-0.2\ \mathrm{rad/m}<0$（一步复算见 [E09-10](#e09-10)）。

**（2）极坐标曲率偏差手算与工程三条边界。** 反看极坐标转直角坐标最容易看出 EKF 丢掉曲率的代价：设距离固定 $r_0$、角度误差 $\delta\theta\sim\mathcal{N}(0,\sigma_\theta^2)$，将 $y=r_0\cos\delta\theta$ 展开至二阶并取期望，得 $\mathbb{E}[y]\approx r_0(1-\sigma_\theta^2/2)<r_0$。至于精确期望，利用欧拉公式 $\cos\delta\theta=\operatorname{Re}(e^{\mathrm{j}\delta\theta})$ 与零均值高斯特征函数 $\mathbb{E}[e^{\mathrm{j}t\delta\theta}]=e^{-t^2\sigma_\theta^2/2}$（代入 $t=1$，等价于把 $\cos\delta\theta$ 泰勒级数逐项代入高斯偶次矩求和），可得 $\mathbb{E}[\cos\delta\theta]=e^{-\sigma_\theta^2/2}$。

一阶 EKF 丢掉了二次曲率项 $-\frac{1}{2}r_0\delta\theta^2$，把期望纵坐标仍估在切点 $r_0$，而真实概率云沿圆弧向原点内弯（见下文图 125(a)）。代入 $r_0=2\ \mathrm{m}$、$\sigma_\theta=0.4\ \mathrm{rad}$（约 $22.9^\circ$）：一阶 EKF 估得 $2.00\ \mathrm{m}$，二阶近似得 $1.84\ \mathrm{m}$，精确期望为 $r_0 e^{-\sigma_\theta^2/2}=2e^{-0.08}\approx 1.846\ \mathrm{m}$——一阶线性化高估了约 $0.15\ \mathrm{m}$。

实现式(9-15)须守住三条边界：① 定位器输出角度制（$\mathrm{deg}$）时，$\mathbf{H}_t$ 整体乘 $180/\pi$（$\mathrm{deg/m}$），方差 $R$ 同步取 $\mathrm{deg}^2$；② $\mathbf{H}_t$ 只用来算 $S_t$ 与 $\mathbf{K}_t$，新息 $\nu_t$ 须代入原非线性函数 $h(\hat{\vec{s}}_t^-)$（实际 $\mathbf{H}_t[a,b,0,0]^\top=0$）；③ 声源逼近阵列中心 $r\to 0$ 时 $\|\mathbf{H}_t\|=1/r\to\infty$，局部线性化失真，原点处方位无定义。

#### UKF：传播代表点与非线性矩 [★★ 进阶选读]

**（1）一维三阶展开：为什么免求导反而多准一阶。** 无迹变换（Unscented Transform，UT）用少量对称代表点（Sigma 点）刻画先验分布，偏移由协方差平方根的列给出（Cholesky 分解见[第 0 章 §0.3](00_math-foundations.md#sec-0-3)），直接把各点代入原非线性函数再加权求矩（如图 125(a) 所示）。

先看一维标量情形（$L=1$）：设 $x\sim\mathcal{N}(\mu,\sigma^2)$，$y=g(x)=a+b(x-\mu)+c(x-\mu)^2+d(x-\mu)^3+\cdots$。利用正态奇次中心矩为零、二阶矩 $\sigma^2$ 与四阶矩 $3\sigma^4$，真实均值与方差分别为 $\mathbb{E}[y]=a+c\sigma^2+O(\sigma^4)$ 与 $\operatorname{Var}(y)=b^2\sigma^2+2c^2\sigma^4+6bd\sigma^4+O(\sigma^6)$。

无迹变换令 $\lambda=\alpha^2(1+\kappa)-1$、$s=\sqrt{1+\lambda}>0$，在 $\chi_0=\mu$ 与 $\chi_{\pm}=\mu\pm s\sigma$ 放置三点，赋均值权重 $W_0^{(m)}=\lambda/(1+\lambda)$、$W_{\pm}^{(m)}=1/[2(1+\lambda)]$，并令 $W_0^{(c)}=W_0^{(m)}+1-\alpha^2+\beta$、$W_{\pm}^{(c)}=W_{\pm}^{(m)}$。代入 $g(\chi_i)$ 求均值时，一次项与三次项对称抵消，二次项系数乘 $s^2=1+\lambda$ 与分母约去，得 $\bar{y}_{\mathrm{UT}}=a+c\sigma^2+O(\sigma^4)$。再把三点相对 $\bar{y}_{\mathrm{UT}}$ 的偏差写出——中心点 $\delta y_0=-c\sigma^2+O(\sigma^4)$、两侧点 $\delta y_{\pm}=\pm bs\sigma+c(s^2-1)\sigma^2\pm ds^3\sigma^3+O(\sigma^4)$（因 $s^2-1=\lambda$）——代入加权方差 $S_y=W_0^{(c)}\delta y_0^2+W_+^{(c)}\delta y_+^2+W_-^{(c)}\delta y_-^2$ 并展开至 $\sigma^4$ 阶：

$$\begin{aligned}
W_0^{(c)}\delta y_0^2&=\left(\frac{\lambda}{1+\lambda}+1-\alpha^2+\beta\right)c^2\sigma^4+O(\sigma^6),\\
W_+^{(c)}\delta y_+^2+W_-^{(c)}\delta y_-^2&=\frac{1}{1+\lambda}\Bigl[b^2(1+\lambda)\sigma^2+c^2\lambda^2\sigma^4+2bd(1+\lambda)^2\sigma^4\Bigr]+O(\sigma^6),\\
S_y&=b^2\sigma^2+\Bigl(\frac{\lambda+\lambda^2}{1+\lambda}+1-\alpha^2+\beta\Bigr)c^2\sigma^4+2bd(1+\lambda)\sigma^4+O(\sigma^6).
\end{aligned}$$

两套权重中的分式项恰好合并为 $(\lambda+\lambda^2)/(1+\lambda)=\lambda$，故 $c^2\sigma^4$ 总系数为 $1+\lambda-\alpha^2+\beta$。对照可见：一阶 EKF 给出 $\bar{y}_{\mathrm{EKF}}=a$ 与 $S_{y,\mathrm{EKF}}=b^2\sigma^2$，丢失了二次曲率项；而 UKF **无需任何求导**，均值自动精确到二阶（对称先验下连三阶项也消去），且取 $\kappa=0$（$1+\lambda=\alpha^2$）与 $\beta=2$ 时，$c^2\sigma^4$ 系数恰好凑出 $2$，与正态下任意二次函数的精确方差一致——这正是高斯先验默认推荐 $\beta=2$ 的原因。

**（2）多维 $2L+1$ 个 Sigma 点构造与观测矩传播。** 推广到 $L$ 维先验均值 $\vec{m}$ 与协方差 $\mathbf{P}$：令 $\lambda=\alpha^2(L+\kappa)-L$（$L+\lambda>0$），做 Cholesky 分解得 $\mathbf{A}\mathbf{A}^\top=(L+\lambda)\mathbf{P}$，取 $\mathbf{A}$ 的各列 $\vec{A}_i$ 构造 $2L+1$ 个 Sigma 点与权重（偏移下标 $i=1,\ldots,L$，非中心权重下标 $i=1,\ldots,2L$）：

$$\begin{aligned}
\vec{\chi}_0&=\vec{m},\qquad \vec{\chi}_i=\vec{m}+\vec{A}_i,\qquad \vec{\chi}_{i+L}=\vec{m}-\vec{A}_i,\\
W_0^{(m)}&=\frac{\lambda}{L+\lambda},\qquad W_0^{(c)}=W_0^{(m)}+1-\alpha^2+\beta,\\
W_i^{(m)}&=W_i^{(c)}=\frac{1}{2(L+\lambda)}.
\end{aligned}\tag{9-16}$$

其中 $\alpha\in[10^{-3},1]$ 与 $\kappa$ 控制张开半径，$\beta$ 补偿高阶矩（高斯取 $2$）。易核验权重和为 $1$、对称偏移相消还原均值 $\vec{m}$；由矩阵列外积分解 $\mathbf{A}\mathbf{A}^\top=\sum_{i=1}^L\vec{A}_i\vec{A}_i^\top=(L+\lambda)\mathbf{P}$，将 $2L$ 个对称偏移点的加权外积相加得 $\sum_{i=1}^L\frac{2}{2(L+\lambda)}\vec{A}_i\vec{A}_i^\top=\frac{1}{L+\lambda}\mathbf{A}\mathbf{A}^\top=\mathbf{P}$，精确还原输入协方差。将各点送入非线性观测得 $\vec{y}_i=h(\vec{\chi}_i)$，记偏差 $\delta\vec{y}_i=\vec{y}_i-\bar{\vec{y}}$ 与 $\delta\vec{s}_i=\vec{\chi}_i-\vec{m}$，对欧氏观测计算均值、无噪观测协方差与互协方差：

$$\bar{\vec{y}}=\sum_{i=0}^{2L} W_i^{(m)}\vec{y}_i,\qquad
\mathbf{S}_y=\sum_{i=0}^{2L} W_i^{(c)}\delta\vec{y}_i\delta\vec{y}_i^\top,\qquad
\mathbf{P}_{sy}=\sum_{i=0}^{2L} W_i^{(c)}\delta\vec{s}_i\delta\vec{y}_i^\top.\tag{9-17}$$

随后令 $\mathbf{S}=\mathbf{S}_y+\mathbf{R}$、$\mathbf{K}=\mathbf{P}_{sy}\mathbf{S}^{-1}$，即可更新 $\vec{m}^+=\vec{m}+\mathbf{K}(\vec{z}-\bar{\vec{y}})$ 与 $\mathbf{P}^+=\mathbf{P}-\mathbf{K}\mathbf{S}\mathbf{K}^\top$。这两步和线性卡尔曼式(9-5)、式(9-7)完全衔接：在线性模型里 $\mathbf{P}^-\mathbf{H}^\top$ 本身就是状态与预测观测的互协方差 $\mathbf{P}_{sy}$，因此 $\mathbf{K}=\mathbf{P}_{sy}\mathbf{S}^{-1}$ 免去了显式雅可比 $\mathbf{H}$；把 $\mathbf{H}\mathbf{P}^-=\mathbf{P}_{sy}^\top=(\mathbf{K}\mathbf{S})^\top=\mathbf{S}\mathbf{K}^\top$ 代入式(9-7)的 $\mathbf{P}^+=\mathbf{P}^--\mathbf{K}(\mathbf{H}\mathbf{P}^-)$，便化作不含 $\mathbf{H}$ 的对称更新式 $\mathbf{P}^+=\mathbf{P}-\mathbf{K}\mathbf{S}\mathbf{K}^\top$。

回到极坐标余弦变换 $y=2\cos\theta$（$\theta\sim\mathcal{N}(0,0.4^2)$），取 $\alpha=1,\kappa=0,\beta=2$ 得三点 $\chi_0=0,\chi_{\pm}=\pm 0.4\ \mathrm{rad}$ 与均值权重 $[0,1/2,1/2]$，算出 $\bar y_{\mathrm{UT}}=2\cos(0.4)\approx 1.8421\ \mathrm{m}$；相对精确均值 $1.8462\ \mathrm{m}$，误差从 EKF 的 $0.154\ \mathrm{m}$ 骤降至 $0.0041\ \mathrm{m}$。

**（3）负中心权重与一维正方差手算检验、平方根 UKF。** 当 $\lambda<0$ 时中心权重 $W_0^{(m)}$ 或 $W_0^{(c)}$ 会变成负数，初学者常担心“负权重会不会算出负方差？”。先用一维例子手算打消疑虑：取 $L=1$、$\alpha=0.5$、$\kappa=0$、$\beta=2$，此时 $\lambda=-0.75$、$L+\lambda=0.25$，得中心权重 $W_0^{(m)}=-3$、$W_0^{(c)}=-0.25<0$，两侧权重均为 $2$。

对 $x\sim\mathcal{N}(0,1)$ 与 $y=x^2$，三点 $\chi_0=0,\chi_{\pm}=\pm 0.5$ 映射为 $y_0=0,y_{\pm}=0.25$，均值 $\bar y=(-3)(0)+2(0.25)+2(0.25)=1.0$，方差为：

$$S_y=(-0.25)(0-1)^2+2(0.25-1)^2+2(0.25-1)^2=-0.25+1.125+1.125=2.0>0.$$

可见中心项虽带负权（$-0.25$），但两侧正权项（$+2.25$）总能盖过负项，结果不仅严格为正，还精确还原了 $\operatorname{Var}(x^2)=2$！一般欧氏观测下，令 $q=L/(L+\lambda)>0$、$\vec{\mu}_+$ 与 $\mathbf{C}_+$ 为 $2L$ 个非中心点的等权均值与协方差、$\vec{\Delta}=\vec{y}_0-\vec{\mu}_+$，展开式(9-17)恒有 $\mathbf{S}_y=q\mathbf{C}_++q^2(\beta+\alpha^2\kappa/L)\vec{\Delta}\vec{\Delta}^\top$，只要 $\beta+\alpha^2\kappa/L\ge 0$，精确算术下两项均半正定。

真正的数值风险来自**极端小 $\alpha$ 引发的大数抵消**：例如 $L=4,\alpha=10^{-3},\kappa=0,\beta=2$ 时 $W_0^{(c)}\approx -999\,996$，浮点舍入可能破坏 $\mathbf{S}_y$ 或 $\mathbf{P}^+$ 的正定性并让 Cholesky 分解报错。工程上宜取温和参数（如 $\alpha\in[0.1,1],\kappa\ge 0,\beta=2$），或采用直接递推 Cholesky 因子的**平方根 UKF（SR-UKF）**，遇到负权时执行 Cholesky 下修并校验正定性（[van der Merwe 与 Wan 2001](https://doi.org/10.1109/ICASSP.2001.940586)）。

**（4）圆周方位角的 Sigma 点局部展开。** 方位角 $y_i\in[-\pi,\pi)$ 跨越 $\pm 180^\circ$ 接缝时，普通算术平均会把 $+179^\circ$ 与 $-179^\circ$ 错算成正前方 $0^\circ$。

式(9-17)的观测均值应按权重符号分流：权重全非负且方向集中时用式(9-30)求单位相量合向量角；存在 $W_0^{(m)}<0$ 且预测角落在同一局部弧时，以中心角 $y_0=h(\vec{\chi}_0)$ 为锚点做局部展开 $\tilde{y}_i=y_0+\operatorname{wrap}_\pi(y_i-y_0)$，加权求和后再环绕回 $\bar{y}=\operatorname{wrap}_\pi(\sum W_i^{(m)}\tilde{y}_i)$。

计算 $\mathbf{S}_y$、$\mathbf{P}_{sy}$ 与最终新息时，点偏差一律取 $\delta y_i=\operatorname{wrap}_\pi(y_i-\bar{y})$ 与 $\operatorname{wrap}_\pi(z-\bar{y})$。若状态本身也含圆周角，状态偏差同步取 $\delta s_i=\operatorname{wrap}_\pi(\chi_i-m)$——例如 $m=179^\circ$ 配等权点 $-179^\circ$ 与 $177^\circ$ 时，两侧同环绕得正确互协方差 $+4\ \mathrm{deg}^2$，漏绕状态侧则会错成 $-356\ \mathrm{deg}^2$。

练习 [E09-11](#e09-11) 用 $h(x)=x^2$ 进一步对比了 UT 与 EKF，并揭示对称双峰对单高斯更新的固有边界（详见 [Julier 与 Uhlmann 2004](https://doi.org/10.1109/JPROC.2003.823141)）。

#### IMM：先交互，再预测与更新 [★★ 进阶选读]

**（1）高斯混合矩匹配的均值扩散律（引理 9-1）。** 在进入交互多模型（IMM）之前，先证明一条本章将在四处复用的核心引理：把多团高斯点云压成单个高斯时，总协方差不仅取决于各团内部的胖瘦，还取决于各团中心彼此隔多远。先看极小一维例：两个零方差单点（$P_1=P_2=0$）各占 $0.5$ 权重落在 $-1^\circ$ 与 $+1^\circ$，均值 $\bar{m}=0^\circ$，内部方差平均为 $0$，但真实混合方差是 $0.5(-1)^2+0.5(+1)^2=1\ \mathrm{deg}^2$，全部来自两均值分歧。

设指标 $I$ 以概率 $w_i\ge 0$（$\sum_i w_i=1$）选中分量 $i$，给定 $I=i$ 时 $\vec{x}$ 的条件均值与协方差为 $\vec{m}_i,\mathbf{P}_i$。记总均值 $\bar{\vec{m}}=\sum_i w_i\vec{m}_i$、偏移 $\vec{\delta}_i=\vec{m}_i-\bar{\vec{m}}$，将总偏差拆为 $(\vec{x}-\vec{m}_i)+\vec{\delta}_i$ 按全期望展开（因 $\mathbb{E}[\vec{x}-\vec{m}_i\mid I=i]=\vec{0}$，两项交叉期望严格相消）：

$$\begin{aligned}
\bar{\mathbf{P}}
&=\sum_i w_i\,\mathbb{E}\Bigl[\bigl((\vec{x}-\vec{m}_i)+\vec{\delta}_i\bigr)\bigl((\vec{x}-\vec{m}_i)+\vec{\delta}_i\bigr)^\top\Bigm| I=i\Bigr]\\
&=\sum_i w_i\bigl(\mathbf{P}_i+\vec{\delta}_i\vec{\delta}_i^\top\bigr).
\end{aligned}\tag{9-18}$$

所有分量均值重合（$\vec{\delta}_i=\vec{0}$）时退化为简单加权平均；若各峰相隔很远，单高斯矩匹配会把峰间空谷也包入高概率区。下文将在 **IMM 交互混合（式(9-19)）、IMM 总体融合（式(9-22)）、JPDA 软关联矩匹配（式(9-32)）与 GM-PHD 合并（§9.3.2）**四处直接调用式(9-18)。

**（2）IMM 逆向溯源混合与单步概率更新。** 室内说话人常在站立与快走间切换：低噪声模型跟不上起身加速，高噪声模型又会让站立方位抖动。如果只把“静止”和“匀速”两个滤波器各自独立跑到头（静态多模型），说话人站定几秒再突然起步时，匀速滤波器早已因长期滞留原地把速度协方差缩窄或跟偏了位置，切换瞬间反应迟钝。交互多模型（IMM，[Blom 与 Bar-Shalom 1988, *IEEE TAC* 33(8):780–783](https://doi.org/10.1109/9.1299)）则像每帧起跑前的“接力交棒”：并行运行 $M$ 个运动模式并用马尔可夫链描述跳变，在预测前先把各模式的状态按转移概率互换拌匀，使匀速模式能立刻从静止模式刚测准的位置接棒加速。

每帧预测开始**之前**，每个新模式 $j$ 先做一次**逆向溯源**：设上帧模式 $i$ 的后验概率、均值与协方差为 $\mu_i,\hat{\vec{s}}_i,\mathbf{P}_i$，行随机转移矩阵 $T_{ij}=P(m_t=j\mid m_{t-1}=i)$。由条件概率贝叶斯公式，把联合路径概率 $[\mu_i T_{ij}]$ **按列归一化**，即得到“已知本帧落入模式 $j$ 时，它来自上帧模式 $i$”的逆向混合权重 $\mu_{i|j}$：

$$\mu_{i|j}=P(m_{t-1}=i\mid m_t=j,\mathbf{Z}_{1:t-1})=\frac{P(m_{t-1}=i,m_t=j\mid\mathbf{Z}_{1:t-1})}{P(m_t=j\mid\mathbf{Z}_{1:t-1})}=\frac{\mu_i T_{ij}}{\sum_{l=1}^{M}\mu_l T_{lj}}=\frac{\mu_i T_{ij}}{c_j}.$$

随后调用引理 9-1（式(9-18)）拌出模式 $j$ 的起跑初态 $(\hat{\vec{s}}_j^0,\mathbf{P}_j^0)$：

$$\begin{aligned}
c_j&=\sum_{i=1}^{M}\mu_i T_{ij},\qquad \mu_{i|j}=\frac{\mu_i T_{ij}}{c_j},\\
\hat{\vec{s}}_j^0&=\sum_{i=1}^{M}\mu_{i|j}\hat{\vec{s}}_i,\qquad
\vec{\delta}_{ij}=\hat{\vec{s}}_i-\hat{\vec{s}}_j^0,\qquad
\mathbf{P}_j^0=\sum_{i=1}^{M}\mu_{i|j}\bigl(\mathbf{P}_i+\vec{\delta}_{ij}\vec{\delta}_{ij}^\top\bigr).
\end{aligned}\tag{9-19}$$

第 $j$ 个滤波器再从 $(\hat{\vec{s}}_j^0,\mathbf{P}_j^0)$ 独立预测并更新得 $(\hat{\vec{s}}_j^+,\mathbf{P}_j^+)$ 及本帧观测预测似然密度 $L_j=p(\vec{z}_t\mid m_t=j,\mathbf{Z}_{1:t-1})$，更新模式后验概率：

$$\mu_j^+=\frac{c_jL_j}{\sum_k c_kL_k}.\tag{9-20}$$

两模式（1 静止、2 匀速）手算复核：取上帧 $\mu_1=0.8,\mu_2=0.2$，$T_{11}=0.9,T_{12}=0.1,T_{21}=0.2,T_{22}=0.8$。四条路径概率为 $0.72,0.04,0.08,0.16$，按列求和得 $c_1=0.76,c_2=0.24$，按列归一得模式 1 混合权 $(18/19,1/19)\approx(0.947,0.053)$、模式 2 混合权 $(1/3,2/3)$——即便上帧静止占 $80\%$，进入匀速模式仍有 $1/3$ 权重来自刚起步的静止分支（含均值扩散的完整有理数复算见练习 [E09-09](#e09-09)）。部署时注意 $\mathbf{T}$ 与帧移紧密耦合、异维模式须对齐状态空间，圆周角混合应在局部展开角执行。

#### IMM 的模式密度、缺测推进与偏置边界 [★★ 进阶选读]

用式(9-20)评判模式拟合优度时，代入的 $L_j$ 必须是**含归一化系数的完整概率密度**。直接把极小似然取指数相加容易引发浮点下溢归零，工程上先在对数域平移最大值 $m=\max_k \ln a_k$（保证指数最大项恒为 $e^0=1$），再以 log-sum-exp 稳健更新（以标量高斯新息为例）：

$$\begin{aligned}
\ell_j&=\ln L_j=-\frac{1}{2}\ln(2\pi S_j)-\frac{\nu_j^2}{2S_j},\qquad \ln a_j=\ln c_j+\ell_j,\\
m&=\max_k \ln a_k,\qquad \mu_j^+=\exp\!\Bigl(\ln a_j-m-\ln\sum_k e^{\ln a_k-m}\Bigr).
\end{aligned}\tag{9-21}$$

二次项惩罚大残差，前置项 $-\frac{1}{2}\ln(2\pi S_j)$ 则惩罚预测过宽的高方差模式；当两模式残差同为 $0$ 时，更紧凑的平稳模式峰值更高，目标停稳后权重便自然收回。随后再次调用引理 9-1（式(9-18)）输出总体均值与协方差：

$$\bar{\vec{s}}=\sum_{j=1}^{M}\mu_j^+\hat{\vec{s}}_j^+,\qquad
\vec{\delta}_j=\hat{\vec{s}}_j^+-\bar{\vec{s}},\qquad
\bar{\mathbf{P}}=\sum_{j=1}^{M}\mu_j^+\bigl(\mathbf{P}_j^++\vec{\delta}_j\vec{\delta}_j^\top\bigr).\tag{9-22}$$

说话人停顿缺测时无观测似然 $L_j$（不应臆造 $\nu_j=0$），但每缺测一帧仍执行式(9-19)交互与动态预测，令 $\vec{\mu}^+=\vec{\mu}\mathbf{T}$ 并按式(9-22)保留均值分歧项（复算见练习 [E09-18](#e09-18)）；此外，模式权重无法区分传感器固定安装偏置与真实运动。

![图125：极坐标非线性变换中 EKF 与 UKF 对比及 IMM 四阶段交互混合闭环](../figures/fig125_ekf_ukf_imm_tracking.png)

*图 125：非线性观测近似与多模型交互。(a) 名义位置 $(r,\theta)=(2\ \mathrm{m},0)$ 的距离与角度独立扰动点云，一阶线性化给出 $\sigma_x=0.80\ \mathrm{m},\ \sigma_y=0.035\ \mathrm{m}$，对应虚线椭圆 $1.5\sigma$ 半轴为 $1.5\sigma_x=1.20\ \mathrm{m},\ 1.5\sigma_y=0.0525\ \mathrm{m}$；Sigma 点纵坐标均值约 $1.84\ \mathrm{m}$，紧贴解析均值 $1.85\ \mathrm{m}$。(b) IMM 每帧依次执行交互混合、并行滤波、似然更新与总体融合。*

对照图 125 可将 §9.2.3 的非线性近似与多模型切换两条主线合二为一：**图 125(a)** 对比虚线椭圆中心与星形解析均值——EKF 沿切线展开高估了 $+y$ 均值，UKF 把对称点代入弧线准确逼近弯曲点云质心；**图 125(b)** 把式(9-19)～式(9-22)串成闭环：① 按逆向权重 $\mu_{i|j}$ 混合初态；② 各模式并行执行 KF/EKF/UKF；③ 用完整新息密度更新模式概率 $\mu_j^+$；④ 按引理 9-1 融合输出 $(\bar{\vec{s}},\bar{\mathbf{P}})$。

#### 三维方向：已知姿态、切平面与球面概率 [★★★ 专题深化]

**（1）三维姿态旋转与切平面投影雅可比。** 移动设备或机器人的三维追踪须先明确单位向量所属参考系（若载体自身位姿未知并需同步建图，则进入声学 SLAM，见 [Evers 与 Naylor 2018](https://doi.org/10.1109/TASLP.2018.2828321)）。沿用水平方位 $\theta$（$+y$ 朝 $+x$ 为正）与俯仰角 $\phi_{\mathrm{el}}$（水平面朝 $+z$ 为正，弧度制），已知阵列相对世界系旋转矩阵 $\mathbf{R}_{\mathrm{WA}}\in\mathrm{SO}(3)$ 时，阵列系与世界系下指向声源的单位向量转换关系为

$$\vec{u}_{\mathrm{A}}=\begin{bmatrix}\cos\phi_{\mathrm{el}}\sin\theta\\\cos\phi_{\mathrm{el}}\cos\theta\\\sin\phi_{\mathrm{el}}\end{bmatrix},\qquad
\vec{u}_{\mathrm{W}}=\mathbf{R}_{\mathrm{WA}}\vec{u}_{\mathrm{A}}.\tag{9-23}$$

若滤波输出非零三维向量 $\vec{v}$（模长 $r=\|\vec{v}\|_2$）并归一化为单位方向 $\vec{u}=\vec{v}/r$，先对 $r^2=\vec{v}^\top\vec{v}$ 两边取微分得 $2r\,\mathrm{d}r=2\vec{v}^\top\mathrm{d}\vec{v}$，同除 $2r$ 得到模长微分 $\mathrm{d}r=(\vec{v}/r)^\top\mathrm{d}\vec{v}=\vec{u}^\top\mathrm{d}\vec{v}$；代入商法则 $\mathrm{d}(\vec{v}/r)=(\mathrm{d}\vec{v}-\vec{u}\,\mathrm{d}r)/r=\frac{\mathbf{I}-\vec{u}\vec{u}^\top}{r}\mathrm{d}\vec{v}$，即得正交投影雅可比与切平面协方差，因 $\mathbf{J}\vec{u}=\vec{0}$ 而自动滤除径向伸缩扰动：

$$\mathrm{d}\vec{u}=\mathbf{J}\,\mathrm{d}\vec{v},\qquad
\mathbf{J}=\frac{\mathbf{I}-\vec{u}\vec{u}^\top}{r},\qquad
\mathbf{C}_u\approx\mathbf{J}\mathbf{C}_v\mathbf{J}^\top.\tag{9-24}$$

**（2）极点奇异性与球面 vMF 共轭更新。** 球面几何有两处常见陷阱：① 天顶/天底（$\phi_{\mathrm{el}}=\pm 90^\circ$）处单位向量 $[0,0,\pm 1]^\top$ 良定而方位角 $\theta$ 失去定义，极点附近不应平均噪声扰动的 $\operatorname{atan2}$；② 简记 $\beta=\phi_{\mathrm{el}}$，立体角面积元（单位 $\mathrm{sr}$）为

$$\mathrm{d}\Omega=\cos\beta\,\mathrm{d}\theta\,\mathrm{d}\beta.\tag{9-25}$$

高俯仰网格面积按 $\cos\beta$ 收缩，等步长经纬网格赋等权会在俯仰 $80^\circ$ 处把密度人为垫高至赤道的 $1/\cos 80^\circ\approx 5.76$ 倍。定义在 $\mathbb{S}^2$ 立体角测度上的 **von Mises–Fisher（vMF）分布**彻底消除极点奇异；这里局部记集中方向 $\vec{m}=\vec{\mu}_{\mathrm{vMF}}$、无量纲集中度 $k=\kappa_{\mathrm{vMF}}\ge 0$，以区别于模式权重 $\mu_j$ 与杂波强度 $\kappa_t$：

$$f(\vec{u};\vec{m},k)=C(k)e^{k\vec{m}^\top\vec{u}},\qquad
C(k)=\frac{k}{4\pi\sinh k}\ (k>0),\qquad C(0)=\frac{1}{4\pi}.\tag{9-26}$$

从物理直觉看，当单位向量 $\vec{u}$ 与中心 $\vec{m}$ 的夹角 $\delta$ 很小时，$\vec{m}^\top\vec{u}=\cos\delta\approx 1-\delta^2/2$，于是指数项 $e^{k\vec{m}^\top\vec{u}}\propto e^{-k\delta^2/2}$——集中度 $k$ 正好对应球面局部高斯分布的“精度” $1/\sigma^2$（角度标准差约 $1/\sqrt{k}\ \mathrm{rad}$）。先验 $\mathrm{vMF}(\vec{m}_0,k_0)$ 乘方向似然 $\propto\exp(k_y\vec{y}^\top\vec{u})$，指数合并得精确闭式后验（$k_+>0$），其自然参数矢量相加正是一维“精度加权均值”在三维球面上的推广：

$$\vec{\eta}^+=k_0\vec{m}_0+k_y\vec{y},\qquad
k_+=\|\vec{\eta}^+\|_2,\qquad \vec{m}_+=\vec{\eta}^+/k_+.\tag{9-27}$$

其欧氏期望 $\mathbb{E}[\vec{u}]=A(k_+)\vec{m}_+$，平均长度因子 $A(k)=\coth k-1/k<1$（详见 [Traa 与 Smaragdis 2014](https://www.mit.edu/~paris/pubs/traa-mlsp2014.pdf) 及练习 [E09-20](#e09-20)）。

<a name="sec-9-2-4"></a>

#### 9.2.4 算例 9-2：粒子加权与重采样

卡尔曼滤波族把后验压成单峰高斯，IMM 则压成有限个高斯分量；**粒子滤波（Particle Filter，PF）**直接用 $N$ 个带权随机样本 $\{\vec{x}_t^{(i)},w_t^{(i)}\}_{i=1}^N$ 近似后验，因而天然能刻画偏斜、重尾或多峰分布。

初学者常误以为“换上粒子滤波就自动不怕混响野点”。其实如果似然函数仍是窄方差纯高斯，一旦某帧混响假峰偏离真值 $40^\circ$，靠近真值的粒子似然同样会骤降；真正的抗野点能力来自门控、重尾学生 $t$ 似然或“高斯目标 + 均匀杂波”混合似然。

真实后验 $p(\vec{x}_{0:t}\mid\vec{z}_{1:t})$ 往往是多峰或非标准的复杂形状，没法直接用随机数发生器抽样。重要性采样的思路很朴素：先从一个容易抽样的**提议分布（proposal distribution）** $q(\vec{x}_{0:t}\mid\vec{z}_{1:t})$ 中撒出 $N$ 个粒子，再借由恒等式 $\int f(x)p(x)\,\mathrm{d}x=\int f(x)\frac{p(x)}{q(x)}q(x)\,\mathrm{d}x$ 给每个粒子乘上修正比率 $p/q$——真实密度高于提议密度的地方加权，低的地方减权，就能无偏逼近真实后验。

下面按条件概率链式法则推导逐帧权重递推。构造可按时间分解的提议分布 $q(\vec{x}_{0:t}\mid\vec{z}_{1:t})=q(\vec{x}_t\mid\vec{x}_{0:t-1},\vec{z}_{1:t})\,q(\vec{x}_{0:t-1}\mid\vec{z}_{1:t-1})$，结合观测条件独立与一阶马尔可夫状态转移，将轨迹后验展开为上一帧后验乘以两项新因子：

$$\begin{aligned}
p(\vec{x}_{0:t}\mid\vec{z}_{1:t})
&\propto p(\vec{z}_t\mid\vec{x}_t)\,
p(\vec{x}_t\mid\vec{x}_{t-1})\,
p(\vec{x}_{0:t-1}\mid\vec{z}_{1:t-1}).
\end{aligned}$$

用上式除以提议分布的递推分解，并代入上一帧权重 $w_{t-1}^{(i)}\propto p(\vec{x}_{0:t-1}^{(i)}\mid\vec{z}_{1:t-1})/q(\vec{x}_{0:t-1}^{(i)}\mid\vec{z}_{1:t-1})$。若本帧提议仅依赖上一帧状态与当前观测 $q(\vec{x}_t\mid\vec{x}_{t-1},\vec{z}_t)$，则得到**序贯重要性采样（SIS）一般权重递推式**：

$$\begin{aligned}
w_t^{(i)}&\propto w_{t-1}^{(i)}\,
\frac{p(\vec{z}_t\mid\vec{x}_t^{(i)})\,
p(\vec{x}_t^{(i)}\mid\vec{x}_{t-1}^{(i)})}
{q(\vec{x}_t^{(i)}\mid\vec{x}_{t-1}^{(i)},\vec{z}_t)}.
\end{aligned}$$

逐项代读：$w_{t-1}^{(i)}$ 携带截至第 $t-1$ 帧的全部历史证据；分子两项依次为当前观测似然 $p(\vec{z}_t\mid\vec{x}_t^{(i)})$ 与运动状态转移密度 $p(\vec{x}_t^{(i)}\mid\vec{x}_{t-1}^{(i)})$；分母 $q(\vec{x}_t^{(i)}\mid\vec{x}_{t-1}^{(i)},\vec{z}_t)$ 为实际采样所用提议密度（与分子转移密度同量纲，比值无量纲）。

最常用的**序贯重要性重采样（SIR / Bootstrap）粒子滤波**直接选用先验状态转移分布作为提议分布，即令

$$\begin{aligned}
q(\vec{x}_t\mid\vec{x}_{t-1},\vec{z}_t)
&=p(\vec{x}_t\mid\vec{x}_{t-1}).
\end{aligned}$$

此时一般递推式分子中的状态转移密度与分母提议密度**精确约去**。记标量/向量观测似然为 $g(z_t\mid x_t^{(i)})$、未归一化权重为 $\tilde{w}_t^{(i)}$、归一化权重为 $w_t^{(i)}$（$\sum_i w_t^{(i)}=1$），权重更新就化简为旧权重乘以观测似然：

$$\begin{aligned}
\tilde{w}_t^{(i)}&=w_{t-1}^{(i)}g(z_t\mid x_t^{(i)}),\\
w_t^{(i)}&=\frac{\tilde{w}_t^{(i)}}{\sum_j \tilde{w}_t^{(j)}}.
\end{aligned}\tag{9-28}$$

若上一帧未重采样，旧权重 $w_{t-1}^{(i)}$ 携带着全部历史观测的累积证据，不能漏乘（漏乘旧权重的后果见练习 [E09-07](#e09-07)）。

用 2 个粒子核对一般 SIS 修正比率：设上帧等权 $w_{t-1}=[0.5,\ 0.5]$，运动转移概率为 $p(\vec{x}_t\mid\vec{x}_{t-1})=[0.8,\ 0.2]$，观测似然相等 $p(\vec{z}_t\mid\vec{x}_t)=[0.5,\ 0.5]$。若为覆盖尾部改用均匀提议 $q=[0.5,\ 0.5]$，代入 SIS 递推得未归一化权重 $[0.5\times 0.5\times 0.8/0.5,\ 0.5\times 0.5\times 0.2/0.5]=[0.4,\ 0.1]$，归一化后精确还原真实偏好 $[0.8,\ 0.2]$；若漏除 $q$ 或漏乘转移项则会错得 $[0.5,\ 0.5]$。

失效边界：Bootstrap 提议 $q=p(\vec{x}_t\mid\vec{x}_{t-1})$ 在撒点时完全不看本帧观测 $\vec{z}_t$；当单帧定位精度极高（似然峰极窄）而运动预测很宽时，绝大多数粒子会落到低似然区并迅速引发权重退化，此时需增加粒子数或改用结合当前观测的提议分布。

代码实现通常维护对数权重 $\ln w_t^{(i)}$ 并用 log-sum-exp 归一化。线性打印时极小正权重可能因浮点下溢显示为 `0.0`，但只要对数权重有限，该粒子仍留在正先验支撑集内；只有显式赋零先验或被重采样淘汰的粒子才真正失去概率质量（见练习 [E09-12](#e09-12)）。

下面用 $N=10$ 个粒子的完整算例走通加权、有效粒子数、均值估计与系统重采样。

**输入与模型口径。** 设上一帧刚完成等权采样（$w_{t-1}^{(i)}=1/10$），经本帧运动外推后，$10$ 个候选方位粒子（$\mathrm{deg}$，远离 $\pm 180^\circ$ 接缝）为

$$\begin{aligned}
(x_1,\ldots,x_5)&=(25,27,28,30,30),\\
(x_6,\ldots,x_{10})&=(31,32,33,35,40).
\end{aligned}$$

本帧定位器输出 $\theta^{\mathrm{obs}}=31^\circ$，高斯观测噪声标准差 $\sigma=5^\circ$（$\sigma^2=25\ \mathrm{deg}^2$）。

**第 1～2 步：似然加权与归一化。** 各粒子先验权重相等，高斯前置常数 $(2\pi\sigma^2)^{-1/2}$ 对所有粒子相同，二者在归一化时会约去，因此可直接取指数核 $\tilde{w}_i=\exp\!\bigl(-(x_i-31)^2/50\bigr)$ 计算相对权重。十个未归一化权重之和为 $\sum_{i=1}^{10}\tilde{w}_i\approx 7.8359$，除以总和得归一化权重 $w_i$，再顺手算出第 5 步重采样要用的累积和 $C_i=\sum_{j=1}^i w_j$（表中四位小数加总 $1.0001$ 系舍入所致，未舍入之和严格为 $1$）：

| 粒子序号 $i$ | 角度 $x_i$（度） | $(x_i-31)^2$ | 未归一化 $\tilde{w}_i$ | 归一化权重 $w_i$ | 累积和 $C_i$ |
|---:|---:|---:|---:|---:|---:|
| 1 | 25 | 36 | 0.4868 | 0.0621 | 0.0621 |
| 2 | 27 | 16 | 0.7261 | 0.0927 | 0.1548 |
| 3 | 28 | 9 | 0.8353 | 0.1066 | 0.2614 |
| 4 | 30 | 1 | 0.9802 | 0.1251 | 0.3865 |
| 5 | 30 | 1 | 0.9802 | 0.1251 | 0.5116 |
| 6 | 31 | 0 | 1.0000 | 0.1276 | 0.6392 |
| 7 | 32 | 1 | 0.9802 | 0.1251 | 0.7643 |
| 8 | 33 | 4 | 0.9231 | 0.1178 | 0.8821 |
| 9 | 35 | 16 | 0.7261 | 0.0927 | 0.9747 |
| 10 | 40 | 81 | 0.1979 | 0.0253 | 1.0000 |

第 $10$ 号粒子 $40^\circ$ 是先验散布出的**偏远候选状态**（而非观测野点），高斯似然将其权重压至 $0.0253$。

**第 3 步：评估有效粒子数 $N_{\mathrm{eff}}$。** 连续多帧只乘似然不重采样时，绝大多数粒子权重会趋近于零，只剩少数粒子垄断权重，称为**权重退化**。有效样本量（Effective Sample Size，ESS，记作 $N_{\mathrm{eff}}$）衡量当前粒子多样性：

$$N_{\mathrm{eff}}=\frac{1}{\sum_i w_i^2}.\tag{9-29}$$

代入十个权重平方和 $\sum_{i=1}^{10}w_i^2\approx 0.1101$，得 $N_{\mathrm{eff}}\approx 1/0.1101\approx 9.08$。检验其物理含义非常直观：若恰好有 $k$ 个“活粒子”等分全部权重（各占 $1/k$），其余 $N-k$ 个粒子权重为 $0$，则 $\sum_i w_i^2=k\cdot(1/k)^2=1/k$，代入式(9-29)精确给出 $N_{\mathrm{eff}}=k$；两端极限分别对应全员等权（$N_{\mathrm{eff}}=N=10$）与单粒子垄断（$N_{\mathrm{eff}}=1$）。实用系统常在 $N_{\mathrm{eff}}<N_{\mathrm{th}}$（通常取 $N/2$）时才按需触发重采样，减少额外抽样方差与样本贫化。

**第 4 步：在重采样之前输出后验均值。** 本例粒子集中在 $25^\circ$～$40^\circ$ 窄扇区内，可直接做加权平均 $\hat{\theta}=\sum_{i=1}^{10}w_i x_i=0.0621\times 25+0.0927\times 27+\cdots+0.0253\times 40\approx 30.65^\circ$，将未加权先验均值 $31.10^\circ$ 收拢向观测 $31^\circ$。点估计应在**重采样之前**用精确权重计算：重采样会引入随机复制波动，且完成后所有新粒子权重都重置为 $1/N$，不应把旧权重再乘到新粒子上。

**第 5 步：用“等距梳子”走通系统重采样（Systematic Resampling）。** 本例 $N_{\mathrm{eff}}\approx 9.08>5$ 原本不必重采样，为演示过程这里人为执行一次。系统重采样把 $[0,1)$ 按累积和 $C_i$（$C_0=0$）切成 $N$ 段半开区间 $[C_{i-1},C_i)$，从 $\mathcal{U}[0,1/N)$ 只抽**一个**随机起点 $u_0$，生成 $N$ 个等距刻度 $u_k=u_0+(k-1)/N$（$k=1,\ldots,N$），选出满足 $C_{i-1}\le u_k<C_i$ 的序号 $i$ 为新粒子祖先并重置权重为 $1/N$。

取 $u_0=0.0637$，十根梳齿依次落在 $0.0637,0.1637,\ldots,0.9637$：第 1 齿跨过 $C_1=0.0621$ 抽中 $27^\circ$；第 3、4 齿同落入第 4 段（连同第 5 齿共三份 $30^\circ$）；第 7、8 齿同落入第 7 段（两份 $32^\circ$）；偏远的 $25^\circ$ 与 $40^\circ$ 无齿落入而被淘汰。等权新粒子群为 $(27,28,30,30,30,31,32,32,33,35)$。权重最高的 $31^\circ$（宽 $0.1276>0.1$）必然至少占一根梳齿，体现了系统重采样既保期望拷贝数无偏（$\mathbb{E}[n_i]=Nw_i$）又把拷贝数波动压在 $\pm 1$ 内的低方差特性。

**粒子滤波的两大经典反例：权重退化与样本贫化。**

- **反例 A（连续多帧不重采样 $\to$ 权重退化）**：设 $3$ 个静止粒子位于 $(29^\circ,30^\circ,31^\circ)$，初权等分为 $[1/3,1/3,1/3]$，连续收到观测 $z_t=30^\circ$（$\sigma=1^\circ$）。单帧似然比为 $[e^{-0.5},1,e^{-0.5}]$；不重采样连乘 $5$ 帧后相对权重跌为 $[e^{-2.5},1,e^{-2.5}]\approx[0.0821,1,0.0821]$，归一化成 $[0.0705,0.8590,0.0705]$，$N_{\mathrm{eff}}$ 骤降至 $1.34$；连乘 $10$ 帧后中央粒子独占 $98.7\%$ 权重（$N_{\mathrm{eff}}\approx 1.03$），其余粒子全部沦为无效计算。
- **反例 B（重采样后不加过程噪声 $\to$ 样本贫化）**：若重采样将全部 $N$ 个粒子复制为同一个值 $30^\circ$，且下一帧传播时过程噪声设为 $0$，则哪怕随后声源走到 $35^\circ$、单帧观测极准，所有粒子仍被死锁在 $30^\circ$ 单点上无法扩散覆盖新方向——此时表面上权重全等（$N_{\mathrm{eff}}=N$），追踪却已彻底失锁。因此重采样之后必须注入过程噪声（或适度抖动）恢复样本多样性。

#### 圆周均值、重采样与野点的不同问题

当全向阵列粒子分布在 $[-\pi,\pi)$ 圆周上并可能跨接缝时，第 4 步应先把粒子角 $\phi_i$（弧度）映射为单位圆上的二维向量，再按 $w_i$ 求合向量：

$$\begin{aligned}
C&=\sum_i w_i\cos\phi_i,\\
S&=\sum_i w_i\sin\phi_i,\\
\bar{\phi}&=\operatorname{atan2}(S,C),\\
\rho&=\sqrt{C^2+S^2}.
\end{aligned}\tag{9-30}$$

合向量模长 $\rho\in[0,1]$ 度量方向集中度：$\rho=1$ 表示所有粒子方向一致，$\rho=0$ 时圆周均值 $\bar{\phi}$ 无定义。不要把 $N_{\mathrm{eff}}$ 与 $\rho$ 混为一谈：一半粒子等权聚在 $+90^\circ$、另一半在 $-90^\circ$ 时，$N_{\mathrm{eff}}=N$ 满分，而 $\rho=0$ 表明后验呈对跖双峰，单一均值毫无意义（算例见练习 [E09-12](#e09-12)）。

同样需分清算法职责：系统重采样只把有限算力集中到高权重区，既不增加信息量，也不替似然函数甄别混响野点。辅助粒子滤波（APF）虽可结合当前观测预筛更有希望的祖先，但正如 [Pitt 与 Shephard 1999](https://www.nuffield.ox.ac.uk/economics/papers/1999/w13/pittshephard.pdf) 所强调的，改善提议分布采样效率依然不能替代忠实刻画房间混响尾部的观测似然模型。

<a name="sec-9-2-5"></a>

#### 9.2.5 单目标追踪仿真与缺测边界

图 21 展示了“高斯目标 + 均匀杂波”混合似然与缺测外推的圆周/扇区 SIR 粒子滤波仿真（固定种子 `22001`，逐帧记录见[图 21 数值报告](../codes/chapters/ch09/reports/figure21_tracking.json)）：

- **真实轨迹与带野点观测**：真值按 $60^\circ+40^\circ\sin(2\pi t/120)$ 摆动；每帧叠标准差 $7^\circ$ 高斯噪声，并以 $0.2$ 概率整帧替换为 $[0^\circ,120^\circ]$ 上的均匀随机假峰（模拟墙面强反射引起的虚假观测）；
- **连续缺测段**：第 48～57 帧（零起始）共 $10$ 帧设为停顿缺测；全段 $120$ 帧共抽中 $25$ 次野点，其中 $3$ 次落在缺测段，其余 $110$ 个有效帧实含 $22$ 个野点，缺测期跳过似然更新，仅匀速外推；
- **粒子滤波器参数**：$N=200$ 个粒子，采用杂波权重 $0.1$ 的混合似然；每步角度与角速度过程噪声标准差分别为 $1^\circ$ 与 $0.25^\circ/\mathrm{frame}$；
- **盲初始化与有限扇区折回**：第 $0$ 帧在 $[0^\circ,120^\circ]$ 均匀撒点；为演示贴墙阵列的有限搜索域约束，越出 $0^\circ$ 或 $120^\circ$ 端点的粒子按镜面折回扇区内。

![图21 单目标声源粒子滤波追踪与有效粒子数演化](../figures/fig21_tracking.png)

下面逐一拆读图 21 的两幅子图：

- **左图 (a)（轨迹、野点抑制与缺测外推）**：灰色散点是含 $20\%$ 墙面反射虚假峰的原始定位输出；红色虚线紧贴黑色正弦真值，说明混合似然中的 $0.1$ 均匀杂波底垫为远端假峰提供了保底解释，未让主流粒子群被拉偏。第 48～57 帧紫色阴影区为连续 $10$ 帧缺测，真值处于下行段（由 $83.51^\circ$ 降至 $66.26^\circ$），红色虚线靠缺测前学到的负向角速度向右下平滑惯性外推（由 $84.88^\circ$ 降至 $76.70^\circ$），第 58 帧恢复观测后迅速回拢；橙色短竖线标记 $N_{\mathrm{eff}}<N/2$ 触发重采样的时刻。
- **右图 (b)（重采样前有效粒子数 $N_{\mathrm{eff}}$ 与退化监控）**：纵轴为重采样前按式(9-29)计算的 $N_{\mathrm{eff}}$，红色虚线为门限 $N/2=100$。第 $0$ 帧盲撒点遇首帧观测后权重骤分化，$N_{\mathrm{eff}}$ 跌破 $100$ 触发重采样；杂波冲击导致粒子退化时同样跌破阈值即触发重采样。第 48～57 帧缺测期内因无新似然乘入，权重保持第 47 帧不变，$N_{\mathrm{eff}}$ 平直停在约 $169.0$——不要把缺测期的高 $N_{\mathrm{eff}}$ 误解为“高把握”，它只说明权重未再分化，真实空间散布正随过程噪声逐帧变宽。当场景中出现多名同时发声的说话人时，单目标滤波若把所有粒子硬求一个均值会落到两人之间的空地；下一节 §9.3 的图 156(a) 将展示如何改用多目标 PHD 强度曲线同时刻画“有几个人”和“各在哪个方向”。

#### 可执行单目标接口与边界

[第 9 章核心追踪模块](../codes/chapters/ch09/core/tracking.py)实现了常速度角度卡尔曼滤波器 `ConstantVelocityKalman`、$[-180^\circ,180^\circ)$ 最短角环绕算子、系统重采样以及圆周粒子滤波器 `CircularParticleFilter`，跨章基线入口为 `.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines`。

阅读与复用这两个基础类时，有四处与前文公式直接对应的契约：

- **物理时间单位与 Joseph 更新**：`ConstantVelocityKalman` 固定采用以秒计时的 `[deg, deg/s]` 约定。每帧先传实际步长 `dt` 调用 `predict()`，有有效 DOA 时再调用 `update()`（内部采用式(9-9) Joseph 形式），缺测帧只预测不更新。若 `dt` 动态变化，需按式(9-13)重算 $\mathbf{Q}(h)$。
- **窄角误差混合似然的适用范围**：`CircularParticleFilter` 把 $\operatorname{wrap}_{180}(z-\theta^{(i)})$ 代入一维高斯核，与密度 $1/360\ \mathrm{deg}^{-1}$ 的均匀杂波线性混合。高斯标准差远小于 $180^\circ$ 时截断尾部可忽略；若标准差宽达上百度，应改用严格归一的 von Mises 或环绕正态分布。
- **对数权重防下溢与对跖退化检测**：内部在对数域累计似然，避免高置信远距观测因线性浮点下溢误删正先验支撑；当对跖对称分布使式(9-30)合向量长度 $\rho$ 趋近于零时，接口主动报错，拒绝输出由浮点舍入决定的随机角度。`resample_if_needed()` 默认门限为 $N/2$（设为 $0$ 关闭）。
- **产品化集成检查项**：嵌入真实设备前，还需逐项验证有限扇区边界（非 $360^\circ$ 阵列不可跨端环绕）、乱序/迟到观测（见练习 [E09-15](#e09-15)）、长静默超时回退及轨迹生命周期管理。

小结单目标声源追踪的脉络：预测步靠运动模型（KF/Langevin/IMM）跨越停顿，更新步靠观测几何（线性/EKF/UKF）与抗野点机制（NIS 门控或混合似然）压制抖动与反射假峰，VAD 与活动检测决定本帧走“预测 + 更新”还是“仅外推保持”。

<a name="sec-9-3"></a>

### 9.3 多目标追踪

<a name="sec-9-3-1"></a>

#### 9.3.1 数据关联与目标数

当会议室或客厅中有多名说话人轮流发声、重叠抢话或走动交叉时，追踪器每帧面对的是一个无标签观测集合 $Z_t=\{z_{t,1},\ldots,z_{t,m_t}\}$。由于停顿漏检与混响虚警，观测数 $m_t$ 未必等于真实人数，定位器也不会标明“哪个峰值属于哪条轨迹”。

因此，多目标声源追踪必须同时回答两个问题：**数据关联**（观测与轨迹如何配对）与**基数估计**（场内共有几个活跃或存续声源）。下表梳理了六类主流路线的取舍：

| 方法族 | 代表 | 思想 | 声学表现 |
|---|---|---|---|
| 数据关联+单目标滤波 | 联合概率数据关联（Joint Probabilistic Data Association，JPDA）、多假设跟踪（Multiple Hypothesis Tracking，MHT） | 枚举观测归属轨迹的软概率或跨帧假设树 | 假设组合数随密集观测与轨迹数快速膨胀 |
| 多目标粒子方法 | 粒子级关联或联合状态采样（含粒子-卡尔曼混合关联 RBMCDA） | 将运动、关联或目标数的不确定性拆配给粒子与解析滤波器 | 复杂度与目标数先验依具体分解而定，并非简单“每目标一簇粒子” |
| **随机有限集（Random Finite Set，RFS）/概率假设密度（Probability Hypothesis Density，PHD）滤波** | PHD、势概率假设密度（Cardinalized PHD，CPHD）、序贯蒙特卡洛 PHD（Sequential Monte Carlo PHD，SMC-PHD） | PHD 递推一阶强度函数，空间积分给出期望目标数；CPHD 同时递推人数分布 | 免去显式观测关联枚举，但本身不维护轨迹身份；峰值提取依赖门限与聚类（见 [Liu 等 2018 基于粒子流的声学 PHD 滤波实例](https://arxiv.org/pdf/1812.01570)） |
| 标签多伯努利（Labeled Multi-Bernoulli，LMB）/δ-广义标签多伯努利（delta-Generalized Labeled Multi-Bernoulli，δ-GLMB） | 带唯一出生标签的 RFS 滤波器 | 为每个潜在声源绑定唯一标签，递推存在概率与空间分布 | 原生输出带持续身份标签的轨迹；计算开销随假设截断策略变化 |
| 检测前追踪（Track-Before-Detect，TBD） | 直接在经校准的连续空间谱或似然场上递推 | 跳过硬阈值寻峰，保留低信噪比下未过门限的弱方向证据 | 要求空间谱跨帧尺度自洽且具备杂波统计模型，未经校准的神经网络分类分数不可直接当似然 |
| 序列神经网络 | 循环神经网络（Recurrent Neural Network，RNN）/Transformer 时序建模 | 端到端学习语音活动规律与轨迹平滑 | 依赖匹配的训练声学分布；能否保持说话人身份取决于置换训练准则与声纹线索 |

横向对比上表可见一条清晰的演进脉络：传统路线先对空间谱寻峰，再用 JPDA（单帧软边缘化）或 MHT（多帧延迟判决）解决“点对轨”配对；无标签 RFS（PHD/CPHD）绕开显式配对，把多目标集合压成一阶强度密度同步估计人数与方位，再由带标签 RFS（LMB/$\delta$-GLMB）补回持续轨迹身份；TBD 与端到端序列网络则进一步拆掉前级寻峰阈值，避免弱音节在入轨前被截断。

<a name="sec-9-3-2"></a>

#### 9.3.2 三帧关联手算与方法概览

在动手算数字之前，先借图 105 看清多目标关联的三步核心机制——马氏距离门控椭圆、全局最近邻（匈牙利算法）硬指派与 JPDA 软权重之间的几何差异：

![图105：多目标马氏门控椭圆、匈牙利硬指派与 JPDA 软权重对比](../figures/fig105_multitarget_gating_jpda.png)

读图 105 可以抓住两条关键直觉：左图 (a) 中，马氏门控椭圆（$d_1^2<\gamma_G,\ d_2^2<\gamma_G$，图面简记门限为 $\gamma$）先把远离各轨迹预测位置的新息杂波挡在门外，大幅削减候选配对；当两条轨迹靠近、门控区发生重叠并落入双观测 $z_1,z_2$ 时，右图 (b) 对比了两种处理策略——匈牙利硬指派只能孤注一掷挑出唯一“$0/1$ 互斥”配对，而 JPDA 会把重叠观测按联合事件后验概率（如图中 $0.72/0.28$）算成边缘软权重分摊给两条轨迹，并用均值扩散项诚实放大此时的后验不确定度。

#### GNN 与匈牙利增广代价矩阵

收到一帧无标签观测后，先由各轨迹的马氏门控椭圆 $d_{ij}^2=\vec{\nu}_{ij}^\top\mathbf{S}_{ij}^{-1}\vec{\nu}_{ij}$（式(9-11)）剔除明显超距的杂波。对门内候选配对，若按轨迹编号顺序执行“贪心最近邻（NN）”，前序轨迹就近挑走观测后，可能夺走邻近轨迹唯一可用的测量；**全局最近邻（Global Nearest Neighbour，GNN）**则利用线性指派与匈牙利算法（[附录 C §18.5.3](18_appendix-advanced-math.md#sec-18-5-3)），一次性寻找总代价最小的全局一对一配对方案。

设当前有 $T$ 条活跃轨迹、收到 $m$ 条观测，马氏门控阈值记作 $\gamma_G$；全章统一用下标 $G$ 标识门控阈值，与后文 TBD 锐化指数 $\zeta$、PHD 新生强度 $\gamma_{\mathrm{b},t}$ 及 GOSPA 匹配集合 $\mathcal{M}$ 严格区分。

由于说话停顿或声学遮挡会导致某条轨迹本帧无对应观测，将 $T\times m$ 的观测配对代价块 $\mathbf{C}_{\mathrm{obs}}$ 与右侧一个 $T\times T$ 的**漏检对角块** $\mathbf{C}_{\mathrm{miss}}$ 拼成 $T\times(m+T)$ 的**增广代价矩阵** $\mathbf{C}_{\mathrm{aug}}=[\mathbf{C}_{\mathrm{obs}}\ \ \mathbf{C}_{\mathrm{miss}}]$：

$$(\mathbf{C}_{\mathrm{obs}})_{ij}=\begin{cases}d_{ij}^2,& d_{ij}^2\le\gamma_G,\\+\infty,& d_{ij}^2>\gamma_G,\end{cases}\qquad
(\mathbf{C}_{\mathrm{miss}})_{ik}=\begin{cases}\gamma_G,& k=i,\\+\infty,& k\neq i.\end{cases}$$

左块第 $(i,j)$ 元给出轨迹 $i$ 配观测 $j$ 的无量纲平方马氏距离（超门限填 $+\infty$）；右块第 $i$ 列是轨迹 $i$ 专属的“漏检虚拟列”，对角元填门限罚值 $\gamma_G$，非对角元填 $+\infty$。对 $\mathbf{C}_{\mathrm{aug}}$ 调用匈牙利算法，可在 $O(\max(T,m)^3)$ 时间内求得总代价最小的全局一对一分配 $\pi$（若两条轨迹对两条观测代价同为 $1$、漏检罚 $9$，两种完整配对总代价同为 $2$，单凭代价无法判定身份）。

看一个两轨两观测手算例：设门限 $\gamma_G=9$，观测代价块 $\mathbf{C}_{\mathrm{obs}}=\begin{bmatrix}0&8\\8&+\infty\end{bmatrix}$，拼出 $2\times 4$ 增广矩阵 $\mathbf{C}_{\mathrm{aug}}=\begin{bmatrix}0&8&9&+\infty\\8&+\infty&+\infty&9\end{bmatrix}$。双配对方案（轨迹 1 配观测 2、轨迹 2 配观测 1）总代价为 $8+8=16$；单配对加单漏检方案（轨迹 1 配观测 1、轨迹 2 选漏检列）总代价仅为 $0+9=9<16$。

可见“最小总代价”与“最大配对数优先”并非等价——若业务要求先最大化配对数，须先求最大基数匹配再最小化距离（或把漏检罚值设为大于 $T\gamma_G$ 的常数）。开源框架 [Stone Soup](https://github.com/dstl/Stone-Soup) 即在近邻关联模块中严格区分了贪心 `NearestNeighbour` 与全局 `GlobalNearestNeighbour`（版本核查见[追踪研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md#tracking-upstream-audit)）。

失效边界：GNN 每帧输出的是“$0/1$ 硬指派”。在图 105(a)(b) 所示的交叉重叠区，微小噪声就可能让硬指派在顺接与交叉之间突然跳变，且后续卡尔曼更新仍按“配对完全确定”收缩协方差，容易造成过度自信。要在交叉区诚实保留归属不确定度，就需要进阶到下文的多假设软关联 **JPDA**。

**三帧关联辅助算例。** 设两条匀速轨迹在 $t=1,2,3$ 三帧预测方位依次为轨迹 A：$20^\circ,30^\circ,40^\circ$，轨迹 B：$60^\circ,50^\circ,40^\circ$；三帧观测集依次为 $Z_1=\{22^\circ,58^\circ\}$、$Z_2=\{15^\circ,31^\circ,48^\circ\}$、$Z_3=\{39^\circ,41^\circ\}$，预测残差独立服从零均值高斯分布（$\sigma=3^\circ,S=9\ \mathrm{deg}^2$）：

- **第 1 帧（相距较远）**：顺接（A 配 $22^\circ$、B 配 $58^\circ$）残差平方和为 $2^2+(-2)^2=8$，似然正比于 $e^{-8/18}\approx 0.641$；交叉错配残差达 $\pm 38^\circ$，归一化后顺接概率在四位小数下为 $1.0000$。
- **第 3 帧（轨迹交叉）**：两轨预测同为 $40^\circ$，“A 配 $39^\circ$、B 配 $41^\circ$”与“A 配 $41^\circ$、B 配 $39^\circ$”残差平方和同为 $2$，两事件后验各占 $0.5$——单靠这一帧几何角度无法分辨两人。
- **第 2 帧（混入杂波假峰 $15^\circ$）**：观测数多于轨迹数，只看残差平方和无法回答“$15^\circ$ 是杂波还是某轨偏离”，必须引入检测概率 $p_D$ 与泊松杂波密度 $\lambda_{\mathrm{c}}$。

#### JPDA 联合概率数据关联 [★★ 进阶选读]

交叉区内不能让每条轨迹各自独立打分，否则会出现“两轨同时以 $90\%$ 概率认领同一观测”的矛盾。**联合概率数据关联（JPDA）**先枚举全场景所有合法的一对一**联合关联事件** $A$（每轨至多配一测、每测至多归一轨），基于泊松杂波分布算出每个全局事件的后验概率 $P(A\mid\mathbf{Z}_t)$，再把所有包含配对 $(i,j)$ 的事件概率相加，得到轨迹 $i$ 关联观测 $j$ 的边缘权重 $\beta_{ij}$。

设当前共有 $T$ 条活跃轨迹、观测集 $\mathbf{Z}_t=\{\vec{z}_1,\ldots,\vec{z}_m\}$。在合法事件 $A$ 中，检出轨迹数 $d=|A|\in\{0,\ldots,\min(T,m)\}$，漏检数 $T-d$，剩余 $m_{\mathrm{c}}=m-d$ 条未配对观测归为空间密度 $\lambda_{\mathrm{c}}$ 的均匀泊松杂波，期望杂波数 $\Lambda=\lambda_{\mathrm{c}}V$（非均匀时改用 $\kappa(\vec{z}_j)$）。

完整联合似然由三部分相乘：

- $d$ 条检出轨迹贡献 $p_D^d\prod_{(i,j)\in A}\mathcal{N}(\vec{z}_j;\hat{\vec{z}}_i,\mathbf{S}_{ij})$；
- $T-d$ 条漏检轨迹贡献 $(1-p_D)^{T-d}$；
- $m_{\mathrm{c}}$ 条杂波观测由无序集合个数概率 $e^{-\Lambda}\Lambda^{m_{\mathrm{c}}}/m_{\mathrm{c}}!$、各点空间密度 $(\lambda_{\mathrm{c}}/\Lambda)^{m_{\mathrm{c}}}$ 与因子 $m_{\mathrm{c}}!$ 相乘。**为什么要多乘一个 $m_{\mathrm{c}}!$**？因为杂波源按泊松过程产生 $m_{\mathrm{c}}$ 个无身份的虚假点，要构成定位器按序输出的 $m_{\mathrm{c}}$ 条杂波观测 $(\vec{z}_{j_1},\ldots,\vec{z}_{j_{m_{\mathrm{c}}}})$，须对“哪一个杂波源对应哪一条观测”的 $m_{\mathrm{c}}!$ 种等价无身份杂波映射求和；每种映射贡献相同的联合密度 $(\lambda_{\mathrm{c}}/\Lambda)^{m_{\mathrm{c}}}$，求和乘上 $m_{\mathrm{c}}!$ 后恰好与泊松分母的 $m_{\mathrm{c}}!$ 及 $\Lambda^{m_{\mathrm{c}}}$ 一并约去，只剩 $e^{-\Lambda}\lambda_{\mathrm{c}}^{m-d}$。

将 $\lambda_{\mathrm{c}}^{m-d}=\lambda_{\mathrm{c}}^m/\lambda_{\mathrm{c}}^d$ 中与事件无关的公共全杂波因子 $e^{-\Lambda}\lambda_{\mathrm{c}}^m$ 在归一化时消去，得一般 $T$ 轨下的**联合关联事件权重** $L(A)$ 与**边缘关联概率** $\beta_{ij}$：

$$\begin{aligned}
L(A)&=(1-p_D)^{T-d}\prod_{(i,j)\in A}\frac{p_D\,\mathcal{N}(\vec{z}_j;\hat{\vec{z}}_i,\mathbf{S}_{ij})}{\lambda_{\mathrm{c}}},\qquad
P(A\mid\mathbf{Z}_t)=\frac{L(A)}{\sum_{A'}L(A')},\\
\beta_{ij}&=\sum_{A:\,(i,j)\in A}P(A\mid\mathbf{Z}_t),\qquad \beta_{i0}=1-\sum_{j=1}^{m}\beta_{ij}.
\end{aligned}\tag{9-31}$$

注意 $L(A)$ 刻画的是**整个多目标联合事件 $A$** 的相对权重：每把一条观测从杂波划归某轨，权重多乘一份 $p_D\mathcal{N}(\cdot)/\lambda_{\mathrm{c}}$（分子分母同量纲，比值严格无量纲）。

先用两轨两观测（$T=2,m=2$）走通全部 $7$ 个合法事件：设 $p_D=0.8$、无量纲信杂密度比 $\ell_{ij}=\mathcal{N}(\vec{z}_j;\hat{\vec{z}}_i,\mathbf{S}_{ij})/\lambda_{\mathrm{c}}$，取顺接 $\ell_{11}=\ell_{22}=5$、交叉 $\ell_{12}=\ell_{21}=1$。逐事件代入式(9-31)列出完整账本如下：

| 联合事件 $A$ | 轨迹 1 分配 | 轨迹 2 分配 | 检出数 $d$ | 权重算式 $L(A)$ | 数值 | 归一化概率 $P(A\mid\mathbf{Z}_t)$ |
|---|---|---|---:|---|---:|---:|
| $A_1$ | 观测 1 | 观测 2 | 2 | $(0.8\times 5)(0.8\times 5)$ | 16.00 | $80/93\approx 0.8602$ |
| $A_2$ | 观测 2 | 观测 1 | 2 | $(0.8\times 1)(0.8\times 1)$ | 0.64 | $16/465\approx 0.0344$ |
| $A_3$ | 观测 1 | 漏检 | 1 | $(1-0.8)(0.8\times 5)$ | 0.80 | $4/93\approx 0.0430$ |
| $A_4$ | 漏检 | 观测 2 | 1 | $(1-0.8)(0.8\times 5)$ | 0.80 | $4/93\approx 0.0430$ |
| $A_5$ | 观测 2 | 漏检 | 1 | $(1-0.8)(0.8\times 1)$ | 0.16 | $4/465\approx 0.0086$ |
| $A_6$ | 漏检 | 观测 1 | 1 | $(1-0.8)(0.8\times 1)$ | 0.16 | $4/465\approx 0.0086$ |
| $A_7$ | 漏检 | 漏检 | 0 | $(1-0.8)^2$ | 0.04 | $1/465\approx 0.0022$ |

七项权重总和精确等于 $18.60$。按表一眼就能完成边缘化求和：包含“轨迹 1 配观测 1”的事件只有 $A_1,A_3$，得 $\beta_{11}=(16.00+0.80)/18.60=28/31\approx 0.9032$；包含“轨迹 1 配观测 2”的为 $A_2,A_5$，得 $\beta_{12}=(0.64+0.16)/18.60=4/93\approx 0.0430$；轨迹 1 漏检对应 $A_4,A_6,A_7$，得 $\beta_{10}=(0.80+0.16+0.04)/18.60=5/93\approx 0.0538$，三者之和严格为 $1$。

回到三帧算例**第 2 帧含杂波情形**（$T=2,m=3$）：取 $p_D=0.9$、$\lambda_{\mathrm{c}}=0.01\ \mathrm{deg}^{-1}$、$g(z\mid\theta)=(3\sqrt{2\pi})^{-1}\exp[-(z-\theta)^2/18]$，得 A 配 $31^\circ$ 信杂比 $12.579$、B 配 $48^\circ$ 信杂比 $10.648$。

每条轨迹各有 $4$ 种选择（配 $3$ 条观测之一或漏检），自由组合共 $4^2=16$ 种，减去两轨同时抢占同一条观测的 $3$ 种非法冲突，余下 $4^2-3=13$ 个合法事件。全部 $13$ 个合法事件总权重约 $110.600$，三项主导事件依次为“A 配 $31^\circ$ 且 B 配 $48^\circ$”权 $108.499$（占比 $0.9810$）、“A 配 $31^\circ$ 且 B 漏检”权 $1.132$（$0.0102$）、“A 漏检且 B 配 $48^\circ$”权 $0.958$（$0.0087$），其余十项合计约 $0.0001$。边缘求和得 A 配 $31^\circ$ 约 $0.9912$、B 配 $48^\circ$ 约 $0.9897$，$15^\circ$ 假峰几乎全被泊松杂波吸收；实用中应先按门控分簇再仅保留前 $K$ 个主导事件。

#### 关联后的均值与协方差 [★★ 进阶选读]

拿到单轨边缘概率 $\beta_j$（$\sum_j\beta_j=1$，$j=0$ 为漏检）后，JPDA 再次调用**引理 9-1（式(9-18)）**，把各条件卡尔曼后验 $\mathcal{N}(\vec{m}_j,\mathbf{P}_j)$ 矩匹配回单高斯，自动补上正半定的**关联不确定度扩散项** $\sum_j\beta_j\vec{\delta}_j\vec{\delta}_j^\top$：

$$\bar{\vec{m}}=\sum_j\beta_j\vec{m}_j,\qquad
\vec{\delta}_j=\vec{m}_j-\bar{\vec{m}},\qquad
\bar{\mathbf{P}}=\sum_j\beta_j\bigl(\mathbf{P}_j+\vec{\delta}_j\vec{\delta}_j^\top\bigr).\tag{9-32}$$

极简标量检验：先验均值 $0$、方差 $4$、$R=1$（增益 $K=0.8$），面对等权（$\beta_1=\beta_2=0.5$）对称观测 $\pm 2$。两条件后验均值为 $\pm 1.6$、方差同为 $0.8$，式(9-32)给出真实混合方差 $0.8+0.5(-1.6)^2+0.5(+1.6)^2=3.36$；若先平均观测成 $0$ 再跑普通 KF，方差虚降为 $0.8$，漏掉 $2.56$ 的归属不确定度（详见 [Fortmann 等 1983, §II](https://doi.org/10.1109/JOE.1983.1145560) 与练习 [E09-23](#e09-23)）。不过每帧压回单高斯也会在两人交叉并行时引发**轨迹合并**（track coalescence），单靠软关联不能保住身份。

#### 多帧假设、标签与检测前追踪 [★★★ 专题深化]

针对第 3 帧交叉的身份歧义，三类高阶范式给出了各自破局思路：

- **多假设跟踪（MHT）：第 3 帧保留分叉、第 4 帧转向破局与剪枝**：MHT 不急于在交叉瞬间压回单高斯，而是把竞争历史并行留在假设树中，等后续帧拉开差距再延迟裁决（[Reid 1979](https://doi.org/10.1109/TAC.1979.1102177)）。将前文第 3 帧延展到第 4 帧：两轨均预测 $40^\circ$、角速度 $\pm 10^\circ/\mathrm{frame}$，收到 $Z_3=\{39^\circ,41^\circ\}$，设增益 $K_\theta=0.5,\ K_{\dot\theta}=0.5$：
    - **第 3 帧分叉（平局）**：分裂为 $H_1$ 与 $H_2$ 两分支——$H_1$ 令 A 配 $41^\circ$ 更新至 $(40.5^\circ,+10.5^\circ/\mathrm{frame})$、B 配 $39^\circ$ 更新至 $(39.5^\circ,-10.5^\circ/\mathrm{frame})$；$H_2$ 令 A 配 $39^\circ$ 更新至 $(39.5^\circ,+9.5^\circ/\mathrm{frame})$、B 配 $41^\circ$ 更新至 $(40.5^\circ,-9.5^\circ/\mathrm{frame})$，两分支当帧似然打平。
    - **第 4 帧转向/加速破局**：两分支向前预测一行——$H_1$ 预测 $(51.0^\circ,29.0^\circ)$，$H_2$ 预测 $(49.0^\circ,31.0^\circ)$。此时两位说话人略微加速拉开间距，第 4 帧测得 $Z_4=\{52^\circ,28^\circ\}$：$H_1$ 顺接残差为 $(+1^\circ,-1^\circ)$、残差平方和仅 **$2\ \mathrm{deg}^2$**；$H_2$ 顺接残差为 $(+3^\circ,-3^\circ)$、残差平方和高达 **$18\ \mathrm{deg}^2$**！在新息方差 $S=9\ \mathrm{deg}^2$ 下，$H_1$ 与 $H_2$ 的似然比一下子拉开到 $\exp\!\bigl((18-2)/18\bigr)=\exp(8/9)\approx 2.43$ 倍（后验权重跃升至 $70.9\%$ 对比 $29.1\%$），顺利打破第 3 帧平局。（若两人始终保持严格镜像对称，纯角度仍难区分，需引入声纹或视觉线索。）工程上主流采用**面向轨迹的 MHT（TOMHT）**：每帧用 **Murty $K$-best 指派**展开前 $K$ 个可行配对，用最大权独立集（MWIS）选无冲突全局组合，并配合 **$N$-scan 剪枝**锁定 $t-N$ 帧根分支、剪除竞争子树。

- **持续轨迹标签与单目标空观测存在概率更新**：给每个潜在声源绑定出生时刻生成的不可变标签 $\ell^{(i)}=(t_b,k)$，并用存在概率 $r^{(i)}\in[0,1]$ 与条件密度 $p^{(i)}(\vec{x})$ 联合刻画（多目标带标签扩展即后文的 LMB）。对单个候选声源（存在先验 $r$、检出率 $p_D$）收到空观测 $Z=\varnothing$：“不存在”概率 $1-r$、“存在但漏检”概率 $r(1-p_D)$，全概率为 $1-rp_D$，由贝叶斯公式得单伯努利空观测存在更新式（[Vo 与 Ma 2006 预印本 §II-B](https://www.ee.cuhk.edu.hk/~wkma/publications/gmphd_2col.pdf)）：

    $$r^+=\Pr(\text{存在}\mid Z=\varnothing)=\frac{r(1-p_D)}{1-rp_D},\qquad 0\le r,p_D\le 1,\quad 1-rp_D>0.\tag{9-33}$$

    取 $r=0.8$：高检出率 $p_D=0.9$ 却收空观测时 $r^+$ 骤降至 $0.08/0.28\approx 0.286$；停顿期有效检出率仅 $p_D=0.1$ 时 $r^+$ 稳在 $0.72/0.92\approx 0.783$（与泊松 PHD 的对照见练习 [E09-13](#e09-13)）。

- **检测前追踪（TBD）直接 SRP-PHAT 伪似然与活动耦合笛卡尔波达方向（ACCDOA）**：TBD 跳过硬阈值寻峰，把连续空间谱 $P_{\mathrm{SRP}}(\vec{x})$ 直接送入粒子权重更新（[Ward 等 2003](https://doi.org/10.1109/TSA.2003.818112)）。令 $\zeta>0$ 控制峰锐化温度（区别于门控阈值 $\gamma_G$）、杂波底垫 $\epsilon_0>0$ 防止单帧弱语音塌缩：

    $$g_{\mathrm{TBD}}\!\bigl(P_{\mathrm{SRP}}\mid\vec{x}_t^{(i)}\bigr)
    \propto\bigl[\max\!\bigl(P_{\mathrm{SRP}}(\vec{x}_t^{(i)}),0\bigr)\bigr]^\zeta+\epsilon_0
    \quad\text{或}\quad
    \exp\!\bigl(\zeta\,\widetilde{P}_{\mathrm{SRP}}(\vec{x}_t^{(i)})\bigr).\tag{9-34}$$

    其中 $\widetilde{P}_{\mathrm{SRP}}$ 为扣本底并按噪声标准差归一化的校准空间谱；分类网络的 `softmax` 在纯噪声帧也会归一为 $1$，不宜未经校准直接充当似然。工程上常配**随机区域收缩（SRC）**或“粗网格缓存插值 + 局部细搜”降算力；第 4 章的 ACCDOA 亦属逐帧输出，仍需衔接时序滤波与跨帧关联。

#### PHD 强度：人数期望与单帧更新 [★★★ 专题深化]

会议室同时说话人数 $N_t$ 在 $0,1,2,\ldots$ 间随机增减且无天然顺序。**随机有限集（RFS）** $X_t=\{\vec{x}_{t,1},\ldots,\vec{x}_{t,N_t}\}$ 可直接理解为“装有随机个数无编号小球的口袋”：球数 $N_t$ 与各球位置 $\vec{x}_{t,i}$ 皆为随机变量。

**概率假设密度（PHD）**只递推其一阶统计矩——强度函数 $D_t(\vec{x})$：把方向空间切成极细的微元格 $\mathrm{d}\vec{x}$，当格内细到至多只能站 $1$ 人时，该格里的期望人数 $D_t(\vec{x})\,\mathrm{d}\vec{x}$ 就近似等于“这格里恰好站着一个人的概率”，逐格累加的积分 $\int_A D_t(\vec{x})\,\mathrm{d}\vec{x}$ 等于区域 $A$ 内的**期望目标个数**，全空间积分 $\hat{N}_t=\int D_t(\vec{x})\,\mathrm{d}\vec{x}$ 给出期望声源总数。PHD 免去显式观测关联枚举，但不维护身份标签也不刻画人数方差；CPHD 同步递推基数分布但仍无标签（见练习 [E09-13](#e09-13)）。

在独立点目标、泊松杂波（强度 $\kappa_t(\vec{z})$）与新生强度 $\gamma_{\mathrm{b},t}(\vec{x})$（下标 $\mathrm{b}$ 明确标示新生 birth，区别于门控阈值 $\gamma_G$）下，记存活强度 $s_t(\vec{\xi})=p_S(\vec{\xi})D_{t-1}(\vec{\xi})$，**预测步**为

$$D_{t|t-1}(\vec{x})=\gamma_{\mathrm{b},t}(\vec{x})+\int f_t(\vec{x}\mid\vec{\xi})s_t(\vec{\xi})\,\mathrm{d}\vec{\xi}.\tag{9-35}$$

简记预测强度 $D_t^-(\vec{x})=D_{t|t-1}(\vec{x})$ 与可检出强度 $u_t(\vec{x})=p_D(\vec{x})D_t^-(\vec{x})$，收到观测集 $Z_t$ 后的**闭式更新步**为

$$\begin{aligned}
\eta_t(\vec{z})&=\kappa_t(\vec{z})+\int g_t(\vec{z}\mid\vec{\xi})u_t(\vec{\xi})\,\mathrm{d}\vec{\xi},\\
D_t(\vec{x})&=[1-p_D(\vec{x})]D_t^-(\vec{x})+\sum_{\vec{z}\in Z_t}\frac{g_t(\vec{z}\mid\vec{x})u_t(\vec{x})}{\eta_t(\vec{z})}.
\end{aligned}\tag{9-36}$$

式(9-36)的物理账本就是**“漏检留存 + 每条观测按贝叶斯责任瓜分”**：第一项保留未检出质量（$Z_t=\varnothing$ 时仅剩此项衰减）；第二项中每条观测 $\vec{z}$ 把 $1$ 份证据按比例分给各候选位置与杂波，目标总份额为 $I_t(\vec{z})/\eta_t(\vec{z})\le 1$，其余 $\kappa_t(\vec{z})/\eta_t(\vec{z})$ 归杂波。

两格离散手算检查：设预测质量 $\vec{D}^-=[0.8,0.6]^\top$、$p_D=1$、单条观测似然 $\vec{g}=[0.9,0.1]^\top$、杂波 $\kappa=0.1$，总盘子 $\eta=0.1+0.72+0.06=0.88$，瓜分份额依次为网格 1 得 $9/11\approx 0.818$、网格 2 得 $3/44\approx 0.068$、杂波得 $5/44\approx 0.114$。

若改 $p_D=0.5$，可检出质量 $[0.4,0.3]^\top$、$\eta_t=0.49$，检出份额 $36/49$ 与 $3/49$ 再加漏检质量 $0.7$，总期望人数为 $733/490\approx 1.496$。注意室内镜面反射与近场宽源可能违背独立杂波与点目标假设。

#### GM-PHD 随机有限集递推 [★★★ 专题深化]

在线性高斯模型（式(9-2)）且 $p_S,p_D$ 为常数时，**高斯混合 PHD（GM-PHD）**用加权高斯之和 $D_{t-1}(\vec{x})=\sum_{j=1}^{J_{t-1}}w_{t-1}^{(j)}\mathcal{N}(\vec{x};\vec{m}_{t-1}^{(j)},\mathbf{P}_{t-1}^{(j)})$ 给出式(9-35)～式(9-36)的闭式四步递推（[Vo 与 Ma 2006, *IEEE TSP* 54(11):4091–4104](https://doi.org/10.1109/TSP.2006.881190)），各权重 $w^{(j)}>0$ 为对应峰的期望人数；相比 JPDA/MHT 需要枚举全部一对一全局配对（组合数随轨迹与观测数呈阶乘级膨胀），GM-PHD 只需把 $J_{t|t-1}$ 个预测峰与 $m$ 条观测两两做 $J_{t|t-1}\times m$ 次局部 KF 更新，将关联计算量降为多项式级：

- **第 1 步（预测）**：将新生强度 $\gamma_{\mathrm{b},t}(\vec{x})=\sum_{i=1}^{J_{\mathrm{b},t}}w_{\mathrm{b},t}^{(i)}\mathcal{N}(\vec{x};\vec{m}_{\mathrm{b},t}^{(i)},\mathbf{P}_{\mathrm{b},t}^{(i)})$ 与经标准 KF 外推并乘以 $p_S$ 的存活分量合并，得 $J_{t|t-1}=J_{t-1}+J_{\mathrm{b},t}$ 个预测分量 $\{w_{t|t-1}^{(j)},\vec{m}_{t|t-1}^{(j)},\mathbf{P}_{t|t-1}^{(j)}\}$。
- **第 2 步（更新）**：保留 $J_{t|t-1}$ 个漏检分量 $(1-p_D)w_{t|t-1}^{(j)}$，并对每条观测 $\vec{z}\in Z_t$ 与每个预测分量做标准 KF 更新，记新息协方差 $\mathbf{S}_t^{(j)}=\mathbf{H}\mathbf{P}_{t|t-1}^{(j)}\mathbf{H}^\top+\mathbf{R}$ 与观测似然 $q_t^{(j)}(\vec{z})=\mathcal{N}(\vec{z};\mathbf{H}\vec{m}_{t|t-1}^{(j)},\mathbf{S}_t^{(j)})$，赋予归一化权重

    $$w_t^{(j)}(\vec{z})=\frac{p_D w_{t|t-1}^{(j)}q_t^{(j)}(\vec{z})}{\kappa_t(\vec{z})+p_D\sum_{l=1}^{J_{t|t-1}}w_{t|t-1}^{(l)}q_t^{(l)}(\vec{z})}.$$

- **第 3～4 步（剪枝、引理 9-1 马氏合并与状态提取）**：删除权重低于 $T_{\mathrm{thresh}}$ 的弱分量；以最大权分量 $j$ 为锚点收集平方马氏距离 $\le U$ 的邻近集 $\mathcal{L}$，调用**引理 9-1（式(9-18)）**合并出 $(\tilde{w},\tilde{\vec{m}},\tilde{\mathbf{P}})$，最后提取所有 $\tilde{w}_t^{(k)}>0.5$ 的峰均值组成 $\hat{X}_t$。例如 $(w_1=0.6,m_1=30^\circ,P_1=1)$ 与 $(w_2=0.3,m_2=32^\circ,P_2=1)$ 距离 $4\le U=4$，合并为 $\tilde{w}=0.9>0.5,\tilde{m}\approx 30.67^\circ,\tilde{P}\approx 1.89\ \mathrm{deg}^2$；强非线性场景可改用粒子 PHD，见 [Mahler 2003](https://doi.org/10.1109/TAES.2003.1261119)、[Evers 与 Naylor 2018](https://doi.org/10.1109/TSP.2017.2775590) 及 [Liu 等 2019](https://openresearch.surrey.ac.uk/esploro/outputs/journalArticle/Audio-Visual-Particle-Flow-SMC-PHD-Filtering-for/99513411302346)。

**极简手算：GM-PHD 如何让“1 峰裂变出 2 峰”？** 结合图 156(a) 走通一次新说话人进场：设上帧只有 $1$ 人在 $-20^\circ$（$w_1=1.0$），$p_S=0.95$，新生探索峰放在 $+26^\circ$（权仅 $w_{\mathrm{b}}=0.30$）。预测步得到存续峰 $0.95$（$-20^\circ$）与弱新生峰 $0.30$（$+26^\circ$），对应图 156(a) 的蓝虚线与橙点线。

本帧同时收到两处观测 $z_1=-20^\circ$、$z_2=+26^\circ$：设 $p_D=0.9$、杂波 $\kappa=0.001\ \mathrm{deg}^{-1}$，两峰隔了 $46^\circ$ 交叉似然近似 $0$，各峰对自身观测的似然 $q=0.10\ \mathrm{deg}^{-1}$：

- 观测 $z_1=-20^\circ$ 激活存续峰：$w_1(z_1)=\frac{0.9\times 0.95\times 0.10}{0.001+0.0855}\approx 0.988$；
- 观测 $z_2=+26^\circ$ 激活新生峰：$w_2(z_2)=\frac{0.9\times 0.30\times 0.10}{0.001+0.027}\approx 0.964$（原本 $0.30$ 的弱底峰因匹配观测瞬间长成近 $1$ 的主峰）；
- 连同漏检留存项 $(1-0.9)\times 0.95=0.095$（$-20^\circ$）与 $(1-0.9)\times 0.30=0.030$（$+26^\circ$）同位合并后，两座峰的精确权重分别为 $0.988+0.095=1.083$ 与 $0.964+0.030=0.994$，总期望人数为 $1.083+0.994\approx 2.08$。这里存续峰权略超 $1$ 并非算错：PHD 权重代表泊松点过程的**局部期望人数**（而非以 $1$ 为上限的存在概率），观测高度吻合并加上漏检留存项时单峰可略超 $1$；两座绿色主峰均远超 $0.5$ 提取门限，顺利实现“1 峰变 2 峰”。

![图156：多目标 GM-PHD 强度函数演化与 OSPA/GOSPA 误差三项直观分解](../figures/fig156_gmphd_intensity_ospa_gospa.png)

读图 156 可把本节的强度递推与下一节的多目标评测连成闭环：**左图 (a)** 完整呈现上述 GM-PHD “预测（积分 $\approx 0.95$）+ 新生（积分 $\approx 0.30$）$\to$ 更新裂变出目标 1（$-20^\circ$）与新生目标 2（$+26^\circ$）、稳态示意总积分 $2.00$（对应上文精确算术总和 $2.08$）”的过程；**右图 (b)** 则预告下一节将推导的 **OSPA 与 GOSPA** 核心差异——当场景同时出现 $1$ 个漏检与 $1$ 个虚警（人数恰巧相等）时，GOSPA 把定位、漏检（$c/2$）与虚警（$c/2$）拆成三段堆叠明账（$2+5+5=12$），而 OSPA 经基数归一化后为 $6.0$。下表汇总从基础 RFS 到带标签实用滤波的演进层级：

| RFS → PHD → LMB 递进层级 | 递推对象与数学表示 | 人数估计机制 | 轨迹身份与声学适用边界 |
|---|---|---|---|
| **RFS（随机有限集）** | 完整多目标后验集合密度 $p_t(X_t\mid Z_{1:t})$ | 精确刻画任意人数基数分布 | 统一理论基座，直接数值积分开销不可行 |
| **PHD / GM-PHD** | 一阶强度 $D_t(\vec{x})$（式(9-35)～式(9-36)） | 空间积分（权重和）给期望人数 | 免显式关联枚举；无身份标签，漏检时人数易抖动 |
| **CPHD** | 强度 $D_t(\vec{x})$ 与离散人数分布 $p_t(n)$ | 显式递推基数概率分布与方差 | 抑制单帧漏检导致的人数跳变；仍无原生身份标签 |
| **LMB / $\delta$-GLMB** | 带唯一出生标签的伯努利分量 $\{(r^{(i)},p^{(i)},\ell^{(i)})\}$（式(9-33)） | 存在概率之和 $\sum_i r^{(i)}$ | 原生输出持续轨迹 ID；假设截断过严会在交叉区丢分支 |

<a name="sec-9-3-3"></a>

#### 9.3.3 可执行基线与双目标交叉实验

下面通过一段可手算复核的双目标交叉实验，看清“集合位置全对、轨迹身份全反”的经典陷阱，随后正式定义多目标追踪的两类核心评测指标：无标签集合距离（OSPA / GOSPA）与带身份的跟踪准确度（MOTA / IDSW）。

#### 两目标交叉、短暂缺测与控制限速

[双目标交叉与限速演示脚本](../codes/chapters/ch09/tracking_crossing_dropout_demo.py)用确定性角度序列演示双目标交叉、单源停顿与波束限速，可通过 `.venv/bin/python -m codes.chapters.ch09.tracking_crossing_dropout_demo` 运行。

为便于心算，取步长 $\Delta t=1\ \mathrm{s}$：轨迹 A 初态 $[20^\circ,+10^\circ/\mathrm{s}]^\top$，轨迹 B 初态 $[60^\circ,-10^\circ/\mathrm{s}]^\top$，初始协方差均为 $\mathbf{I}$，过程噪声 $\mathbf{Q}=\operatorname{diag}(0.1,0.01)$，观测方差 $R=1\ \mathrm{deg}^2$。

四帧真值依次为 $t=1\ \mathrm{s}:(30^\circ,50^\circ)$、$t=2\ \mathrm{s}:(41^\circ,39^\circ)$、$t=3\ \mathrm{s}:(50^\circ,30^\circ)$ 与 $t=4\ \mathrm{s}:(60^\circ,20^\circ)$。

关联器采用门限 $15^\circ$ 内的全局最近邻（GNN，增广代价矩阵与配对数优先边界见 §9.3.2）一对一分配：本基线先最大化门内配对数，再最小化残差平方和，并列时按轨迹与观测列表顺序打破平局。

关键转折出现在 $t=2\ \mathrm{s}$：按匀速外推，轨迹 A 与 B 同时到达 $40^\circ$，而真值恰为对称的 $A=41^\circ,B=39^\circ$（到达观测按顺序依次为原本属于 B 的 $39^\circ$ 与属于 A 的 $41^\circ$）。顺接与交叉两种配对残差平方和均为 $2\ \mathrm{deg}^2$；平局规则把 $39^\circ$ 派给 A、$41^\circ$ 派给 B，造成 $2$ 次身份错配。然而抹去标签只看集合，观测集与真值集同为 $\{39^\circ,41^\circ\}$，按紧接下文的式(9-37)算出的未滤波 OSPA 却是 $0^\circ$。

下表逐帧对比了该硬关联追踪器与“理想真值标签关联（仅作上限诊断对照）”的角误差与轨迹 A 方差：

| t（s） | 真值 A/B | 观测与真标签 | 分配至 A/B | 错配数 | 硬关联角误差 A/B（度） | 真值关联角误差 A/B（度） | A 角度方差（度²） |
|---|---|---|---|---:|---:|---:|---:|
| 1 s | 30° / 50° | 30°(A)、50°(B) | A / B | 0 | 0.00 / 0.00 | 0.00 / 0.00 | 0.68 |
| 2 s | 41° / 39° | 39°(B)、41°(A) | B / A | 2 | 1.68 / 1.68 | 0.32 / 0.32 | 0.68 |
| 3 s | 50° / 30° | 30°(B)，A 静默 | 缺测 / B | 0 | 1.00 / 0.36 | 1.00 / 0.36 | 1.80 |
| 4 s | 60° / 20° | 60°(A)、20°(B) | A / B | 0 | 0.28 / 0.18 | 0.28 / 0.18 | 0.79 |

顺着时间轴读表可见三条规律：

1. **第 $2\ \mathrm{s}$ 错配放大误差五倍**：账面方差仍停在 $0.68\ \mathrm{deg}^2$，错配却把反方向观测拉进更新并拖偏速度（A 落至 $39.32^\circ$、速度降至 $9.68^\circ/\mathrm{s}$），角误差从理想关联的 $0.32^\circ$ 涨到 $1.68^\circ$。
2. **第 $3,4\ \mathrm{s}$ 两列数值相同源于对称性**：$t=2\ \mathrm{s}$ 两真值相对 $40^\circ$ 严格对称，使硬关联与理想关联留下等幅异号的残余偏移，故后续绝对误差恰好相等——第 $3\ \mathrm{s}$ 为 $49.00^\circ/30.36^\circ$ 对比 $51.00^\circ/29.64^\circ$，第 $4\ \mathrm{s}$ 为 $59.72^\circ/20.18^\circ$ 对比 $60.28^\circ/19.82^\circ$。
3. **第 $3\ \mathrm{s}$ 速度惯性护住静默轨**：说话人 A 短暂停顿使方差涨至 $1.80\ \mathrm{deg}^2$，正向速度惯性继续将 A 推向 $50^\circ$，避开了 B 的 $30^\circ$ 观测，待第 $4\ \mathrm{s}$ 重新开口后顺利找回配对并将方差压回 $0.79\ \mathrm{deg}^2$。

同一脚本也核算了无观测外推期间**波束转向限速**的滞后账：从 $[20^\circ,10^\circ/\mathrm{s}]^\top$、$\mathbf{P}_0=\mathbf{I}$ 连续两秒缺测，预测角走到 $30^\circ$ 与 $40^\circ$，角度方差按式(9-4)增至 $2.10\ \mathrm{deg}^2$ 与 $5.21\ \mathrm{deg}^2$。若下游波束限速 $5^\circ/\mathrm{s}$，实际波束指向只能走到 $25^\circ$ 与 $30^\circ$，产生 $5^\circ$ 与 $10^\circ$ 确定性滞后。因此转向限速需结合帧移、正常最大角速度与波束主瓣宽度联合整定。

**动手交互体验交叉与门控**：打开[多目标声源追踪实验室](../assets/readme/lab/tracking-lab.html)（或[在线体验](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html)），选择“双源交叉”场景：先用 **GNN 硬指派**运行，可以看到两条轨迹在交叉瞬间触发身份互换（`IDSW = 2`）；切换为 **JPDA 软关联**，可直观对比 `IDSW = 0` 的轨迹平滑保真效果，并拖动 $\chi^2$ 马氏门控阈值观察反射杂波拒识率与漏检率的实时权衡。

#### OSPA：集合位置与人数的归一化误差

多目标追踪每帧输出估计集合 $Y=\{y_1,\ldots,y_n\}$，真值集合为 $X=\{x_1,\ldots,x_m\}$；当 $m\neq n$ 时普通单目标 RMSE 无法定义。**最优子模式分配距离（OSPA）**把“位置偏了多少”与“人数错几个”统一折算为带物理量纲的度量（见 [Schuhmacher、Vo 与 Vo 2008, *IEEE TSP* 56(8):3447–3457](https://doi.org/10.1109/TSP.2008.920469)）。

设单点距离为 $d(x,y)$：圆周方位取 $|\operatorname{wrap}_{180}(\theta_1-\theta_2)|$，不跨接缝的有限扇区取普通绝对差。给定截断距离 $c>0$（单个未配对漏检/虚警的封顶惩罚）与阶数 $1\le p<\infty$，定义截断距离 $d_c(x,y)=\min\{c,d(x,y)\}$ 与代价 $a_{ij}=d_c(x_i,y_j)^p$。

当 $n\ge m>0$ 时，令 $\pi$ 遍历 $\{1,\ldots,n\}$ 的全部单射配对，经匈牙利指派求得最小匹配和 $J_*$，再为多出的 $(n-m)$ 个点每点罚 $c^p$ 得基数代价 $C$，除以较大基数 $n$ 后开 $p$ 次方：

$$\begin{aligned}
J_*&=\min_{\pi}\sum_{i=1}^m a_{i,\pi(i)},\\
C&=c^p(n-m),\\
d_p^{(c)}(X,Y)&=\left(\frac{J_*+C}{n}\right)^{1/p}.
\end{aligned}\tag{9-37}$$

若 $m>n>0$ 则对调 $X,Y$ 取 $d_p^{(c)}(Y,X)$ 保持对称；两空集距离为 $0$，仅一方为空时距离恒为 $c$。注意 $J_*+C$ 只除以一次 $\max(m,n)$，横向对比算法时应锁定相同的 $(p,c)$ 与角度距离约定。

#### GOSPA：把定位、漏检与虚警分开

OSPA 除以 $\max(m,n)$ 会带来稀释效应：算法原本漏掉 $1$ 人或冒出 $1$ 个虚警，只要场景多站进几个容易测准的静止目标，分母变大就会让 OSPA 看起来更小。**广义 OSPA（GOSPA）**去掉了人数归一，并在 $\alpha=2$（$p\ge 1,c>0$）时把总误差精确拆成**定位、漏检与虚警**三笔明账（对照上文图 156(b)，见 [Rahmathullah 等 2017](https://arxiv.org/abs/1601.05585)）。

令 $\mathcal{M}$ 遍历 $X$（$m$ 点）与 $Y$（$n$ 点）之间的任意部分一对一匹配集合，成功配对 $|\mathcal{M}|$ 对，余下 $(m-|\mathcal{M}|)$ 个漏检与 $(n-|\mathcal{M}|)$ 个虚警各罚 $c^p/2$。GOSPA 的 $p$ 次方定义为

$$\begin{aligned}
J_{\mathrm{loc}}&=\sum_{(i,j)\in\mathcal{M}}d(x_i,y_j)^p,\qquad
J_{\mathrm{card}}=\frac{c^p}{2}(m+n-2|\mathcal{M}|),\\
J&=J_{\mathrm{loc}}+J_{\mathrm{card}},\qquad
D_{\mathrm{G}}^p=\min_{\mathcal{M}} J.
\end{aligned}\tag{9-38}$$

最后开根得 $D_{\mathrm{G}}=(D_{\mathrm{G}}^p)^{1/p}$（$p>1$ 时具有可加性的是开根前的 $D_{\mathrm{G}}^p$）。式(9-38)无需显式截断 $d(x_i,y_j)$：只要 $d>c$，拆成“$1$ 漏检 + $1$ 虚警”的代价 $c^p/2+c^p/2=c^p<d^p$ 更低，优化会自动放弃超距配对。

临界点 $d=c$ 处按规范分解只保留严格满足 $d<c$ 的配对。例如 $p=1,c=10^\circ$ 时，真值 $0^\circ$ 对估计 $10^\circ$ 拆为 $5^\circ$ 漏检、$5^\circ$ 虚警与 $0^\circ$ 定位（稀释对照见练习 [E09-14](#e09-14)）。

用一组三行手算直接对齐图 156(b) 的堆叠柱：设真值集 $X=\{10^\circ,\ 50^\circ\}$（$m=2$）、估计集 $Y=\{12^\circ,\ 90^\circ\}$（$n=2$），取 $p=1,c=10^\circ,\alpha=2$：

- **定位项**：$12^\circ$ 配 $10^\circ$，距差 $|12^\circ-10^\circ|=2^\circ<c$，贡献定位误差 $2.0^\circ$；
- **OSPA 结果**：$90^\circ$ 与 $50^\circ$ 差 $40^\circ>c$，截断计为 $10^\circ$ 后除以人数 $n=2$，得 $d_1^{(10)}(X,Y)=(2^\circ+10^\circ)/2=6.0^\circ$；
- **GOSPA 分解**：放弃超距配对后将 $50^\circ$ 记作 $1$ 个漏检（罚 $c/2=5^\circ$）、将 $90^\circ$ 记作 $1$ 个虚警（罚 $c/2=5^\circ$），三笔明账直接加总得 $D_{\mathrm{G}}=2^\circ+5^\circ+5^\circ=12.0^\circ$，与图 156(b) 的三段柱高完全一致。

需要牢记：OSPA 与 GOSPA 都在**单帧无标签点集**上重寻配对。如果两帧真值均在 $\{-20^\circ,+20^\circ\}$，追踪器第 $1$ 帧报 $\{\text{ID1}:-20^\circ,\ \text{ID2}:+20^\circ\}$、第 $2$ 帧标签互换，两帧的 OSPA 与 GOSPA 都是 $0^\circ$，但下游绑定 `ID1` 的音轨已经切到了另一个人。

[LOCATA 官方评测](https://arxiv.org/pdf/1909.01008)用 OSPA 评价无标签集合误差，并在多源任务 2、4、6 用每秒轨迹碎片数衡量连续性；论文图 9 将轨迹交换与中断均计入碎片。若还需单独考核身份切换，可采用 [Bernardin 与 Stiefelhagen（2008）的 CLEAR MOT](https://doi.org/10.1155/2008/246309)，报告多目标追踪准确度（MOTA）及身份切换次数（IDSW）。设第 $t$ 帧真值活跃数为 $g_t$，在门限 $\tau_{\mathrm{match}}$ 内优先沿用上帧 ID 对应后再最小距离匹配，记漏检 $\mathrm{FN}_t$、虚警 $\mathrm{FP}_t$ 与换号 $\mathrm{IDSW}_t$：

$$\begin{aligned}
E_{\mathrm{tot}}
&=\sum_t\bigl(\mathrm{FN}_t+\mathrm{FP}_t
+\mathrm{IDSW}_t\bigr),\\
\mathrm{MOTA}
&=1-\frac{E_{\mathrm{tot}}}{\sum_t g_t}.
\end{aligned}\tag{9-39}$$

重算刚才的两帧互换：$\sum g_t=4$，$\mathrm{FN}=\mathrm{FP}=0$ 且逐帧 $\mathrm{OSPA}=0^\circ$，但第 $2$ 帧两位说话人换号令 $\mathrm{IDSW}_2=2$，把 `MOTA` 拉低至 $1-2/4=0.50$；若第 $2$ 帧再多出一条 $-45^\circ$ 回声假轨（$\mathrm{FP}_2=1$），`MOTA` 降至 $0.25$。高虚警下 `MOTA` 甚至可取负值，复算见练习 [E09-22](#e09-22)；更均衡的轨迹指标可参见高阶追踪准确度（Higher Order Tracking Accuracy，HOTA；[Luiten 等 2021](https://doi.org/10.1007/s11263-020-01375-2)）与轨迹集度量（[García-Fernández 等 2020](https://arxiv.org/abs/1605.01177)）。

#### 上游实现与适用范围

阅读和复用开源追踪库时，不能默认类名相同就代表数学约定一致。例如 FilterPy 提供了 EKF、UKF 与 IMM 骨架，但组合调用 `predict_update()` 与分步调用在雅可比求值时点上存在差异，缺测时 IMM 的融合权重也需对照式(9-19)核实；Stone Soup 提供了 JPDA 与 GM-PHD 剪枝合并模块，接入时需核查出生覆盖域、剪枝损失与交叉合并边界（版本与详细核查见[追踪研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md#tracking-upstream-audit)）。

把雷达或平面视觉教程代码迁移到麦克风阵列方向追踪时，至少要同步改写三处底层接口：观测残差与新息门控必须接入圆周角环绕算子；空间杂波强度 $\kappa$ 的量纲须从“每平方米假点数”切换为角空间测度（每弧度或每立体角的反射假峰数）；检测概率 $p_D$ 则须同时反映定位器漏检与人类说话的音节停顿，不能照搬雷达的恒定高 $p_D$。

MHT 已有可阅读的受限参考：[Stone Soup](https://github.com/dstl/Stone-Soup) 的多帧指派示例结合 `MFAHypothesiser` 与 OR-Tools 整数规划求解器实现三帧滑窗分配与 N-scan 剪枝（固定三个目标，未接入动态出生与消亡；锁定版本见[上游源码版本清单](../codes/chapters/ch00/SOURCES.lock.json)）。

另一条在声学阵列中很实用的折中是 **Rao–Blackwell 化蒙特卡洛数据关联（RBMCDA）**：让粒子只采样离散的“关联历史及出生/消亡假设”，而在给定关联历史条件下，各目标的连续运动交由闭式卡尔曼滤波精确递推。开源空间音频框架（Spatial Audio Framework，SAF）即采用此混合架构（见 [McCormack 等 EUSIPCO 2021, §III](https://eurasip.org/Proceedings/Eusipco/Eusipco2021/pdfs/0000206.pdf)）。至于 CPHD 与 LMB/$\delta$-GLMB，可参考 [Ba-Tuong Vo 研究主页](https://ba-tuong.vo-au.com/codes.html)的学术 MATLAB 源码，商用部署需依据发表公式独立实现并回归参数标定。

<a name="sec-9-4"></a>

### 9.4 定位、追踪与波束形成的接口

#### 滤波、预测与在线固定滞后平滑

用 $\hat{\vec{s}}_{u|t}$ 表示利用截至时刻 $t$ 的观测去估计时刻 $u$ 的状态，按 $u$ 与 $t$ 的顺序严格区分三类任务（见 [Kalman 1960](https://people.duke.edu/~hpgavin/SystemID/References/Kalman-JBE-1960.pdf)）：$u=t$ 为**因果滤波**，$u>t$ 为**状态预测**，$u<t$ 为**状态平滑**。

平滑并不限于离线整段处理：在线转写或字幕分段常采用 1～3 帧的**固定滞后平滑**，每来一帧新音频就回修几十毫秒前的轨迹；但这类滞后时刻的平滑角不应直接充当实时波束的当前指向。

在线性高斯模型下，设 $\mathbf{F}_{t+1}$ 为 $t\to t+1$ 转移矩阵且 $\mathbf{P}_{t+1|t}$ 非奇异。已知时刻 $t$ 滤波后验 $(\vec{m}_{t|t},\mathbf{P}_{t|t})$、一步预测 $(\vec{m}_{t+1|t},\mathbf{P}_{t+1|t})$ 与更新后验 $(\vec{m}_{t+1|t+1},\mathbf{P}_{t+1|t+1})$，经典的 **Rauch–Tung–Striebel（RTS）平滑器**一步反向回修为：

$$\begin{aligned}
\mathbf{C}_t
&=\mathbf{P}_{t|t}\mathbf{F}_{t+1}^\top
(\mathbf{P}_{t+1|t})^{-1},\\
\vec{a}_t&=\vec{m}_{t+1|t+1}-\vec{m}_{t+1|t},\\
\mathbf{B}_t&=\mathbf{P}_{t+1|t+1}-\mathbf{P}_{t+1|t},\\
\vec{m}_{t|t+1}&=\vec{m}_{t|t}+\mathbf{C}_t\vec{a}_t,\\
\mathbf{P}_{t|t+1}
&=\mathbf{P}_{t|t}+\mathbf{C}_t\mathbf{B}_t\mathbf{C}_t^\top.
\end{aligned}\tag{9-40}$$

从联合高斯条件分布容易看清式(9-40)的含义：它的结构与一元线性回归的斜率 $\operatorname{Cov}(X,Y)/\operatorname{Var}(Y)$ 完全同形——给定 $t$ 帧及以前观测时，$\vec{s}_t$ 与 $\vec{s}_{t+1}=\mathbf{F}_{t+1}\vec{s}_t+\vec{v}_{t+1}$ 的互协方差正是 $\mathbf{P}_{t|t}\mathbf{F}_{t+1}^\top$，因此平滑增益 $\mathbf{C}_t$ 就是“互协方差除以 $t+1$ 帧预测总方差”的回归系数，衡量下一帧的新修正量 $\vec{a}_t$ 里有多少应回溯归因于第 $t$ 帧的旧状态、多少属于本步新添的过程噪声。例如一维随机游走（$F=1$）在 $m_{1|1}=2/3,P_{1|1}=2/3$ 处叠加过程噪声 $Q=1$，使预测方差涨为 $P_{2|1}=5/3$，平滑增益 $C_1=(2/3)/(5/3)=2/5$；第 $2$ 帧实测把均值拉至 $m_{2|2}=1/4$（修正量 $a_1=-5/12$），按 $2/5$ 折算回第 $1$ 帧即得 $m_{1|2}=2/3+(2/5)(-5/12)=1/2$（完整推导见练习 [E09-15](#e09-15)）。

同时，观测更新使 $\mathbf{P}_{t+1|t+1}\preceq\mathbf{P}_{t+1|t}$，差矩阵 $\mathbf{B}_t$ 半负定，二次型 $\mathbf{C}_t\mathbf{B}_t\mathbf{C}_t^\top$ 进一步压缩了历史方差（角度差 $\vec{a}_t$ 需先环绕）。

回到零等待的实时通话前端，波束控制器需要的是 $u>t$ 方向的前向预测。全链路拓扑详见[第 10 章 §10.1](10_engineering-practice.md#sec-10-1) 的**图 22**，这里聚焦追踪模块的数据面与控制面边界：

- **数据面取点（图 22(b) 的 `X0` 或 `X_wpe`）**。定位和追踪使用波束形成之前的多通道复谱。`X0` 位于逐麦线性 AEC 之后，`X_wpe` 位于 MIMO-WPE 之后。下文分别用双麦合成实验和 LOCATA 十五麦录音比较两个取点。单通道后滤波或窄波束输出会损失部分跨麦观测线索。
- **方向输出与控制面（`D` 与 `C_ctrl`）**：追踪器经接口 **`D`** 向解析波束输出平滑或外推方向、协方差与状态时刻，不直接介入导引源分离（GSS）的掩码迭代；控制面 **`C_ctrl`** 则把 VAD、远端播放活动与双讲检测（DTD）同步馈入追踪器。

在实际智能音箱、会议终端与带屏设备中，这一控制接口还有两项关键门控机制：

- **扬声器回声与自发声方位门控**：远端大音量播报时，即使线性 AEC 已消除直达回声，功放非线性谐波、腔体振动与强早期反射仍常在**固定扬声器方位** $\theta_{\mathrm{spk}}$ 留下高置信伪峰。不加屏蔽时既有轨迹会被劫持；即便靠式(9-11) NIS 门控挡住，连续被拒的回声峰流入新生池后仍会孵化出“幽灵轨迹”。工程上联合远端标志 $I_{\mathrm{far}}\in\{0,1\}$、双讲标志 $I_{\mathrm{dt}}\in\{0,1\}$ 与排斥半宽 $\tau_{\mathrm{spk}}$，令 $\delta(z)=|\operatorname{wrap}_{180}(z-\theta_{\mathrm{spk}})|$，在**进入关联与新生之前**过滤观测集：

    $$\begin{aligned}
    \widetilde{Z}_t
    &=\begin{cases}
    \{z\in Z_t:\ \delta(z)>\tau_{\mathrm{spk}}\},&
    I_{\mathrm{far}}=1,\ I_{\mathrm{dt}}=0,\\
    Z_t,&\text{其他情形}.
    \end{cases}
    \end{aligned}\tag{9-41}$$

    纯远端播放期清空喇叭扇区假峰；一旦 DTD 判出近端双讲（$I_{\mathrm{dt}}=1$），立即解除屏蔽，避免误伤站在设备正前方的真实说话人。

    **实战洞察（为什么要设“回声禁区”而不止靠 NIS 门控）**：设想智能音箱正播报导航，真实近端用户在 $+20^\circ$ 暂停说话，本机扬声器位于 $-45^\circ$（排斥半宽 $10^\circ$）并每帧冒出 $-45^\circ$ 残余回声伪峰。

    实算表明：① 不加门控时，既有轨短短 $2$ 步就被拽偏逾 $56^\circ$ 至 $-36.4^\circ$，波束彻底被音箱吸走；② 只启单轨 NIS 门控（$\epsilon_\nu\le 9$）虽凭 $\epsilon_\nu=422.5\gg 9$ 护住旧轨，但被拒收的 $-45^\circ$ 峰会流入新生池，连撞 $3$ 帧后仍孵化出锁定音箱的“幽灵假轨”；③ 唯有在关联与新生前执行式(9-41)的禁区扇区屏蔽，纯远端清空音箱扇区、双讲立刻放行，才能同时堵住两处缺口（详见练习 [E09-21](#e09-21)）。

- **视听多模态融合：外参视差、活跃说话人检测（ASD）与延迟回溯**：带摄像头的会议终端引入视觉线索辅助追踪时（早期框架见 Vermaak 等 2001, *Proc. IEEE ICCV*），需协同解开三处失配：

    1. **相机—阵列外参标定与近场视差**：设相机与阵列间旋转矩阵 $\mathbf{R}_{\mathrm{cm}}\in\mathrm{SO}(3)$、平移基线 $\vec{t}_{\mathrm{cm}}=\vec{p}_{\mathrm{mic}}-\vec{p}_{\mathrm{cam}}$。阵列系距离 $r$、方向 $\vec{u}_{\mathrm{A}}$ 的声源在相机系下为 $\vec{p}_{\mathrm{C}}=\mathbf{R}_{\mathrm{cm}}(r\vec{u}_{\mathrm{A}}+\vec{t}_{\mathrm{cm}})$。近场视差角上界约为 $\|\vec{t}_{\mathrm{cm}}\|/r\ \mathrm{rad}$——例如 $15\ \mathrm{cm}$ 基线在 $1\ \mathrm{m}$ 处视差达 $\arctan(0.15)\approx 8.53^\circ$，已超常规 DOA 门限，部署前需标定外参并在近场补偿视差。
    2. **唇动活跃说话人检测（ASD）与视场盲区接管**：普通人脸框只说明“有人在画面内”，容易把波束拉向沉默倾听者；工程上结合唇动与语音包络相关性输出活跃概率 $p_{\mathrm{lip}}$ 与 DOA 联合加权。当说话人走出镜头水平视场角（FOV）时，视场外视觉检出率 $p_{D,v}(\theta)=0$，代入式(9-33)得 $r^+=r$（“看不见”不等于“人不在”），由声学 DOA 无缝接管。
    3. **乱序迟到观测（OOSM）与异构延迟回溯**：音频定位每 10～20 ms 出一帧，视频曝光与检测常滞后 $\Delta t_{\mathrm{lag}}\in[30,150]\ \mathrm{ms}$。若有短窗缓存，按采样时间戳重排回放等价于联合高斯条件更新。记当前先验均值 $m_t^{\mathrm{prior}}$、方差 $P_t^{\mathrm{prior}}$，联合观测 $\vec{Z}$ 期望 $\bar{\vec{Z}}$、协方差 $\mathbf{S}_Z$ 及互协方差 $\mathbf{C}$：

        $$\begin{aligned}
        \mathbf{K}_Z&=\mathbf{C}\mathbf{S}_Z^{-1},\qquad
        m_{t\mid Z}=m_t^{\mathrm{prior}}+\mathbf{K}_Z\bigl(\vec{Z}-\bar{\vec{Z}}\bigr),\\
        P_{t\mid Z}&=P_t^{\mathrm{prior}}-\mathbf{C}\mathbf{S}_Z^{-1}\mathbf{C}^\top.
        \end{aligned}\tag{9-42}$$

        零均值先验下（如练习 [E09-15](#e09-15)）简化为 $m_{t\mid Z}=\mathbf{K}_Z\vec{Z}$。在局部常速度且短窗过程噪声可忽略时，更轻量的做法是构造一步回溯观测矩阵 $\mathbf{H}_{\mathrm{retro}}$，把当前状态 $\hat{\vec{s}}_t^a$ 无偏映射回曝光时刻 $t_1=t-\Delta t_{\mathrm{lag}}$ 计算新息：

        $$\begin{aligned}
        \mathbf{H}_{\mathrm{retro}}
        &=\mathbf{H}\mathbf{F}(-\Delta t_{\mathrm{lag}})
        =\begin{bmatrix}1&-\Delta t_{\mathrm{lag}}\end{bmatrix},\\
        \nu_{\mathrm{retro}}
        &=\operatorname{wrap}_{180}\!\bigl(z_v(t_1)
        -\mathbf{H}_{\mathrm{retro}}\hat{\vec{s}}_t^a\bigr).
        \end{aligned}\tag{9-43}$$

        式(9-43)的几何直觉非常直接：若说话人在短窗内匀速运动，当前时刻 $t$ 的角度是 $\theta_t$、角速度是 $\dot{\theta}_t$，那么倒推 $\Delta t_{\mathrm{lag}}$ 秒前摄像头曝光瞬间的角度正是 $\theta_{t_1}=\theta_t-\Delta t_{\mathrm{lag}}\dot{\theta}_t=[1,\ -\Delta t_{\mathrm{lag}}][\theta_t,\dot{\theta}_t]^\top$，这样就能把迟到人脸角直接写成当前状态 $\hat{\vec{s}}_t^a$ 的线性观测而无需重跑历史滤波。来不及回放或回溯时宁可按超时丢弃旧框，也不应篡改时间戳硬套 $\mathbf{H}=[1,\ 0]$ 更新当前帧（定量对照见练习 [E09-15](#e09-15) 与 [E09-22](#e09-22)）。

#### 状态时间、活动与生命周期

为了在异步线程或消息总线上可靠衔接追踪器与波束形成器，发布结构体至少应显式区分下表字段：

| 追踪输出字段 | 含义与单位 | 消费方必须检查 |
|---|---|---|
| 坐标系标识（代码中可叫 `frame_id`） | 阵列坐标、设备坐标或世界坐标；角度零点与正方向 | 与导向矢量使用同一坐标约定；此处的 `frame_id` 不是音频帧序号 |
| 音频帧序号 | 这次定位所用音频块在录音中的次序 | 便于回查输入；不能代替下面的采样时间戳 |
| `measurement_time` | 定位观测代表的采样时刻，例如窗中心 | 与整窗收齐时刻和消息到达时刻分别记录 |
| `available_time` | 整个分析窗收齐、可开始定位计算的最早时刻 | 窗中心标时的系统需计入后半窗等待 |
| `state_time` | 当前发布的状态与协方差所属时刻 | 已预测或平滑后可能不同于观测时刻；外推从此时刻开始 |
| `publish_time` | 追踪结果发布时刻 | 用于测量计算与调度延迟 |
| `apply_time` | 新波束权重首次用于输出的音频块时刻 | 与 `state_time` 换到同一时钟；设备转动时还要使用对应时刻的姿态 |
| 状态与协方差 | 角度/角速度或位置/速度，以及同维协方差 | 单位、维度、圆周角新息与置信区间 |
| 发声活动概率 | 当前是否发声的证据 | 校准、检测时窗与静默保持策略 |
| 目标存在概率 | 该轨迹代表的目标是否仍存在 | 出生、存活、漏检模型；不能由 VAD 直接替代 |
| `track_id` 与生命周期 | 出生、确认、维持、删除和重用规则 | ID 不能等同于永久说话人身份 |
| `last_update` / 有效期 | 最近一次真实观测更新与允许外推时长 | 超时后保持、降置信度或回搜索模式 |

若说话人的角速度为 $30^\circ/\mathrm{s}$，当前方向比波束生效早 $80\ \mathrm{ms}$，直接沿用会滞后 $2.4^\circ$。整窗收齐时刻可以解释数据何时就绪，外推时长则用 $t_{\mathrm{apply}}-t_{\mathrm{state}}$。若上游已把状态外推到生效时刻并同步更新 `state_time`，剩余时长为零。外推状态时应一并传播协方差，见 [E09-08](#e09-08)。

用远场平面波模型算一下时间戳错 $40\ \mathrm{ms}$ 的代价。第 5 章中的八麦均匀线阵在 $3\ \mathrm{kHz}$ 处取 $d=\lambda/2$。给定目标在 $t_{\mathrm{state}}$ 的方向为 $30^\circ$、角速度为 $250^\circ/\mathrm{s}$。消息在 $40\ \mathrm{ms}$ 后发布，波束在 $t_{\mathrm{state}}+80\ \mathrm{ms}$ 生效。

生效时真方位已走到 $\theta=30^\circ+250\times 0.080=50^\circ$；若消费方错把 $t_{\mathrm{pub}}$ 当作 `state_time` 而只外推了 $40\ \mathrm{ms}$，波束仅指到 $\theta_b=40^\circ$。代入八麦延迟求和归一化阵列因子：

$$\begin{aligned}
B(\theta,\theta_b)
&=\frac{1}{8}\left|\sum_{m=0}^{7}
e^{\mathrm{j}\pi m(\sin\theta-\sin\theta_b)}\right|.
\end{aligned}$$

对 $\theta=50^\circ$ 与 $\theta_b\in\{30^\circ,\ 40^\circ,\ 50^\circ\}$，按 $20\log_{10}(\cdot)$ 换算的 $3\ \mathrm{kHz}$ 目标增益依次为 **$-24.20\ \mathrm{dB}$**（不外推，跌入旁瓣零陷附近）、**$-3.75\ \mathrm{dB}$**（错从发布时刻起算，已跌出 $-3\ \mathrm{dB}$ 半功率主瓣）与 **$0\ \mathrm{dB}$**（按 `state_time` 准确外推）。

更一般地，有效孔径 $Md$、指向 $\theta_0$ 的均匀线阵半功率波束宽度（弧度）约为 $\theta_{\mathrm{HPBW}}\approx 0.886\,\lambda/(Md\cos\theta_0)$。为防控制总滞后 $\Delta t_{\mathrm{ctrl}}$ 把移动声源拖出半功率主瓣，需满足滞后容限准则：

$$\begin{aligned}
\omega_{\max}\Delta t_{\mathrm{ctrl}}
&\ll\frac{\theta_{\mathrm{HPBW}}}{2}
\approx 0.443\frac{\lambda}{Md\cos\theta_0}.
\end{aligned}$$

代入上例（$Md=4\lambda,\theta_0=50^\circ$）得线性近似半波束宽约 $9.9^\circ$；因 $\sin\theta$ 映射造成法向/端射不对称，精确 $-3\ \mathrm{dB}$ 半宽朝法向仅 $9.11^\circ$、朝端射为 $11.35^\circ$（滞后指向 $40^\circ$ 的上侧 $-3\ \mathrm{dB}$ 边缘位于 $48.96^\circ$），恰好解释了 $10^\circ$ 滞后为何已将目标压低至 $-3.75\ \mathrm{dB}$。孔径越大、频率越高，时间戳错位导致的衰减越陡。

#### 从活动观测到轨迹出生、确认与删除

单帧冒出的定位峰可能是人声，也可能是关门声或桌面反射。实用追踪器通过**轨迹生命周期状态机**过滤瞬态杂波：未关联新峰先建为**候选轨迹**，在连续帧或滑窗内攒够规定次数的有效命中后才晋升为**已确认轨迹**；遇短暂停顿时靠预测维持输出，一旦**观测龄期**（当前判定时刻距最近一次真实有效观测时刻之差）超出保持上限，便将该轨迹**退役删除**，此后同一方位重新开口时分配全新 `track_id`。

调试状态机时，最容易混淆“剩余外推步长”与“观测龄期”。下表以 $16\ \mathrm{kHz}$、$512$ 点窗（半窗约 $16\ \mathrm{ms}$）、最近有效观测在 $1.000\ \mathrm{s}$ 为例，一次排清五个时间刻度：

| 时间刻度名称 | 示例读数 | 物理意义与计算关系 |
|---|---|---|
| 最近有效观测时刻 $t_{\mathrm{last}}$ | $1.000\ \mathrm{s}$ | 最近一次通过门控的定位窗中心时刻；后续缺测帧不应刷新此值 |
| 该帧整窗收齐时刻 $t_{\mathrm{avail}}$ | $1.016\ \mathrm{s}$ | 采齐后半窗音频样本的最早因果可用时刻（晚于窗中心半个窗长） |
| 当前预测状态时刻 $t_{\mathrm{state}}$ | $1.100\ \mathrm{s}$ | 追踪器已用运动模型外推到的目标状态历元 |
| 消息发布时刻 $t_{\mathrm{pub}}$ | $1.105\ \mathrm{s}$ | 完成滤波/预测运算并写入总线的系统时钟读数 |
| 波束生效时刻 $t_{\mathrm{apply}}$ | $1.115\ \mathrm{s}$ | 新权重实际乘到音频流上的时刻：剩余外推仅 $t_{\mathrm{apply}}-t_{\mathrm{state}}=15\ \mathrm{ms}$，但**观测滞后时长（观测龄期）**已达 $t_{\mathrm{apply}}-t_{\mathrm{last}}=115\ \mathrm{ms}$ |

看最后一行就能立判：尽管每 $10\ \mathrm{ms}$ 持续外推让剩余步长只有 $15\ \mathrm{ms}$，支撑轨迹的实测声音证据其实已滞后 $115\ \mathrm{ms}$；若规范限定盲推上限为 $100\ \mathrm{ms}$，此时就须触发降级或退役（采集与播放双时钟对齐见[第 10 章练习 E10-17](10_engineering-practice.md#e10-17)）。这套生命周期状态机与精确半采样整数时钟在解码双麦合成 PCM 后得到的 197 帧处理结果（图 72），将在 §9.5 构造完该段音频后紧接着图 39 展开复盘。

此外，概率更新与状态机还须区分三种“本帧没有关联观测”的物理成因：**音频块丢包未送达**、**音频块正常处理但未检出峰值**、以及**检出峰值但被门控拒绝**。第一种未发生观测机会，只做时间预测而不乘似然；第二种拥有检测机会却得空集，须按 $(1-p_D)$ 更新存在概率或模式权重——例如两模式先验同为 $0.5$、检出率 $0.9$ 与 $0.1$，实测确认无峰后后验立刻变为 $[0.1,\ 0.9]$，而丢包（无模式转移）则保持 $[0.5,\ 0.5]$ 不变（详见练习 [E09-13](#e09-13) 与 [E09-18](#e09-18)）。

图 22(b) 提供两个定位取点。先看图 157 梳理清真实会议条的快慢双时钟闭环与状态机护栏，再用一组**真实人声移动追踪听诊室（G08）**直观听清“固定指向漏音”与“卡尔曼追踪锁定”的真实听感差异，随后通过双麦稀疏反射合成实验与十五麦 LOCATA 实录比较 `X0` 与 `X_wpe` 两个定位取点。

![图157：定位—追踪—波束双时钟闭环架构、轨迹四态状态机与角速度限速防跳变](../figures/fig157_doa_track_beam_dual_clock.png)

读图 157 可以迅速把握两条工程护栏：

- **左图 (a)** 展示了快慢双时钟如何咬合：上方 $100\ \mathrm{Hz}$（$10\ \mathrm{ms}$）快路径逐帧输出增强语音，下方 $10\ \mathrm{Hz}$（$100\ \mathrm{ms}$）慢路径分块累积后完成 DOA 粗定位、门控滤波与状态机维护，再经角速度限幅与快帧插值器把平滑指向 $\hat{\theta}(t)$ 回送给波束权重切换。
- **右图 (b)** 把上方四态状态机（`候选 → 确认锁定 ↔ 滑行保持 → 终止`）与下方时间曲线对照：面对 $2.2$～$3.0\ \mathrm{s}$ 的瞬态反射干扰脉冲，无限速波束瞬间跳偏近 $50^\circ$，叠加门控与限速保护（$\omega_{\max}$）后的绿色实线则稳稳压在真实声源虚线上。

**真实人声听诊室（G08 移动说话人追踪对照）**：以下三段 $16\ \mathrm{kHz}$、$4.0\ \mathrm{s}$、共用导出增益的真实人声听诊样本（源自 LibriSpeech `test-clean` 真实男声与 OpenSLR 28 真实房间/稳态环境噪声）模拟说话人在 $4\ \mathrm{s}$ 内从左前方 $-48^\circ$ 匀速走到右前方 $+48^\circ$。试听前请先调低耳机音量，对比首尾偏轴段（$0$～$1.1\ \mathrm{s}$ 与 $2.9$～$4.0\ \mathrm{s}$）的人声响度与高频清晰度（也可同步打开[多目标声源追踪实验室](../assets/readme/lab/tracking-lab.html)调节门控与运动参数）：

| 试听样本（G08 共用导出增益） | 实测信噪比 SNR | 偏轴目标电平 / 追踪误差 | 听感要点 |
|---|---:|---|---|
| 1. [单麦移动人声 + 环境噪声](../assets/real_audio_clinic/audio/g08_single_mic_moving.wav) | `2.00 dB` | 单麦基准 | 人声从 $-48^\circ$ 匀速移至 $+48^\circ$，背景噪声始终明显 |
| 2. [固定指向 $0^\circ$ 波束](../assets/real_audio_clinic/audio/g08_fixed_beam_0deg.wav) | `10.97 dB` | 偏轴目标 `−1.01 dB` | 仅中段 $1.5$～$2.5\ \mathrm{s}$ 过正前方时清晰，首尾偏离主瓣区明显漏音发闷 |
| 3. [GCC-PHAT + Kalman 追踪锁定波束](../assets/real_audio_clinic/audio/g08_tracked_kalman_beam.wav) | **`11.42 dB`** | 偏轴 `−0.14 dB` · `RMSE = 6.09°` | 卡尔曼追踪器实时牵引波束指向，4 秒全程人声明亮平稳 |

听完真实人声移动锁定的直观收益，再回到系统取点问题：在下面的双麦稀疏反射合成实验中，线性 AEC 后加 WPE 改善了波形分数，但方向和追踪误差有所上升；而在十五麦 LOCATA 实录中，同样在 AEC 后加 WPE，方向和追踪误差均降至原先一半以下。这两例说明项目评测须同时衡量波形与角度，再为目标设备选择取点。

<a id="same-recording-front-end"></a>

#### 用一段双麦信号比较增强和定位

先看双麦稀疏反射合成实验（[实验源码](../codes/chapters/ch00/cross_chapter/front_end_recording.py)）：在仓库根目录运行下述命令，以 $8\ \mathrm{kHz}$ 生成 $6\ \mathrm{s}$ 双麦 16 位 PCM 并解码交给各模块：

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.front_end_recording
```

两路近端声源采用不同包络的人工宽带信号，右侧声源从 $18^\circ$ 匀速移到 $42^\circ$，左侧干扰源固定在 $-32^\circ$；两麦同时收到播放参考形成的回声及延后约 $32,56,80\ \mathrm{ms}$ 的三条稀疏反射。前 $1\ \mathrm{s}$ 近端静音期逐麦用 $32$ 抽头 NLMS 学得回声路径后冻结权重；减完回声的双通道做 $256$ 点 STFT（帧移 $64$ 点），再分别测试直接从 **`X0`（AEC 后）** 定位与经双通道 WPE 后从 **`X_wpe`** 定位两条支路。

定位每 $16$ 帧在右侧 $0^\circ$～$60^\circ$ 合成一次 SRP-PHAT 观测，由卡尔曼滤波跟踪后驱动延迟求和波束；另一路则把 `X_wpe` 与合成活动时段送入第 8 章的引导分离。

| 第 1 麦或分离输出 | 右侧声源 SI-SDR（dB） | 左侧声源 SI-SDR（dB） |
|---|---:|---:|
| 第 1 麦原始混合 | −7.73 | −6.51 |
| 第 1 麦，AEC 后 | −3.31 | −1.91 |
| 第 1 麦，AEC 和 WPE 后 | −2.35 | −0.82 |
| AEC、WPE 后按活动时段引导分离 | 0.54 | 4.13 |

在 $[2,5.5)\ \mathrm{s}$ 评分窗内，AEC 把已知回声能量压低了 $38.49\ \mathrm{dB}$；使用追踪角的延迟求和在加 WPE 后，把右侧目标波形的 SI-SDR 从 $-1.83\ \mathrm{dB}$ 提高到 $-0.72\ \mathrm{dB}$。然而在 $38$ 个观测中心上核对右侧方向 RMSE 却出现有趣背离：从 `X0`（仅 AEC）直接定位为 $15.94^\circ$（KF 追踪后 $16.17^\circ$），经过双麦短抽头 WPE 后的 `X_wpe` 反而略增至 $17.86^\circ$（追踪后 $18.06^\circ$）。

这说明在阵元少、反射稀疏的场景下，WPE 虽然提升了增强支路的波形清晰度，却可能轻微改变跨麦相位关系，使波形指标与角度指标朝相反方向移动——这也正是图 22(b) 为定位保留 **`X0` 前置抽头**的工程动因。若已按[第 8 章说明](08_speech-separation.md#sec-8-7)备好 `ssspy` 并附加 `--blind` 运行 $20$ 轮盲 AuxIVA，两路最优配对平均 SI-SDR 从仅 AEC 时的 $-1.64\ \mathrm{dB}$ 升至加 WPE 后的 $2.90\ \mathrm{dB}$，但两次输出槽位互换，仍需外部身份关联。

<a id="locata-dicit-front-end"></a>

#### 两只扬声器同场实录里的回声、去混响与追踪

再用真实房间录音比较这两种取点：沿用第 5 章的 **LOCATA 开发集任务 2 第 1 条 DICIT 实录**——15 麦阵列在真实房间录制两只播放 VCTK 语音的固定扬声器（ODC Attribution 1.0；[LOCATA 数据](https://zenodo.org/records/3630471) · [说明文档](https://www.locata.lms.tf.fau.de/files/2020/01/Documentation_LOCATA_final_release_V1.pdf) · [第 5 章对照](05_beamforming.md#locata-estimated-steering)）。

这里把 3 号扬声器当作待保留的近端目标 A（光学动捕真方位 $33.64^\circ$，仅用于评分），把 4 号扬声器当作待消除的远端播放 B（$17.70^\circ$），直接以 B 的数字原轨作为回声参考（注意它位于扬声器之前，与硬件电环回取点不同）。将录音与原轨降采样至 $16\ \mathrm{kHz}$ 后，按单讲与双讲时段划分出五个清晰阶段：

| 时段（秒） | 麦克风收到什么 | 怎么用 |
|---|---|---|
| $[2.65,2.85)$ | A 单讲 | 对齐 A（延迟 $938$ 点）、SRP-PHAT 初始定向 $34^\circ$，并在盲分离中识别 A |
| $[2.91,3.10)$ | A 单讲 | 独立检验近端 A 的保留保真度 |
| $[3.48,3.94)$ | B 单讲 | 对齐 B（延迟 $936$ 点）并拟合 $15$ 路 $1024$ 抽头回声滤波器 |
| $[4.08,4.68)$ | B 单讲 | 留出测量回声消除深度 ERLE |
| $[4.90,5.70)$ | A、B 双讲 | 对比四条前端路线的波形 SI-SDR 与方向追踪 RMSE |

先确认线性 AEC 基线站稳脚跟：在 B 留出窗上，第 7 麦 ERLE 达 $7.69\ \mathrm{dB}$，$15$ 麦中位数 $5.46\ \mathrm{dB}$（范围 $2.28$～$7.71\ \mathrm{dB}$）；在 A 留出窗上，第 7 麦在对齐 A 原轨上的投影幅度变化 $-0.04\ \mathrm{dB}$。这个读数只衡量沿 A 原轨的分量，无法反映与原轨正交的失真。双讲段混合总能量比原始低 $1.15\ \mathrm{dB}$（双讲时无法从总能量直接拆出 A、B 各自衰减）。

接着在双讲窗内对比“原始 / 只做 AEC / 只做 WPE / AEC 后做 WPE”四条路线。WPE 使用全部 $15$ 麦（$512$ 点 STFT、帧移 $128$ 点、延迟 $3$ 帧、$5$ 抽头、$2$ 轮迭代）；盲 AuxIVA 读第 7 与第 5 麦运行 $20$ 轮，按 A 单讲前窗能量指认 A 槽并构造时频功率比例掩码（定位只取 A 占比 $\ge 50\%$ 的时频点，波束则乘连续比例）。

| 输入 | 第 7 麦 | 固定初始角求和 | 按追踪角求和 | 加分离掩码再追踪、求和 |
|---|---:|---:|---:|---:|
| 原始 | −2.68 | 0.05 | −0.98 | −1.18 |
| 只做 AEC | −0.37 | 1.20 | 1.03 | −5.16 |
| 只做 WPE | 0.05 | 2.15 | 1.32 | −5.03 |
| AEC 后做 WPE | 4.40 | 4.21 | 4.39 | 4.02 |

| 输入 | 扇区峰角度误差 | 卡尔曼追踪误差 | 加分离掩码后追踪误差 |
|---|---:|---:|---:|
| 原始 | 16.98° | 15.32° | 16.17° |
| 只做 AEC | 8.54° | 5.25° | 2.10° |
| 只做 WPE | 15.77° | 13.27° | 4.61° |
| AEC 后做 WPE | 3.85° | 2.13° | 2.02° |

把两张表合在一起读，与上一节的双麦稀疏反射案例形成了鲜明对照：

1. **这段 LOCATA 录音的定位结果**：搜索扇区以初始估计的 $+34^\circ$ 为中心，向两侧各取 $22^\circ$，即 $[12^\circ,56^\circ]$。在原始录音中，扇区峰经常偏向 $17.7^\circ$ 处的远端 B（误差 $16.98^\circ$），卡尔曼滤波只能平滑错误方向（$15.32^\circ$）。单做 AEC 把方向误差腰斩至 $8.54^\circ$（追踪 $5.25^\circ$）；而在此基础上叠加 15 麦 WPE（即走图 22(b) 的 **`X_wpe`** 抽头），扇区峰误差再砍一半至 **$3.85^\circ$**，卡尔曼追踪误差降至 **$2.13^\circ$**，同时按追踪角求和的 SI-SDR 跃升至 **$+4.39\ \mathrm{dB}$**。
2. **波形保真与掩码辅助的权衡**：在“只做 WPE”路线上，单讲前窗选中的第 1 路盲分离输出在双讲时发生置换漂移（对 A 仅 $-9.54\ \mathrm{dB}$，第 2 路反有 $-1.23\ \mathrm{dB}$），导致加掩码后虽把追踪误差从 $13.27^\circ$ 压到 $4.61^\circ$，波形 SI-SDR 却跌至 $-5.03\ \mathrm{dB}$。即便在“AEC 后做 WPE”最佳路线上，加掩码使追踪误差微降至 $2.02^\circ$，波形也从 $4.39\ \mathrm{dB}$ 小幅回落到 $4.02\ \mathrm{dB}$——可见盲分离掩码适合辅助空间定位，但若重视近端波形保真，波束主路宜保留未乘掩码的线性输出。

补充实验口径：原始与仅 WPE 下双路盲分离最优配对平均 SI-SDR 依次为 $-9.51\ \mathrm{dB}$ 与 $-3.95\ \mathrm{dB}$；上表角度误差按双讲窗 $12$ 次 $8$ 帧 SRP-PHAT 观测统计，首组状态中心 $4.948\ \mathrm{s}$、收齐时刻 $4.992\ \mathrm{s}$，与首个消费该角的 STFT 帧中心对齐；WPE 与 AuxIVA 为整段离线估计。

需要复现时，下载 LOCATA `dev.zip`、按[第 8 章](08_speech-separation.md#sec-8-7)准备 `ssspy` 并确保 `ffmpeg` 可用，运行下述命令即可（[实验源码](../codes/chapters/ch00/cross_chapter/locata_dicit_front_end.py) · [数值报告](../codes/chapters/ch09/reports/locata_dicit_front_end.json)）。附加 `--wav-dir /tmp/locata-front-end-wav` 可导出六份共增益试听 WAV，试听前请调低音量：

```bash
unzip dev.zip 'dev/task2/recording1/dicit/*' \
  'dev/task2/recording1/benchmark2/position_source_loudspeaker*.txt' \
  -d /tmp/locata-front-end
.venv/bin/python -m codes.chapters.ch00.cross_chapter.locata_dicit_front_end \
  /tmp/locata-front-end
```

<a name="sec-9-5"></a>

### 9.5 自由场移动声源的双麦音频与传播真值

> **适用范围与复现提示**：本节的两组自由场双麦音频由确定性数学传播模型合成，用于手算核对迟滞发射时间、GCC-PHAT 定位、卡尔曼缺测外推与单槽生命周期时钟边界，不包含房间混响或自然说话人机动；真实房间的多麦评测可参考 §9.4 的 LOCATA 实录。完整脚本清单、随机种子与数据契约统一收录在[练习与音频手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。

#### 发射时刻与接收时刻

试听前请先调低音量。早期用于听感示意的声像移动样本仅调节左右声道幅度（panning），不包含麦克风阵列的物理传播时延差：

- [声像移动试听](../codes/chapters/ch09/audio/tracking_pan.wav)

为了亲手复算包含迟滞传播时间与多普勒相位变化的双麦物理信号，本节提供一组独立生成的自由场合成样本（参数、共用导出增益与逐帧真值见[自由场样本清单](../codes/chapters/ch09/moving_audio/MANIFEST.json)）：

- [原始两音调源](../codes/chapters/ch09/moving_audio/source.wav)
- [固定在起点的双麦输出](../codes/chapters/ch09/moving_audio/static_array.wav)
- [沿直线运动的双麦输出](../codes/chapters/ch09/moving_audio/moving_array.wav)

实验几何与采样设置如下：采样率 $f_s=16\ \mathrm{kHz}$，总时长 $2\ \mathrm{s}$；两只全向麦克风沿 $x$ 轴对称置于 $\vec{m}_0=(-0.05,0)\ \mathrm{m}$ 与 $\vec{m}_1=(0.05,0)\ \mathrm{m}$（间距 $0.1\ \mathrm{m}$）。声源从 $\vec{p}_0=(-0.8,1.5)\ \mathrm{m}$ 出发，以常速度 $\vec{v}=(0.8,0)\ \mathrm{m/s}$ 平行阵列向右匀速移动，声速 $c=343\ \mathrm{m/s}$。

运动声源建模的关键在于区分**声波发射时刻 $u$** 与**麦克风 $m$ 的接收采样时刻 $t$**。在低马赫数球面波 $1/r$ 扩散模型下，对每个接收采样时刻 $t$ 须反解对应的迟滞发射时刻 $u$：

$$\begin{aligned}
r_m(u)&=\|\vec{p}_0+\vec{v}u-\vec{m}_m\|,\\
t&=u+r_m(u)/c,\\
x_m(t)&=\frac{1\ \mathrm{m}}{r_m(u)}s(u).
\end{aligned}\tag{9-44}$$

**迟滞发射时刻 $u$ 的闭式二次方程求解。** 给定接收时刻 $t$，记 $u=0$ 时刻从麦克风 $m$ 指向声源起点的位移向量为 $\vec{d}_m=\vec{p}_0-\vec{m}_m$，则 $\vec{p}_0+\vec{v}u-\vec{m}_m=\vec{d}_m+\vec{v}u$。由因果性知声波发射早于接收（$u\le t$），把传播方程改写为 $c(t-u)=\|\vec{d}_m+\vec{v}u\|\ge 0$ 后两边平方展开：

$$\begin{aligned}
c^2(t^2-2tu+u^2)&=\|\vec{d}_m\|^2+2(\vec{d}_m^\top\vec{v})u+\|\vec{v}\|^2u^2,\\
(c^2-\|\vec{v}\|^2)u^2&-2\bigl(c^2t+\vec{d}_m^\top\vec{v}\bigr)u\\
&\quad +\bigl(c^2t^2-\|\vec{d}_m\|^2\bigr)=0.
\end{aligned}$$

令 $A=c^2-\|\vec{v}\|^2$、$B=c^2t+\vec{d}_m^\top\vec{v}$、$C=c^2t^2-\|\vec{d}_m\|^2$。在亚音速条件 $\|\vec{v}\|<c$ 下，二次项系数 $A>0$（抛物线开口向上），且把 $u=t$ 代入左端多项式 $Q(u)=Au^2-2Bu+C$ 得 $Q(t)=-\|\vec{d}_m+\vec{v}t\|^2\le 0$。

这说明接收时刻 $t$ 恒夹在两个实根之间（$u_-\le t\le u_+$）：较大根 $u_+>t$ 对应平方引入的非因果“超前解”$c(t-u)=-r_m(u)$，**物理因果性（$u\le t$）唯一选中较小根**：

$$\begin{aligned}
u&=\frac{B-\sqrt{B^2-AC}}{A}.
\end{aligned}$$

代入静止极限 $\vec{v}=\vec{0}$ 做一秒自检：此时 $A=c^2$、$B=c^2t$、$\sqrt{B^2-AC}=c\|\vec{d}_m\|$，较小根给出 $u=t-\|\vec{d}_m\|/c$，恰好等于接收时刻减去固定传播延迟。

源波形 $s(u)$ 由 $220\ \mathrm{Hz}$ 与 $320\ \mathrm{Hz}$ 两正弦音调叠加并在起始 $20\ \mathrm{ms}$ 加淡入包络，三份 WAV 共用固定导出增益。对 $t=u+r_m(u)/c$ 关于 $u$ 求导，令 $\vec{n}_m(u)$ 为由麦 $m$ 指向 $\vec{p}(u)$ 的单位向量，得瞬时时间伸缩关系：

$$\begin{aligned}
\vec{n}_m(u)&=\frac{\vec{p}_0+\vec{v}u-\vec{m}_m}{r_m(u)},\\
r'_m(u)&=\vec{n}_m(u)^\top\vec{v},\\
\frac{\mathrm{d}t}{\mathrm{d}u}&=1+r'_m(u)/c,\\
\frac{\mathrm{d}u}{\mathrm{d}t}&=\frac{1}{1+r'_m(u)/c}.
\end{aligned}\tag{9-45}$$

亚音速条件下 $|r'_m(u)|\le\|\vec{v}\|<c$ 保证 $\mathrm{d}t/\mathrm{d}u>0$，存在唯一反函数 $u(t)$。对单频发射分量 $s(u)=\cos(2\pi f_0 u)$，接收端波形为 $\cos\bigl(2\pi f_0 u(t)\bigr)$，将瞬时相位对接收时间 $t$ 求导并除以 $2\pi$，得瞬时多普勒接收频率 $f_{\mathrm{rx}}(t)=\frac{1}{2\pi}\frac{\mathrm{d}}{\mathrm{d}t}[2\pi f_0 u(t)]=f_0\,\mathrm{d}u/\mathrm{d}t=f_0/[1+r'_m(u)/c]$：前半程靠近阵列中心时 $r'_m(u)<0$，音高略升；后半程远离时 $r'_m(u)>0$，音高略降（本例马赫数约 $0.00233$；高速单极子的对流幅度因子见 [Kayser 与 Dragna 2026](https://acoustique.ec-lyon.fr/publi/kayser_applacoust26.pdf)）。

清单每 $160$ 样点（$10\ \mathrm{ms}$）记录一次声源真值（生成实现见[移动发声源码](../codes/chapters/ch09/examples/moving_source_audio.py)）：

- **方位角演化**：$u=0\ \mathrm{s}$ 在 $(-0.8,1.5)\ \mathrm{m}$，方位角 $\theta_0\approx -28.07^\circ$；$u=0.99\ \mathrm{s}$ 逼近正前方 $-0.31^\circ$；$u=1.99\ \mathrm{s}$ 转至 $+27.83^\circ$。
- **有符号 TDOA 翻转**：定义同一发射波前到达麦 1 与麦 0 的时差 $\tau_{1-0}(u)=[r_1(u)-r_0(u)]/343$。起点偏左离麦 0 更近，$\tau_{1-0}(0)\approx +0.1372\ \mathrm{ms}$（约 $+2.19$ 采样点，麦 1 晚收到）；末段偏右离麦 1 更近，翻转为 $\tau_{1-0}(1.99)\approx -0.1361\ \mathrm{ms}$（约 $-2.18$ 采样点），印证定位接口应保留 TDOA 符号。

注意该栏按发射时刻 $u$ 记录同一波前的传播差，而接收端处理是在固定接收窗 $t$ 上切片。若需在真实房间混响与自然人体走动录音上评测，可选用 LOCATA 任务 3（静止阵列录制单个移动说话人，见 [Evers 等 2020](https://doi.org/10.1109/TASLP.2020.2990485)）的开发集真值。

#### 从带噪双麦波形到定位与追踪

下面走通完整的“**带噪双麦 PCM 波形 $\to$ 能量门控 $\to$ GCC-PHAT 定位 $\to$ 卡尔曼滤波与缺测外推**”闭环实验（清单见[追踪波形清单](../codes/chapters/ch09/tracking_audio/MANIFEST.json)，核心实现见[双麦波形追踪模块](../codes/chapters/ch09/core/tracking_audio.py)）。试听前请先调低音量：

- [源参考：32音调与一次静默](../codes/chapters/ch09/tracking_audio/source.wav)
- [运动传播后的带噪双麦信号](../codes/chapters/ch09/tracking_audio/array_noisy.wav)

**合成信号与静默段设计。** 几何、轨迹与声速与上一小节完全一致（$16\ \mathrm{kHz}$，$2\ \mathrm{s}$）。为给 GCC-PHAT 提供丰富的宽带相位，源信号叠加 300～3400 Hz、间隔 $100\ \mathrm{Hz}$ 的 $32$ 个等幅正弦分量（每条幅度 $1/\sqrt{32}$）；使用固定随机种子 `9001` 抽取 $32$ 个均匀随机初相及两通道独立高斯白噪声（导出前标准差 $0.01$）。

源信号首尾各加 $20\ \mathrm{ms}$ 淡入淡出，并在发射时间轴中途插入模拟停顿的静音区：0.80～0.82 s 线性淡出、0.82～1.08 s 归零静默、1.08～1.10 s 线性淡入。两份 WAV 采用同一公共导出增益（约 $0.4023$）缩至全局峰值 $0.7$ 后量化为 16 位 PCM；后续定位与滤波全程从读回的 16 位 PCM 波形出发，不读取干净源或位置真值。

**逐帧能量门控与 GCC-PHAT 定位。** 取帧长 $N_w=512$、帧移 $160$（步进 $10\ \mathrm{ms}$），$32000$ 点录音共切出 $\lfloor(32000-512)/160\rfloor+1=197$ 个完整帧。

每帧先算未加窗双通道 RMS 幅度：折算回导出前尺度后，仅当 $\mathrm{RMS}>0.04$ 时判定本帧有效，否则记为缺测。有效帧乘以对称 Hann 窗后调用第 4 章 `gcc_phat(ch1, ch0)`，在物理时差界 $|\tau|\le 0.1/343\ \mathrm{s}$ 内做抛物线亚采样插值，再按远场平面波关系换算方位角：

$$\begin{aligned}
\theta^{\mathrm{obs}}
&=\arcsin\!\left(-\frac{343\,\tau_{1-0}}{0.1}\right).
\end{aligned}$$

若插值时差偶超物理界，同样记为缺测而不硬裁为 $\pm 90^\circ$。沿 $x$ 轴布置的双麦具有前后镜像对称，反正弦主值 $[-90^\circ,90^\circ]$ 将解锁定在声源所在的 $+y$ 前半平面。

**卡尔曼滤波参数与状态时间轴。** 首个有效角 $z_0$ 到达时初始化状态 $[z_0,\ 0]^\top$ 与 $\mathbf{P}_0=\operatorname{diag}(4,\ 400)$；此后每帧按 $h=0.01\ \mathrm{s}$ 执行式(9-3)～式(9-4)预测（$q=100\ \mathrm{deg}^2/\mathrm{s}^3$ 代入式(9-13)），有效帧以 $R=4\ \mathrm{deg}^2$ 更新，缺测帧保持预测（相邻帧重叠 $352$ 点会引入跨帧噪声相关性，其对协方差的影响见式(9-12)与练习 [E09-17](#e09-17)）。

在时间对齐上，零起始起点为 $n_0$ 的 $512$ 点接收窗，其几何中心位于第 $n_0+255.5$ 个样点，而整窗采齐的最早因果可用时刻位于第 $n_0+512$ 个样点：

$$\begin{aligned}
t_{\mathrm{state}}&=\frac{n_0+255.5}{16000},\\
t_{\mathrm{available}}&=\frac{n_0+512}{16000},\\
\Delta t&=t_{\mathrm{available}}-t_{\mathrm{state}}
=16.03125\ \mathrm{ms}.
\end{aligned}\tag{9-46}$$

为什么偶数窗的中心带 `.5` 而可用时刻是整数 $N_w$？用 $N_w=4$ 的极小窗一算便明：零起始的 $4$ 个样点编号为 $\{0,1,2,3\}$，其几何平均中心落在 $1$ 号与 $2$ 号正中间 $(0+1+2+3)/4=1.5=(N_w-1)/2$；而每个样点占满 $1$ 个采样周期，整窗要到第 $3$ 号样点采完（即时刻 $4/f_s$）才全员就绪，两者相差 $4-1.5=2.5$ 个样点。同理推广到 $N_w=512$（样点 $0\sim 511$），窗中心 $255.5$ 天然滞后于整窗收齐时刻 $512$ 恰好 $(512-255.5)/16000=16.03125\ \mathrm{ms}$（尚不含 FFT 与调度耗时），评分真值严格按窗中心 $t_{\mathrm{state}}$ 反解到达阵列中心的迟滞发射时刻。清单分别记录 `state_time_s`、`measurement_time_s` 与 `last_valid_measurement_time_s`：状态轴龄期为 `state_time_s - last_valid_measurement_time_s`，实时硬件则用 `available_time_s - last_valid_measurement_time_s` 核查超时。

![图39 带噪移动源的波形定位与追踪](../figures/fig39_tracking_audio.png)

下面逐图解读图 39 的 16 位 PCM 处理全过程。三幅子图横轴统一取接收窗中心 `state_time`，中部灰带为 RMS 门控判出的 $24$ 帧静默缺测区（中心跨度 0.83596875～1.06596875 s）：

- **子图 (a)（方位真值、GCC-PHAT 观测与 KF 轨迹）**：蓝点是 $173$ 个有效帧的原始 GCC-PHAT 估计，围绕真值有约 $2^\circ$～$3^\circ$ 随机抖动；红虚线（卡尔曼轨迹）平滑了高频毛刺，并在中部灰带凭借入静默前学到的正向角速度斜率顺畅衔接两端。
- **子图 (b)（状态角度方差演化）**：纵轴为角度方差 $P_{11}$（$\mathrm{deg}^2$）。首帧初始化于 $4\ \mathrm{deg}^2$ 后迅速收敛至低位；进入灰色缺测带后因失去观测约束而近似二次上扬，直观提示下游控制器“外推越久把握越小”，重新捕获观测后迅速回落。
- **子图 (c)（双麦亚采样时差对比）**：纵轴以采样点为单位对比迟滞真值时差与 GCC-PHAT 抛物线插值峰，从左端约 $+2.19$ 点平滑过零至右端约 $-2.18$ 点，直观验证了横穿阵列中心时的符号翻转。

对指定帧集 $\mathcal{I}$，基于最短圆周角差 $e_k=\operatorname{wrap}_{180}(\hat{\theta}_k-\theta_k)$ 定义均方根误差（RMSE）：

$$\begin{aligned}
\mathrm{RMSE}_{\mathcal{I}}
&=\sqrt{\frac{1}{|\mathcal{I}|}\sum_{k\in\mathcal{I}}e_k^2}.
\end{aligned}\tag{9-47}$$

全部 $197$ 帧由 $173$ 个有效帧（首帧初始化加 $172$ 次更新）与 $24$ 个静默外推帧组成。在这 $173$ 个有效帧上，卡尔曼滤波将原始 GCC-PHAT 的实际 PCM 方位 RMSE 从 $2.82^\circ$ 压低至 $1.15^\circ$；$24$ 个静默外推帧的 RMSE 为 $0.35^\circ$。该低误差源于声源匀速直线穿过正前方近似线性区，若说话人在静默期停步或折返，外推误差会显著增大；完整帧数与浮点对照复算见练习 [E09-16](#e09-16)。

#### 实测双麦波形上的单槽生命周期与时钟边界

现在把 §9.4 介绍的轨迹生命周期状态机直接运行到刚刚构造的这 $197$ 帧 16 位双麦 PCM 录音上（第 0～81 帧与第 106～196 帧有效、第 82～105 帧静默缺测），看看实时因果时钟与离线窗中心时钟会在超时退役边界上产生怎样的差别。

因果系统只能在整窗采齐时刻 $t_{\mathrm{avail}}$ 做出检测与状态机判决，而观测证据所属时刻仍是有效窗中心 $t_{\mathrm{last}}$（缺测帧不刷新 $t_{\mathrm{last}}$）。对于偶数窗长 $N_w=512$（覆盖样点 $n_0,\ldots,n_0+511$），窗口几何中心落在两采样正中间 $n_0+(N_w-1)/2=n_0+255.5$，自带 `.5` 的半采样小数。

把全部采样序号统一**乘以 $2$**，就得到每秒 $2f_s$ 个刻度的**半采样整数时钟**（tick）：如 $f_s=16\ \mathrm{kHz}$ 时每秒 $32\,000$ 刻度，$255.5\times 2=511$ 彻底消除了 `.5` 浮点尾数歧义。设当前帧起点为 $n_0$、窗长 $N_w$、最近有效帧起点为 $n_\ell$、超时上限为 $T_{\max}$（$0.20\ \mathrm{s}$ 对应 $a_{\max}=6400$），各整数时刻与观测龄期刻度 $a_k$ 为

$$\begin{aligned}
k_{\mathrm{state}}&=2n_0+N_w-1,\\
k_{\mathrm{avail}}&=2(n_0+N_w),\\
k_{\mathrm{last}}&=2n_\ell+N_w-1,\\
a_k&=k_{\mathrm{avail}}-k_{\mathrm{last}},\\
a_{\max}&=T_{\max}(2f_s).
\end{aligned}\tag{9-48}$$

退役判据精确写为整数不等式 $a_k>a_{\max}$（恰等于门限时保留），且每帧到达时**先检查既有轨迹是否超时退役，再处理本帧新观测**，防止静默恢复后的首峰把已过期的旧 `track_id` 续命。

设定连续 $3$ 帧有效确认、$T_{\max}=0.20\ \mathrm{s}$、ID 单调递增不复用，实时因果可用时钟依次在第 $0$ 帧（$0.032\ \mathrm{s}$）建立候选 `ID 1`、第 $2$ 帧（$0.052\ \mathrm{s}$）确认、第 $100$ 帧（$1.032\ \mathrm{s}$）超时退役，随后在静默结束后的第 $106$ 帧（$1.092\ \mathrm{s}$）新建候选 `ID 2` 并于第 $108$ 帧（$1.112\ \mathrm{s}$）确认（逐刻度手算对照见 [E09-19](#e09-19)）。

![图72：实际双麦PCM检测及两个时钟下的单槽候选、确认与退役](../figures/fig72_tracking_lifecycle.png)

结合图 72 的三幅子图（演示源码见[生命周期演示脚本](../codes/chapters/ch09/examples/tracking_lifecycle_demo.py)）可以把生命周期状态机看得一清二楚：

- **上子图 (a)** 展示图 39 同一段双麦 PCM 筛出的有效 GCC-PHAT 散点、灰色阴影标出的 $24$ 帧缺测区与连续卡尔曼参考轨迹；
- **中子图 (b)** 用离散阶梯线画出从首帧可用时刻 $0.032\ \mathrm{s}$ 起步的单槽状态，依次经过 `候选 ID 1` $\to$ `确认 ID 1` $\to$ `无轨迹` $\to$ `候选 ID 2` $\to$ `确认 ID 2`；这说明同一声源停顿 $0.26\ \mathrm{s}$ 后在同一运动线上复出，仅凭方位与能量门控的单槽状态机也会将其切分为两段独立局部 ID；
- **下子图 (c)** 对比实时整窗可用时钟（第 $100$ 帧、$1.032\ \mathrm{s}$ 退役）与离线窗中心状态时钟（第 $102$ 帧、$1.052\ \mathrm{s}$ 退役）的观测龄期折线及 $0.20\ \mathrm{s}$ 过期门限，直观呈现约 $16\ \mathrm{ms}$ 半窗采集延迟带来的 $2$ 帧退役时差。随附状态机默认按 `hop_samples=160` 检查完整帧表，缺测帧也须提交，以免上游跳帧把相隔很远的零星峰拼成“连续三次命中”。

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

**参考答案**：转移矩阵为 $\mathbf{F}=\begin{bmatrix}1&0.1\\0&1\end{bmatrix}$，每步角度增加 $5\times 0.1=0.5^\circ$，两步预测状态依次为 $[30.5,\ 5]^\top$ 与 $[31.0,\ 5]^\top$（若漏乘步长误把 $5^\circ/\mathrm{s}$ 当作“度/帧”，两步会错推到 $40^\circ$）。按式(9-4)递推得

$$\begin{aligned}
\mathbf{P}_1^-&=\begin{bmatrix}4.11&0.1\\0.1&1.01\end{bmatrix},\\
\mathbf{P}_2^-
&=\begin{bmatrix}4.2401&0.201\\0.201&1.02\end{bmatrix}.
\end{aligned}$$

若后续更改采样间隔，须回到连续运动噪声模型（见 [E09-04](#e09-04)）重新积分计算对应步长的 $\mathbf{Q}$。

<a id="e09-02"></a>

#### E09-02：跨越 ±180° 时朝哪边更新？

当前预测方位为 $+179^\circ$，本帧观测为 $-179^\circ$，预测角度方差与观测方差均为 $1\ \mathrm{deg}^2$，角度与角速度互协方差为 $0$。求一次观测更新后的角度与方差。

**参考答案**：直接相减得 $-358^\circ$，经式(9-8)最短角环绕后新息为 $\nu=+2^\circ$。标量角度卡尔曼增益为 $K_1=1/(1+1)=0.5$，预测角加上 $0.5\times 2^\circ$ 到达 $+180^\circ$，再按半开区间 $[-180^\circ,180^\circ)$ 规范化映射为 $-180^\circ$，后验角度方差降至 $(1-0.5)\times 1=0.5\ \mathrm{deg}^2$。注意该环绕仅适用于 $360^\circ$ 全向圆周阵列，有限搜索扇区的左右端点并不相邻。

<a id="e09-03"></a>

#### E09-03：有效粒子数与 CDF 索引

四个粒子的归一化权重为 $[0.1,\ 0.2,\ 0.6,\ 0.1]$，重采样门限取 $N/2=2$。判断阈值规则是否触发重采样；再人为执行一次系统重采样，取起点 $u_0\approx 0.159240$、梳齿步长 $0.25$，写出选出的零起始祖先索引。

**参考答案**：权重平方和为 $0.01+0.04+0.36+0.01=0.42$，按式(9-29)得有效粒子数 $N_{\mathrm{eff}}=1/0.42\approx 2.381>2$，正常门限判决不触发重采样。

累积分布和 CDF 为 $[0.1,\ 0.3,\ 0.9,\ 1.0]$，四根等距梳齿依次落在 $0.15924,0.40924,0.65924,0.90924$（起点取自 `numpy.random.default_rng(0)` 首个均匀随机数除以 $4$），落入区间对应的零起始祖先索引为 `[1, 2, 2, 3]`，重采样后四个新粒子权重重置为 $0.25$（对照 [Stone Soup 官方重采样教程](https://stonesoup.readthedocs.io/en/v1.5/auto_tutorials/sampling/ResamplingTutorial.html)）。

<a id="e09-04"></a>

#### E09-04：同样叫“白噪声”，为什么 $Q$ 不同？

状态为 $[\theta,\dot{\theta}]^\top$（$\mathrm{deg}$、$\mathrm{deg/s}$），步长 $\Delta t=0.1\ \mathrm{s}$。分别推导并数值对比：（1）功率谱密度（强度）$q=2\ \mathrm{deg}^2/\mathrm{s}^3$ 的连续时间白角加速度模型；（2）每帧内保持恒定、跨帧独立的分段常值随机角加速度模型（方差 $\sigma_a^2=4\ \mathrm{deg}^2/\mathrm{s}^4$）。

**参考答案**：在连续白角加速度模型中，距本步终点剩余时长为 $u\in[0,\Delta t]$ 的无穷小冲激对终点角度与角速度的传播向量为 $[u,\ 1]^\top$，在 $[0,\Delta t]$ 上积分外积得到式(9-13)：

$$\begin{aligned}
\mathbf{Q}_c
&=q\int_0^{\Delta t}
\begin{bmatrix}u^2&u\\u&1\end{bmatrix}\mathrm{d}u
=q\begin{bmatrix}
\Delta t^3/3&\Delta t^2/2\\
\Delta t^2/2&\Delta t
\end{bmatrix}
\approx\begin{bmatrix}0.000667&0.01\\0.01&0.2\end{bmatrix}.
\end{aligned}$$

在分段恒定加速度模型中，整步恒定加速度 $a$ 使角度改变 $\frac{1}{2}a\Delta t^2$、角速度改变 $a\Delta t$，噪声增益向量 $\vec{G}=[\Delta t^2/2,\ \Delta t]^\top=[0.005,\ 0.1]^\top$，离散协方差为 $\mathbf{Q}_d=\sigma_a^2\vec{G}\vec{G}^\top=[0.0001,0.002;\ 0.002,0.04]$，三类元素单位依次为 $\mathrm{deg}^2$、$\mathrm{deg}^2/\mathrm{s}$ 与 $\mathrm{deg}^2/\mathrm{s}^2$。

可见 $q$ 与 $\sigma_a^2$ 量纲不同（$\mathbf{Q}_c$ 满秩正定，单步 $\mathbf{Q}_d$ 秩为 $1$），调用第三方库时应分清连续与离散白噪声接口（对照 [FilterPy 离散化文档](https://filterpy.readthedocs.io/en/latest/_modules/filterpy/common/discretization.html)）。

<a id="e09-05"></a>

#### E09-05：环绕新息怎样影响门控？

预测角 $+179^\circ$、观测角 $-179^\circ$，新息总方差 $S=4\ \mathrm{deg}^2$。设 NIS 门控阈值为 $9$，比较直接相减与圆周环绕后的门控判决。

**参考答案**：直接相减得 $-358^\circ$，代入式(9-11)算得 $\epsilon_\nu=(-358)^2/4=32041\gg 9$，正确观测被误拒；经式(9-8)环绕后新息为 $+2^\circ$，$\epsilon_\nu=2^2/4=1\le 9$，顺利通过门控。注意分母 $S=\mathbf{H}\mathbf{P}^-\mathbf{H}^\top+R$ 必须包含先验预测方差与测量方差之和，不能只填测量方差 $R$。

<a id="e09-06"></a>

#### E09-06：交叉时为什么位置对了，身份仍可能错？

两轨先验预测均为 $40^\circ$，本帧依次收到属于 B 的 $39^\circ$ 与属于 A 的 $41^\circ$。按 §9.3.3 最小代价一对一分配与并列平局规则，求两种配对的残差平方和、身份错配数及未滤波观测集相对真值集的 OSPA；再对初态 $[20^\circ,10^\circ/\mathrm{s}]^\top$、$\mathbf{P}_0=\mathbf{I}$、$\mathbf{Q}=\operatorname{diag}(0.1,0.01)$、$\Delta t=1\ \mathrm{s}$ 的轨迹连续做两步缺测外推，写出角度方差及限速 $5^\circ/\mathrm{s}$ 下的波束指向。

**参考答案**：顺接与交换两种配对的残差平方和均为 $1^2+1^2=2\ \mathrm{deg}^2$，输入顺序平局规则把 $39^\circ$ 派给 A、$41^\circ$ 派给 B，造成 $2$ 次标签错配；但抹去标签后观测集与真值集同为 $\{39^\circ,41^\circ\}$，按式(9-37)当帧无标签观测集 $\mathrm{OSPA}=0^\circ$。后一问两步无观测外推的角度预测依次为 $30^\circ,40^\circ$，角度方差依次增至 $2.10\ \mathrm{deg}^2$ 与 $5.21\ \mathrm{deg}^2$，受 $5^\circ/\mathrm{s}$ 限速约束的波束指向仅推进至 $25^\circ$ 与 $30^\circ$。

<a id="e09-07"></a>

#### E09-07：第二次观测为什么还要乘旧权重？

两个静止粒子位于 $0^\circ$ 与 $10^\circ$，初始等权 $[0.5,\ 0.5]$。连续两帧收到条件独立的观测 $z_1=0^\circ,z_2=0^\circ$（高斯噪声标准差均为 $\sigma=10^\circ$，中间不重采样、无过程噪声与杂波）。计算正确递推的两次后验权重，并与“每帧丢弃旧权重直接用当帧似然覆盖”的做法对比。

**参考答案**：按式(9-28) Bootstrap 权重递推，消去公共高斯系数后单次相对似然为 $[1,\ e^{-10^2/(2\times 10^2)}]=[1,\ e^{-0.5}]$。第 1 帧乘均匀初权归一化得 $[1,\ e^{-0.5}]/(1+e^{-0.5})\approx [0.6225,\ 0.3775]$；第 2 帧继续乘在旧权重上，变为 $[1,\ e^{-1}]/(1+e^{-1})\approx [0.7311,\ 0.2689]$，正确累积了两份独立证据。

若每帧覆盖旧权重，第 2 帧仍停在 $[0.6225,\ 0.3775]$，丢弃了第 1 帧证据。这里假定两帧是噪声独立的两次真实采样，避免把同一帧数据重复输入滤波器伪造证据（一般提议分布见 [Stone Soup 粒子滤波教程](https://stonesoup.readthedocs.io/en/v1.9.1/auto_tutorials/04_ParticleFilter.html)）。

<a id="e09-08"></a>

#### E09-08：发布时刻不是状态所属时刻

某方向状态所属采样时刻为 $t_{\mathrm{state}}=1.00\ \mathrm{s}$，定位与追踪处理完于 $t_{\mathrm{pub}}=1.05\ \mathrm{s}$ 发布消息，波束形成器在 $t_{\mathrm{apply}}=1.08\ \mathrm{s}$ 将其作用于音频帧（有效期 $0.10\ \mathrm{s}$）。

已知该状态为 $[30^\circ,30^\circ/\mathrm{s}]^\top$，协方差 $\mathbf{P}=\begin{bmatrix}4&1\\1&9\end{bmatrix}$，元素单位依次为 $\mathrm{deg}^2$、$\mathrm{deg}^2/\mathrm{s}$ 与 $\mathrm{deg}^2/\mathrm{s}^2$；采用 [E09-04](#e09-04) 的连续白角加速度模型（$q=2\ \mathrm{deg}^2/\mathrm{s}^3$），求 $1.08\ \mathrm{s}$ 生效时的外推状态与协方差。

**参考答案**：外推步长应取 $h=t_{\mathrm{apply}}-t_{\mathrm{state}}=0.08\ \mathrm{s}$（龄期 $0.08\ \mathrm{s}\le 0.10\ \mathrm{s}$ 有效），而非消息传输耗时 $0.03\ \mathrm{s}$。生效角度外推至 $30^\circ+30\times 0.08=32.4^\circ$。协方差传播算得角度项 $4+2(0.08)(1)+0.08^2(9)+2(0.08^3)/3\approx 4.2179$、非对角项 $1+0.08(9)+2(0.08^2)/2=1.7264$、速度项 $9+2(0.08)=9.16$：

$$\begin{aligned}
\mathbf{P}_{1.08}
&\approx\begin{bmatrix}4.2179&1.7264\\1.7264&9.16\end{bmatrix}.
\end{aligned}$$

若上游在发布前已代为预测至 $1.08\ \mathrm{s}$，发布消息中的 `state_time` 须同步改为 $1.08\ \mathrm{s}$ 以防重复外推；若消费延迟到 $1.20\ \mathrm{s}$（超出 $0.10\ \mathrm{s}$ 有效期），则拒绝使用并触发降级搜索。E09-07～E09-08 的复算入口见[追踪时序练习模块](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py)，乱序观测对比见 [Stone Soup OOSM 示例](https://stonesoup.readthedocs.io/en/v1.9.1/auto_examples/oosm/KalmanFilterOOSMExample.html)。

<a id="e09-09"></a>

#### E09-09：IMM 为什么不能只平均两个模型的方差？

为单独检验引理 9-1（式(9-18)）与式(9-19)的交互混合步，设两模式共享标量角度状态，上帧模式后验 $\vec{\mu}=[3/4,\ 1/4]$，模式均值 $\hat{s}_1=0^\circ,\hat{s}_2=10^\circ$，模式内方差 $P_1=1\ \mathrm{deg}^2,P_2=4\ \mathrm{deg}^2$，行随机转移矩阵 $\mathbf{T}=\begin{bmatrix}0.9&0.1\\0.2&0.8\end{bmatrix}$。

**参考答案**：

1. **计算新模式先验概率 $c_j$**：转入新模式 1 的两条路径概率为 $(3/4)(9/10)=27/40$ 与 $(1/4)(1/5)=2/40$，相加得 $c_1=29/40$；同理转入新模式 2 得 $c_2=3/40+8/40=11/40$，$c_1+c_2=1$。
2. **求逆条件权重并混合均值与总方差**：按 $\mu_{i|j}=\mu_iT_{ij}/c_j$（按列归一）代入式(9-19)：

| 统计量 | 新模式 1 | 新模式 2 |
|---|---:|---:|
| 两个旧模式的条件权重 | $27/29,\ 2/29$ | $3/11,\ 8/11$ |
| 混合均值（度） | $20/29\approx 0.6897$ | $80/11\approx 7.2727$ |
| 模型内部方差项（度²） | $35/29\approx 1.2069$ | $35/11\approx 3.1818$ |
| 均值分歧项（度²） | $5400/841\approx 6.4209$ | $2400/121\approx 19.8347$ |
| 总方差（度²） | $6415/841\approx 7.6278$ | $2785/121\approx 23.0165$ |

以新模式 1 为例，均值分歧项为 $(27/29)(0-20/29)^2+(2/29)(10-20/29)^2=5400/841$，用“总二阶矩减均值平方”复核一致。混合总方差 $7.63\ \mathrm{deg}^2$ 同时大于原方差 $1$ 和 $4$ 很正常，因为 $0^\circ$ 与 $10^\circ$ 的均值跨度本身构成了主要不确定度；若漏掉分歧项只留 $1.21\ \mathrm{deg}^2$，就会严重低估切换瞬间的风险。

3. **融入模式似然与开源核对**：若两模式随后给出本帧似然 $L_1=0.2,L_2=0.8$，按式(9-20)得归一化后验 $\vec{\mu}^+=[29/73,\ 44/73]\approx [0.3973,\ 0.6027]$。边界核对：$\mathbf{T}=\mathbf{I}$ 时各模式互不串流；$c_j=0$ 时跳过除零；跨 $\pm 180^\circ$ 先局部展开。阅读 [FilterPy](https://github.com/rlabbe/filterpy) 的 IMM 实现时注意其注释与 `mu @ M` 存在出入，接入前宜用非对称 $\mathbf{T}$ 实测核对（复算源码见[增强结构练习模块](../codes/chapters/ch00/cross_chapter/enhancement_structure_exercises.py)，上游核查见[追踪研究手册](../codes/chapters/ch00/research/01_spatial_and_tracking.md#tracking-upstream-audit)）。

<a id="e09-10"></a>

#### E09-10：方位观测的 EKF 一步更新

取二维平面位置状态，阵列中心在原点 $(0,0)$，先验预测位置 $\vec{m}^-=[1,\ 2]^\top\ \mathrm{m}$，先验协方差 $\mathbf{P}^-=\frac{1}{4}\mathbf{I}\ \mathrm{m}^2$。采用本书约定 $h(x,y)=\operatorname{atan2}(x,y)$，观测方差 $R=0.01\ \mathrm{rad}^2$，本帧测得 $z=h(\vec{m}^-)+0.1\ \mathrm{rad}$。求观测雅可比、卡尔曼增益与后验，并验证径向距离为何未被约束。

**参考答案**：

1. **雅可比与新息**：$r^2=1^2+2^2=5\ \mathrm{m}^2$，代入式(9-15)得 $\mathbf{H}=[2/5,\ -1/5]=[0.4,\ -0.2]\ \mathrm{rad/m}$，先验角 $\operatorname{atan2}(1,2)\approx 0.4636\ \mathrm{rad}$，新息 $\nu=0.1\ \mathrm{rad}$。
2. **新息方差与卡尔曼增益**：

$$\begin{aligned}
S&=\mathbf{H}\mathbf{P}^-\mathbf{H}^\top+R
=\frac{1}{4}\bigl[(2/5)^2+(-1/5)^2\bigr]+0.01
=0.06\ \mathrm{rad}^2,\\
\mathbf{K}&=\frac{1}{0.06}\begin{bmatrix}0.1\\-0.05\end{bmatrix}
=\begin{bmatrix}5/3\\-5/6\end{bmatrix}\ \mathrm{m/rad}.
\end{aligned}$$

3. **后验与径向核验**：$\vec{m}^+=\vec{m}^-+0.1\mathbf{K}=[7/6,\ 23/12]^\top\approx[1.1667,\ 1.9167]^\top\ \mathrm{m}$，利用 $\mathbf{H}\mathbf{P}^-=[0.1,\ -0.05]$ 得

$$\begin{aligned}
\mathbf{P}^+&=\mathbf{P}^--\mathbf{K}\mathbf{H}\mathbf{P}^-
=\begin{bmatrix}1/12&1/12\\1/12&5/24\end{bmatrix}\ \mathrm{m}^2,
\end{aligned}$$

与式(9-9) Joseph 形式一致。沿预测径向 $\vec{r}=[1,\ 2]^\top$ 有 $\mathbf{H}\vec{r}=0$，故径向方差 $\vec{r}^\top\mathbf{P}^+\vec{r}/\|\vec{r}\|^2$ 仍为 $1/4\ \mathrm{m}^2$——单次方位观测只压缩切向不确定度，对径向距离无分辨力。

<a id="e09-11"></a>

#### E09-11：无迹变换能恢复什么，不能恢复什么

标量高斯先验 $x\sim\mathcal{N}(0,1)$，偶函数观测 $h(x)=x^2$；取缩放 UT 参数 $\alpha=1,\kappa=0,\beta=2$，测量噪声为零。对比 UT 与 EKF 给出的预测观测均值与方差，并计算线性更新互协方差 $P_{xy}$。

**参考答案**：

1. **Sigma 点与预测均值**：$L=1$ 时 $\lambda=0$，式(9-16)给出 $3$ 个点 $\chi_0=0,\chi_1=+1,\chi_2=-1$，均值权重 $[0,\ 1/2,\ 1/2]$，协方差权重 $[2,\ 1/2,\ 1/2]$。传播 $y_i=\chi_i^2$ 得 $0,1,1$，预测均值 $\bar{y}=1$。
2. **传播观测方差**：中心点协方差权重 $W_0^{(c)}=2$ 补偿高阶曲率，按式(9-17)得

    $$S_y=2(0-1)^2+\frac{1}{2}(1-1)^2+\frac{1}{2}(1-1)^2=2.$$

    对照标准正态精确矩 $\mathbb{E}[x^2]=1,\ \mathbb{E}[x^4]=3$，真实方差为 $3-1^2=2$，UT 精确匹配；而 EKF 因 $h'(0)=0$ 只能给出均值 $0$ 与方差 $0$。

3. **正负号可辨识性**：对称点 $y_{1,2}-\bar{y}=0$ 且中心点 $\chi_0-0=0$，故 $P_{xy}=0$、$K=0$。这是因为 $z=x^2$ 丢失了正负号，真实后验在 $\pm\sqrt{z}$ 处呈等权双峰，任何单高斯线性更新都无法替对称双峰做左右选择。

<a id="e09-12"></a>

#### E09-12：圆周均值、对跖歧义与先验支持

（1）两个等权粒子位于 $+179^\circ$ 与 $-179^\circ$，求算术均值、式(9-30)圆周均值、合向量长度 $\rho$ 与 $N_{\mathrm{eff}}$；改为 $+90^\circ$ 与 $-90^\circ$ 重算。（2）两静止粒子位于 $0^\circ$ 与 $10^\circ$、初始等权 $[0.5,\ 0.5]$，两帧独立观测标准差 $\sigma=0.01^\circ$（第 1 帧测 $10^\circ$、第 2 帧测 $0^\circ$），对比“对数域保留正先验支撑”与“显式赋零先验”。

**参考答案**：

1. **圆周统计与对跖歧义**：$\pm 179^\circ$ 的算术平均误得 $0^\circ$，而式(9-30)单位相量平均正弦相消、余弦同为 $-\cos 1^\circ$，正确给出 $-180^\circ$ 与 $\rho=\cos 1^\circ\approx 0.9998$。$\pm 90^\circ$ 时正余弦全消，$\rho=0$，圆周均值无定义。两组按式(9-29)均有 $N_{\mathrm{eff}}=2$，可见高 $N_{\mathrm{eff}}$ 不代表后验单峰。
2. **对数防下溢与真正零先验**：第 1 帧测 $10^\circ$ 使两粒子对数似然差达 $-500\,000$，内部有限对数权重 $[-500\,000,\ 0]$ 在线性打印时下溢为 `[0.0, 1.0]`；第 2 帧测 $0^\circ$ 扳回 $+500\,000$，后验准确恢复为 $[0.5,\ 0.5]$。若误将线性 `0.0` 写回状态则会永久误杀 $0^\circ$；反之，若显式赋数学零先验（对数权重 $-\infty$），后验才严格保持 $[0,\ 1]$。

<a id="e09-13"></a>

#### E09-13：PHD 人数方差与伯努利空观测存在更新

（1）离散空间仅含互斥格点 $\{a,b\}$：模型 A 恒有 $1$ 人，落在 $a$ 或 $b$ 概率各 $0.5$；模型 B 要么无人（概率 $0.5$），要么两处各站 $1$ 人（概率 $0.5$）。比较两模型的 PHD 强度、总人数均值与方差，并对 $\vec{D}^-=[0.5,\ 0.5]$、$p_D=0.8$ 做一次泊松 PHD 空观测更新。

（2）改用“至多 $1$ 人”的单伯努利模型（先验 $r=0.8$），收到 $Z=\varnothing$ 时分别按 $p_D=0.9$ 与 $p_D=0.1$ 用式(9-33)求后验 $r^+$，并与期望人数同为 $0.8$ 的泊松 PHD 对照。

**参考答案**：

1. **同一 PHD 强度不决定人数分布**：两模型在 $a,b$ 上期望人数均为 $0.5$，共享 PHD 强度 $\vec{D}=[0.5,\ 0.5]$ 与总均值 $1$；但模型 A 人数方差为 $0$，模型 B 为 $1$，这正是 CPHD 需同步递推基数分布的原因。空观测下式(9-36)仅剩漏检留存项：$\vec{D}^+=(1-0.8)\vec{D}^-=[0.1,\ 0.1]$，$\hat{N}^+=0.2$。
2. **单伯努利与泊松 PHD 空观测对照**：代入式(9-33)得：

| $p_D$ | “存在且漏检”概率 | 空观测总概率 $1-rp_D$ | 伯努利后验 $r^+$ | 泊松 PHD 期望人数 $(1-p_D)\cdot 0.8$ |
|---:|---:|---:|---:|---:|
| 0.9 | $2/25$ | $7/25$ | $2/7\approx 0.2857$ | $2/25=0.08$ |
| 0.1 | $18/25$ | $23/25$ | $18/23\approx 0.7826$ | $18/25=0.72$ |

检出率高（$0.9$）却未检出时存在概率骤降至约 $0.286$；停顿期有效检出率低（$0.1$）时几乎不动摇在场判断（$0.783$）。泊松 PHD 少了分母 $1-rp_D$，因为它算的是无上限期望人数而非单目标存在概率。

<a id="e09-14"></a>

#### E09-14：OSPA 与 GOSPA 的归一化差别及度量边界

初始真值集 $X=\{32^\circ\}$，估计集 $Y=\{30^\circ,70^\circ\}$，取 $p=1$、$c=10^\circ$（GOSPA 取 $\alpha=2$）。分别计算两项距离；再向 $X,Y$ 同时添入完全测准的目标 $100^\circ$ 观察变化；最后用 $A=\{0^\circ,10^\circ\},B=\{0^\circ,11^\circ\},C=\{1^\circ,11^\circ\}$（$c=100^\circ$）验证违规取 $p=0.5<1$ 为何破坏三角不等式。

**参考答案**：

1. **初始集合与稀释效应**：最优配对把 $30^\circ$ 配给 $32^\circ$（误差 $2^\circ$），$70^\circ$ 为虚警。式(9-37) OSPA 得 $(2^\circ+10^\circ)/2=6^\circ$；式(9-38) GOSPA 对单虚警罚 $c/2=5^\circ$ 且不除以人数，得 $2^\circ+5^\circ=7^\circ$。同添正确目标 $100^\circ$ 后，OSPA 被分母稀释为 $(2^\circ+10^\circ)/3=4^\circ$，GOSPA 稳定保持 $7^\circ$（一空集对 $k$ 点时，OSPA 恒为 $c=10^\circ$，GOSPA 为 $5k^\circ$）。
2. **阶数 $p\ge 1$ 的必要性**：违规取 $p=0.5$ 时得 $d(A,B)=d(B,C)=0.25^\circ$，而 $d(A,C)=1^\circ>0.25^\circ+0.25^\circ$，违背三角不等式。

<a id="e09-15"></a>

#### E09-15：随机游走的固定滞后 RTS 平滑与乱序观测融合

标量随机游走 $x_t=x_{t-1}+v_t,\ z_t=x_t+w_t$，初态 $x_0\sim\mathcal{N}(0,1)$，$Q=R=1$（相互独立零均值高斯）。（1）顺序收到 $z_1=1,z_2=0$，完成两步前向 KF，并在时刻 $2$ 用式(9-40) RTS 回修时刻 $1$；（2）另取 $z_1=2,z_2=-1$ 但先到 $z_2$、后到迟到的 $z_1$，对比原时刻回放（用式(9-42)验算）、丢弃迟到观测及错把 $z_1$ 当时刻 $2$ 新观测三种策略。

**参考答案**：

1. **两步前向滤波与一步 RTS 回修**：第 1 步 $P_{1|0}=2,K_1=2/3$，得 $m_{1|1}=P_{1|1}=2/3$；第 2 步 $P_{2|1}=5/3,K_2=5/8$，代入 $z_2=0$ 得 $m_{2|2}=1/4,P_{2|2}=5/8$。平滑增益 $C_1=(2/3)/(5/3)=2/5$，代入式(9-40)得

$$\begin{aligned}
m_{1|2}&=\frac{2}{3}+\frac{2}{5}\left(\frac{1}{4}-\frac{2}{3}\right)=\frac{1}{2},\\
P_{1|2}&=\frac{2}{3}+\left(\frac{2}{5}\right)^2\left(\frac{5}{8}-\frac{5}{3}\right)=\frac{1}{2}.
\end{aligned}$$

一步未来观测将时刻 $1$ 方差压至 $1/2$，但时间戳仍属时刻 $1$，不能充当时刻 $2$ 的实时波束指向。

2. **乱序迟到观测的三种策略**：按物理时刻回放 $z_1=2,z_2=-1$ 得 $m_2=-1/8,P_2=5/8$。用式(9-42)验算：$\mathbf{S}_Z=[3,2;\ 2,4]$、$\mathbf{C}=[2,\ 3]$、$\mathbf{K}_Z=[1/4,\ 5/8]$，给出完全一致的 $(-1/8,\ 5/8)$。先到 $z_2=-1$ 跨两步预测得 $(-3/4,\ 3/4)$ 后丢弃 $z_1$ 仍保持无偏；若把迟到 $z_1=2$ 错当时刻 $2$ 新观测更新，均值被拉成反号的 $+3/7$ 且方差虚降为 $3/7$：

| 策略 | 最终状态时刻 | 均值 | 方差 |
|---|---:|---:|---:|
| 原时刻回放／联合条件计算 | 2 | $-1/8$ | $5/8$ |
| 丢弃迟到观测 | 2 | $-3/4$ | $3/4$ |
| 错当当前独立观测 | 2 | $3/7$ | $3/7$ |

无法回放或做跨时刻回溯时，宁可超时丢弃旧帧，也不应篡改时间戳强行更新当前帧。

<a id="e09-16"></a>

#### E09-16：实际双麦 PCM 波形链的时间轴与评分分母

复核 §9.5 配套的 `tracking_audio` 双麦 16 位 PCM 实验（校验清单与 [`array_noisy.wav`](../codes/chapters/ch09/tracking_audio/array_noisy.wav) 后重跑 RMS 门控、GCC-PHAT 与卡尔曼滤波）：推导完整帧数 $197$、首末帧状态时刻与整窗可用时刻，并核对有效帧与缺测帧的分组 RMSE 聚合方式。

**参考答案**：

1. **完整帧数与双时间戳**：$32\,000$ 点、窗长 $512$、帧移 $160$ 且不补零时，末帧（第 $196$ 帧）覆盖 $[31\,360,\ 31\,872)$，共 $197$ 帧。按式(9-46)，第 $0$ 帧状态中心 $0.01596875\ \mathrm{s}$、可用时刻 $0.032\ \mathrm{s}$（固定差 $16.03125\ \mathrm{ms}$）；第 $196$ 帧为 $1.97596875\ \mathrm{s}$ 与 $1.992\ \mathrm{s}$。
2. **门控分母与合并规则**：RMS 门限与物理时差界自动筛出 $173$ 个有效帧与 $24$ 个缺测帧（不能直接拿发射端 0.82～1.08 s 干净静音切分接收帧，因隔着传播延迟、窗长与底噪）。按式(9-47)，$173$ 帧上原始 GCC-PHAT 与 KF 的 RMSE 分别为 $2.8226^\circ$ 与 $1.1505^\circ$，$24$ 帧纯外推为 $0.3526^\circ$。合并总体 RMSE 时须还原各子集平方误差和相加、除以 $197$ 后再开根，不能把不同分母的 RMSE 直接平均。

<a id="e09-17"></a>

#### E09-17：图 56 两条信息边界——相关观测与仅测方位尺度歧义

结合 §9.1 式(9-1)、§9.2.1 式(9-12)与图 56 完成两项推导：

1. 标量静止先验 $x\sim\mathcal{N}(0,1)$ 收到两条强相关观测 $\vec{z}=[1,\ 1]^\top$，噪声协方差 $\mathbf{R}=[1,\rho;\ \rho,1]$（$\rho=0.9$），推导式(9-12)精确后验并与误设 $\rho=0$ 对比（含天真融合器的真实均方误差）；
2. 固定阵列在原点，常速度目标初位 $\vec{p}_0=[1,\ 2]^\top\ \mathrm{m}$、速度 $\vec{v}=[1,\ 0]^\top\ \mathrm{m/s}$，对照两倍轨迹列出 $t=0,1,2\ \mathrm{s}$ 的方位与距离，并写出四维初态雅可比零空间证明。

**参考答案**：

1. **强相关观测的新息协方差与过度自信**：$\mathbf{H}=[1,\ 1]^\top$ 时 $\mathbf{S}=[2,1+\rho;\ 1+\rho,2]$，代入式(9-5)(9-7)得式(9-12)。取 $\rho=0.9$ 时 $\det(\mathbf{S})=0.39$，精确后验为 $m^+=20/39\approx 0.5128$、$P^+=19/39\approx 0.4872$；误设 $\rho=0$ 的天真融合器给出 $m^+=2/3$、账面方差 $1/3\approx 0.3333$，但按 Joseph 式(9-9)算得的真实均方误差为 $(3+2\rho)/9=8/15\approx 0.5333$（$\rho\to 1$ 时最优方差趋于 $0.5$，天真 MSE 恶化至 $5/9\approx 0.5556$）。
2. **仅测方位尺度零空间核验**：按式(9-1)，两轨方位严格重合而距离相差整倍：

| $t$（s） | 原位置（m） | 两轨共同方位（度） | 原距离（m） | 两倍轨迹距离（m） |
|---:|---|---:|---:|---:|
| 0 | $(1,2)$ | 26.5651 | 2.2361 | 4.4721 |
| 1 | $(2,2)$ | 45.0000 | 2.8284 | 5.6569 |
| 2 | $(3,2)$ | 56.3099 | 3.6056 | 7.2111 |

将式(9-15)位置梯度 $[b/r^2,\ -a/r^2]$ 右乘 $[\mathbf{I},\ t\mathbf{I}]$ 并剥离正因子 $1/r(t)^2$，得三时刻堆叠雅可比矩阵

$$\begin{aligned}
\mathbf{J}_0
&=\begin{bmatrix}
2&-1&0&0\\
2&-2&2&-2\\
2&-3&4&-6
\end{bmatrix}.
\end{aligned}$$

行消元知 $\operatorname{rank}(\mathbf{J}_0)=3$，沿缩放方向 $\vec{u}=[1,\ 2,\ 1,\ 0]^\top$ 逐行右乘得 $\mathbf{J}_0\vec{u}=\vec{0}$，证实尺度维恒在零空间内。

<a id="e09-18"></a>

#### E09-18：完整对数似然与连续缺测的 IMM 递推

两个同坐标系标量随机游走模式（步长 $1\ \mathrm{s}$），$Q_1=0$、$Q_2=4\ \mathrm{deg}^2$，$R=1\ \mathrm{deg}^2$，初态均值 $0^\circ$、方差 $1\ \mathrm{deg}^2$，初始模式概率 $(0.8,\ 0.2)$，转移矩阵 $\mathbf{T}=[0.9,0.1;\ 0.2,0.8]$。时刻 $1$ 测得 $z_1=3^\circ$，时刻 $2,3$ 连续缺测，按式(9-19)、式(9-21)与式(9-22)逐步复算。

**参考答案**：

1. **时刻 1 观测更新**：新模式先验 $(0.8,\ 0.2)\mathbf{T}=(0.76,\ 0.24)$，预测方差 $1,5\ \mathrm{deg}^2$，新息同为 $3^\circ$，新息方差 $S_1=2,S_2=6\ \mathrm{deg}^2$。代入式(9-21)得 $L_1\approx 0.029733\ \mathrm{deg}^{-1}$、$L_2\approx 0.076933\ \mathrm{deg}^{-1}$，归一化得 $\vec{\mu}^+\approx(0.5503,\ 0.4497)$（新息同为 $0^\circ$ 时窄方差模式凭峰值比 $\sqrt{3}$ 占优）。两模式更新均值 $1.5^\circ,2.5^\circ$、方差 $1/2,5/6\ \mathrm{deg}^2$，由式(9-22)融合得总体均值 $1.9497^\circ$、总体方差 $0.8974\ \mathrm{deg}^2$。
2. **时刻 2 与 3 连续缺测推进**：不乘似然，仅每步右乘 $\mathbf{T}$、执行式(9-19)交互并给模式 2 加 $Q_2=4\ \mathrm{deg}^2$：

| 状态时刻（s） | 模式 1 概率 | 模式 2 概率 | 总体均值（度） | 总体方差（度²） |
|---|---:|---:|---:|---:|
| 1（观测后） | 0.5503 | 0.4497 | 1.9497 | 0.8974 |
| 2（仅预测） | 0.5852 | 0.4148 | 1.9497 | 2.5564 |
| 3（仅预测） | 0.6097 | 0.3903 | 1.9497 | 4.1178 |

因 $F=1$ 时无损交互保持总体一二阶矩不变，每步方差增量恰等于 $Q_2$ 乘当步模式 2 预测概率（实现核见[IMM 教学模块](../codes/chapters/ch09/core/imm_teaching.py)）。

<a id="e09-19"></a>

#### E09-19：双麦 PCM 半采样整数时钟与 2 帧退役边界复算

沿用 §9.5 生命周期状态机与图 72 的双麦 PCM 设置：$N_w=512$、帧移 $160$，第 $81$ 帧为静默前末有效帧，$T_{\max}=0.20\ \mathrm{s}$ 对应 $a_{\max}=6400\ \mathrm{ticks}$。用式(9-48)逐项手算第 99～102 帧观测龄期，证明实时整窗可用时钟与离线窗中心状态时钟为何在退役帧号与累计确认发布帧数（$187$ 帧 vs $189$ 帧）上相差 $2$ 帧。

**参考答案**：

1. **最近有效观测刻度**：第 $81$ 帧起点 $n_\ell=81\times 160=12\,960$，由式(9-48)得 $k_{\mathrm{last}}=2(12\,960)+511=26\,431$（折合 $0.82596875\ \mathrm{s}$）。
2. **实时因果可用时钟**：第 $99$ 帧 $k_{\mathrm{avail}}=32\,704$，龄期 $a_{99}=6273\le 6400$（$0.1960\ \mathrm{s}$，保留）；第 $100$ 帧 $k_{\mathrm{avail}}=33\,024$，龄期 $a_{100}=6593>6400$（$0.2060\ \mathrm{s}$），立刻触发 `ID 1` 退役（第 $106$ 帧建候选 `ID 2`、第 $108$ 帧确认，全段确认发布 $187$ 帧）。
3. **离线窗中心状态时钟对照**：按 $k_{\mathrm{state}}-k_{\mathrm{last}}$ 算，第 $101$ 帧恰为 $6400$（等号保留），到第 $102$ 帧才达 $6720>6400$ 退役（确认发布 $189$ 帧），比实时可用时钟整整晚 $2$ 帧。

<a id="e09-20"></a>

#### E09-20：三维姿态转换、切平面投影与球面 vMF 更新

沿用 §9.2.3 三维约定——方位角 $\theta$ 从 $+y$ 朝 $+x$ 为正，俯仰角 $\phi_{\mathrm{el}}$ 朝 $+z$ 为正——设阵列相对世界系绕 $+z$ 轴右手正转 $+90^\circ$（式(9-23)中 $\mathbf{R}_{\mathrm{WA}}=[0,-1,0;\ 1,0,0;\ 0,0,1]$）。

依次完成四项复算：

1. 将阵列系方向 $(\theta_{\mathrm{A}},\phi_{\mathrm{el}})=(30^\circ,0^\circ)$ 转入世界系；
2. 对 $\vec{v}=[0,\ 2,\ 0]^\top$、$\mathbf{C}_v=0.04\mathbf{I}$ 用式(9-24)求切平面协方差 $\mathbf{C}_u$；
3. 用式(9-25)求俯仰 $80^\circ$ 处等经纬网格密度畸变倍数与半锥角 $10^\circ$ 天顶球冠均匀概率；
4. 给定先验 $\mathrm{vMF}([0,1,0]^\top,\ 3)$ 与似然方向 $\vec{y}=[1,0,0]^\top,\ k_y=4$，用式(9-26)～式(9-27)求后验与期望 $\mathbb{E}[\vec{u}]$。

**参考答案**：

1. **姿态旋转与符号自检**：代入式(9-23)得 $\vec{u}_{\mathrm{A}}=[1/2,\ \sqrt{3}/2,\ 0]^\top$，左乘 $\mathbf{R}_{\mathrm{WA}}$ 得 $\vec{u}_{\mathrm{W}}=[-\sqrt{3}/2,\ 1/2,\ 0]^\top$，反解世界方位 $\theta_{\mathrm{W}}=-60^\circ$、俯仰 $0^\circ$（逆旋转左乘 $\mathbf{R}_{\mathrm{WA}}^\top$ 还原）。因 $\theta$ 顺时针为正而右手偏航逆时针为正，水平差角为 $\operatorname{wrap}_{180}(30^\circ-90^\circ)=-60^\circ$。
2. **切平面协方差投影**：$r=2,\ \vec{u}=[0,\ 1,\ 0]^\top$，式(9-24)得 $\mathbf{J}=\operatorname{diag}(0.5,\ 0,\ 0.5)$，故 $\mathbf{C}_u\approx\operatorname{diag}(0.01,\ 0,\ 0.01)$，滤除了径向扰动。
3. **天顶极点与球面测度**：$\phi_{\mathrm{el}}=90^\circ$ 时方位无定义。由式(9-25)，等经纬等权网格在俯仰 $80^\circ$ 处把真实密度放大了 $1/\cos 80^\circ\approx 5.7588$ 倍；半锥角 $10^\circ$ 天顶球冠占整球面积比例为 $(1-\cos 10^\circ)/2\approx 0.007596$。
4. **vMF 共轭更新与期望长度**：式(9-27)得 $\vec{\eta}^+=[4,\ 3,\ 0]^\top$、$k_+=5$、$\vec{m}_+=[0.8,\ 0.6,\ 0]^\top$，世界方位 $\theta_+\approx 53.1301^\circ$（不同于 $3:4$ 线性平均的 $51.43^\circ$）。平均长度因子 $A(5)=\coth 5-1/5\approx 0.8001<1$，故 $\mathbb{E}[\vec{u}]=A(5)\vec{m}_+$ 落在单位球内（实现见[球面追踪模块](../codes/chapters/ch09/core/spherical_tracking.py)）。

<a id="e09-21"></a>

#### E09-21：本机扬声器残余回声杂波扇区门控

某近端已确认轨迹在 $t=0$ 状态为 $\hat{\vec{s}}_0=[20^\circ,\ 0^\circ/\mathrm{s}]^\top$，$\mathbf{P}_0=\operatorname{diag}(4,1)$，$\Delta t=1\ \mathrm{s}$，$\mathbf{Q}=\operatorname{diag}(1,0)$，$R=4\ \mathrm{deg}^2$。本机扬声器在 $\theta_{\mathrm{spk}}=-45^\circ$，排斥半宽 $\tau_{\mathrm{spk}}=10^\circ$。

近端静默而远端播报时，残余回声每帧在 $z=-45^\circ$ 产生伪峰。依次复算：（1）无门控下两步被劫持的后验；（2）仅启 $\epsilon_\nu\le 9$ NIS 门控却不启式(9-41)时为何仍孵化假轨；（3）启用式(9-41)在纯远端播放期与双讲期（$I_{\mathrm{dt}}=1,\ Z_1=\{-45^\circ,\ 22^\circ\}$）的表现。

**参考答案**：

1. **无门控两步劫持**：第 1 步先验 $[20,\ 0]^\top$、$\mathbf{P}_1^-=[6,1;\ 1,1]$、$S_1=10$、$\mathbf{K}_1=[0.6,\ 0.1]^\top$，吞入 $-45^\circ$ 后偏至 $\hat{\vec{s}}_1=[-19,\ -6.5]^\top$、$\mathbf{P}_1=[2.4,0.4;\ 0.4,0.9]$。第 2 步先验 $[-25.5,\ -6.5]^\top$、$S_2=9.1$、$\mathbf{K}_2=[51/91,\ 13/91]^\top$，再吞入 $-45^\circ$ 得

$$\begin{aligned}
\hat{\vec{s}}_2
&=\begin{bmatrix}-255/7\\-65/7\end{bmatrix}
\approx\begin{bmatrix}-36.4286\\-9.2857\end{bmatrix},
\end{aligned}$$

两步即偏离原方向逾 $56^\circ$。

2. **仅靠 NIS 挡不住假轨新生**：按式(9-11)得 $\epsilon_{\nu,1}=422.5>9$，既有轨确实拒收了 $-45^\circ$；但未关联观测会自动流入新生池，连续 $3$ 帧凑齐命中后孵化出假轨 `ID_echo`。
3. **式(9-41)扇区屏蔽与双讲放行**：纯远端播放期清空 $-45^\circ$，既有轨在 $[20^\circ,\ 0^\circ/\mathrm{s}]^\top$ 平滑外推（方差 $4\to 6\to 10\ \mathrm{deg}^2$），假轨数为 $0$；双讲期解除屏蔽，既有轨以 $\nu=2^\circ$（$\epsilon_\nu=0.4\le 9$）吸收 $+22^\circ$ 更新至 $[21.2^\circ,\ +0.2^\circ/\mathrm{s}]^\top$（代码见[回声门控与视听融合模块](../codes/chapters/ch09/core/echo_av_fusion.py)）。

<a id="e09-22"></a>

#### E09-22：视听异构延迟回溯、视场盲区与身份指标

完成三项连贯复算：

1. 音频追踪器在 $t_4=0.04\ \mathrm{s}$ 状态为 $\hat{\vec{s}}_4^a=[13,\ 100]^\top$（$13^\circ,100^\circ/\mathrm{s}$）、$\mathbf{P}_4^a=[9,20;\ 20,100]$（短窗过程噪声近似为零），此时收到曝光在 $t_1=0.01\ \mathrm{s}$（滞后 $0.03\ \mathrm{s}$）的人脸角 $z_v(t_1)=10^\circ$（$R_v=1\ \mathrm{deg}^2$）。对比错当当前更新（$\mathbf{H}=[1,\ 0]$）、式(9-43)一步回溯与历史重放；
2. 摄像头水平视场 $[-45^\circ,+45^\circ]$、视场内 $p_{D,v}^{\mathrm{in}}=0.95$，对位于 $+60^\circ$、先验 $r=0.8$ 的声学轨迹收到空视觉帧，对比视场感知与盲套 $p_{D,v}=0.95$ 的式(9-33)结果；
3. 两帧真值均为 $\{\text{GT1}:-20^\circ,\ \text{GT2}:+20^\circ\}$，对比“第 2 帧两轨互换 ID”与“互换 ID 同时多出 $-45^\circ$ 假轨”下的式(9-37) `OSPA`（$p=1,c=10^\circ$）与式(9-39) `MOTA`（门限 $10^\circ$）。

**参考答案**：

1. **滞后视觉框的无偏回溯**：忽略滞后硬套 $\mathbf{H}=[1,\ 0]$ 会把状态拽退至 $[10.3^\circ,\ 94^\circ/\mathrm{s}]^\top$。改用式(9-43)取 $\mathbf{H}_{\mathrm{retro}}=[1,\ -0.03]$，回溯预测角恰为 $10^\circ$，新息 $\nu_{\mathrm{retro}}=0^\circ$，均值无偏保持 $[13^\circ,\ 100^\circ/\mathrm{s}]^\top$；由 $S_{\mathrm{retro}}=8.89$、$\mathbf{K}_{\mathrm{retro}}=[840/889,\ 1700/889]^\top$ 得收紧后的协方差：

$$\begin{aligned}
\mathbf{P}_4^{\mathrm{retro}}
&=\begin{bmatrix}135/127&500/127\\500/127&60000/889\end{bmatrix}
\approx\begin{bmatrix}1.0630&3.9370\\3.9370&67.4916\end{bmatrix},
\end{aligned}$$

与逆推回 $t_1$ 更新后再顺推回 $t_4$ 的历史重放逐项一致。

2. **视场盲区保护**：$+60^\circ$ 在视场外，$p_{D,v}(60^\circ)=0$，式(9-33)保持 $r^+=0.8$；盲套 $0.95$ 会错压为 $1/6\approx 0.1667$，误杀镜头外说话人。
3. **`OSPA` 与 `MOTA` 正交分工**：

| 评测序列 | 第 1 帧 / 第 2 帧 `OSPA` | $\mathrm{FN}$ | $\mathrm{FP}$ | $\mathrm{IDSW}$ | 全序列 `MOTA` |
|---|---|---|---|---|---|
| 仅第 2 帧两轨互换 ID | $0^\circ$ / $0^\circ$ | $0$ | $0$ | $2$ | $1-2/4=0.50$ |
| 互换 ID 加第 2 帧 $-45^\circ$ 虚警 | $0^\circ$ / $10/3^\circ$（约 $3.33^\circ$） | $0$ | $1$ | $2$ | $1-3/4=0.25$ |

无标签 `OSPA` 对纯身份互换不敏感，唯有 `MOTA` 捕获了 $\mathrm{IDSW}=2$（实现见[回声门控与视听融合模块](../codes/chapters/ch09/core/echo_av_fusion.py)）。

<a id="e09-23"></a>

#### E09-23：对称交叉轨迹上的 JPDA 边缘关联概率与硬指派 GNN 对照

考察 §9.3.1～§9.3.2 的一维双轨双观测对称交叉单帧更新：两轨共享 $P^-=2.0\ \mathrm{deg}^2$、$R=2.0\ \mathrm{deg}^2$，故 $S=4.0\ \mathrm{deg}^2$、$K=0.5$。设 $P_D=1$ 且无杂波，合法联合事件仅有顺接 $\Theta_1=\{(1\to 1),(2\to 2)\}$ 与交叉 $\Theta_2=\{(2\to 1),(1\to 2)\}$。完成两项复算：

1. **相向逼近情形**：预测 $\hat\theta_1^-=-2.0^\circ,\hat\theta_2^-=+2.0^\circ$，观测 $z_1=-1.5^\circ,z_2=+1.5^\circ$，求联合权重、JPDA 边缘概率 $\beta_{jt}$ 及后验均值与方差；
2. **近交叉模糊情形**：预测 $\hat\theta_1^-=-0.5^\circ,\hat\theta_2^-=+0.5^\circ$，观测 $z_1=-0.4^\circ,z_2=+0.4^\circ$，对比硬指派 **GNN** 与 **JPDA** 软组合新息 $\bar\nu_1$ 及均值扩散方差增量 $\tilde P_1=K^2\bigl(\sum_j\beta_{j1}\nu_{j1}^2-\bar\nu_1^2\bigr)$。

**参考答案**：

1. **相向逼近情形（顺接主导）**：新息 $\nu_{11}=+0.5^\circ,\nu_{22}=-0.5^\circ$ 与 $\nu_{21}=+3.5^\circ,\nu_{12}=-3.5^\circ$。消去公共因子后两事件相对权重为

   $$\begin{aligned}
   w(\Theta_1)&\propto e^{-1/16}\approx 0.939413,\qquad
   w(\Theta_2)\propto e^{-49/16}\approx 0.046771.
   \end{aligned}$$

   比值 $w(\Theta_2)/w(\Theta_1)=e^{-3}$，故边缘关联概率为

   $$\beta_{11}=\beta_{22}=\frac{1}{1+e^{-3}}\approx 0.952574,\qquad
   \beta_{21}=\beta_{12}=\frac{1}{1+e^{3}}\approx 0.047426.$$

   硬 GNN 给出 $\hat\theta_{1,\mathrm{GNN}}^+=-1.75^\circ$ 与 $P_{\mathrm{GNN}}=1.0\ \mathrm{deg}^2$；JPDA 给出 $\bar\nu_1\approx +0.642278^\circ$、$\hat\theta_{1,\mathrm{JPDA}}^+\approx -1.678861^\circ$，由引理 9-1（式(9-18)）与式(9-32)得扩散方差 $\tilde P_1\approx 0.101647\ \mathrm{deg}^2$，总后验方差升至 $1.101647\ \mathrm{deg}^2$。

2. **近交叉模糊情形（方差诚实扩张与轨迹合并）**：新息缩小为 $\pm 0.1^\circ$ 与 $\pm 0.9^\circ$，两事件权重比变为 $e^{-0.2}$，于是

   $$\beta_{11}=\beta_{22}=\frac{1}{1+e^{-0.2}}\approx 0.549834,\qquad
   \beta_{21}=\beta_{12}=\frac{1}{1+e^{0.2}}\approx 0.450166.$$

   交叉概率高达 $45.02\%$ 时，轨迹 1 的 GNN 与 JPDA 对照如下（轨迹 2 反对称）：

   | 比较项 | 硬指派 GNN（假定 $\beta_{11}=1$） | 软关联 JPDA（$\beta_{11}\approx 0.5498,\;\beta_{21}\approx 0.4502$） |
   |---|---:|---:|
   | 有效新息（度） | $+0.100000$ | $\bar\nu_1=+0.460133$ |
   | 轨迹 1 后验均值（度） | $-0.450000$ | $-0.269934$ |
   | 双轨后验间距（度） | $0.900000$ | $0.539867$（向中点靠拢） |
   | 扩散方差增量 $\tilde P_1$（$\mathrm{deg}^2$） | $0.000000$ | $+0.039603$ |
   | 总后验方差 $P_1^+$（$\mathrm{deg}^2$） | $1.000000$（过度自信） | $1.039603$ |

   因为两条件后验共享方差 $P_c=1.0\ \mathrm{deg}^2$，式(9-32)矩匹配等价于 $\tilde P_1=K^2\beta_{11}\beta_{21}(\nu_{21}-\nu_{11})^2\approx 0.039603\ \mathrm{deg}^2>0$。JPDA 避免了硬 GNN 的虚假自信，代价是单高斯矩匹配使两轨间距由 $0.90^\circ$ 收窄至 $0.54^\circ$（轨迹合并效应，代码验证见[第 9 章实验入口](../codes/chapters/ch09/chapter09_experiments.py)）。

#### 进阶概念自测

完成上面可运行练习后，可用以下四道综合思考题检验对跨模块联动的掌握程度：

1. **KF 手算＋静默外推**：沿用算例 9-1 的末态（$[30.72,\ 0.513]^{\top}$，角度方差 $3.705$）。若接下来两帧静默无观测，只预测不更新，手算两帧后的角度与方差，并说明波束转向限速如何整定。

    **参考答案**：每帧角度外推 $+0.513^\circ$，两帧后达约 $31.75^\circ$；角度方差按 $3.705\to 4.49\to 5.80$ 增长，完整协方差依次约为

    $$\begin{aligned}
    \mathbf{P}_1^-
    &\approx\begin{bmatrix}4.49&0.47\\0.47&0.27\end{bmatrix},\qquad
    \mathbf{P}_2^-
    \approx\begin{bmatrix}5.80&0.74\\0.74&0.28\end{bmatrix}.
    \end{aligned}$$

    短时静默期间波束沿用外推方向；单帧波束转角上限应按最大物理角速度与帧移之积 $\omega_{\max}\Delta t$ 整定，而不应脱离帧率硬写固定的“3°～5°/帧”。

2. **数据关联二选一**：两条轨迹（A 在 $20^\circ$、B 在 $60^\circ$），收到观测 $\{22^\circ,58^\circ\}$，JPDA 与最近邻如何处理？再混入一个 $19^\circ$ 假峰，比较两者差异。

    **参考答案**：无杂波时两者都将 $22^\circ$ 配 A、$58^\circ$ 配 B。混入 $19^\circ$ 假峰后，硬最近邻把离 A 仅 $1^\circ$ 的假峰派给 A 而丢弃真观测 $22^\circ$；JPDA 枚举全部一对一合法事件，用 $19^\circ$、$22^\circ$ 与漏检条件的概率加权更新 A。若杂波强度 $\kappa$ 标定过低，JPDA 同样会偏向更近的 $19^\circ$，软关联不能替代合理的 $p_D$ 与 $\kappa$ 标定（见 [Fortmann 等 1983](https://doi.org/10.1109/JOE.1983.1145560)）。

3. **PHD＋OSPA**：某帧从 PHD 强度提取出 $28^\circ$ 与 $-40^\circ$ 两个目标，真值为 $25^\circ$ 处一人。人数估对了吗？取 $p=1,c=10^\circ$ 计算 OSPA。

    **参考答案**：多估了 $1$ 个虚警目标。最优配对将 $28^\circ$ 配 $25^\circ$（误差 $3^\circ$），未配对的 $-40^\circ$ 罚 $c=10^\circ$，除以较大基数 $n=2$ 得 $\mathrm{OSPA}=(3^\circ+10^\circ)/2=6.5^\circ$。

4. **VAD 门控＋波束限速**：说话人突然静默 $5$ 帧，追踪仅做预测。第 1 问：WPE、空间噪声协方差与单通道降噪器噪声功率各应怎样更新？第 2 问：$5$ 帧内转角限值及超时后如何处理？

    **参考答案**：静默期延迟缓冲能量过低导致相关矩阵病态时，冻结 WPE 系数更新（刚停声头几帧延迟抽头内仍含混响能量，需综合回归能量与功率下限判断）；确认无目标语音且无双讲时，更新空间噪声协方差与单通道降噪器的噪声功率谱。$5$ 帧累计最大转角约为 $5\omega_{\max}\Delta t$；超出保持门限或预测方差超限时停止外推，冻结波束或退回宽主瓣监听模式。

<a name="sec-9-7"></a>

### 9.7 本章小结

本章从单帧定位的跳变与停顿缺测痛点出发，系统建立了面向麦克风阵列的声源追踪框架：

1. **滤波器的物理基座**：角量新息与均值须尊重圆周拓扑（$\operatorname{wrap}_{180}$ 与相量均值），时间步长以秒显式进入转移与连续白加速度噪声积分，同时警惕仅测方位尺度零空间与高重叠帧相关观测引发的过度自信与真实均方误差劣化。
2. **运动与非线性建模**：室内说话人兼具停顿、走动与转身特征，可按算力在常速度 KF、阻尼 Langevin/Singer 模型、IMM 多模式、EKF/SR-UKF、三维切平面/vMF 球面追踪与粒子滤波（含直接以 SRP-PHAT 为似然的 TBD）之间权衡；IMM、JPDA 与 GM-PHD 的方差合并均由同一条高斯混合均值扩散律（引理 9-1）统一支配。
3. **多目标关联与评测**：多源追踪的核心是交叉解耦与动态人数估计——从匈牙利硬指派、互斥联合事件 JPDA、延迟判决 MHT 到无关联 RFS（PHD/CPHD/LMB）；评测须并行报告无标签集合距离（OSPA/GOSPA）与身份连续性（MOTA/IDSW）。
4. **声学工程闭环**：结合图 22 的 `X0` / `X_wpe` 可选定位抽头、半采样整数生命周期时钟、扬声器残余回声扇区门控、视听外参标定与异构延迟回溯，以及下游波束转向限速与 WPE/噪声更新联动，声源追踪才能在真实会议室与移动设备上稳定交付。

---

> 📄 本篇信息：配图 10 张（另跨章引用第 10 章图 22） ｜ [回首页](00_overview.md)
