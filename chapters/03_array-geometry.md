🌐 **简体中文** ｜ [English](../chapters_en/03_array-geometry.md)

> 第 3 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 2 章](02_basics-signal-model.md) ｜ 下一篇：[第 4 章](04_doa-estimation.md) · 数学预备：[第 0 章关卡 1B](00_math-foundations.md#sec-0-2)

---

## 3. 阵列几何形态、稀疏协同与硬件校准

> **章首导航**
> - **按基础直跳**：**零基础读者**请先花 30 秒实听下方 G03 真实多麦极性反相录音频段，再沿 **1D 线阵与圆环相模 → 一般阶 DMA → 3D 刚性球谐 → 稀疏协同阵 → 失配校准与产线 SOP → 可微阵列几何** 顺序通读；**硬件与音频工程师**可直跳 [§3.2.1 空间混叠宽带打假与 UCA 零点](#sec-3-2-1)、[§3.3 稀疏协同阵](#sec-3-3)、[§3.4 失配标定与产线自检闭环](#sec-3-4) 及 [§3.4.5 可微阵列几何协同设计](#sec-3-4-5)。
> - **三档参考耗时**：速览 **30 分钟**（听 G03 + 抓空间混叠与产线自检闭环）｜ 精读 **85 分钟**（吃透 6 大几何与校准算法公式与手算玩具例）｜ 动手 **120 分钟**（跑通 Toy 03/13/15 与核心习题）。
> - **跨章接力棒**：承接[第 2 章](02_basics-signal-model.md)的导向矢量与空间协方差底座；本章按从 1D 到 3D 再到稀疏、自标定与可微设计的顺序，把阵列几何形态、球谐模态、高阶差分、差分共阵与硬件校准讲透；下一站[第 4 章](04_doa-estimation.md)将在这套坐标与流形底座上展开声源定位与三维语义感知算法。

### 开篇 30 秒真实多麦实听：焊反一颗硅麦，为什么会让整个阵列失灵？

阵列波束全靠各麦克风之间的相位关系配合。调低耳机音量，先对比下面这组 **G03 实测听诊音轨**——取自 LOCATA Task 1 DICIT 阵列原生 $48\ \mathrm{kHz}$ 相邻物理通道，同组共用同一导出增益，数据与许可溯源见[真实音频听诊室 v3 数据说明](../assets/real_audio_clinic_v3/NOTICE.txt)：

| 真实物理试听音频（G03 v3 · 同组共增益） | 实测相对电平 / 高频指标 | 直观听感与物理机理 |
|---|---:|---|
| 1. [真实相邻双麦正常同相叠加](../assets/real_audio_clinic_v3/audio/g03_real_2mic_normal.wav) | **`0.00 dB`**（RMS `-16.43 dBFS`） | 相邻物理通道经盲时延对齐后同相叠加，直达人声饱满清晰 |
| 2. [单路硬件极性反相叠加](../assets/real_audio_clinic_v3/audio/g03_real_2mic_polarity_flip.wav) | **`-8.41 dB`**（RMS `-24.84 dBFS`） | 仅反接一路 PDM 时钟沿或差分线，直达声相消暴跌 `-8.41 dB`，只剩空洞的真实房间散射混响 |
| 3. [半采样两点线性插值](../assets/real_audio_clinic_v3/audio/g03_linear_interp_half.wav) | 4–7.5 kHz **`-6.53 dB`** | 粗略线性插值引入 $\cos(\pi f/f_s)$ 低通滚降，真实唇齿音明显发闷 |
| 4. [31 抽头加窗 Sinc 半采样插值](../assets/real_audio_clinic_v3/audio/g03_sinc31_interp_half.wav) | 4–7.5 kHz **`-0.02 dB`** | 精确分数延迟滤波保持全频带清脆，高频几乎零衰减 |

![真实相邻双麦正常同相叠加波形与语谱](../assets/real_audio_clinic_v3/plots/g03_real_2mic_normal.webp)

![单路硬件极性反相叠加波形与语谱](../assets/real_audio_clinic_v3/plots/g03_real_2mic_polarity_flip.webp)

对照两张真实波形与语谱图可以看出关键物理细节：在理想无混响自由场里，两路反相叠加会把人声抹平到近乎无声（可对照原归档自由场对照音频：[反相直加 `-32.42 dB`](../assets/real_audio_clinic/audio/g03_polarity_flip_disaster.wav) 与 [校正后 `0.00 dB`](../assets/real_audio_clinic/audio/g03_polarity_fixed.wav)，口径见[听诊室归档说明](../assets/real_audio_clinic/NOTICE.txt)）；但在真实房间物理录音中，由于两麦接收到的墙面散射尾并不完全相干，反相叠加后直达声猛跌 **`-8.41 dB`**，留下发虚发空的混响残余，既毁掉听感也拉崩后端语音识别。

怎样在出厂前一键揪出这种极性反相与低频漏气故障？本章末尾 [§3.4.4 产线一键自检 SOP](#sec-3-4-4) 将给出完整的三关检测公式与可执行代码，与这里的开篇故障形成首尾闭环。全章围绕六大核心算法展开：经典几何与圆阵相模、一般阶差分阵、3D 刚性球谐、稀疏差分共阵、硬件失配与无锚自标定，以及面向终端形态的可微阵列几何协同设计。

<a name="sec-3-1"></a>

### 3.1 形态总览与全书统一三维坐标系

![图8 常见麦克风阵列几何形态](../figures/fig08_geometries.png)

图 8 汇总了工业界与研究中最常见的八种几何构型：`(a)/(b)` 同一对双麦基线按来波方向分为**端射（endfire）**与**正横（broadside）**两种工作态；`(c)` 4 麦均匀线阵（ULA）把孔径集中到单轴；`(d)` 4 麦方阵与 `(e)` 6+1 麦均匀圆阵（UCA）展开二维水平面覆盖；`(f)` 32 麦斐波那契球阵铺满三维空间；`(g)` 12 麦对数螺旋阵用非周期排布打散周期栅瓣；`(h)` 分布式非规则阵靠米级跨度换取空间分集，但须解决跨设备时钟同步。

先澄清一个常见误解：**把全向麦克风摆成线阵或圆阵后，硬件本身并不会自动长出波束主瓣**。几何位置只决定了声波在各通道留下的到达时差，真正的指向主瓣与零陷是由后端加权算法合成出来的。下表给出六类主流几何的快速选型参照：

| 形态 | 几何覆盖 | 核心优势 | 主要局限 | 典型载体 |
|---|---|---|---|---|
| **均匀线阵（ULA）** | 单侧一维 $\pm90^\circ$ | 同麦数同间距下单轴孔径最大，具平移不变性 | 存在绕轴锥面模糊；靠近端射测角误差急剧放大 | 条形音箱、电视条 |
| **均匀圆阵（UCA）** | 水平 $360^\circ$ | 水平各方位投影孔径均衡，无端射死角 | 单层共面存在上下半空间镜像歧义；空心圆阵有贝塞尔零点 | 智能音箱、圆盘会议麦 |
| **方阵／平面阵** | 单侧半空间 | 两条正交基线可联合估计方位角与俯仰角 | 阵列平面两侧对称方向时延相同 | 墙面或屏幕嵌入式终端 |
| **球阵（刚性／开放）** | 全空间 $4\pi$ | 三维各方向灵敏度均匀，可直接展开球谐模式 | 体积与成本高；开放球存在球贝塞尔零陷 | 机器人听觉头、声学相机 |
| **螺旋／非周期阵** | 视是否共面定 | 短长基线兼顾宽带，非周期布局打散周期栅瓣 | 无平移不变结构，需按频带核查全视场歧义 | 声学成像相机 |
| **分布式／非规则阵** | 视三维张角定 | 米级跨度提供高空间分集与近场三维能力 | 各节点晶振漂移与路径损耗悬殊，依赖同步标定 | 多节点会议室、机器人网 |

<a name="sec-3-1-1"></a>

#### 3.1.1 从三维坐标到导向矢量与四套坐标系对照

遵循全书 **N1 符号规范**，本章物理麦克风编号统一采用 **1 起点 $m=1,2,\dots,M$**，以**麦 1**（坐标 $\vec r_1$）为默认参考阵元；仅在等比求和、圆环极角循环或整数格点坐标差时，显式改用 0 起点循环下标 $i,j=0,\dots,M-1$。沿 $+x$ 轴排列的均匀线阵坐标写作 $\vec r_m=((m-1)d,0,0)^\top$，半径为 $r$ 的 $M$ 麦水平均匀圆阵坐标写作 $\vec r_m=(r\cos\alpha_i,r\sin\alpha_i,0)^\top$，其中 $i=m-1$、极坐标位置角 $\alpha_i=2\pi i/M$，相邻弦长为 $2r\sin(\pi/M)$。

约定水平方位角 $\theta$ 从 $+y$ 顺时针朝 $+x$ 为正、俯仰角 $\phi_{\mathrm{el}}$ 从水平面朝 $+z$ 为正，将三维声源方向角 $(\theta,\phi_{\mathrm{el}})$ 拆解为单位方向向量 $\vec u$，则任意三维阵列的相对传播时延 $\tau_{m1}=t_m-t_1$ 与自由场远场正指数导向矢量第 $m$ 个分量统一由内积给出：

$$\begin{aligned}
\vec u&=\begin{bmatrix}
\sin\theta\cos\phi_{\mathrm{el}}\\
\cos\theta\cos\phi_{\mathrm{el}}\\
\sin\phi_{\mathrm{el}}
\end{bmatrix},\\
\tau_{m1}&=-\frac{(\vec r_m-\vec r_1)^\top\vec u}{c},\\
a_m(f,\vec u)&=e^{-\mathrm{j}2\pi f\tau_{m1}}
=e^{+\mathrm{j}\kappa(\vec r_m-\vec r_1)^\top\vec u}.
\end{aligned}\tag{3-1}$$

参考麦 1 恒有 $\tau_{11}=0$、$a_1=1$，波数写作 $\kappa=2\pi f/c$。把空间中每个方向 $\vec u$ 对应的导向矢量 $\vec a(f,\vec u)$ 汇集起来，就是**阵列流形（array manifold）**——可以把它直接想成一张“**方向 → 多麦复数相位指纹**”的查找表。整座阵列做刚体平移不改变 $\vec r_m-\vec r_1$，改选参考麦也仅乘以公共相位因子。

加载实测 HRTF 或球阵校准数据时，最容易撞车的是坐标系原点与正负号差异。下图为全书唯一权威的四套三维空间坐标系对照图（窄屏可[查看原图](../figures/fig138_unified_3d_coordinates.png)）：

![图138 全书四套三维空间坐标系与角度正负号统一对照](../figures/fig138_unified_3d_coordinates.png)

读图 138 牢记三条换算规则（完整旋转矩阵见[附录 C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1)）：

- **1D 线阵与 2D 水平角**：图 `(a)/(b)` 明确采用 1-based `M1–M4` 阵元编号与 $\tau_{m1}=-(\vec r_m-\vec r_1)^\top\vec u/c$；本书顺时针方位角 $\theta$ 与常见数学逆时针极角 $\varphi$ 满足互补 $\varphi=90^\circ-\theta\pmod{360^\circ}$；
- **3D 球谐余纬角 $\vartheta$**：图 `(c)` 中天顶 $+z$ 对应 $\vartheta=0^\circ$、水平赤道对应 $\vartheta=90^\circ$，与仰角互余 $\vartheta=90^\circ-\phi_{\mathrm{el}}$；误把仰角 $0^\circ$ 直接传进余纬角接口会把整圈水平面坍缩到头顶；
- **AES69（SOFA）头坐标**：图 `(d)` 中 SOFA 从正前 $+x_H$ 朝正左 $+y_H$ 逆时针量角，满足 $\varphi_H=-\theta$、俯仰角 $\beta=\phi_{\mathrm{el}}=90^\circ-\vartheta$、$\vec u_H=[u_y,-u_x,u_z]^\top$。

| 物理方位 | 本书 $(\theta,\phi_{\mathrm{el}})$ | 球谐余纬角 $\vartheta$ | SOFA $(\varphi_H,\beta)$ | SOFA 笛卡尔 $(x_H,y_H,z_H)$ |
|---|---|---|---|---|
| 水平正前 | $0^\circ,\ 0^\circ$ | $90^\circ$ | $0^\circ,\ 0^\circ$ | $(1, 0, 0)$ |
| 水平正右 | $+90^\circ,\ 0^\circ$ | $90^\circ$ | $-90^\circ,\ 0^\circ$ | $(0, -1, 0)$ |
| 水平正左 | $-90^\circ,\ 0^\circ$ | $90^\circ$ | $+90^\circ,\ 0^\circ$ | $(0, 1, 0)$ |
| 水平正后 | $\pm 180^\circ,\ 0^\circ$ | $90^\circ$ | $180^\circ,\ 0^\circ$ | $(-1, 0, 0)$ |
| 头顶正上 | 任意, $+90^\circ$ | $0^\circ$ | $0^\circ,\ +90^\circ$ | $(0, 0, 1)$ |
| 右前 $30^\circ$、仰 $+30^\circ$ | $+30^\circ,\ +30^\circ$ | $60^\circ$ | $-30^\circ,\ +30^\circ$ | $(0.75, -0.4330, 0.5)$ |

<a name="sec-3-2"></a>

### 3.2 经典几何波束图、一般阶差分阵与 3D 刚性球谐

本节把几何声学的三大经典支柱彻底展开：先吃透 **算法 3.1（ULA / 平面矩阵 / Vogel 螺旋阵与 UCA 相模变换）** 的空间混叠与贝塞尔零点陷阱，再剖析 **算法 3.3（一般 $N$ 阶差分阵 DMA）** 如何在极小孔径下换取指向性却直面 $(\kappa d)^{-2N}$ 白噪红线，最后推进到 **算法 3.2（2D 基线秩与 3D 刚性球形阵列）** 讲透刚性球壳为何能彻底消灭开放球零点。

<a name="sec-3-2-1"></a>

#### 3.2.1 算法 3.1：经典几何（ULA / UCA / 平面矩阵 / Vogel 螺旋阵）波束图与空间混叠

**物理直觉**：麦克风阵列把连续的声场按空间位置离散采样。间距越宽、孔径越大，主瓣越尖；可一旦间距越过半波长，不同方向波前在阵元上会采出完全相同的相位指纹，生出假主瓣（栅瓣）。打破周期排布（如 Vogel 螺旋阵）或跨频平均投票，是工程上压制空间混叠的两把利器；而在圆环阵列上，把通道观测变换到圆谐模态空间后，还会冒出另一类陷阱——径向贝塞尔零点导致的特定频率“失明”。

##### 1. 均匀线阵（ULA）波束图、空间采样定理与栅瓣精确位置

设 $M$ 只麦克风沿 $+x$ 轴等距排列（间距 $d$，0 起点循环索引 $i=0,\dots,M-1$ 对应物理麦 $m=i+1$），相邻两麦残余相位差为 $\psi=\frac{2\pi d}{\lambda}(\sin\theta-\sin\theta_0)$。对有限等比级数 $\sum_{i=0}^{M-1}e^{\mathrm{j}i\psi}$ 求和并提半角因子 $e^{\mathrm{j}(M-1)\psi/2}$，得到等权 DSB 幅度响应（离散狄利克雷核）与正横窄主瓣半功率宽度近似：

$$\begin{aligned}
\bigl|B(f,\theta;\theta_0)\bigr|
&=\left|\frac{\sin(M\psi/2)}{M\sin(\psi/2)}\right|
\quad(\psi\neq 2q\pi),\\
\mathrm{HPBW}&\approx\frac{0.886\,\lambda}{Md}.
\end{aligned}\tag{3-2}$$

当且仅当 $\psi = 2q\pi$（$q\in\mathbb Z\setminus\{0\}$）时，分子分母同时归零，极限幅度重新冲回 $1$（$0\ \mathrm{dB}$），形成**栅瓣（grating lobe）**。由此直接解出栅瓣精确位置公式与全视场无混叠的**空间采样定理**：

$$\begin{aligned}
\sin\theta_g&=\sin\theta_0 + q\,\frac{\lambda}{d}
\qquad(q\in\mathbb Z\setminus\{0\},\ |\sin\theta_g|\le 1),\\
d&\le\frac{\lambda_{\min}}{2}=\frac{c}{2f_{\max}}
\quad\Longleftrightarrow\quad
f_{\mathrm{alias}}=\frac{c}{2d}.
\end{aligned}\tag{3-3}$$

式(3-3)把两个边界交代清楚：当阵元瞄准正横 $\theta_0=0^\circ$ 时，栅瓣要到 $d\ge\lambda$ 才跨进 $[-90^\circ,+90^\circ]$；但若波束需要扫到端射 $\theta_0=\pm 90^\circ$，只要 $d>\lambda/2$，反侧边界就会立刻切入 $q=\mp 1$ 阶栅瓣。因此全视场无栅瓣的硬底线是 $d\le\lambda_{\min}/2$。

![图188：均匀线阵波束方向图全景解剖（8 麦，d=λ/2，瞄准 0°）](../figures/fig188_ula_beampattern_anatomy.png)

读图 188（窄屏可[查看原图](../figures/fig188_ula_beampattern_anatomy.png)）抓住四个刻度：正中绿色区域是瞄准目标的 **主瓣（$0\ \mathrm{dB}$）**，两侧跌至 $-3\ \mathrm{dB}$ 处测得 **半功率波束宽 $\mathrm{HPBW}=12.8^\circ$**；主瓣左右紧挨天然零陷（$\pm 14.5^\circ,\pm 30^\circ$）；而 **第一旁瓣仍高达 $-12.8\ \mathrm{dB}$**，旁侧强干扰会从这里漏入。

**算例 3-1（4 麦紧凑 ULA 主瓣宽度检查）**：取 $M=4$、$d=3\ \mathrm{cm}$（物理跨度 $9\ \mathrm{cm}$，狄利克雷尺度 $Md=12\ \mathrm{cm}$）、瞄准正横 $0^\circ$：

- **在 $1\ \mathrm{kHz}$（近似式彻底失效）**：$\lambda=0.343\ \mathrm{m}$，硬套式(3-2)会算出无意义的 $145.1^\circ$；代入精确狄利克雷核，扫到端射 $90^\circ$ 时增益仅跌到 $|B(90^\circ)|\approx 0.8208$（$-1.72\ \mathrm{dB}$），整个可视域**不存在半功率交点**；
- **在 $8\ \mathrm{kHz}$（主瓣变窄，但须查栅瓣）**：$\lambda=4.29\ \mathrm{cm}$，式(3-2)给出 $18.14^\circ$，精确求根为 **$18.73^\circ$**。此时 $d/\lambda\approx 0.700$，瞄准正横 $0^\circ$ 尚无栅瓣，但一旦转向 $\theta_0=60^\circ$，式(3-3)取 $q=-1$ 立刻在 $\theta_g=\arcsin(\sin 60^\circ - 1/0.700)\approx -34.27^\circ$ 处冒出一座 $0\ \mathrm{dB}$ 栅瓣。

---

**灵魂门槛 2：4 cm 音箱在 4.3 kHz 以上就会混叠，为什么 16 kHz 语音没当场崩掉？**

常见桌面音箱与条形阵列的麦克风间距约 $d=4\ \mathrm{cm}$，按式(3-3)算出 $f_{\mathrm{alias}}=c/(2d)\approx 4.29\ \mathrm{kHz}$；可主流语音前端全是 $16\ \mathrm{kHz}$ 采样（覆盖到 $8\ \mathrm{kHz}$）。为什么 $4.3$～$8\ \mathrm{kHz}$ 没有把定位和语音识别搞崩？答案分两步拆开：

**第一步（单频为什么会冒出 0 dB 假影）**：代入 $d=0.04\ \mathrm{m}$、$f=8.575\ \mathrm{kHz}$，声波波长恰等于麦距 $\lambda = 0.04\ \mathrm{m} = d$。来自正横 $\theta=0^\circ$ 的波前同时击中各麦，相邻相位差 $\psi = 0$；来自端射 $\theta=+90^\circ$ 的波前相邻相位差 $\psi = 2\pi$，刚好转满一整圈，与 $0^\circ$ 的相位指纹完全重合（图 93）。

![图93：空间混叠机理与均匀线阵栅瓣图谱](../figures/fig93_spatial_aliasing_grating.png)

**第二步（宽带语音靠“真身不动、假影乱跑”多频投票打假）**：真实人声横跨几百赫兹到 $8\ \mathrm{kHz}$。由式(3-3) $\sin\theta_g = \sin\theta_{\mathrm{true}} - c/(f d)$ 可见，**真声源角度 $\theta_{\mathrm{true}}$ 不随频率变化，但假影角度 $\theta_g$ 死死绑着频率 $f$ 四处滑动**。读图 189（$8$ 麦、$d=4\ \mathrm{cm}$、真声源 $+30^\circ$，窄屏可[查看原图](../figures/fig189_wideband_grating_lobe_voting.png)）：在 $6,7,8\ \mathrm{kHz}$ 各自冒出的 $0\ \mathrm{dB}$ 假峰分别落在 $-68.3^\circ,-46.5^\circ,-34.9^\circ$；做四频功率平均后，真峰稳守 **`0.0 dB`**，而四散的假影互相拆台，最强假峰被踩低至 **`-5.6 dB`**（实测 `-5.57 dB`）。再纳入 $0.3$～$3.4\ \mathrm{kHz}$ 无栅瓣主能量带，假峰会压得更低。

![图189：宽带“真身不动、假影乱跑”叠加打假（8 麦，d=4 cm，真声源 +30°）](../figures/fig189_wideband_grating_lobe_voting.png)

**10 行宽带三频打假 Python 微代码**（对比 $d=12\ \mathrm{cm}$ 在单频 `4 kHz` 冒出 `0 dB` 假峰与 `2.6 / 3.3 / 4.0 kHz` 三频平均打假）：

```python
import numpy as np
grid = np.linspace(-90, 90, 361); idx = np.arange(4)
def scan(freqs, d=0.12, true_deg=30.0):
    p = np.zeros_like(grid)
    for f in freqs:
        a = np.exp(+1j*2*np.pi*f*d/343*idx*np.sin(np.deg2rad(true_deg)))
        A = np.exp(+1j*2*np.pi*f*d/343*idx[:, None]*np.sin(np.deg2rad(grid))[None, :])
        p += np.abs((a.conj() @ A) / 4) ** 2
    return 10 * np.log10(np.maximum(p / len(freqs), 1e-12))
for name, fs in [("单频 4kHz", (4000,)), ("三频打假", (2600, 3300, 4000))]:
    s = scan(fs); fmax = np.max(s[np.abs(grid - 30) > 12])
    print(f"{name}: 真峰 +30° = {s[240]:+.2f} dB, 最强假峰 = {fmax:+.2f} dB")
```

**端射灵敏度退化（算例 3-2）**：对有向时差 $\tau_{12}=(d/c)\sin\theta$ 求导反解小误差近似：

$$\begin{aligned}
\frac{\mathrm{d}\tau_{12}}{\mathrm{d}\theta}
&=\frac{d}{c}\cos\theta, &
\delta\theta&\approx\frac{c\,\delta\tau_{12}}{d\cos\theta}.
\end{aligned}\tag{3-4}$$

取 $d=4\ \mathrm{cm}$、$c=343\ \mathrm{m/s}$、亚采样时延误差 $\delta\tau_{12}=10\ \mu\mathrm{s}$（最大物理时延 $\tau_{\max}=d/c\approx 116.62\ \mu\mathrm{s}$）：正横 $\theta=0^\circ$ 时角度偏差仅 **$4.91^\circ$**（精确反算 $4.92^\circ$）；到近端射 $\theta=85^\circ$（真实时差 $116.17\ \mu\mathrm{s}$），$-10\ \mu\mathrm{s}$ 误差令精确反算偏至 $65.57^\circ$（偏差暴涨至 **$19.4^\circ$**），而 $+10\ \mu\mathrm{s}$ 误差使观测时差 $126.17\ \mu\mathrm{s}>\tau_{\max}$，直接跳出反正弦 $[-1,1]$ 实数域（完整四组核对见 [E03-02](#e03-02)，曲线见图 139(b)）。

##### 2. 平面矩形阵与 Vogel 黄金角螺旋阵

将 $M_x\times M_y$ 只麦克风排成间距 $(d_x,d_y)$ 的二维平面矩形阵时，由位置向量可分离性 $\vec r_{m_x,m_y}^\top\vec u=(m_x-1)d_x u_x+(m_y-1)d_y u_y$，二维波束响应精确分解为两轴 ULA 响应之积；然而规则网格在高频仍会出现二维周期栅瓣。声学成像相机（如 64 麦阵）通常采用 **Vogel 黄金角螺旋阵**，利用无理数黄金角 $\theta_{\mathrm{gold}}=\pi(3-\sqrt{5})\approx 137.508^\circ$ 使阵元间距覆盖连续尺度且互不成简单整数比，彻底打散周期栅瓣：

$$\begin{aligned}
B_{\mathrm{rect}}(u_x,u_y)&=B_x(u_x)\,B_y(u_y),\\
r_m&=R\sqrt{\frac{m}{M}},\qquad
\alpha_m=\pi m\bigl(3-\sqrt{5}\bigr)
\qquad(m=1,\dots,M).
\end{aligned}\tag{3-5}$$

在 `micro_toys/toy13_acoustic_imaging_clean_sc.py` 的 64 麦 $R=0.25\ \mathrm{m}$、$6\ \mathrm{kHz}$ 实测中，把规则等角排布换成式(3-5)的 Vogel 黄金角螺旋阵后，点扩散函数的主旁瓣比（PSLR）从 `4.4 dB` 跃升至 **`21.3 dB`**，直接压扁周期伪峰。

##### 3. UCA 模态空间（相模变换）与 $J_n(\kappa r)$ 贝塞尔零点陷阱

把 $M$ 只麦克风均匀排在半径 $r$ 的圆周上（极角 $\alpha_i=2\pi i/M$，$i=m-1$），水平来波方向 $\theta$ 对应的导向矢量由 **Jacobi-Anger 恒等式**展开为无穷阶圆谐（相位模式）级数。对 $M$ 路观测施加 $n$ 阶圆谐空间 DFT 权重 $w_{n,i}=\frac{1}{M}e^{+\mathrm{j}n\alpha_i}$，利用离散单位根正交性 $\frac{1}{M}\sum_{i=0}^{M-1}e^{\mathrm{j}(q-n)\alpha_i}=\sum_{p\in\mathbb Z}\delta_{q-n,pM}$，得到第 $n$ 阶激发相位模式 $b_n(\theta)$：

$$\begin{aligned}
a_{i+1}(\theta)&=e^{+\mathrm{j}\kappa r\cos(\theta-\alpha_i)}
=\sum_{q=-\infty}^{\infty}\mathrm{j}^q J_q(\kappa r)\,e^{\mathrm{j}q(\theta-\alpha_i)},\\
b_n(\theta)&=\underbrace{\mathrm{j}^n J_n(\kappa r)\,e^{\mathrm{j}n\theta}}_{\text{期望主模式}}
+\underbrace{\sum_{p\neq 0}\mathrm{j}^{n+pM}J_{n+pM}(\kappa r)\,e^{\mathrm{j}(n+pM)\theta}}_{\text{空间采样高阶混叠项}}.
\end{aligned}\tag{3-6}$$

因为第一类柱贝塞尔函数在 $|q|>\kappa r$ 时超指数衰减，主模式有效最高阶数约 $N_{\mathrm{eff}}\approx\lceil\kappa r\rceil$；要压制 $p=\pm 1$ 混叠，无混叠最大阶数满足 $N_{\max}=\lfloor(M-1)/2\rfloor$（偶数 $M$ 时 $\pm M/2$ 阶重合驻波化，故 $M=6$ 圆阵 $N_{\max}=2$，$M=7$ 圆阵 $N_{\max}=3$）。

**为什么空心圆阵在高频某些频率会突然“失明”？** 观察式(3-6)主模式幅度系数 $|J_n(\kappa r)|$：它在每一个柱贝塞尔零点 $J_n(\kappa r)=0$ 处精确归零！例如全向 $0$ 阶模式 $J_0(\kappa r)$ 在第一零点 $\kappa r\approx 2.4048$ 处完全相消（声音绕圆周半圈反相抵消），偶极 $1$ 阶模式 $J_1(\kappa r)$ 在 $\kappa r\approx 3.8317$ 处归零。若直接除以 $\mathrm{j}^n J_n(\kappa r)$ 做相位模式均衡，零点附近的电路白噪会被放大至无穷大。

工程破局有三条路线：① 对各模态施加 **Tikhonov 径向均衡**限幅；② **加第 7 颗中心麦（$6+1$ 构型）**，中心点 $r=0$ 处恒有 $J_0(0)=1$ 永不归零，与外环 $0$ 阶模式做最大比合并；③ 用**同心双环**（两环半径比避开 $J_n$ 公共零点）或改为**实心刚性球/圆柱外壳**（借助边界散射波彻底消除零点，见 §3.2.3）：

$$\begin{aligned}
x_{\mathrm{eq},n}&=\frac{(-\mathrm{j})^n J_n(\kappa r)}{|J_n(\kappa r)|^2+\lambda_{\mathrm{reg}}}\,x_{\mathrm{pm},n},\\
y_0&=\frac{J_0(\kappa r)\,x_{\mathrm{pm},0}+x_{\mathrm{center}}}{J_0^2(\kappa r)+1}.
\end{aligned}\tag{3-7}$$

**算法 3.1 流程图（UCA 相模变换与 6+1 中心麦零点托底）**：

```text
+--------------------+    +--------------------------------------+
| M 麦 UCA 快拍 X_f  | -> | 圆谐空间 DFT 矩阵 F_e: (2N+1) x M    |
| 形状: (M, T)       |    | [F_e]_{n,i} = (1/M)*exp(+j*n*a_i)    |
+--------------------+    +--------------------------------------+
                                              | x_pm: (2N+1, T)
                                              v
+--------------------+    +--------------------------------------+
| 中心麦 x_center    | -> | 径向 Tikhonov 均衡 + n=0 最大比融合  |
| (1, T), J0(0) = 1  |    | 防 J_n(kr)=0 除零, 填平空心圆阵盲区  |
+--------------------+    +--------------------------------------+
                                              | x_eq: (2N+1, T)
                                              v
                          +--------------------------------------+
                          | 类 ULA 相模向量 -> 圆谐波束 / ESPRIT |
                          +--------------------------------------+
```

**算法 3.1 可执行伪代码（UCA 相模变换与中心麦融合）**：

```python
def uca_phase_mode_transform(X_f, f_hz, r_m, M, N_mode=None,
                             reg=1e-2, c=343.0, x_center=None):
    """X_f: complex128 (M, T) 单频 UCA 快拍; 返回均衡相模向量 (2N+1, T)"""
    kr = 2.0 * np.pi * f_hz * r_m / c
    if N_mode is None:
        N_mode = min(int(np.ceil(kr)), (M - 1) // 2)
    modes = np.arange(-N_mode, N_mode + 1)            # 长度 2*N_mode + 1
    alpha = 2.0 * np.pi * np.arange(M) / M            # 0-based 位置角 (M,)
    F_e = np.exp(1j * np.outer(modes, alpha)) / float(M)
    x_pm = F_e @ X_f                                  # 原始圆谐模态 (2N+1, T)

    Jn = bessel_jv(modes, kr)                         # 第一类柱贝塞尔 J_n(kr)
    c_n = (1j ** modes) * Jn
    # Tikhonov 径向均衡: 抑制 J_n(kr)=0 零点处白噪声除零放大
    eq_gain = np.conj(c_n) / (np.abs(c_n) ** 2 + reg)
    x_eq = eq_gain[:, None] * x_pm
    if x_center is not None:                          # 6+1 中心麦托底 n=0 模态
        idx0 = N_mode
        j0 = Jn[idx0]
        x_eq[idx0] = (j0 * x_pm[idx0] + x_center) / (j0 ** 2 + 1.0)
    return x_eq, modes
```

**手算玩具例（6+1 桌面圆阵 $J_0$ 零点救援）**：某常见 $6+1$ 桌面开发板外环半径 $r=4.63\ \mathrm{cm}$（相邻麦距亦为 $4.63\ \mathrm{cm}$）。代入第一零点 $\kappa r = 2.4048$，精确算出外环 $0$ 阶全向模态盲点频率为 $f_{J_0} = \frac{2.4048\times 343}{2\pi\times 0.0463} = \mathbf{2835\ \mathrm{Hz}}$（$2.84\ \mathrm{kHz}$，正好落在人声最敏感的辅音清晰度区！）。纯空心 6 麦环在此频点 $J_0=0$、全向响应归零；按式(3-7)并入中心第 7 麦后，$y_0 = \frac{0\cdot x_{\mathrm{pm},0} + x_{\mathrm{center}}}{0 + 1} = x_{\mathrm{center}}$，无缝接管全向基准，避免 $2.84\ \mathrm{kHz}$ 出现深陷坑。

**失效边界**：① 宽带打假依赖多频能量互补，若强干扰是 $6\ \mathrm{kHz}$ 以上单频啸叫或窄带警报声，栅瓣漏音依然存在；② 当 UCA 高频满足 $\kappa r > M/2$ 时，式(3-6)中 $p=\pm 1$ 混叠项能量快速上升，相位模式不再呈纯范德蒙德结构，圆谐波束旁瓣抬升，需缩小有效孔径或切回空域宽带方法。

**动手实验（Toy 03 真实音频模式与浏览器实验室）**：运行 [Toy 03 空间混叠微玩具](../micro_toys/toy03_spatial_aliasing.py) 的 `--mode real` 直接在真实录音宽带频谱上验证打假效果（`12 cm` 间距单频 `4 kHz` 冒出 `0.0 dB` 假峰，切真实宽带后真假峰差拉回 `+3.71 dB`），也可在[四麦交互实验室](../assets/readme/lab/array-lab.html)实时拖动滑块观察栅瓣滑移：

```bash
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --mode baseline
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --mode real
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --break wide_spacing
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --verify
```

<a name="sec-3-2-2"></a>

#### 3.2.2 算法 3.3：一般 $N$ 阶差分麦克风阵列（DMA）与白噪声增益红线

**物理直觉**：无线耳机柄与 AR 眼镜镜腿上的麦距往往只有 $d=1$～$1.5\ \mathrm{cm}$，在 $1\ \mathrm{kHz}$ 时还不到波长的二十分之一，等权 DSB 几乎退化成全向球。**差分麦克风阵列（DMA）**通过测量声压的空间一阶乃至 $N$ 阶差分（近似各阶空间导数 $\partial^N p/\partial x^N$），在极小孔径内即可“挤”出与频率无关的心形、超心形或高阶尖锐波束——代价是低频目标信号按 $(\kappa d)^N$ 急剧衰减，而独立电路底噪却因相减反向叠加，引发白噪声增益（WNG）按 $(\kappa d)^{-2N}$ 陡峭暴跌。

##### 1. 一阶端射差分与单位圆弦长几何（算例 3-3）

直接把前麦 $x_1$ 与后麦 $x_2$ 相减 $x_1(t)-x_2(t)$ 因前后对称只能得到“8 字形”（三档增益对比见 [E03-05](#e03-05)）。给后麦串入等于麦间传播时间 $\tau_0=d/c$ 的电延迟后再相减，即可精准抵消正后方来声并得到一阶心形：

$$\begin{aligned}
y(t)&=x_1(t)-x_2(t-d/c),\\
Y(f)&=X_1(f)-e^{-\mathrm{j}2\pi fd/c}X_2(f).
\end{aligned}\tag{3-8}$$

![图190：一阶差分麦（DMA）单位圆弦长几何与四种经典指向图对照](../figures/fig190_dma_cardioid_figure8.png)

读图 190（窄屏可[查看原图](../figures/fig190_dma_cardioid_figure8.png)）：左图 `(a)` 中相减响应模长 $|1-e^{\mathrm{j}\psi}|$ 正好是单位圆上点 $(1,0)$ 到 $e^{\mathrm{j}\psi}$ 的**绿线弦长**，当电延迟补平声学延迟使 $\psi=0$ 时弦长归零形成零陷。调节电延迟比例 $\alpha$，一阶方向图 $B(\theta)=\alpha+(1-\alpha)\cos\theta$ 可在**全向（$\alpha=1$）、8 字形（$\alpha=0$）、心形（$\alpha=0.5$，零陷 $180^\circ$）与超指向心形（$\alpha=0.25$，零陷 $\pm 109.5^\circ$）**之间连续切换（一阶超心形 $\alpha\approx 0.366$，零陷 $\pm 125.3^\circ$）。

**算例 3-3（$1\ \mathrm{cm}$ 双麦端射心形五步手算）**：取 $d=1\ \mathrm{cm}$、$c=343\ \mathrm{m/s}$、$f=1\ \mathrm{kHz}$：

1. **单程时延与相角**：$\Delta\tau=d/c\approx 29.15\ \mu\mathrm{s}$，单程相角 $\phi_{\mathrm d}=\kappa d\approx 0.1832\ \mathrm{rad}\approx 10.50^\circ$。
2. **正后方（$180^\circ$）精确零陷**：后方来声先到后麦、晚 $\Delta\tau$ 到前麦，后麦再经电延迟 $\Delta\tau$ 后两路重合相消。
3. **正前方（$0^\circ$）弦长损耗**：前方来声使后麦累计滞后 $2\phi_{\mathrm d}\approx 21.0^\circ$，幅值 $|1-e^{-\mathrm{j}2\phi_{\mathrm d}}|=2\sin\phi_{\mathrm d}\approx 0.3643$，跌落 **$-8.77\ \mathrm{dB}$**。
4. **独立底噪代价**：两路独立等方差噪声相减时功率相加（$(-1)^2=+1$）涨 $+3.01\ \mathrm{dB}$，合计 $\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}(2\sin^2\phi_{\mathrm d})\approx\mathbf{-11.78\ \mathrm{dB}}$（电路噪底功率抬升 $15.07$ 倍）。
5. **$1\%$ 增益失配后果**：后麦高 $1\%$（$1.01$）时，后方残差幅度 $0.01$（$-40\ \mathrm{dB}$），除以失配前方响应 $0.3663$ 后，归一化零陷立刻从 $-\infty\ \mathrm{dB}$ 填浅至 **$-31.28\ \mathrm{dB}$**（试听见 [E03-12](#e03-12)）。

##### 2. 一般 $N$ 阶端射 DMA 与 2D 圆形可转向 $N$ 阶 Jacobi-Anger 构造

将一阶推广到一般 $N$ 阶（Elko 2000；Benesty 与 Chen 2012）有两种互补结构：

- **级联与最小范数端射 $N$ 阶 DMA**：将 $N$ 个一阶差分器级联，或直接用 $M\ge N+1$ 麦紧密线阵在端射目标 $0^\circ$ 约束无失真、在 $N$ 个指定方向 $\theta_1,\dots,\theta_N$ 置零陷。令导向矩阵 $\mathbf A(f)=[\vec a(f,0),\vec a(f,\theta_1),\dots,\vec a(f,\theta_N)]\in\mathbb C^{M\times(N+1)}$，当 $M>N+1$ 时取**最小范数正则解**（最大化 WNG 并用对角加载 $\delta_{\mathrm{dl}}$ 护底）：

$$\begin{aligned}
\mathbf A^H(f)\,\vec w(f)&=\vec e_1=[1,0,\dots,0]^\top,\\
\vec w_{\mathrm{MN}}(f)&=\mathbf A(f)\bigl(\mathbf A^H(f)\mathbf A(f)+\delta_{\mathrm{dl}}\mathbf I_{N+1}\bigr)^{-1}\vec e_1.
\end{aligned}\tag{3-9}$$

- **任意指向 $\theta_0$ 的 2D 圆形可转向 $N$ 阶 DMA**：线性 DMA 仅在端射 $\theta_0\in\{0^\circ,180^\circ\}$ 保持高指向。把 $M\ge 2N+1$ 麦摆成小半径 $r$ 圆阵，将目标 $N$ 阶对称波束图作圆谐展开 $\mathcal B_N(\theta-\theta_0)=\sum_{n=-N}^{N}c_n e^{\mathrm{j}n(\theta-\theta_0)}$（例如心形 $c_0=1/2,\ c_{\pm 1}=1/4$），与式(3-6) Jacobi-Anger 展开逐阶匹配系数，结合波束定义 $B(\theta)=\vec w^H(f)\vec a(f,\theta)$ 得到关于**共轭权重 $\vec w^*(f)$** 的线性方程与最小范数解（注意外层共轭不可漏写，否则指向角镜像反转）：

$$\begin{aligned}
\mathbf\Psi(f)\,\vec w^*(f)&=\vec b(\theta_0),\\
[\mathbf\Psi]_{n,m}&=\mathrm{j}^n J_n(\kappa r)\,e^{-\mathrm{j}n\alpha_{m-1}},
\qquad [\vec b(\theta_0)]_n=c_n e^{-\mathrm{j}n\theta_0},\\
\vec w(f)&=\Bigl[\mathbf\Psi^H\bigl(\mathbf\Psi\mathbf\Psi^H+\varepsilon_{\mathrm{dl}}\mathbf I_{2N+1}\bigr)^{-1}\vec b(\theta_0)\Bigr]^*.
\end{aligned}\tag{3-10}$$

**算法 3.3 流程图（2D 圆形可转向 $N$ 阶 DMA 与 WNG 自适应加载闭环）**：

```text
+--------------------------+    +----------------------------------+
| 目标角 θ0 + 系数 c_{-N..N}| -> | 构造目标向量 b(θ0): (2N+1,)      |
+--------------------------+    +----------------------------------+
                                                 |
+--------------------------+    +----------------------------------+
| UCA 角度 α_i, 半径 r, f  | -> | 构造 Jacobi-Anger 矩阵 Ψ(f)      |
+--------------------------+    | 形状: (2N+1) x M (需 M >= 2N+1)  |
                                +----------------------------------+
                                                 |
                                                 v
                                +----------------------------------+
                                | 正则最小范数解 (含外层共轭):     |
                                | w = conj(Ψ^H(ΨΨ^H + δI)^-1 b)    |
                                +----------------------------------+
                                                 |
                                                 v
                                +----------------------------------+
                                | 校验 WNG = 1/||w||^2 >= WNG_min? |
                                | 否->增大 δ 退化; 是->输出权重 w  |
                                +----------------------------------+
```

**算法 3.3 可执行伪代码（可转向圆形 $N$ 阶 DMA 权重设计）**：

```python
def steerable_circular_dma(f_hz, theta0_rad, r_m, M, c_coeffs,
                           wng_min_db=-10.0, c=343.0):
    """c_coeffs: 长度 2N+1 (如一阶心形 [0.25, 0.5, 0.25], 超心形 [0.317, 0.366, 0.317])"""
    N = (len(c_coeffs) - 1) // 2
    assert M >= 2 * N + 1, "需满足 M >= 2N + 1 以无混叠构造 N 阶圆形 DMA"
    modes = np.arange(-N, N + 1)
    alpha = 2.0 * np.pi * np.arange(M) / M
    kr = 2.0 * np.pi * f_hz * r_m / c

    Jn = bessel_jv(modes, kr)
    Psi = ((1j ** modes) * Jn)[:, None] * np.exp(-1j * np.outer(modes, alpha))
    b = np.asarray(c_coeffs, dtype=np.complex128) * np.exp(-1j * modes * theta0_rad)

    wng_min_lin = 10.0 ** (wng_min_db / 10.0)
    delta = 1e-10
    gram = Psi @ Psi.conj().T
    a0 = np.exp(1j * kr * np.cos(theta0_rad - alpha))
    for _ in range(40):
        # 严格解 Ψ w* = b 并保持目标指向 θ0 处单位无失真增益
        w = np.conj(Psi.conj().T @ np.linalg.solve(gram + delta * np.eye(2 * N + 1), b))
        w = w / (np.vdot(w, a0) + 1e-12)
        if 1.0 / np.real(np.vdot(w, w)) >= wng_min_lin:
            break
        delta *= 2.5
    return w
```

**定量手算玩具例（1.5 cm 间距在 300 Hz 下的一阶 vs 二阶 DMA 白噪声暴跌）**：取紧凑穿戴间距 $d=1.5\ \mathrm{cm}$、人声低频 $f=300\ \mathrm{Hz}$、$c=343\ \mathrm{m/s}$，单程电间距相角为 $\kappa d = 2\pi\times 300\times 0.015/343 = \mathbf{0.08243\ \mathrm{rad}}$（仅 $4.72^\circ$）：

| 差分阶数 $N$ | 端射 $0^\circ$ 幅度响应 $\|H(0^\circ)\|$ | 独立底噪功率和 $\sum\|w_m\|^2$ | 实算白噪声增益 $\mathrm{WNG}$ | 均衡拉平后的底噪功率放大倍数 |
|---|---:|---:|---:|---:|
| **一阶心形（$M=2$）** | $2\sin(\kappa d)=0.1647$（`-15.67 dB`） | $1^2+(-1)^2=2$（`+3.01 dB`） | **`-18.68 dB`** | **$73.75$ 倍（由 `-18.68 dB` 换算约 $73.8$ 倍）** |
| **二阶级联心形（$M=3$）** | $(2\sin\kappa d)^2=0.02712$（`-31.33 dB`） | $1^2+(-2)^2+1^2=6$（`+7.78 dB`） | **`-39.12 dB`** | **$8158$ 倍** |

只把差分从一阶升到二阶，在 $300\ \mathrm{Hz}$ 下白噪声增益就再猛跌 **`20.44 dB`**，噪底功率从 $73.75$ 倍（由 `-18.68 dB` 换算约 $73.8$ 倍）飙至 $8158$ 倍，精确印证 $\mathrm{WNG}\propto (\kappa d)^{2N}$、噪底按 $(\kappa d)^{-2N}$ 爆炸的物理红线。更棘手的是，当频域均衡器按 $1/f^N$ 抬升低频时，MEMS 的 $1/f$ 闪烁噪声会被进一步放大，因此在 $f < f_{\mathrm{knee}}$（典型 $250$～$400\ \mathrm{Hz}$）必须用带限正则或增大 $\delta_{\mathrm{dl}}$ 让波束平滑退化回低阶甚至全向，守住 WNG 红线（详见[第 5 章 §5.4.1](05_beamforming.md#sec-5-4-1)）。

**失效边界**：① 仅 $\pm 0.5\ \mathrm{dB}$ / $\pm 2^\circ$ 的通道失配就会把二阶 DMA 的 $-30\ \mathrm{dB}$ 零陷填浅到 $-8\ \mathrm{dB}$；② 当高频越过 $\kappa d = \pi$（$d=1.5\ \mathrm{cm}$ 对应 $11.43\ \mathrm{kHz}$）时，心形零陷反转到正前方，出现严重前后倒置。

<a name="sec-3-2-3"></a>

#### 3.2.3 算法 3.2：二维圆环、基线秩与 3D 刚性球形阵列（Rigid Spherical Array）

**物理直觉**：1D 线阵和双麦差分都只能看清绕阵列轴的一维张角，无法分辨前后与上下。把传感器铺成二维平面仍会留有上下镜像，唯有撑开三维基线秩才能无歧义定位全空间；而一旦把麦克风嵌在实心刚性球壳表面，声波在硬球面激发的正交散射波还能一举填平开放球阵所有球贝塞尔零点。

##### 1. 基线矩阵秩与近共面敏感性

把其余 $M-1$ 只麦相对麦 1 的基线向量 $\vec b_m^\top=(\vec r_m-\vec r_1)^\top$ 叠成 $(M-1)\times 3$ 基线矩阵 $\mathbf G$，式(3-1)化作下方首行线性方程组；对四麦正交近共面阵 $\mathbf G=\operatorname{diag}(d,d,h)$，第三条时差扰动 $\Delta\tau_z$ 引起的无约束法向偏移写作末行：

$$\begin{aligned}
\mathbf G\vec u&=-c\vec\tau,\qquad \|\vec u\|_2=1,\\
\Delta u_{z,\mathrm{lin}}&=-\frac{c\,\Delta\tau_z}{h}.
\end{aligned}\tag{3-11}$$

基线矩阵的秩 $\operatorname{rank}(\mathbf G)$ 就是阵列撑开的独立空间维数（对照图 139 与图 46）：$\operatorname{rank}(\mathbf G)=1$（1D 线阵）留有绕轴**锥面模糊**；$\operatorname{rank}(\mathbf G)=2$（2D 平面阵）留有**上下平面镜像** $u_z=\pm\sqrt{1-u_x^2-u_y^2}$；$\operatorname{rank}(\mathbf G)=3$（3D 非共面阵）唯一锁定三维 $\vec u$。但离面高度 $h$ 不能过薄——如图 46 所示，把 $h$ 从 $40\ \mathrm{mm}$ 压扁到 $0.4\ \mathrm{mm}$ 时，条件数暴涨百倍，$1\ \mu\mathrm{s}$ 时差抖动就会把法向估计甩出 $[-1,1]$ 物理域（复算见 [E03-14](#e03-14)）。

![图139 几何秩不足镜像模糊与端射 1/cosθ 误差放大](../figures/fig139_rank_ambiguity_endfire_error.png)

![图46 近共面布局的无约束线性分量敏感性与镜像时差](../figures/fig46_near_planar_sensitivity.png)

##### 2. 二维六麦圆环精确边界与多频消歧（算例 3-4）

桌面智能音箱常用半径 $r=3.75\ \mathrm{cm}$（直径 $D=7.5\ \mathrm{cm}$）的 6 麦均匀圆环（极角间隔 $60^\circ$，相邻弦长 $d=r=3.75\ \mathrm{cm}$）：

1. **精确水平无混叠边界 $d<\lambda/\sqrt{3}$（$5.28\ \mathrm{kHz}$）**：六边形顶点按 $y$ 坐标分成三层水平线，层距 $d_\perp=\frac{\sqrt{3}}{2}d$，要求 $d_\perp<\lambda/2\iff d<\lambda/\sqrt{3}\approx 0.577\lambda$，得临界混叠频率 **$f_*=c/(\sqrt{3}d)\approx 5280.8\ \mathrm{Hz}$**（对偶格充分性证明见 [Tucker 等，IEEE SPL 2022](https://doi.org/10.1109/LSP.2022.3224834) 与[进阶推导专题](../deep-dives/doa-bf-advanced.md#sec-1-1)）。一般三维阵列完全混叠的充要条件是全部基线相位差同为整圈：

   $$\begin{aligned}
   \frac{(\vec r_m-\vec r_1)^\top(\vec u-\vec v)}{\lambda}&\in\mathbb{Z}
   \qquad(m=2,\dots,M).
   \end{aligned}\tag{3-12}$$

2. **精确圆环波束宽度**：设 0 起点循环索引 $i=0,\dots,M-1$ 对应第 $m=i+1$ 麦，等权圆环波束响应为：

   $$\begin{aligned}
   \vec u_\theta&=(\sin\theta,\cos\theta,0)^\top,\\
   \psi_i&=\kappa\,\vec r_{i+1}^\top(\vec u_\theta-\vec u_{\theta_0}),\\
   B(f,\theta;\theta_0)&=\frac1M\sum_{i=0}^{M-1}e^{\mathrm{j}\psi_i}.
   \end{aligned}\tag{3-13}$$

   二分求根表明：在 $1\ \mathrm{kHz}$（$D/\lambda\approx 0.219$）时精确 $\mathrm{HPBW}=220.23^\circ$，到 $4\ \mathrm{kHz}$（$D/\lambda\approx 0.875$）时主瓣收窄至 **$47.31^\circ$**。连续圆环极限响应趋近零阶柱贝塞尔函数 $J_0$（第一旁瓣约 $-7.90\ \mathrm{dB}$，详见[附录 C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)）。

3. **高于 $5.28\ \mathrm{kHz}$ 的多频相对流形消歧（图 47）**：由于说话人在不同频点的未知复幅度 $\beta$ 各异，每频先用最小二乘消去 $\beta$，只比较真实导向 $\vec a_t$ 与候选导向 $\vec a_c$ 的归一化空间相干模值 $\rho_f$ 与残差能量 $\eta_f$：

   $$\begin{aligned}
   \hat\beta&=\underset{\beta\in\mathbb{C}}{\arg\min}\|\vec a_t-\beta\vec a_c\|_2^2
   =\frac{\vec a_c^H\vec a_t}{\vec a_c^H\vec a_c},\\
   \rho_f&=\frac{|\vec a_c^H\vec a_t|}{\|\vec a_c\|_2\|\vec a_t\|_2},\\
   \eta_f&=\frac{\|\vec a_t-\hat\beta\vec a_c\|_2^2}{\|\vec a_t\|_2^2}=1-\rho_f^2.
   \end{aligned}\tag{3-14}$$

   ![图47 六麦圆环两方向的多频相对流形比较](../figures/fig47_hexagon_multifrequency.png)

   图 47 演示了 $8\ \mathrm{kHz}$ 下关于 $+x$ 轴对称的混叠方向对 $\vec u$（$48.69^\circ$）与 $\vec v$（$131.31^\circ$）：$8\ \mathrm{kHz}$ 虚线在两处同为 $1$，而 $4\ \mathrm{kHz}$ 实线在假方向 $\vec v$ 压低至 $\rho_f^2=1/9\approx 0.111$（$\eta_f=8/9$），干净解开单频歧义（完整手算与倍频反例见 [E03-15](#e03-15)，圆心加第 7 麦辨析见 [E03-08](#e03-08)）。

##### 3. 3D 刚性球形阵列（Rigid Spherical Array）与球谐模态强度 $b_n(\kappa R)$

覆盖全空间 $4\pi$ 立体角时（如 32 麦 Eigenmike em32 声场球阵），设半径 $R$ 的球面上布设 $M$ 只阵元（位于单位球面方向 $\Omega_m$），外部单位平面波从 $\Omega_k$ 入射（Meyer 与 Elko 2002；Rafaely 2015）。球坐标系下将自由场入射波与刚性球面激发的外行散射波同时按 $n$ 阶 $m'$ 次球谐函数 $Y_n^{m'}(\Omega)$ 展开：

- **入射波**：$p_{\mathrm{inc}}(r,\Omega)=\sum_{n=0}^{\infty}\sum_{m'=-n}^{n} 4\pi\mathrm{j}^n j_n(\kappa r)Y_n^{m'*}(\Omega_k)Y_n^{m'}(\Omega)$；
- **散射波**：$p_{\mathrm{scat}}(r,\Omega)=\sum_{n=0}^{\infty}\sum_{m'=-n}^{n} c_{nm'} h_n^{(2)}(\kappa r)Y_n^{m'}(\Omega)$（其中 $h_n^{(2)}=j_n-\mathrm{j}y_n$ 为满足 Sommerfeld 辐射条件的第二类球汉克尔函数）。

在刚性球表面 $r=R$ 处，法向质点振速恒为零，即施加刚性边界条件 $\left.\frac{\partial}{\partial r}(p_{\mathrm{inc}}+p_{\mathrm{scat}})\right|_{r=R}=0$。逐阶匹配径向导数解得散射系数 $c_{nm'}=-4\pi\mathrm{j}^n\frac{j_n'(\kappa R)}{h_n^{(2)\prime}(\kappa R)}Y_n^{m'*}(\Omega_k)$，代回总声压 $p(R,\Omega)=p_{\mathrm{inc}}+p_{\mathrm{scat}}$，并利用球贝塞尔与球汉克尔函数的**朗斯基恒等式** $j_n(x)h_n^{(2)\prime}(x)-j_n'(x)h_n^{(2)}(x)=-\mathrm{j}/x^2$ 化简，由此推导出开放球与刚性球的径向模态强度 $b_n(\kappa R)$：

$$\begin{aligned}
b_n^{\mathrm{open}}(\kappa R)&=4\pi\mathrm{j}^n\,j_n(\kappa R),\\
b_n^{\mathrm{rigid}}(\kappa R)&=4\pi\mathrm{j}^n\left[j_n(\kappa R)-\frac{j_n'(\kappa R)}{h_n^{(2)\prime}(\kappa R)}\,h_n^{(2)}(\kappa R)\right]
=\frac{4\pi\mathrm{j}^{n-1}}{(\kappa R)^2\,h_n^{(2)\prime}(\kappa R)}.
\end{aligned}\tag{3-15}$$

**为何刚性球彻底消除 $j_n(\kappa R)=0$ 零点，又为何低频必须做 Tikhonov 限幅？**

- **高频零点彻底消失**：开放球仅靠 $j_n(\kappa R)$（实驻波），在每个球贝塞尔零点处球面总声压完全相消而失明；刚性球把 $j_n$ 与正交相位的散射项 $y_n$ 耦合成复数 $h_n^{(2)\prime}=j_n'-\mathrm{j}y_n'$，因为实部 $j_n'$ 与虚部 $y_n'$ 的零点交错永不同时为零，且 $|h_n^{(2)\prime}(x)|$ 对所有 $x>0$ 严格有界，保证全频段 $|b_n^{\mathrm{rigid}}(\kappa R)|>0$ 零盲区（详见[附录 C §18.6.3](18_appendix-advanced-math.md#sec-18-6-3) 与[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)）。
- **低频 $1/b_n(\kappa R)$ 噪声爆炸与 Tikhonov 模态均衡**：在低频 $\kappa R\ll n$ 时，$|b_n^{\mathrm{rigid}}(\kappa R)|\propto (\kappa R)^n$ 按高阶幂次急剧衰减。若直接做平面波分解 $a_{nm'}=p_{nm'}/b_n(\kappa R)$，高阶通道的传感器底噪会被 $1/|b_n|$ 放大数万倍！工程上必须用 **Tikhonov 径向均衡滤波器** $d_n(\kappa R)$ 把峰值放大倍数硬锁定在 $G_{\max}$（典型 $15$～$20\ \mathrm{dB}$）：

$$\begin{aligned}
d_n(\kappa R)&=\frac{b_n^*(\kappa R)}{|b_n(\kappa R)|^2+\lambda_{\mathrm{reg}}^2}, &
\lambda_{\mathrm{reg}}&=\frac{1}{2\,G_{\max}}, &
G_{\max}&=10^{G_{\max,\mathrm{dB}}/20}.
\end{aligned}\tag{3-16}$$

由均值不等式 $|b_n|/(|b_n|^2+\lambda_{\mathrm{reg}}^2)\le 1/(2\lambda_{\mathrm{reg}})=G_{\max}$，式(3-16)在全频段严格锁住最大噪声增益上限，同时无混叠提取至 $N_{\mathrm{sh}}$ 阶球谐共需 $M\ge (N_{\mathrm{sh}}+1)^2$ 只均匀求积阵元。

**算法 3.2 流程图（3D 刚性球阵球谐编码与 Tikhonov 平面波分解）**：

```text
+-----------------------+    +-------------------------------------+
| M 麦刚性球阵频谱 P_f  | -> | 球谐正变换: p_nm = Y^H diag(w_m) P_f|
| (M, T), M>=(N_sh+1)^2 |    | ((N_sh+1)^2, T), 球面求积权 w_m     |
+-----------------------+    +-------------------------------------+
                                                |
                                                v
+-----------------------+    +-------------------------------------+
| 模态 b_n(kR) + G_max  | -> | Tikhonov 径向均衡 d_n(kR):          |
| λ_reg = 1 / (2*G_max) |    | d_n = b_n* / (|b_n|^2 + λ_reg^2)    |
+-----------------------+    +-------------------------------------+
                                                | a_nm: ((N+1)^2, T)
                                                v
                             +-------------------------------------+
                             | 平面波分解 / 球谐波束 y(Ω0)=Σw Y a  |
                             +-------------------------------------+
```

**算法 3.2 可执行伪代码（刚性球径向模态与 Tikhonov 球谐编码）**：

```python
def rigid_sphere_bn(n_max, kr):
    """用递推计算 0..n_max 阶刚性球径向模态强度 b_n(kr) (纯 NumPy)"""
    x = max(float(kr), 1e-6)
    j = np.zeros(n_max + 2); y = np.zeros(n_max + 2)
    j[0], j[1] = np.sin(x) / x, np.sin(x) / (x ** 2) - np.cos(x) / x
    y[0], y[1] = -np.cos(x) / x, -np.cos(x) / (x ** 2) - np.sin(x) / x
    for n in range(1, n_max + 1):
        j[n + 1] = (2 * n + 1) / x * j[n] - j[n - 1]
        y[n + 1] = (2 * n + 1) / x * y[n] - y[n - 1]
    b = np.zeros(n_max + 1, dtype=np.complex128)
    for n in range(n_max + 1):
        jp = -j[1] if n == 0 else j[n - 1] - (n + 1) / x * j[n]
        yp = -y[1] if n == 0 else y[n - 1] - (n + 1) / x * y[n]
        hn2_p = jp - 1j * yp
        b[n] = 4.0 * np.pi * (1j ** (n - 1)) / ((x ** 2) * hn2_p)
    return b

def sma_tikhonov_encode(P_f, Y_mat, quad_w, f_hz, R_m, N_sh,
                        max_gain_db=18.0, c=343.0):
    """P_f: (M, T); Y_mat: (M, (N_sh+1)^2); 返回限幅球谐声场系数 a_nm"""
    kr = 2.0 * np.pi * f_hz * R_m / c
    b_n = rigid_sphere_bn(N_sh, kr)
    b_vec = np.concatenate([np.full(2 * n + 1, b_n[n]) for n in range(N_sh + 1)])
    lam_reg = 1.0 / (2.0 * (10.0 ** (max_gain_db / 20.0)))
    d_vec = np.conj(b_vec) / (np.abs(b_vec) ** 2 + lam_reg ** 2)
    p_nm = (Y_mat.conj().T * quad_w[None, :]) @ P_f
    return d_vec[:, None] * p_nm
```

**手算玩具例（Eigenmike em32 刚性球 $R=4.2\ \mathrm{cm}$ 双频体检）**：

- **在 $4083\ \mathrm{Hz}$（$\kappa R=\pi$，开放球 $0$ 阶零点）**：开放球 $|b_0^{\mathrm{open}}|=4\pi|j_0(\pi)|=0$（彻底盲听），而刚性球算得 $|b_0^{\mathrm{rigid}}|=3.81$（$+11.62\ \mathrm{dB}$），毫无零陷；
- **在 $300\ \mathrm{Hz}$（$\kappa R=0.2308$，低频高阶噪底红线）**：刚性球 $0$ 阶 $|b_0^{\mathrm{rigid}}|=12.24$（$+21.76\ \mathrm{dB}$），$1$ 阶 $|b_1^{\mathrm{rigid}}|=1.45$（$+3.23\ \mathrm{dB}$），而 $4$ 阶跌至 $6.78\times 10^{-5}$（$-83.38\ \mathrm{dB}$，相对 $0$ 阶落差达 **`-105.1 dB`**！）。按式(3-16)锁定 $G_{\max,\mathrm{dB}}=18\ \mathrm{dB}$（$\lambda_{\mathrm{reg}}\approx 0.0629$）后，$|d_4|\approx 0.017$（$-35\ \mathrm{dB}$），低频自动把 $4$ 阶平滑衰减退出，避免白噪爆炸。

**失效边界**：① 高频越过空间混叠阈值 $\kappa R > N_{\mathrm{sh}}$（em32 $N_{\mathrm{sh}}=4$ 约在 $f_{\mathrm{alias}}=\frac{4\times 343}{2\pi\times 0.042}\approx 5.20\ \mathrm{kHz}$）后，高阶声场混叠进低阶球谐通道，PWD 空间谱出现伪峰；② 刚性外壳在低频把跨麦有效声学时延放大到自由场直径的 $1.5$ 倍（Kuhn 散射效应），若错用自由场导向矢量反算角度会引发系统性偏折（详算见 [E03-17](#e03-17)）。

<a name="sec-3-2-4"></a>

#### 3.2.4 四条设计规律、麦数权衡与选型核对清单

把上述 1D～3D 规律收束为四条工程铁律：① 角分辨尺度由电尺寸 $D/\lambda$ 决定；② 阵型须匹配目标覆盖角域与基线秩；③ 刚性壳体与桌面反射必须写进流形；④ **麦数翻倍白噪声增益仅涨 $+3.01\ \mathrm{dB}$，但协方差存储与求逆开销分别按 $O(M^2)$ 与 $O(M^3)$ 飙升**（图 9，窄屏可[查看原图](../figures/fig09_tradeoffs.png)）。

![图9 麦克风数量、理想白噪声增益与数据项规模](../figures/fig09_tradeoffs.png)

立项选型时可按五步核对：① 定语音频带 $[f_{\min},f_{\max}]$ 与覆盖角域（1D 线阵 / 2D 圆阵 / 3D 球阵）；② 由 $f_{\max}$ 锁死无混叠间距（线阵 $c/(2f_{\max})$，6 麦圆环 $c/(\sqrt{3}f_{\max})$）；③ 由 $f_{\min}$ 与外壳包络 $D_{\max}$ 核验低频主瓣，若 $D_{\max}\ll\lambda_{\max}$ 则切入差分或超指向路线；④ 权衡 $M$ 带来的 WNG、干扰自由度（至多 $M-1$）与算力成本；⑤ 复验离面高度条件数、壳体散射、桌面梳状滤波与声孔密封公差。

<a name="sec-3-3"></a>

### 3.3 算法 3.4：稀疏阵列（嵌套 / 互质 / 超级嵌套阵）与差分协同阵

<a name="sec-3-3-1"></a>

#### 3.3.1 稀疏尺子直觉与三类闭式位置构造（Nested / Co-prime / Super-Nested）

**物理直觉**：均匀线阵为了守住半波长间距 $d_0=\lambda/2$，存在大量间距冗余——6 麦 ULA `{0,1,2,3,4,5}` 把间距 `1` 重复测了 5 次，最大跨度却卡死在 5 格。**稀疏阵列**就像一把**故意省掉中间刻度的神奇尺子**：只把 4 颗真实麦克风摆在整数格 **`{0, 1, 4, 6}`**，两两做差 $p_i-p_j$ 就用 `6-4=2`、`4-1=3`、`6-1=5` 把 **`-6` 到 `+6` 共 13 个连续整数滞后一格不漏地全铺满**，等效出 7 麦连续虚拟孔径 `{0,1,2,3,4,5,6}`（图 191，窄屏可[查看原图](../figures/fig191_sparse_ruler_virtual_coarray.png)）。

![图191：稀疏阵列“四棋拼七麦”：用两两做差搬运出连续虚拟孔径](../figures/fig191_sparse_ruler_virtual_coarray.png)

为什么二阶统计量只认两两位置差？因为在空间协方差 $R_{ij}=\mathbb E[X_i X_j^*]$ 中，第 $j$ 路取共轭把相位反号，两路相乘恰好化作位置差 $e^{\mathrm{j}\kappa(\vec r_i-\vec r_j)^\top\vec u}$。把全部有序麦对位置差收集去重得到的虚拟网格，称为**差分协同阵（difference coarray）** $\mathbb D=\{p_i-p_j\}$。

以半波长单位格距 $d_0=\lambda/2$ 计，三类经典稀疏阵列的显式整数格点位置集合分别由 Pal 与 Vaidyanathan（2010）、Vaidyanathan 与 Pal（2011）及 Liu 与 Vaidyanathan（2016）给出：

$$\begin{aligned}
\mathbb S_{\mathrm{NA}}&=\{1,2,\dots,N_1\}\cup\bigl\{m(N_1+1)\mid m=1,\dots,N_2\bigr\}
\qquad(M=N_1+N_2),\\
\mathbb S_{\mathrm{ECA}}&=\bigl\{0,N_c,\dots,(2M_c-1)N_c\bigr\}\cup\bigl\{0,M_c,\dots,(N_c-1)M_c\bigr\}
\qquad(\gcd(M_c,N_c)=1),\\
L_u^{\mathrm{NA}}&=N_2(N_1+1)-1=O(M^2/4),
\qquad L_u^{\mathrm{ECA}}=M_c N_c+M_c-1.
\end{aligned}\tag{3-17}$$

- **两级嵌套阵（Nested Array）**：前 $N_1$ 麦组成间距 $1\cdot d_0$ 的密子阵，后 $N_2$ 麦组成间距 $(N_1+1)d_0$ 的疏子阵。最优分配 $N_1=\lfloor M/2\rfloor,\ N_2=\lceil M/2\rceil$ 时，差分共阵在 $[-L_u,+L_u]$ 内**完全无孔洞**，把 $M$ 支物理麦虚拟出 $2L_u+1=O(M^2/2)$ 个连续滞后！
- **扩展互质阵（Extended Coprime Array）**：由互质整数 $M_c<N_c$ 构造共 $2M_c+N_c-1$ 元，物理相邻最小间距对远少于嵌套阵，抗互耦能力更强，但高滞后处存在少量孔洞。
- **超级嵌套阵（Super-Nested Array）**：普通两级嵌套阵的致命弱点在于密子阵 `{1,2,...,N_1}` 挤在一起，产生高达 $w(1)=N_1$ 对紧邻强互耦阵元（间距仅 $1\cdot d_0$，相邻硅麦或换能器间声电串扰剧烈）。**超级嵌套阵（要求 $N_1\ge 4,\ N_2\ge 2$）**保持与普通嵌套阵**完全相同的无孔洞连续区间 $[-L_u,+L_u]$**，却把密子阵拆分成奇偶交错两段重排。以 $M=10,N_1=N_2=5$ 为例：普通嵌套阵 $\{1,2,3,4,5,6,12,18,24,30\}$ 含 **5 对**紧邻，而二阶超级嵌套阵 $\{1,3,5,8,10,12,18,24,29,30\}$ 在保持 $L_u=29$ 零孔洞下将紧邻对数骤降至仅 **1 对** `(29,30)`，大幅压低互耦失真。

![图10 稀疏阵列与差分协同阵](../figures/fig10_sparse_array.png)

**手算玩具例（6 麦嵌套阵 $N_1=3,N_2=3$ 虚拟出 23 个连续滞后并打破 $M-1$ 源数上限）**：代入式(3-17)取 $N_1=3,N_2=3$（共 $M=6$ 支物理麦），得位置集合 $\mathbb S_{\mathrm{NA}}=\{1,2,3,4,8,12\}$（整体左移 1 格即图 10 中的 $\{0,1,2,3,7,11\}$）：

1. **枚举差分共阵**：疏子阵与密子阵做差覆盖全部步长：`12-1=11`、`12-2=10`、`12-3=9`、`12-4=8`、`8-1=7`、`8-2=6`、`8-3=5`、`8-4=4`、`4-1=3`、`4-2=2`、`4-3=1`，连同零滞后与负对称项，无孔洞铺满 $[-11,+11]$ 共 **$2L_u+1 = 23$ 个连续虚拟滞后**（$L_u=3\times 4-1=11$）；
2. **打破物理麦数上限**：用这 23 个滞后可拼出 $L_s=L_u+1=12$ 维虚拟均匀线阵，在快拍充足且源互不相关时，仅凭 **6 支物理麦**即可在 SS-MUSIC 下同时分辨多达 **$K_{\max}=11$ 个声源**（实测 $T=2000$ 帧、$\mathrm{SNR}=10\ \mathrm{dB}$ 可清晰分辨 8 个独立远场源），远超 6 麦 ULA 至多 $M-1=5$ 源的物理极限！
3. **对比同麦数互质阵与 DSB 旁瓣**：图 10 中 6 麦互质阵 $\{0,3,4,6,8,9\}$ 虽跨度 17 个滞后，却在 $\pm 7$ 出现孔洞，连续中心段仅 `-6..+6`（虚拟 7 麦，见 [E03-01](#e03-01) 与 [E03-11](#e03-11)）。且须牢记：若固定相同物理总跨度 $0.11\ \mathrm{m}$ 做常规等权 DSB，6 麦 ULA 与 6 麦嵌套阵主瓣宽度同约 $33.87^\circ$、$\mathrm{WNG}_{\mathrm{dB}}$ 同为 $7.78\ \mathrm{dB}$，但嵌套阵因外侧空档使峰值旁瓣恶化至 $-5.60\ \mathrm{dB}$（ULA 为 $-12.43\ \mathrm{dB}$）。

![图265：刚性球/开放球径向模式响应与 Nested/Coprime/Super-Nested 差分共阵权重对比](../figures/fig265_rigid_sphere_bn_and_supernested.png)

图 265 基于 Rafaely (2005) 与 Pal/Liu (2010, 2016) 独立重绘。左图 `(a)` 直观对照了 §3.2.3 的刚性球无零点曲线与开放球 $j_0(\pi)=0$ 深渊零陷；右图 `(b)` 比较了三类 6 麦稀疏阵布局与差分共阵权重 $w(\ell)$，超级嵌套阵在保住 $L_u=11$ 无孔洞的同时将紧邻对 $w(1)$ 从 `3` 压降至 `1`。

<a name="sec-3-3-2"></a>

#### 3.3.2 差分协同阵向量化、Toeplitz 拼装与空间平滑（SS-MUSIC）

在 $K$ 个互不相关远场源（功率 $P_k$）叠加空间白噪声 $\sigma_v^2\mathbf I_M$ 的假设下，物理协方差元素与同滞后去重平均估计（0 起点刻度索引 $i,j=0,\dots,M-1$，对应格点 $p_i$）写为：

$$\begin{aligned}
R_{ij}&=\sum_{k=1}^{K}P_k\,
e^{\mathrm{j}\kappa(\vec r_{i+1}-\vec r_{j+1})^\top\vec u_k}
+\sigma_v^2\delta_{ij},\\
\hat r[\ell]&=\frac{1}{w(\ell)}
\sum_{(i,j):\,p_i-p_j=\ell}\hat R_{ij}
\qquad(\ell=-L_u,\dots,+L_u).
\end{aligned}\tag{3-18}$$

把 $M\times M$ 物理协方差按列堆叠向量化，即可得到 Khatri–Rao 积虚拟观测方程；注意单向量 $\vec z_u=[\hat r[-L_u],\dots,\hat r[+L_u]]^\top$ 相当于仅有 **1 帧快拍**（其外积 $\vec z_u\vec z_u^H$ 秩为 $1$，不能直接做子空间分解），必须拼成 $L_s\times L_s$（$L_s=L_u+1$）厄米常对角矩阵 $\mathbf T_u$（$[\mathbf T_u]_{\alpha,\beta}=\hat r[\alpha-\beta]$）再做协同阵空间平滑以恢复满信号秩与严格半正定性：

$$\begin{aligned}
\vec z&=\operatorname{vec}(\mathbf R_{xx})
=(\mathbf A^*\diamond\mathbf A)\vec p+\sigma_v^2\operatorname{vec}(\mathbf I_M),\\
\mathbf R_{\mathrm{ss}}&=\frac{1}{L_s}\mathbf T_u\mathbf T_u^H
=\frac{1}{L_s}\bigl(\mathbf A_1\mathbf P\mathbf A_1^H+\sigma_v^2\mathbf I_{L_s}\bigr)^2.
\end{aligned}\tag{3-19}$$

**算法 3.4 流程图（稀疏阵 `vec → Toeplitz → 空间平滑 SS-MUSIC` 张量流）**：

```text
+------------------+    +------------------+    +------------------+
| M 麦物理快拍 X   | -> | 样本协方差 R_hat | -> | 列堆叠 vec(R_hat)|
| 形状: (M, T)     |    | 形状: (M, M)     |    | 形状: (M^2, 1)   |
+------------------+    +------------------+    +------------------+
                                                          |
                                                          v
+------------------+    +------------------+    +------------------+
| MUSIC 噪声子空间 | <- | 空间平滑恢复满秩 | <- | 同滞后平均 z_u   |
| L_s x (L_s - K)  |    | R_ss = T_uT_u^H/L|    | 拼 Toeplitz T_u  |
| 分辨 K > M 声源  |    | 严格半正定       |    | (L_u+1) x (L_u+1)|
+------------------+    +------------------+    +------------------+
```

**算法 3.4 可执行伪代码（三类稀疏阵构造与 SS-MUSIC 完整流程）**：

```python
def build_sparse_positions(kind, M=6, Mc=2, Nc=3):
    """返回半波长单位整数格点位置数组 pos (M,)"""
    if kind == "nested":
        N1, N2 = M // 2, M - M // 2
        return np.concatenate([np.arange(1, N1 + 1), np.arange(1, N2 + 1) * (N1 + 1)])
    if kind == "super_nested":
        N1, N2 = M // 2, M - M // 2
        assert N1 >= 4 and N2 >= 2, "二阶超级嵌套阵需满足 N1 >= 4, N2 >= 2"
        p1 = list(range(1, N1 + 1, 2)) if N1 % 2 else [1] + list(range(2, N1 + 1, 2))
        p2 = list(range(N1 + 3 if N1 % 2 else N1 + 4, 2 * (N1 + 1), 2))
        z1 = [m * (N1 + 1) for m in range(2, N2 + 1)]
        return np.array(sorted(p1 + p2 + z1 + [N2 * (N1 + 1) - 1]), dtype=int)
    if kind == "extended_coprime":
        return np.unique(np.concatenate([np.arange(2 * Mc) * Nc, np.arange(Nc) * Mc]))
    raise ValueError(kind)

def coarray_ss_music(X, pos_int, d0, f_hz, K_src, c=343.0):
    """X: (M, T) 复快拍; 返回 (thetas, music_spec, L_u)"""
    M, T = X.shape
    R_hat = 0.5 * ((X @ X.conj().T) / T + ((X @ X.conj().T) / T).conj().T)
    lags = {}
    for i in range(M):
        for j in range(M):
            lags.setdefault(int(pos_int[i] - pos_int[j]), []).append(R_hat[i, j])
    L_u = 0
    while (L_u + 1) in lags and -(L_u + 1) in lags:
        L_u += 1
    assert K_src < L_u + 1, f"源数 {K_src} 超出连续虚拟自由度 {L_u}"
    z_u = {l: np.mean(lags[l]) for l in range(-L_u, L_u + 1)}
    for l in range(1, L_u + 1):
        avg = 0.5 * (z_u[l] + np.conj(z_u[-l]))
        z_u[l], z_u[-l] = avg, np.conj(avg)
    z_u[0] = float(np.real(z_u[0]))

    L_s = L_u + 1
    T_u = np.array([[z_u[a - b] for b in range(L_s)] for a in range(L_s)], dtype=np.complex128)
    R_ss = 0.5 * ((T_u @ T_u.conj().T) / L_s + ((T_u @ T_u.conj().T) / L_s).conj().T)
    _, evecs = np.linalg.eigh(R_ss)
    E_n = evecs[:, : L_s - K_src]
    thetas = np.linspace(-90.0, 90.0, 1801)
    v_pos = np.arange(L_s) * d0
    A_v = np.exp(+1j * 2.0 * np.pi * f_hz * np.outer(v_pos, np.sin(np.deg2rad(thetas))) / c)
    denom = np.real(np.sum(np.conj(A_v) * (E_n @ (E_n.conj().T @ A_v)), axis=0))
    return thetas, 1.0 / np.maximum(denom, 1e-15), L_u
```

**失效边界**：① **相干源崩塌**：差分共阵强依赖源互不相关，室内强早期反射与直达声相干时会引入交叉相位项破坏 Toeplitz 结构；② **高快拍方差**：二次统计量的方差收敛明显慢于物理 ULA，需要数百至数千帧快拍；③ **互耦畸变**：普通嵌套阵紧邻阵元互耦严重，工程实现应优先采用超级嵌套阵或互质阵。

> **深入推导直达通道**：两级嵌套阵与扩展互质阵的完整自由度证明、3 麦变 4 麦逐项手算以及有限样本空间平滑与单快拍负特征值反例，均集中收拢于 **[进阶专题：稀疏阵列与嵌套/互质差分协同阵完整推导](../deep-dives/doa-bf-advanced.md#sec-1-1)**，配合作业 [E03-07](#e03-07) 与[独立题解](../solutions/exercises/ch03.md#e03-07) 一并精读。

<a name="sec-3-3-3"></a>

#### 3.3.3 现实门槛与宽带谐波嵌套子阵

语音工程更常用另一种同样带“嵌套”二字但机理完全不同的构型——**宽带谐波嵌套子阵（harmonic nested subarrays）**：围绕中心重叠排布间距依次加倍的均匀子阵，高频用密子阵防栅瓣、低频用疏子阵保孔径。例如用 **9 只物理麦克风**摆在 $\{-16,-8,-4,-2,0,2,4,8,16\}\ \mathrm{cm}$，就能复用组成间距为 $2,4,8\ \mathrm{cm}$ 的三组 5 麦均匀子阵，分别稳稳覆盖 $4$～$8\ \mathrm{kHz}$、$2$～$4\ \mathrm{kHz}$ 与 $1$～$2\ \mathrm{kHz}$ 三个倍频程。

<a name="sec-3-4"></a>

### 3.4 算法 3.5：硬件失配建模、产线自检闭环与无锚自标定

真实量产车间的硅麦自带 $\pm 1\ \mathrm{dB}$ 灵敏度公差、$\pm 5^\circ$ 相位离散、外壳注塑有亚毫米偏差、防尘网胶厚不一，更可能出现开篇 G03 那种一路反相 $180^\circ$ 的硬伤。先看下面这张三联失配对照图，直观建立三大硬件失配对基础 DSB 方向图破坏的工程直觉（窄屏可[查看原图](../figures/fig140_array_hardware_mismatch.png)）：

![图140 阵列三大硬件失配对导向矢量与基础 DSB 方向图的直接破坏](../figures/fig140_array_hardware_mismatch.png)

读图 140 逐一核对三类失配对基础 DSB 方向图造成的直接畸变：

- **左图 `(a)` 通道幅相失配（$\pm 2\ \mathrm{dB},\pm 20^\circ$）**：各路相量无法精准抵消，原本深不见底的天然零陷被填平至 **`-26 dB`**，旁瓣抬升；
- **中图 `(b)` 阵元位置公差（$\pm 4\ \mathrm{mm}\ @\ 4\ \mathrm{kHz}$）**：高频波长短，几毫米装配偏移令导向相位剧烈散裂，旁瓣成片抬高；
- **右图 `(c)` 通道时钟偏移（$45\ \mu\mathrm{s}/\text{麦}\ @\ 3\ \mathrm{kHz}$）**：跨通道线性递增的时间滞后等价于叠加假相位斜坡，把整个 DSB 主瓣硬拉偏 **`+23°`**，导致原目标 $0^\circ$ 方向增益直跌 **`-12.9 dB`**。

<a name="sec-3-4-1"></a>

#### 3.4.1 增益-相位失配破坏建模与交替最小化 / Weiss-Friedlander 联合标定

**物理直觉与量产公差定量打击**：即使产线把硅麦公差控制在看似不错的 **$\pm 1\ \mathrm{dB}, \pm 5^\circ$**，对高指向零陷和低频超指向 WNG 的破坏依然惨烈。以双麦精确抵消零陷为例：仅存在 $+1\ \mathrm{dB}$ 幅差（$g=10^{1/20}\approx 1.122$）时，零陷残余达 $|1-1.122|=0.122$（**`-18.27 dB`**）；仅存在 $+5^\circ$ 相偏时，零陷残余达 $2\sin 2.5^\circ=0.0872$（**`-21.19 dB`**）；两者同现时残余升至 $|1-1.122e^{\mathrm{j}5^\circ}|=0.153$（**`-16.30 dB`**）。若是 $d=1.5\ \mathrm{cm}$ 一阶心形 DMA 在 $1\ \mathrm{kHz}$ 下（前方幅度本就衰减了 `-6.01 dB`），归一化零陷直接被填浅到仅 **`-10.29 dB`**！在 MVDR 超指向波束下，方差 $\sigma_e^2\approx(\Delta g)^2+(\Delta\phi)^2$ 的失配还会引发剧烈目标自消，必须依赖第 5 章对角加载守住 WNG 下限（可运行 `micro_toys/toy15_diff_mvdr_wng.py` 实测体验）。

固定频点，依次录制 $q=1,\dots,Q$ 个单声源场景（每场景 $T$ 帧，物理麦 1 起点 $m=1,\dots,M$），记第 $m$ 麦复增益 $g_m(f)=[1+\Delta g_m(f)]e^{\mathrm{j}\Delta\phi_m(f)}$、复增益对角阵 $\mathbf\Gamma=\operatorname{diag}(\vec g)$，窄带失配模型与最小二乘代价函数 $\mathcal J$ 写为：

$$\begin{aligned}
g_m(f)&=[1+\Delta g_m(f)]\,e^{\mathrm{j}\Delta\phi_m(f)},\\
\vec x_{q\ell}&=\mathbf\Gamma\,\vec a(\theta_q)\,s_{q\ell}+\vec n_{q\ell},\\
\mathcal J(\vec g,\boldsymbol\theta,\mathbf S)&=\sum_{q,\ell,m}\bigl|x_{q\ell m}-g_m a_m(\theta_q)s_{q\ell}\bigr|^2.
\end{aligned}\tag{3-20}$$

**已知方向标定 vs 未知方向盲自校准的斜坡歧义**：在已知方向下用可靠参考信号 $z_i$（$i=1,\dots,Q$）按复最小二乘闭式求解（分子参考项须取共轭，手算见 [E03-10](#e03-10)，带噪参考衰减偏差见 [E03-13](#e03-13)）：

$$\begin{aligned}
\hat g&=\underset{g\in\mathbb{C}}{\arg\min}\sum_{i=1}^{Q}|y_i-g z_i|^2
=\frac{\sum_{i=1}^Q z_i^* y_i}{\sum_{i=1}^Q |z_i|^2}.
\end{aligned}\tag{3-21}$$

但若方向未知、想对均匀线阵（ULA）做盲自校准，固定参考麦 $g_1=1$ 后仍存在**线性相位斜坡歧义**：令 $i=m-1$，给各通道乘上斜坡 $g'_m=g_m e^{-\mathrm{j}\kappa i d\delta}$ 并把所有方向平移 $\sin\theta'_q=\sin\theta_q+\delta$，乘积 $g'_m a_m(\theta'_q)\equiv g_m a_m(\theta_q)$ 完全不变！配套[自校准演示脚本](../codes/chapters/ch03/examples/self_calibration_demo.py)证实：给错 $+5^\circ$ 外部锚点时残差仍趋近零，说明**残差极小只证自洽、不证锚点正确**。因此 ULA 盲自校准至少需要 **1 个已知锚点源**（或改用非共线 2D 圆阵打破线性斜坡）。

**交替最小化（AM）与 Weiss-Friedlander 特征结构联合自校准**：

1. **确定性交替最小化（AM）**：固定 $(\vec g,\boldsymbol\theta)$ 求源谱 $\hat{\mathbf S}=(\mathbf\Gamma\mathbf A)^+\mathbf X$ → 固定 $(\boldsymbol\theta,\mathbf S)$ 按式(3-21)逐通道更新 $\hat g_m$ 并归一化 $\hat g_m\leftarrow \hat g_m/\hat g_1$ → 固定 $\hat{\mathbf\Gamma}$ 更新 DOA $\boldsymbol\theta$；
2. **Weiss-Friedlander（1989）特征结构闭式自校准**：免去估计瞬时波形 $\mathbf S$，直接利用噪声子空间 $\mathbf E_n$ 正交性最小化 $\sum_{q=1}^K\vec a^H(\theta_q)\mathbf\Gamma^H\mathbf E_n\mathbf E_n^H\mathbf\Gamma\vec a(\theta_q)$。令 $\mathbf D_q=\operatorname{diag}(\vec a(\theta_q))$，利用恒等式 $\mathbf\Gamma\vec a(\theta_q)=\mathbf D_q\vec g$，将代价化为关于 $\vec g$ 的纯二次型并由拉格朗日乘子解出闭式更新：

$$\begin{aligned}
\mathbf Q(\boldsymbol\theta)&=\sum_{q=1}^{K}\mathbf D_q^H\mathbf E_n\mathbf E_n^H\mathbf D_q
=\sum_{q=1}^{K}\bigl(\vec a^*(\theta_q)\vec a^\top(\theta_q)\bigr)\odot\bigl(\mathbf E_n\mathbf E_n^H\bigr),\\
\hat{\vec g}&=\frac{\mathbf Q(\boldsymbol\theta)^{-1}\vec e_1}{\vec e_1^H\mathbf Q(\boldsymbol\theta)^{-1}\vec e_1}
\qquad(\text{满足 }\vec e_1^H\vec g = g_1 = 1).
\end{aligned}\tag{3-22}$$

**交替最小化 / Weiss-Friedlander 自校准流程图**：

```text
+---------------------+    +---------------------------------------+
| 样本协方差 R_hat    | -> | 特征分解取噪声子空间 E_n: (M, M-K)    |
| 初始化 g^(0) = 1_M  |    | 噪声投影 P_n = E_n E_n^H              |
+---------------------+    +---------------------------------------+
                                              |
            +---------------------------------+
            v
+---------------------------------------+
| Step A: 固定 g^(k), 用 diag(g)*a(θ)   |
|         做 MUSIC 寻 K 峰 (ULA 锁锚点) |
+---------------------------------------+
            |
            v
+---------------------------------------+
| Step B: 组装 Q = Σ (a* a^T) ⊙ P_n     |
|         闭式解 g^(k+1) = Q^-1 e1 / .. |
+---------------------------------------+
            |
            v
   ||g^(k+1) - g^(k)|| < tol ?  -[否]-> 返回 Step A
            | [是]
            v
+---------------------------------------+
| 输出校准复增益 g_hat 与校正 DOA θ_hat |
+---------------------------------------+
```

**可执行伪代码（已知/未知方向联合自校准）**：

```python
def alternating_wf_calibrate(R_hat, K, steer_fn, theta_grid,
                             anchor_theta=None, max_iter=30, tol=1e-5, reg=1e-6):
    """Weiss-Friedlander 特征结构交替最小化增益-相位与 DOA 联合标定"""
    M = R_hat.shape[0]
    _, evecs = np.linalg.eigh(0.5 * (R_hat + R_hat.conj().T))
    E_n = evecs[:, : M - K]
    P_n = E_n @ E_n.conj().T
    g = np.ones(M, dtype=np.complex128)
    e1 = np.zeros(M, dtype=np.complex128); e1[0] = 1.0

    for _ in range(max_iter):
        # Step A: 固定 g 搜索 K 个 MUSIC 谱峰
        A_grid = np.column_stack([g * steer_fn(th) for th in theta_grid])
        denom = np.real(np.sum(np.conj(A_grid) * (P_n @ A_grid), axis=0))
        thetas = find_top_k_peaks(theta_grid, 1.0 / np.maximum(denom, 1e-15), K)
        if anchor_theta is not None:                  # 锁死 ULA 线性相位斜坡自由度
            thetas[int(np.argmin(np.abs(thetas - anchor_theta)))] = anchor_theta

        # Step B: 组装二次型矩阵 Q 并闭式更新复增益 g
        Q = np.zeros((M, M), dtype=np.complex128)
        for th in thetas:
            a_q = steer_fn(th)
            Q += np.outer(np.conj(a_q), a_q) * P_n
        Q = 0.5 * (Q + Q.conj().T) + reg * np.eye(M)
        q_inv_e1 = np.linalg.solve(Q, e1)
        g_new = q_inv_e1 / (q_inv_e1[0] + 1e-12)
        # 幅值物理限幅 [0.5, 2.0] 防止极端低噪奇异发散
        g_new = np.clip(np.abs(g_new), 0.5, 2.0) * np.exp(1j * np.angle(g_new))
        g_new /= g_new[0]
        if np.linalg.norm(g_new - g) < tol:
            g = g_new
            break
        g = g_new
    return g, thetas
```

**数值验证例与失效边界**：6 麦 UCA 注入 $\pm 3\ \mathrm{dB}$ 幅度与 $\pm 25^\circ$ 相位失配，未校准前 MUSIC 测角误差达 $12^\circ$；引入 3 个方位分离源跑式(3-22)迭代 10 轮后，增益误差收敛至 $<0.1\ \mathrm{dB}$、相位误差 $<1^\circ$、DOA 误差 $<0.5^\circ$。失效边界：① ULA 未给已知锚点时收敛到任意旋转等效解；② 独立源数不足（通常需非共线阵列且 $K\ge 2$～$3$）时 $\mathbf Q$ 欠定。设备长期服役后因防尘网积灰引发的慢变幅度失配，还可在弥散噪声场下借自功率比 $\hat\gamma_m(f)=\sqrt{\bar\Phi_{mm}(f)/\bar\Phi_{11}(f)}$ 追踪幅度（需低相干与最低电平门控）。

<a name="sec-3-4-2"></a>

#### 3.4.2 互耦参数化补偿与结构声腔失配

紧凑电路板的模拟串扰或密集阵元间的声学互耦若近似与入射角无关，可用 $M\times M$ 耦合矩阵 $\mathbf C(f)$ 建模。直接左乘精确逆 $\mathbf C^{-1}$ 会把耦合网络**之后**进入的 ADC 读出底噪 $\vec n_{\mathrm{post}}$ 放大为 $\mathbf C^{-1}\vec n_{\mathrm{post}}$：

$$\begin{aligned}
\vec x&=\mathbf C(\vec s+\vec n_{\mathrm{pre}})+\vec n_{\mathrm{post}},\\
\mathbf C^{-1}\vec x&=\vec s+\vec n_{\mathrm{pre}}+\mathbf C^{-1}\vec n_{\mathrm{post}}.
\end{aligned}\tag{3-23}$$

当强互耦使 $\mathbf C$ 最小奇异值很小时，精确逆会剧烈放大后置底噪。工程标准解法是引入加载参数 $\varepsilon>0$（或相对加载 $\varepsilon=\alpha_{\mathrm{dl}}\operatorname{tr}(\mathbf C^H\mathbf C)/M$），求解吉洪诺夫正则化最小二乘，将奇异值滤波因子压成有界的 $\sigma/(\sigma^2+\varepsilon)$（手算与谱收缩证明见 [E03-09](#e03-09)、[第 0 章 §0.3.3](00_math-foundations.md#sec-0-3-3) 及[数学急救工具箱 Card M-03](../deep-dives/math-toolbox.md#card-m03)）：

$$\begin{aligned}
\mathcal J(\vec v)&=\|\mathbf C\vec v-\vec x\|_2^2+\varepsilon\|\vec v\|_2^2,\\
\hat{\vec s}&=\underset{\vec v}{\arg\min}\,\mathcal J(\vec v),\\
(\mathbf C^H\mathbf C+\varepsilon\mathbf I)\hat{\vec s}&=\mathbf C^H\vec x.
\end{aligned}\tag{3-24}$$

对均匀线阵，互耦随距离迅速衰减，可参数化为带状对称复 Toeplitz 阵 $\mathbf C_{\mathrm{mc}}(\vec c)=\operatorname{Toeplitz}([1,c_1,\dots,c_{B-1},0,\dots,0])$（Friedlander 与 Weiss 1991），并把乘积改写为关于 $B$ 维少参数 $\vec c$ 的线性形式 $\mathbf C_{\mathrm{mc}}(\vec c)\vec a(\theta)=\mathbf T(\vec a(\theta))\vec c$，使自由度从 $M^2$ 锐减至 $B-1$ 个复数。

除电路互耦外，结构封装还引入两类声学失配：① **桌面半空间梳状滤波**：平贴硬桌面（$h\to 0$）同相增益 $+6\ \mathrm{dB}$ 无陷波，支高 $h$（如 $2\ \mathrm{cm}$）在奇数四分波长 $f=(2k+1)c/(4h)$（首阶 $4.29\ \mathrm{kHz}$）切出深谷；② **声孔—前腔亥姆霍兹谐振**：声孔截面积 $A_{\mathrm{port}}$、有效管长 $L_{\mathrm{eff}}=L_{\mathrm{hole}}+1.7r_{\mathrm{hole}}$ 与前腔容积 $V_{\mathrm{cav}}$ 构成谐振峰：

$$\begin{aligned}
\mathbf C_{\mathrm{mc}}(\vec c)\,\vec a(\theta)&=\mathbf T\bigl(\vec a(\theta)\bigr)\,\vec c,\\
f_H&=\frac{c}{2\pi}\sqrt{\frac{A_{\mathrm{port}}}{V_{\mathrm{cav}}\,L_{\mathrm{eff}}}}.
\end{aligned}\tag{3-25}$$

例如某条形音箱开孔直径 $1.0\ \mathrm{mm}$、厚 $2.5\ \mathrm{mm}$、前腔 $V_{\mathrm{cav}}=12\ \mathrm{mm}^3$，按式(3-25)算出 $f_H\approx 7.63\ \mathrm{kHz}$，正好落进 $16\ \mathrm{kHz}$ 语音频带引发剧烈相位跳变；把孔径扩至 $1.5\ \mathrm{mm}$、壁厚减至 $1.5\ \mathrm{mm}$、前腔缩至 $3\ \mathrm{mm}^3$ 后，$f_H$ 立刻抬升至 $25.15\ \mathrm{kHz}$，语音频带重归平坦（封装工艺详见[第 10 章 §10.2](10_engineering-practice.md#sec-10-2)）。

<a name="sec-3-4-3"></a>

#### 3.4.3 有锚测绘与弥散场 $\operatorname{sinc}$ + Classical MDS 无锚位置自标定

阵元安装坐标误差在高频会线性放大为导向相位偏差。记第 $m$ 麦相对麦 1 的基线误差为 $\delta\vec b_m=\Delta\vec r_m-\Delta\vec r_1$，相对相位偏差（$\mathrm{rad}$）为：

$$\begin{aligned}
\Delta\phi_m&=\frac{2\pi f}{c}\,\delta\vec b_m^\top\vec u.
\end{aligned}\tag{3-26}$$

沿轴装偏 $2\ \mathrm{mm}$ 在 $1\ \mathrm{kHz}$ 端射仅偏 $2.1^\circ$，到 $8\ \mathrm{kHz}$ 端射即飙升至 $16.8^\circ$（两路相减残余恶化至约 $-11\ \mathrm{dB}$）。**有锚标定**在已知方向 $\vec u_q$ 播测试音，把三维基线 $\vec b$ 与固定采集延迟等效路程 $\ell_t=c\delta_t$ 合并为 $\vec p_{\mathrm{cal}}=(\vec b^\top,\ell_t)^\top$ 求解 $\mathbf D\,\vec p_{\mathrm{cal}}=c\vec\tau$（$\mathbf D=[-\mathbf U,\,\vec 1_Q]$），且标定声源必须覆盖至少两个不同仰角，否则 $-u_{q,z}$ 与 $\vec 1_Q$ 共线，永远拆不开高度 $b_z$ 与电路固定延迟 $\delta_t$（手算与音频核验见 [E03-16](#e03-16)）。

**无锚位置自标定（Diffuse-Field $\operatorname{sinc}$ + Classical MDS）**：如果没有专用测试音箱也不想人工拿卷尺量，只需录一段室内平稳弥散背景噪声（如混响室环境底噪），就能全自动反推出 $M$ 只麦克风的 2D/3D 相对几何坐标（McCowan 2008；Taghizadeh 等 2015；Plinge 等 2016）：

1. **第一步（弥散噪声场 $\operatorname{sinc}$ 盲测距）**：三维各向同性弥散声场中，相距 $d_{ij}$ 的两麦实测复空间相干函数实部满足解析 $\operatorname{sinc}$ 曲线。对每对 $(i,j)$ 在有效信噪比频带 $\mathcal F$（避开低频驻波与高频自噪段）最小化非线性最小二乘残差，估出全部两两欧氏距离 $\hat d_{ij}$ 并拼成平方距离矩阵 $\mathbf D^{(2)}$（$D_{ij}^{(2)}=\hat d_{ij}^2$）：

$$\begin{aligned}
\operatorname{Re}\bigl\{\hat\Gamma_{ij}(f)\bigr\}&\approx\operatorname{sinc}\!\left(\frac{2fd_{ij}}{c}\right)
=\frac{\sin(2\pi fd_{ij}/c)}{2\pi fd_{ij}/c},\\
\hat d_{ij}&=\underset{d\in[d_{\min},d_{\max}]}{\arg\min}\sum_{f\in\mathcal F}w(f)
\left[\operatorname{Re}\bigl\{\hat\Gamma_{ij}(f)\bigr\}-\operatorname{sinc}\!\left(\frac{2fd}{c}\right)\right]^2.
\end{aligned}\tag{3-27}$$

2. **第二步（Classical MDS 双中心化格拉姆矩阵 + 特征分解）**：设未知质心归零坐标矩阵 $\mathbf X=[\vec r_1,\dots,\vec r_M]^\top\in\mathbb R^{M\times D_{\mathrm{dim}}}$（$D_{\mathrm{dim}}\in\{2,3\}$，满足 $\mathbf X^\top\vec 1=\vec 0$）。展开平方距离 $D_{ij}^{(2)}=\|\vec r_i\|_2^2+\|\vec r_j\|_2^2-2\vec r_i^\top\vec r_j$，记 $\vec g=[\|\vec r_1\|_2^2,\dots,\|\vec r_M\|_2^2]^\top$，则 $\mathbf D^{(2)}=\vec g\vec 1^\top+\vec 1\vec g^\top-2\mathbf X\mathbf X^\top$。构造中心化矩阵 $\mathbf J=\mathbf I_M-\frac{1}{M}\vec 1\vec 1^\top$（满足 $\mathbf J\vec 1=\vec 0$），左右夹乘做**双中心化**即可精确消去 $\vec g$ 项，得到对称半正定格拉姆矩阵 $\mathbf B$，再取前 $D_{\mathrm{dim}}$ 个最大正特征对还原相对坐标：

$$\begin{aligned}
\mathbf J&=\mathbf I_M-\frac{1}{M}\vec 1\vec 1^\top,\\
\mathbf B&=-\frac{1}{2}\mathbf J\,\mathbf D^{(2)}\,\mathbf J=\mathbf X\mathbf X^\top,\\
\hat{\mathbf X}&=\mathbf V_D\,\mathbf\Lambda_D^{1/2}
\qquad\bigl(\mathbf\Lambda_D=\operatorname{diag}(\lambda_1,\dots,\lambda_{D_{\mathrm{dim}}})\bigr).
\end{aligned}\tag{3-28}$$

**无锚位置自标定流程图（弥散场 $\operatorname{sinc}$ + Classical MDS）**：

```text
+---------------------+    +---------------------------------------+
| 弥散噪声多麦录音    | -> | Welch 互功率谱 -> Re{Γ_ij(f)}         |
| 形状: (M, T_wav)    |    | (F_sel, M, M), 选有效频带 F_sel       |
+---------------------+    +---------------------------------------+
                                              |
                                              v
+---------------------+    +---------------------------------------+
| 相对坐标 X_hat(M,D) | <- | Classical MDS 双中心化 + 特征分解     |
| 可选 Procrustes对齐 |    | B = -0.5*J*D^(2)*J -> V_D Λ_D^{1/2}   |
+---------------------+    +---------------------------------------+
                                              ^
                                              | D_hat: (M, M)
                           +---------------------------------------+
                           | 逐麦对粗细网格拟合 sinc(2 f d / c)    |
                           | 估测两两欧氏间距矩阵 D_hat            |
                           +---------------------------------------+
```

![图225：扩散场 sinc 相干与 MDS 盲自标定流程](../figures/fig225_diffuse_mds_self_calibration_flow.png)

图 225 展示了无锚阵列自标定的六个完整步骤。流程先由弥散噪声 Welch 互谱在 `200–4000 Hz` 拟合 $\operatorname{sinc}(2fd/c)$ 还原间距矩阵 $\hat{\mathbf D}$，再经双中心化与特征分解输出质心归零的 2D/3D 相对坐标。

**可执行伪代码（弥散场 $\operatorname{sinc}$ 盲测距与 Classical MDS）**：

```python
def blind_geometry_calibration_mds(X_stft, fs, n_fft, dim=2, d_max=0.5,
                                   f_range=(200.0, 4000.0), c=343.0):
    """X_stft: complex128 (F, M, T) 弥散噪声 STFT; 返回相对坐标 X_mds (M, dim)"""
    F, M, T = X_stft.shape
    freqs = np.fft.rfftfreq(n_fft, d=1.0 / fs)
    mask_f = (freqs >= f_range[0]) & (freqs <= f_range[1])
    f_sel = freqs[mask_f]

    # 1. 计算实部空间相干矩阵 Re{Gamma_ij(f)}
    S_xx = np.einsum("fmt,fnt->fmn", X_stft[mask_f], np.conj(X_stft[mask_f])) / T
    psd = np.maximum(np.real(np.diagonal(S_xx, axis1=1, axis2=2)), 1e-12)
    gamma_re = np.clip(np.real(S_xx) / np.sqrt(psd[:, :, None] * psd[:, None, :]), -1.0, 1.0)

    # 2. 粗细两级网格搜索拟合 sinc(2 f d / c) 恢复两两间距
    d_grid = np.linspace(0.005, d_max, 500)
    sinc_dict = np.sinc(2.0 * np.outer(f_sel, d_grid) / c)
    D_hat = np.zeros((M, M), dtype=np.float64)
    for i in range(M):
        for j in range(i + 1, M):
            g_ij = gamma_re[:, i, j]
            d0 = d_grid[int(np.argmin(np.sum((g_ij[:, None] - sinc_dict) ** 2, axis=0)))]
            d_fine = np.linspace(max(0.002, d0 - 0.005), d0 + 0.005, 101)
            err_f = np.sum((g_ij[:, None] - np.sinc(2.0 * np.outer(f_sel, d_fine) / c)) ** 2, axis=0)
            D_hat[i, j] = D_hat[j, i] = d_fine[int(np.argmin(err_f))]

    # 3. Classical MDS 双中心化格拉姆矩阵与特征分解
    J = np.eye(M) - np.ones((M, M)) / float(M)
    B = -0.5 * (J @ (D_hat ** 2) @ J)
    B = 0.5 * (B + B.T)
    evals, evecs = np.linalg.eigh(B)
    order = np.argsort(evals)[::-1]
    lam = np.maximum(evals[order[:dim]], 0.0)         # 截断噪声导致的微小负特征值
    X_mds = evecs[:, order[:dim]] * np.sqrt(lam)[None, :]
    return X_mds, D_hat
```

**手算玩具例（3 麦等腰直角三角形 MDS 坐标精确复原）**：设 3 只麦摆在 $(0,0)$、$(4,0)$、$(0,4)\ \mathrm{cm}$，经 $\operatorname{sinc}$ 拟合测得两两距离 $4,4,4\sqrt{2}\ \mathrm{cm}$，故平方距离阵与双中心化格拉姆矩阵（单位 $\mathrm{cm}^2$）为：

$$\mathbf D^{(2)}=\begin{bmatrix}0&16&16\\16&0&32\\16&32&0\end{bmatrix},\qquad
\mathbf B=-\frac{1}{2}\mathbf J\mathbf D^{(2)}\mathbf J
=\frac{16}{9}\begin{bmatrix}2&-1&-1\\-1&5&-4\\-1&-4&5\end{bmatrix}.$$

求 $\mathbf B$ 特征值精确得 $\lambda_1=16,\ \lambda_2=16/3\approx 5.3333,\ \lambda_3=0$（零特征值对应质心约束 $\mathbf B\vec 1=\vec 0$）。取前两个特征对构造 $\hat{\mathbf X}=\mathbf V_2\mathbf\Lambda_2^{1/2}$，反算任意两点距离精确等于 $4.000,4.000,5.657\ \mathrm{cm}$。实测 $10\ \mathrm{s}$ 会议室弥散噪声下，8 麦盲测距与 MDS 还原坐标误差可压至 $3$～$6\ \mathrm{mm}$。

**失效边界与多阵异步扩展**：① 若环境噪声为强定向点源（如正前方风机），$\operatorname{Re}\{\hat\Gamma_{ij}\}\approx\cos(2\pi f\tau_{ij})$ 而非 $\operatorname{sinc}$，测距失真；② 当间距 $>1\ \mathrm{m}$ 时高频相干跌进噪底，仅靠弥散场难以精准测距；③ 纯距离 MDS 保留整体刚体平移、旋转与镜像自由度（仅靠远场方向还缺全局缩放尺度，详见 [Zhayida 等，2016](https://arxiv.org/abs/1610.02392)）；面向多节点异步设备阵列，近年工作进一步将节点位姿与跨设备晶振速率漂移联合求解并明确了雅可比秩可辨识边界（[Wang 等，2024](https://arxiv.org/abs/2405.19813)；[Zhang 等，2025](https://arxiv.org/abs/2502.06195)）。

<a name="sec-3-4-4"></a>

#### 3.4.4 失配灵敏度表与产线极性/灵敏度/100 Hz 漏气一键自检 SOP

下表汇总五类典型硬件失配的示例量级、受损环节与工程对策，供立项公差预算速查：

| 失配类型 | 示例量级 | 首要受损项 | 定量后果 | 工程对策 |
|---|---|---|---|---|
| **增益失配** | $1\%$（$\approx 0.1\ \mathrm{dB}$） | 差分零陷 | 后方相对单麦 $-40\ \mathrm{dB}$，归到前方主瓣约 $-31\ \mathrm{dB}$ | 受控声场测相对增益补偿 |
| **相位失配** | $2^\circ$（高频段） | 高频指向与零陷 | $8\ \mathrm{kHz}$ 等效 $0.24\ \mathrm{mm}$ 偏移，旁瓣抬高 | 逐频测量并补偿复响应 |
| **位置误差** | 投影 $2\ \mathrm{mm}$ | 高频导向矢量 | $1\ \mathrm{kHz}$ 偏 $2.1^\circ$（残余 $-29\ \mathrm{dB}$）；$8\ \mathrm{kHz}$ 偏 $16.8^\circ$（残余 $-11\ \mathrm{dB}$） | 有锚／无锚三维标定 |
| **耦合与散射** | 随壳体与频率变 | 零陷与主瓣形状 | 偏离自由场平面波流形 | 实测流形或正则化逆补偿 |
| **时钟漂移** | 相对 $50\ \mathrm{ppm}$ | TDOA 系统偏移 | $1\ \mathrm{h}$ 漂出 $0.18\ \mathrm{s}$，淹没微秒级时差 | 硬件共时钟或在线同步 |

**呼应开篇 G03 故障的产线一键自检三关 SOP**：开篇 G03 真实录音展示了仅反接一颗硅麦就能令直达人声暴跌 `-8.41 dB`；而产线另一大隐蔽漏检陷阱是**低频声孔垫圈漏气**——微米级密封缝隙把一阶声学高通极点从 $25\ \mathrm{Hz}$ 拉高至 $80\ \mathrm{Hz}$ 后，在产线常规 $1\ \mathrm{kHz}$ 单频抽检点灵敏度差仅 **$-0.025\ \mathrm{dB}$**（极易放行），但在 $100\ \mathrm{Hz}$ 人声基频却产生 **$24.6^\circ$** 寄生超前相偏，高达 $2\ \mathrm{cm}$ 麦距物理相位的 $11.7$ 倍，直接把心形波束前后翻转（完整核算见 [E03-18](#e03-18)）。

因此，标准产线工装应在正轴向等距位置播放宽带 ESS 扫频或 $100\ \mathrm{Hz}+1\ \mathrm{kHz}$ 双音激励，一次性顺序核验三道判据：

$$\begin{aligned}
\rho_{m1}&=\frac{\sum_n x_m[n]x_1[n]}{\sqrt{\sum x_m^2\sum x_1^2}},
\qquad \phi_{\mathrm{LF},m1}=\arg\!\left(\sum_{f\in[100,500]}X_m(f)X_1^*(f)\right),\\
\Delta L_f&=20\log_{10}\!\left|\frac{X_m(f)}{X_1(f)}\right|,
\qquad \Delta\phi_{100}=\arg\!\left(\frac{X_m(100)}{X_1(100)}\right).
\end{aligned}\tag{3-29}$$

**产线三关自检 SOP 流程图**：

```text
+-----------------------+    +-------------------------------------+
| 工装正轴等距激励      | -> | 第 1 关 · 极性反相拦截 (闭环 G03)   |
| ESS 或 100Hz+1kHz 双音|    | ρ_m1<-0.75 且 |φ_LF ± 180°| < 25°   |
+-----------------------+    +-------------------------------------+
                                                | 通过
                                                v
+-----------------------+    +-------------------------------------+
| 第 3 关 · 逐频校准入库| <- | 第 2 关 · 灵敏度与 100Hz 漏气检测   |
| H_cal 写入 OTP/Flash  |    | |ΔL_1k|>1.5dB 或 |ΔL_100-ΔL_1k|>1.5 |
| 轻微相偏用双二阶 IIR  |    | 或 |Δφ_100| > 8° -> 判漏气返工      |
+-----------------------+    +-------------------------------------+
```

![图226：量产三关硬件自检与声学气密门禁流程](../figures/fig226_factory_three_gate_selftest_flow.png)

图 226 给出了产线三关硬件自检的串联拦截逻辑与返工分流。三道门禁依次排查极性反接、$1\ \mathrm{kHz}$ 灵敏度超差与 $100\ \mathrm{Hz}$ 垫圈微缝漏气，全部通过后才将逐频校准表 $H_{\mathrm{cal}}$ 写入 OTP。

**可执行伪代码（产线极性 / 灵敏度 / 100 Hz 漏气一键自检）**：

```python
def factory_array_qc(x_rec, fs=16000, ref_idx=0, n_fft=4096):
    """x_rec: float64 (M, T) 工装等距正轴录音; 返回每麦三关判定报告"""
    M, T = x_rec.shape
    N = max(n_fft, T)
    win = 0.5 * (1.0 - np.cos(2.0 * np.pi * np.arange(T) / T))
    X = np.fft.rfft((x_rec - np.mean(x_rec, axis=-1, keepdims=True)) * win[None, :], n=N, axis=-1)
    freqs = np.fft.rfftfreq(N, d=1.0 / fs)
    idx_100 = int(np.argmin(np.abs(freqs - 100.0)))
    idx_1k = int(np.argmin(np.abs(freqs - 1000.0)))
    lf_band = (freqs >= 100.0) & (freqs <= 500.0)

    x_ref = x_rec[ref_idx] - np.mean(x_rec[ref_idx])
    X_ref = X[ref_idx]
    reports = []
    for m in range(M):
        xm = x_rec[m] - np.mean(x_rec[m])
        # 第 1 关: 允许 ±2 样本轻微偏心的归一化互相关符号 + 低频复相干相位
        cc = [np.dot(xm, np.roll(x_ref, s)) / (np.linalg.norm(xm) * np.linalg.norm(x_ref) + 1e-12)
              for s in range(-2, 3)]
        peak_val = float(cc[int(np.argmax(np.abs(cc)))])
        phi_lf_deg = float(np.rad2deg(np.angle(np.sum(X[m, lf_band] * np.conj(X_ref[lf_band])))))

        # 第 2 关: 100 Hz / 1 kHz 相对幅相 (±2 频点平均抗泄漏)
        def band_ratio(idx_c):
            sl = slice(max(1, idx_c - 2), idx_c + 3)
            return np.sum(X[m, sl] * np.conj(X_ref[sl])) / (np.sum(np.abs(X_ref[sl]) ** 2) + 1e-12)

        r100, r1k = band_ratio(idx_100), band_ratio(idx_1k)
        dL_100 = float(20.0 * np.log10(max(abs(r100), 1e-8)))
        dL_1k = float(20.0 * np.log10(max(abs(r1k), 1e-8)))
        dphi_100 = float(np.rad2deg(np.angle(r100 * (1.0 if peak_val >= 0 else -1.0))))

        status = "PASS"
        if peak_val < -0.75 and abs(abs(phi_lf_deg) - 180.0) < 25.0:
            status = "FAIL_POLARITY_INVERTED"
        elif abs(dL_1k) > 1.5:
            status = "FAIL_SENSITIVITY_OUT_OF_SPEC"
        elif abs(dL_100 - dL_1k) > 1.5 or abs(dphi_100) > 8.0:
            status = "FAIL_100HZ_ACOUSTIC_LEAK"
        reports.append({"mic": m + 1, "status": status, "corr": peak_val,
                        "dL_1k_dB": dL_1k, "dL_100_dB": dL_100, "dphi_100_deg": dphi_100})
    return reports
```

**失效边界**：若非隔音车间存在 $50/60\ \mathrm{Hz}$ 工频干扰及其二次谐波 $100\ \mathrm{Hz}$，须保证测试声压 $\ge 85\ \mathrm{dB\ SPL}$，或将低频检校点改用与工频互质的 **$115\ \mathrm{Hz}$** 频点；对轻微可修的低频相偏，须采用数字双二阶 IIR 均衡而非纯整数延迟补偿。

<a name="sec-3-4-5"></a>

#### 3.4.5 算法 3.6：2024–2026 可微阵列几何协同设计与多形态终端选型

**物理直觉**：传统硬件研发常陷入“工业设计先打孔 → 声学算法事后补救”的割裂循环。2024–2026 年的前沿范式把**麦克风三维坐标矩阵 $\mathbf P=[\vec r_1,\dots,\vec r_M]^\top\in\mathbb R^{M\times 3}$** 从固定常量升级为**可微参数**，经由可微导向矢量 $\vec a(f,\vec u;\mathbf P)$、可微稳健波束层（如端到端学习频变 WNG 下限的 WNG-MVDR，[Deng 等，Interspeech 2026](https://arxiv.org/abs/2606.24137)）或显式 3D 坐标驱动动态卷积（Geo-DConv + TACT，[Liu 等，Interspeech 2026](https://arxiv.org/abs/2607.18658)），与后端神经增强/SELD 网络联合反向传播，在满足机械壳体包围盒与最小工艺间距约束下，自动搜索任务最优布阵。同时，针对非球面复杂刚体（如人形机器人头部），[Tourbabin 与 Rafaely（2024）](https://arxiv.org/abs/2401.03286) 以广义头相关传递函数（GHRTF）的有效秩作为曲面布阵优化目标；[Yang 等（NeurIPS 2024）](https://arxiv.org/abs/2406.19959) 发布的 RealMAN 32 麦嵌套复合阵真录基准，则为跨线/圆/面/3D 子阵的几何泛化提供了统一标尺。

**带机械约束的投影梯度联合优化公式**：设后端神经网络参数为 $\Theta$、任务损失为 $\mathcal L_{\mathrm{task}}$（如多通道 SI-SDR 或 SELD 定位误差）、可行机械安装域为凸集或曲面 $\mathcal C$（包围盒边界）、最小焊盘/声孔工艺间距为 $d_{\min}$，则联合优化目标与每步投影梯度更新写为：

$$\begin{aligned}
\min_{\mathbf P\in\mathcal C,\,\Theta}\;
&\mathcal L_{\mathrm{task}}\bigl(\mathbf P,\Theta\bigr)
+\lambda_{\mathrm{gap}}\sum_{1\le i<j\le M}\max\bigl(0,\,d_{\min}-\|\vec r_i-\vec r_j\|_2\bigr)^2,\\
\mathbf P^{(t+1)}&=\Pi_{\mathcal C}\!\left(\mathbf P^{(t)}-\eta_p\nabla_{\mathbf P}\mathcal L_{\mathrm{total}}\right).
\end{aligned}\tag{3-30}$$

其中 $\Pi_{\mathcal C}$ 将越界坐标投影回壳体允许区域（如条形音箱面板、眼镜腿曲面或球面壳层）。

**算法 3.6 流程图（可微阵列几何与后端神经前端协同优化）**：

```text
+-----------------------+    +-------------------------------------+
| 可微坐标张量 P:(M, 3) | -> | 可微声学前向 (导向/RIR/Geo-DConv)   |
| + 训练注入装配抖动 δp |    | 生成对应布阵的多麦观测 X(P)         |
+-----------------------+    +-------------------------------------+
            ^                                   |
            | 投影梯度更新 Π_C                  v
+-----------------------+    +-------------------------------------+
| 壳体包围盒投影 Π_C    | <- | 后端可微波束 / 神经增强 / SELD Θ    |
| + 最小间距 d_min 排斥 |    | 联合反传 ∇_P L_task + ∇_Θ L_task    |
+-----------------------+    +-------------------------------------+
```

**算法 3.6 可执行伪代码（带壳体包围盒与最小间距约束的坐标协同更新）**：

```python
def diff_geometry_step(P, grad_task_P, box_min, box_max, d_min=0.012,
                       lam_gap=50.0, lr_p=1e-3, jitter_std=0.001):
    """单步可微阵列几何投影梯度更新 (训练前向对 P 注入 jitter_std 防公差过拟合)"""
    M = P.shape[0]
    grad_gap = np.zeros_like(P)
    # 最小声孔工艺间距排斥梯度: 防止两颗麦在优化中重合
    for i in range(M):
        for j in range(i + 1, M):
            diff = P[i] - P[j]
            dist = float(np.linalg.norm(diff)) + 1e-12
            if dist < d_min:
                coeff = -2.0 * lam_gap * (d_min - dist) / dist
                grad_gap[i] += coeff * diff
                grad_gap[j] -= coeff * diff
    P_next = P - lr_p * (grad_task_P + grad_gap)
    # 投影回机械壳体允许包围盒 [box_min, box_max]
    P_next = np.clip(P_next, box_min, box_max)
    return P_next
```

**玩具例与失效边界**：在总长 $10\ \mathrm{cm}$、最小工艺间距 $1.5\ \mathrm{cm}$ 的条形面板上优化 4 麦坐标，以 $1$～$8\ \mathrm{kHz}$ 宽带旁瓣峰值与低频 WNG 联合损失为目标，梯度优化会自动把初始均匀坐标 $\{0,3.33,6.67,10\}\ \mathrm{cm}$ 微调为类似最小冗余非均匀布阵（如 $\{0,1.6,5.8,10\}\ \mathrm{cm}$），在保持主瓣宽度不变下把 $6$～$8\ \mathrm{kHz}$ 高频栅瓣峰值再压低 $3$～$5\ \mathrm{dB}$。**失效边界**：① 真实机壳衍射与风道散射无法直接用自由场平面波求导，若忽略刚体散射会出现 Sim-to-Real 鸿沟，需结合代理声学模型或实测流形插值；② 若未在训练期向 $\mathbf P$ 注入 $\pm 1\ \mathrm{mm}$ 随机位置抖动，优化出的布阵容易对量产装配公差过度敏感。

**四大主流多形态终端几何选型定量对比表**：

| 终端形态 | 典型几何与麦数 | 孔径 / 关键边界 | 核心声学瓶颈 | 推荐几何与后端路线 |
|---|---|---|---|---|
| **智能音箱** | $6+1$ 均匀圆阵（UCA） | $D\approx 7.5$～$9.3\ \mathrm{cm}$；水平 $f_*\approx 4.3$～$5.3\ \mathrm{kHz}$ | 空心环 $J_0$ 零点盲区（$2.8$～$3.5\ \mathrm{kHz}$）；强机身外放回声 | $6+1$ 中心麦填平 $J_0$ 零点 + 宽带 SRP/圆谐波束 + 多通道 AEC |
| **会议条形阵** | 4～8 麦 ULA 或 9 麦谐波嵌套阵 | $D\approx 15$～$32\ \mathrm{cm}$；单侧 $\pm 90^\circ$ | 端射 $1/\cos\theta$ 退化、宽带栅瓣与会议桌梳状反射 | 谐波嵌套子阵分频覆盖 + 贴面低高度安装 + 线性/神经 MVDR |
| **AR 眼镜** | 4～6 麦非规则耳柄与鼻梁阵 | 局部间距 $1$～$2\ \mathrm{cm}$、跨镜腿 $\approx 14\ \mathrm{cm}$ | 极小孔径低频 WNG 红线、强头部遮挡散射与配戴姿态变化 | 一阶端射 DMA 配合带限均衡；跨拓扑用球谐域 AmbiDrop（[Tatarjitzky 与 Rafaely，2025](https://arxiv.org/abs/2509.14855)）或虚拟麦扩容 Spatial-Magnifier（[Meta Reality Labs 与 KAIST，2026](https://arxiv.org/abs/2605.04749)） |
| **具身机器人头部** | 8～32 麦刚性球阵或曲面阵 | $D\approx 8.4$～$18\ \mathrm{cm}$；全空间 $4\pi$ | 非球面机身散射流形、电机强自噪声与低频高阶球谐噪底爆炸 | 刚性球/曲面阵按 GHRTF 有效秩布阵（[Tourbabin 与 Rafaely，2024](https://arxiv.org/abs/2401.03286)）+ Tikhonov 模态限幅 + 实测流形自校准 |

![图293：LOCATA 真实多形态麦克风阵列官方原图（机器人头 12 麦、DICIT 15 麦与助听器 4 麦）](../figures/fig293_paper_locata_arrays.png)

图 293 为 LOCATA 挑战赛官方原图，来源为 Evers et al., *IEEE/ACM TASLP* 2020, `arXiv:1909.01008`, CC BY 4.0。三幅实机示意图分别对应 `(a)` 12 麦 NAO 机器人曲面头阵、`(b)` 15 麦 DICIT 嵌套不等距线阵（本章开篇 G03 实录来源）与 `(c)` 4 麦人工头双耳助听器，为上表多形态选型提供公开硬件参照。

**本章微玩具三联动实操**：按顺序运行下面三条命令，把本章**真实宽带防混叠（Toy 03）**、**Vogel 黄金角螺旋阵打散旁瓣（Toy 13）**与**失配场景下用 $O(M)$ 特征域二分加载守住 WNG 红线（Toy 15）**一次跑通：

```bash
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --mode real
.venv/bin/python micro_toys/toy13_acoustic_imaging_clean_sc.py --verify
.venv/bin/python micro_toys/toy15_diff_mvdr_wng.py --verify
```

至此，阵列几何排布、球谐模态、高阶差分、稀疏协同阵、硬件校准与可微几何协同设计的完整体系已全部夯实。从[第 4 章](04_doa-estimation.md)开始，我们将正式进入多通道核心算法篇，从 GCC-PHAT 一步步展开声源定位与三维语义感知。

<a name="sec-3-5"></a>

### 3.5 本章练习

> **适用范围与复现提示**：本章练习默认取 $c=343\ \mathrm{m/s}$，合成音频通用口径见[15 分钟入门指南](00a_quickstart.md)与[音频实验手册](../codes/chapters/ch00/research/05_exercises_and_audio.md)。一键复算可运行 `.venv/bin/python -m codes.chapters.ch03.chapter03_experiments`，分题脚本另见[跨章空间练习脚本](../codes/chapters/ch00/cross_chapter/exercises_spatial.py)、[协同阵协方差练习脚本](../codes/chapters/ch03/coarray_covariance_exercise.py)与[自校准演示脚本](../codes/chapters/ch03/examples/self_calibration_demo.py)。

下表按学习深度将全部 18 题原地分为两档，初学可先完成第一档巩固主线，第二档留到学习第 4、5、14 章时再对照延伸：

| 难度档位 | 练习编号与主题 |
|---|---|
| **基础与核心巩固（15 题）** | **几何与近远场**：[E03-02](#e03-02)（端射越界）、[E03-03](#e03-03)（方位角换算）、[E03-04](#e03-04)（球面波近似）、[E03-14](#e03-14)（近共面高度敏感性）；<br>**差分与空间混叠**：[E03-05](#e03-05)（双麦相减对称性）、[E03-08](#e03-08)（正六边形混叠）、[E03-12](#e03-12)（1% 增益失配音频）、[E03-15](#e03-15)（双频消歧音频）；<br>**协同计数与校准**：[E03-01](#e03-01)（滞后重数）、[E03-06](#e03-06)（方向与相偏）、[E03-09](#e03-09)（互耦正则逆）、[E03-10](#e03-10)（复增益手算）、[E03-13](#e03-13)（带噪参考偏差）、[E03-16](#e03-16)（有锚基线与时延音频）、[E03-18](#e03-18)（MEMS 漏气低频相偏） |
| **★ 进阶与跨章延伸（3 题，可先跳过）** | [E03-07](#e03-07)（虚拟协方差、空间平滑与相干失效 → [第 4 章 §4.6](04_doa-estimation.md#sec-4-6)）；[E03-11](#e03-11)（互质阵滞后孔洞 → [第 4 章 §4.6](04_doa-estimation.md#sec-4-6)）；[E03-17](#e03-17)（刚性球壳散射流形与越界 → [第 5 章 §5.8](05_beamforming.md#sec-5-8)、[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)） |

<a id="e03-01"></a>

#### E03-01：差分位置相同，观测次数也相同吗？

对位置 $\{0,1,2,3,4,5\}$ 和 $\{0,1,2,3,7,11\}$，枚举全部有序麦对，包括同一麦与自身配对。计算每个差分滞后的重数，并检查重数之和。位置单位为半波长。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-01">
<summary>查看思路提示与独立解答（卷三 · E03-01）</summary>

- **思考切入点**：先枚举全部 $6\times 6=36$ 个有序阵元对 $(p_i,p_j)$ 的位置差 $p_i-p_j$，统计各整数滞后的出现重数并核对重数总和是否等于 $M^2$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-01](../solutions/exercises/ch03.md#e03-01)
</details>

<a id="e03-02"></a>

#### E03-02：把越界时延与大角度误差分开

沿用算例 3-2 的双麦基线：麦 1 在 $x=0$、麦 2 在 $x=d=4\ \mathrm{cm}$，取 $c=343\ \mathrm{m/s}$，有向时差 $\tau_{12}=-\tau_{21}=d\sin\theta/c$。对真角 $0^\circ$ 和 $85^\circ$ 分别施加 $\pm10\ \mathrm{\mu s}$ 时差扰动并用完整反正弦反算，汇总四组结果的合法性状态，并说明当反正弦输入超出 $[-1,1]$ 时的工程接口记录规范。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-02">
<summary>查看思路提示与独立解答（卷三 · E03-02）</summary>

- **思考切入点**：先对四组扰动分别算出反正弦宗量 $c\hat\tau_{12}/d$，区分落入 $[-1,1]$ 内的大角度偏折与超出 $[-1,1]$ 的物理越界状态。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-02](../solutions/exercises/ch03.md#e03-02)
</details>

<a id="e03-03"></a>

#### E03-03：同一方向为什么会有两个方位角数字？

已知方向单位向量 $\vec u=[-1/2,-1/\sqrt{2},1/2]^\top$。按本书约定——方位角零点为 $+y$、正角转向 $+x$——反算方位角与俯仰角，并将角度重新代回方向向量。再与从 $+x$ 朝 $+y$ 计角的常见数学约定比较。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-03">
<summary>查看思路提示与独立解答（卷三 · E03-03）</summary>

- **思考切入点**：先由 $u_z=\sin\phi_{\mathrm{el}}$ 求出俯仰角，再分别按本书 $\operatorname{atan2}(u_x,u_y)$ 与数学极角 $\operatorname{atan2}(u_y,u_x)$ 反解方位角并代回验算。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-03](../solutions/exercises/ch03.md#e03-03)
</details>

<a id="e03-04"></a>

#### E03-04：球面波何时足够接近平面波？

三只麦位于 $(-0.05,0)$、$(0,0)$、$(0.05,0)\ \mathrm{m}$，中心麦作参考，声速为 $343\ \mathrm{m/s}$。声源方向为本书方位角 $30^\circ$，距中心分别为 $0.2,0.5,2,20\ \mathrm{m}$。用真实距离差与平面投影分别计算相对时延，比较三通道时延误差的均方根，并换算为 $4\ \mathrm{kHz}$ 的相位误差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-04">
<summary>查看思路提示与独立解答（卷三 · E03-04）</summary>

- **思考切入点**：先由三维欧氏距离 $\|\vec p-\vec r_m\|_2$ 算出精确球面波相对中心麦的时延，再减去平面波内积投影时延，求三通道均方根误差并换算为 $4\ \mathrm{kHz}$ 相位差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-04](../solutions/exercises/ch03.md#e03-04)
</details>

<a id="e03-05"></a>

#### E03-05：前后对称为什么不一定是 8 字形？

两个理想全向麦间距 $1\ \mathrm{cm}$，声速 $343\ \mathrm{m/s}$，频率 $1\ \mathrm{kHz}$。先计算不加电延迟的 $y=x_1-gx_2$，分别取 $g=0,0.5,1$，比较前端射、后端射和正横的幅度。再令 $g=1$，给后路增加 $d/c$ 延迟，比较两个端射方向。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-05">
<summary>查看思路提示与独立解答（卷三 · E03-05）</summary>

- **思考切入点**：先写出不加电延迟时前端射、后端射与正横方向的复响应模长 $|1-g e^{\pm\mathrm{j}\phi_{\mathrm d}}|$ 与 $|1-g|$，观察任意实数 $g$ 下前后为何天然对称，再引入后麦延迟 $d/c$ 对比两端射幅值。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-05](../solutions/exercises/ch03.md#e03-05)
</details>

<a id="e03-06"></a>

#### E03-06：方向误差还是通道相位误差？

两只同步麦克风位于 $x_1=0$、$x_2=d=8.575\ \mathrm{cm}$，声速为 $343\ \mathrm{m/s}$，频率为 $1\ \mathrm{kHz}$。按 [§2.3](02_basics-signal-model.md#sec-2-3) 的约定，麦 1 是参考通道；麦 2 有未知但在两次观测间不变的相对复增益 $g$。用两个方向已知的窄带校准声源，分别置于 $+30^\circ$ 与 $-30^\circ$，测得两麦复谱之比 $q_\theta=X_2/X_1$ 分别为 $1.2e^{\mathrm{j}75^\circ}$ 和 $1.2e^{-\mathrm{j}15^\circ}$。

求两次理想导向比与通道复增益 $g$；若漏做校准把 $g$ 当作 $1$，仅凭 $+30^\circ$ 观测相位反推角度会偏多少？最后说明为何单条未知方向观测无法同时分开方向与相位误差。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-06">
<summary>查看思路提示与独立解答（卷三 · E03-06）</summary>

- **思考切入点**：先写出 $+30^\circ$ 与 $-30^\circ$ 两处的理想导向比 $e^{+\mathrm{j}\kappa d\sin\theta}$，用实测复谱比 $q_\theta$ 除以理想比值反解复增益 $g$，再对比漏校时的相位反演偏差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-06](../solutions/exercises/ch03.md#e03-06)
</details>

<a id="e03-07"></a>

#### E03-07：从三麦协方差构造虚拟四阵元统计量

承接 §3.3.2 的物理位置 $p=\{0,1,3\}$（单位半波长）与两不相关单位功率源（$0^\circ,+30^\circ$、噪声方差 $0.1$），验证由 $T_{ij}=r[i-j]$ 拼成的 $4\times4$ 虚拟 Toeplitz 矩阵的共轭对称性、特征值与物理通道数，再分别检验单快拍有限样本非半正定反例、空间平滑恢复半正定性，以及相干源失效反例。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-07">
<summary>查看思路提示与独立解答（卷三 · E03-07）</summary>

- **思考切入点**：先把 $3\times 3$ 物理协方差元素按位置差映射到滞后 $-3,\dots,+3$，拼成 $4\times 4$ 虚拟 Toeplitz 矩阵 $\mathbf T$，再对比 $\mathbf T$ 与空间平滑阵 $\mathbf R_{\mathrm{ss}}=\frac{1}{4}\mathbf T\mathbf T^H$ 的特征值。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-07](../solutions/exercises/ch03.md#e03-07)
</details>

<a id="e03-08"></a>

#### E03-08：六个通道一起比较，仍会有完全相同的相位吗？

取算例 3-4 的六麦均匀圆环：半径 $r=0.0375\ \mathrm{m}$，按 0 起点极角循环索引 $i=m-1\in\{0,\dots,5\}$（对应物理麦 $m=1,\dots,6$），水平坐标为 $r(\cos i\pi/3,\sin i\pi/3)$，以麦 1（$i=0$ 处的 $(r,0)$）为参考麦。先求精确临界混叠频率 $f_*=c/(\sqrt{3}r)$，检查该频率下的水平 $\theta=0^\circ$ 与 $180^\circ$；再在 $8\ \mathrm{kHz}$ 构造两个不同的水平方向，使完整六维相对导向矢量完全重合，并分析在圆心增设第 $7$ 颗中心麦能否消除这对混叠。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-08">
<summary>查看思路提示与独立解答（卷三 · E03-08）</summary>

- **思考切入点**：将六麦圆环各基线代入整圈相位混叠条件式(3-12)求出临界频率 $f_*$ 与 $8\ \mathrm{kHz}$ 混叠方向对，再检验圆心至圆环参考麦的新增基线是否同样满足整圈条件。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-08](../solutions/exercises/ch03.md#e03-08)
</details>

<a id="e03-09"></a>

#### E03-09：互耦矩阵可逆，为什么补偿后噪声仍然很大？

已知观测 $\vec x=\mathbf C\vec s+\vec n$，其中互耦矩阵为

$$\mathbf C=\begin{bmatrix}1&0.9\\0.9&1\end{bmatrix},$$

$\vec n$ 是混合**之后**加入的独立单位方差噪声，$\mathbb{E}[\vec n\vec n^H]=\mathbf I_2$。比较精确逆与式(3-24)中 $\varepsilon=0.01$ 的正则化解。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-09">
<summary>查看思路提示与独立解答（卷三 · E03-09）</summary>

- **思考切入点**：先求出对称互耦矩阵 $\mathbf C$ 的两个特征值 $1.9$ 与 $0.1$，再对比精确逆的噪声放大因子 $1/\sigma^2$ 与 Tikhonov 正则化因子 $\sigma^2/(\sigma^2+\varepsilon)^2$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-09](../solutions/exercises/ch03.md#e03-09)
</details>

<a id="e03-10"></a>

#### E03-10：从两次复数观测手算一个通道标定系数

可靠的已知输入为 $\vec z=[1,2\mathrm{j}]^\top$，真实通道增益为 $g=1+0.5\mathrm{j}$。两次观测分别加入误差 $\vec n=[0.1,-0.2\mathrm{j}]^\top$，因此测得 $\vec y=[1.1+0.5\mathrm{j},-1+1.8\mathrm{j}]^\top$。按式(3-21)估计增益，求两个残差和残差平方和；再解释 $\vec z=\vec 0$ 时如何处理。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-10">
<summary>查看思路提示与独立解答（卷三 · E03-10）</summary>

- **思考切入点**：先对参考向量 $\vec z$ 取共轭转置算出分子 $\vec z^H\vec y$，再除以分母 $\|\vec z\|_2^2=5$ 得到最小二乘复增益 $\hat g$，最后回代求残差向量 $\vec y-\hat g\vec z$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-10](../solutions/exercises/ch03.md#e03-10)
</details>

<a id="e03-11"></a>

#### E03-11：互质阵有 17 个滞后，为什么虚拟矩阵不能直接取 9 维？

图 10 的互质阵位置为 $\{0,3,4,6,8,9\}$，单位为某个固定设计频率的半波长。枚举全部 $36$ 个有序麦对，求不同滞后集合、重数、缺失位置与连续中心段。和六麦 ULA、六麦嵌套阵比较物理跨度及可直接填成的连续虚拟矩阵维数。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-11">
<summary>查看思路提示与独立解答（卷三 · E03-11）</summary>

- **思考切入点**：先列出全部阵元对的坐标差集合（差分共阵），找出连续无空洞段长度以确定有效自由度。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-11](../solutions/exercises/ch03.md#e03-11)
</details>

<a id="e03-12"></a>

#### E03-12：1% 增益误差怎样变成后方残留？

本题对应算例 3-3 的 $d=1\ \mathrm{cm}$ 双麦一阶差分器，配套四份 $16\ \mathrm{kHz}$、时长 $2\ \mathrm{s}$（$32000$ 点）的可试听合成音频。

设基准传播延迟 $b=2\ \mathrm{ms}$、单程麦间延迟 $\tau=d/c$：前方信号 $F(t)$ 为 $[0.1,0.7)\ \mathrm{s}$ 内的 $1\ \mathrm{kHz}$ 纯音（幅度 $0.25$），后方干扰 $B(t)$ 为 $[0.9,1.5)\ \mathrm{s}$ 内的 $1.6\ \mathrm{kHz}$ 纯音（幅度 $0.25$，首尾均带 $10\ \mathrm{ms}$ 线性渐变）。后麦存在 $+1\%$ 幅度偏差（实际增益 $1.01$）：

$$\begin{aligned}
x_1(t)&=F(t-b)+B(t-b-\tau),\\
x_2(t)&=1.01\bigl[F(t-b-\tau)+B(t-b)\bigr].
\end{aligned}$$

未校准差分输出直接算 $x_1(t)-x_2(t-\tau)$，已知增益补偿输出先除 $1.01$ 再算 $x_1(t)-x_2(t-\tau)/1.01$。请分别计算前段 $1\ \mathrm{kHz}$ 与后段 $1.6\ \mathrm{kHz}$ 在两种处理下的稳态输出幅度及相对分贝值，并与下方 WAV 试听及实读结果核对：

- 双通道原始输入：[播放双麦观测](../codes/chapters/ch03/audio/dma_calibration_array.wav)
- 理想前方差分参考：[播放目标参考](../codes/chapters/ch03/audio/dma_calibration_target.wav)
- $1\%$ 增益失配输出：[播放增益失配输出](../codes/chapters/ch03/audio/dma_calibration_mismatch.wav)
- 已知增益校正输出：[播放已知增益校正输出](../codes/chapters/ch03/audio/dma_calibration_corrected.wav)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-12">
<summary>查看思路提示与独立解答（卷三 · E03-12）</summary>

- **思考切入点**：分别核算未校准差分输出在 $1\ \mathrm{kHz}$ 前方的复响应模长 $|1-1.01e^{-\mathrm{j}2\phi_{\mathrm d}}|$ 与 $1.6\ \mathrm{kHz}$ 后方的残留幅值 $|1-1.01|$，再与除以 $1.01$ 校正后的理想零陷对比。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-12](../solutions/exercises/ch03.md#e03-12)
</details>

<a id="e03-13"></a>

#### E03-13：参考麦带噪时，残差更小为什么仍会标错？

把一个真实通道增益为 $g=2$ 的系统写成 $y_i=2s_i$；输出端暂不加噪声。校准者无法直接取得干净输入 $s_i$，只能测得混有独立误差 $e_i$ 的带噪参考 $z_i=s_i+e_i$。用下面四个等权观测按式(3-21)估计增益：

| 观测 $i$ | 干净输入 $s_i$ | 参考噪声 $e_i$ | 可用参考 $z_i$ | 输出 $y_i$ |
|---|---:|---:|---:|---:|
| $1$ | $1$ | $0.5$ | $1.5$ | $2$ |
| $2$ | $1$ | $-0.5$ | $0.5$ | $2$ |
| $3$ | $-1$ | $0.5$ | $-0.5$ | $-2$ |
| $4$ | $-1$ | $-0.5$ | $-1.5$ | $-2$ |

所有幅度采用相同的示意单位，通道增益无量纲。求最小二乘估计 $\hat g$、拟合残差及平方和，检查可用参考与拟合残差是否正交；再将真实增益 $2$ 直接乘可用参考 $\vec z$，比较两种预测的残差。若把这四个观测完整重复 $100$ 次，估计结果会改变吗？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-13">
<summary>查看思路提示与独立解答（卷三 · E03-13）</summary>

- **思考切入点**：先直接代入式(3-21)计算 $\sum z_i y_i / \sum z_i^2$，观察分母中额外混入的参考噪声能量 $\sum e_i^2$ 如何系统性压低估计值，再检验重复观测是否能消除该衰减偏差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-13](../solutions/exercises/ch03.md#e03-13)
</details>

<a id="e03-14"></a>

#### E03-14：从共面镜像到近共面满秩，离面高度怎样决定法向灵敏度？

四只同步理想麦克风位于 $(0,0,0)$、$(0.04,0,0)$、$(0,0.04,0)$、$(0,0,h)\ \mathrm{m}$，以麦 1 为参考；上下镜像候选方向为 $\vec u_\pm=(0.3,0.4,\pm\sqrt{0.75})^\top$，以 $\vec u_+$ 为真实方向。

请完成三项核算：（1）检验 $h=0$（前三只共面阵）时两镜像方向的相对时延与基线矩阵秩；（2）分别取 $h=0.04,0.004,0.0004\ \mathrm{m}$，求基线矩阵 $\mathbf G$ 的秩、二范数条件数、第三条相对 TDOA 及上下镜像时差间隔；（3）保持前两条水平 TDOA 准确，仅给第三条 TDOA 加上 $+1\ \mathrm{\mu s}$ 误差，按式(3-11)求**无约束线性逆解**，检查法向分量 $u_z$ 变化并说明该向量为何不能直接充当物理方向。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-14">
<summary>查看思路提示与独立解答（卷三 · E03-14）</summary>

- **思考切入点**：由对角基线阵 $\mathbf G=\operatorname{diag}(0.04,0.04,h)$ 逐档算出条件数与镜像时差间隔，再用式(3-11)代入 $\Delta u_{z,\mathrm{lin}}=-c\Delta\tau_z/h$ 检验三档高度下的无约束解是否仍满足 $\|\hat{\vec u}_{\mathrm{lin}}\|_2=1$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-14](../solutions/exercises/ch03.md#e03-14)
</details>

<a id="e03-15"></a>

#### E03-15：允许每频源幅不同，多频还能分开混叠方向吗？

沿用 [E03-08](#e03-08) 的六麦均匀圆环（半径 $r=0.0375\ \mathrm{m}$，参考麦位于 $(r,0,0)$），固定那对按 **$8\ \mathrm{kHz}$ 波长**构造的水平空间混叠方向（切换频率时保持两个几何方向不变）：

$$\vec u=(a,b,0)^\top,\qquad\vec v=(a,-b,0)^\top,$$

其中 $b=(343/8000)/(\sqrt{3}r)\approx0.6601$、$a=\sqrt{1-b^2}\approx0.7512$。设每频只有单一远场声源，但源复幅度随频率未知变化：先用正文 §3.2.3 式(3-14)逐频消去未知公共复幅度，比较 $4\ \mathrm{kHz}$ 与 $8\ \mathrm{kHz}$ 下的归一化残差；再结合六声道合成音频核验浮点与 PCM16 实读残差；最后给出一个倍频关系下依然共同混叠的线阵反例。

配套试听（随仓合成 PCM，按顺序对听）：

- [圆心源参考：单声道](../codes/chapters/ch03/geometry_audio/geometry_reference.wav)
- [方向 $\vec u$：六声道观测](../codes/chapters/ch03/geometry_audio/geometry_u.wav)
- [方向 $\vec v$：六声道观测](../codes/chapters/ch03/geometry_audio/geometry_v.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch03/geometry_audio/MANIFEST.json)。


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-15">
<summary>查看思路提示与独立解答（卷三 · E03-15）</summary>

- **思考切入点**：分别在 $4\ \mathrm{kHz}$ 与 $8\ \mathrm{kHz}$ 将真实导向矢量 $\vec a_t$ 按式(3-14)向候选导向 $\vec a_c$ 做最小二乘投影以求出 $\rho_f$ 与归一化残差 $\eta_f$，再对倍频 ULA 检验整圈栅瓣条件。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-15](../solutions/exercises/ch03.md#e03-15)
</details>

<a id="e03-16"></a>

#### E03-16：已知方向能把麦克风位置与固定时延分开吗？

两只理想全向麦克风中，参考麦 1 位于原点，待标定麦 2 位于未知三维基线 $\vec b=(b_x,b_y,b_z)^\top$（$\mathrm{m}$），且麦 2 的采集通道比麦 1 多出恒定的固定相对时延 $\delta_t$（$\delta_t>0$ 表示额外滞后，采样时钟无频率漂移），声速 $c=343\ \mathrm{m/s}$。

依次从已知的 $+x,-x,+y,+z$ 四个远场方向播放标定声源，测得有向到达时差 $\tau_q=t_{2,q}-t_{1,q}$ 如下表。表内数值由真值 $\vec b=(0.04,0.03,0.02)^\top\ \mathrm{m}$ 与 $\delta_t=20\ \mathrm{\mu s}$ 合成，反演时只用方向、时差和声速：

| 已知训练方向 | 观测 $\tau_q$（μs） |
|---|---:|
| $+x$ | $-96.62$ |
| $-x$ | $+136.62$ |
| $+y$ | $-67.46$ |
| $+z$ | $-38.31$ |

请完成以下分析与计算：（1）建立同时包含未知三维基线与固定时延的线性标定方程，反解四个未知参数，并用未参加拟合的留出方向 $(0.6,0.8,0)^\top$ 预测时差；（2）若把四个训练方向换成水平方位 $0^\circ,90^\circ,180^\circ,270^\circ$、共同俯仰角 $30^\circ$，检查方向矩阵与增广矩阵的秩，说明能否唯一分开高度与固定时延；（3）结合 $500\ \mathrm{Hz}$ 合成音频核验 PCM16 相位反演结果。

配套试听（随仓合成 PCM，按顺序对听）：

- [源参考：单声道](../codes/chapters/ch03/baseline_audio/baseline_source.wav)
- [$+x$训练：双声道](../codes/chapters/ch03/baseline_audio/baseline_train_px.wav)
- [$-x$训练：双声道](../codes/chapters/ch03/baseline_audio/baseline_train_nx.wav)
- [$+y$训练：双声道](../codes/chapters/ch03/baseline_audio/baseline_train_py.wav)
- [$+z$训练：双声道](../codes/chapters/ch03/baseline_audio/baseline_train_pz.wav)
- [留出方向：双声道](../codes/chapters/ch03/baseline_audio/baseline_heldout.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch03/baseline_audio/MANIFEST.json)。


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-16">
<summary>查看思路提示与独立解答（卷三 · E03-16）</summary>

- **思考切入点**：先拼出增广设计矩阵 $\mathbf D=[-\mathbf U,\,\vec 1_Q]$ 求解线性方程 $\mathbf D\vec p_{\mathrm{cal}}=c\vec\tau$，再检查当全部标定方向共享同一俯仰角时 $-u_{q,z}$ 列与 $\vec 1_Q$ 列是否线性相关。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-16](../solutions/exercises/ch03.md#e03-16)
</details>

<a id="e03-17"></a>

#### E03-17：刚性外壳为什么会让自由场导向矢量算偏角度？

将两只理想全向麦克风对径平齐嵌入半径 $a=5\ \mathrm{cm}=0.05\ \mathrm{m}$（直径 $2a=10\ \mathrm{cm}$）的刚性球壳表面：麦 1 位于 $(-a,0,0)$，麦 2 位于 $(+a,0,0)$，声速 $c=343\ \mathrm{m/s}$。水平远场平面波从 $\theta\in\{20^\circ,30^\circ,45^\circ,60^\circ\}$ 入射。

请推导低频瑞利（Rayleigh）散射极限（$\kappa a\ll1$）与高频伍德沃思（Woodworth）爬行波绕射（$\kappa a\gg1$）下的跨麦时差 $\tau_{21}=t_2-t_1$，求误按自由场孔径 $2a$ 反推方位角时的偏差及越界临界角。配套[刚性球散射与声孔漏气核](../codes/chapters/ch03/core/baffle_and_vent.py)用截断球谐和核对低频极限，其中函数 `tau_10_sphere_s`（采用 0 起点通道下标 $i\in\{0,1\}$ 对应麦 1、麦 2）由逐频主值相位差除以 $-2\pi f$ 得到（跨频比较需先选定相位展开或时域到达定义）。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-17">
<summary>查看思路提示与独立解答（卷三 · E03-17）</summary>

- **思考切入点**：先分别写出低频 Kuhn 散射时差 $3a\sin\theta/c$ 与高频 Woodworth 爬行波时差 $a(\theta+\sin\theta)/c$，再除以自由场最大时差 $2a/c$ 求反演偏角与越界临界角。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-17](../solutions/exercises/ch03.md#e03-17)
</details>

<a id="e03-18"></a>

#### E03-18：1 kHz 灵敏度配对合格，为什么 100 Hz 相位会差出 24.6°？

两颗间距 $d=2\ \mathrm{cm}=0.02\ \mathrm{m}$ 的微型 MEMS 麦克风组成一阶心形差分阵列（声速 $c=343\ \mathrm{m/s}$）。密封完好的前麦 1 声孔—背腔一阶高通截止频率为 $f_{c1}=25\ \mathrm{Hz}$；后麦 2 因泡棉密封垫圈存在微米级装配缝隙，等效声学漏气高通极点上移至 $f_{c2}=80\ \mathrm{Hz}$。

在本书前向核 $e^{-\mathrm{j}2\pi ft}$ 下，请依次分析：（1）写出因果一阶高通复频率响应，检验 $1\ \mathrm{kHz}$ 出厂灵敏度抽检能否发现异常；（2）计算 $100\ \mathrm{Hz}$ 处的通道相位失配，并与两麦最大物理传播相位对比；（3）核算该微漏气对 $100\ \mathrm{Hz}$ 一阶心形波束前后比（FBR）的破坏。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-18">
<summary>查看思路提示与独立解答（卷三 · E03-18）</summary>

- **思考切入点**：先写出因果一阶高通响应 $H(f)=\frac{\mathrm{j}f/f_c}{1+\mathrm{j}f/f_c}$ 的幅值与相角 $\arctan(f_c/f)$，分别代入 $f_{c1}=25\ \mathrm{Hz}$ 与 $f_{c2}=80\ \mathrm{Hz}$ 核算 $1\ \mathrm{kHz}$ 与 $100\ \mathrm{Hz}$ 的幅相失配，再代入心形差分求前后比。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-18](../solutions/exercises/ch03.md#e03-18)
</details>

---

> 📄 本篇信息：配图 15 张（含 2 张真实音频听诊波形语谱图） ｜ [回首页](00_overview.md)
