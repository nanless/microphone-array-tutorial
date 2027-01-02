🌐 **简体中文** ｜ [English](../chapters_en/03_array-geometry.md)

> 第 3 章 · [导读首页](00_overview.md) ｜ 上一篇：[第 2 章](02_basics-signal-model.md) ｜ 下一篇：[第 4 章](04_doa-estimation.md) · 数学预备：[第 0 章关卡 1B](00_math-foundations.md#sec-0-2)

---

## 3. 阵列几何形态与硬件校准

> **章首导航**
> - **按基础直跳**：**零基础读者**请先花 30 秒听下方 G03 极性反相实录，再沿 **1D 线阵 → 差分阵 → 2D 圆环 → 3D 球阵 → 稀疏棋子游戏 → 校准** 顺序通读；**硬件 / 音频工程师**可直跳 [§3.2.1 灵魂门槛 2（空间混叠宽带打假）](#sec-3-2-1)、[§3.3 稀疏四棋拼七麦](#sec-3-3) 与 [§3.4 失配公差与低频漏气](#sec-3-4)。
> - **三档参考耗时**：速览 **25 分钟**（听 G03 + 抓灵魂门槛 2 与选型清单）｜ 精读 **70 分钟**（手算 1D/DMA/2D 算例与棋子游戏）｜ 动手 **105 分钟**（跑通 Toy 03 与核心习题）。
> - **跨章接力棒**：承接[第 2 章](02_basics-signal-model.md)的导向矢量与 DSB 手电筒模型；本章按从 1D 到 3D 的自然顺序讲透几何布局、空间混叠宽带打假、四棋拼七麦稀疏直觉与硬件校准；下一站[第 4 章](04_doa-estimation.md)将在这套坐标与流形底座上展开声源定位（DOA）算法。

### 开篇 30 秒实听：一路麦克风极性焊反，人声能跌掉多少？

阵列波束全靠各麦克风之间的相位关系配合。调低耳机音量，先听下面两段真实普通话女声（**真实音频听诊室 G03**，同组共用同一导出增益，数据说明见[听诊室数据说明](../assets/real_audio_clinic/NOTICE.txt)）：

| 试听音频（G03 · 同组共增益） | 实测目标电平 | 直观听感与故障机理 |
|---|---:|---|
| 1. [1 麦极性反相直接相加](../assets/real_audio_clinic/audio/g03_polarity_flip_disaster.wav) | **`-32.42 dB`** | 一条 PDM 时钟或差分线反相 $180^\circ$，正对前方的直达人声自我抵消，只剩空洞发薄的残余 |
| 2. [翻转符号校正极性后相加](../assets/real_audio_clinic/audio/g03_polarity_fixed.wav) | `0.00 dB`（基准） | 恢复一致极性后，两路波形严丝合缝同相叠加，清晰自然女声立刻完整回来 |

一耳朵就能听出，硬件排布与通道一致性直接决定阵列生死。本章围绕三个核心问题展开：麦克风摆在什么位置（1D / DMA / 2D / 3D）、高频越过半波长红线后为什么宽带语音还没崩，以及真实产线的硬件失配该怎样预算与校准。

<a name="sec-3-1"></a>

### 3.1 形态总览与全书统一三维坐标系

![图8 常见麦克风阵列几何形态](../figures/fig08_geometries.png)

图 8 汇总了工业界与研究中最常见的八种几何构型：`(a)/(b)` 同一对双麦基线按来波方向分为**端射（endfire）**与**正横（broadside）**两种工作态；`(c)` 4 麦均匀线阵（ULA）把孔径集中到单轴；`(d)` 4 麦方阵与 `(e)` 6+1 麦均匀圆阵（UCA）展开二维水平面覆盖；`(f)` 32 麦斐波那契球阵铺满三维空间；`(g)` 12 麦对数螺旋阵用非周期排布打散周期栅瓣；`(h)` 分布式非规则阵靠米级跨度换取空间分集，但须解决跨设备时钟同步。

先澄清一个常见误解：**把全向麦克风摆成线阵或圆阵后，硬件本身并不会自动长出波束主瓣**。几何位置只决定了声波在各通道留下的到达时差，真正的指向主瓣与零陷是由后端加权算法合成出来的。下表给出六类主流几何的快速选型参照：

| 形态 | 几何覆盖 | 核心优势 | 主要局限 | 典型载体 |
|---|---|---|---|---|
| **均匀线阵（ULA）** | 单侧一维 $\pm90^\circ$ | 同麦数同间距下单轴孔径最大，具平移不变性 | 存在绕轴锥面模糊；靠近端射测角误差急剧放大 | 条形音箱、电视条 |
| **均匀圆阵（UCA）** | 水平 $360^\circ$ | 水平各方位投影孔径均衡，无端射死角 | 单层共面存在上下半空间镜像歧义 | 桌面音箱、圆盘会议麦 |
| **方阵／平面阵** | 单侧半空间 | 两条正交基线可联合估计方位角与俯仰角 | 阵列平面两侧对称方向时延相同 | 墙面或屏幕嵌入式终端 |
| **球阵（刚性／开放）** | 全空间 $4\pi$ | 三维各方向灵敏度均匀，可直接展开球谐模式 | 体积与成本高；开放球存在球贝塞尔零陷 | 机器人听觉头、声学相机 |
| **螺旋／非周期阵** | 视是否共面定 | 短长基线兼顾宽带，非周期布局打散周期栅瓣 | 无平移不变结构，需按频带核查全视场歧义 | 声学成像相机 |
| **分布式／非规则阵** | 视三维张角定 | 米级跨度提供高空间分集与近场三维能力 | 各节点晶振漂移与路径损耗悬殊，依赖同步标定 | 多节点会议室、机器人网 |

<a name="sec-3-1-1"></a>

#### 3.1.1 从三维坐标到导向矢量与四套坐标系对照

遵循全书 **N1 符号规范**，本章物理麦克风编号统一采用 **1 起点 $m=1,2,\dots,M$**，以**麦 1**（坐标 $\vec r_1$）为默认参考阵元；仅在等比求和、圆环极角循环或整数格点坐标差时，显式改用 0 起点循环下标 $i,j=0,\dots,M-1$。沿 $+x$ 轴排列的均匀线阵坐标写作 $\vec r_m=((m-1)d,0,0)^\top$，半径为 $r$ 的 $M$ 麦水平均匀圆阵坐标写作 $\vec r_m=(r\cos\alpha_i,r\sin\alpha_i,0)^\top$（其中 $i=m-1$、极坐标位置角 $\alpha_i=2\pi i/M$，相邻弦长 $2r\sin(\pi/M)$）。

约定水平方位角 $\theta$ 从 $+y$ 顺时针朝 $+x$ 为正、俯仰角 $\phi_{\mathrm{el}}$ 从水平面朝 $+z$ 为正，将三维声源方向角 $(\theta,\phi_{\mathrm{el}})$ 拆解为单位方向向量 $\vec u$，则任意三维阵列的相对传播时延 $\tau_{m1}=t_m-t_1$ 与自由场远场导向矢量第 $m$ 个分量统一由内积给出：

$$\begin{aligned}
\vec u&=\begin{bmatrix}
\sin\theta\cos\phi_{\mathrm{el}}\\
\cos\theta\cos\phi_{\mathrm{el}}\\
\sin\phi_{\mathrm{el}}
\end{bmatrix},\\
\tau_{m1}&=-\frac{(\vec r_m-\vec r_1)^\top\vec u}{c},\\
a_m(f,\vec u)&=e^{-\mathrm{j}2\pi f\tau_{m1}}.
\end{aligned}\tag{3-1}$$

参考麦 1 恒有 $\tau_{11}=0$、$a_1=1$。把空间中每个方向 $\vec u$ 对应的导向矢量 $\vec a(f,\vec u)$ 汇集起来，就是**阵列流形（array manifold）**——可以把它直接想成一张“**方向 → 多麦复数相位指纹**”的查找表。整座阵列做刚体平移不改变 $\vec r_m-\vec r_1$，改选参考麦也仅乘以公共相位因子。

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

### 3.2 从 1D 线阵、差分阵到 2D 圆环与 3D 球阵

这一节按物理维度从简到繁逐层推进：先吃透 **1D 均匀线阵**的主瓣、空间混叠与宽带打假，再看 **1 cm 耳机柄一阶差分阵**怎样在小孔径下变出心形指向，最后跃升到 **2D 圆环与 3D 球阵**打破镜像模糊，并收束为四条选型规律。

<a name="sec-3-2-1"></a>

#### 3.2.1 一维均匀线阵（ULA）：波束图解剖、空间混叠与宽带打假（灵魂门槛 2）

先把最经典的 1D 均匀线阵放在显微镜下看清。设 $M$ 只麦克风沿 $+x$ 轴等距排列（间距 $d$，0 起点循环索引 $i=0,\dots,M-1$ 对应物理麦 $m=i+1$），相邻两麦残余相位差 $\psi=\frac{2\pi d}{\lambda}(\sin\theta-\sin\theta_0)$。由有限等比求和（复相量约定见[第 0 章 §0.2.2](00_math-foundations.md#sec-0-2-2)），等权 DSB 幅度响应为离散狄利克雷核，正横方向（$\theta_0=0^\circ$）的窄主瓣宽度近似为：

$$\begin{aligned}
\bigl|B(f,\theta;\theta_0)\bigr|
&=\left|\frac{\sin(M\psi/2)}{M\sin(\psi/2)}\right|
\quad(\psi\neq 2k\pi),\\
\mathrm{HPBW}&\approx\frac{0.886\,\lambda}{Md}.
\end{aligned}\tag{3-2}$$

先看下面这张 8 麦半波线阵的全景解剖图，把主瓣、半功率宽度、第一旁瓣与零陷四个要素一眼认准（窄屏可[查看原图](../figures/fig188_ula_beampattern_anatomy.png)）：

![图188：均匀线阵波束方向图全景解剖（8 麦，d=λ/2，瞄准 0°）](../figures/fig188_ula_beampattern_anatomy.png)

读图 188 抓住四个刻度：正中绿色区域是瞄准目标的 **主瓣（$0\ \mathrm{dB}$）**，两侧跌至 $-3\ \mathrm{dB}$ 处测得 **半功率波束宽 $\mathrm{HPBW}=12.8^\circ$**；主瓣左右紧挨着天然完全消音的 **零陷（$\pm 14.5^\circ,\pm 30^\circ$）**；而 **第一旁瓣仍高达 $-12.8\ \mathrm{dB}$**，意味着旁侧强干扰还会从这里漏进来。

**算例 3-1（4 麦紧凑 ULA 主瓣宽度检查）**：取 $M=4$、$d=3\ \mathrm{cm}$（物理跨度 $9\ \mathrm{cm}$，狄利克雷尺度 $Md=12\ \mathrm{cm}$）、瞄准正横 $0^\circ$：

- **在 $1\ \mathrm{kHz}$（近似式彻底失效）**：$\lambda=0.343\ \mathrm{m}$，硬套式(3-2)会算出荒谬的 $145.1^\circ$；代入精确狄利克雷核，扫到端射 $90^\circ$ 时增益仅跌到 $|B(90^\circ)|\approx 0.8208$（$-1.72\ \mathrm{dB}$），根本没碰到 $-3.01\ \mathrm{dB}$ 线，整个可视域**不存在半功率交点**；
- **在 $8\ \mathrm{kHz}$（主瓣变窄，但须查栅瓣）**：$\lambda=4.29\ \mathrm{cm}$，式(3-2)给出 $18.14^\circ$，精确求根为 **$18.73^\circ$**。此时 $d/\lambda\approx 0.700$，瞄准正横 $0^\circ$ 尚无栅瓣，但一旦转向 $\theta_0=60^\circ$，就会在 $\theta=\arcsin(\sin 60^\circ - 1/0.700)\approx -34.27^\circ$ 处冒出一座 $0\ \mathrm{dB}$ 等高栅瓣！

---

**灵魂门槛 2：4 cm 音箱在 4.3 kHz 以上就会混叠，为什么 16 kHz 语音没当场崩掉？**

这是几乎所有初学者都会问的灵魂拷问：**常见桌面音箱与条形阵列的麦克风间距约 $d=4\ \mathrm{cm}$，按半波长安全线 $d\le\lambda/2$ 一算，无混叠上限只有 $f_{\mathrm{alias}}=c/(2d)=343/0.08\approx 4.29\ \mathrm{kHz}$；可主流语音前端全是 $16\ \mathrm{kHz}$ 采样（覆盖到 $8\ \mathrm{kHz}$），为什么 4.3～8 kHz 并没有把定位和语音识别彻底搞崩？**

答案分两步拆开——先看单频为什么会“闹鬼”，再看宽带语音怎么靠“多频投票”当场打假：

**第一步（单频为什么会冒出 0 dB 假影）：30 秒口算 $d=4\ \mathrm{cm}$ 在 $8.575\ \mathrm{kHz}$ 处**。空间等距排麦与时域等距采样完全对偶（时域怕 $f_s<2f_{\max}$，空间怕 $d>\lambda/2$）。代入 $d=0.04\ \mathrm{m}$、$f=8.575\ \mathrm{kHz}$，声波波长恰好等于麦距 $\lambda = 343/8575 = 0.04\ \mathrm{m} = d$！此时：

- 来自正横 $\theta=0^\circ$ 的波前同时击中各麦，相邻相位差 $\psi = 0$；
- 来自端射 $\theta=+90^\circ$ 的波前依次扫过各麦，相邻相位差 $\psi = \frac{2\pi d}{\lambda}\sin 90^\circ = 2\pi$——**刚好转满整整一圈，与 $0^\circ$ 的相位指纹分毫不差**！

对照图 93 就能一眼看穿这个机理：`(a)` 当 $d=\lambda$ 时，正横波前与端射波前在所有阵元上采样相位完全重合；`(b)` 8 麦 $d=5\ \mathrm{cm}$ 线阵指向 $+45^\circ$ 时，越过 $4.02\ \mathrm{kHz}$ 后，$0\ \mathrm{dB}$ 栅瓣假影从 $-90^\circ$ 边界切入并随频率升高一路向正横滑移。

![图93：空间混叠机理与均匀线阵栅瓣图谱](../figures/fig93_spatial_aliasing_grating.png)

**第二步（宽带语音怎么“真身不动、假影乱跑”联手打假）**：真实人声不是单一纯音，而是横跨几百赫兹到 $8\ \mathrm{kHz}$ 的**宽带信号**！由栅瓣位置公式 $\sin\theta_g = \sin\theta_{\mathrm{true}} - c/(f d)$ 可见，**真声源角度 $\theta_{\mathrm{true}}$ 不随频率变化，但假影角度 $\theta_g$ 死死绑着频率 $f$ 四处乱跑**！

看下面这张宽带打假图（$8$ 麦、$d=4\ \mathrm{cm}$、真声源 $+30^\circ$，窄屏可[查看原图](../figures/fig189_wideband_grating_lobe_voting.png)）：

![图189：宽带“真身不动、假影乱跑”叠加打假（8 麦，d=4 cm，真声源 +30°）](../figures/fig189_wideband_grating_lobe_voting.png)

读图 189 上下对照简直豁然开朗：

- **上图 `(a)` 单频各自看世界**：在 $6\ \mathrm{kHz}$、$7\ \mathrm{kHz}$、$8\ \mathrm{kHz}$ 下各自都冒出了一座和真峰一样高的 $0\ \mathrm{dB}$ 栅瓣假影，但它们分别落在 **$-68.3^\circ$、$-46.5^\circ$、$-34.9^\circ$**，每个频率各指各的假方向；只有真身在四个频率上齐刷刷钉死在 **$+30^\circ$**。
- **下图 `(b)` 四频功率平均投票**：把四个频点的方向响应加起来求平均，真峰四个频率同心协力稳稳守住 **`0.0 dB`**，而四散乱跑的假影互相拆台，最强假影被直接踩扁到 **`-5.6 dB`**（图 189(b) 实测 `-5.57 dB`，仅剩约 $28\%$ 能量）！如果再把 $4.3\ \mathrm{kHz}$ 以下原本无栅瓣的低中频语音能量（人声主要能量集中在 $0.3$～$3.4\ \mathrm{kHz}$）一并纳入宽带融合，假峰会被压得更低——这就是 $4\ \mathrm{cm}$ 智能音箱在 $16\ \mathrm{kHz}$ 语音下依然稳健工作的全部秘密！

不过也要牢记**失效边界**：若强干扰恰好是 $6\ \mathrm{kHz}$ 以上的**单频啸叫或窄带警报声**（缺乏宽带低频投票），宽带打假依然失效，该频点波束方向图里的栅瓣漏音仍会放进旁向高频噪声。

**10 行宽带三频打假 Python 微代码**：把下面 10 行代码贴进终端，看 4 麦大间距 $d=12\ \mathrm{cm}$ 在单频 $4\ \mathrm{kHz}$ 冒出 `0 dB` 假峰，再看 `2.6 / 3.3 / 4.0 kHz` 三频平均如何把它踩塌：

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

**动手实验（微玩具 Toy 03 与浏览器实验室）**：运行 [Toy 03 空间混叠与三频打假微玩具](../micro_toys/toy03_spatial_aliasing.py) 对照安全间距 $4\ \mathrm{cm}$ 与宽间距 $12\ \mathrm{cm}$ 的单频假峰及三频打假效果（也可在[四麦交互实验室](../assets/readme/lab/array-lab.html)拖动滑块实时观察栅瓣滑移）：

```bash
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --mode baseline
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --break wide_spacing
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --verify
```

**算例 3-2（线阵端射灵敏度：同一个 10 μs 误差在不同方向的反差）**：除了高频栅瓣，1D 线阵还有一处天生短板——**端射压缩**。对有向时差 $\tau_{12}=(d/c)\sin\theta$ 求导反解小误差近似：

$$\begin{aligned}
\frac{\mathrm{d}\tau_{12}}{\mathrm{d}\theta}
&=\frac{d}{c}\cos\theta, &
\delta\theta&\approx\frac{c\,\delta\tau_{12}}{d\cos\theta}.
\end{aligned}\tag{3-3}$$

取 $d=4\ \mathrm{cm}$、$c=343\ \mathrm{m/s}$、亚采样时延误差 $\delta\tau_{12}=10\ \mu\mathrm{s}$（最大物理时延上限 $\tau_{\max}=d/c\approx 116.62\ \mu\mathrm{s}$）：

- **正横方向（$\theta=0^\circ$）**：$\cos 0^\circ=1$，角度偏差仅约 **$4.91^\circ$**（精确反算 $4.92^\circ$）；
- **近端射方向（$\theta=85^\circ$）**：真实时差 $116.17\ \mu\mathrm{s}$ 已紧贴上限。若误差为 $-10\ \mu\mathrm{s}$，精确反算得 $\hat\theta=\arcsin(343\times 106.17\times 10^{-6}/0.04)\approx 65.57^\circ$，偏差暴涨至 **$19.4^\circ$**（约为正横的 $4$ 倍）；若误差为 $+10\ \mu\mathrm{s}$，观测时差 $126.17\ \mu\mathrm{s}>\tau_{\max}$，直接跳出反正弦 $[-1,1]$ 实数定义域，工程接口必须显式标记越界（完整四组核对见 [E03-02](#e03-02)，曲线见下文图 139(b)）。

<a name="sec-3-2-2"></a>

#### 3.2.2 一阶差分阵（DMA）：1 cm 耳机柄怎样做出心形指向（算例 3-3）

看完了 1D 均匀线阵，马上冒出一个现实难题：无线耳机柄只有约 $d=1\ \mathrm{cm}$，在 $1\ \mathrm{kHz}$ 时连波长的三十分之一都不到——按刚才式(3-2)算，等权 DSB 的方向图几乎是个毫无方向感的圆球。微型设备怎么靠 $1\ \mathrm{cm}$ 间距做出“保前方人声、消后方噪声”的心形指向？答案是**一阶差分麦克风阵列（Differential Microphone Array，DMA）**。

如果只把前麦 $x_1$ 与后麦 $x_2$ 直接相减 $x_1(t)-x_2(t)$，由于前后对称只能得到“8 字形”（正横归零、前后一样响，三档实增益对比见 [E03-05](#e03-05)）。要打破前后对称、精准抵消正后方来声，关键动作是**给后麦串入一段等于麦间传播时间 $\tau_0=d/c$ 的电延迟后再相减**：

$$\begin{aligned}
y(t)&=x_1(t)-x_2(t-d/c),\\
Y(f)&=X_1(f)-e^{-\mathrm{j}2\pi fd/c}X_2(f).
\end{aligned}\tag{3-4}$$

先看下面这张直观几何图，把“单位圆弦长 = 差分灵敏度”与四种经典一阶极坐标指向图一次看穿（窄屏可[查看原图](../figures/fig190_dma_cardioid_figure8.png)）：

![图190：一阶差分麦（DMA）单位圆弦长几何与四种经典指向图对照](../figures/fig190_dma_cardioid_figure8.png)

读图 190 左右对照：左图 `(a)` 中相减响应的模长 $|1-e^{\mathrm{j}\psi}|$ 正好是单位圆上点 $(1,0)$ 到 $e^{\mathrm{j}\psi}$ 的**绿线弦长**；当某个方向的声学延迟刚好被电延迟补平使 $\psi=0$ 时，两点重合、弦长归零，形成精准零陷！

调整电延迟与加权比例 $\alpha$，一阶差分方向图 $B(\theta)=\alpha+(1-\alpha)\cos\theta$ 就能在右图四种经典形状间自由切换：**全向（$\alpha=1$）、8 字型（$\alpha=0$）、心形（$\alpha=0.5$，后方 $180^\circ$ 零陷）与超心形（$\alpha=0.25$，零陷移至 $\pm 109.5^\circ$）**。

**算例 3-3（$1\ \mathrm{cm}$ 双麦端射心形差分五步手算）**：取 $d=1\ \mathrm{cm}$（$0.01\ \mathrm{m}$）、$c=343\ \mathrm{m/s}$、$f=1\ \mathrm{kHz}$：

1. **单程时延与间距相角**：$\Delta\tau=d/c\approx 29.15\ \mu\mathrm{s}$，单程相角 $\phi_{\mathrm d}=2\pi f\Delta\tau\approx 0.1832\ \mathrm{rad}\approx 10.50^\circ$。
2. **正后方（$180^\circ$）精确零陷**：后方来声先到后麦、晚 $\Delta\tau$ 到前麦，后麦再被电延迟 $\Delta\tau$ 后两路完全重合，相减 $y(t)=0$ 彻底抵消。
3. **正前方（$0^\circ$）单位圆弦长损耗**：前方来声先到前麦，后麦加上电延迟一共晚了 $2\phi_{\mathrm d}\approx 21.0^\circ$。提出半角因子得 $|1-e^{-\mathrm{j}2\phi_{\mathrm d}}|=2\sin\phi_{\mathrm d}\approx 0.3643$，即前方语音跌了 **$20\log_{10}0.3643\approx -8.77\ \mathrm{dB}$**（小间距极限下归一化形状精确收敛为心形 $\frac{1+\cos\beta}{2}$）。
4. **独立底噪代价（为什么相减反让底噪翻倍）**：两路独立等方差底噪相减时，交叉项为零且 $(-1)^2=+1$，输出噪声功率为 $\sigma_v^2+\sigma_v^2=2\sigma_v^2$（反涨 $+3.01\ \mathrm{dB}$）！目标跌 $8.77\ \mathrm{dB}$ 叠加底噪涨 $3.01\ \mathrm{dB}$，白噪声增益 $\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}(2\sin^2\phi_{\mathrm d})\approx\mathbf{-11.78\ \mathrm{dB}}$——即便后端做 $+8.77\ \mathrm{dB}$ 均衡抬音把人声拉回原响度，电路底噪也会同步暴涨 $+11.78\ \mathrm{dB}$（功率增至 $15.07$ 倍）。
5. **$1\%$ 增益失配的惨烈后果**：若后麦灵敏度仅高 $1\%$（增益 $1.01$），后方残差幅度为 $|1-1.01|=0.01$（相对单麦 $-40\ \mathrm{dB}$），除以失配后前方响应 $|1-1.01e^{-\mathrm{j}2\phi_{\mathrm d}}|\approx 0.3663$，归一化波束零陷瞬间从 $-\infty\ \mathrm{dB}$ 填浅至 **$-31.28\ \mathrm{dB}$**（试听对比见 [E03-12](#e03-12)，高阶差分详见[第 5 章 §5.4.1](05_beamforming.md#sec-5-4-1)）。

<a name="sec-3-2-3"></a>

#### 3.2.3 二维圆环与三维球阵：基线秩、6 麦圆环与刚性球

1D 线阵和双麦差分都只能看清绕阵列轴的一维张角，无法分辨前后与上下。为什么铺成二维平面还留上下镜像、必须垫高第三维才能锁定三维方向？把其余 $M-1$ 只麦相对麦 1 的基线向量 $\vec b_m^\top=(\vec r_m-\vec r_1)^\top$ 叠成 $(M-1)\times 3$ 基线矩阵 $\mathbf G$，式(3-1)即化作下方首行的线性方程组；对四麦正交近共面阵 $\mathbf G=\operatorname{diag}(d,d,h)$，第三条时差扰动 $\Delta\tau_z$ 引起的无约束法向偏移写作末行：

$$\begin{aligned}
\mathbf G\vec u&=-c\vec\tau,\qquad \|\vec u\|_2=1,\\
\Delta u_{z,\mathrm{lin}}&=-\frac{c\,\Delta\tau_z}{h}.
\end{aligned}\tag{3-5}$$

基线矩阵的秩 $\operatorname{rank}(\mathbf G)$ 就是阵列撑开的独立空间维数（对照图 139 与图 46）：

- **$\operatorname{rank}(\mathbf G)=1$（1D 线阵）**：只锁住 $u_x$，剩余方向在单位球上绕轴扫出一圈**锥面模糊**；
- **$\operatorname{rank}(\mathbf G)=2$（2D 平面阵）**：锁住 $(u_x,u_y)$，但 $u_z=\pm\sqrt{1-u_x^2-u_y^2}$ 仍留**上下平面镜像**；
- **$\operatorname{rank}(\mathbf G)=3$（3D 非共面阵）**：至少垫高一颗离面阵元即可唯一锁定三维 $\vec u$；但离面高度 $h$ 不能太薄——如图 46 所示，把 $h$ 从 $40\ \mathrm{mm}$ 压扁到 $0.4\ \mathrm{mm}$（几张 A4 纸厚）时，条件数暴涨百倍，$1\ \mu\mathrm{s}$ 时差抖动就能把法向估计甩出 $[-1,1]$ 物理域（复算见 [E03-14](#e03-14)）。

![图139 几何秩不足镜像模糊与端射 1/cosθ 误差放大](../figures/fig139_rank_ambiguity_endfire_error.png)

![图46 近共面布局的无约束线性分量敏感性与镜像时差](../figures/fig46_near_planar_sensitivity.png)

图 139 左侧完整对照了 `rank=1 / 2 / 3` 的三维模糊消除过程，右侧紧扣算例 3-2 画出 $d=4\ \mathrm{cm}$ 线阵在 $10\ \mu\mathrm{s}$ 误差下从正横 $4.9^\circ$ 飙升至 $85^\circ$ 的 $19.4^\circ$ 偏折与越界区。

**算例 3-4（2D 六麦均匀圆环的关键数字与双频消歧）**：桌面智能音箱常用半径 $r=3.75\ \mathrm{cm}$（直径 $D=7.5\ \mathrm{cm}$）的 6 麦均匀圆环（极坐标间隔 $60^\circ$，相邻弦长恰等于半径 $d=r=3.75\ \mathrm{cm}$）。

1. **精确水平无混叠边界 $d<\lambda/\sqrt{3}$（$5.28\ \mathrm{kHz}$）**：把六边形 6 个顶点按 $y$ 坐标分成三层水平线，相邻层间距为 $d_\perp=\frac{\sqrt{3}}{2}d$。比较正前与正后方向时，要求层距小于半波长 $\frac{\sqrt{3}}{2}d<\lambda/2 \iff d<\lambda/\sqrt{3}\approx 0.577\lambda$，代入得精确临界混叠频率 **$f_*=c/(\sqrt{3}d)\approx 5280.8\ \mathrm{Hz}$**，比单看相邻弦长估算的 $4.57\ \mathrm{kHz}$ 更宽；对偶格充分性证明见 [Tucker 等，IEEE SPL 2022](https://doi.org/10.1109/LSP.2022.3224834) 与[进阶推导专题](../deep-dives/doa-bf-advanced.md#sec-1-1)。一般三维阵列完全混叠的充要条件是全部基线相位差同为整圈：

   $$\begin{aligned}
   \frac{(\vec r_m-\vec r_1)^\top(\vec u-\vec v)}{\lambda}&\in\mathbb{Z}
   \qquad(m=2,\dots,M).
   \end{aligned}\tag{3-6}$$

2. **精确圆环波束宽度**：设 0 起点循环索引 $i=0,\dots,M-1$ 对应第 $m=i+1$ 麦，等权圆环波束响应为：

   $$\begin{aligned}
   \vec u_\theta&=(\sin\theta,\cos\theta,0)^\top,\\
   \psi_i&=\kappa\,\vec r_{i+1}^\top(\vec u_\theta-\vec u_{\theta_0}),\\
   B(f,\theta;\theta_0)&=\frac1M\sum_{i=0}^{M-1}e^{\mathrm{j}\psi_i}.
   \end{aligned}\tag{3-7}$$

   二分求根表明：在 $1\ \mathrm{kHz}$（$D/\lambda\approx 0.219$）时精确 $\mathrm{HPBW}=220.23^\circ$（主瓣跨过半圆，低频指向性极弱）；到 $4\ \mathrm{kHz}$（$D/\lambda\approx 0.875$）时主瓣收窄至 **$47.31^\circ$**。连续圆环极限响应趋近零阶柱贝塞尔函数 $J_0$（第一旁瓣约 $-7.90\ \mathrm{dB}$，详见[附录 C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)）。

3. **为什么圆心常加第 7 颗中心麦（$6+1$ 构型）**：开放圆环在零阶贝塞尔零点 $J_0(\kappa r)=0$（本例 $r=3.75\ \mathrm{cm}$ 对应 **$3.50\ \mathrm{kHz}$**）处出现驻波相消盲区；放在圆心 $r=0$ 的第 7 颗麦恒有 $J_0(0)=1$，永不掉进盲区，一举托底全向模式（但它不消除 $8\ \mathrm{kHz}$ 的水平空间混叠，验证见 [E03-08](#e03-08)）。

4. **高于 $5.28\ \mathrm{kHz}$ 的多频相对流形消歧（图 47）**：由于说话人在不同频点的未知发声复幅度 $\beta$ 各不相同，多频联合判向须先在每频用最小二乘消去 $\beta$，只比较真实导向 $\vec a_t$ 与候选导向 $\vec a_c$ 的归一化空间相干模值 $\rho_f$ 与归一化残差能量 $\eta_f$：

   $$\begin{aligned}
   \hat\beta&=\underset{\beta\in\mathbb{C}}{\arg\min}\|\vec a_t-\beta\vec a_c\|_2^2
   =\frac{\vec a_c^H\vec a_t}{\vec a_c^H\vec a_c},\\
   \rho_f&=\frac{|\vec a_c^H\vec a_t|}{\|\vec a_c\|_2\|\vec a_t\|_2},\\
   \eta_f&=\frac{\|\vec a_t-\hat\beta\vec a_c\|_2^2}{\|\vec a_t\|_2^2}=1-\rho_f^2.
   \end{aligned}\tag{3-8}$$

   ![图47 六麦圆环两方向的多频相对流形比较](../figures/fig47_hexagon_multifrequency.png)

   图 47 演示了 $8\ \mathrm{kHz}$ 下关于 $+x$ 轴对称的混叠方向对 $\vec u$（$48.69^\circ$）与 $\vec v$（$131.31^\circ$）：$8\ \mathrm{kHz}$ 虚线在两处同为 $1$，而 $4\ \mathrm{kHz}$ 实线在假方向 $\vec v$ 压低至 $\rho_f^2=1/9\approx 0.111$（$\eta_f=8/9$），干净解开单频歧义（完整手算与倍频失效反例见 [E03-15](#e03-15)）。

**3D 球阵与刚性挡板效应**：若需覆盖全空间 $4\pi$ 立体角（如 32 麦球阵），悬空**开放球**与实心**刚性球**在第 $l$ 阶球谐模态上的径向增益截然不同（$R$ 为球半径，$h_l^{(2)\prime}$ 为第二类球汉克尔函数导数）：

$$\begin{aligned}
b_l^{\mathrm{open}}(\kappa R)&=4\pi\mathrm{j}^l\,j_l(\kappa R),\\
b_l^{\mathrm{rigid}}(\kappa R)&=\frac{4\pi\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)}.
\end{aligned}\tag{3-9}$$

开放球在球贝塞尔零点 $j_l(\kappa R)=0$ 处彻底盲听（如 $R=4.2\ \mathrm{cm}$ 在 $4.08\ \mathrm{kHz}$ 处 $j_0(\pi)=0$）；刚性球壳激发正交散射波，由朗斯基恒等式保证全频段 $|b_l^{\mathrm{rigid}}(\kappa R)|>0$ 零盲区（详见[附录 C §18.6.3](18_appendix-advanced-math.md#sec-18-6-3) 与[第 14 章 §14.2](14_spatial-wearable-arrays.md#sec-14-2)）。同时注意，刚性外壳散射会把低频跨麦有效时延放大到自由场直径的 $1.5$ 倍，若错用自由场公式反算会引发显著测角偏折（详见 [E03-17](#e03-17)）。

<a name="sec-3-2-4"></a>

#### 3.2.4 四条设计规律、麦数权衡与选型核对清单

把上述 1D～3D 规律收束为四条工程铁律：① 角分辨尺度由电尺寸 $D/\lambda$ 决定；② 阵型须匹配目标覆盖角域与基线秩；③ 刚性壳体与桌面反射必须写进流形；④ **麦数翻倍白噪声增益仅涨 $+3.01\ \mathrm{dB}$，但协方差存储与求逆开销分别按 $O(M^2)$ 与 $O(M^3)$ 飙升**（图 9，窄屏可[查看原图](../figures/fig09_tradeoffs.png)）。

![图9 麦克风数量、理想白噪声增益与数据项规模](../figures/fig09_tradeoffs.png)

立项选型时可按五步核对：① 定语音频带 $[f_{\min},f_{\max}]$ 与覆盖角域（1D 线阵 / 2D 圆阵 / 3D 球阵）；② 由 $f_{\max}$ 锁死无混叠间距（线阵 $c/(2f_{\max})$，6 麦圆环 $c/(\sqrt{3}f_{\max})$）；③ 由 $f_{\min}$ 与外壳包络 $D_{\max}$ 核验低频主瓣，若 $D_{\max}\ll\lambda_{\max}$ 则切入差分／超指向路线；④ 权衡 $M$ 带来的 WNG、干扰自由度（至多 $M-1$）与算力成本；⑤ 复验离面高度条件数、壳体散射、桌面梳状滤波与声孔密封公差。

<a name="sec-3-3"></a>

### 3.3 稀疏阵列与差分协同阵：四棋拼七麦的直觉游戏

<a name="sec-3-3-1"></a>

#### 3.3.1 免复数稀疏尺子游戏：4 颗真实棋子怎么拼出 7 麦孔径？

均匀线阵为了守住半波长间距 $d_0=\lambda/2$，存在大量“间距冗余”——6 麦 ULA `{0,1,2,3,4,5}` 把间距 1 重复测了 5 次，最大跨度却卡死在 5 格。**稀疏阵列**的巧思就像一把**故意省掉中间刻度的神奇尺子**：只把 4 颗真实麦克风摆在整数格子 **`{0, 1, 4, 6}`**（省下第 `2, 3, 5` 三颗麦！），两两做差 $p_i-p_j$ 看看会发生什么：

- 缺的间距 `2`？用 `6 - 4 = 2` 凑出来！
- 缺的间距 `3`？用 `4 - 1 = 3` 凑出来！
- 缺的间距 `5`？用 `6 - 1 = 5` 凑出来！
- 加上原本就有的 `0, 1, 4, 6` 及它们的负号对称，两两做差竟把 **`-6` 到 `+6` 共 13 个连续整数滞后一格不漏地全铺满了**，等效于摆满 7 颗连续虚拟麦克风 `{0,1,2,3,4,5,6}`！

看下面这张“四棋拼七麦”免复数图，一秒读懂差分协同阵的全部精髓（窄屏可[查看原图](../figures/fig191_sparse_ruler_virtual_coarray.png)）：

![图191：稀疏阵列“四棋拼七麦”：用两两做差搬运出连续虚拟孔径](../figures/fig191_sparse_ruler_virtual_coarray.png)

为什么阵列二阶统计量只认“两两位置差”？因为计算空间协方差元素 $R_{ij}=\mathbb{E}[X_i X_j^*]$ 时，第 $j$ 路取复共轭把相位反号，两路相乘恰好化作位置坐标相减 $e^{\mathrm{j}\kappa(\vec r_i-\vec r_j)^\top\vec u}$！把全部有序麦对位置差收集去重得到的虚拟网格，就叫**差分协同阵（difference coarray）**。

下图对比了同样只用 $M=6$ 颗真实麦克风的三种经典构型（横轴单位均为半波长 $\lambda/2$）：均匀线阵 `{0,1,2,3,4,5}` 只有 11 个连续滞后（虚拟 6 麦）；**嵌套阵** `{0,1,2,3,7,11}` 无空洞铺满 `-11..+11` 共 23 个连续滞后（虚拟 12 麦）；**互质阵** `{0,3,4,6,8,9}` 总跨度 17 个滞后但在 $\pm 7$ 出现孔洞，无洞连续段为 `-6..+6`（虚拟 7 麦，核对见 [E03-01](#e03-01) 与 [E03-11](#e03-11)）。

![图10 稀疏阵列与差分协同阵](../figures/fig10_sparse_array.png)

记住两条防误解底线：① 虚拟滞后是从 $M\times M$ 二阶相关项重排出来的统计量，**硬件并未多录出独立波形**，仅用于互不相关源的子空间超分辨定位（打破 $M-1$ 源数上限）；② 若固定相同物理总跨度 $0.11\ \mathrm{m}$ 做常规等权 DSB，6 麦 ULA 与 6 麦嵌套阵的主瓣宽度同为约 $33.87^\circ$、$\mathrm{WNG}_{\mathrm{dB}}$ 同为 $7.78\ \mathrm{dB}$，但嵌套阵因外侧空档使峰值旁瓣恶化至 $-5.60\ \mathrm{dB}$（ULA 为 $-12.43\ \mathrm{dB}$）。

<a name="sec-3-3-2"></a>

#### 3.3.2 从物理协方差提取虚拟滞后与专题深链 [★★★ 专题深化]

在 $K$ 个互不相关远场源（功率 $P_k$）叠加白噪声 $\sigma_v^2$ 的假设下，物理协方差元素与同滞后平均估计（0 起点刻度索引 $i,j=0,\dots,M-1$，对应刻度 $p_i$）写为：

$$\begin{aligned}
R_{ij}&=\sum_{k=1}^{K}P_k\,
e^{\mathrm{j}\kappa(\vec r_{i+1}-\vec r_{j+1})^\top\vec u_k}
+\sigma_v^2\delta_{ij},\\
\hat r[\ell]&=\frac{1}{N_\ell}
\sum_{(i,j):\,p_i-p_j=\ell}\hat R_{ij}.
\end{aligned}\tag{3-10}$$

把连续滞后 $\hat r[-L],\dots,\hat r[+L]$ 按 $T_{\alpha\beta}=\hat r[\alpha-\beta]$ 拼成 $(L+1)\times(L+1)$ 虚拟常对角矩阵 $\mathbf T$，再经协同阵空间平滑 $\mathbf R_{\mathrm{ss}}=\frac{1}{L+1}\mathbf T\mathbf T^H$ 恢复满信号秩与半正定性，即可送入第 4 章 MUSIC / ESPRIT 实现 $K>M-1$ 个声源分辨（例如 3 麦 `{0,1,3}` 拼出 4 麦虚拟阵分辨 3 个源）。

> **深入推导直达通道**：两级嵌套阵与扩展互质阵的完整自由度证明、Khatri–Rao 向量化虚拟孔径方程 $\operatorname{vec}(\mathbf R_{xx})=(\mathbf A^*\diamond\mathbf A)\vec p+\sigma_v^2\operatorname{vec}(\mathbf I_M)$、3 麦变 4 麦逐项手算以及有限样本空间平滑与单快拍负特征值反例，均已集中收拢于 **[进阶专题：稀疏阵列与嵌套/互质差分协同阵完整推导](../deep-dives/doa-bf-advanced.md#sec-1-1)**，配合作业 [E03-07](#e03-07) 与[独立题解](../solutions/exercises/ch03.md#e03-07) 一并精读。

<a name="sec-3-3-3"></a>

#### 3.3.3 现实门槛与宽带谐波嵌套子阵

把稀疏协同阵搬进室内语音场景有三道现实门槛：① 高度依赖非相干源与充足快拍，室内强早期反射与直达声相干会直接破坏同滞后相等前提；② 固定硬件坐标在宽带下电尺寸随频率剧变；③ 嵌套阵密布子阵内部声学互耦更强。

语音工程更常用另一种同样带“嵌套”二字但机理完全不同的构型——**宽带谐波嵌套子阵（harmonic nested subarrays）**：围绕中心重叠排布间距依次加倍的均匀子阵，高频用密子阵防栅瓣、低频用疏子阵保孔径。例如用 **9 只物理麦克风**摆在 $\{-16,-8,-4,-2,0,2,4,8,16\}\ \mathrm{cm}$，就能复用组成间距为 $2,4,8\ \mathrm{cm}$ 的三组 5 麦均匀子阵，分别稳稳覆盖 $4$～$8\ \mathrm{kHz}$、$2$～$4\ \mathrm{kHz}$ 与 $1$～$2\ \mathrm{kHz}$ 三个倍频程。

<a name="sec-3-4"></a>

### 3.4 阵列校准与硬件失配：麦克风个个不一样时怎么办

真实量产车间的硅麦自带 $\pm 1\ \mathrm{dB}$ 灵敏度公差、外壳注塑有亚毫米偏差、防尘网胶厚不一，更可能出现开篇 G03 那种一路反相 $180^\circ$ 的硬伤。先看下面这张三联失配对照图，直观建立“三大硬件失配直接摧毁导向矢量与基础 DSB 方向图”的工程直觉（窄屏可[查看原图](../figures/fig140_array_hardware_mismatch.png)）：

![图140 阵列三大硬件失配对导向矢量与基础 DSB 方向图的直接破坏](../figures/fig140_array_hardware_mismatch.png)

读图 140 逐一核对三类失配对基础 DSB 方向图造成的直接畸变：

- **左图 `(a)` 通道幅相失配（$\pm 2\ \mathrm{dB},\pm 20^\circ$）**：各路相量无法精准抵消，原本深不见底的天然零陷被直接填平至 **`-26 dB`**，旁瓣随之抬升；
- **中图 `(b)` 阵元位置公差（$\pm 4\ \mathrm{mm}\ @\ 4\ \mathrm{kHz}$）**：高频波长短，几毫米装配偏移就令导向相位剧烈散裂，旁瓣成片抬高；
- **右图 `(c)` 通道时钟偏移（$45\ \mu\mathrm{s}/\text{麦}\ @\ 3\ \mathrm{kHz}$）**：跨通道线性递增的时间滞后等价于叠加了假相位斜坡，把整个 DSB 主瓣硬生生拉偏 **`+23°`**，导致原目标 $0^\circ$ 方向增益直跌 **`-12.9 dB`**！

<a name="sec-3-4-1"></a>

#### 3.4.1 增益相位标定与均匀线阵斜坡歧义

固定频点，依次录制 $q=1,\dots,Q$ 个单声源场景（每场景 $T$ 帧，物理麦 1 起点 $m=1,\dots,M$），记第 $m$ 麦复增益 $g_m(f)=[1+\Delta g_m(f)]e^{\mathrm{j}\Delta\phi_m(f)}$，多场景窄带失配模型与复数最小二乘代价函数 $\mathcal J$ 写为：

$$\begin{aligned}
g_m(f)&=[1+\Delta g_m(f)]\,e^{\mathrm{j}\Delta\phi_m(f)},\\
\vec x_{qt}&=\operatorname{diag}(\vec g)\,\vec a(\theta_q)\,s_{qt}+\vec n_{qt},\\
\mathcal J&=\sum_{q,t,m}\bigl|x_{qtm}-g_m a_m(\theta_q)s_{qt}\bigr|^2.
\end{aligned}\tag{3-11}$$

以麦 1 为相对参考固定 $g_1=1$ 后，做未知方向盲自校准前仍须警惕**均匀线阵的线性相位斜坡歧义**。令 $i=m-1$，给各通道叠上一条等差相位斜坡 $g'_m=g_m e^{-\mathrm{j}\kappa i d\delta}$，同时把所有场景正弦方向平移 $\sin\theta'_q=\sin\theta_q+\delta$，乘积 $g'_m a_m(\theta'_q)\equiv g_m a_m(\theta_q)$ 在数值精度内完全重合，盲校准分不清是“通道相位斜了”还是“房间整体转了”。

同理，前置排线固定延迟 $\tau_{\mathrm{cal},m}$ 加上线性斜坡 $i d\delta/c$ 也会在所有频点同步抵消角度偏移。配套[自校准演示脚本](../codes/chapters/ch03/examples/self_calibration_demo.py)也印证了这一点：若给错 $+5^\circ$ 外部相位锚，即使无噪拟合残差近乎为零，估计出的三个方向依然整体偏斜数度——**残差极小只说明模型自洽，不能证明锚点正确**。

因此工程标定通常在已知方向下用参考信号 $z_i$（$i=1,\dots,Q$）按最小二乘闭式求解通道复增益（分子参考项须取共轭，手算见 [E03-10](#e03-10)；带噪参考导致的衰减偏差见 [E03-13](#e03-13)）：

$$\begin{aligned}
\hat g&=\underset{g\in\mathbb{C}}{\arg\min}\sum_{i=1}^{Q}|y_i-g z_i|^2
=\frac{\sum_{i=1}^Q z_i^* y_i}{\sum_{i=1}^Q |z_i|^2}.
\end{aligned}\tag{3-12}$$

设备长期服役后因防尘网积灰引发的慢变幅度失配，还可在确认环境满足各向同性扩散场且远高于电路底噪时，借跨麦自功率比 $\hat\gamma_m(f)=\sqrt{\bar\Phi_{mm}(f)/\bar\Phi_{11}(f)}$ 追踪幅度（注意自功率不含相位，且须用低相干门控防近处风扇偏置、用最低环境声门限防安静底噪拉偏）。

<a name="sec-3-4-2"></a>

#### 3.4.2 互耦补偿与结构声腔失配

紧凑电路板的模拟走线或电源串扰若近似与入射角无关，可用 $M\times M$ 耦合矩阵 $\mathbf C(f)$ 建模。已知可逆 $\mathbf C$ 时，直接左乘精确逆 $\mathbf C^{-1}$ 会把耦合网络**之后**进入的 ADC 读出底噪 $\vec n_{\mathrm{post}}$ 放大为 $\mathbf C^{-1}\vec n_{\mathrm{post}}$：

$$\begin{aligned}
\vec x&=\mathbf C(\vec s+\vec n_{\mathrm{pre}})+\vec n_{\mathrm{post}},\\
\mathbf C^{-1}\vec x&=\vec s+\vec n_{\mathrm{pre}}+\mathbf C^{-1}\vec n_{\mathrm{post}}.
\end{aligned}\tag{3-13}$$

当强互耦使 $\mathbf C$ 最小奇异值很小时，精确逆会剧烈放大后置底噪。工程标准解法是引入绝对加载参数 $\varepsilon>0$，或改用相对加载 $\varepsilon=\alpha_{\mathrm{dl}}\operatorname{tr}(\mathbf C^H\mathbf C)/M$，求解吉洪诺夫正则化最小二乘。此时奇异值滤波因子变为有界的 $\sigma/(\sigma^2+\varepsilon)$，手算与完整谱收缩证明见 [E03-09](#e03-09)、[第 0 章 §0.3.3](00_math-foundations.md#sec-0-3-3) 及[数学急救工具箱 Card M-03](../deep-dives/math-toolbox.md#card-m03)：

$$\begin{aligned}
\mathcal J(\vec v)&=\|\mathbf C\vec v-\vec x\|_2^2+\varepsilon\|\vec v\|_2^2,\\
\hat{\vec s}&=\underset{\vec v}{\arg\min}\,\mathcal J(\vec v),\\
(\mathbf C^H\mathbf C+\varepsilon\mathbf I)\hat{\vec s}&=\mathbf C^H\vec x.
\end{aligned}\tag{3-14}$$

除电路串音外，结构封装还常引入两类声学失配：① **桌面半空间梳状滤波**：阵列平贴硬桌面（$h\to 0$）同相增益 $+6\ \mathrm{dB}$ 无陷波，支高 $h$（如 $2\ \mathrm{cm}$）则在奇数四分波长 $f=(2k+1)c/(4h)$（首阶 $4.29\ \mathrm{kHz}$）切出周期陷波；② **声孔—前腔亥姆霍兹谐振**：短直孔谐振峰在 $8$～$15\ \mathrm{kHz}$，加长细导音管会拉低至 $3$～$8\ \mathrm{kHz}$，胶厚与防尘网差异会放大高频失配（结构封装详解见[第 10 章 §10.2](10_engineering-practice.md#sec-10-2)）。

<a name="sec-3-4-3"></a>

#### 3.4.3 位置自标定：有锚测绘与无锚自由度

阵元安装坐标误差在高频会线性放大为导向相位误差。记第 $m$ 麦相对麦 1 的基线误差为 $\delta\vec b_m=\Delta\vec r_m-\Delta\vec r_1$，相对导向相位偏差（$\mathrm{rad}$）为：

$$\begin{aligned}
\Delta\phi_m&=\frac{2\pi f}{c}\,\delta\vec b_m^\top\vec u.
\end{aligned}\tag{3-15}$$

例如沿轴装偏 $2\ \mathrm{mm}$，在 $1\ \mathrm{kHz}$ 端射仅偏 $2.1^\circ$，到 $8\ \mathrm{kHz}$ 端射即升至 $16.8^\circ$（两路相减残余恶化至约 $-11\ \mathrm{dB}$）。

- **有锚标定**：在已知方向 $\vec u_q$ 播放测试音，把三维基线 $\vec b$ 与未知固定采集延迟等效路程 $\ell_t=c\delta_t$ 合并为 $\vec p_{\mathrm{cal}}=(\vec b^\top,\ell_t)^\top$，记设计矩阵 $\mathbf D=[-\mathbf U,\,\vec 1_Q]$，求解四维线性方程 $\mathbf D\,\vec p_{\mathrm{cal}}=c\vec\tau$。切记**标定声源必须覆盖至少两个不同仰角**，否则竖直分量 $-u_{q,z}$ 为常数、与固定时延列 $\vec 1_Q$ 线性相关，永远拆不开高度 $b_z$ 与电路固定延迟 $\delta_t$（完整手算与音频核验见练习 [E03-16](#e03-16) 及[独立题解](../solutions/exercises/ch03.md#e03-16)）。
- **无锚自标定**：未知声源与未知麦坐标联合反推存在整套系统的刚体平移、旋转与镜像自由度（仅靠远场方向还缺整体缩放尺度，详见 [Zhayida 等，2016](https://arxiv.org/abs/1610.02392)）。

<a name="sec-3-4-4"></a>

#### 3.4.4 失配灵敏度表与产线防漏检要点

下表汇总五类典型硬件失配的示例量级、受损环节与工程对策，供立项公差预算速查：

| 失配类型 | 示例量级 | 首要受损项 | 定量后果 | 工程对策 |
|---|---|---|---|---|
| **增益失配** | $1\%$（$\approx 0.1\ \mathrm{dB}$） | 差分零陷 | 后方相对单麦 $-40\ \mathrm{dB}$，归到前方主瓣约 $-31\ \mathrm{dB}$ | 受控声场测相对增益补偿 |
| **相位失配** | $2^\circ$（高频段） | 高频指向与零陷 | $8\ \mathrm{kHz}$ 等效 $0.24\ \mathrm{mm}$ 偏移，旁瓣抬高 | 逐频测量并补偿复响应 |
| **位置误差** | 投影 $2\ \mathrm{mm}$ | 高频导向矢量 | $1\ \mathrm{kHz}$ 偏 $2.1^\circ$（残余 $-29\ \mathrm{dB}$）；$8\ \mathrm{kHz}$ 偏 $16.8^\circ$（残余 $-11\ \mathrm{dB}$） | 有锚／无锚三维标定 |
| **耦合与散射** | 随壳体与频率变 | 零陷与主瓣形状 | 偏离自由场平面波流形 | 实测流形或正则化逆补偿 |
| **时钟漂移** | 相对 $50\ \mathrm{ppm}$ | TDOA 系统偏移 | $1\ \mathrm{h}$ 漂出 $0.18\ \mathrm{s}$，淹没微秒级时差 | 硬件共时钟或在线同步 |

产线验收还要特别提防一处**低频声孔漏气盲区**：MEMS 密封泡棉出现微米级漏气时，一阶声学高通极点会从 $25\ \mathrm{Hz}$ 上移到 $80\ \mathrm{Hz}$。在产线常规 $1\ \mathrm{kHz}$ 抽检点，两麦灵敏度差只有 **$-0.025\ \mathrm{dB}$**，极易蒙混过关；但到 $100\ \mathrm{Hz}$ 人声基频却产生 **$24.6^\circ$** 寄生超前相偏——高达 $2\ \mathrm{cm}$ 麦距物理相位的 $11.7$ 倍，直接把心形差分波束前后翻转（完整核算见 [E03-18](#e03-18)）。

因此，差分与超指向产线除 $1\ \mathrm{kHz}$ 灵敏度外，必须加测 $100$～$125\ \mathrm{Hz}$ 低频相对幅相一致性；对于这类频率相关相偏，也需采用数字双二阶 IIR 均衡而非纯整数时钟延迟来补偿。

至此，阵列几何排布与校准的地基已全部夯实。从[第 4 章](04_doa-estimation.md)开始，我们将正式进入多通道核心算法篇，从 GCC-PHAT 一步步展开声源定位（DOA 估计）。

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

- **思考切入点**：将六麦圆环各基线代入整圈相位混叠条件式(3-6)求出临界频率 $f_*$ 与 $8\ \mathrm{kHz}$ 混叠方向对，再检验圆心至圆环参考麦的新增基线是否同样满足整圈条件。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-08](../solutions/exercises/ch03.md#e03-08)
</details>

<a id="e03-09"></a>

#### E03-09：互耦矩阵可逆，为什么补偿后噪声仍然很大？

已知观测 $\vec x=\mathbf C\vec s+\vec n$，其中互耦矩阵为

$$\mathbf C=\begin{bmatrix}1&0.9\\0.9&1\end{bmatrix},$$

$\vec n$ 是混合**之后**加入的独立单位方差噪声，$\mathbb{E}[\vec n\vec n^H]=\mathbf I_2$。比较精确逆与式(3-14)中 $\varepsilon=0.01$的正则化解。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-09">
<summary>查看思路提示与独立解答（卷三 · E03-09）</summary>

- **思考切入点**：先求出对称互耦矩阵 $\mathbf C$ 的两个特征值 $1.9$ 与 $0.1$，再对比精确逆的噪声放大因子 $1/\sigma^2$ 与 Tikhonov 正则化因子 $\sigma^2/(\sigma^2+\varepsilon)^2$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-09](../solutions/exercises/ch03.md#e03-09)
</details>

<a id="e03-10"></a>

#### E03-10：从两次复数观测手算一个通道标定系数

可靠的已知输入为 $\vec z=[1,2\mathrm{j}]^\top$，真实通道增益为 $g=1+0.5\mathrm{j}$。两次观测分别加入误差 $\vec n=[0.1,-0.2\mathrm{j}]^\top$，因此测得 $\vec y=[1.1+0.5\mathrm{j},-1+1.8\mathrm{j}]^\top$。按式(3-12)估计增益，求两个残差和残差平方和；再解释 $\vec z=\vec 0$ 时如何处理。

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

把一个真实通道增益为 $g=2$ 的系统写成 $y_i=2s_i$；输出端暂不加噪声。校准者无法直接取得干净输入 $s_i$，只能测得混有独立误差 $e_i$ 的带噪参考 $z_i=s_i+e_i$。用下面四个等权观测按式(3-12)估计增益：

| 观测 $i$ | 干净输入 $s_i$ | 参考噪声 $e_i$ | 可用参考 $z_i$ | 输出 $y_i$ |
|---|---:|---:|---:|---:|
| $1$ | $1$ | $0.5$ | $1.5$ | $2$ |
| $2$ | $1$ | $-0.5$ | $0.5$ | $2$ |
| $3$ | $-1$ | $0.5$ | $-0.5$ | $-2$ |
| $4$ | $-1$ | $-0.5$ | $-1.5$ | $-2$ |

所有幅度采用相同的示意单位，通道增益无量纲。求最小二乘估计 $\hat g$、拟合残差及平方和，检查可用参考与拟合残差是否正交；再将真实增益 $2$ 直接乘可用参考 $\vec z$，比较两种预测的残差。若把这四个观测完整重复 $100$ 次，估计结果会改变吗？

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-13">
<summary>查看思路提示与独立解答（卷三 · E03-13）</summary>

- **思考切入点**：先直接代入式(3-12)计算 $\sum z_i y_i / \sum z_i^2$，观察分母中额外混入的参考噪声能量 $\sum e_i^2$ 如何系统性压低估计值，再检验重复观测是否能消除该衰减偏差。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-13](../solutions/exercises/ch03.md#e03-13)
</details>

<a id="e03-14"></a>

#### E03-14：从共面镜像到近共面满秩，离面高度怎样决定法向灵敏度？

四只同步理想麦克风位于 $(0,0,0)$、$(0.04,0,0)$、$(0,0.04,0)$、$(0,0,h)\ \mathrm{m}$，以麦 1 为参考；上下镜像候选方向为 $\vec u_\pm=(0.3,0.4,\pm\sqrt{0.75})^\top$，以 $\vec u_+$ 为真实方向。

请完成三项核算：（1）检验 $h=0$（前三只共面阵）时两镜像方向的相对时延与基线矩阵秩；（2）分别取 $h=0.04,0.004,0.0004\ \mathrm{m}$，求基线矩阵 $\mathbf G$ 的秩、二范数条件数、第三条相对 TDOA 及上下镜像时差间隔；（3）保持前两条水平 TDOA 准确，仅给第三条 TDOA 加上 $+1\ \mathrm{\mu s}$ 误差，按式(3-5)求**无约束线性逆解**，检查法向分量 $u_z$ 变化并说明该向量为何不能直接充当物理方向。

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-14">
<summary>查看思路提示与独立解答（卷三 · E03-14）</summary>

- **思考切入点**：由对角基线阵 $\mathbf G=\operatorname{diag}(0.04,0.04,h)$ 逐档算出条件数与镜像时差间隔，再用式(3-5)代入 $\Delta u_{z,\mathrm{lin}}=-c\Delta\tau_z/h$ 检验三档高度下的无约束解是否仍满足 $\|\hat{\vec u}_{\mathrm{lin}}\|_2=1$。
- **完整推导与检验**：见独立题解卷 [solutions/exercises/ch03.md#e03-14](../solutions/exercises/ch03.md#e03-14)
</details>

<a id="e03-15"></a>

#### E03-15：允许每频源幅不同，多频还能分开混叠方向吗？

沿用 [E03-08](#e03-08) 的六麦均匀圆环（半径 $r=0.0375\ \mathrm{m}$，参考麦位于 $(r,0,0)$），固定那对按 **$8\ \mathrm{kHz}$ 波长**构造的水平空间混叠方向（切换频率时保持两个几何方向不变）：

$$\vec u=(a,b,0)^\top,\qquad\vec v=(a,-b,0)^\top,$$

其中 $b=(343/8000)/(\sqrt{3}r)\approx0.6601$、$a=\sqrt{1-b^2}\approx0.7512$。设每频只有单一远场声源，但源复幅度随频率未知变化：先用正文 §3.2.3 式(3-8)逐频消去未知公共复幅度，比较 $4\ \mathrm{kHz}$ 与 $8\ \mathrm{kHz}$ 下的归一化残差；再结合六声道合成音频核验浮点与 PCM16 实读残差；最后给出一个倍频关系下依然共同混叠的线阵反例。

配套试听（随仓合成 PCM，按顺序对听）：

- [圆心源参考：单声道](../codes/chapters/ch03/geometry_audio/geometry_reference.wav)
- [方向 $\vec u$：六声道观测](../codes/chapters/ch03/geometry_audio/geometry_u.wav)
- [方向 $\vec v$：六声道观测](../codes/chapters/ch03/geometry_audio/geometry_v.wav)

各文件的生成参数与校验值见[音频参数与校验清单](../codes/chapters/ch03/geometry_audio/MANIFEST.json)。


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions/exercises/ch03.md#e03-15">
<summary>查看思路提示与独立解答（卷三 · E03-15）</summary>

- **思考切入点**：分别在 $4\ \mathrm{kHz}$ 与 $8\ \mathrm{kHz}$ 将真实导向矢量 $\vec a_t$ 按式(3-8)向候选导向 $\vec a_c$ 做最小二乘投影以求出 $\rho_f$ 与归一化残差 $\eta_f$，再对倍频 ULA 检验整圈栅瓣条件。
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

> 📄 本篇信息：配图 13 张 ｜ [回首页](00_overview.md)
